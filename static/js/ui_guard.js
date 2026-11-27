(() => {
  // 1. Lock Screen Zoom / Scale at 100%
  document.addEventListener("wheel", (e) => {
    if (e.ctrlKey || e.metaKey) e.preventDefault();
  }, { passive: false });

  ["gesturestart", "gesturechange", "gestureend"].forEach((evt) => {
    document.addEventListener(evt, (e) => e.preventDefault(), { passive: false });
  });

  // 2. Disable Context Menu (Inspect) & DevTools Shortcuts
  document.addEventListener("contextmenu", (e) => e.preventDefault());

  document.addEventListener("keydown", (e) => {
    const key = (e.key || "").toLowerCase();
    const ctrlOrCmd = e.ctrlKey || e.metaKey;

    if (ctrlOrCmd && (key === "+" || key === "-" || key === "=" || key === "_" || key === "0")) {
      e.preventDefault();
      return false;
    }

    if (
      e.key === "F12" ||
      (ctrlOrCmd && e.shiftKey && ["i", "j", "c", "k", "m"].includes(key)) ||
      (ctrlOrCmd && ["u", "s"].includes(key))
    ) {
      e.preventDefault();
      return false;
    }
  });

  // 3. Glitch-Free Internal Page Transition
  window.addEventListener("pageshow", () => {
    document.body.classList.remove("page-leaving");
  });

  document.addEventListener("click", (e) => {
    const link = e.target.closest("a[href]");
    if (!link) return;

    const href = link.getAttribute("href") || "";
    if (
      !href ||
      href.startsWith("#") ||
      href.startsWith("javascript:") ||
      href.endsWith(".csv") ||
      href.endsWith(".db") ||
      link.hasAttribute("download") ||
      link.target === "_blank" ||
      e.ctrlKey || e.metaKey || e.shiftKey || e.altKey
    ) {
      return;
    }

    const dest = new URL(link.href, window.location.origin);
    if (dest.origin !== window.location.origin) return;
    if (dest.pathname === window.location.pathname && dest.search === window.location.search) return;

    e.preventDefault();
    document.body.classList.add("page-leaving");
    setTimeout(() => {
      window.location.href = link.href;
    }, 150);
  });
})();
