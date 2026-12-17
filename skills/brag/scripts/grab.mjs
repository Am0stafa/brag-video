#!/usr/bin/env node
/* Grab frames of a composition, many at once and as small as the job allows.
 *
 * Runs inside the brag-tools image; studio.py calls it. It opens the page the renderer would open
 * (Hyperframes' own bundle and runtime, the same Chrome in the same frame-by-frame mode), seeks it
 * the same way, and takes a JPEG of each moment. Two things make it fast: one browser per worker,
 * and drawing the page at the size that is asked for. A full-size frame costs about 130 ms here, a
 * half-size one about 45, so every frame of a 40-second film takes several seconds, not a minute.
 *
 *   node grab.mjs job.json
 *
 * The job:
 *   { "comp": "/work/composition", "out": "/tmp/look",
 *     "passes": [ { "name": "scan", "scale": 0.25, "times": [0, 0.033, …], "workers": 8 },
 *                 { "name": "film", "scale": 0.25, "duration": 40, "fps": 30, "budget": 9, "workers": 8 },
 *                 { "name": "back", "scale": 0.5, "times": [9, 3, 1], "ordered": true } ] }
 *
 * Frame i of a pass lands in <out>/<name>/<i, five digits>.jpg (.png with "format": "png"). The
 * moments are shared out in runs, so each browser moves forward through its part; "ordered" keeps
 * one browser on the whole list, exactly as given. A pass with a duration instead of times covers
 * the whole film: it times a few frames first, and takes every second or third one when all of
 * them would go over the budget (seconds). Prints one JSON line: the moments such a pass took, the
 * notes the page wrote to its console, and how long each pass was.
 */
import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import { createRequire } from "node:module";
import { execSync } from "node:child_process";

const root = path.join(execSync("npm root -g").toString().trim(), "hyperframes");
const puppeteer = createRequire(path.join(root, "package.json"))("puppeteer-core");
const job = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const notes = new Set();

const MIME = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css",
  ".json": "application/json", ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
  ".webp": "image/webp", ".gif": "image/gif", ".woff2": "font/woff2", ".woff": "font/woff", ".ttf": "font/ttf",
  ".otf": "font/otf", ".wav": "audio/wav", ".mp3": "audio/mpeg", ".ogg": "audio/ogg", ".mp4": "video/mp4",
  ".webm": "video/webm", ".wasm": "application/wasm", ".glb": "model/gltf-binary" };

async function bundle(comp) {
  const dist = path.join(root, "dist");
  const file = fs.readdirSync(dist).find((f) => /^compiler-.*\.js$/.test(f));
  const { bundleToSingleHtml } = await import(path.join(dist, file));
  return bundleToSingleHtml(comp);
}

function serve(comp, html) {
  return new Promise((done) => {
    const server = http.createServer((req, res) => {
      const name = decodeURIComponent(req.url.split("?")[0]);
      if (name === "/") { res.writeHead(200, { "content-type": "text/html" }); res.end(html); return; }
      const file = path.join(comp, path.normalize(name));
      if (!file.startsWith(comp)) { res.writeHead(403); res.end(); return; }
      fs.readFile(file, (err, body) => {
        if (err) { if (!name.endsWith("favicon.ico")) notes.add("missing file: " + name.slice(1)); res.writeHead(404); res.end(); return; }
        res.writeHead(200, { "content-type": MIME[path.extname(file).toLowerCase()] || "application/octet-stream" });
        res.end(body);
      });
    }).listen(0, "127.0.0.1", () => done(server));
  });
}

// the flags Hyperframes renders with, in software mode
const FLAGS = ["--no-sandbox", "--disable-setuid-sandbox", "--disable-dev-shm-usage", "--enable-webgl", "--ignore-gpu-blocklist",
  "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--font-render-hinting=none",
  "--force-color-profile=srgb", "--disable-background-timer-throttling", "--disable-backgrounding-occluded-windows",
  "--disable-renderer-backgrounding", "--disable-breakpad", "--disable-extensions", "--disable-sync", "--no-zygote",
  "--disable-component-update", "--disable-features=AudioServiceOutOfProcess,IsolateOrigins,site-per-process,Translate,BackForwardCache",
  "--autoplay-policy=no-user-gesture-required", "--disable-gpu-compositing", "--deterministic-mode",
  "--enable-begin-frame-control", "--disable-new-content-rendering-timeout", "--run-all-compositor-stages-before-draw",
  "--disable-threaded-animation", "--disable-threaded-scrolling", "--disable-checker-imaging",
  "--disable-image-animation-resync", "--enable-surface-synchronization"];

const wait = (ms) => new Promise((r) => setTimeout(r, ms));

