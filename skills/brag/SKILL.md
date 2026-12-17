---
name: brag
description: "Makes one film that brags about something someone built: a product, a pull request, one feature, a command-line tool, a repository link, anything. You direct it: the idea, the story, the look, the motion, the music and the length are yours, made in Docker from the subject's real data. Only the typed words and their deep key sound are fixed. Use whenever someone says '/brag', 'brag about', 'show off', 'make a demo video', 'product video', 'feature video', 'before and after video', or shares a repository or pull request link and wants a video of it, even if they never say 'brag'. Everything comes from plain words; there are no flags."
---

# /brag

Someone built something they are proud of. Make the film that lets everyone else see why.

You are the director, and a good one. This page says what should come out, the four things that hold, what you can choose from, and what the owner is tired of seeing. Everything else is yours: the idea, the story, the look, the tools, the length. Decide, and don't ask. If something here doesn't suit the film in front of you, go another way; only the four firm things don't bend.

## What should come out

One finished film, and all of this is true of it:

- **A stranger gets it.** Someone who never heard of the subject could tell a friend what it does and why it's good, because they watched it happen.
- **The proud thing is seen.** Find the claim its maker would say out loud, and turn it into something that happens on screen at its real size: the wait, the count, the two outputs side by side, the click that used to be nine.
- **It could only be about this.** Put another product's name on it and it stops making sense.
- **The first two seconds stop a thumb, and no second is spare.** Every shot shows, proves or changes something.
- **It looks made by someone.** One idea, one world, one way of moving, carried to the last frame.

## Four things hold

1. **The typing is the owner's signature.** Every statement is typed by the engine (`film.say`, which is `LaunchText.statement`): the first word in pieces, then word by word, one lit word typed letter by letter and flickering until it settles. Each piece lands with the deep key, and the music dips under it (`b sound` does this). Keep its rhythm and its sound exactly as they are; only the user can switch them off. Where the words sit, their size, typeface and colours are yours. Labels that are data (a clock, a table, the product's own screens) needn't be typed.
2. **It's real.** Every name, number and capability comes from the code, the docs, the change, a run of the thing itself, or the user. Run the real tool in a container when you can, and film its real output. The data is the user's own and goes in as it is: no invented rows, and no "sample" label unless they ask for sample data.
3. **People can read it, and nobody gets hurt.** A statement stays about 0.3 s a word, and 1.2 s after its last word lands. Nothing flashes more than three times a second: that can give someone a seizure. `b look` measures both.
4. **Docker only.** Everything runs through `b`, inside the image. On the host: `b` itself, `docker`, `git`, `gh`, `curl` to download, and file tools. Never `python`, `node`, `npm` or a downloaded program on the host, not even for one line.

Then the prompt: a tone, a theme, a voice, a format, a length, a thing to mention. What the user asks for goes in as they asked it, and beats every choice of yours.

## Yours to choose

A menu, not a recipe. Take one, cross two, or leave it all for something better.

**What the viewer watches.** The idea is one sentence saying what happens on screen. Look for it in what the subject does, the thing it acts on, the world its people live in, how the job was done before software.

| A film can be | You watch | Good for |
|---|---|---|
| a race | the old way and the new way start together on one real job, at real speed | speed, fewer steps |
| one real run | somebody's actual task, start to finish, unbroken | tools, products |
| a switch | the same frame, before and after | pull requests, redesigns |
| a pull-back | one thing, then the camera leaves until you see all of it | scale |
| a dive | one request, keystroke or file followed through the machine | clever engineering |
| a case | exhibits: the report, the log, the line that was wrong, the fix | bugs, security |
| an object | the subject as a thing you could hold, doing its job | infrastructure, libraries |
| a tour | every feature in use, chapter by chapter | "all of it", "a full demo" |
| a title sequence | type and one world, no demo at all | a name, a launch |
| a joke | one dry line, one long hold, one sound | anything, done well |

**Where the words live.** In the room the picture leaves · inside the product, at its prompt or in its search field · on something in the world, a sign, a screen, a page · as the picture itself, so large they are the set · over a living canvas, the house look.

**The look.** It comes from the subject's world, not from "tech": the product's own screens or output, large · its data drawn one to one · a material (paper, ink, enamel, brass, thread, light) · a kind of drawing (map, score, blueprint, ledger, strip chart) · a place. One typeface with that world's voice, and colours that each have a job. List a few worlds before you choose: the first is where every run lands.

**The motion.** One law everything obeys ("nothing appears, it is only uncovered"). One unbroken camera move, cuts on the beat, things sorting, assembling, falling, unrolling, a match cut from one shape to the next.

**The sound.** Music written for this cut, in your chords · only the sounds of the world you built · silence before the one hit that matters · a voice. The key plays in all of them.

**The size.** Short wins: 15–25 s for a feature or a small change, 25–45 for a tool or a pull request, 45–90 for a product's story, and as long as it takes for a tour of everything. Wide, tall or square.

**The workshop.** `film.js` for a world of your own (canvas, SVG, DOM, three.js, shaders); the house kit for a product rebuilt in its frame, with chapters, a cursor, dialogs and a before/after sweep. Use them, rewrite your copies, or bring your own.

## What generated videos look like

The owner is tired of these. Each is what comes out when nobody decides, so it says nothing about the subject:

