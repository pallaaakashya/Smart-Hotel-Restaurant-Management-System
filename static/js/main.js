// Dark / light mode toggle, persisted via localStorage is not used inside
// artifacts sandboxes, but this is a normal server-rendered app so it's fine.
(function () {
  const root = document.documentElement;
  const saved = localStorage.getItem("theme") || "light";
  root.setAttribute("data-theme", saved);

  document.addEventListener("DOMContentLoaded", () => {
    const toggle = document.getElementById("themeToggle");
    if (toggle) {
      toggle.checked = saved === "dark";
      toggle.addEventListener("change", () => {
        const theme = toggle.checked ? "dark" : "light";
        root.setAttribute("data-theme", theme);
        localStorage.setItem("theme", theme);
      });
    }

    // auto-hide flash messages
    document.querySelectorAll(".flash").forEach((el) => {
      setTimeout(() => (el.style.display = "none"), 5000);
    });
  });
})();
