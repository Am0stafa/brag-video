#!/usr/bin/env python3
"""Everything between a composition and a finished film, one command each.

Runs inside the brag-tools image, in the film's folder (brag.sh starts it: `<film>/b look`).

  look                     the whole film, seen in seconds: a frame a second on a sheet, its biggest
                           changes on another, the reading times, the pace, stretches where nothing
                           moves, flashes, frame order, errors
  look 3.2 8 12.5          these moments, larger         look 4-6     twelve frames across a stretch
                           (each in a file of its own, named after its moments)
  look 8.3 --full          one moment at full size       --crop x,y,w,h  only that part of it
  sound                    tools/sound.json -> the music, the typing, the effects, the voice, and
                           their tags in the page
  check                    Hyperframes' own audit of the page: layout, overlaps, contrast, errors
  film [--poster 38.5]     sound if it is stale, check, render, loudness, and proof of each. With --poster
                           that moment is also the film's first frame: the still people see before play
  fonts "Inter:400,700" …  Google Fonts into the composition, with their @font-face rules
  shot <page>              a picture of a web page, a local site or a folder of HTML (shot.mjs has its options)
  add three [--also glob]  an npm package's browser files into assets/vendor/

`look` draws small: a half-size frame costs a third of a full one and needs no encoding, so it sees every
frame of a film in a fraction of the time a render takes. `film` renders at full size, once.
"""
import argparse
import concurrent.futures as cf
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
COMP, PAGE = "composition", "composition/index.html"
EVENTS = "tools/launch-events.json"
SOUND, SOUND_STATE = "tools/sound.json", "tools/.sound-state.json"
BEGIN, END = "<!-- sound:begin -->", "<!-- sound:end -->"
FONTS_BEGIN, FONTS_END = "/* fonts:begin */", "/* fonts:end */"
SMALL = 480         # px along the long side of the pictures on a sheet, and of those measured
CELL = 5            # px of such a picture averaged into one cell for the measurements
WORKERS = max(2, min(10, (os.cpu_count() or 4) - 2))
QUIET_ENV = dict(os.environ, HYPERFRAMES_NO_UPDATE_CHECK="1", HYPERFRAMES_NO_AUTO_INSTALL="1")


def die(msg):
    sys.exit(f"brag: {msg}")


def say(label, text):
    print(f"{label:<9} {text}", flush=True)


def page():
    if not os.path.isfile(PAGE):
        die(f"no {PAGE} here: make the film's folder with `brag.sh new <folder>` first")
    return open(PAGE, encoding="utf-8").read()


def info(html=None):
    html = html or page()
    tag = re.search(r'<[^>]*\bdata-composition-id="[^"]*"[^>]*>', html, re.S)
    if not tag:
        die("index.html has no element with data-composition-id")

    def attr(name, fallback=None):
        m = re.search(r'\b' + name + r'="([^"]*)"', tag.group(0))
        return m.group(1) if m else fallback
    if not attr("data-duration"):
        die("the root element has no data-duration")
    return {"dur": float(attr("data-duration")), "w": int(attr("data-width", 1920)), "h": int(attr("data-height", 1080))}


def stamp(t):
    return f"{int(t // 60)}:{t % 60:05.2f}" if t >= 60 else f"{t:.2f}"


def span(a, b):
    return f"{stamp(a)}–{stamp(b)} s"


def digest(*parts):
    h = hashlib.sha256()
    for p in parts:
        h.update(p if isinstance(p, bytes) else str(p).encode())
    return h.hexdigest()[:16]


# ------------------------------------------------------------------ frames

def grab(passes):
    """Run grab.mjs; returns (folder, result). The folder holds <pass>/<index>.jpg."""
    out = tempfile.mkdtemp(prefix="brag-look-")
    job = os.path.join(out, "job.json")
    json.dump({"comp": os.path.abspath(COMP), "out": out, "passes": passes}, open(job, "w"))
    r = subprocess.run(["node", os.path.join(HERE, "grab.mjs"), job], capture_output=True, text=True)
    line = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
    try:
        res = json.loads(line)
    except ValueError:
        die("the page could not be opened:\n" + (r.stderr or r.stdout)[-1500:])
    if res["failed"]:
        for n in res["notes"]:
            print("note      " + n)
        die(res["failed"])
    return out, res


def font(size):
    try:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size)
    except OSError:
        return ImageFont.load_default()


