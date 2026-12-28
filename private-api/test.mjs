import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { DatabaseSync } from "node:sqlite";
import { test } from "node:test";
import worker from "./src/index.js";

const site = "https://ly5681672-max.github.io";
const workerOrigin = "https://career-private-research.ly5681672.workers.dev";
const db = new DatabaseSync(":memory:");
db.exec(await readFile(new URL("./migrations/0001_initial.sql", import.meta.url), "utf8"));
const env = {
  SITE_ORIGIN: site,
  SITE_RETURN_URL: site + "/career-opportunities/",
  WORKER_ORIGIN: workerOrigin,
  ALLOWED_GITHUB_LOGIN: "ly5681672-max",
  ALLOWED_GITHUB_ID: "240878860",
  GITHUB_CLIENT_ID: "test-id",
  GITHUB_CLIENT_SECRET: "test-secret",
  DB: {
    prepare(sql) {
      const stmt = db.prepare(sql);
      const bind = (...args) => ({
        first: async () => stmt.get(...args) || null,
        all: async () => ({ results: stmt.all(...args) }),
        run: async () => stmt.run(...args),
      });
      return { bind, ...bind() };
    },
  },
};
function request(path, { method = "GET", origin = site, token, body, cookie } = {}) {
  const headers = {};
  if (origin) headers.Origin = origin;
  if (token) headers.Authorization = "Bearer " + token;
  if (cookie) headers.Cookie = cookie;
  if (body) headers["Content-Type"] = "application/json";
  return worker.fetch(new Request(workerOrigin + path, { method, headers, body: body ? JSON.stringify(body) : undefined }), env);
}
const originalFetch = globalThis.fetch;
let mockUser = { login: "ly5681672-max", id: 240878860 };
globalThis.fetch = async (url) => {
  if (url === "https://github.com/login/oauth/access_token") return Response.json({ access_token: "fake-oauth-token" });
  if (url === "https://api.github.com/user") return Response.json(mockUser);
  throw new Error("Unexpected upstream request");
};
async function beginLogin() {
  const response = await request("/auth/login", { origin: null });
  assert.equal(response.status, 302);
  const state = new URL(response.headers.get("Location")).searchParams.get("state");
  const cookie = response.headers.get("Set-Cookie").split(";")[0];
  assert.match(response.headers.get("Set-Cookie"), /HttpOnly; Secure; SameSite=Lax/);
  return { callback: "/auth/callback?code=test&state=" + state, cookie };
}
async function ownerLogin() {
  mockUser = { login: "ly5681672-max", id: 240878860 };
  const { callback, cookie } = await beginLogin();
  assert.equal((await request(callback, { origin: null })).status, 401);
  const response = await request(callback, { origin: null, cookie });
  assert.equal(response.status, 302);
  assert.equal((await request(callback, { origin: null, cookie })).status, 401);
  const code = new URLSearchParams(new URL(response.headers.get("Location")).hash.slice(1)).get("research_auth_code");
  const result = await request("/auth/exchange", { method: "POST", body: { code } });
  assert.equal(result.status, 200);
  assert.equal((await request("/auth/exchange", { method: "POST", body: { code } })).status, 401);
  return (await result.json()).token;
}
test("privacy, evidence validation, and persistence across independent sessions", async () => {
  try {
    assert.equal((await request("/health", { origin: null })).status, 200);
    assert.equal((await request("/api/companies", { origin: null })).status, 403);
    assert.equal((await request("/api/companies", { origin: "https://example.com" })).status, 403);
    assert.equal((await request("/api/companies")).status, 401);
    assert.equal((await request("/api/companies", { token: "x".repeat(40) })).status, 401);
    assert.equal((await request("/api/companies", { method: "POST", body: {} })).status, 401);
    assert.equal((await request("/api/companies/test-company", { method: "DELETE" })).status, 401);

    mockUser = { login: "other-user", id: 9876 };
    const other = await beginLogin();
    assert.equal((await request(other.callback, { origin: null, cookie: other.cookie })).status, 403);
    mockUser = { login: "ly5681672-max", id: 9876 };
    const impersonation = await beginLogin();
    assert.equal((await request(impersonation.callback, { origin: null, cookie: impersonation.cookie })).status, 403);

    const token = await ownerLogin();
    assert.equal((await request("/api/companies", { token })).status, 200);
    const record = {
      id: "test-company",
      unit: "仅测试企业",
      location: "广州",
      group: "soe",
      status: "在招",
      source_url: "https://example.com/company",
      dimensions: {
        money_and_security: [
          { item: "薪资", value: "测试内容", label: "原文", quote: "模拟引文", source_url: "https://example.com/source", captured_on: "2026-12-28" },
        ],
        growth_and_prospects: [],
        environment_and_people: [],
        wellbeing: [],
      },
    };
    const write = (body) => request("/api/companies", { method: "POST", token, body });
    assert.equal((await write({ ...record, source_url: "javascript:alert(1)" })).status, 400);
    assert.equal((await write({ ...record, dimensions: { money_and_security: [null] } })).status, 400);
    assert.equal((await write({ ...record, dimensions: { money_and_security: [{ item: "薪资", value: "测试", label: "原文" }] } })).status, 400);
    assert.equal((await write(record)).status, 200);
    const read = async (auth) => (await (await request("/api/companies", { token: auth })).json()).companies;
    let result = await read(token);
    assert.equal(result.length, 1);
    assert.equal(result[0].status, "待核实");
    assert.equal(result[0].dimensions.money_and_security[0].quote, "模拟引文");
    const token2 = await ownerLogin();
    assert.notEqual(token, token2);
    assert.deepEqual(await read(token2), result);
    assert.equal((await write({ ...record, unit: "已修改测试企业" })).status, 200);
    result = await read(token2);
    assert.equal(result[0].unit, "已修改测试企业");
    assert.equal(result[0].source_url, record.source_url);
    const privateResponse = await request("/api/companies", { token: token2 });
    assert.equal(privateResponse.headers.get("Cache-Control"), "no-store");
    assert.equal((await request("/auth/logout", { method: "POST", token })).status, 200);
    assert.equal((await request("/api/companies", { token })).status, 401);
    assert.equal((await request("/api/companies/test-company", { method: "DELETE", token: token2 })).status, 200);
    assert.deepEqual(await read(token2), []);
    db.exec("UPDATE sessions SET expires_at = 0");
    assert.equal((await request("/api/companies", { token: token2 })).status, 401);
  } finally {
    globalThis.fetch = originalFetch;
    db.close();
  }
});
