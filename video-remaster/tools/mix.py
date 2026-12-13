"""Audio mix: narration + the user's diedlonely music cues + synthesized sound design.

mix spec (JSON)
{
  "duration": 812.4,
  "vo":    [{"file":"work/vo/vo_full.wav","at":0.0,"gain_db":0}],
  "music": [{"file":"music/music_bipolar.opus","src_in":12.0,"at":30.0,"dur":95.0,
             "fade_in":4.0,"fade_out":6.0,"gain_db":-3, "duck_db":10}],
  "sfx":   [{"gen":"wind","args":{"seconds":40,"intensity":0.4},"at":0,"gain_db":-4},
            {"gen":"impact","at":118.2},{"file":"work/sfx_library/x.wav","at":5}],
  "silence": [[402.0, 405.5]],         # hard music mute windows (the moment of death)
  "music_ref_lufs": -20.0,              # every cue is level-matched to this first ("norm": false skips)
  "smother": [{"start": 131.5, "ramp": 2.0, "end": 141.0, "ramp_out": 3.0, "cutoff": 450}]
}                                       # music + sfx dull to a low-passed copy (the voice stays clear)
Ducking: music gain follows the narration envelope (sidechain-style, smooth),
plus a small presence dip (2-4 kHz) in the music while the voice speaks.
Master: sum -> gentle glue compression -> true-peak limiter -> -14 LUFS.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(__file__))
import dsp  # noqa: E402
import sfx  # noqa: E402

SR = dsp.SR
PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def load_audio(path, sr=SR):
    """Decode anything ffmpeg can read to float stereo at sr."""
    with tempfile.TemporaryDirectory() as td:
        out = os.path.join(td, "a.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ac", "2", "-ar", str(sr),
                        "-c:a", "pcm_f32le", out], check=True)
        x, _ = sf.read(out, dtype="float64")
    return x if x.ndim == 2 else np.stack([x, x], 1)


def fade(x, fi, fo, sr=SR):
    n = len(x)
    if fi > 0:
        k = min(n, int(fi * sr)); x[:k] *= (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, k)))[:, None]
    if fo > 0:
        k = min(n, int(fo * sr)); x[n - k:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, k)))[:, None]
    return x


def vo_envelope(vo, sr=SR, attack=0.18, release=0.85, floor_db=-48.0):
    """0..1 'voice is speaking' control signal, smoothed so ducking breathes."""
    m = np.abs(vo).mean(1)
    hop = 480
    n = len(m) // hop + 1
    pad = np.pad(m, (0, n * hop - len(m)))
    rms = np.sqrt(np.mean(pad.reshape(n, hop) ** 2, 1) + 1e-12)
    db = 20 * np.log10(rms + 1e-9)
    on = np.clip((db - floor_db) / 12.0, 0, 1)
    fr = sr / hop
    a_a, a_r = np.exp(-1 / (fr * attack)), np.exp(-1 / (fr * release))
    out = np.empty_like(on); e = 0.0
    for i, v in enumerate(on):
        c = a_a if v > e else a_r
        e = c * e + (1 - c) * v
        out[i] = e
    return np.interp(np.arange(len(m)) / hop, np.arange(n), out)


def true_peak_limit(x, ceiling_db=-1.0, sr=SR, release=0.08):
    """4x-oversampled peak detection with look-ahead gain smoothing."""
    from scipy import signal
    up = signal.resample_poly(x, 4, 1, axis=0)
    pk = np.abs(up).max(1).reshape(-1, 4).max(1)[: len(x)]
    ceil = dsp.db_to_lin(ceiling_db)
    need = np.minimum(1.0, ceil / np.maximum(pk, 1e-9))
    la = int(0.005 * sr)  # 5 ms look-ahead: minimum over the window ahead
    from scipy.ndimage import minimum_filter1d
    g = minimum_filter1d(need, size=2 * la + 1, origin=0)
    a_r = np.exp(-1 / (sr * release))
    out = np.empty_like(g); e = 1.0
    for i, v in enumerate(g):
        e = v if v < e else a_r * e + (1 - a_r) * v
        out[i] = e
    return x * out[:, None]


def render_mix(spec_path, out_wav, target_lufs=-14.0):
    with open(spec_path) as f:
        spec = json.load(f)
    N = int(spec["duration"] * SR) + SR
    vo_bus = np.zeros((N, 2)); mus_bus = np.zeros((N, 2)); fx_bus = np.zeros((N, 2))
    P = lambda p: p if os.path.isabs(p) else os.path.join(PROJ, p)  # noqa: E731

    for v in spec.get("vo", []):
        x = load_audio(P(v["file"])) * dsp.db_to_lin(v.get("gain_db", 0))
        sfx.place(vo_bus, x, v["at"])

    import pyloudnorm as pyln
    meter = pyln.Meter(SR)
    ref = spec.get("music_ref_lufs", -20.0)
    env = vo_envelope(vo_bus)
    for c in spec.get("music", []):
        full = load_audio(P(c["file"]))
        a = int(c.get("src_in", 0) * SR)
        b = a + int(c["dur"] * SR) if "dur" in c else len(full)
        x = full[a:b].copy()
        if ref is not None and c.get("norm", True):
            # level-match on the track's own body (the whole file), so a cue taken
            # from a quiet intro stays quiet relative to its loud plateau
            body = meter.integrated_loudness(full)
            if np.isfinite(body):
                x *= dsp.db_to_lin(ref - body)
        x = fade(x, c.get("fade_in", 2.0), c.get("fade_out", 3.0))
        x *= dsp.db_to_lin(c.get("gain_db", 0))
        at = int(c["at"] * SR)
        seg_env = env[at: at + len(x)]
        if len(seg_env) < len(x):
            seg_env = np.pad(seg_env, (0, len(x) - len(seg_env)))
        duck = dsp.db_to_lin(-c.get("duck_db", 10.0) * seg_env)
        # presence pocket for the voice: blend toward a 3 kHz-dipped copy while speaking
        dipped = np.stack([dsp.eq(x[:, ch], "peak", 3000.0, SR, q=0.8, gain_db=-4.0) for ch in range(2)], 1)
        x = x * (1 - seg_env[:, None]) + dipped * seg_env[:, None]
        sfx.place(mus_bus, x * duck[:, None], c["at"])

    for s in spec.get("sfx", []):
        if "gen" in s:
            fn = getattr(sfx, s["gen"])
            x = fn(**s.get("args", {}))
        else:
            x = load_audio(P(s["file"]))
        x = fade(x * dsp.db_to_lin(s.get("gain_db", 0)), s.get("fade_in", 0), s.get("fade_out", 0))
        sfx.place(fx_bus, x, s["at"])

    for a, b in spec.get("silence", []):  # hard mutes, with 40 ms ramps (no clicks)
        i, j = int(a * SR), int(b * SR)
        r = int(0.04 * SR)
        g = np.ones(N)
        g[i:j] = 0
        g[max(0, i - r):i] = np.linspace(1, 0, i - max(0, i - r))
        g[j:j + r] = np.linspace(0, 1, min(r, N - j))
        mus_bus *= g[:, None]

    for sm in spec.get("smother", []):  # hearing fades with sight: music + sfx only
        cut = sm.get("cutoff", 450.0)
        w = np.zeros(N)
        i = int(sm["start"] * SR)
        r = max(1, int(sm.get("ramp", 1.5) * SR))
        j = int(sm["end"] * SR) if sm.get("end") is not None else N
        ro = max(1, int(sm.get("ramp_out", 2.0) * SR))
        w[i:j] = 1.0
        w[i:min(N, i + r)] = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, min(N, i + r) - i))
        if j < N:
            k = min(N, j + ro)
            w[j:k] = 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, k - j))
        for bus in (mus_bus, fx_bus):
            low = np.stack([dsp.eq(dsp.eq(bus[:, ch], "lowpass", cut, SR, q=0.6), "lowpass", cut, SR, q=0.6)
                            for ch in range(2)], 1)
            bus[:] = bus * (1 - w[:, None]) + low * w[:, None]

    for name, bus in (("vo", vo_bus), ("music", mus_bus), ("sfx", fx_bus)):
        if not np.isfinite(bus).all():
            raise ValueError(f"non-finite samples on the {name} bus")
    mix = vo_bus + mus_bus + fx_bus
    # glue: very gentle bus compression on the mono sum's level
    lvl = np.abs(mix).mean(1)
    comp_in = dsp.compress(lvl / (np.max(lvl) + 1e-9) * 0.5, SR, threshold_db=-18, ratio=1.6, attack_ms=30,
                           release_ms=300, knee_db=10)
    g = comp_in / np.maximum(lvl / (np.max(lvl) + 1e-9) * 0.5, 1e-9)
    g = np.clip(np.nan_to_num(g, nan=1.0), 0.5, 1.0)
    mix *= g[:, None]
    mix = mix[: int(spec["duration"] * SR)]
    # loudness to target, then true-peak ceiling
    pre = mix.copy()
    gain_db = target_lufs - meter.integrated_loudness(pre)
    for _ in range(4):  # normalise -> limit -> re-measure, until within 0.1 LU
        mix = true_peak_limit(pre * dsp.db_to_lin(gain_db), -1.0)
        final = meter.integrated_loudness(mix)
        if abs(final - target_lufs) < 0.1:
            break
        gain_db += target_lufs - final
    sf.write(out_wav, mix.astype(np.float32), SR, subtype="PCM_24")
    stems = {"vo": vo_bus, "music": mus_bus, "sfx": fx_bus}
    return {"lufs": round(final, 2), "peak_dbfs": round(20 * np.log10(np.abs(mix).max() + 1e-12), 2)}, stems


def mux(video, wav, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-shortest",
                    "-movflags", "+faststart", out], check=True)
    return out


if __name__ == "__main__":
    info, _ = render_mix(sys.argv[1], sys.argv[2])
    print(json.dumps(info))
