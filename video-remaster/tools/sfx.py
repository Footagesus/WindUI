"""Sound design, synthesised from scratch (noise + simple physics), no samples,
no music. Everything is non-melodic so the only music in the film stays the
user's chosen diedlonely tracks.

All functions return float64 stereo arrays shaped (n, 2) at dsp.SR.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import dsp  # noqa: E402

SR = dsp.SR


def _smooth_random(n, rate_hz, seed, sr=SR):
    """Band-limited random control signal in [-1, 1] (for gusts, drift)."""
    r = np.random.default_rng(seed)
    k = max(4, int(n / sr * rate_hz) + 4)
    pts = r.uniform(-1, 1, k)
    x = np.linspace(0, k - 3.0001, n)
    i = np.minimum(np.floor(x).astype(int), k - 4)
    f = x - i
    # Catmull-Rom through random points: smooth, no corners
    p0, p1, p2, p3 = pts[i], pts[i + 1], pts[i + 2], pts[i + 3]
    return 0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f ** 2 + (-p0 + 3 * p1 - 3 * p2 + p3) * f ** 3)


def _stereo(l, r=None, width=1.0):
    if r is None:
        r = l
    m, s = (l + r) / 2, (l - r) / 2 * width
    return np.stack([m + s, m - s], 1)


def wind(seconds, intensity=0.5, seed=1, level_db=-30.0):
    """Cold wind: two decorrelated noise channels through a band-pass whose centre
    and level wander with gusts. Never whistles (no tonal resonance)."""
    n = int(seconds * SR)
    out = []
    for ch in range(2):
        x = dsp.pink_noise(n, seed + ch * 17)
        # Catmull-Rom can overshoot [-1, 1] slightly; clamp so powers stay real
        gust = np.clip(0.5 + 0.5 * _smooth_random(n, 0.18 + 0.1 * intensity, seed + 3 + ch), 0.0, 1.0)
        # time-varying band: process in overlapping blocks with different centres
        blk = SR // 4
        y = np.zeros(n)
        win = np.hanning(2 * blk)
        for s in range(0, n, blk):
            seg = x[max(0, s - blk): s + blk]
            if len(seg) < 16:
                continue
            g = gust[min(n - 1, s)]
            fc = 260 + 520 * g * (0.6 + 0.8 * intensity)
            seg = dsp.eq(seg, "bandpass", fc, SR, q=0.55)
            seg = dsp.eq(seg, "lowpass", 2400 + 1600 * g, SR)
            w = win[: len(seg)] if len(seg) == 2 * blk else np.hanning(len(seg))
            a = max(0, s - blk)
            y[a: a + len(seg)] += seg * w
        y *= (0.25 + 0.75 * gust ** 1.6)
        out.append(y)
    st = _stereo(out[0], out[1], width=1.3)
    st /= np.max(np.abs(st)) + 1e-9
    return st * dsp.db_to_lin(level_db)


def sub_rumble(seconds, seed=2, level_db=-26.0, swell=True):
    """Felt-more-than-heard pressure (25-70 Hz) with a slow breath. Dread bed."""
    n = int(seconds * SR)
    x = dsp.brown_noise(n, seed)
    x = dsp.eq(dsp.eq(x, "lowpass", 70.0), "lowpass", 70.0)
    x = dsp.eq(x, "highpass", 24.0)
    env = 0.7 + 0.3 * _smooth_random(n, 0.12, seed + 1)
    if swell:
        t = np.linspace(0, 1, n)
        env *= np.clip(t * 4, 0, 1) * np.clip((1 - t) * 4, 0, 1)
    x = x * env
    x /= np.max(np.abs(x)) + 1e-9
    return _stereo(x) * dsp.db_to_lin(level_db)


def _thump(f_start, f_end, dur, sr=SR, click=0.08, seed=0):
    n = int(dur * sr)
    t = np.arange(n) / sr
    f = f_end + (f_start - f_end) * np.exp(-t / (dur * 0.18))
    ph = 2 * np.pi * np.cumsum(f) / sr
    body = np.sin(ph) * np.exp(-t / (dur * 0.28))
    r = np.random.default_rng(seed)
    nz = dsp.eq(r.standard_normal(n), "lowpass", 900.0) * np.exp(-t / 0.006) * click
    y = body + nz
    y[: int(0.002 * sr)] *= np.linspace(0, 1, int(0.002 * sr))
    # raised-cosine tail so nothing is ever chopped mid-decay (no clicks)
    nt = int(n * 0.35)
    y[-nt:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, nt))
    return y


def heartbeat(seconds, bpm_start=62.0, bpm_end=62.0, stop_at=None, level_db=-20.0, seed=4):
    """Lub-dub heart heard 'from inside': low, muffled, close.
    bpm can glide (slowing for the fade); stop_at (s) ends it, no beat after."""
    n = int(seconds * SR)
    y = np.zeros(n)
    t, k = 0.25, 0
    rng = np.random.default_rng(seed)
    while t < seconds - 0.6:
        if stop_at is not None and t >= stop_at:
            break
        frac = t / max(seconds, 1e-6)
        bpm = bpm_start + (bpm_end - bpm_start) * frac
        period = 60.0 / bpm
        strength = 1.0 if stop_at is None else max(0.25, 1 - 0.6 * (t / stop_at))
        lub = _thump(68, 44, 0.24, seed=k) * strength
        dub = _thump(82, 52, 0.17, seed=k + 99) * strength * 0.62
        a = int(t * SR)
        b = int((t + 0.29 * period ** 0.6 * 0.95) * SR)
        y[a: a + len(lub)] += lub[: n - a]
        if b < n:
            y[b: b + len(dub)] += dub[: n - b]
        t += period * (1 + rng.uniform(-0.015, 0.015))
        k += 1
    y = dsp.eq(y, "lowpass", 160.0)
    y = dsp.eq(y, "lowshelf", 60.0, gain_db=3.0)
    y /= np.max(np.abs(y)) + 1e-9
    return _stereo(y) * dsp.db_to_lin(level_db)


def breath(kind="in", dur=1.1, level_db=-30.0, seed=6):
    """A laboured breath: shaped noise through a mouth/throat-like band."""
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    x = dsp.pink_noise(n, seed)
    x = dsp.eq(x, "bandpass", 1100.0 if kind == "in" else 700.0, SR, q=0.7)
    x = dsp.eq(x, "peak", 2400.0, SR, q=2.0, gain_db=4.0)
    env = np.sin(np.pi * t) ** (1.6 if kind == "in" else 1.1)
    if kind == "out":
        env *= np.exp(-1.2 * t)
    y = x * env
    y /= np.max(np.abs(y)) + 1e-9
    return _stereo(y) * dsp.db_to_lin(level_db)


def impact(level_db=-14.0, seed=8, tail=3.5):
    """A low, distant weight hitting the floor of the world, for chapter cards.
    Not a 'trailer boom': soft attack, long dark room tail."""
    dry = _thump(58, 31, 1.6, click=0.03, seed=seed)
    n = int((1.6 + tail) * SR)
    y = np.zeros(n)
    y[: len(dry)] = dry
    ir = dsp.room_ir(SR, rt60=2.6, predelay_ms=18.0, size=3.0, seed=seed, damping_hz=1800.0)
    y = dsp.convolve(y, ir, wet_db=-6.0)
    y = dsp.eq(y, "lowpass", 900.0)
    y /= np.max(np.abs(y)) + 1e-9
    return _stereo(y) * dsp.db_to_lin(level_db)


def machine_hum(seconds, mains=60.0, level_db=-34.0, seed=9):
    """Industrial room: mains hum + harmonics + ventilation noise + slow beating."""
    n = int(seconds * SR)
    t = np.arange(n) / SR
    drift = 1 + 0.002 * _smooth_random(n, 0.05, seed)
    ph = 2 * np.pi * mains * np.cumsum(drift) / SR
    hum = sum(a * np.sin(k * ph + k) for k, a in [(1, 1.0), (2, 0.55), (3, 0.32), (4, 0.18), (6, 0.08)])
    fan = dsp.eq(dsp.pink_noise(n, seed + 1), "lowpass", 2600.0)
    fan = dsp.eq(fan, "highpass", 90.0) * (0.85 + 0.15 * _smooth_random(n, 0.3, seed + 2))
    y = 0.35 * hum / 2.1 + 0.65 * fan / (np.std(fan) * 4)
    st = _stereo(y, dsp.eq(dsp.pink_noise(n, seed + 5), "lowpass", 2600.0) * 0.12 + y * 0.88, width=0.8)
    st /= np.max(np.abs(st)) + 1e-9
    return st * dsp.db_to_lin(level_db)


# ----------------------------------------------------------------------------
# Documentary punctuation kit (measured on the reference channel: risers into
# hits at junctions, low boom swells on phrase changes, ~5-6 whooshes/swells a
# minute, stutter hits, camera-flash pops). All synthesised here, no samples.
# ----------------------------------------------------------------------------
def _sweep_band(x, f0, f1, n_blocks=48, q=0.9, curve=2.0):
    """Band-pass x with a centre that glides f0 -> f1 (exponential), by blending
    overlapping blocks (no zipper noise)."""
    n = len(x)
    blk = max(256, n // n_blocks)
    y = np.zeros(n)
    win = np.hanning(2 * blk)
    for s in range(0, n, blk):
        a = max(0, s - blk)
        seg = x[a: s + blk]
        if len(seg) < 32:
            continue
        p = min(1.0, s / max(1, n - 1)) ** curve
        fc = f0 * (f1 / f0) ** p
        seg = dsp.eq(seg, "bandpass", fc, SR, q=q)
        w = win[: len(seg)] if len(seg) == 2 * blk else np.hanning(len(seg))
        y[a: a + len(seg)] += seg * w
    return y


def _fade_edges(y, fi=0.003, fo=0.010):
    a, b = int(fi * SR), int(fo * SR)
    if a:
        y[:a] *= np.linspace(0, 1, a)[:, None] if y.ndim == 2 else np.linspace(0, 1, a)
    if b:
        y[-b:] *= np.linspace(1, 0, b)[:, None] if y.ndim == 2 else np.linspace(1, 0, b)
    return y


def _norm(st, level_db):
    st = st / (np.max(np.abs(st)) + 1e-9)
    return st * dsp.db_to_lin(level_db)


def _hall(x, rt60=2.4, wet_db=-8.0, seed=21, damping=3200.0):
    ir = dsp.room_ir(SR, rt60=rt60, predelay_ms=22.0, size=2.6, seed=seed, damping_hz=damping)
    pad = np.concatenate([x, np.zeros(int(rt60 * 1.2 * SR))])
    return dsp.convolve(pad, ir, wet_db=wet_db)


def riser(dur=3.0, level_db=-16.0, seed=31, tone=0.35):
    """Tension riser that ends exactly at `dur` (put the hit there): a noise band
    climbing 300 Hz -> 7 kHz, a low glide climbing two octaves with a tremolo
    that speeds up, crescendo like a held breath."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    p = t / dur
    env = p ** 2.4
    out = []
    for ch in range(2):
        nz = _sweep_band(dsp.pink_noise(n, seed + ch * 7), 300.0, 7000.0, q=1.1, curve=1.6)
        nz /= np.std(nz) + 1e-9
        f = 70.0 * 4.0 ** (p ** 1.7) * (1 + 0.004 * (ch * 2 - 1))
        ph = 2 * np.pi * np.cumsum(f) / SR
        saw = sum(np.sin(k * ph) / k for k in range(1, 7))
        trem_rate = 4.0 + 18.0 * p ** 2
        trem = 0.75 + 0.25 * np.sin(2 * np.pi * np.cumsum(trem_rate) / SR)
        tonal = dsp.eq(saw, "lowpass", 900.0 + 3000.0 * p[-1], SR) * trem
        tonal /= np.std(tonal) + 1e-9
        out.append((nz * (1 - tone) + tonal * tone) * env)
    st = _stereo(out[0], out[1], width=1.2)
    return _fade_edges(_norm(st, level_db), 0.05, 0.004)


