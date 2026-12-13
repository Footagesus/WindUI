"""Narrator: offline text-to-speech (Kokoro, Apache-2.0, runs locally on CPU)
plus a 'real recording' chain so the result plays like an old man recorded in a
quiet room rather than a clean synthetic voice.

Usage (test reel):  python3 narrator.py test
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(__file__))
import dsp  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(HERE, "models", "kokoro-v1.0.onnx")
VOICES = os.path.join(HERE, "models", "voices-v1.0.bin")

_kokoro = None


def kokoro():
    global _kokoro
    if _kokoro is None:
        from kokoro_onnx import Kokoro
        _kokoro = Kokoro(MODEL, VOICES)
    return _kokoro


@dataclass
class Voice:
    name: str
    mix: dict                    # kokoro voice -> weight (blended style vector)
    lang: str = "en-gb"
    speed: float = 0.82          # < 1 = slower, older
    semitones: float = 0.0       # formant-preserving pitch shift (rubberband)
    tremor: float = 0.0          # peak pitch deviation ratio (0.004 = 0.4 %)
    warmth_db: float = 2.5       # proximity low shelf
    air_cut_db: float = -2.5     # high shelf (older voices carry less 'air')
    room_wet_db: float = -19.0   # small room reverb level
    notes: str = ""

    def style(self):
        k = kokoro()
        acc = None
        tot = sum(self.mix.values())
        for v, w in self.mix.items():
            s = k.get_voice_style(v) * (w / tot)
            acc = s if acc is None else acc + s
        return acc.astype(np.float32)


# The user chose voice A (Dec 13). NARRATOR is what the film uses.
PRESETS = {
    "A": Voice("A", {"bm_george": 1.0}, "en-gb", 0.80, -0.6, 0.0,
               notes="British, measured, the classic quiet storyteller"),
    "B": Voice("B", {"bm_lewis": 1.0}, "en-gb", 0.82, -0.3, 0.0,
               notes="British, deeper and heavier"),
    "C": Voice("C", {"am_onyx": 0.5, "am_santa": 0.5}, "en-us", 0.80, -0.4, 0.0035,
               notes="American elder: deep voice blended with the model's elderly voice, faint age tremor"),
    "D": Voice("D", {"bm_george": 0.55, "am_santa": 0.30, "bm_lewis": 0.15}, "en-gb", 0.78, -0.6, 0.0035,
               notes="British elder: storyteller blended with the elderly voice, faint age tremor"),
}


# ----------------------------------------------------------------------------
def synth_line(text: str, v: Voice, style=None) -> np.ndarray:
    k = kokoro()
    style = v.style() if style is None else style
    y, sr = k.create(text, voice=style, speed=v.speed, lang=v.lang)
    y = dsp.trim_silence(np.asarray(y, dtype=np.float64), sr, thresh_db=-45, keep_ms=30)
    return dsp.resample(y, sr, dsp.SR)


def ffmpeg_af(x: np.ndarray, af: str, sr: int = dsp.SR) -> np.ndarray:
    with tempfile.TemporaryDirectory() as td:
        a, b = os.path.join(td, "a.wav"), os.path.join(td, "b.wav")
        sf.write(a, x.astype(np.float32), sr, subtype="FLOAT")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-af", af, "-ar", str(sr), "-c:a", "pcm_f32le", b],
                       check=True)
        y, _ = sf.read(b, dtype="float64")
    return y[:, 0] if y.ndim > 1 else y


def pitch_shift(x, semitones):
    if abs(semitones) < 1e-3:
        return x
    r = 2 ** (semitones / 12)
    return ffmpeg_af(x, f"rubberband=pitch={r:.5f}:formant=preserved:pitchq=quality:transients=smooth:window=long")


def tremor(x, depth, sr=dsp.SR, seed=11):
    """Irregular ~5 Hz pitch tremor via a fractionally-interpolated modulated delay.
    Peak pitch deviation ~= depth (e.g. 0.0035 = 0.35 %)."""
    if depth <= 0:
        return x
    rng = np.random.default_rng(seed)
    n = len(x)
    t = np.arange(n) / sr
    # two incommensurate sines + slow random wander of rate, like a real elderly tremor
    f1 = 5.1 + 0.4 * np.sin(2 * np.pi * 0.13 * t + rng.random() * 6)
    ph1 = 2 * np.pi * np.cumsum(f1) / sr
    mod = 0.75 * np.sin(ph1) + 0.25 * np.sin(2 * np.pi * 3.3 * t + rng.random() * 6)
    amp = depth / (2 * np.pi * 5.1)          # seconds; dD/dt peak ~= depth
    d = (amp * (1 + mod)) * sr + 2.0         # samples, always >= 2
    idx = np.arange(n) - d
    i0 = np.floor(idx).astype(int)
    frac = idx - i0
    i0 = np.clip(i0, 0, n - 1)
    i1 = np.clip(i0 + 1, 0, n - 1)
    y = x[i0] * (1 - frac) + x[i1] * frac
    # matching tiny amplitude tremor (+/- 0.35 dB)
    y *= 10 ** ((0.35 * mod) / 20)
    return y


def recording_chain(x, v: Voice, sr=dsp.SR):
    """Make it play like a real voice in a real, quiet room through a decent mic."""
    y = dsp.eq(x, "highpass", 68.0, sr, q=0.6)
    y = dsp.eq(y, "lowshelf", 145.0, sr, q=0.7, gain_db=v.warmth_db)     # proximity warmth
    y = dsp.eq(y, "peak", 420.0, sr, q=1.1, gain_db=-1.2)                # de-box
    y = dsp.eq(y, "peak", 2900.0, sr, q=0.9, gain_db=0.8)                # gentle articulation
    y = dsp.eq(y, "highshelf", 7200.0, sr, q=0.7, gain_db=v.air_cut_db)  # older, darker top
    y = dsp.eq(y, "lowpass", 15500.0, sr)
    y = y / (np.max(np.abs(y)) + 1e-9) * 0.5
    y = dsp.compress(y, sr, threshold_db=-22, ratio=2.6, attack_ms=10, release_ms=160, knee_db=8)
    y = dsp.saturate(y * 1.25, drive=1.35) / 1.25                        # faint analogue harmonics
    y = dsp.convolve(y, dsp.room_ir(sr, rt60=0.32, size=1.0), wet_db=v.room_wet_db)
    return y


def render(lines, v: Voice, sr=dsp.SR, lead=0.6, tail=1.2, rng_seed=5):
    """lines: list of (text, pause_after_seconds). Pauses get +/-6% human jitter.
    Returns (audio, timings) where timings lists start/end of every line."""
    rng = np.random.default_rng(rng_seed)
    style = v.style()
    parts, timings, t = [np.zeros(int(lead * sr))], [], lead
    for text, pause in lines:
        y = synth_line(text, v, style)
        timings.append({"text": text, "start": round(t, 3), "end": round(t + len(y) / sr, 3)})
        parts.append(y)
        t += len(y) / sr
        p = max(0.05, pause * (1 + rng.uniform(-0.06, 0.06)))
        parts.append(np.zeros(int(p * sr)))
        t += p
    parts.append(np.zeros(int(tail * sr)))
    x = np.concatenate(parts)
    x = pitch_shift(x, v.semitones)
    x = tremor(x, v.tremor, sr)
    x = recording_chain(x, v, sr)
    rt = dsp.room_tone(len(x) / sr + 1.0, sr, level_db=-60.0)[: len(x)]
    x = x + rt * (np.max(np.abs(x)) / 0.5)
    return x, timings


def f0_stats(x, sr=dsp.SR):
    import librosa
    y = librosa.resample(x.astype(np.float32), orig_sr=sr, target_sr=16000)
    f0, vflag, _ = librosa.pyin(y, fmin=55, fmax=300, sr=16000, frame_length=1024)
    f = f0[vflag & ~np.isnan(f0)]
    if len(f) < 10:
        return {}
    cents = 1200 * np.log2(f / np.median(f))
    jit = np.median(np.abs(np.diff(f)) / f[:-1]) * 100
    return {"f0_median_hz": round(float(np.median(f)), 1), "f0_range_semitones": round(float(np.ptp(np.percentile(cents, [5, 95])) / 100), 2),
            "frame_jitter_pct": round(float(jit), 3), "voiced_ratio": round(float(np.mean(vflag)), 2)}


TEST_LINES = [
    ("The chicks cuddled together, not knowing where fate would bring them.", 1.15),
    ("They crawled, and watched their siblings.", 0.75),
    ("Broken bones.", 0.5),
    ("Deformed bodies.", 0.65),
    ("Struggling to survive.", 1.9),
    ("By morning, there were fewer of them.", 0.2),
]


if __name__ == "__main__":
    out = os.path.join(HERE, "..", "work", "voice_tests")
    os.makedirs(out, exist_ok=True)
    report = {}
    for key, v in PRESETS.items():
        x, tim = render(TEST_LINES, v)
        x = dsp.normalize_lufs(x, -16.0)
        p = os.path.join(out, f"voice_{key}.wav")
        sf.write(p, x.astype(np.float32), dsp.SR, subtype="PCM_24")
        st = f0_stats(x)
        words = sum(len(t.split()) for t, _ in TEST_LINES)
        speech_s = sum(d["end"] - d["start"] for d in tim)
        report[key] = {"notes": v.notes, "duration_s": round(len(x) / dsp.SR, 2),
                       "words_per_min_while_speaking": round(words / speech_s * 60, 1), **st, "timings": tim}
        print(key, json.dumps({k: val for k, val in report[key].items() if k != "timings"}))
    with open(os.path.join(out, "report.json"), "w") as f:
        json.dump(report, f, indent=2)


NARRATOR = PRESETS["A"]
