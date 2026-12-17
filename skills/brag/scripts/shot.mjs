#!/usr/bin/env node
/* Photograph a page: the project's own site, its docs, a screen of its app.
 *
 * Runs inside the brag-tools image (`b shot`), in the film's folder.
 *
 *   b shot https://example.com                         the first screen, 1440×900 at twice the sharpness
 *   b shot source/website                              a folder of plain HTML in the film's folder, served here
 *   b shot http://localhost:5173/settings --dark       a dev server running on this machine
 *
 *   --size 1280x800     the window            --scale 2       pixels for each pixel of the page
 *   --selector ".hero"  only that element     --full-page     the whole length of it
 *   --scroll 600        scrolled down first   --click ".tab"  clicked first (repeatable, in order)
 *   --wait 1500         ms to settle          --css "…"       rules of yours, added before the picture
 *   --dark, --light     the colour scheme     --boxes ".a, .b"  also print where these elements are
 *   --out name.png      in composition/assets/shots/ (default: the page's name)
 *
 * The picture is the page as it is. To move its parts, rebuild them; to show it, use this.
 */
import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import { createRequire } from "node:module";
import { execSync } from "node:child_process";

const root = path.join(execSync("npm root -g").toString().trim(), "hyperframes");
const puppeteer = createRequire(path.join(root, "package.json"))("puppeteer-core");
const opt = { size: "1440x900", scale: "2", wait: "600", click: [] }, rest = [];
const flags = new Set(["dark", "light", "full-page"]);
for (let i = 2; i < process.argv.length; i++) {
  const a = process.argv[i];
  if (!a.startsWith("--")) { rest.push(a); continue; }
  const k = a.slice(2);
  if (flags.has(k)) opt[k] = true;
  else if (k === "click") opt.click.push(process.argv[++i]);
  else if (["size", "scale", "wait", "selector", "scroll", "css", "boxes", "out"].includes(k)) opt[k] = process.argv[++i];
  else { console.error(`brag: shot has no option ${a}`); process.exit(2); }
}
const where = rest[0];
if (!where) { console.error("brag: shot needs a page: b shot https://example.com, or a folder of HTML in the film's folder"); process.exit(2); }

const MIME = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".json": "application/json",
  ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp", ".gif": "image/gif",
  ".woff2": "font/woff2", ".woff": "font/woff", ".ttf": "font/ttf", ".ico": "image/x-icon" };
let server = null, url = where;
if (!/^https?:\/\//.test(where)) {
  const file = path.resolve(where);
  if (!fs.existsSync(file)) { console.error(`brag: no ${where} in the film's folder (and it isn't a web address)`); process.exit(1); }
  const dir = fs.statSync(file).isDirectory() ? file : path.dirname(file);
  server = await new Promise((ok) => {
    const s = http.createServer((q, r) => {
      let p = path.join(dir, path.normalize(decodeURIComponent(q.url.split("?")[0])));
      if (p.startsWith(dir) && fs.existsSync(p) && fs.statSync(p).isDirectory()) p = path.join(p, "index.html");
      fs.readFile(p.startsWith(dir) ? p : "", (e, b) => { r.writeHead(e ? 404 : 200, { "content-type": MIME[path.extname(p).toLowerCase()] || "application/octet-stream" }); r.end(e ? "" : b); });
    }).listen(0, "127.0.0.1", () => ok(s));
  });
  url = `http://127.0.0.1:${server.address().port}/` + (dir === file ? "" : path.basename(file));
} else url = where.replace(/^(https?:\/\/)(localhost|127\.0\.0\.1)(?=[:/]|$)/, "$1host.docker.internal");   // this machine, seen from a container

const [w, h] = opt.size.split("x").map(Number);
const browser = await puppeteer.launch({ executablePath: process.env.PUPPETEER_EXECUTABLE_PATH, headless: true,
  args: ["--no-sandbox", "--disable-dev-shm-usage", "--font-render-hinting=none", "--force-color-profile=srgb", "--hide-scrollbars",
    "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
let code = 0;
try {
  const page = await browser.newPage();
  await page.setViewport({ width: w, height: h, deviceScaleFactor: Number(opt.scale) });
  if (opt.dark || opt.light) await page.emulateMediaFeatures([{ name: "prefers-color-scheme", value: opt.dark ? "dark" : "light" }]);
  const res = await page.goto(url, { waitUntil: "networkidle2", timeout: 45000 });
  if (res && res.status() >= 400) throw new Error(`${where} answered ${res.status()}`);
  if (opt.css) await page.addStyleTag({ content: opt.css });
  for (const s of opt.click) { await page.click(s); await new Promise((r) => setTimeout(r, 400)); }
  if (opt.scroll) await page.evaluate((y) => window.scrollTo(0, y), Number(opt.scroll));
  await page.evaluate(() => document.fonts.ready);
  await new Promise((r) => setTimeout(r, Number(opt.wait)));
  const name = opt.out || (where.replace(/^https?:\/\//, "").replace(/[^a-zA-Z0-9]+/g, "-").replace(/^-|-$/g, "").toLowerCase() || "page") + ".png";
  const file = path.join("composition/assets/shots", path.basename(name).replace(/(\.png)?$/, ".png"));
  fs.mkdirSync(path.dirname(file), { recursive: true });
  let target = page;
  if (opt.selector) { target = await page.$(opt.selector); if (!target) throw new Error(`nothing on the page matches ${opt.selector}`); }
  await target.screenshot({ path: file, ...(opt["full-page"] && !opt.selector ? { fullPage: true } : {}) });
  const b = fs.readFileSync(file);
  console.log(`shot      ${file}  ${b.readUInt32BE(16)}×${b.readUInt32BE(20)}, "${(await page.title()).slice(0, 80)}"`);
  if (opt.boxes) {
    const found = await page.evaluate((sel) => Array.from(document.querySelectorAll(sel), (e) => {
      const r = e.getBoundingClientRect();
      return [e.tagName.toLowerCase() + (e.id ? "#" + e.id : e.classList[0] ? "." + e.classList[0] : ""), [r.x, r.y, r.width, r.height].map((v) => Math.round(v)).join(", "), (e.innerText || "").trim().replace(/\s+/g, " ").slice(0, 60)];
    }), opt.boxes);
    found.slice(0, 40).forEach(([n, r, t]) => console.log(`          ${n.padEnd(22)} x, y, w, h: ${r.padEnd(20)} ${t}`));
  }
} catch (e) { console.error("brag: " + e.message); code = 1; }
await browser.close();
if (server) server.close();
process.exit(code);
