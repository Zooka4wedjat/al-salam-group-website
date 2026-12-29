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

  /* ---- products: order form ------------------------------------------- */
  var orderDialog = document.getElementById("order-dialog");
  if (orderDialog && typeof orderDialog.showModal === "function") {
    var orderForm = document.getElementById("order-form");
    var orderDone = document.getElementById("order-done");
    var orderNameOut = orderDialog.querySelector("[data-order-name]");
    var orderCodeOut = orderDialog.querySelector("[data-order-code]");
    var orderProductIn = orderDialog.querySelector("[data-order-product]");
    var orderCodeIn = orderDialog.querySelector("[data-order-code-input]");
    var orderRefOut = orderDialog.querySelector("[data-order-ref]");
    var orderTrigger = null;
    var orderSent = false;

    var ERR = {
      name: orderDialog.getAttribute("data-err-name") || "",
      phone: orderDialog.getAttribute("data-err-phone") || "",
      address: orderDialog.getAttribute("data-err-address") || "",
      qty: orderDialog.getAttribute("data-err-qty") || ""
    };

    function field(name) { return orderForm.querySelector('[data-field="' + name + '"]'); }
    function errorEl(name) { return orderForm.querySelector('[data-error="' + name + '"]'); }

    function setError(name, message) {
      var input = field(name);
      var box = errorEl(name);
      if (!input || !box) return;
      var wrap = input.closest(".order-field");
      if (wrap) wrap.classList.toggle("is-invalid", !!message);
      input.setAttribute("aria-invalid", message ? "true" : "false");
      box.textContent = message || "";
      box.hidden = !message;
    }

    function clearErrors() {
      ["name", "phone", "whatsapp", "phone2", "address", "qty"].forEach(function (n) {
        setError(n, "");
      });
    }

    function normalPhone(value) {
      var v = String(value || "").replace(/[\s\-()]/g, "");
      if (v.indexOf("+20") === 0) v = "0" + v.slice(3);
      else if (v.indexOf("0020") === 0) v = "0" + v.slice(4);
      else if (v.indexOf("20") === 0 && v.length === 12) v = "0" + v.slice(2);
      return v;
    }

    function validPhone(value) { return /^01[0125][0-9]{8}$/.test(normalPhone(value)); }

    function orderReference() {
      var d = new Date();
      var stamp = String(d.getFullYear()).slice(2) +
        ("0" + (d.getMonth() + 1)).slice(-2) + ("0" + d.getDate()).slice(-2);
      var tail = String(Math.floor(Math.random() * 9000) + 1000);
      return "SG-" + stamp + "-" + tail;
    }

    function openOrder(btn) {
      orderTrigger = btn;
      orderSent = false;
      clearErrors();
      orderForm.reset();
      orderNameOut.textContent = btn.getAttribute("data-product") || "";
      orderCodeOut.textContent = btn.getAttribute("data-code") || "";
      orderProductIn.value = btn.getAttribute("data-product") || "";
      orderCodeIn.value = btn.getAttribute("data-code") || "";
      orderForm.hidden = false;
      orderDone.hidden = true;
      if (!orderDialog.open) orderDialog.showModal();
      var first = field("name");
      if (first) first.focus({ preventScroll: true });
    }

    function closeOrder() {
      if (orderDialog.open) orderDialog.close();
      if (orderTrigger) orderTrigger.focus({ preventScroll: true });
      orderTrigger = null;
    }

    grid.addEventListener("click", function (ev) {
      var btn = ev.target.closest ? ev.target.closest("[data-order]") : null;
      if (btn) openOrder(btn);
    });

    orderDialog.addEventListener("click", function (ev) {
      if (ev.target.closest && ev.target.closest("[data-order-close]")) { closeOrder(); return; }
      if (ev.target.closest && ev.target.closest("[data-order-again]")) {
        orderForm.hidden = false;
        orderDone.hidden = true;
        orderForm.reset();
        clearErrors();
        var first = field("name");
        if (first) first.focus({ preventScroll: true });
        return;
      }
      if (ev.target === orderDialog) closeOrder();
    });

    orderForm.addEventListener("submit", function (ev) {
      ev.preventDefault();
      if (orderSent) return;
      clearErrors();
      var ok = true;
      var firstBad = null;

      var name = (field("name").value || "").trim();
      if (name.length < 3) { setError("name", ERR.name); ok = false; firstBad = firstBad || field("name"); }

      if (!validPhone(field("phone").value)) { setError("phone", ERR.phone); ok = false; firstBad = firstBad || field("phone"); }
      if (!validPhone(field("whatsapp").value)) { setError("whatsapp", ERR.phone); ok = false; firstBad = firstBad || field("whatsapp"); }

      var extra = (field("phone2").value || "").trim();
      if (extra && !validPhone(extra)) { setError("phone2", ERR.phone); ok = false; firstBad = firstBad || field("phone2"); }

      var address = (field("address").value || "").trim();
      if (address.length < 10) { setError("address", ERR.address); ok = false; firstBad = firstBad || field("address"); }

      var qty = parseInt(field("qty").value, 10);
      if (!qty || qty < 1 || qty > 99) { setError("qty", ERR.qty); ok = false; firstBad = firstBad || field("qty"); }

      if (!ok) {
        if (firstBad) firstBad.focus({ preventScroll: false });
        return;
      }

      orderSent = true;
      if (orderRefOut) orderRefOut.textContent = orderReference();
      orderForm.hidden = true;
      orderDone.hidden = false;
      var again = orderDone.querySelector("[data-order-again]");
      if (again) again.focus({ preventScroll: true });
    });
  }

  /* ---- products: the chosen product's images inside the order form ----- */
  var galleryEl = document.querySelector("[data-order-gallery]");
  var lightbox = document.getElementById("order-lightbox");
  if (grid && orderDialog && galleryEl) {
    var stageImg = galleryEl.querySelector("[data-order-image]");
    var prevBtn = galleryEl.querySelector("[data-order-prev]");
    var nextBtn = galleryEl.querySelector("[data-order-next]");
    var zoomBtn = galleryEl.querySelector("[data-order-zoom]");
    var countEl = galleryEl.querySelector("[data-order-count]");
    var thumbsEl = galleryEl.querySelector("[data-order-thumbs]");
    var lightImg = lightbox ? lightbox.querySelector("[data-lightbox-image]") : null;
    var lightCount = lightbox ? lightbox.querySelector("[data-lightbox-count]") : null;
    var shots = [];
    var shotAlt = "";
    var at = 0;

    function showShot(i, alsoLight) {
      if (!shots.length) return;
      at = (i + shots.length) % shots.length;
      var src = shots[at];
      var label = shotAlt + " " + (at + 1);
      if (stageImg) { stageImg.src = src; stageImg.alt = label; }
      if (countEl) countEl.textContent = shots.length > 1 ? (at + 1) + " / " + shots.length : "";
      if (thumbsEl) {
        Array.prototype.forEach.call(thumbsEl.children, function (b, k) {
          b.classList.toggle("is-active", k === at);
          b.setAttribute("aria-current", k === at ? "true" : "false");
        });
      }
      if (alsoLight && lightImg) {
        lightImg.src = src;
        lightImg.alt = label;
        if (lightCount) lightCount.textContent = (at + 1) + " / " + shots.length;
      }
    }

    function buildGallery(btn) {
      shots = (btn.getAttribute("data-images") || "").split("|").filter(Boolean);
      shotAlt = btn.getAttribute("data-alt") || btn.getAttribute("data-product") || "";
      at = 0;
      if (thumbsEl) {
        thumbsEl.innerHTML = "";
        shots.forEach(function (src, k) {
          var b = document.createElement("button");
          b.type = "button";
          b.className = "order-thumb";
          b.setAttribute("aria-label", (k + 1) + " / " + shots.length);
          var im = document.createElement("img");
          im.src = src;
          im.alt = "";
          im.loading = "lazy";
          im.decoding = "async";
          b.appendChild(im);
          b.addEventListener("click", function () { showShot(k); });
          thumbsEl.appendChild(b);
        });
        thumbsEl.hidden = shots.length < 2;
      }
      if (prevBtn) prevBtn.hidden = shots.length < 2;
      if (nextBtn) nextBtn.hidden = shots.length < 2;
      showShot(0);
    }

    function openLightbox() {
      if (!lightbox || !shots.length) return;
      showShot(at, true);
      if (typeof lightbox.showModal === "function") lightbox.showModal();
    }

    function closeLightbox() {
      if (lightbox && lightbox.open) lightbox.close();
    }

    grid.addEventListener("click", function (ev) {
      var btn = ev.target.closest ? ev.target.closest("[data-order]") : null;
      if (btn) buildGallery(btn);
    });

    if (prevBtn) prevBtn.addEventListener("click", function () { showShot(at - 1); });
    if (nextBtn) nextBtn.addEventListener("click", function () { showShot(at + 1); });
    if (zoomBtn) zoomBtn.addEventListener("click", openLightbox);
    if (stageImg) stageImg.addEventListener("click", openLightbox);

    if (lightbox) {
      lightbox.addEventListener("click", function (ev) {
        if (ev.target.closest && ev.target.closest("[data-lightbox-close]")) { closeLightbox(); return; }
        if (ev.target.closest && ev.target.closest("[data-lightbox-prev]")) { showShot(at - 1, true); return; }
        if (ev.target.closest && ev.target.closest("[data-lightbox-next]")) { showShot(at + 1, true); return; }
        if (ev.target === lightbox) closeLightbox();
      });
      if (lightImg) lightImg.addEventListener("click", function (ev) { ev.stopPropagation(); });
    }

    function onSwipe(el, forward, back) {
      if (!el) return;
      var x0 = null;
      var y0 = null;
      el.addEventListener("touchstart", function (e) {
        if (e.touches.length !== 1) return;
        x0 = e.touches[0].clientX;
        y0 = e.touches[0].clientY;
      }, { passive: true });
      el.addEventListener("touchend", function (e) {
        if (x0 === null) return;
        var t = e.changedTouches[0];
        var dx = t.clientX - x0;
        var dy = t.clientY - y0;
        x0 = null;
        if (Math.abs(dx) < 40 || Math.abs(dx) < Math.abs(dy)) return;
        if (dx < 0) forward(); else back();
      }, { passive: true });
    }

    var stage = galleryEl.querySelector("[data-order-stage]");
    onSwipe(stage, function () { showShot(at + 1); }, function () { showShot(at - 1); });
    if (lightbox) onSwipe(lightbox, function () { showShot(at + 1, true); }, function () { showShot(at - 1, true); });

    document.addEventListener("keydown", function (e) {
      var lightOpen = lightbox && lightbox.open;
      if (!lightOpen && !(orderDialog.open && shots.length > 1)) return;
      if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
      var forward = isRTL ? e.key === "ArrowLeft" : e.key === "ArrowRight";
      e.preventDefault();
      showShot(at + (forward ? 1 : -1), lightOpen);
    });
  }

  /* ---- theme: light / dark / follow the device ------------------------- */
  var themeBtn = document.querySelector("[data-theme-toggle]");
  var THEME_KEY = "sg-theme";
  var themeMQ = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;
  var THEME_ORDER = ["auto", "light", "dark"];
  var THEME_COLOR = { light: "#F4F1EA", dark: "#0E1626" };

  function themePref() {
    try { return localStorage.getItem(THEME_KEY) || "auto"; } catch (e) { return "auto"; }
  }

  function resolveTheme(pref) {
    if (pref === "auto") return (themeMQ && themeMQ.matches) ? "dark" : "light";
    return pref;
  }

  function applyTheme(pref) {
    var root = document.documentElement;
    var mode = resolveTheme(pref);
    root.setAttribute("data-theme", mode);
    root.setAttribute("data-theme-mode", pref);
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta && THEME_COLOR[mode]) meta.setAttribute("content", THEME_COLOR[mode]);
    if (themeBtn) {
      var label = themeBtn.getAttribute("data-label-" + pref) || "";
      themeBtn.setAttribute("aria-label", label);
      themeBtn.setAttribute("title", label);
      themeBtn.setAttribute("aria-pressed", mode === "dark" ? "true" : "false");
    }
  }

  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var next = THEME_ORDER[(THEME_ORDER.indexOf(themePref()) + 1) % THEME_ORDER.length];
      try { localStorage.setItem(THEME_KEY, next); } catch (e) {}
      applyTheme(next);
    });
  }

  if (themeMQ) {
    var onSchemeChange = function () {
      if (themePref() === "auto") applyTheme("auto");
    };
    if (themeMQ.addEventListener) themeMQ.addEventListener("change", onSchemeChange);
    else if (themeMQ.addListener) themeMQ.addListener(onSchemeChange);
  }

  applyTheme(themePref());

})();
