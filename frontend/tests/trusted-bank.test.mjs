import test from "node:test";
import assert from "node:assert/strict";
import {
	trustedBankRoute,
	validateTrustedBank,
	bankAmount,
} from "../lib/trusted-bank.ts";
const id = "12345678-1234-1234-1234-123456789abc",
	prefix = `/api/admin/venues/${id}/bank/trusted`;
test("exact customer and staff routes admit only supported methods", () => {
	for (const [p, m] of [
		["/api/bank/trusted/requests", "GET"],
		[`/api/bank/trusted/venues/${id}/requests`, "POST"],
		[`${prefix}/requests/${id}/reviews`, "POST"],
		[`${prefix}/requests/${id}/allocations`, "POST"],
		[`${prefix}/credits/${id}/refunds`, "POST"],
		[`${prefix}/refunds/${id}/reviews`, "POST"],
	])
		assert.equal(trustedBankRoute(p, m), true);
});
test("arbitrary upstream URLs,traversal and unsupported financial actions are refused", () => {
	for (const p of [
		"https://evil.invalid/",
		`${prefix}/../secrets`,
		`${prefix}/credits/${id}/payouts`,
		`${prefix}/roles`,
		`${prefix}/requests/${id}/allocations/extra`,
	])
		for (const m of ["GET", "POST"])
			assert.equal(trustedBankRoute(p, m), false);
	assert.equal(trustedBankRoute(`${prefix}/credits`, "GET"), false);
	assert.equal(trustedBankRoute("/api/bank/trusted/requests", "DELETE"), false);
});
const row = {
	requestId: id,
	venueId: id,
	revision: 0,
	amountMinor: "250000",
	currency: "LKR",
	allocatedMinor: "0",
	outstandingMinor: "250000",
	claimStatus: "SUBMITTED_NOT_BANK_CREDIT",
	allocationStatus: "UNALLOCATED",
	bookingStatus: "NOT_CONFIRMED",
	bookingId: null,
	qualificationOnly: true,
	physicalReadiness: "UNVERIFIED",
	claims: [],
};
test("claim-only response remains explicitly unallocated and unconfirmed", () => {
	assert.equal(validateTrustedBank(row).bookingStatus, "NOT_CONFIRMED");
	assert.equal(validateTrustedBank(row).qualificationOnly, true);
});
test("unsafe monetary,scope,state and physical-readiness values are refused", () => {
	for (const delta of [
		{ amountMinor: 250000 },
		{ amountMinor: "1e6" },
		{ revision: -1 },
		{ venueId: "bad" },
		{ qualificationOnly: "false" },
		{ physicalReadiness: "CERTIFIED" },
		{ bookingId: "bad" },
		{ claimStatus: "VERIFIED_FUNDS" },
		{ allocationStatus: "PAID" },
	])
		assert.throws(() => validateTrustedBank({ ...row, ...delta }));
});
test("minor-unit formatting preserves exact large integer amounts", () => {
	assert.equal(bankAmount("250000", "LKR"), "LKR 2500.00");
	assert.equal(
		bankAmount("999999999999999999", "LKR"),
		"LKR 9999999999999999.99",
	);
	assert.throws(() => bankAmount("1.5", "LKR"));
});

import { sanitizedBankBrowserFailure } from "./trusted-bank-e2e.mjs";
test("staff browser diagnostics never retain URLs, tokens or exception text", () => {
	const message =
		"page.goto: net::ERR_TOO_MANY_REDIRECTS https://local.invalid/callback?code=PRIVATE_CODE&state=PRIVATE_STATE";
	assert.deepEqual(sanitizedBankBrowserFailure(new Error(message)), {
		category: "NETWORK",
		networkCode: "ERR_TOO_MANY_REDIRECTS",
	});
	assert.equal(
		JSON.stringify(sanitizedBankBrowserFailure(new Error(message))).includes(
			"PRIVATE",
		),
		false,
	);
	assert.deepEqual(
		sanitizedBankBrowserFailure({ name: "TimeoutError", message: "secret" }),
		{ category: "TIMEOUT", networkCode: null },
	);
	assert.deepEqual(
		sanitizedBankBrowserFailure({ code: "ERR_ASSERTION", message: "secret" }),
		{ category: "ASSERTION", networkCode: null },
	);
});

import { verifyStaffOAuthCompletion } from "./trusted-bank-e2e.mjs";
test("204 staff navigation requires observed exact callback and rejects authentication or unrelated errors", () => {
	const origin = "https://127.0.0.1:12345",
		valid = {
			origin,
			path: "/login/oauth2/code/cinenest",
			status: 204,
			navigationFailure: { category: "NETWORK", networkCode: "ERR_ABORTED" },
		};
	assert.deepEqual(verifyStaffOAuthCompletion(valid, origin), {
		callbackStatus: 204,
		navigationAbortObserved: true,
	});
	for (const change of [
		{ status: 403 },
		{ status: 401 },
		{ status: 200 },
		{ origin: "https://wrong.invalid" },
		{ path: "/login" },
		{
			navigationFailure: {
				category: "NETWORK",
				networkCode: "ERR_CONNECTION_REFUSED",
			},
		},
		{ navigationFailure: { category: "TIMEOUT", networkCode: null } },
	])
		assert.throws(() =>
			verifyStaffOAuthCompletion({ ...valid, ...change }, origin),
		);
});