def sheets(tiles, name, cols, per=20):
    """tiles: [(image, label)], equal sizes -> review/<name>[-n].jpg; returns [(path, first, last)]."""
    os.makedirs("review", exist_ok=True)
    for old in glob.glob(f"review/{name}.jpg") + glob.glob(f"review/{name}-[0-9].jpg"):
        os.unlink(old)
    out, parts = [], [tiles[i:i + per] for i in range(0, len(tiles), per)]
    for k, part in enumerate(parts):
        w, h = part[0][0].size
        c = max(1, min(cols, len(part)))
        rows, gap, strip = (len(part) + c - 1) // c, 8, 24
        img = Image.new("RGB", (c * (w + gap) + gap, rows * (h + strip) + gap), (24, 24, 28))
        d, f = ImageDraw.Draw(img), font(16)
        for i, (tile, label) in enumerate(part):
            x, y = gap + (i % c) * (w + gap), gap + (i // c) * (h + strip)
            img.paste(tile, (x, y))
            d.text((x + 2, y + h + 11), label, fill=(255, 220, 90), font=f, anchor="lm")
        path = f"review/{name}.jpg" if len(parts) == 1 else f"review/{name}-{k + 1}.jpg"
        img.save(path, quality=90, subsampling=0)
        out.append((path, part[0][1], part[-1][1]))
    return out


def cells(img):
    """A small picture averaged into CELL-pixel squares, 0..1, gamma as shown."""
    a = np.asarray(img, np.float32) / 255
    h, w = a.shape[0] // CELL * CELL, a.shape[1] // CELL * CELL
    return a[:h, :w].reshape(h // CELL, CELL, w // CELL, CELL, 3).mean((1, 3)).astype(np.float16)


def linear(a):
    a = a.astype(np.float32)
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def runs(mask, times, least):
    """Stretches where mask holds for at least `least` seconds, as (from, to)."""
    out, start = [], None
    for i, on in enumerate(list(mask) + [False]):
        if on and start is None:
            start = i
        elif not on and start is not None:
            if times[i - 1] - times[start] >= least:
                out.append((times[start], times[i - 1]))
            start = None
    return out


def measure(small, times, dur, fps=30):
    """What a whole pass over the film shows: pace, stillness, emptiness, flashes."""
    import flash_check
    step = (times[-1] - times[0]) / max(1, len(times) - 1) if len(times) > 1 else 1 / fps
    skipped = round(step * fps) > 1
    diff = [np.abs(small[i + 1].astype(np.float32) - small[i]) for i in range(len(small) - 1)]
    move = np.array([d.mean() for d in diff]) / step            # how much of the picture changes, per second
    peak = np.array([d.max() for d in diff]) / max(1, step * 30)
    bars = "▁▂▃▄▅▆▇█"
    secs = []
    for s in range(int(np.ceil(dur))):
        at = [i for i in range(len(move)) if s <= times[i] < s + 1]
        secs.append(float(np.mean(move[at])) if at else 0.0)
    top = max(np.percentile(secs, 95) if secs else 0, 1e-6)
    pace = "".join(bars[min(7, int(round(7 * min(1, (v / top) ** 0.5))))] for v in secs)
    say("pace", pace + "  (one mark a second: how much of the picture changes)")
    still = runs(peak < 0.008, times[1:], 1.5)
    still = [(a, b) for a, b in still if b < dur - 0.6 or b - a > 3.5]   # an ending may rest
    if still:
        say("still", "nothing moves at " + ", ".join(f"{span(a, b)} ({b - a:.1f} s)" for a, b in still))
    flat = np.array([np.mean(np.abs(f - np.median(f.reshape(-1, 3), 0)).max(-1) < 0.03) for f in small.astype(np.float32)])
    empty = runs(flat > 0.985, times, 0.7)
    if empty:
        say("empty", "almost nothing on screen at " + ", ".join(span(a, b) for a, b in empty)
            + (". The first frame is what people see before they press play: `film --poster <moment>` puts another there" if empty[0][0] < 0.04 else ""))
    # a long film in parts, each with the last two seconds of the one before: a flash takes less than one
    lines, worst, where, part, lap = [], 0, "", max(60, int(40 / step)), int(2 / step)
    for a in range(0, len(small), part):
        a0 = max(0, a - lap)
        got = flash_check.report(linear(small[a0: a + part]), 1 / step, times[a0])
        lines += [ln for ln in got[0] if ln not in lines]
        if got[1] > worst or not where:
            worst, where = got[1], got[2]
    for ln in lines:
        say("FLASHES", ln)
    if skipped and not lines:
        say("flashes", f"not known: a slow page, so only one frame in {round(step * fps)} was looked at. `look --budget 120` sees them all")
    else:
        say("flashes", f"{'TOO MANY' if lines else 'ok'}: at most {worst:g} in any second (limit 3)"
            + (f". Its busiest second is at the limit, so leave it no busier: {where}" if worst == 3 else ""))
    return bool(lines)


def joins(small, picture, times, name="joins"):
    """The biggest changes from one frame to the next: each just before, just after, and a fifth of a second on.
    Where a cut, a hand-over or a slide goes wrong, it goes wrong here."""
    d = np.array([np.abs(small[i + 1].astype(np.float32) - small[i]).mean() for i in range(len(small) - 1)])
    if not len(d):
        return
    floor, picked = max(0.02, 4 * float(np.median(d))), []
    for i in np.argsort(-d):
        if d[i] < floor or len(picked) == 12:
            break
        if all(abs(times[i] - times[j]) > 0.5 for j in picked):
            picked.append(int(i))
    tiles = []
    for i in sorted(picked):
        late = int(np.argmin(np.abs(np.array(times) - times[i + 1] - 0.2)))
        for k in (i, i + 1, late):
            img = picture(k)
            w = 320 if img.width >= img.height else 200
            tiles.append((img.resize((w, round(w * img.height / img.width)), Image.LANCZOS), f"{stamp(times[k])} s"))
    if tiles:
        path = sheets(tiles, name, 6, per=36)[0][0]
        say("joins", f"{path}  the biggest change{f's ({len(picked)})' if len(picked) > 1 else ''}: just before, just after, 0.2 s later")


def errors_in(notes):
    """What the page complained about that leaves a hole in the film."""
    return [n for n in notes if n.startswith(("script error", "error: film", "missing file"))]


def off(a, b):
    """How much of picture a, in percent, has a colour that b has nowhere within one pixel. Only patches
    count: Chrome smooths the edges of gliding text a little differently from one order to another,
    which leaves single pixels that nobody can see."""
    low = np.asarray(b.filter(ImageFilter.MinFilter(3)), np.int16)
    high = np.asarray(b.filter(ImageFilter.MaxFilter(3)), np.int16)
    v = np.asarray(a, np.int16)
    mask = ((v < low - 8) | (v > high + 8)).any(axis=2)
    return 100.0 * float((np.asarray(Image.fromarray(mask).convert("L").filter(ImageFilter.MedianFilter(3))) > 0).mean())


def order_differs(out, times):
    """The same moments drawn forward and backward, each in a fresh browser: the ones that don't match.
    The renderer draws frames out of order, and Hyperframes' own check passes a canvas that remembers."""
    def differs(i):
        a = Image.open(f"{out}/fwd/{i:05d}.png").convert("RGB")
        b = Image.open(f"{out}/back/{len(times) - 1 - i:05d}.png").convert("RGB")
        if np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)).max() <= 8:
            return 0.0
        return max(off(a, b), off(b, a))
    with cf.ThreadPoolExecutor(WORKERS) as pool:
        shares = list(pool.map(differs, range(len(times))))
    return [(t, s) for t, s in zip(times, shares) if s > 0.01]


# ------------------------------------------------------------------ words and events

def events():
    """Run launch_events.cjs; returns its log (statements, reading times, events, glyphs, notes)."""
    os.makedirs("tools", exist_ok=True)
    r = subprocess.run(["node", os.path.join(HERE, "launch_events.cjs"), PAGE, EVENTS], capture_output=True, text=True)
    if r.returncode or not os.path.isfile(EVENTS):
        die("the page's timeline could not be read:\n" + (r.stdout + r.stderr)[-1500:])
    data = json.load(open(EVENTS))
    data["notes"] = [ln[5:] for ln in r.stdout.splitlines() if ln.startswith("NOTE ")]
    return data


