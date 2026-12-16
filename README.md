# /brag

**Brag about your product or your pull request. /brag reads the project, plans the story, and makes one finished video.**

Every tool runs inside Docker, so nothing is installed on your Mac. There are no flags: you say what you want in normal words. It works for any product with a codebase: a shop, a dashboard, a developer tool, an attack surface manager. The words, colours, logo and motion all come from the project in front of it.

/brag and /brag-taste are Claude Code skills. This repository holds an improved version of [latent-spaces/brag](https://github.com/latent-spaces/brag), running Hyperframes 0.8.91 in the Docker image `brag-tools:0.8.91-r4`.

**Brag about a product:** a full demo that shows every feature, as long as it needs

```text
/brag brag about this product
```

**Brag about a pull request:** the problem, the old way, the switch, the new way

```text
/brag brag about https://github.com/org/repo/pull/42
```

**Let the agent use its own taste:** one feature, a pull request or the whole product, with nothing fixed but the typing

```text
/brag-taste brag about our search. Surprise me.
```

All of them use your project's real data by default. Add "with dummy data" (or "sample data on test.com") to any of them for sample data instead:

```text
/brag brag about PR #42 with dummy data
```

## Contents

- [Install](#install)
- [Before you start](#before-you-start)
- [The two videos](#the-two-videos)
- [Or let it use its own taste](#or-let-it-use-its-own-taste)
- [What you can say](#what-you-can-say)
- [The look, and the agent's taste](#the-look-and-the-agents-taste)
- [Sound](#sound)
- [Honest by default. Your words win.](#honest-by-default-your-words-win)
- [What you get](#what-you-get)
- [Changing a video](#changing-a-video)
- [Behind the scenes](#behind-the-scenes)
- [What's in this repository](#whats-in-this-repository)
- [Tests](#tests)
- [Words used here](#words-used-here)
- [Credits and licence](#credits-and-licence)

## Install

You need [Docker Desktop](https://www.docker.com/products/docker-desktop/) and Claude Code. `git` and the GitHub CLI `gh` are used for videos about pull requests.

```bash
git clone https://github.com/Am0stafa/brag-video.git ~/Developer/repos/brag-video
mkdir -p ~/.claude/skills && cp -R ~/Developer/repos/brag-video/skills/brag ~/Developer/repos/brag-video/skills/brag-taste ~/.claude/skills/
```

The first command downloads this repository; the second puts both skills where Claude Code looks for your personal skills. Keep them side by side: `brag-taste` uses the tools in `brag`. If you already have a skill at `~/.claude/skills/brag`, move it somewhere else first, or old and new files mix. To follow this repository instead of copying it, link both: `ln -s ~/Developer/repos/brag-video/skills/brag ~/Developer/repos/brag-video/skills/brag-taste ~/.claude/skills/`.

## Before you start

1. **Open Docker Desktop.** /brag runs every tool inside Docker. If Docker is off, /brag stops and asks you to start it. That is the only question it will ask you.
2. **The first run builds the tools image** (about 1.3 GB to download, 5–15 minutes). /brag starts that build first and reads your project while it runs. Later runs start at once.
3. **Open Claude Code in your project.** /brag reads the folder you are in. For a pull request, it can also read a PR from another repository by its link.

## The two videos

| | Brag about a product | Brag about a pull request |
|---|---|---|
| You say | "brag about this product", "brag about our app" | "brag about PR #42", a PR link, "brag about this branch", "brag about the change I just made" |
| It shows | every feature, in use, in the order a user meets them | what the change did, before and after, in every place it touched |
| The story | a hook → your logo opens into the product → one titled chapter per feature → a recap of every feature → the end card | the problem → the old screen and its friction → the change named → the same frame sweeping from before to after → the new way in use → what got better → the close with `#42 · in review` |
| How long | as long as covering every feature takes: a 20-page product runs about 3–4 minutes | as long as covering every changed place takes: usually 25–70 seconds |

**Everything is shown.** /brag lists every page, flow, setting and integration (or every behaviour the change adds), and the video shows all of it. Small related pages share a chapter; none is skipped.

**One video.** /brag makes exactly one video per request and suggests other versions at the end, each with the sentence to say.

## Or let it use its own taste

/brag has a look and two set stories. `/brag-taste` has neither: the agent is the director, and it may change anything to make the best film it can about your product, your pull request or **one specific feature**. Only the typing stays: the same typed words, with the same key sound.

| | /brag | /brag-taste |
|---|---|---|
| You say | "brag about this product", "brag about PR #42" | "use your taste", "surprise me", "do anything you want", or "brag about our search" (one feature) |
| The story | set: chapters and a recap, or before and after | invented for this subject, or no story at all |
| The look | the launch look, tuned to your product | anything: drawn, 3D, type alone, your data as a landscape |
| The typing and its sound | the signature | the same signature |
| What it shows | everything | what the film needs; it tells you what it left out |
| Pick it when | you need a complete, dependable demo | you want to be surprised |

It thinks of six different films, keeps the one that would make no sense for any other product, builds the most important frame first, and recuts its own first version before you see it. Besides the typing, four things never change: it runs in Docker, it claims only what is true or what you asked for, its words can be read and nothing flashes, and the file is checked and at the right loudness.

You can also just say it to /brag ("/brag PR #42, use your taste"): it hands over.

## What you can say

| Say | It changes |
|---|---|
| "like an Apple keynote", "cinematic", "playful", "for the sprint review" | the flavour: calmer or punchier camera, the music's style, the energy of the typing |
| "dark", "light", "in our brand colours" | the theme (by default, your app's own) |
| "with a voice over", "narrate it", "a British male voice" | a narrator (by default, music and sound carry it) |
| "no music", "calm music", "no typing sound" | the sound |
| "vertical for Reels", "square" | the format (by default 1920×1080) |
| "with dummy data", "demo data", "sample data on test.com" | the data on screen (by default, your project's real data, as it is) |
| "show the settings page", "mention Jira", "1,200 orders today" | goes in exactly as you asked |

## The look, and the agent's taste

The default look is a modern product film: big statements typed onto a slowly moving background drawn from your app's colours, one word lit in your brand colour, a deep "key" sound on every typed word, and music under everything. Your logo stands bare and comes into focus with a glow, then opens into your product, rebuilt from its own code in its own theme, inside a browser, window, laptop or phone. Each feature gets a title card over the dimmed product, then the product does the thing while the camera pushes in. It closes on every feature as a tile, then your logo and name.

That is a guide, not a recipe. The skill gives the agent menus (backdrops, themes, camera energy, transitions, music styles, sound palettes, title-card treatments) and asks it to choose with taste for your product, write its choices as a short style card in the plan, and stay consistent. It tells you what it chose, so you can change any of it in one sentence.

## Sound

- **Music** composed for each video, to its exact timing: a quiet hook, the drop when the product appears, a breakdown under a quiet chapter, a lift for the recap, a resolve on the end card. Four styles: `pulse` (electronic, the default), `cinematic`, `warm` and `minimal` (under a voice).
- **The typing sound:** a deep key on every typed word, with the music dipping a little under each hit so it cuts through.
- **Sound effects** on real actions: clicks, key taps in typed fields, soft impacts on reveals.
- **The final file** sits at −14 LUFS, the level most platforms use, with the typing checked to be audible.

## Honest by default. Your words win.

Every name, number and feature on screen comes from your code, your docs, the change, or your request. **Real data by default:** the customers, hosts, counts and records your docs, screenshots, fixtures or a local instance show go on screen as they are, because the video is yours and you decide what to share. Say "with dummy data" (or "demo data", "sample data on test.com") and /brag uses sample data instead, with a "Sample data" label. For a pull request, it only claims what the change does, and an open PR closes with "in review". If you ask for something the code doesn't have, it goes in as you asked: the honesty rule stops the agent from overselling, never you.

## What you get

In `brag-output/` in your project (kept out of Git with a local exclude line):

| File | What it is |
|---|---|
| `brag.mp4` | the video, with the poster as its first frame, at −14 LUFS |
| `brag.jpg` | the poster |
| `brag-plan.md` | the coverage list, the style card, the sample data, the claims with their sources, the storyboard |
| `share-copy.txt` | a caption to post with it |
| `credits.md` | the licences of anything that isn't original |
| `composition/` | the editable source of the video |

At the end, the agent tells you what it made, what it claims, the choices it made on its own, and 3–5 ideas for another version.

## Changing a video

Say what to change: "make the music calmer", "give the graph its own chapter", "make it vertical". /brag keeps the folder, moves the current video into `versions/v1/`, and makes the new one.

## Behind the scenes

All the tools live in one Docker image, `brag-tools:0.8.91-r4` (3.7 GB): Hyperframes (which turns a web page into video), Chrome, FFmpeg, Python for the music and sound scripts, and the Kokoro voice.

### How /brag checks its own work

- **Reading time, before the music.** Every statement must stay on screen about 0.3 s per word and 1.2 s after its last word. The same check prints each chapter's times, whether the video's length fits its ending, and any character your fonts can't draw.
- **The layout check, summarized:** text that overlaps, overflows or hides under something.
- **Frames that look the same in any order.** Hyperframes renders out of order in parallel; the engine and the tour kit draw every frame from the time alone, and the tests compare frames drawn forward, backward and shuffled. When /brag-taste builds a scene of its own, it draws the same moments forward and backward and compares the pictures.
- **Nothing flashes too fast:** the finished file is checked against the limit of three flashes a second that protects people with photosensitive epilepsy. It follows WCAG, but it isn't a certified test.
- **Frames and sound, measured:** a snapshot of every chapter's key moment, loudness and peaks on the final file, and a check that every typing hit is heard.

### Changes on 14-12-26

From a 3½-minute, 21-chapter product brag of a large attack surface manager, and what that run cost:

- **Two videos instead of three, and no short version.** A product brag shows every feature for as long as it takes; a PR brag shows the change before and after. The feature brag and the before-and-after merged into the PR brag.
- **Faster, cheaper runs.** The guides the agent reads went from eleven files (about 200 KB) to seven (about 60 KB), read per path. The image starts building first, while the agent reads.
- **A tour kit** (`launch-tour.js`, `tour.css`) and two starters (`tour.html`, `compare.html`): chapters with title cards, page switches, a camera that stays inside the product, one cursor per chapter, typed fields, dialogs, popovers and side sheets above the page, and a before/after sweep. They replace about a thousand lines a run used to write by hand.
- **Fixed:** the image build (Hyperframes renamed its skills), punctuation after a lit word ("RAQIB ," is now "RAQIB,"), animations reading a variable a later chapter changed, side sheets painted under table rows, pages cross-fading into each other.
- **New checks:** the video's length against its ending, and characters the fonts can't draw.
- **Taste:** the style guide became menus the agent chooses from, with a style card in every plan.
- **Real data by default:** the video shows the project's real data as it is; "with dummy data" switches to sample data. The privacy-terms file and the privacy scan are gone from the run (the scan stays available on request).

### Changes on 16-12-26

- **A second skill, `brag-taste`:** the agent's own idea, look and story for a pull request, a product or one feature, with nothing fixed but the typing and its sound. /brag hands over to it for a single feature, or when you say "use your taste".
- **The typing is now a rule in both skills:** the same typed statements and the same deep key sound in every video, whatever else changes. The rhythm and the sound are exactly the ones from before.
- **Checks for scenes that aren't the engine's:** `launch_events.cjs` now also times any text marked `data-read`, and no longer waits a minute and fails on a page without the engine; `frame_order.py` compares frames by pixels, which catches a canvas or 3D scene that renders differently out of order (`hyperframes check` passes it); `flash_check.py` catches flashing that could trigger a seizure. The first film made with `brag-taste` passed every older check with five red flashes a second.

### Changes on 01-10-26

The logo stands bare and comes into focus with a glow; statements sit on a slowly moving backdrop; the product appears in its context with a feature tour, title cards, a recap and an end card.

### Changes on 30-09-26

A kit for animating product screens, the reading-time table, the check summary, sound-effect tags from a list, and fixes to transitions, the privacy scan, the music report and font downloads.

### Free the space later

```bash
docker rmi brag-tools:0.8.91-r4
```

That removes the tools image (3.7 GB); the next /brag run rebuilds it.

### Go back to the original skill

The original, untouched skill (and its lean sibling, `brag-slim`) is in the upstream repository:

```bash
git clone https://github.com/latent-spaces/brag.git ~/Developer/repos/brag
rm -rf ~/.claude/skills/brag && cp -Rp ~/Developer/repos/brag/skills/brag ~/.claude/skills/brag && cp -Rp ~/Developer/repos/brag/skills/brag-slim ~/.claude/skills/brag-slim
```

The second line deletes the version you installed from this repository, so copy it somewhere first if you want to keep it.

## What's in this repository

| Path | What it is |
|---|---|
| `skills/brag/SKILL.md` | The skill: the two videos, the few hard rules, and a fast run in five steps |
| `skills/brag-taste/SKILL.md` | The open-ended skill: the agent directs, with the tools in `skills/brag/` |
| `skills/brag/references/` | What the agent reads, per step: `setup.md` (Docker), `product.md` and `pr.md` (the two paths), `style.md` (the taste guide and its menus), `build.md` (the kit and the engine), `sound.md`, `deliver.md` |
| `skills/brag/assets/launch/` | The engine (`launch-text.js`, `launch-motion.js`, `launch-ui.js`, `launch.css`), the tour kit (`launch-tour.js`, `tour.css`) and the two starters (`tour.html`, `compare.html`) |
| `skills/brag/assets/music/`, `assets/sfx/` | Bundled music (with cue files) and sound effects |
| `skills/brag/scripts/` | Music, sound, fonts, timing, check-summary and delivery scripts, all run inside Docker |
| `skills/brag/docker/Dockerfile` | The recipe for the `brag-tools:0.8.91-r4` image |
| `docs/using-brag.html` | An interactive guide to the previous version (three videos and a quick version) |
| `tests/` | The engine and kit tests, run inside the same image |

## Tests

Seven compositions, including both starters and one with scenes of its own, checked with `hyperframes lint`, with `hyperframes check` at every tween boundary (no errors and no warnings), for reading time, and for frame order (drawn forward, backward and shuffled, and compared). An eighth page is broken on purpose, and the tests pass only if the checks catch it. From the repository root:

```bash
docker run --rm --shm-size=2g -v "$PWD":/repo -w /repo brag-tools:0.8.91-r4 sh tests/run-tests.sh
```

It prints one line per check and ends with `all tests passed`. [`tests/README.md`](tests/README.md) explains each check.

## Words used here

| Word | Meaning |
|---|---|
| Hook | The first few seconds. Their job is to make people keep watching. |
| Title card | A chapter's statement typed over the product while the product blurs and dims behind it. |
| Backdrop | The slowly moving background behind the statements, drawn from your app's colours. |
| Recap, end card | The close: every feature as a tile, then your logo, name and tagline. |
| Style card | The agent's choices for this video (theme, backdrop, camera, music, sound), written in the plan. |
| Before/after sweep | A divider crossing one frame, revealing the new version over the old one. |
| Poster (frame 0) | The still people see before the video plays. |
| BPM, drop | The music's pulse in beats per minute; the strong moment where something big happens on screen. |
| LUFS | How loud something sounds. −14 is the level most platforms use. |
| Merge base | The code just before a pull request: the "before". |
| Composition, render | The web page Hyperframes turns into video; turning it into the MP4. |
| Docker image | A sealed box with all the tools inside, so nothing is installed on your Mac. |

## Credits and licence

- **The skill** is based on [latent-spaces/brag](https://github.com/latent-spaces/brag) by Shunit Haviv Hakimi, under the MIT licence. The changes in this repository are by Abdelrahman Mostafa, under the same licence. See [LICENSE](LICENSE).
- **[Hyperframes](https://hyperframes.heygen.com/)** renders the videos. It runs inside the Docker image with Chrome, FFmpeg, the Kokoro voice and GSAP; none of them are stored in this repository.
- **Music:** the five bundled tracks in `skills/brag/assets/music/` are from the "Happy Beats / Business Moves" series by [ende.app](https://ende.app/en), as shipped by the upstream project. Their licence is not documented in either project, so check ende.app's terms before you publish a video that uses them. By default /brag composes its own original music, which needs no licence.
- **Sound effects** in `skills/brag/assets/sfx/` are CC0, from Kenney.nl and OpenGameArt.
- **Fonts** are downloaded from Google Fonts when a video needs them (OFL or Apache licensed); none are stored here.

This guide describes the skills as of 16-12-26: Hyperframes 0.8.91 in the image `brag-tools:0.8.91-r4`.
