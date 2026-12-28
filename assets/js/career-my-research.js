(() => {
  "use strict";
  const root = document.querySelector("[data-career-research-editor]");
  if (!root) return;
  const repo = "ly5681672-max/ly5681672-max.github.io";
  const workflow = "career-research-save.yml";
  const allowedLabels = ["原文", "待核实", "面谈", "估算", "UGC信号", "已知"];
  let token = "";
  let records = [];
  const dataNode = document.getElementById("career-my-research-data");
  try {
    records = JSON.parse(dataNode?.textContent || "[]");
    if (!Array.isArray(records)) records = [];
  } catch (_) {
    records = [];
  }

  const editor = root.querySelector("[data-research-editor]");
  const form = root.querySelector("[data-research-form]");
  const auth = root.querySelector("[data-research-auth]");
  const authInput = root.querySelector("[data-research-token]");
  const status = root.querySelector("[data-research-status]");
  const dimensions = [
    ["money_and_security", "钱与保障"],
    ["growth_and_prospects", "成长与前景"],
    ["environment_and_people", "环境与人"],
    ["wellbeing", "身心状态"],
  ];

  function say(message, kind = "info") {
    status.textContent = message;
    status.dataset.state = kind;
  }
  function slug(value) {
    return String(value || "")
      .trim()
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-|-$/g, "");
  }
  function field(name, label, value = "", type = "text", required = false) {
    const wrapper = document.createElement("label");
    wrapper.className = "career-research-field";
    const title = document.createElement("span");
    title.textContent = label;
    const input = document.createElement(type === "textarea" ? "textarea" : "input");
    if (type !== "textarea") input.type = type;
    input.name = name;
    input.dataset.field = name;
    input.value = value ?? "";
    if (required) input.required = true;
    if (type === "textarea") input.rows = 3;
    wrapper.append(title, input);
    return wrapper;
  }
  function selectField(name, label, choices, value = "") {
    const wrapper = document.createElement("label");
    wrapper.className = "career-research-field";
    const title = document.createElement("span");
    title.textContent = label;
    const select = document.createElement("select");
    select.name = name;
    select.dataset.field = name;
    choices.forEach((choice) => {
      const option = document.createElement("option");
      option.value = choice;
      option.textContent = choice || "请选择";
      if (choice === value) option.selected = true;
      select.append(option);
    });
    wrapper.append(title, select);
    return wrapper;
  }
  function evidenceRow(item = {}) {
    const row = document.createElement("div");
    row.className = "career-research-evidence-row";
    row.append(
      field("item", "评估项目", item.item || ""),
      selectField("label", "证据标签", ["", ...allowedLabels], item.label || "待核实"),
      field("value", "信息内容 / 结论", item.value || "", "textarea"),
      field("quote", "原文引文（原文标签必填）", item.quote || "", "textarea"),
      field("source_url", "来源链接（原文标签必填）", item.source_url || "", "url"),
      field("captured_on", "抓取日期（原文标签必填）", item.captured_on || "", "date"),
      field("question", "面谈提问（如适用）", item.question || "", "textarea")
    );
    const remove = document.createElement("button");
    remove.type = "button";
    remove.className = "career-research-remove";
    remove.textContent = "移除此条";
    remove.addEventListener("click", () => row.remove());
    row.append(remove);
    return row;
  }
  function addEvidence(container, item) {
    container.append(evidenceRow(item));
  }
  function addDimension(container, key, title, items = []) {
    const section = document.createElement("section");
    section.className = "career-research-dimension";
    const heading = document.createElement("div");
    heading.className = "career-research-dimension-heading";
    const h = document.createElement("h4");
    h.textContent = title;
    const add = document.createElement("button");
    add.type = "button";
    add.className = "career-research-secondary";
    add.textContent = "＋ 添加评估项";
    const rows = document.createElement("div");
    rows.dataset.evidence = key;
    rows.className = "career-research-evidence-list";
    (items.length ? items : [{ label: "待核实" }]).forEach((item) => addEvidence(rows, item));
    add.addEventListener("click", () => addEvidence(rows, { label: "待核实" }));
    heading.append(h, add);
    section.append(heading, rows);
    container.append(section);
  }
  function readEvidence() {
    const result = {};
    dimensions.forEach(([key]) => {
      const rows = form.querySelectorAll("[data-evidence='" + key + "'] .career-research-evidence-row");
      result[key] = Array.from(rows).map((row) => {
        const item = {};
        row.querySelectorAll("[data-field]").forEach((input) => {
          if (input.value.trim()) item[input.dataset.field] = input.value.trim();
        });
        return item;
      }).filter((item) => Object.keys(item).length > 0);
    });
    return result;
  }
  function renderForm(record = {}) {
    form.replaceChildren();
    const basic = document.createElement("div");
    basic.className = "career-research-fields";
    [
      ["unit", "企业全称", record.unit || "", "text", true],
      ["unit_id", "企业库 ID（如有）", record.unit_id || ""],
      ["location", "城市 + 区/园区", record.location || "", "text", true],
      ["ownership", "企业性质", record.ownership || ""],
      ["position", "岗位 / 单位线索", record.position || "单位线索·无具体岗位"],
      ["degree", "学历 / 应届届别要求", record.degree || record.education_requirement || "待核实"],
      ["salary_components", "薪资构成（月薪 × 月数 + 年终 + 补贴）", record.salary_components || "待核实", "textarea"],
      ["reviewed_on", "调研日期", record.reviewed_on || new Date().toISOString().slice(0, 10), "date"],
      ["record_by", "记录人", record.record_by || "本人"],
      ["source_url", "主要来源链接", record.source_url || "", "url"],
      ["source_kind", "主要来源类型", record.source_kind || "官网 / 招聘公告"],
      ["salary", "薪资原文口径", record.salary || "待核实", "textarea"],
      ["contract_type", "合同性质", record.contract_type || "待核实"],
      ["age_limit", "年龄 / 届别门槛", record.age_limit || "待核实"],
      ["service_term", "服务期与违约金", record.service_term || "待核实"],
      ["clearance", "政审 / 涉密 / 竞业", record.clearance || "待核实"],
      ["actual_work", "实际工作内容：是否涉及催化机理 / DFT / 微观动力学", record.actual_work || "待核实", "textarea"],
      ["promotion", "晋升通道与职称路径", record.promotion || "待核实", "textarea"],
      ["team_note", "团队构成 / 导师情况", record.team_note || "面谈确认", "textarea"],
      ["pressure", "加班 / 出差 / 项目节奏", record.pressure || "面谈确认", "textarea"],
      ["commute", "通勤与租房成本（估算注明依据）", record.commute || "待核实", "textarea"],
      ["fit_summary", "匹配结论", record.fit_summary || "", "textarea"],
      ["eligibility", "个人可投性判断", record.eligibility || "待核实", "textarea"],
      ["risk_note", "最大误判点 / 风险", record.risk_note || "", "textarea"],
      ["next_action", "下一步可执行动作", record.next_action || "", "textarea"],
    ].forEach(([name, label, value, type = "text", required = false]) => {
      basic.append(field(name, label, value, type, required));
    });
    const options = document.createElement("div");
    options.className = "career-research-fields";
    options.append(
      selectField("group", "单位分组", ["", "soe", "foreign", "listed", "research", "postdoc", "parttime"], record.group || "soe"),
      selectField("grade", "匹配档位", ["", "A", "B", "C", "D"], record.grade || ""),
      field("score", "综合分数（可选 0–100）", record.score ?? "", "number")
    );
    const fit = document.createElement("div");
    fit.className = "career-research-fields";
    fit.append(
      field("reaction_fit", "方向匹配（热催化 / 环氧化等）", record.reaction_fit || "", "textarea"),
      field("method_fit", "方法匹配（DFT / MKM / AI 等）", record.method_fit || "", "textarea"),
      field("growth", "成长与前景摘要", record.growth || "", "textarea")
    );
    const evidence = document.createElement("div");
    evidence.className = "career-research-evidence";
    dimensions.forEach(([key, title]) => addDimension(evidence, key, title, record.dimensions?.[key] || []));
    const todo = field("todo_text", "待核实清单（每行一条；格式：事项 | 确认渠道）", (record.todo || []).map((x) => [x.item, x.channel].filter(Boolean).join(" | ")).join("\n"), "textarea");
    const intro = document.createElement("p");
    intro.className = "career-research-hint";
    intro.textContent = "填写规则：原文必须提供引文、来源链接和抓取日期；没有公开证据写“待核实”；面谈信息不得写成事实；UGC 仅作为面谈前信号。招聘状态由每日官方复核独立判断。";
    const basicTitle = document.createElement("h4");
    basicTitle.textContent = "企业基本信息与保障";
    const matchTitle = document.createElement("h4");
    matchTitle.textContent = "研究方向与个人匹配";
    const evidenceTitle = document.createElement("h4");
    evidenceTitle.textContent = "四维证据记录";
    const todoTitle = document.createElement("h4");
    todoTitle.textContent = "待核实清单";
    const submit = document.createElement("button");
    submit.type = "submit";
    submit.className = "career-research-primary";
    submit.textContent = "保存档案";
    form.append(basicTitle, basic, matchTitle, options, fit, evidenceTitle, evidence, todoTitle, todo, intro, submit);
    form.dataset.editId = record.id || "";
  }
  function collect() {
    const result = {};
    form.querySelectorAll(".career-research-fields [data-field]").forEach((input) => {
      const key = input.dataset.field;
      if (input.value.trim()) result[key] = input.value.trim();
    });
    result.id = form.dataset.editId || slug(result.unit) || ("company-" + new Date().toISOString().slice(0, 10).replace(/-/g, "") + "-" + Math.random().toString(36).slice(2, 8));
    result.unit = result.unit || "";
    result.reviewed_on = result.reviewed_on || new Date().toISOString().slice(0, 10);
    result.record_by = result.record_by || "本人";
    result.status = "待核实";
    result.dimensions = readEvidence();
    result.todo = (form.querySelector('[data-field="todo_text"]')?.value || "")
      .split("\n").map((line) => line.trim()).filter(Boolean).slice(0, 6)
      .map((line) => { const [item, channel] = line.split("|").map((part) => part.trim()); return { item, channel: channel || "待指定" }; });
    delete result.todo_text;
    if (result.score !== undefined) result.score = Number(result.score);
    return result;
  }
  function openEditor(record = null) {
    renderForm(record || {});
    editor.hidden = false;
    editor.scrollIntoView({ behavior: "smooth", block: "start" });
    root.querySelector("[data-research-editor-title]").textContent = record ? "编辑企业调研档案" : "新增企业调研档案";
  }
  function closeEditor() {
    editor.hidden = true;
    form.replaceChildren();
  }
  async function dispatch(payload) {
    if (!token) {
      auth.hidden = false;
      authInput.focus();
      say("请先连接 GitHub，授权信息仅保存在当前页面内存。", "warning");
      return;
    }
    const response = await fetch("https://api.github.com/repos/" + repo + "/actions/workflows/" + workflow + "/dispatches", {
      method: "POST",
      headers: {
        Authorization: "Bearer " + token,
        Accept: "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ ref: "main", inputs: payload }),
    });
    if (!response.ok) {
      const detail = await response.text();
      throw new Error("GitHub 授权或提交失败（HTTP " + response.status + "）。请检查令牌是否具有本仓库 Actions: Read and write 权限。" + detail.slice(0, 180));
    }
    say("保存请求已提交。GitHub Actions 正在校验并写入档案，完成部署后刷新页面即可看到更新。", "success");
    closeEditor();
  }
  root.querySelector("[data-research-add]").addEventListener("click", () => openEditor());
  root.querySelector("[data-research-cancel]").addEventListener("click", closeEditor);
  root.querySelector("[data-research-auth-toggle]").addEventListener("click", () => { auth.hidden = !auth.hidden; });
  root.querySelector("[data-research-connect]").addEventListener("click", () => {
    const value = authInput.value.trim();
    if (!value.startsWith("github_pat_")) {
      say("请输入 GitHub Fine-grained Personal Access Token（github_pat_ 开头）。", "warning");
      return;
    }
    token = value;
    authInput.value = "";
    auth.hidden = true;
    say("GitHub 已在当前页面临时连接。令牌不会写入仓库或浏览器持久存储。", "success");
  });
  root.querySelector("[data-research-disconnect]").addEventListener("click", () => {
    token = "";
    say("已断开 GitHub 授权。", "info");
  });
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const record = collect();
    if (!record.unit || !record.location) {
      say("请至少填写企业全称和工作地点。", "warning");
      return;
    }
    if (!record.id || !/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(record.id)) {
      say("企业 ID 必须由英文字母、数字和连字符组成。", "warning");
      return;
    }
    const invalidOriginal = Object.values(record.dimensions).flat().some((item) =>
      item.label === "原文" && (!item.quote || !item.source_url || !item.captured_on)
    );
    if (invalidOriginal) {
      say("存在标记为“原文”但缺少引文、来源链接或抓取日期的条目，请补齐或调整标签。", "warning");
      return;
    }
    const button = form.querySelector("[type=submit]");
    button.disabled = true;
    button.textContent = "正在提交…";
    try {
      await dispatch({ operation: "save", record_json: JSON.stringify(record) });
    } catch (error) {
      say(error.message, "error");
    } finally {
      button.disabled = false;
      button.textContent = "保存档案";
    }
  });
  root.addEventListener("click", async (event) => {
    const edit = event.target.closest("[data-research-edit]");
    const remove = event.target.closest("[data-research-delete]");
    if (edit) {
      const record = records.find((item) => item.id === edit.dataset.researchEdit);
      if (record) openEditor(record);
    }
    if (remove) {
      const id = remove.dataset.researchDelete;
      if (!window.confirm("确定删除这家企业的个人调研档案？此操作会写入 GitHub 历史记录。")) return;
      try {
        await dispatch({ operation: "delete", record_id: id });
      } catch (error) {
        say(error.message, "error");
      }
    }
  });
  say("个人档案支持网页新增与编辑；连接 GitHub 后可跨设备保存。", "info");
})();