# Setup: everything in Docker

Nothing gets installed on the host, and no downloaded or generated code runs there. Every tool
lives in one image, `brag-tools:0.8.91-r4`: the Hyperframes CLI, Chrome for rendering, FFmpeg,
Python (NumPy, SciPy, Pillow) for the music, sound and review scripts, the Kokoro voice, GSAP and
blank compositions to start from.

| On the host | In the image |
|---|---|
| `docker`, `git` (read history, fetch a PR; never switch the user's branch), `gh`, `curl` (download only), `open` | `hyperframes` (lint, check, snapshot, tts, render), `ffmpeg`, `ffprobe` |
| `ls`, `cp`, `mv`, `mkdir`, `rm` (this run's files), `cat`, `head`, `grep`, `sed`, `find`, `wc`, `jq`; your Read/Write/Edit tools | `python3`, `node`, `npm`, `perl`: the skill's scripts and anything you write |

Never run an interpreter on the host, even for a one-line edit (`perl -pi -e`, `python3 -c`,
`node -e`): edit with your Edit tool or `sed`, or run the script in the container. Helper
agents don't know this rule; brief them with the read-only template in product.md.

Names below: `<skill-dir>` is this skill's folder (printed as "Base directory for this skill"),
`$OUT` the absolute output folder, `$PROJECT` the project root. Shell variables don't survive
between tool calls, so write the values out each time, quote every path, and brace a variable
before a colon (`"${OUT}:x"`; zsh reads `"$OUT:x"` as a history modifier).

## Preflight: the very first thing

```bash
docker info >/dev/null 2>&1 && echo "docker ok" || echo "Docker is not running"
docker image inspect brag-tools:0.8.91-r4 >/dev/null 2>&1 && echo "image ok" || echo "image missing"
```

- Docker off: ask the user to start Docker Desktop. That is the one blocking question.
- Image missing: start the build **in the background right away** and keep working on the
  gathering and the plan while it builds (5–15 minutes and about 1.3 GB the first time):

```bash
docker build -t brag-tools:0.8.91-r4 "<skill-dir>/docker" > "$OUT/tools/docker-build.log" 2>&1; echo "exit $?"
```

  Read the end of the log when it finishes: `echo` reports its own exit, not the build's, so
  check `docker image inspect` again before the first container command.
- Hyperframes' own skills are not needed; the references here and the tour kit cover the build.

## Commands

**Create the composition** (offline; GSAP is already in `assets/vendor/`). Use `portrait`
(1080×1920) or `square` for other formats. Make sure `composition/` doesn't exist yet: an earlier
`mkdir` makes the copy silently do nothing.

```bash
docker run --rm -v "$OUT":/out brag-tools:0.8.91-r4 sh -c 'test ! -e /out/composition && cp -R /opt/brag/templates/landscape /out/composition && echo created'
mkdir -p "$OUT/composition/assets/launch" && cp "<skill-dir>"/assets/launch/*.js "<skill-dir>"/assets/launch/*.css "$OUT/composition/assets/launch/"
cp "<skill-dir>/assets/launch/tour.html" "$OUT/composition/index.html"    # or compare.html for a PR brag
```

**Fonts.** The project's own font files first (`public/fonts/`, `@fontsource` packages); else
Google Fonts, downloaded once into the composition. It prints `@font-face` rules: paste them into
the composition's own `<style>` (the checker only sees in-file rules) and delete the `fonts.css`
it writes. The files are the `latin` subset: symbols such as ⌘, → and ▾ are not in it, and
`launch_events.cjs` lists any character a fallback font would draw.

```bash
docker run --rm -v "<skill-dir>/scripts":/skill:ro -v "$OUT":/work -w /work brag-tools:0.8.91-r4 python3 /skill/fetch_fonts.py --font "Inter:400,500,600,700" --font "Geist Mono:400,500" --out composition/assets/fonts
```

**Icons.** If the product uses an open icon set (Tabler, Lucide, Heroicons), download the exact
icons it uses as SVG with `curl` (for example
`https://unpkg.com/@tabler/icons@<version>/icons/outline/<name>.svg`) into `tools/icons/`, and
paste their paths into the composition. Nothing downloaded runs.

**Lint, check, snapshot** (in the composition folder; Chrome needs shared memory):

```bash
docker run --rm --shm-size=2g -v "$OUT":/work -w /work/composition brag-tools:0.8.91-r4 hyperframes lint
docker run --rm --shm-size=2g -v "$OUT":/work -w /work/composition brag-tools:0.8.91-r4 sh -c 'hyperframes check --json > ../tools/check.json'
docker run --rm -v "<skill-dir>/scripts":/skill:ro -v "$OUT":/work -w /work brag-tools:0.8.91-r4 python3 /skill/check_summary.py tools/check.json --events tools/launch-events.json
docker run --rm --shm-size=2g -v "$OUT":/work -w /work/composition brag-tools:0.8.91-r4 hyperframes snapshot --at 1.2,3.5,8.3 --no-end
```

`snapshot` empties `composition/snapshots/` on every run and writes `contact-sheet-*.jpg`; copy
what you want to keep into `review/`, and delete the folder before rendering.

**The timing and the event log** (run it after every change to the timeline):

```bash
docker run --rm --shm-size=2g -v "<skill-dir>/scripts":/skill:ro -v "$OUT":/work -w /work brag-tools:0.8.91-r4 node /skill/launch_events.cjs composition/index.html tools/launch-events.json
```

It prints the reading-time table, the tour's chapters (title card, product clear, use ends), the
ending (`DURATION` when `data-duration` is too short or too long), any `GLYPHS` the embedded fonts
can't draw, and every engine warning or script error.

**Render** (name the container so it can be found and stopped; run it in the background):

```bash
docker run --rm --name brag-render-<subject> --shm-size=4g -v "$OUT":/work -w /work/composition brag-tools:0.8.91-r4 hyperframes render --quality delivery --fps 30 --output ../brag.mp4
```

On an M1 Max a delivery render runs at about real time: 218 s of video with 28 rebuilt screens took
4.5 minutes. `--quality draft` is faster for a check.

**The skill's scripts** mount read-only: `-v "<skill-dir>/scripts":/skill:ro -v "$OUT":/work -w /work`.

| Script | Job |
|---|---|
| `launch_events.cjs` (node) | reading time (the engine's statements, and any text marked `data-read`), chapters, ending, glyphs, warnings; with an output file, the event log |
| `frame_order.py` | the same moments drawn forward and backward, compared by pixels: for a canvas, WebGL or any scene of your own, which `check` can't judge |
| `compose_score.py` | original music from a plan of sections |
| `typing_track.py` | the deep key on every typed piece, and the music ducked under it |
| `sfx_tags.py` | the sound-effect `<audio>` tags from `tools/sfx.json` and the event log |
| `make_sfx.py`, `clean_sound.py` | generated effects; a cleaned public-domain recording |
| `check_summary.py` | `hyperframes check --json`, grouped by kind and moment |
| `contact_sheet.py` | many frames of a video on one image |
| `scan_text.py` | `--list-text` for the claims check; `--terms` to find given terms, only when asked |
| `audio_report.py` | loudness and balance; `--hits` checks the typing is heard |
| `flash_check.py` | flashes in the rendered video, against the limit of three a second (photosensitive epilepsy) |
| `finalize.py` | poster as frame 0 (or `--keep-first-frame`), loudness to −14 LUFS, checks nothing else changed |
| `fetch_fonts.py`, `css_colors.py` | Google Fonts into the composition; `oklch()`/`hsl()` tokens to hex |
| `verify_rig.py`, `compact_audio_data.py` | a raster logo cut into parts; audio-reactive data |

## Traps (all hit in real runs)

- **Shared memory:** `--shm-size=2g` for Chrome, `4g` to render; the default makes it crash or hang.
- **One container, many commands:** add `-e HYPERFRAMES_NO_UPDATE_CHECK=1`, or a background
  self-update breaks the next command.
- **Contrast is measured only on hex and `rgb()`:** convert `oklch()`/`hsl()` tokens with
  `css_colors.py --file` and use hex.
- **A loop that reads lines** (`while read …`) loses the rest of them to a command inside it that reads
  its input (`hyperframes render`, the Python scripts): end that command with `< /dev/null`.
- **Piping into a container** needs `docker run -i`; without it stdin is silently empty.
- **Preview:** `hyperframes preview` isn't reachable from the Mac; review with snapshots.
- **A blank snapshot** (white with only emoji) is a glitch: re-take that moment alone.
- **Frames from the video** for review: go through RGB (`scale=in_color_matrix=bt709:in_range=tv,format=rgb24`,
  PNG), or saturated brand colours shift; the scripts already do.
- **zsh:** a word starting with `=` is expanded (quote it); arrays count from 1 (keep paired lists
  in a JSON file for a script, not in a shell loop).
- **Stopping work:** stop only the container this run named (`docker ps`, then `docker stop
  brag-render-<subject>`); never kill by name or pattern.
- **The output folder** is often over 100 MB (uncompressed WAV): keep it out of Git (SKILL.md).

## Retained resources

Tell the user at the end: the image `brag-tools:0.8.91-r4` (about 3.7 GB; `docker rmi
brag-tools:0.8.91-r4`) and the build cache (`docker builder prune`, which affects all build cache).

## Upgrading Hyperframes

Change `ARG HYPERFRAMES_VERSION` in `docker/Dockerfile`, bump the tag (`0.9.x-r1`), rebuild, update
the tag in these references, and run the tests (`tests/README.md` in the repository) before using it.
