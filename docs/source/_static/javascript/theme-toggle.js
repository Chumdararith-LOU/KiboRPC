/* Light / Dark toggle + same-origin iframe theme sync & auto-resize for sphinx_rtd_theme */
(function () {
  const KEY = "krpc-theme";
  const IFRAME_STYLE_ID = "krpc-iframe-theme";

  const IFRAME_THEME_CSS = `
    html, body {
      overflow-x: hidden;
    }

    html[data-theme="light"] {
      color-scheme: light;
      /* Era 1 (1.1) */
      --bg: #ffffff; --fg: #172334; --muted: #52647b; --line: #cbd5e1;
      --panel: #f2f5f9; --accent: #2458bb; --good: #137c40;
      /* Era 2 (1.2) */
      --m12-card: #ffffff; --m12-panel: #f5f6f8; --m12-border: #cad1da;
      --m12-text: #20252c; --m12-muted: #56616c; --m12-track: #e2e7ee;
      /* Era 4 (6.2–Part 9) */
      --t: #20252c; --soft: #f5f6f8;
      --g: #15803d; --o: #b45309; --r: #dc2626; --b: #2563eb;
    }

    html[data-theme="dark"] {
      color-scheme: dark;
      /* Era 1 (1.1) */
      --bg: #1b1f27; --fg: #e6edf5; --muted: #a7b3c4; --line: #384152;
      --panel: #232833; --accent: #7da5ff; --good: #62c77f;
      /* Era 2 (1.2) */
      --m12-card: #1b1f27; --m12-panel: #232833; --m12-border: #384152;
      --m12-text: #e6edf5; --m12-muted: #a7b3c4; --m12-track: #333b49;
      /* Era 4 (6.2–Part 9) */
      --t: #e6edf5; --soft: #232833;
      --g: #62c77f; --o: #e9ab51; --r: #f27373; --b: #7da5ff;
    }

    /* Era 3 (1.3–6.1) hardcoded light widget overrides */
    html[data-theme="dark"] body {
      background: #1b1f27 !important;
      color: #e6edf5 !important;
    }
    html[data-theme="dark"] main {
      --panel: #232833;
      --border: #384152;
      --muted: #a7b3c4;
      --track: #333b49;
      --blue: #7da5ff;
      --green: #62c77f;
      --red: #f27373;
      --orange: #e9ab51;
      background: #1b1f27 !important;
      border-color: #384152 !important;
      color: #e6edf5 !important;
    }
    html[data-theme="dark"] input,
    html[data-theme="dark"] select,
    html[data-theme="dark"] textarea {
      color: #e6edf5 !important;
      background: #232833 !important;
      border-color: #384152 !important;
    }
    html[data-theme="dark"] select option {
      color: #e6edf5 !important;
      background: #1b1f27 !important;
    }
    html[data-theme="dark"] details,
    html[data-theme="dark"] .box,
    html[data-theme="dark"] .tile,
    html[data-theme="dark"] .card,
    html[data-theme="dark"] .panel,
    html[data-theme="dark"] .out {
      background: #232833 !important;
      border-color: #384152 !important;
      color: #e6edf5 !important;
    }
    html[data-theme="dark"] summary {
      color: #e6edf5 !important;
    }
    html[data-theme="dark"] table,
    html[data-theme="dark"] th,
    html[data-theme="dark"] td {
      border-color: #384152 !important;
      color: #e6edf5 !important;
    }
    html[data-theme="dark"] th {
      background: #232833 !important;
    }
    html[data-theme="dark"] .note,
    html[data-theme="dark"] .muted {
      color: #a7b3c4 !important;
    }
    html[data-theme="dark"] .green { color: #62c77f !important; }
    html[data-theme="dark"] .orange { color: #e9ab51 !important; }
    html[data-theme="dark"] .red { color: #f27373 !important; }
    html[data-theme="dark"] .blue { color: #7da5ff !important; }
  `;

  function getSaved() {
    try {
      return localStorage.getItem(KEY) || "light";
    } catch (_) {
      return "light";
    }
  }

  function syncIframeTheme(iframe, theme) {
    try {
      const doc = iframe.contentDocument;
      if (!doc || !doc.documentElement) return;
      doc.documentElement.setAttribute("data-theme", theme);
      if (doc.documentElement.style) {
        doc.documentElement.style.colorScheme = theme;
      }
      const head = doc.head || doc.documentElement;
      if (!head) return;
      let style = doc.getElementById(IFRAME_STYLE_ID);
      if (!style) {
        style = doc.createElement("style");
        style.id = IFRAME_STYLE_ID;
        head.appendChild(style);
      }
      if (style.textContent !== IFRAME_THEME_CSS) {
        style.textContent = IFRAME_THEME_CSS;
      }
    } catch (_) {
      // Cross-origin iframe or not ready yet
    }
  }

  function measureIframeHeight(iframe) {
    try {
      const doc = iframe.contentDocument;
      if (!doc || !doc.body) return;
      if (doc.documentElement.style) doc.documentElement.style.height = "auto";
      if (doc.body.style) doc.body.style.height = "auto";
      const main = doc.querySelector ? doc.querySelector("main") : null;
      const bodyRectH = doc.body.getBoundingClientRect ? Math.ceil(doc.body.getBoundingClientRect().height) : 0;
      const bodyScrollH = doc.body.scrollHeight || 0;
      const mainBottom = main && main.getBoundingClientRect ? Math.ceil(main.getBoundingClientRect().bottom + 8) : 0;
      const h = Math.max(bodyRectH, bodyScrollH, mainBottom);
      if (h > 0) {
        iframe.style.height = Math.max(120, h + 6) + "px";
      }
    } catch (_) {
      // Cross-origin iframe or detached document
    }
  }

  function setupIframeAutoResize(iframe) {
    if (!iframe) return;
    if (iframe.dataset && iframe.dataset.krpcResizeBound === "1") return;
    try {
      const doc = iframe.contentDocument;
      if (!doc || !doc.body) return;
      if (iframe.dataset) iframe.dataset.krpcResizeBound = "1";

      const update = () => measureIframeHeight(iframe);
      update();
      if (typeof requestAnimationFrame === "function") {
        requestAnimationFrame(update);
      }

      if (typeof ResizeObserver === "function") {
        const ro = new ResizeObserver(update);
        ro.observe(doc.body);
      }
      if (typeof MutationObserver === "function") {
        const mo = new MutationObserver(update);
        mo.observe(doc.body, { childList: true, subtree: true, attributes: true });
      }
      ["click", "input", "change", "toggle"].forEach((evt) => {
        doc.addEventListener(evt, update, true);
      });
    } catch (_) {
      // Cross-origin iframe
    }
  }

  function enhanceIframe(iframe, theme) {
    syncIframeTheme(iframe, theme);
    setupIframeAutoResize(iframe);
  }

  function applyTheme(theme) {
    const mode = theme === "dark" ? "dark" : "light";
    const isDark = mode === "dark";
    document.documentElement.setAttribute("data-theme", mode);
    try {
      localStorage.setItem(KEY, mode);
    } catch (_) {}

    document.querySelectorAll(".krpc-theme-toggle").forEach((btn) => {
      btn.setAttribute("aria-pressed", String(isDark));
      btn.setAttribute("title", isDark ? "Switch to light mode" : "Switch to dark mode");
      btn.textContent = isDark ? "☀ Light" : "☾ Dark";
    });

    document.querySelectorAll("iframe").forEach((iframe) => {
      syncIframeTheme(iframe, mode);
    });
  }

  // Apply immediately before paint to avoid flash
  applyTheme(getSaved());

  function makeButton() {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "krpc-theme-toggle";
    btn.addEventListener("click", () => {
      const current = document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";
      applyTheme(current === "dark" ? "light" : "dark");
    });
    return btn;
  }

  document.addEventListener("DOMContentLoaded", () => {
    // Desktop sidebar header button
    const sideSearch = document.querySelector(".wy-side-nav-search");
    if (sideSearch) {
      const wrap = document.createElement("div");
      wrap.className = "krpc-theme-toggle-wrap";
      wrap.appendChild(makeButton());
      sideSearch.appendChild(wrap);
    }

    // Mobile sticky top bar button
    const navTop = document.querySelector(".wy-nav-top");
    if (navTop) {
      const mobileBtn = makeButton();
      mobileBtn.classList.add("krpc-theme-toggle-mobile");
      navTop.appendChild(mobileBtn);
    }

    const mode = getSaved();
    applyTheme(mode);

    // Bind sync + auto-resize for all embedded iframes
    const iframes = Array.from(document.querySelectorAll("iframe"));
    iframes.forEach((iframe) => {
      iframe.addEventListener("load", () => {
        const currentMode = document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";
        if (iframe.dataset) delete iframe.dataset.krpcResizeBound;
        enhanceIframe(iframe, currentMode);
      });
      try {
        if (iframe.contentDocument && iframe.contentDocument.readyState === "complete") {
          enhanceIframe(iframe, mode);
        }
      } catch (_) {}
    });

    // Debounced window resize handler
    let resizeTimer = null;
    window.addEventListener("resize", () => {
      if (resizeTimer) clearTimeout(resizeTimer);
      resizeTimer = setTimeout(() => {
        document.querySelectorAll("iframe").forEach(measureIframeHeight);
      }, 80);
    });

    // Same-origin postMessage height listener for widgets that post { height: N }
    window.addEventListener("message", (event) => {
      try {
        if (event.origin && event.origin !== window.location.origin && window.location.origin !== "null") {
          return;
        }
        const data = event.data;
        if (!data || typeof data.height !== "number" || !Number.isFinite(data.height)) return;
        document.querySelectorAll("iframe").forEach((iframe) => {
          if (iframe.contentWindow === event.source) {
            iframe.style.height = Math.max(120, Math.ceil(data.height) + 6) + "px";
          }
        });
      } catch (_) {}
    });
  });

  // Expose helpers for testing
  if (typeof module !== "undefined" && module.exports) {
    module.exports = { IFRAME_THEME_CSS, syncIframeTheme, measureIframeHeight, setupIframeAutoResize, applyTheme };
  }
})();
