"""Picture engine for the remaster.

Everything is classic image processing (numpy / OpenCV / FFmpeg). No ML, no AI
upscaling, nothing that can hallucinate detail or produce 'AI' artefacts.

Pipeline for one shot
  ffmpeg decode  ->  restore (deblock / denoise / deband)  ->  grade (3D LUT built here)
  -> python: camera move + gate weave (one sub-pixel warp), halation, grain,
     breathing exposure, vignette, fades / 'sight fades' effect, text
  -> ffmpeg encode (2560x1440, YouTube serves VP9/AV1 for 1440p uploads)
"""
from __future__ import annotations

import math
import os
import subprocess
from dataclasses import dataclass, field

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


# =============================================================================
# 1. THE GRADE  (written out as a .cube 3D LUT so FFmpeg applies it at C speed)
# =============================================================================
@dataclass
class Look:
    name: str = "witness"
    exposure: float = -0.15          # stops
    contrast: float = 1.18           # slope of the log-domain curve around mid grey
    pivot: float = 0.18              # linear mid grey
    toe: float = 0.035               # how gently blacks roll in (bigger = softer, denser blacks)
    shoulder: float = 0.80           # where highlights start to roll off (display value)
    white: float = 0.955             # max output white (no harsh digital clip)
    black: float = 0.012             # output black floor (dense but not dead)
    sat: float = 0.62                # global saturation
    sat_shadow_drop: float = 0.45    # extra desaturation in deep shadows
    sat_high_drop: float = 0.55      # extra desaturation in highlights
    bleach: float = 0.22             # silver-retention style luminance overlay
    shadow_tint: tuple = (-0.010, 0.004, 0.016)   # cold slate in the shadows (RGB offsets)
    high_tint: tuple = (0.012, 0.006, -0.010)     # bone/ivory in the highlights
    green_desat: float = 0.55        # tame fluorescent / foliage greens & cyans
    red_density: float = 0.18        # reds go deeper and darker (maroon, not neon)
    red_desat: float = 0.15
    vibrance: float = 0.0            # boosts muted colours more than already-strong ones

    def apply(self, rgb: np.ndarray) -> np.ndarray:
        """rgb: float array (...,3) display-referred Rec.709 in [0,1]."""
        x = np.clip(rgb, 0, 1)
        lin = np.power(x, 2.4)
        lin = lin * (2.0 ** self.exposure)
        # --- tone: log-domain contrast around pivot, then filmic toe & shoulder
        eps = 1e-5
        lg = np.log2(lin + eps) - math.log2(self.pivot)
        lg = lg * self.contrast
        lin2 = self.pivot * np.power(2.0, lg)
        disp = np.power(np.clip(lin2, 0, None), 1 / 2.4)
        # toe: smooth density in the blacks
        disp = disp * disp / (disp + self.toe) * (1 + self.toe)
        # shoulder: soft roll-off to `white`
        s, w = self.shoulder, self.white
        over = np.clip(disp - s, 0, None)
        span = w - s
        disp = np.where(disp > s, s + span * (1 - np.exp(-over / span)), disp)
        disp = self.black + (1 - self.black) * disp
        # --- colour
        luma = (0.2126 * disp[..., 0] + 0.7152 * disp[..., 1] + 0.0722 * disp[..., 2])[..., None]
        chroma = disp - luma
        # hue-selective work (computed on the original chroma direction)
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        mx = np.max(rgb, -1); mn = np.min(rgb, -1)
        c = mx - mn + 1e-6
        hue = np.where(mx == r, ((g - b) / c) % 6, np.where(mx == g, (b - r) / c + 2, (r - g) / c + 4)) * 60.0
        sat_in = c / (mx + 1e-6)
        green_w = np.exp(-0.5 * ((hue - 140.0) / 45.0) ** 2) * np.clip(sat_in * 2.5, 0, 1)
        red_w = (np.exp(-0.5 * (np.minimum(np.abs(hue - 0), np.abs(hue - 360)) / 18.0) ** 2)) * np.clip(sat_in * 2.0, 0, 1)
        sat_map = self.sat * (1 - self.sat_shadow_drop * np.clip(1 - luma[..., 0] / 0.22, 0, 1)) \
            * (1 - self.sat_high_drop * np.clip((luma[..., 0] - 0.7) / 0.3, 0, 1))
        sat_map = sat_map * (1 - self.green_desat * green_w) * (1 - self.red_desat * red_w)
        if self.vibrance:
            sat_map = sat_map * (1 + self.vibrance * (1 - np.clip(sat_in, 0, 1)) ** 1.5)
        out = luma + chroma * sat_map[..., None]
        # reds: denser
        out = out * (1 - self.red_density * red_w[..., None] * np.array([0.35, 1.0, 1.0]))
        # --- split tone (luminance-weighted)
        lw = luma[..., 0]
        sh = np.clip(1 - lw / 0.45, 0, 1)[..., None] ** 1.5
        hi = np.clip((lw - 0.55) / 0.45, 0, 1)[..., None] ** 1.2
        out = out + sh * np.array(self.shadow_tint) + hi * np.array(self.high_tint)
        # --- bleach / silver retention: overlay a desaturated copy
        L = np.clip((0.2126 * out[..., 0] + 0.7152 * out[..., 1] + 0.0722 * out[..., 2])[..., None], 0, 1)
        ov = np.where(out < 0.5, 2 * out * L, 1 - 2 * (1 - out) * (1 - L))
        out = out * (1 - self.bleach) + ov * self.bleach
        return np.clip(out, 0, 1)


