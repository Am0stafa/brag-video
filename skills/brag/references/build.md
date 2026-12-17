# Build

`brag.sh new "$OUT"` makes `composition/index.html`: a page with a root element (its length is
`data-duration`, set it by hand), a sound block that `b sound` fills, and one `Film()` call. Write the
film there. `assets/launch/film.js` opens with the whole list of what it gives you; this page has what
that list can't say, so the engine's own source needn't be read.

```js
Film({ bg: "#f3ead9", ink: "#1d2a24", accent: "#b23a12", palette: ["#b23a12", "#1d6b4f", "#7a3b8f"], bpm: 112 }, async (film) => {
  const run = await film.json("assets/run.json");              // real data, kept as a file
  const c = film.canvas("world");                              // cleared before every frame
  const a = film.say({ at: 0.3, lines: ["The first line,", "with one {lit} word."], size: 104, left: 110, top: 90, hold: 1.5 });
  const b = film.say({ at: a.end, lines: ["The {next} one."], size: 104, left: 110, top: 90, exit: "none" });
  film.draw((t) => {                                           // everything from t, every time
    const k = Film.at(t, a.end, a.end + 1.2, "inOut");
    …
  });
  film.cue("lands", a.end);                                    // a moment for tools/sound.json
});
```

DOM and SVG work as well as canvas: tween them on `film.tl` (GSAP), or set their styles inside
`film.draw`. Canvas for many things, DOM for type and the product's own screens. Code can live in more
files beside `index.html`, the `Film()` call included; load them with `<script src>`.

Already there, so don't write them again: `Film.keys` (values through keyframes), `Film.spring`, `Film.lens`
(a camera that flies from one line to all of a flat world and back, over a canvas or a page), `Film.eye` (a camera in space),
`Film.grain` and `Film.glow` (paper, light), `Film.rand` and `Film.noise`, `film.cursor` (a mouse that clicks).

## The typed words

`film.say({ at, lines, size, … })` returns `{ built, exitAt, end }` and, when placed, the finished words'
`left, top, width, height`.

- `{word}` is the lit word: at most one a statement, the thing the statement is about. `{slot}` with
  `slot: ["csv", "pdf", "json"]` cycles through candidates and keeps the last.
- **Where:** `left` (or `right`, or `center`) and `top` (or `bottom`, or `middle`) in px say where the
  finished words sit. They start towards the middle of that place and glide into it as they grow, which is
  the style. Give every statement the same `left` and they share an edge. While it grows a line gets past
  its finished right edge, by `reach` px (often the width of a word): leave that room before a picture beside
  it. `box: [x, y, w, h]` instead keeps them in the middle of an area. `into: element` puts them inside
  something of yours, a sign or a tilted screen. They sit on layer 10 (`z` changes it); a canvas of yours with
  a higher `z-index` passes over them.
- **How long:** `hold` (seconds once whole, default 1.4) or `until` (a moment). `exit`: `cut` (default), `none`
  (stays to the end, or until the next in the same `box`), `dim`, `slide`, `blur`, `mark` (condenses into the
  logo, with `mark: { svg }` given to `Film()`).
- **Colours** are fitted to the `bg` given to `Film()`: give it the colour that is really behind the words.
  Over another ground, `theme: { bg, ink, accent, palette, backdrop: "flat" }` on that statement.
- **How fast:** a word lands every 0.14 s and the lit word's letters every 0.07 s, so four words take about
  0.8 s and seven 1.3. Then they are read: four words want about 2 s on screen in all, seven about 2.5. Write
  the words first and hang the picture on their times (`a.built`, `a.end`). The lit word settles on its colour a
  second after it starts. Lines are 1.3 of the size apart. One line too wide for the frame is broken into
  more; give your own `lines` where the meaning breaks.
- `data-read` on the element holding any other text a viewer must read, and `look` times it too. Text drawn
  on a canvas can't be timed: count 0.3 s a word yourself.

Short lines, two to seven words, two or three lines at most, broken where the meaning breaks. Sentence
case. Punctuation goes right after a lit word: `"{four}."`. Anything that matters is 28 px or more at
1920 wide, because most people will watch this on a phone.

## Every frame from its time

Frames are drawn in any order, by several browsers at once. `look` proves the order doesn't matter.

- Compute positions from `t`; don't add to last frame's. Run a simulation once, before the first
  frame, into arrays, and look up `t`.
- No `Math.random()` or dates (`Film.rand(i)`), no `requestAnimationFrame`, timers or CSS animations.
- Load files before drawing (`await film.image`, `film.json`). A closure reads times from a `const`.
- On GSAP: a second `fromTo` on the same element needs `immediateRender: false`.

## What it costs to draw

There is no graphics card in the container; everything is drawn by the processor, at about 30 frames
a second for the whole machine. A blur, a mask or a blend over the full frame adds a third to a frame
and a few are fine. What slows a film down is your own code: keep `film.draw` under 20 ms.

- 80,000 dots: 5 ms written into an `ImageData`, 30 ms as `fillRect`. Thousands of the same shape:
  draw it once on an `OffscreenCanvas`, then `drawImage`. Compute layouts once, outside `draw`.
