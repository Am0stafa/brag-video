#!/usr/bin/env python3
"""Does the film flash enough to hurt someone? More than three flashes in a second can trigger a
seizure in people with photosensitive epilepsy.

Runs inside the brag-tools image, on a rendered video. Nothing else here looks for it: a strobe
passes `hyperframes check`, the frame-order test and the reading-time table.

  python3 flash_check.py brag.mp4

It follows WCAG 2.3.1 (three flashes or below threshold), on a 96 by 54 copy of the picture:

  a flash          two opposite swings of relative luminance of at least 10% of white, the darker
                   side below 80% (general), or two opposite swings into and out of a saturated red
  big enough       the swings cover a quarter of some window a third of the frame wide and high (the
                   10 degrees a viewer looks at), within 0.1 s of each other
  too many         more than three flashes in any one second

The copy averages about 20 by 20 pixels into one, so fine detail that shimmers evenly doesn't count.
This is an approximation of the standard and not a certified test (Harding FPA is one): clear every
stretch it names, and don't call a film certified because it passes. Exits 1 when a second goes over.

To fix one: fewer swings (hold a state for four frames or more), smaller ones (bring the two
colours closer in brightness), a smaller area, or a blur across the fast part of a move.
"""
import argparse
import json
import subprocess
import sys

import numpy as np

STEP = 4                         # how far the window slides, in cells
LIMIT = 3


def frames(video):
    st = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                    "stream=r_frame_rate,color_space,width,height", "-of", "json", video],
                                   capture_output=True, text=True, check=True).stdout)["streams"][0]
    num, den = (int(x) for x in st["r_frame_rate"].split("/"))
    matrix = "bt601" if st.get("color_space") in ("smpte170m", "bt470bg") or (
        st.get("color_space") != "bt709" and st.get("height", 0) < 720) else "bt709"
    tall = st["height"] > st["width"]
    W, H = (54, 96) if tall else (54, 54) if st["height"] == st["width"] else (96, 54)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf",
                          f"scale={W}:{H}:flags=area:in_color_matrix={matrix},format=rgb24",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    rgb = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float32) / 255
    return np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4), num / den


def swings(value, least, allowed):
    """+1 / -1 on the frames where a cell completes a rise or a fall of at least `least` since its last
    turning point. `allowed(a, b)` says whether a swing between two frames' states counts."""
    out = np.zeros(value.shape, np.int8)
    ext, at = value[0].copy(), np.zeros(value.shape[1:], np.int32)
    sign = np.zeros(value.shape[1:], np.int8)
    for f in range(1, len(value)):
        v = value[f]
        ok = allowed(at, f)
        up, down = (v - ext >= least) & (sign <= 0) & ok, (ext - v >= least) & (sign >= 0) & ok
        out[f][up], out[f][down] = 1, -1
        sign = np.where(up, 1, np.where(down, -1, sign)).astype(np.int8)
        # follow the value while it keeps going the same way; before the first swing, follow both
        further = up | down | ((sign > 0) & (v > ext)) | ((sign < 0) & (v < ext))
        ext, at = np.where(further, v, ext), np.where(further, f, at)
    return out


def flashes(out, fps):
    """Per frame, the most flashes that any window sees in the second ending there, and which window."""
    near, n, H, W = max(1, round(0.1 * fps)), len(out), out.shape[1], out.shape[2]
    WW, WH = W // 3, H // 3      # the window: 10 degrees of view, a third of the frame each way
    worst, place = np.zeros(n), np.zeros((n, 2), np.int32)
    area = WW * WH
    cover = {}
    for s in (1, -1):
        hit = np.cumsum(np.concatenate([np.zeros((1, H, W), np.int32), (out == s).astype(np.int32)]), 0)
        recent = np.stack([hit[f + 1] - hit[max(0, f + 1 - near)] for f in range(n)]) > 0
        table = np.zeros((n, H + 1, W + 1), np.int32)
        table[:, 1:, 1:] = recent.cumsum(1).cumsum(2)
        cover[s] = table
    for y in range(0, H - WH + 1, STEP):
        for x in range(0, W - WW + 1, STEP):
            state = np.zeros(n, np.int8)
            for s in (1, -1):
                t = cover[s]
                part = (t[:, y + WH, x + WW] - t[:, y, x + WW] - t[:, y + WH, x] + t[:, y, x]) / area
                state[(part >= 0.25) & (out[:, y:y + WH, x:x + WW] == s).any(axis=(1, 2))] = s
            times, last = [], 0
            for f in np.nonzero(state)[0]:
                if state[f] != last:
                    times.append(f)
                    last = state[f]
            times = np.array(times)
            for i in range(len(times)):
                inside = int(np.sum((times <= times[i]) & (times > times[i] - fps)))
                if inside // 2 > worst[times[i]]:
                    worst[times[i]], place[times[i]] = inside // 2, (x, y)
    return worst, place


def report(rgb, fps, t0=0.0):
    """rgb: frames x cells high x cells wide x 3, in linear light, the first of them at t0. Returns (a line for each stretch over the
    limit, the most flashes in any second, where that second is). studio.py calls this on the frames it has drawn."""
    H, W = rgb.shape[1], rgb.shape[2]
    WW, WH = W // 3, H // 3
    lum = rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    total = rgb.sum(3)
    red = np.clip(rgb[..., 0] - rgb[..., 1] - rgb[..., 2], 0, None) * 320
    is_red = (rgb[..., 0] >= 0.8 * total) & (total > 0.02)
    ys, xs = np.mgrid[0:H, 0:W]
    general = flashes(swings(lum, 0.1, lambda at, f: np.minimum(lum[at, ys, xs], lum[f]) < 0.8), fps)
    reds = flashes(swings(red, 20, lambda at, f: is_red[at, ys, xs] | is_red[f]), fps)

    lines = []
    for name, (worst, place) in (("general", general), ("red", reds)):
        bad = np.nonzero(worst > LIMIT)[0]
        groups = []
        for f in bad:
            if groups and f - groups[-1][1] <= fps:
                groups[-1][1] = f
            else:
                groups.append([f, f])
        for f0, f1 in groups:
            x, y = place[f0 + int(worst[f0:f1 + 1].argmax())]
            lines.append(f"{name}: {t0 + max(0, f0 / fps - 1):.2f}–{t0 + f1 / fps:.2f} s, up to {worst[f0:f1 + 1].max():g} in a second "
                         f"(limit {LIMIT}), worst in the part from {100 * x // W}% to {100 * (x + WW) // W}% across and {100 * y // H}% to {100 * (y + WH) // H}% down")
    worst, place = max((general, reds), key=lambda g: g[0].max())
    f = int(worst.argmax())
    x, y = place[f]
    where = f"{t0 + max(0, f / fps - 1):.2f}–{t0 + f / fps:.2f} s, {100 * x // W}% to {100 * (x + WW) // W}% across and {100 * y // H}% to {100 * (y + WH) // H}% down"
    return lines, worst.max(), where


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    a = ap.parse_args()
    lines, worst, _ = report(*frames(a.video))
    for ln in lines:
        print("FLASHES " + ln)
    print(f"flashes: at most {worst:g} in any second (limit {LIMIT}): {'too many' if lines else 'ok'}")
    sys.exit(1 if lines else 0)


if __name__ == "__main__":
    main()
