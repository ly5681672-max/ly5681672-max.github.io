/* Sort the entire note archive, not just the currently paginated subset. */
(() => {
  const list = document.getElementById("academic-note-list");
  const select = document.getElementById("note-sort");
  if (!list || !select) return;
  const entries = Array.from(list.children);
  const names = new Intl.Collator("zh-CN", { numeric: true, sensitivity: "base" });
  const byName = (a, b) => names.compare(a.dataset.noteTitle, b.dataset.noteTitle);
  function sort() {
    const mode = select.value;
    const sorted = [...entries].sort((a, b) => {
      if (mode === "name") return byName(a, b) || Number(b.dataset.noteUpdated) - Number(a.dataset.noteUpdated);
      const key = mode === "published" ? "notePublished" : "noteUpdated";
      return Number(b.dataset[key]) - Number(a.dataset[key]) || byName(a, b);
    });
    list.append(...sorted);
  }
  select.addEventListener("change", sort);
  sort();
})();
