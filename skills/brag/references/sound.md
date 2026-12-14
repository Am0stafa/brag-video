# Sound

Music under everything, a deep key on every typed piece, and soft sounds on the product's real
actions, unless the prompt says otherwise ("no music", "silent", "with a voice over"). Compose the
music only after the reading-time table is all `ok`: it is written to the locked times.

## Music: compose it for this video

`compose_score.py` writes original music (synthesised, no licence needed; the same plan gives the
same file) from a plan of sections, mastered to −14 LUFS, with an exact cue file.

| Style | Sounds like | Good for |
|---|---|---|
| `pulse` | an always-on arpeggio, data blips, four on the floor | the launch look; developer, security, data, AI products |
| `cinematic` | big pads, low toms and booms, a slow arpeggio | trailers, dramatic reveals, a dark product |
| `warm` | bright plucks, soft kick, claps and shakers (best in a major key) | consumer, playful, friendly products |
| `minimal` | pads and a soft pluck, almost no drums, a gap for speech | under a voice over, keynote calm |

Energy: `0` pad only · `1` + arpeggio · `2` + drums and bass · `3` + bells and lead. Roles: `hook`
(tension), `build` (riser and snare roll into the next section: the drop), `break` (drums out),
`resolve` (the last chord rings). Hits: `impact`, `boom`, `crash`, `riser` (ends at `t`).

Energy maps that worked, to vary with taste:

- **Product brag:** hook `0` → `1 build` into the logo's opening → `2` through the tour, with a
  `break` under one quiet or "trust" chapter and a `2 build` out of it → `3 build` into the recap →
  `3` recap → `1 resolve` under the end card. An `impact` on the opening, a `crash` on the recap.
- **PR brag:** `0 hook` under the problem → `1` under the before (keep it a little flat; that's the
  point) → a `build` that drops exactly on the switch → `2`–`3` under the after → `1 resolve`.

```json
{ "duration": 218.5, "bpm": 120, "key": "A", "mode": "minor", "style": "pulse", "seed": 3,
  "sections": [
    {"start": 0, "end": 6, "energy": 0, "role": "hook"},
    {"start": 6, "end": 9, "energy": 1, "role": "build"},
    {"start": 9, "end": 116.5, "energy": 2},
    {"start": 116.5, "end": 122.5, "energy": 1, "role": "break"},
    {"start": 122.5, "end": 124.5, "energy": 2, "role": "build"},
    {"start": 124.5, "end": 206.5, "energy": 2},
    {"start": 206.5, "end": 208.5, "energy": 3, "role": "build"},
    {"start": 208.5, "end": 214.5, "energy": 3},
    {"start": 214.5, "end": 218.5, "energy": 1, "role": "resolve"} ],
  "hits": [{"t": 9.0, "kind": "impact"}, {"t": 208.5, "kind": "crash"}] }
```

```bash
docker run --rm -v "<skill-dir>/scripts":/skill:ro -v "$OUT":/work -w /work brag-tools:0.8.91-r4 python3 /skill/compose_score.py tools/score.json --out composition/assets/music/score.wav --cues tools/score.cues.json
```

Sections are contiguous on the beat grid (120 BPM: a beat is 0.5 s). Its report replaces listening:
about −14 LUFS, true peak ≤ −1 dBTP, the hook quieter than the main sections, each rise in energy
louder. 120–128 BPM suits the launch look; 90–100 a keynote; a minor key is darker, a major one
brighter. A new `seed` changes details, not levels. Pass the plan's tempo to `LaunchText.music`.

**Bundled tracks** (`<skill-dir>/assets/music/`, "Happy Beats / Business Moves", cues in
`cues/*.json`) are upbeat corporate loops of 1:00–2:44, licence undocumented: use one only when the
user asks for that feel, and never for a video longer than the track.

## The typing sound

Once the timeline is final, save the event log (setup.md) and build one track with a deep key hit
per typed piece, and a copy of the music that dips 4 dB under every hit:

```bash
docker run --rm -v "<skill-dir>/scripts":/skill:ro -v "$OUT":/work -w /work brag-tools:0.8.91-r4 python3 /skill/typing_track.py tools/launch-events.json --out composition/assets/sfx/typing.wav --music composition/assets/music/score.wav --music-volume 0.45 --duck-music composition/assets/music/score-ducked.wav --placed tools/typing-placed.json --transitions --cues tools/score.cues.json
```

