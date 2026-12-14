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
  "dry": [[61.2, 64.8]],                # dry lines: music out in 60 ms under one sentence, back over 0.4 s
  "music_ref_lufs": -20.0,              # every cue is level-matched to this first ("norm": false skips)
  "smother": [{"start": 131.5, "ramp": 2.0, "end": 141.0, "ramp_out": 3.0, "cutoff": 450}],
                                        # music + sfx + nat dull to a low-passed copy (the voice stays clear)
  "nat":   [{"file":"work/ch02/clean.wav","src_in":31.2,"at":40.0,"dur":3.1,"gain_db":0,
             "lead":0.3, "tail":0.0, "fade":0.015, "eq":"voice"}],
                                        # the footage's own sound, one piece per shot (partial reads, so
                                        # a two-hour file is never decoded whole); lead = J-cut
  "nat_duck_db": 6.0,                   # natural sound dips this much under the narration
  "roomtone": {"level_db": -60.0},      # a continuous synthesised bed: no silence is ever digitally dead
  "vo_fx": [{"type":"throw","t0":61.2,"t1":61.9,"delay":0.33,"fb":0.42,"wet_db":-9}],
                                        # echo + hall throw on the last word(s) of a key line
  "music_dips": [{"t":70.0,"depth_db":8,"release":0.9}],   # music gets out of the way of a big hit
  "sfx_duck_db": 3.0                    # effects step back a little under the narration
}
Music cues crossfade with equal-power curves by default ("power": false for raised cosine).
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


def read_part(path, t0, t1, sr=SR):
    """Read [t0, t1) seconds of a long WAV without decoding the rest (zeros outside the file)."""
    info = sf.info(path)
    if info.samplerate != sr:
        raise ValueError(f"{path}: {info.samplerate} Hz, expected {sr}")
    a, b = int(round(t0 * sr)), int(round(t1 * sr))
    x, _ = sf.read(path, start=max(0, a), stop=max(0, min(b, info.frames)), dtype="float64", always_2d=True)
    if x.shape[1] == 1:
        x = np.repeat(x, 2, 1)
    x = x[:, :2]
    pre = min(max(0, -a), b - a)
    post = max(0, (b - a) - pre - len(x))
    return np.pad(x, ((pre, post), (0, 0)))[: b - a]


def fade(x, fi, fo, sr=SR, power=False):
    """Raised-cosine fades; power=True gives equal-power curves (sin/cos), so two
    different pieces of music crossfading keep a constant loudness through the overlap."""
    n = len(x)
    if fi > 0:
        k = min(n, int(fi * sr))
        ph = np.linspace(0, 1, k)
        x[:k] *= (np.sin(0.5 * np.pi * ph) if power else 0.5 - 0.5 * np.cos(np.pi * ph))[:, None]
    if fo > 0:
        k = min(n, int(fo * sr))
        ph = np.linspace(0, 1, k)
        x[n - k:] *= (np.cos(0.5 * np.pi * ph) if power else 0.5 + 0.5 * np.cos(np.pi * ph))[:, None]
    return x


def feedback_echo(x, delay_s, fb, n_rep=7, sr=SR, pingpong=True):
    """Echoes of x (stereo): delayed copies at fb^k, alternating sides, each a little
    darker than the last. Returns only the echoes (no dry), length len(x) + n_rep*delay."""
    d = int(delay_s * sr)
    out = np.zeros((len(x) + d * n_rep + 1, 2))
    y = x.copy()
    for k in range(1, n_rep + 1):
        y = np.stack([dsp.eq(y[:, c], "lowpass", 5200.0 - 380.0 * k, sr, q=0.6) for c in range(2)], 1)
        g = fb ** k
        a = d * k
        if pingpong:
            side = (k % 2)
            out[a:a + len(y), side] += y[:, side] * g * 1.3
            out[a:a + len(y), 1 - side] += y[:, 1 - side] * g * 0.5
        else:
            out[a:a + len(y)] += y * g
    return out


