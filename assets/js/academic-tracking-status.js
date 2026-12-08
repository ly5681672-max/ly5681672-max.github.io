/* Report deployed freshness without changing bibliographic data or calling APIs. */
(() => {
  const el = document.getElementById("academic-tracking-status");
  if (!el) return;
  const date = (value) => new Date(value);
  const beijing = (value) => new Date(value.getTime() + 8 * 3600000).toISOString();
  const now = new Date();
  const today = beijing(now).slice(0, 10);
  const latest = date(el.dataset.latest);
  const candidates = date(el.dataset.candidates);
  const valid = [latest, candidates].every((value) => Number.isFinite(value.getTime()) && value <= now);
  const fresh = valid && [latest, candidates].every((value) => beijing(value).slice(0, 10) === today);
  const stamp = Number.isFinite(latest.getTime()) ? beijing(latest).slice(0, 16).replace("T", " ") : "尚无记录";
  const clock = beijing(now).slice(11, 16);
  const strong = document.createElement("strong");
  strong.textContent = fresh
    ? "今日学术追踪数据已发布"
    : !valid || clock >= "17:30"
      ? "学术追踪更新异常：今日有效数据尚未发布"
      : clock >= "08:23"
        ? "学术追踪尚未完成今日更新（可能为调度或发布延迟）"
        : "今日学术追踪待执行";
  const link = document.createElement("a");
  link.href = "https://github.com/ly5681672-max/ly5681672-max.github.io/actions/workflows/domain-experts-monitor.yml";
  link.textContent = "查看运行记录";
  el.replaceChildren(strong, "；最近有效检索：" + stamp + "（北京时间）。", link);
})();
