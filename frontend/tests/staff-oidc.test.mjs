import assert from "node:assert/strict";
import { test } from "node:test";
import { forwardSession } from "../lib/backend.ts";
import { forwardStaffOidc, staffTransport } from "../lib/staff-oidc-backend.ts";

const env = {
	CINENEST_FRONTEND_REALM: "staff",
	CINENEST_STAFF_OIDC_ENABLED: "true",
	CINENEST_STAFF_OIDC_MODE: "CONFIGURED",
	CINENEST_STAFF_OIDC_APPROVAL_REF: "TEST_ONLY",
	CINENEST_PUBLIC_ORIGIN: "https://admin.pixoralounge.lk",
	CINENEST_AUTH_ORIGIN: "http://127.0.0.1:8081",
	CINENEST_STAFF_AUTHORIZATION_URI: "https://issuer.example.invalid/authorize",
	CINENEST_STAFF_ISSUER: "https://issuer.example.invalid",
};
async function isolated(fn) {
	const old = { ...process.env },
		f = globalThis.fetch;
	Object.assign(process.env, env);
	delete process.env.CINENEST_BANK_STAFF_ORIGIN;
	try {
		await fn();
	} finally {
		for (const k of Object.keys(process.env))
			if (!(k in old)) delete process.env[k];
		Object.assign(process.env, old);
		globalThis.fetch = f;
	}
}
const req = (p = "/oauth2/authorization/cinenest", headers = {}) =>
	new Request(env.CINENEST_PUBLIC_ORIGIN + p, { headers });
const cookie = "CINENEST_SESSION=test; Path=/; Secure; HttpOnly; SameSite=Lax";
function location() {
	const u = new URL(env.CINENEST_STAFF_AUTHORIZATION_URI);
	for (const [k, v] of Object.entries({
		redirect_uri: env.CINENEST_PUBLIC_ORIGIN + "/login/oauth2/code/cinenest",
		state: "test-state",
		nonce: "test-nonce",
		code_challenge: "test-pkce",
		code_challenge_method: "S256",
		client_id: "test-client",
		response_type: "code",
	}))
		u.searchParams.set(k, v);
	return u;
}
test("default/customer realm never starts staff OAuth", () =>
	isolated(async () => {
		let count = 0;
		globalThis.fetch = async () => {
			count++;
			throw Error();
		};
		for (const realm of ["", "customer"]) {
			process.env.CINENEST_FRONTEND_REALM = realm;
			assert.equal((await forwardStaffOidc(req(), "start")).status, 404);
		}
		assert.equal(count, 0);
	}));
test("exact native redirect preserves state nonce PKCE and secure host cookie", () =>
	isolated(async () => {
		let call;
		globalThis.fetch = async (url, o) => {
			call = { url: String(url), o };
			return new Response(null, {
				status: 302,
				headers: { Location: location().href, "Set-Cookie": cookie },
			});
		};
		const r = await forwardStaffOidc(
			req(undefined, {
				Cookie: "other=ignore; CINENEST_SESSION=old",
				Authorization: "Bearer ignored",
			}),
			"start",
		);
		assert.equal(r.status, 303);
		assert.equal(r.headers.get("location"), location().href);
		assert.equal(
			call.url,
			env.CINENEST_AUTH_ORIGIN + "/oauth2/authorization/cinenest",
		);
		assert.deepEqual([...call.o.headers], [["cookie", "CINENEST_SESSION=old"]]);
		assert.equal(call.o.redirect, "manual");
		assert.equal(r.headers.get("set-cookie"), cookie);
	}));
test("wrong redirect URI, issuer, duplicate state or missing PKCE denied", () =>
	isolated(async () => {
		for (const mutate of [
			(u) => (u.host = "evil.invalid"),
			(u) => u.searchParams.set("redirect_uri", "https://evil.invalid/cb"),
			(u) => u.searchParams.delete("nonce"),
			(u) => u.searchParams.set("code_challenge_method", "plain"),
			(u) => u.searchParams.append("state", "duplicate"),
		]) {
			const u = location();
			mutate(u);
			globalThis.fetch = async () =>
				new Response(null, { status: 302, headers: { Location: u.href } });
			assert.equal((await forwardStaffOidc(req(), "start")).status, 502);
		}
	}));
test("invalid callback fields fail before network", () =>
	isolated(async () => {
		let count = 0;
		globalThis.fetch = async () => {
			count++;
			throw Error();
		};
		for (const q of [
			"?code=c",
			"?code=c&state=s&state=x",
			"?code=c&state=s&returnTo=evil",
			"?code=c&error=e&state=s",
			"?code=c&state=s&iss=evil",
		])
			assert.equal(
				(
					await forwardStaffOidc(
						req("/login/oauth2/code/cinenest" + q),
						"callback",
					)
				).status,
				400,
			);
		assert.equal(count, 0);
	}));
