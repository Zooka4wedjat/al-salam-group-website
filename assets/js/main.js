/* El Salam Group — site behaviour
   Small, dependency free, progressive: with JavaScript off the site still
   navigates, reads and links out; only the drawer, the search panel and the
   product filter need it. */
(function () {
  "use strict";

  var html = document.documentElement;
  html.classList.add("js");

  var isRTL = html.getAttribute("dir") === "rtl";
  var lang = html.getAttribute("lang") || "ar";

  var TEXT = {
    ar: { count: function (n) { return n + " منتج"; }, all: "كل الأقسام" },
    en: { count: function (n) { return n + (n === 1 ? " product" : " products"); }, all: "All categories" }
  }[lang] || null;

  /* ---- sticky header shadow ------------------------------------------- */
  var header = document.getElementById("site-header");
  if (header) {
    var onScroll = function () {
      header.classList.toggle("is-stuck", window.scrollY > 4);
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  /* ---- mobile drawer --------------------------------------------------- */
  var drawer = document.getElementById("drawer");
  var scrim = document.getElementById("drawer-scrim");
  var drawerOpenBtn = document.querySelector("[data-drawer-open]");
  var drawerCloseBtn = document.querySelector("[data-drawer-close]");

  function setDrawer(open) {
    if (!drawer) return;
    drawer.classList.toggle("is-open", open);
    drawer.setAttribute("aria-hidden", open ? "false" : "true");
    document.body.classList.toggle("drawer-open", open);
    if (scrim) scrim.hidden = !open;
    if (drawerOpenBtn) drawerOpenBtn.setAttribute("aria-expanded", open ? "true" : "false");
    if (open) {
      var first = drawer.querySelector(".drawer-nav a") || drawer;
      if (first) first.focus({ preventScroll: true });
    } else if (drawerOpenBtn) {
      drawerOpenBtn.focus({ preventScroll: true });
    }
  }

  if (drawerOpenBtn && drawer) {
    drawerOpenBtn.addEventListener("click", function () {
      setDrawer(!drawer.classList.contains("is-open"));
    });
  }
  if (drawerCloseBtn) drawerCloseBtn.addEventListener("click", function () { setDrawer(false); });
  if (scrim) scrim.addEventListener("click", function () { setDrawer(false); });
  if (drawer) {
    drawer.addEventListener("click", function (e) {
      if (e.target.closest("a")) setDrawer(false);
    });
  }

  /* ---- search panel ---------------------------------------------------- */
  var searchToggle = document.querySelector("[data-search-toggle]");
  var searchPanel = document.getElementById("search-panel");
  var searchInput = searchPanel && searchPanel.querySelector("input");

  function setSearch(open) {
    if (!searchPanel) return;
    searchPanel.hidden = !open;
    if (searchToggle) searchToggle.setAttribute("aria-expanded", open ? "true" : "false");
    if (open && searchInput) searchInput.focus();
  }

  if (searchToggle && searchPanel) {
    searchToggle.addEventListener("click", function () {
      setSearch(searchPanel.hidden);
    });
  }

  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    if (drawer && drawer.classList.contains("is-open")) setDrawer(false);
    else if (searchPanel && !searchPanel.hidden) {
      setSearch(false);
      if (searchToggle) searchToggle.focus();
    }
  });

  /* ---- footer year ----------------------------------------------------- */
  var year = new Date().getFullYear();
  Array.prototype.forEach.call(document.querySelectorAll("[data-year]"), function (el) {
    el.textContent = String(year);
  });

  /* ---- products: filter + search -------------------------------------- */
  var grid = document.getElementById("products-grid");
  if (grid) {
    var cards = Array.prototype.slice.call(grid.querySelectorAll(".product-card"));
    var chips = Array.prototype.slice.call(document.querySelectorAll("[data-filter]"));
    var empty = document.getElementById("products-empty");
    var countEl = document.querySelector("[data-count]");
    var params = new URLSearchParams(window.location.search);
    var query = (params.get("q") || "").trim().toLowerCase();
    var activeCat = "all";

    grid.addEventListener("click", function (ev) {
      var btn = ev.target.closest ? ev.target.closest(".product-thumb") : null;
      if (!btn) return;
      var card = btn.closest(".product-card");
      var main = card && card.querySelector(".product-media img");
      var thumb = btn.querySelector("img");
      if (main && thumb) main.src = thumb.getAttribute("src");
    });

    function apply() {
      var shown = 0;
      cards.forEach(function (card) {
        var catOk = activeCat === "all" ||
          (" " + (card.getAttribute("data-cat") || "") + " ").indexOf(" " + activeCat + " ") > -1;
        var name = (card.getAttribute("data-name") || "").toLowerCase();
        var text = (card.textContent || "").toLowerCase();
        var queryOk = !query || name.indexOf(query) > -1 || text.indexOf(query) > -1;
        var show = catOk && queryOk;
        card.hidden = !show;
        if (show) shown += 1;
      });
      if (empty) empty.hidden = shown !== 0;
      if (countEl) countEl.textContent = TEXT ? TEXT.count(shown) : String(shown);
    }

    chips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        activeCat = chip.getAttribute("data-filter") || "all";
        chips.forEach(function (c) {
          var on = c === chip;
          c.classList.toggle("is-active", on);
          c.setAttribute("aria-pressed", on ? "true" : "false");
        });
        apply();
      });
    });

    if (query && searchInput) searchInput.value = params.get("q");
    apply();
  }

})();
