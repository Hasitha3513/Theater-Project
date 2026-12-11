import { originFetch } from "./serverless-origin";
// Native staff transport. No token exchange, identity decision, or live-provider activation here.
export function staffTransport(request: Request) {
	if (
		process.env.CINENEST_FRONTEND_REALM !== "staff" ||
		process.env.CINENEST_STAFF_OIDC_ENABLED !== "true"
	)
		throw Error("unavailable");
	if (
		!/^[A-Za-z0-9._:/-]{1,160}$/.test(
			process.env.CINENEST_STAFF_OIDC_APPROVAL_REF ?? "",
		)
	)
		throw Error("unavailable");
	if (
		(request.headers.get("cookie") ?? "")
			.split(";")
			.filter((x) => x.trim().startsWith("CINENEST_SESSION=")).length > 1
	)
		throw Error("unavailable");
	const origin = new URL(process.env.CINENEST_PUBLIC_ORIGIN ?? "");
	const backend = new URL(process.env.CINENEST_AUTH_ORIGIN ?? "");
	const authorization = new URL(
		process.env.CINENEST_STAFF_AUTHORIZATION_URI ?? "",
	);
	for (const value of [origin, backend, authorization])
		if (value.username || value.password || value.search || value.hash)
			throw Error("unavailable");
	// Next reconstructs Request.url using its internal listener. The public
	// authority is separately pinned; forwarded host values never select it.
	const input = new URL(request.url);
	if (
		origin.protocol !== "https:" ||
		origin.pathname !== "/" ||
		input.protocol !== "https:" ||
		(request.headers.get("host") ?? input.host) !== origin.host
	)
		throw Error("unavailable");
	if (
		backend.pathname !== "/" ||
		!(
			backend.protocol === "https:" ||
			(backend.protocol === "http:" &&
				["127.0.0.1", "localhost", "[::1]"].includes(backend.hostname))
		)
	)
		throw Error("unavailable");
	const contract = process.env.CINENEST_STAFF_OIDC_MODE === "CONTRACT_TEST";
	if (
		!(
			authorization.protocol === "https:" ||
			(contract &&
				["127.0.0.1", "localhost", "[::1]"].includes(authorization.hostname) &&
				authorization.protocol === "http:")
		)
	)
		throw Error("unavailable");
	if (!contract && process.env.CINENEST_STAFF_OIDC_MODE !== "CONFIGURED")
		throw Error("unavailable");
	if (
		contract &&
		!["127.0.0.1", "localhost", "[::1]"].includes(origin.hostname)
	)
		throw Error("unavailable");
	if (
		process.env.CINENEST_BANK_STAFF_ORIGIN &&
		new URL(process.env.CINENEST_BANK_STAFF_ORIGIN).origin !== backend.origin
	)
		throw Error("unavailable");
	return { origin, backend, authorization };
}

export async function forwardStaffOidc(
	request: Request,
	action: "start" | "callback",
): Promise<Response> {
	const headers = new Headers({
		"Cache-Control": "no-store",
		"Referrer-Policy": "no-referrer",
		"Content-Security-Policy": "default-src 'none'",
	});
	const empty = (status: number) => new Response(null, { status, headers });
	if (request.method !== "GET") return empty(405);
	if (process.env.CINENEST_FRONTEND_REALM !== "staff") return empty(404);
	// Reject ambiguous client input before the transport/configuration catch.
	if ((request.headers.get("cookie") ?? "").split(";").filter((value) => value.trim().startsWith("CINENEST_SESSION=")).length > 1) return empty(400);
	try {
		const { origin, backend, authorization } = staffTransport(request);
		const input = new URL(request.url);
		const query = input.searchParams;
		if (action === "start" && input.search) return empty(400);
		if (
			action === "callback" &&
			(input.search.length > 8192 ||
				[...query.keys()].some(
					(k) =>
						!["code", "state", "error", "iss"].includes(k) ||
						query.getAll(k).length !== 1,
				) ||
				!query.get("state") ||
				Boolean(query.get("code")) === Boolean(query.get("error")) ||
				[...query.values()].some((v) => !v || v.length > 2048))
		)
			return empty(400);
		if (
			query.has("iss") &&
			query.get("iss") !== process.env.CINENEST_STAFF_ISSUER
		)
			return empty(400);
		const target = new URL(
			action === "start"
				? "/oauth2/authorization/cinenest"
				: "/login/oauth2/code/cinenest",
			backend,
		);
		if (action === "callback")
			for (const key of ["code", "state", "error"]) {
				const value = query.get(key);
				if (value !== null) target.searchParams.set(key, value);
			}
		const forwarded = new Headers();
		const cookies = (request.headers.get("cookie") ?? "")
			.split(";")
			.map((x) => x.trim())
			.filter((x) => x.startsWith("CINENEST_SESSION="));
		if (cookies.length > 1) return empty(400);
		if (cookies[0]) forwarded.set("Cookie", cookies[0]);
		const response = await originFetch(target, {
			headers: forwarded,
			cache: "no-store",
			redirect: "manual",
			signal: AbortSignal.timeout(10000),
		});
		for (const cookie of response.headers.getSetCookie()) {
			if (!cookie.startsWith("CINENEST_SESSION=")) continue;
			if (
				/;\s*domain\s*=/i.test(cookie) ||
				!/;\s*Secure(?:;|$)/i.test(cookie) ||
				!/;\s*HttpOnly(?:;|$)/i.test(cookie) ||
				!/;\s*SameSite=Lax(?:;|$)/i.test(cookie) ||
				!/;\s*Path=\/(?:;|$)/i.test(cookie)
			)
				return empty(502);
			headers.append("Set-Cookie", cookie);
		}
		if (action === "start") {
			if (response.status !== 302) return empty(502);
			const location = new URL(response.headers.get("location") ?? "");
			if (
				location.origin !== authorization.origin ||
				location.pathname !== authorization.pathname ||
				location.username ||
				location.password ||
				location.hash
			)
				return empty(502);
			for (const key of [
				"redirect_uri",
				"state",
				"nonce",
				"code_challenge",
				"code_challenge_method",
				"client_id",
				"response_type",
			])
				if (
					location.searchParams.getAll(key).length !== 1 ||
					!location.searchParams.get(key)
				)
					return empty(502);
			if (
				location.searchParams.get("redirect_uri") !==
					new URL("/login/oauth2/code/cinenest", origin).href ||
				location.searchParams.get("code_challenge_method") !== "S256" ||
				location.searchParams.get("response_type") !== "code"
			)
				return empty(502);
			headers.set("Location", location.href);
		} else {
			headers.set(
				"Location",
				response.status === 204 ? "/admin" : "/admin/login?oidc=denied",
			);
		}
		return new Response(null, { status: 303, headers });
	} catch {
		if (action === "callback") {
			headers.set("Location", "/admin/login?oidc=unavailable");
			return new Response(null, { status: 303, headers });
		}
		return empty(503);
	}
}
