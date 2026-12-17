# Sound

Everything you decide goes in `tools/sound.json`. `b sound` makes it, places it in the page, dips the
music under every key, and tells you whether the keys are heard. Nobody here can listen, so it
measures. The typing needs nothing from you: it follows the words.

```json
{
  "music": {
    "bpm": 112, "style": "pulse", "chords": ["Dm9", "Bbmaj7", "F/A", "C"], "arp": "skip", "drums": "half", "volume": 0.45,
    "sections": [
      { "start": 0, "energy": 0, "role": "hook" },
      { "start": 6.4, "energy": 2 },
      { "start": 17.1, "energy": 1, "role": "break" },
      { "start": 21.4, "energy": 2, "role": "build" },
      { "start": 23.6, "energy": 3, "chords": ["Bbmaj7", "C", "Dm", "F"] },
      { "start": 34.3, "energy": 1, "role": "resolve" } ],
    "hits": [{ "t": 6.43, "kind": "impact" }]
  },
  "effects": [
    { "src": "impact/impactSoft_medium_001", "events": "hit", "volume": 0.5 },
    { "src": ["keyboard/keypress-004", "keyboard/keypress-007"], "events": "key", "volume": 0.3, "min_gap": 0.09 },
    { "src": "tools/paper.wav", "t": [3.1, 9.8], "volume": 0.4 }
  ]
}
```

## Music

Written for this film, from the plan above: original, so it needs no licence, and the same plan gives
the same file. Leave `"music"` out for a film that only has its own sounds.

- **Sections** need a `start`; each runs to the next. They move to the nearest beat (`b sound` says
  when), so put the film's big moments on the beat too: at 120 BPM a beat is 0.5 s, at 112 it is 0.536.
- **Energy** 0 a held chord · 1 and a pulse · 2 and drums, bass · 3 and bells, a lead. **Roles**: `hook`
  (tension), `build` (a riser and a snare roll into the next section, which lands as the drop), `break`
  (the drums leave), `resolve` (the last chord rings).
- **Style** `pulse` electronic, precise · `cinematic` pads, toms, booms · `warm` plucks, claps, shakers ·
  `minimal` nearly nothing, with room for a voice.
- **Chords** are yours: a bar each, round and round. Triads, `m 7 maj7 m7 9 maj9 m9 add9 sus2 sus4 6 dim aug`,
  and a bass with `/`. Without them you get a plain loop in `"key"` and `"mode"`, which is what every other
  film has.
- **arp** `wave up down broken rock skip pulse`, a list of steps (`[0, 2, null, 3]`), or `false`. **drums**
  `four half none`. A section can have its own `chords`, `arp` and `drums`, and a `gain` in dB (`-3` turns it down).
- **bpm** 84–100 is calm, 108–124 walks, 126–140 runs. It needn't be round: pick it so a bar is as long as
  something in the film.
- **Hits**, on any moment: `impact`, `boom`, `crash`, `riser` (it ends at `t`). **`"duck"`**: `[{ "start": 9, "end": 12,
  "db": -40 }]` turns the music down, or off, for a stretch.
- Shape it like the film: quiet where it's thinking, a real drop where the proud thing lands, silence if
  silence is stronger. A track of the user's own: `"music": { "file": "assets/music/theirs.mp3", "volume": 0.4 }`.
- `/skill/assets/music/` has five cheerful corporate loops. Their licence is undocumented: only if asked for that.

## Effects

`src` is a file of yours (`tools/…`, `assets/…`) or a name from the skill's library, without its
ending; a list of them is played in turn, one for each moment. `t` is a time or a list; `events` takes every
moment of a kind: your own `film.cue("hit", t)`, or the kit's `click`, `key`, `tap`, `select`. `min_gap` skips
moments that come too soon after the last. `volume` runs from 0 to 1, beside music at 0.45 and keys at full: 0.2
for something that repeats, 0.5 for something that lands. Few and quiet beats many: give a sound to what the
viewer sees touch something.

| For | Use |
|---|---|
| a click, a press | `ui/click2`, `interface/click_003`, `interface/switch_007` |
| keys in a field | `keyboard/keypress-001` … `-032`, several in a list |
| something landing | `impact/impactSoft_medium_000` … `_004`, `impact/impactWood_light_000` |
| heavy, metal, glass | `impact/impactSoft_heavy_*`, `impact/impactMetal_light_002`, `impact/impactGlass_light_001` |
| paper, cards, rows | `casino/card-slide-1` … `-8`, `casino/card-place-1`, `casino/card-fan-1` |
| a result, a bell | `interface/bong_001`, `impact/impactBell_heavy_000` |
| an error | `interface/error_005`, `interface/glitch_002` |

Anything else, make: `b run python3 /skill/scripts/make_sfx.py whoosh --out tools/whoosh.wav --dur 0.5` (also
`riser boom impact blip tick shimmer wingbeats glitch hum crackle scribble bleep whistle`), or write your own with NumPy in `tools/` (a
machine's hum, a pen, the wind) and name the file. `assets/sfx/sfx-analysis.md` lists every file's length
and how harsh it is.

## A voice

Only when asked. Write it first, because it sets the pace: short spoken sentences, about 2.5 words a
second, that add to the screen instead of reading it out.

```json
"voice": [{ "t": 1.2, "say": "Every refresh wiped your filters.", "as": "af_heart" }]
```

Voices: `af_heart`, `af_nova`, `am_michael`, `am_adam`, `bf_emma`, `bm_george`. The music drops under each
line by itself, and the keys get quieter. Use the `minimal` style.

## What it prints

A row for each section with everything in it, against the whole film: a section that should feel bigger
should be louder than the one before it. Then any effect that drowns what's around it, or that nobody will
hear. Then `typing heard`, which must say so; if it says `BURIED`, add `"typing": { "duck": 6 }`.
(`"typing": false` silences the keys: only when the user asks for no typing sound.)
The finished film is brought to −14 LUFS, so balance the parts and leave the total alone.
