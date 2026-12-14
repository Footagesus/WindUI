"""Motion graphics: kinetic type, counters, labels, chapter titles, a growth bar and
draw-on callouts. Inter only (a plain human sans), bone white with one muted red.

Events (timeline seconds; sizes are fractions of frame height):
  {"type":"text", "t0":3.0, "t1":5.4, "text":"SO THEY ARE WASTE", "sub":"", "pos":[0.5,0.5],
   "size":0.085, "anim":"pop"|"rise"|"track", "color":"bone"|"red"}
  {"type":"words", "items":[{"t":3.0,"text":"CAGED"}, {"t":3.6,"text":"FREE RANGE"}], "t1":6.0,
   "pos":[0.5,0.5], "size":0.07, "gap":0.11}                         stacked, each lands on its word
  {"type":"counter", "t0":3.0, "t1":7.0, "value":12000000, "count":1.6, "sub":"male chicks a year",
   "pos":[0.5,0.47], "size":0.13, "prefix":"", "suffix":""}
  {"type":"lower", "t0":3.0, "t1":7.0, "title":"THE HATCHERY", "sub":"New South Wales, Australia"}
  {"type":"chapter", "t0":3.0, "t1":7.0, "kicker":"PART ONE", "title":"THE HATCHERY"}
  {"type":"bar", "t0":3.0, "t1":8.0, "left":"DAY 1", "right":"DAY 35", "from":0.04, "to":3.0,
   "unit":"KG", "dur":2.4, "decimals":2, "fill":1.0}       fill < 1: the bar stops short of the end
  {"type":"rect", "t0":3.0, "t1":6.0, "cx":0.5, "cy":0.5, "w":0.21, "h":0.297, "label":"A SHEET OF PAPER"}
                                                             a draw-on outline (w, h as fractions of height)
  {"type":"circle", "t0":3.0, "t1":6.0, "cx":0.42, "cy":0.55, "r":0.09, "label":"MALE", "side":1}
"""
from __future__ import annotations

import math
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = {k: os.path.join(HERE, "fonts", f"Inter-{k}.ttf") for k in ("Regular", "Medium", "SemiBold", "Light")}
BONE = (232, 226, 214)
ASH = (168, 162, 152)
RED = (196, 38, 38)
COLORS = {"bone": BONE, "ash": ASH, "red": RED}
GRAPHIC_TYPES = {"text", "words", "counter", "lower", "chapter", "bar", "circle", "rect"}

_fonts = {}


def font(weight, px):
    key = (weight, int(px))
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(FONT[weight], int(px))
    return _fonts[key]


def e_out(p):
    p = min(max(p, 0.0), 1.0)
    return 1 - (1 - p) ** 3


def e_expo(p):
    p = min(max(p, 0.0), 1.0)
    return 1.0 if p >= 1 else 1 - 2 ** (-10 * p)


def e_back(p, s=1.4):
    p = min(max(p, 0.0), 1.0) - 1
    return 1 + (s + 1) * p ** 3 + s * p ** 2


def e_io(p):
    p = min(max(p, 0.0), 1.0)
    return 0.5 - 0.5 * math.cos(math.pi * p)


def text_patch(text, weight, px, fill, tracking=0.0, pad=0.4, features=None):
    """Tight RGBA float patch of one line of text (straight alpha), padded for blur/shadow.
    Returns (patch, baseline_y_in_patch)."""
    f = font(weight, px)
    feats = features or []
    if tracking:
        widths = [f.getlength(ch, features=feats) for ch in text]
        total = sum(widths) + tracking * px * (len(text) - 1)
    else:
        total = f.getlength(text, features=feats)
    asc, desc = f.getmetrics()
    p = int(pad * px)
    w, h = int(math.ceil(total)) + 2 * p, asc + desc + 2 * p
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)
    if tracking:
        x = p
        for ch, wd in zip(text, widths):
            d.text((x, p + asc), ch, font=f, fill=255, anchor="ls", features=feats)
            x += wd + tracking * px
    else:
        d.text((p, p + asc), text, font=f, fill=255, anchor="ls", features=feats)
    a = np.asarray(im, np.float32) / 255.0
    rgb = np.empty((h, w, 3), np.float32)
    rgb[:] = np.array(fill, np.float32) / 255.0
    return np.concatenate([rgb, a[..., None]], -1), p + asc


