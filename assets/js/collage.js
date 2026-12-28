/* El Salam Group — collage viewer
   The about page's journey collage opens full screen. The same file is shown,
   whole, and the visitor can zoom in and out with the buttons, the wheel, a
   double click or a pinch, then pan. Without JavaScript the collage stays a
   plain image. */
(function () {
  "use strict";

  var fig = document.querySelector(".journey-collage");
  var box = document.getElementById("collageLightbox");
  if (!fig || !box) return;

  var opener = fig.querySelector(".collage-open");
  var stage = box.querySelector("[data-stage]");
  var img = box.querySelector("[data-img]");
  var btnIn = box.querySelector("[data-zoom-in]");
  var btnOut = box.querySelector("[data-zoom-out]");
  var btnReset = box.querySelector("[data-reset]");
  var btnClose = box.querySelector("[data-close]");
  if (!opener || !stage || !img || !btnClose) return;

  var MIN = 1, MAX = 6, STEP = 1.6, DBL = 2.4;
  var scale = 1, tx = 0, ty = 0;
  var isOpen = false, lastFocus = null, savedY = 0;
  var dragging = false, moved = false, pointerId = null;
  var startX = 0, startY = 0, startTx = 0, startTy = 0;
  var pinchDist = 0, pinchScale = 1;

  function apply() {
    img.style.transform = "translate3d(" + tx + "px," + ty + "px,0) scale(" + scale + ")";
    stage.classList.toggle("is-zoomed", scale > 1.01);
    if (btnOut) btnOut.disabled = scale <= MIN + 0.001;
    if (btnIn) btnIn.disabled = scale >= MAX - 0.001;
  }

  /* The image is fitted inside the stage with object-fit: contain, so the
     visible picture is smaller than the box it sits in. Everything below works
     from that fitted size, not the box. */
  function fitted() {
    var boxW = stage.clientWidth;
    var boxH = stage.clientHeight;
    var nw = img.naturalWidth || 1066;
    var nh = img.naturalHeight || 1280;
    var k = Math.min(boxW / nw, boxH / nh) || 1;
    return { w: nw * k, h: nh * k, boxW: boxW, boxH: boxH };
  }

  function clampPan() {
    var f = fitted();
    var maxX = Math.max(0, (f.w * scale - f.boxW) / 2);
    var maxY = Math.max(0, (f.h * scale - f.boxH) / 2);
    tx = Math.min(maxX, Math.max(-maxX, tx));
    ty = Math.min(maxY, Math.max(-maxY, ty));
  }

  function zoomAt(next, clientX, clientY) {
    next = Math.min(MAX, Math.max(MIN, next));
    if (Math.abs(next - scale) < 0.0005) return;
    var rect = stage.getBoundingClientRect();
    var px = clientX - rect.left - rect.width / 2;
    var py = clientY - rect.top - rect.height / 2;
    var k = next / scale;
    tx = px - k * (px - tx);
    ty = py - k * (py - ty);
    scale = next;
    clampPan();
    apply();
  }

  function zoomFromCentre(factor) {
    var rect = stage.getBoundingClientRect();
    zoomAt(scale * factor, rect.left + rect.width / 2, rect.top + rect.height / 2);
  }

  function reset() {
    scale = 1;
    tx = 0;
    ty = 0;
    apply();
  }

  function open() {
    if (isOpen) return;
    isOpen = true;
    lastFocus = document.activeElement;
    savedY = window.pageYOffset || document.documentElement.scrollTop || 0;
    document.documentElement.classList.add("lb-open");
    document.body.style.position = "fixed";
    document.body.style.top = (-savedY) + "px";
    document.body.style.left = "0";
    document.body.style.right = "0";
    document.body.style.width = "100%";
    box.hidden = false;
    reset();
    btnClose.focus();
  }

  function close() {
    if (!isOpen) return;
    isOpen = false;
    box.hidden = true;
    document.documentElement.classList.remove("lb-open");
    document.body.style.position = "";
    document.body.style.top = "";
    document.body.style.left = "";
    document.body.style.right = "";
    document.body.style.width = "";
    window.scrollTo(0, savedY);
    if (lastFocus && lastFocus.focus) {
      try { lastFocus.focus({ preventScroll: true }); } catch (err) { lastFocus.focus(); }
    }
  }

  /* ---- opening -------------------------------------------------------- */
  opener.addEventListener("click", function (e) {
    e.preventDefault();
    open();
  });

  /* ---- closing -------------------------------------------------------- */
  btnClose.addEventListener("click", close);

  /* A click anywhere outside the picture closes: the scrim, the stage margins,
     or the letterboxed area of the stage. */
  function outsidePicture(e) {
    if (e.target === box || e.target === stage) return true;
    if (e.target !== img) return false;
    var f = fitted();
    var r = stage.getBoundingClientRect();
    var w = f.w * scale;
    var h = f.h * scale;
    var left = r.left + (r.width - w) / 2 + tx;
    var top = r.top + (r.height - h) / 2 + ty;
    return e.clientX < left || e.clientX > left + w || e.clientY < top || e.clientY > top + h;
  }

  box.addEventListener("click", function (e) {
    var closeIt = !moved && outsidePicture(e);
    moved = false;
    if (closeIt) close();
  });

  document.addEventListener("keydown", function (e) {
    if (!isOpen) return;
    if (e.key === "Escape" || e.key === "Esc") {
      e.preventDefault();
      close();
      return;
    }
    if (e.key === "Tab") {
      var ring = [btnClose, btnOut, btnReset, btnIn].filter(function (b) { return b && !b.disabled; });
      var i = ring.indexOf(document.activeElement);
      if (i === -1) return;
      e.preventDefault();
      var next = (i + (e.shiftKey ? -1 : 1) + ring.length) % ring.length;
      ring[next].focus();
    }
  });

  /* ---- zoom controls -------------------------------------------------- */
  btnIn.addEventListener("click", function () { zoomFromCentre(STEP); });
  btnOut.addEventListener("click", function () { zoomFromCentre(1 / STEP); });
  if (btnReset) btnReset.addEventListener("click", reset);

  stage.addEventListener("wheel", function (e) {
    e.preventDefault();
    zoomAt(scale * Math.exp(-e.deltaY * 0.0016), e.clientX, e.clientY);
  }, { passive: false });

  stage.addEventListener("dblclick", function (e) {
    e.preventDefault();
    if (scale > 1.01) { reset(); } else { zoomAt(DBL, e.clientX, e.clientY); }
  });

  /* ---- pan with one pointer ------------------------------------------- */
  stage.addEventListener("pointerdown", function (e) {
    if (e.pointerType === "mouse" && e.button !== 0) return;
    if (e.pointerType === "touch" && e.isPrimary === false) return;
    dragging = true;
    moved = false;
    pointerId = e.pointerId;
    startX = e.clientX;
    startY = e.clientY;
    startTx = tx;
    startTy = ty;
    if (scale > 1.01) stage.classList.add("is-dragging");
    try { stage.setPointerCapture(e.pointerId); } catch (err) {}
  });

  stage.addEventListener("pointermove", function (e) {
    if (!dragging || e.pointerId !== pointerId) return;
    var dx = e.clientX - startX;
    var dy = e.clientY - startY;
    if (Math.abs(dx) + Math.abs(dy) > 6) moved = true;
    if (scale <= 1.01) return;
    tx = startTx + dx;
    ty = startTy + dy;
    clampPan();
    apply();
  });

  function endPan() {
    dragging = false;
    pointerId = null;
    stage.classList.remove("is-dragging");
  }
  stage.addEventListener("pointerup", endPan);
  stage.addEventListener("pointercancel", endPan);

  /* ---- pinch on touch ------------------------------------------------- */
  function spread(touches) {
    var dx = touches[0].clientX - touches[1].clientX;
    var dy = touches[0].clientY - touches[1].clientY;
    return Math.sqrt(dx * dx + dy * dy);
  }

  stage.addEventListener("touchstart", function (e) {
    if (e.touches.length === 2) {
      dragging = false;
      stage.classList.remove("is-dragging");
      pinchDist = spread(e.touches);
      pinchScale = scale;
    }
  }, { passive: true });

  stage.addEventListener("touchmove", function (e) {
    if (e.touches.length !== 2) return;
    e.preventDefault();
    if (!pinchDist) return;
    var midX = (e.touches[0].clientX + e.touches[1].clientX) / 2;
    var midY = (e.touches[0].clientY + e.touches[1].clientY) / 2;
    zoomAt(pinchScale * (spread(e.touches) / pinchDist), midX, midY);
  }, { passive: false });

  stage.addEventListener("touchend", function (e) {
    if (e.touches.length < 2) pinchDist = 0;
  }, { passive: true });

  /* ---- keep the view sane on resize ----------------------------------- */
  window.addEventListener("resize", function () {
    if (!isOpen) return;
    clampPan();
    apply();
  });

  apply();
})();
