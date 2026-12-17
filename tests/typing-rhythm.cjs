#!/usr/bin/env node
/* The rhythm of the typed words, printed: every piece the engine types for a few statements, with its
 * time. run-tests.sh compares the hash of this with the one in typing.sha256, so a change to the
 * engine that moves a single key is noticed. Runs inside the brag-tools image.
 *
 *   node tests/typing-rhythm.cjs <skill folder>
 */
"use strict";
const fs = require("fs"), path = require("path"), { execSync } = require("child_process");
const puppeteer = require(path.join(execSync("npm root -g").toString().trim(), "hyperframes/node_modules/puppeteer-core"));
const skill = path.resolve(process.argv[2]);
(async () => {
  const browser = await puppeteer.launch({ executablePath: process.env.PRODUCER_HEADLESS_SHELL_PATH, args: ["--no-sandbox"] });
  const page = await browser.newPage();
  await page.setViewport({ width: 1920, height: 1080 });
  await page.setContent(`<style>${fs.readFileSync(skill + "/assets/launch/launch.css", "utf8")}</style>
    <div data-composition-id="main" data-start="0" data-duration="30" data-width="1920" data-height="1080" style="position:relative;width:1920px;height:1080px"><div id="s" class="lt-stage"></div></div>`);
  await page.addScriptTag({ path: "/opt/brag/vendor/gsap.min.js" });
  await page.addScriptTag({ path: skill + "/assets/launch/launch-text.js" });
  const rows = await page.evaluate(() => {
    const L = window.LaunchText, tl = gsap.timeline({ paused: true }), s = document.getElementById("s");
    L.theme({ bg: "#101014", ink: "#ffffff", accent: "#ffb02e", mark: { orb: true } });
    const a = L.statement(tl, s, { at: 0.5, lines: ["Understanding every pull", "request in {seconds}"] });
    const b = L.statement(tl, s, { at: a.end, lines: ["Ask it {anything} you like"] });
    const c = L.statement(tl, s, { at: b.end, lines: ["Export to {slot}"], slot: ["csv", "pdf", "json"] });
    const d = L.statement(tl, s, { at: c.end, lines: ["Wait for it and then go on"], think: { after: 3, dur: 0.9 } });
    const out = L.events.map((e) => e.t.toFixed(3) + " " + e.kind);
    [a, b, c, d].forEach((x) => out.push([x.at, x.built, x.exitAt, x.end].map((v) => v.toFixed(3)).join(" ")));
    tl.totalTime(1.5, false);   // the lit word's colour while it flickers, and the words on screen
    const lit = s.querySelector(".lt-key");
    out.push(s.querySelector(".lt-block").textContent + " | " + (lit ? getComputedStyle(lit).color : "-"));
    return out;
  });
  console.log(rows.join("\n"));
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
