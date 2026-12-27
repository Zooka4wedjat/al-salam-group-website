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
    ar: { count: function (n) { if (n === 1) return "منتج واحد"; if (n === 2) return "منتجين"; if (n >= 3 && n <= 10) return n + " منتجات"; return n + " منتج"; }, all: "كل المنتجات" },
    en: { count: function (n) { return n + (n === 1 ? " product" : " products"); }, all: "All products" }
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
  var navToggle = document.querySelector("[data-nav-toggle]");
  var navClose = document.querySelector("[data-nav-close]");
  var nav = document.getElementById("site-nav");
  var scrim = document.createElement("div");
  scrim.className = "nav-scrim";
  scrim.hidden = true;
  document.body.appendChild(scrim);

  function openNav() {
    document.body.classList.add("nav-open");
    scrim.hidden = false;
    if (navToggle) navToggle.setAttribute("aria-expanded", "true");
    var first = nav && nav.querySelector("a");
    if (first) first.focus({ preventScroll: true });
  }

  function closeNav() {
    document.body.classList.remove("nav-open");
    scrim.hidden = true;
    if (navToggle) {
      navToggle.setAttribute("aria-expanded", "false");
      navToggle.focus({ preventScroll: true });
    }
  }

  if (navToggle && nav) {
    navToggle.addEventListener("click", function () {
      if (document.body.classList.contains("nav-open")) closeNav();
      else openNav();
    });
  }
  if (navClose) navClose.addEventListener("click", closeNav);
  scrim.addEventListener("click", closeNav);
  if (nav) {
    nav.addEventListener("click", function (e) {
      if (e.target.closest("a")) closeNav();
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
    if (document.body.classList.contains("nav-open")) closeNav();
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

    function apply() {
      var shown = 0;
      cards.forEach(function (card) {
        var catOk = activeCat === "all" || card.getAttribute("data-cat") === activeCat;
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
