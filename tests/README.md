# Tests

They run inside the same Docker image the skill uses, never on your Mac. From the repository root:

```bash
docker run --rm --shm-size=4g -v "$PWD":/repo -w /repo brag-tools:0.8.91-r4 sh tests/run-tests.sh
```

One block per test, a line per check, then `all tests passed` with exit code 0 (the exit code is the number of failed checks). It takes a few minutes. Add names to run only some of them: `sh tests/run-tests.sh studio typing`. You need the image: the skill builds it on its first run, or `bash skills/brag/brag.sh setup` does.

## The film tools

| Test | What it proves |
|---|---|
| `studio` | a whole film made from the free starter the way an agent makes one: `fonts`, `sound`, `look`, `film`. The font rules and the audio tags land in the page, a section off the beat is moved and said so, the typing is heard, the film has the right size and number of frames, frame 0 is the poster and frame 1 is not, the loudness is −14 LUFS with no peak over −1 dBTP, and the credits name what was used |
| `typing` | the typing hasn't changed: the key sound, a track of every kind of key, and the time of every piece in four statements have the same hashes as in `typing.sha256`, which was made from the version on `main` |
| `flash` | `flash_check.py` on six clips with a known answer: a strobe over the whole frame, one over a corner and a red one must be caught; a slow blink, a tiny light and a faint flicker must pass |
| `unsafe` | a page broken on purpose: a canvas that adds to its last frame, and two texts nobody could read. `look` must catch all three, and `film` must refuse to render it. Hyperframes' own check reports 0 errors on that canvas |
| `broken` | a film whose drawing throws an error for a third of a second, and whose script runs before the page is there. `look` must name the moment, and `film` must refuse |
| `files` | no kit file holds the words `</script`, which would end the page's script early once the renderer puts the file inside it |

If you change the typing on purpose, look at the difference the `typing` test prints, then replace the hashes.

## The engine and the kits

Each page is built from the Hyperframes blank template with the current engine (`skills/brag/assets/launch/`).

| Page | What it covers |
|---|---|
| `compositions/free.html` | scenes of its own (a WebGL shader, a canvas, an SVG line) with typed statements on a small stage over them, and a plain label marked `data-read`. Also looked at with `look`, which compares its frames by pixels |
| `compositions/kit.html` | the product-screen kit: a 1280×720 console at 1.5× with a dialog, typing, counters, a status swap, labels cut with "…", a cursor with clicks, a phone tap, a wall of 24 screens, an app icon in the lockup |
| `compositions/transitions.html` | a statement that stays and gives way to the next, then a focus pull and a circle reveal between scenes whose text sits in the same place |
| `compositions/marks.html` | the product's mark in every form: the bare logo, an app icon with its own tile, a gradient tile, the older "pop" landing, the brand orb |
| `compositions/backdrops.html` | the living backdrop: slats, aurora and grid under lit words and slots, a cut and a focus pull between them, the music's pulse, one backdrop shared by a whole world |
| `../skills/brag/assets/launch/tour.html` | the tour starter: the logo opening into a browser, three chapters with title cards, a dialog, a side sheet, counters, the recap and the end card |
| `../skills/brag/assets/launch/compare.html` | the before-and-after starter: the old screen, the change named, the sweep, the new behaviour in use, the close |

Each must pass four checks:

1. `hyperframes lint` passes.
2. `hyperframes check`, sampled at every tween boundary, finds no errors and no warnings.
3. Every statement can be read (about 0.3 s a word, and at least 1.2 s after the last word lands).
4. The same frames drawn forward, backward and shuffled look the same, element by element (`seek-test.cjs`). The renderer draws frames out of order in parallel, so this is what "seek-safe" means in practice.

## When one fails

- **No network in the container:** the font download fails, and the script says so.
- **Without `--shm-size`,** Chrome can crash or hang.
- A failed check prints its details. The last run's results stay in `tests/.work/<name>/`; Git ignores that folder.
