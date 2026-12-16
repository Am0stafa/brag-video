---
name: brag
description: Brag about a product or a pull request with one polished video, made from the project's own code, copy and look and rendered entirely inside Docker. Two paths. Product brag ("brag about this app", "brag about our product", "/brag this project") makes a full product demo that shows every feature, as long as it needs. PR brag ("brag about PR #42", a pull request link, "brag about this branch / these commits / the change I made") makes a before-and-after video of what the change did. Use whenever someone says "/brag", "brag about", "show off this product", "show off this PR", or shares a PR link and wants a video about it, even if they never say "brag". For a single feature, or when the user wants your own taste ("use your taste", "surprise me", "do anything you want"), use brag-taste instead. Everything comes from plain words (tone, format, voice over, music); there are no flags.
---

# /brag

You built it. Now show it off: one finished video, made from the project's own code, words and look.

## Two videos

| | Product brag | PR brag |
|---|---|---|
| Asked as | "brag about this product / app / project" | "brag about PR #42", a PR link, a branch, commits, "the change I just made" |
| Shows | the whole product, every feature in use | what the change did: before, the switch, after, in every place it touched |
| Story | hook → the logo opens into the product → one titled chapter per feature (or group) → recap of every feature → end card | the problem → the old screen with its friction → the change named → the same frame sweeping from before to after → the new behaviour in use → what got better → the close with the PR number and state |
| Length | whatever covers every feature at a good pace; no cap and no short version | whatever covers every changed place; usually 25–70 s |
| Read | [references/product.md](references/product.md) | [references/pr.md](references/pr.md) |
| Start from | `assets/launch/tour.html` | `assets/launch/compare.html` |

Pick the path from the prompt. A PR link, "PR", a branch or commits means the PR brag; anything about the product as a whole means the product brag. Make exactly one video per request; suggest other versions at the end instead of making them.

Two requests belong to the sibling skill, **brag-taste**, which has no fixed story or look: one named feature ("brag about our search"), and any subject when the user hands you the choices ("use your taste", "surprise me", "do anything you want"). Invoke it, or read `../brag-taste/SKILL.md`, and follow it instead of this file.

## Your taste, inside a few rules

The style guide ([references/style.md](references/style.md)) is a guide, not a recipe. It says what this user likes (typed statements with one lit word in the brand colour, a deep key sound on the typing, music under everything, the product rebuilt in its own theme inside its frame, title cards over the veiled product, camera push-ins, a recap and an end card) and gives menus of looks, backdrops, transitions, camera energy, music and sound. Choose with taste for this product, write your choices as a short **style card** in the plan, and keep them consistent through the video. Surprise is welcome where it serves the product; generic motion graphics and stock SaaS lines are not.

The few rules that are not taste:

0. **The typing and its sound stay as they are.** This user's signature, in every video: statements typed by `LaunchText.statement` with its own rhythm and one lit word, and the deep key from `typing_track.py` on every typed piece, with the music dipping under it. Never a fade, another rhythm or another sound in its place. Only the prompt can switch it off ("no typing sound").
1. **Docker only.** Every tool runs in the `brag-tools:0.8.91-r4` image. On the host: `docker`, `git`, `gh`, `curl` (download only), `open`, file tools (`ls`, `cp`, `mv`, `mkdir`, `cat`, `head`, `grep`, `sed`, `find`, `wc`, `jq`) and your own Read/Write/Edit tools. Never `python3`, `node`, `npx`, `npm`, `perl` or any script on the host, not even for a one-line text edit: use Edit, `sed`, or the container. ([references/setup.md](references/setup.md))
2. **True or requested.** Every name, number and capability on screen comes from the code, the docs, the change or the user's request. **Real data by default**: the customers, hosts, counts and records the project's docs, screenshots, fixtures, seed files or a local instance show, as they are. These videos are the user's own; they decide what to share. Sample data only when the prompt asks for it ("with dummy data", "demo data", "sample data on test.com"), and then the "Sample data" label goes on.
3. **Everything is covered.** Every feature (product) or every changed place (PR) is on screen and readable. Short on time means more per scene, never less.
4. **Readable.** About 0.3 s a word, and 1.2 s after the last word lands. `launch_events.cjs` checks it; fix every short row before the music is composed.
5. **It ships.** `hyperframes check` passes with 0 errors; the final file is at −14 LUFS with the poster as frame 0.

