# The house look, and its kit

The look this owner grew up with, ready made: statements typed on a living canvas, the product rebuilt
in its own theme inside its frame, the camera pushing in on what matters, the bare logo as the hinge.
Take all of it when they ask for "the usual", a full demo, or every feature. Take one part of it (the
rebuilt screens, the sweep, the cursor) into any other film.

| Starter | Shows |
|---|---|
| `brag.sh new "$OUT" tour` | the hook condensing into the logo, which opens into the product; chapters with a title card, a dialog, a typed field, counters, a side sheet; a recap; an end card |
| `brag.sh new "$OUT" compare` | the problem as a statement; the old screen with its friction; the change named; a divider sweeping from before to after; the new behaviour in use; the close with the PR number |

Both are complete films about invented products. Replace the product with the real one, keep what serves
your film, delete the rest. They place their fonts by hand: run `b fonts`, then set `--lt-font` and `--tk-font`.

## Two stories it was built for

**A tour of everything.** Hook (two or three statements) → the logo opens into the product → a chapter
per feature, in the order a user meets them → a recap tile for each → the end card. The menu file is the
coverage list: every item on it is on screen somewhere, small related pages grouped in one chapter. Let one
real job run through the chapters (add the thing, watch it work, act on the result), so the numbers grow
believably. Each title names the page and what it gives you, with the page's own name as the lit word:
"{Assets} lists every domain we found". Each chapter shows a result, not only a screen: the row that
arrives, the status that flips. Twenty chapters make three to four minutes.

**Before and after.** The problem in its sufferer's words → the old screen with its friction, held a beat
longer than is comfortable → the change, named → the same frame, a divider sweeping across → the new way in
use → what got better, counted → the number and state of the pull request. Build the two screens as
versions of one, laid over each other, from the code as it was and as it is, so the only thing that moves is
the change. Every place the change touched gets its turn.

## Rebuilding a product

- Lay a web app out at its real size, 1280×720, inside `.lu-browser` (`.lu-window`, `.lu-laptop`, `.lu-phone`
  for others; `.lu-light` for a light one). The camera's base zoom shows it whole; push-ins of 1.5–2.0 make
  its 13 px text readable.
- Its own tokens as hex on `.tk-app`: `--tk-bg --tk-surface --tk-sunken --tk-border --tk-ink --tk-soft --tk-muted
  --tk-brand --tk-brand-soft --tk-brand-ink`. `tour.css` has the shell, headers, buttons, inputs, cards, tables,
  badges, tabs, dialogs, sheets and popovers; restyle them until it is the product and not the kit.
- Pages as small template functions, built at the start of `build()`. Real copy, real data in every cell.
- Two states of one spot: `ui.stack(a, b, idA, idB)`, swapped with `LaunchUI.swap`. Something that appears
  in a list: start what's below it shifted up by its height, and slide it down.
- Call `LaunchUI.ellipsis(view)` first, for the labels the product cuts with "…".

## The tour kit

```js
const T = LaunchTour.create(tl, { view, scene: appScene, titles: titleStage, frame: { x: 320, y: 150, w: 1280, h: 760 },
  total: 21, url: urlEl, backdrop: ovlEl, under: [sidebar, topbar, main] });
T.opening(hook.end - 0.45, hook.end + 0.6); T.go(firstPage, 0); T.nav(navBar, firstItem, 0); T.t = hook.end + 0.4;
T.chapter(["{Assets} lists every domain,", "IP, website and certificate found"], (u) => {   // u: the product is clear
  T.cursor([{ t: u, at: [900, 520] }, { t: u + 0.5, at: tab, click: true }]);
  T.cam(u, table, 1.7); T.home(u + 3.2);
  T.count(totalEl, 126, u - 0.4, 1.0); T.fill(barEl, 79, u + 0.6);
  return u + 3.8;                                                                            // when this chapter ends
}, { prep: (p) => { T.go(pgAssets, p); T.nav(navBar, navAssets, p); T.url(p, "app.example/assets"); } });
const end = T.finish();
```

| Call | Does |
|---|---|
| `chapter(lines, body, { prep, read, dim, blur, size, count })` | a title card over the veiled product, then `body(u)`. Use `u` inside every closure, never a variable a later chapter changes |
| `go(page, t)` · `nav(bar, item, t)` · `url(t, text)` | the page, the sidebar's highlight, the address |
| `cam(t, el or [x, y], zoom, dur)` · `home(t)` · `at(el)` | the camera, kept inside the frame |
| `cursor([{ t, at, click, hide }])` · `type(valEl, phEl, text, at, cps)` | the pointer; a field being typed into |
| `count(el, to, at, dur, fmt)` · `fill(el, pct, at)` · `draw(fn)` | numbers, bars, anything else on the clock |
| `modal(el, t0, t1)` · `pop(…)` · `sheet(…)`, with `{ under }` | dialogs, popovers, side sheets over the page |
| `LaunchTour.compare(tl, { at, before, after, dur, split, hold, labelTop })` | the sweep; `split: 0.5` with `hold` keeps both halves |

Around it: `LaunchText.theme({ bg, ink, accent, palette, backdrop, mark: { svg, color, name } })`,
`LaunchText.backdrop(tl, world)`, `LaunchText.endcard(tl, stage, { at, tagline, cta, url, note, hold })`,
`LaunchMotion.focus / open / reveal / warp / cut / morph / veil / camera` between scenes, and
`LaunchUI.show / hide / pop / swap / fromTo / select / tap / count / keys / ellipsis` inside the product. Each
file's header documents every option.

## Its choices

- **Backdrop:** `slats` (glossy bars drifting at depth; dark products), `aurora` (soft glows; light ones),
  `grid` (a floor gliding to a horizon; infrastructure), `flat`. `{ kind, intensity, speed, seed, colors }`.
- **The logo** comes into focus bare, no tile, and makes its natural move once: a shield's outline draws, a
  radar sweeps, a check ticks. Animate the `glyph` a statement or end card returns, from its `markAt`.
- **Between scenes:** a one-frame cut from statement to statement; the logo opening into the product, once;
  the veil into each chapter; a focus pull into the recap. No hard cuts inside the product.
- **Pace:** a title card 0.3 s a word, a feature in use 3–8 s with one push-in, the recap 4–6 s, the end card 3–4.
- **"Like a keynote":** slower camera, `flicker: 0`, longer holds. **"Cinematic":** dark, bigger words, booms.
  **"Playful":** a brighter palette, a major key. **"For the sprint review":** plain words, the PR number, quiet music.