- Text that doesn't change belongs on an offscreen canvas or in the DOM, not in `fillText` each frame.
- A fine regular pattern (a grid, dots, thin stripes) shimmers while it changes size. Draw a copy at a
  quarter of the size and show that during the move, the sharp one at rest. The small pictures of `look`
  make blobs of such a pattern too: judge it with `--full`.
- three.js: `b add three`, then inside `Film()`'s function `const THREE = await import("./assets/vendor/three/build/three.module.js")`,
  a renderer with `preserveDrawingBuffer: true`, and `renderer.render()` in `film.draw`. A light scene at
  1080p is fine; shadows and post-processing are slow. `--also "examples/jsm/…"` fetches extras.
- `Film.eye` gives a camera for thousands of points or boxes on a plain canvas, without three.js.

## Change many things at once

`b edit` makes any number of exact replacements in one go, and writes nothing if one isn't found. Put the
look in the same command:

```bash
"$OUT/b" edit composition/index.html <<'EOF' && "$OUT/b" look 3.2 8 4-6
<<<<
the old text, exactly
====
the new text
>>>>
EOF
```

## Pictures of the real thing

```bash
"$OUT/b" shot https://their-site.example --size 1440x900 --dark        # into composition/assets/shots/, at twice the sharpness
"$OUT/b" shot source/website --selector ".hero" --boxes "h1, .btn"     # a folder of HTML; and where its parts are
"$OUT/b" shot http://localhost:5173/settings --click ".tab-2"          # a dev server on this machine
```

A picture is enough for a screen that is only seen. Anything that moves, or is pushed in on, is rebuilt.

## The renderer's house rules

- Fonts come from files: `b fonts "Family:400,700"` (it rewrites everything between its two marks) or the
  project's own, with an `@font-face` rule in the page. Name the family in `--lt-font` for the typed words,
  and `--lt-weight` for a weight other than 600. They hold latin letters only: write "Cmd K" and draw
  arrows, or add a `--subset`. Other axes in Google's form: `"Special Gothic:wdth,wght@75..125,400..700"`. A
  computer's own system font isn't yours to copy into the film's folder; Inter is close to Apple's.
- Colours given to `Film()` are hex. `b run python3 /skill/scripts/css_colors.py --file tokens.css` turns
  `oklch()` and `hsl()` tokens into hex.
- Logos and icons: the exact SVG from the project, or `curl` it from its icon set; paste the path in.
- A clip of the user's (`<video>` with `data-start` and `data-duration`) plays in the render.
- What `check` is meant to leave alone, say on the element around it: `data-layout-ignore` for a part that is
  blurred, dimmed or covered on purpose (contrast included, so judge that part by eye), or that sits over text;
  `data-layout-allow-overflow` for one a camera moves out of the frame. Text that overlaps text on purpose
  needs `data-layout-allow-overlap` on each piece of text itself.

## More tools

In `/skill/scripts`, run with `b run`; each says what it does at its top. `make_sfx.py` (a sound the library
lacks), `clean_sound.py` (a recording, cleaned), `compact_audio_data.py` (a track's loudness over time, for a
picture that follows the music), `analyze_music_cues.py` (the beats of the user's own track), `css_colors.py`,
`verify_rig.py` (a logo picture cut into moving parts), `scan_text.py` (find given words in the film, when asked
to make sure something isn't in it).

## When look or check complains

| It says | It means | Do |
|---|---|---|
| `SHORT by 0.4 s` | gone before it can be read | a longer `hold`, an earlier start, fewer words |
| `NEVER WHOLE` | part of it never shows; it says which, and why | more room, a smaller `size`, more opacity |
| `runs 40 px out of the frame` | typed words pass the edge while they grow | more room on the right, a smaller `size` |
| `ERROR … film.draw failed at 12.30 s` | the code threw there, and that frame has a hole in it | fix it; `film` won't render until it's gone |
| `ORDER` | a frame depends on the one drawn before it | "Every frame from its time", above |
| `FLASHES` | more than three big swings of light in a second, in the place it names | hold each state four frames, bring the two colours closer, shrink the area |
| `effects … louder`, `nobody will hear it` | a sound drowns the rest, or is drowned | its `volume` |
| `still` | nothing moved for that long | cut it, or make something happen |
| `empty` at the start | people see an empty picture before they press play | open on something, or `film --poster 2.5`: that moment becomes the first frame, for a thirtieth of a second, so pick one that looks like the opening |
| `glyphs` | a letter the font doesn't have | another word, an icon, or `--subset` |
| `contrast_aa_failure` | words on a picture they don't read against | move them, or quieten what's behind |
| `content_overlap`, `text_occluded` | two texts, or something over a text | move one; on purpose: the attributes above |
| `clipped_text`, "escapes its container" | text past its box | a bigger box; on purpose: `data-layout-allow-overflow` |
| `http_error`, `missing file` | a path that isn't there | paths are relative to `composition/` |
| "never registered" | the script stopped before the end | the `note` lines above it have the error |

Warnings don't stop `film`; errors do.