def _edge_window(a):
    """Smooth 0..1 window that is 1 over the glyphs' bounding box and falls to exactly 0
    at the patch border, so a halo wider than the padding never ends in a hard edge."""
    h, w = a.shape
    ys, xs = np.nonzero(a > 0.02)
    if len(ys) == 0:
        return np.zeros_like(a)

    def ramp(n, lo, hi):
        d = np.arange(n, dtype=np.float32)
        r1 = np.clip(d / max(lo, 1), 0, 1)
        r2 = np.clip((n - 1 - d) / max(hi, 1), 0, 1)
        r = np.minimum(r1, r2)
        return r * r * (3 - 2 * r)

    wy = ramp(h, ys.min(), h - 1 - ys.max())
    wx = ramp(w, xs.min(), w - 1 - xs.max())
    return wy[:, None] * wx[None, :]


class Patch(np.ndarray):
    """RGBA float patch (straight alpha) that remembers the transparent margin `m` (px)
    added around its content, so anchors keep referring to the content, not the halo."""
    m = 0


def margin(p):
    return int(getattr(p, "m", 0))


def inner(p):
    """(h, w) of a patch's content, without its halo margin."""
    m = margin(p)
    return p.shape[0] - 2 * m, p.shape[1] - 2 * m


def with_shadow(patch, blur_px, strength=0.55, dy=0.0, scrim=0.32):
    """Add a soft dark halo under the patch's alpha (keeps type legible on any frame),
    plus a wider, fainter scrim so thin lines still read over busy footage. The patch is
    first padded with enough transparent margin for both to die away completely, so a
    halo can never end in a hard edge (it used to read as a grey box behind small type)."""
    m0 = margin(patch)
    sig_w = max(1.0, 2.5 * blur_px)
    m = int(math.ceil(max(2.6 * blur_px + abs(dy), 2.6 * sig_w))) if scrim > 0 else \
        int(math.ceil(2.6 * blur_px + abs(dy)))
    p = np.pad(np.asarray(patch, np.float32), ((m, m), (m, m), (0, 0)))
    a = p[..., 3]
    sh = cv2.GaussianBlur(a, (0, 0), max(0.5, blur_px))
    if dy:
        sh = np.roll(sh, int(round(dy)), axis=0)
    sh = np.clip(sh * strength * 1.6, 0, strength)
    if scrim > 0:
        h_, w_ = a.shape
        f = 4
        small = cv2.resize(a, (max(1, w_ // f), max(1, h_ // f)), interpolation=cv2.INTER_AREA)
        wide = cv2.resize(cv2.GaussianBlur(small, (0, 0), max(0.6, sig_w / f)), (w_, h_),
                          interpolation=cv2.INTER_LINEAR)
        wide = np.clip(wide / (wide.max() + 1e-6) * 1.15, 0, 1) * scrim * 0.75
        sh = np.maximum(sh, wide)
    sh = sh * _edge_window(a)
    out_a = a + sh * (1 - a)
    rgb = p[..., :3] * (a / np.maximum(out_a, 1e-6))[..., None]
    out = np.concatenate([rgb, out_a[..., None]], -1).view(Patch)
    out.m = m0 + m
    return out


def blit(img, patch, cx, cy, alpha=1.0, scale=1.0, blur=0.0, dx=0.0, dy=0.0, anchor=(0.5, 0.5)):
    """Composite patch (straight alpha) onto img with its anchor point at (cx, cy) px,
    scaled about that anchor, optionally blurred."""
    if alpha <= 1e-3:
        return img
    H, W = img.shape[:2]
    m = margin(patch)
    patch = np.asarray(patch)
    ph, pw = patch.shape[:2]
    ax = (m + anchor[0] * (pw - 2 * m)) * scale       # anchor point on the content, in px
    ay = (m + anchor[1] * (ph - 2 * m)) * scale
    if abs(scale - 1) > 1e-3:
        nw, nh = max(1, int(round(pw * scale))), max(1, int(round(ph * scale)))
        patch = cv2.resize(patch, (nw, nh), interpolation=cv2.INTER_LINEAR if scale > 1 else cv2.INTER_AREA)
        ph, pw = nh, nw
    if blur > 0.3:
        patch = cv2.GaussianBlur(patch, (0, 0), blur)
    x0 = int(round(cx + dx - ax))
    y0 = int(round(cy + dy - ay))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + pw), min(H, y0 + ph)
    if xb <= xa or yb <= ya:
        return img
    p = patch[ya - y0: yb - y0, xa - x0: xb - x0]
    a = p[..., 3:4] * alpha
    img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - a) + p[..., :3] * a
    return img


def stack_v(patches, gap_px, align="center"):
    """Stack RGBA patches vertically into one patch."""
    w = max(p.shape[1] for p in patches)
    h = sum(p.shape[0] for p in patches) + gap_px * (len(patches) - 1)
    out = np.zeros((h, w, 4), np.float32)
    y = 0
    for p in patches:
        x = (w - p.shape[1]) // 2 if align == "center" else 0
        reg = out[y:y + p.shape[0], x:x + p.shape[1]]
        a, ra = p[..., 3:4], reg[..., 3:4]
        alpha = a + ra * (1 - a)
        rgb = (p[..., :3] * a + reg[..., :3] * ra * (1 - a)) / np.maximum(alpha, 1e-6)
        out[y:y + p.shape[0], x:x + p.shape[1]] = np.concatenate([rgb, alpha], -1)
        y += p.shape[0] + gap_px
    return out


def io_env(t, t0, t1, fin, fout):
    if t < t0 or t > t1:
        return 0.0, 0.0, 0.0
    pin = (t - t0) / max(fin, 1e-3)
    pout = (t1 - t) / max(fout, 1e-3)
    return min(1.0, pin), min(1.0, pout), (t - t0) / max(1e-3, t1 - t0)


# ======================================================================================
class Graphics:
    def __init__(self, events, W, H):
        self.W, self.H = W, H
        self.events = [e for e in events if e.get("type") in GRAPHIC_TYPES]
        self.cache = {}

    def _span(self, e):
        if e["type"] == "words":
            return e["items"][0]["t"] - 0.05, e["t1"] + 0.05
        return e["t0"] - 0.05, e["t1"] + 0.05

    def apply(self, img, t):
        for i, e in enumerate(self.events):
            a, b = self._span(e)
            if a <= t <= b:
                img = getattr(self, "_" + e["type"])(img, e, t, i)
        return img

    # -------------------------------------------------------------- text
    def _text_layer(self, e, i):
        key = ("text", i)
        if key not in self.cache:
            H = self.H
            px = e.get("size", 0.085) * H
            col = COLORS[e.get("color", "bone")]
            main, _ = text_patch(e["text"], e.get("weight", "SemiBold"), px, col, tracking=e.get("tracking", 0.02))
            parts = [main]
            if e.get("sub"):
                sub, _ = text_patch(e["sub"].upper(), "Medium", max(px * 0.3, 0.026 * H), BONE, tracking=0.2)
                parts.append(sub)
            lay = stack_v(parts, int(-0.18 * px)) if len(parts) > 1 else main
            self.cache[key] = with_shadow(lay, 0.014 * H, 0.5, dy=0.004 * H)
        return self.cache[key]

    def _text(self, img, e, t, i):
        lay = self._text_layer(e, i)
        anim = e.get("anim", "pop")
        fin, fout = (0.32 if anim == "pop" else 0.5), 0.28
        pin, pout, u = io_env(t, e["t0"], e["t1"], fin, fout)
        if pin <= 0 or pout <= 0:
            return img
        cx, cy = e.get("pos", [0.5, 0.5])[0] * self.W, e.get("pos", [0.5, 0.5])[1] * self.H
        alpha = e_out(pin) * e_io(pout)
        drift = 1 + 0.025 * u
        if anim == "pop":
            s = (1.22 - 0.22 * e_out(pin)) * drift * (1 + 0.03 * (1 - pout))
            blur = 0.012 * self.H * (1 - e_out(pin)) + 0.006 * self.H * (1 - pout)
            return blit(img, lay, cx, cy, alpha, s, blur)
        if anim == "rise":
            dy = 0.035 * self.H * (1 - e_out(pin))
            return blit(img, lay, cx, cy, alpha, drift, 0.004 * self.H * (1 - pin), dy=dy)
        # track: letters gather from wide spacing (re-rendered while they move)
        if pin < 1:
            px = e.get("size", 0.085) * self.H
            tr = 0.02 + 0.5 * (1 - e_expo(pin))
            p, _ = text_patch(e["text"], e.get("weight", "SemiBold"), px, COLORS[e.get("color", "bone")], tracking=tr)
            p = with_shadow(p, 0.014 * self.H, 0.5, dy=0.004 * self.H)
            return blit(img, p, cx, cy, alpha, 1.0, 0.008 * self.H * (1 - pin))
        return blit(img, lay, cx, cy, alpha, drift)

    # -------------------------------------------------------------- words
    def _words(self, img, e, t, i):
        H = self.H
        px = e.get("size", 0.07) * H
        key = ("words", i)
        if key not in self.cache:
            lays = []
            for k, it in enumerate(e["items"]):
                p, _ = text_patch(it["text"], "SemiBold", px, BONE, tracking=0.03)
                lays.append(with_shadow(p, 0.012 * H, 0.5, dy=0.004 * H))
            self.cache[key] = lays
        lays = self.cache[key]
        n = len(lays)
        gap = e.get("gap", 0.11) * H
        cx, cy = e.get("pos", [0.5, 0.5])[0] * self.W, e.get("pos", [0.5, 0.5])[1] * H
        t1 = e["t1"]
        out_a = e_io(min(1.0, (t1 - t) / 0.3)) if t <= t1 else 0.0
        for k, (it, lay) in enumerate(zip(e["items"], lays)):
            if t < it["t"]:
                continue
            pin = min(1.0, (t - it["t"]) / 0.26)
            y = cy + (k - (n - 1) / 2) * gap
            newest = all(t < x["t"] for x in e["items"][k + 1:])
            dim = 1.0 if newest else 0.7
            s = 1.25 - 0.25 * e_out(pin)
            img = blit(img, lay, cx, y, e_out(pin) * out_a * dim, s, 0.01 * H * (1 - e_out(pin)))
        return img

    # -------------------------------------------------------------- counter
    def _counter(self, img, e, t, i):
        H = self.H
        pin, pout, u = io_env(t, e["t0"], e["t1"], 0.3, 0.3)
        if pin <= 0 or pout <= 0:
            return img
        val = e["value"] * e_expo((t - e["t0"]) / e.get("count", 1.6))
        dec = e.get("decimals", 0)
        txt = f"{e.get('prefix', '')}{val:,.{dec}f}{e.get('suffix', '')}"
        px = e.get("size", 0.13) * H
        num, _ = text_patch(txt, "SemiBold", px, COLORS[e.get("color", "bone")], tracking=0.0, features=["tnum"])
        parts = [num]
        key = ("counter_sub", i)
        if e.get("sub"):
            if key not in self.cache:
                self.cache[key] = text_patch(e["sub"].upper(), "Medium", max(px * 0.21, 0.026 * H), BONE, tracking=0.2)[0]
            parts.append(self.cache[key])
        lay = with_shadow(stack_v(parts, int(-0.2 * px)), 0.014 * H, 0.5, dy=0.004 * H)
        cx, cy = e.get("pos", [0.5, 0.47])[0] * self.W, e.get("pos", [0.5, 0.47])[1] * H
        alpha = e_out(pin) * e_io(pout)
        s = (1.12 - 0.12 * e_out(pin)) * (1 + 0.02 * u)
        img = blit(img, lay, cx, cy, alpha, s, 0.008 * H * (1 - e_out(pin)))
        # a thin red rule grows out from the centre under the number
        g = e_out((t - e["t0"] - 0.15) / 0.6)
        if g > 0:
            half = 0.11 * self.W * g
            y = int(cy + inner(lay)[0] * s * 0.5 + 0.01 * H)
            th = max(2, int(0.0035 * H))
            x0, x1 = int(cx - half), int(cx + half)
            a = alpha * 0.95
            img[y:y + th, x0:x1] = img[y:y + th, x0:x1] * (1 - a) + np.array(RED, np.float32) / 255 * a
        return img

    # -------------------------------------------------------------- lower third
    def _lower(self, img, e, t, i):
        H, W = self.H, self.W
        key = ("lower", i)
        if key not in self.cache:
            tp, _ = text_patch(e["title"].upper(), "SemiBold", 0.046 * H, BONE, tracking=0.08, pad=0.25)
            sp = text_patch(e["sub"].upper(), "Medium", 0.026 * H, ASH, tracking=0.16, pad=0.25)[0] if e.get("sub") else None
            self.cache[key] = (with_shadow(tp, 0.008 * H, 0.45), with_shadow(sp, 0.006 * H, 0.45) if sp is not None else None)
        tp, sp = self.cache[key]
        t0, t1 = e["t0"], e["t1"]
        if t < t0 or t > t1:
            return img
        x = int(0.065 * W)
        yb = int(0.865 * H)
        bar_h = int(0.105 * H)
        th = max(2, int(0.004 * H))
        grow = e_out((t - t0) / 0.28) * e_out((t1 - t) / 0.3)
        if grow > 0:
            h = int(bar_h * grow)
            img[yb - bar_h: yb - bar_h + h, x:x + th] = np.array(RED, np.float32) / 255
        # text slides out from behind the bar (clipped at the bar)
        for k, (p, y, delay) in enumerate([(tp, yb - bar_h + 0.002 * H, 0.10), (sp, yb - 0.05 * H, 0.22)]):
            if p is None:
                continue
            pin = e_out((t - t0 - delay) / 0.4)
            pout = e_out((t1 - t - 0.05 * k) / 0.32)
            v = min(pin, pout)
            if v <= 0:
                continue
            off = -(1 - v) * inner(p)[1] * 0.6
            x0 = x + th + int(0.012 * H)
            canvas = img[:, x0:].copy()
            canvas = blit(canvas, p, off, y, v, anchor=(0.0, 0.0))
            img[:, x0:] = canvas
        return img

    # -------------------------------------------------------------- chapter title
    def _chapter(self, img, e, t, i):
        H, W = self.H, self.W
        pin, pout, u = io_env(t, e["t0"], e["t1"], 1.1, 0.6)
        if pin <= 0 or pout <= 0:
            return img
        px = e.get("size", 0.085) * H
        tr = 0.08 + 0.45 * (1 - e_expo(pin)) + 0.12 * (1 - e_io(pout))
        tp, _ = text_patch(e["title"].upper(), "SemiBold", px, BONE, tracking=tr)
        tp = with_shadow(tp, 0.014 * H, 0.5)
        key = ("chapter_k", i)
        if key not in self.cache:
            self.cache[key] = with_shadow(text_patch(e["kicker"].upper(), "Medium", 0.024 * H, ASH, tracking=0.35)[0],
                                          0.008 * H, 0.45)
        kp = self.cache[key]
        cy = 0.5 * H
        a = e_out(pin) * e_io(pout)
        img = blit(img, kp, W / 2, cy - 0.085 * H, a, 1.0, 0.0)
        img = blit(img, tp, W / 2, cy, a, 1.0, 0.01 * H * (1 - e_out(pin)))
        g = e_out((t - e["t0"] - 0.3) / 0.9) * e_io(pout)
        if g > 0:
            half = 0.06 * W * g
            y = int(cy + 0.07 * H)
            th = max(2, int(0.003 * H))
            img[y:y + th, int(W / 2 - half):int(W / 2 + half)] = (
                img[y:y + th, int(W / 2 - half):int(W / 2 + half)] * (1 - a) + np.array(RED, np.float32) / 255 * a)
        return img

    # -------------------------------------------------------------- growth bar
    def _bar(self, img, e, t, i):
        H, W = self.H, self.W
        pin, pout, u = io_env(t, e["t0"], e["t1"], 0.35, 0.35)
        if pin <= 0 or pout <= 0:
            return img
        a = e_out(pin) * e_io(pout)
        x0, x1 = int(0.26 * W), int(0.74 * W)
        y = int(e.get("y", 0.80) * H)
        th = max(3, int(0.006 * H))
        p = e_io((t - e["t0"] - 0.3) / e.get("dur", 2.4))
        track = img[y:y + th, x0:x1]
        img[y:y + th, x0:x1] = track * (1 - 0.35 * a) + 0.35 * a * np.array(ASH, np.float32) / 255
        xf = int(x0 + (x1 - x0) * p * e.get("fill", 1.0))
        if xf > x0:
            img[y:y + th, x0:xf] = img[y:y + th, x0:xf] * (1 - a) + a * np.array(BONE, np.float32) / 255
            img[y - th:y + 2 * th, max(x0, xf - th):xf] = img[y - th:y + 2 * th, max(x0, xf - th):xf] * (1 - a) + \
                a * np.array(RED, np.float32) / 255
        lp, _ = text_patch(e["left"].upper(), "Medium", 0.03 * H, BONE, tracking=0.16, pad=0.3)
        rp, _ = text_patch(e["right"].upper(), "Medium", 0.03 * H, BONE, tracking=0.16, pad=0.3)
        img = blit(img, with_shadow(lp, 0.006 * H), x0, y + 0.04 * H, a, anchor=(0.0, 0.5))
        img = blit(img, with_shadow(rp, 0.006 * H), x1, y + 0.04 * H, a, anchor=(1.0, 0.5))
        v = e["from"] + (e["to"] - e["from"]) * p
        txt = f"{v:,.{e.get('decimals', 2)}f} {e.get('unit', '')}".strip()
        vp, _ = text_patch(txt, "SemiBold", 0.055 * H, BONE, features=["tnum"], pad=0.3)
        img = blit(img, with_shadow(vp, 0.01 * H, 0.5), xf, y - 0.05 * H, a, anchor=(0.5, 0.5))
        return img

    # -------------------------------------------------------------- callout circle
    def _circle(self, img, e, t, i):
        H, W = self.H, self.W
        pin, pout, u = io_env(t, e["t0"], e["t1"], 0.55, 0.3)
        if pin <= 0 or pout <= 0:
            return img
        cx, cy, r = e["cx"] * W, e["cy"] * H, e["r"] * H
        sweep = 360 * e_out(pin)
        a = e_io(pout)
        pad = int(r + 0.02 * H)
        x0, y0 = int(cx - pad), int(cy - pad)
        size = 2 * pad
        m = np.zeros((size * 2, size * 2), np.uint8)    # 2x supersampled stroke
        th = max(2, int(0.0045 * H * 2))
        cv2.ellipse(m, (pad * 2, pad * 2), (int(r * 2), int(r * 2)), -90, 0, sweep, 255, th, cv2.LINE_AA)
        m = cv2.resize(m, (size, size), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 * a
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + size), min(H, y0 + size)
        mm = m[ya - y0: yb - y0, xa - x0: xb - x0, None]
        glow = cv2.GaussianBlur(mm[..., 0], (0, 0), 0.006 * H)[..., None] * 0.6
        reg = img[ya:yb, xa:xb]
        reg = reg * (1 - glow * 0.5)
        img[ya:yb, xa:xb] = reg * (1 - mm) + np.array(RED, np.float32) / 255 * mm
        if e.get("label"):
            side = e.get("side", 1)
            lx = cx + side * (r * 0.75 + 0.06 * H)
            ly = cy - r * 0.75 - 0.03 * H
            la = e_out((t - e["t0"] - 0.45) / 0.3) * a
            if la > 0:
                p0 = (int(cx + side * r * 0.71), int(cy - r * 0.71))
                p1 = (int(lx), int(ly))
                ln = np.zeros((H, W), np.uint8)
                cv2.line(ln, p0, p1, 255, max(2, int(0.003 * H)), cv2.LINE_AA)
                lm = ln.astype(np.float32)[..., None] / 255 * la
                img = img * (1 - lm) + np.array(RED, np.float32) / 255 * lm
                tp, _ = text_patch(e["label"].upper(), "SemiBold", 0.034 * H, BONE, tracking=0.1, pad=0.3)
                img = blit(img, with_shadow(tp, 0.008 * H, 0.5), lx + side * 0.008 * H, ly, la,
                           anchor=(0.0 if side > 0 else 1.0, 0.75))
        return img

    # -------------------------------------------------------------- outline box
    def _rect(self, img, e, t, i):
        """A thin red outline drawn on corner to corner (a size comparison: a sheet of paper),
        with a label above it. Sizes are fractions of frame height."""
        H, W = self.H, self.W
        pin, pout, u = io_env(t, e["t0"], e["t1"], 0.7, 0.3)
        if pin <= 0 or pout <= 0:
            return img
        a = e_io(pout)
        cx, cy, w, h = e["cx"] * W, e["cy"] * H, e["w"] * H, e["h"] * H
        x0, y0 = cx - w / 2, cy - h / 2
        pts = [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h), (x0, y0)]
        per = 2 * (w + h)
        done = per * e_out(pin)
        pad = int(0.02 * H)
        bx0, by0 = int(x0) - pad, int(y0) - pad
        bw, bh = int(w) + 2 * pad, int(h) + 2 * pad
        m = np.zeros((bh * 2, bw * 2), np.uint8)          # 2x supersampled stroke
        th = max(2, int(0.0045 * H * 2))
        left = done
        for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
            seg = math.hypot(bx - ax, by - ay)
            if left <= 0:
                break
            f = min(1.0, left / seg)
            ex, ey = ax + (bx - ax) * f, ay + (by - ay) * f
            cv2.line(m, (int((ax - bx0) * 2), int((ay - by0) * 2)), (int((ex - bx0) * 2), int((ey - by0) * 2)),
                     255, th, cv2.LINE_AA)
            left -= seg
        m = cv2.resize(m, (bw, bh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 * a
        xa, ya, xb, yb = max(0, bx0), max(0, by0), min(W, bx0 + bw), min(H, by0 + bh)
        mm = m[ya - by0: yb - by0, xa - bx0: xb - bx0, None]
        glow = cv2.GaussianBlur(mm[..., 0], (0, 0), 0.006 * H)[..., None] * 0.6
        reg = img[ya:yb, xa:xb] * (1 - glow * 0.5)
        img[ya:yb, xa:xb] = reg * (1 - mm) + np.array(RED, np.float32) / 255 * mm
        if e.get("label"):
            la = e_out((t - e["t0"] - 0.55) / 0.35) * a
            if la > 0:
                key = ("rect", i)
                if key not in self.cache:
                    tp, _ = text_patch(e["label"].upper(), "SemiBold", 0.032 * H, BONE, tracking=0.12, pad=0.3)
                    self.cache[key] = with_shadow(tp, 0.008 * H, 0.5)
                img = blit(img, self.cache[key], cx, y0 - 0.035 * H, la, 1.0, 0.004 * H * (1 - la), anchor=(0.5, 0.5))
        return img
