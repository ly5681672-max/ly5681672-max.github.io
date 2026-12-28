/*
 * This JavaScript code has been adapted from the article
 * https://css-tricks.com/reading-position-indicator/ authored by Pankaj Parashar,
 * published on the website https://css-tricks.com on the 7th of May, 2014.
 * Couple of changes were made to the original code to make it compatible
 * with the `al-folio` theme.
 *
 * v1.0 migration note:
 * Keep behavior equivalent to the previous jQuery implementation, but with
 * a dependency-free runtime so it works when jQuery is not loaded.
 */

const progressBar = document.getElementById("progress");

window.addEventListener("load", () => {
  setTimeout(progressBarSetup, 50);
});

function progressBarSetup() {
  if (!progressBar) return;

  if ("max" in document.createElement("progress")) {
    initializeProgressElement();
    document.addEventListener("scroll", () => {
      progressBar.value = getCurrentScrollPosition();
    });
    window.addEventListener("resize", initializeProgressElement);
  } else {
    resizeProgressBar();
    document.addEventListener("scroll", resizeProgressBar);
    window.addEventListener("resize", resizeProgressBar);
  }
}

function getCurrentScrollPosition() {
  return window.pageYOffset || document.documentElement.scrollTop || 0;
}

function getElementOuterHeightWithMargins(element) {
  if (!element) return 0;
  const styles = window.getComputedStyle(element);
  const marginTop = parseFloat(styles.marginTop) || 0;
  const marginBottom = parseFloat(styles.marginBottom) || 0;
  return element.getBoundingClientRect().height + marginTop + marginBottom;
}

function initializeProgressElement() {
  const navbar = document.getElementById("navbar");
  const navbarHeight = Math.round(getElementOuterHeightWithMargins(navbar));

  document.body.style.paddingTop = `${navbarHeight}px`;
  progressBar.style.top = `${navbarHeight}px`;
  progressBar.max = getDistanceToScroll();
  progressBar.value = getCurrentScrollPosition();
}

function getDistanceToScroll() {
  return Math.max(document.documentElement.scrollHeight - window.innerHeight, 0);
}

function resizeProgressBar() {
  progressBar.style.width = `${getWidthPercentage()}%`;
}

function getWidthPercentage() {
  const distanceToScroll = getDistanceToScroll();
  if (distanceToScroll === 0) return 0;
  return (getCurrentScrollPosition() / distanceToScroll) * 100;
}

/* Site enhancement: seek on the reading line; jump to main-content sections.
 * The al-folio progress indicator above remains the source of reading progress.
 */