def words(data, table=True):
    """Print the reading table; returns the rows that can't be read."""
    rows = [dict(r, kind="typed") for r in (data.get("statements") or [])] + [dict(r, kind="text") for r in (data.get("read") or [])]
    rows.sort(key=lambda r: r["at"])
    for r in rows:
        r["ok"] = r["ok"] or (not r.get("never") and r["short"] < 0.05)
    short = [r for r in rows if not r["ok"]]
    wide = info()["w"]
    for r in rows:
        over = max(r.get("right", 0) - wide, -r.get("left", 0))
        if r["kind"] == "typed" and over > 2 and not (data.get("tour") or {}).get("chapters"):
            say("words", f"\"{r['text'][:60]}\" runs {over:.0f} px out of the frame while it types, at {stamp(r['at'])}")
    if rows and table:
        say("words", "from    whole   gone    what a viewer reads")
        for r in rows:
            flag = "" if r["ok"] else f"  NEVER WHOLE: {r.get('why', '')}" if r.get("never") else f"  SHORT by {r['short']:.1f} s"
            print(f"          {stamp(r['at']):<7} {stamp(r['last']):<7} {stamp(r['gone']):<7} "
                  f"{r['text'][:90]}{'' if r['kind'] == 'typed' else '  (data-read)'}{flag}")
    elif short:
        for r in short:
            say("words", f"too short to read at {stamp(r['at'])}: \"{r['text'][:70]}\" needs "
                         + (f"to be whole on screen ({r.get('why', '')})" if r.get("never") else f"{r['short']:.1f} s more"))
    if not rows:
        say("words", "nothing typed, and no text marked data-read")
    tour = data.get("tour") or {}
    if tour.get("chapters") and table:
        say("chapters", "title   clear   ends")
        for c in tour["chapters"]:
            print(f"          {stamp(c['at']):<7} {stamp(c['use']):<7} {stamp(c['end']):<7} {c['title'][:80]}")
    for fam, chars in (data.get("missing") or {}).items():
        say("glyphs", f"{fam} can't draw {', '.join(chars)}: another font will. Use a word or an icon, or add the subset")
    ev, dur = data.get("events") or [], data.get("duration") or 0
    if data.get("timeline") and data["timeline"] > dur + 0.05:
        say("length", f"the timeline runs {data['timeline']:.2f} s but data-duration is {dur:g}: the end is cut")
    elif ev and dur < ev[-1]["t"] + 0.8:
        say("length", f"the last event is at {ev[-1]['t']:.2f} s and data-duration is {dur:g}: the end is cut")
    for n in data.get("notes", []):
        say("note", n[:400])
    return short


# ------------------------------------------------------------------ look

def moments(tokens, dur):
    """'3.2', '4-6' or '4-6:20' (twenty frames) -> times."""
    out = []
    for tok in re.split(r"[,\s]+", " ".join(tokens).strip()):
        m = re.fullmatch(r"(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)(?::(\d+))?", tok)
        if m:
            a, b, n = float(m.group(1)), float(m.group(2)), int(m.group(3) or 12)
            out += [a + (b - a) * i / max(1, n - 1) for i in range(n)]
        elif re.fullmatch(r"\d+(?:\.\d+)?", tok):
            out.append(float(tok))
        elif tok == "end":
            out.append(dur - 0.05)
        else:
            die(f"look: \"{tok}\" is not a moment (3.2), a stretch (4-6) or \"end\"")
    if any(t > dur for t in out):
        say("look", f"past the end ({dur:g} s): showing the last frame for those")
    return [min(max(0.0, t), dur - 1 / 60) for t in out]


def cmd_look(a):
    t0, c = time.time(), info()
    dur, portrait = c["dur"], c["h"] > c["w"]
    if a.at:
        times = moments(a.at, dur)
        if a.full or a.crop:
            out, res = grab([{"name": "full", "scale": 1, "times": times, "workers": min(WORKERS, len(times)), "quality": 92}])
            os.makedirs("review", exist_ok=True)
            for i, t in enumerate(times):
                path = f"review/full-{t:.2f}.jpg"
                img = Image.open(f"{out}/full/{i:05d}.jpg").convert("RGB")
                if a.crop:
                    x, y, w, h = (int(float(v)) for v in a.crop.split(","))
                    img = img.crop((x, y, x + w, y + h))
                img.save(path, quality=92, subsampling=0)
                say("frame", f"{path}  {stamp(t)} s, {img.width}×{img.height}")
        else:
            n = len(times)
            cols = (4 if n <= 4 else 5 if n <= 20 else 6) if portrait else (1 if n == 1 else 2 if n <= 4 else 3 if n <= 9 else 4)
            tile = (360 if n <= 10 else 300) if portrait else (1280 if n == 1 else 960 if n <= 4 else 640 if n <= 9 else 480)
            out, res = grab([{"name": "at", "scale": tile / c["w"], "times": times, "workers": min(WORKERS, n), "quality": 90}])
            made = sheets([(Image.open(f"{out}/at/{i:05d}.jpg").convert("RGB"), f"{stamp(t)} s") for i, t in enumerate(times)],
                          f"at-{times[0]:g}" + (f"-to-{times[-1]:g}" if n > 1 else ""), cols)
            for path, first, last in made:
                say("look", f"{path}  {first} to {last}" if n > 1 else f"{path}  {first}")
        for n in res["notes"]:
            say("note", n)
        shutil.rmtree(out, ignore_errors=True)
        say("took", f"{time.time() - t0:.1f} s")
        return 0

    for old in glob.glob("review/at-*.jpg") + glob.glob("review/full-*.jpg"):
        if time.time() - os.path.getmtime(old) > 600:      # of a film that has changed since
            os.unlink(old)
    probe = [round(dur * (i + 0.5) / 10, 2) for i in range(10)]
    # half size: at a quarter, a fine pattern flickers in ways the film doesn't, and flashes were miscounted
    k = 2 * SMALL / max(c["w"], c["h"])
    with cf.ThreadPoolExecutor(2) as pool:
        log = pool.submit(events)
        out, res = grab([{"name": "scan", "scale": k, "fps": 30, "duration": dur, "budget": a.budget, "workers": WORKERS, "quality": 85},
                         # full size and lossless: a shrunk canvas and a JPEG differ a little from one order to the other
                         {"name": "fwd", "scale": 1, "format": "png", "times": probe, "ordered": True},
                         {"name": "back", "scale": 1, "format": "png", "times": probe[::-1], "ordered": True}])
        data = log.result()
    times = res["times"]["scan"]

    def picture(i):
        img = Image.open(f"{out}/scan/{i:05d}.jpg")
        img.draft("RGB", (img.width // 2, img.height // 2))      # decoded at half its size: an average, not a pick
        return img.convert("RGB")
    with cf.ThreadPoolExecutor(WORKERS) as pool:
        small = np.stack(list(pool.map(lambda i: cells(picture(i)), range(len(times)))))
    every = a.every or next(s for s in (0.5, 1, 2, 3, 4, 5, 6, 8, 10, 15, 20, 30, 60) if dur / s <= 40)
    want = [every * (i + 0.5) for i in range(int(dur / every))]
    near = [int(np.argmin(np.abs(np.array(times) - w))) for w in want]
    made = sheets([(picture(i), f"{stamp(times[i])} s") for i in near], "film", 7 if portrait else 4, per=21 if portrait else 20)
    say("film", f"{stamp(dur)} s, {c['w']}×{c['h']}; {len(times)} frames looked at")
    for path, first, last in made:
        say("sheet", f"{path}  {first} to {last}, one every {every:g} s")
    joins(small, picture, times)
    short = words(data)
    flashing = measure(small, times, dur)
    bad = order_differs(out, probe)
    if bad:
        say("ORDER", "these moments depend on what was drawn before them, so the render will be wrong there: "
            + ", ".join(f"{stamp(t)} s ({s:.1f}% of the picture)" for t, s in bad))
        say("", "draw each frame from its time alone: no Math.random(), no state kept between frames, no CSS animation")
    else:
        say("order", f"ok: {len(probe)} moments drawn forward and backward, the same")
    seen_notes, broken = set(data.get("notes", [])), errors_in(res["notes"])
    for n in res["notes"]:
        if n in broken:
            say("ERROR", n)
        elif n not in seen_notes:
            say("note", n)
    shutil.rmtree(out, ignore_errors=True)
    say("took", f"{time.time() - t0:.1f} s")
    return 1 if a.strict and (short or flashing or bad or broken) else 0


# ------------------------------------------------------------------ sound

def find_sound(src):
    """A file of the film (assets/…), or a name from the skill's library ("ui/click2")."""
    if os.path.isfile(os.path.join(COMP, src)):
        return src
    if os.path.isfile(src):                         # tools/mine.wav
        dest = "assets/sfx/own/" + os.path.basename(src)
        os.makedirs(os.path.dirname(os.path.join(COMP, dest)), exist_ok=True)
        shutil.copyfile(src, os.path.join(COMP, dest))
        return dest
    name = re.sub(r"^assets/sfx/", "", src)
    lib = os.path.join(SKILL, "assets", "sfx")
    for cand in [name] + [name + e for e in (".ogg", ".wav", ".mp3")]:
        if os.path.isfile(os.path.join(lib, cand)):
            dest = "assets/sfx/" + cand
            os.makedirs(os.path.dirname(os.path.join(COMP, dest)), exist_ok=True)
            shutil.copyfile(os.path.join(lib, cand), os.path.join(COMP, dest))
            return dest
    die(f"sound: no \"{src}\" in {COMP}/ or in the skill's assets/sfx/")


def tool(*cmd, cwd=None):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, env=QUIET_ENV, cwd=cwd)
    if r.returncode:
        die(f"{os.path.basename(str(cmd[1]))} failed:\n{(r.stdout + r.stderr)[-1800:]}")
    return r.stdout


def seconds(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True, check=True).stdout.strip())


