"""How loud a file is, by FFmpeg's EBU R128 meter: (integrated LUFS, true peak dBTP, loudness range).

Shared by compose_score.py, audio_report.py and studio.py. The ebur128 filter reads to 0.1 and takes a
fifth of the time loudnorm's own measurement does.
"""
import re
import subprocess


def loudness(path):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af",
                          "ebur128=peak=true:framelog=verbose", "-f", "null", "-"], capture_output=True, text=True).stderr
    out = out[out.rindex("Summary:"):]

    def read(name):
        m = re.search(name + r":\s+(-?inf|-?[\d.]+)", out)
        return -99.0 if not m or "inf" in m.group(1) else float(m.group(1))
    return read("I"), read("Peak"), read("LRA")
