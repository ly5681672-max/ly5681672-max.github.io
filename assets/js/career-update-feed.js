/* Public career change feed; read state is local to this browser. */
(() => {
  "use strict";
  const script = document.currentScript;
  const root = document.querySelector("#career-unified-planning, #career-workbench");
  if (!script || !root) return;
  const nav = root.querySelector(".career-wb-nav");
  const dash = root.querySelector("#career-dashboard");
  const base = new URL("../../", script.src);
  const storageKey = "career-workbench-updates-read-v1";
  const moduleNames = {
    jobs: "研发岗位",
    counselor: "高校辅导员",
    calendar: "投递日历",
    enterprises: "目标单位",
    prepare: "面试准备",
    tracking: "跟进记录",
    archive: "调研与证据",
    rules: "职业定位与规则",
    notices: "招聘通知",
    alumni: "同方向就业去向",
  };
  const labels = { new: "新增", change: "已更新", removed: "移出清单", deadline: "临近截止" };
  let events = [],
    read = new Set(),
    onlyUnread = true,
    limit = 3,
    days = 30,
    partial = false,
    ready = false,
    local = true;
  function el(tag, cls, content) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (content != null) e.textContent = content;
    return e;
  }
  function button(content, cls) {
    const b = el("button", cls, content);
    b.type = "button";
    return b;
  }
  function loadRead() {
    try {
      const saved = JSON.parse(localStorage.getItem(storageKey) || "[]");
      read = new Set(Array.isArray(saved) ? saved.filter((x) => typeof x === "string") : []);
      local = true;
    } catch (_) {
      local = false;
    }
  }
  function save() {
    try {
      // Merge another tab's marks; cap historical IDs without dropping the current feed.
      const saved = JSON.parse(localStorage.getItem(storageKey) || "[]");
      if (Array.isArray(saved))
        saved.forEach((x) => {
          if (typeof x === "string") read.add(x);
        });
      const active = events.filter((e) => read.has(e.id)).map((e) => e.id);
      const rest = [...read].filter((id) => !active.includes(id)).slice(-1000);
      localStorage.setItem(storageKey, JSON.stringify([...rest, ...active]));
    } catch (_) {
      local = false;
    }
  }
  loadRead();
  const unread = (e) => !read.has(e.id);
  const count = (module) => events.filter((e) => unread(e) && (module === "overview" || e.modules.includes(module))).length;
  const navLinks = nav ? [...nav.querySelectorAll("a[data-cu-view]:not(.cu-sub),a[data-career-update-view]")] : [];
  const badges = navLinks.map((a) => {
    const span = el("span", "cu-update-count");
    span.hidden = true;
    a.append(span);
    return [a, span];
  });
  let list, summary, filterUnread, filterAll, allRead, more, note;
  if (dash) {
    const block = el("section", "cu-update-panel");
    block.id = "career-update-dynamics";
    block.setAttribute("aria-label", "更新动态");
    const toolbar = el("div", "cu-update-toolbar");
    const title = el("h3", "", "更新动态");
    summary = el("span", "cu-update-summary", "正在读取更新记录…");
    summary.setAttribute("role", "status");
    toolbar.append(title, summary);
    const actions = el("div", "cu-update-actions");
    filterUnread = button("仅未读", "cu-update-action");
    filterAll = button("全部", "cu-update-action");
    allRead = button("全部标为已读", "cu-update-action");
    [filterUnread, filterAll, allRead].forEach((x) => {
      x.disabled = true;
    });
    actions.append(filterUnread, filterAll, allRead);
    toolbar.append(actions);
    list = el("div", "cu-update-list");
    more = button("查看更多", "cu-update-action");
    more.hidden = true;
    note = el("p", "cu-update-note", "仅统计内容变化；不把每日自动检索当成新增。");
    block.append(toolbar, list, more, note);
    const heading = dash.querySelector(".co-heading");
    if (heading) heading.insertAdjacentElement("afterend", block);
    else dash.prepend(block);
    filterUnread.addEventListener("click", () => {
      onlyUnread = true;
      limit = 3;
      render();
    });
    filterAll.addEventListener("click", () => {
      onlyUnread = false;
      limit = 3;
      render();
    });
    allRead.addEventListener("click", () => mark(events.map((e) => e.id)));
    more.addEventListener("click", () => {
      limit += 10;
      render();
    });
  }
  function mark(ids) {
    ids.forEach((id) => read.add(id));
    save();
    render();
  }
  function validUrl(path) {
    try {
      const url = new URL(path, base);
      if (url.origin === location.origin && /^\/career-(planning|opportunities|notifications)\/$/.test(url.pathname)) return url.href;
    } catch (_) {}
    return new URL("career-planning/#career-dashboard", base).href;
  }
  const fmt = new Intl.DateTimeFormat("zh-CN", {
    timeZone: "Asia/Shanghai",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  });
  function timeText(raw) {
    const t = new Date(raw);
    return Number.isFinite(t.getTime()) ? fmt.format(t) : "时间待核实";
  }
  function updateList() {
    if (!list) return;
    summary.textContent = count("overview") + " 条未读";
    filterUnread.setAttribute("aria-pressed", String(onlyUnread));
    filterAll.setAttribute("aria-pressed", String(!onlyUnread));
    filterUnread.disabled = filterAll.disabled = false;
    allRead.disabled = count("overview") === 0;
    note.textContent =
      "近 " +
      days +
      " 天已提交的实际内容变化 · 北京时间 · 同一条更新只计一次。" +
      (partial ? " 当前构建的 Git 历史不完整，仅显示可核验部分。" : "") +
      (local ? " 已读仅保存在本浏览器。" : " 浏览器禁止保存，已读仅本次有效。") +
      " 私有调研不进入公开更新记录。";
    const shown = onlyUnread ? events.filter(unread) : events;
    list.replaceChildren();
    if (!shown.length) list.append(el("p", "cu-update-empty", onlyUnread ? "暂无未读更新。" : "近期暂无实质内容变化。"));
    shown.slice(0, limit).forEach((e) => {
      const row = el("article", "cu-update-row" + (unread(e) ? " cu-update-unread" : ""));
      const meta = el("div", "cu-update-meta");
      const badge = el("span", "cu-update-kind", labels[e.kind] || "已更新");
      badge.dataset.kind = e.kind;
      const date = el("time", "", timeText(e.at));
      date.dateTime = e.at;
      const module = el("span", "", moduleNames[e.modules[0]] || "职业模块");
      meta.append(badge, module, date);
      const link = el("a", "cu-update-title", e.title);
      link.href = validUrl(e.url);
      const detail = el("p", "cu-update-detail", e.detail);
      const body = el("div", "cu-update-body");
      body.append(meta, link, detail);
      const controls = el("div", "cu-update-controls");
      const open = el("a", "cu-update-open", "查看详情 →");
      open.href = link.href;
      controls.append(open);
      if (unread(e)) {
        const b = button("标为已读", "cu-update-action");
        b.addEventListener("click", () => mark([e.id]));
        controls.append(b);
      }
      row.append(body, controls);
      list.append(row);
    });
    more.hidden = shown.length <= limit;
    more.textContent = "查看更多（剩余 " + Math.max(0, shown.length - limit) + " 条）";
  }
  function updateBadges() {
    badges.forEach(([a, span]) => {
      const module = a.dataset.careerUpdateView || a.dataset.cuView;
      const n = count(module);
      span.hidden = !n;
      if (n) {
        span.textContent = n > 99 ? "99+" : String(n);
        span.setAttribute("aria-label", n + " 条未读更新");
      }
    });
  }
  function updateMarkers() {
    const pending = new Map();
    function add(target, event) {
      if (!target) return;
      let bucket = pending.get(target);
      if (!bucket) {
        bucket = [];
        pending.set(target, bucket);
      }
      if (!bucket.some((e) => e.id === event.id)) bucket.push(event);
    }
    const cards = [...root.querySelectorAll("[data-wb-card]")];
    const enterpriseButtons = [...root.querySelectorAll("[data-el-open]")];
    events.filter(unread).forEach((e) => {
      (e.aliases || []).forEach((alias) => {
        if (alias.startsWith("unit:")) {
          enterpriseButtons
            .filter((b) => b.dataset.elOpen === alias.slice(5))
            .forEach((b) => {
              const card = b.closest("article, .career-el-card");
              add(card, e);
            });
        } else {
          const target = document.getElementById(alias);
          if (target && root.contains(target)) add(target, e);
          cards.forEach((c) => {
            const a = c.querySelector(".career-wb-evidence-link");
            if (a && a.hash === "#" + alias) add(c, e);
          });
        }
      });
    });
    root.querySelectorAll("[data-cu-update-marker]").forEach((node) => {
      const host = node.closest("[data-cu-update-host]");
      if (!pending.has(host)) node.remove();
    });
    pending.forEach((items, target) => {
      target.setAttribute("data-cu-update-host", "");
      const h = target.matches("h2,h3,h4,summary") ? target : target.querySelector("h2,h3,h4,summary");
      const host = h || target;
      let marker = [...host.children].find((x) => x.hasAttribute("data-cu-update-marker"));
      if (!marker) {
        marker = button("", "cu-update-mark");
        marker.setAttribute("data-cu-update-marker", "");
        host.append(marker);
      }
      const ids = items
        .map((e) => e.id)
        .sort()
        .join(" ");
      const kind = items.some((e) => e.kind === "new") ? "新增" : items.some((e) => e.kind === "deadline") ? "临近截止" : "已更新";
      const text = kind + (items.length > 1 ? " · " + items.length : "");
      if (marker.textContent !== text) marker.textContent = text;
      marker.dataset.ids = ids;
      marker.title = "点击将此内容的更新标为已读";
      marker.setAttribute("aria-label", text + "，标为已读");
    });
  }
  function render() {
    if (!ready) return;
    updateBadges();
    updateList();
    updateMarkers();
  }
  root.addEventListener(
    "click",
    (event) => {
      const marker = event.target.closest("[data-cu-update-marker]");
      if (!marker) return;
      event.preventDefault();
      event.stopPropagation();
      mark((marker.dataset.ids || "").split(" ").filter(Boolean));
    },
    true
  );
  window.addEventListener("storage", (event) => {
    if (event.key === storageKey) {
      loadRead();
      render();
    }
  });
  const gallery = root.querySelector("[data-el-gallery]");
  if (gallery) {
    let scheduled = false;
    new MutationObserver(() => {
      if (!ready || scheduled) return;
      scheduled = true;
      requestAnimationFrame(() => {
        scheduled = false;
        updateMarkers();
      });
    }).observe(gallery, { childList: true, subtree: true });
  }
  fetch(new URL("assets/data/career-update-feed.json", base), { cache: "no-cache", credentials: "same-origin" })
    .then((r) => {
      if (!r.ok) throw Error("feed unavailable");
      return r.json();
    })
    .then((data) => {
      if (data.schema !== 1 || !Array.isArray(data.events) || !["ok", "partial"].includes(data.status)) throw Error("invalid feed");
      const seen = new Set();
      events = data.events.filter((e) => {
        if (!e || typeof e.id !== "string" || !Array.isArray(e.modules) || seen.has(e.id)) return false;
        seen.add(e.id);
        return true;
      });
      days = Number(data.days) || 30;
      partial = data.status === "partial";
      ready = true;
      render();
    })
    .catch(() => {
      if (summary) summary.textContent = "更新记录暂不可用";
      if (list) list.replaceChildren(el("p", "cu-update-empty", "未能读取更新记录；不代表没有变化，请稍后刷新。"));
    });
})();
