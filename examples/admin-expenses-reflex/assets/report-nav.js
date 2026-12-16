// Enhance the native section links. Scrolling and history remain browser-owned.
(() => {
  const header = document.querySelector(".expense-app .topline");
  const app = header?.closest(".expense-app");
  // Record in-place investigations without routing away from the focused field.
  // A Back/Forward navigation is hydrated by the page's normal on_load event.
  if (app?.hasAttribute("data-permalink") && !app.dataset.historyBound) {
    app.dataset.historyBound = "true";
    let editing;
    let routed = location.search;
    app.addEventListener("focusout", () => { editing = null; });
    window.addEventListener("popstate", () => {
      editing = null;
      // Returning to the original URL after one edit is a router no-op.
      // Reuse the same Reflex restore event in that case, not on hash jumps.
      if (location.search === routed && app.dataset.permalink &&
          app.dataset.permalink !== location.pathname + location.search) {
        app.querySelector("[data-restore-query]").click();
      }
      routed = location.search;
    });
    let first = location.pathname === "/" && !app.dataset.permalink;
    new MutationObserver(() => {
      const url = app.dataset.permalink;
      if (url && url !== location.pathname + location.search) {
        const input = document.activeElement.closest(".record-controls input");
        // One Back step per editing session instead of one per keystroke.
        if (first || (input && input === editing)) history.replaceState(history.state, "", url + location.hash);
        else history.pushState(history.state, "", url + location.hash);
        editing = input;
      }
      first = false;
    }).observe(app, { attributes: true, attributeFilter: ["data-permalink"] });
  }
  if (app && !app.dataset.copyBound) {
    app.dataset.copyBound = "true";
    app.addEventListener("click", async event => {
      const button = event.target.closest(".copy-reference");
      if (!button) return;
      const status = button.closest(".invoice-detail").querySelector(".copy-status");
      try {
        await navigator.clipboard.writeText(button.dataset.copy);
        status.textContent = `Copied ${button.dataset.copy}`;
      } catch {
        status.textContent = "Clipboard unavailable. Select and copy the reference manually.";
      }
    });
  }
  const nav = header?.querySelector("nav");
  if (!nav || nav.dataset.bound) return;
  nav.dataset.bound = "true";
  const root = document.documentElement;
  let requested = location.hash;
  let landing = new URLSearchParams(location.search).has("record") ? "#records" : requested;
  let frame = 0;

  function activateDestination() {
    requested = location.hash;
    if (requested === "#calculations") {
      const method = document.getElementById("calculations");
      if (method) method.open = true;
    }
    schedule();
  }

  function update() {
    frame = 0;
    const links = [...nav.querySelectorAll("a")].filter(a => document.getElementById(a.hash.slice(1)));
    if (!links.length) return;
    const headerHeight = header.offsetHeight;
    root.style.setProperty("--report-header", `${headerHeight}px`);
    // A fragment can arrive before the report rows have hydrated.
    if (landing && links.some(a => a.hash === landing)) {
      const section = document.getElementById(landing.slice(1));
      const target = section.querySelector(".record-line.is-open .group-button") || section;
      requested = landing;
      landing = "";
      target.scrollIntoView({ block: "start", behavior: "instant" });
    }
    const nearEnd = scrollY > 1 && Math.ceil(scrollY + innerHeight) >= root.scrollHeight - 2;
    const line = headerHeight + Math.min(100, innerHeight * 0.17);
    let current = links.find(a => a.hash === requested);
    if (!current) {
      current = nearEnd ? links.at(-1) : links[0];
      if (!nearEnd) for (const a of links) {
        if (document.getElementById(a.hash.slice(1)).getBoundingClientRect().top <= line) current = a;
      }
    }
    for (const a of links) {
      if (a === current) a.setAttribute("aria-current", "location");
      else a.removeAttribute("aria-current");
    }
    nav.style.setProperty("--tab-x", `${current.offsetLeft}px`);
    nav.style.setProperty("--tab-width", `${current.offsetWidth}px`);
    nav.dataset.ready = "true";
  }
  function schedule() {
    if (!frame) frame = requestAnimationFrame(update);
  }
  function followScroll() { requested = ""; schedule(); }
  // Use the initiating input, not the device type: a touch laptop can also use Tab.
  function resumePointerMotion() {
    if (root.hasAttribute("data-report-keyboard")) root.removeAttribute("data-report-keyboard");
  }
  window.addEventListener("pointermove", resumePointerMotion, { passive: true });
  window.addEventListener("pointerdown", resumePointerMotion, { passive: true });
  for (const event of ["wheel", "touchmove"]) window.addEventListener(event, followScroll, { passive: true });
  function followInteraction(e) {
    if (!(e.target instanceof Element)) return;
    const main = e.target.closest(".workspace");
    if (!main) return;
    // A click or keyboard focus identifies the section more precisely than
    // the viewport threshold, especially when two sections fit on screen.
    const section = e.target.closest("#breakdown, #calculations, #charts, #comparison, #records");
    requested = section ? `#${section.id}` : nav.querySelector("a").hash;
    schedule();
  }
  window.addEventListener("pointerdown", followInteraction, { passive: true });
  window.addEventListener("focusin", followInteraction);
  function inspect(point) {
    const previous = app.querySelector(".chart-inspect[data-inspecting]");
    if (point === previous) return;
    previous?.removeAttribute("data-inspecting");
    if (point) point.dataset.inspecting = "true";
  }
  for (const event of ["focusin", "pointerdown"]) {
    app.addEventListener(event, e => inspect(e.target.closest(".chart-inspect")));
  }
  app.addEventListener("pointermove", e => {
    if (e.pointerType !== "touch") inspect(e.target.closest(".chart-inspect"));
  }, { passive: true });
  app.addEventListener("pointerout", e => {
    if (e.pointerType === "touch" || root.hasAttribute("data-report-keyboard")) return;
    const point = e.target.closest(".chart-inspect[data-inspecting]");
    if (point && !point.contains(e.relatedTarget)) inspect(null);
  });
  app.addEventListener("focusout", e => {
    if (e.target.matches(".chart-inspect[data-inspecting]")) inspect(null);
  });
  window.addEventListener("keydown", e => {
    if (!e.isComposing && !e.altKey && !e.ctrlKey && !e.metaKey)
      root.setAttribute("data-report-keyboard", "");
    if (e.defaultPrevented || e.isComposing || e.target.closest?.("select, input, textarea, [contenteditable=true]")) return;
    if (e.key === "Escape") {
      if (app.querySelector("[data-inspecting]")) return inspect(null);
      const disclosure = e.target.closest("details[open]");
      if (disclosure) {
        disclosure.open = false;
        return disclosure.querySelector("summary").focus();
      }
      const region = e.target.closest("#records, #breakdown, #comparison");
      const expanded = region?.querySelector(".group-button[aria-expanded=true]");
      if (expanded) {
        expanded.focus();
        expanded.click();
      }
    }
    if (e.key === " " && e.target.closest?.("button, summary, [role=button]")) return;
    if (["ArrowDown","ArrowUp","PageDown","PageUp","Home","End"," "].includes(e.key)) followScroll();
  });
  nav.addEventListener("click", e => {
    const a = e.target.closest("a");
    if (!a || e.defaultPrevented || e.ctrlKey || e.metaKey || e.altKey || e.shiftKey || e.button !== 0) return;
    const target = document.getElementById(a.hash.slice(1));
    if (!target) return;
    // Updating location.hash also starts router/browser scroll restoration,
    // which can cancel a smooth scroll. Give the click a single scroll owner.
    e.preventDefault();
    requested = a.hash;
    if (target.id === "calculations") target.open = true;
    if (location.hash !== a.hash) history.pushState(history.state, "", a.hash);
    target.tabIndex = -1;
    target.focus({ preventScroll: true });
    target.scrollIntoView({ block: "start" });
    schedule();
  }, true);
  window.addEventListener("hashchange", activateDestination);
  window.addEventListener("scroll", schedule, { passive: true });
  const sizes = new ResizeObserver(schedule);
  sizes.observe(header);
  sizes.observe(nav);
  sizes.observe(document.querySelector(".workspace"));
  activateDestination();
})();
