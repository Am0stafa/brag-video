#!/usr/bin/env node
/* The timing of a composition: the reading-time check and the event log, with or without the launch engine.
 *
 * Runs inside the brag-tools image (Node, Hyperframes' puppeteer-core, the bundled headless
 * shell). It opens the composition, waits for its timeline, and:
 *
 * 1. prints the reading-time table: every statement's start, when its last word lands, when it
 *    goes, and whether a viewer can read it (about 0.3 s a word counted from the first word, and
 *    at least 1.2 s after the last word lands; SKILL.md, "Four things hold"). Run it as soon as
 *    the statements are built, and fix every SHORT row before composing the music: moving a
 *    statement moves the music's sections too.
 * 2. with an output file, writes every typed chunk, transition, click, tap and UI key as {t, kind},
 *    the statements' rows and the composition's duration, for typing_track.py and sfx_tags.py.
 *
 * Text that isn't typed by the engine is marked: each piece a viewer has to
 * read with data-read, on the element that holds the whole piece:
 *
 *   <h1 data-read>It writes the <span>music</span> last.</h1>
 *
 * Those get the same table, measured from the page: the timeline is stepped every 0.1 s, "start" is
 * when any of the text shows, "last word" when all of it does (every part as solid as it ever gets,
 * inside the frame, typed text complete), "gone" when part of it leaves again. The longest showing
 * counts. It sees opacity, visibility, place and typed text; text drawn on a canvas or revealed by a
 * clip or a mask has no such state, so time that by the same rule yourself.
 *
 *   node /skill/launch_events.cjs composition/index.html                              # the check
 *   node /skill/launch_events.cjs composition/index.html tools/launch-events.json [--strict]
 *
 * --strict exits 1 when a statement is too short to read. It also prints the engine's warnings
 * (a colour that needed a big contrast shift, a statement too long for two lines, a cut that
 * leaves under 0.8 s to read, a mark with no logo) and any script error, so they are seen
 * before rendering.
 */
"use strict";
const fs = require("fs");
const http = require("http");
const path = require("path");
const { execSync } = require("child_process");

const args = process.argv.slice(2);
const strict = args.includes("--strict");
const [html, out] = args.filter((a) => !a.startsWith("--"));
if (!html) {
  console.error("usage: node launch_events.cjs <composition/index.html> [<out.json>] [--strict]");
  process.exit(2);
}
const puppeteer = require(path.join(execSync("npm root -g").toString().trim(), "hyperframes/node_modules/puppeteer-core"));

function pad(s, n, right) {
  s = String(s);
  return right ? s.padStart(n) : s.padEnd(n);
}

function printTiming(rows) {
  if (!rows) {
    console.log("reading time: this composition's launch-text.js has no timing(); copy the current engine from " +
      "<skill-dir>/assets/launch/ into composition/assets/launch/ to get the check");
    return 0;
  }
  if (!rows.length) {
    console.log("reading time: no statements");
    return 0;
  }
  console.log("reading time: 0.3 s a word from the first word, and 1.2 s after the last word lands");
  console.log(`  ${pad("#", 3, true)}  ${pad("start", 7, true)} ${pad("last word", 9, true)} ${pad("gone", 7, true)} ` +
    `${pad("words", 5, true)} ${pad("shown", 6, true)} ${pad("after", 6, true)} ${pad("needs", 6, true)}  ${pad("result", 16)} statement`);
  let short = 0;
  for (const r of rows) {
    if (!r.ok) short++;
    const result = r.ok ? "ok" : r.never ? "NEVER WHOLE" : `SHORT ${r.short.toFixed(2)} s`;
    const text = r.text.length > 70 ? r.text.slice(0, 69) + "…" : r.text;
    console.log(`  ${pad(r.n, 3, true)}  ${pad(r.at.toFixed(2), 7, true)} ${pad(r.last.toFixed(2), 9, true)} ` +
      `${pad(r.gone.toFixed(2), 7, true)} ${pad(r.words, 5, true)} ${pad(r.shown.toFixed(2), 6, true)} ` +
      `${pad(r.after.toFixed(2), 6, true)} ${pad(r.need.toFixed(2), 6, true)}  ${pad(result, 16)} ${text}`);
  }
  if (short) {
    console.log(`${rows.length} statements, ${short} too short to read (NEVER WHOLE: no moment shows all of it). Fix them before composing the music: start ` +
      "earlier, type faster (`step`), or leave later (`hold`, `until`, or move the transition that takes the stage away).");
  } else {
    console.log(`${rows.length} statements, all readable.`);
  }
  return short;
}

