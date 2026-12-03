import test, { before, beforeEach, afterEach } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { originFetch, originMetadata } from "../lib/serverless-origin.ts";
import { forwardSession } from "../lib/backend.ts";
const savedFetch = globalThis.fetch,
	savedEnv = { ...process.env };
let pair, privateKey, publicKey, calls, scenario, changes;
const enc = (v) => Buffer.from(JSON.stringify(v)).toString("base64url");
const dec = (v) => JSON.parse(Buffer.from(v, "base64url"));
const sa = (r) =>
	`cn-edge-${r}-invoker@project-f903a5f6-f535-4016-aae.iam.gserviceaccount.com`;
const target = () =>
	new URL(`${process.env.CINENEST_AUTH_ORIGIN}/api/accounts/me`);
const init = () => ({
	method: "GET",
	headers: {
		Authorization: "Bearer user",
		Cookie: "CINENEST_SESSION=test",
		"X-CSRF-TOKEN": "csrf",
		"X-Serverless-Authorization": "spoof",
	},
});
function configure(r = "customer") {
	Object.assign(process.env, {
		CINENEST_FRONTEND_REALM: r,
		CINENEST_ORIGIN_AUTH_MODE: "WIF",
		CINENEST_PUBLIC_ORIGIN: `https://${r}.example.test`,
		CINENEST_ORIGIN_ISSUER: `https://${r}.example.test/_workload/${r}`,
		CINENEST_AUTH_ORIGIN: `https://${r}-backend.run.app`,
		CINENEST_ORIGIN_AUDIENCE: `https://${r}-backend.run.app`,
		CINENEST_ORIGIN_PROJECT_NUMBER: "980464067041",
		CINENEST_ORIGIN_PROVIDER: `//iam.googleapis.com/projects/980464067041/locations/global/workloadIdentityPools/cinenest-edge/providers/${r}`,
		CINENEST_ORIGIN_SUBJECT: `cinenest-edge-${r}`,
		CINENEST_ORIGIN_INVOKER: sa(r),
		CINENEST_ORIGIN_KEY_ID: crypto.randomUUID(),
		CINENEST_ORIGIN_SIGNING_JWK: JSON.stringify(privateKey),
	});
	process.env.CINENEST_ORIGIN_PUBLIC_JWKS = JSON.stringify({
		keys: [
			{
				...publicKey,
				kid: process.env.CINENEST_ORIGIN_KEY_ID,
				alg: "RS256",
				use: "sig",
			},
		],
	});
}
before(async () => {
	pair = await crypto.subtle.generateKey(
		{
			name: "RSASSA-PKCS1-v1_5",
			hash: "SHA-256",
			modulusLength: 2048,
			publicExponent: new Uint8Array([1, 0, 1]),
		},
		true,
		["sign", "verify"],
	);
	privateKey = await crypto.subtle.exportKey("jwk", pair.privateKey);
	publicKey = await crypto.subtle.exportKey("jwk", pair.publicKey);
	delete publicKey.ext;
	delete publicKey.key_ops;
});
beforeEach(() => {
	for (const k of Object.keys(process.env))
		if (k.startsWith("CINENEST_")) delete process.env[k];
	configure();
	calls = [];
	scenario = "ok";
	changes = {};
	globalThis.fetch = async (input, options = {}) => {
		const url = String(input);
		calls.push({ url, options });
		if (url === "https://sts.googleapis.com/v1/token") {
			if (scenario === "timeout")
				throw new DOMException("private secret", "TimeoutError");
			if (scenario === "sts-denied")
				return Response.json({ secret: "private" }, { status: 403 });
			if (scenario === "oversize") return new Response("x".repeat(32769));
			return Response.json({
				access_token:
					scenario === "opaque-token" ? "opaque+/token==" : "federated-access",
				token_type: "Bearer",
				issued_token_type:
					scenario === "wrong-type"
						? "id_token"
						: "urn:ietf:params:oauth:token-type:access_token",
				expires_in: 3600,
			});
		}
		if (url.startsWith("https://iamcredentials.googleapis.com/")) {
			if (scenario === "iam-denied")
				return Response.json({ secret: "private" }, { status: 403 });
			const now = Math.floor(Date.now() / 1000);
			return Response.json({
				token: `${enc({ alg: "RS256", kid: "google-test" })}.${enc({ iss: "https://accounts.google.com", sub: "123456789", aud: process.env.CINENEST_AUTH_ORIGIN, email: sa(process.env.CINENEST_FRONTEND_REALM), email_verified: true, iat: now, exp: now + 3600, ...changes })}.signature`,
			});
		}
		return scenario === "origin-denied"
			? new Response(null, { status: 401 })
			: Response.json({ accountId: "account", eligibility: "UNVERIFIED" });
	};
});
afterEach(() => {
	globalThis.fetch = savedFetch;
	delete globalThis[Symbol.for("__cloudflare-context__")];
	delete globalThis.WebSocketPair;
	for (const k of Object.keys(process.env))
		if (k.startsWith("CINENEST_")) delete process.env[k];
	for (const [k, v] of Object.entries(savedEnv))
		if (k.startsWith("CINENEST_")) process.env[k] = v;
});
test("RS256 assertion, STS, impersonation and Run preserve user credentials independently", async () => {
	assert.equal((await originFetch(target(), init())).status, 200);
	assert.equal(calls.length, 3);
	const [sts, iam, origin] = calls,
		b = JSON.parse(sts.options.body);
	assert.equal(new Headers(sts.options.headers).get("authorization"), null);
	assert.equal(b.audience, process.env.CINENEST_ORIGIN_PROVIDER);
	assert.equal(
		b.requestedTokenType,
		"urn:ietf:params:oauth:token-type:access_token",
	);
	assert.equal(b.subjectTokenType, "urn:ietf:params:oauth:token-type:jwt");
	assert.equal(b.grantType, "urn:ietf:params:oauth:grant-type:token-exchange");
	assert.equal(b.scope, "https://www.googleapis.com/auth/cloud-platform");
	const [h, p, s] = b.subjectToken.split("."),
		c = dec(p);
	assert.equal(dec(h).alg, "RS256");
	assert.equal(c.iss, process.env.CINENEST_ORIGIN_ISSUER);
	assert.equal(c.aud, `https:${b.audience}`);
	assert.equal(c.sub, "cinenest-edge-customer");
	assert.equal(c.realm, "customer");
	assert.equal(c.exp - c.iat, 120);
	assert.ok(
		await crypto.subtle.verify(
			"RSASSA-PKCS1-v1_5",
			pair.publicKey,
			Buffer.from(s, "base64url"),
			Buffer.from(`${h}.${p}`),
		),
	);
	assert.equal(
		iam.url,
		`https://iamcredentials.googleapis.com/v1/projects/-/serviceAccounts/${sa("customer")}:generateIdToken`,
	);
	assert.deepEqual(JSON.parse(iam.options.body), {
		audience: process.env.CINENEST_AUTH_ORIGIN,
		includeEmail: true,
	});
	assert.equal(
		new Headers(iam.options.headers).get("authorization"),
		"Bearer federated-access",
	);
	for (const [k, v] of Object.entries({
		authorization: "Bearer user",
		cookie: "CINENEST_SESSION=test",
		"x-csrf-token": "csrf",
	}))
		assert.equal(origin.options.headers.get(k), v);
	assert.match(
		origin.options.headers.get("x-serverless-authorization"),
		/^Bearer ey/,
	);
	assert.equal(origin.options.redirect, "manual");
});
test("staff uses independent issuer/provider/subject/service account", async () => {
	configure("staff");
	await originFetch(target(), init());
	const c = dec(JSON.parse(calls[0].options.body).subjectToken.split(".")[1]);
	assert.equal(c.realm, "staff");
	assert.equal(c.sub, "cinenest-edge-staff");
	assert.ok(calls[1].url.includes(sa("staff")));
});
for (const [name, key, value] of [
	["wrong issuer", "CINENEST_ORIGIN_ISSUER", "https://attacker.test"],
	[
		"cross-realm provider",
		"CINENEST_ORIGIN_PROVIDER",
		"//iam.googleapis.com/projects/980464067041/locations/global/workloadIdentityPools/cinenest-edge/providers/staff",
	],
	["wrong subject", "CINENEST_ORIGIN_SUBJECT", "cinenest-edge-staff"],
	["cross-realm SA", "CINENEST_ORIGIN_INVOKER", sa("staff")],
	["wrong audience", "CINENEST_ORIGIN_AUDIENCE", "https://attacker.run.app"],
	["invalid realm", "CINENEST_FRONTEND_REALM", "admin"],
	["disabled", "CINENEST_ORIGIN_AUTH_MODE", "DISABLED"],
	["unknown kid", "CINENEST_ORIGIN_KEY_ID", "absent"],
	[
		"private JWKS",
		"CINENEST_ORIGIN_PUBLIC_JWKS",
		JSON.stringify({ keys: [{ kty: "RSA", d: "private" }] }),
	],
	["bad project", "CINENEST_ORIGIN_PROJECT_NUMBER", "project-id"],
])
	test(`${name} denied before network`, async () => {
		process.env[key] = value;
		await assert.rejects(
			originFetch(target(), init()),
			/^Error: origin_auth_unavailable$/,
		);
		assert.equal(calls.length, 0);
	});