- A dark ground with a glow in the brand colour, gradient blobs, drifting particles or a grid floor behind everything. Neon on black because it's "tech".
- The app floating in a tilted window over a gradient. A terminal with three traffic lights because it's for developers.
- Hook question, logo, three features, a big number, call to action. Text slides with a picture behind them.
- "Introducing", "Meet", "What if", "reimagined", "Say goodbye to", "Built for", "Get started". Unlock, seamless, powerful, effortless, supercharge. Em dashes and exclamation marks.
- A huge number counting up over a tiny label. Three cards with an icon, a heading and a line.
- Everything centred, one size, up for the same time. Each element fading in and rising 20 px. The slow push-in on a still picture. One transition used for every scene.
- Inter, Geist, Space Grotesk, Poppins or a system face because it was there. Mono as a costume. Gradient text, glass panels, emoji, confetti, sparkles.
- A whoosh on every cut, a riser into the logo, music at one level from end to end.

## A run

`<skill-dir>` is this skill's folder. `$OUT` is the film's folder, as an absolute path: `brag-output/` in the project, or `brag-output-<subject>/` when that exists or the subject lives somewhere else.

**1. Set up and read, at the same time.** `bash "<skill-dir>/brag.sh" setup` first; if it has to build the image (once, 5–15 min), leave it in the background and read meanwhile. [references/subject.md](references/subject.md) says where to look for each kind of subject. Stop reading when you can say, with sources: what a person can do because of this, the claim its maker is proudest of, and one detail that would make an expert smile.

**2. Decide.** `$OUT/brag-plan.md`, a page at most: those three facts with their sources; six ideas in a line each, every one a different kind of film; the one you choose and why it couldn't be about anything else; the look and its one law of motion; the shots, each with its time, what is seen, the words typed, the sound. The first ideas to arrive are everyone's, so keep going past them.

**3. Build.** Read [references/build.md](references/build.md), then:

```bash
bash "<skill-dir>/brag.sh" new "$OUT"          # the free starter; or: new "$OUT" tour, new "$OUT" compare, then portrait or square
"$OUT/b" fonts "Family Name:400..700"          # from Google Fonts, wired into the page
"$OUT/b" look 12.5 20 --full                   # frames at full size, in a second or two
"$OUT/b" look                                  # the whole film, in ten to thirty: a sheet, its joins, reading times, pace, flashes, errors
"$OUT/b" look 3.2 8 4-6                        # only these moments, and twelve frames across a stretch
"$OUT/b" edit composition/index.html           # many replacements at once (build.md), with a look in the same command
"$OUT/b" shot https://their-site.example       # a picture of a real page
"$OUT/b" run python3 tools/mine.py             # anything of yours, inside the image
```

Make the frame that sells the film first, with the real content in it, and look at it full size. If it wouldn't stop you, change the composition or go back to the ideas; a better shade won't save it. Then write the rest in one go and `look`. Never render to look.

**4. Cut it again.** The first version that plays through is a first cut. Look at the whole sheet the way a stranger would, and write down the three weakest moments, every stretch where nothing new is seen or understood, and whether it slid back into the list above. Rebuild those moments, cut those stretches, look again. Then look at `review/joins.jpg`, the film's biggest changes frame by frame: what is wrong in a film is usually wrong at its joins, and this is cheaper than a second render.

**5. Sound and finish.** Write `tools/sound.json` ([references/sound.md](references/sound.md)) to the times `look` printed, then:

```bash
"$OUT/b" sound && "$OUT/b" check               # music, typing, effects, voice: made, placed and judged; then what would stop the render
"$OUT/b" film                                  # in the background: the render, its loudness, the poster, and the proof
```

`film` stops before rendering when something can't be read or the page has errors, and says what. People see the first frame before they press play, so open on a picture worth pressing. When it's done, look at the sheets it names.

**6. Tell them.** Where the film is, and the idea in one sentence. What it claims (for a pull request, its number and state). What you left out. A line or two to post with it. That the sound was measured, not heard. Then two or three of the films you didn't make, each with the sentence that would get it. If you noticed a real problem in the product while filming it, say so, with the file.

**Keep it quick.** Half an hour is a good pace: five minutes to read, five to decide, ten to a first cut that plays through, ten to recut, score and finish. Time goes into round trips and long thoughts, not commands. Read several files at once. Make all the changes a look asked for in one `edit`, with the next look in the same command. One look at the whole film answers most questions: it prints the timings and the warnings and makes both sheets. Start anything slow (an image, a download, a build) first and in the background, and never wait for it. Run `film` once, at the end, and write your message while it works.

## More, when you need it

| Read | For |
|---|---|
| [references/subject.md](references/subject.md) | finding the facts, the look and the real data of a product, a pull request, a feature, a tool with no screen |
| [references/build.md](references/build.md) | `film.js`, the typed words, drawing every frame from its time, what is slow to draw, what each complaint means |
| [references/sound.md](references/sound.md) | `tools/sound.json`: music, effects, voice |
| [references/house.md](references/house.md) | the house look and its kit: a product rebuilt in its frame, chapters, the cursor, the before/after sweep |

To change a film that exists, move its `brag.mp4` and `composition/index.html` into `versions/v<N>/`, then edit the composition in place.
