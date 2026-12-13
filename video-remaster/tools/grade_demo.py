"""Grade preview sheets, made with the same finishing code the renderer uses.

    python3 tools/grade_demo.py

writes process/13_grade_life_vs_grey.jpg  (original | life | grey)
       process/14_colour_drain_strip.jpg  (0..100 % grey, as a drain plays)
"""
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import look as L          # noqa: E402
import render as R        # noqa: E402

FONT = os.path.join(HERE, "fonts", "Inter-Medium.ttf")


def load(name, w, h):
    im = cv2.cvtColor(cv2.imread(os.path.join(PROJ, "work", "testfootage", name)), cv2.COLOR_BGR2RGB)
    ih, iw = im.shape[:2]
    s = max(w / iw, h / ih)
    im = cv2.resize(im, (round(iw * s), round(ih * s)), interpolation=cv2.INTER_AREA)
    y0, x0 = (im.shape[0] - h) // 2, (im.shape[1] - w) // 2
    return im[y0:y0 + h, x0:x0 + w].astype(np.float32) / 255.0


def make_ctx(w, h):
    return {"W": w, "H": h, "grain": L.GrainBank(w, h, n=4, size=1.0, seed=3),
            "grain_amt": 0.011, "grain_mono": 0.026, "halation": 0.05, "clarity": 0.24,
            "mono_default": 0.0,
            "vig": L.vignette_mask(w, h, 0.16)[..., None],
            "vig_mono": L.vignette_mask(w, h, 0.34)[..., None]}


def graded(img, m, ctx, look):
    x = look.apply(img)
    return R.finish(x, {"fx": {"mono": m}}, 0.0, 0.0, 0, ctx)


def label(im8, text, size=26):
    pil = Image.fromarray(im8)
    d = ImageDraw.Draw(pil)
    f = ImageFont.truetype(FONT, size)
    x, y = 16, 12
    d.text((x + 1, y + 1), text, font=f, fill=(0, 0, 0))
    d.text((x, y), text, font=f, fill=(255, 255, 255))
    return np.asarray(pil)


def to8(x):
    return (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)


def main():
    look = L.Look(**L.LIFE)
    w, h = 960, 640
    ctx = make_ctx(w, h)
    rows = []
    for name in ("chelsea.png", "coffee.png", "astronaut.png"):
        src = load(name, w, h)
        cells = [to8(src), to8(graded(src, 0.0, ctx, look)), to8(graded(src, 1.0, ctx, look))]
        if not rows:
            cells = [label(cells[0], "ORIGINAL"), label(cells[1], "LIFE  —  bright, crisp"),
                     label(cells[2], "GREY  —  graphic passages")]
        gap = np.full((h, 6, 3), 16, np.uint8)
        rows.append(np.hstack([cells[0], gap, cells[1], gap, cells[2]]))
        rows.append(np.full((6, rows[-1].shape[1], 3), 16, np.uint8))
    sheet = np.vstack(rows[:-1])
    Image.fromarray(sheet).save(os.path.join(PROJ, "process", "13_grade_life_vs_grey.jpg"), quality=90)

    w2, h2 = 640, 420
    ctx2 = make_ctx(w2, h2)
    src = load("chelsea.png", w2, h2)
    strip = []
    for m in (0.0, 0.25, 0.5, 0.75, 1.0):
        strip.append(label(to8(graded(src, m, ctx2, look)), f"{int(m * 100)}% grey", 24))
        strip.append(np.full((h2, 6, 3), 16, np.uint8))
    Image.fromarray(np.hstack(strip[:-1])).save(
        os.path.join(PROJ, "process", "14_colour_drain_strip.jpg"), quality=90)
    print("ok")


if __name__ == "__main__":
    main()