# The film's two worlds. LIFE: bright, warm, beautiful, crisp. The grey world is
# produced per frame by to_mono() so it can drain in and out over time.
LIFE = dict(name="life", exposure=0.10, contrast=1.08, toe=0.010, shoulder=0.86, white=0.985, black=0.0,
            sat=1.04, vibrance=0.28, sat_shadow_drop=0.15, sat_high_drop=0.22, bleach=0.0,
            shadow_tint=(-0.003, 0.0, 0.005), high_tint=(0.012, 0.007, -0.006),
            green_desat=0.06, red_density=0.03, red_desat=0.0)
WITNESS = dict(name="witness")   # the original dark, desaturated look (kept as an option)


def to_mono(img, mix=(0.40, 0.47, 0.13), gamma=1.0, contrast=1.30, pivot=0.42,
            black=0.0, white=0.965, tone=(0.988, 1.0, 1.016)):
    """Black-and-white for the graphic passages. The red-weighted mix lifts reds
    toward mid-grey so blood does not read as stark black; a smooth S-curve gives
    deep blacks and dense greys; a barely-cool neutral tone (never sepia)."""
    g = np.clip(img[..., 0] * mix[0] + img[..., 1] * mix[1] + img[..., 2] * mix[2], 0, 1)
    if gamma != 1.0:
        g = g ** gamma
    p, c = pivot, contrast
    y = np.where(g < p, p * (g / p) ** c, 1 - (1 - p) * ((1 - g) / (1 - p)) ** c)
    y = black + (white - black) * y
    return (y[..., None] * np.array(tone, np.float32)).astype(np.float32)


LUMA_W = np.array((0.2126, 0.7152, 0.0722), np.float32)


def drain(img, m, **mono_kw):
    """Colour -> grey without a pale, washed-out middle. A plain cross-fade leaves
    the bright 'life' tones with no colour and no density halfway through; here the
    tone moves to the black-and-white curve early (1-(1-m)^2) while the colour
    fades out linearly on top of it, so every stage looks like a finished grade."""
    if m <= 1e-3:
        return img
    mono = to_mono(img, **mono_kw)
    if m >= 0.999:
        return mono
    y = img @ LUMA_W
    ml = 1.0 - (1.0 - m) ** 2
    base = y[..., None] * (1.0 - ml) + mono * ml
    return np.clip(base + (img - y[..., None]) * (1.0 - m), 0, 1).astype(np.float32)


