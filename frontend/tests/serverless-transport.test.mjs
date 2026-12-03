import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const pkg = JSON.parse(readFileSync(new URL("../package.json", import.meta.url)));
const lock = JSON.parse(readFileSync(new URL("../package-lock.json", import.meta.url)));
const config = JSON.parse(readFileSync(new URL("../wrangler.jsonc", import.meta.url)));
test("adapter preserves the application stack and exact lock", () => {
  assert.equal(pkg.dependencies.next, "16.4.5");
  assert.equal(pkg.dependencies.react, "19.3.1");
  assert.equal(pkg.devDependencies["@opennextjs/cloudflare"], "1.20.19");
  assert.equal(pkg.devDependencies.wrangler, "4.170.0");
  assert.deepEqual(lock.packages[""].devDependencies, pkg.devDependencies);
  for (const [name, value] of Object.entries(lock.packages)) {
    if (name && value.resolved) assert.match(value.integrity ?? "", /^sha512-/);
  }
});
test("configuration exposes no public route or preview host", () => {
  assert.equal(config.workers_dev, false);
  assert.equal(config.preview_urls, false);
  assert.deepEqual(config.routes, []);
  assert.equal(config.vars.CINENEST_STAFF_OIDC_ENABLED, "false");
});
test("explicit CPU ceiling and no secret values", () => {
  assert.equal(config.limits.cpu_ms, 30000);
  assert.deepEqual(Object.keys(config.vars).sort(), ["CINENEST_FRONTEND_REALM", "CINENEST_STAFF_OIDC_ENABLED"]);
});
test("public fetch mode cannot imply private origin authority", () => {
  assert.ok(config.compatibility_flags.includes("global_fetch_strictly_public"));
  assert.equal(config.name, "cinenest-customer-qualification");
});

test("native frontend template is separate per realm and carries no signing or database key", () => {
  const template = readFileSync(new URL("../../deployment/cloud-run/frontend.template.yaml", import.meta.url), "utf8");
  for (const realm of ["customer", "staff"]) {
    assert.ok(template.includes(`name: cinenest-${realm}-frontend-qualification`));
    assert.ok(template.includes(`serviceAccountName: cn-run-${realm}-frontend@`));
  }
  assert.equal((template.match(/value: CLOUD_RUN/g) ?? []).length, 2);
  assert.equal((template.match(/minScale: '0'/g) ?? []).length, 2);
  assert.equal(/SIGNING_JWK|DB_PASSWORD|serviceAccountKey/.test(template), false);
});
