"""Texture factory for the Bloxd 3D documentary: every surface the 3D scenes use,
generated here so the look is tactile and editorial (paper grain, halftone, ink, grunge)
instead of flat. Output goes to remotion/public/tex/ (gitignored: some textures are built
from captured web pages and thumbnails).

usage: python3 -I tools/bloxd_tex.py [group ...]     groups: bg paper sprites tags polaroids
                                                      prints browser stamps digits docs all
Run from video-remaster/. Captures are read from work/bloxd/web and work/bloxd/thumbs.
"""
from __future__ import annotations

import json
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "remotion", "public", "tex")
WEB = os.path.join(ROOT, "work", "bloxd", "web")
THUMBS = os.path.join(ROOT, "work", "bloxd", "thumbs")
FONTS = os.path.join(ROOT, "work", "bloxd", "fonts")


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


ANTON, BEBAS, ELITE = "Anton-Regular.ttf", "BebasNeue-Regular.ttf", "SpecialElite-Regular.ttf"
MARKER, CAVEAT, MONO, MONOB = "PermanentMarker-Regular.ttf", "Caveat-Bold.ttf", "JetBrainsMono-Medium.ttf", "JetBrainsMono-ExtraBold.ttf"


# ----------------------------------------------------------------------------- noise

def spectral(h, w, beta, rng):
    """Periodic (tileable) noise with a 1/f^beta spectrum, normalised to 0..1."""
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.rfftfreq(w)[None, :]
    f = np.sqrt(fx * fx + fy * fy)
    f[0, 0] = 1.0
    spec = (rng.standard_normal((h, w // 2 + 1)) + 1j * rng.standard_normal((h, w // 2 + 1))) / f ** beta
    spec[0, 0] = 0
    n = np.fft.irfft2(spec, s=(h, w))
    n -= n.min()
    return n / max(n.max(), 1e-9)


def blobs(h, w, cell, rng):
    """Smooth value noise: random grid of `cell` px upsampled with cubic interpolation."""
    gh, gw = max(2, h // cell + 3), max(2, w // cell + 3)
    g = rng.random((gh, gw)).astype(np.float32)
    up = cv2.resize(g, (gw * cell, gh * cell), interpolation=cv2.INTER_CUBIC)
    oy, ox = cell, cell
    return np.clip(up[oy:oy + h, ox:ox + w], 0, 1)


def fbm(h, w, base, octaves, rng, gain=0.5):
    tot, amp, s = np.zeros((h, w), np.float32), 1.0, 0.0
    cell = base
    for _ in range(octaves):
        tot += amp * blobs(h, w, max(2, int(cell)), rng)
        s += amp
        amp *= gain
        cell /= 2
    return tot / s


def normal_map(height, strength):
    gx = cv2.Sobel(height.astype(np.float32), cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(height.astype(np.float32), cv2.CV_32F, 0, 1, ksize=3)
    n = np.dstack([-gx * strength, gy * strength, np.ones_like(gx)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return ((n * 0.5 + 0.5) * 255).astype(np.uint8)


def save(img, name, q=90):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    if isinstance(img, np.ndarray):
        img = Image.fromarray(img)
    if name.endswith(".jpg"):
        img.convert("RGB").save(p, quality=q, subsampling=0)
    else:
        img.save(p, optimize=False, compress_level=6)
    print("wrote", os.path.relpath(p, ROOT), img.size)


def colorize(v, lo, hi):
    lo, hi = np.array(lo, np.float32), np.array(hi, np.float32)
    return lo + (hi - lo) * v[..., None]


def halftone(h, w, spacing, radius_map, angle_deg=45):
    """Dot screen: 1 inside a dot, 0 outside; dot radius (0..1 of half spacing) from radius_map."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = math.radians(angle_deg)
    u = (xx * math.cos(a) + yy * math.sin(a)) / spacing
    v = (-xx * math.sin(a) + yy * math.cos(a)) / spacing
    du, dv = u - np.round(u), v - np.round(v)
    d = np.sqrt(du * du + dv * dv) * 2  # 0 at centre, 1 at the cell edge midpoint
    r = radius_map
    return np.clip((r - d) * spacing * 0.5 + 0.5, 0, 1)  # anti-aliased edge


def scratches(img, n, rng, col, alpha, length=(80, 600), width=(1, 2)):
    h, w = img.shape[:2]
    layer = np.zeros((h, w), np.float32)
    for _ in range(n):
        x, y = rng.integers(0, w), rng.integers(0, h)
        ang = rng.uniform(0, math.pi)
        ln = rng.uniform(*length)
        pts = []
        for t in np.linspace(0, 1, 12):
            pts.append((int(x + math.cos(ang) * ln * t + rng.normal(0, 2)), int(y + math.sin(ang) * ln * t + rng.normal(0, 2))))
        cv2.polylines(layer, [np.array(pts, np.int32)], False, float(rng.uniform(0.4, 1.0)), int(rng.integers(*width)) + 0, cv2.LINE_AA)
    layer = cv2.GaussianBlur(layer, (0, 0), 0.6)[..., None] * alpha
    return img * (1 - layer) + np.array(col, np.float32) * layer


# ----------------------------------------------------------------------------- backdrops

BACKDROPS = {
    # name: (dark colour, light colour, dot colour, dot alpha, style)
    "plaster": ((22, 19, 17), (62, 54, 46), (12, 10, 9), 0.30, "plaster"),
    "cork": ((34, 25, 19), (84, 64, 48), (18, 13, 9), 0.16, "cork"),
    "paper": ((88, 70, 50), (150, 128, 98), (60, 45, 32), 0.20, "paper"),
    "chalk": ((16, 22, 21), (44, 54, 51), (8, 12, 11), 0.22, "chalk"),
    "forest": ((10, 20, 14), (36, 56, 40), (4, 10, 6), 0.28, "plaster"),
    "blue": ((8, 14, 32), (30, 48, 92), (2, 5, 14), 0.40, "plaster"),
    "grunge": ((14, 14, 16), (46, 44, 46), (6, 6, 7), 0.30, "plaster"),
}


def backdrop(name, w=4096, h=2304, seed=1):
    dark, light, dotc, dota, style = BACKDROPS[name]
    rng = np.random.default_rng(seed + sum(map(ord, name)))
    mott = fbm(h, w, 900, 6, rng, 0.55)
    fine = spectral(h, w, 0.9, rng)
    stains = blobs(h, w, 520, rng)
    v = 0.15 + 0.6 * mott + 0.18 * (fine - 0.5)
    v -= 0.30 * np.clip(stains - 0.55, 0, 1) * 2.0
    if style == "cork":
        gr = spectral(h, w, 0.05, rng)          # near-white noise: fine granules, a few px each
        gr = cv2.GaussianBlur(gr.astype(np.float32), (0, 0), 1.1)
        gr = (gr - gr.mean()) / (gr.std() + 1e-6)
        grains = np.clip(gr * 0.5 + 0.5, 0, 1)
        v = 0.22 + 0.5 * mott + 0.22 * (grains - 0.5) - 0.12 * np.clip(-gr - 1.2, 0, 1)
    if style == "paper":
        fib = np.zeros((h, w), np.float32)
        for _ in range(2600):
            x, y = rng.integers(0, w), rng.integers(0, h)
            pts = [(x, y)]
            ang = rng.uniform(0, 2 * math.pi)
            for _k in range(8):
                ang += rng.normal(0, 0.35)
                x, y = x + math.cos(ang) * 9, y + math.sin(ang) * 9
                pts.append((int(x), int(y)))
            cv2.polylines(fib, [np.array(pts, np.int32)], False, float(rng.uniform(0.3, 1)), 1, cv2.LINE_AA)
        v = 0.35 + 0.45 * mott + 0.12 * (fine - 0.5) - 0.08 * cv2.GaussianBlur(fib, (0, 0), 0.7)
        for _ in range(5):  # coffee rings
            cx, cy, r = rng.integers(300, w - 300), rng.integers(300, h - 300), rng.integers(90, 220)
            ring = np.zeros((h, w), np.float32)
            cv2.circle(ring, (int(cx), int(cy)), int(r), 1.0, int(rng.integers(6, 14)), cv2.LINE_AA)
            v -= 0.10 * cv2.GaussianBlur(ring, (0, 0), 5)
    v = np.clip(v, 0, 1)
    rgb = colorize(v, dark, light)
    # halftone grid whose dot size follows the large-scale mottling, like a cheap print
    rad = 0.25 + 0.55 * blobs(h, w, 700, rng)
    dots = halftone(h, w, 22 if style == "cork" else 9, rad, 45)
    if style != "cork":
        dota *= 0.6  # a fine, quiet screen: it should read as print texture, not perforated metal
    rgb = rgb * (1 - dots[..., None] * dota) + np.array(dotc, np.float32) * dots[..., None] * dota
    if style == "chalk":
        smear = np.clip(fbm(h, w, 600, 5, rng) - 0.45, 0, 1) * 0.35
        rgb = rgb + smear[..., None] * np.array([120, 130, 125], np.float32)
        img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(img, "RGBA")
        f = font(CAVEAT, 120)
        sums = ["sin²x + cos²x = 1", "a² + b² = c²", "tan 45° = 1", "x = (-b ± √(b²-4ac)) / 2a",
                "∫ 2x dx = x² + C", "y = mx + c", "πr²", "3x + 7 = 22"]
        for i, s in enumerate(sums * 3):
            d.text((int(rng.integers(0, w - 900)), int(rng.integers(0, h - 150))), s, font=f, fill=(200, 210, 205, int(rng.integers(14, 34))))
        rgb = np.asarray(img.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)
    rgb = scratches(rgb, 260, rng, (v.mean() * 0 + 8, 8, 8), 0.22)
    rgb = scratches(rgb, 120, rng, tuple(np.array(light) * 1.25), 0.10)
    # soft photographic falloff toward the edges
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    vig = 1 - 0.35 * (((xx / w - 0.5) * 1.6) ** 2 + ((yy / h - 0.5) * 1.8) ** 2)
    rgb *= np.clip(vig, 0.4, 1)[..., None]
    save(np.clip(rgb, 0, 255).astype(np.uint8), f"bg_{name}.jpg", 88)
    height = 0.6 * fine + 0.4 * mott - 0.15 * dots * dota
    if style == "cork":
        height = spectral(h, w, 0.5, rng)
    small = cv2.resize(height, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    save(normal_map(small, 6.0 if style != "cork" else 10.0), f"bg_{name}_n.jpg", 90)


# ----------------------------------------------------------------------------- paper materials

def paper_set():
    rng = np.random.default_rng(7)
    n = 1024
    fib = spectral(n, n, 0.6, rng)
    low = spectral(n, n, 2.0, rng)
    hgt = 0.7 * fib + 0.3 * low
    save(normal_map(hgt, 3.5), "paper_n.jpg")
    alb = colorize(0.75 + 0.18 * (low - 0.5) + 0.08 * (fib - 0.5), (150, 138, 116), (250, 243, 226))
    save(np.clip(alb, 0, 255).astype(np.uint8), "paper_albedo.jpg")
    # kraft card for tags
    alb = colorize(0.5 + 0.35 * (low - 0.5) + 0.25 * (fib - 0.5), (120, 86, 52), (196, 156, 108))
    save(np.clip(alb, 0, 255).astype(np.uint8), "kraft_albedo.jpg")
    # rough ink grain used by stamps, highlighter and ink strokes
    g = spectral(512, 512, 0.25, rng)
    save((np.clip((g - 0.15) * 1.6, 0, 1) * 255).astype(np.uint8), "ink_grain.png")


def aged_paper(w, h, seed, base=(236, 229, 214), dark=0.10):
    rng = np.random.default_rng(seed)
    fib = spectral(h, w, 0.7, rng)
    low = blobs(h, w, max(40, min(w, h) // 2), rng)
    v = 1 - dark * low - 0.05 * (fib - 0.5)
    rgb = np.array(base, np.float32)[None, None, :] * v[..., None]
    rgb[..., 2] *= 0.985 - 0.03 * low  # slight yellowing
    # darker, worn edges
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    e = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
    rgb *= (1 - 0.18 * np.exp(-e / 10.0))[..., None]
    return np.clip(rgb, 0, 255)


# ----------------------------------------------------------------------------- sprites

def sprites():
    s = 256
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    r = np.sqrt((xx - s / 2 + 0.5) ** 2 + (yy - s / 2 + 0.5) ** 2) / (s / 2)
    # bokeh: flat disc, soft edge, faint brighter rim and a little onion-ring texture
    disc = np.clip((0.93 - r) * 18, 0, 1)
    rim = np.exp(-((r - 0.86) / 0.05) ** 2) * 0.35
    rings = 0.06 * np.sin(r * 38)
    a = np.clip(disc * (0.62 + rim + rings), 0, 1)
    save(Image.fromarray((np.dstack([np.full((s, s, 3), 255, np.float32), a[..., None] * 255])).astype(np.uint8), "RGBA"), "bokeh.png")
    # soft dust speck
    a = np.exp(-(r * 2.6) ** 2)
    save(Image.fromarray((np.dstack([np.full((s, s, 3), 255, np.float32), a[..., None] * 255])).astype(np.uint8), "RGBA"), "dust.png")
    # hair / fibre speck for the lens
    img = Image.new("L", (s, s), 0)
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(3)
    pts = [(40, 140)]
    ang = -0.4
    for _ in range(14):
        ang += rng.normal(0, 0.3)
        x, y = pts[-1]
        pts.append((x + math.cos(ang) * 13, y + math.sin(ang) * 13))
    d.line(pts, fill=255, width=3, joint="curve")
    img = img.filter(ImageFilter.GaussianBlur(1.5))
    save(Image.merge("RGBA", [Image.new("L", (s, s), 255)] * 3 + [img]), "fibre.png")
    # light leak: warm streak, alpha falls off to the edges
    w, h = 1024, 512
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = xx / w, yy / h
    core = np.exp(-((v - 0.5) / 0.22) ** 2) * np.exp(-((u - 0.45) / 0.34) ** 2)
    hot = np.exp(-((v - 0.5) / 0.08) ** 2) * np.exp(-((u - 0.5) / 0.16) ** 2)
    col = np.dstack([np.full_like(u, 255), 120 + 110 * hot, 40 + 90 * hot])
    a = np.clip(core * 0.85 + hot * 0.5, 0, 1)
    save(Image.fromarray(np.dstack([col, a * 255]).astype(np.uint8), "RGBA"), "leak.png")
    # highlighter stroke: streaky, ragged ends (grey = coverage, colour applied in the shader)
    w, h = 2048, 256
    rng = np.random.default_rng(11)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    edge_t = 34 + 10 * blobs(1, w, 64, rng)[0] + 4 * blobs(1, w, 9, rng)[0]
    edge_b = h - 34 - 10 * blobs(1, w, 64, rng)[0] - 4 * blobs(1, w, 9, rng)[0]
    inside = np.clip((yy - edge_t[None, :]) * 0.6, 0, 1) * np.clip((edge_b[None, :] - yy) * 0.6, 0, 1)
    streak = 0.82 + 0.18 * cv2.resize(rng.random((h // 4, 1)).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    ends = np.clip(xx / 60, 0, 1) * np.clip((w - xx) / 40, 0, 1)
    over = 1 + 0.25 * np.exp(-((xx - 30) / 40) ** 2) + 0.25 * np.exp(-((w - 30 - xx) / 40) ** 2)  # ink pools at the ends
    cov = np.clip(inside * streak * ends * over, 0, 1)
    save((cov * 255).astype(np.uint8), "hl_stroke.png")


# ----------------------------------------------------------------------------- tags

DOMAINS = ["bloxdk12.com", "bloxd.com", "bloxd.dev", "doodlecube.io", "bloxdhop.io", "eviltower.io", "playbloxd.com",
           "buildminecreate.com", "buildhub.work", "buildhub.club", "skillhub.vip", "classcraft.space", "classcraft.site",
           "collabspace.space", "creativebuilding.site", "creativebuilding.space", "unbloxd.com", "unbloxd.site",
           "bloxdunblocked.com", "bloxdunblocked.space", "unblockedbloxd.com", "unblockedbloxd.us", "bloxdunblocked.org",
           "bloxdunblocked.work", "bloxed.net", "bloxdio.space", "bedwars.space", "bedwarsonline.net",
           "iogamesunblocked.com", "unblockedgames.club", "math.wales", "math.cymru", "geometry.com.de",
           "trigonometry.website", "geometry.quest", "geometries.top", "maths.icu", "geologies.top", "archeology.top"]


def tag(text, idx, w=720, h=320):
    """Kraft luggage tag: clipped corners on the left, a reinforced hole, typed domain name."""
    rng = np.random.default_rng(100 + idx)
    base = aged_paper(w, h, 200 + idx, base=(198, 158, 110), dark=0.18)
    img = Image.fromarray(base.astype(np.uint8)).convert("RGBA")
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    c = 70
    md.polygon([(c, 0), (w, 0), (w, h), (c, h), (0, h - c), (0, c)], fill=255)
    md.ellipse((48, h // 2 - 22, 92, h // 2 + 22), fill=0)
    d = ImageDraw.Draw(img)
    d.ellipse((34, h // 2 - 36, 106, h // 2 + 36), fill=(214, 200, 170))
    d.ellipse((34, h // 2 - 36, 106, h // 2 + 36), outline=(150, 128, 96), width=3)
    # typed text, fitted to width
    size = 76
    while size > 30 and font(ELITE, size).getlength(text) > w - 190:
        size -= 2
    f = font(ELITE, size)
    tw = f.getlength(text)
    x0 = 140 + (w - 170 - tw) / 2
    ink = Image.new("L", (w, h), 0)
    ImageDraw.Draw(ink).text((x0, h / 2), text, font=f, fill=255, anchor="lm")
    ink = np.asarray(ink).astype(np.float32) / 255
    grain = blobs(h, w, 3, rng) * 0.5 + 0.5
    ink = np.clip(ink * (0.65 + 0.45 * grain), 0, 1)
    arr = np.asarray(img).astype(np.float32)
    inkc = np.array([34, 28, 30, 255], np.float32)
    arr = arr * (1 - ink[..., None]) + inkc * ink[..., None]
    # small index number, top right, like a filing tag
    out = Image.fromarray(arr.astype(np.uint8))
    ImageDraw.Draw(out).text((w - 26, 22), f"{idx + 1:02d}/39", font=font(ELITE, 30), fill=(110, 72, 44, 255), anchor="ra")
    out.putalpha(mask.filter(ImageFilter.GaussianBlur(0.7)))
    return out


def tags():
    for i, dmn in enumerate(DOMAINS):
        save(tag(dmn, i), f"tag_{i:02d}.png")
    json.dump(DOMAINS, open(os.path.join(OUT, "domains.json"), "w"))


# ----------------------------------------------------------------------------- polaroids

def load_rgb(path, crop=None):
    im = Image.open(path).convert("RGB")
    if crop:
        W, H = im.size
        x0, y0, x1, y1 = crop
        if max(crop) <= 1.0:
            x0, x1, y0, y1 = x0 * W, x1 * W, y0 * H, y1 * H
        im = im.crop((int(x0), int(y0), int(x1), int(y1)))
    return im


def fit_cover(im, w, h, focus=(0.5, 0.5)):
    W, H = im.size
    s = max(w / W, h / H)
    im = im.resize((max(w, int(W * s + 0.5)), max(h, int(H * s + 0.5))), Image.LANCZOS)
    W, H = im.size
    x = int((W - w) * focus[0])
    y = int((H - h) * focus[1])
    return im.crop((x, y, x + w, y + h))


def photo_treat(im, seed, fade=0.10, warm=True):
    rng = np.random.default_rng(seed)
    a = np.asarray(im).astype(np.float32) / 255
    a = fade + (1 - fade * 1.6) * a  # lifted blacks, softer whites
    if warm:
        a = a * np.array([1.03, 1.0, 0.92])
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    vig = 1 - 0.28 * (((xx / w - 0.5) * 2) ** 2 + ((yy / h - 0.5) * 2) ** 2) ** 1.3
    a *= vig[..., None]
    a += (rng.standard_normal((h, w, 1)) * 0.025)
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def polaroid(src, crop, caption, name, seed, focus=(0.5, 0.5), photo_aspect=1.0):
    W, H = 1000, int(1000 * 1.2)
    frame = aged_paper(W, H, seed, base=(238, 232, 219), dark=0.08)
    img = Image.fromarray(frame.astype(np.uint8))
    pw = W - 2 * 56
    ph = int(pw / photo_aspect)
    photo = photo_treat(fit_cover(load_rgb(src, crop), pw, ph, focus), seed)
    img.paste(photo, (56, 56))
    d = ImageDraw.Draw(img)
    d.rectangle((56, 56, 56 + pw - 1, 56 + ph - 1), outline=(70, 64, 58), width=2)
    # handwritten caption
    f = font(MARKER, 64)
    size = 64
    while f.getlength(caption) > W - 120 and size > 30:
        size -= 2
        f = font(MARKER, size)
    cap = Image.new("RGBA", (W, 200), (0, 0, 0, 0))
    ImageDraw.Draw(cap).text((W / 2, 100), caption, font=f, fill=(28, 30, 44, 235), anchor="mm")
    rng = np.random.default_rng(seed)
    cap = cap.rotate(float(rng.uniform(-2.5, 2.5)), resample=Image.BICUBIC)
    y_cap = 56 + ph + (H - 56 - ph) // 2 - 100
    img.paste(cap, (0, y_cap), cap)
    save(img, f"pol_{name}.jpg", 90)


POLAROIDS = [
    # name, source, crop (fractions), caption, focus
    ("jam", f"{WEB}/itch_jam_entries.png", (0.0, 0.0, 0.62, 0.62), "Jan 2021: a student game jam", (0.35, 0.3)),
    ("home", f"{WEB}/math_wales.png", (0.0, 0.0, 1.0, 1.0), "\"15M players a month\" (company claim)", (0.5, 0.4)),
    ("frog", f"{THUMBS}/Yp_Duy5rMTU.jpg", (0, 60, 640, 420), "\"perma-banned\"", (0.5, 0.5)),
    ("quit", f"{THUMBS}/XVjXV7IWlyc.jpg", None, "\"I QUIT\"", (0.3, 0.5)),
    ("mayhem", f"{THUMBS}/pJKLmLlqOig.jpg", None, "\"GOODBYE\"", (0.35, 0.5)),
    ("strike", f"{THUMBS}/Yv3InG-RTMM.jpg", (0.36, 0.0, 1.0, 1.0), "\"I got a copyright strike\"", (0.5, 0.5)),
    ("hyper", f"{WEB}/bloxd_hyper.png", (0.18, 0.08, 0.86, 0.9), "$11.99 / month", (0.5, 0.45)),
    ("p2w", f"{THUMBS}/TFCOY9Ur1JU.jpg", None, "\"OFFICIALLY pay to win\"", (0.5, 0.5)),
    ("bad", f"{THUMBS}/imXF4cLfRyM.jpg", None, "\"Is Bloxd.io actually bad?\"", (0.5, 0.5)),
    ("p2w2", f"{THUMBS}/X5UquNRACeE.jpg", None, "\"PAY TO WIN!\"", (0.5, 0.5)),
    ("problem", f"{THUMBS}/evg1hmNRNaw.jpg", None, "\"the problem: hyper rank\"", (0.4, 0.5)),
    ("crazy", f"{THUMBS}/Eh48_FrjRSc.jpg", (0.0, 0.0, 0.56, 1.0), "\"HyperRank is pay to win?\"", (0.5, 0.5)),
    ("trailer", f"{THUMBS}/2N4m-PXYZqM.jpg", None, "the official trailer", (0.5, 0.5)),
    ("same", f"{WEB}/math_wales.png", (0.0, 0.0, 1.0, 1.0), "all 39: the same game", (0.5, 0.4)),
]


def polaroids(only=None):
    for i, (name, src, crop, cap, focus) in enumerate(POLAROIDS):
        if only and name not in only:
            continue
        polaroid(src, crop, cap, name, 300 + i, focus)


# ----------------------------------------------------------------------------- clippings and calendar (chapter 1)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"


def clipping_lockdown():
    """A torn newsprint clipping (no masthead, no real paper's name): kicker, headline, two text columns."""
    w, h = 1400, 1060
    rng = np.random.default_rng(611)
    img = Image.fromarray(aged_paper(w, h, 611, base=(224, 218, 200), dark=0.13).astype(np.uint8))
    d = ImageDraw.Draw(img)
    INK = (30, 28, 30)
    d.text((80, 92), "UK  ·  WEDNESDAY 6 JANUARY 2021", font=font(SERIF, 34), fill=(90, 70, 60), anchor="lm")
    d.line((80, 124, w - 80, 124), fill=INK, width=3)
    hf = font(SERIF_B, 104)
    d.text((80, 200), "Third national", font=hf, fill=INK, anchor="lm")
    d.text((80, 312), "lockdown begins", font=hf, fill=INK, anchor="lm")
    d.text((80, 400), "Stay at home. Campuses empty as teaching moves online.", font=font(SERIF, 40), fill=(60, 56, 56), anchor="lm")
    body = ("People across England were told to stay at home from today under new national restrictions. "
            "Schools and colleges move to remote learning for most pupils, and universities have told most "
            "students not to return to campus until at least mid-February. Non-essential shops, gyms and "
            "venues close. Households may not mix indoors. Ministers say the measures will be reviewed in "
            "the weeks ahead as the vaccine programme expands across the country. ") * 3
    bf = font(SERIF, 30)
    colw = (w - 80 * 2 - 60) // 2
    words = body.split()
    x0s = [80, 80 + colw + 60]
    y, col, line = 470, 0, ""
    for wd in words:
        trial = (line + " " + wd).strip()
        if bf.getlength(trial) > colw:
            d.text((x0s[col], y), line, font=bf, fill=(48, 46, 46), anchor="lm")
            y += 40
            line = wd
            if y > h - 70:
                col += 1
                y = 470
                if col > 1:
                    break
        else:
            line = trial
    d.line((80 + colw + 30, 450, 80 + colw + 30, h - 60), fill=(120, 112, 100), width=2)
    arr = np.asarray(img).astype(np.float32)
    # newsprint: grey-yellow, slightly blurred ink, show-through from the other side
    ghost = cv2.GaussianBlur(np.asarray(img.transpose(Image.FLIP_LEFT_RIGHT).convert("L")).astype(np.float32), (0, 0), 2.5)
    arr = arr * 0.96 + (ghost[..., None] - 200) * 0.01 + 8
    arr = cv2.GaussianBlur(arr, (0, 0), 0.6)
    m, fringe = torn_mask(w, h, 612, rough=14)
    arr = arr * (1 - fringe[..., None]) + np.array([238, 233, 218]) * fringe[..., None]
    out = np.dstack([np.clip(arr, 0, 255), m * 255]).astype(np.uint8)
    save(Image.fromarray(out, "RGBA"), "clip_lockdown.png")


CAL_PAGES = [(12, 2026), (11, 2026), (9, 2026), (6, 2026), (2, 2026), (10, 2025), (5, 2025), (12, 2024), (7, 2024), (2, 2024), (9, 2023),
             (4, 2023), (11, 2022), (6, 2022), (1, 2022), (9, 2021), (6, 2021), (4, 2021), (3, 2021), (2, 2021), (1, 2021)]


def calendar_page(month, year, w=640, seed=0):
    """One sheet of a wall calendar: binding holes, month and year, a Monday-first day grid."""
    import calendar as _cal
    h = int(w * 1.24)
    sc = w / 1000
    img = Image.fromarray(aged_paper(w, h, 640 + seed, base=(238, 233, 220), dark=0.08).astype(np.uint8))
    d = ImageDraw.Draw(img)
    INK, RED = (28, 26, 28), (176, 32, 32)
    for k in range(14):  # binding holes, symmetric: the twin-loop wire passes through these
        x = (45 + 70 * k) * sc
        d.ellipse((x - 8 * sc, 18 * sc, x + 8 * sc, 34 * sc), fill=(20, 18, 18))
    # perforation: a row of tiny slits just under the binding, where the sheet tears off
    for x in np.arange(14 * sc, w - 10 * sc, 9 * sc):
        d.line((x, 57 * sc, x + 4.5 * sc, 57 * sc), fill=(150, 142, 130), width=max(1, int(2 * sc)))
    name = _cal.month_name[month].upper()
    f = font(ANTON, int(170 * sc))
    while f.getlength(name) > w - 120 * sc:
        f = font(ANTON, int(f.size * 0.94))
    d.text((w / 2, 170 * sc), name, font=f, fill=RED, anchor="mm")
    d.text((w / 2, 400 * sc), str(year), font=font(ANTON, int(250 * sc)), fill=INK, anchor="mm")
    days = ["M", "T", "W", "T", "F", "S", "S"]
    gx0, gy0, cw, ch = 90 * sc, 650 * sc, (w - 180 * sc) / 7, 96 * sc
    for i, dd in enumerate(days):
        d.text((gx0 + cw * (i + 0.5), gy0 - 36 * sc), dd, font=font(ELITE, int(40 * sc)), fill=(110, 100, 92), anchor="mm")
    first, n = _cal.monthrange(year, month)  # first: Monday = 0
    for day in range(1, n + 1):
        r, c = divmod(day - 1 + first, 7)
        d.text((gx0 + cw * (c + 0.5), gy0 + ch * (r + 0.5)), str(day), font=font(ELITE, int(52 * sc)), fill=RED if c >= 5 else INK, anchor="mm")
    d.line((90 * sc, 566 * sc, w - 90 * sc, 566 * sc), fill=(150, 140, 128), width=2)
    return img


def calendar_pages():
    # the last sheet (January 2021) gets a full-frame close-up, so it is printed at twice the resolution
    for i, (m, y) in enumerate(CAL_PAGES):
        last = i == len(CAL_PAGES) - 1
        save(calendar_page(m, y, w=1600 if last else 800, seed=i), f"calp_{i:02d}.jpg", 92 if last else 90)


def clipping_back():
    """The other side of the lockdown clipping: weather, small ads and a crossword, upside down when the flap is folded.
    Mirrored left-right, because the mesh shows it from behind; the torn outline is the front's, point for point."""
    w, h = 1400, 1060
    rng = np.random.default_rng(613)
    img = Image.fromarray(aged_paper(w, h, 613, base=(222, 216, 197), dark=0.12).astype(np.uint8))
    d = ImageDraw.Draw(img)
    INK, MUTE = (34, 32, 34), (80, 74, 70)
    d.text((80, 90), "WEATHER", font=font(SERIF_B, 58), fill=INK, anchor="lm")
    d.line((80, 128, 700, 128), fill=INK, width=3)
    fc = ["Cold and bright for most, with a hard frost", "overnight. Patchy fog slow to clear in the", "south. Highs of 3C to 5C, feeling colder in", "the wind. Wintry showers on northern hills."]
    for i, ln in enumerate(fc):
        d.text((80, 178 + i * 40), ln, font=font(SERIF, 30), fill=(52, 50, 50), anchor="lm")
    # a temperature strip
    for i, (day, hi) in enumerate([("THU", "4°"), ("FRI", "3°"), ("SAT", "5°"), ("SUN", "2°")]):
        x = 80 + i * 150
        d.rectangle((x, 360, x + 130, 470), outline=MUTE, width=2)
        d.text((x + 65, 390), day, font=font(SERIF_B, 28), fill=MUTE, anchor="mm")
        d.text((x + 65, 440), hi, font=font(SERIF_B, 44), fill=INK, anchor="mm")
    # small ads in ruled boxes
    ads = [("FOR SALE", "Oak dining table, six chairs.", "Good condition. Buyer collects."), ("LOST", "Grey tabby cat, answers to Biscuit.", "Last seen near the park gates."),
           ("WANTED", "Old vinyl records, any condition.", "Fair prices paid, cash on collection."), ("TUITION", "Maths and physics, GCSE to A level.", "Online lessons available.")]
    y = 520
    for head, l1, l2 in ads:
        d.rectangle((80, y, 690, y + 118), outline=MUTE, width=2)
        d.text((100, y + 26), head, font=font(SERIF_B, 28), fill=INK, anchor="lm")
        d.text((100, y + 62), l1, font=font(SERIF, 26), fill=(52, 50, 50), anchor="lm")
        d.text((100, y + 94), l2, font=font(SERIF, 26), fill=(52, 50, 50), anchor="lm")
        y += 134
    # crossword: a symmetric 13 x 13 grid with clue numbers
    gx, gy, cs, n = 760, 90, 42, 13
    d.text((gx, gy - 6), "CROSSWORD", font=font(SERIF_B, 40), fill=INK, anchor="lb")
    blk = np.zeros((n, n), bool)
    r2 = np.random.default_rng(17)
    for _ in range(7):
        i, j = 2 * r2.integers(0, (n + 1) // 2), r2.integers(0, n)
        blk[i, j] = blk[n - 1 - i, n - 1 - j] = True
    blk[1::2, 1::2] = True
    num = 1
    for i in range(n):
        for j in range(n):
            x0, y0 = gx + j * cs, gy + 14 + i * cs
            if blk[i, j]:
                d.rectangle((x0, y0, x0 + cs, y0 + cs), fill=(30, 28, 30))
            else:
                d.rectangle((x0, y0, x0 + cs, y0 + cs), outline=(60, 58, 58), width=2)
                starts = (j == 0 or blk[i, j - 1]) and j + 1 < n and not blk[i, j + 1] or (i == 0 or blk[i - 1, j]) and i + 1 < n and not blk[i + 1, j]
                if starts:
                    d.text((x0 + 4, y0 + 2), str(num), font=font(SERIF, 14), fill=(60, 58, 58))
                    num += 1
    clues = ["ACROSS  1 Frozen over (3)  4 Winter coat (6)", "7 Stay put (4,4)  9 Quiet spell (4)", "DOWN  2 Snow shelter (5)  3 Cold snap (6)"]
    for i, c in enumerate(clues):
        d.text((gx, gy + 14 + n * cs + 40 + i * 36), c, font=font(SERIF, 25), fill=(52, 50, 50), anchor="lm")
    arr = np.asarray(img).astype(np.float32)
    arr = cv2.GaussianBlur(arr, (0, 0), 0.6)
    arr = arr[:, ::-1]  # seen from behind
    # the front's ink shows through faintly, at the same paper position
    front = Image.open(os.path.join(OUT, "clip_lockdown.png")).convert("RGBA")
    fa = np.asarray(front).astype(np.float32)
    ink = (1 - fa[..., :3].mean(-1) / 255) * (fa[..., 3] / 255)
    arr = arr * (1 - 0.07 * cv2.GaussianBlur(ink, (0, 0), 1.5)[..., None])
    m, fringe = torn_mask(w, h, 612, rough=14)
    arr = arr * (1 - fringe[..., None]) + np.array([238, 233, 218]) * fringe[..., None]
    out = np.dstack([np.clip(arr, 0, 255), m * 255]).astype(np.uint8)
    save(Image.fromarray(out, "RGBA"), "clip_lockdown_back.png")


def calendar_jan2021():
    """A tear-off calendar sheet for January 2021, with a clear band where a rolling year counter sits."""
    w, h = 1000, 1240
    img = Image.fromarray(aged_paper(w, h, 620, base=(238, 233, 220), dark=0.08).astype(np.uint8))
    d = ImageDraw.Draw(img)
    INK, RED = (28, 26, 28), (176, 32, 32)
    d.rectangle((0, 0, w, 70), fill=(40, 36, 36))
    for x in range(60, w, 70):
        d.ellipse((x - 9, 26, x + 9, 44), fill=(16, 14, 14))
    d.text((w / 2, 190), "JANUARY", font=font(ANTON, 170), fill=RED, anchor="mm")
    # rows: Monday-first grid; 1 January 2021 was a Friday
    days = ["M", "T", "W", "T", "F", "S", "S"]
    gx0, gy0, cw, ch = 90, 640, (w - 180) / 7, 96
    for i, dd in enumerate(days):
        d.text((gx0 + cw * (i + 0.5), gy0 - 36), dd, font=font(ELITE, 40), fill=(110, 100, 92), anchor="mm")
    for day in range(1, 32):
        k = day + 3  # offset: Friday is index 4
        r, c = divmod(k, 7)
        col = RED if c >= 5 else INK
        d.text((gx0 + cw * (c + 0.5), gy0 + ch * (r + 0.5)), str(day), font=font(ELITE, 52), fill=col, anchor="mm")
    d.line((90, 566, w - 90, 566), fill=(150, 140, 128), width=2)
    save(img, "cal_jan2021.jpg", 92)


# ----------------------------------------------------------------------------- torn prints (mid plane)

def torn_mask(w, h, seed, rough=10):
    rng = np.random.default_rng(seed)
    m = np.zeros((h, w), np.float32)
    def edge(L):
        slow = (blobs(1, L, max(40, L // 8), rng)[0] - 0.5) * rough * 2.2
        teeth = (blobs(1, L, 7, rng)[0] - 0.5) * rough * 0.9 + (rng.random(L) - 0.5) * 2.2
        return slow + teeth
    top, bot = edge(w) + rough, h - rough - edge(w)
    lef, rig = edge(h) + rough, w - rough - edge(h)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    m = (yy > top[None, :]) & (yy < bot[None, :]) & (xx > lef[:, None]) & (xx < rig[:, None])
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.6)
    # a thin, lighter torn-fibre fringe just inside the edge
    inner = cv2.erode(m, np.ones((4, 4), np.uint8))
    return m, np.clip(m - inner, 0, 1) * 0.7


def print_treat(im, seed, sat=0.35, tone=(1.0, 0.97, 0.88)):
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255
    g = a.mean(axis=2, keepdims=True)
    a = g + (a - g) * sat
    a = 0.07 + 0.86 * a
    a *= np.array(tone)
    # print halftone in the darks
    h, w = a.shape[:2]
    dots = halftone(h, w, 7, np.clip(1.15 - g[..., 0] * 1.1, 0, 1), 15)
    a = a * (1 - 0.18 * dots[..., None])
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


PRINTS = [
    ("math_wales", "math_wales.png", (0.0, 0.0, 0.7, 0.75)),
    ("crazygames", "crazygames_bloxd.png", (0.05, 0.05, 0.75, 0.85)),
    ("jam", "itch_jam_entries.png", (0.0, 0.0, 0.7, 0.8)),
    ("discord", "discord_server.png", (0.1, 0.05, 0.9, 0.85)),
    ("play", "google_play.png", (0.0, 0.05, 0.7, 0.8)),
    ("noa", "noa_github.png", (0.15, 0.1, 0.85, 0.9)),
    ("yt_hyper", "yt_search_hyper.png", (0.05, 0.1, 0.75, 0.9)),
    ("yt_banned", "yt_search_banned.png", (0.05, 0.1, 0.75, 0.9)),
    ("cg_io", "crazygames_io.png", (0.05, 0.1, 0.8, 0.9)),
    ("hyper", "bloxd_hyper.png", (0.1, 0.05, 0.9, 0.95)),
]


def prints():
    for i, (name, src, crop) in enumerate(PRINTS):
        im = load_rgb(os.path.join(WEB, src), crop)
        W = 1100
        H = int(W * im.size[1] / im.size[0])
        im = print_treat(im.resize((W, H), Image.LANCZOS), 500 + i)
        pad = 26
        paper = aged_paper(W + 2 * pad, H + 2 * pad, 600 + i, base=(226, 218, 198), dark=0.12)
        canvas = Image.fromarray(paper.astype(np.uint8))
        canvas.paste(im, (pad, pad))
        m, fringe = torn_mask(W + 2 * pad, H + 2 * pad, 700 + i)
        arr = np.asarray(canvas).astype(np.float32)
        arr = arr * (1 - fringe[..., None] * 0.6) + np.array([240, 234, 220], np.float32) * fringe[..., None] * 0.6
        out = Image.fromarray(np.dstack([arr, m * 255]).astype(np.uint8), "RGBA")
        save(out, f"print_{name}.png")


# ----------------------------------------------------------------------------- browser chrome

BROWSERS = [
    # id, capture, url, tab title
    ("math_wales", "math_wales.png", "math.wales", "Bloxd.io - Play Free Online Games!"),
    ("bloxd_home", "bloxd_home.png", "bloxd.io", "Bloxd.io - Play Free Online Games!"),
    ("hyper", "bloxd_hyper.png", "bloxd.io/store/hyperrank", "HyperRank - Bloxd.io"),
    ("jam", "itch_jam_entries_full.png", "itch.io/jam/games-innovation-challenge-2021/entries", "Games Innovation Challenge 2021"),
    ("bloxdhop", "itch_bloxdhop.png", "weiqiiing.itch.io/bloxdhopio", "bloxdhop.io by Weiqiiing"),
    ("doodlecube", "itch_doodlecube.png", "mcarth.itch.io/doodlecube", "DoodleCube by MCArth"),
    ("story", "google_story_full.png", "blog.google/products/admanager/crazygames", "CrazyGames | Google for Publishers"),
    ("noa", "noa_github_full.png", "github.com/fenomas/noa", "fenomas/noa: Experimental voxel game engine"),
    ("crazygames", "crazygames_bloxd_full.png", "crazygames.com/game/bloxdhop-io", "Bloxd.io - Play on CrazyGames"),
    ("cg_io", "crazygames_io_full.png", "crazygames.com/t/io", ".io Games - Play Online on CrazyGames"),
    ("companies", "companies_house_full.png", "find-and-update.company-information.service.gov.uk", "BLOXD LTD - Companies House"),
    ("discord", "discord_server.png", "discord.com/invite/bloxd", "Bloxd.io | Discord"),
    ("play", "google_play_full.png", "play.google.com/store/apps/details?id=io.bloxd", "bloxd.io: Bedwars & OneBlock"),
    ("yt_banned", "yt_search_banned_full.png", "youtube.com/results?search_query=bloxd+banned", "bloxd banned - YouTube"),
    ("yt_hyper", "yt_search_hyper_full.png", "youtube.com/results?search_query=bloxd+hyperrank", "bloxd hyperrank - YouTube"),
    ("yt_p2w", "yt_search_p2w_full.png", "youtube.com/results?search_query=bloxd+pay+to+win", "bloxd pay to win - YouTube"),
    ("nights", "crazygames_99nights_full.png", "crazygames.com/game/99-nights-forest-escape", "99 Nights: Forest Escape (bloxd.io)"),
]


def chrome_bar(url, title, w=2560, h=150, seed=0):
    """Dark, slightly worn browser chrome: a tab strip and an address bar. Typeset in a mono face."""
    img = Image.new("RGB", (w, h), (28, 27, 31))
    d = ImageDraw.Draw(img)
    for i, c in enumerate([(206, 86, 72), (214, 170, 70), (110, 170, 90)]):
        d.ellipse((30 + i * 44, 24, 58 + i * 44, 52), fill=c)
    # active tab
    d.rounded_rectangle((180, 12, 900, 70), 14, fill=(46, 45, 52))
    ft = font(MONO, 28)
    t = title if ft.getlength(title) < 640 else title[:40] + "…"
    d.text((214, 41), t, font=ft, fill=(214, 210, 200), anchor="lm")
    # address bar
    d.rounded_rectangle((180, 84, w - 180, 138), 12, fill=(16, 16, 19))
    d.text((228, 111), "→", font=font(MONO, 30), fill=(120, 118, 112), anchor="lm")
    fu = font(MONO, 32)
    d.text((280, 111), url, font=fu, fill=(236, 232, 222), anchor="lm")
    arr = np.asarray(img).astype(np.float32)
    rng = np.random.default_rng(seed)
    arr += rng.standard_normal(arr.shape[:2])[..., None] * 2.0
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def browsers():
    meta = {}
    for i, (bid, cap, url, title) in enumerate(BROWSERS):
        save(chrome_bar(url, title, seed=i), f"chrome_{bid}.jpg", 92)
        im = Image.open(os.path.join(WEB, cap)).convert("RGB")
        W, H = im.size
        if H > 6000:  # cap very long pages; keep the top part, which holds what we show
            im = im.crop((0, 0, W, 6000))
            H = 6000
        if W > 2048:  # GPU-friendly width, keep aspect
            im = im.resize((2048, int(H * 2048 / W)), Image.LANCZOS)
        save(im, f"page_{bid}.jpg", 90)
        meta[bid] = {"url": url, "title": title, "w": im.size[0], "h": im.size[1]}
    json.dump(meta, open(os.path.join(OUT, "pages.json"), "w"), indent=1)


# ----------------------------------------------------------------------------- stamps, cards, digits, documents

def stamp(text, name, col=(178, 28, 30), w=1400, h=440, seed=0, sub=None):
    rng = np.random.default_rng(900 + seed)
    img = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((16, 16, w - 16, h - 16), 26, outline=255, width=22)
    d.rounded_rectangle((44, 44, w - 44, h - 44), 16, outline=255, width=7)
    size = 260
    f = font(ANTON, size)
    while f.getlength(text) > w - 160:
        size -= 6
        f = font(ANTON, size)
    d.text((w / 2, h / 2 - (28 if sub else 0)), text, font=f, fill=255, anchor="mm")
    if sub:
        d.text((w / 2, h - 92), sub, font=font(ELITE, 52), fill=255, anchor="mm")
    a = np.asarray(img).astype(np.float32) / 255
    holes = spectral(h, w, 0.45, rng)
    patchy = blobs(h, w, 160, rng)
    a *= np.clip((holes - 0.22) * 3.2, 0, 1) * np.clip(0.55 + patchy, 0, 1)
    a = cv2.GaussianBlur(a, (0, 0), 0.9)
    out = Image.fromarray(np.dstack([np.full((h, w), c, np.float32) for c in col] + [np.clip(a, 0, 1) * 235]).astype(np.uint8), "RGBA")
    save(out, f"stamp_{name}.png")


def digits():
    """Vertical strip 0-9 for the rolling counter drums (Anton, ink on paper)."""
    cw, ch = 256, 320
    img = Image.fromarray(aged_paper(cw, ch * 10, 77, base=(236, 230, 214), dark=0.06).astype(np.uint8))
    d = ImageDraw.Draw(img)
    f = font(ANTON, 250)
    for k in range(10):
        d.text((cw / 2, ch * k + ch / 2 + 4), str(k), font=f, fill=(24, 22, 24), anchor="mm")
    save(img, "digits.jpg", 92)
    img = Image.new("RGB", (cw, ch * 10), (20, 18, 20))
    d = ImageDraw.Draw(img)
    for k in range(10):
        d.text((cw / 2, ch * k + ch / 2 + 4), str(k), font=f, fill=(246, 238, 220), anchor="mm")
    save(img, "digits_dark.jpg", 92)


def card(lines, name, w=1600, h=900, base=(234, 227, 210), seed=0, accent=None):
    """Typeset paper card. lines: list of (text, font, size, colour, y, align)."""
    img = Image.fromarray(aged_paper(w, h, 1000 + seed, base=base, dark=0.10).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for text, fnt, size, col, y, align in lines:
        f = font(fnt, size)
        x = {"l": 90, "m": w / 2, "r": w - 90}[align]
        d.text((x, y), text, font=f, fill=col, anchor={"l": "lm", "m": "mm", "r": "rm"}[align])
    if accent:
        d.rectangle((0, 0, w, 18), fill=accent)
    save(img, f"card_{name}.jpg", 92)


def cards():
    INK, RED, MUTE = (26, 24, 28), (170, 30, 30), (96, 86, 76)
    card([("“Being on the web makes Bloxd", ELITE, 76, INK, 300, "m"), ("incredibly accessible.”", ELITE, 76, INK, 410, "m"),
          ("Arthur Baker, quoted by London Issue, June 2025", ELITE, 40, MUTE, 620, "m")], "quote_web", seed=1)
    card([("“Going forward, either using or", ELITE, 70, INK, 250, "m"), ("distributing userscripts will result", ELITE, 70, INK, 350, "m"),
          ("in your bloxd account being banned.”", ELITE, 70, INK, 450, "m"), ("April 2024, quoted on Greasy Fork", ELITE, 40, MUTE, 640, "m")],
         "quote_userscripts", seed=2)
    card([("“This was my mistake and", ELITE, 76, INK, 300, "m"), ("I take responsibility for it.”", ELITE, 76, INK, 410, "m"),
          ("Badar34YT, video description, 13 Dec 2026", ELITE, 40, MUTE, 620, "m")], "quote_badar", seed=3)
    card([("“I got a copyright strike from", ELITE, 74, INK, 300, "m"), ("the Bloxd.io team.”", ELITE, 74, INK, 410, "m"),
          ("Badar34YT, video description, 13 Dec 2026", ELITE, 40, MUTE, 620, "m")], "quote_strike", seed=4)
    card([("“purely cosmetic perks”", ELITE, 90, INK, 330, "m"), ("“no pay-to-win”", ELITE, 90, RED, 470, "m"),
          ("VIVERSE, on Super Rank's launch (Dec 2024)", ELITE, 40, MUTE, 660, "m")], "quote_cosmetic", seed=5)
    card([("“40+ unblocked game domains”", ELITE, 84, INK, 380, "m"), ("VIVERSE, Bloxd's promotional partner", ELITE, 40, MUTE, 600, "m")],
         "quote_domains", seed=6)
    card([("15,000,000", ANTON, 230, INK, 330, "m"), ("monthly players", ELITE, 64, INK, 530, "m"),
          ("Bloxd job advert. A company claim, not audited.", ELITE, 38, MUTE, 690, "m")], "claim_15m", seed=7)
    card([("If you're under 13,", ELITE, 84, INK, 330, "m"), ("please ask an adult…", ELITE, 84, INK, 450, "m"),
          ("bloxd.io sign-in screen", ELITE, 40, MUTE, 640, "m")], "under13", seed=8)
    card([("ROBLOX ORIGINAL", ANTON, 120, INK, 250, "m"), ("14.2M", ANTON, 280, RED, 480, "m"), ("players at its peak", ELITE, 60, INK, 690, "m")],
         "roblox_peak", seed=9)
    card([("SUPER RANK", ANTON, 150, INK, 260, "m"), ("$3.99", ANTON, 300, INK, 520, "m"), ("a month · since Dec 2024", ELITE, 54, MUTE, 740, "m")],
         "super", seed=10)
    card([("HYPER RANK", ANTON, 150, (240, 236, 226), 260, "m"), ("$11.99", ANTON, 300, (255, 214, 64), 520, "m"),
          ("a month · recurring", ELITE, 54, (200, 194, 184), 740, "m")], "hyper", base=(34, 30, 44), seed=11)
    card([("3×", ANTON, 520, RED, 450, "m")], "x3", w=900, h=900, seed=12)
    card([("#1", ANTON, 300, INK, 380, "m"), (".IO GAME", ANTON, 120, INK, 640, "m")], "num1", w=900, h=900, seed=13)
    card([("£5,000", ANTON, 260, INK, 380, "m"), ("prize pool", ELITE, 70, INK, 620, "m")], "prize", w=1200, h=900, seed=14)
    # the prize card the £5,000 counter is mounted on: a clear middle band for the counter body
    card([("PRIZE POOL", ANTON, 122, INK, 122, "m"), ("Games Innovation Challenge 2021", ELITE, 44, MUTE, 222, "m"),
          ("Source: the jam's itch.io page, 2021", ELITE, 30, MUTE, 852, "m")], "prize2", w=1200, h=900, seed=15, accent=RED)
    # the hanging sign over the domain tunnel; a mechanical counter sits in its clear middle
    card([("WEB ADDRESSES", ANTON, 124, INK, 112, "m"), ("written into Bloxd's own code", ELITE, 40, MUTE, 206, "m"),
          ("bloxd.io game code, Dec 2026", ELITE, 28, MUTE, 782, "m")], "sign39", w=1000, h=820, seed=41, accent=RED)
    # perk cards: title, which game modes, a clear middle for the mechanical counter, a source line
    for txt, sub, nm in [("HOMES", "Survival & Classic limit", "homes"), ("PROTECTORS", "Survival & Classic limit", "protectors"),
                         ("PROTECTOR TIME", "days kept while offline", "ptime"), ("PLOTS", "SMP · Skyblock · Worlds limit", "plots"),
                         ("MAP VOTE", "voting power", "vote")]:
        card([(txt, ANTON, 132, INK, 128, "m"), (sub, ELITE, 40, MUTE, 232, "m"),
              ("in-game store, Dec 2026", ELITE, 30, MUTE, 1040, "m")], f"perk_{nm}", w=1000, h=1100, seed=20 + len(nm), accent=RED)


def docs():
    """Mid-plane documents: maths worksheets (the domain names' cover story) and the domain list as code."""
    rng = np.random.default_rng(42)
    probs = [["1. sin 30° = ____", "2. cos 60° = ____", "3. tan 45° = ____", "4. Find x: 3x + 7 = 22", "5. Expand (x + 4)(x - 2)"],
             ["1. a² + b² = c².  a = 6, b = 8", "2. Area of a circle, r = 5", "3. Solve 2x² - 8 = 0", "4. Gradient of y = 4x - 1", "5. Simplify 12/18"],
             ["1. Angles in a triangle sum to ____", "2. Convert 0.375 to a fraction", "3. 15% of 240", "4. Volume of a 3 cm cube", "5. Next: 2, 6, 18, ..."]]
    titles = ["TRIGONOMETRY — WORKSHEET 4", "GEOMETRY — HOMEWORK", "MATHS — YEAR 8 REVISION"]
    for k in range(3):
        w, h = 1240, 1754
        img = Image.fromarray(aged_paper(w, h, 1200 + k, base=(240, 236, 226), dark=0.07).astype(np.uint8))
        d = ImageDraw.Draw(img)
        for y in range(260, h - 80, 46):
            d.line((80, y, w - 80, y), fill=(160, 186, 210), width=2)
        d.line((150, 200, 150, h - 60), fill=(214, 120, 120), width=3)
        d.text((w / 2, 130), titles[k], font=font(ELITE, 58), fill=(30, 30, 36), anchor="mm")
        for i, p in enumerate(probs[k]):
            y = 330 + i * 270
            d.text((180, y), p, font=font(ELITE, 46), fill=(30, 30, 36), anchor="lm")
            ans = ["1/2", "1/2", "1", "x = 5", "x²+2x-8", "c = 10", "78.5", "x = ±2", "4", "2/3", "180°", "3/8", "36", "27 cm³", "54"][(k * 5 + i) % 15]
            d.text((260 + rng.integers(0, 300), y + 92), ans, font=font(CAVEAT, 78), fill=(36, 52, 120), anchor="lm")
        save(img, f"worksheet_{k}.jpg", 88)
    # the domain list, as code
    w, h = 1700, 1300
    img = Image.new("RGB", (w, h), (20, 21, 25))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, w, 64), fill=(32, 33, 38))
    d.text((24, 32), "bloxd.io/static/js/…main.js", font=font(MONO, 30), fill=(170, 168, 160), anchor="lm")
    f = font(MONO, 34)
    y, ln = 100, 1
    lines = ["["] + [f'  "{x}",' for x in DOMAINS] + ["]"]
    for i in range(0, len(lines), 1):
        if y > h - 40:
            break
        d.text((24, y), f"{ln:4d}", font=f, fill=(84, 86, 96))
        s = lines[i]
        if '"' in s:
            q = s.index('"')
            d.text((150, y), s[:q], font=f, fill=(200, 200, 200))
            x = 150 + f.getlength(s[:q])
            d.text((x, y), s[q:-1], font=f, fill=(230, 160, 90))
            d.text((x + f.getlength(s[q:-1]), y), ",", font=f, fill=(200, 200, 200))
        else:
            d.text((150, y), s, font=f, fill=(200, 200, 200))
        y += 40
        ln += 1
    save(img, "code_domains.jpg", 90)


def desk():
    """Dark walnut desk top: long grain, pores, a little wear."""
    w, h = 4096, 2048
    rng = np.random.default_rng(31)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    warp = fbm(h, w, 700, 4, rng) * 60 + fbm(h, w, 120, 3, rng) * 8
    rings = np.sin((yy + warp) / 9.0 + 2.0 * fbm(h, w, 900, 2, rng)) * 0.5 + 0.5
    fine = cv2.resize(rng.random((h, w // 16)).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    v = 0.35 + 0.25 * rings ** 3 + 0.18 * (fine - 0.5) + 0.25 * (fbm(h, w, 500, 4, rng) - 0.5)
    rgb = colorize(np.clip(v, 0, 1), (22, 13, 8), (104, 66, 40))
    rgb = scratches(rgb, 160, rng, (140, 110, 80), 0.10, length=(40, 300))
    save(np.clip(rgb, 0, 255).astype(np.uint8), "desk_wood.jpg", 90)
    save(normal_map(cv2.resize((rings * 0.6 + fine * 0.4), (w // 2, h // 2)), 4.0), "desk_wood_n.jpg", 90)


# ----------------------------------------------------------------------------- torn paper plates (title backers)

def plates():
    """Torn paper plates that 3D type sits in front of: kraft, cream and red, with fibre fringes."""
    specs = [("plate_kraft", 2400, 1100, (168, 128, 86), 41), ("plate_cream", 2400, 1000, (228, 219, 200), 42),
             ("plate_red", 2600, 520, (170, 32, 28), 43)]
    for name, w, h, base, seed in specs:
        rgb = aged_paper(w, h, seed, base=base, dark=0.16)
        rng = np.random.default_rng(seed)
        fib = spectral(h, w, 0.35, rng)
        rgb *= (0.93 + 0.12 * fib)[..., None]
        rgb = scratches(rgb, 90, rng, tuple(np.array(base) * 0.55), 0.18)
        m, fringe = torn_mask(w, h, seed + 100, rough=16)
        rgb = rgb * (1 - fringe[..., None]) + np.array([240, 232, 214], np.float32) * fringe[..., None]
        a = (m * 255).astype(np.uint8)
        img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert("RGBA")
        img.putalpha(Image.fromarray(a))
        save(img, f"{name}.png")


GROUPS = {"desk": desk, "bg": lambda: [backdrop(n) for n in BACKDROPS],
          **{f"bg_{n}": (lambda n=n: backdrop(n)) for n in BACKDROPS}, "paper": paper_set, "sprites": sprites, "tags": tags,
          "polaroids": polaroids, "pol_same": lambda: polaroids(["same"]), "prints": prints, "browser": browsers,
          "stamps": lambda: (stamp("BANNED", "banned", seed=1), stamp("COMPANY CLAIM", "claim", seed=2),
                             stamp("PERMANENT", "permanent", seed=3), stamp("STRUCK", "struck", seed=4),
                             stamp("STUDENTS ONLY", "students", seed=5, sub="UNIVERSITY")),
          "ch1": lambda: (clipping_lockdown(), clipping_back(), calendar_jan2021(), calendar_pages()),
          "s05": lambda: (clipping_back(), calendar_pages(), card([("PRIZE POOL", ANTON, 122, (26, 24, 28), 122, "m"),
              ("Games Innovation Challenge 2021", ELITE, 44, (96, 86, 76), 222, "m"), ("Source: the jam's itch.io page, 2021", ELITE, 30, (96, 86, 76), 852, "m")],
              "prize2", w=1200, h=900, seed=15, accent=(170, 30, 30))),
          "digits": digits, "cards": cards, "docs": docs, "plates": plates}

if __name__ == "__main__":
    groups = sys.argv[1:] or ["all"]
    if "all" in groups:
        groups = list(GROUPS)
    for g in groups:
        GROUPS[g]()
