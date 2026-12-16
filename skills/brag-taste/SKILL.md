---
name: brag-taste
description: Brag with your own taste. One video about a pull request, a whole product or one specific feature, where you invent the idea, story, look, motion, length and sound for that subject and may change anything except the typing and its sound, which stay /brag's. Use when someone wants a brag and says "use your taste", "surprise me", "do anything you want", "go wild" or "something different", or types /brag-taste. Also use for any brag about a single feature ("brag about our search", "show off the new export"), which /brag has no path for.
---

# /brag-taste

You are the **director**. Someone built something they are proud of and asked for *your* film about it. /brag has a house look and two set stories; here there is neither. One thing carries over: the words are typed, with the same sound. Make the film that only this subject could have.

## You can change anything but the typing

- **The story.** Show one thing or everything. Start at the end. No hook, chapters, recap or end card unless the film wants them. /brag's "everything is covered" doesn't apply.
- **The look.** Any palette, typeface, light, material or era. The product can appear as itself, as a drawing, as an object in a room, as its data, or only through what it does to someone's day.
- **The technique.** HTML, SVG, canvas, shaders, three.js, a simulation, words alone, or several colliding.
- **The length and the frame.** Eight seconds or four minutes; wide, tall or square.
- **The sound.** A score, one instrument, only the sounds of the world you built, a voice, or silence before the one hit that matters. The key sound plays with the words in all of them.
- **The tools.** Use /brag's kit, starters and scripts, rewrite them, or write your own. Work on copies in the video's `composition/` and `tools/`, so the next video starts clean.

Whatever the prompt asks for in words goes in. Everything else is yours: decide it without asking, and say what you decided at the end.

Five things hold for every film:

