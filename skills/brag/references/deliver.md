# Check, look, render, deliver

## 1. Check

`hyperframes check` (setup.md) must report 0 errors; read it through `check_summary.py`.
build.md, "When check fails", has the usual causes. Warnings about deliberate layering or a veiled
page are fine; say nothing about them. `check` audits structure, not looks: the next step looks.

## 2. Look: one snapshot pass

Take one frame at each moment that matters, in batches of about 30 (`--at` with a list):

- the hook's statements and the logo landing;
- each title card, mid-way;
- each chapter's busiest moment: the dialog open, the counter landed, the sheet in, the sweep
  half-way, the camera pushed in;
- the recap with all tiles in, and the settled end card.

`launch_events.cjs` prints when each chapter's title card starts, when the product is clear (`u`)
and when its use ends: pick times from those. Look at the contact sheets, then at a single frame
only where something looks off. What real runs caught here and `check` didn't: a chart that never
drew (a closure reading a reassigned variable), a sheet with table rows painted over it, a camera
pushed in on the wrong half of the change, a stray space before a comma, a grey title card over a
white page. Fix, re-take only the fixed moments, and delete `composition/snapshots/` before
rendering.

## 3. Share copy and credits

- `share-copy.txt`: one to three lines, postable as they are. Product: two or three of the video's
  own statements, then the name. PR: what a person can now do, then `#42 · in review` or
  `Shipped in #42`.
- `credits.md` (sound.md, "Credits").

There is no privacy scan: the videos are the user's own and show real data by default. If the
user asks for one ("check nothing private is in it"), `scan_text.py --terms <file>` with `deny:`
lines finds those terms in the composition, the plan and the share copy.

## 4. Render, in the background

Run the render command (setup.md) in the background; it takes about real time. Then review the
real file once, a frame every 6 s:

```bash
docker run --rm -v "<skill-dir>/scripts":/skill:ro -v "$OUT":/work -w /work brag-tools:0.8.91-r4 python3 /skill/contact_sheet.py --video brag.mp4 --every 6 --out review/overview.png
```

## 5. Sound, poster, loudness

```bash
docker run --rm -v "<skill-dir>/scripts":/skill:ro -v "$OUT":/work -w /work brag-tools:0.8.91-r4 python3 /skill/audio_report.py brag.mp4 --sections <the plan's sections, e.g. 0-9,9-116.5,116.5-124.5>
docker run --rm -v "<skill-dir>/scripts":/skill:ro -v "$OUT":/work -w /work brag-tools:0.8.91-r4 python3 /skill/finalize.py --video brag.mp4 --poster-at <a settled frame that names the product> --loudnorm -14
docker run --rm -v "<skill-dir>/scripts":/skill:ro -v "$OUT":/work -w /work brag-tools:0.8.91-r4 python3 /skill/audio_report.py brag.mp4 --hits tools/typing-placed.json
docker run --rm -v "<skill-dir>/scripts":/skill:ro -v "$OUT":/work -w /work brag-tools:0.8.91-r4 python3 /skill/flash_check.py brag.mp4
```

- Before finalizing, the total is usually around −20 LUFS (about −14 when the score plays alone at full volume); that's expected. Look for a section far
  louder or quieter than its neighbours, a silent stretch, or true peaks above −1 dBTP.
- The poster: the settled end card (product) or the after with the feature's name (PR).
  `finalize.py` bakes it as frame 0, normalises to −14 LUFS, and checks nothing else changed; if a
  check fails it keeps the original and says why.
- `flash_check.py` must say `ok` on the final file: a draft render blurs flicker away and can pass where
  the delivery render fails. A `FLASHES` line names the seconds and the part of the screen: hold each state longer, bring the
  colours closer in brightness, or shrink the area, then render again.
- The typing must be heard on the final file: a typical hit at or above the 85th percentile, within
  20 ms. If not, raise `--duck-db` (up to 6) and rebuild the typing, render and finalize again.

## 6. Tell the user

- Where the video is: `open <output-dir>/brag.mp4`.
- One sentence on what it does creatively; what it claims (a PR: its number and state).
- That every coverage item is on screen; the motion and style choices you made on your own (so any
  can be switched off in one sentence); anything the product's docs say works differently in
  production.
- That the audio was checked by measurement, not by ear.
- Retained: the image (setup.md, "Retained resources"); in a Git repo, the local exclude line.
- For a PR: the `gh pr comment` command; never post it yourself.

**Want another version?** 3–5 ideas for this video, each with the sentence to say: another format
for where it will be posted ("make it vertical for Reels"), the next-best flavour ("try it like an
Apple keynote"), a voice over, the other theme, its own chapter for a feature shown in a group, an
on-screen note the docs suggest. **Noticed in the product:** real problems you saw while rebuilding
its screens (a mismatched title, a label that overflows, a contrast failure), with the file. Leave
it out when there are none.