def score_plan(m, dur):
    """The composer's plan: sections need only a start; they are put on the beat and joined up."""
    plan = {k: v for k, v in m.items() if k not in ("volume", "file", "fade_in", "fade_out")}
    beat = 60.0 / float(plan.get("bpm", 120))
    secs = sorted(plan.get("sections") or [{"start": 0, "energy": 2}], key=lambda s: s["start"])
    moved = []
    for i, s in enumerate(secs):
        on = 0.0 if i == 0 else round(round(s["start"] / beat) * beat, 6)
        if abs(on - s["start"]) > 0.04:
            moved.append(f"{s['start']:g} → {on:g}")
        s["start"] = on
    if moved:
        say("sound", "sections moved onto the beat: " + ", ".join(moved) + " s (move the picture there too if it should land together)")
    secs = [s for i, s in enumerate(secs) if i == len(secs) - 1 or secs[i + 1]["start"] > s["start"]]
    for i, s in enumerate(secs):
        s["end"] = secs[i + 1]["start"] if i + 1 < len(secs) else dur
    if secs[-1]["end"] - secs[-1]["start"] < 0.3:
        die(f"sound: the last section starts at {secs[-1]['start']:g} s, and the film ends at {dur:g} s")
    plan.update(duration=dur, sections=secs)
    return plan


def sound_spec():
    if not os.path.isfile(SOUND):
        return {}
    try:
        return json.load(open(SOUND))
    except ValueError as e:
        die(f"{SOUND} isn't valid JSON: {e}")


