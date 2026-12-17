/* film.js: the plumbing of a film with a world of its own, so the composition holds only the film.
 *
 *   Film({ bg: "#f3ead9", ink: "#1d2a24", accent: "#b23a12", palette: ["#b23a12", "#1d6b4f"], bpm: 120 },
 *     async (film) => {
 *       const c = film.canvas("world");                       // a 2D context; cleared before every frame
 *       const one = film.say({ at: 0.5, lines: ["Fourteen messages", "were {waiting}."], size: 96, left: 120, top: 90 });
 *       film.draw((t) => { ... });                            // every frame, from its time alone
 *       film.cue("land", 3.2);                                // a moment the sound can use
 *     });
 *
 * film.say takes every option of LaunchText.statement (launch-text.js) and returns what it returns
 *   ({ built, exitAt, end, … }) and the finished words' own box (`left`, `top`, `width`, `height`).
 *   Where the words live: `left` or `right` or `center`, and `top` or `bottom` or `middle`, in px, say
 *   where the finished words sit (they glide there as they grow); or `box` [x, y, width, height] keeps
 *   them in the middle of an area; or neither, for the middle of the frame. Words in one `box` replace
 *   each other; placed words leave at their `until` or `hold`. `into` puts them inside an element of
 *   yours (a screen, a sign, a tilted plane) instead of over the film.
 * film.tl is the GSAP timeline, the film's only clock: tween DOM and SVG on it as usual.
 * film.image(src) and film.json(src) load a file of the composition: await them before drawing.
 * film.dur, film.w, film.h come from the root element.
 *
 * The renderer draws frames in any order, in several browsers at once. So everything here is a
 * function of time, and gives the same answer every time:
 *   Film.at(t, a, b, ease)      how far t has got from a to b: 0 to 1, eased
 *   Film.keys(t, [[0, 10], [2, 40, "inOut"], [5, 0]])   a number (or an array of numbers) through keys;
 *                               a key's ease shapes the way to it
 *   Film.spring(s, { f: 2.2, d: 0.45 })   0 to 1 with a settling overshoot, s seconds after it starts
 *   Film.mix(a, b, k)           between two numbers, arrays or #hex colours
 *   Film.rand(i, k)             a fixed random number in 0..1 for thing i (k: which of its numbers)
 *   Film.noise(x, y)            smooth noise in -1..1, for drift and wobble
 *   Film.eye({ at, look, fov, w, h })   a camera: its p([x, y, z]) gives { x, y, k, z } on the frame
 *                               (k: px per world unit there), or null behind it
 * Eases: "linear" "in" "out" "inOut" "outExpo" "inExpo" "back", or a function of 0..1.
 */
