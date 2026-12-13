"""Timeline renderer: turns an edit decision list (JSON) into the finished picture.

Timeline item types
  {"type":"black","dur":2.0}
  {"type":"card","card":"chapter","numeral":"II","title":"The Line","dur":5,"fade_in":1.4,"fade_out":1.2}
  {"type":"card","card":"context","lines":[...],"dur":6}
  {"type":"card","card":"end","line1":"...","line2":"...","dur":6}
  {"type":"shot","src":"src","in":12.0,"out":18.5,
     "move":{"s0":1.03,"s1":1.09,"c0":[0.5,0.5],"c1":[0.52,0.48],"easing":"inout"},
     "exposure":0.0, "wb":[1,1,1], "speed":1.0, "freeze_tail":0.0,
     "fade_in":0.0, "fade_out":0.0,                      # dip to/from black (s)
     "trans_in":{"type":"shadow","dur":1.2},               # luma-keyed dissolve from previous shot
     "fx":{"halation":0.10,"grain":0.030,"breath":0.006,"echo":0.0,
           "sight_fade":{"start":3.0,"end":7.0,"cx":0.5,"cy":0.5}},
     "label":{"latin":"...","record":"...","t":1.0,"dur":4.5}}
  Top level: "captions":[{"t0":12.3,"t1":14.1,"text":"..."}]  (timeline seconds; words heard
     in the footage, drawn after the finishing so they stay crisp)
  Top level: "events":[...]  timeline-level punctuation: flashes, shakes, punch-ins, crash zooms,
     whips, light leaks, blur for graphic moments (tools/frame_fx.py) and motion graphics
     (tools/mograph.py), drawn after the finishing and before the captions.
  CLI: render.py EDL OUT [workers] [--size=1920x1080] [--preset=medium] [--crf=17] [--until=SECONDS]

Every pixel operation is deterministic classic image processing.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import frame_fx as FXM  # noqa: E402
import look as L  # noqa: E402
import mograph as MG  # noqa: E402
import titles as T  # noqa: E402

cv2.setNumThreads(2)


# ----------------------------------------------------------------------------
def item_duration(it):
    if it["type"] in ("black", "card"):
        return float(it["dur"])
    d = (it["out"] - it["in"]) / it.get("speed", 1.0) + it.get("freeze_tail", 0.0)
    tr = it.get("trans_in")
    return d - (tr["dur"] if tr and tr.get("type") == "shadow" else 0.0)


def layout(edl):
    """Absolute start time of every item (shadow dissolves overlap the previous item)."""
    t, out = 0.0, []
    for it in edl["timeline"]:
        out.append(t)
        t += item_duration(it)
    return out, t


class ShotSource:
    """Frame server for one shot: restored + graded source frames, camera move,
    weave, per-shot exposure/white balance, speed and living freeze."""

    def __init__(self, edl, it, W, H, fps, seed):
        src = edl["sources"][it["src"]]
        self.sw, self.sh, _, _ = L.probe(src)
        self.it, self.W, self.H, self.fps = it, W, H, fps
        speed = it.get("speed", 1.0)
        pre = ""
        if self.sw > W * 1.2 or it.get("frame"):
            # Big source (4K): crop the framing window in ffmpeg and scale it to just above
            # the output size, so Python never touches 4K frames. The window keeps the
            # output's aspect; [x, y, w] are fractions of the source width/height.
            fx_, fy_, fw_ = it.get("frame", [0.0, 0.0, 1.0])
            cw = int(round(fw_ * self.sw / 2)) * 2
            ch = int(round(cw * H / W / 2)) * 2
            cx_ = min(max(0, int(round(fx_ * self.sw))), self.sw - cw)
            cy_ = min(max(0, int(round(fy_ * self.sh))), self.sh - ch)
            ow, oh = int(round(W * 1.06 / 2)) * 2, int(round(H * 1.06 / 2)) * 2
            pre = f"crop={cw}:{ch}:{cx_}:{cy_},scale={ow}:{oh}:flags=lanczos"
            self.sw, self.sh = ow, oh
        rc = L.restore_chain(self.sh, it.get("restore", edl.get("restore", "web")))
        pre = ",".join(x for x in (pre, rc) if x)
        if abs(speed - 1.0) > 1e-3:
            pre += f",setpts=PTS/{speed}"
        self.reader = L.Reader(src, it["in"], it["out"], self.sw, self.sh, vf_pre=pre,
                               lut=edl["_lut"], fps=fps,
                               frames=max(1, int(round((it["out"] - it["in"]) / it.get("speed", 1.0) * fps))))
        m = it.get("move", {})
        self.mv = L.Move(m.get("s0", 1.0), m.get("s1", 1.0), tuple(m.get("c0", (0.5, 0.5))),
                         tuple(m.get("c1", (0.5, 0.5))), m.get("easing", "inout"))
        self.weave = L.Weave(seed=seed, amp_px=edl.get("weave_px", 0.32))
        self.n_live = max(1, int(round((it["out"] - it["in"]) / speed * fps)))
        self.n_total = self.n_live + int(round(it.get("freeze_tail", 0.0) * fps))
        self.last = None
        self.i = 0
        self.wb = np.array(it.get("wb", [1, 1, 1]), np.float32)
        self.expo = 2 ** it.get("exposure", 0.0)

    def next(self, t_global):
        if self.i < self.n_live:
            fr = self.reader.read()
            if fr is not None:
                self.last = fr
        fr = self.last if self.last is not None else np.zeros((self.sh, self.sw, 3), np.float32)
        p = self.i / max(1, self.n_total - 1)
        e = L.ease(p, self.mv.easing)
        s = self.mv.s0 + (self.mv.s1 - self.mv.s0) * e
        cx = self.mv.c0[0] + (self.mv.c1[0] - self.mv.c0[0]) * e
        cy = self.mv.c0[1] + (self.mv.c1[1] - self.mv.c0[1]) * e
        dx, dy, rot = self.weave(t_global)
        M = L.camera_matrix(self.sw, self.sh, self.W, self.H, s, cx, cy, dx * self.W / 2560, dy * self.H / 1440, rot)
        img = cv2.warpAffine(fr, M, (self.W, self.H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        img = np.clip(img * self.wb * self.expo, 0, 1)  # clip cubic overshoot
        self.i += 1
        return img

    def close(self):
        self.reader.close()


def finish(img, it, t_local, t_global, idx, ctx):
    """Per-frame finishing. Colour world ('life'): bright, crisp, fine grain, light
    vignette. Grey world (graphic passages): colour drains to black-and-white with
    heavier grain and vignette. fx.mono animates between them."""
    fx = it.get("fx", {}) if it else {}
    W, H = ctx["W"], ctx["H"]
    m = float(np.clip(L.mono_amount(fx.get("mono", ctx.get("mono_default")), t_local), 0, 1))
    br = fx.get("breath", 0.0)
    if br:
        img = img * (1 + br * math.sin(2 * math.pi * 0.41 * t_global) + br * 0.5 * math.sin(2 * math.pi * 1.7 * t_global + 1))
    hal = fx.get("halation", ctx["halation"]) * (1 - m)
    if hal > 1e-3:
        img = L.halation(img, strength=hal, threshold=0.74)
    img = L.clarity(img, amount=fx.get("clarity", ctx["clarity"]) * (1 - 0.3 * m))
    if m > 1e-3:
        img = L.drain(img, m)
    sf_ = fx.get("sight_fade")
    if sf_:
        a = (t_local - sf_["start"]) / max(1e-3, sf_["end"] - sf_["start"])
        if a > 0:
            img = L.sight_fade(img, min(1.0, a), W, H, sf_.get("cx", 0.5), sf_.get("cy", 0.5))
    g_amt = fx.get("grain", ctx["grain_amt"] * (1 - m) + ctx["grain_mono"] * m)
    img = ctx["grain"].apply(img, strength=g_amt, frame_idx=idx)
    img = img * (ctx["vig"] * (1 - m) + ctx["vig_mono"] * m)
    return img


def shadow_mix(a, b, p, soft=0.16):
    """Luma-keyed dissolve: the outgoing shot's darkest areas open into the next
    shot first, then the light goes last. p: 0 -> 1. Nothing switches at p=0,
    everything has switched at p=1. The key is computed on a blurred, downscaled
    luma so grain and compression noise can never make it speckle."""
    h, w = a.shape[:2]
    La = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    small = cv2.resize(La, (w // 8, h // 8), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), 2.0)
    D = 1.0 - cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR)
    thr = (1 + soft) - p * (1 + 2 * soft)
    m = L.smoothstep(thr - soft, thr + soft, D)
    pe = L.ease(p)
    m = np.clip(m * (1 - 0.25 * pe) + 0.25 * pe, 0, 1)[..., None]   # small global term: no pops
    return a * (1 - m) + b * m


def render_range(args):
    """Render timeline items [i0, i1) into one chunk file (runs in a worker)."""
    edl, i0, i1, path = args
    W, H = edl["size"]
    fps = edl["fps"]
    starts, _ = layout(edl)
    ctx = {"W": W, "H": H, "grain": L.GrainBank(W, H, n=16, size=1.0, seed=i0 + 3),
           "grain_amt": edl.get("grain", 0.011), "grain_mono": edl.get("grain_mono", 0.026),
           "halation": edl.get("halation", 0.05), "clarity": edl.get("clarity", 0.24),
           "mono_default": edl.get("mono", 0.0),
           "vig": L.vignette_mask(W, H, edl.get("vignette", 0.16))[..., None],
           "vig_mono": L.vignette_mask(W, H, edl.get("vignette_mono", 0.34))[..., None]}
    wtr = Writer(path, W, H, fps, edl)
    pfx = FXM.FrameFX(edl.get("events", []), W, H)       # flashes, shakes, zooms, leaks, blur
    gfx = MG.Graphics(edl.get("events", []), W, H)       # kinetic type, counters, labels

    def punctuate(img, tg):
        return gfx.apply(pfx.apply(img, tg), tg)
    cards = {}
    caps, cap_layers = edl.get("captions", []), {}

    def captions(img, tg):
        for c in caps:
            if c["t0"] - 0.05 <= tg <= c["t1"] + 0.05:
                if c["text"] not in cap_layers:
                    cap_layers[c["text"]] = T.caption(c["text"], W, H)
                img = T.composite(img, cap_layers[c["text"]],
                                  T.opacity_curve(tg, c["t0"], c["t1"], c.get("fade", 0.12), c.get("fade", 0.12)))
        return img

    frame_idx = int(round(starts[i0] * fps))
    for k in range(i0, i1):
        it = edl["timeline"][k]
        dur = item_duration(it)
        n = int(round(dur * fps))
        nxt = edl["timeline"][k + 1] if k + 1 < len(edl["timeline"]) else None
        nxt_shadow = nxt is not None and nxt.get("trans_in", {}).get("type") == "shadow" and k + 1 < i1
        if it["type"] in ("black", "card"):
            layer = None
            if it["type"] == "card":
                key = json.dumps(it, sort_keys=True)
                if key not in cards:
                    c = it["card"]
                    cards[key] = (T.chapter_card(it["numeral"], it["title"], W, H) if c == "chapter" else
                                  T.context_card(it["lines"], W, H) if c == "context" else
                                  T.end_card(it["line1"], it.get("line2", ""), W, H))
                layer = cards[key]
            base = np.full((H, W, 3), edl.get("black_level", 0.035), np.float32)
            for j in range(n):
                t = j / fps
                img = base.copy()
                if layer is not None:
                    img = T.composite(img, layer, T.opacity_curve(t, 0, dur, it.get("fade_in", 1.4), it.get("fade_out", 1.2)))
                img = ctx["grain"].apply(img, strength=ctx["grain_amt"] * 1.2, frame_idx=frame_idx) * ctx["vig"]
                img = punctuate(img, starts[k] + t)
                img = captions(img, starts[k] + t)
                wtr.write(img); frame_idx += 1
            continue
        # --- shot (a shot entered by a shadow dissolve continues the source that
        # already played during the overlap, so no frame is ever repeated)
        src = it.pop("_src_handover", None) or ShotSource(edl, it, W, H, fps, seed=k)
        label = None
        if it.get("label"):
            lb = it["label"]
            label = (T.specimen_label(lb["latin"], lb["record"], W, H), lb["t"], lb["t"] + lb["dur"])
        tail_src, tail_n = None, 0
        if nxt_shadow:
            tail_n = int(round(nxt["trans_in"]["dur"] * fps))
        echo_prev = None
        for j in range(n):
            tl = j / fps
            tg = starts[k] + tl
            img = src.next(tg)
            fx = it.get("fx", {})
            if fx.get("echo"):
                if echo_prev is not None:
                    img = img * (1 - fx["echo"]) + echo_prev * fx["echo"]
                echo_prev = img
            # dips to black
            fi, fo = it.get("fade_in", 0.0), it.get("fade_out", 0.0)
            env = 1.0
            if fi > 0:
                env *= L.ease(min(1.0, tl / fi))
            if fo > 0:
                env *= L.ease(min(1.0, (n / fps - tl) / fo))
            bl = edl.get("black_level", 0.035)
            img = img * env + bl * (1 - env)       # dips land on the same living black as cards
            if label is not None:
                img = T.composite(img, label[0], T.opacity_curve(tl, label[1], label[2], 1.0, 1.0))
            if tail_n and j >= n - tail_n:  # last frames: open into the next shot through the shadows
                if tail_src is None:
                    tail_src = ShotSource(edl, nxt, W, H, fps, seed=k + 1)
                b = tail_src.next(tg)
                img = shadow_mix(img, b, (j - (n - tail_n) + 1) / (tail_n + 1))
            img = finish(img, it, tl, tg, frame_idx, ctx)
            img = punctuate(img, tg)
            img = captions(img, tg)
            wtr.write(img); frame_idx += 1
        src.close()
        if tail_src is not None:
            nxt["_src_handover"] = tail_src   # the next shot carries on from here
    wtr.close()
    return path


class Writer(L.Writer):
    def __init__(self, path, w, h, fps, edl):
        crf = str(edl.get("crf", 15))
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{w}x{h}",
               "-r", str(fps), "-i", "-", "-vf", "format=yuv420p", "-c:v", "libx264",
               "-preset", edl.get("preset", "slow"), "-crf", crf, "-tune", "film",
               "-x264-params", "aq-mode=3:aq-strength=0.9:deblock=-1,-1", "-pix_fmt", "yuv420p",
               "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", path]
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, bufsize=10 ** 8)


def render(edl_path, out_path, workers=3, only=None, chunks_dir=None, join=True, size=None, preset=None, crf=None,
           t_max=None):
    """Render the EDL in chunks and join them. only=[k, ...] re-renders just those chunks and
    reuses the others from the last run (same EDL item count and same workers, so the chunk
    boundaries are the same): a fix to one passage costs one chunk, not the film."""
    with open(edl_path) as f:
        edl = json.load(f)
    if size:
        edl["size"] = list(size)
    if preset:
        edl["preset"] = preset
    if crf is not None:
        edl["crf"] = crf
    if t_max is not None:                    # preview: only the items that start before t_max
        st, _ = layout(edl)
        edl["timeline"] = [it for it, t0 in zip(edl["timeline"], st) if t0 < t_max]
    base = os.path.dirname(os.path.abspath(edl_path))
    edl["sources"] = {k: os.path.join(base, v) if not os.path.isabs(v) else v for k, v in edl["sources"].items()}
    proj = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    look = L.Look(**{**L.LIFE, **edl.get("look", {})})
    os.makedirs(os.path.join(proj, "work"), exist_ok=True)
    edl["_lut"] = L.write_cube(look, os.path.join(proj, "work", f"look_{look.name}.cube"))
    # split at items that do not start with a shadow dissolve (chunks must be self-contained)
    tl = edl["timeline"]
    cuts = [0] + [i for i in range(1, len(tl)) if tl[i].get("trans_in", {}).get("type") != "shadow"] + [len(tl)]
    groups, cur = [], [cuts[0]]
    target = max(1, len(cuts) // (workers * 2))
    for c in cuts[1:]:
        if len(cur) > target or c == len(tl):
            groups.append((cur[0], c)); cur = [c]
        else:
            cur.append(c)
    groups = [(a, b) for a, b in groups if b > a]
    tmp = os.path.abspath(chunks_dir) if chunks_dir else \
        os.path.join(proj, "work", "chunks", os.path.splitext(os.path.basename(out_path))[0])
    os.makedirs(tmp, exist_ok=True)
    jobs = [(edl, a, b, os.path.join(tmp, f"chunk_{n:03d}.mp4")) for n, (a, b) in enumerate(groups)]
    todo = jobs if only is None else [j for n, j in enumerate(jobs) if n in only]
    for n, (_, a, b, path) in enumerate(jobs):
        if join and only is not None and n not in only and not os.path.exists(path):
            raise FileNotFoundError(f"chunk {n} ({path}) was never rendered; render it too")
    with ProcessPoolExecutor(min(workers, len(todo))) as ex:
        list(ex.map(render_range, todo))
    parts = [j[3] for j in jobs]
    if not join:
        return [j[3] for j in todo]
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{p}'\n" for p in parts)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out_path],
                   check=True)
    return out_path


if __name__ == "__main__":
    pos = [a for a in sys.argv[1:] if not a.startswith("--")]
    opt = {a.split("=")[0]: a.split("=", 1)[1] if "=" in a else "" for a in sys.argv[1:] if a.startswith("--")}
    render(pos[0], pos[1], int(pos[2]) if len(pos) > 2 else 3,
           only=[int(k) for k in opt["--only"].split(",")] if "--only" in opt else None,
           chunks_dir=opt.get("--chunks"), join="--no-join" not in opt,
           size=[int(v) for v in opt["--size"].split("x")] if "--size" in opt else None,
           preset=opt.get("--preset"), crf=int(opt["--crf"]) if "--crf" in opt else None,
           t_max=float(opt["--until"]) if "--until" in opt else None)
