// Actual Chromium -> Next.js -> Spring HTTPS -> PostgreSQL. No response interception.
// The protected test mailbox is not a real email provider or production TLS qualification.
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { once } from "node:events";
import { lstat, readFile, realpath, writeFile } from "node:fs/promises";
import http from "node:http";
import https from "node:https";
import { dirname, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const expectedGroups = [
	"configured-real-backend-forms",
	"registration-postgres-and-private-test-mail",
	"verification-single-use-and-pending-login-denial",
	"login-own-account-and-session-security",
	"generic-recovery-request-and-private-test-mail",
	"reset-invalidates-old-sessions-and-password",
	"csrf-command-replay-conflict-and-no-secret-storage",
	"customer-package-availability-owned-hold-quotation",
	"customer-bank-request-and-private-claim",
	"protected-credit-and-independent-review",
	"independent-allocation-and-booking-persistence",
	"bank-replay-cross-venue-and-no-physical-certification",
	"same-booking-guest-roster-capacity-and-ownership",
	"guest-evidence-and-staff-admission",
	"session-start-checkout-and-cleaning-handoff",
	"independent-cleaning-review-and-physical-boundary",
];
export function cinemaRosterDiagnostics(value, expectedBooking) {
	const id = /^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/i;
	return {
		bookingMatches: value?.bookingId === expectedBooking,
		bookingRevision: Number.isSafeInteger(value?.bookingRevision),
		revision: Number.isSafeInteger(value?.revision),
		initialized: typeof value?.initialized === "boolean",
		remaining: Number.isSafeInteger(value?.remaining),
		entries: Array.isArray(value?.entries),
		entryIds:
			Array.isArray(value?.entries) &&
			value.entries.every((e) => id.test(e?.id)),
		entryLabels:
			Array.isArray(value?.entries) &&
			value.entries.every((e) => typeof e?.label === "string"),
		actions: Array.isArray(value?.permittedActions),
	};
}
export function cinemaClientError(error) {
	return ["TypeError", "ReferenceError", "RangeError"].includes(error?.name)
		? error.name
		: error?.message === "Invalid roster"
			? "ROSTER_SHAPE"
			: "OTHER_CLIENT_ERROR";
}
export function sanitizedBankBrowserFailure(error) {
	const codes = [
		"ERR_CONNECTION_REFUSED",
		"ERR_TOO_MANY_REDIRECTS",
		"ERR_ABORTED",
		"ERR_CERT_AUTHORITY_INVALID",
		"ERR_EMPTY_RESPONSE",
		"ERR_CONNECTION_RESET",
		"ERR_HTTP_RESPONSE_CODE_FAILURE",
		"ERR_NAME_NOT_RESOLVED",
	];
	const code = codes.find((c) =>
		String(error?.message ?? "").includes("net::" + c),
	);
	return {
		category: code
			? "NETWORK"
			: error?.name === "TimeoutError"
				? "TIMEOUT"
				: error?.code === "ERR_ASSERTION"
					? "ASSERTION"
					: "ERROR",
		networkCode: code ?? null,
	};
}
export function verifyStaffOAuthCompletion(result, expectedOrigin) {
	assert.equal(
		result.origin,
		expectedOrigin,
		"Exact staff callback origin required",
	);
	assert.equal(
		result.path,
		"/login/oauth2/code/cinenest",
		"Exact staff callback path required",
	);
	assert.equal(
		result.status,
		204,
		"Observed successful staff callback required",
	);
	if (result.navigationFailure !== null)
		assert.equal(
			result.navigationFailure.networkCode,
			"ERR_ABORTED",
			"Only204 navigation abort may be accepted",
		);
	return {
		callbackStatus: 204,
		navigationAbortObserved: result.navigationFailure !== null,
	};
}
export function validateCustomerCredentialBrowserResults(value) {
	assert.ok(
		value?.status === "PASS" &&
			value.interception === false &&
			value.interceptedRequests === 0 &&
			value.cookieInjection === false,
		"Real-backend result flags required",
	);
	assert.ok(
		Array.isArray(value.groups) &&
			value.groups.length === expectedGroups.length &&
			value.groups.every(
				(group, index) =>
					group.id === expectedGroups[index] && group.status === "PASS",
			),
		"Every planned browser group must execute and pass",
	);
	assert.ok(
		Array.isArray(value.requests) &&
			value.requests.length > 0 &&
			value.requests.every(
				(request) =>
					/^\/api\/[A-Za-z0-9/-]+$/.test(request.path) &&
					Number.isInteger(request.status) &&
					request.status >= 100 &&
					request.status <= 599,
			),
		"Sanitized actual HTTP evidence required",
	);
	return value;
}
export async function readCustomerCredentialConfiguration(run) {
	assert.ok(
		typeof run === "string" &&
			/^\/tmp\/cinenest-customer-credential-[A-Za-z0-9_-]+$/.test(run),
		"Owned qualification run directory required",
	);
	assert.equal(await realpath(run), run, "Canonical run directory required");
	const rootStat = await lstat(run);
	assert.ok(
		rootStat.isDirectory() &&
			rootStat.uid === process.getuid() &&
			(rootStat.mode & 511) === 448,
		"Private owned run directory required",
	);
	const configPath = `${run}/config.json`;
	const configStat = await lstat(configPath);
	assert.ok(
		configStat.isFile() &&
			!configStat.isSymbolicLink() &&
			configStat.uid === process.getuid() &&
			(configStat.mode & 511) === 384,
		"Private test configuration required",
	);
	const config = JSON.parse(await readFile(configPath, "utf8"));
	assert.deepEqual(
		Object.keys(config).sort(),
		[
			"backendOrigin",
			"caPath",
			"tlsCertPath",
			"tlsKeyPath",
			"controlOrigin",
		].sort(),
		"Exact qualification configuration required",
	);
	function origin(value, protocol) {
		const url = new URL(value);
		assert.ok(
			url.protocol === protocol &&
				["127.0.0.1", "localhost", "[::1]"].includes(url.hostname) &&
				url.port &&
				url.pathname === "/" &&
				!url.search &&
				!url.hash &&
				!url.username &&
				!url.password,
			"Explicit loopback origin required",
		);
		return url.origin;
	}
	const backend = origin(config.backendOrigin, "https:");
	const controlOrigin = origin(config.controlOrigin, "http:");
	const tls = `${run}/tls`;
	const tlsStat = await lstat(tls);
	assert.ok(
		tlsStat.isDirectory() &&
			!tlsStat.isSymbolicLink() &&
			tlsStat.uid === process.getuid() &&
			(tlsStat.mode & 511) === 448 &&
			(await realpath(tls)) === tls,
		"Private canonical test TLS directory required",
	);
	for (const [field, filename] of Object.entries({
		caPath: "ca.crt",
		tlsCertPath: "server.crt",
		tlsKeyPath: "server.key",
	})) {
		const path = config[field];
		assert.ok(
			typeof path === "string" &&
				path === `${tls}/${filename}` &&
				dirname(path) === tls &&
				resolve(path) === path &&
				(await realpath(path)) === path,
			"Only exact owned test TLS inputs permitted",
		);
		const stat = await lstat(path);
		assert.ok(
			stat.isFile() &&
				!stat.isSymbolicLink() &&
				stat.uid === process.getuid() &&
				(stat.mode & 511) === 384,
			"Private owned test TLS inputs required",
		);
	}
	return { config, backend, controlOrigin };
}
export async function runCustomerCredentialJourney() {
	const run = process.env.CINENEST_CUSTOMER_RUN ?? process.argv[2];
	const { config, backend, controlOrigin } =
		await readCustomerCredentialConfiguration(run);
	const bankConfig = JSON.parse(
		await readFile(`${run}/bank-config.json`, "utf8"),
	);
	const staffOrigin = new URL(bankConfig.staffOrigin);
	assert.ok(
		staffOrigin.protocol === "https:" &&
			staffOrigin.hostname === "127.0.0.1" &&
			staffOrigin.port &&
			staffOrigin.pathname === "/" &&
			!staffOrigin.username &&
			!staffOrigin.password &&
			!staffOrigin.search &&
			!staffOrigin.hash,
	);
	const controlKey = process.env.CINENEST_CUSTOMER_CONTROL_KEY;
	assert.ok(
		typeof controlKey === "string" &&
			controlKey.length >= 32 &&
			controlKey.length <= 256,
		"Protected test-control authority required",
	);
	const { chromium } = await import(
		pathToFileURL(`${process.env.PLAYWRIGHT_MODULE_PATH}/index.mjs`).href
	);
	let frontend,
		relay,
		browser,
		base,
		activeStage = "startup";
	let activeStep = "GROUP_START";
	const staffProtocol = [];
	const rosterDiagnostics = [],
		clientErrors = [],
		staffPages = [];
	const results = [],
		requests = [];
	let pageError = false;
	async function control(payload) {
		const response = await fetch(new URL("/control", controlOrigin), {
			method: "POST",
			headers: {
				"Content-Type": "application/json",
				"X-Cinenest-Test-Control": controlKey,
			},
			body: JSON.stringify(payload),
			signal: AbortSignal.timeout(10000),
			redirect: "error",
		});
		assert.ok(response.ok, "Protected test-control operation failed");
		return response.json();
	}
	async function group(name, action) {
		activeStage = name;
		activeStep = "GROUP_START";
		await action();
		results.push({ id: name, status: "PASS" });
	}
	async function reservePort() {
		const server = http.createServer();
		server.listen(0, "127.0.0.1");
		await once(server, "listening");
		const port = server.address().port;
		await new Promise((r) => server.close(r));
		return port;
	}
	async function stopProcess(child) {
		if (!child || child.exitCode !== null) return;
		const exited = once(child, "exit");
		child.kill("SIGTERM");
		const ended = await Promise.race([
			exited.then(() => true),
			new Promise((r) => setTimeout(() => r(false), 5000)),
		]);
		if (!ended) {
			child.kill("SIGKILL");
			await exited;
		}
	}
	const email = "credential-browser@qualification.invalid";
	const password = "Qualification customer phrase 2026!";
	const newPassword = "Changed qualification customer phrase 2026!";
	let verificationToken = "",
		recoveryToken = "";
	try {
		const port = await reservePort();
		frontend = spawn(
			process.execPath,
			[
				"node_modules/next/dist/bin/next",
				"start",
				"--hostname",
				"127.0.0.1",
				"--port",
				String(port),
			],
			{
				cwd: new URL("..", import.meta.url),
				env: {
					PATH: process.env.PATH,
					HOME: process.env.HOME,
					NODE_EXTRA_CA_CERTS: config.caPath,
					NEXT_TELEMETRY_DISABLED: "1",
					CINENEST_AUTH_ORIGIN: backend,
					CINENEST_BANK_STAFF_ORIGIN: staffOrigin.origin,
					CINENEST_FACEBOOK_MODE: "DISABLED",
					CINENEST_FACEBOOK_LIVE_EXECUTION: "false",
					CINENEST_GOOGLE_MODE: "DISABLED",
					CINENEST_GOOGLE_LIVE_EXECUTION: "false",
				},
				stdio: "ignore",
			},
		);
		for (let attempt = 0; attempt < 200; attempt++) {
			if (frontend.exitCode !== null)
				throw Error("Owned frontend stopped before readiness");
			try {
				if (
					(
						await fetch(`http://127.0.0.1:${port}/login`, {
							signal: AbortSignal.timeout(1000),
						})
					).status === 200
				)
					break;
			} catch {}
			if (attempt === 199) throw Error("Frontend readiness timeout");
			await new Promise((r) => setTimeout(r, 100));
		}
		relay = https.createServer(
			{
				key: await readFile(config.tlsKeyPath),
				cert: await readFile(config.tlsCertPath),
				minVersion: "TLSv1.2",
			},
			(request, response) => {
				const authority = new URL(base).host;
				response.setHeader("Cache-Control", "no-store");
				if (
					request.headers.host !== authority ||
					Object.keys(request.headers).some((key) =>
						/^(forwarded|x-forwarded-|x-original-|x-rewrite-|proxy-)/i.test(
							key,
						),
					) ||
					(request.headers.origin && request.headers.origin !== base) ||
					!/^\/(?!\/)/.test(request.url ?? "")
				) {
					response.writeHead(400);
					response.end();
					return;
				}
				const headers = {
					...request.headers,
					host: authority,
					"x-forwarded-host": authority,
					"x-forwarded-proto": "https",
					"x-forwarded-port": new URL(base).port,
					"x-forwarded-for": "127.0.0.1",
				};
				delete headers.connection;
				const upstream = http.request(
					{
						hostname: "127.0.0.1",
						port,
						path: request.url,
						method: request.method,
						headers,
						timeout: 15000,
					},
					(incoming) => {
						response.writeHead(incoming.statusCode ?? 502, incoming.headers);
						incoming.pipe(response);
						incoming.on("error", () => response.destroy());
					},
				);
				upstream.on("timeout", () => upstream.destroy());
				upstream.on("error", () => {
					if (!response.headersSent) response.writeHead(503);
					response.end();
				});
				request.on("aborted", () => upstream.destroy());
				request.pipe(upstream);
			},
		);
		relay.requestTimeout = 30000;
		relay.headersTimeout = 10000;
		relay.on("upgrade", (_request, socket) => socket.destroy());
		relay.listen(0, "127.0.0.1");
		await once(relay, "listening");
		base = `https://127.0.0.1:${relay.address().port}`;
		browser = await chromium.launch({
			headless: true,
			args: ["--disable-dev-shm-usage"],
		});
		// Only this task-owned UI uses a generated self-signed test certificate.
		const context = await browser.newContext({ ignoreHTTPSErrors: true });
		const page = await context.newPage();
		page.on("pageerror", () => {
			pageError = true;
		});
		page.on("response", (response) => {
			const url = new URL(response.url());
			if (url.origin === base && url.pathname.startsWith("/api/"))
				requests.push({ path: url.pathname, status: response.status() });
		});
		async function visit(path) {
			await page.goto(base + path);
			await page.getByText("QUALIFICATION ONLY", { exact: false }).waitFor();
		}
		async function post(action, body) {
			return page.evaluate(
				async ({ action, body }) => {
					const csrf = await (
						await fetch("/api/auth/csrf", { cache: "no-store" })
					).json();
					return (
						await fetch(`/api/auth/${action}`, {
							method: "POST",
							headers: {
								"Content-Type": "application/json",
								[csrf.headerName]: csrf.token,
							},
							body: JSON.stringify(body),
							cache: "no-store",
						})
					).status;
				},
				{ action, body },
			);
		}
		async function login(value) {
			await visit("/login");
			await page.getByLabel("Email address", { exact: true }).fill(email);
			await page.getByLabel("Password", { exact: true }).fill(value);
			await page.getByRole("button", { name: "Log in", exact: true }).click();
		}
		await group("configured-real-backend-forms", async () => {
			for (const width of [375, 768, 1280]) {
				await page.setViewportSize({ width, height: 900 });
				for (const path of [
					"/register",
					"/login",
					"/verify-email",
					"/recover-account",
					"/reset-password",
				]) {
					await visit(path);
					assert.equal(await page.locator("main").count(), 1);
					assert.equal(await page.locator("h1").count(), 1);
					assert.ok(
						await page.evaluate(
							() => document.documentElement.scrollWidth <= innerWidth,
						),
					);
				}
			}
			assert.ok(
				await page
					.getByRole("button", { name: /Google sign-in unavailable/ })
					.isDisabled(),
			);
			assert.ok(
				await page
					.getByRole("button", { name: /Facebook Login unavailable/ })
					.isDisabled(),
			);
		});
		await group("registration-postgres-and-private-test-mail", async () => {
			await visit("/register");
			await page.getByLabel("Email address", { exact: true }).fill(email);
			await page.getByLabel("Password", { exact: true }).fill(password);
			await page
				.getByLabel(
					"I acknowledge the configured privacy notice reference shown above.",
				)
				.check();
			await page
				.getByRole("button", { name: "Create account", exact: true })
				.click();
			await page
				.getByText("If this request can proceed,", { exact: false })
				.waitFor();
			assert.ok(
				(await control({ op: "assert-state", email, phase: "REGISTERED" }))
					.ok === true,
			);
			const mail = await control({
				op: "mail",
				email,
				purpose: "VERIFY_EMAIL",
			});
			assert.ok(
				typeof mail.token === "string" && /^[0-9a-f]{64}$/.test(mail.token),
				"Private verification capability missing",
			);
			verificationToken = mail.token;
		});
		await group(
			"verification-single-use-and-pending-login-denial",
			async () => {
				await login(password);
				await page
					.getByText("Login was not accepted.", { exact: false })
					.waitFor();
				assert.equal(
					await post("email-verifications", {
						commandId: crypto.randomUUID(),
						token: verificationToken,
						password: "Wrong registration intent phrase!",
					}),
					401,
					"Token alone cannot activate an attacker-chosen password",
				);
				await visit("/verify-email");
				const registrationCount = requests.filter(
					(request) => request.path === "/api/auth/registrations",
				).length;
				const requestAgain = page.getByRole("link", {
					name: "Request another verification message",
					exact: true,
				});
				assert.equal(await requestAgain.getAttribute("href"), "/register");
				await requestAgain.click();
				await page
					.getByRole("heading", { name: "Create an account", exact: true })
					.waitFor();
				assert.equal(new URL(page.url()).pathname, "/register");
				assert.equal(new URL(page.url()).search, "");
				assert.equal(
					requests.filter(
						(request) => request.path === "/api/auth/registrations",
					).length,
					registrationCount,
					"Navigation must not automatically resend a request",
				);
				await visit("/verify-email");
				await page
					.getByLabel("Private email verification token", { exact: true })
					.fill(verificationToken);
				await page
					.getByLabel("Registration password", { exact: true })
					.fill(password);
				await page
					.getByRole("button", { name: "Verify email", exact: true })
					.click();
				await page
					.getByText("Email verification confirmed.", { exact: false })
					.waitFor();
				assert.ok(
					(await control({ op: "assert-state", email, phase: "VERIFIED" }))
						.ok === true,
				);
				assert.ok(
					[400, 409].includes(
						await post("email-verifications", {
							commandId: crypto.randomUUID(),
							token: verificationToken,
							password,
						}),
					),
				);
				verificationToken = "";
			},
		);
		await group("login-own-account-and-session-security", async () => {
			await login(password);
			await page.getByText("Login confirmed.", { exact: false }).waitFor();
			const cookie = (await context.cookies()).find(
				(c) => c.name === "CINENEST_SESSION",
			);
			assert.ok(
				cookie?.secure && cookie.httpOnly && cookie.sameSite === "Lax",
				"Secure session cookie required",
			);
			await page.goto(`${base}/account`);
			await page.getByRole("button", { name: /Check session/ }).click();
			await page.getByText("Session confirmed by server").waitFor();
			const own = await page.evaluate(async () => {
				const response = await fetch("/api/accounts/me");
				return { status: response.status, body: await response.json() };
			});
			assert.equal(own.status, 200);
			assert.deepEqual(Object.keys(own.body).sort(), [
				"accountId",
				"eligibility",
			]);
		});
		const recoveryContext = await browser.newContext({
			ignoreHTTPSErrors: true,
		});
		const recoveryPage = await recoveryContext.newPage();
		await group("generic-recovery-request-and-private-test-mail", async () => {
			await recoveryPage.goto(`${base}/recover-account`);
			await recoveryPage
				.getByText("QUALIFICATION ONLY", { exact: false })
				.waitFor();
			await recoveryPage
				.getByLabel("Email address", { exact: true })
				.fill(email);
			await recoveryPage
				.getByRole("button", { name: "Request recovery", exact: true })
				.click();
			await recoveryPage
				.getByText("If this request can proceed,", { exact: false })
				.waitFor();
			const mail = await control({
				op: "mail",
				email,
				purpose: "RECOVER_ACCOUNT",
			});
			assert.ok(
				typeof mail.token === "string" && /^[0-9a-f]{64}$/.test(mail.token),
				"Private recovery capability missing",
			);
			recoveryToken = mail.token;
		});
		await group("reset-invalidates-old-sessions-and-password", async () => {
			await recoveryPage.goto(`${base}/reset-password`);
			await recoveryPage
				.getByText("QUALIFICATION ONLY", { exact: false })
				.waitFor();
			await recoveryPage
				.getByLabel("Private recovery token", { exact: true })
				.fill(recoveryToken);
			await recoveryPage
				.getByLabel("New password", { exact: true })
				.fill(newPassword);
			await recoveryPage
				.getByRole("button", { name: "Reset password", exact: true })
				.click();
			await recoveryPage
				.getByText("Password reset confirmed.", { exact: false })
				.waitFor();
			recoveryToken = "";
			assert.ok(
				(await control({ op: "assert-state", email, phase: "RESET" })).ok ===
					true,
			);
			assert.equal(
				await page.evaluate(
					async () =>
						(await fetch("/api/accounts/me", { cache: "no-store" })).status,
				),
				401,
			);
			assert.equal(
				await recoveryPage.evaluate(
					async () =>
						(await fetch("/api/accounts/me", { cache: "no-store" })).status,
				),
				401,
			);
			await login(password);
			await page
				.getByText("Login was not accepted.", { exact: false })
				.waitFor();
			await login(newPassword);
			await page.getByText("Login confirmed.", { exact: false }).waitFor();
		});
		await group(
			"csrf-command-replay-conflict-and-no-secret-storage",
			async () => {
				assert.equal(
					await page.evaluate(
						async () =>
							(
								await fetch("/api/auth/registrations", {
									method: "POST",
									headers: { "Content-Type": "application/json" },
									body: "{}",
								})
							).status,
					),
					403,
				);
				const id = crypto.randomUUID();
				const csrf = await page.evaluate(async () =>
					(await fetch("/api/auth/csrf")).json(),
				);
				const body = {
					commandId: id,
					email: "duplicate-browser@qualification.invalid",
					password,
					privacyRevision: csrf.privacyRevision,
				};
				assert.equal(await post("registrations", body), 202);
				assert.equal(await post("registrations", body), 202);
				assert.equal(
					await post("registrations", { ...body, password: newPassword }),
					409,
				);
				assert.ok(
					(
						await control({
							op: "assert-state",
							email: body.email,
							phase: "REGISTERED",
						})
					).ok === true,
				);
				assert.ok(
					await page.evaluate(
						() => localStorage.length === 0 && sessionStorage.length === 0,
					),
				);
				assert.equal(new URL(page.url()).search, "");
				assert.equal(new URL(page.url()).hash, "");
				assert.ok(!pageError, "Browser application error occurred");
			},
		);
		async function bankControl(body) {
			const response = await fetch(new URL("/bank-control", controlOrigin), {
				method: "POST",
				headers: {
					"Content-Type": "application/json",
					"X-Cinenest-Test-Control": controlKey,
				},
				body: JSON.stringify(body),
				signal: AbortSignal.timeout(10000),
			});
			const value = await response.json();
			if (response.status !== 200) {
				const category =
					typeof value.failureCategory === "string" &&
					/^(SQL_STATE_[A-Z0-9]{5}|FIXTURE_REJECTED)$/.test(
						value.failureCategory,
					)
						? value.failureCategory
						: "FIXTURE_REJECTED";
				await writeFile(
					`${run}/bank-control-failure.json`,
					JSON.stringify({ status: response.status, category }),
					{ mode: 0o600, flag: "wx" },
				);
			}
			assert.equal(response.status, 200);
			return value;
		}
		async function bankApi(target, path, body) {
			return target.evaluate(
				async ({ path, body }) => {
					const h = {};
					if (body) {
						const admin = path.match(
							/^\/api\/admin\/venues\/[a-f0-9-]{36}\/bank\/trusted/,
						);
						const csrf = await (
							await fetch(admin ? admin[0] + "/csrf" : "/api/bank/trusted/csrf")
						).json();
						h["X-CSRF-TOKEN"] = csrf.token;
						h["Content-Type"] = "application/json";
					}
					const r = await fetch(path, {
						method: body ? "POST" : "GET",
						headers: h,
						body: body ? JSON.stringify(body) : undefined,
						cache: "no-store",
					});
					let value;
					try {
						value = await r.json();
					} catch {
						value = null;
					}
					return { status: r.status, value };
				},
				{ path, body },
			);
		}
		let bankData,
			requestId,
			creditId,
			verifierContext,
			verifierPage,
			allocatorContext,
			allocatorPage,
			allocation,
			bookingId,
			admissionContext,
			admissionPage,
			cleaningCase;
		await group(
			"customer-package-availability-owned-hold-quotation",
			async () => {
				bankData = await bankControl({ op: "catalog" });
				await page.goto(base + `/rooms/${bankData.roomId}`);
				await page
					.getByLabel("Customer start in venue local time", { exact: true })
					.fill(bankData.localStart);
				await page
					.getByLabel("Customer duration (minutes)", { exact: true })
					.fill("180");
				await page.getByLabel("Guests", { exact: true }).fill("5");
				await page
					.getByRole("button", {
						name: "Check inventory (no hold)",
						exact: true,
					})
					.click();
				await page
					.getByLabel("Published package", { exact: false })
					.selectOption(bankData.versionId);
				await page
					.getByRole("button", {
						name: "Create temporary inventory hold",
						exact: true,
					})
					.click();
				await page
					.getByRole("button", {
						name: "Create booking quotation",
						exact: true,
					})
					.waitFor();
				await page
					.getByRole("button", {
						name: "Create booking quotation",
						exact: true,
					})
					.click();
				await page
					.getByRole("heading", { name: "Manual bank workflow", exact: true })
					.waitFor();
				const actual = await bankControl({ op: "qualify-quote" });
				bankData.termsId = actual.quoteId;
				assert.equal(
					await page
						.getByLabel("Issued quotation / terms reference", { exact: true })
						.inputValue(),
					actual.quoteId,
				);
			},
		);
		await group("customer-bank-request-and-private-claim", async () => {
			await page.goto(base + "/bank?trusted=1");
			await page
				.getByRole("heading", { name: "Manual bank workflow" })
				.waitFor();
			await page
				.getByLabel("Venue reference", { exact: true })
				.fill(bankData.venueId);
			await page
				.getByLabel("Issued quotation / terms reference", { exact: true })
				.fill(bankData.termsId);
			await page
				.getByRole("button", { name: "Review current quotation", exact: true })
				.click();
			await page
				.getByLabel("I accept the displayed quotation and commercial terms", {
					exact: true,
				})
				.check();
			await page
				.getByRole("button", { name: "Create bank request", exact: true })
				.click();
			await page
				.getByRole("heading", { name: "Request status", exact: true })
				.waitFor();
			let result = await bankApi(page, "/api/bank/trusted/requests");
			assert.equal(result.status, 200);
			assert.equal(result.value.length, 1);
			requestId = result.value[0].requestId;
			assert.equal(result.value[0].bookingStatus, "NOT_CONFIRMED");
			await page
				.getByLabel("Amount in minor units", { exact: true })
				.fill("330000");
			await page
				.getByLabel("Declared payment time", { exact: true })
				.fill("2026-11-27T12:00");
			const png = await page.evaluate(() => {
				const c = document.createElement("canvas");
				c.width = 8;
				c.height = 8;
				c.getContext("2d").fillRect(0, 0, 8, 8);
				return c.toDataURL("image/png").split(",")[1];
			});
			await page.getByLabel("Private receipt", { exact: false }).setInputFiles({
				name: "SYNTHETIC_TEST_ONLY.png",
				mimeType: "image/png",
				buffer: Buffer.from(png, "base64"),
			});
			await page
				.getByRole("button", { name: "Submit claim", exact: false })
				.click();
			await page
				.getByText("SUBMITTED_NOT_BANK_CREDIT", { exact: false })
				.waitFor();
			result = await bankApi(page, `/api/bank/trusted/requests/${requestId}`);
			assert.equal(result.value.allocatedMinor, "0");
			assert.equal(result.value.bookingStatus, "NOT_CONFIRMED");
			assert.equal(result.value.qualificationOnly, true);
		});
		async function staffBrowser(role) {
			await bankControl({ op: "staff-role", role });
			const c = await browser.newContext({ ignoreHTTPSErrors: true });
			const p = await c.newPage();
			staffPages.push(p);
			p.on("response", async (r) => {
				const u = new URL(r.url());
				if (
					[staffOrigin.origin].includes(u.origin) &&
					[
						"/oauth2/authorization/cinenest",
						"/login/oauth2/code/cinenest",
						"/login",
						"/",
					].includes(u.pathname)
				)
					staffProtocol.push({ path: u.pathname, status: r.status() });
				if (
					u.origin === base &&
					u.pathname.endsWith("/guest-roster") &&
					r.status() === 200
				) {
					try {
						rosterDiagnostics.push(
							cinemaRosterDiagnostics(await r.json(), bookingId),
						);
					} catch {
						rosterDiagnostics.push({ parse: false });
					}
				}
				if (u.origin === base && u.pathname.startsWith("/api/"))
					requests.push({ path: u.pathname, status: r.status() });
			});
			p.on("pageerror", (error) => {
				clientErrors.push(cinemaClientError(error));
				pageError = true;
			});
			activeStep = "STAFF_OAUTH_NAVIGATION";
			const callback = p.waitForResponse(
				(r) => {
					const u = new URL(r.url());
					return (
						u.origin === staffOrigin.origin &&
						u.pathname === "/login/oauth2/code/cinenest"
					);
				},
				{ timeout: 10000 },
			);
			const [response, navigationError] = await Promise.all([
				callback,
				p.goto(staffOrigin.origin + "/oauth2/authorization/cinenest").then(
					() => null,
					(error) => error,
				),
			]);
			const callbackUrl = new URL(response.url());
			const completion = verifyStaffOAuthCompletion(
				{
					origin: callbackUrl.origin,
					path: callbackUrl.pathname,
					status: response.status(),
					navigationFailure:
						navigationError === null
							? null
							: sanitizedBankBrowserFailure(navigationError),
				},
				staffOrigin.origin,
			);
			staffProtocol.push({
				path: callbackUrl.pathname,
				status: completion.callbackStatus,
				navigationAbortObserved: completion.navigationAbortObserved,
			});
			const staffCookie = (await c.cookies()).find(
				(cookie) => cookie.name === "CINENEST_SESSION",
			);
			assert.ok(
				staffCookie?.secure &&
					staffCookie.httpOnly &&
					staffCookie.sameSite === "Lax",
				"Protected staff session cookie required",
			);
			activeStep = "STAFF_ADMIN_UI_NAVIGATION";
			await p.goto(base + `/admin/bank?trusted=1&venue=${bankData.venueId}`);
			activeStep = "STAFF_BANK_WORKFLOW_HEADING";
			await p.getByRole("heading", { name: "Manual bank workflow" }).waitFor();
			return [c, p];
		}
		await group("protected-credit-and-independent-review", async () => {
			[verifierContext, verifierPage] = await staffBrowser("bank-verifier");
			await verifierPage
				.getByLabel("Protected bank movement reference", { exact: true })
				.fill(bankData.movementId);
			await verifierPage
				.getByRole("button", {
					name: "Retrieve protected bank-side credit",
					exact: true,
				})
				.click();
			await verifierPage
				.getByText("Recorded. Review the actual state", { exact: false })
				.waitFor();
			const finance = await bankApi(
				verifierPage,
				`/api/admin/venues/${bankData.venueId}/bank/trusted/finance`,
			);
			assert.equal(finance.status, 200);
			assert.equal(finance.value.credits.length, 1);
			creditId = finance.value.credits[0].creditId;
			await verifierPage
				.getByLabel("Request reference", { exact: true })
				.fill(requestId);
			await verifierPage
				.getByRole("button", { name: "Refresh bank status", exact: true })
				.click();
			await verifierPage
				.getByRole("heading", { name: "Request status", exact: true })
				.waitFor();
			await verifierPage
				.getByLabel("Credit reference", { exact: true })
				.fill(creditId);
			await verifierPage
				.getByRole("button", {
					name: "Record independent credit review",
					exact: true,
				})
				.click();
			await verifierPage
				.getByText("Recorded. Review the actual state", { exact: false })
				.waitFor();
			const deny = await bankApi(
				verifierPage,
				`/api/admin/venues/${bankData.venueId}/bank/trusted/requests/${requestId}/allocations`,
				{
					commandKey: crypto.randomUUID(),
					creditId,
					amountMinor: "330000",
					expectedRevision: 2,
				},
			);
			assert.equal(deny.status, 403);
		});
		await group("independent-allocation-and-booking-persistence", async () => {
			[allocatorContext, allocatorPage] = await staffBrowser("bank-allocator");
			const root = `/api/admin/venues/${bankData.venueId}/bank/trusted`;
			const observed = await bankApi(
				allocatorPage,
				`${root}/requests/${requestId}`,
			);
			assert.equal(observed.status, 200);
			assert.equal(observed.value.revision, 2);
			allocation = {
				commandKey: crypto.randomUUID(),
				creditId,
				amountMinor: "330000",
				expectedRevision: 2,
			};
			await bankControl({ op: "audit-deny" });
			const failed = await bankApi(
				allocatorPage,
				`${root}/requests/${requestId}/allocations`,
				allocation,
			);
			assert.equal(failed.status, 503);
			assert.equal(
				(await bankControl({ op: "audit-restore-and-assert" })).ok,
				true,
			);
			const first = await bankApi(
				allocatorPage,
				`${root}/requests/${requestId}/allocations`,
				allocation,
			);
			assert.equal(first.status, 200);
			assert.equal(first.value.bookingStatus, "CONFIRMED");
			bookingId = first.value.bookingId;
			assert.equal(first.value.physicalReadiness, "UNVERIFIED");
			const retry = await bankApi(
				allocatorPage,
				`${root}/requests/${requestId}/allocations`,
				allocation,
			);
			assert.equal(retry.status, 200);
			assert.equal(retry.value.bookingId, first.value.bookingId);
			assert.equal((await bankControl({ op: "assert-bank" })).ok, true);
			await allocatorPage
				.getByLabel("Request reference", { exact: true })
				.fill(requestId);
			await allocatorPage
				.getByRole("button", { name: "Refresh bank status", exact: true })
				.click();
			await allocatorPage
				.getByText("Booking: CONFIRMED", { exact: false })
				.waitFor();
		});
		await group(
			"bank-replay-cross-venue-and-no-physical-certification",
			async () => {
				const root = `/api/admin/venues/${bankData.venueId}/bank/trusted`;
				assert.equal(
					(
						await bankApi(
							allocatorPage,
							`${root}/requests/${requestId}/allocations`,
							{ ...allocation, amountMinor: "1" },
						)
					).status,
					409,
				);
				assert.equal(
					(
						await bankApi(
							allocatorPage,
							`/api/admin/venues/${crypto.randomUUID()}/bank/trusted/requests`,
						)
					).status,
					403,
				);
				// Customer and staff sessions use separate backend realms; no staff authentication.
				assert.equal((await bankApi(page, `${root}/finance`)).status, 401);
				await bankControl({ op: "revoke-verifier" });
				assert.equal(
					(
						await bankApi(
							allocatorPage,
							`${root}/requests/${requestId}/allocations`,
							allocation,
						)
					).status,
					403,
				);
				// The deliberate wrong-realm probe invalidates this shared JDBC session.
				// Restore authentication through the real UI, never by injecting a cookie.
				await login(newPassword);
				await page.getByText("Login confirmed.", { exact: false }).waitFor();
				const observed = await bankApi(
					page,
					`/api/bank/trusted/requests/${requestId}`,
				);
				assert.equal(observed.status, 200);
				assert.equal(observed.value.physicalReadiness, "UNVERIFIED");
				assert.equal(observed.value.qualificationOnly, true);
				assert.equal((await bankControl({ op: "assert-bank" })).allocations, 1);
				assert.ok(!pageError);
				await verifierContext.close();
				await allocatorContext.close();
			},
		);

		async function cinemaApi(p, path, body) {
			return p.evaluate(
				async ({ path, body, venue, booking }) => {
					const headers = {};
					if (body) {
						const c = await fetch(
							`/api/admin/venues/${venue}/bookings/${booking}/guest-decisions`,
							{ cache: "no-store", redirect: "error" },
						);
						if (!c.ok) return { status: c.status };
						headers["X-CSRF-TOKEN"] = (await c.json()).token;
						headers["Content-Type"] = "application/json";
					}
					const r = await fetch(path, {
						method: body ? "POST" : "GET",
						headers,
						body: body ? JSON.stringify(body) : undefined,
						cache: "no-store",
						redirect: "error",
					});
					let value;
					try {
						value = await r.json();
					} catch {
						value = null;
					}
					return { status: r.status, value };
				},
				{ path, body, venue: bankData.venueId, booking: bookingId },
			);
		}
		let guestRows;
		await group(
			"same-booking-guest-roster-capacity-and-ownership",
			async () => {
				await page.goto(base + `/bookings/${bookingId}`);
				await page
					.getByRole("heading", { name: "Guest roster", exact: true })
					.waitFor();
				await page
					.getByRole("button", { name: "Register booker", exact: true })
					.click();
				for (let i = 1; i <= 4; i++) {
					await page
						.getByLabel("Companion label", { exact: true })
						.fill(`SYNTHETIC-${i}`);
					await page
						.getByRole("button", { name: "Add companion", exact: true })
						.click();
					await page
						.getByText(`SYNTHETIC-${i} · eligibility unverified`, {
							exact: false,
						})
						.waitFor();
				}
				const own = await bankApi(page, `/api/bookings/${bookingId}`);
				assert.equal(own.status, 200);
				assert.equal(own.value.bookingId, bookingId);
				assert.equal(own.value.state, "CONFIRMED");
				assert.equal(own.value.purchase.amountMinor, "330000");
				const rows = await bankApi(
					page,
					`/api/bookings/${bookingId}/guest-roster`,
				);
				assert.equal(rows.status, 200);
				assert.equal(rows.value.count, 5);
				assert.equal(rows.value.remaining, 0);
				guestRows = rows.value;
				const overflow = await bankApi(
					page,
					`/api/bookings/${bookingId}/guest-roster/companions`,
					{
						commandKey: crypto.randomUUID(),
						bookingRevision: 1,
						revision: guestRows.revision,
						label: "SYNTHETIC-5",
					},
				);
				assert.equal(overflow.status, 409);
				assert.equal(
					(await bankApi(page, `/api/bookings/${crypto.randomUUID()}`)).status,
					404,
				);
			},
		);
		await group("guest-evidence-and-staff-admission", async () => {
			[admissionContext, admissionPage] = await staffBrowser("admission");
			const root = `/api/admin/venues/${bankData.venueId}/bookings/${bookingId}`;
			const initial = await cinemaApi(admissionPage, root + "/guest-admission");
			assert.equal(initial.status, 200);
			assert.equal(initial.value.status, "PENDING_VERIFICATION");
			assert.equal(
				(
					await cinemaApi(admissionPage, root + "/guest-check-in", {
						commandKey: crypto.randomUUID(),
						roomId: bankData.roomId,
						bookingRevision: 1,
						rosterRevision: guestRows.revision,
					})
				).status,
				409,
			);
			const [reviewContext, reviewPage] = await staffBrowser("guest-reviewer");
			await reviewPage.goto(
				base + `/admin/bookings/venues/${bankData.venueId}/${bookingId}`,
			);
			await reviewPage
				.getByRole("heading", { name: "Guest eligibility", exact: true })
				.waitFor();
			for (const g of guestRows.entries) {
				await reviewPage
					.getByLabel("Guest", { exact: true })
					.selectOption(g.id);
				await reviewPage
					.getByLabel("Protected evidence reference", { exact: true })
					.fill("SYNTHETIC_TEST_ONLY_" + g.id);
				const response = reviewPage.waitForResponse(
					(r) =>
						r.url().endsWith("/guest-decisions") &&
						r.request().method() === "POST",
				);
				await reviewPage
					.getByRole("button", { name: "Record eligible review", exact: true })
					.click();
				assert.equal((await response).status(), 200);
			}
			const assessed = await cinemaApi(
				admissionPage,
				root + "/guest-admission",
			);
			assert.equal(assessed.status, 200);
			assert.equal(assessed.value.status, "ELIGIBLE_FOR_STAFF_REVIEW");
			assert.equal(assessed.value.physicalEntryAuthorized, false);
			await reviewContext.close();
			// Wait for the real purchased window;no database clock manipulation or bypass.
			const delay = Date.parse(bankData.sessionStart) - Date.now() + 1000;
			if (delay > 0) {
				assert.ok(delay < 300000);
				await new Promise((r) => setTimeout(r, delay));
			}
			await admissionContext.close();
			[admissionContext, admissionPage] = await staffBrowser("admission");
			await admissionPage.goto(
				base + `/admin/bookings/venues/${bankData.venueId}/${bookingId}`,
			);
			await admissionPage
				.getByRole("button", { name: "Record staff check-in", exact: true })
				.waitFor();
			const response = admissionPage.waitForResponse(
				(r) =>
					r.url().endsWith("/guest-check-in") &&
					r.request().method() === "POST",
			);
			await admissionPage
				.getByRole("button", { name: "Record staff check-in", exact: true })
				.click();
			assert.equal((await response).status(), 200);
		});
		await group("session-start-checkout-and-cleaning-handoff", async () => {
			const response = admissionPage.waitForResponse(
				(r) =>
					r.url().endsWith("/session/starts") &&
					r.request().method() === "POST",
			);
			await admissionPage
				.getByRole("button", { name: "Record START", exact: true })
				.click();
			assert.equal((await response).status(), 200);
			const checkout = admissionPage.waitForResponse(
				(r) =>
					r.url().endsWith("/session/checkouts") &&
					r.request().method() === "POST",
			);
			await admissionPage
				.getByRole("button", { name: "Record CHECKOUT", exact: true })
				.click();
			assert.equal((await checkout).status(), 200);
			const handoff = admissionPage.waitForResponse(
				(r) =>
					r.url().endsWith("/session/cleaning-handoff") &&
					r.request().method() === "POST",
			);
			await admissionPage
				.getByRole("button", {
					name: "Record or recover cleaning handoff",
					exact: true,
				})
				.click();
			const result = await handoff;
			assert.equal(result.status(), 200);
			cleaningCase = (await result.json()).case;
			assert.equal(cleaningCase.physicalReadiness, "UNVERIFIED");
			assert.equal(cleaningCase.booking_id, bookingId);
			await admissionPage
				.getByLabel("Assigned cleaner reference", { exact: true })
				.fill(bankData.cleanerId);
			const assigned = admissionPage.waitForResponse(
				(r) =>
					r.url().endsWith("/assignments") && r.request().method() === "POST",
			);
			await admissionPage
				.getByRole("button", { name: "Assign cleaner", exact: true })
				.click();
			assert.equal((await assigned).status(), 200);
		});
		await group(
			"independent-cleaning-review-and-physical-boundary",
			async () => {
				const [cleanContext, cleanPage] = await staffBrowser("cleaner");
				const root = `/api/admin/venues/${bankData.venueId}/operations/cases/${cleaningCase.case_id}`;
				let current = await cinemaApi(cleanPage, root);
				assert.equal(current.status, 200);
				let outcome = await cinemaApi(cleanPage, root + "/acknowledgements", {
					commandKey: crypto.randomUUID(),
					expectedVersion: current.value.revision,
				});
				assert.equal(outcome.status, 200);
				current = outcome;
				for (const item of current.value.checklist) {
					outcome = await cinemaApi(cleanPage, root + "/checklist", {
						commandKey: crypto.randomUUID(),
						expectedVersion: current.value.revision,
						item,
						asserted: true,
					});
					assert.equal(outcome.status, 200);
					current = outcome;
				}
				outcome = await cinemaApi(cleanPage, root + "/completion-assertions", {
					commandKey: crypto.randomUUID(),
					expectedVersion: current.value.revision,
				});
				assert.equal(outcome.status, 200);
				current = outcome;
				assert.equal(
					(
						await cinemaApi(cleanPage, root + "/reviews", {
							commandKey: crypto.randomUUID(),
							expectedVersion: current.value.revision,
						})
					).status,
					403,
				);
				const [reviewContext, reviewPage] =
					await staffBrowser("turnover-reviewer");
				outcome = await cinemaApi(reviewPage, root + "/reviews", {
					commandKey: crypto.randomUUID(),
					expectedVersion: current.value.revision,
				});
				assert.equal(outcome.status, 200);
				assert.equal(outcome.value.state, "RESOLVED");
				assert.equal(outcome.value.physicalReadiness, "UNVERIFIED");
				assert.equal(outcome.value.physicalOccupancy, "UNKNOWN");
				assert.equal(outcome.value.inventoryChanged, false);
				await bankControl({ op: "assert-cinema" });
				assert.ok(!pageError);
				await cleanContext.close();
				await reviewContext.close();
				await admissionContext.close();
			},
		);
		await recoveryContext.close();
		await context.close();
		await writeFile(
			`${run}/browser-results.json`,
			JSON.stringify(
				validateCustomerCredentialBrowserResults({
					status: "PASS",
					groups: results,
					interception: false,
					interceptedRequests: 0,
					cookieInjection: false,
					delivery: "PRIVATE_TEST_MAILBOX_ONLY",
					tls: "Self-signed task UI trust exception only;not production TLS qualification",
					requests,
					screenshots: 0,
				}),
				null,
				2,
			),
			{ mode: 0o600, flag: "wx" },
		);
	} catch (failure) {
		const panels = [];
		for (const p of staffPages.slice(-3)) {
			if (!p.isClosed())
				panels.push({
					lifecycle: await p
						.getByRole("heading", {
							name: "Confirmed booking lifecycle",
							exact: true,
						})
						.count(),
					guestEligibility: await p
						.getByRole("heading", { name: "Guest eligibility", exact: true })
						.count(),
				});
		}
		await writeFile(
			`${run}/browser-results.json`,
			JSON.stringify(
				{
					status: "FAIL",
					failedStage: activeStage,
					failedStep: activeStep,
					cinemaDiagnostics: {
						rosters: rosterDiagnostics.slice(-12),
						clientErrors: clientErrors.slice(-12),
						panels,
					},
					failure: sanitizedBankBrowserFailure(failure),
					staffProtocol,
					groups: results,
					interception: false,
					interceptedRequests: 0,
					requests,
				},
				null,
				2,
			),
			{ mode: 0o600, flag: "wx" },
		).catch(() => {});
		process.exitCode = 1;
	} finally {
		verificationToken = "";
		recoveryToken = "";
		await browser?.close();
		if (relay) {
			relay.closeAllConnections();
			await new Promise((r) => relay.close(r));
		}
		await stopProcess(frontend);
	}
}
if (
	process.argv[1] &&
	import.meta.url === pathToFileURL(resolve(process.argv[1])).href
) {
	await runCustomerCredentialJourney();
}