`--transitions` adds soft whooshes on scene openings and a small pop when the logo lands, skipping
any the music already hits. With a voice over add `--under-voice`. Changing any statement's time
means running both commands again.

## Effects on the product's actions

List them in `tools/sfx.json` by event kind (`click`, `key`, `select`, `tap`, `wipe`) or by time,
and let `sfx_tags.py` write the tags:

```json
[
  {"src": "assets/sfx/ui/click2.ogg", "events": "click", "volume": 0.5},
  {"src": ["assets/sfx/keyboard/keypress-004.wav", "assets/sfx/keyboard/keypress-007.wav", "assets/sfx/keyboard/keypress-010.wav"], "events": "key", "volume": 0.32, "min_gap": 0.09},
  {"src": "assets/sfx/impact/impactSoft_medium_001.ogg", "t": [12.4], "volume": 0.5}
]
```

```bash
docker run --rm -v "<skill-dir>/scripts":/skill:ro -v "$OUT":/work -w /work brag-tools:0.8.91-r4 python3 /skill/sfx_tags.py tools/sfx.json --events tools/launch-events.json --into composition/index.html
```

Copy each file it names from `<skill-dir>/assets/sfx/` into `composition/assets/sfx/` first.
Sound palettes to choose from (`assets/sfx/sfx-analysis.md` lists safe picks and harsh files):

| Palette | Clicks | Typing in fields | Moments |
|---|---|---|---|
| soft (default) | `ui/click2.ogg` 0.5 | `keyboard/keypress-*` 0.3 | `impact/impactSoft_medium_*` on reveals |
| crisp | `interface/click_003.ogg` 0.45 | keypress 0.35 | `interface/bong_001.ogg` on results |
| playful | `interface/drop_00*.ogg` | keypress 0.35 | `casino/card-slide-1.ogg` on rows, a chime on success |
| minimal | clicks only | none | none |

`select` events fire whenever a highlight moves, including the sidebar's while a title card types:
give them a sound only if you filter out those times, or leave them silent. Generate anything
missing with `make_sfx.py` (`whoosh`, `riser`, `boom`, `impact`, `blip`, `tick`, `shimmer`,
`wingbeats`, `glitch`).

## Wiring and levels

```html
<audio id="music" src="assets/music/score-ducked.wav" data-start="0" data-duration="<len>" data-track-index="10" data-volume="1"
  data-automation='{"version":1,"lanes":[{"target":"volume","points":[{"t":0,"v":0},{"t":0.3,"v":0.45},{"t":<len-2>,"v":0.45},{"t":<len>,"v":0}]}]}'></audio>
<audio id="typing" src="assets/sfx/typing.wav" data-start="0" data-duration="<len>" data-track-index="11" data-volume="1"></audio>
<!-- sfx:begin -->
<!-- sfx:end -->
```

Music on track 10 at 0.45 (pass the same level to `typing_track.py --music-volume`), typing on 11,
effects from 12 up (sfx_tags picks free tracks), voice lines from 20. Paths are relative to
`composition/`. `finalize.py` sets the final loudness, so balance the parts, not the total.

## Voice over (only when asked)

Write it first: it sets the pace. Short spoken sentences that add to the screen, never read it out;
about 2.5 words a second. One file per scene, then time the scenes to the real audio:

```bash
docker run --rm -v "$OUT":/work -w /work brag-tools:0.8.91-r4 hyperframes tts "Every refresh wiped your filters." --voice af_heart -o composition/assets/voice/vo-01.wav
```

Voices: `af_heart` (default), `af_nova`, `am_michael`, `am_adam`, `bf_emma`, `bm_george`, and
Spanish, French, Japanese and Mandarin ones. Use the `minimal` music style, dipped to 0.12–0.15 under
each line (`duck` windows in the score plan), the voice at 1.0 on its own track per line.

## Credits

`credits.md` lists every file that isn't original and isn't the project's: bundled effects (CC0,
Kenney), fonts and their licences, downloaded icons (their licence), any sourced recording. Composed
music and generated effects are original.
