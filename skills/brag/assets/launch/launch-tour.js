/* launch-tour.js: the tour kit of /brag. It turns a rebuilt product (an app shell with pages, in a
 * browser, window, laptop or phone frame) into a guided tour, and a before/after pair into a
 * comparison, with far less hand-written code than the bare engine needs.
 *
 * Everything here is built on launch-text.js, launch-motion.js and launch-ui.js (link them first),
 * and stays seek-safe the same way: one clock draws every changing value from the time alone,
 * and every appearance is a GSAP set or fromTo whose start look is the element's real look.
 *
 * It exists because of what real runs kept writing by hand, and the bugs that came with it:
 *   chapter()   a title card over the veiled product (counter + typed statement), then the page in
 *               use. The body receives the chapter's own start time as a parameter, so closures
 *               never read a variable that a later chapter has reassigned (the bug that left a
 *               dashboard's charts empty in a real render).
 *   go()        page switches that never cross-fade two pages (the layout audit reports that as
 *               text over text), and nav() for the sidebar highlight (one LaunchUI.select per bar).
 *   cam()       camera moves kept inside the product frame: a push-in never shows the backdrop
 *               beside a zoomed-in screen; keys are kept in time order.
 *   cursor()    one cursor per chapter: keys gathered, faded out after each pause and back in for
 *               the next move, hidden at the end (separate LaunchUI.cursor calls left stray
 *               cursors on screen).
 *   type()      a typed field with a caret and its key sounds; mask: true for a password.
 *   draw()      anything else that changes with time, on the one clock.
 *   modal(), pop(), sheet()
 *               dialogs, popovers and side sheets, raised above the page and with the page under
 *               them left out of the layout audit while they are open (they cover it on purpose).
 *   url()       the address bar follows the pages.
 *   compare()   (the PR path) a divider sweeps across one frame, revealing "after" over
 *               "before", with Before / After labels riding the divider; split: 0.5 holds both.
 *   ui.*        tiny HTML builders for the shapes every product has: table(), badge(), stack()
 *               (two states of one spot, for LaunchUI.swap).
 *
 * Usage, inside build() after document.fonts.ready (see assets/launch/tour.html):
 *   const T = LaunchTour.create(tl, { view, scene, titles, frame: {x, y, w, h}, total: 12,
 *                                     url: urlEl, backdrop: ovlEl, under: [sidebar, topbar, main] });
 *   T.opening(openAt, openEnd);                        // the product grows out of the logo
 *   T.t = hook.end + 0.4;
 *   T.chapter(["{Assets} lists every host", "your scans discovered"], (u) => {
 *     T.cursor([{ t: u, at: [900, 520] }, { t: u + 0.5, at: tab, click: true }]);
 *     T.cam(u, table, 1.7); T.home(u + 3);
 *     return u + 3.6;                                   // when this chapter's use ends
 *   }, { prep: (p) => { T.go(pgAssets, p); T.nav(navBar, navAssets, p); T.url(p, "app.example/assets"); } });
 *   const end = T.finish();                            // camera, cursor, highlights, clock
 */
