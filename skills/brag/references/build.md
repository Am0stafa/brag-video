# Build: from a starter, with the tour kit

The engine in `assets/launch/` does the typing, the transitions, the camera and the product-screen
animation; the tour kit (`launch-tour.js`, `tour.css`) does the parts every tour needs and that
runs used to write by hand: chapters, page switches, camera clamping, the cursor, typed fields,
dialogs and sheets, and the before/after sweep. Start from a starter and change it; don't write a
composition from scratch.

| Starter | Path | Shows |
|---|---|---|
| `tour.html` | product brag | one world; the hook opening into a browser; chapters with a dialog and a typed field, counters and bars, a side sheet and a status swap; recap; end card |
| `compare.html` | PR brag | the problem as a statement; the old screen with its friction; a title card; the compare sweep; the new behaviour in use; the close with the PR number |

Copy the composition, the engine and the starter as in setup.md, "Create the composition", then
paste the fonts' `@font-face` rules into its `<style>` and set `--lt-font` and `--tk-font` to them.

## Rebuild the product

- **Its real size, scaled by the camera.** Lay a web app out at 1280×720 inside the frame
  (`.lu-browser` with `.lu-bar` and `.lu-body`; `.lu-window`, `.lu-laptop` and `.lu-phone` for other
  products; add `.lu-light` for a light one). The starters put the browser at 1280×760 at (320,150)
  in a 1920×1080 view; the camera's base zoom shows it whole with a margin of backdrop, and push-ins
  of 1.5–2.0 make the product's 13–14 px text read at 20–28 px.
- **Its own tokens** on `.tk-app` (`--tk-bg`, `--tk-surface`, `--tk-sunken`, `--tk-border`,
  `--tk-ink`, `--tk-soft`, `--tk-muted`, `--tk-brand`, `--tk-brand-soft`, `--tk-brand-ink`), as hex.
  `tour.css` gives the shell (`.tk-sidebar`, `.tk-topbar`, `.tk-main`, `.tk-page`), headers, buttons,
  inputs, cards, KPIs, tables, badges, tabs, switches, checkboxes, dialogs, sheets and popovers.
  Restyle freely so it looks like the product, not like the kit.
- **Pages as small template functions** in the script (`pgAssets()`, `pgFindings()`), built into
  the app at the start of `build()`. A 25-page product stays readable this way, and the builders
  `LaunchTour.ui.table`, `badge` and `stack` cover the common shapes.
- **Its real copy:** page titles, buttons, column names, empty states and the sidebar's labels, as
  the code writes them. The plan's data sheet in every cell: real data unless sample data was asked for.
- **Two states of one spot** (a status that flips, "Export" → "Exporting…", a checkbox): build both
  with `ui.stack(a, b, idA, idB)` and swap them with `LaunchUI.swap`. An overlay absolutely placed
  without a positioned parent lands in the wrong place.
- **Something that appears inside a list** (a new row, an expanded panel) takes its space while
  hidden: start the content below it shifted up by its height and slide it down as it appears
  (`U.fromTo(tl, rest, { y: -h }, { y: 0, … }, t)`).
- **Labels the product cuts with "…"**: call `LaunchUI.ellipsis(view)` first in `build()`, before
  anything is measured.

## The tour kit

```js
const T = LaunchTour.create(tl, { view, scene: appScene, titles: titleStage,
  frame: { x: 320, y: 150, w: 1280, h: 760 },     // the product's frame in view px (for the camera)
  total: 21,                                       // chapter count for the counters (0: none)
  url: urlEl, backdrop: ovlEl,                     // the address bar text; the dialogs' dim layer
  under: [sidebar, topbar, main] });               // what a dialog covers (left out of the audit)
T.opening(hook.end - 0.45, hook.end + 0.6);        // the product grows out of the logo
T.go(firstPage, 0); T.nav(navBar, firstItem, 0); T.url(0, "app.example/dashboard");
T.t = hook.end + 0.4;
T.chapter(["{Assets} lists every domain,", "IP, website and certificate found"], (u) => {
  T.cursor([{ t: u, at: [900, 520] }, { t: u + 0.5, at: tab, click: true }]);
  T.cam(u, table, 1.7); T.home(u + 3.2);
  T.count(totalEl, 126, u - 0.4, 1.0); T.fill(barEl, 79, u + 0.6);
  return u + 3.8;                                   // when this chapter's use ends
}, { prep: (p) => { T.go(pgAssets, p); T.nav(navBar, navAssets, p); T.url(p, "app.example/assets"); } });
const end = T.finish();                            // camera, cursor, highlights, clock
```