// The rows for text marked data-read: what a viewer gets to see, sampled from the page itself.
// Runs in the page. The rule is the engine's (launch-text.js, timing()).
function readMarked(step) {
  const READ_WORD = 0.3, READ_AFTER = 1.2;
  const root = document.querySelector("[data-composition-id]");
  const tl = window.__timelines.main || Object.values(window.__timelines)[0];
  const dur = parseFloat(root.getAttribute("data-duration")) || tl.duration();
  const W = +root.getAttribute("data-width") || innerWidth, H = +root.getAttribute("data-height") || innerHeight;
  const words = (s) => s.trim().split(/\s+/).filter(Boolean).length;
  const marked = Array.from(document.querySelectorAll("[data-read]")).map((el) => ({ el, samples: [] }));
  if (!marked.length) return [];
  const range = document.createRange();
  // every piece of text in the element, with how solid it is and whether it is in the frame
  function state(el) {
    const walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT), bits = [];
    let n;
    while ((n = walk.nextNode())) {
      if (!n.textContent.trim()) continue;
      let op = 1;
      for (let c = n.parentElement; c; c = c.parentElement) op *= +getComputedStyle(c).opacity;
      if (getComputedStyle(n.parentElement).visibility !== "visible") op = 0;
      range.selectNodeContents(n);
      const r = range.getBoundingClientRect();
      const x = (r.left + r.right) / 2, y = (r.top + r.bottom) / 2;
      bits.push({ op, inside: r.width > 0 && r.height > 0 && x >= 0 && x <= W && y >= 0 && y <= H, text: n.textContent.trim().slice(0, 40) });
    }
    // innerText follows the layout, so lines in separate blocks don't run together into one word
    const text = (el.innerText !== undefined ? el.innerText : el.textContent).replace(/\s+/g, " ").trim();
    return { bits, text };
  }
  for (let i = 0; i * step <= dur + 1e-6; i++) {
    const t = Math.min(dur, i * step);
    tl.totalTime(Math.min(dur, t + 0.001), true);
    tl.totalTime(t, false);
    marked.forEach((m) => m.samples.push(Object.assign({ t: t }, state(m.el))));
  }
  const r3 = (v) => Math.round(v * 1000) / 1000;
  const rows = marked.map((m) => {
    const full = m.samples.reduce((a, s) => (s.text.length > a.length ? s.text : a), "");
    // a line styled at 80% is whole at 80%: each piece is judged against the most solid it ever gets
    const most = [], ever = [];
    m.samples.forEach((s) => s.bits.forEach((b, k) => { if (b.inside) { most[k] = Math.max(most[k] || 0, b.op); } ever[k] = ever[k] || b.inside; }));
    const shown = (b, k, part) => b.inside && b.op >= 0.3 && b.op >= part * (most[k] || 1);
    let best = null, start = null, last = null;
    const close = (gone) => {
      if (start !== null && last !== null && (!best || gone - last > best.gone - best.last)) best = { at: start, last: last, gone: gone };
      last = null;
    };
    m.samples.forEach((s) => {
      const whole = s.bits.length > 0 && s.text === full && s.bits.every((b, k) => shown(b, k, 0.9));
      if (last !== null && !whole) close(s.t);
      if (!s.bits.some((b, k) => shown(b, k, 0.5))) start = null;
      else if (start === null) start = s.t;
      if (whole && last === null) last = s.t;
    });
    close(dur);
    let why = "";
    if (!best) {
      const bits = m.samples.reduce((a, s) => (s.bits.length > a.length ? s.bits : a), []);
      const lost = bits.findIndex((b, k) => !ever[k]), faint = bits.findIndex((b, k) => ever[k] && (most[k] || 0) < 0.3);
      why = lost >= 0 ? `"${bits[lost].text}" is never in the frame` : faint >= 0 ? `"${bits[faint].text}" never gets past ${Math.round(100 * (most[faint] || 0))}% opacity`
        : "its parts are never all shown at the same time";
    }
    const n = words(full), at = best ? best.at : 0;
    const need = best ? Math.max(READ_WORD * n, best.last - at + READ_AFTER) : Math.max(READ_WORD * n, READ_AFTER);
    const there = best ? best.gone - at : 0;
    return { at: r3(at), last: r3(best ? best.last : 0), gone: r3(best ? best.gone : 0), words: n, shown: r3(there),
      after: r3(best ? best.gone - best.last : 0), need: r3(need), short: r3(Math.max(0, need - there)),
      ok: !!best && need - there <= step + 1e-6, never: !best, why: why, text: full };
  });
  return rows.sort((a, b) => a.at - b.at).map((r, i) => Object.assign({ n: i + 1 }, r));
}