## A run, fast

Every step below names what to read. Read only that; the other references are for the other path.

0. **Start the image first.** Before reading anything, check Docker and start the image build in the background if it is missing (5–15 min the first time). Work on steps 1–2 while it builds. ([setup.md](references/setup.md), "Preflight")
1. **Gather.** Product: find the navigation and routes first, then read each feature's page and the docs by heading, never a long doc whole ([product.md](references/product.md), "Inspect fast"). PR: read the change at both points without touching the working tree ([pr.md](references/pr.md)). Note the real data you meet (names, counts, records) as you read: it fills the screens.
2. **Plan.** A short `brag-plan.md`: the coverage list (every item → its chapter), the style card, the data sheet (the real data, or the sample data the prompt asked for), the claims with their sources, and a storyboard of one line per chapter. No more prose than that.
3. **Build** from the starter with the tour kit ([build.md](references/build.md)). Rebuild the product's screens in its own tokens. Lock the timing with `launch_events.cjs`: every statement `ok`, the chapters and the end time printed, no missing glyphs.
4. **Sound** ([sound.md](references/sound.md)): compose the music to the locked times, then the typing track and the effects from the event log.
5. **Check, look, render, deliver** ([deliver.md](references/deliver.md)): `check`, one snapshot pass (one frame per chapter's busiest moment, plus the title cards and the close), the render, the audio report, the poster and loudness, the message.

Gates: the plan exists before building; the reading-time table is all `ok` before the music; `check` has 0 errors before rendering.

## Read the prompt; there are no flags

| What | Listen for | Default |
|---|---|---|
| Path | see "Two videos" | product brag, unless a PR, branch or commits are named |
| Tone | "like an Apple keynote", "cinematic", "playful", "for the sprint review" | the launch look (style.md); the words pick a flavour from its menu |
| Theme | "dark", "light", "in our brand colours" | the product's own default theme |
| Voice over | "voice over", "narrate", "with a voice" | none; music and effects carry it |
| Music | "no music", a mood, a track file | composed for this video |
| Format | "vertical", "for Reels", "square" | landscape 1920×1080, 30 fps |
| Data | "with dummy data", "demo data", "sample data on test.com" | the project's real data, as it is; sample data only when asked |
| Anything specific | "show the settings page", "mention Jira" | goes in, marked *requested* |

What the user explicitly asks for goes in as asked, even if the code doesn't have it; mark it *requested* in the claims list and don't argue with it. Ask a question only when there is nothing to make a video about, or Docker is off.

## Output folder

`brag-output/` in the project root, or `brag-output-<subject>/` if that exists (`brag-output-pr-42/`). In a Git repo, add `brag-output*/` to the local exclude file (never `.gitignore`):

```bash
if EX="$(git -C "$PROJECT" rev-parse --git-path info/exclude 2>/dev/null)"; then case "$EX" in /*) ;; *) EX="$PROJECT/$EX" ;; esac; mkdir -p "$(dirname "$EX")"; grep -qxF 'brag-output*/' "$EX" 2>/dev/null || echo 'brag-output*/' >> "$EX"; fi
```

It holds `brag.mp4`, `brag.jpg`, `brag-plan.md`, `credits.md`, `share-copy.txt`, `composition/` (edit `index.html` in place; there is no separate draft) and `tools/` (score plan, cue files, event log, sfx list). To change an existing video, keep the folder, move the current `brag.mp4`, `brag.jpg` and `composition/index.html` to `versions/v<N>/`, and add a "Changes in v<N+1>" line to the plan.

## Telling the user

Where the video is and how to open it; one sentence on what it does creatively; what it claims (for a PR: its number and state); that the coverage list is all on screen; the motion and style choices you made on your own (so they can switch any off in one sentence); that the audio was checked by measurement, not by ear; the retained Docker image and cache. Then **"Want another version?"** with 3–5 ideas chosen for this video, each with the sentence to say, and any real product problems you noticed while rebuilding its screens.
