"""Measure the music so each track gets its job by evidence, not by its title.

    python3 tools/music_analysis.py music/*.m4a

Per track: loudness (EBU R128), brightness (spectral centroid), texture vs tone
(spectral flatness), low-end share, stereo width, onset density and tempo, key
(chroma + Krumhansl profiles), the energy curve, and quiet points where a cut or a
fade can land cleanly. Writes work/music_analysis.json and
process/16_music_analysis.png.
"""
import json
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
SR = 22050
N_FFT = 2048
HOP = 512

KEYS = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
MAJ = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MIN = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])


def decode(path, sr=SR):
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(sr), "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2)


def r128(path):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    s = out[out.rfind("Summary:"):]
    g = lambda k: float(re.search(k + r":\s+(-?[\d.]+)", s).group(1))
    return {"lufs": g("I"), "lra": g("LRA"), "true_peak_dbfs": g("Peak")}


def stft_mag(x):
    win = np.hanning(N_FFT).astype(np.float32)
    n = 1 + (len(x) - N_FFT) // HOP
    idx = np.arange(N_FFT)[None, :] + HOP * np.arange(n)[:, None]
    return np.abs(np.fft.rfft(x[idx] * win, axis=1)).astype(np.float32)


def tempo(onset, fps):
    o = onset - onset.mean()
    ac = np.correlate(o, o, mode="full")[len(o) - 1:]
    lags = np.arange(len(ac))
    bpm = 60.0 * fps / np.maximum(lags, 1)
    ok = (bpm >= 55) & (bpm <= 180)
    # mild preference for 70-140 bpm (avoid octave errors)
    w = np.exp(-0.5 * (np.log2(np.maximum(bpm, 1) / 100.0) / 0.9) ** 2)
    score = ac * w
    best = lags[ok][np.argmax(score[ok])]
    strength = float(ac[best] / (ac[0] + 1e-9))
    return float(60.0 * fps / best), strength


def key_of(mag, freqs):
    pc = np.zeros(12)
    sel = (freqs > 55) & (freqs < 2000)
    midi = 69 + 12 * np.log2(freqs[sel] / 440.0)
    cls = np.mod(np.round(midi), 12).astype(int)
    energy = (mag[:, sel] ** 2).sum(0)
    np.add.at(pc, cls, energy)
    pc = pc / (pc.sum() + 1e-12)
    best = (-2, "", "")
    for i in range(12):
        for prof, mode in ((MAJ, "major"), (MIN, "minor")):
            r = np.corrcoef(pc, np.roll(prof, i))[0, 1]
            if r > best[0]:
                best = (r, KEYS[i], mode)
    return f"{best[1]} {best[2]}", float(best[0]), pc.tolist()


def analyse(path):
    st = decode(path)
    mono = st.mean(1)
    mag = stft_mag(mono)
    freqs = np.fft.rfftfreq(N_FFT, 1 / SR)
    fps = SR / HOP
    power = mag ** 2 + 1e-12
    rms_db = 10 * np.log10(power.mean(1))
    centroid = (power * freqs).sum(1) / power.sum(1)
    flat = np.exp(np.log(power).mean(1)) / power.mean(1)
    low = power[:, freqs < 150].sum(1) / power.sum(1)
    high = power[:, freqs > 4000].sum(1) / power.sum(1)
    flux = np.maximum(0, np.diff(np.log(power[:, freqs < 8000] + 1e-9), axis=0)).mean(1)
    flux = np.concatenate([[0], flux])
    bpm, beat_strength = tempo(flux[: int(fps * 90)], fps)
    k, k_r, chroma = key_of(mag, freqs)

    # stereo width: side/mid energy
    mid, side = st.mean(1), (st[:, 0] - st[:, 1]) / 2
    width = float(np.sqrt((side ** 2).mean() / ((mid ** 2).mean() + 1e-12)))

    # energy curve, 1 value per second (loudness-like), and onsets per second
    sec = int(fps)
    nsec = len(rms_db) // sec
    curve = [float(10 * np.log10(np.mean(10 ** (rms_db[i * sec:(i + 1) * sec] / 10)))) for i in range(nsec)]
    thr = np.median(flux) + 2.0 * flux.std()
    peaks = (flux[1:-1] > thr) & (flux[1:-1] > flux[:-2]) & (flux[1:-1] >= flux[2:])
    onset_rate = float(peaks.sum() / (len(flux) / fps))

    # quiet points: local minima of the 2 s smoothed curve, at least 4 dB below the median
    c = np.array(curve)
    sm = np.convolve(c, np.ones(3) / 3, mode="same")
    med = float(np.median(c))
    quiet = [i for i in range(2, len(sm) - 2) if sm[i] <= sm[i - 1] and sm[i] <= sm[i + 1] and sm[i] < med - 4]

    # sections by energy: split where the 4 s smoothed curve changes by > 4 dB
    sm4 = np.convolve(c, np.ones(4) / 4, mode="same")
    edges = [0] + [i for i in range(4, len(sm4) - 4) if abs(sm4[i + 2] - sm4[i - 2]) > 4.0] + [len(sm4)]
    sections = []
    for a, b in zip(edges[:-1], edges[1:]):
        if b - a >= 4:
            sections.append({"start": a, "end": b, "level_db": round(float(np.mean(c[a:b])), 1)})

    third = len(c) // 3
    arc = [round(float(np.mean(c[i * third:(i + 1) * third])), 1) for i in range(3)]
    return {
        "file": os.path.relpath(path, PROJ),
        "duration_s": round(len(mono) / SR, 2),
        **r128(path),
        "centroid_hz_median": round(float(np.median(centroid)), 0),
        "flatness_median": round(float(np.median(flat)), 4),
        "low_share": round(float(np.median(low)), 3),
        "high_share": round(float(np.median(high)), 4),
        "stereo_width": round(width, 3),
        "onsets_per_s": round(onset_rate, 2),
        "tempo_bpm": round(bpm, 1),
        "beat_strength": round(beat_strength, 3),
        "key": k, "key_confidence": round(k_r, 3),
        "energy_arc_db_thirds": arc,
        "dynamic_spread_db": round(float(np.percentile(c, 95) - np.percentile(c, 10)), 1),
        "quiet_points_s": quiet,
        "sections": sections,
        "_curve": curve,
        "_centroid_curve": [float(np.median(centroid[i * sec:(i + 1) * sec])) for i in range(nsec)],
    }


