# Style: a guide for your taste

This is how this user likes their videos to feel, and the choices you have. It is not a recipe:
pick what suits this product, write it down as a style card, and keep it consistent. Where nothing
here fits, use your judgement and say what you chose in the delivery message.

## What this user likes (the defaults)

- **Typed statements** on a living canvas: big words that stream in like a model's answer (first
  word in token-sized pieces, then whole words 4–5 frames apart, no fades), the block gliding to
  stay centred, **one lit word** typed letter by letter and flickering through a few colours before
  it settles on the brand colour.
- **A deep "key" sound on every typed piece**, and **music** under the whole video. The typing and its
  sound are a rule (SKILL.md, rule 0); everything else here is yours to vary.
- **The product rebuilt in its own look**, in its context (a browser for a web app, a window for a
  desktop app, a phone for a mobile one), floating over the backdrop, with the camera pushing in on
  what matters and pulling back.
- **Title cards** for each chapter: the product blurs and dims, a small counter ("05 / 21") and one
  statement type over it, then the product clears and does the thing.
- **The logo as the signature:** the hook condenses into the bare logo (no tile), which comes into
  focus with a glow and opens into the product like an app; the video ends on an end card or the
  logo beside the name.
- **No hard cuts inside the product:** camera moves, veils, morphs and focus pulls carry every
  change. One-frame resets between statements are the typing's rhythm.

## The style card (write it in the plan)

```
Theme        the product's own: dark #0a0f12 / ink #e8eff2 / accent #3b82f6 (from tokens.css)
Backdrop     slats, intensity 1, one world under every scene
Lit word     the page's own name; flicker palette = the product's chart colours
Type         Inter 600, statements 118 px, title cards 78 px, counter on
Frame        browser, 1280×720 app at base zoom 1.28, push-ins 1.5–1.9
Camera       calm: 0.6 s glides, one push-in per chapter
Transitions  hook → logo → open; focus pull into the recap and the end card
Logo motion  the shield's outline draws on, then a shine runs round it
Music        pulse, A minor, 120 BPM; drop on the product's reveal; break under Dark Web; lift for the recap
Sound        deep key on typing; soft UI clicks; keypress taps in fields; no select ticks during titles
```

## Menus

**Theme.** The statements use the product's own theme: its background, text and brand colour
(dark products on their dark background, light ones on their light one). Switch theme only at a
transition, and at most once (a dark "trust" scene inside a light product, say). Product screens
always show the product as it is.

**Backdrop** (`LaunchText.theme({ backdrop })`, or one shared `LaunchText.backdrop(tl, world)`):

| Backdrop | Feels like | Good for |
|---|---|---|
| `slats` | glossy diagonal bars drifting at depth, a pool of light wandering | dark products; security, developer, data tools |
| `aurora` | soft glows of the brand colour and its neighbours, breathing | light products; consumer, finance, health, design |
| `grid` | a floor grid gliding toward the viewer under a horizon glow | platforms, infrastructure, anything "network" |
| `flat` | the plain canvas | only when asked |

Tune it: `{ kind, intensity (0–1.6), speed, seed, angle, colors, pulse }`. It lifts a little on each
bar's downbeat once the engine knows the music (`LaunchText.music({ bpm })`).

**Lit word and palette.** One lit word per statement at most: the page's name, who it's for, or
the slot. Give `theme({ palette })` the product's own chart or status colours so the flicker is
theirs. The engine fits every text colour to contrast; if it warns that the brand colour moved a
lot, pick another accent from the palette.

**Type.** The product's own font; else Geist or Inter at 600. Statements default to 6.15% of the
frame width (118 px at 1080p); title cards read well at 72–84 px; the recap line at 90–100 px.
Two lines at most, broken by meaning, left-aligned in a centred block. Sentence case; full stops
only on complete sentences.

**Title cards.** The counter is on when there are five or more chapters. Options: `dim` 0.6–0.9
(raise it over a light or busy screen: a white login page under a 0.66 veil left a grey card),
`blur` 12–20, a longer `read` for a dense line. Keep one recipe for every card.