def hit(level_db=-10.0, seed=41, tail=3.0, bright=0.5, metal=0.08):
    """Cinematic hit: sub drop + body thump + a short crack + a faint inharmonic
    'clang' + a big dark hall. Weight, not a trailer cliche."""
    d = 1.8
    n = int(d * SR)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    f = 38.0 + 62.0 * np.exp(-t / 0.09)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.55)
    body = dsp.eq(r.standard_normal(n), "lowpass", 380.0, SR) * np.exp(-t / 0.07) * 2.2
    crack = dsp.eq(r.standard_normal(n), "highpass", 1800.0, SR) * np.exp(-t / 0.018) * bright
    partials = [113.0, 187.0, 271.0, 389.0, 523.0, 797.0]
    clang = sum(np.sin(2 * np.pi * fp * t * (1 + r.uniform(-0.003, 0.003)) + r.uniform(0, 6)) * np.exp(-t / (0.18 + 0.05 * k))
                / (1 + k) for k, fp in enumerate(partials)) * metal
    y = sub * 1.0 + body * 0.35 + crack * 0.25 + clang
    y[: int(0.0015 * SR)] *= np.linspace(0, 1, int(0.0015 * SR))
    nt = int(n * 0.45)                                   # never truncate a ringing partial (click)
    y[-nt:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, nt))
    y = _hall(y, rt60=tail, wet_db=-9.0, seed=seed, damping=2600.0)
    yl = y
    yr = _hall(np.pad(y[:n], (0, 0)), rt60=tail, wet_db=-9.0, seed=seed + 1, damping=2600.0)[: len(yl)]
    yr = np.pad(yr, (0, len(yl) - len(yr)))
    st = _stereo(yl, 0.8 * yl + 0.2 * yr, width=1.1)
    return _fade_edges(_norm(st, level_db), 0.0, 0.4)


