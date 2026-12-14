"""Look-development test: before/after grid on real test stills, plus a full
pipeline run on a real video clip (decode -> restore -> LUT -> move/weave ->
halation -> grain -> breathing exposure -> vignette -> encode)."""
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
import look as L  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
TF = os.path.join(ROOT, "work", "testfootage")
FONT = os.path.join(HERE, "fonts", "IBMPlexMono-Regular.ttf")


def load(p):
    return np.asarray(Image.open(p).convert("RGB"), np.float32) / 255.0


def finish(img, w, h, t=0.0, idx=0, grain=None):
    img = L.halation(img, strength=0.12, threshold=0.70)
    if grain is not None:
        img = grain.apply(img, strength=0.030, frame_idx=idx)
    img = img * L.vignette_mask(w, h, strength=0.30)[..., None]
    return np.clip(img, 0, 1)


def grid():
    look = L.Look()
    rows = []
    for name in ["chelsea.png", "astronaut.png", "coffee.png"]:
        a = load(os.path.join(TF, name))
        a = cv2.resize(a, (640, int(640 * a.shape[0] / a.shape[1])), interpolation=cv2.INTER_CUBIC)
        h, w = a.shape[:2]
        g = L.GrainBank(w, h, n=2)
        b = finish(look.apply(a), w, h, grain=g)
        rows.append(np.concatenate([a, np.ones((h, 8, 3), np.float32) * 0.05, b], 1))
    W = max(r.shape[1] for r in rows)
    sheet = np.concatenate([np.pad(r, ((0, 8), (0, W - r.shape[1]), (0, 0)), constant_values=0.05) for r in rows], 0)
    im = Image.fromarray((sheet * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, 15)
    d.text((10, 8), "BEFORE", fill=(230, 226, 214), font=f)
    d.text((658, 8), "AFTER  (grade + halation + grain + vignette)", fill=(230, 226, 214), font=f)
    out = os.path.join(ROOT, "process", "03_look_before_after.jpg")
    im.save(out, quality=92)
    print("grid", out)


def clip():
    src = os.path.join(TF, "bikes.mp4")
    sw, sh, fps, dur = L.probe(src)
    lut = L.write_cube(L.Look(), os.path.join(ROOT, "work", "look_witness.cube"))
    OW, OH = 1280, 720
    r = L.Reader(src, 0.0, 6.0, sw, sh, vf_pre=L.restore_chain(sh, "web"), lut=lut, fps=24)
    out = os.path.join(ROOT, "work", "testfootage", "bikes_look.mp4")
    wtr = L.Writer(out, OW, OH, fps=24, crf=18, preset="medium")
    weave, grain = L.Weave(seed=3), L.GrainBank(OW, OH, n=12)
    mv = L.Move(1.02, 1.12, (0.5, 0.5), (0.56, 0.47))
    n_tot = int(6.0 * 24)
    i = 0
    while True:
        fr = r.read()
        if fr is None:
            break
        t = i / 24
        e = L.ease(i / max(1, n_tot - 1), mv.easing)
        s = mv.s0 + (mv.s1 - mv.s0) * e
        cx = mv.c0[0] + (mv.c1[0] - mv.c0[0]) * e
        cy = mv.c0[1] + (mv.c1[1] - mv.c0[1]) * e
        dx, dy, rot = weave(t)
        M = L.camera_matrix(sw, sh, OW, OH, s, cx, cy, dx * OW / 2560, dy * OH / 1440, rot)
        img = cv2.warpAffine(fr, M, (OW, OH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        breath = 1 + 0.006 * math.sin(2 * math.pi * 0.41 * t) + 0.003 * math.sin(2 * math.pi * 1.7 * t + 1)
        img = finish(img * breath, OW, OH, t, i, grain)
        if t > 3.5:  # demo the 'sight fades' treatment over the last 2.5 s
            img = L.sight_fade(img, (t - 3.5) / 2.5, OW, OH)
        wtr.write(img)
        i += 1
    r.close(); wtr.close()
    print("clip", out, i, "frames")
    # contact frames: original vs processed at the same times
    for k, t in enumerate([1.0, 3.0, 5.4]):
        os.system(f"ffmpeg -v error -y -ss {t} -i {src} -frames:v 1 -vf scale=1280:-2 {TF}/o{k}.png")
        os.system(f"ffmpeg -v error -y -ss {t} -i {out} -frames:v 1 {TF}/p{k}.png")


if __name__ == "__main__":
    grid()
    clip()