def vo_throw(vo_bus, t0, t1, delay=0.33, fb=0.42, wet_db=-9.0, verb_db=-14.0, hp=320.0, lp=4800.0, sr=SR):
    """Echo-and-reverb throw on one phrase of the narration (the last word or two of a
    key line): a filtered copy repeats and dissolves into a dark hall after the voice stops."""
    a, b = int(t0 * sr), int(t1 * sr)
    seg = vo_bus[a:b].copy()
    seg = fade(seg, 0.01, 0.04)
    seg = np.stack([dsp.eq(dsp.eq(seg[:, c], "highpass", hp, sr, q=0.7), "lowpass", lp, sr, q=0.7)
                    for c in range(2)], 1)
    echoes = feedback_echo(seg, delay, fb) * dsp.db_to_lin(wet_db)
    ir = dsp.room_ir(sr, rt60=2.8, predelay_ms=30.0, size=2.8, seed=17, damping_hz=2600.0)
    from scipy import signal
    verb = np.stack([signal.fftconvolve(np.concatenate([seg[:, c], np.zeros(int(3.5 * sr))]), ir)[: len(seg) + int(3.5 * sr)]
                     for c in range(2)], 1)
    verb *= dsp.db_to_lin(verb_db) / (np.max(np.abs(verb)) + 1e-9) * (np.max(np.abs(seg)) + 1e-9)
    tail = np.zeros((max(len(echoes), len(verb)), 2))
    tail[:len(echoes)] += echoes
    tail[:len(verb)] += verb
    tail = fade(tail, 0.0, min(1.5, len(tail) / sr * 0.5))
    sfx.place(vo_bus, tail, t0)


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
    n = len(x)
    pk = np.empty(n)
    blk, pad = 10 * sr, 256        # oversample in 10 s blocks (overlapped), not the whole film at once
    for i in range(0, n, blk):
        a, b = max(0, i - pad), min(n, i + blk + pad)
        up = signal.resample_poly(x[a:b], 4, 1, axis=0)
        p = np.abs(up).max(1).reshape(-1, 4).max(1)
        m = min(blk, n - i)
        pk[i:i + m] = p[i - a:i - a + m]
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


def dry_gain(n, t0, t1, out_s=0.06, in_s=0.4, floor=0.0, sr=SR):
    """Gain curve for a dry line (research/04 E1): a raised-cosine drop over out_s at t0,
    the floor until t1, then a raised-cosine return over in_s. The voice bus is untouched."""
    g = np.ones(n)
    a, b = int(t0 * sr), int(t1 * sr)
    fo, fi = max(1, int(out_s * sr)), max(1, int(in_s * sr))
    seg = g[a:a + fo]
    seg[:] = np.minimum(seg, floor + (1 - floor) * 0.5 * (1 + np.cos(np.linspace(0, np.pi, len(seg)))))
    g[a + fo:b] = np.minimum(g[a + fo:b], floor)
    seg = g[b:b + fi]
    seg[:] = np.minimum(seg, floor + (1 - floor) * 0.5 * (1 - np.cos(np.linspace(0, np.pi, len(seg)))))
    return g