// over http, as the renderer does: a page opened as a file can't fetch its own data
const MIME = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".json": "application/json",
  ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".woff2": "font/woff2", ".wasm": "application/wasm" };
function serve(dir) {
  return new Promise((done) => {
    const server = http.createServer((req, res) => {
      const file = path.join(dir, path.normalize(decodeURIComponent(req.url.split("?")[0])));
      fs.readFile(file.startsWith(dir) ? file : "", (err, body) => {
        res.writeHead(err ? 404 : 200, { "content-type": MIME[path.extname(file).toLowerCase()] || "application/octet-stream" });
        res.end(err ? "" : body);
      });
    }).listen(0, "127.0.0.1", () => done(server));
  });
}

(async () => {
  const src = fs.readFileSync(html, "utf8");
  const server = await serve(path.dirname(path.resolve(html)));
  const width = +((src.match(/data-width="(\d+)"/) || [])[1] || 1920);
  const height = +((src.match(/data-height="(\d+)"/) || [])[1] || 1080);
  const browser = await puppeteer.launch({
    executablePath: process.env.PRODUCER_HEADLESS_SHELL_PATH,
    args: ["--no-sandbox", "--use-gl=angle", "--use-angle=swiftshader",
      "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
  });
  const page = await browser.newPage();
  const notes = [];
  page.on("pageerror", (e) => notes.push("script error: " + e.message));
  // Puppeteer 25 reports console.warn as "warn" (older versions said "warning"): accept both
  // what Chrome says about having no graphics card is not about the composition
  const chatter = /GL Driver Message|GroupMarkerNotSet|GPU stall/;
  page.on("console", (m) => { const k = m.type(); if ((k === "warn" || k === "warning" || k === "error") && !chatter.test(m.text())) notes.push((k === "error" ? "error" : "warning") + ": " + m.text()); });
  await page.setViewport({ width, height });
  // The Hyperframes runtime provides window.__timelines; this plain page has no runtime, so
  // provide the registry, or a composition that writes window.__timelines["main"] throws.
  await page.evaluateOnNewDocument(() => { window.__timelines = window.__timelines || {}; });
  await page.goto(`http://127.0.0.1:${server.address().port}/${encodeURIComponent(path.basename(html))}`, { waitUntil: "load", timeout: 60000 });
  try {
    await page.waitForFunction(() => window.__timelines && Object.keys(window.__timelines).length > 0,
      { timeout: 60000 });
  } catch (e) {
    notes.forEach((n) => console.error("NOTE " + n));
    throw new Error("the composition never registered its timeline (the notes above say why): " + e.message);
  }
  const data = await page.evaluate(() => {
    const root = document.querySelector("[data-composition-id]");
    const duration = root ? parseFloat(root.getAttribute("data-duration")) : null;
    const engine = !!window.LaunchText;
    const events = engine ? window.LaunchText.events.slice().sort((a, b) => a.t - b.t) : [];
    const statements = !engine ? [] : typeof window.LaunchText.timing === "function" ? window.LaunchText.timing() : null;
    const tl = window.__timelines.main || Object.values(window.__timelines)[0];
    const timeline = tl && tl.duration ? Math.round(tl.duration() * 1000) / 1000 : null;
    const tour = window.LaunchTour && window.LaunchTour.last ? window.LaunchTour.last : null;
    // glyphs the embedded fonts can't draw: every character on the page against the
    // unicode-range of the @font-face rules for its family (a fallback font draws the rest)
    const ranges = {};
    for (const sheet of Array.from(document.styleSheets)) {
      let rules = [];
      try { rules = Array.from(sheet.cssRules || []); } catch (e) { continue; }
      for (const r of rules) {
        if (!(r instanceof CSSFontFaceRule)) continue;
        const fam = (r.style.getPropertyValue("font-family") || "").replace(/["']/g, "").trim();
        const ur = r.style.getPropertyValue("unicode-range") || "U+0-10FFFF";
        const list = ur.split(",").map((s) => s.trim().replace(/^U\+/i, "")).map((s) => {
          if (s.includes("?")) return [parseInt(s.replace(/\?/g, "0"), 16), parseInt(s.replace(/\?/g, "F"), 16)];
          const [a, b] = s.split("-"); return [parseInt(a, 16), parseInt(b || a, 16)];
        });
        (ranges[fam] = ranges[fam] || []).push(...list);
      }
    }
    const missing = {};
    const families = Object.keys(ranges);
    if (families.length) {
      const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      const seen = new Set();
      let n;
      while ((n = walk.nextNode())) {
        const el = n.parentElement;
        if (!el || el.closest("script,style")) continue;
        const fam = (getComputedStyle(el).fontFamily.split(",")[0] || "").replace(/["']/g, "").trim();
        if (!ranges[fam]) continue;
        for (const ch of n.textContent) {
          const cp = ch.codePointAt(0);
          if (cp < 33 || seen.has(fam + cp)) continue;
          seen.add(fam + cp);
          if (!ranges[fam].some(([a, b]) => cp >= a && cp <= b)) (missing[fam] = missing[fam] || []).push(ch + " U+" + cp.toString(16).toUpperCase().padStart(4, "0"));
        }
      }
    }
    return { engine, duration, timeline, tour, missing, events, statements };
  });
  data.read = await page.evaluate(readMarked, 0.1);
  await browser.close();
  server.close();
  let short = 0;
  if (data.engine || !data.read.length) short += printTiming(data.statements);
  if (data.read.length) {
    if (data.engine) console.log("text marked data-read:");
    short += printTiming(data.read);
  } else if (!data.engine) {
    console.log("this composition doesn't use the launch engine: mark the text a viewer has to read with data-read to get it timed");
  }
  if (data.tour && data.tour.chapters && data.tour.chapters.length) {
    console.log("tour chapters (title card at / product clear at / use ends at):");
    data.tour.chapters.forEach((c) => console.log(`  ${String(c.n).padStart(2)}  ${c.at.toFixed(2).padStart(7)}  ${c.use.toFixed(2).padStart(7)}  ${c.end.toFixed(2).padStart(7)}  ${c.title}`));
    console.log(`tour ends at ${data.tour.end.toFixed(2)} s`);
  }
  // The ending: clocks and the end card run to data-duration on purpose, so the timeline's own
  // length always matches it. Judge the ending from the last thing that happens instead: the last
  // typed piece, click or transition (the end card logs its start; its lines and hold take about 3.5 s more).
  if (data.duration !== null && data.timeline !== null && !data.events.length && data.timeline > data.duration + 0.05) {
    console.log(`DURATION the timeline runs ${data.timeline.toFixed(2)} s but data-duration is ${data.duration} s: the end is cut`);
  }
  if (data.duration !== null && data.events.length) {
    const last = data.events[data.events.length - 1].t;
    const aim = Math.ceil((last + 3.5) * 10) / 10;
    if (data.timeline !== null && data.timeline > data.duration + 0.05) console.log(`DURATION the timeline runs ${data.timeline.toFixed(2)} s but data-duration is ${data.duration} s: raise data-duration to ${aim}`);
    else if (data.duration < last + 2.5) console.log(`DURATION the last event is at ${last.toFixed(2)} s but data-duration is ${data.duration} s: the end is cut; set data-duration to about ${aim}`);
    else if (data.duration > last + 7) console.log(`DURATION the last event is at ${last.toFixed(2)} s, ${(data.duration - last).toFixed(1)} s before data-duration (${data.duration} s): the video ends on a long still; set it to about ${aim}`);
    else console.log(`duration: data-duration ${data.duration} s, last event at ${last.toFixed(2)} s (about ${aim} s is right)`);
  }
  Object.entries(data.missing || {}).forEach(([fam, chars]) =>
    console.log(`GLYPHS ${fam} has no glyph for ${chars.join(", ")}: a fallback font draws them. Use the product's icon or a word instead (⌘ → "Cmd", → → an arrow icon), or embed a font subset that has them`));
  if (out) {
    fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
    fs.writeFileSync(out, JSON.stringify(data, null, 1));
    const kinds = {};
    data.events.forEach((e) => { kinds[e.kind] = (kinds[e.kind] || 0) + 1; });
    console.log(`events: ${data.events.length} (${Object.entries(kinds).map(([k, v]) => `${k} ${v}`).join(", ")}); duration ${data.duration} s -> ${out}`);
  }
  notes.forEach((n) => console.log("NOTE " + n));
  if (strict && short) process.exit(1);
})().catch((e) => { console.error("FAILED:", e.message); process.exit(1); });