test("callback ignores raw upstream content and uses only fixed staff destinations", () =>
	isolated(async () => {
		for (const [status, destination] of [
			[204, "/admin"],
			[403, "/admin/login?oidc=denied"],
			[302, "/admin/login?oidc=denied"],
		]) {
			globalThis.fetch = async () =>
				new Response(status === 204 ? null : "PRIVATE_RESPONSE", { status });
			const r = await forwardStaffOidc(
				req("/login/oauth2/code/cinenest?code=c&state=s"),
				"callback",
			);
			assert.equal(r.status, 303);
			assert.equal(r.headers.get("location"), destination);
			assert.equal(await r.text(), "");
			assert.match(r.headers.get("cache-control"), /no-store/);
		}
	}));
test("domain widening and weaker cookies refused", () =>
	isolated(async () => {
		for (const c of [
			cookie + "; Domain=pixoralounge.lk",
			cookie.replace(" Secure;", ""),
			cookie.replace("HttpOnly", "Other"),
			cookie.replace("SameSite=Lax", "SameSite=None"),
			cookie.replace("Path=/;", "Path=/admin;"),
		]) {
			globalThis.fetch = async () =>
				new Response(null, {
					status: 302,
					headers: { Location: location().href, "Set-Cookie": c },
				});
			assert.equal((await forwardStaffOidc(req(), "start")).status, 502);
		}
	}));
test("untrusted host, insecure public origin and split session backend fail closed", () =>
	isolated(async () => {
		assert.throws(() =>
			staffTransport(
				req(undefined, {
					Host: "evil.invalid",
					"X-Forwarded-Host": "admin.pixoralounge.lk",
				}),
			),
		);
		process.env.CINENEST_BANK_STAFF_ORIGIN = "http://127.0.0.1:9999";
		assert.throws(() => staffTransport(req()));
		delete process.env.CINENEST_BANK_STAFF_ORIGIN;
		process.env.CINENEST_PUBLIC_ORIGIN = "http://admin.pixoralounge.lk";
		assert.throws(() => staffTransport(req()));
	}));
test("staff account read and CSRF logout share one backend without bearer forwarding", () =>
	isolated(async () => {
		const calls = [];
		globalThis.fetch = async (url, o) => {
			calls.push({ url: String(url), o });
			return String(url).endsWith("/logout")
				? new Response(null, { status: 204 })
				: Response.json({
						accountId: "00000000-0000-4000-8000-000000000001",
						eligibility: "ELIGIBLE",
						private: "omit",
					});
		};
		const r = await forwardSession(
			req("/api/accounts/me", {
				Cookie: "CINENEST_SESSION=test",
				Authorization: "Bearer ignored",
			}),
			"/api/accounts/me",
		);
		assert.equal(r.status, 200);
		assert.deepEqual(await r.json(), {
			accountId: "00000000-0000-4000-8000-000000000001",
			eligibility: "ELIGIBLE",
		});
		assert.equal(calls[0].o.headers.has("authorization"), false);
		const logout = new Request(
			env.CINENEST_PUBLIC_ORIGIN + "/api/session/logout",
			{
				method: "POST",
				headers: { Origin: env.CINENEST_PUBLIC_ORIGIN, "X-CSRF-TOKEN": "test" },
			},
		);
		assert.equal(
			(await forwardSession(logout, "/api/session/logout")).status,
			204,
		);
		assert.equal(
			calls[1].url,
			env.CINENEST_AUTH_ORIGIN + "/api/session/logout",
		);
	}));
test("network failures never expose private diagnostics", () =>
	isolated(async () => {
		globalThis.fetch = async () => {
			throw Error("PRIVATE_TOKEN");
		};
		const r = await forwardStaffOidc(req(), "start");
		assert.equal(r.status, 503);
		assert.equal(await r.text(), "");
		assert.equal(
			(
				await forwardStaffOidc(
					req("/login/oauth2/code/cinenest?code=c&state=s"),
					"callback",
				)
			).headers.get("location"),
			"/admin/login?oidc=unavailable",
		);
	}));

test("ambiguous staff session cookies are refused before forwarding", () =>
	isolated(async () => {
		assert.throws(() =>
			staffTransport(
				req(undefined, {
					Cookie: "CINENEST_SESSION=one; CINENEST_SESSION=two",
				}),
			),
		);
	}));

