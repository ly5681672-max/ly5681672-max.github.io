(() => {
  "use strict";
  const root = document.querySelector("[data-career-research-editor]");
  if (!root) return;
  const API = "https://career-private-research.ly5681672.workers.dev";
  const status = root.querySelector("[data-research-status]");
  const list = root.querySelector("[data-research-list]");
  const editor = root.querySelector("[data-research-editor]");
  const form = root.querySelector("[data-research-form]");
  const addButton = root.querySelector("[data-research-add]");
  const loginButton = root.querySelector("[data-research-login]");
  const logoutButton = root.querySelector("[data-research-logout]");
  const allowedGroups = ["soe", "foreign", "listed", "research", "postdoc", "parttime"];
  const allowedGrades = ["", "A", "B", "C", "D"];
  const groupNames = {
    soe: "央企 / 国企",
    foreign: "外企 / 中外合资",
    listed: "上市企业",
    research: "科研院所 / 高校",
    postdoc: "博士后",
    parttime: "兼职",
  };
  const choiceValues = {
    location: ["广州", "深圳", "惠州", "东莞", "佛山", "中山", "珠海", "江门", "肇庆", "香港", "澳门"],
    ownership: [...Object.values(window.CareerClassification.organizations), "国有控股上市企业", "民营上市企业"],
    degree: [
      "博士（2027届应届）",
      "博士（2028届应届）",
      "博士（2029届应届）",
      "博士（2030届应届）",
      "博士（应届，届别待核实）",
      "博士（往届）",
      "博士（应往届不限）",
      "博士后",
      "硕士及以上",
      "本科及以上",
      "学历不限（原文明确）",
      "待核实",
    ],
    contract_type: [
      "正式劳动合同",
      "固定期限劳动合同",
      "无固定期限劳动合同",
      "事业编制",
      "事业单位聘用合同",
      "劳务派遣",
      "博士后协议",
      "实习 / 兼职协议",
      "待核实",
    ],
    age_limit: ["年龄不限（原文明确）", "30周岁及以下", "35周岁及以下", "40周岁及以下", "45周岁及以下", "仅应届", "届别待核实", "待核实"],
    clearance: ["需政审", "需涉密审查", "需签订竞业限制协议", "无特殊要求（已核实）", "待核实"],
    reaction_fit: ["热催化 / 烯烃环氧化", "热催化（其他反应）", "化工反应与工艺", "材料计算 / AI for Catalysis", "相邻方向", "不匹配", "待核实"],
    method_fit: [
      "DFT",
      "微观动力学 / MKM",
      "DFT + MKM",
      "机器学习 / AI for Catalysis",
      "分子动力学 / MD",
      "工艺模拟与工程",
      "实验表征与合成",
      "待核实",
    ],
    eligibility: ["符合条件（已核实）", "条件性考虑", "暂不符合", "届别待核实", "学历 / 专业待核实", "待核实"],
    source_kind: [
      "企业官网 / 招聘公告",
      "官方招聘公众号",
      "高校就业平台",
      "校园宣讲会",
      "第三方招聘平台",
      "企业年报 / 官方资料",
      "员工面谈 / 内部推荐",
      "媒体报道",
      "UGC / 社区讨论",
      "待核实",
    ],
  };
  const evidenceChoices = {
    money_and_security: ["薪资待遇", "年终奖与绩效", "五险一金", "补贴与福利", "合同性质", "服务期与违约金", "岗位稳定性"],
    growth_and_prospects: ["实际工作内容", "方向匹配", "方法匹配", "科研资源", "晋升与职称", "培训与发展", "行业前景"],
    environment_and_people: ["工作地点", "团队构成", "领导与管理", "团队氛围", "办公环境", "协作方式"],
    wellbeing: ["工作时间", "加班频率", "出差频率", "通勤", "住宿与租房", "工作压力", "休假制度"],
  };
  const labels = ["原文", "待核实", "面谈", "估算", "UGC信号", "已知"];
  let token = sessionStorage.getItem("career_private_session") || "";
  let records = [];
  let editingId = "";
  const say = (message) => {
    status.textContent = message;
  };
  const el = (tag, text, cls) => {
    const n = document.createElement(tag);
    if (text !== undefined) n.textContent = text;
    if (cls) n.className = cls;
    return n;
  };
  function makeField(name, label, value = "", type = "text", required = false) {
    const wrap = el("label", undefined, "career-research-field");
    wrap.append(el("span", label));
    const input = type === "textarea" ? document.createElement("textarea") : document.createElement("input");
    if (type !== "textarea") input.type = type;
    input.name = name;
    input.value = value ?? "";
    if (required) input.required = true;
    if (name === "score") {
      input.min = "0";
      input.max = "100";
      input.step = "any";
    }
    wrap.append(input);
    return wrap;
  }
  function makeSelect(name, label, values, value) {
    const wrap = el("label", undefined, "career-research-field");
    wrap.append(el("span", label));
    const select = document.createElement("select");
    select.name = name;
    if (name === "group") select.required = true;
    values.forEach((v) => {
      const o = el("option", (name === "group" ? groupNames[v] : v) || "请选择");
      o.value = v;
      o.selected = v === value;
      select.append(o);
    });
    wrap.append(select);
    return wrap;
  }
  function makeChoice(name, label, values, value = "", required = false) {
    const wrap = el("div", undefined, "career-research-field");
    const customOption = "__career_custom__";
    const current = String(value ?? "");
    const isCustom = Boolean(current && !values.includes(current));
    const selector = document.createElement("select");
    selector.setAttribute("aria-label", label);
    selector.required = required;
    ["", ...values, customOption].forEach((v) => {
      const option = el("option", v === customOption ? "自定义 / 其他（手动填写）" : v || "请选择");
      option.value = v;
      selector.append(option);
    });
    selector.value = isCustom ? customOption : current;
    const multiline = ["reaction_fit", "method_fit", "eligibility"].includes(name);
    const custom = document.createElement(multiline ? "textarea" : "input");
    if (multiline) custom.rows = 2;
    else custom.type = "text";
    custom.value = isCustom ? current : "";
    custom.placeholder = name === "location" ? "例如：广州 · 黄埔区 / 开发区" : "请输入具体内容";
    custom.setAttribute("aria-label", label + "（自定义）");
    const stored = document.createElement("input");
    stored.type = "hidden";
    stored.name = name;
    const sync = () => {
      const active = selector.value === customOption;
      custom.hidden = !active;
      custom.disabled = !active;
      custom.required = active;
      stored.value = active ? custom.value : selector.value;
    };
    selector.addEventListener("change", sync);
    custom.addEventListener("input", sync);
    sync();
    wrap.append(el("span", label), selector, custom, stored);
    return wrap;
  }
  const fields = [
    ["unit", "企业全称", "text", true],
    ["location", "城市 + 区/园区", "choice", true],
    ["position", "岗位 / 单位线索", "text", false],
    ["unit_id", "企业库 ID", "text", false],
    ["ownership", "单位性质", "choice", false],
    ["group", "档案分组（原存储分类，非单位性质）", "select", false],
    ["grade", "匹配档位", "select", false],
    ["score", "综合评分（0–100）", "number", false],
    ["degree", "学历 / 应届届别", "choice", false],
    ["salary", "薪资原文口径", "textarea", false],
    ["salary_components", "薪资构成（月薪×月数+年终+补贴）", "textarea", false],
    ["contract_type", "合同性质", "choice", false],
    ["age_limit", "年龄 / 届别门槛", "choice", false],
    ["service_term", "服务期与违约金", "textarea", false],
    ["clearance", "政审 / 涉密 / 竞业", "choice", false],
    ["actual_work", "实际工作内容：催化机理 / DFT / MKM 或工艺工程", "textarea", false],
    ["reaction_fit", "方向匹配", "choice", false],
    ["method_fit", "方法匹配", "choice", false],
    ["fit_summary", "匹配结论", "textarea", false],
    ["eligibility", "个人可投性", "choice", false],
    ["growth", "成长与前景", "textarea", false],
    ["promotion", "晋升通道与职称", "textarea", false],
    ["team_note", "团队构成（面谈确认）", "textarea", false],
    ["pressure", "加班 / 出差 / 项目节奏", "textarea", false],
    ["commute", "通勤与租房成本（估算注明依据）", "textarea", false],
    ["risk_note", "最大误判点 / 风险", "textarea", false],
    ["question", "待核实问题 / 面谈提问", "textarea", false],
    ["next_action", "下一步可执行动作", "textarea", false],
    ["source_url", "主要来源链接", "url", false],
    ["source_kind", "来源类型", "choice", false],
    ["reviewed_on", "调研日期", "date", true],
    ["verify_date", "核验日期", "date", false],
    ["record_by", "记录人", "text", false],
  ];
  function addEvidenceRow(dimension, item = {}) {
    const section = root.querySelector('[data-evidence-dimension="' + dimension + '"] [data-evidence-list]');
    const card = el("div", undefined, "career-research-evidence-row");
    const grid = el("div", undefined, "career-research-fields");
    const make = (name, label, value = "", type = "text", required = false) => {
      const field = makeField(name, label, value, type, required);
      const input = field.querySelector("input,textarea");
      input.dataset.evidenceField = name;
      input.removeAttribute("name");
      return field;
    };
    const tag = makeSelect("label", "证据等级", ["原文", "待核实", "面谈", "估算", "UGC信号", "已知"], item.label || "待核实");
    tag.querySelector("select").dataset.evidenceField = "label";
    tag.querySelector("select").removeAttribute("name");
    const itemField = makeChoice("item", "评估项目", evidenceChoices[dimension], item.item || "", true);
    const itemValue = itemField.querySelector('input[type="hidden"]');
    itemValue.dataset.evidenceField = "item";
    itemValue.removeAttribute("name");
    grid.append(tag, itemField, make("value", "调研内容 / 结论", item.value || "", "textarea", true));
    const source = el("div", undefined, "career-research-evidence-source");
    source.append(
      make("quote", "原文引文（仅原文必填）", item.quote || "", "textarea"),
      make("source_url", "来源 HTTPS 链接（仅原文必填）", item.source_url || "", "url"),
      make("captured_on", "抓取日期（仅原文必填）", item.captured_on || "", "date")
    );
    const remove = el("button", "删除这条证据", "career-research-danger");
    remove.type = "button";
    remove.addEventListener("click", () => card.remove());
    card.append(grid, source, remove);
    const labelSelect = tag.querySelector("select");
    const sync = () => {
      source.querySelectorAll("input,textarea").forEach((input) => {
        input.required = labelSelect.value === "原文";
      });
    };
    labelSelect.addEventListener("change", sync);
    sync();
    section.append(card);
  }
  function renderForm(record = {}) {
    const holder = root.querySelector("[data-research-fields]");
    holder.replaceChildren();
    fields.forEach(([name, label, type, required]) => {
      if (type === "select") holder.append(makeSelect(name, label, name === "group" ? ["", ...allowedGroups] : allowedGrades, record[name] || ""));
      else if (type === "choice") holder.append(makeChoice(name, label, choiceValues[name], record[name], required));
      else
        holder.append(makeField(name, label, record[name] ?? (name === "reviewed_on" ? new Date().toISOString().slice(0, 10) : ""), type, required));
    });
    root.querySelectorAll("[data-evidence-list]").forEach((node) => node.replaceChildren());
    ["money_and_security", "growth_and_prospects", "environment_and_people", "wellbeing"].forEach((key) => {
      const rows = record.dimensions?.[key] || [];
      rows.forEach((item) => addEvidenceRow(key, item));
      root.querySelector('[data-evidence-dimension="' + key + '"] [data-evidence-add]').onclick = () => addEvidenceRow(key);
    });
    editingId = record.id || "";
    root.querySelector("[data-research-editor-title]").textContent = editingId ? "编辑企业调研档案" : "新增企业调研档案";
    editor.hidden = false;
    editor.scrollIntoView({ behavior: "smooth", block: "start" });
  }
  function collectEvidence() {
    const dimensions = {};
    ["money_and_security", "growth_and_prospects", "environment_and_people", "wellbeing"].forEach((key) => {
      const section = root.querySelector('[data-evidence-dimension="' + key + '"]');
      dimensions[key] = Array.from(section.querySelectorAll(".career-research-evidence-row"))
        .map((card) => {
          const item = {};
          card.querySelectorAll("[data-evidence-field]").forEach((field) => {
            item[field.dataset.evidenceField] = field.value.trim();
          });
          return item;
        })
        .filter((item) => item.item || item.value || item.quote || item.source_url);
    });
    return dimensions;
  }
  function appendSource(parent, value) {
    try {
      const url = new URL(value);
      if (url.protocol !== "https:" && url.protocol !== "http:") return;
      const a = el("a", "查看来源");
      a.href = url.href;
      a.target = "_blank";
      a.rel = "noopener noreferrer";
      parent.append(a);
    } catch {}
  }
  function renderCards() {
    list.replaceChildren();
    if (!records.length) {
      list.append(el("p", token ? "尚无私人调研档案。点击「新增调研企业」开始填写。" : "登录后加载私人企业调研档案。", "career-no-active"));
      return;
    }
    records.forEach((record) => {
      const article = el("article", undefined, "career-job-card career-my-research-card");
      const details = document.createElement("details");
      details.className = "career-more";
      const summary = document.createElement("summary");
      summary.append(
        el("strong", record.unit || "未命名企业", "career-unit-name"),
        document.createTextNode(" · " + (record.position || "单位线索") + " · " + (record.location || ""))
      );
      details.append(summary);
      const actions = el("div", undefined, "career-research-card-actions");
      const edit = el("button", "编辑档案", "career-research-secondary");
      edit.type = "button";
      edit.addEventListener("click", () => renderForm(record));
      const del = el("button", "删除档案", "career-research-danger");
      del.type = "button";
      del.addEventListener("click", () => removeRecord(record.id));
      actions.append(edit, del);
      details.append(actions);
      fields.forEach(([name, label]) => {
        if (name === "unit" || name === "location" || name === "position" || !record[name]) return;
        const p = el("p");
        p.append(el("strong", label + "："));
        if (name === "source_url") appendSource(p, record[name]);
        else p.append(document.createTextNode(name === "group" ? groupNames[record[name]] || record[name] : record[name]));
        details.append(p);
      });
      ["money_and_security", "growth_and_prospects", "environment_and_people", "wellbeing"].forEach((key, i) => {
        const fold = document.createElement("details");
        fold.className = "career-more career-role-fold";
        fold.append(el("summary", ["一、钱与保障", "二、成长与前景", "三、环境与人", "四、身心状态"][i]));
        (record.dimensions?.[key] || []).forEach((item) => {
          const p = el("p");
          p.append(el("strong", (item.item || "评估项") + "【" + (item.label || "待核实") + "】："), document.createTextNode(item.value || "待核实"));
          fold.append(p);
          if (item.quote) fold.append(el("blockquote", item.quote));
          if (item.captured_on) fold.append(el("p", "抓取日期：" + item.captured_on));
          if (item.source_url) appendSource(fold, item.source_url);
        });
        details.append(fold);
      });
      article.append(details);
      list.append(article);
    });
  }
  async function api(path, options = {}) {
    const response = await fetch(API + path, {
      ...options,
      headers: {
        ...(options.headers || {}),
        ...(token ? { Authorization: "Bearer " + token } : {}),
        ...(options.body ? { "Content-Type": "application/json" } : {}),
      },
      cache: "no-store",
    });
    const data = await response.json().catch(() => ({}));
    if (response.status === 401 || response.status === 403) clearSession();
    if (!response.ok) throw new Error(data.error || "请求失败（HTTP " + response.status + "）");
    return data;
  }
  function clearEditor() {
    editingId = "";
    editor.hidden = true;
    root.querySelector("[data-research-fields]").replaceChildren();
    root.querySelectorAll("[data-evidence-list]").forEach((node) => node.replaceChildren());
  }
  function clearSession() {
    token = "";
    sessionStorage.removeItem("career_private_session");
    records = [];
    clearEditor();
    renderCards();
    addButton.disabled = true;
    logoutButton.hidden = true;
    loginButton.hidden = false;
  }
  async function loadRecords() {
    if (!token) {
      clearSession();
      return false;
    }
    const currentToken = token;
    try {
      const data = await api("/api/companies");
      if (token !== currentToken) return false;
      records = data.companies || [];
      renderCards();
      addButton.disabled = false;
      logoutButton.hidden = false;
      loginButton.hidden = true;
      say("已通过 GitHub 身份认证，私人档案已加载。");
      return true;
    } catch (e) {
      say(e.message);
      return false;
    }
  }
  async function finishOAuth() {
    const hash = new URLSearchParams(location.hash.slice(1));
    const code = hash.get("research_auth_code");
    if (!code) return;
    history.replaceState(null, "", location.pathname + location.search);
    say("正在验证 GitHub 登录…");
    try {
      const result = await fetch(API + "/auth/exchange", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code }),
      });
      const data = await result.json();
      if (!result.ok) throw new Error(data.error || "登录验证失败");
      token = data.token;
      sessionStorage.setItem("career_private_session", token);
    } catch (e) {
      say(e.message);
    }
  }
  async function saveRecord(event) {
    event.preventDefault();
    if (!token) {
      say("请先登录。");
      return;
    }
    const record = {};
    fields.forEach(([name]) => {
      const v = form.elements[name]?.value?.trim();
      if (v) record[name] = v;
    });
    record.id = editingId || "company-" + Date.now().toString(36) + "-" + crypto.randomUUID().slice(0, 8);
    editingId = record.id;
    record.status = "待核实";
    record.record_by = record.record_by || "本人";
    record.dimensions = collectEvidence();
    const invalid = Object.values(record.dimensions)
      .flat()
      .some((item) => !labels.includes(item.label) || (item.label === "原文" && (!item.quote || !item.source_url || !item.captured_on)));
    if (invalid) {
      say("证据标签不合法，或原文证据缺少引文、HTTPS 来源和抓取日期。");
      return;
    }
    const button = form.querySelector('[type="submit"]');
    button.disabled = true;
    try {
      await api("/api/companies", { method: "POST", body: JSON.stringify(record) });
      clearEditor();
      if (await loadRecords()) say("私人档案保存成功。");
      else say("已保存，但档案列表未能重新加载，请刷新或重新登录。");
    } catch (e) {
      say(e.message);
    } finally {
      button.disabled = false;
    }
  }
  async function removeRecord(id) {
    if (!confirm("确定删除这份私人企业调研档案？")) return;
    try {
      await api("/api/companies/" + encodeURIComponent(id), { method: "DELETE" });
      if (await loadRecords()) say("档案已删除。");
      else say("已删除，但档案列表未能重新加载，请刷新或重新登录。");
    } catch (e) {
      say(e.message);
    }
  }
  loginButton.addEventListener("click", () => {
    location.href = API + "/auth/login";
  });
  logoutButton.addEventListener("click", async () => {
    try {
      await api("/auth/logout", { method: "POST" });
      say("已退出登录。");
    } catch {
      say("本地已退出，服务端会话注销暂未确认。");
    } finally {
      clearSession();
    }
  });
  addButton.addEventListener("click", () => renderForm({}));
  root.querySelector("[data-research-cancel]").addEventListener("click", () => {
    clearEditor();
  });
  form.addEventListener("submit", saveRecord);
  finishOAuth().then(loadRecords);
})();
