"""Paid career API guard: reserve each actual HTTP attempt in Git before sending.
The dedicated ledger branch is authoritative; cache is an optimization only.
No token, request text or response body is written to the ledger.
"""
import hashlib
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
import subprocess
import time
import requests

ROOT = Path(__file__).resolve().parents[1]
REF = "refs/heads/career-api-usage"
BEIJING = timezone(timedelta(hours=8))
DAILY_HARD = 250
MONTHLY_HARD = 450
CACHE = ROOT / ".career-api-cache"
STATUS = ROOT / "_data/career_api_usage.json"
STOP_CODES = {401, 402, 403}
RETRY_CODES = {429, 500, 502, 503, 504}

class BudgetBlocked(requests.RequestException):
    pass

def clock():
    return datetime.now(BEIJING)

def limits(now, mode="daily"):
    if mode == "deep":
        return 160, 90
    return (20, 10) if now.weekday() == 0 else (8, 4)

def counters(state, now):
    day = now.date().isoformat()
    month = day[:7]
    if state.get("schema") != 1 or not isinstance(state.get("days"), dict) or not isinstance(state.get("months"), dict):
        raise BudgetBlocked("Invalid persistent API ledger; no paid request permitted")
    row = state["days"].get(day, {"search": 0, "fetch": 0})
    monthly = state["months"].get(month, 0)
    if not isinstance(row, dict) or any(type(row.get(k)) is not int or row[k] < 0 for k in ("search", "fetch")) or type(monthly) is not int or monthly < sum(row.values()):
        raise BudgetBlocked("Invalid persistent API counters; no paid request permitted")
    return day, month, row, monthly

def reserve_state(state, endpoint, now, mode="daily"):
    day, month, row, monthly = counters(state, now)
    blocked = state.get("blocked")
    if blocked and blocked.get("day") == day:
        raise BudgetBlocked("PROVIDER_BLOCKED_" + str(blocked.get("status")))
    search_cap, fetch_cap = limits(now, mode)
    cap = {"search": search_cap, "fetch": fetch_cap}[endpoint]
    if sum(row.values()) >= DAILY_HARD or monthly >= MONTHLY_HARD or row[endpoint] >= cap:
        raise BudgetBlocked("BUDGET_LIMIT_" + endpoint.upper())
    row = dict(row)
    row[endpoint] += 1
    state["days"][day] = row
    state["months"][month] = monthly + 1

class GitLedger:
    def __init__(self, root=ROOT):
        self.root = root
    def git(self, *args, input=None):
        p = subprocess.run(["git", "-C", str(self.root), *args], input=input,
                           text=True, capture_output=True, timeout=40, check=False)
        if p.returncode:
            raise BudgetBlocked("Persistent ledger Git operation failed: " + args[0])
        return p.stdout.strip()
    def read(self):
        self.git("fetch", "--no-tags", "origin", REF)
        parent = self.git("rev-parse", "FETCH_HEAD")
        return parent, json.loads(self.git("show", parent + ":usage.json"))
    def write(self, parent, state):
        blob = self.git("hash-object", "-w", "--stdin", input=json.dumps(state, sort_keys=True, indent=2) + "\n")
        tree = self.git("mktree", input="100644 blob " + blob + "\tusage.json\n")
        commit = self.git("-c", "user.name=github-actions[bot]", "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com",
                          "commit-tree", tree, "-p", parent, "-m", "career: reserve or record paid API attempt")
        # Non-fast-forward races fail closed; never force-push the ledger.
        self.git("push", "origin", commit + ":" + REF)

