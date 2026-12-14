"""Before / after pairs: the master's raw frame next to the rendered frame at the same moment.

usage: python3 tools/before_after.py EDL.json RENDER.mp4 OUT.jpg T1 T2 ... [--w=960]
  T = timeline seconds (or m:ss.s). The left frame is the master at the shot's matching
  source time (whole frame, as shot); the right is the render (graded, reframed, finished).
Footage-derived: write OUT under work/, never into the repository.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from render import item_duration, layout  # noqa: E402


def secs(s):
    if ":" in s:
        m, x = s.split(":")
        return int(m) * 60 + float(x)
    return float(s)


def grab(path, t, w):
    h = w * 9 // 16
    out = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1",
                          "-vf", f"scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return Image.fromarray(np.frombuffer(out, np.uint8).reshape(h, w, 3))


def main(argv):
    w = 960
    args = []
    for a in argv:
        if a.startswith("--w="):
            w = int(a[4:])
        else:
            args.append(a)
    edl_p, render_p, out_p, times = args[0], args[1], args[2], [secs(x) for x in args[3:]]
    edl = json.load(open(edl_p))
    base = os.path.dirname(os.path.abspath(edl_p))
    starts, _ = layout(edl)
    f_lab = ImageFont.truetype(os.path.join(HERE, "fonts", "Inter-Medium.ttf"), max(14, w // 48))
    rows = []
    for T in times:
        k = max(i for i, s in enumerate(starts) if s <= T)
        it = edl["timeline"][k]
        if it["type"] != "shot":
            raise SystemExit(f"{T}: not a shot ({it['type']})")
        src = os.path.join(base, edl["sources"][it["src"]])
        st = it["in"] + min(T - starts[k], item_duration(it))
        a, b = grab(src, min(st, it["out"] - 0.04), w), grab(render_p, T, w)
        row = Image.new("RGB", (2 * w + 12, a.height), (14, 14, 14))
        row.paste(a, (0, 0)); row.paste(b, (w + 12, 0))
        d = ImageDraw.Draw(row)
        m, s = divmod(st, 60)
        for x, txt in ((14, f"master  {int(m)}:{s:05.2f}"), (w + 26, f"remaster  {int(T // 60)}:{T % 60:05.2f}")):
            d.text((x + 1, 13), txt, font=f_lab, fill=(0, 0, 0))
            d.text((x, 12), txt, font=f_lab, fill=(236, 232, 224))
        rows.append(row)
    sheet = Image.new("RGB", (rows[0].width, sum(r.height for r in rows) + 12 * (len(rows) - 1)), (14, 14, 14))
    y = 0
    for r in rows:
        sheet.paste(r, (0, y)); y += r.height + 12
    sheet.save(out_p, quality=90)
    print(out_p, sheet.size)


if __name__ == "__main__":
    main(sys.argv[1:])