def boom(dur=2.6, level_db=-14.0, seed=51):
    """Low boom swell for a phrase change: soft 120 ms attack, felt not heard."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 34.0 + 22.0 * np.exp(-t / 0.4)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR)
    nz = dsp.eq(dsp.eq(dsp.brown_noise(n, seed), "lowpass", 160.0, SR), "lowpass", 160.0, SR)
    nz /= np.std(nz) + 1e-9
    env = (1 - np.exp(-t / 0.12)) * np.exp(-t / (dur * 0.33))
    y = (s + 0.35 * nz) * env
    y = _hall(y, rt60=2.0, wet_db=-12.0, seed=seed, damping=900.0)[: n + int(0.8 * SR)]
    return _fade_edges(_norm(_stereo(y), level_db), 0.0, 0.5)


def whoosh(dur=0.7, level_db=-18.0, seed=61, direction=1, bright=0.6, peak=0.62):
    """Air moving past the lens: a noise band that rises and falls with the swell,
    panning across (direction 1 = left to right)."""
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    env = np.where(t < peak, (t / peak) ** 2.2, ((1 - t) / (1 - peak)) ** 1.4)
    out = []
    for ch in range(2):
        x = dsp.pink_noise(n, seed + ch * 5)
        lo = _sweep_band(x, 350.0, 350.0 + 2600.0 * bright, q=0.8, curve=1.0)
        hi = dsp.eq(x, "highpass", 3500.0, SR) * bright * 0.25
        y = (lo / (np.std(lo) + 1e-9) + hi / (np.std(hi) + 1e-9) * 0.3) * env
        out.append(y)
    pan = np.clip(0.5 + 0.45 * direction * (t * 2 - 1), 0, 1)
    l = out[0] * np.sqrt(1 - pan)
    r_ = out[1] * np.sqrt(pan)
    st = np.stack([l, r_], 1)
    return _fade_edges(_norm(st, level_db), 0.004, 0.02)


def reverse_swell(dur=1.4, level_db=-18.0, seed=71):
    """A reversed cymbal-like decay sucked into the cut (put the cut at the end)."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = []
    for ch in range(2):
        x = dsp.pink_noise(n, seed + ch * 3)
        x = dsp.eq(x, "highpass", 900.0, SR) + 0.4 * dsp.eq(x, "bandpass", 5200.0, SR, q=0.7)
        y = x * np.exp(-t / (dur * 0.22))
        y = _hall(y, rt60=1.6, wet_db=-4.0, seed=seed + ch, damping=6000.0)[:n]
        out.append(y[::-1].copy())
    st = _stereo(out[0], out[1], width=1.3)
    return _fade_edges(_norm(st, level_db), 0.02, 0.006)