def cmd_sound(a, quiet=False):
    t0, html = time.time(), page()
    c = info(html)
    dur = c["dur"]
    spec = sound_spec()
    if not spec:
        say("sound", f"no {SOUND}: only the typing will be heard (references/sound.md has what goes in it)")
    if BEGIN not in html or END not in html:
        die(f"index.html has no {BEGIN} … {END}: add those two lines inside the root element, once")
    data = events()
    typed = [e for e in data["events"] if e["kind"] in ("word", "piece", "letter", "slot", "char")]
    tags, track, mus = [], 10, spec.get("music")
    music_dir = os.path.join(COMP, "assets", "music")
    os.makedirs(music_dir, exist_ok=True)
    voices = []
    # the voice comes first: everything else makes room for it
    for i, v in enumerate(spec.get("voice") or []):
        path = v.get("src")
        if not path:
            path = f"assets/voice/{digest(v['say'], v.get('as', 'af_heart'), v.get('speed', 1))}.wav"
            full = os.path.join(COMP, path)
            if not os.path.isfile(full):
                os.makedirs(os.path.dirname(full), exist_ok=True)
                cmd = ["hyperframes", "tts", v["say"], "--voice", v.get("as", "af_heart"), "-o", os.path.abspath(full)]
                tool(*cmd + (["--speed", v["speed"]] if v.get("speed") else []))
        d = seconds(os.path.join(COMP, path))
        voices.append((float(v["t"]), float(v["t"]) + d))
        tags.append(f'<audio id="voice-{i + 1:02d}" src="{path}" data-start="{v["t"]:g}" data-duration="{min(d, dur - v["t"]):.3f}" '
                    f'data-track-index="{20 + i % 2}" data-volume="{v.get("volume", 1)}"></audio>')
        say("voice", f"{span(v['t'], v['t'] + d)}  {str(v.get('say', path))[:70]}")
    volume = 0.45
    report = None
    if mus:
        if isinstance(mus, str):
            mus = {"file": mus}
        volume = float(mus.get("volume", 0.45))
        if mus.get("file"):
            song = os.path.join(COMP, mus["file"])
            if not os.path.isfile(song):
                if not os.path.isfile(mus["file"]):
                    die(f"sound: no music file {mus['file']} in the film's folder")
                song = os.path.join(music_dir, os.path.basename(mus["file"]))
                shutil.copyfile(mus["file"], song)
        else:
            plan = score_plan(json.loads(json.dumps(mus)), dur)
            composer = open(os.path.join(HERE, "compose_score.py"), "rb").read()
            song = os.path.join(music_dir, f"score-{digest(json.dumps(plan, sort_keys=True), composer)}.wav")
            cues = "tools/score.cues.json"
            if not (os.path.isfile(song) and os.path.isfile(cues) and os.path.isfile("tools/score.report.txt")):
                for old in glob.glob(os.path.join(music_dir, "score-*.wav")):
                    os.unlink(old)
                json.dump(plan, open("tools/score.json", "w"), indent=1)
                open("tools/score.report.txt", "w").write(
                    tool("python3", os.path.join(HERE, "compose_score.py"), "tools/score.json", "--out", song, "--cues", cues))
            report = open("tools/score.report.txt").read()
    silent = spec.get("typing") is False            # only when the user asked for no typing sound
    typing = dict(spec.get("typing") or {})
    playing = song if mus else None
    for old in (os.path.join(COMP, "assets/sfx/typing.wav"), "tools/typing-placed.json"):
        if os.path.isfile(old):
            os.unlink(old)
    if silent:
        say("typing", "no sound, as asked (\"typing\": false)")
    elif typed or (mus and data["events"]):
        cmd = ["python3", os.path.join(HERE, "typing_track.py"), EVENTS, "--out", os.path.join(COMP, "assets/sfx/typing.wav"),
               "--placed", "tools/typing-placed.json"]
        if typing.get("transitions", True):
            cmd.append("--transitions")
        if voices:
            cmd.append("--under-voice")
        if mus:
            playing = os.path.join(music_dir, "ducked.wav")
            cmd += ["--music", song, "--music-volume", volume, "--duck-music", playing, "--duck-db", typing.get("duck", 4)]
            if not mus.get("file"):
                cmd += ["--cues", "tools/score.cues.json"]
        log = tool(*cmd)
        n = len([h for h in json.load(open("tools/typing-placed.json")) if h["kind"] in ("word", "piece", "letter", "slot", "char")])
        say("typing", f"{n} keys for {len(typed)} typed pieces, {data['engine'] and len(data['statements'] or [])} statements")
        if "note:" in log:
            say("note", log[log.index("note:"):].splitlines()[0])
        tags.append(f'<audio id="typing" src="assets/sfx/typing.wav" data-start="0" data-duration="{dur:g}" data-track-index="11" data-volume="1"></audio>')
    if mus:
        length = min(dur, seconds(playing))
        fi, fo = float(mus.get("fade_in", 0.3)), float(mus.get("fade_out", 2))
        pts = [(0, 0), (fi, volume)]
        for s, e in sorted(voices):
            low = min(volume, 0.14)
            pts += [(max(pts[-1][0], s - 0.25), volume), (max(pts[-1][0], s), low), (e, low), (e + 0.35, volume)]
        pts = [p for p in pts if p[0] < length - fo] + [(max(fi, length - fo), volume), (length, 0)]
        lane = json.dumps({"version": 1, "lanes": [{"target": "volume", "points": [{"t": round(t, 3), "v": v} for t, v in pts]}]}, separators=(",", ":"))
        tags.insert(0, f'<audio id="music" src="{os.path.relpath(playing, COMP)}" data-start="0" data-duration="{length:g}" data-track-index="{track}" '
                       f"data-volume=\"1\" data-automation='{lane}'></audio>")
    fx = []
    for e in spec.get("effects") or []:
        srcs = e["src"] if isinstance(e["src"], list) else [e["src"]]
        fx.append(dict(e, src=[find_sound(s) for s in srcs]))
    if fx:
        json.dump(fx, open("tools/.effects.json", "w"), indent=1)
        r = subprocess.run(["python3", os.path.join(HERE, "sfx_tags.py"), "tools/.effects.json", "--events", EVENTS, "--duration", str(dur)],
                           capture_output=True, text=True)
        if r.returncode:
            die((r.stdout + r.stderr).strip()[-800:])
        tags += r.stdout.strip().splitlines()
        for ln in r.stderr.strip().splitlines():
            say("effects", ln)
    start = html.index(BEGIN)
    pad = html[html.rfind("\n", 0, start) + 1:start]
    pad = pad if not pad.strip() else "      "
    block = BEGIN + "".join("\n" + pad + t for t in tags) + "\n" + pad + END
    open(PAGE, "w", encoding="utf-8").write(html[:start] + block + html[html.index(END) + len(END):])
    json.dump({"made_for": sound_key(data)}, open(SOUND_STATE, "w"))
    # of the composer's own report, only its remarks: the table below has everything in it
    notes, where = [], ""
    for ln in (report or "").splitlines()[2:]:
        if ln.strip().startswith("note:"):
            notes.append((f"{where}: " if "this part" in ln else "") + ln.strip()[6:])
        else:
            where = re.split(r"\s{2,}", ln.strip())[0]
    hear(tags, dur, json.load(open("tools/score.json")) if report else None, [] if quiet else notes)
    say("took", f"{time.time() - t0:.1f} s")
    return 0


SR = 48000


def mixdown(tags, dur):
    """What the page will sound like, mixed here: (the mix, [(id, start, its own samples)])."""
    mix, parts, files = np.zeros((int(dur * SR) + SR, 2), np.float32), [], {}

    def attr(tag, name):
        m = re.search(r"\b" + name + r"=(?:\"([^\"]*)\"|'([^']*)')", tag)
        return (m.group(1) if m.group(1) is not None else m.group(2)) if m else None
    for tag in tags:
        src = attr(tag, "src")
        if src not in files:
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(COMP, src), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                                 capture_output=True, check=True).stdout
            files[src] = np.frombuffer(raw, np.float32).reshape(-1, 2)
        start = int(float(attr(tag, "data-start") or 0) * SR)
        x = files[src][: int(float(attr(tag, "data-duration") or dur) * SR)] * float(attr(tag, "data-volume") or 1)
        lane = attr(tag, "data-automation")
        if lane:
            pts = json.loads(lane)["lanes"][0]["points"]
            x = x * np.interp(np.arange(len(x)) / SR, [p["t"] for p in pts], [p["v"] for p in pts])[:, None]
        x = x[: max(0, len(mix) - start)]
        mix[start: start + len(x)] += x
        parts.append((attr(tag, "id"), start, x))
    return mix[: int(dur * SR)], parts


def hear(tags, dur, plan, notes):
    """Judge the sound before rendering, since nobody here can listen: each section's loudness with everything
    in it, sounds that drown the rest or are drowned, and whether the keys stand out."""
    from scipy.io import wavfile
    from audio_report import lufs
    if not tags:
        return
    mix, parts = mixdown(tags, dur)
    path = os.path.join(tempfile.gettempdir(), "brag-mix.wav")
    wavfile.write(path, SR, mix)
    secs = [(s["start"], min(s["end"], dur), f"energy {s.get('energy', 1)}" + (f", {s['role']}" if s.get("role") else "")) for s in plan["sections"]] if plan else \
        [(a, min(dur, a + dur / 6), "") for a in np.arange(6) * dur / 6]
    if dur >= 3:
        whole = lufs(mix.astype(np.float64))
        say("loudness", "by section, everything in it, against the whole film:")
        for a, b, what in secs:
            if b - a > 0.4:
                v = lufs(mix[int(a * SR): int(b * SR)].astype(np.float64)) - whole
                print(f"          {span(a, b):<16} {'silent' if v < -40 else f'{v:+.1f} dB':>8}  {what}")
    for n in notes:
        say("sound", n)
    worst = {}
    for name, start, x in parts:
        if not (name or "").startswith("sfx-") or len(x) < 0.04 * SR:
            continue
        loud = np.abs(x).max(1) > np.abs(x).max() * 0.03
        x = x[: int(np.nonzero(loud)[0][-1]) + 1] if loud.any() else x
        rest = mix[start: start + len(x)] - x[: max(0, len(mix) - start)]
        if len(rest) < 0.04 * SR:
            continue
        gap = lufs(x[: len(rest)].astype(np.float64)) - max(-60.0, lufs(rest.astype(np.float64)))
        kind = re.sub(r"-\d+b*$", "", name[4:])
        if (gap > 9 and len(x) > 0.25 * SR) or gap < -16:
            if abs(gap) > abs(worst.get(kind, (0, 0))[0]):
                worst[kind] = (gap, start / SR)
    for kind, (gap, t) in sorted(worst.items(), key=lambda kv: -abs(kv[1][0]))[:6]:
        say("effects", f"\"{kind}\" is {abs(gap):.0f} dB {'louder' if gap > 0 else 'quieter'} than everything around it at {stamp(t)} s"
            + (": lower its volume, unless it should stand alone" if gap > 0 else ": nobody will hear it"))
    if os.path.isfile("tools/typing-placed.json"):
        heard(path, music=False)


