"""Process still: one moment of the cut, built up layer by layer (2x2 grid).

  1 source       the master frame, untouched
  2 cut + grade  framing, camera move, grade, grain (tools/render.py finish)
  3 effects      flash / shake / zoom / blur / letterbox (tools/frame_fx.py)
  4 graphics     kinetic type, counters, labels (tools/mograph.py)

usage: python3 tools/layers_demo.py EDL OUT.jpg T [--size=1920x1080]
Footage-derived: write it under work/, never commit it.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
import frame_fx as FXM  # noqa: E402
import look as L  # noqa: E402
import mograph as MG  # noqa: E402
import render as R  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    pos = [a for a in sys.argv[1:] if not a.startswith("--")]
    opt = {a.split("=")[0]: a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--") and "=" in a}
    edl_path, out, T = pos[0], pos[1], float(pos[2])
    edl = json.load(open(edl_path))
    if "--size" in opt:
        edl["size"] = [int(v) for v in opt["--size"].split("x")]
    base = os.path.dirname(os.path.abspath(edl_path))
    edl["sources"] = {k: os.path.join(base, v) if not os.path.isabs(v) else v for k, v in edl["sources"].items()}
    look = L.Look(**{**L.LIFE, **edl.get("look", {})})
    proj = os.path.abspath(os.path.join(HERE, ".."))
    edl["_lut"] = L.write_cube(look, os.path.join(proj, "work", f"look_{look.name}.cube"))
    W, H = edl["size"]
    fps = edl["fps"]
    starts, _ = R.layout(edl)
    k = max(i for i, s in enumerate(starts) if s <= T)
    it = edl["timeline"][k]
    if it["type"] != "shot":
        raise SystemExit(f"t={T}: item {k} is a {it['type']}, pick a time inside a shot")
    tl = T - starts[k]
    src = R.ShotSource(edl, it, W, H, fps, seed=k)
    n = int(round(tl * fps))
    for j in range(n):
        src.next(starts[k] + j / fps)
    graded_in = src.next(T)
    src.close()
    ctx = {"W": W, "H": H, "grain": L.GrainBank(W, H, n=2, size=1.0, seed=3),
           "grain_amt": edl.get("grain", 0.011), "grain_mono": edl.get("grain_mono", 0.026),
           "halation": edl.get("halation", 0.05), "clarity": edl.get("clarity", 0.24),
           "mono_default": edl.get("mono", 0.0),
           "vig": L.vignette_mask(W, H, edl.get("vignette", 0.16))[..., None],
           "vig_mono": L.vignette_mask(W, H, edl.get("vignette_mono", 0.34))[..., None]}
    graded = R.finish(graded_in, it, tl, T, int(T * fps), ctx)
    fx = FXM.FrameFX(edl.get("events", []), W, H).apply(graded.copy(), T)
    gfx = MG.Graphics(edl.get("events", []), W, H).apply(fx.copy(), T)
    # the untouched source frame at the same moment
    live = (it["out"] - it["in"]) / it.get("speed", 1.0)
    s_t = it["in"] + min(tl, live - 1.0 / fps) * it.get("speed", 1.0)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{s_t:.3f}", "-i", edl["sources"][it["src"]], "-frames:v", "1",
                          "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    source = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
    tiles = []
    labels = ["1  source (untouched)", "2  cut + grade", "3  + effects", "4  + motion graphics"]
    f = ImageFont.truetype(os.path.join(HERE, "fonts", "Inter-Medium.ttf"), 22)
    for img, lab in zip([source, graded, fx, gfx], labels):
        t = cv2.resize((np.clip(img, 0, 1) * 255).astype(np.uint8), (W // 2, H // 2), interpolation=cv2.INTER_AREA)
        im = Image.fromarray(t)
        d = ImageDraw.Draw(im)
        tw = d.textlength(lab, font=f)
        d.rectangle([16, 16, 16 + tw + 24, 16 + 40], fill=(10, 10, 10))
        d.text((28, 26), lab, font=f, fill=(232, 226, 214))
        tiles.append(np.asarray(im))
    grid = np.vstack([np.hstack(tiles[:2]), np.hstack(tiles[2:])])
    Image.fromarray(grid).save(out, quality=90)
    print(out, f"item {k} ({it.get('src')} {it['in']:.2f}s) t_local={tl:.2f}")


if __name__ == "__main__":
    main()