def render_mix(spec_path, out_wav, target_lufs=-14.0):
    with open(spec_path) as f:
        spec = json.load(f)
    N = int(spec["duration"] * SR) + SR
    vo_bus = np.zeros((N, 2)); mus_bus = np.zeros((N, 2)); fx_bus = np.zeros((N, 2)); nat_bus = np.zeros((N, 2))
    P = lambda p: p if os.path.isabs(p) else os.path.join(PROJ, p)  # noqa: E731

    for v in spec.get("vo", []):
        x = load_audio(P(v["file"])) * dsp.db_to_lin(v.get("gain_db", 0))
        sfx.place(vo_bus, x, v["at"])

    for th in spec.get("vo_fx", []):      # echo throws on key phrases (before ducking is computed)
        if th.get("type", "throw") == "throw":
            vo_throw(vo_bus, th["t0"], th["t1"], th.get("delay", 0.33), th.get("fb", 0.42), th.get("wet_db", -9.0),
                     th.get("verb_db", -14.0))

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
        x = fade(x, c.get("fade_in", 2.0), c.get("fade_out", 3.0), power=c.get("power", True))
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

    if spec.get("sfx_duck_db"):          # effects step back a little under the words
        e2 = vo_envelope(vo_bus, release=0.5)
        fx_bus *= dsp.db_to_lin(-spec["sfx_duck_db"] * e2)[:, None]

    for dp in spec.get("music_dips", []):  # the music ducks out of the way of a big hit, then swells back
        g = np.ones(N)
        i = int(dp["t"] * SR)
        at, rl = max(1, int(dp.get("attack", 0.012) * SR)), max(1, int(dp.get("release", 0.9) * SR))
        hold = int(dp.get("hold", 0.08) * SR)
        depth = dsp.db_to_lin(-dp.get("depth_db", 8.0))
        seg = np.concatenate([np.linspace(1, depth, at), np.full(hold, depth),
                              depth + (1 - depth) * (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, rl)))])
        a0 = max(0, i - at)
        b0 = min(N, a0 + len(seg))
        g[a0:b0] = np.minimum(g[a0:b0], seg[: b0 - a0])
        mus_bus *= g[:, None]

    for s_ in spec.get("nat", []):
        x = read_part(P(s_["file"]), s_["src_in"] - s_.get("lead", 0.0), s_["src_in"] + s_["dur"] + s_.get("tail", 0.0))
        if s_.get("eq") == "voice":   # hidden-camera speech: clear the mud, lift the consonants
            x = np.stack([dsp.eq(dsp.eq(dsp.eq(x[:, ch], "highpass", 110.0, SR, q=0.7), "peak", 2800.0, SR, q=0.9,
                                        gain_db=4.0), "lowpass", 9500.0, SR, q=0.7) for ch in range(2)], 1)
        fd = s_.get("fade", 0.015)
        x = fade(x * dsp.db_to_lin(s_.get("gain_db", 0)), max(fd, s_.get("lead", 0.0)), max(fd, s_.get("tail", 0.0)))
        sfx.place(nat_bus, x, s_["at"] - s_.get("lead", 0.0))
    nat_bus *= dsp.db_to_lin(-spec.get("nat_duck_db", 6.0) * env)[:, None]
    if spec.get("roomtone"):
        rt = dsp.room_tone(N / SR, level_db=spec["roomtone"].get("level_db", -60.0), seed=spec["roomtone"].get("seed", 3))
        rt2 = dsp.room_tone(N / SR, level_db=spec["roomtone"].get("level_db", -60.0), seed=spec["roomtone"].get("seed", 3) + 11)
        fx_bus += np.stack([rt[:N], rt2[:N]], 1)

    for a, b in spec.get("silence", []):  # hard mutes, with 40 ms ramps (no clicks)
        i, j = min(N, int(a * SR)), min(N, int(b * SR))
        r = int(0.04 * SR)
        g = np.ones(N)
        g[i:j] = 0
        g[max(0, i - r):i] = np.linspace(1, 0, i - max(0, i - r))
        g[j:j + r] = np.linspace(0, 1, min(r, N - j))
        mus_bus *= g[:, None]

    for d in spec.get("dry", []):  # dry lines: the music falls away, the voice carries on over room tone
        if isinstance(d, (list, tuple)):
            d = {"start": d[0], "end": d[1]}
        mus_bus *= dry_gain(N, d["start"], d["end"], d.get("out", 0.06), d.get("in", 0.4), d.get("floor", 0.0))[:, None]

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
        for bus in (mus_bus, fx_bus, nat_bus):
            low = np.stack([dsp.eq(dsp.eq(bus[:, ch], "lowpass", cut, SR, q=0.6), "lowpass", cut, SR, q=0.6)
                            for ch in range(2)], 1)
            bus[:] = bus * (1 - w[:, None]) + low * w[:, None]

    for name, bus in (("vo", vo_bus), ("music", mus_bus), ("sfx", fx_bus), ("nat", nat_bus)):
        if not np.isfinite(bus).all():
            raise ValueError(f"non-finite samples on the {name} bus")
    mix = vo_bus + mus_bus + fx_bus + nat_bus
    # glue: very gentle bus compression on the mono sum's level
    lvl = np.abs(mix).mean(1)
    comp_in = dsp.compress(lvl / (np.max(lvl) + 1e-9) * 0.5, SR, threshold_db=-18, ratio=1.6, attack_ms=30,
                           release_ms=300, knee_db=10)
    g = comp_in / np.maximum(lvl / (np.max(lvl) + 1e-9) * 0.5, 1e-9)
    g = np.clip(np.nan_to_num(g, nan=1.0), 0.5, 1.0)
    mix *= g[:, None]
    mix = mix[: int(spec["duration"] * SR)]
    if spec.get("end_fade"):                # a preview or an excerpt ends on a fade, never a cut
        mix = fade(mix, 0.0, spec["end_fade"])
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
    stems = {"vo": vo_bus, "music": mus_bus, "sfx": fx_bus, "nat": nat_bus}
    return {"lufs": round(final, 2), "peak_dbfs": round(20 * np.log10(np.abs(mix).max() + 1e-12), 2)}, stems


def mux(video, wav, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-shortest",
                    "-movflags", "+faststart", out], check=True)
    return out


if __name__ == "__main__":
    info, _ = render_mix(sys.argv[1], sys.argv[2])
    print(json.dumps(info))