**Transitions** (where the story changes place, not between every statement):

| Move | Use it for |
|---|---|
| one-frame reset (`exit: "cut"`) | statement → statement, the default |
| logo condense → open (`exit: "mark", markEnd: "open"`) | the hook into the product; once or twice in a video |
| veil (title card) | into each chapter, over the product itself |
| camera push-in / pull-back | inside the product, on every feature |
| morph (`LaunchMotion.morph`) | a popover or panel springing out of its button |
| focus pull (`LaunchMotion.focus`) | product → recap → end card; problem → the before screen |
| compare sweep (`LaunchTour.compare`) | the PR brag's switch from before to after |
| warp, circle reveal, brand fill | a burst of energy: out of a dark scene, out of a click, before a big number |

**Camera energy.** Calm (keynote): 0.6–0.8 s glides, push-ins 1.4–1.7, one per chapter. Punchy
(launch): 0.4–0.5 s glides, push-ins 1.8–2.2, two per chapter. Never past the product's frame (the
kit clamps it).

**Flavours** the prompt can ask for in words; each is a variation of the look above:

| Words | Flavour |
|---|---|
| (nothing) | the launch look: punchy typing, flicker, pulse music, title cards |
| "like an Apple keynote", "polished", "premium" | calmer camera, no flicker (`flicker: 0`), longer holds within the reading rules, `warm` or `minimal` music, one soft impact per big moment |
| "cinematic", "like a trailer" | the dark theme, bigger statements, `cinematic` music with booms on the reveals, slower push-ins |
| "playful", "fun" | brighter flicker palette, `warm` music in a major key, the mark's `land: "pop"`, a toast or chime on results |
| "for the sprint review", "for the team" | plain statements that say what changed, fewer effects, the PR number on screen; music low |
| "deadpan", "absurd" | dry statements, long holds, one sound per beat |

## Words

- One idea per statement, 2–7 words a line. A chain, not a list: what it is → what you can do → what
  it connects to → why you can trust it → the close.
- Use the product's own words for names; your own words for the framing. No stock lines
  ("streamline your workflow", "unlock insights").
- Put punctuation right after a lit word without a space (`"This is {RAQIB},"`): the engine keeps
  it glued to the word.
- Glyphs: the fonts are a latin subset. Write "Cmd K" rather than ⌘K and use an icon for arrows;
  `launch_events.cjs` lists anything a fallback font would draw.

## Motion: what moves without being asked

Ask of every visual: what does this thing do in the real world? Then make it do it once.

- **The logo** plays its natural move as it comes into focus: a shield's outline draws on and a
  shine runs round it; a radar sweeps; wings beat; a check draws; a planet's moon orbits; letters
  assemble. At rest it is exactly the logo; settle any tilt to zero. Tween the statement's `glyph`
  (or its SVG parts) from its `markAt`.
- **The product:** numbers count up, bars and lines draw, rows arrive one by one, a scan's progress
  fills while its counts rise, a graph's nodes pop in from the seed and its edges draw, a status
  flips in place, a toggle slides, a log streams.
- **One signature motion** (usually the logo's), plus every natural product motion, each in its own
  moment. Name them in the delivery message so the user can switch any off.

## Pacing

- A statement builds in 0.6–1.2 s and holds 1.2–1.8 s; a new statement every 2.5–4 s.
- A title card: about 0.3 s a word (the kit sizes it from the words).
- A feature in use: 3–8 s, one interaction with its result, one push-in and pull-back.
- Recap 4–6 s; end card 3–4 s.
- Longer videos have more chapters at this pace, never slower ones.

## Don't

- Fade, blur or slide individual words in; only the layout moves.
- Type onto one flat colour unless asked; or light more than one word a statement.
- Show the product as a flat screenshot: it lives in its frame and the camera moves over it.
- Cut hard between product moments.
- Copy any real brand's or film's look, logo, lines or signature moves; the product's own logo is
  this style's signature.
