const JSON_HEADERS = { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" };
const ALLOWED_GROUPS = new Set(["soe", "foreign", "listed", "research", "postdoc", "parttime"]);
const ALLOWED_GRADES = new Set(["", "A", "B", "C", "D"]);
const ALLOWED_LABELS = new Set(["原文", "待核实", "面谈", "估算", "UGC信号", "已知"]);
const encoder = new TextEncoder();

function json(data, status = 200, origin = null) {
  const headers = new Headers(JSON_HEADERS);
  if (origin) {
    headers.set("access-control-allow-origin", origin);
    headers.set("vary", "Origin");
    headers.set("access-control-allow-headers", "Authorization, Content-Type");
    headers.set("access-control-allow-methods", "GET, POST, DELETE, OPTIONS");
  }
  return new Response(JSON.stringify(data), { status, headers });
}
function randomToken(bytes = 32) {
  const data = new Uint8Array(bytes);
  crypto.getRandomValues(data);
  return btoa(String.fromCharCode(...data))
    .replace(/\+/g, "-")
    .replace(/\//g, "_")
    .replace(/=+$/g, "");
}
async function digest(value) {
  const hash = await crypto.subtle.digest("SHA-256", encoder.encode(value));
  return Array.from(new Uint8Array(hash), (b) => b.toString(16).padStart(2, "0")).join("");
}
function safeReturnUrl(env) {
  const url = new URL(env.SITE_RETURN_URL);
  if (url.origin !== env.SITE_ORIGIN || url.pathname !== "/career-opportunities/") {
    throw new Error("SITE_RETURN_URL must be the career page on SITE_ORIGIN.");
  }
  return url.toString();
}
function validOrigin(request, env) {
  return request.headers.get("Origin") === env.SITE_ORIGIN;
}
function validSource(value, httpsOnly = false) {
  if (!value) return true;
  if (typeof value !== "string") return false;
  try {
    const url = new URL(value);
    return url.protocol === "https:" || (!httpsOnly && url.protocol === "http:");
  } catch {
    return false;
  }
}
function isOwner(userId, env) {
  return /^[0-9]+$/.test(String(env.ALLOWED_GITHUB_ID || "")) && String(userId) === String(env.ALLOWED_GITHUB_ID);
}
function validateRecord(record) {
  if (!record || typeof record !== "object" || Array.isArray(record)) return "档案格式错误。";
  if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(String(record.id || ""))) return "企业档案 ID 格式错误。";
  if (!String(record.unit || "").trim() || !String(record.location || "").trim()) return "企业全称和工作地点必填。";
  if (!ALLOWED_GROUPS.has(record.group)) return "企业分组不合法。";
  if (!ALLOWED_GRADES.has(record.grade || "")) return "匹配档位不合法。";
  if (record.score !== undefined && (!Number.isFinite(Number(record.score)) || Number(record.score) < 0 || Number(record.score) > 100))
    return "评分必须在 0–100 之间。";
  if (!validSource(record.source_url)) return "主要来源链接格式错误。";
  const dimensions = record.dimensions || {};
  if (typeof dimensions !== "object" || Array.isArray(dimensions)) return "四维证据记录格式错误。";
  for (const key of ["money_and_security", "growth_and_prospects", "environment_and_people", "wellbeing"]) {
    const rows = dimensions[key] || [];
    if (!Array.isArray(rows)) return "四维证据记录格式错误。";
    for (const item of rows) {
      if (!item || typeof item !== "object" || Array.isArray(item)) return "证据记录格式错误。";
      if (!ALLOWED_LABELS.has(item.label)) return "发现不允许的证据标签。";
      if (!String(item.item || "").trim() || !String(item.value || "").trim()) return "证据项目和调研内容不能为空。";
      if (!validSource(item.source_url, item.label === "原文")) return "证据来源链接格式错误。";
      if (item.label === "原文") {
        if (!item.quote || !item.source_url || !item.captured_on) return "原文证据必须包含引文、来源链接和抓取日期。";
        try {
          if (new URL(item.source_url).protocol !== "https:") return "原文来源必须使用 HTTPS 链接。";
        } catch {
          return "原文来源链接格式错误。";
        }
      }
      if (item.label === "UGC信号" && /公司.{0,8}(加班严重|氛围差|管理混乱)/.test(item.value || "")) {
        return "UGC 信号不得直接写成公司事实断言。";
      }
    }
  }
  record.status = "待核实";
  record.reviewed_on = record.reviewed_on || new Date().toISOString().slice(0, 10);
  return null;
}
async function getSession(request, env) {
  const header = request.headers.get("Authorization") || "";
  const token = header.startsWith("Bearer ") ? header.slice(7) : "";
  if (!token || token.length < 30) return null;
  const tokenHash = await digest(token);
  const row = await env.DB.prepare("SELECT user_id, expires_at FROM sessions WHERE token_hash = ? AND expires_at > ?")
    .bind(tokenHash, Math.floor(Date.now() / 1000))
    .first();
  return row && isOwner(row.user_id, env) ? row : null;
}
async function exchangeCode(request, env, origin) {
  const body = await request.json().catch(() => ({}));
  const code = String(body.code || "");
  if (!/^[A-Za-z0-9_-]{30,100}$/.test(code)) return json({ error: "授权码无效或已过期。" }, 400, origin);
  const codeHash = await digest(code);
  const now = Math.floor(Date.now() / 1000);
  const row = await env.DB.prepare("DELETE FROM oauth_codes WHERE code_hash = ? AND expires_at > ? RETURNING user_id").bind(codeHash, now).first();
  if (!row) return json({ error: "授权码已使用或已过期，请重新登录。" }, 401, origin);
  if (!isOwner(row.user_id, env)) return json({ error: "当前账号没有权限。" }, 403, origin);
  const sessionToken = randomToken(40);
  const sessionHash = await digest(sessionToken);
  await env.DB.prepare("INSERT INTO sessions (token_hash, user_id, expires_at, created_at) VALUES (?, ?, ?, ?)")
    .bind(sessionHash, row.user_id, now + 8 * 60 * 60, now)
    .run();
  return json({ token: sessionToken, expires_in: 28800 }, 200, origin);
}
async function handleLogin(request, env) {
  const state = randomToken(24);
  const now = Math.floor(Date.now() / 1000);
  await env.DB.prepare("DELETE FROM oauth_states WHERE expires_at < ?").bind(now).run();
  await env.DB.prepare("INSERT INTO oauth_states (state_hash, expires_at) VALUES (?, ?)")
    .bind(await digest(state), now + 600)
    .run();
  const callback = new URL("/auth/callback", env.WORKER_ORIGIN).toString();
  const authorize = new URL("https://github.com/login/oauth/authorize");
  authorize.searchParams.set("client_id", env.GITHUB_CLIENT_ID);
  authorize.searchParams.set("redirect_uri", callback);
  authorize.searchParams.set("scope", "read:user");
  authorize.searchParams.set("state", state);
  authorize.searchParams.set("allow_signup", "false");
  return new Response(null, {
    status: 302,
    headers: {
      location: authorize.toString(),
      "cache-control": "no-store",
      "set-cookie": "__Host-career_oauth_state=" + state + "; Path=/; Max-Age=600; HttpOnly; Secure; SameSite=Lax",
    },
  });
}
async function handleCallback(request, env) {
  const url = new URL(request.url);
  const code = url.searchParams.get("code") || "";
  const state = url.searchParams.get("state") || "";
  if (!code || !state) return new Response("GitHub OAuth 参数缺失。", { status: 400 });
  const browserState = (request.headers.get("Cookie") || "").match(/(?:^|;\s*)__Host-career_oauth_state=([A-Za-z0-9_-]+)/)?.[1];
  if (!browserState || browserState !== state) return new Response("登录状态与发起浏览器不匹配，请重新登录。", { status: 401 });
  const now = Math.floor(Date.now() / 1000);
  const stateHash = await digest(state);
  const stateRow = await env.DB.prepare("DELETE FROM oauth_states WHERE state_hash = ? AND expires_at > ? RETURNING state_hash")
    .bind(stateHash, now)
    .first();
  if (!stateRow) return new Response("登录状态已失效，请返回网站重新登录。", { status: 401 });

  const tokenResponse = await fetch("https://github.com/login/oauth/access_token", {
    method: "POST",
    headers: { accept: "application/json", "content-type": "application/json" },
    body: JSON.stringify({ client_id: env.GITHUB_CLIENT_ID, client_secret: env.GITHUB_CLIENT_SECRET, code }),
  });
  const tokenData = await tokenResponse.json();
  if (!tokenResponse.ok || !tokenData.access_token) return new Response("GitHub 身份验证失败。", { status: 401 });
  const userResponse = await fetch("https://api.github.com/user", {
    headers: { authorization: "Bearer " + tokenData.access_token, accept: "application/vnd.github+json", "user-agent": "career-private-research" },
  });
  const user = await userResponse.json();
  if (!userResponse.ok || user.login?.toLowerCase() !== env.ALLOWED_GITHUB_LOGIN.toLowerCase()) {
    return new Response("当前 GitHub 账号没有访问个人调研档案的权限。", { status: 403 });
  }
  if (!isOwner(user.id, env)) {
    return new Response("GitHub 账号身份 ID 不匹配，拒绝访问。", { status: 403 });
  }
  const oneTimeCode = randomToken(32);
  await env.DB.prepare("INSERT INTO oauth_codes (code_hash, user_id, expires_at) VALUES (?, ?, ?)")
    .bind(await digest(oneTimeCode), String(user.id), now + 120)
    .run();
  const returnUrl = new URL(safeReturnUrl(env));
  returnUrl.hash = "research_auth_code=" + oneTimeCode;
  return new Response(null, {
    status: 302,
    headers: {
      location: returnUrl.toString(),
      "cache-control": "no-store",
      "set-cookie": "__Host-career_oauth_state=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax",
    },
  });
}
async function api(request, env, origin, url) {
  if (url.pathname === "/auth/exchange" && request.method === "POST") return exchangeCode(request, env, origin);
  if (url.pathname === "/auth/logout" && request.method === "POST") {
    const session = await getSession(request, env);
    if (session) {
      const token = (request.headers.get("Authorization") || "").slice(7);
      await env.DB.prepare("DELETE FROM sessions WHERE token_hash = ?")
        .bind(await digest(token))
        .run();
    }
    return json({ ok: true }, 200, origin);
  }
  const session = await getSession(request, env);
  if (!session) return json({ error: "未登录或登录已过期，请重新登录。" }, 401, origin);
  if (url.pathname === "/api/companies" && request.method === "GET") {
    const result = await env.DB.prepare("SELECT record_json FROM companies WHERE user_id = ? ORDER BY reviewed_on DESC, updated_at DESC")
      .bind(session.user_id)
      .all();
    return json({ companies: (result.results || []).map((row) => JSON.parse(row.record_json)) }, 200, origin);
  }
  if (url.pathname === "/api/companies" && request.method === "POST") {
    const raw = await request.text();
    if (raw.length > 300000) return json({ error: "单份档案超过 300 KB 限制。" }, 413, origin);
    let record;
    try {
      record = JSON.parse(raw);
    } catch {
      return json({ error: "档案 JSON 格式错误。" }, 400, origin);
    }
    const error = validateRecord(record);
    if (error) return json({ error }, 400, origin);
    const now = Math.floor(Date.now() / 1000);
    await env.DB.prepare(
      "INSERT INTO companies (id, user_id, record_json, reviewed_on, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(id, user_id) DO UPDATE SET record_json = excluded.record_json, reviewed_on = excluded.reviewed_on, updated_at = excluded.updated_at"
    )
      .bind(record.id, session.user_id, JSON.stringify(record), record.reviewed_on, now, now)
      .run();
    return json({ ok: true, id: record.id }, 200, origin);
  }
  const match = url.pathname.match(/^\/api\/companies\/([a-z0-9-]+)$/);
  if (match && request.method === "DELETE") {
    await env.DB.prepare("DELETE FROM companies WHERE id = ? AND user_id = ?").bind(match[1], session.user_id).run();
    return json({ ok: true }, 200, origin);
  }
  return json({ error: "Not found" }, 404, origin);
}
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    try {
      if (url.pathname === "/health") {
        const configured = Boolean(env.GITHUB_CLIENT_ID && env.GITHUB_CLIENT_SECRET && isOwner(env.ALLOWED_GITHUB_ID, env));
        const schema = await env.DB.prepare(
          "SELECT COUNT(*) AS count FROM sqlite_master WHERE type = 'table' AND name IN ('companies', 'sessions', 'oauth_states', 'oauth_codes')"
        ).first();
        const ok = configured && Number(schema?.count) === 4;
        return json({ ok, service: "career-private-research" }, ok ? 200 : 503);
      }
      if (url.pathname === "/auth/login" && request.method === "GET") return await handleLogin(request, env);
      if (url.pathname === "/auth/callback" && request.method === "GET") return await handleCallback(request, env);
      const origin = request.headers.get("Origin");
      if (origin && origin !== env.SITE_ORIGIN) return json({ error: "Origin not allowed" }, 403);
      if (request.method === "OPTIONS") {
        if (!validOrigin(request, env)) return json({ error: "Origin not allowed" }, 403);
        return new Response(null, {
          status: 204,
          headers: {
            "access-control-allow-origin": env.SITE_ORIGIN,
            "access-control-allow-headers": "Authorization, Content-Type",
            "access-control-allow-methods": "GET, POST, DELETE, OPTIONS",
            "access-control-max-age": "86400",
            vary: "Origin",
          },
        });
      }
      if (url.pathname.startsWith("/api/") || url.pathname.startsWith("/auth/")) {
        if (!validOrigin(request, env)) return json({ error: "Origin not allowed" }, 403);
        return await api(request, env, env.SITE_ORIGIN, url);
      }
      return json({ error: "Not found" }, 404);
    } catch (error) {
      return json({ error: "服务暂时不可用，请稍后重试。" }, 500, request.headers.get("Origin") === env.SITE_ORIGIN ? env.SITE_ORIGIN : null);
    }
  },
};
