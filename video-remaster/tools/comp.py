"""2D motion-graphics compositor for documentary scenes (SunnyV2-style).

A Scene is a background plus a stack of layers. Every layer has an animated
transform (position, scale, rotation, opacity), an optional soft drop shadow and
an optional parent whose transform it inherits. A camera zooms, pans and shakes
the whole stack; scene effects (flash, black dips, RGB split, grain, vignette)
are applied last. Frames are rendered with OpenCV/numpy and piped to ffmpeg.

Coordinates are output pixels (1920x1080); a layer with a parent uses the
parent's local pixels instead, so highlights and cursors stick to a page while
the camera flies over it.

Animated values: a constant, a function of t, or a keyframe track K(...).
"""
from __future__ import annotations

import functools
import math
import os
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONT_DIRS = [os.path.join(HERE, "fonts"), os.path.join(ROOT, "work", "bloxd", "fonts")]
FACES = {
    "anton": "Anton-Regular.ttf", "bebas": "BebasNeue-Regular.ttf", "oswald": "Oswald-Bold.ttf",
    "black": "Inter-Black.ttf", "xbold": "Inter-ExtraBold.ttf", "semi": "Inter-SemiBold.ttf",
    "medium": "Inter-Medium.ttf", "regular": "Inter-Regular.ttf", "marker": "PermanentMarker-Regular.ttf",
}
YELLOW = (1.0, 0.84, 0.10)
RED = (0.93, 0.16, 0.16)
WHITE = (1.0, 1.0, 1.0)
INK = (0.08, 0.08, 0.10)


@functools.lru_cache(maxsize=128)
def font(face, px):
    name = FACES.get(face, face)
    for d in FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return ImageFont.truetype(p, max(1, int(round(px))))
    raise FileNotFoundError(f"font {name} (run tools/get_fonts.sh)")


# ---------------------------------------------------------------- animation
def clamp01(p):
    return 0.0 if p < 0 else 1.0 if p > 1 else p


EASE = {
    "lin": lambda p: p,
    "in": lambda p: p * p * p,
    "out": lambda p: 1 - (1 - p) ** 3,
    "io": lambda p: 4 * p ** 3 if p < 0.5 else 1 - (-2 * p + 2) ** 3 / 2,
    "expo": lambda p: 1.0 if p >= 1 else 1 - 2 ** (-10 * p),
    "expo_io": lambda p: 0.0 if p <= 0 else 1.0 if p >= 1 else (2 ** (20 * p - 10) / 2 if p < 0.5 else (2 - 2 ** (-20 * p + 10)) / 2),
    "back": lambda p: 1 + 2.70158 * (p - 1) ** 3 + 1.70158 * (p - 1) ** 2,
    "hold": lambda p: 0.0 if p < 1 else 1.0,
}


def ease(name, p):
    return EASE[name](clamp01(p))


def lerp(a, b, p):
    if isinstance(a, (tuple, list)):
        return tuple(x + (y - x) * p for x, y in zip(a, b))
    return a + (b - a) * p


class K:
    """Keyframes: K((t0, v0), (t1, v1, 'out'), ...). The ease named on a key
    shapes the segment that arrives at it (default 'io')."""

    def __init__(self, *keys):
        self.keys = sorted(((k[0], k[1], k[2] if len(k) > 2 else "io") for k in keys), key=lambda k: k[0])

    def __call__(self, t):
        ks = self.keys
        if t <= ks[0][0]:
            return ks[0][1]
        for (t0, v0, _), (t1, v1, e) in zip(ks, ks[1:]):
            if t <= t1:
                return lerp(v0, v1, ease(e, (t - t0) / (t1 - t0)) if t1 > t0 else 1.0)
        return ks[-1][1]

    def shift(self, dt):
        return K(*((t + dt, v, e) for t, v, e in self.keys))


def V(x, t):
    return x(t) if callable(x) else x


def spring(t0, v_from, v_to, freq=1.6, damp=0.42):
    """Damped spring from v_from to v_to starting at t0 (overshoots, settles)."""
    w = 2 * math.pi * freq
    wd = w * math.sqrt(max(1e-6, 1 - damp * damp))

    def f(t):
        u = t - t0
        if u <= 0:
            return v_from
        e = math.exp(-damp * w * u)
        return v_to + (v_from - v_to) * e * (math.cos(wd * u) + damp * w / wd * math.sin(wd * u))
    return f


def swing(t0, amp, freq=0.75, damp=0.9, rest=0.0, phase=0.0):
    """Pendulum: rest + amp * e^(-damp*u) * sin(2*pi*freq*u + phase), u = t - t0."""
    def f(t):
        u = max(0.0, t - t0)
        return rest + amp * math.exp(-damp * u) * math.sin(2 * math.pi * freq * u + phase)
    return f


def drift(amp, freq, seed=0):
    """Slow smooth wander (sum of two sines) for idle motion."""
    r = np.random.default_rng(seed)
    p1, p2 = r.uniform(0, 6.28, 2)

    def f(t):
        return amp * (0.6 * math.sin(2 * math.pi * freq * t + p1) + 0.4 * math.sin(2 * math.pi * freq * 1.73 * t + p2))
    return f


def add(*fs):
    return lambda t: sum(V(f, t) for f in fs)


# ---------------------------------------------------------------- images
def premul(rgba_u8):
    a = rgba_u8[..., 3:4].astype(np.float32) / 255.0
    rgb = rgba_u8[..., :3].astype(np.float32) / 255.0
    return np.concatenate([rgb * a, a], -1)


def load_rgba(src):
    if isinstance(src, np.ndarray):
        return src
    if isinstance(src, Image.Image):
        return premul(np.asarray(src.convert("RGBA")))
    return premul(np.asarray(Image.open(src).convert("RGBA")))


def round_mask(w, h, r):
    m = np.ones((h, w), np.float32)
    if r <= 0:
        return m
    s = 4
    im = Image.new("L", (w * s, h * s), 0)
    ImageDraw.Draw(im).rounded_rectangle([0, 0, w * s - 1, h * s - 1], radius=r * s, fill=255)
    return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255.0


def compose(A, B):
    return (np.vstack([A, [0, 0, 1]]) @ np.vstack([B, [0, 0, 1]]))[:2]


def translate(x, y):
    return np.array([[1, 0, x], [0, 1, y]], np.float64)