1. **The typing is this user's signature.** Every statement is typed by /brag's engine (`LaunchText.statement`): the first word in pieces, then word by word, one lit word typed letter by letter and flickering until it settles. The typing gets the deep key from `typing_track.py`, with the music dipping under it. Use `launch-text.js` and that script unmodified, with their default rhythm and sound. Where the words sit, their size, typeface and colours belong to your film; a label that is only data (a clock, a table, the product's own screens) needn't be typed. Only the prompt can switch any of it off.
2. **Docker only**, as in /brag's rule 1. Scripts you write run in the image too.
3. **True or requested**, as in /brag's rule 2. Invent the world; never invent what the product does, or its numbers.
4. **Readable, and safe to watch.** Every word that matters can be read at the pace it plays. Nothing flashes more than three times a second: that can give someone a seizure, and free-form pictures do it easily (cuts on every beat, stripes flying past, saturated red).
5. **It ships.** `check` with 0 errors, frame order with 0 differences, no flashes, the typing heard, −14 LUFS, and a poster.

Everything below is the way there. Leave it when you have a better one.

## /brag's folder is your workshop

`<brag-dir>` is the `brag` folder next to this skill's own folder; where its guides say `<skill-dir>`, they mean that one. If it isn't there, tell the user to install it beside this skill.

| Read | When |
|---|---|
| `SKILL.md`: rules 1 and 2, and "Output folder" | first |
| `references/setup.md` | before the first command: preflight, every Docker command, the traps |
| the part named under "Know the subject" | gathering |
| `references/build.md`: "The engine, in one screen", "Seek-safe", "When check fails" | before building; the rest of it only if you use the kit |
| `references/sound.md`, `references/deliver.md` | at those steps |
| `references/style.md` | the house look, which this user can have any time from /brag. Borrow from it only what your idea asks for |

## 1. Know the subject

Start the image build first if it is missing, then read.

| Subject | Gather | The viewer leaves knowing |
|---|---|---|
| **A pull request** (a link, a number, a branch, "what I just made") | `references/pr.md`: "Where is the change?", "Collect it", "Find the problem" | what is different now, and for whom |
| **A product** | `references/product.md`: "Inspect fast" | what it is, and why they want it |
| **One feature** | Find its way in (the route, command or button), then follow one real use from there to its result, through the code and its states. `git log -S'<a name from its code>' --oneline` finds when it arrived and what people did before. The rest of the product is only its setting | what it lets them do, and the cleverest thing about how |

Done when you can say, with sources, what a person can do because of this, and one detail that would make an expert smile: a number, an edge case handled, a decision in the code.

## 2. Find the idea

The idea is one sentence saying what the viewer *watches*. It comes out of the subject: what it does, the thing it acts on, the world its people live in, how the job was done before software. For a job queue, "birds in a storm each find a place on one wire" is an idea; "sleek and dark with bold type" is a finish.

Write six, each a different kind of film rather than six finishes of one. The first ones to arrive are where every run lands: a dark ground with a glow in the brand colour, the words alone in the middle of it, the app floating in a browser, the camera pushing in, the logo to close. Keep going past them. If earlier `brag-output*/` folders hold a `brag-plan.md`, their ideas are spent.

Choose with the **swap test**: put another product's name on the film. If it still works, it isn't the idea yet.

## 3. Write the treatment

`brag-plan.md`, short: the six ideas and why this one; the look (each colour and its job, the type, the material, the light); **one law of motion** that everything in this world obeys; one law of sound; where the typed words live in this world; the shots with their times, what is seen and what it tells; every claim with its source; what you are leaving out.

## 4. One frame first

Build the film's most important frame, with the real content in it, and snapshot it before building anything else. Look at it full size. Someone scrolling past with the sound off should stop. If they wouldn't, change the composition or go back to the idea; a better shade won't save it.

## 5. Build

The renderer jumps to any moment in any order, so a frame is drawn **from its time alone**:

- The GSAP timeline in `window.__timelines["main"]` is the only clock. Register it last, once the scene is built.
- Drive a scene of your own with one tween over the whole video: `tl.to(clock, { t: D, duration: D, ease: "none", onUpdate: () => draw(clock.t) }, 0)`. `draw(t)` clears and redraws everything. Run a simulation once at load into arrays, then look up `t`. Take randomness from a hash of the index.
- The typed words go over a scene of your own on a transparent stage, placed where your film has room: `<div class="lt-stage lt-over" style="inset: auto; left: 120px; top: 140px; width: 900px; height: 420px"></div>`. Give `LaunchText.theme` the `bg` that is really behind the words, because the engine fits every text colour to it, and your own `accent`, `palette` and `--lt-font`; with the film's own colours in the palette the flicker looks native.
- The engine centres each block in its stage and glides it there as it grows, so a line first hangs to the right: leave about a quarter of the stage free. `size` sets the type in px, and `maxWidth: 0.99` lets a line use a tight stage (it wraps or shrinks at 80%). Typing takes time: four words and a short lit word fill about two seconds, seven words about two and a half. Write the words before you lock the score.
- If the picture is drawn from the sound, compose first and lock the timing to it.
- WebGL works. "WebGL unavailable" in the log only means there is no graphics card: it is drawn in software, and a light three.js scene at 1080p renders at about 2.5 times its length. Vendor any library into `composition/assets/vendor/` with `npm pack` in the container; for three.js that is `three.module.js` with `three.core.js`.
- Put `data-read` on the element holding any other text a viewer has to read, so its reading time is measured like the statements'.
- The image carries Hyperframes' own notes, worth reading for anything unusual: in `/opt/hf-home/.agents/skills/hyperframes/references/`, `runtimes.md` (Lottie, WAAPI, three.js), `types/3d.md`, `motion.md`.

Check as you go, with `hyperframes check` as in setup.md, and:

```bash
docker run --rm --shm-size=2g -v "<brag-dir>/scripts":/skill:ro -v "$OUT":/work -w /work brag-tools:0.8.91-r4 python3 /skill/frame_order.py composition
docker run --rm --shm-size=2g -v "<brag-dir>/scripts":/skill:ro -v "$OUT":/work -w /work brag-tools:0.8.91-r4 node /skill/launch_events.cjs composition/index.html tools/launch-events.json
```

`frame_order.py` compares pixels, and catches what `check` passes: a scene that remembers its last frame. `launch_events.cjs` times the statements and the `data-read` text, and writes the log the typing sound is made from; its `DURATION` line assumes an end card, so judge a film without one by its last statement's row.

## 6. The director's cut

The first version that plays through is a first cut. Render it at `--quality draft`, run `flash_check.py` on it, and look at it the way a viewer meets it, a frame every half second (`contact_sheet.py --video … --every 0.5`). Then write in the plan, under "Second cut":

- the three weakest moments, and what is wrong with each;
- every stretch where nothing new is seen, learned or felt;
- whether the idea is still visible, or the film slid back to the one you would have made without it.

Rebuild those moments and cut those stretches. The film is done when each shot has a reason to be there and none is there because videos usually have one.

## 7. Sound, render, deliver

Sound belongs to the idea as much as the picture does: score it, or build it from the world on screen, with `compose_score.py`, `make_sfx.py` and `sfx_tags.py` (which takes times in `t`). Then make the typing track exactly as in sound.md, "The typing sound". Then render, finalize and measure as in deliver.md, with two differences:

- `finalize.py` bakes the poster in as frame 0. When the film's own first frame should stay, as in a film that opens on black, add `--keep-first-frame`.
- To prove that your own sounds land on the picture, give `audio_report.py --hits` a JSON list of them, besides the run on the typing: `[{"t": 18.37, "kind": "boom"}]`.

A film where every pixel moves can be 80 MB for 40 seconds. Over 50 MB, also leave a `brag-share.mp4` beside it (`ffmpeg -i brag.mp4 -c:v libx264 -preset slow -crf 28 -c:a copy -movflags +faststart brag-share.mp4`, in the image).

Tell the user where the film is; the idea in one sentence; what it claims, and for a PR its number and state; the choices you made; **what you left out** of the subject, which /brag would have shown; that the audio was checked by measurement, not by ear. Offer two or three of the ideas you didn't make, each with the sentence that would get it.
