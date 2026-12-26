/* Lightweight Light / Dark toggle for sphinx_rtd_theme */
(function () {
  const KEY = "krpc-theme";

  function getSaved() {
    try {
      return localStorage.getItem(KEY) || "light";
    } catch (_) {
      return "light";
    }
  }

  function applyTheme(theme) {
    const isDark = theme === "dark";
    document.documentElement.setAttribute("data-theme", isDark ? "dark" : "light");
    try {
      localStorage.setItem(KEY, isDark ? "dark" : "light");
    } catch (_) {}

    document.querySelectorAll(".krpc-theme-toggle").forEach((btn) => {
      btn.setAttribute("aria-pressed", String(isDark));
      btn.setAttribute("title", isDark ? "Switch to light mode" : "Switch to dark mode");
      btn.textContent = isDark ? "☀ Light" : "☾ Dark";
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

    applyTheme(getSaved());
  });
})();
