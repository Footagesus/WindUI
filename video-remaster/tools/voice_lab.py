"""Voice lab: natural-speed Kokoro candidates + reference clips for Chatterbox,
and one shared light finishing chain so every candidate is judged the same way.

  python3 tools/voice_lab.py kokoro OUT_DIR        -> k_*.wav (finished) + ref_*.wav (raw, for Chatterbox)
  python3 tools/voice_lab.py finish IN.wav OUT.wav -> light finishing of any raw take

Lessons from the first narrator (user: "sounds funny, not human"): 0.80x speed,
a -0.6 semitone shift and a synthetic tremor all pushed it into uncanny
territory. Here: natural speed, no pitch shift, no tremor, light processing.
"""
from __future__ import annotations

import os
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(__file__))
import dsp  # noqa: E402
import narrator as N  # noqa: E402

LINES = [
    ("The chicks are huddled together, not knowing where fate will bring them.", 1.0),
    ("The males will never lay an egg. So they are waste.", 0.9),
    ("They struggle to grasp onto life, holding out for a better future for themselves.", 0.7),
    ("A future that isn't coming.", 0.0),
]
REF_TEXT = ("For a hen that lays eggs, life starts in a machine. The eggs hatch in rows of incubators, "
            "thousands at a time. On the first day, the chicks are tipped onto a belt.")

CANDIDATES = {
    "k_george": N.Voice("k_george", {"bm_george": 1.0}, "en-gb", 0.95),
    "k_lewis": N.Voice("k_lewis", {"bm_lewis": 1.0}, "en-gb", 0.95),
    "k_daniel": N.Voice("k_daniel", {"bm_daniel": 1.0}, "en-gb", 0.95),
    "k_onyx": N.Voice("k_onyx", {"am_onyx": 1.0}, "en-us", 0.95),
    "k_elder": N.Voice("k_elder", {"bm_george": 0.6, "am_santa": 0.4}, "en-gb", 0.93),
}
REFS = {"ref_george": CANDIDATES["k_george"], "ref_elder": CANDIDATES["k_elder"]}


def finish(x: np.ndarray, sr: int = dsp.SR) -> np.ndarray:
    """Light, honest finishing: clean low end, a touch of warmth, gentle
    levelling, a barely-there room. No pitch shift, no tremor, no saturation."""
    y = dsp.eq(x, "highpass", 70.0, sr, q=0.6)
    y = dsp.eq(y, "lowshelf", 150.0, sr, q=0.7, gain_db=1.5)
    y = dsp.eq(y, "peak", 380.0, sr, q=1.0, gain_db=-1.0)
    y = dsp.eq(y, "highshelf", 9000.0, sr, q=0.7, gain_db=-1.0)
    y = y / (np.max(np.abs(y)) + 1e-9) * 0.5
    y = dsp.compress(y, sr, threshold_db=-20, ratio=2.0, attack_ms=12, release_ms=180, knee_db=8)
    y = dsp.convolve(y, dsp.room_ir(sr, rt60=0.25, size=0.8), wet_db=-27.0)
    return dsp.normalize_lufs(y, -16.0)


def kokoro_take(v: N.Voice, lines) -> np.ndarray:
    style = v.style()
    parts = []
    for text, pause in lines:
        parts.append(N.synth_line(text, v, style))
        parts.append(np.zeros(int(pause * dsp.SR)))
    return np.concatenate(parts)


def main():
    cmd = sys.argv[1]
    if cmd == "kokoro":
        out = sys.argv[2]
        os.makedirs(out, exist_ok=True)
        for key, v in CANDIDATES.items():
            x = finish(kokoro_take(v, LINES))
            sf.write(os.path.join(out, f"{key}.wav"), x.astype(np.float32), dsp.SR, subtype="PCM_24")
            print(key, round(len(x) / dsp.SR, 2), "s")
        for key, v in REFS.items():
            x = kokoro_take(v, [(REF_TEXT, 0.0)])
            x = x / (np.max(np.abs(x)) + 1e-9) * 0.7
            sf.write(os.path.join(out, f"{key}.wav"), x.astype(np.float32), dsp.SR, subtype="PCM_16")
            print(key, round(len(x) / dsp.SR, 2), "s")
    elif cmd == "finish":
        x, sr = sf.read(sys.argv[2], dtype="float64")
        if x.ndim > 1:
            x = x.mean(axis=1)
        if sr != dsp.SR:
            x = dsp.resample(x, sr, dsp.SR)
        x = finish(dsp.trim_silence(x, dsp.SR, thresh_db=-50, keep_ms=150))
        sf.write(sys.argv[3], x.astype(np.float32), dsp.SR, subtype="PCM_24")


if __name__ == "__main__":
    main()
