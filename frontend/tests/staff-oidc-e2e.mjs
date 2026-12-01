// Actual Chromium -> local HTTPS ingress -> Next -> Spring Security/JDBC -> PostgreSQL.
// The OIDC issuer is explicitly a controlled protocol fixture, not a live provider.
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { readdir } from "node:fs/promises";
import { once } from "node:events";
import { readFile, rm, writeFile } from "node:fs/promises";
import http from "node:http";
import https from "node:https";
import net from "node:net";
import { join } from "node:path";
import { pathToFileURL } from "node:url";

const run = process.env.CINENEST_STAFF_OIDC_RUN;
assert.match(run ?? "", /^\/tmp\/cinenest-customer-credential-[^/]+$/);
const cfg = JSON.parse(
	await readFile(process.env.CINENEST_STAFF_BROWSER_CONFIG, "utf8"),
);
const base = new URL(cfg.publicOrigin);
assert.equal(base.hostname, "localhost");
assert.equal(base.protocol, "https:");
const { chromium } = await import(
	pathToFileURL(process.env.PLAYWRIGHT_MODULE_PATH + "/index.mjs").href
);
const groups = [],
	children = [],
	ingresses = [];
let browser, callbackUrl;
let operation = "STAFF_FRONTEND_START";
function failureCode(failure) {
	const message = String(failure?.message ?? "");
	for (const code of [
		"ERR_CERT_AUTHORITY_INVALID",
		"ERR_CERT_COMMON_NAME_INVALID",
		"ERR_CONNECTION_REFUSED",
		"ERR_NAME_NOT_RESOLVED",
		"ERR_SSL_PROTOCOL_ERROR",
	])
		if (message.includes(code)) return code;
	if (message.includes("No usable sandbox")) return "SANDBOX_UNAVAILABLE";
	if (message.includes("Creating new namespace failed"))
		return "NAMESPACE_UNAVAILABLE";
	if (message.includes("browserType.launch")) return "BROWSER_LAUNCH_FAILED";
	return "UNCLASSIFIED";
}
// Native placement reuses the qualified environment; these verify its actual Staff process.
function nativeStatus(text) {
	return Object.fromEntries(
		text
			.split("\n")
			.filter((x) => x.includes(":"))
			.map((x) => [
				x.slice(0, x.indexOf(":")),
				x.slice(x.indexOf(":") + 1).trim(),
			]),
	);
}
async function nativeStaffParent() {
	const home = process.env.CINENEST_STAFF_NATIVE_HOME;
	assert.equal(home, join(run, "browser-home"));
	assert.equal(process.env.HOME, home);
	const unit = process.env.CINENEST_STAFF_NATIVE_UNIT;
	assert.match(unit ?? "", /^cinenest-native-[0-9]+$/);
	const binary = process.env.CINENEST_STAFF_NATIVE_BINARY;
	assert.match(
		binary ?? "",
		/^\/tmp\/cinenest-staff-tools-[^/]+\/browsers\/chromium-1234\/chrome-linux64\/chrome$/,
	);
	assert.equal(chromium.executablePath(), binary);
	assert.equal(
		createHash("sha256")
			.update(await readFile(binary))
			.digest("hex"),
		"0b20b130e7edd9dd51873be867761295fe0cfad490c2b9a64f95bd3cfc08fa71",
	);
	const status = nativeStatus(await readFile("/proc/self/status", "utf8"));
	assert.equal(status.NoNewPrivs, "1");
	assert.match(status.CapEff, /^0+$/);
	assert.equal(status.Seccomp, "2");
	const group = (await readFile("/proc/self/cgroup", "utf8")).trim();
	assert.equal(group, "0::/system.slice/" + unit + ".service");
	const root = "/sys/fs/cgroup/system.slice/" + unit + ".service";
	const cpu = (await readFile(root + "/cpu.max", "utf8"))
		.trim()
		.split(/\s+/)
		.map(Number);
	assert.equal(cpu[0] / cpu[1], 1);
	for (const [file, value] of [
		["memory.max", "2147483648"],
		["memory.swap.max", "0"],
		["pids.max", "256"],
	])
		assert.equal((await readFile(root + "/" + file, "utf8")).trim(), value);
}
async function nativeStaffRenderer(browser) {
	const context = await browser.newContext({ ignoreHTTPSErrors: false });
	try {
		const page = await context.newPage();
		await page.goto("about:blank");
		const parent = nativeStatus(await readFile("/proc/self/status", "utf8"));
		const group = await readFile("/proc/self/cgroup", "utf8");
		let verified = false;
		for (const id of await readdir("/proc")) {
			if (!/^\d+$/.test(id)) continue;
			try {
				if ((await readFile("/proc/" + id + "/cgroup", "utf8")) !== group)
					continue;
				const command = await readFile("/proc/" + id + "/cmdline", "utf8");
				if (!command.includes("--type=renderer")) continue;
				const child = nativeStatus(
					await readFile("/proc/" + id + "/status", "utf8"),
				);
				assert.equal(child.NoNewPrivs, "1");
				assert.match(child.CapEff, /^0+$/);
				assert.equal(child.Seccomp, "2");
				assert.ok(
					Number(child.Seccomp_filters) > Number(parent.Seccomp_filters),
				);
				assert.ok(child.NSpid.split(/\s+/).length > 1);
				verified = true;
			} catch (error) {
				if (error.code !== "ENOENT" && error.code !== "ESRCH") throw error;
			}
		}
		assert.equal(
			verified,
			true,
			"Actual native renderer sandbox proof required",
		);
	} finally {
		await context.close();
	}
}

