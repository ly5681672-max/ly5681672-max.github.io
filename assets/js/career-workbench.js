/* Career workbench: render evidence-derived decisions without changing the live-notice gate or source records. */
(function () {
  "use strict";
  const root = document.getElementById("career-workbench");
  if (!root) return;
  const cards = Array.from(root.querySelectorAll("[data-wb-card]"));
  const filters = Array.from(root.querySelectorAll("[data-wb-filter]"));
  const quickButtons = Array.from(root.querySelectorAll("[data-wb-quick]"));
  const statButtons = Array.from(root.querySelectorAll("[data-wb-stat-filter]"));
  const modeButtons = Array.from(root.querySelectorAll("[data-wb-mode]"));
  const search = root.querySelector("[data-wb-search]");
  const sort = root.querySelector("[data-wb-sort]");
  const reset = root.querySelector("[data-wb-reset]");
  const result = root.querySelector("[data-wb-cards]");
  const activeCount = root.querySelector("[data-wb-active-count]");
  const alert = root.querySelector("[data-wb-alert]");
  const alertText = root.querySelector("[data-wb-alert-text]");
  const deadlineLine = root.querySelector("[data-wb-deadline]");
  const filterMeta = root.querySelector("[data-wb-filter-meta]");
  const empty = root.querySelector("[data-wb-empty]");
  const navLinks = Array.from(root.querySelectorAll(".career-wb-nav a"));
  const groupInfo = [
    ["active", "已核实在招", "公告有效期内，个人资格仍须复核"],
    ["priority", "优先核实", "重点关注和价值较高的研发岗位线索"],
    ["research", "博后 / 科研备选", "科研备选，非正式研发岗优先路径"],
    ["parttime", "兼职与能力储备", "核实在读兼职、交付与远程条件"],
    ["watch", "观察或相邻方向", "暂不作为核心行动"],
  ];
  let quick = "all";
  let stat = "";
  let mode = "jobs";
  let lastStatusSignature = null;
  const order = new Map(
    cards.map(function (card, index) {
      return [card, index];
    })
  );

  const classification = window.CareerClassification;
  classification.fillOptions(root.querySelector('[data-wb-filter="organization"]'), classification.organizations);
  classification.fillOptions(root.querySelector('[data-wb-filter="match"]'), classification.matches);
  // Organization comes from the linked unit, never from job type.
  function organization(card) {
    const result = classification.organization({ ownership: card.dataset.ownership, group: card.dataset.group, name: card.dataset.employer });
    return [result.keys.join(" "), result.label];
  }
  function directions(card) {
    const title = card.querySelector(".career-wb-position").textContent;
    const source = card.dataset.directionSource || "";
    const tags = [];
    if (source === "catalysis_direct" || /催化|加氢|脱氢|环氧化|碳一化学/.test(title)) tags.push("thermal");
    if (source === "computation_direct" || /计算|模拟|仿真|DFT|第一性原理|分子动力学/.test(title)) tags.push("computation");
    if (/AI|智能设计|智能催化剂|数据驱动|材料数据|机器学习|数据中心/i.test(title)) tags.push("ai");
    if (/反应动力学|反应工程|化工工艺|工艺设计|工艺研究|反应机理/.test(title)) tags.push("engineering");
    return tags.length ? tags.join(" ") : "other";
  }
  cards.forEach(function (card) {
    const org = organization(card);
    card.dataset.organization = org[0];
    const label = card.querySelector("[data-wb-org-label]");
    label.textContent = org[1];
    if (card.dataset.ownership) label.title = card.dataset.ownership;
    card.dataset.direction = directions(card);
    card.dataset.searchText = (card.textContent + " " + card.dataset.ownership + " " + card.dataset.employer).toLowerCase();
  });
  function eligible(card) {
    return card.dataset.kind !== "active" || card.dataset.available === "yes";
  }
  function action(card) {
    return card.dataset.action === "priority" && card.dataset.status === "closed" ? "watch" : card.dataset.action;
  }
  function updateStats() {
    const totals = { priority: 0, research: 0, parttime: 0, watch: 0 };
    cards.filter(eligible).forEach(function (card) {
      const key = action(card);
      if (Object.prototype.hasOwnProperty.call(totals, key)) totals[key]++;
    });
    root.querySelector("[data-wb-priority-count]").textContent = String(totals.priority);
    root.querySelector("[data-wb-backup-count]").textContent = String(totals.research + totals.parttime);
    root.querySelector("[data-wb-watch-count]").textContent = String(totals.watch);
  }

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
    root.querySelectorAll("[data-wb-active-mirror]").forEach((element) => (element.textContent = String(total)));
    alert.dataset.state = total ? "open" : "empty";
    alertText.textContent = total ? "已核实在招 " + total + " 条 · 投前复核个人资格" : "暂无已核实在招岗位";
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
    updateStats();
    const statusFilter = root.querySelector('[data-wb-filter="status"]');
    Array.from(statusFilter.options).forEach((option) => {
      if (!option.value) return;
      const count = cards.filter((card) => eligible(card) && card.dataset.status === option.value).length;
      const label = { active: "已核实在招", pending: "待核实", closed: "已截止" }[option.value];
      if (label) option.textContent = label + "（" + count + "）";
    });
    const deadlineOption = sort.querySelector('option[value="deadline"]');
    if (deadlineOption)
      deadlineOption.textContent = cards.some((card) => eligible(card) && card.dataset.wbDeadlineDate) ? "截止日期" : "截止日期（暂无已确认日期）";
    // Share the existing strict live-notice decision with the enterprise view; do not reclassify notices there.
    document.dispatchEvent(new CustomEvent("career:active-state", { detail: { ids: Array.from(activeIds), chinaDate } }));
    const signature = cards
      .map(function (card) {
        return card.dataset.available + ":" + card.dataset.status;
      })
      .join("|");
    if (signature !== lastStatusSignature) {
      lastStatusSignature = signature;
      renderCards();
    }
  }

  function passes(card) {
    if (!eligible(card)) return false;
    const group = action(card);
    if (stat === "active" && group !== "active") return false;
    if (stat === "backup" && group !== "research" && group !== "parttime") return false;
    if ((stat === "priority" || stat === "watch") && group !== stat) return false;
    if ((quick === "priority" || quick === "watch") && group !== quick) return false;
    if (quick === "postdoc" && card.dataset.type !== "postdoc") return false;
    if (quick === "parttime" && !["parttime", "mixed"].includes(card.dataset.type)) return false;
    // "Formal/research leads" is intentionally not a verification of employment type.
    if (quick === "formal" && (!["nonpostdoc", "formal", "mixed"].includes(card.dataset.type) || card.dataset.match === "low")) return false;
    if (quick === "historical" && card.dataset.historical !== "yes") return false;
    const query = search.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    if (
      !query.every(function (term) {
        return (card.dataset.searchText + " " + card.dataset.status).includes(term);
      })
    )
      return false;
    return filters.every(function (select) {
      const value = select.value;
      if (!value) return true;
      const key = select.dataset.wbFilter;
      const actual = card.dataset[key] || "";
      if (key === "status" && value === "historical") return card.dataset.historical === "yes";
      if (key === "location") return actual.includes(value);
      if (key === "type" && value === "parttime") return ["parttime", "mixed"].includes(actual);
      if (key === "direction" || key === "organization") return actual.split(" ").includes(value);
      return actual === value;
    });
  }
  function compare(a, b) {
    const key = sort.value;
    const date = function (card, field) {
      const raw = card.dataset[field] || "";
      return /^\d{4}-\d{2}-\d{2}/.test(raw) ? raw.slice(0, 10) : "";
    };
    if (key === "deadline" || key === "reviewed") {
      const field = key === "deadline" ? "wbDeadlineDate" : "reviewed";
      const av = date(a, field);
      const bv = date(b, field);
      if (av !== bv) return !av ? 1 : !bv ? -1 : key === "deadline" ? av.localeCompare(bv) : bv.localeCompare(av);
    }
    if (key === "company") {
      const cmp = a.dataset.employer.localeCompare(b.dataset.employer, "zh-CN");
      if (cmp) return cmp;
    }
    // The source order preserves curated featured rank and evidence priority.
    return order.get(a) - order.get(b);
  }
  function node(tag, cls, content) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (content !== undefined) n.textContent = content;
    return n;
  }
  function appendGroup(entries, key, label, description, initiallyOpen, preview) {
    if (!entries.length) return;
    const details = node("details", "career-wb-result-group");
    details.dataset.wbGroup = key;
    details.open = initiallyOpen;
    const summary = node("summary", "career-wb-group-summary");
    const dot = node("span", "career-wb-group-dot");
    dot.setAttribute("aria-hidden", "true");
    summary.append(dot, node("span", "career-wb-group-name", label), node("span", "career-wb-group-count", String(entries.length)));
    if (description) summary.append(node("span", "career-wb-group-description", description));
    details.append(summary);
    const grid = node("div", "career-wb-cards");
    entries.forEach(function (card, i) {
      card.hidden = preview && i >= 2;
      grid.append(card);
    });
    details.append(grid);
    if (preview && entries.length > 2) {
      const more = node("button", "career-wb-group-more career-wb-link", "查看其余 " + (entries.length - 2) + " 条");
      more.type = "button";
      more.setAttribute("aria-expanded", "false");
      more.addEventListener("click", function () {
        const expanded = more.getAttribute("aria-expanded") !== "true";
        entries.forEach(function (card, i) {
          card.hidden = !expanded && i >= 2;
        });
        more.textContent = expanded ? "收起" : "查看其余 " + (entries.length - 2) + " 条";
        more.setAttribute("aria-expanded", String(expanded));
      });
      details.append(more);
    }
    result.append(details);
  }
  function renderCards() {
    quickButtons.forEach(function (button) {
      button.setAttribute("aria-pressed", String(button.dataset.wbQuick === quick));
    });
    statButtons.forEach(function (button) {
      button.setAttribute("aria-pressed", String(button.dataset.wbStatFilter === stat));
    });
    modeButtons.forEach(function (button) {
      button.setAttribute("aria-pressed", String(button.dataset.wbMode === mode));
    });
    const matched = cards.filter(passes).sort(compare);
    const employers = new Map();
    matched.forEach(function (card) {
      const key = card.dataset.unitId || card.dataset.employer.trim() || card.querySelector(".career-wb-company").textContent.trim();
      if (!employers.has(key)) employers.set(key, []);
      employers.get(key).push(card);
    });
    filterMeta.textContent = matched.length + " 条岗位线索 · " + employers.size + " 家单位";
    empty.hidden = matched.length !== 0;
    empty.textContent =
      stat === "active" || filters.some((s) => s.dataset.wbFilter === "status" && s.value === "active")
        ? "暂无已核实在招岗位；待核实线索仍可通过全部或优先核实查看。"
        : "没有符合当前筛选条件的岗位线索。";
    const filtered = Boolean(
      stat ||
      quick !== "all" ||
      search.value.trim() ||
      filters.some(function (select) {
        return Boolean(select.value);
      })
    );
    // Move, rather than clone, the server-rendered cards. Original evidence hash anchors remain unchanged.
    result.replaceChildren();
    if (mode === "companies") {
      Array.from(employers.entries()).forEach(function (entry, index) {
        const entries = entry[1];
        const name = entries[0].dataset.employer || entry[0];
        const recent = entries
          .map(function (c) {
            return (c.dataset.reviewed || "").slice(0, 10);
          })
          .filter(Boolean)
          .sort()
          .reverse()[0];
        const cities = ["广州", "深圳", "惠州", "东莞", "佛山", "中山", "珠海"].filter(function (city) {
          return entries.some(function (c) {
            return c.dataset.location.includes(city);
          });
        });
        const org = entries[0].querySelector("[data-wb-org-label]").textContent;
        const description = [cities.join(" / "), org, recent ? "核查 " + recent : "核查日期待补充"].filter(Boolean).join(" · ");
        appendGroup(entries, "company", name, description, filtered || index === 0, false);
      });
    } else {
      groupInfo.forEach(function (g) {
        const entries = matched.filter(function (card) {
          return action(card) === g[0];
        });
        appendGroup(
          entries,
          g[0],
          g[1],
          g[2],
          filtered || g[0] === "active" || g[0] === "priority",
          !filtered && g[0] === "priority" && sort.value === "priority"
        );
      });
    }
  }
  function clearFilters() {
    quick = "all";
    stat = "";
    search.value = "";
    filters.forEach(function (select) {
      select.value = "";
    });
    sort.value = "priority";
  }
  quickButtons.forEach(function (button) {
    button.addEventListener("click", function () {
      quick = button.dataset.wbQuick;
      stat = "";
      renderCards();
    });
  });
  statButtons.forEach(function (button) {
    button.addEventListener("click", function () {
      clearFilters();
      stat = button.dataset.wbStatFilter;
      renderCards();
      const section = document.getElementById("career-workbench-jobs");
      selectSection(section);
      section.scrollIntoView({ block: "start" });
    });
  });
  modeButtons.forEach(function (button) {
    button.addEventListener("click", function () {
      mode = button.dataset.wbMode;
      renderCards();
    });
  });
  filters.forEach(function (select) {
    select.addEventListener("change", renderCards);
  });
  search.addEventListener("input", renderCards);
  sort.addEventListener("change", renderCards);
  reset.addEventListener("click", function () {
    clearFilters();
    renderCards();
  });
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
