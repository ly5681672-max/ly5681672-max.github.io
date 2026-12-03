/* Site-only career notification indicator and local read state. */
(() => {
  "use strict";
  const script = document.currentScript;
  if (!script) return;
  const base = new URL("../../", script.src);
  const centerPath = new URL("career-notifications/", base).pathname;
  const dataUrl = new URL("assets/data/career-notifications.json", base);
  const key = "career-notifications-read-v1";
  let read = new Set();
  try {
    const saved = JSON.parse(localStorage.getItem(key) || "[]");
    if (Array.isArray(saved)) read = new Set(saved.filter((id) => typeof id === "string"));
  } catch (_) {
    /* Storage disabled; session-only state. */
  }
  const center = document.getElementById("career-notification-center");
  const cards = center ? Array.from(center.querySelectorAll("[data-notice-id]")) : [];
  let ids = cards.map((card) => card.dataset.noticeId);
  let onlyUnread = false;
  let loaded = Boolean(center);
  const links = Array.from(document.querySelectorAll("a[href]"))
    .filter((link) => {
      try {
        const url = new URL(link.href, location.href);
        return url.origin === location.origin && url.pathname.replace(/index\.html$/, "") === centerPath;
      } catch (_) {
        return false;
      }
    })
    .filter((link) => link.closest("#navbar") || link.hasAttribute("data-career-notification-link"));
  const counts = links.map((link) => {
    const bell = document.createElement("span");
    bell.setAttribute("aria-hidden", "true");
    bell.textContent = " ";
    const icon = document.createElement("i");
    icon.className = "fa-solid fa-bell";
    bell.append(icon);
    const count = document.createElement("span");
    count.className = "career-notification-badge";
    count.hidden = true;
    link.append(bell, count);
    return { link, count };
  });

  function save() {
    try {
      localStorage.setItem(key, JSON.stringify(Array.from(read)));
    } catch (_) {
      /* Session only. */
    }
  }

  function render() {
    const unread = ids.filter((id) => !read.has(id)).length;
    counts.forEach(({ link, count }) => {
      count.hidden = !loaded || unread === 0;
      count.textContent = unread > 99 ? "99+" : String(unread);
      link.setAttribute("aria-label", loaded ? "招聘通知，" + unread + " 条未读" : "招聘通知");
    });
    cards.forEach((card) => {
      const done = read.has(card.dataset.noticeId);
      card.hidden = onlyUnread && done;
      card.classList.toggle("career-notification-read", done);
      const state = card.querySelector(".career-notification-state");
      if (state) state.textContent = done ? "已读" : "未读";
      const button = card.querySelector("[data-notice-read]");
      if (button) button.textContent = done ? "标为未读" : "标为已读";
    });
    if (center) {
      center.querySelector("#career-notifications-count").textContent = unread + " 条未读";
      center.querySelector("#career-notifications-empty").hidden = !onlyUnread || cards.some((card) => !card.hidden);
      center.querySelector("#career-notifications-all").setAttribute("aria-pressed", String(!onlyUnread));
      center.querySelector("#career-notifications-unread").setAttribute("aria-pressed", String(onlyUnread));
    }
  }
  if (center) {
    center.querySelector("#career-notifications-all").addEventListener("click", () => {
      onlyUnread = false;
      render();
    });
    center.querySelector("#career-notifications-unread").addEventListener("click", () => {
      onlyUnread = true;
      render();
    });
    center.querySelector("#career-notifications-read-all").addEventListener("click", () => {
      cards.forEach((card) => read.add(card.dataset.noticeId));
      save();
      render();
    });
    cards.forEach((card) => {
      card.querySelector("[data-notice-read]").addEventListener("click", () => {
        const id = card.dataset.noticeId;
        if (read.has(id)) read.delete(id);
        else read.add(id);
        save();
        render();
      });
      card.querySelector("[data-notice-open]").addEventListener("click", () => {
        read.add(card.dataset.noticeId);
        save();
        render();
      });
    });
  }
  window.addEventListener("storage", (event) => {
    if (event.key !== key && event.key !== null) return;
    try {
      const saved = JSON.parse(localStorage.getItem(key) || "[]");
      read = new Set(Array.isArray(saved) ? saved : []);
      render();
    } catch (_) {
      /* Keep current state. */
    }
  });
  render();
  if (!center && counts.length) {
    fetch(dataUrl, { cache: "no-cache", credentials: "same-origin" })
      .then((response) => {
        if (!response.ok) throw new Error("feed unavailable");
        return response.json();
      })
      .then((data) => {
        if (!Array.isArray(data.ids)) throw new Error("invalid feed");
        ids = data.ids.filter((id) => typeof id === "string");
        loaded = true;
        render();
      })
      .catch(() => {
        /* Link remains usable; do not display a false zero. */
      });
  }
})();
