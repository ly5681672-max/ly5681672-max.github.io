/* Career workbench: reuse the existing live-notice rule and filter rendered evidence. */
(function () {
  "use strict";
  const root = document.getElementById("career-workbench");
  if (!root) return;
  const cards = Array.from(root.querySelectorAll("[data-wb-card]"));
  const filters = Array.from(root.querySelectorAll("[data-wb-filter]"));
  const showAll = root.querySelector("[data-wb-show-all]");
  const activeCount = root.querySelector("[data-wb-active-count]");
  const alert = root.querySelector("[data-wb-alert]");
  const alertText = root.querySelector("[data-wb-alert-text]");
  const deadlineLine = root.querySelector("[data-wb-deadline]");
  const filterMeta = root.querySelector("[data-wb-filter-meta]");
  const empty = root.querySelector("[data-wb-empty]");
  const navLinks = Array.from(root.querySelectorAll(".career-wb-nav a"));
  let expanded = false;

  function chinaDateAt(now) {
    return new Date(now + 8 * 3600000).toISOString().slice(0, 10);
  }

  function isActiveNotice(card, now, chinaDate) {
    const checked = Date.parse(card.dataset.verifiedAt);
    const fresh = Number.isFinite(checked) && now >= checked && now - checked < 24 * 3600000;
    return fresh && card.dataset.activeStart < chinaDate && chinaDate < card.dataset.activeDeadline;
  }

  function refreshActiveNotices() {
    const now = Date.now();
    const chinaDate = chinaDateAt(now);
    const activeIds = new Set();
    let total = 0;
    // Preserve the original eligibility, freshness, Beijing date boundaries and grouping logic.
    root.querySelectorAll("[data-career-section]").forEach(function (section) {
      let sectionCount = 0;
      section.querySelectorAll(".career-active-group").forEach(function (group) {
        let count = 0;
        group.querySelectorAll("[data-active-deadline]").forEach(function (card) {
          const valid = isActiveNotice(card, now, chinaDate);
          card.hidden = !valid;
          if (valid) {
            count++;
            activeIds.add(card.id);
          }
        });
        group.hidden = count === 0;
        sectionCount += count;
      });
      const noActive = section.querySelector(".career-no-active");
      if (noActive) noActive.hidden = sectionCount > 0;
      total += sectionCount;
    });
    const legacyTotal = document.getElementById("career-total-active");
    if (legacyTotal) legacyTotal.textContent = String(total);
    activeCount.textContent = String(total);
    alert.dataset.state = total ? "open" : "empty";
    alertText.textContent = total ? "已核实在招 " + total + " 条 · 投前复核个人资格" : "暂无已核实可投岗位";
    const deadlines = [];
    cards.forEach(function (card) {
      const anchor = card.querySelector(".career-wb-evidence-link").getAttribute("href").slice(1);
      if (card.dataset.kind === "active") {
        const valid = activeIds.has(anchor);
        card.dataset.available = valid ? "yes" : "no";
        if (valid && card.dataset.wbDeadlineDate) deadlines.push(card.dataset.wbDeadlineDate);
      } else {
        // A known past deadline is factual; unknown dates remain pending, never predicted.
        const deadline = card.dataset.wbDeadlineDate;
        const isClosed = /^\d{4}-\d{2}-\d{2}$/.test(deadline || "") && deadline < chinaDate;
        card.dataset.status = isClosed ? "closed" : "pending";
        const badge = card.querySelector("[data-wb-status-label]");
        badge.textContent = isClosed ? "已截止" : "待核实";
        badge.classList.toggle("career-wb-badge-gray", isClosed);
        badge.classList.toggle("career-wb-badge-orange", !isClosed);
      }
    });
    deadlines.sort();
    deadlineLine.hidden = deadlines.length === 0;
    if (deadlines.length) deadlineLine.textContent = "最早截止：" + deadlines[0] + "（北京时间）";
    renderCards();
  }

  function renderCards() {
    let matched = 0;
    let shown = 0;
    cards.forEach(function (card) {
      const eligible = card.dataset.kind !== "active" || card.dataset.available === "yes";
      const passes =
        eligible &&
        filters.every(function (select) {
          const value = select.value;
          const key = select.dataset.wbFilter;
          const actual = card.dataset[key] || "";
          return !value || (key === "location" ? actual.includes(value) : actual === value);
        });
      if (passes) matched++;
      const visible = passes && (expanded || shown < 2);
      card.hidden = !visible;
      if (visible) shown++;
    });
    empty.hidden = matched !== 0;
    filterMeta.textContent = matched ? "显示 " + shown + " / " + matched + " 条岗位线索" : "";
    showAll.hidden = matched <= 2;
    showAll.textContent = expanded ? "收起" : "查看全部";
    showAll.setAttribute("aria-expanded", String(expanded));
  }

  function selectSection(target) {
    const id =
      target &&
      target.closest(
        "#career-workbench-today, #career-workbench-jobs, #career-workbench-enterprises, #career-application-calendar, #career-workbench-archive"
      );
    const href = "#" + (id ? id.id : "career-workbench-today");
    navLinks.forEach(function (link) {
      if (link.getAttribute("href") === href) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    });
  }

  function targetForHash(hash) {
    if (!hash || hash[0] !== "#") return null;
    try {
      return document.getElementById(decodeURIComponent(hash.slice(1)));
    } catch (error) {
      return null;
    }
  }

  function revealAncestors(target) {
    let changed = false;
    for (let item = target && target.parentElement; item && item !== root; item = item.parentElement) {
      if (item.tagName === "DETAILS" && !item.open) {
        item.open = true;
        changed = true;
      }
    }
    return changed;
  }

  function followHash() {
    const target = targetForHash(window.location.hash);
    if (!target || !root.contains(target)) return;
    const changed = revealAncestors(target);
    selectSection(target);
    if (changed)
      requestAnimationFrame(function () {
        target.scrollIntoView({ block: "start" });
      });
  }

  filters.forEach(function (filter) {
    filter.addEventListener("change", function () {
      expanded = true;
      renderCards();
    });
  });
  showAll.addEventListener("click", function () {
    expanded = !expanded;
    renderCards();
  });
  root.querySelector("[data-wb-stat-filter]").addEventListener("click", function () {
    const status = root.querySelector('[data-wb-filter="status"]');
    filters.forEach(function (filter) {
      filter.value = "";
    });
    status.value = "active";
    expanded = true;
    renderCards();
  });
  root.addEventListener("click", function (event) {
    const link = event.target.closest("a[href^='#']");
    if (!link) return;
    const target = targetForHash(link.getAttribute("href"));
    if (!target || !root.contains(target)) return;
    revealAncestors(target);
    selectSection(target);
  });
  window.addEventListener("hashchange", followHash);
  const updated = root.querySelector("[data-wb-updated]");
  if (updated) {
    const timestamp = Date.parse(updated.getAttribute("datetime"));
    if (Number.isFinite(timestamp)) {
      updated.textContent = chinaDateAt(timestamp);
      updated.title = "北京时间";
    }
  }

  refreshActiveNotices();
  followHash();
  window.setInterval(refreshActiveNotices, 60000);
})();