(function () {
  "use strict";
  var EASE = {
    linear: function (p) { return p; },
    in: function (p) { return p * p * p; },
    out: function (p) { return 1 - Math.pow(1 - p, 3); },
    inOut: function (p) { return p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; },
    outExpo: function (p) { return p >= 1 ? 1 : 1 - Math.pow(2, -10 * p); },
    inExpo: function (p) { return p <= 0 ? 0 : Math.pow(2, 10 * p - 10); },
    back: function (p) { var q = p - 1; return 1 + 2.70158 * q * q * q + 1.70158 * q * q; }
  };
  function ease(p, e) { return (typeof e === "function" ? e : EASE[e || "out"] || EASE.out)(p); }
  function at(t, a, b, e) { return ease(b <= a ? (t >= a ? 1 : 0) : Math.max(0, Math.min(1, (t - a) / (b - a))), e || "linear"); }
  function rgb(c) {
    var h = c.slice(1);
    if (h.length === 3) h = h.replace(/./g, "$&$&");
    return [0, 2, 4].map(function (i) { return parseInt(h.slice(i, i + 2), 16); });
  }
  function mix(a, b, k) {
    if (typeof a === "number") return a + (b - a) * k;
    if (Array.isArray(a)) return a.map(function (v, i) { return v + (b[i] - v) * k; });
    var x = rgb(a), y = rgb(b);
    return "rgb(" + x.map(function (v, i) { return Math.round(v + (y[i] - v) * k); }).join(",") + ")";
  }
  function keys(t, list) {
    if (t <= list[0][0]) return list[0][1];
    for (var i = 1; i < list.length; i++) {
      if (t < list[i][0]) return mix(list[i - 1][1], list[i][1], at(t, list[i - 1][0], list[i][0], list[i][2] || "inOut"));
    }
    return list[list.length - 1][1];
  }
  function spring(s, o) {
    if (s <= 0) return 0;
    o = o || {};
    var w = 2 * Math.PI * (o.f || 2.2), z = Math.min(0.999, o.d || 0.45), wd = w * Math.sqrt(1 - z * z);
    return 1 - Math.exp(-z * w * s) * (Math.cos(wd * s) + (z * w / wd) * Math.sin(wd * s));
  }
  function rand(i, k) {
    var x = Math.imul((i | 0) + 1, 374761393) ^ Math.imul((k | 0) + 1, 668265263);
    x = Math.imul(x ^ (x >>> 13), 1274126177);
    return ((x ^ (x >>> 16)) >>> 0) / 4294967296;
  }
  function noise(x, y) {
    y = y || 0;
    var xi = Math.floor(x), yi = Math.floor(y), u = x - xi, v = y - yi;
    u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
    function g(i, j) { return rand(i + j * 7919, 11) * 2 - 1; }
    return mix(mix(g(xi, yi), g(xi + 1, yi), u), mix(g(xi, yi + 1), g(xi + 1, yi + 1), u), v);
  }
  function eye(o) {
    var w = o.w || 1920, h = o.h || 1080, f = h / 2 / Math.tan((o.fov || 40) * Math.PI / 360);
    function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
    function unit(a) { var l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }
    function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
    function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
    var z = unit(sub(o.look || [0, 0, 0], o.at)), x = unit(cross(z, o.up || [0, 1, 0])), y = cross(x, z);
    return { p: function (q) {
      var d = sub(q, o.at), dz = dot(d, z);
      if (dz <= (o.near || 0.01)) return null;
      var k = f / dz;
      return { x: w / 2 + dot(d, x) * k, y: h / 2 - dot(d, y) * k, k: k, z: dz };
    } };
  }

  function Film(look, build) {
    look = look || {};
    var root = document.querySelector("[data-composition-id]");
    var dur = parseFloat(root.getAttribute("data-duration")), W = +root.getAttribute("data-width"), H = +root.getAttribute("data-height");
    var tl = gsap.timeline({ paused: true }), L = window.LaunchText, boxes = {}, clear = [], draws = [];
    window.__timelines = window.__timelines || {};
    window.__hfTimelinesBuilding = true;   // the renderer waits for hf-timelines-built: files and fonts take a moment
    // how big a statement is once it is whole, in its own font and size
    function measure(o) {
      var e = document.createElement("div"), long = (o.slot || []).reduce(function (a, b) { return a.length >= b.length ? a : b; }, "");
      e.className = "lt-block";
      e.style.cssText = "visibility: hidden; font-size: " + (o.size || Math.round(W * 0.0615)) + "px";
      e.innerText = o.lines.join("\n").replace(/\{slot\}/g, long).replace(/[{}]/g, "");
      root.appendChild(e);
      var r = { w: Math.ceil(e.getBoundingClientRect().width) + 1, h: Math.ceil(e.getBoundingClientRect().height) };
      root.removeChild(e);
      return r;
    }
    var film = {
      tl: tl, dur: dur, w: W, h: H,
      say: function (o) {
        var placed = ["left", "right", "center", "top", "bottom", "middle"].some(function (k) { return o[k] !== undefined; }), m = null;
        if (placed) {
          // the engine keeps a block in the middle of its stage: a stage exactly as big as the finished
          // words, put where they should end up, leaves them there
          m = measure(o);
          var x = o.left !== undefined ? o.left : o.right !== undefined ? o.right - m.w : (o.center !== undefined ? o.center : W / 2) - m.w / 2;
          var y = o.top !== undefined ? o.top : o.bottom !== undefined ? o.bottom - m.h : (o.middle !== undefined ? o.middle : H / 2) - m.h / 2;
          o = Object.assign({}, o, { box: [Math.round(x), Math.round(y), m.w, m.h], maxWidth: 1.02, noWrap: true });
        }
        var b = o.box || [0, 0, W, H], key = b.join() + (o.into ? "|" + (o.into.id || "x") : ""), stage = boxes[key];
        if (!stage) {
          stage = boxes[key] = document.createElement("div");
          stage.className = "lt-stage lt-over";
          stage.style.cssText = "inset: auto; left: " + b[0] + "px; top: " + b[1] + "px; width: " + b[2] + "px; height: " + b[3] + "px; overflow: visible; z-index: " + (o.z || 10);
          (o.into || root).appendChild(stage);
        }
        var out = L.statement(tl, stage, Object.assign({ maxWidth: o.box ? 0.99 : 0.8 }, o));
        if (m) { out.left = o.box[0]; out.top = o.box[1]; out.width = m.w; out.height = m.h; }
        return out;
      },
      canvas: function (id, opts) {
        var el = document.getElementById(id);
        if (!el) throw new Error("film: no <canvas id=\"" + id + "\"> in the page");
        var c = el.getContext("2d", opts || {});
        clear.push(function () { c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = "source-over"; c.clearRect(0, 0, el.width, el.height); });
        return c;
      },
      draw: function (fn) { draws.push(fn); },
      cue: function (kind, t) { L.events.push({ t: Math.round(t * 1000) / 1000, kind: kind }); },
      image: function (src) {
        return new Promise(function (ok, no) { var i = new Image(); i.onload = function () { ok(i); }; i.onerror = function () { no(new Error("film: no image " + src)); }; i.src = src; });
      },
      json: function (src) { return fetch(src).then(function (r) { if (!r.ok) throw new Error("film: no file " + src); return r.json(); }); }
    };
    // a font is fetched when it is first used; the words are measured before that, so fetch all now
    return Promise.all(Array.from(document.fonts, function (f) { return f.load().catch(function () {}); })).then(function () {
      L.theme({ bg: look.bg || "#000000", ink: look.ink, accent: look.accent, palette: look.palette, backdrop: look.backdrop || "flat", mark: look.mark || { orb: true } });
      if (look.bpm) L.music({ bpm: look.bpm });
      return build(film);
    }).then(function () {
      var clock = { t: 0 };
      function frame(t) { clear.forEach(function (f) { f(); }); draws.forEach(function (f) { f(t); }); }
      if (draws.length) {
        frame(0);
        tl.to(clock, { t: dur, duration: dur, ease: "none", onUpdate: function () { frame(clock.t); } }, 0);
      } else if (tl.duration() < dur) tl.to(clock, { t: dur, duration: dur, ease: "none" }, 0);
      window.__timelines[root.getAttribute("data-composition-id")] = tl;   // last: from here on it can be rendered
      window.__hfTimelinesBuilding = false;
      window.dispatchEvent(new Event("hf-timelines-built"));
      return film;
    }).catch(function (e) { console.error("film: " + (e && e.stack || e)); throw e; });
  }
  Film.at = at; Film.ease = ease; Film.keys = keys; Film.spring = spring; Film.mix = mix; Film.rand = rand; Film.noise = noise; Film.eye = eye;
  window.Film = Film;
})();