class Budget:
    def __init__(self, ledger=None, mode=None, now=clock):
        self.ledger = ledger or GitLedger()
        self.mode = mode or os.getenv("CAREER_API_MODE", "daily")
        if self.mode not in ("daily", "deep"):
            raise BudgetBlocked("Invalid career API mode")
        self.now = now
        self.state = None
        self.blocked = None
        self.attempts = 0
        self.successes = 0
        self.cache_hits = 0
        self.direct_hits = 0
        self.crawl_hits = 0
        self.errors = {}
    def load(self):
        try:
            parent, state = self.ledger.read()
            counters(state, self.now())
            self.state = state
            return parent, state
        except Exception as exc:
            self.blocked = "LEDGER_UNAVAILABLE"
            raise BudgetBlocked("Persistent ledger unavailable; no paid request permitted") from exc
    def reserve(self, endpoint):
        if self.blocked:
            raise BudgetBlocked(self.blocked)
        parent, state = self.load()
        try:
            reserve_state(state, endpoint, self.now(), self.mode)
            self.ledger.write(parent, state)
        except BudgetBlocked as exc:
            if str(exc).startswith(("PROVIDER_BLOCKED", "Persistent ledger", "Invalid persistent")):
                self.blocked = str(exc)
            raise
        except Exception as exc:
            self.blocked = "LEDGER_UNAVAILABLE"
            raise BudgetBlocked(self.blocked) from exc
        self.state = state
        self.attempts += 1
    def record(self, status):
        if status == 200:
            self.successes += 1
        else:
            key = str(status)
            self.errors[key] = self.errors.get(key, 0) + 1
        if status in STOP_CODES:
            self.blocked = "PROVIDER_BLOCKED_" + str(status)
            parent, state = self.load()
            state["blocked"] = {"day": self.now().date().isoformat(), "status": status}
            self.ledger.write(parent, state)
            self.state = state
    def request(self, sender, endpoint, url, **kwargs):
        self.reserve(endpoint)
        # Default requests adapters do not retry. No redirects: one reservation
        # corresponds to at most one outbound HTTP attempt.
        try:
            response = sender(url, allow_redirects=False, **kwargs)
        except requests.RequestException:
            self.record("NETWORK")
            raise
        self.record(response.status_code)
        if not 200 <= response.status_code < 300:
            raise requests.HTTPError("HTTP " + str(response.status_code), response=response)
        return response
    def summary(self, status=None):
        try:
            _, state = self.load()
            day, month, row, monthly = counters(state, self.now())
            blocked = state.get("blocked") or {}
            if blocked.get("day") == day:
                self.blocked = "PROVIDER_BLOCKED_" + str(blocked["status"])
        except BudgetBlocked:
            day = self.now().date().isoformat()
            row = {"search": None, "fetch": None}
            monthly = None
        return {"checked_at": self.now().isoformat(timespec="seconds"),
                "day": day, "daily_limit": DAILY_HARD, "monthly_limit": MONTHLY_HARD,
                "day_search": row["search"], "day_fetch": row["fetch"],
                "day_total": None if row["search"] is None else row["search"] + row["fetch"],
                "month_total": monthly, "mode": self.mode, "run_attempts": self.attempts,
                "run_http_200": self.successes, "cache_hits": self.cache_hits,
                "direct_hits": self.direct_hits, "crawl_hits": self.crawl_hits,
                "errors": self.errors, "status": self.blocked or status or "OK"}

def cache_key(endpoint, payload):
    return hashlib.sha256(json.dumps([endpoint, payload], sort_keys=True, ensure_ascii=False).encode()).hexdigest()

def cached_json(budget, session, endpoint, payload, timeout, days=None):
    ttl = days if days is not None else (1 if endpoint == "search" else 30)
    path = CACHE / (cache_key(endpoint, payload) + ".json")
    try:
        item = json.loads(path.read_text(encoding="utf-8"))
        age = time.time() - item["at"]
        if 0 <= age < ttl * 86400 and isinstance(item["data"], dict):
            budget.cache_hits += 1
            return item["data"]
    except (OSError, ValueError, KeyError, TypeError):
        pass
    for attempt in range(2):
        try:
            response = budget.request(session.post, endpoint, "https://api.deepseek.com/v1/tools/" + endpoint,
                                      json=payload, timeout=timeout)
            raw = response.json()
            if not isinstance(raw, dict):
                raise ValueError("Invalid API JSON")
            # Cache only public recruitment fields; never store headers or credentials.
            if endpoint == "search":
                if not isinstance(raw.get("results"), list):
                    raise ValueError("Invalid Search result")
                data = {"results": [{k: row.get(k) for k in ("url", "title", "date", "authority", "summary")}
                                    for row in raw["results"] if isinstance(row, dict)]}
            else:
                data = {k: raw.get(k) for k in ("url", "source_url", "final_url", "canonical_url", "title", "content")}
                if not isinstance(data.get("content"), str) or len(data["content"].strip()) < 300:
                    return data  # Do not persist blocked/empty pages.
            CACHE.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps({"at": time.time(), "data": data}, ensure_ascii=False), encoding="utf-8")
            tmp.replace(path)
            return data
        except BudgetBlocked:
            raise
        except requests.RequestException as exc:
            status = exc.response.status_code if exc.response is not None else None
            if attempt or (status is not None and status not in RETRY_CODES):
                raise
            delay = 10
            if status == 429 and exc.response is not None:
                try:
                    delay = min(60, max(10, int(exc.response.headers.get("Retry-After", 10))))
                except ValueError:
                    pass
            time.sleep(delay)
    raise RuntimeError("unreachable")

def publish_summary(summary):
    STATUS.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
