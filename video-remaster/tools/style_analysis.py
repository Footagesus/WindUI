"""Measure how a video is EDITED (not graded): cuts, dissolves, dips to black, flash
frames, shot lengths, camera motion per shot (static / push / pull / pan / shake),
brightness, and how the sound lines up with the cuts.

    python3 -I tools/style_analysis.py <video> [name]

(-I because analysed videos are untrusted downloads.) Writes work/style_analysis/<name>/
analysis.json, timeline.png and contact_XX.jpg (one frame per shot, labelled with its
length). Everything lands under work/ (gitignored): frames of other people's videos
never go into the public repository.
"""
import json
import math
import os
import subprocess
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
AW, AH = 256, 144          # analysis size
SEG_SS, SEG_T = 0.0, None  # optional segment of a long film (--ss=, --t=); reported times stay relative, labels absolute


def in_args(path):
    a = ["-skip_loop_filter", "all"]  # faster decode; invisible at 256x144
    if SEG_SS:
        a += ["-ss", str(SEG_SS)]
    a += ["-i", path]
    if SEG_T:
        a += ["-t", str(SEG_T)]
    return a
TW, TH = 192, 108          # contact-sheet thumbnail size
THUMB_STEP_S = 0.25


def fmt_t(t):
    return f"{t:6.1f}s" if not SEG_SS else f"{int(t // 60)}:{t % 60:04.1f}"


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=r_frame_rate,width,height:format=duration", "-of", "json", path],
                         capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    n, dd = d["streams"][0]["r_frame_rate"].split("/")
    return float(n) / float(dd), float(d["format"]["duration"]), d["streams"][0]["width"], d["streams"][0]["height"]


def hsv_hist(rgb):
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    h = cv2.calcHist([hsv], [0, 1, 2], None, [12, 4, 4], [0, 180, 0, 256, 0, 256]).ravel()
    return h / (h.sum() + 1e-9)


def motion(prev_g, g):
    """Global similarity transform prev -> current: (scale, rot_deg, tx, ty, ok)."""
    pts = cv2.goodFeaturesToTrack(prev_g, maxCorners=160, qualityLevel=0.01, minDistance=6)
    if pts is None or len(pts) < 12:
        return 1.0, 0.0, 0.0, 0.0, False
    nxt, st, _ = cv2.calcOpticalFlowPyrLK(prev_g, g, pts, None, winSize=(15, 15), maxLevel=2)
    good = st.ravel() == 1
    if good.sum() < 10:
        return 1.0, 0.0, 0.0, 0.0, False
    M, inl = cv2.estimateAffinePartial2D(pts[good], nxt[good], method=cv2.RANSAC, ransacReprojThreshold=1.5)
    if M is None or inl is None or inl.sum() < 8:
        return 1.0, 0.0, 0.0, 0.0, False
    s = math.hypot(M[0, 0], M[1, 0])
    rot = math.degrees(math.atan2(M[1, 0], M[0, 0]))
    # translation of the frame centre, in fractions of the frame width
    cx, cy = AW / 2, AH / 2
    tx = (M[0, 0] * cx + M[0, 1] * cy + M[0, 2] - cx) / AW
    ty = (M[1, 0] * cx + M[1, 1] * cy + M[1, 2] - cy) / AW
    return s, rot, tx, ty, True