def plot(results, out_png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    for f in ("Inter-Regular.ttf", "Inter-Medium.ttf"):
        font_manager.fontManager.addfont(os.path.join(HERE, "fonts", f))
    plt.rcParams["font.family"] = "Inter"
    n = len(results)
    fig, axes = plt.subplots(n, 1, figsize=(14, 2.3 * n), facecolor="#101010")
    for ax, r in zip(np.atleast_1d(axes), results):
        c = np.array(r["_curve"])
        t = np.arange(len(c))
        ax.set_facecolor("#101010")
        ax.fill_between(t, c.min() - 3, c, color="#c9c1b4", alpha=0.85, lw=0)
        for q in r["quiet_points_s"]:
            ax.axvline(q, color="#e0604a", lw=1.0, alpha=0.9)
        name = os.path.basename(r["file"]).replace("music_", "").rsplit(".", 1)[0].replace("_", " ")
        ax.set_title(f"{name}   ·   {r['duration_s']:.0f} s   ·   {r['lufs']:.1f} LUFS   ·   {r['key']}   ·   "
                     f"~{r['tempo_bpm']:.0f} bpm   ·   brightness {r['centroid_hz_median']:.0f} Hz",
                     color="#e8e2d6", loc="left", fontsize=12)
        ax.set_xlim(0, 185)
        ax.tick_params(colors="#8a8a8a", labelsize=9)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.set_ylabel("dB", color="#8a8a8a")
    fig.text(0.01, 0.002, "grey: energy per second      red: quiet points where a cut or fade lands cleanly      x axis: seconds",
             color="#8a8a8a", fontsize=10)
    fig.tight_layout(rect=(0, 0.015, 1, 1))
    fig.savefig(out_png, dpi=110, facecolor=fig.get_facecolor())


def main(paths):
    results = [analyse(p) for p in paths]
    os.makedirs(os.path.join(PROJ, "work"), exist_ok=True)
    plot(results, os.path.join(PROJ, "process", "16_music_analysis.png"))
    slim = [{k: v for k, v in r.items() if not k.startswith("_")} for r in results]
    json.dump(slim, open(os.path.join(PROJ, "work", "music_analysis.json"), "w"), indent=1)
    for r in slim:
        print(json.dumps({k: r[k] for k in ("file", "duration_s", "lufs", "lra", "centroid_hz_median",
                                             "flatness_median", "low_share", "stereo_width", "onsets_per_s",
                                             "tempo_bpm", "beat_strength", "key", "key_confidence",
                                             "energy_arc_db_thirds", "dynamic_spread_db")}))
        print("   quiet:", r["quiet_points_s"], " sections:", [(s["start"], s["end"], s["level_db"]) for s in r["sections"]])


if __name__ == "__main__":
    main(sys.argv[1:])