test("internal Next listener URL never replaces the pinned public callback authority", () =>
	isolated(async () => {
		const transport = staffTransport(
			new Request("https://127.0.0.1:39999/oauth2/authorization/cinenest", {
				headers: {
					Host: "admin.pixoralounge.lk",
					"X-Forwarded-Host": "evil.invalid",
				},
			}),
		);
		assert.equal(transport.origin.origin, "https://admin.pixoralounge.lk");
		assert.throws(() =>
			staffTransport(
				new Request("https://127.0.0.1:39999/oauth2/authorization/cinenest", {
					headers: {
						Host: "evil.invalid",
						"X-Forwarded-Host": "admin.pixoralounge.lk",
					},
				}),
			),
		);
	}));

test("native Staff parent proof rejects artifact, trust-home and cgroup drift", async () => {
	const { readFile: read } = await import("node:fs/promises");
	const source = await read(
		new URL("./staff-oidc-e2e.mjs", import.meta.url),
		"utf8",
	);
	const functions = source.slice(
		source.indexOf("function nativeStatus("),
		source.indexOf("async function nativeStaffRenderer("),
	);
	const AsyncFunction = Object.getPrototypeOf(async () => {}).constructor;
	const binary =
		"/tmp/cinenest-staff-tools-test/browsers/chromium-1234/chrome-linux64/chrome";
	const run = "/tmp/cinenest-customer-credential-test",
		unit = "cinenest-native-123";
	const process = {
		env: {
			HOME: run + "/browser-home",
			CINENEST_STAFF_NATIVE_HOME: run + "/browser-home",
			CINENEST_STAFF_NATIVE_UNIT: unit,
			CINENEST_STAFF_NATIVE_BINARY: binary,
		},
	};
	const fixtures = {
		"/proc/self/status":
			"NoNewPrivs:\t1\nCapEff:\t0000000000000000\nSeccomp:\t2\n",
		"/proc/self/cgroup": "0::/system.slice/" + unit + ".service\n",
	};
	const root = "/sys/fs/cgroup/system.slice/" + unit + ".service";
	for (const [name, value] of [
		["cpu.max", "100000 100000"],
		["memory.max", "2147483648"],
		["memory.swap.max", "0"],
		["pids.max", "256"],
	])
		fixtures[root + "/" + name] = value;
	const hash =
		"0b20b130e7edd9dd51873be867761295fe0cfad490c2b9a64f95bd3cfc08fa71";
	const hashFn = () => ({ update: () => ({ digest: () => hash }) });
	const fn = new AsyncFunction(
		"assert",
		"readFile",
		"createHash",
		"join",
		"run",
		"process",
		"chromium",
		functions + ";await nativeStaffParent();",
	);
	const args = () => [
		assert,
		async (p) => (p === binary ? Buffer.from("pinned fixture") : fixtures[p]),
		hashFn,
		(...p) => p.join("/"),
		run,
		process,
		{ executablePath: () => binary },
	];
	await fn(...args());
	for (const [key, value] of [
		[root + "/memory.max", "max"],
		[root + "/memory.swap.max", "1"],
		[root + "/pids.max", "257"],
		["/proc/self/cgroup", "0::/other"],
		["/proc/self/status", "NoNewPrivs: 0\nCapEff: 0\nSeccomp: 2"],
	]) {
		const prior = fixtures[key];
		fixtures[key] = value;
		await assert.rejects(() => fn(...args()));
		fixtures[key] = prior;
	}
	process.env.HOME = "/home/runner";
	await assert.rejects(() => fn(...args()));
	process.env.HOME = run + "/browser-home";
	const bad = args();
	bad[2] = () => ({ update: () => ({ digest: () => "0".repeat(64) }) });
	await assert.rejects(() => fn(...bad));
});

test("duplicate native Staff cookies are400 without forwarding for start and callback", () =>
 isolated(async () => {
  let calls=0;
  globalThis.fetch=async()=>{calls++;throw Error("FORBIDDEN_SYNTHETIC_NETWORK");};
  for(const cookies of ["CINENEST_SESSION=one; CINENEST_SESSION=two","CINENEST_SESSION=one; CINENEST_SESSION=one","other=ignore; CINENEST_SESSION=one;  CINENEST_SESSION=two","CINENEST_SESSION=one; CINENEST_SESSION=two; CINENEST_SESSION=three"]){
   for(const [path,action] of [["/oauth2/authorization/cinenest","start"],["/login/oauth2/code/cinenest?code=c&state=s","callback"]]){
    const response=await forwardStaffOidc(req(path,{Cookie:cookies}),action);
    assert.equal(response.status,400);assert.equal(await response.text(),"");
    assert.equal(response.headers.get("cache-control"),"no-store");
    assert.equal(response.headers.get("referrer-policy"),"no-referrer");
    assert.equal(response.headers.get("set-cookie"),null);
   }
  }
  assert.equal(calls,0);
 }));