def first_pass(path, fps, crop=None):
    vf = f"scale={AW}:{AH}:flags=area,format=rgb24"
    if crop:  # (x0, y0, x1, y1) in fractions of the frame, e.g. the picture band of a 9:16 recut
        x0, y0, x1, y1 = crop
        vf = f"crop=trunc(iw*{x1 - x0}/2)*2:trunc(ih*{y1 - y0}/2)*2:iw*{x0}:ih*{y0}," + vf
    cmd = ["ffmpeg", "-v", "error", *in_args(path), "-an", "-vf", vf, "-f", "rawvideo", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=AW * AH * 3 * 8)
    fsz = AW * AH * 3
    luma, sat, dpix, dhist, mot, tiny, thumbs, tmax = [], [], [], [], [], [], {}, []
    prev_h = prev_tiny = prev_g = None
    i = 0
    step = max(1, round(fps * THUMB_STEP_S))
    while True:
        buf = p.stdout.read(fsz)
        if len(buf) < fsz:
            break
        rgb = np.frombuffer(buf, np.uint8).reshape(AH, AW, 3)
        g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
        luma.append(float(g.mean()) / 255.0)
        sat.append(float(hsv[..., 1].mean()) / 255.0)
        t32 = cv2.resize(g, (64, 36), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
        tmax.append(float(t32.max()))
        h = hsv_hist(rgb)
        if prev_h is None:
            dpix.append(0.0); dhist.append(0.0); mot.append((1.0, 0.0, 0.0, 0.0, False))
        else:
            dpix.append(float(np.abs(t32 - prev_tiny).mean()))
            dhist.append(float(0.5 * np.abs(h - prev_h).sum()))
            mot.append(motion(prev_g, g))
        tiny.append(t32); prev_tiny, prev_h, prev_g = t32, h, g
        if i % step == 0:
            thumbs[i] = cv2.resize(rgb, (TW, TH), interpolation=cv2.INTER_AREA)
        i += 1
    p.wait()
    return (np.array(luma), np.array(sat), np.array(dpix), np.array(dhist), mot,
            np.stack(tiny) if tiny else np.zeros((0, 36, 64), np.float32), thumbs, np.array(tmax))


def _runs(mask):
    out, t, n = [], 0, len(mask)
    while t < n:
        if mask[t]:
            u = t
            while u < n and mask[u]:
                u += 1
            out.append((t, u))
            t = u
        else:
            t += 1
    return out


def detect(luma, dpix, dhist, tiny, tmax, mot, fps):
    """Events: cut, dissolve, black (dip/fade), card (text or graphic on black), flash."""
    n = len(luma)
    c = 0.55 * dhist + 0.45 * np.clip(dpix * 4.0, 0, 1)
    bright_frac = (tiny > 0.15).reshape(n, -1).mean(1) if n else np.zeros(0)
    black = (luma < 0.035) & (tmax < 0.15)
    card = (luma < 0.10) & (tmax >= 0.20) & (bright_frac < 0.12) & ~black
    events = []
    # flash frames: 1-3 frames far brighter than both neighbours
    flash = np.zeros(n, bool)
    t = 1
    while t < n - 1:
        hit = False
        for w in (1, 2, 3):
            if t + w >= n:
                break
            spike = luma[t:t + w].min() - max(luma[t - 1], luma[t + w])
            if spike > 0.25:
                same = np.abs(tiny[t - 1] - tiny[t + w]).mean() < 0.06
                flash[t:t + w] = True
                events.append({"type": "flash", "t": round(t / fps, 3), "frames": w, "is_cut": bool(not same)})
                t += w
                hit = True
                break
        if not hit:
            t += 1
    for a, b in _runs(black):
        fo = 0
        while a - fo - 1 >= 0 and fo < fps * 3 and luma[a - fo - 1] > luma[a - fo] + 0.0015:
            fo += 1
        fi = 0
        while b + fi < n - 1 and fi < fps * 3 and luma[b + fi + 1] > luma[b + fi] + 0.0015:
            fi += 1
        events.append({"type": "black", "t": round(a / fps, 3), "dur": round((b - a) / fps, 3),
                       "fade_out": round(fo / fps, 2), "fade_in": round(fi / fps, 2)})
    for a, b in _runs(card):
        if b - a >= int(fps * 0.4):
            events.append({"type": "card", "t": round(a / fps, 3), "dur": round((b - a) / fps, 3)})
    quiet = black | card | flash
    # hard cuts: a local peak well above the local median
    half = int(fps)
    cuts = []
    for t in range(1, n):
        if flash[t] or flash[t - 1] or (black[t] and black[t - 1]) or (card[t] and card[t - 1]):
            continue
        lo, hi = max(1, t - half), min(n, t + half)
        med = float(np.median(c[lo:hi]))
        if c[t] > max(0.22, 4.0 * med) and c[t] >= c[max(1, t - 1)] and c[t] >= c[min(n - 1, t + 1)]:
            # a fade step is the same picture scaled darker/brighter, not a new shot
            a_, b_ = tiny[t - 1].ravel(), tiny[t].ravel()
            lam = float(a_ @ b_ / (a_ @ a_ + 1e-9))
            if abs(lam - 1) > 0.03 and np.abs(b_ - lam * a_).mean() < 0.25 * np.abs(b_ - a_).mean():
                continue
            if not cuts or t - cuts[-1] > 2:
                cuts.append(t)
    cutset = set(cuts)
    for t in cuts:
        events.append({"type": "cut", "t": round(t / fps, 3)})
    # dissolves: the frame halfway between two frames 2k apart is close to their average,
    # the endpoints differ, no cut inside, and the camera is not simply moving
    k = max(3, int(round(fps * 0.25)))
    def moving(t):
        m = mot[t]
        return m[4] and (abs(m[0] - 1) > 0.002 or math.hypot(m[2], m[3]) > 0.0025)
    cand = np.zeros(n, bool)
    for t in range(k, n - k):
        if quiet[t - k:t + k + 1].any() or any((u in cutset) for u in range(t - k + 1, t + k + 1)):
            continue
        A, B, M = tiny[t - k], tiny[t + k], tiny[t]
        far = float(np.abs(A - B).mean())
        if far < 0.06:
            continue
        if float(np.abs(M - 0.5 * (A + B)).mean()) < 0.30 * far and \
                sum(moving(u) for u in range(t - k + 1, t + k + 1)) < k:
            cand[t] = True
    for a, b in _runs(cand):
        a0, b0 = a, b
        if (b0 - a0) / fps >= 0.25:
            events.append({"type": "dissolve", "t": round(a0 / fps, 3), "dur": round((b0 - a0) / fps, 3)})
    events.sort(key=lambda e: e["t"])
    return events


def shots_from(events, n, fps):
    bounds = [0]
    for e in events:
        if e["type"] == "cut":
            bounds.append(int(round(e["t"] * fps)))
        elif e["type"] == "flash" and e.get("is_cut"):   # flash frames stay with the outgoing shot
            bounds.append(int(round(e["t"] * fps)) + e.get("frames", 1))
        elif e["type"] in ("dissolve", "black"):
            mid = e["t"] + e["dur"] / 2
            bounds.append(int(round(mid * fps)))
        elif e["type"] == "card":
            bounds.append(int(round(e["t"] * fps)))
            bounds.append(int(round((e["t"] + e["dur"]) * fps)))
    bounds = sorted(set(b for b in bounds if 0 <= b < n)) + [n]
    shots = []
    for a, b in zip(bounds[:-1], bounds[1:]):
        if b - a >= 2:
            shots.append((a, b))
    return shots


def classify_motion(mot, a, b, fps):
    seg = [m for m in mot[a + 1:b] if m[4]]
    if len(seg) < max(4, (b - a) // 3):
        return {"kind": "unknown"}
    s = np.array([m[0] for m in seg]); tx = np.array([m[2] for m in seg]); ty = np.array([m[3] for m in seg])
    rot = np.array([m[1] for m in seg])
    zoom_per_s = float((np.prod(s) ** (1.0 / len(s)) - 1.0) * fps)     # fractional scale change per second
    pan_per_s = float(math.hypot(tx.mean(), ty.mean()) * fps)          # frame widths per second
    # shake: high-frequency residual of translation after a 0.5 s moving average
    w = max(3, int(fps / 2))
    ker = np.ones(w) / w
    if len(tx) > w * 2:
        rx = tx - np.convolve(tx, ker, mode="same"); ry = ty - np.convolve(ty, ker, mode="same")
        shake = float(np.sqrt((rx[w:-w] ** 2 + ry[w:-w] ** 2).mean()) * AW)  # px at 256 wide, per frame
    else:
        shake = 0.0
    if shake > 0.9:
        kind = "shake/handheld"
    elif abs(zoom_per_s) > 0.012 and abs(zoom_per_s) * 1.2 > pan_per_s:
        kind = "push-in" if zoom_per_s > 0 else "pull-out"
    elif pan_per_s > 0.02:
        kind = "pan/drift"
    else:
        kind = "static"
    return {"kind": kind, "zoom_per_s": round(zoom_per_s, 4), "pan_per_s": round(pan_per_s, 4),
            "shake_px": round(shake, 2), "rot_deg_per_s": round(float(rot.mean() * fps), 3)}


def audio_stats(path, cut_times):
    sr = 22050
    raw = subprocess.run(["ffmpeg", "-v", "error", *in_args(path), "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    if len(x) < sr:
        return {"has_audio": False}
    hop = 220  # 10 ms
    nfr = len(x) // hop
    fr = x[: nfr * hop].reshape(nfr, hop)
    rms_db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    # silences: below -50 dBFS for at least 0.4 s
    sil, t = [], 0
    while t < nfr:
        if rms_db[t] < -50:
            u = t
            while u < nfr and rms_db[u] < -50:
                u += 1
            if u - t >= 40:
                sil.append((round(t / 100, 2), round((u - t) / 100, 2)))
            t = u
        else:
            t += 1
    # onsets: positive log-energy flux in 4 bands, peaks in the top 8 %
    n_fft = 1024
    win = np.hanning(n_fft).astype(np.float32)
    idx = np.arange(n_fft)[None, :] + hop * np.arange((len(x) - n_fft) // hop)[:, None]
    mag = np.abs(np.fft.rfft(x[idx] * win, axis=1))
    edges = [0, 8, 40, 160, 513]
    bands = np.stack([np.log(mag[:, a:b].sum(1) + 1e-6) for a, b in zip(edges[:-1], edges[1:])], 1)
    flux = np.maximum(0, np.diff(bands, axis=0)).sum(1)
    flux = np.concatenate([[0], flux])
    thr = np.percentile(flux, 92)
    peaks = np.where((flux[1:-1] > thr) & (flux[1:-1] >= flux[:-2]) & (flux[1:-1] >= flux[2:]))[0] + 1
    peak_t = peaks / 100.0
    hits = 0
    for c in cut_times:
        if len(peak_t) and np.min(np.abs(peak_t - c)) <= 0.06:
            hits += 1
    # chance rate: how often a random time lands within 60 ms of a peak
    chance = min(1.0, len(peak_t) * 0.12 / (len(x) / sr))
    loud = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "ebur128", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    s = loud[loud.rfind("Summary:"):]
    import re
    I = re.search(r"I:\s+(-?[\d.]+)", s); LRA = re.search(r"LRA:\s+(-?[\d.]+)", s)
    return {"has_audio": True, "lufs": float(I.group(1)) if I else None, "lra": float(LRA.group(1)) if LRA else None,
            "silences_ge_0_4s": len(sil), "silence_total_s": round(sum(d for _, d in sil), 2), "silences": sil[:200],
            "cuts_with_sound_hit": hits, "hit_on_cut_ratio": round(hits / max(1, len(cut_times)), 3),
            "hit_ratio_by_chance": round(chance, 3), "_rms_db_10ms": rms_db}


def contact_sheets(shots, thumbs, fps, outdir, motions, per_page=48, cols=8):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(os.path.join(HERE, "fonts", "Inter-Medium.ttf"), 15)
    keys = np.array(sorted(thumbs))
    pages = []
    for p0 in range(0, len(shots), per_page):
        chunk = shots[p0:p0 + per_page]
        rows = math.ceil(len(chunk) / cols)
        sheet = Image.new("RGB", (cols * (TW + 6) + 6, rows * (TH + 26) + 6), (14, 14, 14))
        d = ImageDraw.Draw(sheet)
        for j, (a, b) in enumerate(chunk):
            mid = (a + b) // 2
            k = int(keys[np.argmin(np.abs(keys - mid))])
            x = 6 + (j % cols) * (TW + 6); y = 6 + (j // cols) * (TH + 26)
            sheet.paste(Image.fromarray(thumbs[k]), (x, y))
            mk = motions[p0 + j].get("kind", "")
            short = {"static": "", "push-in": " · push", "pull-out": " · pull", "pan/drift": " · pan",
                     "shake/handheld": " · shake", "unknown": ""}.get(mk, "")
            d.text((x + 2, y + TH + 4), f"#{p0 + j + 1}  {fmt_t(a / fps + SEG_SS)}  {(b - a) / fps:4.1f}s{short}",
                   font=font, fill=(200, 196, 188))
        pth = os.path.join(outdir, f"contact_{len(pages) + 1:02d}.jpg")
        sheet.save(pth, quality=85)
        pages.append(pth)
    return pages


def timeline_png(path_png, n, fps, luma, sat, events, shots, rms_db):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    font_manager.fontManager.addfont(os.path.join(HERE, "fonts", "Inter-Regular.ttf"))
    plt.rcParams["font.family"] = "Inter"
    dur = n / fps
    fig, ax = plt.subplots(3, 1, figsize=(16, 7), facecolor="#101010", sharex=True,
                           gridspec_kw={"height_ratios": [1.2, 1, 1]})
    for a_ in ax:
        a_.set_facecolor("#101010"); a_.tick_params(colors="#8a8a8a", labelsize=9)
        for s_ in a_.spines.values():
            s_.set_visible(False)
    # cuts per 10 s
    cut_t = [e["t"] for e in events if e["type"] == "cut"]
    bins = np.arange(0, dur + 10, 10)
    hcount, _ = np.histogram(cut_t, bins)
    ax[0].bar(bins[:-1], hcount * 6, width=9, align="edge", color="#c9c1b4")
    for e in events:
        col = {"dissolve": "#7fb0ff", "black": "#e0604a", "flash": "#ffe08a"}.get(e["type"])
        if col:
            ax[0].axvline(e["t"], color=col, lw=1.2, alpha=0.9)
    ax[0].set_ylabel("cuts / min", color="#8a8a8a")
    ax[0].set_title("cuts per minute (10 s bins)   ·   blue: dissolve   red: dip to black   yellow: flash",
                    color="#e8e2d6", loc="left", fontsize=11)
    t = np.arange(n) / fps
    ax[1].plot(t, luma, color="#e8e2d6", lw=0.8, label="brightness")
    ax[1].plot(t, sat, color="#e0904a", lw=0.8, label="saturation")
    ax[1].legend(loc="upper right", fontsize=8, facecolor="#101010", labelcolor="#cfcfcf", frameon=False)
    if rms_db is not None:
        tt = np.arange(len(rms_db)) / 100.0
        sm = np.convolve(rms_db, np.ones(40) / 40, mode="same")
        ax[2].plot(tt, sm, color="#9fd0a8", lw=0.7)
        ax[2].set_ylabel("dBFS", color="#8a8a8a")
        ax[2].set_ylim(-70, 0)
    ax[2].set_xlabel("seconds", color="#8a8a8a")
    fig.tight_layout()
    fig.savefig(path_png, dpi=90, facecolor=fig.get_facecolor())


def main(path, name=None, crop=None):
    name = name or os.path.splitext(os.path.basename(path))[0]
    outdir = os.path.join(PROJ, "work", "style_analysis", name)
    os.makedirs(outdir, exist_ok=True)
    fps, dur, w, h = probe(path)
    luma, sat, dpix, dhist, mot, tiny, thumbs, tmax = first_pass(path, fps, crop)
    n = len(luma)
    events = detect(luma, dpix, dhist, tiny, tmax, mot, fps)
    shots = shots_from(events, n, fps)
    motions = [classify_motion(mot, a, b, fps) for a, b in shots]
    lens = np.array([(b - a) / fps for a, b in shots])
    cut_times = [e["t"] for e in events if e["type"] == "cut"]
    aud = audio_stats(path, cut_times)
    rms_db = aud.pop("_rms_db_10ms", None)
    kinds = {}
    for m, L in zip(motions, lens):
        kinds.setdefault(m["kind"], [0, 0.0]); kinds[m["kind"]][0] += 1; kinds[m["kind"]][1] += float(L)
    per_min = []
    for m0 in range(0, int(math.ceil(n / fps / 60))):
        per_min.append(sum(1 for c in cut_times if m0 * 60 <= c < (m0 + 1) * 60))
    summary = {
        "file": os.path.basename(path), "fps": round(fps, 3), "duration_s": round(n / fps, 2), "source_size": [w, h],
        "crop": list(crop) if crop else None, "offset_s": SEG_SS,
        "shots": len(shots), "asl_s": round(float(lens.mean()), 2) if len(lens) else None,
        "median_shot_s": round(float(np.median(lens)), 2) if len(lens) else None,
        "shot_len_percentiles_s": {p: round(float(np.percentile(lens, p)), 2) for p in (10, 25, 50, 75, 90)} if len(lens) else {},
        "cuts": len(cut_times), "cuts_per_min_overall": round(len(cut_times) / (n / fps / 60), 2),
        "cuts_per_min_by_minute": per_min,
        "transitions": {k: sum(1 for e in events if e["type"] == k) for k in ("cut", "dissolve", "black", "card", "flash")},
        "dissolve_lengths_s": [e["dur"] for e in events if e["type"] == "dissolve"][:100],
        "motion_mix": {k: {"shots": v[0], "share_of_time": round(v[1] / max(1e-9, lens.sum()), 3)} for k, v in kinds.items()},
        "brightness_mean": round(float(luma.mean()), 3), "saturation_mean": round(float(sat.mean()), 3),
        "audio": aud,
        "events": events[:2000],
        "shots_detail": [{"i": i + 1, "start": round(a / fps, 3), "start_abs": round(a / fps + SEG_SS, 3),
                          "len": round((b - a) / fps, 3), **m}
                         for i, ((a, b), m) in enumerate(zip(shots, motions))][:3000],
    }
    json.dump(summary, open(os.path.join(outdir, "analysis.json"), "w"), indent=1)
    pages = contact_sheets(shots, thumbs, fps, outdir, motions)
    timeline_png(os.path.join(outdir, "timeline.png"), n, fps, luma, sat, events, shots, rms_db)
    brief = {k: summary[k] for k in ("file", "fps", "duration_s", "shots", "asl_s", "median_shot_s",
                                     "shot_len_percentiles_s", "cuts_per_min_overall", "transitions", "motion_mix",
                                     "brightness_mean", "saturation_mean")}
    brief["audio"] = {k: v for k, v in aud.items() if k != "silences"}
    print(json.dumps(brief, indent=1))
    print("contact sheets:", len(pages), "->", outdir)


if __name__ == "__main__":
    # usage: style_analysis.py VIDEO [NAME] [--crop=x0,y0,x1,y1]   (crop in fractions of the frame)
    args = [a for a in sys.argv[1:] if not a.startswith("--crop=")]
    crops = [a for a in sys.argv[1:] if a.startswith("--crop=")]
    for a in sys.argv[1:]:
        if a.startswith("--ss="):
            SEG_SS = float(a.split("=", 1)[1])
        if a.startswith("--t="):
            SEG_T = float(a.split("=", 1)[1])
    args = [a for a in args if not a.startswith(("--ss=", "--t="))]
    crop = tuple(float(v) for v in crops[0].split("=", 1)[1].split(",")) if crops else None
    main(args[0], args[1] if len(args) > 1 else None, crop)