def heard(path, music=True):
    """Is the typing heard? A typical key's onset against every other moment of the sound."""
    cmd = ["python3", os.path.join(HERE, "audio_report.py"), path, "--json", "/tmp/brag-audio.json"]
    hits = [h for h in json.load(open("tools/typing-placed.json"))] if os.path.isfile("tools/typing-placed.json") else []
    hits = [h for h in hits if h["kind"] in ("word", "piece", "letter", "slot", "char")]
    if hits:
        json.dump(hits, open("/tmp/brag-hits.json", "w"))
        cmd += ["--hits", "/tmp/brag-hits.json"]
    tool(*cmd)
    rep = json.load(open("/tmp/brag-audio.json"))
    ok = True
    if rep["hits"]:
        h = rep["hits"]
        ok = h["median_onset_percentile"] >= 85 and abs(h["median_offset_ms"]) <= 20
        say("typing" if ok else "TYPING", f"{'heard' if ok else 'BURIED'}: a typical key stands above {h['median_onset_percentile']:g}% of the sound"
            + ("" if ok else "; raise \"typing\": {\"duck\": 6} or lower the music's volume"))
    for f in rep["flags"] if music else []:
        if "silent" in f or "louder than the typical" in f or "almost all bass" in f:
            say("sound", f)
    return rep, ok


def sound_key(data):
    spec = open(SOUND, "rb").read() if os.path.isfile(SOUND) else b""
    return digest(spec, json.dumps(data["events"]), data["duration"])


def sound_stale(data):
    if not os.path.isfile(SOUND_STATE):
        return True
    return json.load(open(SOUND_STATE)).get("made_for") != sound_key(data)


# ------------------------------------------------------------------ check, film

def copy_to(folder, html, *more):
    """The composition, copied where a tool can work on it while the page goes on being edited."""
    shutil.copytree(COMP, folder, ignore=shutil.ignore_patterns("snapshots", "renders"))
    if "window.__timelines" not in html:      # the renderer's lint looks for this line in the page itself, not in its scripts
        html = re.sub(r"(<head[^>]*>)", r"\1\n<script>window.__timelines = window.__timelines || {};</script>", html, count=1)
    open(f"{folder}/index.html", "w", encoding="utf-8").write(html)
    return folder


def start_check(comp):
    os.makedirs("tools", exist_ok=True)
    return subprocess.Popen(["hyperframes", "check", "--json"], stdout=open("tools/check.json", "w"), stderr=open("tools/check.err", "w"),
                            cwd=comp, env=QUIET_ENV, start_new_session=True)


def end_check(proc):
    import check_summary
    proc.wait()
    try:
        d, _ = check_summary.read("tools/check.json")
    except ValueError:
        die("the check did not finish:\n" + open("tools/check.err").read()[-1200:])
    r = subprocess.run(["python3", os.path.join(HERE, "check_summary.py"), "tools/check.json"]
                       + (["--events", EVENTS] if os.path.isfile(EVENTS) else []), capture_output=True, text=True)
    return check_summary.errors_in(d), r.stdout.strip().splitlines()


def cmd_check(a):
    t0 = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        errors, lines = end_check(start_check(copy_to(f"{tmp}/composition", page())))
    for i, ln in enumerate(lines):
        if i == 0:
            say("check", ln.replace("check: ", ""))
        elif ln.strip():
            print("          " + ln)
    if errors:
        say("", "references/build.md, \"When check complains\", has the usual causes")
    say("took", f"{time.time() - t0:.1f} s")
    return 1 if errors else 0


def progress(render):
    """A line at a quarter, a half and three quarters of the render."""
    told = 0
    while render.poll() is None and told < 3:
        time.sleep(1)
        try:
            seen = re.findall(r"frame (\d+)/(\d+)", open("tools/render.log", errors="replace").read()[-4000:])
        except OSError:
            continue
        if seen and int(seen[-1][0]) >= (told + 1) * int(seen[-1][1]) / 4:
            told = int(4 * int(seen[-1][0]) / int(seen[-1][1]))
            if told < 4:
                say("", f"{told * 25}% drawn")


def stop(proc):
    import signal
    try:
        os.killpg(proc.pid, signal.SIGTERM)
        proc.wait(10)
    except (ProcessLookupError, subprocess.TimeoutExpired):
        pass


def master(video, out, target=-14.0):
    """The picture as it is, the sound at `target` LUFS with no true peak above -1 dBTP: a plain
    gain, and a fast limiter only for the brief peaks it would push over, so the keys keep their punch."""
    has = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=codec_name", "-of", "csv=p=0", video],
                         capture_output=True, text=True).stdout.strip()
    if not has:
        shutil.move(video, out)
        return None
    from levels import loudness
    lufs, peak, _ = loudness(video)
    gain, m4a = target - lufs, out + ".m4a"
    for ceiling in (-1.0, -2.0, -3.0):
        af = f"volume={gain:.2f}dB"
        if peak + gain > ceiling:
            af += f",aresample=192000,alimiter=limit={10 ** ((ceiling - 0.5) / 20):.4f}:attack=1:release=60:level=0,aresample=48000"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video, "-vn", "-af", af, "-c:a", "aac", "-b:a", "256k", "-ar", "48000", m4a], check=True)
        got = loudness(m4a)
        if got[1] <= -1.0:
            break
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video, "-i", m4a, "-map", "0:v", "-map", "1:a", "-c", "copy",
                    "-movflags", "+faststart", out], check=True)
    os.unlink(m4a)
    return got


def share(video):
    out = "brag-share.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video, "-c:v", "libx264", "-preset", "medium", "-crf", "25", "-pix_fmt", "yuv420p",
                    "-c:a", "copy", "-movflags", "+faststart", out], check=True)
    return out, os.path.getsize(out) / 1e6