def glitch(dur=0.45, level_db=-20.0, seed=81):
    """Digital stutter: a few gated, bit-crushed slices and blips that repeat.
    Short and dry, for a hard picture glitch."""
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    y = np.zeros((n, 2))
    pos = 0
    while pos < n:
        ln = int(r.uniform(0.018, 0.06) * SR)
        kind = r.integers(0, 3)
        tt = np.arange(ln) / SR
        if kind == 0:
            src = r.standard_normal(ln)
            step = int(r.integers(6, 24))
            src = np.repeat(src[::step], step)[:ln]
            src = np.round(src * 4) / 4
        elif kind == 1:
            f = r.uniform(900.0, 3800.0)
            src = np.sign(np.sin(2 * np.pi * f * tt)) * 0.6
        else:
            src = np.zeros(ln)
        reps = int(r.integers(1, 4))
        for _ in range(reps):
            if pos >= n:
                break
            m = min(ln, n - pos)
            g = np.ones(m)
            rr = min(int(0.001 * SR), m // 2)
            if rr:
                g[:rr] = np.linspace(0, 1, rr); g[-rr:] = np.linspace(1, 0, rr)
            pan = r.uniform(0.2, 0.8)
            y[pos: pos + m, 0] += src[:m] * g * np.sqrt(1 - pan)
            y[pos: pos + m, 1] += src[:m] * g * np.sqrt(pan)
            pos += m
    y = np.stack([dsp.eq(y[:, c], "lowpass", 9000.0, SR) for c in range(2)], 1)
    return _fade_edges(_norm(y, level_db), 0.001, 0.01)


def shutter(level_db=-16.0, seed=91):
    """Mechanical camera shutter: mirror slap + two blade clicks, close-miked."""
    r = np.random.default_rng(seed)
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for at, gain, band in [(0.0, 1.0, 3800.0), (0.055, 0.8, 4600.0)]:
        a = int(at * SR)
        m = n - a
        tt = t[:m]
        click = dsp.eq(r.standard_normal(m), "bandpass", band, SR, q=1.2) * np.exp(-tt / 0.004)
        clack = dsp.eq(r.standard_normal(m), "bandpass", 900.0, SR, q=1.5) * np.exp(-tt / 0.012) * 0.6
        slap = np.sin(2 * np.pi * 180.0 * tt) * np.exp(-tt / 0.02) * 0.5
        y[a:] += (click + clack + slap) * gain
    y = dsp.convolve(y, dsp.room_ir(SR, rt60=0.3, size=0.6, seed=seed), wet_db=-16.0)
    return _fade_edges(_norm(_stereo(y), level_db), 0.0, 0.05)


def flash_pop(level_db=-17.0, seed=101):
    """Flash-bulb moment: a 0.25 s inhale of bright air into a pop and a short
    shimmer. Pair it with a white frame."""
    pre = reverse_swell(0.25, 0.0, seed)[:, 0]
    r = np.random.default_rng(seed)
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    pop = dsp.eq(r.standard_normal(n), "highpass", 2500.0, SR) * np.exp(-t / 0.03)
    body = np.sin(2 * np.pi * 120.0 * t) * np.exp(-t / 0.03) * 0.35
    shimmer = dsp.eq(r.standard_normal(n), "bandpass", 7000.0, SR, q=0.6) * np.exp(-t / 0.35) * 0.15
    y = np.concatenate([pre * 0.5, pop + body + shimmer])
    y = _hall(y, rt60=1.2, wet_db=-14.0, seed=seed, damping=7000.0)
    return _fade_edges(_norm(_stereo(y), level_db), 0.01, 0.2)


def text_hit(level_db=-18.0, seed=111):
    """For a big word landing on screen: a tight thump with a crisp edge."""
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    f = 55.0 + 85.0 * np.exp(-t / 0.03)
    th = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.09)
    edge = dsp.eq(r.standard_normal(n), "bandpass", 3200.0, SR, q=0.9) * np.exp(-t / 0.006) * 0.35
    y = th + edge
    y = dsp.convolve(y, dsp.room_ir(SR, rt60=0.6, size=1.4, seed=seed), wet_db=-14.0)
    return _fade_edges(_norm(_stereo(y), level_db), 0.0005, 0.08)


