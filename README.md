# /brag

**Tell it what you're proud of. It directs the film.**

/brag is a Claude Code skill. Point it at a product, a pull request, one feature, a command-line tool or just a link to a repository, and the agent makes one finished film about it: it finds the idea, writes the words, draws the pictures, composes the music and renders the file. Every film has the same signature, words typed onto the screen with a deep key sound under each one. Everything else is the agent's call, from what the film shows to how it looks, moves, sounds and ends.

```text
/brag brag about this product
/brag brag about https://github.com/org/repo/pull/42
/brag brag about our search, and make it funny
/brag brag about https://github.com/gmilano/fast-grep-rust
```

Every tool runs inside Docker, so nothing is installed on your Mac. There are no flags: say what you want in normal words.

![Frames from three films. Top: a TODO lost in Linux, found by holding punched cards up to the light. Middle: the same tool hunting for dragons in Go's source code. Bottom: a pull request told as burning nitrate film and the safety film that replaces it.](docs/films.jpg)

*Three test films, each made by a fresh agent from one sentence. The first two are the fourth line above, asked twice: every hole in every card was read out of the index the tool really built. The third is "brag about" a pull request of 15,000 lines.*

This repository holds an improved version of [latent-spaces/brag](https://github.com/latent-spaces/brag), running Hyperframes 0.8.91 in the Docker image `brag-tools:0.8.91-r4`.

## Contents

- [Install](#install)
- [Before you start](#before-you-start)
- [What the agent is told](#what-the-agent-is-told)
- [What you can say](#what-you-can-say)
- [What you get](#what-you-get)
- [How it got fast](#how-it-got-fast)
- [How it checks its own work](#how-it-checks-its-own-work)
- [Using the tools yourself](#using-the-tools-yourself)
- [What's in this repository](#whats-in-this-repository)
- [Tests](#tests)
- [Changes](#changes)
- [Credits and licence](#credits-and-licence)

## Install

```bash
git clone https://github.com/Am0stafa/brag-video.git ~/Developer/repos/brag-video
mkdir -p ~/.claude/skills && cp -R ~/Developer/repos/brag-video/skills/brag ~/.claude/skills/
```

The first command downloads this repository; the second puts the skill where Claude Code looks for your personal skills. If you already have a `~/.claude/skills/brag`, move it somewhere else first, or old and new files mix. If you installed `brag-taste` from an earlier version, remove it: this skill does its job now. To follow this repository instead of copying it, link it: `ln -s ~/Developer/repos/brag-video/skills/brag ~/.claude/skills/`.

## Before you start

1. **Open Docker Desktop.** If Docker is off, /brag stops and asks you to start it. That is the only question it will ask you.
2. **The first run builds the tools image** (about 1.3 GB to download, 5–15 minutes). The agent reads your project while it builds. Later runs start at once.
3. **Open Claude Code in your project**, or give it a link to a repository or a pull request.

## What the agent is told

The skill is a brief, not a recipe. [`SKILL.md`](skills/brag/SKILL.md) says what should come out, four things that hold, what the agent can choose from, and what you are tired of seeing. The rest is left to it.

**What should come out:** a film a stranger understands, where the thing you're proud of is seen happening instead of being claimed, that could only be about your subject, with no second to spare.

**Four things hold, in every film:**

1. **The typing.** The first word arrives in pieces, then word by word, with one lit word that flickers until it settles, and the deep key on every piece. The rhythm and the sound never change.
2. **It's real.** Names, numbers and data come from your code, your docs, the change, or a run of the thing itself. For a tool, the agent builds and runs it in a container and films what it really printed. Say "with dummy data" if you want sample data instead.
3. **People can read it, and nobody gets hurt.** Every statement stays up long enough, and nothing flashes fast enough to trigger a seizure.
4. **Docker only.**

**The options it picks from:** ten kinds of film (a race, one real run, a before-and-after switch, a pull-back, a dive through the machine, a case with exhibits, an object, a tour of everything, a title sequence, a joke), where the words can live, worlds to take the look from, ways of moving, kinds of sound, and lengths. It can also ignore them all.

**What it avoids:** the things every generated video has, such as a glow on a dark ground, an app floating in a tilted window, three cards with icons, "Introducing", and a whoosh on every cut.

## What you can say

| Say | It changes |
|---|---|
| nothing more | everything is the agent's choice |
| "funny", "like an Apple keynote", "cinematic", "for the sprint review" | the tone |
| "show every feature", "a full demo" | a tour, chapter by chapter, for as long as it takes |
| "before and after" | the same frame, before and after the change |
| "the usual look" | the house look: statements on a living backdrop, the product rebuilt in its frame, the logo opening into it |
| "dark", "light", "in our brand colours" | the theme |
| "with a voice over", "a British male voice" | a narrator |
| "no music", "calm music", "no typing sound" | the sound |
| "vertical for Reels", "square", "20 seconds" | the format and length |
| "with dummy data", "sample data on test.com" | sample data instead of your real data |
| "mention Jira", "1,200 orders today" | goes in exactly as you said |

What you ask for beats every choice of the agent's. To change a film, just say so ("make the music calmer", "cut the middle"): the old version is kept in `versions/`.

## What you get

In `brag-output/` in your project (kept out of Git with a local exclude line):

| File | What it is |
|---|---|
| `brag.mp4` | the film, at −14 LUFS |
| `brag.jpg` | the poster, one frame of the film at full size |
| `brag-share.mp4` | a lighter copy, only when the film is over 50 MB |
| `brag-plan.md` | the facts and where each came from, the ideas, the one it chose, the shots |
| `credits.md` | the licences of anything that isn't original |
| `composition/`, `tools/` | the film's source: edit it and render again |
| `b` | the film's own command (below) |

The agent ends with what the film claims, what it left out, a line to post with it, and two or three films it didn't make, each with the sentence that gets it.

## How it got fast

Measured on an M1 Max, on one 40-second film in which every pixel moves (a product tour takes half to two thirds as long). "Before" is the same work, with the same checks, done by the previous scripts, one command a step:

| | Before | Now |
|---|---|---|
| See the whole film and measure it | 66 s: a draft render, a sheet, a flash check | 26 s: `look`, every frame |
| See one frame at full size | 4 s | 1 to 2 s |
| Compose its music | 13 s | 7 s |
| From a finished page to a finished file | 211 s, seven commands | 78 s, one: `film` |

- **It never renders to look.** `look` draws the film small in eight browsers at once, the way the renderer does, and skips the encoding.
- **Nothing is encoded twice.** The finishing step used to re-encode the whole film to change one frame.
- **More cores work.** The renderer ran four browsers by itself; on a ten-core Mac it now runs eight.
- **There is less to read.** The instructions are 41 KB in five files. They were 209 KB in twelve.

The four test films took the agent 56, 47, 39 and 31 minutes, from the sentence to the file. Most of that is thinking: in the last one, a vertical film of 22 seconds, the commands took 6 of the 31 minutes.

## How it checks its own work

- **It looks at the film, all of it, before rendering.** `b look` draws every frame at half size, puts one a second on a sheet and the biggest changes on another, and measures: can each statement be read, do words run out of the frame, does anything flash more than three times a second, where does nothing move, does any frame fail to draw, and do frames come out the same in any order (the renderer draws them out of order, in parallel).
- **It judges the sound it can't hear.** `b sound` mixes everything and says how loud each section is, which effect drowns the rest, which one nobody will hear, and whether the keys stand out.
- **It stops before a bad render.** `b film` won't render a statement nobody can read, a page that throws an error, or one with faults in its layout, contrast or files.
- **It measures the finished file:** loudness, peaks, and flashes on every frame. Nobody listens to it, so play it once before you post it.

The flash check follows WCAG 2.3.1 (three flashes a second, general and red). It is an approximation, not a certified test.

## Using the tools yourself

Every film's folder has its own command, `b`:

```bash
./b look                    # the whole film on a sheet, with everything it measured
./b look 3.2 8 4-6          # moments, and twelve frames across a stretch
./b look 8.3 --full         # one frame at full size
./b sound                   # make the sound again after editing tools/sound.json
./b shot https://your.site  # a picture of a page, for the film to use
./b film                    # check, render, finish
./b film --poster 38.5      # the same, with that moment as the poster and as the film's first frame
./b help
```

To free the space later: `docker rmi brag-tools:0.8.91-r4` removes the tools image (3.7 GB); the next run builds it again.

## What's in this repository

| Path | What it is |
|---|---|
| `skills/brag/SKILL.md` | the brief |
| `skills/brag/references/` | four guides the agent opens when it needs them: `subject.md` (finding the facts, the look and the data), `build.md` (the film kit and the typed words), `sound.md`, `house.md` (the house look and its kit) |
| `skills/brag/brag.sh` | the one command; on your Mac it only checks Docker, copies files and starts containers |
| `skills/brag/scripts/` | what runs inside the image: `studio.py` (look, sound, check, film), `grab.mjs` (fast frames), `shot.mjs` (pictures of pages), the music composer, the typing sound, the flash check |
| `skills/brag/assets/launch/` | the typing engine (`launch-text.js`), the free film kit (`film.js`), the house kit, and three starters: `film.html`, `tour.html`, `compare.html` |
| `skills/brag/assets/sfx/`, `assets/music/` | sound effects, and five bundled music tracks |
| `skills/brag/docker/Dockerfile` | the recipe for the tools image |
| `docs/films.jpg` | the picture above |
| `tests/` | the tests, run inside the same image |

## Tests

```bash
docker run --rm --shm-size=4g -v "$PWD":/repo -w /repo brag-tools:0.8.91-r4 sh tests/run-tests.sh
```

It prints a line per check and ends with `all tests passed`. [`tests/README.md`](tests/README.md) explains each one.

## Changes

### 17-12-26

Four test films, each made by a fresh agent with nothing but the skill and one sentence, and what each got stuck on:

- **One skill.** `brag-taste` and its sibling are one brief now: the outcome, four firm rules, options, and what to avoid. The agent decides the rest. The instructions are five files instead of nine, half as long.
- **One command.** Every film's folder has `b`, in place of a dozen Docker lines: `look`, `edit`, `sound`, `check`, `film`, `fonts`, `shot`, `add`.
- **A film kit** (`film.js`): words placed by where they end up, cameras over a flat world and in space, a cursor, paper grain, light, and files loaded before the first frame. Everything a film draws is a function of its time.
- **Music in the film's own chords**, with its own arpeggio and drums, composed in half the time.
- **Errors can't slip through.** A film that fails while drawing, a statement nobody can read, words that run out of the frame, a sound nobody will hear: each is named before anything is rendered.
- **The typing is held by a test.** Its rhythm and its key sound have the same fingerprints as before all this.

### 16-12-26

`brag-taste`, a second skill with no set story or look; the typing became a rule; checks for flashing, for frames that depend on the order they are drawn in, and for the reading time of any text.

### 14-12-26

A tour kit with two starters (`tour.html`, `compare.html`), real data by default, and fixes from a 21-chapter product film.

### 01-10-26 and 30-09-26

The bare logo, the living backdrop, the recap and the end card; a kit for product screens, the reading-time table and the check summary.

### Go back to the original skill

The original, untouched skill is in the upstream repository:

```bash
git clone https://github.com/latent-spaces/brag.git ~/Developer/repos/brag
```

Copy its `skills/brag` folder to `~/.claude/skills/`, after moving the one from this repository somewhere else.

## Credits and licence

- **The skill** is based on [latent-spaces/brag](https://github.com/latent-spaces/brag) by Shunit Haviv Hakimi, under the MIT licence. The changes in this repository are by Abdelrahman Mostafa, under the same licence. See [LICENSE](LICENSE).
- **[Hyperframes](https://hyperframes.heygen.com/)** renders the films. It runs inside the Docker image with Chrome, FFmpeg, the Kokoro voice and GSAP; none of them are stored in this repository.
- **Music:** films get their own original music, which needs no licence. The five bundled tracks in `skills/brag/assets/music/` are from the "Happy Beats / Business Moves" series by [ende.app](https://ende.app/en), as shipped by the upstream project. Their licence is not documented in either project, so check ende.app's terms before you publish a film that uses them.
- **Sound effects** in `skills/brag/assets/sfx/` are CC0, from Kenney.nl and OpenGameArt.
- **Fonts** are downloaded from Google Fonts when a film needs them (OFL or Apache licensed); none are stored here.