async function open(url, W, H, scale) {
  const w = Math.round(W * scale), h = Math.round(H * scale);
  const browser = await puppeteer.launch({ executablePath: process.env.PRODUCER_HEADLESS_SHELL_PATH,
    args: FLAGS.concat(`--window-size=${w},${h}`), protocolTimeout: 120000 });
  const page = await browser.newPage();
  page.on("pageerror", (e) => notes.add("script error: " + e.message));
  page.on("console", (m) => { const k = m.type(); if (["warn", "warning", "error"].includes(k) && !/GL Driver Message|GroupMarkerNotSet|GPU stall|favicon/.test(m.text())) notes.add((k === "error" ? "error: " : "warning: ") + m.text().slice(0, 400)); });
  await page.setViewport({ width: w, height: h });
  const cdp = await page.createCDPSession();
  let tick = 1000;
  const frame = (screenshot) => cdp.send("HeadlessExperimental.beginFrame",
    Object.assign({ frameTimeTicks: (tick += 33.333), interval: 33.333 }, screenshot ? { screenshot } : {}));
  // in this mode nothing on the page moves unless a frame is asked for, loading included
  let pumping = true;
  const pump = (async () => { while (pumping) { await frame().catch(() => {}); await wait(8); } })();
  const started = Date.now();
  await page.goto(url, { waitUntil: "domcontentloaded", timeout: 60000 });
  let state = "";
  while (Date.now() - started < 60000) {
    state = await page.evaluate(() => {
      const t = window.__timelines;
      if (!t || !Object.keys(t).length) return "no timeline";
      // __renderReady comes once the runtime holds the timeline; a seek before that moves nothing
      if (!window.__renderReady || !window.__player || typeof window.__player.renderSeek !== "function") return "the runtime";
      if (document.fonts && document.fonts.status !== "loaded") return "fonts";
      if (!Array.from(document.images).every((i) => i.complete)) return "images";
      return "ready";
    });
    if (state === "ready") break;
    await wait(15);
  }
  if (state !== "ready") throw new Error(state === "no timeline"
    ? "the composition never registered window.__timelines[\"main\"] (the notes say why)" : "the page never got ready: " + state);
  // everything keeps its full-size layout; only the drawing is smaller. A font is otherwise fetched
  // when its first word shows, which would leave that word out of the frame that shows it first
  await page.evaluate(async (k) => {
    const s = document.documentElement.style;
    if (k !== 1) { s.transform = `scale(${k})`; s.transformOrigin = "0 0"; }
    await Promise.all(Array.from(document.fonts, (f) => f.load().catch(() => {})));
  }, scale);
  await wait(30);
  pumping = false;
  await pump;
  await frame();
  let last = null, young = 4;
  const shoot = async (t, shot) => {
    await page.evaluate(async (at) => {
      window.__player.renderSeek(Math.max(0, at));
      if (typeof window.__hfWaitForSeekCompletion === "function") await window.__hfWaitForSeekCompletion();
      const clips = Array.from(document.querySelectorAll("video")).filter((v) => v.seeking);
      if (clips.length) await Promise.all(clips.map((v) => new Promise((ok) => { v.addEventListener("seeked", ok, { once: true }); setTimeout(ok, 500); })));
    }, t);
    // A frame comes back without a picture when nothing on the page changed: the last one still holds. While
    // a page is catching up with its first heavy frames, the picture can be of the state before the seek, and
    // the next frame has the right one: so ask a young page twice, and keep the later picture.
    for (let ask = young > 0 ? 2 : 1; ask > 0; ask--) {
      const r = await frame(shot);
      if (r.screenshotData) last = Buffer.from(r.screenshotData, "base64");
    }
    if (young > 0) young--;
    return last;
  };
  await shoot(0.1, { format: "jpeg", quality: 20 });
  return { browser, shoot };
}

const html = await bundle(job.comp);
const size = (name, fallback) => +((html.match(new RegExp(`data-composition-id="[^"]*"[^>]*?${name}="(\\d+)"`)) || html.match(new RegExp(`${name}="(\\d+)"`)) || [])[1] || fallback);
const W = size("data-width", 1920), H = size("data-height", 1080);
const server = await serve(path.resolve(job.comp), html);
const url = `http://127.0.0.1:${server.address().port}/`;
const took = {}, seen = {};

async function pass(p) {
  const t0 = Date.now(), dir = path.join(job.out, p.name), ext = p.format === "png" ? "png" : "jpg";
  fs.mkdirSync(dir, { recursive: true });
  const shot = p.format === "png" ? { format: "png", optimizeForSpeed: true } : { format: "jpeg", quality: p.quality || 85, optimizeForSpeed: true };
  // a whole film: every frame of it, or every second or third one when that would take too long
  const whole = !p.times, all = whole ? Math.max(1, Math.floor(p.duration * p.fps)) : p.times.length;
  const workers = p.ordered ? 1 : Math.max(1, Math.min(p.workers || 1, all));
  const open1 = () => open(url, W, H, p.scale || 1);
  const tabs = await Promise.all(Array.from({ length: workers }, open1));
  try {
    if (whole) {
      const t1 = Date.now(), tries = 3;
      await Promise.all(tabs.map(async (tab, k) => {
        for (let i = 0; i < tries; i++) await tab.shoot(p.duration * (i + (k + 0.5) / workers) / tries, shot);
      }));
      const each = (Date.now() - t1) / 1000 / (tries * workers);   // seconds a frame, all browsers together
      let stride = 1;
      while (stride < 8 && (all / stride) * each > p.budget) stride++;
      p.times = Array.from({ length: Math.ceil(all / stride) }, (_, i) => (i * stride) / p.fps);
      seen[p.name] = p.times;
    }
    const n = p.times.length, run = p.ordered ? n : Math.max(1, Math.min(24, Math.ceil(n / workers)));
    let next = 0;
    await Promise.all(tabs.map(async (tab) => {
      while (next < n) {
        const from = next;
        next += run;
        for (let i = from; i < Math.min(n, from + run); i++) {
          fs.writeFileSync(path.join(dir, `${String(i).padStart(5, "0")}.${ext}`), await tab.shoot(p.times[i], shot));
        }
      }
    }));
  } finally { await Promise.all(tabs.map((tab) => tab.browser.close().catch(() => {}))); }
  took[p.name] = (Date.now() - t0) / 1000;
}

let failed = null;
try { await Promise.all(job.passes.map(pass)); } catch (e) { failed = e.message; }
server.close();
console.log(JSON.stringify({ width: W, height: H, took, times: seen, notes: [...notes], failed }));
process.exit(failed ? 1 : 0);
