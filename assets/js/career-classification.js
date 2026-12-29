/* Shared display taxonomy; never changes source groups, eligibility, or live-notice gates. */
(function (root) {
  "use strict";
  const organizations = {
    soe: "央企/国企",
    joint: "中外合资",
    foreign: "外企",
    listed: "上市企业",
    private: "民营企业",
    research: "科研机构",
    university: "高校",
    enterprise: "其他企业",
    unknown: "性质待核实",
  };
  const matches = {
    verified: "专业匹配已核验",
    direct: "方向相关",
    method: "方法匹配",
    conditional: "条件性考虑",
    backup: "非核心备选",
    low: "低匹配/观察",
    unverified: "匹配待核实",
  };
  function organization(unit) {
    const o = String(unit.ownership || ""),
      g = String(unit.group || ""),
      name = String(unit.name || "");
    const result = (key) => ({ keys: [key], label: organizations[key] });
    if (/中外合资|合资炼化/.test(o)) return result("joint");
    if (/高校|大学|高等学校/.test(o) || /大学[（(·\s]|大学$/.test(name)) return result("university");
    if (/上市/.test(o) || (!o && g === "listed")) {
      const keys = ["listed"];
      if (/国有控股|国资控股/.test(o)) keys.push("soe");
      if (/民营/.test(o)) keys.push("private");
      return { keys, label: keys.includes("soe") ? "国有控股上市企业" : keys.includes("private") ? "民营上市企业" : "上市企业" };
    }
    if (g === "soe") {
      if (/待复核|另行核验|待核实/.test(o)) return result("unknown");
      if (/央企|国企|国有|国资|全资|中国石化所属|中国海洋石油集团所属|中国石油集团所属|中国中化|中国保利/.test(o))
        return result("soe");
      return result("unknown");
    }
    if (g === "research" || /科学院.*研究所$/.test(name) || /科研院所|科研机构/.test(o)) return result("research");
    if (g === "foreign" || /外资|外商独资/.test(o)) return result("foreign");
    if (/民营/.test(o)) return result("private");
    if (g === "enterprise" || /企业|公司/.test(o)) return result("enterprise");
    return result("unknown");
  }
  function roleMatch(row, kind) {
    if (row.professional_fit_verified === true || kind === "active") return "verified";
    if (kind === "featured") return row.match_type === "computation_direct" ? "method" : "direct";
    if (row.review_track === "low") return "low";
    if (row.review_track === "backup") return "backup";
    if (row.consideration_eligible === true) return "conditional";
    return "unverified";
  }
  function earlierCohort(row) {
    const cohort = Number(row.recruitment_cohort);
    return Number.isInteger(cohort) && cohort >= 2000 && cohort < 2029;
  }
  function fillOptions(select, values) {
    if (!select) return;
    const current = select.value;
    select.replaceChildren(new Option("全部", ""));
    Object.entries(values).forEach(([key, label]) => select.add(new Option(label, key)));
    if (Object.prototype.hasOwnProperty.call(values, current)) select.value = current;
  }
  const api = { organizations, matches, organization, roleMatch, earlierCohort, fillOptions };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.CareerClassification = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