(function () {
  "use strict";
  var FRAME = 1 / 30;
  function r3(x) { return Math.round(x * 1000) / 1000; }
  function words(lines) {
    return lines.join(" ").replace(/\{slot\}/g, "slot").replace(/[{}]/g, "").split(/\s+/).filter(Boolean).length;
  }
  function plain(lines) { return lines.join(" / ").replace(/[{}]/g, ""); }
  function arr(x) { return !x ? [] : x.nodeType === 1 ? [x] : Array.prototype.slice.call(x); }

  function create(tl, o) {
    var L = window.LaunchText, M = window.LaunchMotion, U = window.LaunchUI;
    if (!L || !M || !U) throw new Error("launch-tour: link launch-text.js, launch-motion.js and launch-ui.js first");
    o = o || {};
    var view = o.view, scene = o.scene, titles = o.titles;
    var FW = o.frameW || (scene && scene.clientWidth) || 1920, FH = o.frameH || (scene && scene.clientHeight) || 1080;
    var frame = o.frame || { x: 320, y: 150, w: 1280, h: 760 };
    var base = o.base || { x: frame.x + frame.w / 2, y: frame.y + frame.h / 2, zoom: Math.min(FW / frame.w, FH / frame.h) * 0.95 };
    var cam = [], camLast = { x: base.x, y: base.y, zoom: base.zoom };
    var draws = [], urls = [], bars = [], barKeys = [], ck = [], cur = null;
    var T = { t: o.start || 0, n: 0, total: o.total || 0, chapters: [], base: base };

    // ---- the camera: kept inside the product frame, keys in time order ----
    function clamp(x, y, z) {
      var hw = FW / (2 * z), hh = FH / (2 * z);
      var x0 = frame.x + hw, x1 = frame.x + frame.w - hw, y0 = frame.y + hh, y1 = frame.y + frame.h - hh;
      x = x0 > x1 ? frame.x + frame.w / 2 : Math.min(x1, Math.max(x0, x));
      y = y0 > y1 ? frame.y + frame.h / 2 : Math.min(y1, Math.max(y0, y));
      return { x: x, y: y };
    }
    function key(t, p) {
      var last = cam.length ? cam[cam.length - 1].t : -1;
      if (t < last - 1e-6) {
        if (window.console) console.warn("launch-tour: a camera move at " + t.toFixed(2) + " s starts before the last one ends (" + last.toFixed(2) + " s); it was moved later");
        t = last;
      }
      if (cam.length && Math.abs(t - last) < 1e-6) cam[cam.length - 1] = { t: t, x: p.x, y: p.y, zoom: p.zoom };
      else cam.push({ t: t, x: p.x, y: p.y, zoom: p.zoom });
    }
    T.at = function (el, fx, fy) { return U.point(el, view, fx, fy); };
    /** cam(t, target, zoom, dur): from t, glide in `dur` s (default 0.6) to target (an element, [x, y] in
     *  view px, or null for the base view) at `zoom`; it holds there until the next move. */
    T.cam = function (t, target, zoom, dur) {
      dur = dur === undefined ? 0.6 : dur;
      var z = zoom || base.zoom;
      var p = target == null ? { x: base.x, y: base.y } : Array.isArray(target) ? { x: target[0], y: target[1] } : T.at(target);
      p = clamp(p.x, p.y, z);
      key(t, camLast);
      camLast = { x: p.x, y: p.y, zoom: z };
      key(t + dur, camLast);
      return t + dur;
    };
    /** home(t, dur): back to the base view (default 0.5 s). */
    T.home = function (t, dur) { return T.cam(t, null, base.zoom, dur === undefined ? 0.5 : dur); };
    /** opening(openAt, end, zoom): the product starts the logo's size and grows to the base view, as
     *  a statement's "open" end opens it (default start zoom 0.12). */
    T.opening = function (openAt, end, zoom) {
      var z0 = zoom || 0.12;
      cam.push({ t: 0, x: base.x, y: base.y, zoom: z0 }, { t: openAt, x: base.x, y: base.y, zoom: z0 }, { t: end, x: base.x, y: base.y, zoom: base.zoom });
      camLast = { x: base.x, y: base.y, zoom: base.zoom };
    };

    // ---- pages and the nav highlight ----
    /** go(page, t): the page shown from t; the one before fades out first (no cross-fade). */
    T.go = function (page, t) {
      if (cur === page) return;
      if (cur) U.swap(tl, cur, page, t, { dur: 0.12, y: 0 }); else U.show(tl, page, t, { y: 0, dur: 0.18 });
      cur = page;
    };
    /** nav(bar, item, t): the highlight `bar` (a .lu-select behind the items) moves onto `item` at t. */
    T.nav = function (bar, item, t) {
      var i = bars.indexOf(bar);
      if (i < 0) { bars.push(bar); barKeys.push([]); i = bars.length - 1; }
      barKeys[i].push({ t: t, at: item });
    };
    /** url(t, text): the address bar's text from t (needs o.url). */
    T.url = function (t, s) { urls.push([t, s]); };

    // ---- the cursor: one per chapter ----
    T.cursor = function (keys) { ck.push.apply(ck, keys); };
    function flushCursor() {
      if (!ck.length) return;
      ck.sort(function (a, b) { return a.t - b.t; });
      for (var i = 1; i < ck.length; i++) {
        var prev = ck[i - 1], k = ck[i];
        if (prev.hide !== undefined && prev.hide !== false) {
          var H = typeof prev.hide === "number" ? prev.hide : prev.t + 0.3;
          k.show = true;
          k.from = Math.min(k.t - 0.15, Math.max(H + 0.35, k.from !== undefined ? k.from : k.t - 0.5));
        } else delete k.show;
      }
      var last = ck[ck.length - 1];
      if (last.hide === undefined) last.hide = last.t + 0.4;
      U.cursor(tl, view, ck);
      ck = [];
    }

    // ---- typed fields and everything else on the one clock ----
    /** type(valueEl, placeholderEl, text, at, cps, {mask, blurAt}) -> when the typing ends. */
    T.type = function (v, ph, text, at, cps, opt) {
      opt = opt || {}; cps = cps || 18;
      var done = U.doneAt(text, at, cps), off = opt.blurAt || done + 0.5;
      draws.push(function (t) {
        var s = U.typed(text, at, cps, t);
        var shown = opt.mask ? new Array(s.length + 1).join("•") : s;
        var focus = t >= at - 0.25 && t <= off;
        v.innerHTML = shown.replace(/[&<>]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]; }) +
          (focus && U.caret(t, done) ? '<i class="tk-caret"></i>' : "");
        if (ph) ph.style.display = s.length ? "none" : "";
      });
      U.keys(at, text, cps);
      return done;
    };
    /** draw(fn): fn(t) on every frame, from the start of the video to its end. */
    T.draw = function (fn) { draws.push(fn); };
    /** count(el, to, at, dur, fmt): el's text counts up to `to` from `at` (LaunchUI.count formats). */
    T.count = function (el, to, at, dur, fmt) { draws.push(function (t) { el.textContent = U.count(to, at, dur || 0.9, t, fmt); }); };
    /** fill(el, pct, at, dur, prop): a bar (width, default) or a line (prop "dash": a stroke drawn
     *  with pathLength="1" stroke-dasharray="1") grows to pct from `at`. */
    T.fill = function (el, pct, at, dur, prop) {
      dur = dur || 0.7;
      draws.push(function (t) {
        var k = Math.max(0, Math.min(1, (t - at) / dur)), e = 1 - Math.pow(1 - k, 3);
        if (prop === "dash") el.setAttribute("stroke-dashoffset", (1 - e).toFixed(3));
        else el.style[prop || "width"] = (pct * e).toFixed(1) + "%";
      });
    };

    // ---- layers over the page ----
    function quietUnder(under, t0, t1) {
      var els = under === undefined ? (o.under || []) : under;
      els = arr(els).length ? arr(els) : els;
      if (els && els.length) U.quiet(tl, els, t0, t1);
    }
    /** modal(el, t0, t1, {backdrop, under}): a dialog over a dim backdrop from t0 to t1. */
    T.modal = function (el, t0, t1, opt) {
      opt = opt || {};
      var bd = opt.backdrop === undefined ? o.backdrop : opt.backdrop;
      if (bd) { U.show(tl, bd, t0, { y: 0, dur: 0.18 }); U.hide(tl, bd, t1 + 0.02, { dur: 0.18 }); }
      U.show(tl, el, t0 + 0.04, { y: 12, scale: 0.98, dur: 0.22 });
      U.hide(tl, el, t1, { dur: 0.15 });
      quietUnder(opt.under, t0, t1 + 0.25);
    };
    /** pop(el, t0, t1, {under, scale}): a popover or menu springing open at t0, gone at t1. */
    T.pop = function (el, t0, t1, opt) {
      opt = opt || {};
      U.pop(tl, el, t0, { scale: opt.scale || 0.95 });
      if (t1) U.hide(tl, el, t1, { dur: 0.15 });
      if (opt.under) quietUnder(opt.under, t0, (t1 || t0 + 3) + 0.2);
    };
    /** sheet(el, t0, t1, {under}): a side sheet sliding in from the right. */
    T.sheet = function (el, t0, t1, opt) {
      opt = opt || {};
      U.show(tl, el, t0, { x: 60, y: 0, dur: 0.3 });
      if (t1) U.hide(tl, el, t1, { dur: 0.2 });
      if (opt.under) quietUnder(opt.under, t0, (t1 || t0 + 3) + 0.25);
    };

    // ---- the tour ----
    /** chapter(lines, body, {prep, read, dim, blur, size, count}): a title card at T.t (the counter
     *  "03 / 12" when total is set), then body(u, n) with u = when the product is clear again; body
     *  returns when the chapter's use ends (default u + 4). prep(p) runs at p, while the product is
     *  veiled: switch the page there. The card's length follows its words (0.3 s a word, at least
     *  1.2 s after the last word lands), or `read` seconds. */
    T.chapter = function (lines, body, opt) {
      opt = opt || {};
      flushCursor();
      T.n++;
      var at = T.t, n = T.n, w = words(lines);
      var dur = opt.read || Math.max(0.3 * w + 0.5, 0.15 * w + 2.05);
      var v = M.veil(tl, { at: at, scene: scene, over: titles, until: at + 0.1 + dur, blur: opt.blur || o.blur || 16,
        dim: opt.dim !== undefined ? opt.dim : (o.dim !== undefined ? o.dim : 0.7) });
      var sopt = { at: at + 0.1, lines: lines, exit: "blur", until: v.clearAt, size: opt.size || o.titleSize || 78 };
      if (T.total && opt.count !== false) sopt.count = [n, T.total];
      L.statement(tl, titles, sopt);
      if (opt.prep) opt.prep(at + 0.32);
      var u = v.clearAt + 0.15;
      var end = body ? body(u, n) : undefined;
      T.t = typeof end === "number" ? end : u + 4;
      T.chapters.push({ n: n, at: r3(at), use: r3(u), end: r3(T.t), title: plain(lines) });
      return T;
    };
    /** finish() -> the tour's end: builds the camera, the cursor, the highlights and the clock. */
    T.finish = function () {
      flushCursor();
      if (cam.length) M.camera(tl, view, cam);
      bars.forEach(function (b, i) { U.select(tl, b, barKeys[i].sort(function (a, c) { return a.t - c.t; })); });
      if (o.url && urls.length) {
        urls.sort(function (a, b) { return a[0] - b[0]; });
        draws.push(function (t) { var s = urls[0][1]; for (var i = 0; i < urls.length; i++) if (urls[i][0] <= t + 1e-6) s = urls[i][1]; if (o.url.textContent !== s) o.url.textContent = s; });
      }
      if (draws.length) U.clock(tl, function (t) { for (var i = 0; i < draws.length; i++) draws[i](t); });
      LaunchTour.last = { chapters: T.chapters, end: r3(T.t) };
      return T.t;
    };
    return T;
  }

  // ---- the PR path: before and after in one frame ----
  /**
   * compare(tl, {at, before, after, dur, split, hold, labels, labelTop, line}) -> {at, end}
   * `before` and `after` are two versions of the same screen, laid over each other in one box.
   * From `at`, a divider sweeps left to right over `dur` seconds (default 1.1), revealing `after`;
   * with split (0 to 1) it stops there, so both show side by side; then, after `hold` seconds, it
   * finishes the sweep. Labels ("Before", "After"; false for none) ride either side of the divider.
   * The divider is the brand accent; the layer is left out of the layout audit while both show.
   */
  function compare(tl, o) {
    var U = window.LaunchUI, L = window.LaunchText;
    var before = o.before, after = o.after, box = after.parentElement;
    var at = o.at || 0, dur = o.dur || 1.1, split = o.split, hold = o.hold || 0;
    var th = L && L.current ? L.current() : { accent: "#3b82f6", bg: "#0b0d12", ink: "#e8eef7" };
    var line = document.createElement("div");
    line.className = "tk-divider";
    line.setAttribute("data-layout-ignore", "");
    var lineColor = o.line || th.accent;
    line.style.background = lineColor;
    line.style.boxShadow = "0 0 18px " + lineColor;   // the glow follows the divider's own colour
    box.appendChild(line);
    var labels = o.labels === false ? null : (o.labels || ["Before", "After"]);
    var lb = null, la = null;
    if (labels) {
      lb = document.createElement("div"); lb.className = "tk-cmp-label"; lb.textContent = labels[0];
      la = document.createElement("div"); la.className = "tk-cmp-label tk-cmp-after"; la.textContent = labels[1];
      la.style.background = th.accent;
      // overlays on purpose: they sit over the screens' text while the divider moves
      lb.setAttribute("data-layout-ignore", ""); la.setAttribute("data-layout-ignore", "");
      // they sit near the bottom by default, clear of a page's title; labelTop puts them at that y
      if (o.labelTop !== undefined) { lb.style.top = la.style.top = o.labelTop + "px"; lb.style.bottom = la.style.bottom = "auto"; }
      box.appendChild(lb); box.appendChild(la);
    }
    var seg = split !== undefined
      ? [{ t0: at, t1: at + dur * split, p0: 0, p1: split }, { t0: at + dur * split + hold, t1: at + dur + hold, p0: split, p1: 1 }]
      : [{ t0: at, t1: at + dur, p0: 0, p1: 1 }];
    var end = seg[seg.length - 1].t1;
    function ease(p) { p = Math.max(0, Math.min(1, p)); return p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; }
    function prog(t) {
      if (t <= seg[0].t0) return 0;
      for (var i = 0; i < seg.length; i++) {
        var s = seg[i];
        if (t < s.t1) return t < s.t0 ? s.p0 : s.p0 + (s.p1 - s.p0) * ease((t - s.t0) / (s.t1 - s.t0));
      }
      return 1;
    }
    U.clock(tl, function (t) {
      var p = prog(t), W = box.clientWidth, x = W * p;
      after.style.clipPath = "inset(0 " + (W - x).toFixed(1) + "px 0 0)";
      var moving = p > 0 && p < 1;
      line.style.left = (x - 1.5).toFixed(1) + "px";
      line.style.opacity = moving ? "1" : "0";
      if (lb) {
        // the labels show only while the comparison is on: from its start to its end
        var on = t >= at - 1e-6 && t < end;
        lb.style.opacity = on && p < 1 ? "1" : "0";
        la.style.opacity = on && p > 0 ? "1" : "0";
        lb.style.left = Math.min(W - lb.offsetWidth - 16, Math.max(16, x + 16)).toFixed(1) + "px";
        la.style.left = Math.max(16, Math.min(W - la.offsetWidth - 16, x - la.offsetWidth - 16)).toFixed(1) + "px";
      }
      // the clock runs over the whole video, so these are drawn on every frame, in any order
      before.style.visibility = p >= 1 ? "hidden" : "inherit";
      after.style.visibility = p <= 0 ? "hidden" : "inherit";
      var both = p > 0 && p < 1 ? "ignore" : "on";
      before.setAttribute("data-layout-check", both);
      after.setAttribute("data-layout-check", both);
    });
    if (L && L.emit) L.emit(at, "wipe");
    return { at: at, end: end };
  }

  // ---- tiny HTML builders (classes from tour.css) ----
  function esc(s) { return String(s); }
  var ui = {
    /** table(cols [[label, width]], rows [[html…]], {id, rowId, sel}): a grid table; rows get ids
     *  rowId0, rowId1… and `sel` adds a .lu-select highlight bar for LaunchUI.select. */
    table: function (cols, rows, opt) {
      opt = opt || {};
      var g = cols.map(function (c) { return c[1]; }).join(" ");
      var head = opt.noHead ? "" : '<div class="tk-tr tk-th" style="grid-template-columns:' + g + '">' + cols.map(function (c) { return "<div>" + esc(c[0]) + "</div>"; }).join("") + "</div>";
      var body = rows.map(function (r, i) {
        return '<div class="tk-tr"' + (opt.rowId ? ' id="' + opt.rowId + i + '"' : "") + ' style="grid-template-columns:' + g + '">' + r.map(function (c) { return "<div>" + c + "</div>"; }).join("") + "</div>";
      }).join("");
      return '<div class="tk-tbl"' + (opt.id ? ' id="' + opt.id + '"' : "") + ">" + (opt.sel ? '<div class="lu-select tk-rsel" id="' + opt.sel + '"></div>' : "") + head + body + "</div>";
    },
    /** badge(text, tone): tone ok | err | warn | info | vio | (none: neutral). */
    badge: function (text, tone) { return '<span class="tk-b' + (tone ? " tk-" + tone : "") + '">' + text + "</span>"; },
    /** stack(a, b, idA, idB): two states of one spot (b laid over a), for LaunchUI.swap(idA → idB). */
    stack: function (a, b, idA, idB) {
      return '<span class="tk-stack"><span id="' + idA + '">' + a + '</span><span class="tk-alt" id="' + idB + '">' + b + "</span></span>";
    }
  };

  window.LaunchTour = { create: create, compare: compare, ui: ui, last: null };
})();