def tick(level_db=-24.0, seed=121):
    r = np.random.default_rng(seed)
    n = int(0.08 * SR)
    t = np.arange(n) / SR
    y = dsp.eq(r.standard_normal(n), "bandpass", 2600.0, SR, q=3.0) * np.exp(-t / 0.003)
    y += np.sin(2 * np.pi * 1400.0 * t) * np.exp(-t / 0.006) * 0.3
    return _fade_edges(_norm(_stereo(y), level_db), 0.0, 0.01)


def ticks(seconds, bpm=60.0, level_db=-24.0, seed=122, accel=0.0):
    """Clock ticks; accel > 0 speeds them up toward the end (time running out)."""
    n = int(seconds * SR)
    y = np.zeros((n, 2))
    tt, k = 0.0, 0
    while tt < seconds - 0.08:
        c = tick(level_db, seed + k)
        if k % 2:
            c = c * 0.8
        place(y, c, tt)
        rate = bpm * (1 + accel * tt / seconds)
        tt += 60.0 / rate
        k += 1
    return y


def sub_drop(dur=1.6, level_db=-14.0, seed=131):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 26.0 + 48.0 * np.exp(-t / (dur * 0.3))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 - np.exp(-t / 0.03)) * np.exp(-t / (dur * 0.45))
    return _fade_edges(_norm(_stereo(y), level_db), 0.0, 0.3)


