/* Obras galleries: reveal, cursor, filmstrips, viewer, video feed. No dependencies. */
(function () {
  "use strict";
  var reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  var fine = matchMedia("(pointer: fine)").matches;
  function $$(s, r) { return [].slice.call((r || document).querySelectorAll(s)); }

  /* ---- reveal ---- */
  var rv = $$(".r,.ri");
  if (reduce || !("IntersectionObserver" in window)) rv.forEach(function (e) { e.classList.add("in"); });
  else {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -8% 0px" });
    rv.forEach(function (e) { io.observe(e); });
  }

  /* ---- cursor ---- */
  var works = $$(".w[data-full]");
  if (fine && works.length) {
    document.body.classList.add("has-cursor");
    var cur = document.createElement("div"); cur.className = "ob-cursor"; cur.setAttribute("aria-hidden", "true"); cur.textContent = "Ver";
    document.body.appendChild(cur);
    var mx = 0, my = 0, cx = 0, cy = 0;
    addEventListener("pointermove", function (e) { mx = e.clientX; my = e.clientY; }, { passive: true });
    var raf = 0, shown = false;
    function loop() { cx += (mx - cx) * .2; cy += (my - cy) * .2; cur.style.left = cx + "px"; cur.style.top = cy + "px";
      raf = (shown || Math.abs(mx - cx) + Math.abs(my - cy) > .5) ? requestAnimationFrame(loop) : 0; }
    works.forEach(function (w) {
      w.addEventListener("pointerenter", function (e) { if (e.pointerType !== "mouse") return; if (!shown && !raf) { cx = mx = e.clientX; cy = my = e.clientY; } shown = true; cur.classList.add("on"); if (!raf) raf = requestAnimationFrame(loop); });
      w.addEventListener("pointerleave", function () { shown = false; cur.classList.remove("on"); });
    });
  }

  /* ---- filmstrips: drag on desktop, arrow buttons ---- */
  $$(".strip").forEach(function (s) {
    var sec = s.closest(".strip-sec");
    if (sec) {
      var p = sec.querySelector("[data-strip-prev]"), n = sec.querySelector("[data-strip-next]");
      if (p) p.onclick = function () { s.scrollBy({ left: -s.clientWidth * .7, behavior: "smooth" }); };
      if (n) n.onclick = function () { s.scrollBy({ left: s.clientWidth * .7, behavior: "smooth" }); };
    }
    if (!fine) return;
    var down = false, x0 = 0, l0 = 0, moved = false;
    s.addEventListener("dragstart", function (e) { e.preventDefault(); });
    s.addEventListener("pointerdown", function (e) { if (e.pointerType !== "mouse" || e.button !== 0) return; down = true; moved = false; x0 = e.clientX; l0 = s.scrollLeft; });
    addEventListener("pointermove", function (e) {
      if (!down) return;
      if (!e.buttons) { down = false; s.classList.remove("drag"); return; }
      var dx = e.clientX - x0;
      if (Math.abs(dx) > 5 && !moved) { moved = true; s.classList.add("drag"); }
      if (moved) s.scrollLeft = l0 - dx;
    });
    function end() {
      if (!down) return; down = false;
      if (moved) setTimeout(function () { s.classList.remove("drag"); }, 0);
    }
    addEventListener("pointerup", end); addEventListener("pointercancel", end);
  });

  /* ---- viewer ---- */
  if (works.length) {
    var ICON = {
      x: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>',
      l: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>',
      r: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg>'
    };
    var vw = document.createElement("div");
    vw.className = "vw"; vw.hidden = true;
    vw.setAttribute("role", "dialog"); vw.setAttribute("aria-modal", "true"); vw.setAttribute("aria-label", "Visualizador de obras");
    vw.innerHTML = '<div class="vw-top"><span class="vw-count" aria-live="polite"></span><button class="ob-btn vw-close" aria-label="Fechar">' + ICON.x + '</button></div>' +
      '<div class="vw-stage"><div class="vw-track"><img class="vw-img" alt=""></div>' +
      '<button class="ob-btn vw-prev" aria-label="Anterior">' + ICON.l + '</button><button class="ob-btn vw-next" aria-label="Próxima">' + ICON.r + '</button></div>' +
      '<div class="vw-info"><span class="vw-s"></span><h2 class="vw-t"></h2><p class="vw-m"></p></div><div class="vw-thumbs"></div>';
    document.body.appendChild(vw);
    var img = vw.querySelector(".vw-img"), track = vw.querySelector(".vw-track"), stage = vw.querySelector(".vw-stage");
    var cnt = vw.querySelector(".vw-count"), vs = vw.querySelector(".vw-s"), vt = vw.querySelector(".vw-t"), vm = vw.querySelector(".vw-m");
    var thumbs = vw.querySelector(".vw-thumbs");
    works.forEach(function (w, n) {
      var b = document.createElement("button"); b.setAttribute("aria-label", (n + 1) + " de " + works.length);
      var t = document.createElement("img"); t.src = w.querySelector("img").src; t.alt = ""; t.loading = "lazy";
      b.appendChild(t); b.onclick = function () { go(n, 0); }; thumbs.appendChild(b);
    });
    var tb = $$("button", thumbs);
    var i = 0, last = null, sc = 1, tx = 0, ty = 0;

    function apply(anim) {
      img.style.transition = anim ? "transform .35s cubic-bezier(.22,.7,.24,1)" : "none";
      img.style.transform = "translate(" + tx + "px," + ty + "px) scale(" + sc + ")";
    }
    function fill(n) {
      i = (n + works.length) % works.length;
      var w = works[i];
      img.src = w.dataset.full; img.alt = w.querySelector("img").alt;
      cnt.textContent = (i + 1) + " / " + works.length;
      vs.textContent = w.dataset.s || ""; vt.textContent = w.dataset.t || ""; vm.textContent = w.dataset.m || "";
      vt.hidden = !w.dataset.t;
      tb.forEach(function (b, k) { b.setAttribute("aria-current", k === i ? "true" : "false"); b.tabIndex = k === i ? 0 : -1; });
      tb[i].scrollIntoView({ block: "nearest", inline: "center" });
      sc = 1; tx = 0; ty = 0; apply(false);
      [i + 1, i - 1].forEach(function (k) { var p = new Image(); p.src = works[(k + works.length) % works.length].dataset.full; });
    }
    function go(n, dir) {
      if (!dir || reduce) { fill(n); return; }
      track.style.transition = "transform .28s ease-in, opacity .28s";
      track.style.transform = "translateX(" + (-dir * 60) + "px)"; track.style.opacity = "0";
      setTimeout(function () {
        fill(n);
        track.style.transition = "none"; track.style.transform = "translateX(" + (dir * 60) + "px)";
        requestAnimationFrame(function () { requestAnimationFrame(function () {
          track.style.transition = "transform .45s cubic-bezier(.22,.7,.24,1), opacity .45s"; track.style.transform = ""; track.style.opacity = "1";
        }); });
      }, 260);
    }
    var hideT = 0;
    function open(n) {
      clearTimeout(hideT);
      last = document.activeElement; fill(n);
      vw.hidden = false; document.documentElement.style.overflow = "hidden";
      requestAnimationFrame(function () { vw.classList.add("on"); });
      vw.querySelector(".vw-close").focus();
    }
    function close() {
      vw.classList.remove("on"); document.documentElement.style.overflow = "";
      hideT = setTimeout(function () { vw.hidden = true; }, 300);
      if (last) last.focus();
    }
    works.forEach(function (w, n) { w.addEventListener("click", function () { open(n); }); });
    vw.querySelector(".vw-close").onclick = close;
    vw.querySelector(".vw-prev").onclick = function () { go(i - 1, -1); };
    vw.querySelector(".vw-next").onclick = function () { go(i + 1, 1); };
    document.addEventListener("keydown", function (e) {
      if (vw.hidden || !vw.classList.contains("on")) return;
      if (e.key === "Escape") close();
      else if (e.key === "ArrowLeft") go(i - 1, -1);
      else if (e.key === "ArrowRight") go(i + 1, 1);
      else if (e.key === "Tab") {
        var f = $$("button", vw).filter(function (b) { return b.offsetParent !== null && b.tabIndex >= 0; });
        var a = f.indexOf(document.activeElement);
        if (e.shiftKey && a <= 0) { f[f.length - 1].focus(); e.preventDefault(); }
        else if (!e.shiftKey && a === f.length - 1) { f[0].focus(); e.preventDefault(); }
      }
    });

    /* gestures: drag-to-swipe, pinch zoom, double-tap zoom, pan */
    var pts = {}, start = null, lastTap = 0, downTarget = null;
    function count() { return Object.keys(pts).length; }
    function dist() { var p = Object.values(pts); return Math.hypot(p[0].x - p[1].x, p[0].y - p[1].y); }
    stage.addEventListener("pointerdown", function (e) {
      if (e.target.closest("button")) return;
      downTarget = e.target;
      stage.setPointerCapture(e.pointerId);
      pts[e.pointerId] = { x: e.clientX, y: e.clientY };
      if (count() === 1) start = { x: e.clientX, y: e.clientY, tx: tx, ty: ty, t: Date.now() };
      if (count() === 2) start = { d: dist(), sc: sc, tx: tx, ty: ty };
    });
    stage.addEventListener("pointermove", function (e) {
      if (!pts[e.pointerId]) return;
      pts[e.pointerId] = { x: e.clientX, y: e.clientY };
      if (count() === 2 && start.d) { sc = Math.min(4, Math.max(1, start.sc * dist() / start.d)); apply(false); return; }
      if (count() !== 1 || !start || start.d) return;
      var dx = e.clientX - start.x, dy = e.clientY - start.y;
      if (sc > 1) { var mxp = img.offsetWidth * (sc - 1) / 2, myp = img.offsetHeight * (sc - 1) / 2; tx = Math.max(-mxp, Math.min(mxp, start.tx + dx)); ty = Math.max(-myp, Math.min(myp, start.ty + dy)); apply(false); }
      else { track.style.transition = "none"; track.style.transform = "translateX(" + dx + "px)"; track.style.opacity = String(1 - Math.min(Math.abs(dx) / 600, .5)); }
    });
    function up(e) {
      if (!pts[e.pointerId]) return;
      var p = pts[e.pointerId]; delete pts[e.pointerId];
      if (count() === 1) { var q = Object.values(pts)[0]; start = { x: q.x, y: q.y, tx: tx, ty: ty, t: Date.now() }; return; }
      if (count() > 0 || !start) return;
      if (start.d) { if (sc < 1.05) { sc = 1; tx = 0; ty = 0; apply(true); } start = null; return; }
      var dx = p.x - start.x, dy = p.y - start.y;
      if (sc === 1) {
        if (Math.abs(dx) > 60 && Math.abs(dx) > Math.abs(dy)) { go(i + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1); }
        else {
          track.style.transition = "transform .3s, opacity .3s"; track.style.transform = ""; track.style.opacity = "1";
          if (Math.abs(dx) < 8 && Math.abs(dy) < 8) {
            var now = Date.now();
            if (now - lastTap < 300) { sc = 2.4; apply(true); lastTap = 0; }
            else { lastTap = now; if (downTarget === track) setTimeout(function () { if (lastTap === now && sc === 1) close(); }, 310); }
          }
        }
      } else if (Math.abs(dx) < 8 && Math.abs(dy) < 8) {
        var now2 = Date.now();
        if (now2 - lastTap < 300) { sc = 1; tx = 0; ty = 0; apply(true); lastTap = 0; } else lastTap = now2;
      }
      start = null;
    }
    stage.addEventListener("pointerup", up); stage.addEventListener("pointercancel", up);
    stage.addEventListener("wheel", function (e) {
      if (!e.ctrlKey) return; e.preventDefault();
      sc = Math.min(4, Math.max(1, sc * (e.deltaY < 0 ? 1.1 : .9))); if (sc === 1) { tx = 0; ty = 0; } apply(false);
    }, { passive: false });
  }

  /* ---- video feed: autoplay muted in view, one sound switch ---- */
  var reels = $$(".reel");
  if (reels.length) {
    var S = {
      off: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M4 9h4l5-4v14l-5-4H4z"/><path d="M17 9l4 6M21 9l-4 6"/></svg>',
      on: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M4 9h4l5-4v14l-5-4H4z"/><path d="M16.5 8.5a5 5 0 010 7M19 6a8.5 8.5 0 010 12"/></svg>',
      pause: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 5h3v14H7zM14 5h3v14h-3z"/></svg>',
      play: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 4l13 8-13 8z"/></svg>'
    };
    var sound = false, saveData = navigator.connection && navigator.connection.saveData, auto = !reduce && !saveData;
    var V = function (r) { return r.querySelector("video"); };
    var ui = function (r) {
      var v = V(r), t = r.querySelector(".reel-toggle"), s = r.querySelector(".reel-sound");
      t.innerHTML = v.paused ? S.play : S.pause; t.setAttribute("aria-label", v.paused ? "Reproduzir" : "Pausar");
      s.innerHTML = (v.muted ? S.off : S.on) + "<span>Som</span>";
      s.setAttribute("aria-pressed", String(!v.muted));
    };
    /* Only the first video starts muted. From the second on, play with sound unless the
       visitor switched sound off; if the browser refuses sound (no tap yet), fall back to muted. */
    var userOff = false;
    var wantSound = function (r) { return sound || (!userOff && reels.indexOf(r) > 0); };
    var play = function (r) {
      var v = V(r);
      v.muted = !wantSound(r); var p = v.play();
      if (p && p.catch) p.catch(function (err) {
        if (!err || err.name !== "NotAllowedError") return; /* AbortError: paused while starting */
        if (!v.muted && r.dataset.inview === "1" && r.dataset.held !== "1") { v.muted = true; v.play().catch(function () {}); }
        ui(r);
      });
      else if (!v.muted) sound = true;
      if (p && p.then) p.then(function () { if (!v.muted) sound = true; });
      reels.forEach(function (o) { if (o !== r && !V(o).paused) V(o).pause(); });
    };
    /* iPhone Safari only lets a video play with sound if that video element was started inside a tap.
       So the tap on "Som" also starts and immediately pauses every other video, unlocking sound for them. */
    var unlock = function (except) {
      reels.forEach(function (o) {
        var ov = V(o);
        if (o === except || ov.dataset.unlocked) return;
        ov.dataset.unlocked = "1";
        if (o.dataset.inview === "1") return;
        try { var pr = ov.play(); if (pr && pr.catch) pr.catch(function () {}); ov.pause(); } catch (e) {} /* play+pause in the tap: no sound, element unlocked */
      });
    };
    /* Sound wanted but the browser refused it: the next tap anywhere turns it on for the video in view. */
    document.addEventListener("click", function (e) {
      if (!sound || e.target.closest(".reel-ui")) return;
      reels.forEach(function (o) { var ov = V(o); if (o.dataset.inview === "1" && ov.muted && !ov.paused) { ov.muted = false; } });
      unlock(null);
    }, true);
    reels.forEach(function (r) {
      var v = V(r);
      v.removeAttribute("controls"); r.querySelector(".reel-ui").hidden = false;
      ["play", "pause", "volumechange"].forEach(function (ev) { v.addEventListener(ev, function () { ui(r); }); });
      v.addEventListener("timeupdate", function () { if (v.duration) r.querySelector(".reel-bar i").style.width = (v.currentTime / v.duration * 100) + "%"; });
      r.querySelector(".reel-toggle").onclick = function () { if (v.paused) { r.dataset.held = ""; play(r); } else { r.dataset.held = "1"; v.pause(); } };
      r.querySelector(".reel-sound").onclick = function () {
        var t = v.currentTime;
        sound = v.muted; userOff = !sound; reels.forEach(function (o) { V(o).muted = !sound || o !== r; });
        if (sound) unlock(r);
        if (v.paused) play(r);
        if (t > .5 && v.currentTime < t - .5) v.currentTime = t; /* never jump back to the start */
      };
      v.addEventListener("click", function () { r.querySelector(".reel-toggle").click(); });
      var bar = r.querySelector(".reel-bar");
      bar.addEventListener("click", function (e) { if (!v.duration) return; var bb = bar.getBoundingClientRect(); v.currentTime = (e.clientX - bb.left) / bb.width * v.duration; });
      ui(r);
    });
    if (auto && "IntersectionObserver" in window) {
      var vio = new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          var r = e.target.closest(".reel"), v = V(r);
          r.dataset.inview = e.intersectionRatio >= .6 ? "1" : "";
          if (e.intersectionRatio >= .6) { if (r.dataset.held !== "1") play(r); }
          else if (!v.paused) v.pause();
        });
      }, { threshold: [0, .6] });
      reels.forEach(function (r) { vio.observe(r.querySelector(".reel-media")); });
    }
  }
})();
