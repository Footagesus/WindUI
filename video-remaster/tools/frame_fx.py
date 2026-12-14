"""Timeline-level picture effects: the documentary punctuation layer.

Events live in edl["events"] in timeline seconds, independent of shot boundaries,
so an effect can straddle a cut (a flash peaks on the cut, a crash zoom pushes into
the outgoing shot and settles out of the incoming one). Every effect is stateless
(a function of time), so the chunked renderer can start anywhere.

  {"type":"flash",   "t":12.30, "attack":0.04, "hold":0.04, "decay":0.35, "peak":1.0, "color":[1,1,1]}
  {"type":"shake",   "t":12.30, "dur":0.6, "amp":10, "rot":0.35, "freq":14, "seed":3}   amp in px at 1080p
  {"type":"punch",   "t":12.30, "amt":0.06, "attack":0.12, "until":14.1, "cx":0.5, "cy":0.5}
                      (no "until": holds "hold" s, then eases back over "release" s)
  {"type":"crash",   "t":12.30, "dur":0.28, "amt":0.18, "blur":0.10}        zoom-blur through a cut at t
  {"type":"whip",    "t":12.30, "dur":0.24, "dir":1, "blur":0.10}           whip pan through a cut at t
  {"type":"leak",    "t0":10.0, "t1":13.0, "strength":0.35, "seed":2}       warm light leak drifting across
  {"type":"censor",  "t0":40.0, "t1":45.2, "sigma":0.018, "ramp":0.25, "dark":0.25, "desat":0.6}
  {"type":"rgb",     "t":12.30, "dur":0.16, "px":6}                         a brief channel split (glitch)
  {"type":"letterbox","t0":30.0, "t1":38.0, "ramp":0.6, "ratio":2.39}
  {"type":"dim",     "t0":30.0, "t1":34.0, "ramp":0.5, "amount":0.45, "blur":0.006}
  {"type":"pulse",   "t0":50.0, "t1":58.0, "bpm":62, "depth":0.10}          heartbeat in the vignette

Motion-graphic events (text, counters, labels) are handled by tools/mograph.py.
"""
from __future__ import annotations

import math

import cv2
import numpy as np


def _e_out(p):
    p = min(max(p, 0.0), 1.0)
    return 1 - (1 - p) ** 3


def _e_in(p):
    p = min(max(p, 0.0), 1.0)
    return p ** 3


def _e_io(p):
    p = min(max(p, 0.0), 1.0)
    return 0.5 - 0.5 * math.cos(math.pi * p)


def _span(ev):
    k = ev["type"]
    if "t0" in ev:
        return ev["t0"] - 0.05, ev["t1"] + ev.get("ramp", 0.0) + 0.05
    t = ev["t"]
    if k == "flash":
        return t - ev.get("attack", 0.04) - 0.05, t + ev.get("hold", 0.04) + ev.get("decay", 0.35) + 0.05
    if k in ("crash", "whip"):
        d = ev.get("dur", 0.28)
        return t - d - 0.05, t + d + 0.05
    if k == "punch":
        if "until" in ev:
            return t - 0.05, ev["until"]
        return t - 0.05, t + ev.get("attack", 0.12) + ev.get("hold", 0.8) + ev.get("release", 0.3) + 0.05
    return t - 0.05, t + ev.get("dur", 0.6) + 0.05


def flash_env(ev, t):
    a, h, d = ev.get("attack", 0.04), ev.get("hold", 0.04), ev.get("decay", 0.35)
    t0 = ev["t"]
    if t < t0 - a or t > t0 + h + d:
        return 0.0
    if t < t0:
        v = _e_in((t - (t0 - a)) / max(a, 1e-3)) if a > 0 else 1.0
    elif t <= t0 + h:
        v = 1.0
    else:
        v = (1 - (t - t0 - h) / d) ** 2.2
    return v * ev.get("peak", 1.0)


def window_env(ev, t):
    """Ramped on/off envelope for t0/t1 events (ramp in from t0, out to t1)."""
    r = ev.get("ramp", 0.3)
    t0, t1 = ev["t0"], ev["t1"]
    if t < t0 or t > t1:
        return 0.0
    a = _e_io((t - t0) / r) if r > 0 else 1.0
    b = _e_io((t1 - t) / r) if r > 0 else 1.0
    return min(a, b)