| Call | Does |
|---|---|
| `chapter(lines, body, {prep, read, dim, blur, size, count})` | a title card at `T.t`, then `body(u, n)` with `u` the moment the product is clear; returns via `T.t` = body's return. `prep(p)` runs while veiled: switch pages there. **Use `u` from the parameter** inside every closure: a variable reassigned by a later chapter left a whole dashboard's charts empty in a real render |
| `go(page, t)` · `nav(bar, item, t)` · `url(t, text)` | page switch (sequential, never a cross-fade) · sidebar highlight (one bar per list) · address bar |
| `cam(t, el or [x,y] or null, zoom, dur)` · `home(t, dur)` · `at(el)` | camera kept inside the frame, keys in order (it warns if one starts too early) · back to base · a point in view px |
| `cursor(keys)` | keys for this chapter's cursor (`{t, at, click, hide}`); it fades out after each `hide` and back in for the next move, and hides at the end |
| `type(valEl, phEl, text, at, cps, {mask, blurAt})` | a typed field with a caret and its key sounds |
| `count(el, to, at, dur, fmt)` · `fill(el, pct, at, dur, prop)` · `draw(fn)` | counters; bars (or `"dash"` for an SVG line with `pathLength="1"`); anything else on the one clock |
| `modal(el, t0, t1, {backdrop, under})` · `pop(el, t0, t1, {under})` · `sheet(el, t0, t1, {under})` | dialogs, popovers and side sheets above the page (`.tk-dialog`, `.tk-pop`, `.tk-sheet` carry the z-index), with what they cover left out of the audit |
| `LaunchTour.compare(tl, {at, before, after, dur, split, hold, labels, labelTop})` | the PR switch: a divider in the accent colour sweeps over one box, revealing `after` over `before`; `split: 0.5` + `hold` holds both halves; the Before / After labels sit near the bottom, or at `labelTop` (px) when the camera is pushed in |

## The engine, in one screen

- `LaunchText.theme({ bg, ink, accent, palette, backdrop, mark: { svg, color, name } })` — the
  statements' theme and the product's mark (its bare logo; `orb: true` when it has none).
- `LaunchText.music({ bpm })`, `LaunchText.backdrop(tl, world)` — the beat grid; one shared backdrop.
- `LaunchText.statement(tl, stage, { at, lines, hold | until, exit, markEnd, next, size, y, count,
  step, think, flicker, flickerAll, slot })` → `{ end, built, exitAt, glyph, markAt }`. Lines use
  `{word}` for the lit word and `{slot}` with `slot: [...]` for a cycling last word. `exit`: `cut`
  (default), `dim`, `slide`, `blur`, `none` (stays until the next on its stage), `mark` (condenses
  into the logo; `markEnd`: `hide`, `keep`, `lockup`, `open` + `next`, `fill`).
- `LaunchText.endcard(tl, stage, { at, tagline, cta, url, note, hold })` → `{ end, glyph, markAt }`;
  `LaunchText.mark(tl, stage, { at, x, y, keep })` for a logo moment anywhere.
- `LaunchMotion.focus / open / reveal / warp / cut / morph / veil / camera` — scene transitions; build
  them in time order. A scene can come back later.
- `LaunchUI.show / hide / pop / swap / fromTo / quiet / select / cursor / tap / point / clock /
  typed / count / keys / sample / wall / ellipsis` — product animation; each file's header
  documents every option.

## Lock the timing, then everything else

Run `launch_events.cjs` (setup.md) as soon as the statements and chapters exist, and after every
change to them. Fix every `SHORT` row (start earlier, `read` longer, or exit later), every
`DURATION` line (set `data-duration` to what it suggests), and every `GLYPHS` line (an icon or a
word instead). Only then compose the music, to the printed times.

## Seek-safe: the rules that matter

Hyperframes renders frames out of order in parallel workers, jumping to a time without callbacks.

- Anything that changes with time is drawn from the time alone on the one clock (`T.draw`,
  `T.count`, `T.type`, `LaunchUI.clock`), never from a callback that only runs inside its tween.
- Appearances go through the helpers (`show`, `hide`, `pop`, `swap`, `fromTo`), so each element's
  earliest animation sets its starting look.
- A later `fromTo` on the same element needs `immediateRender: false`.
- Closures read times from parameters or `const`s, never from a `let` that changes later.

## When check fails

| `check` says | Usually | Fix |
|---|---|---|
| `content_overlap` between two pages, or two states | a cross-fade | `T.go`, `LaunchUI.swap` |
| `text_occluded` / overlap under a dialog, popover or sheet | it covers the page on purpose | `T.modal / pop / sheet` with `under` (or `LaunchUI.quiet`) |
| table rows painted over a side sheet | rows are `z-index: 1`; the sheet had none | `.tk-sheet`, `.tk-pop`, `.tk-dialog` (z 20) |
| `content_overlap` on a label the product cuts with "…" | the audit measures the full text | `LaunchUI.ellipsis(view)` first |
| an element "escapes its container" | the camera moves it on purpose | `data-layout-allow-overflow` on the view |
| a deliberate overlay over text (a label, a badge on a screenshot), or the lines of a tightly set headline | intended layering | `data-layout-ignore` on the overlay, or `data-layout-allow-overlap` on each text element itself: it isn't inherited, so on the parent it does nothing |
| `contrast_aa_failure` under a title card | the veiled page | raise that card's `dim`, or ignore: it's a warning |
| `contrast_aa_failure` on a button | the brand colour with white text | darken the brand a step for buttons |
| `X2 is not a function` | a local variable named like a global helper | rename it |
| font "fetched from Google Fonts" or "without @font-face" | a family named but not embedded | embed it, or remove the name |
| "Timeline did not advance" | nothing animates yet | expected on the blank template |

## Edit in place

Keep one `composition/index.html` and edit it in place. `sfx_tags.py` rewrites only what sits
between `<!-- sfx:begin -->` and `<!-- sfx:end -->`, so it's safe to run again after any change.
