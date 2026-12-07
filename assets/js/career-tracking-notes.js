(() => {
  "use strict";

  const root = document.querySelector("[data-career-tracking]");
  if (!root) return;

  const rawInput = root.querySelector("#career-tracking-raw");
  const rendered = root.querySelector("#career-tracking-rendered");
  const status = root.querySelector("[data-tracking-status]");
  const tagsHost = root.querySelector("[data-tracking-tags]");
  const metadataHost = root.querySelector("[data-tracking-metadata]");
  const empty = root.querySelector("[data-tracking-empty]");
  const source = rawInput ? rawInput.value : "";

  const setStatus = (message, state = "ready") => {
    status.textContent = message;
    status.dataset.state = state;
  };

  function parseFrontMatter(markdown) {
    const match = markdown.match(/^---\s*\r?\n([\s\S]*?)\r?\n---\s*(?:\r?\n|$)/);
    if (!match) return { body: markdown, metadata: {} };
    const metadata = {};
    let currentKey = "";
    for (const rawLine of match[1].split(/\r?\n/)) {
      const line = rawLine.trim();
      if (!line || line.startsWith("#")) continue;
      const pair = line.match(/^([\w.-]+)\s*:\s*(.*)$/);
      if (pair) {
        currentKey = pair[1];
        const value = pair[2].trim();
        if (!value) metadata[currentKey] = [];
        else if (value.startsWith("[") && value.endsWith("]")) {
          metadata[currentKey] = value
            .slice(1, -1)
            .split(",")
            .map((v) => v.trim().replace(/^['"]|['"]$/g, ""))
            .filter(Boolean);
        } else {
          metadata[currentKey] = value.replace(/^['"]|['"]$/g, "");
        }
      } else if (currentKey && /^-\s+/.test(line)) {
        if (!Array.isArray(metadata[currentKey])) metadata[currentKey] = [metadata[currentKey]].filter(Boolean);
        metadata[currentKey].push(line.replace(/^-\s+/, "").replace(/^['"]|['"]$/g, ""));
      }
    }
    return { body: markdown.slice(match[0].length), metadata };
  }

  function addMetadata(metadata) {
    const entries = Object.entries(metadata).filter(([key, value]) => key !== "tags" && value !== "" && (!Array.isArray(value) || value.length));
    entries.forEach(([key, value]) => {
      const item = document.createElement("span");
      item.className = "career-tracking-meta-item";
      const label = document.createElement("strong");
      label.textContent = key;
      const content = document.createElement("span");
      content.textContent = Array.isArray(value) ? value.join("、") : String(value);
      item.append(label, content);
      metadataHost.append(item);
    });

    const tags = Array.isArray(metadata.tags) ? metadata.tags : metadata.tags ? [metadata.tags] : [];
    tags.forEach((tag) => {
      const chip = document.createElement("span");
      chip.className = "career-tracking-tag";
      chip.textContent = String(tag);
      tagsHost.append(chip);
    });
  }

  function buildFoldTree(container) {
    const nodes = Array.from(container.childNodes);
    let index = 0;
    const headingLevel = (node) => (node.nodeType === Node.ELEMENT_NODE && /^H[1-6]$/.test(node.tagName) ? Number(node.tagName.slice(1)) : 0);

    function parseChildren(parentLevel) {
      const fragment = document.createDocumentFragment();
      while (index < nodes.length) {
        const node = nodes[index];
        const level = headingLevel(node);
        if (level && level <= parentLevel) break;
        if (!level) {
          fragment.append(node);
          index += 1;
          continue;
        }

        const details = document.createElement("details");
        details.className = "career-tracking-fold";
        details.dataset.level = String(level);
        const summary = document.createElement("summary");
        summary.innerHTML = node.innerHTML;
        if (node.id) details.id = node.id;
        details.append(summary);
        index += 1;
        details.append(parseChildren(level));
        fragment.append(details);
      }
      return fragment;
    }

    container.replaceChildren(parseChildren(0));
  }

  const parsed = parseFrontMatter(source);
  addMetadata(parsed.metadata);
  const hasRenderedContent = rendered && rendered.textContent.trim().length > 0;
  if (!hasRenderedContent) {
    empty.hidden = false;
    setStatus("已同步 · 暂无手动记录", "ready");
  } else {
    empty.hidden = true;
    buildFoldTree(rendered);
    setStatus("已同步 · 当前展示为最近一次成功部署版本", "ready");
  }

  root.querySelector("[data-action='expand']").addEventListener("click", () => {
    root.querySelectorAll(".career-tracking-fold").forEach((item) => {
      item.open = true;
    });
  });
  root.querySelector("[data-action='collapse']").addEventListener("click", () => {
    root.querySelectorAll(".career-tracking-fold").forEach((item) => {
      item.open = false;
    });
  });
  root.querySelector("[data-action='copy-md']").addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(source);
      setStatus("Markdown 原文已复制", "ready");
    } catch (_) {
      setStatus("复制失败，请检查浏览器剪贴板权限", "error");
    }
  });
  root.querySelector("[data-action='copy-text']").addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(rendered.innerText.trim());
      setStatus("纯文本已复制", "ready");
    } catch (_) {
      setStatus("复制失败，请检查浏览器剪贴板权限", "error");
    }
  });
  root
    .querySelector("[data-action='download-md']")
    .addEventListener("click", () => download(source, "岗位追踪注意事项.md", "text/markdown;charset=utf-8"));
  root
    .querySelector("[data-action='download-txt']")
    .addEventListener("click", () => download(rendered.innerText.trim(), "岗位追踪注意事项.txt", "text/plain;charset=utf-8"));
  root.querySelector("[data-action='print']").addEventListener("click", () => window.print());
  root.querySelector("[data-action='email']").addEventListener("click", () => {
    const subject = encodeURIComponent("岗位追踪注意事项");
    const body = encodeURIComponent(rendered.innerText.trim().slice(0, 8000));
    window.location.href = `mailto:?subject=${subject}&body=${body}`;
  });

  function download(content, filename, type) {
    const blob = new Blob([content], { type });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    link.click();
    URL.revokeObjectURL(url);
  }
})();