class FrameFX:
    def __init__(self, events, W, H):
        self.W, self.H = W, H
        self.k = H / 1080.0
        self.events = [dict(e, _span=_span(e)) for e in events if e.get("type") in PICTURE_TYPES]
        yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32)
        self._grid = (xx / (W // 8), yy / (H // 8))
        r = np.hypot((xx / (W // 8) - 0.5) * 1.6, (yy / (H // 8) - 0.52) * 1.6)
        self._vig = cv2.resize(np.clip(1 - 0.9 * r ** 2.2, 0, 1), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]

    def active(self, t):
        return [e for e in self.events if e["_span"][0] <= t <= e["_span"][1]]

    # ------------------------------------------------------------------ geometry
    def _geometry(self, img, evs, t):
        s, dx, dy, rot, cx, cy = 1.0, 0.0, 0.0, 0.0, 0.5, 0.5
        zb, zc = 0.0, (0.5, 0.5)
        hb, hx = 0.0, 0.0
        for e in evs:
            k = e["type"]
            if k == "punch":
                p = (t - e["t"]) / max(e.get("attack", 0.12), 1e-3)
                if p < 0:
                    continue
                v = _e_out(p)
                if "until" not in e:                 # no cut to reset it: ease back out
                    rel, hold = e.get("release", 0.3), e.get("hold", 0.8)
                    if t > e["t"] + e.get("attack", 0.12) + hold:
                        v *= 1 - _e_io((t - e["t"] - e.get("attack", 0.12) - hold) / max(rel, 1e-3))
                s *= 1 + e.get("amt", 0.06) * v
                cx, cy = e.get("cx", cx), e.get("cy", cy)
            elif k == "shake":
                u = t - e["t"]
                if u < 0 or u > e.get("dur", 0.6):
                    continue
                env = math.exp(-u / (e.get("dur", 0.6) * 0.33)) * min(1.0, u / 0.02)
                f = e.get("freq", 14.0)
                ph = e.get("seed", 1) * 1.7
                amp = e.get("amp", 10.0) * self.k * env
                dx += amp * (0.7 * math.sin(2 * math.pi * f * u + ph) + 0.3 * math.sin(2 * math.pi * f * 1.73 * u + 2 * ph))
                dy += amp * (0.7 * math.sin(2 * math.pi * f * 1.31 * u + 3 * ph) + 0.3 * math.sin(2 * math.pi * f * 0.61 * u + ph))
                rot += e.get("rot", 0.35) * env * math.sin(2 * math.pi * f * 0.83 * u + 5 * ph)
                s *= 1 + 0.02 * env + abs(amp) / self.W * 2.2   # never show an edge
            elif k == "crash":
                d, u = e.get("dur", 0.28), t - e["t"]
                if -d <= u < 0:
                    p = _e_in((u + d) / d)
                elif 0 <= u <= d:
                    p = 1 - _e_out(u / d)
                else:
                    continue
                s *= 1 + e.get("amt", 0.18) * p
                zb = max(zb, e.get("blur", 0.10) * p)
                zc = (e.get("cx", 0.5), e.get("cy", 0.5))
            elif k == "whip":
                d, u = e.get("dur", 0.24), t - e["t"]
                dirn = e.get("dir", 1)
                if -d <= u < 0:
                    p = _e_in((u + d) / d)
                    hx += -dirn * 0.35 * self.W * p
                elif 0 <= u <= d:
                    p = 1 - _e_out(u / d)
                    hx += dirn * 0.35 * self.W * p
                else:
                    continue
                hb = max(hb, e.get("blur", 0.10) * p)
        if abs(s - 1) < 1e-4 and abs(dx) < 0.05 and abs(dy) < 0.05 and abs(rot) < 1e-3 and abs(hx) < 0.5:
            out = img
        else:
            W, H = self.W, self.H
            M = cv2.getRotationMatrix2D((cx * W, cy * H), rot, s)
            M[0, 2] += dx + hx
            M[1, 2] += dy
            # A whip slides the picture sideways: fill what it uncovers with the far side of
            # the same frame (a continuous pan), never a mirror, whose symmetric ghost shapes
            # survive the blur and read as a glitch.
            border = cv2.BORDER_WRAP if abs(hx) > 0.5 else cv2.BORDER_REFLECT
            out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=border)
        if zb > 0.004:
            out = self._zoom_blur(out, zb, zc)
        if hb > 0.004:
            out = self._h_blur(out, hb, wrap=True)
        return out

    def _zoom_blur(self, img, k, c, n=10):
        W, H = self.W, self.H
        sw, sh = W // 3, H // 3
        small = cv2.resize(img, (sw, sh), interpolation=cv2.INTER_AREA)
        acc = np.zeros_like(small)
        for i in range(n):
            sc = 1 + k * i / (n - 1)
            M = cv2.getRotationMatrix2D((c[0] * sw, c[1] * sh), 0, sc)
            acc += cv2.warpAffine(small, M, (sw, sh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        blur = cv2.resize(acc / n, (W, H), interpolation=cv2.INTER_LINEAR)
        w = min(1.0, k / 0.03)
        return img * (1 - w) + blur * w

    def _h_blur(self, img, k, wrap=False):
        W, H = self.W, self.H
        sw, sh = W // 4, H // 4
        small = cv2.resize(img, (sw, sh), interpolation=cv2.INTER_AREA)
        ksz = max(3, int(k * sw) | 1)
        if wrap:                     # cv2.blur has no wrap border: pad by hand
            pw = min(sw, ksz // 2 + 1)
            padded = np.pad(small, ((0, 0), (pw, pw), (0, 0)), mode="wrap")
            blur = cv2.blur(padded, (ksz, 1), borderType=cv2.BORDER_REFLECT)[:, pw:pw + sw]
        else:
            blur = cv2.blur(small, (ksz, 1), borderType=cv2.BORDER_REFLECT)
        blur = cv2.resize(blur, (W, H), interpolation=cv2.INTER_LINEAR)
        w = min(1.0, k / 0.03)
        return img * (1 - w) + blur * w

    # ------------------------------------------------------------------ tone
    def _censor(self, img, e, a):
        W, H = self.W, self.H
        sw, sh = W // 4, H // 4
        small = cv2.resize(img, (sw, sh), interpolation=cv2.INTER_AREA)
        sig = e.get("sigma", 0.018) * sw
        blur = cv2.GaussianBlur(small, (0, 0), sig)
        blur = cv2.resize(blur, (W, H), interpolation=cv2.INTER_LINEAR)
        L = (0.2126 * blur[..., 0] + 0.7152 * blur[..., 1] + 0.0722 * blur[..., 2])[..., None]
        ds = e.get("desat", 0.6)
        blur = blur * (1 - ds) + L * ds
        blur = blur * (1 - e.get("dark", 0.25))
        return img * (1 - a) + blur * a

    def _leak(self, img, e, a, t):
        gx, gy = self._grid
        r = np.random.default_rng(e.get("seed", 2))
        u = (t - e["t0"]) / max(1e-3, e["t1"] - e["t0"])
        field = np.zeros(gx.shape + (3,), np.float32)
        cols = [(1.0, 0.55, 0.22), (1.0, 0.30, 0.12), (1.0, 0.82, 0.55)]
        for i in range(3):
            x0, y0 = r.uniform(-0.3, 0.2), r.uniform(0.1, 0.9)
            vx, vy = r.uniform(0.6, 1.2), r.uniform(-0.2, 0.2)
            rad = r.uniform(0.25, 0.5)
            cx, cy = x0 + vx * u, y0 + vy * u
            g = np.exp(-(((gx - cx) * 1.0) ** 2 + ((gy - cy) * 1.7) ** 2) / (2 * rad ** 2))
            field += g[..., None] * np.array(cols[i], np.float32) * r.uniform(0.6, 1.0)
        field = cv2.resize(field, (self.W, self.H), interpolation=cv2.INTER_LINEAR)
        s = e.get("strength", 0.35) * a
        return 1 - (1 - img) * (1 - np.clip(field * s, 0, 1))

    def _rgb(self, img, e, t):
        u = (t - e["t"]) / max(1e-3, e.get("dur", 0.16))
        if not 0 <= u <= 1:
            return img
        px = e.get("px", 6) * self.k * (1 - u)
        if px < 0.5:
            return img
        out = img.copy()
        M = np.float32([[1, 0, px], [0, 1, 0]])
        out[..., 0] = cv2.warpAffine(img[..., 0], M, (self.W, self.H), borderMode=cv2.BORDER_REFLECT)
        M[0, 2] = -px
        out[..., 2] = cv2.warpAffine(img[..., 2], M, (self.W, self.H), borderMode=cv2.BORDER_REFLECT)
        # two horizontal slices displaced (deterministic per event)
        r = np.random.default_rng(int(e["t"] * 100) + int(u * 6))
        for _ in range(2):
            y0 = int(r.uniform(0.1, 0.85) * self.H)
            hh = int(r.uniform(0.02, 0.07) * self.H)
            sh = int(r.uniform(-1, 1) * px * 4)
            out[y0:y0 + hh] = np.roll(out[y0:y0 + hh], sh, axis=1)
        return out

    def _letterbox(self, img, e, a):
        ratio = e.get("ratio", 2.39)
        bar = (self.H - self.W / ratio) / 2 * a
        b = int(round(bar))
        if b <= 0:
            return img
        out = img.copy()
        lv = e.get("level", 0.012)
        out[:b] = lv
        out[self.H - b:] = lv
        return out

    def _dim(self, img, e, a):
        amt = e.get("amount", 0.45) * a
        bl = e.get("blur", 0.006)
        if bl > 0:
            sw, sh = self.W // 4, self.H // 4
            small = cv2.resize(img, (sw, sh), interpolation=cv2.INTER_AREA)
            b = cv2.resize(cv2.GaussianBlur(small, (0, 0), bl * sw * a + 1e-3), (self.W, self.H),
                           interpolation=cv2.INTER_LINEAR)
            img = img * (1 - a) + b * a
        return img * (1 - amt)

    def _pulse(self, img, e, a, t):
        bpm = e.get("bpm", 62.0)
        ph = ((t - e["t0"]) * bpm / 60.0) % 1.0
        beat = math.exp(-ph / 0.07) + 0.6 * math.exp(-max(0.0, ph - 0.28) / 0.07) * (ph >= 0.28)
        d = e.get("depth", 0.10) * a * min(1.0, beat)
        return img * (1 - d * (1 - self._vig))

    def apply(self, img, t):
        evs = self.active(t)
        if not evs:
            return img
        img = self._geometry(img, evs, t)
        for e in evs:
            k = e["type"]
            if k == "censor":
                a = window_env(e, t)
                if a > 0:
                    img = self._censor(img, e, a)
            elif k == "leak":
                a = window_env({**e, "ramp": e.get("ramp", (e["t1"] - e["t0"]) * 0.4)}, t)
                if a > 0:
                    img = self._leak(img, e, a, t)
            elif k == "rgb":
                img = self._rgb(img, e, t)
            elif k == "dim":
                a = window_env(e, t)
                if a > 0:
                    img = self._dim(img, e, a)
            elif k == "pulse":
                a = window_env(e, t)
                if a > 0:
                    img = self._pulse(img, e, a, t)
        for e in evs:
            if e["type"] == "flash":
                a = flash_env(e, t)
                if a > 1e-3:
                    col = np.array(e.get("color", [1.0, 1.0, 1.0]), np.float32)
                    lifted = np.clip(img * (1 + 2.5 * a), 0, 1)                 # exposure push first
                    img = 1 - (1 - lifted) * (1 - col * a ** 1.6)                # then the light
        for e in evs:
            if e["type"] == "letterbox":
                a = window_env(e, t)
                if a > 0:
                    img = self._letterbox(img, e, a)
        return img


PICTURE_TYPES = {"flash", "shake", "punch", "crash", "whip", "leak", "censor", "rgb", "letterbox", "dim", "pulse"}
