import { RoomRequestError } from "./rooms";
export const bankReference =
	/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
export function trustedBankRoute(path: string, method: string) {
	const id =
		"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}";
	if (
		path === "/api/bank/trusted/requests" ||
		path === "/api/bank/trusted/csrf"
	)
		return method === "GET";
	if (new RegExp(`^/api/bank/trusted/venues/${id}/quotes/${id}$`).test(path))
		return method === "GET";
	if (new RegExp(`^/api/bank/trusted/venues/${id}/requests$`).test(path))
		return method === "POST";
	if (new RegExp(`^/api/bank/trusted/requests/${id}$`).test(path))
		return method === "GET";
	if (new RegExp(`^/api/bank/trusted/requests/${id}/claims$`).test(path))
		return method === "POST";
	const prefix = `/api/admin/venues/${id}/bank/trusted`;
	if (new RegExp(`^${prefix}/(requests|finance|csrf)$`).test(path))
		return method === "GET";
	if (new RegExp(`^${prefix}/requests/${id}$`).test(path))
		return method === "GET";
	if (new RegExp(`^${prefix}/requests/${id}/claims/${id}/receipt$`).test(path))
		return method === "GET";
	return (
		method === "POST" &&
		new RegExp(
			`^${prefix}/(credits|requests/${id}/(reviews|allocations)|credits/${id}/(events|refunds)|refunds/${id}/reviews)$`,
		).test(path)
	);
}
export type TrustedBankRequest = {
	requestId: string;
	venueId: string;
	revision: number;
	amountMinor: string;
	currency: string;
	allocatedMinor: string;
	outstandingMinor: string;
	claimStatus: string;
	allocationStatus: string;
	bookingStatus: string;
	bookingId: string | null;
	qualificationOnly: boolean;
	physicalReadiness: "UNVERIFIED";
	instructions?: string;
	claims: { claim_id: string }[];
};
export function validateTrustedBank(value: unknown): TrustedBankRequest {
	if (!value || typeof value !== "object")
		throw new Error("Invalid bank response");
	const r = value as Record<string, unknown>;
	if (
		!bankReference.test(String(r.requestId)) ||
		!bankReference.test(String(r.venueId)) ||
		!Number.isSafeInteger(r.revision) ||
		Number(r.revision) < 0 ||
		!["amountMinor", "allocatedMinor", "outstandingMinor"].every(
			(k) => typeof r[k] === "string" && /^[0-9]{1,18}$/.test(r[k] as string),
		) ||
		typeof r.currency !== "string" ||
		!/^[A-Z]{3}$/.test(r.currency) ||
		typeof r.qualificationOnly !== "boolean" ||
		r.physicalReadiness !== "UNVERIFIED" ||
		!["NOT_SUBMITTED", "SUBMITTED_NOT_BANK_CREDIT"].includes(
			String(r.claimStatus),
		) ||
		!["UNALLOCATED", "PARTIAL", "ALLOCATED"].includes(
			String(r.allocationStatus),
		) ||
		!["NOT_CONFIRMED", "CONFIRMED"].includes(String(r.bookingStatus)) ||
		!Array.isArray(r.claims) ||
		r.claims.length > 100 ||
		(r.bookingId !== null && !bankReference.test(String(r.bookingId))) ||
		(r.instructions !== undefined &&
			(typeof r.instructions !== "string" || r.instructions.length > 2000))
	)
		throw new Error("Invalid bank response");
	return r as TrustedBankRequest;
}
export async function trustedBankCall(
	path: string,
	command?: Record<string, unknown>,
) {
	if (!trustedBankRoute(path, command ? "POST" : "GET"))
		throw new Error("Unsupported bank route");
	const headers = new Headers();
	if (command) {
		const admin = path.match(
			/^\/api\/admin\/venues\/[0-9a-fA-F-]{36}\/bank\/trusted/,
		);
		const csrfPath = admin ? `${admin[0]}/csrf` : "/api/bank/trusted/csrf";
		const response = await fetch(csrfPath, {
			cache: "no-store",
			redirect: "error",
		});
		if (!response.ok)
			throw new RoomRequestError(response.status, "Bank session unavailable");
		const csrf = await response.json();
		if (typeof csrf.token !== "string" || csrf.token.length > 1024)
			throw new Error("Invalid bank CSRF response");
		headers.set("X-CSRF-TOKEN", csrf.token);
		headers.set("Content-Type", "application/json");
	}
	const response = await fetch(path, {
		method: command ? "POST" : "GET",
		headers,
		body: command ? JSON.stringify(command) : undefined,
		cache: "no-store",
		redirect: "error",
		signal: AbortSignal.timeout(20000),
	});
	if (!response.ok)
		throw new RoomRequestError(
			response.status,
			"Bank operation denied,changed or unavailable",
		);
	const text = await response.text();
	if (text.length > 262144) throw new Error("Bank response too large");
	return JSON.parse(text);
}
export function bankAmount(amount: string, currency: string) {
	if (!/^[0-9]{1,18}$/.test(amount)) throw new Error("Invalid amount");
	const n = BigInt(amount);
	return `${currency} ${n / 100n}.${(n % 100n).toString().padStart(2, "0")}`;
}