test("unapproved target rejected before network", async () => {
	await assert.rejects(
		originFetch(new URL("https://attacker.run.app/api"), init()),
	);
	assert.equal(calls.length, 0);
});
for (const kind of [
	"sts-denied",
	"iam-denied",
	"timeout",
	"oversize",
	"wrong-type",
])
	test(`${kind} sanitized and no origin call`, async () => {
		scenario = kind;
		await assert.rejects(
			originFetch(target(), init()),
			/^Error: origin_auth_unavailable$/,
		);
		assert.ok(
			calls.every(
				(c) =>
					c.url.startsWith("https://sts.") ||
					c.url.startsWith("https://iamcredentials."),
			),
		);
	});
for (const [name, c] of [
	["expired", { exp: 1 }],
	["future", { iat: Math.floor(Date.now() / 1000) + 300 }],
	["wrong audience", { aud: "https://staff-backend.run.app" }],
	["wrong email", { email: sa("staff") }],
	["unverified email", { email_verified: false }],
	["wrong issuer", { iss: "https://attacker.test" }],
])
	test(`Google payload sanity denies ${name}`, async () => {
		changes = c;
		await assert.rejects(originFetch(target(), init()));
		assert.equal(calls.length, 2);
	});
test("coalesces exchange, retains separate application requests", async () => {
	await Promise.all([
		originFetch(target(), init()),
		originFetch(target(), init()),
	]);
	assert.equal(calls.filter((c) => c.url.includes("sts.googleapis")).length, 1);
	assert.equal(calls.length, 4);
	await originFetch(target(), init());
	assert.equal(calls.length, 5);
});
test("key rotation invalidates cache", async () => {
	await originFetch(target(), init());
	configure();
	await originFetch(target(), init());
	assert.equal(calls.filter((c) => c.url.includes("sts.googleapis")).length, 2);
});
test("auth denial never replays request; invalidates future cache", async () => {
	scenario = "origin-denied";
	assert.equal((await originFetch(target(), init())).status, 401);
	assert.equal(calls.length, 3);
	scenario = "ok";
	await originFetch(target(), init());
	assert.equal(calls.length, 6);
});
test("caller cancellation retained and redirects never followed", async () => {
	const c = new AbortController();
	await originFetch(target(), {
		...init(),
		signal: c.signal,
		redirect: "follow",
	});
	assert.equal(calls.at(-1).options.redirect, "manual");
	c.abort();
	assert.equal(calls.at(-1).options.signal.aborted, true);
});
test("public JWKS contains no private members", async () => {
	const r = await originMetadata(
		new Request("https://customer.example.test/_workload/customer/jwks"),
		"customer",
		"jwks",
	);
	assert.equal(r.status, 200);
	const b = await r.json();
	assert.ok(b.keys.every((k) => !("d" in k) && !("p" in k)));
	assert.equal(calls.length, 0);
});
test("discovery binds issuer and public JWKS", async () => {
	const r = await originMetadata(
		new Request(
			"https://customer.example.test/_workload/customer/.well-known/openid-configuration",
		),
		"customer",
		"discovery",
	);
	assert.equal(r.status, 200);
	const b = await r.json();
	assert.equal(b.issuer, process.env.CINENEST_ORIGIN_ISSUER);
	assert.equal(b.jwks_uri, `${b.issuer}/jwks`);
});
for (const u of [
	"https://attacker.test/_workload/customer/jwks",
	"https://customer.example.test/_workload/customer/jwks?x=1",
	"https://customer.example.test/_workload/staff/jwks",
])
	test(`metadata rejects drift ${u}`, async () => {
		assert.equal(
			(
				await originMetadata(
					new Request(u),
					u.includes("/staff/") ? "staff" : "customer",
					"jwks",
				)
			).status,
			404,
		);
	});
