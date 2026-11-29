import { RoomRequestError } from "./rooms";
export const cinemaId = /^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/i;
export function cinemaPath(venue: string, booking: string, suffix = "") {
	if (
		!cinemaId.test(venue) ||
		!cinemaId.test(booking) ||
		![
			"",
			"guest-roster",
			"guest-admission",
			"guest-check-in",
			"guest-decisions",
			"session",
			"session/starts",
			"session/checkouts",
			"session/cleaning-handoff",
		].includes(suffix)
	)
		throw Error("Invalid cinema scope");
	return `/api/admin/venues/${venue}/bookings/${booking}${suffix ? "/" + suffix : ""}`;
}
export async function cinemaStaffCall(
	venue: string,
	booking: string,
	path: string,
	body?: Record<string, unknown>,
) {
	const base = cinemaPath(venue, booking),
		operations = `/api/admin/venues/${venue}/operations/cases`;
	if (
		!(
			path === base ||
			path.startsWith(base + "/") ||
			path === operations ||
			path.startsWith(operations + "/")
		) ||
		/[?#]/.test(path)
	)
		throw Error("Invalid cinema route");
	const headers = new Headers();
	if (body) {
		const response = await fetch(
			cinemaPath(venue, booking, "guest-decisions"),
			{ cache: "no-store", redirect: "error" },
		);
		if (!response.ok)
			throw new RoomRequestError(response.status, "Staff session unavailable");
		const csrf = await response.json();
		if (typeof csrf.token !== "string" || csrf.token.length > 1024)
			throw Error("Invalid CSRF response");
		headers.set("X-CSRF-TOKEN", csrf.token);
		headers.set("Content-Type", "application/json");
	}
	const response = await fetch(path, {
		method: body ? "POST" : "GET",
		headers,
		body: body ? JSON.stringify(body) : undefined,
		cache: "no-store",
		redirect: "error",
		signal: AbortSignal.timeout(20000),
	});
	if (!response.ok)
		throw new RoomRequestError(response.status, "Cinema request unavailable");
	return response.json();
}
export function cinemaBooking(value: unknown) {
	const b = value as {
		id: string;
		bookingId: string;
		venueId: string;
		roomId: string;
		state: string;
		revision: number;
		qualificationOnly: boolean;
		physicalReadiness: string;
		purchase: {
			packageName: string;
			sessionStart: string;
			sessionEnd: string;
			timezone: string;
			guests: number;
			amountMinor: string;
			currency: string;
		};
	};
	if (
		!b ||
		!cinemaId.test(b.id) ||
		b.id !== b.bookingId ||
		!cinemaId.test(b.venueId) ||
		!cinemaId.test(b.roomId) ||
		b.state !== "CONFIRMED" ||
		!Number.isSafeInteger(b.revision) ||
		b.revision < 1 ||
		typeof b.qualificationOnly !== "boolean" ||
		b.physicalReadiness !== "UNVERIFIED" ||
		!b.purchase ||
		typeof b.purchase.packageName !== "string" ||
		!/^\d+$/.test(b.purchase.amountMinor) ||
		!Number.isSafeInteger(b.purchase.guests) ||
		b.purchase.guests < 1 ||
		![b.purchase.sessionStart, b.purchase.sessionEnd].every(
			(x) => typeof x === "string" && Number.isFinite(Date.parse(x)),
		)
	)
		throw Error("Invalid confirmed booking");
	return b;
}
