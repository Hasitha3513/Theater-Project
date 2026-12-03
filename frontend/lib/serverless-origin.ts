// Server transport only. This module must never be imported by a client component.
// Google IAM verifies the origin identity; application sessions/CSRF remain separate.
type Realm = "customer" | "staff";
type Environment = Record<string, string | undefined>;
type Config = {
	realm: Realm;
	issuer: string;
	provider: string;
	subject: string;
	serviceAccount: string;
	origin: string;
	kid: string;
	keys: JsonWebKey[];
	privateKey: JsonWebKey;
};
type NativeConfig = { mode: "CLOUD_RUN"; revision: string; realm: Realm; origin: string; serviceAccount: string };
let cached: { fingerprint: string; token: string; until: number } | undefined;
let pending: { fingerprint: string; result: Promise<string> } | undefined;
const failure = () => new Error("origin_auth_unavailable");
const encoder = new TextEncoder();
const STS = "https://sts.googleapis.com/v1/token";
const IAM =
	"https://iamcredentials.googleapis.com/v1/projects/-/serviceAccounts/";
const keyFields = new Set(["kty", "n", "e", "kid", "alg", "use"]);
function serverOnly() {
	if (typeof window !== "undefined") throw failure();
}
function encode(value: Uint8Array): string {
	return btoa(String.fromCharCode(...value))
		.replace(/=/g, "")
		.replace(/\+/g, "-")
		.replace(/\//g, "_");
}
function jsonPart(value: unknown): string {
	return encode(encoder.encode(JSON.stringify(value)));
}
function claims(token: string): Record<string, unknown> {
	const parts = token.split(".");
	if (parts.length !== 3 || parts.some((v) => !/^[A-Za-z0-9_-]+$/.test(v)))
		throw failure();
	const decode = (v: string) =>
		JSON.parse(atob(v.replace(/-/g, "+").replace(/_/g, "/")));
	const header = decode(parts[0]);
	if (header.alg !== "RS256" || typeof header.kid !== "string" || !header.kid)
		throw failure();
	return decode(parts[1]);
}
function httpsOrigin(value: string | undefined): URL {
	const url = new URL(value ?? "");
	if (
		url.protocol !== "https:" ||
		url.username ||
		url.password ||
		url.port ||
		url.search ||
		url.hash ||
		url.pathname !== "/"
	)
		throw failure();
	return url;
}
function publicKeys(raw: string | undefined): JsonWebKey[] {
	if (!raw || raw.length > 16384) throw failure();
	const jwks = JSON.parse(raw);
	if (
		Object.keys(jwks).join() !== "keys" ||
		!Array.isArray(jwks.keys) ||
		jwks.keys.length < 1 ||
		jwks.keys.length > 2
	)
		throw failure();
	const ids = new Set();
	for (const key of jwks.keys) {
		if (
			!key ||
			Object.keys(key).some((n) => !keyFields.has(n)) ||
			key.kty !== "RSA" ||
			key.alg !== "RS256" ||
			key.use !== "sig" ||
			key.e !== "AQAB" ||
			!/^[A-Za-z0-9_-]{342}$/.test(key.n ?? "") ||
			!/^[A-Za-z0-9_-]{1,64}$/.test(key.kid ?? "") ||
			ids.has(key.kid)
		)
			throw failure();
		// JWK octet-string length alone is insufficient: leading zero padding
		// must not disguise a smaller RSA modulus. Exactly2048 significant bits.
		if (atob(key.n.replace(/-/g, "+").replace(/_/g, "/")).charCodeAt(0) < 128)
			throw failure();
		ids.add(key.kid);
	}
	return jwks.keys;
}
function configuration(env: Environment): Config {
	const realm = env.CINENEST_FRONTEND_REALM;
	if (realm !== "customer" && realm !== "staff") throw failure();
	const publicOrigin = httpsOrigin(env.CINENEST_PUBLIC_ORIGIN);
	const issuer = `${publicOrigin.origin}/_workload/${realm}`;
	if (env.CINENEST_ORIGIN_ISSUER !== issuer) throw failure();
	const project = env.CINENEST_ORIGIN_PROJECT_NUMBER;
	if (!/^[1-9][0-9]{5,19}$/.test(project ?? "")) throw failure();
	const provider = `//iam.googleapis.com/projects/${project}/locations/global/workloadIdentityPools/cinenest-edge/providers/${realm}`;
	if (
		env.CINENEST_ORIGIN_PROVIDER !== provider ||
		env.CINENEST_ORIGIN_SUBJECT !== `cinenest-edge-${realm}`
	)
		throw failure();
	const serviceAccount = env.CINENEST_ORIGIN_INVOKER;
	if (
		serviceAccount !==
		`cn-edge-${realm}-invoker@project-f903a5f6-f535-4016-aae.iam.gserviceaccount.com`
	)
		throw failure();
	const origin = httpsOrigin(env.CINENEST_AUTH_ORIGIN).origin;
	if (
		!/^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+run\.app$/.test(
			new URL(origin).hostname,
		) ||
		env.CINENEST_ORIGIN_AUDIENCE !== origin
	)
		throw failure();
	if (
		env.CINENEST_BANK_STAFF_ORIGIN &&
		env.CINENEST_BANK_STAFF_ORIGIN !== origin
	)
		throw failure();
	const keys = publicKeys(env.CINENEST_ORIGIN_PUBLIC_JWKS);
	const kid = env.CINENEST_ORIGIN_KEY_ID ?? "";
	const key = keys.find((k) => (k as JsonWebKey & { kid: string }).kid === kid);
	const raw = env.CINENEST_ORIGIN_SIGNING_JWK;
	if (!raw || raw.length > 8192) throw failure();
	const privateKey = JSON.parse(raw);
	if (
		!key ||
		privateKey.kty !== "RSA" ||
		privateKey.n !== key.n ||
		privateKey.e !== key.e ||
		!["d", "p", "q", "dp", "dq", "qi"].every(
			(n) =>
				typeof privateKey[n] === "string" &&
				/^[A-Za-z0-9_-]+$/.test(privateKey[n]),
		)
	)
		throw failure();
	return {
		realm,
		issuer,
		provider,
		subject: `cinenest-edge-${realm}`,
		serviceAccount,
		origin,
		kid,
		keys,
		privateKey,
	};
}
function nativeConfiguration(env: Environment): NativeConfig {
	const realm = env.CINENEST_FRONTEND_REALM;
	if (realm !== "customer" && realm !== "staff") throw failure();
	if ("WebSocketPair" in globalThis || env.CINENEST_RUNTIME_TARGET === "serverless" || env.CLOUDFLARE_ACCOUNT_ID || env.CF_PAGES || env.NEXT_RUNTIME === "edge" || !env.K_SERVICE || !env.K_REVISION)
		throw failure();
	const origin = httpsOrigin(env.CINENEST_AUTH_ORIGIN).origin;
	const host = new URL(origin).hostname;
	// The deployment pins the exact generated URL twice; request data cannot select it.
	if (env.CINENEST_AUTH_ORIGIN !== origin || !host.startsWith(`cinenest-${realm}-serverless-qualification-`) ||
		!/^cinenest-[a-z0-9-]+(?:\.[a-z0-9-]+)*\.run\.app$/.test(host) ||
		env.CINENEST_ORIGIN_AUDIENCE !== origin ||
		(env.CINENEST_BANK_STAFF_ORIGIN && env.CINENEST_BANK_STAFF_ORIGIN !== origin)) throw failure();
	const serviceAccount = `cn-run-${realm}-frontend@project-f903a5f6-f535-4016-aae.iam.gserviceaccount.com`;
	if (env.CINENEST_ORIGIN_INVOKER !== serviceAccount ||
		env.K_SERVICE !== `cinenest-${realm}-frontend-qualification`) throw failure();
	return { mode: "CLOUD_RUN", revision: env.K_REVISION, realm, origin, serviceAccount };
}
async function boundedText(response: Response): Promise<string> {
	if (!response.ok || !response.body) throw failure();
	const reader = response.body.getReader();
	const decoder = new TextDecoder("utf-8", { fatal: true });
	let size = 0, result = "";
	try {
		for (;;) {
			const { done, value } = await reader.read();
			if (done) return result + decoder.decode();
			size += value.byteLength;
			if (size > 16384) throw failure();
			result += decoder.decode(value, { stream: true });
		}
	} finally { await reader.cancel().catch(() => undefined); }
}
async function nativeMint(config: NativeConfig): Promise<string> {
	// Fixed Google metadata endpoint only. No caller URLs, redirects or supplied credentials.
	const endpoint = new URL("http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/identity");
	endpoint.searchParams.set("audience", config.origin);
	endpoint.searchParams.set("format", "full");
	const response = await fetch(endpoint, {
		method: "GET", headers: { "Metadata-Flavor": "Google" },
		redirect: "error", cache: "no-store", signal: AbortSignal.timeout(5000),
	});
	if (response.headers.get("Metadata-Flavor") !== "Google") throw failure();
	const value = await boundedText(response);
	const c = claims(value), now = Math.floor(Date.now() / 1000);
	// Sanity checks do not replace Google IAM's signature and invoker verification.
	if (!["https://accounts.google.com", "accounts.google.com"].includes(String(c.iss)) ||
		c.aud !== config.origin || c.email !== config.serviceAccount || c.email_verified !== true ||
		!/^[0-9]{1,30}$/.test(String(c.sub)) || typeof c.iat !== "number" ||
		c.iat > now + 30 || c.iat < now - 3600 || typeof c.exp !== "number" ||
		c.exp <= c.iat || c.exp < now + 60 || c.exp > now + 3660) throw failure();
	return value;
}
async function environment(): Promise<Environment> {
	serverOnly();
	// OpenNext's Worker binding is authoritative when present; Node tests/local
	// qualification keep their existing environment without a provider adapter.
	if (process.env.NEXT_RUNTIME === "edge") throw failure();
	let env: Environment = { ...process.env };
	try {
		const { getCloudflareContext } = await import("@opennextjs/cloudflare");
		const context = getCloudflareContext();
		const bindings = context.env as unknown as Environment;
		env = { ...env, ...bindings, CINENEST_RUNTIME_TARGET: "serverless" };
	} catch {
		// No Worker context exists during local qualification/build. WIF still
		// requires every exact input below; this never changes an enabled mode.
	}
	return env;
}
async function body(response: Response): Promise<Record<string, unknown>> {
	if (!response.ok || !response.body) throw failure();
	const reader = response.body.getReader();
	let size = 0;
	const chunks: Uint8Array[] = [];
	try {
		for (;;) {
			const { done, value } = await reader.read();
			if (done) break;
			size += value.byteLength;
			if (size > 32768) throw failure();
			chunks.push(value);
		}
	} finally {
		await reader.cancel().catch(() => undefined);
	}
	const result = new Uint8Array(size);
	let offset = 0;
	for (const value of chunks) {
		result.set(value, offset);
		offset += value.length;
	}
	return JSON.parse(new TextDecoder().decode(result));
}
async function mint(config: Config): Promise<string> {
	const timeout = AbortSignal.timeout(5000);
	const now = Math.floor(Date.now() / 1000);
	const header = jsonPart({ alg: "RS256", typ: "JWT", kid: config.kid });
	const payload = jsonPart({
		iss: config.issuer,
		sub: config.subject,
		aud: `https:${config.provider}`,
		realm: config.realm,
		iat: now,
		exp: now + 120,
		jti: crypto.randomUUID(),
	});
	const key = await crypto.subtle.importKey(
		"jwk",
		config.privateKey,
		{ name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" },
		false,
		["sign"],
	);
	if ((key.algorithm as RsaKeyAlgorithm).modulusLength !== 2048)
		throw failure();
	const signed = `${header}.${payload}`;
	const signature = new Uint8Array(
		await crypto.subtle.sign("RSASSA-PKCS1-v1_5", key, encoder.encode(signed)),
	);
	const publicKey = config.keys.find(
		(k) => (k as JsonWebKey & { kid: string }).kid === config.kid,
	);
	const verify = await crypto.subtle.importKey(
		"jwk",
		publicKey as JsonWebKey,
		{ name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" },
		false,
		["verify"],
	);
	if (
		!(await crypto.subtle.verify(
			"RSASSA-PKCS1-v1_5",
			verify,
			signature,
			encoder.encode(signed),
		))
	)
		throw failure();
	const sts = await body(
		await fetch(STS, {
			method: "POST",
			headers: { "Content-Type": "application/json" },
			body: JSON.stringify({
				grantType: "urn:ietf:params:oauth:grant-type:token-exchange",
				audience: config.provider,
				requestedTokenType: "urn:ietf:params:oauth:token-type:access_token",
				subjectTokenType: "urn:ietf:params:oauth:token-type:jwt",
				subjectToken: `${signed}.${encode(signature)}`,
				scope: "https://www.googleapis.com/auth/cloud-platform",
			}),
			redirect: "error",
			cache: "no-store",
			signal: timeout,
		}),
	);
	if (
		typeof sts.access_token !== "string" ||
		!/^[A-Za-z0-9._~+/-]{1,8192}={0,2}$/.test(sts.access_token) ||
		sts.token_type !== "Bearer" ||
		sts.issued_token_type !== "urn:ietf:params:oauth:token-type:access_token" ||
		typeof sts.expires_in !== "number" ||
		sts.expires_in < 30 ||
		sts.expires_in > 3600
	)
		throw failure();
	const result = await body(
		await fetch(`${IAM}${config.serviceAccount}:generateIdToken`, {
			method: "POST",
			headers: {
				Authorization: `Bearer ${sts.access_token}`,
				"Content-Type": "application/json",
			},
			body: JSON.stringify({ audience: config.origin, includeEmail: true }),
			redirect: "error",
			cache: "no-store",
			signal: timeout,
		}),
	);
	if (typeof result.token !== "string" || result.token.length > 16384)
		throw failure();
	// Sanity checks only: Cloud Run IAM, not this unsigned payload inspection,
	// verifies the Google signature, invoker permission and token identity.
	const c = claims(result.token);
	if (
		!["https://accounts.google.com", "accounts.google.com"].includes(
			String(c.iss),
		) ||
		c.aud !== config.origin ||
		c.email !== config.serviceAccount ||
		c.email_verified !== true ||
		!/^[0-9]{1,30}$/.test(String(c.sub)) ||
		typeof c.iat !== "number" ||
		c.iat > now + 30 ||
		c.iat < now - 120 ||
		typeof c.exp !== "number" ||
		c.exp < now + 60 ||
		c.exp > now + 3660
	)
		throw failure();
	return result.token;
}
async function token(config: Config | NativeConfig): Promise<string> {
	const fingerprint = encode(
		new Uint8Array(
			await crypto.subtle.digest(
				"SHA-256",
				encoder.encode(JSON.stringify(config)),
			),
		),
	);
	const now = Date.now();
	if (cached?.fingerprint === fingerprint && cached.until > now)
		return cached.token;
	if (pending?.fingerprint === fingerprint) return pending.result;
	cached = undefined;
	const result = ("mode" in config ? nativeMint(config) : mint(config)).then((value) => {
		cached = {
			fingerprint,
			token: value,
			until: Math.min(
				Date.now() + 60000,
				(Number(claims(value).exp) - 60) * 1000,
			),
		};
		return value;
	});
	pending = { fingerprint, result };
	try {
		return await result;
	} finally {
		if (pending?.result === result) pending = undefined;
	}
}
export async function originFetch(
	input: URL,
	init: RequestInit,
): Promise<Response> {
	serverOnly();
	try {
		const destination = new URL(input.href);
		init.signal?.throwIfAborted();
		const headers = new Headers(init.headers);
		headers.delete("X-Serverless-Authorization");
		const env = await environment();
		const mode = env.CINENEST_ORIGIN_AUTH_MODE;
		if (mode === undefined) {
			// Existing Node/local fixtures only. A Worker must explicitly opt into
			// WIF and can never silently use unauthenticated origin transport.
			if (
				"WebSocketPair" in globalThis ||
				env.CLOUDFLARE_ACCOUNT_ID ||
				env.CF_PAGES ||
				env.CINENEST_RUNTIME_TARGET === "serverless" || env.K_SERVICE !== undefined
			)
				throw failure();
			return await fetch(destination, {
				...init,
				headers: new Headers(init.headers).has("X-Serverless-Authorization")
					? headers
					: init.headers,
			});
		}
		if (mode !== "WIF" && mode !== "CLOUD_RUN") throw failure();
		const config = mode === "CLOUD_RUN" ? nativeConfiguration(env) : configuration(env);
		if (
			destination.origin !== config.origin ||
			destination.username ||
			destination.password ||
			destination.hash
		)
			throw failure();
		const idToken = await token(config);
		init.signal?.throwIfAborted();
		headers.set("X-Serverless-Authorization", `Bearer ${idToken}`);
		const response = await fetch(destination, {
			...init,
			headers,
			redirect: "manual",
			cache: "no-store",
			signal: init.signal
				? AbortSignal.any([init.signal, AbortSignal.timeout(10000)])
				: AbortSignal.timeout(10000),
		});
		if (response.status === 401 || response.status === 403) cached = undefined;
		// Never replay a possibly committed application request on auth failure.
		return response;
	} catch {
		cached = undefined;
		throw failure();
	}
}
export async function originMetadata(
	request: Request,
	realm: string,
	kind: "discovery" | "jwks",
): Promise<Response> {
	try {
		const env = await environment();
		if (
			env.CINENEST_ORIGIN_AUTH_MODE !== "WIF" ||
			realm !== env.CINENEST_FRONTEND_REALM ||
			!["customer", "staff"].includes(realm) ||
			request.method !== "GET"
		)
			return new Response(null, { status: 404 });
		const origin = httpsOrigin(env.CINENEST_PUBLIC_ORIGIN);
		const issuer = `${origin.origin}/_workload/${realm}`;
		const url = new URL(request.url);
		const path =
			kind === "discovery"
				? `${issuer}/.well-known/openid-configuration`
				: `${issuer}/jwks`;
		if (
			env.CINENEST_ORIGIN_ISSUER !== issuer ||
			url.href !== path ||
			(request.headers.get("host") !== null &&
				request.headers.get("host") !== origin.host)
		)
			return new Response(null, { status: 404 });
		const keys = publicKeys(env.CINENEST_ORIGIN_PUBLIC_JWKS);
		return Response.json(
			kind === "jwks"
				? { keys }
				: {
						issuer,
						jwks_uri: `${issuer}/jwks`,
						id_token_signing_alg_values_supported: ["RS256"],
						subject_types_supported: ["public"],
					},
			{
				headers: {
					"Cache-Control": "public, max-age=60",
					"X-Content-Type-Options": "nosniff",
				},
			},
		);
	} catch {
		return new Response(null, {
			status: 503,
			headers: { "Cache-Control": "no-store" },
		});
	}
}