(() => {
  "use strict";

  function initSectionProgress() {
    const progress = document.getElementById("progress");
    const main = document.querySelector('main, [role="main"]');
    if (!progress || !main || document.querySelector(".section-progress")) return;

    // Keep the tiny navigation stylesheet atomic with the script, so a
    // cached previous main.css never exposes an unstyled navigation overlay.
    const style = document.createElement("style");
    style.id = "section-progress-style";
    style.textContent = `.section-progress {
  position: fixed;
  left: 0;
  right: 0;
  height: 0;
  z-index: 11;
  color: var(--global-theme-color);
}
.section-progress[hidden],
.section-progress-toggle[hidden],
.section-progress-list[hidden] {
  display: none !important;
}
.section-progress-track {
  position: absolute;
  inset: -4px 0 auto;
  height: 11px;
  cursor: pointer;
}
.section-progress-markers {
  position: absolute;
  inset: 0 8px auto;
  pointer-events: none;
}
.section-progress-marker {
  position: absolute;
  top: -4px;
  width: 14px;
  height: 12px;
  border: 0;
  padding: 0;
  background: transparent;
  transform: translateX(-50%);
  pointer-events: auto;
  cursor: pointer;
}
.section-progress-marker::after {
  content: "";
  display: block;
  margin: auto;
  width: 4px;
  height: 6px;
  background: var(--global-theme-color);
  border-radius: 1px;
}
.section-progress-marker:hover::after,
.section-progress-marker:focus-visible::after {
  width: 8px;
  height: 8px;
}
.section-progress-toggle {
  position: absolute;
  right: 10px;
  top: 7px;
  padding: 2px 8px;
  color: var(--global-theme-color);
  font-size: 12px;
  line-height: 1.45;
  background: var(--global-bg-color);
  border: 1px solid var(--global-divider-color);
  border-radius: 3px;
  cursor: pointer;
}
.section-progress-list {
  position: absolute;
  top: 32px;
  right: 10px;
  width: min(340px, calc(100vw - 20px));
  max-height: min(55vh, 420px);
  overflow-y: auto;
  padding: 6px;
  background: var(--global-bg-color);
  border: 1px solid var(--global-divider-color);
  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.12);
  border-radius: 4px;
}
.section-progress-item {
  display: block;
  width: 100%;
  padding: 8px 10px;
  text-align: left;
  overflow-wrap: anywhere;
  color: var(--global-text-color);
  background: transparent;
  border: 0;
  border-radius: 3px;
  font-size: 13px;
  cursor: pointer;
}
.section-progress-item:hover,
.section-progress-item:focus-visible {
  color: var(--global-theme-color);
  background: var(--global-code-bg-color);
}
.section-progress-track:focus-visible,
.section-progress-marker:focus-visible,
.section-progress-toggle:focus-visible,
.section-progress-item:focus-visible {
  outline: 2px solid var(--global-theme-color);
  outline-offset: 1px;
}`;
    document.head.append(style);

    const make = (tag, className, label) => {
      const el = document.createElement(tag);
      el.className = className;
      if (label) el.textContent = label;
      return el;
    };
    const root = make("div", "section-progress");
    const track = make("div", "section-progress-track");
    track.tabIndex = 0;
    track.setAttribute("role", "slider");
    track.setAttribute("aria-label", "阅读进度，点击任意位置跳转");
    track.setAttribute("aria-valuemin", "0");
    track.setAttribute("aria-valuemax", "100");
    const markers = make("div", "section-progress-markers");
    const toggle = make("button", "section-progress-toggle", "章节");
    toggle.type = "button";
    toggle.title = "跳转到本页章节";
    toggle.setAttribute("aria-expanded", "false");
    toggle.setAttribute("aria-controls", "section-progress-list");
    const menu = make("div", "section-progress-list");
    menu.id = "section-progress-list";
    menu.hidden = true;
    menu.setAttribute("aria-label", "本页章节");
    root.append(track, markers, toggle, menu);
    progress.insertAdjacentElement("afterend", root);

    let entries = [];
    let raf = 0;
    const clamp = (n, low, high) => Math.min(Math.max(n, low), high);
    const maxScroll = () => Math.max(0, document.documentElement.scrollHeight - window.innerHeight);
    const offset = () => Math.max(0, progress.getBoundingClientRect().top) + 12;
    const targetY = (heading) => clamp(heading.getBoundingClientRect().top + window.scrollY - offset(), 0, maxScroll());
    const visible = (h) => {
      if (!h.getClientRects().length || !h.textContent.trim()) return false;
      for (let p = h; p && p !== main; p = p.parentElement) {
        if (p.hidden || (p.tagName === "DETAILS" && !p.open)) return false;
      }
      return true;
    };
    const getHeadings = () => {
      const h2 = [...main.querySelectorAll("h2")].filter(visible);
      return h2.length ? h2 : [...main.querySelectorAll("h3")].filter(visible);
    };
    const labelOf = (heading) => heading.textContent.replace(/\s+/g, " ").trim();
    const scroll = (y) =>
      window.scrollTo({
        top: clamp(y, 0, maxScroll()),
        behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "instant" : "smooth",
      });
    const setMenu = (open) => {
      menu.hidden = !open;
      toggle.setAttribute("aria-expanded", String(open));
    };
    function jump(heading) {
      if (!visible(heading)) return;
      setMenu(false);
      if (heading.id) {
        const url = new URL(location.href);
        url.hash = heading.id;
        history.replaceState(history.state, "", url);
      }
      scroll(targetY(heading));
    }
    function renderHeadings() {
      const headings = getHeadings();
      if (headings.length === entries.length && headings.every((h, i) => h === entries[i].heading && labelOf(h) === entries[i].label)) return;
      markers.replaceChildren();
      menu.replaceChildren();
      entries = headings.map((heading) => {
        const label = labelOf(heading);
        const mark = make("button", "section-progress-marker");
        mark.type = "button";
        mark.title = label;
        mark.setAttribute("aria-label", "跳转：" + label);
        mark.addEventListener("click", () => jump(heading));
        const item = make("button", "section-progress-item", label);
        item.type = "button";
        item.addEventListener("click", () => jump(heading));
        markers.append(mark);
        menu.append(item);
        return { heading, mark, label };
      });
      toggle.hidden = !entries.length;
      if (!entries.length) setMenu(false);
    }
    function updateValue() {
      const max = maxScroll();
      track.setAttribute("aria-valuenow", String(Math.round(clamp(max ? (window.scrollY / max) * 100 : 0, 0, 100))));
    }
    function update() {
      raf = 0;
      const max = maxScroll();
      root.hidden = max <= 0;
      // Use the theme's measured navbar offset (also updated on mobile).
      root.style.top = progress.getBoundingClientRect().top + "px";
      if ("max" in progress) {
        progress.max = max || 1;
        progress.value = window.scrollY;
      }
      updateValue();
      renderHeadings();
      for (const { heading, mark } of entries) {
        mark.style.left = (max ? (100 * targetY(heading)) / max : 0) + "%";
      }
    }
    function schedule() {
      if (!raf) raf = window.requestAnimationFrame(update);
    }
    track.addEventListener("click", (event) => {
      const rect = track.getBoundingClientRect();
      if (rect.width > 0) scroll((maxScroll() * (event.clientX - rect.left)) / rect.width);
    });
    track.addEventListener("keydown", (event) => {
      const steps = {
        ArrowLeft: -0.05,
        ArrowDown: -0.05,
        ArrowRight: 0.05,
        ArrowUp: 0.05,
        PageDown: 0.2,
        PageUp: -0.2,
      };
      if (event.key === "Home" || event.key === "End") {
        event.preventDefault();
        scroll(event.key === "Home" ? 0 : maxScroll());
      } else if (Object.prototype.hasOwnProperty.call(steps, event.key)) {
        event.preventDefault();
        scroll(window.scrollY + steps[event.key] * maxScroll());
      }
    });
    toggle.addEventListener("click", () => setMenu(menu.hidden));
    document.addEventListener("pointerdown", (event) => {
      if (!root.contains(event.target)) setMenu(false);
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && !menu.hidden) {
        setMenu(false);
        toggle.focus();
      }
    });
    // Recompute markers after images, async data, filters and collapsed archives
    // change the page height; no hard-coded title or page-specific anchors.
    window.addEventListener("resize", schedule);
    document.addEventListener("scroll", updateValue, { passive: true });
    main.addEventListener("toggle", schedule, true);
    if ("ResizeObserver" in window) {
      const observer = new ResizeObserver(schedule);
      observer.observe(main);
      const navbar = document.getElementById("navbar");
      if (navbar) observer.observe(navbar);
    }
    if ("MutationObserver" in window) {
      new MutationObserver(schedule).observe(main, { childList: true, subtree: true, characterData: true });
    }
    schedule();
    window.setTimeout(schedule, 100); // theme measures navbar after load
  }
  if (document.readyState === "complete") initSectionProgress();
  else window.addEventListener("load", initSectionProgress, { once: true });
})();
