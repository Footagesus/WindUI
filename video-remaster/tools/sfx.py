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