def clarity(img, amount=0.24, radius_frac=0.010, fine=0.32, fine_sigma=0.85, limit=0.075):
    """'High-resolution look' without AI: midtone-weighted local contrast plus fine
    luma sharpening, with the change clamped so edges never grow halos."""
    h, w = img.shape[:2]
    Lm = 0.2126 * img[..., 0] + 0.7152 * img[..., 1] + 0.0722 * img[..., 2]
    small = cv2.resize(Lm, (max(8, w // 4), max(8, h // 4)), interpolation=cv2.INTER_AREA)
    blur = cv2.resize(cv2.GaussianBlur(small, (0, 0), radius_frac * w / 4), (w, h), interpolation=cv2.INTER_LINEAR)
    L2 = Lm + amount * (Lm - blur) * (4 * Lm * (1 - Lm))
    L3 = L2 + fine * (L2 - cv2.GaussianBlur(L2, (0, 0), fine_sigma))
    d = np.clip(L3 - Lm, -limit, limit)
    return np.clip(img + d[..., None], 0, 1)


def mono_amount(spec, t):
    """spec: number (constant) or {"from":0,"to":1,"start":s,"end":e} (eased)."""
    if spec is None:
        return 0.0
    if isinstance(spec, (int, float)):
        return float(spec)
    a, b = spec.get("from", 0.0), spec.get("to", 1.0)
    s0, s1 = spec.get("start", 0.0), spec.get("end", 1.0)
    return a + (b - a) * ease((t - s0) / max(1e-3, s1 - s0))


def write_cube(look: Look, path: str, n: int = 65):
    g = np.linspace(0, 1, n)
    # .cube order: R fastest, then G, then B
    bb, gg, rr = np.meshgrid(g, g, g, indexing="ij")
    rgb = np.stack([rr, gg, bb], -1).reshape(-1, 3)
    out = look.apply(rgb)
    with open(path, "w") as f:
        f.write(f'TITLE "{look.name}"\nLUT_3D_SIZE {n}\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n')
        np.savetxt(f, out, fmt="%.6f")
    return path


# =============================================================================
# 2. FILM EMULATION + CAMERA  (per frame, float32 RGB in [0,1])
# =============================================================================
def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ease(t, kind="inout"):
    t = min(max(t, 0.0), 1.0)
    if kind == "linear":
        return t
    if kind == "out":
        return 1 - (1 - t) ** 3
    if kind == "in":
        return t ** 3
    return 0.5 - 0.5 * math.cos(math.pi * t)   # sine in-out: no visible 'kick'


class Weave:
    """Gate weave: tiny, smooth, irregular drift of the whole frame, like film
    moving through a projector gate. ~0.3 px at 1440p: felt, not seen."""

    def __init__(self, seed=1, amp_px=0.32, rot_deg=0.012):
        r = np.random.default_rng(seed)
        self.ph = r.random(8) * 2 * math.pi
        self.amp, self.rot = amp_px, rot_deg

    def __call__(self, t):
        p = self.ph
        dx = self.amp * (0.62 * math.sin(2 * math.pi * 0.37 * t + p[0]) + 0.38 * math.sin(2 * math.pi * 1.13 * t + p[1]))
        dy = self.amp * (0.55 * math.sin(2 * math.pi * 0.29 * t + p[2]) + 0.45 * math.sin(2 * math.pi * 0.83 * t + p[3]))
        rot = self.rot * math.sin(2 * math.pi * 0.21 * t + p[4])
        return dx, dy, rot


class GrainBank:
    """Pre-generated, slightly soft, luminance-correlated grain plates.
    Applied with luminance-dependent strength (strongest in the mids/shadows,
    almost none in the brightest highlights) as real film grain behaves."""

    def __init__(self, w, h, n=16, size=1.15, chroma=0.18, seed=5):
        r = np.random.default_rng(seed)
        self.w, self.h = w, h
        pw, ph = w + 64, h + 64
        self.plates = []
        for _ in range(n):
            lum = r.standard_normal((ph, pw)).astype(np.float32)
            lum = cv2.GaussianBlur(lum, (0, 0), size * 0.55)
            col = r.standard_normal((ph // 2, pw // 2, 3)).astype(np.float32)
            col = cv2.resize(cv2.GaussianBlur(col, (0, 0), 0.9), (pw, ph), interpolation=cv2.INTER_LINEAR)
            plate = lum[..., None] + chroma * col
            plate /= plate.std() + 1e-6
            self.plates.append(plate)
        self.r = r

    def apply(self, img, strength=0.028, frame_idx=0):
        p = self.plates[frame_idx % len(self.plates)]
        ox, oy = int(self.r.integers(0, 64)), int(self.r.integers(0, 64))
        g = p[oy:oy + self.h, ox:ox + self.w]
        L = 0.2126 * img[..., 0] + 0.7152 * img[..., 1] + 0.0722 * img[..., 2]
        amp = strength * (0.35 + 2.2 * L * (1 - L)) * (1 - 0.65 * smoothstep(0.82, 1.0, L))
        return img + g * amp[..., None]


def halation(img, strength=0.10, threshold=0.72, radius=0.010, tint=(1.0, 0.36, 0.14)):
    """Red-orange glow that leaks *around* bright edges (film base reflection).
    Only the fringe outside the highlight is added, so faces don't turn to mush."""
    h, w = img.shape[:2]
    L = 0.2126 * img[..., 0] + 0.7152 * img[..., 1] + 0.0722 * img[..., 2]
    m = smoothstep(threshold, 1.0, L)
    sw, sh = max(8, w // 4), max(8, h // 4)
    small = cv2.resize(m, (sw, sh), interpolation=cv2.INTER_AREA)
    blur = cv2.GaussianBlur(small, (0, 0), radius * sw)
    blur = cv2.resize(blur, (w, h), interpolation=cv2.INTER_LINEAR)
    fringe = np.clip(blur - m * 0.85, 0, None)[..., None] * np.array(tint, np.float32)
    return 1 - (1 - img) * (1 - strength * fringe)


def vignette_mask(w, h, strength=0.32, roundness=1.0, cx=0.5, cy=0.52, softness=0.55):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ar = w / h
    dx = (xx / w - cx) * ar * roundness
    dy = (yy / h - cy)
    d = np.sqrt(dx * dx + dy * dy) / math.hypot(ar * 0.5, 0.5)
    return (1 - strength * smoothstep(1 - softness, 1.15, d)).astype(np.float32)


def sight_fade(img, amount, w, h, cx=0.5, cy=0.5):
    """'As their sight slowly fades' — vision failing, not a filter.
    0 -> 1: focus softens, colour drains, the field narrows from the edges,
    exposure sags. No ring, no shake, no flash."""
    if amount <= 0:
        return img
    a = float(np.clip(amount, 0, 1))
    # distance in frame-shaped units (an ellipse that follows the frame, so it
    # never reads as a round 'scope' mask)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx / w - cx) / 0.5) ** 2 + ((yy / h - cy) / 0.5) ** 2) / math.sqrt(2)
    # peripheral vision goes first: blur grows from the edges inward
    k = 1 + 2 * int(2 + a * 0.010 * w)
    soft = cv2.GaussianBlur(img, (k, k), 0)
    periph = smoothstep(0.55 - 0.5 * a, 1.05 - 0.4 * a, d)[..., None]
    mix = np.clip(periph * (0.35 + 0.65 * a) + 0.35 * a * a, 0, 1)
    img = img * (1 - mix) + soft * mix
    # colour drains
    L = (0.2126 * img[..., 0] + 0.7152 * img[..., 1] + 0.0722 * img[..., 2])[..., None]
    img = L + (img - L) * (1 - 0.9 * a)
    # the field narrows with a very wide, soft falloff
    radius = 1.25 - 1.05 * a
    tunnel = 1 - smoothstep(radius * 0.15, radius * 1.05, d)
    img = img * (0.15 + 0.85 * tunnel[..., None]) if a < 1 else img * tunnel[..., None]
    return img * (1 - 0.6 * a * a)


@dataclass
class Move:
    s0: float = 1.04      # scale at shot start (1 = fit)
    s1: float = 1.10      # scale at shot end
    c0: tuple = (0.5, 0.5)  # centre of interest (fraction of source)
    c1: tuple = (0.5, 0.5)
    easing: str = "inout"


def camera_matrix(src_w, src_h, out_w, out_h, scale, cx, cy, dx=0.0, dy=0.0, rot_deg=0.0):
    """Affine matrix: fit source to output (cover), zoom `scale` about (cx,cy),
    plus sub-pixel weave offset and rotation. One warp = one resample."""
    base = max(out_w / src_w, out_h / src_h)
    k = base * scale
    # keep the visible window inside the source
    half_w, half_h = out_w / (2 * k), out_h / (2 * k)
    px = min(max(cx * src_w, half_w), src_w - half_w)
    py = min(max(cy * src_h, half_h), src_h - half_h)
    a = math.radians(rot_deg)
    ca, sa = math.cos(a) * k, math.sin(a) * k
    tx = out_w / 2 - (ca * px - sa * py) + dx
    ty = out_h / 2 - (sa * px + ca * py) + dy
    return np.array([[ca, -sa, tx], [sa, ca, ty]], np.float32)


# =============================================================================
# 3. FFmpeg I/O
# =============================================================================
def restore_chain(src_h: int, quality: str = "web") -> str:
    """Conservative clean-up. 'web' = typical YouTube-compressed source; 'master' = a clean
    high-bitrate master (deband only); 'night' = noisy infrared/low-light footage; 'none'."""
    if quality == "none":
        return ""
    if quality == "master":
        return "deband=1thr=0.012:2thr=0.012:3thr=0.012:range=16:blur=1"
    if quality == "night":
        return "hqdn3d=2.4:2.0:4.5:4,deband=1thr=0.015:2thr=0.015:3thr=0.015:range=16:blur=1"
    parts = []
    if quality in ("web", "poor"):
        parts.append("deblock=filter=weak:block=8:alpha=0.08:beta=0.06:gamma=0.06:delta=0.06")
    if quality == "poor":
        parts.append("hqdn3d=2.0:1.6:5:4")
    else:
        parts.append("hqdn3d=1.2:1.0:3.5:3")
    parts.append("deband=1thr=0.015:2thr=0.015:3thr=0.015:range=16:blur=1")
    return ",".join(parts)


class Reader:
    def __init__(self, path, t_in, t_out, w, h, vf_pre="", lut=None, fps=24, frames=None):
        self.w, self.h = w, h
        chain = []
        if vf_pre:
            chain.append(vf_pre)
        chain.append(f"fps={fps}")
        if lut:
            chain.append(f"lut3d=file='{lut}':interp=tetrahedral")
        chain.append("format=rgb48le")
        cmd = ["ffmpeg", "-v", "error", "-ss", f"{t_in:.3f}", "-to", f"{t_out:.3f}", "-i", path,
               "-vf", ",".join(chain)] + (["-frames:v", str(frames)] if frames else []) + \
              ["-f", "rawvideo", "-pix_fmt", "rgb48le", "-"]
        self.p = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=10 ** 8)
        self.nbytes = w * h * 3 * 2

    def read(self):
        b = self.p.stdout.read(self.nbytes)
        if len(b) < self.nbytes:
            return None
        return np.frombuffer(b, np.uint16).reshape(self.h, self.w, 3).astype(np.float32) / 65535.0

    def close(self):
        self.p.stdout.close(); self.p.wait()


class Writer:
    def __init__(self, path, w, h, fps=24, crf=17, preset="slow"):
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{w}x{h}",
               "-r", str(fps), "-i", "-", "-vf", "format=yuv420p10le", "-c:v", "libx265", "-preset", preset,
               "-crf", str(crf), "-x265-params", "aq-mode=3:psy-rd=1.5:psy-rdoq=1.0:log-level=error",
               "-tag:v", "hvc1", path]
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, bufsize=10 ** 8)

    def write(self, img):
        # ordered dither before quantising to 16 bit is unnecessary; 16-bit pipe avoids banding
        self.p.stdin.write((np.clip(img, 0, 1) * 65535.0 + 0.5).astype(np.uint16).tobytes())

    def close(self):
        self.p.stdin.close(); self.p.wait()


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate,duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True, check=True).stdout.strip().split(",")
    w, h = int(out[0]), int(out[1])
    num, den = out[2].split("/")
    return w, h, float(num) / float(den), float(out[3]) if len(out) > 3 and out[3] not in ("", "N/A") else None