test("metadata denies private key fields", async () => {
	const k = JSON.parse(process.env.CINENEST_ORIGIN_PUBLIC_JWKS).keys[0];
	k.d = "secret";
	process.env.CINENEST_ORIGIN_PUBLIC_JWKS = JSON.stringify({ keys: [k] });
	assert.equal(
		(
			await originMetadata(
				new Request("https://customer.example.test/_workload/customer/jwks"),
				"customer",
				"jwks",
			)
		).status,
		503,
	);
});
test("local transport preserves compatibility and removes spoofed origin credential", async () => {
	delete process.env.CINENEST_ORIGIN_AUTH_MODE;
	await originFetch(new URL("http://127.0.0.1:8081/health"), init());
	assert.equal(calls.length, 1);
	assert.equal(
		calls[0].options.headers.get("x-serverless-authorization"),
		null,
	);
});
test("serverless cannot silently fall back to unauthenticated fetch", async () => {
	delete process.env.CINENEST_ORIGIN_AUTH_MODE;
	process.env.CINENEST_RUNTIME_TARGET = "serverless";
	await assert.rejects(originFetch(target(), init()));
	assert.equal(calls.length, 0);
});
test("session adapter retains shaping over origin auth transport", async () => {
	const r = await forwardSession(
		new Request("https://customer.example.test/api/accounts/me", {
			headers: { Cookie: "CINENEST_SESSION=test" },
		}),
		"/api/accounts/me",
	);
	assert.equal(r.status, 200);
	assert.deepEqual(await r.json(), {
		accountId: "account",
		eligibility: "UNVERIFIED",
	});
	assert.equal(calls.length, 3);
});
test("all18 adapters use shared transport", () => {
	for (const name of [
		"admin",
		"backend",
		"bank",
		"booking-cancellation",
		"booking-confirmations",
		"calendar",
		"customer-profile",
		"extension-preview",
		"extension-reservation",
		"facebook-sso",
		"google-sso",
		"maintenance-impact",
		"managed-grants",
		"manual-auth",
		"popular-slots",
		"room",
		"staff-oidc",
		"verification",
	]) {
		const p = name === "backend" ? "backend.ts" : `${name}-backend.ts`,
			s = readFileSync(new URL(`../lib/${p}`, import.meta.url), "utf8");
		assert.match(s, /import \{ originFetch \}/);
		assert.doesNotMatch(s, /\bfetch\(/);
	}
});
test("escaped metadata folders survive actual pinned Next discovery", async () => {
	const { collectAppFiles } = await import(
		"next/dist/build/route-discovery.js"
	);
	const { createValidFileMatcher } = await import(
		"next/dist/server/lib/find-page-file.js"
	);
	const path = fileURLToPath(new URL("../app", import.meta.url));
	const result = await collectAppFiles(
		path,
		createValidFileMatcher(["ts", "tsx", "js", "jsx"], path),
	);
	assert.ok(
		result.appPaths.some(
			(p) => p.includes("%5Fworkload") && p.includes("jwks"),
		),
	);
	assert.ok(
		result.appPaths.some(
			(p) => p.includes("%5Fworkload") && p.includes("openid-configuration"),
		),
	);
});
test("cache expires after60seconds even if Google token remains valid", async () => {
	const saved = Date.now;
	await originFetch(target(), init());
	try {
		Date.now = () => saved() + 61000;
		await originFetch(target(), init());
		assert.equal(
			calls.filter((c) => c.url.includes("sts.googleapis")).length,
			2,
		);
	} finally {
		Date.now = saved;
	}
});
test("canceled caller never starts token exchange or origin request", async () => {
	const c = new AbortController();
	c.abort();
	await assert.rejects(originFetch(target(), { ...init(), signal: c.signal }));
	assert.equal(calls.length, 0);
});
test("two-key public rotation metadata has bounded unique key ids", async () => {
	const k = JSON.parse(process.env.CINENEST_ORIGIN_PUBLIC_JWKS).keys[0];
	process.env.CINENEST_ORIGIN_PUBLIC_JWKS = JSON.stringify({
		keys: [k, { ...k, kid: "next" }],
	});
	assert.equal(
		(
			await originMetadata(
				new Request("https://customer.example.test/_workload/customer/jwks"),
				"customer",
				"jwks",
			)
		).status,
		200,
	);
	process.env.CINENEST_ORIGIN_PUBLIC_JWKS = JSON.stringify({ keys: [k, k] });
	assert.equal(
		(
			await originMetadata(
				new Request("https://customer.example.test/_workload/customer/jwks"),
				"customer",
				"jwks",
			)
		).status,
		503,
	);
});
test("private/public key mismatch cannot issue an assertion", async () => {
	const k = JSON.parse(process.env.CINENEST_ORIGIN_SIGNING_JWK);
	k.n = "A" + k.n.slice(1);
	process.env.CINENEST_ORIGIN_SIGNING_JWK = JSON.stringify(k);
	await assert.rejects(originFetch(target(), init()));
	assert.equal(calls.length, 0);
});
test("actual OpenNext binding lookup overrides process configuration and cannot downgrade", async () => {
	globalThis[Symbol.for("__cloudflare-context__")] = {
		env: { CINENEST_ORIGIN_AUTH_MODE: "DISABLED" },
	};
	await assert.rejects(originFetch(target(), init()));
	assert.equal(calls.length, 0);
});
test("Worker context with absent WIF fails closed instead of Node fallback", async () => {
	delete process.env.CINENEST_ORIGIN_AUTH_MODE;
	globalThis[Symbol.for("__cloudflare-context__")] = { env: {} };
	await assert.rejects(originFetch(target(), init()));
	assert.equal(calls.length, 0);
});

test("Worker global cannot fall back if adapter context is unavailable", async () => {
	delete process.env.CINENEST_ORIGIN_AUTH_MODE;
	globalThis.WebSocketPair = class {};
	await assert.rejects(originFetch(target(), init()));
	assert.equal(calls.length, 0);
});

test("STS opaque bearer supports RFC6750 alphabet without interpreting it as an ID token", async () => {
	scenario = "opaque-token";
	await originFetch(target(), init());
	assert.equal(
		new Headers(calls[1].options.headers).get("authorization"),
		"Bearer opaque+/token==",
	);
	assert.notEqual(
		calls[2].options.headers.get("x-serverless-authorization"),
		"Bearer opaque+/token==",
	);
});

test("pinned regional Run service host is accepted without broadening the target", async () => {
	process.env.CINENEST_AUTH_ORIGIN =
		"https://customer-backend-abc-ue.a.run.app";
	process.env.CINENEST_ORIGIN_AUDIENCE = process.env.CINENEST_AUTH_ORIGIN;
	assert.equal((await originFetch(target(), init())).status, 200);
	assert.equal(
		JSON.parse(calls[1].options.body).audience,
		process.env.CINENEST_ORIGIN_AUDIENCE,
	);
	await assert.rejects(
		originFetch(new URL("https://other-abc-ue.a.run.app/api"), init()),
	);
});
test("padded weak RSA material is rejected before a credential exchange", async () => {
	const weak = await crypto.subtle.generateKey(
		{
			name: "RSASSA-PKCS1-v1_5",
			hash: "SHA-256",
			modulusLength: 1024,
			publicExponent: new Uint8Array([1, 0, 1]),
		},
		true,
		["sign", "verify"],
	);
	const priv = await crypto.subtle.exportKey("jwk", weak.privateKey);
	const pub = await crypto.subtle.exportKey("jwk", weak.publicKey);
	const padded = Buffer.concat([
		Buffer.alloc(128),
		Buffer.from(pub.n, "base64url"),
	]).toString("base64url");
	priv.n = padded;
	pub.n = padded;
	delete pub.key_ops;
	delete pub.ext;
	process.env.CINENEST_ORIGIN_SIGNING_JWK = JSON.stringify(priv);
	process.env.CINENEST_ORIGIN_PUBLIC_JWKS = JSON.stringify({
		keys: [
			{
				...pub,
				kid: process.env.CINENEST_ORIGIN_KEY_ID,
				alg: "RS256",
				use: "sig",
			},
		],
	});
	await assert.rejects(originFetch(target(), init()));
	assert.equal(calls.length, 0);
});

// Native Cloud Run uses the assigned frontend identity; no WIF or application bypass.
function native(realm = "customer", options = {}) {
	for (const name of Object.keys(process.env)) if (name.startsWith("CINENEST_") || name.startsWith("K_")) delete process.env[name];
	Object.assign(process.env, {
		CINENEST_FRONTEND_REALM: realm, CINENEST_ORIGIN_AUTH_MODE: "CLOUD_RUN",
		K_SERVICE: `cinenest-${realm}-frontend-qualification`, K_REVISION: crypto.randomUUID(),
		CINENEST_AUTH_ORIGIN: `https://cinenest-${realm}-serverless-qualification-980464067041.us-east1.run.app`,
		CINENEST_ORIGIN_AUDIENCE: `https://cinenest-${realm}-serverless-qualification-980464067041.us-east1.run.app`,
		CINENEST_ORIGIN_INVOKER: `cn-run-${realm}-frontend@project-f903a5f6-f535-4016-aae.iam.gserviceaccount.com`,
	});
	calls = [];
	globalThis.fetch = async (input, settings = {}) => {
		calls.push({ url: String(input), options: settings });
		if (String(input).startsWith("http://metadata.google.internal/")) {
			if (options.error) throw Error("SECRET-METADATA-ERROR");
			const now = Math.floor(Date.now() / 1000);
			const value = `${enc({ alg: "RS256", kid: "google" })}.${enc({
				iss: "https://accounts.google.com", sub: "123456789", aud: process.env.CINENEST_ORIGIN_AUDIENCE,
				email: process.env.CINENEST_ORIGIN_INVOKER, email_verified: true,
				iat: now - 300, exp: now + 3000, ...options.claims,
			})}.signature`;
			return new Response(options.body ?? value, { status: options.status ?? 200,
				headers: options.noFlavor ? {} : { "Metadata-Flavor": "Google" } });
		}
		return new Response("ok", { status: options.originStatus ?? 200 });
	};
}
afterEach(() => {
	for (const name of ["K_SERVICE", "K_REVISION"]) {
		if (savedEnv[name] === undefined) delete process.env[name]; else process.env[name] = savedEnv[name];
	}
	delete globalThis.window;
});
for (const realm of ["customer", "staff"]) test(`native ${realm}: exact metadata identity and independent user authorization`, async () => {
	native(realm);
	assert.equal((await originFetch(target(), init())).status, 200);
	assert.equal(calls.length, 2);
	const meta = new URL(calls[0].url);
	assert.equal(meta.origin, "http://metadata.google.internal");
	assert.equal(meta.pathname, "/computeMetadata/v1/instance/service-accounts/default/identity");
	assert.equal(meta.searchParams.get("audience"), process.env.CINENEST_AUTH_ORIGIN);
	assert.equal(meta.searchParams.get("format"), "full");
	assert.deepEqual(calls[0].options.headers, { "Metadata-Flavor": "Google" });
	assert.equal(calls[0].options.redirect, "error");
	assert.equal(calls[0].options.cache, "no-store");
	assert.equal(calls[1].options.headers.get("Authorization"), "Bearer user");
	assert.equal(calls[1].options.headers.get("Cookie"), "CINENEST_SESSION=test");
	assert.equal(calls[1].options.headers.get("X-CSRF-TOKEN"), "csrf");
	assert.match(calls[1].options.headers.get("X-Serverless-Authorization"), /^Bearer ey/);
	assert.equal(calls.some(c => /sts.googleapis|iamcredentials.googleapis/.test(c.url)), false);
});
for (const [label, patch] of [
	["audience", { CINENEST_ORIGIN_AUDIENCE: "https://attacker.run.app" }],
	["http", { CINENEST_AUTH_ORIGIN: "http://cinenest-customer-serverless-qualification-x.run.app" }],
	["userinfo", { CINENEST_AUTH_ORIGIN: "https://user@cinenest-customer-serverless-qualification-x.run.app" }],
	["path", { CINENEST_AUTH_ORIGIN: "https://cinenest-customer-serverless-qualification-x.run.app/path" }],
	["realm", { CINENEST_FRONTEND_REALM: "staff" }],
	["identity", { CINENEST_ORIGIN_INVOKER: sa("customer") }],
	["service", { K_SERVICE: "cinenest-staff-frontend-qualification" }],
	["revision", { K_REVISION: "" }],
	["metadata override", { CINENEST_AUTH_ORIGIN: "http://169.254.169.254" }],
	["noncanonical URL", { CINENEST_AUTH_ORIGIN: " https://cinenest-customer-serverless-qualification-980464067041.us-east1.run.app" }],
	["Worker context", { CINENEST_RUNTIME_TARGET: "serverless" }],
	["staff adapter drift", { CINENEST_BANK_STAFF_ORIGIN: "https://attacker.run.app" }],
]) test(`native denies ${label} before metadata`, async () => {
	native(); Object.assign(process.env, patch);
	await assert.rejects(originFetch(target(), init()), { message: "origin_auth_unavailable" });
	assert.equal(calls.length, 0);
});
for (const [label, claims] of [
	["expired", { exp: 1 }], ["wrong audience", { aud: "https://attacker.run.app" }],
	["cross-realm identity", { email: "cn-run-staff-frontend@project-f903a5f6-f535-4016-aae.iam.gserviceaccount.com" }],
	["unverified", { email_verified: false }], ["issuer", { iss: "https://attacker.test" }],
	["future", { iat: 9999999999 }], ["subject", { sub: "not-google-id" }],
]) test(`native token sanity rejects ${label}; no origin request`, async () => {
	native("customer", { claims });
	await assert.rejects(originFetch(target(), init()), { message: "origin_auth_unavailable" });
	assert.equal(calls.length, 1);
});
for (const [label, options] of [
	["redirect", { status: 302 }], ["error", { error: true }], ["denied", { status: 403 }], ["flavor", { noFlavor: true }],
	["oversize", { body: "x".repeat(16385) }], ["malformed", { body: "not-a-jwt" }],
]) test(`native metadata ${label} fails closed with sanitized message`, async () => {
	native("customer", options);
	await assert.rejects(originFetch(target(), init()), { message: "origin_auth_unavailable" });
	assert.equal(calls.length, 1);
});
test("native origin mismatch cannot send a token to a different host", async () => {
	native(); await assert.rejects(originFetch(new URL("https://attacker.run.app/private"), init()));
	assert.equal(calls.length, 0);
});
test("native coalesces metadata and never replays denied application writes", async () => {
	native("customer", { originStatus: 403 });
	const transport = globalThis.fetch;
	globalThis.fetch = async (url, options) => {
		if (String(url).startsWith("http://metadata.google.internal/")) await new Promise(resolve => setTimeout(resolve, 20));
		return transport(url, options);
	};
	await Promise.all([originFetch(target(), { ...init(), method: "POST" }), originFetch(target(), init())]);
	assert.equal(calls.filter(c => c.url.startsWith("http://metadata.google.internal/")).length, 1);
	assert.equal(calls.filter(c => c.url.startsWith("https://")).length, 2);
	await originFetch(target(), init()); assert.equal(calls.length, 5);
});
test("native disabled mode on Cloud Run cannot fall back to unauthenticated origin", async () => {
	native(); delete process.env.CINENEST_ORIGIN_AUTH_MODE;
	await assert.rejects(originFetch(target(), init())); assert.equal(calls.length, 0);
});
test("native retains cancellation before credential acquisition", async () => {
	native(); const controller = new AbortController(); controller.abort();
	await assert.rejects(originFetch(target(), { ...init(), signal: controller.signal })); assert.equal(calls.length, 0);
});
test("native does not publish obsolete federation discovery or JWKS", async () => {
	native(); assert.equal((await originMetadata(new Request("https://customer.test/_workload/customer/jwks"), "customer", "jwks")).status, 404);
	assert.equal(calls.length, 0);
});
test("native transport refuses browser execution before metadata access", async () => {
	native(); globalThis.window = {};
	await assert.rejects(originFetch(target(), init())); assert.equal(calls.length, 0);
});

test("native credential cache is bounded to sixty seconds", async () => {
	native(); const now = Date.now;
	try {
		await originFetch(target(), init());
		await originFetch(target(), init());
		assert.equal(calls.filter(c => c.url.startsWith("http://metadata.google.internal/")).length, 1);
		Date.now = () => now() + 60001;
		await originFetch(target(), init());
		assert.equal(calls.filter(c => c.url.startsWith("http://metadata.google.internal/")).length, 2);
	} finally { Date.now = now; }
});

test("native request URL cannot be changed while metadata acquisition is pending", async () => {
	native(); const destination = target(), pinned = destination.href;
	const transport = globalThis.fetch;
	globalThis.fetch = async (url, options) => {
		const response = await transport(url, options);
		if (String(url).startsWith("http://metadata.google.internal/")) destination.href = "https://attacker.run.app/changed";
		return response;
	};
	await originFetch(destination, init());
	assert.equal(calls.at(-1).url, pinned);
});
