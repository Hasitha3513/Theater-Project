import test from "node:test";
import assert from "node:assert/strict";
import {
	cinemaPath,
	cinemaBooking,
	cinemaStaffCall,
} from "../lib/booking-cinema-journey.ts";
import { bankRoute } from "../lib/bank-backend.ts";
import { operationalQuoteHold } from "../lib/commercial-quotes.ts";
const venue = "11111111-1111-4111-8111-111111111111",
	id = "22222222-2222-4222-8222-222222222222";
const value = {
	id,
	bookingId: id,
	venueId: venue,
	roomId: id,
	state: "CONFIRMED",
	revision: 1,
	qualificationOnly: true,
	physicalReadiness: "UNVERIFIED",
	purchase: {
		packageName: "SYNTHETIC_TEST_ONLY",
		sessionStart: "2030-01-01T00:00:00Z",
		sessionEnd: "2030-01-01T03:00:00Z",
		timezone: "Asia/Colombo",
		guests: 5,
		amountMinor: "330000",
		currency: "LKR",
	},
};
test("same confirmed booking retains qualification and physical boundary", () =>
	assert.equal(cinemaBooking(value).bookingId, id));
test("unfunded mismatched stale or fabricated ready booking rejected", () => {
	for (const change of [
		{ state: "PENDING" },
		{ bookingId: venue },
		{ revision: 0 },
		{ qualificationOnly: undefined },
		{ physicalReadiness: "READY" },
		{ purchase: { ...value.purchase, guests: 0 } },
	])
		assert.throws(() => cinemaBooking({ ...value, ...change }));
});
test("staff route rejects scope and path substitution", () => {
	assert.equal(
		cinemaPath(venue, id, "session/starts"),
		`/api/admin/venues/${venue}/bookings/${id}/session/starts`,
	);
	for (const suffix of [
		"../accounts",
		"session/starts?admin=1",
		"guest-decisions/extra",
	])
		assert.throws(() => cinemaPath(venue, id, suffix));
	assert.throws(() => cinemaPath("../admin", id));
});
test("proxy permits exact decision GET/POST only", () => {
	const p = cinemaPath(venue, id, "guest-decisions");
	assert.equal(bankRoute(p, "GET"), true);
	assert.equal(bankRoute(p, "POST"), true);
	assert.equal(bankRoute(p, "DELETE"), false);
	assert.equal(bankRoute(p + "/extra", "POST"), false);
});
test("customer provenance cannot substitute staff or another venue", () => {
	const h = {
		mode: "CUSTOMER",
		venueId: venue,
		packageId: id,
		packageVersionId: id,
		commercialQuotationPermitted: true,
		holdId: id,
		roomId: id,
	};
	assert.equal(operationalQuoteHold(h, venue)?.mode, "CUSTOMER");
	assert.equal(operationalQuoteHold({ ...h, mode: "ADMIN" }, venue), undefined);
	assert.equal(operationalQuoteHold(h, id), undefined);
});
test("staff command uses scoped same-realm CSRF without cookie injection", async () => {
	const original = globalThis.fetch,
		calls = [];
	try {
		globalThis.fetch = async (path, options) => {
			calls.push({ path, options });
			return new Response(
				JSON.stringify(
					calls.length === 1 ? { token: "fixture-csrf" } : { ok: true },
				),
				{ status: 200, headers: { "Content-Type": "application/json" } },
			);
		};
		assert.deepEqual(
			await cinemaStaffCall(
				venue,
				id,
				cinemaPath(venue, id, "guest-check-in"),
				{ commandKey: id },
			),
			{ ok: true },
		);
		assert.equal(calls[0].path, cinemaPath(venue, id, "guest-decisions"));
		assert.equal(calls[1].options.headers.get("X-CSRF-TOKEN"), "fixture-csrf");
		assert.equal(calls[1].options.headers.has("Cookie"), false);
		assert.equal(calls[1].options.redirect, "error");
	} finally {
		globalThis.fetch = original;
	}
});
test("CSRF denial prevents mutation", async () => {
	const original = globalThis.fetch;
	let calls = 0;
	try {
		globalThis.fetch = async () => {
			calls++;
			return new Response(null, { status: 403 });
		};
		await assert.rejects(
			cinemaStaffCall(venue, id, cinemaPath(venue, id, "session/starts"), {}),
		);
		assert.equal(calls, 1);
	} finally {
		globalThis.fetch = original;
	}
});
test("unrelated or query-bearing path fails before network", async () => {
	for (const p of [
		"/api/admin/accounts",
		cinemaPath(venue, id) + "?scope=all",
		`/api/admin/venues/${id}/operations/cases`,
	])
		await assert.rejects(cinemaStaffCall(venue, id, p, {}));
});

