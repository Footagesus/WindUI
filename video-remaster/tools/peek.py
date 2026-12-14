"""Look at single frames of the source, many at once, to choose shots and framing.

usage: python3 tools/peek.py OUT.jpg SRC "label@time" ["label@time" ...] [--w=640] [--cols=4] [--grid]

time is seconds (1452.3) or m:ss.s (24:12.3). With --grid, faint lines mark every
10 % of the frame so a crop window ("frame": [x, y, w]) can be read off directly.
Writes a contact image; footage-derived, so OUT must be under work/ (gitignored).
"""
from __future__ import annotations

import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = "/home/user/WindUI/video-remaster/tools/fonts/Inter-Regular.ttf"


def parse_t(s):
    if ":" in s:
        m, r = s.split(":")
        return int(m) * 60 + float(r)
    return float(s)


def grab(src, t, w):
    h = int(round(w * 9 / 16 / 2)) * 2
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", src, "-frames:v", "1",
           "-vf", f"scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    b = subprocess.run(cmd, capture_output=True, check=True).stdout
    if len(b) < w * h * 3:
        return np.zeros((h, w, 3), np.uint8)
    return np.frombuffer(b[: w * h * 3], np.uint8).reshape(h, w, 3)


def main(out, src, items, w=640, cols=4, grid=False):
    pairs = []
    for it in items:
        lab, _, t = it.rpartition("@")
        pairs.append((lab or t, parse_t(t)))
    with ThreadPoolExecutor(4) as ex:
        frames = list(ex.map(lambda p: grab(src, p[1], w), pairs))
    h = frames[0].shape[0]
    pad, cap = 6, 24
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (w + pad) + pad, rows * (h + cap + pad) + pad), (14, 14, 14))
    font = ImageFont.truetype(FONT, 17)
    for i, (fr, (lab, t)) in enumerate(zip(frames, pairs)):
        im = Image.fromarray(fr)
        if grid:
            d = ImageDraw.Draw(im, "RGBA")
            for k in range(1, 10):
                a = 110 if k == 5 else 55
                d.line([(w * k / 10, 0), (w * k / 10, h)], fill=(255, 255, 0, a), width=1)
                d.line([(0, h * k / 10), (w, h * k / 10)], fill=(255, 255, 0, a), width=1)
        x = pad + (i % cols) * (w + pad)
        y = pad + (i // cols) * (h + cap + pad)
        sheet.paste(im, (x, y))
        m, s = divmod(t, 60)
        ImageDraw.Draw(sheet).text((x + 2, y + h + 3), f"{lab}  {int(m)}:{s:05.2f}", font=font, fill=(225, 225, 225))
    sheet.save(out, quality=90)
    print(out, sheet.size)


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    o = {k[2:]: v for k, _, v in (x.partition("=") for x in sys.argv[1:] if x.startswith("--"))}
    main(a[0], a[1], a[2:], w=int(o.get("w", 640)), cols=int(o.get("cols", 4)), grid="grid" in o)
