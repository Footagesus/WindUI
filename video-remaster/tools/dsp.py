"""Small, dependency-light DSP toolkit for the remaster (numpy/scipy only).

Everything here is classic signal processing: RBJ biquad EQ, an RMS compressor,
soft saturation, a synthetic small-room impulse response, room tone, loudness.
No machine learning is involved in any of these steps.
"""
from __future__ import annotations

import numpy as np
from scipy import signal

SR = 48000


# ----------------------------------------------------------------------------
# Biquads (Robert Bristow-Johnson cookbook)
# ----------------------------------------------------------------------------
def _biquad(b, a, x):
    b = np.asarray(b, dtype=np.float64) / a[0]
    a = np.asarray(a, dtype=np.float64) / a[0]
    return signal.lfilter(b, a, x)


def _coeffs(kind: str, f0: float, sr: int, q: float = 0.707, gain_db: float = 0.0):
    A = 10 ** (gain_db / 40)
    w0 = 2 * np.pi * f0 / sr
    cw, sw = np.cos(w0), np.sin(w0)
    alpha = sw / (2 * q)
    if kind == "lowpass":
        b = [(1 - cw) / 2, 1 - cw, (1 - cw) / 2]
        a = [1 + alpha, -2 * cw, 1 - alpha]
    elif kind == "highpass":
        b = [(1 + cw) / 2, -(1 + cw), (1 + cw) / 2]
        a = [1 + alpha, -2 * cw, 1 - alpha]
    elif kind == "bandpass":
        b = [alpha, 0, -alpha]
        a = [1 + alpha, -2 * cw, 1 - alpha]
    elif kind == "peak":
        b = [1 + alpha * A, -2 * cw, 1 - alpha * A]
        a = [1 + alpha / A, -2 * cw, 1 - alpha / A]
    elif kind == "lowshelf":
        sa = 2 * np.sqrt(A) * alpha
        b = [A * ((A + 1) - (A - 1) * cw + sa), 2 * A * ((A - 1) - (A + 1) * cw), A * ((A + 1) - (A - 1) * cw - sa)]
        a = [(A + 1) + (A - 1) * cw + sa, -2 * ((A - 1) + (A + 1) * cw), (A + 1) + (A - 1) * cw - sa]
    elif kind == "highshelf":
        sa = 2 * np.sqrt(A) * alpha
        b = [A * ((A + 1) + (A - 1) * cw + sa), -2 * A * ((A - 1) + (A + 1) * cw), A * ((A + 1) + (A - 1) * cw - sa)]
        a = [(A + 1) - (A - 1) * cw + sa, 2 * ((A - 1) - (A + 1) * cw), (A + 1) - (A - 1) * cw - sa]
    else:
        raise ValueError(kind)
    return b, a


def eq(x, kind, f0, sr=SR, q=0.707, gain_db=0.0):
    b, a = _coeffs(kind, f0, sr, q, gain_db)
    return _biquad(b, a, x)


# ----------------------------------------------------------------------------
# Dynamics / colour
# ----------------------------------------------------------------------------
def envelope(x, sr=SR, attack_ms=5.0, release_ms=120.0):
    """Peak-ish envelope follower with separate attack/release (vectorised-ish)."""
    ax = np.abs(x)
    a_att = np.exp(-1.0 / (sr * attack_ms / 1000))
    a_rel = np.exp(-1.0 / (sr * release_ms / 1000))
    env = np.empty_like(ax)
    e = 0.0
    for i, v in enumerate(ax):  # fine for voice-length signals
        coef = a_att if v > e else a_rel
        e = coef * e + (1 - coef) * v
        env[i] = e
    return env


def compress(x, sr=SR, threshold_db=-24.0, ratio=2.5, attack_ms=12.0, release_ms=140.0, knee_db=6.0, makeup_db=0.0):
    # RMS detector on a decimated signal for speed, then upsample the gain curve.
    hop = 48
    frames = len(x) // hop + 1
    pad = np.pad(x, (0, frames * hop - len(x)))
    rms = np.sqrt(np.mean(pad.reshape(frames, hop) ** 2, axis=1) + 1e-12)
    lvl = 20 * np.log10(rms + 1e-9)
    # soft-knee static curve
    over = lvl - threshold_db
    gr = np.where(over <= -knee_db / 2, 0.0,
                  np.where(over >= knee_db / 2, over * (1 - 1 / ratio),
                           (1 - 1 / ratio) * (over + knee_db / 2) ** 2 / (2 * knee_db)))
    # attack/release smoothing of gain reduction
    fr = sr / hop
    a_att = np.exp(-1.0 / (fr * attack_ms / 1000))
    a_rel = np.exp(-1.0 / (fr * release_ms / 1000))
    sm = np.empty_like(gr)
    g = 0.0
    for i, v in enumerate(gr):
        coef = a_att if v > g else a_rel
        g = coef * g + (1 - coef) * v
        sm[i] = g
    gain_db = -sm + makeup_db
    gain = 10 ** (np.interp(np.arange(len(x)) / hop, np.arange(frames), gain_db) / 20)
    return x * gain