def watch(video, c, dur, fps):
    """One pass over the finished file: the sheet, and the same measurements as `look`."""
    k = SMALL / max(c["w"], c["h"])
    w, h = round(c["w"] * k / 2) * 2, round(c["h"] * k / 2) * 2
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", video, "-vf", f"scale={w}:{h}:flags=area:in_color_matrix=bt709:in_range=tv,format=rgb24",
                          "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    every = next(s for s in (1, 2, 3, 4, 5, 6, 8, 10, 15, 20, 30, 60) if dur / s <= 40)
    want = {round((i + 0.5) * every * fps): (i + 0.5) * every for i in range(int(dur / every))}
    want[0] = 0.0
    tiles, small, n = [], [], 0
    while True:
        raw = p.stdout.read(w * h * 3)
        if len(raw) < w * h * 3:
            break
        img = np.frombuffer(raw, np.uint8).reshape(h, w, 3)
        small.append(cells(img))
        if n in want:
            tiles.append((Image.fromarray(img), f"{stamp(want[n])} s" if n else "first frame"))
        n += 1
    p.wait()
    return tiles, np.stack(small), n


def cmd_film(a):
    t0, html = time.time(), page()
    c = info(html)
    dur, fps = c["dur"], a.fps
    data = events()
    short = words(data, table=False)
    if short and not a.anyway:
        die("not rendered: fix the words above (or --anyway)")
    if BEGIN not in html and not os.path.isfile(SOUND):
        say("sound", "the page wires its own sound, so it is left as it is")
    elif sound_stale(data):
        cmd_sound(a, quiet=True)
        html = page()
    os.makedirs("review", exist_ok=True)
    # the poster: a frame of the film at full size. Asked for by its moment, it is also shown as frame 0,
    # for a thirtieth of a second, so every place that shows a still of the video before it plays shows it
    baked = a.poster is not None and not a.own_first_frame
    at = min(a.poster if a.poster is not None else dur - 0.5, dur - 1 / 30)
    tries = max(24, min(120, int(dur * 2)))      # tiny frames all through the film: does drawing any of them fail?
    out, res = grab([{"name": "poster", "scale": 1, "times": [at], "format": "png"},
                     {"name": "try", "scale": 0.1, "times": [dur * (i + 0.5) / tries for i in range(tries)], "workers": WORKERS, "quality": 30}])
    broken = errors_in(res["notes"])
    if broken and not a.anyway:
        for n in broken:
            say("ERROR", n)
        die("not rendered: fix the errors above (or --anyway)")
    still = Image.open(f"{out}/poster/00000.png").convert("RGB")
    still.save("brag.jpg", quality=94, subsampling=0)
    shutil.rmtree(out, ignore_errors=True)
    # the render works on a copy, so nothing it adds ever shows up in the composition
    work = tempfile.mkdtemp(prefix="brag-film-")
    stage, plain = os.path.join(work, "film", "composition"), os.path.join(work, "check", "composition")
    copy_to(plain, html)
    cover = html
    if baked:
        root = re.search(r'<[^>]*\bdata-composition-id="[^"]*"[^>]*>', html, re.S)
        cover = (html[:root.end()] + '\n<img id="brag-poster" class="clip" data-start="0" data-duration="0.02" data-track-index="90" src="brag-poster.png" alt="" '
                 'data-layout-ignore style="position: absolute; left: 0; top: 0; width: 100%; height: 100%; z-index: 2147483647" />' + html[root.end():])
    copy_to(stage, cover)
    if baked:
        still.save(f"{stage}/brag-poster.png")
    say("render", f"{stamp(dur)} s at {c['w']}×{c['h']}, {fps:g} fps, {a.workers or WORKERS} browsers. It works on a copy: go on editing if you like")
    raw = os.path.abspath("tools/.render.mp4")
    log = open("tools/render.log", "w")
    render = subprocess.Popen(["hyperframes", "render", "--quality", a.quality, "--fps", str(fps), "--workers", str(a.workers or WORKERS),
                               "--output", raw] + a.rest, cwd=stage, env=QUIET_ENV, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    threading.Thread(target=progress, args=(render,), daemon=True).start()
    errors, lines = 0, []
    try:
        errors, lines = end_check(start_check(plain))
        if errors and not a.anyway:
            stop(render)
            for ln in lines:
                if ln.strip():
                    print("          " + ln)
            die("stopped: fix the errors above (references/build.md, \"When check complains\"), or --anyway")
        if render.wait():
            die("the render failed:\n" + "\n".join(open("tools/render.log").read().splitlines()[-25:]))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    t1 = time.time()
    got = master(raw, a.out)
    if os.path.isfile(raw):
        os.unlink(raw)
    size = os.path.getsize(a.out) / 1e6
    with cf.ThreadPoolExecutor(3) as pool:
        seen = pool.submit(watch, a.out, c, dur, fps)
        light = pool.submit(share, a.out) if size > 50 else None
        ok = heard(a.out, music='id="music"' in html)[1] if got else True
        tiles, small, n = seen.result()
        light = light and light.result()
    made = sheets(tiles, "final", 7 if c["h"] > c["w"] else 4, per=21)
    say("film", f"{a.out}  {stamp(n / fps)} s, {size:.0f} MB")
    if abs(n / fps - dur) > 0.1:
        say("LENGTH", f"the file has {n} frames; {round(dur * fps)} were expected")
    for path, first, last in made:
        say("sheet", f"{path}  {first} to {last}")
    say("poster", f"brag.jpg, the frame at {stamp(at)} s" + ("; it is also the film's first frame, so it shows before anyone presses play" if baked else ""))
    if got:
        say("sound", f"{got[0]:.1f} LUFS, true peak {got[1]:.1f} dBTP")
    else:
        say("sound", "the film is silent")
    flashing = measure(small, [i / fps for i in range(n)], dur, fps)
    say("check", lines[0].replace("check: ", "") if lines else "not run")
    if light:
        say("share", f"{light[0]}, the same film in {light[1]:.0f} MB, for places with a size limit")
    credits(html)
    say("took", f"{time.time() - t0:.0f} s ({t1 - t0:.0f} to render)")
    return 1 if flashing or not ok else 0


def credits(html):
    """credits.md, from what the composition really holds. Notes added by hand under "Also" stay."""
    used = sorted(set(re.findall(r'src="(assets/sfx/(?!typing|own)[^"]+)"', html)))
    rows = ["# Credits", "", "Music and typing sounds: made for this film (synthesised, no licence needed)."]
    mus = sound_spec().get("music")
    if isinstance(mus, str) or (mus or {}).get("file"):
        rows[-1] = f"Music: {mus if isinstance(mus, str) else mus['file']}. Typing sounds: synthesised."
    for who, mine in (("Kenney (kenney.nl)", [u for u in used if "/keyboard/" not in u]), ("OpenGameArt", [u for u in used if "/keyboard/" in u])):
        if mine:
            rows += ["", f"Sound effects from {who}, CC0: " + ", ".join(os.path.basename(u) for u in mine) + "."]
    css = os.path.join(COMP, "assets/fonts/fonts.css")
    if os.path.isfile(css):
        rows += ["", "Fonts from Google Fonts (OFL or Apache licensed): " + ", ".join(sorted(set(re.findall(r"font-family: '([^']+)'", open(css).read())))) + "."]
    vendor = [d for d in glob.glob(os.path.join(COMP, "assets/vendor/*/")) if os.path.isfile(d + "LICENSE.txt")]
    if vendor:
        rows += ["", "Libraries: " + ", ".join(os.path.basename(d.rstrip("/")) for d in sorted(vendor)) + " (licences beside their files)."]
    also = ""
    if os.path.isfile("credits.md"):
        old = open("credits.md").read()
        also = old[old.index("## Also"):] if "## Also" in old else ""
    open("credits.md", "w").write("\n".join(rows) + "\n" + ("\n" + also if also else ""))


# ------------------------------------------------------------------ fonts, add

def cmd_fonts(a):
    html = page()
    if FONTS_BEGIN not in html or FONTS_END not in html:
        die(f"index.html has no {FONTS_BEGIN} … {FONTS_END}: add that pair at the top of its <style>")
    cmd = ["python3", os.path.join(HERE, "fetch_fonts.py"), "--out", f"{COMP}/assets/fonts", "--subset", a.subset]
    for f in a.family:
        cmd += ["--font", f]
    out = tool(*cmd)
    rules = [ln for ln in out.splitlines() if ln.startswith("@font-face")]
    i = html.index(FONTS_BEGIN)
    pad = "\n" + " " * (i - html.rfind("\n", 0, i) - 1)
    html = html[:i] + FONTS_BEGIN + "".join(pad + r for r in rules) + pad + html[html.index(FONTS_END):]
    open(PAGE, "w", encoding="utf-8").write(html)
    for r in rules:
        say("font", re.search(r"font-family: '([^']+)'", r).group(1) + ", weight " + re.search(r"font-weight: ([^;]+);", r).group(1).replace(" ", " to "))
    say("", "in index.html already; name the family in your CSS (and --lt-font, for the typed words)")
    return 0


def cmd_add(a):
    """An npm package's browser build, copied into the composition. Nothing from it runs here."""
    with tempfile.TemporaryDirectory() as tmp:
        out = subprocess.run(["npm", "pack", "--silent", "--ignore-scripts", a.package], cwd=tmp, capture_output=True, text=True)
        tgz = glob.glob(tmp + "/*.tgz")
        if not tgz:
            die(f"npm has no {a.package}:\n{(out.stdout + out.stderr)[-600:]}")
        subprocess.run(["tar", "-xzf", tgz[0], "-C", tmp], check=True)
        pkg = os.path.join(tmp, "package")
        meta = json.load(open(os.path.join(pkg, "package.json")))
        name = meta["name"].split("/")[-1]
        dest = os.path.join(COMP, "assets/vendor", name)
        shutil.rmtree(dest, ignore_errors=True)
        os.makedirs(dest)
        names = [p for pat in (["build/*", "dist/*"] if not a.only else []) + (a.also or []) for p in glob.glob(os.path.join(pkg, pat), recursive=True)]
        if not names and meta.get("main"):
            names = [os.path.join(pkg, meta["main"])]
        kept = []
        for p in names:
            if os.path.isfile(p) and re.search(r"\.(m?js|css|wasm|json)$", p) and not re.search(r"\.(map|cjs)$|\.d\.ts$", p):
                rel = os.path.relpath(p, pkg)
                os.makedirs(os.path.dirname(os.path.join(dest, rel)), exist_ok=True)
                shutil.copyfile(p, os.path.join(dest, rel))
                kept.append((os.path.getsize(p), rel))
        lic = [p for p in glob.glob(pkg + "/*") if re.match(r"(?i)licen[cs]e", os.path.basename(p))]
        open(os.path.join(dest, "LICENSE.txt"), "w").write(open(lic[0], errors="replace").read() if lic else str(meta.get("license", "unknown")))
        say("added", f"{meta['name']} {meta['version']} ({meta.get('license', 'licence unknown')}) in assets/vendor/{name}/")
        for size, rel in sorted(kept)[:14]:
            print(f"          {rel}  {size / 1024:.0f} KB")
        if len(kept) > 14:
            print(f"          … {len(kept) - 14} more")
    return 0


def main():
    p = argparse.ArgumentParser(prog="b", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("look")
    q.add_argument("at", nargs="*", help="moments (3.2), stretches (4-6, or 4-6:20 for twenty frames), end; none: the whole film")
    q.add_argument("--full", action="store_true", help="each moment as its own full-size picture")
    q.add_argument("--crop", help="x,y,w,h in the film's pixels, at full size")
    q.add_argument("--every", type=float, help="seconds between the frames of the sheet")
    q.add_argument("--strict", action="store_true", help="exit with 1 when something is wrong (for tests)")
    q.add_argument("--budget", type=float, default=60, help="seconds to spend on the whole film: a slow page skips frames to keep to it (default 60)")
    sub.add_parser("sound")
    sub.add_parser("check")
    q = sub.add_parser("film")
    q.add_argument("--poster", type=float, help="the moment for brag.jpg, shown as the film's first frame too (default: the end, for brag.jpg only)")
    q.add_argument("--own-first-frame", action="store_true", help="with --poster: only brag.jpg, the film keeps its own first frame")
    q.add_argument("--fps", type=float, default=30)
    q.add_argument("--quality", default="looks", choices=["draft", "looks", "delivery"])
    q.add_argument("--workers", type=int)
    q.add_argument("--out", default="brag.mp4")
    q.add_argument("--anyway", action="store_true", help="render even with short words or check errors")
    q = sub.add_parser("fonts")
    q.add_argument("family", nargs="+", help='"Family:400,700" or "Family:300..800"')
    q.add_argument("--subset", default="latin")
    q = sub.add_parser("add")
    q.add_argument("package")
    q.add_argument("--also", action="append", help="more files of the package, as a glob")
    q.add_argument("--only", action="store_true", help="only the --also files")
    a, rest = p.parse_known_args()
    if rest and a.cmd != "film":
        p.error("unrecognised: " + " ".join(rest))
    a.rest = [r for r in rest if r != "--"]
    sys.path.insert(0, HERE)
    sys.exit({"look": cmd_look, "sound": cmd_sound, "check": cmd_check, "film": cmd_film, "fonts": cmd_fonts, "add": cmd_add}[a.cmd](a))


if __name__ == "__main__":
    main()
