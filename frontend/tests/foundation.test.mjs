import { test } from "node:test";
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { createServer } from "node:net";
import { once } from "node:events";

test("packaged frontend serves an honest foundation and unconfigured synthetic booking API", {
	timeout: 30000,
}, async () => {
	const reservation = createServer();
	reservation.listen(0, "127.0.0.1");
	await once(reservation, "listening");
	const port = reservation.address().port;
	await new Promise((resolve) => reservation.close(resolve));
	const child = spawn(
		process.execPath,
		[
			"node_modules/next/dist/bin/next",
			"start",
			"--hostname",
			"127.0.0.1",
			"--port",
			String(port),
		],
		{ stdio: "pipe" },
	);
	let output = "";
	child.stdout.on("data", (b) => {
		output += b;
	});
	child.stderr.on("data", (b) => {
		output += b;
	});
	try {
		let response;
		for (let i = 0; i < 100; i++) {
			if (child.exitCode !== null) throw new Error(output);
			try {
				response = await fetch(`http://127.0.0.1:${port}`);
				break;
			} catch {
				await new Promise((r) => setTimeout(r, 100));
			}
		}
		assert.ok(response, output);
		assert.equal(response.status, 200);
		const html = await response.text();
		assert.match(html, /<html lang="en"/);
		assert.match(html, /Synthetic environment/);
        assert.match(html, /Production operations are not authorized/);
        assert.doesNotMatch(html, /Development preview/);
		for (const action of [
			"Explore Cinema Rooms",
			"View Available Packages",
			"Start Booking",
		])
			assert.ok(html.includes(action));
		assert.match(html, /Synthetic bookings only/);
		assert.match(html, /Do not transfer real money/);
		assert.doesNotMatch(
			html,
			/Room discovery, reservations and payments will arrive/,
		);
		assert.doesNotMatch(html, /<form/);
		for (const path of [
			"/admin",
			"/admin/components",
			"/account",
			"/admin/account",
		]) {
			const page = await fetch(`http://127.0.0.1:${port}${path}`, { redirect: "manual" });
            if (path.startsWith("/admin")) {
                assert.equal(page.status, 307);
                assert.equal(page.headers.get("location"), "/admin/login");
                assert.match(page.headers.get("cache-control"), /no-store/);
                assert.doesNotMatch(await page.text(), /Your cinema workspace/);
                continue;
            }
			assert.equal(page.status, 200);
			const content = await page.text();
			assert.equal((content.match(/<main[ >]/g) ?? []).length, 1);
			assert.equal((content.match(/<h1[ >]/g) ?? []).length, 1);
		}
		assert.equal(
			(await fetch(`http://127.0.0.1:${port}/api/accounts/me`)).status,
			503,
		);
		assert.equal(response.headers.get("x-powered-by"), null);
		assert.equal(
			(await fetch(`http://127.0.0.1:${port}/api/bookings`)).status,
			503,
		);
	} finally {
		const stopped = once(child, "exit");
		child.kill("SIGTERM");
		await stopped;
	}
});