class Mip:
    """Box-filtered pyramid so heavy downscales don't alias."""

    def __init__(self, img):
        self.levels = [img]
        while min(self.levels[-1].shape[:2]) > 64 and len(self.levels) < 6:
            p = self.levels[-1]
            self.levels.append(cv2.resize(p, (max(1, p.shape[1] // 2), max(1, p.shape[0] // 2)), interpolation=cv2.INTER_AREA))

    def pick(self, scale):
        k = 0
        while k + 1 < len(self.levels) and scale * (2 ** (k + 1)) <= 1.0:
            k += 1
        return self.levels[k], 2 ** k


def mat_scale(M):
    return math.sqrt(abs(np.linalg.det(M[:, :2])))


def warp_over(dst, src, M, opacity=1.0, blend="normal"):
    """Composite premultiplied RGBA src onto float RGB dst through 2x3 matrix M."""
    if opacity <= 0.002:
        return
    h, w = src.shape[:2]
    c = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], np.float64) @ M.T
    x0, x1 = max(0, int(math.floor(c[:, 0].min()))), min(dst.shape[1], int(math.ceil(c[:, 0].max())) + 1)
    y0, y1 = max(0, int(math.floor(c[:, 1].min()))), min(dst.shape[0], int(math.ceil(c[:, 1].max())) + 1)
    if x1 <= x0 or y1 <= y0:
        return
    Mr = M.copy()
    Mr[0, 2] -= x0
    Mr[1, 2] -= y0
    # half-pixel centre convention: warpAffine samples at integer coordinates
    Mr = compose(compose(translate(-0.5, -0.5), Mr), translate(0.5, 0.5))
    out = cv2.warpAffine(src, Mr, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR,
                         borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    if out.ndim == 2:
        return
    if opacity < 0.999:
        out *= opacity
    d = dst[y0:y1, x0:x1]
    a = out[..., 3:4]
    if blend == "normal":
        d *= 1 - a
        d += out[..., :3]
    elif blend == "add":
        d += out[..., :3]
    elif blend == "multiply":
        d *= 1 - a + out[..., :3]
    elif blend == "screen":
        d += out[..., :3] * (1 - d)


# ---------------------------------------------------------------- layers
class Layer:
    """Base layer. Subclasses provide size() and content(t) (premultiplied RGBA)."""
    static = True          # content(t) independent of t (enables caching)
    alpha_static = True    # alpha independent of t (shadow can be cached)

    def __init__(self, x=W / 2, y=H / 2, scale=1.0, rot=0.0, opacity=1.0, anchor=(0.5, 0.5), t0=-1e9, t1=1e9,
                 shadow=None, blend="normal", parent=None, fixed=False, fade=(0.0, 0.0), sx=1.0, sy=1.0, z=0):
        self.x, self.y, self.scale, self.rot, self.opacity = x, y, scale, rot, opacity
        self.anchor, self.t0, self.t1, self.shadow, self.blend = anchor, t0, t1, shadow, blend
        self.parent, self.fixed, self.fade, self.sx, self.sy, self.z = parent, fixed, fade, sx, sy, z
        self._mip = None
        self._shadow_cache = {}

    # geometry -----------------------------------------------------------
    def size(self):
        raise NotImplementedError

    def local_matrix(self, t):
        w, h = self.size()
        s = V(self.scale, t)
        sx, sy = s * V(self.sx, t), s * V(self.sy, t)
        r = math.radians(V(self.rot, t))
        c, n = math.cos(r), math.sin(r)
        A = np.array([[c * sx, -n * sy], [n * sx, c * sy]])
        b = np.array([V(self.x, t), V(self.y, t)]) - A @ np.array([self.anchor[0] * w, self.anchor[1] * h])
        return np.hstack([A, b[:, None]])

    def matrix(self, t):
        M = self.local_matrix(t)
        return compose(self.parent.matrix(t), M) if self.parent is not None else M

    def is_fixed(self):
        return self.fixed or (self.parent is not None and self.parent.is_fixed())

    def alpha(self, t):
        a = V(self.opacity, t)
        fi, fo = self.fade
        if fi:
            a *= clamp01((t - self.t0) / fi)
        if fo:
            a *= clamp01((self.t1 - t) / fo)
        if self.parent is not None:
            a *= self.parent.alpha(t)
        return a

    def active(self, t):
        return self.t0 <= t < self.t1 and (self.parent is None or self.parent.active(t))

    # pixels -------------------------------------------------------------
    def content(self, t):
        raise NotImplementedError

    def pick(self, t, scale):
        if self.static:
            if self._mip is None:
                self._mip = Mip(self.content(t))
            return self._mip.pick(scale)
        return self.content(t), 1

    def shadow_img(self, img, f, key):
        sh = self.shadow
        if key is not None and key in self._shadow_cache:
            return self._shadow_cache[key]
        sig = max(0.6, sh.get("blur", 18) / f)
        pad = int(math.ceil(sig * 3))
        a = cv2.copyMakeBorder(img[..., 3], pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
        a = cv2.GaussianBlur(a, (0, 0), sig) * sh.get("opacity", 0.5)
        col = sh.get("color", (0, 0, 0))
        out = np.dstack([a * col[0], a * col[1], a * col[2], a]).astype(np.float32)
        res = (out, pad)
        if key is not None:
            self._shadow_cache[key] = res
        return res

    def draw(self, dst, t, cam):
        if not self.active(t):
            return
        al = self.alpha(t)
        if al <= 0.002:
            return
        M = self.matrix(t)
        if not self.is_fixed():
            M = compose(cam, M)
        s = mat_scale(M)
        img, f = self.pick(t, s)
        Mf = compose(M, np.array([[f, 0, 0], [0, f, 0]], np.float64)) if f != 1 else M
        if self.shadow:
            key = f if (self.static or self.alpha_static) else None
            simg, pad = self.shadow_img(img, f, key)
            Ms = compose(Mf, translate(-pad, -pad))
            zoom = mat_scale(cam) if not self.is_fixed() else 1.0
            Ms[0, 2] += self.shadow.get("dx", 0) * zoom
            Ms[1, 2] += self.shadow.get("dy", 14) * zoom
            warp_over(dst, simg, Ms, al)
        warp_over(dst, img, Mf, al, self.blend)


class Group(Layer):
    """Invisible transform node of a given size; children use its pixels."""

    def __init__(self, w, h, **kw):
        super().__init__(**kw)
        self.w, self.h = w, h

    def size(self):
        return self.w, self.h

    def draw(self, dst, t, cam):
        pass


class Img(Layer):
    def __init__(self, src, w=None, h=None, crop=None, radius=0, border=0, border_color=WHITE, **kw):
        super().__init__(**kw)
        im = src if isinstance(src, Image.Image) else Image.open(src)
        im = im.convert("RGBA")
        if crop:
            im = im.crop(crop)
        if w and not h:
            h = round(im.height * w / im.width)
        elif h and not w:
            w = round(im.width * h / im.height)
        w, h = int(w or im.width), int(h or im.height)
        if (w, h) != im.size:
            im = im.resize((w, h), Image.LANCZOS)
        arr = premul(np.asarray(im))
        if border:
            b = int(border)
            canvas = np.zeros((h + 2 * b, w + 2 * b, 4), np.float32)
            canvas[..., :3] = border_color
            canvas[..., 3] = 1.0
            canvas[b:b + h, b:b + w] = arr + canvas[b:b + h, b:b + w] * (1 - arr[..., 3:4])
            arr, w, h = canvas, w + 2 * b, h + 2 * b
        if radius:
            arr = arr * round_mask(w, h, radius)[..., None]
        self.img = arr

    def size(self):
        return self.img.shape[1], self.img.shape[0]

    def content(self, t):
        return self.img


class Vid(Layer):
    """Video clip layer, decoded sequentially through ffmpeg at layer size."""
    static = False

    def __init__(self, path, w=None, h=None, start=0.0, speed=1.0, crop=None, radius=0, at=None, loop=True,
                 grade=None, **kw):
        super().__init__(**kw)
        info = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                               "stream=width,height,r_frame_rate:format=duration", "-of", "json", path],
                              capture_output=True, text=True, check=True).stdout
        import json
        j = json.loads(info)
        st = j["streams"][0]
        sw, sh = st["width"], st["height"]
        num, den = st["r_frame_rate"].split("/")
        self.src_fps = float(num) / float(den)
        self.src_dur = float(j["format"]["duration"])
        if crop:
            cx0, cy0, cx1, cy1 = crop
            sw, sh = cx1 - cx0, cy1 - cy0
        if w and not h:
            h = round(sh * w / sw / 2) * 2
        elif h and not w:
            w = round(sw * h / sh / 2) * 2
        self.w, self.h = int(w or sw), int(h or sh)
        self.path, self.start, self.speed, self.crop, self.loop = path, start, speed, crop, loop
        self.at = at  # scene time where source time `start` plays (default t0 or 0)
        self.mask = round_mask(self.w, self.h, radius) if radius else None
        self.grade = grade
        self.proc, self.idx, self.frame = None, -1, None

    def size(self):
        return self.w, self.h

    def _open(self, src_t):
        if self.proc:
            self.proc.kill()
        vf = []
        if self.crop:
            x0, y0, x1, y1 = self.crop
            vf.append(f"crop={x1 - x0}:{y1 - y0}:{x0}:{y0}")
        vf.append(f"scale={self.w}:{self.h}:flags=lanczos")
        self.proc = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{src_t:.3f}", "-i", self.path, "-vf", ",".join(vf),
                                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.base_idx = int(round(src_t * self.src_fps))
        self.idx = self.base_idx - 1

    def content(self, t):
        at = self.at if self.at is not None else max(self.t0, 0.0)
        src_t = self.start + (t - at) * self.speed
        if self.loop and self.src_dur > 0:
            src_t = src_t % (self.src_dur - 1.5 / self.src_fps)
        want = int(src_t * self.src_fps)
        if self.proc is None or want < self.idx or want > self.idx + 90:
            self._open(want / self.src_fps)
        n = self.w * self.h * 3
        while self.idx < want or self.frame is None:
            buf = self.proc.stdout.read(n)
            if len(buf) < n:
                if self.frame is None:
                    raise RuntimeError(f"no frames from {self.path}")
                break
            self.frame = np.frombuffer(buf, np.uint8).reshape(self.h, self.w, 3)
            self.idx += 1
        rgb = self.frame.astype(np.float32) / 255.0
        if self.grade:
            rgb = self.grade(rgb)
        a = self.mask if self.mask is not None else np.ones((self.h, self.w), np.float32)
        return np.dstack([rgb * a[..., None], a])


class Plate(Layer):
    """Solid (optionally rounded) rectangle, e.g. a box behind a lower third."""

    def __init__(self, w, h, color=(0, 0, 0), alpha=1.0, radius=0, **kw):
        super().__init__(**kw)
        m = round_mask(int(w), int(h), radius) * alpha
        self.img = np.dstack([m * color[0], m * color[1], m * color[2], m]).astype(np.float32)

    def size(self):
        return self.img.shape[1], self.img.shape[0]

    def content(self, t):
        return self.img


# ---------------------------------------------------------------- text
def _render_text_patch(s, face, px, color, tracking=0.0, stroke=0, stroke_color=(0, 0, 0), ss=2):
    f = font(face, px * ss)
    asc, desc = f.getmetrics()
    chars = list(s)
    widths = [f.getlength(c) for c in chars]
    tw = sum(widths) + tracking * px * ss * max(0, len(chars) - 1)
    pad = int(0.15 * px * ss) + stroke * ss
    im = Image.new("RGBA", (int(math.ceil(tw)) + 2 * pad, asc + desc + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    col = tuple(int(255 * c) for c in color) + (255,)
    scol = tuple(int(255 * c) for c in stroke_color) + (255,)
    if tracking == 0:
        d.text((pad, pad), s, font=f, fill=col, stroke_width=stroke * ss, stroke_fill=scol)
    else:
        x = pad
        for c, cw in zip(chars, widths):
            d.text((x, pad), c, font=f, fill=col, stroke_width=stroke * ss, stroke_fill=scol)
            x += cw + tracking * px * ss
    im = im.resize((max(1, im.width // ss), max(1, im.height // ss)), Image.LANCZOS)
    return premul(np.asarray(im)), pad / ss, asc / ss


class Text(Layer):
    """Animated text block.

    anim: 'rise' (words slide up + fade, staggered), 'pop' (words scale in),
          'type' (typewriter with caret), 'fade', or None.
    colors: {word_index: rgb} for highlighted words.
    box: (i0, i1, t_on, dur, rgb, text_rgb) - a solid box sweeps in behind
         words i0..i1 (inclusive) and those words switch to text_rgb.
    """
    static = False
    alpha_static = False

    def __init__(self, text, px=80, face="anton", color=WHITE, max_w=1600, align="center", line_h=1.08,
                 tracking=0.0, caps=False, anim="rise", at=0.0, stagger=0.07, dur=0.45, colors=None,
                 box=None, stroke=0, stroke_color=(0, 0, 0), caret=True, cps=18.0, **kw):
        kw.setdefault("shadow", dict(blur=16, opacity=0.55, dy=6))
        super().__init__(**kw)
        if caps:
            text = text.upper()
        self.text, self.px, self.face, self.color = text, px, face, color
        self.anim, self.at, self.stagger, self.dur, self.box = anim, at, stagger, dur, box
        self.caret, self.cps, self.tracking, self.stroke, self.stroke_color = caret, cps, tracking, stroke, stroke_color
        colors = colors or {}
        f = font(face, px)
        space = f.getlength(" ") + tracking * px
        words = text.split(" ")
        self.words = []
        lines, cur, cw = [], [], 0.0
        for i, wd in enumerate(words):
            col = colors.get(i, color)
            patch, pad, asc = _render_text_patch(wd, face, px, col, tracking, stroke, stroke_color)
            alt = None
            if box and box[0] <= i <= box[1]:
                alt = _render_text_patch(wd, face, px, box[5], tracking, stroke, stroke_color)[0]
            ww = f.getlength(wd) + tracking * px * max(0, len(wd) - 1)
            item = dict(i=i, word=wd, patch=patch, alt=alt, pad=pad, w=ww)
            if cur and cw + space + ww > max_w:
                lines.append((cur, cw))
                cur, cw = [], 0.0
            cw = cw + (space if cur else 0) + ww
            cur.append(item)
        if cur:
            lines.append((cur, cw))
        asc, desc = f.getmetrics()
        lh = px * line_h
        bw = max(w for _, w in lines)
        self.margin = int(px * 0.5)
        self.W = int(bw + 2 * self.margin)
        self.H = int(lh * (len(lines) - 1) + asc + desc + 2 * self.margin)
        for li, (items, lw) in enumerate(lines):
            x = self.margin + {"center": (bw - lw) / 2, "left": 0, "right": bw - lw}[align]
            for it in items:
                it["x"], it["y"], it["line"] = x, self.margin + li * lh, li
                x += it["w"] + space
                self.words.append(it)
        self.asc = asc
        self._final = None
        self._type_cache = {}

    def size(self):
        return self.W, self.H

    def done_at(self):
        if self.anim == "type":
            return self.at + len(self.text) / self.cps + 0.6
        end = self.at + self.stagger * len(self.words) + self.dur
        if self.box:
            end = max(end, self.box[2] + self.box[3])
        return end

    def _blit(self, canvas, patch, x, y, a=1.0, scale=1.0):
        if scale != 1.0:
            ph, pw = patch.shape[:2]
            nw, nh = max(1, int(pw * scale)), max(1, int(ph * scale))
            patch = cv2.resize(patch, (nw, nh), interpolation=cv2.INTER_LINEAR)
            x += (pw - nw) / 2
            y += (ph - nh) / 2
        h, w = patch.shape[:2]
        xi, yi = int(round(x)), int(round(y))
        x0, y0 = max(0, xi), max(0, yi)
        x1, y1 = min(canvas.shape[1], xi + w), min(canvas.shape[0], yi + h)
        if x1 <= x0 or y1 <= y0:
            return
        p = patch[y0 - yi:y1 - yi, x0 - xi:x1 - xi] * a
        c = canvas[y0:y1, x0:x1]
        c *= 1 - p[..., 3:4]
        c += p

    def _box_rect(self, t):
        i0, i1, t_on, dur, rgb, _ = self.box
        ws = [w for w in self.words if i0 <= w["i"] <= i1]
        p = ease("expo", (t - t_on) / dur) if dur > 0 else float(t >= t_on)
        if p <= 0:
            return None, 0
        x0 = min(w["x"] for w in ws) - 0.14 * self.px
        x1 = max(w["x"] + w["w"] for w in ws) + 0.14 * self.px
        y0 = min(w["y"] for w in ws) + 0.02 * self.px
        y1 = max(w["y"] for w in ws) + self.asc + 0.16 * self.px
        return (x0, y0, x0 + (x1 - x0) * p, y1), p

    def content(self, t):
        if self._final is not None and t >= self.done_at():
            return self._final
        canvas = np.zeros((self.H, self.W, 4), np.float32)
        box_p = 0
        if self.box:
            r, box_p = self._box_rect(t)
            if r:
                x0, y0, x1, y1 = (int(round(v)) for v in r)
                col = self.box[4]
                canvas[max(0, y0):y1, max(0, x0):x1] = (*col, 1.0)
        if self.anim == "type":
            n = int(clamp01((t - self.at) * self.cps / max(1, len(self.text))) * len(self.text))
            n = min(len(self.text), max(0, n))
            for it in self.words:
                pass
            key = n
            if key not in self._type_cache:
                shown = self.text[:n]
                patch, pad, _ = _render_text_patch(shown if shown else " ", self.face, self.px, self.color, self.tracking,
                                                   self.stroke, self.stroke_color)
                self._type_cache[key] = (patch, pad, font(self.face, self.px).getlength(shown))
            patch, pad, tw = self._type_cache[key]
            x = self.words[0]["x"] if self.words else self.margin
            self._blit(canvas, patch, x - pad, self.margin - pad)
            if self.caret and (t - self.at) >= 0 and int((t - self.at) * 2.2) % 2 == 0 or (self.caret and n < len(self.text) and t >= self.at):
                cx = int(x + tw + 0.06 * self.px)
                canvas[int(self.margin + 0.12 * self.px):int(self.margin + self.asc + 0.1 * self.px), cx:cx + max(2, int(self.px * 0.06))] = (*self.color, 1.0)
            return canvas
        for k, it in enumerate(self.words):
            st = self.at + k * self.stagger
            p = clamp01((t - st) / self.dur) if self.anim else 1.0
            if p <= 0:
                continue
            patch = it["alt"] if (it["alt"] is not None and box_p > 0.5) else it["patch"]
            x, y = it["x"] - it["pad"], it["y"] - it["pad"]
            if self.anim == "rise":
                e = ease("out", p)
                self._blit(canvas, patch, x, y + (1 - e) * 0.38 * self.px, a=e)
            elif self.anim == "pop":
                self._blit(canvas, patch, x, y, a=min(1.0, p * 2.5), scale=0.55 + 0.45 * ease("back", p))
            elif self.anim == "fade":
                self._blit(canvas, patch, x, y, a=ease("out", p))
            else:
                self._blit(canvas, patch, x, y)
        if t >= self.done_at():
            self._final = canvas
        return canvas


# ---------------------------------------------------------------- graphics
def _ss_canvas(w, h, ss=3):
    return Image.new("RGBA", (int(w * ss), int(h * ss)), (0, 0, 0, 0)), ss


def _down(im, ss):
    return premul(np.asarray(im.resize((im.width // ss, im.height // ss), Image.LANCZOS)))


def paper_texture(w, h, base=(0.96, 0.95, 0.92), amt=0.035, seed=3):
    r = np.random.default_rng(seed)
    n = np.zeros((h, w), np.float32)
    for sc, a in ((4, 0.5), (16, 0.3), (64, 0.2)):
        small = r.standard_normal((max(2, h // sc), max(2, w // sc))).astype(np.float32)
        n += a * cv2.resize(small, (w, h), interpolation=cv2.INTER_CUBIC)
    n += 0.35 * r.standard_normal((h, w)).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), 0.7)
    rgb = np.dstack([np.full((h, w), c, np.float32) for c in base]) + amt * n[..., None]
    return np.clip(rgb, 0, 1)


class Polaroid(Layer):
    """Instant-photo card hung from a pin by a string (anchor = the pin).

    Drop it in with y=spring(...) and rot=swing(...).
    """

    def __init__(self, photo, w=560, caption=None, cap_face="marker", cap_px=None, string=150, pin=True,
                 tilt_photo=0.0, photo_crop=None, **kw):
        kw.setdefault("shadow", dict(blur=22, opacity=0.55, dy=18))
        kw.setdefault("anchor", (0.5, 0.0))
        super().__init__(**kw)
        border = int(w * 0.055)
        bottom = int(w * 0.25) if caption is not None else int(w * 0.17)
        pw = w - 2 * border
        im = photo if isinstance(photo, Image.Image) else Image.open(photo)
        im = im.convert("RGB")
        if photo_crop:
            im = im.crop(photo_crop)
        ph = int(round(pw * im.height / im.width))
        card_h = border + ph + bottom
        card = paper_texture(w, card_h, seed=hash(str(photo)) % 1000)
        photo_arr = np.asarray(im.resize((pw, ph), Image.LANCZOS), np.float32) / 255.0
        # slight inner shade at the photo edge, like a print under a glossy window
        shade = np.ones((ph, pw), np.float32)
        e = max(2, pw // 160)
        shade[:e, :] *= 0.78
        shade[:, :e] *= 0.85
        card[border:border + ph, border:border + pw] = photo_arr * shade[..., None]
        rgba = np.dstack([card, np.ones((card_h, w), np.float32)])
        top = string
        full = np.zeros((top + card_h, w, 4), np.float32)
        full[top:] = rgba
        im2, ss = _ss_canvas(w, top + card_h)
        d = ImageDraw.Draw(im2)
        cx = w / 2 * ss
        if string > 0:
            # string: from pin to two holes near the card's top corners (a V), like a hung frame
            hx = w * 0.18 * ss
            hy = (top + border * 0.45) * ss
            for sx in (cx - (w / 2 * ss - hx), cx + (w / 2 * ss - hx)):
                d.line([(cx, 10 * ss), (sx, hy)], fill=(40, 34, 30, 255), width=int(2.2 * ss))
                d.ellipse([sx - 4 * ss, hy - 4 * ss, sx + 4 * ss, hy + 4 * ss], fill=(70, 66, 60, 255))
        if pin:
            r = 11 * ss
            d.ellipse([cx - r, 10 * ss - r, cx + r, 10 * ss + r], fill=(205, 40, 40, 255))
            d.ellipse([cx - r * 0.45, 10 * ss - r * 0.6, cx - r * 0.05, 10 * ss - r * 0.2], fill=(255, 170, 160, 255))
        if caption:
            cpx = cap_px or int(w * 0.085)
            f = font(cap_face, cpx * ss)
            tw = f.getlength(caption)
            ty = (top + border + ph + (bottom - cpx * 1.25) / 2) * ss
            d.text((cx - tw / 2, ty), caption, font=f, fill=(28, 28, 34, 235))
        over = _down(im2, ss)
        full = over + full * (1 - over[..., 3:4])
        self.img = full

    def size(self):
        return self.img.shape[1], self.img.shape[0]

    def content(self, t):
        return self.img


class Browser(Layer):
    """A screenshot inside a browser window (title bar, traffic lights, URL pill)."""

    def __init__(self, shot, w=1500, url="", crop=None, dark=True, radius=16, **kw):
        kw.setdefault("shadow", dict(blur=40, opacity=0.6, dy=24))
        super().__init__(**kw)
        im = shot if isinstance(shot, Image.Image) else Image.open(shot)
        im = im.convert("RGB")
        if crop:
            im = im.crop(crop)
        self.page_scale = w / im.width        # page px -> layer px
        ph = int(round(im.height * self.page_scale))
        bar = int(w * 0.036)
        self.bar = bar
        H_ = bar + ph
        im2, ss = _ss_canvas(w, H_)
        d = ImageDraw.Draw(im2)
        bg = (32, 33, 36, 255) if dark else (222, 225, 230, 255)
        d.rounded_rectangle([0, 0, w * ss - 1, H_ * ss - 1], radius=radius * ss, fill=bg)
        for i, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
            cx, cy, r = (bar * 0.55 + i * bar * 0.62) * ss, bar / 2 * ss, bar * 0.19 * ss
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c + (255,))
        ux0, ux1 = w * 0.22 * ss, w * 0.78 * ss
        d.rounded_rectangle([ux0, bar * 0.2 * ss, ux1, bar * 0.8 * ss], radius=bar * 0.3 * ss,
                            fill=(53, 54, 58, 255) if dark else (255, 255, 255, 255))
        if url:
            f = font("medium", bar * 0.38 * ss)
            d.text((ux0 + bar * 0.5 * ss, bar * 0.5 * ss), url, font=f, anchor="lm",
                   fill=(225, 225, 228, 255) if dark else (60, 60, 64, 255))
        base = _down(im2, ss)
        page = np.asarray(im.resize((w, ph), Image.LANCZOS), np.float32) / 255.0
        m = round_mask(w, ph + radius, radius)[radius:]   # round only the bottom corners
        base[bar:, :, :3] = page * m[..., None]
        base[bar:, :, 3] = m
        self.img = base

    def size(self):
        return self.img.shape[1], self.img.shape[0]

    def content(self, t):
        return self.img

    def at_page(self, x, y):
        """Page-pixel position (of the original screenshot) -> layer pixels."""
        return x * self.page_scale, self.bar + y * self.page_scale


class Stroke(Layer):
    """Hand-drawn style shape drawn on over time: 'rect', 'ellipse' or 'underline'.
    Size is the shape box; draws with round caps; `wobble` adds a marker feel."""
    static = False

    def __init__(self, w, h, kind="rect", color=RED, width=8, at=0.0, dur=0.5, wobble=0.012, radius=10, seed=5, **kw):
        kw.setdefault("shadow", dict(blur=6, opacity=0.35, dy=3))
        super().__init__(**kw)
        self.w, self.h, self.kind, self.color, self.width = int(w), int(h), kind, color, width
        self.at, self.dur, self.pad = at, dur, int(width * 2)
        r = np.random.default_rng(seed)
        n = 220
        u = np.linspace(0, 1, n)
        if kind == "ellipse":
            a0 = r.uniform(-2.2, -1.6)
            ang = a0 + u * 2 * math.pi * 1.06
            pts = np.stack([w / 2 + w / 2 * np.cos(ang), h / 2 + h / 2 * np.sin(ang)], 1)
        elif kind == "underline":
            pts = np.stack([u * w, h / 2 + np.sin(u * 3.0) * h * 0.08], 1)
        else:
            per = 2 * (w + h)
            d = u * per * 1.02
            pts = []
            for s in d:
                s = s % per
                if s < w:
                    pts.append((s, 0))
                elif s < w + h:
                    pts.append((w, s - w))
                elif s < 2 * w + h:
                    pts.append((w - (s - w - h), h))
                else:
                    pts.append((0, h - (s - 2 * w - h)))
            pts = np.array(pts, np.float64)
        jitter = np.cumsum(r.standard_normal((n, 2)), 0)
        jitter = cv2.GaussianBlur(jitter, (1, 0), 6).reshape(n, 2) if False else jitter
        jitter -= np.linspace(jitter[0], jitter[-1], n)
        pts = pts + jitter * wobble * max(w, h) / math.sqrt(n)
        self.pts = pts + self.pad
        self._cache = {}

    def size(self):
        return self.w + 2 * self.pad, self.h + 2 * self.pad

    def content(self, t):
        p = ease("out", (t - self.at) / self.dur) if self.dur > 0 else float(t >= self.at)
        k = int(p * (len(self.pts) - 1))
        if k in self._cache:
            return self._cache[k]
        W_, H_ = self.size()
        im, ss = _ss_canvas(W_, H_, 2)
        if k > 0:
            d = ImageDraw.Draw(im)
            pts = [(x * ss, y * ss) for x, y in self.pts[:k + 1]]
            col = tuple(int(255 * c) for c in self.color) + (255,)
            d.line(pts, fill=col, width=int(self.width * ss), joint="curve")
            rr = self.width * ss / 2
            for x, y in (pts[0], pts[-1]):
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col)
        out = _down(im, ss)
        self._cache[k] = out
        return out


class Marker(Layer):
    """Highlighter sweep over a region (left to right). blend='multiply' reads
    like a real marker on a light page; use 'normal' + alpha on dark pages."""
    static = False

    def __init__(self, w, h, color=(1.0, 0.9, 0.2), at=0.0, dur=0.45, alpha=1.0, seed=7, **kw):
        kw.setdefault("blend", "multiply")
        kw.setdefault("anchor", (0.0, 0.0))
        super().__init__(**kw)
        self.w, self.h, self.color, self.at, self.dur, self.alpha_ = int(w), int(h), color, at, dur, alpha
        r = np.random.default_rng(seed)
        # rough edges: per-column top/bottom jitter
        jt = cv2.GaussianBlur(r.standard_normal((1, self.w)).astype(np.float32), (0, 0), 3)[0] * h * 0.05
        jb = cv2.GaussianBlur(r.standard_normal((1, self.w)).astype(np.float32), (0, 0), 3)[0] * h * 0.05
        yy = np.arange(self.h)[:, None]
        m = ((yy >= h * 0.06 + jt[None, :]) & (yy <= h * 0.94 + jb[None, :])).astype(np.float32)
        m = cv2.GaussianBlur(m, (0, 0), 1.0)
        self.mask = m * alpha

    def size(self):
        return self.w, self.h

    def content(self, t):
        p = ease("out", (t - self.at) / self.dur) if self.dur > 0 else float(t >= self.at)
        m = self.mask.copy()
        xe = int(p * self.w)
        m[:, xe:] = 0
        if 0 < xe < self.w:
            m[:, max(0, xe - 6):xe] *= np.linspace(1, 0.3, xe - max(0, xe - 6))[None, :]
        if self.blend == "multiply":
            # premultiplied colour for multiply: dst *= 1 - a + c*a
            return np.dstack([m * self.color[0], m * self.color[1], m * self.color[2], m]).astype(np.float32)
        return np.dstack([m * self.color[0], m * self.color[1], m * self.color[2], m]).astype(np.float32)


class Cursor(Layer):
    """Mouse pointer; the anchor is the arrow tip. clicks=[t,...] give a press
    and a ripple. Drive x/y with K(...) tracks."""
    static = False
    alpha_static = False

    def __init__(self, clicks=(), size=1.0, **kw):
        kw.setdefault("shadow", dict(blur=5, opacity=0.45, dy=3, dx=2))
        super().__init__(**kw)
        self.clicks = list(clicks)
        self.S = int(200 * size)
        s = 3.1 * size
        pts = [(0, 0), (0, 17), (4.2, 13.2), (7.2, 20), (10, 18.8), (7.1, 12.2), (12.6, 12.2)]
        im, ss = _ss_canvas(self.S, self.S, 3)
        d = ImageDraw.Draw(im)
        c = self.S / 2 * ss
        poly = [(c + x * s * ss, c + y * s * ss) for x, y in pts]
        d.polygon(poly, fill=(255, 255, 255, 255), outline=(10, 10, 10, 255), width=int(1.6 * size * ss))
        self.arrow = _down(im, ss)
        self.ring = {}

    def size(self):
        return self.S, self.S

    def content(self, t):
        out = np.zeros((self.S, self.S, 4), np.float32)
        press = 1.0
        for tc in self.clicks:
            u = t - tc
            if 0 <= u < 0.45:
                rr = 12 + 70 * ease("out", u / 0.45)
                a = 0.75 * (1 - u / 0.45)
                key = (int(rr), int(a * 40))
                if key not in self.ring:
                    im, ss = _ss_canvas(self.S, self.S, 2)
                    d = ImageDraw.Draw(im)
                    c = self.S / 2 * ss
                    d.ellipse([c - rr * ss, c - rr * ss, c + rr * ss, c + rr * ss], outline=(255, 255, 255, int(255 * a)),
                              width=int(4 * ss))
                    self.ring[key] = _down(im, ss)
                ring = self.ring[key]
                out = ring + out * (1 - ring[..., 3:4])
            if 0 <= u < 0.16:
                press = 1 - 0.14 * math.sin(math.pi * u / 0.16)
        arrow = self.arrow
        if press != 1.0:
            M = cv2.getRotationMatrix2D((self.S / 2, self.S / 2), 0, press)
            arrow = cv2.warpAffine(arrow, M, (self.S, self.S), flags=cv2.INTER_LINEAR)
        return arrow + out * (1 - arrow[..., 3:4])


def badge(name, subs, avatar=None, w=None, verified=True, px=44):
    """YouTube-style channel badge: round avatar, name + check, subscriber count."""
    ss = 3
    f1, f2 = font("xbold", px * ss), font("medium", px * 0.62 * ss)
    av = int(px * 2.1)
    tw = max(f1.getlength(name) + (px * 1.1 * ss if verified else 0), f2.getlength(subs)) / ss
    W_ = int(w or (av + tw + px * 1.6))
    H_ = int(av + px * 0.7)
    im = Image.new("RGBA", (W_ * ss, H_ * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, W_ * ss - 1, H_ * ss - 1], radius=H_ * ss // 2, fill=(18, 18, 20, 235))
    ax, ay = int(px * 0.35 * ss), int((H_ - av) / 2 * ss)
    if avatar is not None:
        a = (avatar if isinstance(avatar, Image.Image) else Image.open(avatar)).convert("RGB")
        side = min(a.size)
        a = a.crop(((a.width - side) // 2, (a.height - side) // 2, (a.width + side) // 2, (a.height + side) // 2))
        a = a.resize((av * ss, av * ss), Image.LANCZOS)
        m = Image.new("L", (av * ss, av * ss), 0)
        ImageDraw.Draw(m).ellipse([0, 0, av * ss - 1, av * ss - 1], fill=255)
        im.paste(a, (ax, ay), m)
    else:
        d.ellipse([ax, ay, ax + av * ss, ay + av * ss], fill=(200, 30, 30, 255))
    tx = ax + av * ss + int(px * 0.45 * ss)
    d.text((tx, H_ * ss * 0.46), name, font=f1, anchor="ls", fill=(255, 255, 255, 255))
    if verified:
        cx = tx + f1.getlength(name) + px * 0.55 * ss
        cy = H_ * ss * 0.46 - px * 0.36 * ss
        r = px * 0.3 * ss
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(170, 170, 170, 255))
        d.line([(cx - r * 0.45, cy), (cx - r * 0.1, cy + r * 0.38), (cx + r * 0.5, cy - r * 0.35)], fill=(18, 18, 20, 255),
               width=int(px * 0.09 * ss))
    d.text((tx, H_ * ss * 0.5 + px * 0.2 * ss), subs, font=f2, anchor="lt", fill=(170, 170, 175, 255))
    return im.resize((W_, H_), Image.LANCZOS)


# ---------------------------------------------------------------- backgrounds
class Solid:
    def __init__(self, color=(0, 0, 0)):
        self.f = np.empty((H, W, 3), np.float32)
        self.f[:] = color

    def frame(self, t, cam):
        return self.f.copy()


class Wall:
    """Textured dark wall with a soft spotlight (the 'nice background')."""

    def __init__(self, tint=(0.16, 0.17, 0.20), light=(0.5, 0.32), light_r=0.75, seed=11, kind="plaster", parallax=0.25):
        r = np.random.default_rng(seed)
        w, h = int(W * 1.25), int(H * 1.25)
        n = np.zeros((h, w), np.float32)
        for sc, a in ((2, 0.18), (6, 0.25), (24, 0.35), (90, 0.45), (300, 0.4)):
            small = r.standard_normal((max(2, h // sc), max(2, w // sc))).astype(np.float32)
            n += a * cv2.resize(small, (w, h), interpolation=cv2.INTER_CUBIC)
        if kind == "cork":
            sp = (r.random((h, w)) < 0.02).astype(np.float32)
            n += 1.6 * cv2.GaussianBlur(sp, (0, 0), 1.2) - 0.4 * cv2.GaussianBlur(sp, (0, 0), 3)
        n = (n - n.mean()) / (n.std() + 1e-6)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        lx, ly = light[0] * w, light[1] * h
        d = np.sqrt(((xx - lx) / w) ** 2 + ((yy - ly) / h * 0.9) ** 2)
        spot = np.exp(-(d / light_r) ** 2 * 2.2)
        tint = np.array(tint, np.float32)
        base = tint[None, None, :] * (0.55 + 0.9 * spot[..., None])
        tex = base * (1 + 0.11 * n[..., None])
        self.tex = np.clip(tex, 0, 1).astype(np.float32)
        self.parallax = parallax

    def frame(self, t, cam):
        # follow the camera a little for depth
        z = 1 + (mat_scale(cam) - 1) * self.parallax
        cx = W / 2 - (cam[0, 2] - W / 2 * (1 - mat_scale(cam))) * self.parallax * 0.0
        th, tw = self.tex.shape[:2]
        M = np.array([[z, 0, W / 2 - z * tw / 2], [0, z, H / 2 - z * th / 2]], np.float64)
        # pan with camera translation (scaled)
        M[0, 2] += (cam[0, 2] - W / 2 * (1 - mat_scale(cam))) * self.parallax
        M[1, 2] += (cam[1, 2] - H / 2 * (1 - mat_scale(cam))) * self.parallax
        return cv2.warpAffine(self.tex, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


class BlurBG:
    """Blurred, darkened video or image behind the graphics."""

    def __init__(self, src, blur=28, dark=0.45, start=0.0, speed=1.0, zoom=1.08, sat=0.85):
        self.is_vid = isinstance(src, str) and src.lower().endswith((".mp4", ".mov", ".webm", ".mkv"))
        if self.is_vid:
            self.v = Vid(src, w=W // 4, start=start, speed=speed, at=0.0)
        else:
            im = (src if isinstance(src, Image.Image) else Image.open(src)).convert("RGB").resize((W // 4, H // 4), Image.LANCZOS)
            self.still = np.asarray(im, np.float32) / 255.0
        self.blur, self.dark, self.zoom, self.sat = blur / 4, dark, zoom, sat

    def frame(self, t, cam):
        small = self.v.content(t)[..., :3] if self.is_vid else self.still
        b = cv2.GaussianBlur(small, (0, 0), self.blur)
        g = b.mean(-1, keepdims=True)
        b = g + (b - g) * self.sat
        big = cv2.resize(b, (int(W * self.zoom), int(H * self.zoom)), interpolation=cv2.INTER_LINEAR)
        y0, x0 = (big.shape[0] - H) // 2, (big.shape[1] - W) // 2
        return np.ascontiguousarray(big[y0:y0 + H, x0:x0 + W]) * (1 - self.dark)


# ---------------------------------------------------------------- camera + scene
class Camera:
    def __init__(self, zoom=1.0, cx=W / 2, cy=H / 2, rot=0.0):
        self.zoom, self.cx, self.cy, self.rot = zoom, cx, cy, rot
        self.shakes = []

    def shake(self, t, dur=0.35, amp=14.0, freq=22.0, seed=1):
        self.shakes.append((t, dur, amp, freq, seed))
        return self

    def matrix(self, t):
        z, r = V(self.zoom, t), math.radians(V(self.rot, t))
        cx, cy = V(self.cx, t), V(self.cy, t)
        sx = sy = 0.0
        for t0, dur, amp, freq, seed in self.shakes:
            u = t - t0
            if 0 <= u < dur:
                env = (1 - u / dur) ** 2
                sx += amp * env * math.sin(2 * math.pi * freq * u + seed)
                sy += amp * env * math.sin(2 * math.pi * freq * 1.31 * u + 2 * seed)
        c, n = math.cos(r), math.sin(r)
        A = np.array([[c * z, -n * z], [n * z, c * z]])
        b = np.array([W / 2 + sx, H / 2 + sy]) - A @ np.array([cx, cy])
        return np.hstack([A, b[:, None]])


def _grain_pool(n=6, seed=9):
    r = np.random.default_rng(seed)
    return [cv2.resize(r.standard_normal((H // 2, W // 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
            for _ in range(n)]


_GRAIN = None
_VIG = None


def vignette(strength=0.35):
    global _VIG
    if _VIG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
        _VIG = d ** 2.2
    return 1 - strength * _VIG[..., None]


class Scene:
    """dur seconds; bg has .frame(t, cam); layers drawn in list order (z sorts)."""

    def __init__(self, dur, bg=None, layers=(), camera=None, name="scene", grain=0.018, vig=0.32,
                 flashes=(), dips=(), rgb_hits=(), mblur=(), fade_in=0.0, fade_out=0.0, post=None):
        self.dur, self.bg, self.layers = dur, bg or Solid((0.05, 0.05, 0.06)), list(layers)
        self.camera = camera or Camera()
        self.name, self.grain, self.vig = name, grain, vig
        self.flashes = list(flashes)      # (t, dur, strength)  white flash peaking at t
        self.dips = list(dips)            # (t0, t1) dip to black, symmetrical
        self.rgb_hits = list(rgb_hits)    # (t, dur, px)
        self.mblur = list(mblur)          # (t0, t1, n) camera/motion blur by sub-frames
        self.fade_in, self.fade_out, self.post = fade_in, fade_out, post

    def add(self, *layers):
        self.layers.extend(layers)
        return layers[0] if len(layers) == 1 else layers

    def _raw(self, t):
        cam = self.camera.matrix(t)
        img = self.bg.frame(t, cam)
        for L in sorted(self.layers, key=lambda l: l.z):
            L.draw(img, t, cam)
        return img

    def frame(self, t):
        n = 1
        for t0, t1, k in self.mblur:
            if t0 <= t < t1:
                n = max(n, k)
        if n > 1:
            acc = np.zeros((H, W, 3), np.float32)
            for i in range(n):
                acc += self._raw(t + (i / n - 0.5) / FPS * 0.9)
            img = acc / n
        else:
            img = self._raw(t)
        if self.post:
            img = self.post(img, t)
        for t0, dur, px in self.rgb_hits:
            u = t - t0
            if 0 <= u < dur:
                k = px * (1 - u / dur)
                M1 = np.float32([[1, 0, k], [0, 1, 0]])
                M2 = np.float32([[1, 0, -k], [0, 1, 0]])
                img[..., 0] = cv2.warpAffine(img[..., 0], M1, (W, H), borderMode=cv2.BORDER_REFLECT)
                img[..., 2] = cv2.warpAffine(img[..., 2], M2, (W, H), borderMode=cv2.BORDER_REFLECT)
        if self.vig:
            img *= vignette(self.vig)
        f = 0.0
        for tp, dur, s in self.flashes:
            u = t - tp
            if -0.07 <= u < dur:
                f = max(f, s * (clamp01((u + 0.07) / 0.07) if u < 0 else (1 - u / dur) ** 1.6))
        if f > 0:
            bloom = cv2.GaussianBlur(np.clip(img - 0.55, 0, 1), (0, 0), 25)
            img = img + bloom * f * 1.5
            img = img + (1 - img) * f
        a = 1.0
        if self.fade_in:
            a *= clamp01(t / self.fade_in)
        if self.fade_out:
            a *= clamp01((self.dur - t) / self.fade_out)
        for t0, t1 in self.dips:
            m = (t0 + t1) / 2
            if t0 <= t < t1:
                a *= abs(t - m) / ((t1 - t0) / 2)
        if a < 1:
            img = img * a
        if self.grain:
            global _GRAIN
            if _GRAIN is None:
                _GRAIN = _grain_pool()
            g = _GRAIN[int(t * FPS) % len(_GRAIN)]
            img = img + self.grain * g[..., None] * (0.35 + 0.65 * np.sqrt(np.clip(img, 0, 1)))
        return np.clip(img * 255 + 0.5, 0, 255).astype(np.uint8)

    def render(self, out, fps=FPS, crf=15, t_from=0.0, t_to=None, preset="medium"):
        t_to = self.dur if t_to is None else t_to
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", preset, "-crf", str(crf),
                              "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        n0, n1 = int(round(t_from * fps)), int(round(t_to * fps))
        for i in range(n0, n1):
            p.stdin.write(self.frame(i / fps).tobytes())
        p.stdin.close()
        p.wait()
        for L in self.layers:
            if isinstance(L, Vid) and L.proc:
                L.proc.kill()
        return out

    def still(self, t, out):
        Image.fromarray(self.frame(t)).save(out, quality=92)
        return out
