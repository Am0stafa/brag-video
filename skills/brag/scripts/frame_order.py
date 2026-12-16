#!/usr/bin/env python3
"""Does every frame look the same whatever was drawn before it? Compared pixel by pixel.

Runs inside the brag-tools image. Hyperframes renders frames out of order, in parallel workers, so
a frame has to be drawn from its time alone. The launch engine and the tour kit are; a scene of
your own (a canvas, WebGL, a simulation, anything that adds to what it drew before) may not be, and
`hyperframes check` can't tell: it passes a scene that renders as garbage. This snapshots the same
moments twice, forward and backward, each time in a fresh browser, and compares the pictures, so it
works for anything that ends up on screen.

  python3 frame_order.py composition                       # 16 moments, spread over the video
  python3 frame_order.py composition --at 1.2,3.5,8.3      # these moments
  python3 frame_order.py composition --frames 30

A pixel is off when its colour is more than 8 levels of 255 outside anything within one pixel of it in
the other picture: Chrome smooths the edges of gliding text a little differently from one order to
another, and nobody can see that. A moment differs when more than --tolerance of its pixels (default
0.01%) are off. Exits 1 when any does. The usual causes: state kept between frames (a position added
to, a canvas not cleared), Math.random() or the date, requestAnimationFrame or a timer as the clock,
a CSS animation the timeline doesn't drive, an image or a font still loading.
"""
import argparse
import glob
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageFilter


def snapshots(comp, times, out):
    cmd = ["hyperframes", "snapshot", "--at", ",".join(f"{t:g}" for t in times), "--no-end", "-o", out]
    env = dict(os.environ, HYPERFRAMES_NO_UPDATE_CHECK="1", HYPERFRAMES_NO_AUTO_INSTALL="1")
    run = subprocess.run(cmd, cwd=comp, env=env, capture_output=True, text=True)
    files = sorted(glob.glob(os.path.join(out, "frame-*.png")), key=lambda f: int(re.search(r"frame-(\d+)", f).group(1)))
    if len(files) != len(times):
        sys.exit(f"frame_order: asked for {len(times)} snapshots, got {len(files)}\n{run.stdout}{run.stderr}")
    return dict(zip(times, files))


def off(a, b):
    """Where picture a holds a colour that b has nowhere within one pixel."""
    low = np.asarray(b.filter(ImageFilter.MinFilter(3)), dtype=np.int16)
    high = np.asarray(b.filter(ImageFilter.MaxFilter(3)), dtype=np.int16)
    v = np.asarray(a, dtype=np.int16)
    return ((v < low - 8) | (v > high + 8)).any(axis=2)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("composition", help="the composition folder (the one with index.html)")
    ap.add_argument("--at", help="moments in seconds, separated by commas")
    ap.add_argument("--frames", type=int, default=16, help="how many moments when --at is not given")
    ap.add_argument("--tolerance", type=float, default=0.01, help="percent of pixels that may differ")
    a = ap.parse_args()

    if a.at:
        times = sorted({float(t) for t in a.at.split(",") if t.strip()})
    else:
        html = open(os.path.join(a.composition, "index.html"), encoding="utf8").read()
        found = re.search(r'data-composition-id="[^"]*"[^>]*?data-duration="([\d.]+)"', html, re.S) \
            or re.search(r'data-duration="([\d.]+)"', html)
        if not found:
            sys.exit("frame_order: no data-duration in index.html; give the moments with --at")
        step = float(found.group(1)) / a.frames
        times = [round(step * (i + 0.5), 2) for i in range(a.frames)]
    if len(times) < 2:
        sys.exit("frame_order: needs at least two moments")

    bad = 0
    with tempfile.TemporaryDirectory() as tmp:
        forward = snapshots(a.composition, times, os.path.join(tmp, "forward"))
        backward = snapshots(a.composition, times[::-1], os.path.join(tmp, "backward"))
        for t in times:
            x, y = (Image.open(d[t]).convert("RGB") for d in (forward, backward))
            share = 100.0 * float((off(x, y) | off(y, x)).mean())
            if share > a.tolerance:
                bad += 1
                print(f"DIFFERENT at {t:g} s: {share:.2f}% of the pixels depend on what was drawn before")
    print(f"frame order: {len(times)} moments drawn forward and backward: {bad} differ")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
