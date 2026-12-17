"""Is the film that run-tests.sh made with studio.py what it should be? Run inside the image: studio-check.py <folder>."""
import json
import re
import subprocess
import sys

import numpy as np
from PIL import Image

d = sys.argv[1]
text = {k: open(f"{d}/{k}.txt").read() for k in ("edit", "sound", "look", "film")}
page = open(f"{d}/composition/index.html").read()
bad = []


def check(name, ok, detail=""):
    print(f"   {name}: {'ok' if ok else 'FAILED'}{' (' + detail + ')' if detail else ''}")
    if not ok:
        bad.append(name)


def probe(entries):
    return json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-show_entries", entries, "-of", "json", f"{d}/brag.mp4"],
                                     capture_output=True, text=True, check=True).stdout)


def frame(n, video="brag.mp4"):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{d}/{video}", "-vf", f"select=eq(n\\,{n}),scale=480:270:in_color_matrix=bt709,format=rgb24",
                          "-frames:v", "1", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(270, 480, 3).astype(int)


check("two edits went in at once", "2 places" in text["edit"])
check("fonts are in the page", "font-family: 'Geist'" in page)
check("sound is in the page", all(f'id="{i}"' in page for i in ("music", "typing", "sfx-click2-01", "sfx-click2-02")))
check("a section off the beat is moved, and said", "2.1 → 2 s" in text["sound"], "2.1 → 2 s")
check("the typing is heard", "heard" in text["sound"] and "heard" in text["film"] and "BURIED" not in text["film"])
check("look prints the words, the pace and the checks", all(re.search(p, text["look"], re.M) for p in ("The words are {typed}", "^pace", "^flashes +ok", "^order +ok")),
      "the word came from a file loaded before the first frame")
v = next(s for s in probe("stream=codec_type,nb_read_packets,width,height")["streams"] if s["codec_type"] == "video")
check("the film's size and length", (v["width"], v["height"], int(v["nb_read_packets"])) == (1920, 1080, 180), f"{v['nb_read_packets']} frames")
poster = np.asarray(Image.open(f"{d}/brag.jpg").convert("RGB").resize((480, 270), Image.BOX)).astype(int)
first, second = np.abs(frame(0) - poster).mean(), np.abs(frame(1) - poster).mean()
check("frame 0 is the poster, frame 1 is the film", first < 3.5 and second > first + 1.5, f"{first:.1f} and {second:.1f} levels of 255 away; the encoder alone takes about 2")
m = re.search(r"sound +(-[\d.]+) LUFS, true peak (-[\d.]+)", text["film"])
plain = np.abs(frame(0, "plain.mp4") - frame(1, "plain.mp4")).mean()
check("with no --poster the film keeps its own first frame", plain < 1.0, f"{plain:.1f} levels between frames 0 and 1")
check("loudness", bool(m) and abs(float(m.group(1)) + 14) <= 0.6 and float(m.group(2)) <= -1.0, m.group(0)[10:] if m else "not printed")
check("credits name what was used", "click2.ogg" in open(f"{d}/credits.md").read() and "Geist" in open(f"{d}/credits.md").read())
took = {k: re.search(r"took +([\d.]+) s", text[k]).group(1) for k in ("look", "film")}
print(f"   look took {took['look']} s, film {took['film']} s")
sys.exit(1 if bad else 0)