test("quotation forwarding never invents an empty query delimiter", async (t) => {
	const { forwardCustomerCommercialQuote } = await import(
		"../lib/room-backend.ts"
	);
	const previous = process.env.CINENEST_AUTH_ORIGIN;
	process.env.CINENEST_AUTH_ORIGIN = "http://127.0.0.1:49151";
	t.after(() => {
		if (previous === undefined) delete process.env.CINENEST_AUTH_ORIGIN;
		else process.env.CINENEST_AUTH_ORIGIN = previous;
	});
	const upstream = t.mock.method(globalThis, "fetch", async (url) => {
		assert.equal(url.href, "http://127.0.0.1:49151/api/commercial-quotes");
		return Response.json({ quoteId: id });
	});
	const result = await forwardCustomerCommercialQuote(
		new Request("http://localhost:48151/api/commercial-quotes", {
			method: "POST",
			headers: {
				origin: "http://localhost:48151",
				"x-csrf-token": "test-only",
				"content-type": "application/json",
			},
			body: "{}",
		}),
	);
	assert.equal(result.status, 200);
	assert.equal(upstream.mock.callCount(), 1);
});

test("cinema diagnostics retain only structural flags and allowlisted error kinds", async () => {
	const { cinemaRosterDiagnostics, cinemaClientError } = await import(
		"./booking-cinema-journey-e2e.mjs"
	);
	const raw = {
		bookingId: id,
		bookingRevision: 1,
		revision: 4,
		initialized: true,
		remaining: 0,
		entries: [{ id, label: "PRIVATE_LABEL" }],
		permittedActions: [],
		token: "PRIVATE_TOKEN",
		password: "PRIVATE_PASSWORD",
	};
	const projection = cinemaRosterDiagnostics(raw, id);
	assert.ok(Object.values(projection).every((v) => v === true));
	assert.doesNotMatch(JSON.stringify(projection), /PRIVATE|token|password/);
	assert.equal(
		cinemaRosterDiagnostics({ ...raw, entries: [{ id: "bad", label: 1 }] }, id)
			.entryIds,
		false,
	);
	assert.equal(
		cinemaClientError(new Error("PRIVATE_TOKEN")),
		"OTHER_CLIENT_ERROR",
	);
	assert.equal(cinemaClientError(new TypeError("PRIVATE_TOKEN")), "TypeError");
});

test("guest selection has an exact separate label independent of option text", async () => {
	const React = (await import("react")).default;
	const { renderToStaticMarkup } = await import("react-dom/server");
	const { CinemaGuestSelector } = await import(
		"../components/booking-cinema-journey.tsx"
	);
	const html = renderToStaticMarkup(
		React.createElement(CinemaGuestSelector, {
			booking: id,
			entries: [
				{ id, label: "BOOKER", kind: "BOOKER" },
				{ id: venue, label: "SYNTHETIC-1", kind: "COMPANION" },
			],
			value: "",
			onChange: () => {},
		}),
	);
	assert.match(
		html,
		new RegExp(`<label for="cinema-guest-${id}">Guest</label>`),
	);
	assert.match(html, new RegExp(`<select[^>]*id="cinema-guest-${id}"`));
	assert.match(html, /SYNTHETIC-1/);
	assert.equal(html.match(/<label[^>]*>(.*?)<\/label>/)[1], "Guest");
});