def saturate(x, drive=1.4):
    """Gentle odd-harmonic tape-like saturation; level-preserving for small signals."""
    return np.tanh(drive * x) / np.tanh(drive)


# ----------------------------------------------------------------------------
# Space
# ----------------------------------------------------------------------------
def room_ir(sr=SR, rt60=0.34, predelay_ms=4.0, size=1.0, seed=7, damping_hz=4200.0):
    """Synthetic small-room impulse response: sparse early reflections + diffuse
    exponentially decaying tail whose brightness falls over time (air/wall absorption)."""
    rng = np.random.default_rng(seed)
    n = int(sr * rt60 * 1.6)
    ir = np.zeros(n)
    pd = int(sr * predelay_ms / 1000)
    ir[pd] = 1.0
    # early reflections (ms) scaled by room size
    for t_ms, g in [(6.9, 0.55), (9.7, 0.42), (13.1, 0.36), (17.8, 0.30), (23.3, 0.22), (29.6, 0.17), (37.1, 0.12)]:
        idx = pd + int(sr * t_ms * size / 1000)
        if idx < n:
            ir[idx] += g * (1 if rng.random() > 0.5 else -1)
    # diffuse tail
    t = np.arange(n) / sr
    decay = np.exp(-6.91 * t / rt60)
    tail = rng.standard_normal(n) * decay * 0.28
    tail[: pd + int(sr * 0.012)] = 0
    # time-varying darkening: blend a bright and a dark copy
    dark = eq(eq(tail, "lowpass", damping_hz * 0.45), "lowpass", damping_hz * 0.45)
    bright = eq(tail, "lowpass", damping_hz)
    w = np.clip(t / (rt60 * 0.6), 0, 1)
    tail = bright * (1 - w) + dark * w
    ir += tail
    ir = eq(ir, "highpass", 180.0)
    return ir / np.max(np.abs(ir))


def convolve(x, ir, wet_db=-17.0, dry=1.0):
    wet = signal.fftconvolve(x, ir)[: len(x)]
    wet *= 10 ** (wet_db / 20) / (np.sqrt(np.sum(ir ** 2)) + 1e-9)
    return dry * x + wet


# ----------------------------------------------------------------------------
# Noise beds
# ----------------------------------------------------------------------------
def pink_noise(n, seed=0):
    rng = np.random.default_rng(seed)
    X = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n)
    f[0] = f[1]
    X /= np.sqrt(f)
    y = np.fft.irfft(X, n)
    return y / (np.std(y) + 1e-12)


def brown_noise(n, seed=0):
    rng = np.random.default_rng(seed)
    y = np.cumsum(rng.standard_normal(n))
    y = signal.detrend(y)
    y = eq(y, "highpass", 18.0)
    return y / (np.std(y) + 1e-12)


def room_tone(seconds, sr=SR, level_db=-62.0, seed=3):
    """Quiet, slightly dark, slowly breathing room tone so silences are never digitally dead."""
    n = int(seconds * sr)
    p = pink_noise(n, seed)
    p = eq(p, "lowpass", 7000.0)
    p = eq(p, "highpass", 40.0)
    # very slow level drift (+/- 1 dB) like a real room / preamp
    t = np.arange(n) / sr
    drift = 10 ** ((0.6 * np.sin(2 * np.pi * 0.031 * t + 1.3) + 0.4 * np.sin(2 * np.pi * 0.077 * t)) / 20)
    p *= drift
    return p * 10 ** (level_db / 20)


# ----------------------------------------------------------------------------
# Utilities
# ----------------------------------------------------------------------------
def resample(x, sr_in, sr_out=SR):
    if sr_in == sr_out:
        return x
    g = np.gcd(sr_in, sr_out)
    return signal.resample_poly(x, sr_out // g, sr_in // g)


def db_to_lin(db):
    return 10 ** (db / 20)


def lufs(x, sr=SR):
    import pyloudnorm as pyln
    return pyln.Meter(sr).integrated_loudness(x)


def normalize_lufs(x, target=-18.0, sr=SR, peak_ceiling_db=-1.5):
    cur = lufs(x, sr)
    y = x * db_to_lin(target - cur)
    pk = np.max(np.abs(y))
    ceil = db_to_lin(peak_ceiling_db)
    if pk > ceil:  # simple safety limiter by gain (voice is already compressed)
        y *= ceil / pk
    return y


def trim_silence(x, sr, thresh_db=-50.0, keep_ms=25.0):
    env = np.abs(x)
    thr = db_to_lin(thresh_db) * np.max(env)
    idx = np.where(env > thr)[0]
    if len(idx) == 0:
        return x
    k = int(sr * keep_ms / 1000)
    a, b = max(0, idx[0] - k), min(len(x), idx[-1] + k)
    y = x[a:b].copy()
    fade = min(len(y) // 4, int(sr * 0.008))
    if fade > 1:
        y[:fade] *= np.linspace(0, 1, fade)
        y[-fade:] *= np.linspace(1, 0, fade)
    return y