const expected = [
	"configured-realm-and-unauthenticated-denial",
	"native-login-pkce-session-fixation",
	"session-csrf-and-ui-logout",
	"oidc-negative-protocol-and-customer-denial",
	"callback-replay-denial",
	"venue-scope-and-revoked-grant",
	"session-expiry-and-credential-revocation",
	"customer-host-isolation-and-no-secret-storage",
];
async function port() {
	const s = net.createServer().listen(0, "127.0.0.1");
	await once(s, "listening");
	const p = s.address().port;
	await new Promise((r) => s.close(r));
	return p;
}
async function control(op) {
	const r = await fetch(cfg.control, {
		method: "POST",
		headers: {
			"Content-Type": "application/json",
			"X-Test-Control": process.env.CINENEST_CUSTOMER_CONTROL_KEY,
		},
		body: JSON.stringify({ op }),
	});
	assert.equal(r.status, 200, "Protected fixture operation failed");
	assert.equal((await r.json()).status, "PASS");
}
function record(id) {
	assert.equal(id, expected[groups.length]);
	groups.push({ id, status: "PASS" });
	console.log("PASS " + id);
}
async function startFrontend(realm, origin, listenPort) {
	const p = await port();
	const env = {
		PATH: process.env.PATH,
		HOME: process.env.HOME,
		NODE_EXTRA_CA_CERTS: process.env.CINENEST_CUSTOMER_CA,
		NEXT_TELEMETRY_DISABLED: "1",
		NODE_OPTIONS: "--max-old-space-size=512",
		UV_THREADPOOL_SIZE: "1",
		CINENEST_FRONTEND_REALM: realm,
		CINENEST_AUTH_ORIGIN: cfg.backendOrigin,
	};
	if (realm === "staff")
		Object.assign(env, {
			CINENEST_PUBLIC_ORIGIN: origin,
			CINENEST_STAFF_OIDC_ENABLED: "true",
			CINENEST_STAFF_OIDC_MODE: "CONTRACT_TEST",
			CINENEST_STAFF_OIDC_APPROVAL_REF: "SYNTHETIC_PROTOCOL_ONLY",
			CINENEST_STAFF_AUTHORIZATION_URI: cfg.authorization,
			CINENEST_STAFF_ISSUER: cfg.issuer,
		});
	const child = spawn(
		process.execPath,
		[
			"node_modules/next/dist/bin/next",
			"start",
			"--hostname",
			"127.0.0.1",
			"--port",
			String(p),
		],
		{ env, stdio: "ignore" },
	);
	children.push(child);
	let ready = false;
	for (let n = 0; n < 100; n++) {
		if (child.exitCode !== null) throw Error("Next startup failed");
		try {
			const r = await fetch("http://127.0.0.1:" + p + "/healthz");
			if (r.ok) {
				ready = true;
				break;
			}
		} catch {}
		await new Promise((r) => setTimeout(r, 100));
	}
	assert.ok(ready, "Next readiness timeout");
	const server = https.createServer(
		{
			key: await readFile(process.env.CINENEST_CUSTOMER_TLS_KEY),
			cert: await readFile(process.env.CINENEST_CUSTOMER_TLS_CERT),
		},
		(req, res) => {
			if (
				req.headers.host !== new URL(origin).host ||
				Object.keys(req.headers).some((k) =>
					[
						"forwarded",
						"x-forwarded-host",
						"x-forwarded-proto",
						"x-forwarded-port",
					].includes(k),
				)
			) {
				res.writeHead(400);
				res.end();
				return;
			}
			const headers = {
				...req.headers,
				host: new URL(origin).host,
				"x-forwarded-proto": "https",
				"x-forwarded-host": new URL(origin).host,
			};
			const up = http.request(
				{
					hostname: "127.0.0.1",
					port: p,
					path: req.url,
					method: req.method,
					headers,
				},
				(r) => {
					res.writeHead(r.statusCode, r.headers);
					r.pipe(res);
				},
			);
			up.on("error", () => {
				res.writeHead(502);
				res.end();
			});
			req.pipe(up);
		},
	);
	server.listen(listenPort, "127.0.0.1");
	await once(server, "listening");
	ingresses.push(server);
}
const protocolStatuses = {};
async function context() {
	const value = await browser.newContext({ ignoreHTTPSErrors: false });
	value.on("response", (response) => {
		const pathname = new URL(response.url()).pathname;
		const label =
			pathname === "/oauth2/authorization/cinenest"
				? "staff-start"
				: pathname === "/login/oauth2/code/cinenest"
					? "staff-callback"
					: pathname === "/api/accounts/me"
						? "session"
						: pathname === "/api/session/logout"
							? "logout"
							: pathname.endsWith("/operations/cases")
								? "venue-read"
								: null;
		if (label)
			protocolStatuses[`${label}:${response.status()}`] =
				(protocolStatuses[`${label}:${response.status()}`] ?? 0) + 1;
	});
	return value;
}
async function login(c, mode = "VALID") {
	await control(mode);
	const page = await c.newPage();
	page.on("response", (r) => {
		if (new URL(r.url()).pathname === "/login/oauth2/code/cinenest")
			callbackUrl = r.url();
	});
	await page.goto(base.href + "admin/login");
	await page
		.getByRole("link", { name: "Continue to staff sign-in", exact: true })
		.click();
	await page
		.getByRole("heading", { name: "Test staff provider", exact: true })
		.waitFor();
	const before = (await c.cookies()).find((x) => x.name === "CINENEST_SESSION");
	await page
		.getByRole("button", { name: "Continue as test staff", exact: true })
		.click();
	await page.waitForURL(
		(u) => u.origin === base.origin && u.pathname.startsWith("/admin"),
	);
	return { page, before };
}
const me = (c) => c.request.get(base.origin + "/api/accounts/me");
try {
	await startFrontend("staff", base.origin, Number(base.port));
	const customerPort = await port(),
		customerOrigin = "https://127.0.0.1:" + customerPort;
	await startFrontend("customer", customerOrigin, customerPort);
	operation = "PRIVATE_TRUST_PREPARATION";
	// The approved hosted wrapper supplies a private preseeded NSS home.
	// No host library overlay, global CA edit, Bubblewrap fallback, or TLS bypass.
	assert.ok(process.getuid() > 0);
	const placement = process.env.CINENEST_STAFF_BROWSER_PLACEMENT;
	if (placement === "NATIVE_NONROOT") {
		await nativeStaffParent();
	} else {
		assert.equal(placement, "SANDBOXED_CONTAINER");
		assert.ok(["/home/pwuser", "/home/ubuntu"].includes(process.env.HOME));
		assert.equal(
			chromium.executablePath(),
			"/ms-playwright/chromium-1234/chrome-linux64/chrome",
		);
	}
	operation = "SANDBOXED_BROWSER_LAUNCH";
	browser = await chromium.launch({
		headless: true,
		channel: "chromium",
		chromiumSandbox: true,
		args: ["--disable-dev-shm-usage", "--renderer-process-limit=2"],
	});
	if (placement === "NATIVE_NONROOT") await nativeStaffRenderer(browser);
	operation = "FIRST_BROWSER_CONTEXT";
	let c = await context();
	let page = await c.newPage();
	operation = "FIRST_HTTPS_NAVIGATION";
	assert.equal((await page.goto(base.origin + "/admin/login")).status(), 200);
	operation = "UNAUTHENTICATED_SESSION_REQUEST";
	assert.equal((await me(c)).status(), 401);
	assert.equal(
		(
			await c.request.get(
				base.origin + "/oauth2/authorization/cinenest?returnTo=evil",
			)
		).status(),
		400,
	);
	record(expected[0]);
	await c.close();
	c = await context();
	let signed = await login(c);
	assert.equal(new URL(signed.page.url()).pathname, "/admin");
	assert.equal((await me(c)).status(), 200);
	const fresh = (await c.cookies()).find((x) => x.name === "CINENEST_SESSION");
	assert.ok(
		fresh?.secure &&
			fresh.httpOnly &&
			fresh.sameSite === "Lax" &&
			fresh.domain === "localhost",
	);
	assert.notEqual(fresh.value, signed.before.value);
	await control("assert-protocol");
	record(expected[1]);
	assert.equal(
		(
			await c.request.post(base.origin + "/api/session/logout", {
				headers: { Origin: base.origin },
			})
		).status(),
		403,
	);
	assert.equal((await me(c)).status(), 200);
	await signed.page.goto(base.origin + "/admin/login");
	await signed.page
		.getByRole("button", { name: "Check session", exact: true })
		.click();
	await signed.page
		.getByRole("button", { name: "Log out of current session", exact: true })
		.click();
	await signed.page
		.getByText("Current session ended. Other sessions are unchanged.", {
			exact: true,
		})
		.waitFor();
	assert.equal((await me(c)).status(), 401);
	record(expected[2]);
	await c.close();
	for (const mode of [
		"STATE",
		"NONCE",
		"ISSUER",
		"AUDIENCE",
		"EXPIRED",
		"SIGNATURE",
		"CUSTOMER",
	]) {
		c = await context();
		signed = await login(c, mode);
		assert.match(signed.page.url(), /\/admin\/login\?oidc=denied$/);
		assert.equal((await me(c)).status(), 401);
		await c.close();
	}
	record(expected[3]);
	c = await context();
	signed = await login(c);
	assert.equal((await me(c)).status(), 200);
	const replay = callbackUrl;
	assert.ok(replay.includes("/login/oauth2/code/cinenest?"));
	await signed.page.goto(replay);
	assert.match(signed.page.url(), /\/admin\/login\?oidc=denied$/);
	// Existing authenticated requests are rejected by the realm path filter before
	// OAuth replay processing; rejection must not fabricate a second login.
	assert.equal((await me(c)).status(), 200);
	const anonymousReplay = await context();
	const replayPage = await anonymousReplay.newPage();
	await replayPage.goto(replay);
	assert.match(replayPage.url(), /\/admin\/login\?oidc=denied$/);
	assert.equal((await me(anonymousReplay)).status(), 401);
	await anonymousReplay.close();
	await c.close();
	record(expected[4]);
	c = await context();
	signed = await login(c);
	const operations = (v) =>
		base.origin + "/api/admin/venues/" + v + "/operations/cases";
	assert.equal((await c.request.get(operations(cfg.venueA))).status(), 200);
	assert.equal((await c.request.get(operations(cfg.venueB))).status(), 403);
	await control("revoke-grant");
	assert.equal((await c.request.get(operations(cfg.venueA))).status(), 403);
	assert.equal((await me(c)).status(), 200);
	record(expected[5]);
	await control("expire-sessions");
	assert.equal((await me(c)).status(), 401);
	await c.close();
	c = await context();
	signed = await login(c);
	assert.equal((await me(c)).status(), 200);
	await control("revoke-credential");
	assert.equal((await me(c)).status(), 401);
	await c.close();
	record(expected[6]);
	c = await context();
	page = await c.newPage();
	await page.goto(customerOrigin + "/login");
	assert.equal(
		(
			await c.request.get(customerOrigin + "/oauth2/authorization/cinenest")
		).status(),
		404,
	);
	assert.equal(
		(await c.request.get(customerOrigin + "/api/accounts/me")).status(),
		401,
	);
	assert.equal(
		(await c.cookies()).filter((x) => x.name === "CINENEST_SESSION").length,
		0,
	);
	assert.deepEqual(
		await page.evaluate(() => ({
			local: localStorage.length,
			session: sessionStorage.length,
		})),
		{ local: 0, session: 0 },
	);
	await c.close();
	await control("assert-protocol");
	record(expected[7]);
	await writeFile(
		join(run, "browser-results.json"),
		JSON.stringify(
			{
				status: "PASS",
				groups,
				interception: false,
				interceptedRequests: 0,
				cookieInjection: false,
				certificateBypass: false,
				liveProvider: "NOT_RUN",
			},
			null,
			2,
		),
		{ mode: 0o600 },
	);
} catch (failure) {
	await writeFile(
		join(run, "browser-results.json"),
		JSON.stringify(
			{
				status: "FAIL",
				groups,
				interception: false,
				interceptedRequests: 0,
				cookieInjection: false,
				error: "STAFF_PROTOCOL_STAGE_FAILED",
				failedGroup: expected[groups.length] ?? "cleanup",
				operation,
				failureCode: failureCode(failure),
				failureKind: ["AssertionError", "TimeoutError"].includes(failure?.name)
					? failure.name
					: "UNAVAILABLE",
				actualStatus:
					typeof failure?.actual === "number" ? failure.actual : null,
				expectedStatus:
					typeof failure?.expected === "number" ? failure.expected : null,
				protocolStatuses,
			},
			null,
			2,
		),
		{ mode: 0o600 },
	);
	console.error("FAIL STAFF_PROTOCOL_STAGE_FAILED completed=" + groups.length);
	process.exitCode = 1;
} finally {
	if (browser) await browser.close();
	for (const s of ingresses)
		await new Promise((r) => {
			s.closeAllConnections();
			s.close(r);
		});
	for (const child of children) {
		if (child.exitCode === null) {
			const stopped = once(child, "exit");
			child.kill("SIGTERM");
			await Promise.race([stopped, new Promise((r) => setTimeout(r, 5000))]);
			if (child.exitCode === null) {
				child.kill("SIGKILL");
				await stopped;
			}
		}
	}
	await rm(join(run, "browser-nss"), { recursive: true, force: true });
	await rm(join(run, "chromium-private-trust"), { force: true });
}