def ring(dur=4.0, level_db=-38.0, freq=6400.0, seed=141):
    """Ear ring after a blow: a thin high tone that blooms and dies. Use rarely."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = (1 - np.exp(-t / 0.25)) * np.exp(-t / (dur * 0.35))
    y = np.sin(2 * np.pi * freq * t + 0.4 * np.sin(2 * np.pi * 0.7 * t)) * env
    return _fade_edges(_norm(_stereo(y), level_db), 0.05, 0.4)


def swish(dur=0.28, level_db=-26.0, seed=151, direction=1):
    """Small fast air for a label sliding in."""
    return whoosh(dur, level_db, seed, direction, bright=0.9, peak=0.45)


def click(level_db=-20.0, seed=161):
    """Mouse click: press and release transients ~70 ms apart, small plastic body."""
    r = np.random.default_rng(seed)
    n = int(0.16 * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for at, g, band in ((0.0, 1.0, 4200.0), (0.068 + r.uniform(-0.01, 0.01), 0.55, 5200.0)):
        a = int(at * SR)
        tt = t[: n - a]
        tr = dsp.eq(r.standard_normal(n - a), "bandpass", band, SR, q=1.4) * np.exp(-tt / 0.0016)
        body = np.sin(2 * np.pi * 1350.0 * tt) * np.exp(-tt / 0.004) * 0.45
        y[a:] += (tr + body) * g
    y = dsp.convolve(y, dsp.room_ir(SR, rt60=0.18, size=0.4, seed=seed), wet_db=-20.0)
    return _fade_edges(_norm(_stereo(y), level_db), 0.0, 0.02)


def key(level_db=-24.0, seed=171, space=False):
    """One keyboard key: click transient + short plastic 'thock'."""
    r = np.random.default_rng(seed)
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    f = r.uniform(380.0, 620.0) * (0.7 if space else 1.0)
    tr = dsp.eq(r.standard_normal(n), "bandpass", r.uniform(2800.0, 4200.0), SR, q=1.1) * np.exp(-t / 0.0022)
    thock = np.sin(2 * np.pi * f * t) * np.exp(-t / (0.018 if space else 0.010)) * 0.7
    bott = dsp.eq(r.standard_normal(n), "bandpass", 1100.0, SR, q=1.6) * np.exp(-t / 0.008) * 0.35
    y = tr + thock + bott
    return _fade_edges(_norm(_stereo(y), level_db), 0.0, 0.015)


def typing(text, cps=11.0, level_db=-24.0, seed=181):
    """Keystrokes for `text` at about cps characters a second, human-uneven."""
    r = np.random.default_rng(seed)
    times, tt = [], 0.0
    for ch in text:
        times.append((tt, ch == " "))
        tt += max(0.035, r.normal(1.0 / cps, 0.35 / cps))
    y = np.zeros((int((tt + 0.2) * SR), 2))
    for k, (at, sp) in enumerate(times):
        place(y, key(level_db + r.uniform(-3, 1.5), seed + 7 * k, sp), at)
    return y


def paper(dur=0.5, level_db=-22.0, seed=191):
    """Photo card flapping through air then settling: fluttered noise band."""
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    flutter = 0.55 + 0.45 * np.abs(np.sin(2 * np.pi * (14.0 + 10.0 * t / dur) * t + r.uniform(0, 6)))
    env = np.minimum(1.0, t / 0.05) * np.exp(-t / (dur * 0.5))
    out = []
    for ch in range(2):
        x = dsp.pink_noise(n, seed + ch)
        x = dsp.eq(x, "bandpass", 1800.0, SR, q=0.6) + 0.4 * dsp.eq(x, "highpass", 5000.0, SR)
        out.append(x / (np.std(x) + 1e-9) * env * flutter)
    return _fade_edges(_norm(_stereo(out[0], out[1], 0.6), level_db), 0.003, 0.05)


def pin(level_db=-24.0, seed=201):
    """Push-pin into a board: tiny tick + muffled thunk."""
    r = np.random.default_rng(seed)
    n = int(0.2 * SR)
    t = np.arange(n) / SR
    tk = dsp.eq(r.standard_normal(n), "bandpass", 3600.0, SR, q=2.0) * np.exp(-t / 0.002)
    th = np.sin(2 * np.pi * 210.0 * t) * np.exp(-t / 0.02) * 0.8
    y = dsp.convolve(tk + th, dsp.room_ir(SR, rt60=0.25, size=0.5, seed=seed), wet_db=-18.0)
    return _fade_edges(_norm(_stereo(y), level_db), 0.0, 0.03)


def pop(level_db=-22.0, seed=211, f0=900.0, f1=320.0):
    """UI pop for a badge or label appearing: quick falling sine blip."""
    n = int(0.18 * SR)
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / 0.02)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.035) * (1 - np.exp(-t / 0.002))
    y = dsp.convolve(y, dsp.room_ir(SR, rt60=0.3, size=0.5, seed=seed), wet_db=-16.0)
    return _fade_edges(_norm(_stereo(y), level_db), 0.0, 0.03)


def place(track, clip, at_s):
    """Mix `clip` (n,2) into `track` (N,2) at time at_s (in place)."""
    a = int(at_s * SR)
    if a >= len(track):
        return track
    b = min(len(track), a + len(clip))
    track[a:b] += clip[: b - a]
    return track


if __name__ == "__main__":
    import soundfile as sf
    out = os.path.join(os.path.dirname(__file__), "..", "work", "sfx_library")
    os.makedirs(out, exist_ok=True)
    lib = {
        "wind_cold": wind(20, 0.5),
        "sub_rumble": sub_rumble(20),
        "heartbeat_steady": heartbeat(15, 64, 64),
        "heartbeat_fading_stop": heartbeat(18, 64, 38, stop_at=15.5),
        "breath_in": breath("in"), "breath_out": breath("out"),
        "impact_chapter": impact(),
        "machine_hum": machine_hum(20),
    }
    for k, v in lib.items():
        sf.write(os.path.join(out, k + ".wav"), v.astype(np.float32), SR, subtype="PCM_24")
        print(k, v.shape, round(20 * np.log10(np.max(np.abs(v)) + 1e-9), 1), "dBFS peak")
