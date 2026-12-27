/* Read-only enterprise projection. Sources, evidence anchors and the original live-notice rule are unchanged. */
(function () {
  "use strict";
  const CITIES = ["广州", "深圳", "惠州", "东莞", "佛山", "中山", "珠海"];
  const TYPES = { formal: "正式岗线索", postdoc: "博士后", parttime: "兼职", mixed: "全职/兼职", nonpostdoc: "非博后线索" };
  const STATES = { active: "已核实在招", pending: "待核实", closed: "已截止" };
  const MATCH = {
    verified: "专业匹配已核验",
    direct: "方向相关",
    method: "方法匹配",
    conditional: "条件性考虑",
    backup: "非核心备选",
    low: "低匹配/观察",
  };
  const arr = (value) => (Array.isArray(value) ? value : []);
  const str = (value) => (value == null ? "" : String(value));
  const cleanName = (value) => str(value).trim();
  const parentName = (value) =>
    cleanName(value)
      .split(/\s+·\s+/)[0]
      .trim();
  const normalizeTitle = (value) =>
    str(value)
      .split(/[（(—–／/｜|]/)[0]
      .replace(/\s+/g, "")
      .trim();
  const dateOnly = (value) => (/^\d{4}-\d{2}-\d{2}/.test(str(value)) ? str(value).slice(0, 10) : "");
  const knownDeadline = (value, today) => /^\d{4}-\d{2}-\d{2}$/.test(str(value)) && value < today;
  function organization(unit) {
    const o = str(unit.ownership),
      name = str(unit.name),
      g = str(unit.group);
    if (/中外合资|合资炼化/.test(o)) return { keys: ["joint"], label: "中外合资" };
    if (/高校|大学/.test(o) || /大学$/.test(name)) return { keys: ["university"], label: "高校" };
    if (g === "research") return { keys: ["research"], label: "科研机构" };
    if (g === "foreign" || /外资/.test(o)) return { keys: ["foreign"], label: "外企" };
    if (/上市/.test(o)) {
      const keys = ["listed"];
      if (/国有控股|国资控股/.test(o)) keys.push("soe");
      if (/民营/.test(o)) keys.push("private");
      return { keys, label: keys.includes("soe") ? "国有控股上市企业" : keys.includes("private") ? "民营上市企业" : "上市企业" };
    }
    if (g === "soe")
      return /待复核|另行核验|待核实/.test(o) ||
        !/央企|国企|国有|国资|全资|中国石化所属|中国海洋石油集团所属|中国石油集团所属|中国中化|中国保利/.test(o)
        ? { keys: ["unknown"], label: "性质待核实" }
        : { keys: ["soe"], label: "央企/国企" };
    if (/民营/.test(o)) return { keys: ["private"], label: "民营企业" };
    if (g === "enterprise" || /企业|公司/.test(o)) return { keys: ["enterprise"], label: "其他企业" };
    return { keys: ["unknown"], label: "性质待核实" };
  }
  function typeOf(row, unit, kind) {
    const explicit = str(row.job_type || row.employment_type);
    if (["formal", "postdoc", "parttime", "mixed"].includes(explicit)) return explicit;
    if (
      row.group === "postdoc" ||
      row.display_group === "postdoc" ||
      (/博士后/.test(str(row.position || row.matched_position)) && !/非博士后|不要求博士后/.test(str(row.position || row.matched_position)))
    )
      return "postdoc";
    if (row.group === "parttime") return "parttime";
    const details = [row.verification, row.recruitment_type].map(str).join(" ");
    if (/全职或兼职|全职\/兼职|全职和兼职/.test(details)) return "mixed";
    if (/兼职/.test(str(row.recruitment_type))) return "parttime";
    // Mark formal only when the source records explicitly do so for the position, not simply because it is non-postdoc.
    const title = normalizeTitle(row.position || row.matched_position || row.title);
    const explicitFormal = /(?:属正式岗|正式岗、不要求|正式岗（博士|正式研发岗|岗位为正式岗)/.test(
      str(kind === "featured" ? row.fit : row.recruitment_type)
    );
    const sameRoleFormal =
      title.length >= 4 &&
      arr(unit && unit.watch_roles).some((watch) => {
        const other = normalizeTitle(watch);
        return (
          other.length >= 4 &&
          (other === title || other.startsWith(title) || title.startsWith(other)) &&
          /正式岗/.test(watch) &&
          !/非正式岗|是否为正式岗|正式岗待核实/.test(watch)
        );
      });
    return explicitFormal || sameRoleFormal ? "formal" : "nonpostdoc";
  }
  function roleMatch(row, kind) {
    if (row.professional_fit_verified === true || kind === "active") return "verified";
    if (kind === "featured") return row.match_type === "computation_direct" ? "method" : "direct";
    if (row.review_track === "low") return "low";
    if (row.review_track === "backup") return "backup";
    if (row.consideration_eligible === true) return "conditional";
    return "low";
  }
  function directionKeys(unit, roles) {
    const focus = arr(unit.focus).join(" ");
    const title = roles.map((r) => r.title).join(" ");
    const s = focus + " " + title;
    const tags = [];
    if (/催化|环氧化|加氢|脱氢|氧化/.test(s)) tags.push("thermal");
    if (/计算|模拟|仿真|DFT|分子动力学|第一性原理/.test(s)) tags.push("compute");
    if (/AI|数据|机器学习|智能/i.test(s)) tags.push("ai");
    if (/反应工程|化工工程|动力学|工艺|过程/.test(s)) tags.push("engineering");
    return tags.length ? tags : ["other"];
  }
  function roleFrom(row, unit, kind, today) {
    const id = kind === "featured" ? row.unit_id : row.id;
    const title = str(row.position || row.matched_position || row.title) || "岗位名称待核实";
    const date = dateOnly(row.reviewed_on || row.verified_at);
    const status = kind === "active" ? "active" : knownDeadline(row.application_deadline, today) ? "closed" : "pending";
    const summary = str(kind === "featured" ? row.fit : kind === "active" ? row.personal_advantage : row.fit_summary || row.match);
    const risk = str(
      kind === "featured" ? row.verification : kind === "active" ? "个人资格、2029届适用性、待遇仍须复核。" : row.gap || row.eligibility || row.status
    );
    const next = str(row.next_question || (kind === "active" ? "复核个人资格及原公告" : "核实招聘状态、届别及岗位职责"));
    return {
      id: kind + ":" + id,
      anchor: (kind === "featured" ? "featured-" : kind === "active" ? "job-" : "position-") + id,
      title,
      aiCatalysisFocus: row.ai_catalysis_focus === true,
      sourceKind: kind,
      sourceLabel: kind === "featured" ? "重点关注记录" : kind === "active" ? "近期核验公告" : "岗位证据档案",
      type: typeOf(row, unit, kind),
      match: roleMatch(row, kind),
      status,
      historical: kind === "evidence" && /2027/.test(str(row.id)),
      date,
      deadline: dateOnly(row.application_deadline),
      track: str(kind === "featured" ? row.priority : row.review_track),
      rank: Number(row.rank) || 999,
      priority:
        status !== "closed" &&
        ((kind === "featured" && ["S", "A"].includes(row.priority)) || row.review_track === "investigate" || kind === "active"),
      summary,
      risk,
      next,
      source: str(kind === "active" ? row.official_notice_url : row.source_url),
      sourceStatus: str(row.status || row.verification),
      location: str(row.location || (unit && unit.location)),
    };
  }
  function buildModel(data, live) {
    if (
      !data ||
      !Array.isArray(data.units) ||
      !Array.isArray(data.featured) ||
      !Array.isArray(data.evidence) ||
      !Array.isArray(data.jobs) ||
      !Array.isArray(data.calendar)
    )
      throw new Error("企业数据投影字段缺失");
    const today = (live && live.chinaDate) || new Date(Date.now() + 8 * 3600000).toISOString().slice(0, 10);
    const ids = new Set((live && live.ids) || []);
    const idsToUnit = new Map(),
      namesToUnits = new Map(),
      all = [];
    data.units.forEach((unit) => {
      if (!unit.id || idsToUnit.has(unit.id)) throw new Error("目标单位 ID 缺失或重复");
      const org = organization(unit);
      const entry = {
        id: unit.id,
        name: unit.name,
        ownership: unit.ownership,
        location: unit.location,
        city: CITIES.filter((city) => str(unit.location).includes(city)),
        org,
        rank: Number(unit.watch_rank) || 999,
        focus: arr(unit.focus),
        watch: arr(unit.watch_roles),
        unitFit: str(unit.fit),
        sources: arr(unit.sources),
        record: unit,
        roles: [],
      };
      all.push(entry);
      idsToUnit.set(unit.id, entry);
      const key = cleanName(unit.name);
      if (!namesToUnits.has(key)) namesToUnits.set(key, []);
      namesToUnits.get(key).push(entry);
    });
    const unmatched = new Map(),
      seen = new Set();
    function add(row, kind) {
      const rawId = kind === "featured" ? row.unit_id : row.id;
      if (!rawId || seen.has(kind + ":" + rawId)) throw new Error("岗位记录 ID 缺失或重复：" + kind);
      seen.add(kind + ":" + rawId);
      const sourceName = cleanName(kind === "active" ? row.employer_name || row.publisher : row.unit);
      const explicit = row.unit_id || row.target_unit_id;
      let target;
      if (explicit) target = idsToUnit.get(explicit);
      else {
        const exact = namesToUnits.get(sourceName);
        const parent = namesToUnits.get(parentName(sourceName));
        // A unique exact name (or explicitly-delimited organization prefix) is allowed. No fuzzy merging.
        if (exact && exact.length === 1) target = exact[0];
        else if (!exact && parent && parent.length === 1) target = parent[0];
      }
      const role = roleFrom(row, target && target.record, kind, today);
      if (target) target.roles.push(role);
      else {
        const key = parentName(sourceName) || (explicit ? "未关联单位 ID：" + explicit : "招聘主体待核实");
        if (!unmatched.has(key)) unmatched.set(key, []);
        unmatched.get(key).push(role);
      }
    }
    data.featured.forEach((row) => add(row, "featured"));
    data.evidence.forEach((row) => add(row, "evidence"));
    // Never independently decide whether an active notice is valid. Reuse IDs from career-workbench.js.
    data.jobs
      .filter((row) => ids.has("job-" + row.id) && row.recruitment_status === "ANNOUNCED_OPEN" && row.professional_fit_verified === true)
      .forEach((row) => add(row, "active"));
    const calendarById = new Map(data.calendar.map((item) => [item.id, item]));
    const cmpRole = (a, b) =>
      Number(b.status === "active") - Number(a.status === "active") ||
      Number(b.priority) - Number(a.priority) ||
      a.rank - b.rank ||
      b.date.localeCompare(a.date);
    all.forEach((entry) => {
      entry.roles.sort(cmpRole);
      entry.priority = entry.roles.some((role) => role.priority);
      entry.directions = directionKeys(entry, entry.roles);
      // Specialty watch: explicit role flag or a single focus phrase linking AI with catalysis.
      // Do not combine unrelated material-AI and catalysis keywords from different research lines.
      entry.aiCatalysisWatch =
        entry.roles.some((role) => role.aiCatalysisFocus) ||
        entry.focus.some(
          (focus) =>
            /催化|环氧化|加氢|脱氢/.test(str(focus)) &&
            /AI|机器学习|智能|数据驱动|信息学/i.test(str(focus)) &&
            !/电催化|电化学|恒电势/.test(str(focus))
        );
      entry.recent =
        entry.roles
          .map((r) => r.date)
          .filter(Boolean)
          .sort()
          .reverse()[0] || "";
      const lead = entry.roles[0];
      entry.summary = (lead && lead.summary) || entry.unitFit || "单位研究方向及岗位需求待核实。";
      entry.next = (lead && lead.next) || "继续监测正式招聘公告，核实博士研发任务";
      const calendar = calendarById.get(entry.id) || data.calendar.find((item) => arr(item.unit_ids).includes(entry.id));
      entry.calendar = calendar ? { id: calendar.id, history: arr(calendar.history).length, parent: calendar.parent_calendar_id || "" } : null;
      entry.search = [
        entry.name,
        entry.location,
        entry.ownership,
        ...entry.focus,
        ...entry.watch,
        ...entry.roles.map((r) => r.title + " " + r.summary),
      ]
        .join(" ")
        .toLowerCase();
    });
    const linked = all.filter((unit) => unit.roles.length).length;
    const active = all.filter((unit) => unit.roles.some((r) => r.status === "active")).length;
    const orphans = Array.from(unmatched.entries()).map(([name, roles]) => ({ name, roles }));
    return {
      companies: all,
      unmatched: orphans,
      totals: { all: all.length, linked, monitor: all.length - linked, active, unlinked: orphans.reduce((n, row) => n + row.roles.length, 0) },
    };
  }
  function jobMatches(role, key, value) {
    if (key === "status" && value === "historical") return role.historical;
    if (key === "type" && value === "parttime") return role.type === "parttime" || role.type === "mixed";
    return role[key] === value;
  }
  function matches(unit, state) {
    const { stat, quick, query, filters } = state;
    if (
      (stat === "linked" && !unit.roles.length) ||
      ((stat === "monitor" || quick === "monitor") && unit.roles.length) ||
      (stat === "active" && !unit.roles.some((r) => r.status === "active")) ||
      (quick === "priority" && !unit.priority) ||
      (quick === "soe" && !unit.org.keys.includes("soe")) ||
      (quick === "research" && !unit.org.keys.some((key) => key === "research" || key === "university")) ||
      (quick === "ai-catalysis" && !unit.aiCatalysisWatch)
    )
      return false;
    if (
      !str(query)
        .toLowerCase()
        .trim()
        .split(/\s+/)
        .filter(Boolean)
        .every((term) => unit.search.includes(term))
    )
      return false;
    if (filters.city && !unit.city.includes(filters.city)) return false;
    if (filters.organization && !unit.org.keys.includes(filters.organization)) return false;
    if (filters.direction && !unit.directions.includes(filters.direction)) return false;
    const roleFilters = ["type", "status", "match"].filter((key) => filters[key]).map((key) => [key, filters[key]]);
    if (["formal", "postdoc", "parttime"].includes(quick)) roleFilters.push(["type", quick]);
    if (stat === "active") roleFilters.push(["status", "active"]);
    return !roleFilters.length || unit.roles.some((role) => roleFilters.every(([key, value]) => jobMatches(role, key, value)));
  }
  function compare(a, b, sort) {
    if (sort === "count" && a.roles.length !== b.roles.length) return b.roles.length - a.roles.length;
    if (sort === "reviewed" && a.recent !== b.recent) return b.recent.localeCompare(a.recent);
    if (sort === "city" && a.city.join() !== b.city.join()) return a.city.join().localeCompare(b.city.join(), "zh-CN");
    return Number(b.priority) - Number(a.priority) || a.rank - b.rank || a.name.localeCompare(b.name, "zh-CN");
  }
  if (typeof module !== "undefined" && module.exports) module.exports = { buildModel, matches, compare, typeOf, organization };
  if (typeof document === "undefined") return;
  const root = document.getElementById("career-enterprise-library");
  if (!root) return;
  const q = (selector) => root.querySelector(selector),
    qa = (selector) => Array.from(root.querySelectorAll(selector));
  const gallery = q("[data-el-gallery]"),
    detail = q("[data-el-detail]"),
    wrapper = q("[data-el-result-wrap]");
  const stats = qa("[data-el-stat]"),
    quicks = qa("[data-el-quick]"),
    filters = qa("[data-el-filter]");
  const search = q("[data-el-search]"),
    sort = q("[data-el-sort]");
  let model,
    raw,
    live,
    liveSignature,
    stat = "all",
    quick = "all",
    limit = 6,
    selected = null;
  const esc = (value) => str(value).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  const short = (value, n) => (str(value).length > n ? str(value).slice(0, n) + "…" : str(value) || "待核实");
  function badge(name, cls) {
    return '<span class="career-el-badge career-el-' + cls + '">' + esc(name) + "</span>";
  }
  function external(url, label) {
    try {
      const u = new URL(url);
      if (!["http:", "https:"].includes(u.protocol)) return "";
      return '<a href="' + esc(u.href) + '" target="_blank" rel="noopener noreferrer">' + esc(label) + "</a>";
    } catch (_) {
      return "";
    }
  }
  function anchor(id, label) {
    if (!id || !document.getElementById(id)) return "";
    return '<a href="#' + esc(encodeURIComponent(id)) + '">' + esc(label) + "</a>";
  }
  function official(unit) {
    return unit.sources.find((source) => /^(企业官网|研究所官网|研究院官网及简介|公司官网|学校官网|单位官网)$/.test(str(source.label)));
  }
  function calendarLink(unit) {
    if (!unit.calendar) return "";
    const id = "calendar-" + unit.calendar.id;
    return anchor(id, unit.calendar.history ? "历史招聘 ↗" : "日历关注 ↗") || anchor("calendar-" + unit.calendar.parent, "集团日历 ↗");
  }
  function summaryRole(role) {
    return (
      '<div class="career-el-role-row"><span class="career-el-role-name">' +
      esc(short(role.title, 40)) +
      "</span>" +
      badge(TYPES[role.type], role.type) +
      badge(STATES[role.status], role.status) +
      "</div>"
    );
  }
  function card(unit) {
    const priority = unit.priority ? badge("重点核实", "priority") : badge(unit.roles.length ? "持续观察" : "仅监测", "observe");
    const roles = unit.roles.length
      ? unit.roles.slice(0, 2).map(summaryRole).join("") +
        (unit.roles.length > 2 ? '<span class="career-el-role-more">另有 ' + (unit.roles.length - 2) + " 条记录，在详情查看</span>" : "")
      : '<p class="career-el-role-more">暂无具体岗位证据 · ' + esc(short(unit.watch.join(" / "), 42)) + "</p>";
    const source = official(unit) || unit.sources[0];
    const sourceLink = source ? external(source.url, official(unit) ? "官网 ↗" : "资料来源 ↗") : "";
    const info = (unit.city.join(" / ") || "地点待核实") + " · " + unit.org.label;
    return (
      '<article class="career-el-company' +
      (selected === unit.id ? " career-el-selected" : "") +
      '"><div class="career-el-card-heading"><h3>' +
      esc(unit.name) +
      "</h3>" +
      priority +
      '</div><p class="career-el-meta">' +
      esc(info) +
      " · <strong>" +
      unit.roles.length +
      ' 条线索记录</strong></p><div class="career-el-directions">' +
      unit.focus
        .slice(0, 3)
        .map((item) => "<span>" + esc(short(item, 22)) + "</span>")
        .join("") +
      '</div><div class="career-el-roles">' +
      roles +
      '</div><p class="career-el-summary"><strong>判断：</strong>' +
      esc(short(unit.summary, 80)) +
      '</p><p class="career-el-next"><strong>下一步：</strong>' +
      esc(short(unit.next, 46)) +
      '</p><p class="career-el-date">' +
      (unit.recent ? "最近岗位核查 " + esc(unit.recent) : "岗位核查日期待补充") +
      '</p><div class="career-el-card-footer"><button type="button" class="career-el-open" data-el-open="' +
      esc(unit.id) +
      '" aria-controls="career-enterprise-detail" aria-expanded="' +
      String(selected === unit.id) +
      '">查看企业详情</button>' +
      sourceLink +
      calendarLink(unit) +
      "</div></article>"
    );
  }
  function detailRole(role) {
    return (
      '<article class="career-el-detail-role"><h4>' +
      esc(role.title) +
      '</h4><div class="career-el-detail-badges">' +
      badge(TYPES[role.type], role.type) +
      badge(STATES[role.status], role.status) +
      badge(
        MATCH[role.match],
        { verified: "active", method: "priority", direct: "priority", conditional: "pending", backup: "observe", low: "observe" }[role.match] ||
          "observe"
      ) +
      (role.historical ? badge("往届线索", "observe") : "") +
      '</div><p class="career-el-date">' +
      esc(role.sourceLabel) +
      " · 资料核查：" +
      esc(role.date || "待补充") +
      (role.deadline ? " · 截止：" + esc(role.deadline) : "") +
      "</p><p>" +
      esc(role.summary || "匹配依据待补充") +
      '</p><p class="career-el-risk"><strong>风险：</strong>' +
      esc(role.risk || "招聘状态、职责与个人资格待核实") +
      "</p><p><strong>下一步：</strong>" +
      esc(role.next) +
      '</p><div class="career-el-links">' +
      anchor(role.anchor, "岗位证据 ↗") +
      external(role.source, "公告来源 ↗") +
      "</div></article>"
    );
  }
  function renderDetail() {
    if (!selected) {
      detail.hidden = true;
      detail.replaceChildren();
      wrapper.classList.remove("career-el-has-detail");
      return;
    }
    wrapper.classList.add("career-el-has-detail");
    detail.hidden = false;
    const close = '<button type="button" class="career-el-close" data-el-close aria-label="关闭企业详情">关闭 ×</button>';
    if (selected === "unlinked") {
      detail.innerHTML =
        '<div class="career-el-detail-heading"><div><h3>待关联岗位证据</h3><p class="career-el-meta">' +
        model.unmatched.length +
        " 个主体 · " +
        model.totals.unlinked +
        " 条记录</p></div>" +
        close +
        "</div><p>名称尚未与目标单位精确对应，原始岗位与证据独立保留，不计为新增目标单位。</p>" +
        model.unmatched.map((row) => "<section><h4>" + esc(row.name) + "</h4>" + row.roles.map(detailRole).join("") + "</section>").join("");
      return;
    }
    const unit = model.companies.find((item) => item.id === selected);
    if (!unit) {
      selected = null;
      renderDetail();
      return;
    }
    detail.innerHTML =
      '<div class="career-el-detail-heading"><div><h3>' +
      esc(unit.name) +
      '</h3><p class="career-el-meta">' +
      esc(unit.city.join(" / ") || "地点待核实") +
      " · " +
      esc(unit.org.label) +
      " · " +
      unit.roles.length +
      " 条记录</p></div>" +
      close +
      "</div><section><h4>企业定位</h4><p>" +
      esc(unit.ownership || "性质待核实") +
      "</p><p>" +
      esc(unit.location || "地点待核实") +
      '</p><div class="career-el-directions">' +
      unit.focus.map((f) => "<span>" + esc(f) + "</span>").join("") +
      "</div>" +
      (unit.record.evidence_note ? "<p><strong>产业与跟踪依据：</strong>" + esc(unit.record.evidence_note) + "</p>" : "") +
      "</section><section><h4>具体岗位线索</h4>" +
      (unit.roles.length ? unit.roles.map(detailRole).join("") : "<p>暂无关联具体岗位证据，不认定为在招。</p>") +
      "</section><section><h4>跟踪方向（非现有空缺）</h4><p>" +
      esc(unit.watch.join("；") || "待核实") +
      '</p></section><section><h4>证据与招聘渠道</h4><div class="career-el-sources">' +
      anchor("career-unit-" + unit.id, "完整单位产业依据 ↗") +
      unit.sources.map((s) => external(s.url, s.label + " ↗")).join("") +
      calendarLink(unit) +
      (unit.calendar && unit.calendar.parent ? anchor("calendar-" + unit.calendar.parent, "集团招聘日历 ↗") : "") +
      "</div></section>";
  }
  function render(resetLimit = true) {
    if (!model) return;
    if (resetLimit) limit = 6;
    const filterValues = Object.fromEntries(filters.map((s) => [s.dataset.elFilter, s.value]));
    const matched = model.companies
      .filter((unit) => matches(unit, { stat, quick, query: search.value, filters: filterValues }))
      .sort((a, b) => compare(a, b, sort.value));
    stats.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.elStat === stat)));
    quicks.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.elQuick === quick)));
    q("[data-el-ai-note]").hidden = quick !== "ai-catalysis";
    Object.entries(model.totals).forEach(([key, count]) => {
      const el = q('[data-el-count="' + key + '"]');
      if (el) el.textContent = key === "active" && !live ? "—" : String(count);
    });
    const unlinked = q("#career-enterprise-unlinked");
    unlinked.hidden = !model.totals.unlinked;
    q("[data-el-unlinked-count]").textContent = model.unmatched.length + " 个主体名称 · " + model.totals.unlinked + " 条岗位记录";
    q("[data-el-results]").textContent =
      matched.length + " 家目标单位 · " + matched.reduce((sum, unit) => sum + unit.roles.length, 0) + " 条已关联线索记录";
    gallery.innerHTML = matched.length
      ? matched.slice(0, limit).map(card).join("") +
        (matched.length > limit
          ? '<button type="button" class="career-el-more" data-el-more>查看更多企业（剩余 ' + (matched.length - limit) + " 家）</button>"
          : "")
      : '<p class="career-el-empty">暂无符合筛选条件的企业。</p>';
    renderDetail();
  }
  function closeDetail() {
    const previous = selected;
    selected = null;
    render(false);
    if (previous && previous !== "unlinked") {
      const button = qa("[data-el-open]").find((b) => b.dataset.elOpen === previous);
      if (button) button.focus();
    } else if (previous === "unlinked") q("[data-el-unlinked]").focus();
  }
  function clearFilters() {
    stat = "all";
    quick = "all";
    search.value = "";
    filters.forEach((s) => {
      s.value = "";
    });
    sort.value = "priority";
    selected = null;
  }
  stats.forEach((b) =>
    b.addEventListener("click", () => {
      clearFilters();
      stat = b.dataset.elStat;
      render();
    })
  );
  quicks.forEach((b) =>
    b.addEventListener("click", () => {
      quick = b.dataset.elQuick;
      stat = "all";
      selected = null;
      render();
    })
  );
  filters.concat(sort).forEach((s) =>
    s.addEventListener("change", () => {
      selected = null;
      render();
    })
  );
  search.addEventListener("input", () => {
    selected = null;
    render();
  });
  q("[data-el-reset]").addEventListener("click", () => {
    clearFilters();
    render();
  });
  q("[data-el-unlinked]").addEventListener("click", () => {
    selected = "unlinked";
    render(false);
    q("[data-el-close]").focus();
    detail.scrollIntoView({ block: "nearest" });
  });
  root.addEventListener("click", (event) => {
    const open = event.target.closest("[data-el-open]");
    if (open) {
      selected = open.dataset.elOpen;
      render(false);
      q("[data-el-close]").focus();
      detail.scrollIntoView({ block: "nearest" });
    }
    if (event.target.closest("[data-el-close]")) closeDetail();
    if (event.target.closest("[data-el-more]")) {
      limit += 6;
      render(false);
    }
  });
  root.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && selected) closeDetail();
  });
  function rebuild() {
    if (raw) {
      model = buildModel(raw, live);
      render(false);
    }
  }
  document.addEventListener("career:active-state", (event) => {
    const next = event.detail;
    if (!next || !Array.isArray(next.ids)) return;
    const signature = next.chinaDate + ":" + next.ids.slice().sort().join("|");
    if (signature === liveSignature) return;
    live = next;
    liveSignature = signature;
    rebuild();
  });
  // A build-specific URL prevents stale page/data combinations after automatic updates.
  root.setAttribute("aria-busy", "true");
  fetch(root.dataset.source, { credentials: "same-origin" })
    .then((response) => {
      if (!response.ok) throw new Error("HTTP " + response.status);
      return response.json();
    })
    .then((data) => {
      raw = data;
      rebuild();
      root.setAttribute("aria-busy", "false");
    })
    .catch((error) => {
      root.setAttribute("aria-busy", "false");
      q("[data-el-results]").textContent = "企业聚合视图加载失败；可使用下方完整企业研究与招聘档案。";
      console.error("Career enterprise library:", error);
    });
})();
