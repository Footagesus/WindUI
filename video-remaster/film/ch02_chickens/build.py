"""Chapter 2, chickens: the cut, written as data.

Builds, from the shot list of the Dominion master (work/style_analysis/dominion_ch_chickens)
and the narration timings (work/ch02/vo/timings.json):
  film/ch02_chickens/edl.json   picture (tools/render.py)
  film/ch02_chickens/mix.json   sound   (tools/mix.py)
  film/ch02_chickens/ch02.srt   captions file for YouTube (narration + voices in the footage)
and prints a report: every item, its slack against the narration, pacing by part.

Cuts are tied to the narration: a shot runs `to` an anchor in the current narration block
  "L2-0.08"      start of line 2, minus 0.08 s
  "E5+0.4"       end of line 5, plus 0.4 s
  "W1:Caged-0.05" the (estimated) moment the word is spoken in line 1
  "B+0.3"        end of the block's audio file
or for a fixed `dur`. Every duration is snapped to whole frames (25 fps).

usage: python3 film/ch02_chickens/build.py
"""
from __future__ import annotations

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
FPS = 25
MASTER = os.path.join(PROJ, "source/dominion/DOMINION-20mbps-25fps-4K-original.mp4")
CLEAN = "work/ch02/clean_1395.wav"      # the film's no-narration, no-music track, from 23:15
CLEAN_T0 = 1395.0
CLEAN_LAG = 0.0082                       # that track runs 8.2 ms early against the master
ANALYSIS = os.path.join(PROJ, "work/style_analysis/dominion_ch_chickens/analysis.json")
VO_DIR = os.environ.get("VO_DIR", "work/ch02/vo_cb")     # Chatterbox narration (Dec 13, after feedback)
VO = json.load(open(os.path.join(PROJ, "work/ch02/vo/timings.json")))
for _k, _b in VO.items():
    _b["file"] = f"work/ch02/vo/{_k}.wav"
_new = os.path.join(PROJ, VO_DIR, "timings.json")
if os.path.exists(_new):                                   # blocks not rendered yet keep the old take
    for _k, _b in json.load(open(_new)).items():
        VO[_k] = {**_b, "file": f"{VO_DIR}/{_k}.wav"}
SHOTS = {s["i"]: (s["start_abs"], s["len"], s["kind"]) for s in json.load(open(ANALYSIS))["shots_detail"]}

MUSIC = {
    "analogue": "music/music_analogue_winter_REUPLOAD.m4a",
    "home": "music/music_home.m4a",
    "bipolar": "music/music_bipolar.m4a",
    "fever": "music/music_fever_dream.m4a",
    "bleak": "music/music_in_the_bleak_midwinter.m4a",
    "horizons": "music/music_horizons_REUPLOAD.m4a",
}


_SEG = {}


def level_to(src_in, dur, target_db, fallback_db):
    """Gain that brings the clean track's RMS over [src_in, src_in + dur) to target_db
    (digital silence ignored; capped at +18 dB so near-silence is not pumped up)."""
    import numpy as np
    import soundfile as sf
    path = os.path.join(PROJ, CLEAN)
    sr = sf.info(path).samplerate
    x, _ = sf.read(path, start=int(src_in * sr), stop=int((src_in + dur) * sr), dtype="float64", always_2d=True)
    x = x[np.abs(x).max(1) > 1e-6]
    if len(x) < sr * 0.2:
        return fallback_db
    rms = 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12)
    return round(float(min(18.0, target_db - rms)), 1)


def phrase_times(bid, i):
    """Measured start/end of each phrase (split at , . ; ? !) in line i of block bid.
    Speech is found in the block's WAV (10 ms RMS above -40 dBFS, gaps >= 0.10 s); when the
    pauses do not match the punctuation, the whole spoken span is shared out by characters."""
    key = (bid, i)
    if key in _SEG:
        return _SEG[key]
    import numpy as np
    import soundfile as sf
    if bid not in _SEG:
        x, sr = sf.read(os.path.join(PROJ, VO[bid]["file"]), dtype="float32", always_2d=True)
        x = x.mean(1)
        hop = sr // 100
        n = len(x) // hop
        rms = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)
        _SEG[bid] = 20 * np.log10(rms)
    db = _SEG[bid]
    ln = VO[bid]["lines"][i]
    a, b = int(ln["start"] * 100) - 5, int(ln["end"] * 100) + 5
    on = db[max(0, a):b] > -40.0
    segs, k = [], 0
    while k < len(on):
        if on[k]:
            j = k
            while j < len(on) and on[j]:
                j += 1
            segs.append([(max(0, a) + k) / 100, (max(0, a) + j) / 100])
            k = j
        else:
            k += 1
    merged = []
    for sg in segs:                                   # close gaps under 0.10 s (stops, not pauses)
        if merged and sg[0] - merged[-1][1] < 0.10:
            merged[-1][1] = sg[1]
        else:
            merged.append(sg)
    phrases = [p for p in re.split(r"(?<=[,.;?!])\s+", ln["text"]) if p]
    while len(merged) > len(phrases):                 # too many pieces: join across the smallest gap
        g = [merged[q + 1][0] - merged[q][1] for q in range(len(merged) - 1)]
        q = g.index(min(g))
        merged[q:q + 2] = [[merged[q][0], merged[q + 1][1]]]
    if len(merged) != len(phrases):                   # too few: share the span out by characters
        t0, t1 = (merged[0][0], merged[-1][1]) if merged else (ln["start"], ln["end"])
        tot = sum(len(p) for p in phrases)
        merged, acc = [], 0
        for p in phrases:
            merged.append([t0 + acc / tot * (t1 - t0), t0 + (acc + len(p)) / tot * (t1 - t0)])
            acc += len(p)
    _SEG[key] = list(zip(phrases, merged))
    return _SEG[key]


def fr(t):
    return round(t * FPS) / FPS


def src_t(s):
    """'24:12.3' or seconds -> seconds."""
    if isinstance(s, str):
        m, r = s.split(":")
        return int(m) * 60 + float(r)
    return float(s)


class Cut:
    def __init__(self):
        self.t = 0.0
        self.tl, self.vo, self.nat, self.caps, self.music, self.sfx = [], [], [], [], [], []
        self.dry, self.silence, self.smother = [], [], []
        self.events, self.vo_fx, self.dips = [], [], []
        self.marks, self.block, self.rows, self.errors = {}, None, [], []
        self.part = "cold"
        self.parts = {}

    # -- bookkeeping -----------------------------------------------------------------
    def mark(self, name):
        self.marks[name] = round(self.t, 3)
        return self.t

    def set_part(self, name):
        self.part = name

    def _add(self, it, dur, label):
        self.tl.append(it)
        self.rows.append((self.t, dur, label, self.part))
        self.parts.setdefault(self.part, []).append((self.t, dur, it["type"]))
        self.t = round(self.t + dur, 4)

    # -- narration -------------------------------------------------------------------
    def say(self, bid, lead=0.0, gain_db=0.0):
        at = fr(self.t + lead)
        self.block = (bid, at)
        self.vo.append({"file": VO[bid]["file"], "at": at, "gain_db": gain_db})
        for ln in VO[bid]["lines"]:
            self.caps.append({"t0": at + ln["start"], "t1": at + ln["end"], "text": ln["text"], "kind": "vo"})
        return at

    def anchor(self, a):
        bid, t0 = self.block
        lines = VO[bid]["lines"]
        m = re.fullmatch(r"([LEW])(\d+)(?::([^+-]+))?([+-][\d.]+)?", a) or re.fullmatch(r"(B)()()([+-][\d.]+)?", a)
        if not m:
            raise ValueError(a)
        k, i, word, off = m.group(1), m.group(2), m.group(3), float(m.group(4) or 0)
        if k == "B":
            return t0 + VO[bid]["dur"] + off
        ln = lines[int(i)]
        if k == "L":
            return t0 + ln["start"] + off
        if k == "E":
            return t0 + ln["end"] + off
        if ln["text"].find(word) < 0:
            raise ValueError(f"{word!r} not in {ln['text']!r}")
        for ph, (p0, p1) in phrase_times(bid, int(i)):
            pos = ph.find(word)
            if pos >= 0:
                return t0 + p0 + pos / len(ph) * (p1 - p0) + off
        raise ValueError(f"{word!r} spans two phrases in {ln['text']!r}")

    def line_t(self, a):
        return self.anchor(a)

    # -- picture ---------------------------------------------------------------------
    def black(self, dur, label="black"):
        d = fr(dur)
        self._add({"type": "black", "dur": d}, d, label)

    def card(self, kind, dur, **kw):
        d = fr(dur)
        it = {"type": "card", "card": kind, "dur": d, **kw}
        self._add(it, d, f"card {kind}")

    def shot(self, n, a=0.12, to=None, dur=None, t=None, frame=None, move=None, fx=None, restore=None,
             expo=0.0, wb=None, freeze=0.0, shadow=0.0, fade_in=0.0, fade_out=0.0,
             nat=True, nat_db=0.0, nat_lvl=None, lead=0.0, tail=0.0, voice=False, caps=(), note=""):
        start, ln, kind = SHOTS[n]
        s_in = src_t(t) if t is not None else start + a
        end_ok = start + ln - 0.08
        t_end = fr(self.anchor(to)) if to is not None else fr(self.t + dur)
        d = round(t_end - self.t, 4)                      # time this item occupies after any dissolve
        live = round(d + shadow - freeze, 4)              # source seconds actually played
        if d < 0.4:
            self.errors.append(f"#{n} {note}: only {d:.2f}s before its anchor {to}")
        if s_in + live > end_ok + 1e-6:
            self.errors.append(f"#{n} {note}: needs {live:.2f}s of source, has {end_ok - s_in:.2f}s "
                               f"(over by {s_in + live - end_ok:.2f})")
        if s_in < start - 1e-6:
            self.errors.append(f"#{n}: in-point before the shot starts")
        it = {"type": "shot", "src": "m", "in": round(s_in, 3), "out": round(s_in + live, 3)}
        if frame:
            it["frame"] = frame
        if restore:
            it["restore"] = restore
        if move is None and kind.startswith("static"):
            p = min(0.06, 0.008 * d)                    # a slow push keeps a static frame alive (Dec 13: 2x)
            move = {"s0": 1.0, "s1": round(1.0 + p, 4)} if n % 2 else {"s0": round(1.0 + p, 4), "s1": 1.0}
        if move:
            it["move"] = move
        if fx:
            it["fx"] = fx
        if expo:
            it["exposure"] = expo
        if wb:
            it["wb"] = wb
        if freeze:
            it["freeze_tail"] = freeze
        if shadow:
            it["trans_in"] = {"type": "shadow", "dur": shadow}
        if fade_in:
            it["fade_in"] = fade_in
        if fade_out:
            it["fade_out"] = fade_out
        t_pic = self.t - shadow                         # where this shot's first frame sits
        if not nat:
            self.sfx.append({"gen": "wind", "args": {"seconds": round(d + shadow + 1.6, 2), "intensity": 0.3,
                                                      "seed": n}, "at": round(t_pic - 0.8, 3), "gain_db": -9,
                             "fade_in": 0.8, "fade_out": 0.8})
        if nat:
            if nat_lvl is not None:                     # level this shot's own sound to a target RMS
                nat_db = level_to(s_in - CLEAN_T0 - CLEAN_LAG, live, nat_lvl, nat_db)
            self.nat.append({"file": CLEAN, "src_in": round(s_in - CLEAN_T0 - CLEAN_LAG, 4), "at": round(t_pic, 4),
                             "dur": round(live, 4), "gain_db": nat_db, "lead": max(lead, shadow),
                             "tail": tail, **({"eq": "voice"} if voice else {})})
        for c0, c1, text in caps:
            a0, a1 = t_pic + (src_t(c0) - s_in), t_pic + (src_t(c1) - s_in)
            self.caps.append({"t0": round(a0, 3), "t1": round(min(a1, t_pic + live + freeze + tail), 3), "text": text,
                              "kind": "voice"})
        self._add(it, d, f"#{n} {note}".strip())
        self.rows[-1] = self.rows[-1] + (s_in, live, to or f"dur {dur}")

    def group(self, specs, to=None, dur=None, **common):
        """Several shots sharing one span (up to an anchor, or for dur). The span is shared out
        by weight (w, default 1) and capped by each shot's usable source; the last shot takes
        the remainder so the cut lands exactly on the anchor."""
        t_end = fr(self.anchor(to)) if to is not None else fr(self.t + dur)
        total = t_end - self.t
        items = [dict(s) if isinstance(s, dict) else {"n": s} for s in specs]
        avail, w = [], []
        for s in items:
            start, ln, _ = SHOTS[s["n"]]
            s_in = src_t(s["t"]) if "t" in s else start + s.get("a", 0.12)
            avail.append(start + ln - 0.08 - s_in + s.get("freeze", 0.0) - s.get("shadow", 0.0))
            w.append(s.pop("w", 1.0))
        import math
        tot_f = int(round(total * FPS))
        av_f = [max(0, int(math.floor(a * FPS + 1e-6))) for a in avail]
        out, idx, rem = [0.0] * len(items), list(range(len(items))), float(tot_f)
        while idx:
            ws = sum(w[i] for i in idx)
            capped = [i for i in idx if av_f[i] < rem * w[i] / ws]
            if not capped:
                for i in idx:
                    out[i] = rem * w[i] / ws
                break
            for i in capped:
                out[i] = float(av_f[i])
                rem -= av_f[i]
                idx.remove(i)
        frames = [int(math.floor(o)) for o in out]
        left = tot_f - sum(frames)
        order = sorted(range(len(items)), key=lambda i: -(out[i] - frames[i]))
        for i in order * 2:                         # hand out the leftover frames where there is room
            if left <= 0:
                break
            if frames[i] < av_f[i]:
                frames[i] += 1
                left -= 1
        if sum(av_f) < tot_f:
            self.errors.append(f"group {[s['n'] for s in items]}: needs {total:.2f}s, has {sum(av_f) / FPS:.2f}s "
                               f"(short by {(tot_f - sum(av_f)) / FPS:.2f})")
            frames[-1] += tot_f - sum(frames)
        for s, f in zip(items, frames):
            self.shot(**{**common, **s}, dur=f / FPS)

    def starts(self, k):
        """Start times of the last k timeline items."""
        return [r[0] for r in self.rows[-k:]]

    # -- punctuation: picture and sound land together ---------------------------------
    def ev(self, **e):
        self.events.append({k: (round(v, 3) if isinstance(v, float) else v) for k, v in e.items()})

    def snd(self, gen, at, gain_db=0.0, **args):
        self.sfx.append({"gen": gen, "args": args, "at": round(at, 3), "gain_db": gain_db})

    def hit(self, t, size=1.0, flash=True, shake=True, dip=True, sub=False, boom=False):
        """A junction hit: a white flash peaking on t, the frame jolts, a cinematic hit,
        and the music ducks out of its way for a beat."""
        seed = int(t * 10) % 97
        if flash:
            self.ev(type="flash", t=t, attack=0.03, hold=0.04, decay=0.28 + 0.18 * size, peak=min(1.0, 0.55 + 0.4 * size))
        if shake:
            self.ev(type="shake", t=t, dur=0.45 + 0.2 * size, amp=7.0 * size, rot=0.25 * size, seed=seed)
        self.snd("hit", t - 0.004, level_db=round(-10.0 + 5.0 * (size - 1.0), 1), seed=seed, tail=2.6 + size)
        if sub:
            self.snd("sub_drop", t, level_db=-13.0, seed=seed)
        if boom:
            self.snd("boom", t, level_db=-15.0, seed=seed)
        if dip:
            self.dips.append({"t": round(t, 3), "depth_db": round(5.0 * size, 1), "release": 1.1})

    def riser_into(self, t, dur=2.0, level_db=-16.0):
        self.snd("riser", t - dur, dur=round(dur, 3), level_db=level_db, seed=int(t * 10) % 31)

    def swoosh(self, t, kind="crash", dur=0.22, level_db=-6.5, direction=1, flash=0.0):
        """A transition through the cut at t: a crash zoom or a whip pan, with air moving."""
        if kind == "crash":
            self.ev(type="crash", t=t, dur=dur, amt=0.16, blur=0.10)
        elif kind == "whip":
            self.ev(type="whip", t=t, dur=dur, dir=direction, blur=0.12)
        if flash:
            self.ev(type="flash", t=t, attack=0.05, hold=0.0, decay=0.22, peak=flash)
        self.snd("whoosh", t - 0.70 * 0.64, dur=0.7, level_db=level_db, direction=direction, peak=0.64,
                 seed=int(t * 10) % 53)

    def text(self, t0, t1, text, sound=True, **kw):
        self.ev(type="text", t0=t0, t1=t1, text=text, **kw)
        if sound:
            self.snd("text_hit", t0 + 0.02, level_db=-11.0, seed=int(t0 * 10) % 41)

    def throw(self, a0, a1, **kw):
        """Echo + hall on the narration between two anchors (the last word of a key line)."""
        self.vo_fx.append({"type": "throw", "t0": round(self.anchor(a0), 3), "t1": round(self.anchor(a1), 3), **kw})

    # -- sound -----------------------------------------------------------------------
    def cue(self, key, at, src_in=0.0, dur=None, fade_in=2.0, fade_out=3.0, gain_db=0.0, duck_db=10.0):
        c = {"file": MUSIC[key], "src_in": src_in, "at": round(at, 3), "fade_in": fade_in, "fade_out": fade_out,
             "gain_db": gain_db, "duck_db": duck_db}
        if dur is not None:
            c["dur"] = round(dur, 3)
        self.music.append(c)

    def dry_line(self, a, b, **kw):
        self.dry.append({"start": round(a, 3), "end": round(b, 3), **kw})

    def mute(self, a, b):
        self.silence.append([round(a, 3), round(b, 3)])

    def duck(self, t0, t1, depth_db=9.0, attack=0.6, release=1.2):
        """The music steps back (not out) from t0 to t1: under voices in the footage, or a held moment."""
        self.dips.append({"t": round(t0 + attack, 3), "depth_db": depth_db, "attack": attack,
                          "hold": round(max(0.0, t1 - t0 - attack), 3), "release": release})


# Callout circles on the frozen crate (#10), measured on the freeze frame: (cx, cy, r) as
# fractions of the frame (r of its height)
CIRC_M = (0.41, 0.50, 0.13)     # the pale chick, centre left
CIRC_F = (0.685, 0.375, 0.075)  # the brown chick, upper right
CIRC_CRATE = (0.53, 0.50, 0.17)  # the face behind the crate bars (#326), measured on its freeze frame


# ======================================================================================
def build():
    c = Cut()
    G = c.group
    NIGHT, WEB = "night", "web"
    LABEL_BL = [0.10, 0.0, 0.80]      # label bottom-left (y > 0.82): keep the top 80 %
    LABEL_TL = [0.10, 0.15, 0.80]     # label top-left (y < 0.13)
    PILLAR = [0.13, 0.14, 0.74]       # 4:3 hidden camera in a 16:9 frame (bars at x < 0.11, > 0.89)
    GREY = {"mono": 1.0}

    def drain(a, b, t0=0.0, t1=1.2):
        return {"mono": {"from": a, "to": b, "start": t0, "end": t1}}

    # ---------------------------------------------------------------- COLD OPEN ----
    # Rebuilt Dec 13 after feedback ("no motion graphics, no flashes, abrupt music, boring"):
    # a riser out of black, four flash-cut glimpses of what is coming, a burn-out to black,
    # then the one quiet line, a freeze, and the title on a hit.
    c.set_part("cold")
    c.black(1.6, "riser")
    c.mark("tease")
    t0 = c.t
    c.riser_into(t0, 1.6, level_db=-11.0)
    c.shot(55, a=0.06, dur=0.96, expo=0.10, move={"s0": 1.0, "s1": 1.12, "easing": "out"},
           note="tease: an eye behind the wire")
    c.hit(t0, 1.2)
    t1 = c.t
    c.shot(314, a=0.30, dur=1.24, restore=NIGHT, fx={"mono": 0.35, "grain": 0.03}, nat_db=-3,
           note="tease: the night catch")
    c.swoosh(t1, "crash", flash=0.8)
    t2 = c.t
    c.shot(51, a=1.16, dur=1.0, frame=[0.11, 0.0, 0.78], expo=0.2, note="tease: battery cages")  # past the source fade-in
    c.swoosh(t2, "whip", flash=0.85, direction=1)
    t3 = c.t
    c.shot(24, a=0.10, dur=1.04, fx={"mono": 0.6}, note="tease: the belt to the grinder")
    c.swoosh(t3, "crash", flash=0.8)
    c.ev(type="rgb", t=t3 + 0.62, dur=0.2, px=7)
    c.snd("glitch", t3 + 0.62, level_db=-25.0, dur=0.32)
    t4 = c.t
    c.black(1.0, "burn-out")
    c.hit(t4, 1.5, shake=False, sub=True)                      # the light burns out to black
    c.snd("ring", t4 + 0.15, dur=3.2, level_db=-40.0)
    c.mark("huddle")
    c.say("cold", lead=0.35)
    c.shot(18, a=0.30, to="W0:where-0.06", fx={"breath": 0.004}, nat_db=-4,
           move={"s0": 1.0, "s1": 1.07}, note="the huddle")
    c.throw("W0:bring-0.02", "E0+0.05", delay=0.36, fb=0.45, wet_db=-8.0)
    # one chick: the frame stops, a flash, the colour leaves
    d9 = fr(c.anchor("E0+1.6")) - c.t
    fz = round(d9 - 1.1, 2)
    c.shot(9, a=0.30, to="E0+1.6", freeze=fz, nat_db=-4, fx={"mono": {"from": 0.0, "to": 1.0, "start": round(d9 - fz, 2),
                                                                     "end": round(d9 - fz + 0.35, 2)}},
           note="one chick, frozen")
    t_fz = c.t - fz
    c.ev(type="flash", t=t_fz, attack=0.02, hold=0.03, decay=0.45, peak=0.9)
    c.ev(type="punch", t=t_fz, amt=0.07, attack=0.25, until=c.t)
    c.snd("flash_pop", t_fz - 0.25, level_db=-14.0)
    c.snd("shutter", t_fz - 0.01, level_db=-9.5)
    c.snd("boom", t_fz, level_db=-15.0)
    c.mark("junction")

    # ---------------------------------------------------------------- HATCHERY -----
    c.set_part("one")
    c.mark("card_hens")
    c.mark("hatchery")
    t_t = c.t
    c.riser_into(t_t + 0.05, 1.2, level_db=-12.0)
    c.hit(t_t + 0.05, 0.8, shake=False, boom=True)
    c.ev(type="chapter", t0=t_t + 0.05, t1=t_t + 3.3, kicker="part one  ·  egg-laying hens", title="the hatchery")
    c.ev(type="dim", t0=t_t, t1=t_t + 3.5, ramp=0.6, amount=0.42, blur=0.010)
    c.say("h1", lead=2.4)
    c.shot(3, a=0.12, to="W0:machine+0.05", nat=False, note="aerial: the hatchery (title)")
    c.swoosh(c.t, "crash", flash=0.45)
    # Green fluorescent tubes. wb multiplies after the LUT, so these are solved from measured
    # wall patches (LUT output) to land white tiles near-neutral, a touch cool: clinical, not pink.
    FLUO = [1.09, 0.90, 0.976]
    WB15, WB16, WB10 = [1.09, 0.90, 0.976], [1.17, 0.90, 1.0], [1.01, 1.0, 0.94]
    G([6, 4, 5, {"n": 8, "a": 0.08}, {"n": 7, "w": 1.6, "wb": FLUO}], to="L2-0.10")
    c.text(c.anchor("W1:thousands-0.05"), c.anchor("E1+0.5"), "THOUSANDS AT A TIME", anim="rise", size=0.05,
           pos=[0.5, 0.80], sound=False)
    c.snd("swish", c.anchor("W1:thousands-0.25"), level_db=-10.0)
    t_d1 = c.t
    G([{"n": 15, "wb": WB15}, {"n": 16, "a": 0.2, "wb": WB16}], to="L3-0.10")
    c.text(t_d1 + 0.05, c.anchor("E2+0.3"), "DAY 1", anim="pop", size=0.15)
    c.ev(type="flash", t=t_d1 + 0.05, attack=0.03, hold=0.0, decay=0.25, peak=0.35)
    G([17, 19], to="L4-0.10")
    # "The males have been bred a different shade." - the frame stops; the yellow one is circled
    d10 = fr(c.anchor("L5-0.10")) - c.t
    live10 = 1.0
    c.shot(10, a=0.30, to="L5-0.10", freeze=round(d10 - live10, 2), wb=WB10, note="the crate, frozen: male/female")
    t_c = c.t - (d10 - live10)
    c.ev(type="flash", t=t_c, attack=0.02, hold=0.02, decay=0.3, peak=0.6)
    c.snd("shutter", t_c - 0.01, level_db=-7.5)
    c.ev(type="circle", t0=t_c + 0.15, t1=c.t + 0.05, cx=CIRC_M[0], cy=CIRC_M[1], r=CIRC_M[2], label="male", side=-1)
    c.ev(type="circle", t0=t_c + 0.55, t1=c.t + 0.05, cx=CIRC_F[0], cy=CIRC_F[1], r=CIRC_F[2], label="female", side=1)
    c.snd("swish", t_c + 0.1, level_db=-11.0)
    c.snd("swish", t_c + 0.5, level_db=-11.0, direction=-1)
    c.shot(21, a=0.10, to="B-0.40", note="the yellow ones")
    c.mark("h2")
    c.say("h2", lead=0.0)
    c.shot(32, a=0.30, to="L1-0.08", note="a chick on the belt")
    c.swoosh(c.t, "whip", direction=-1, level_db=-8.5)
    c.shot(20, a=0.10, to="L2-0.10", restore=WEB, wb=FLUO, note="the other belt")
    t_w = c.anchor("W1:waste-0.02")
    c.text(t_w, c.anchor("E1+0.85"), "WASTE", anim="pop", size=0.17)
    c.hit(t_w, 0.9)
    c.throw("W1:waste-0.03", "E1+0.05", delay=0.33, fb=0.42, wet_db=-8.0)
    G([23, 29], to="L3-0.08")
    t_l3 = c.anchor("L3")
    G([24, {"n": 22, "fx": drain(0.0, 0.6, 0.3, 1.6)}], to="E3+0.30")
    c.riser_into(c.t, c.t - t_l3 + 0.2, level_db=-16.0)  # long: tops out level with the others
    c.mark("grinder")
    # the grinder: grey, blurred (it is shown, not displayed), letterboxed; a hit, then the ring
    t_g = c.t
    G([25, 27, {"n": 28, "a": 0.06}, {"n": 30, "a": 3.0, "w": 1.2}], dur=5.2, fx=GREY, nat_db=2)
    g0 = c.starts(4)
    c.hit(t_g, 1.4, sub=True)
    c.ev(type="censor", t0=t_g, t1=g0[3] + 0.04, sigma=0.010, ramp=0.15, dark=0.15, desat=1.0)
    c.ev(type="censor", t0=g0[3] - 0.04, t1=c.t, sigma=0.030, ramp=0.1, dark=0.3, desat=1.0)
    c.ev(type="letterbox", t0=t_g, t1=c.t + 1.0, ramp=0.5)
    c.snd("ring", t_g + 0.25, dur=4.5, level_db=-37.0)
    c.snd("heartbeat", t_g + 0.4, seconds=5.5, bpm_start=58.0, bpm_end=52.0, level_db=-21.0)
    c.mark("h3")
    c.say("h3", lead=0.7)
    c.shot(33, a=0.30, to="L1-0.10", fx=GREY, note="the empty grate")
    t_tm = c.anchor("W0:Twelve-0.08")
    c.ev(type="dim", t0=t_tm - 0.3, t1=c.anchor("E0+0.9"), ramp=0.4, amount=0.35, blur=0.004)
    c.ev(type="counter", t0=t_tm, t1=c.anchor("E0+0.9"), value=12000000, count=1.5,
         sub="male chicks  ·  every year  ·  Australia", pos=[0.5, 0.45], size=0.13)
    c.snd("ticks", t_tm, seconds=1.5, bpm=780.0, level_db=-20.0, accel=-0.75)
    c.snd("text_hit", t_tm + 1.5, level_db=-11.0)
    G([{"n": 47, "a": 0.08, "fx": drain(1.0, 0.0, 0.0, 1.6)}, {"n": 46, "a": 0.10}], to="W1:Caged-0.04", nat=False)
    t_k = c.t
    c.shot(64, a=0.06, to="W1:Free-0.04", nat_db=-3, expo=0.2, note="caged")
    t_f = c.t
    c.shot(112, a=0.30, to="W1:Organic-0.04", nat=False, note="free range")
    t_o = c.t
    c.shot(44, a=0.10, to="L2-0.10", nat=False, note="organic")
    c.ev(type="words", items=[{"t": t_k, "text": "CAGED"}, {"t": t_f, "text": "FREE RANGE"},
                              {"t": t_o, "text": "ORGANIC"}], t1=c.t + 0.1, size=0.075, gap=0.11)
    # the sheds are near-white from the air: pull the picture down under the stack so it reads
    c.ev(type="dim", t0=t_k - 0.2, t1=c.t + 0.1, ramp=0.35, amount=0.40, blur=0.0015)
    for tt in (t_k, t_f, t_o):
        c.ev(type="flash", t=tt, attack=0.03, hold=0.0, decay=0.2, peak=0.4)
        c.snd("text_hit", tt + 0.01, level_db=-11.0, seed=int(tt * 10) % 41)
    c.shot(31, a=0.20, to="L3-0.10", note="the females go on")
    G([{"n": 35, "a": 1.08}, {"n": 37, "a": 0.30, "w": 1.5}], to="L4-0.08")  # 35 opens on black + a fade in the source
    t_b = c.t
    c.shot(38, a=0.12, to="L5-0.10", note="debeaking")
    c.ev(type="punch", t=t_b + 0.4, amt=0.06, attack=0.5, until=c.t)
    c.ev(type="lower", t0=t_b + 0.3, t1=c.t - 0.1, title="beak trimming", sub="at the hatchery")
    c.snd("swish", t_b + 0.3, level_db=-10.0)
    G([{"n": 39, "restore": WEB, "wb": [1.04, 0.94, 1.08]}, {"n": 40, "a": 0.50}], to="W5:driven-0.05")  # 39: green tubes (measured)
    c.mark("driven")
    c.swoosh(c.t, "whip", direction=1, level_db=-6.0, flash=0.3)
    c.throw("W5:driven-0.03", "E5+0.05", delay=0.36, fb=0.4, wet_db=-9.0)
    c.shot(45, a=0.10, to="B-0.05", nat=False, note="aerial: egg farms")
    # ---------------------------------------------------------------- CAGES --------
    # Rebuilt Dec 13 in the open's language (feedback: "no flashes, no motion graphics, the
    # music cuts, it shows the graphic scenes"): a chapter title on a hit, the numbers as
    # graphics, the dead grey and soft behind black bars, a freeze on the workers' last word.
    c.set_part("two")
    c.mark("cages")
    t_p2 = c.t
    c.riser_into(t_p2 + 0.05, 1.4, level_db=-13.0)
    c.hit(t_p2 + 0.05, 0.8, shake=False, boom=True)
    c.ev(type="chapter", t0=t_p2 + 0.05, t1=t_p2 + 3.1, kicker="part two  ·  egg-laying hens", title="the cages")
    c.ev(type="dim", t0=t_p2, t1=t_p2 + 3.3, ramp=0.6, amount=0.42, blur=0.010)
    c.shot(48, a=0.10, dur=3.2, nat=False, note="aerial: sheds (title)")
    c.say("c1", lead=-0.3)
    E = {"expo": 0.2}
    # "Two in every three will live in a cage." - the rows, then the eye from the tease, paid off
    G([{"n": 51, "a": 1.16, "frame": [0.11, 0.0, 0.78], "w": 1.5}, {"n": 60, "a": 0.06}, {"n": 61, "a": 0.04}],
      to="W0:cage-0.06", **E)                      # 51 opens on a fade from black in the source: in past it
    t_eye = c.t
    c.text(c.anchor("W0:Two-0.04"), t_eye - 0.12, "2 IN 3", sub="will live in a cage", anim="pop", size=0.15)
    c.ev(type="dim", t0=c.anchor("W0:Two-0.25"), t1=t_eye - 0.05, ramp=0.3, amount=0.30, blur=0.002)
    c.shot(55, a=0.06, dur=0.96, expo=0.10, move={"s0": 1.0, "s1": 1.10, "easing": "out"}, note="an eye behind the wire")
    c.swoosh(t_eye, "crash", flash=0.55, level_db=-7.0)
    # "Up to a hundred thousand birds to a shed."
    G([{"n": 53, "a": 0.06}, {"n": 91, "a": 0.20, "w": 1.6}], to="L2-0.08", **E)
    t_n = c.anchor("L1+0.05")
    c.ev(type="counter", t0=t_n, t1=c.anchor("E1+0.55"), value=100000, count=1.5, sub="birds to a shed",
         pos=[0.5, 0.45], size=0.12)
    c.ev(type="dim", t0=t_n - 0.25, t1=c.anchor("E1+0.55"), ramp=0.35, amount=0.32, blur=0.003)
    c.snd("ticks", t_n, seconds=1.5, bpm=720.0, level_db=-21.0, accel=-0.75)
    c.snd("text_hit", t_n + 1.5, level_db=-11.0)
    # "Each one gets less floor than a sheet of paper." - a sheet's outline drawn over them
    c.shot(68, a=0.30, to="L3-0.08", note="less than a sheet of paper", **E)
    t_r = c.anchor("W2:sheet-0.45")
    c.ev(type="rect", t0=t_r, t1=c.anchor("E2+0.9"), cx=0.5, cy=0.53, w=0.30, h=0.42, label="a sheet of paper")
    c.snd("swish", t_r, level_db=-10.0)
    # "They cannot spread their wings." - the frame closes in
    t67 = c.t
    c.shot(67, a=0.20, to="L4-0.08", note="cannot spread their wings", **E)
    c.ev(type="punch", t=t67, amt=0.07, attack=2.0, until=c.t)
    # "They lay almost every day. Three hundred eggs a year." / "A wild hen lays about a dozen."
    G([69, 71], to="W4:Three-0.05", **E)
    t3 = c.t
    c.shot(72, a=0.20, to="L5-0.08", expo=0.15, note="eggs, rolling")
    G([{"n": 73, "a": 0.06}, {"n": 66, "a": 0.06}, {"n": 58, "a": 0.06}], to="L6-0.08", **E)
    t12 = c.anchor("W5:dozen-0.45")
    t_e5 = c.anchor("E5+0.6")
    c.ev(type="counter", t0=t3, t1=t_e5, value=300, count=1.1, sub="eggs a year  ·  caged", pos=[0.32, 0.45], size=0.12)
    c.ev(type="counter", t0=t12, t1=t_e5, value=12, count=0.6, sub="eggs a year  ·  wild", pos=[0.68, 0.45],
         size=0.12, color="ash")
    c.ev(type="dim", t0=t3 - 0.2, t1=t_e5, ramp=0.35, amount=0.32, blur=0.003)
    c.snd("ticks", t3, seconds=1.1, bpm=600.0, level_db=-22.0, accel=-0.75)
    c.snd("text_hit", t3 + 1.1, level_db=-11.0)
    c.snd("text_hit", t12 + 0.6, level_db=-12.0, seed=7)
    # "Their feathers fall out." / "Their combs turn pale." - the colour goes with the comb
    G([75, 76], to="L7-0.08", **E)
    G([78, 77, {"n": 87, "fx": drain(0.0, 0.8, 0.1, 0.8)}], to="B-0.60", **E)
    c.mark("c2")
    c.say("c2", lead=-0.2)
    # "Some die in the cage." / "The others go on living on top of them." - the dead, grey and soft
    t_c2 = c.t
    G([{"n": 80, "a": 0.06}, {"n": 86, "a": 0.06}, {"n": 89, "a": 0.06}], to="L1-0.08", fx=GREY, **E)
    G([90, 74, {"n": 88, "a": 0.06}], to="L2-0.08", fx=GREY, **E)
    t_pit = c.t
    # "The ones that get out of the cages die in the waste below." / "No one comes for them."
    G([{"n": 92, "w": 1.3}, 93, 95], to="L3-0.08", fx={"mono": 0.75}, **E)
    G([96, {"n": 97, "w": 2}], to="B+0.20", fx={"mono": 0.8}, expo=0.25)
    c.hit(t_c2, 0.9, shake=False, sub=True)
    c.ev(type="censor", t0=t_c2, t1=t_pit + 0.05, sigma=0.009, ramp=0.2, dark=0.15, desat=1.0)
    c.ev(type="letterbox", t0=t_c2 - 0.1, t1=c.t + 0.2, ramp=0.5)
    c.snd("heartbeat", t_c2 + 0.3, seconds=7.0, bpm_start=56.0, bpm_end=50.0, level_db=-22.0)
    c.throw("W3:for-0.02", "E3+0.05", delay=0.38, fb=0.45, wet_db=-8.0)
    c.mark("c3")
    c.say("c3", lead=0.0)
    # "At eighteen months, they are spent." / "They are pulled out of the cages and stuffed into crates."
    c.shot(98, a=0.30, to="L1-0.08", expo=0.15, fx=drain(0.8, 0.3, 0.0, 1.5), note="spent")
    t18 = c.anchor("W0:eighteen-0.04")
    c.text(t18, c.anchor("E0+0.5"), "18 MONTHS", anim="pop", size=0.13)
    c.ev(type="flash", t=t18, attack=0.03, hold=0.0, decay=0.25, peak=0.35)
    t_hc = c.t
    G([{"n": 100, "a": 0.06}, {"n": 101, "a": 0.06}, {"n": 102, "a": 0.06}], to="E1+0.0", frame=PILLAR, restore=WEB,
      fx={"mono": 0.3})
    c.ev(type="rgb", t=t_hc, dur=0.22, px=8)
    c.snd("glitch", t_hc - 0.02, level_db=-24.0, dur=0.3)
    c.ev(type="lower", t0=t_hc + 0.25, t1=c.t - 0.15, title="hidden camera", sub="catching spent hens")
    c.snd("swish", t_hc + 0.25, level_db=-10.0)
    c.mark("quotes1")
    # the workers' own words, under hidden camera (Dominion's subtitles cropped out; recaptioned)
    c.shot(103, a=0.05, dur=0.80, frame=PILLAR, restore=WEB, fx={"mono": 0.3}, voice=True, nat_lvl=-27.0,
           note="hidden camera")
    # ... and the frame stops on the last word: a living freeze that drains while the narrator speaks
    c.shot(104, t="28:09.32", dur=8.96 + 3.2, freeze=3.2, frame=[0.13, 0.16, 0.74], restore=WEB,
           fx=drain(0.3, 1.0, 9.0, 11.0), voice=True, nat_lvl=-21.0, tail=0.45, note="their bones / freeze",
           caps=[("28:08.99", "28:11.06", "how often do their bones break?"),
                 ("28:11.41", "28:13.26", "every time I've got one they're broken."),
                 ("28:13.64", "28:14.84", "every single time."),
                 ("28:16.48", "28:18.63", "stop your whinging or I'll break your other leg.")])
    t_fz2 = c.t - 3.2
    c.ev(type="flash", t=t_fz2, attack=0.02, hold=0.03, decay=0.45, peak=0.8)
    c.ev(type="punch", t=t_fz2, amt=0.06, attack=0.3, until=c.t)
    c.snd("shutter", t_fz2 - 0.01, level_db=-9.5)
    c.snd("boom", t_fz2, level_db=-15.0)
    c.duck(c.marks["quotes1"] - 0.4, t_fz2, depth_db=9.0)       # the music steps back for their voices
    c.mark("c4")
    c.say("c4", lead=-3.0)
    c.throw("W0:handling-0.03", "E0+0.05", delay=0.36, fb=0.42, wet_db=-9.0)
    # "Then they are gassed, or trucked to slaughter." / "New hens take their place."
    t_bag = c.t
    G([106, {"n": 105, "a": 0.10}], to="W1:or-0.05", fx=GREY)
    c.ev(type="censor", t0=t_bag, t1=c.t + 0.05, sigma=0.008, ramp=0.15, dark=0.12, desat=1.0)
    c.ev(type="letterbox", t0=t_bag - 0.1, t1=c.t + 0.2, ramp=0.4)
    c.snd("boom", c.anchor("W1:gassed-0.02"), level_db=-15.0)
    t_tr = c.t
    G([{"n": 107, "fx": drain(0.9, 0.2, 0.0, 1.0)}, 136], to="L2-0.08")
    c.swoosh(t_tr, "whip", direction=1, level_db=-7.0)
    G([108, 109], to="W2:take-0.05")
    t_new = c.t
    c.shot(41, a=0.06, to="B-0.30", note="new hens")              # the source fades out at its end
    c.swoosh(t_new, "crash", flash=0.45, level_db=-8.0)

    # ---------------------------------------------------------------- FREE RANGE ---
    c.mark("free")
    c.say("f1", lead=0.3)
    t_fr = c.t
    c.shot(110, a=0.20, to="W0:bigger-0.05", frame=[0.0, 0.15, 0.85], nat=False, note="aerial: free range")
    c.ev(type="lower", t0=t_fr + 0.3, t1=c.t + 0.6, title="free range", sub="egg-laying hens")
    c.snd("swish", t_fr + 0.3, level_db=-10.0)
    c.shot(113, a=0.20, to="L1-0.08", note="the shed")
    # "A hen can know about a hundred faces." / "Here, there are thousands."
    G([119, 116], to="L2-0.08")
    t_fc = c.anchor("W1:hundred-0.40")
    c.ev(type="counter", t0=t_fc, t1=c.anchor("E1+0.4"), value=100, count=0.8, sub="faces a hen can know",
         pos=[0.5, 0.45], size=0.12)
    c.ev(type="dim", t0=t_fc - 0.2, t1=c.anchor("E1+0.4"), ramp=0.3, amount=0.30, blur=0.003)
    c.snd("text_hit", t_fc + 0.8, level_db=-12.0)
    t_th = c.t
    c.shot(118, a=0.10, to="L3-0.08", note="thousands")
    c.swoosh(t_th, "crash", flash=0.5, level_db=-7.0)
    c.text(c.anchor("W2:thousands-0.04"), c.anchor("E2+0.5"), "THOUSANDS", anim="pop", size=0.14)
    # "The weak are pecked by the others, with nowhere to go."
    t_pk = c.t
    G([122, 123], to="L4-0.08")
    c.ev(type="punch", t=t_pk, amt=0.05, attack=2.2, until=c.t)
    # "They are sent to slaughter at eighteen months too." / "A hen can live ten years."
    t_sl = c.t
    c.shot(145, a=0.40, to="L5-0.08", fx=GREY, nat_db=-4, note="shackle line")
    c.ev(type="letterbox", t0=t_sl - 0.1, t1=c.t + 0.2, ramp=0.4)
    c.shot(120, a=0.10, to="B+0.05", note="ten years")
    t_bar = c.anchor("W4:eighteen-0.6")
    c.ev(type="bar", t0=t_bar, t1=c.anchor("E5+0.7"), left="hatched", right="10 years",
         **{"from": 0.0, "to": 18.0}, unit="months", dur=1.2, decimals=0, fill=0.15)
    c.snd("swish", t_bar, level_db=-11.0)
    c.snd("text_hit", t_bar + 1.5, level_db=-11.0)
    c.black(0.6)

    # ---------------------------------------------------------------- THE SHEDS ----
    c.set_part("three")
    c.mark("card_meat")
    t_p3 = c.t
    c.riser_into(t_p3 + 0.05, 1.6, level_db=-13.0)
    c.hit(t_p3 + 0.05, 0.8, shake=False, boom=True)
    c.ev(type="chapter", t0=t_p3 + 0.05, t1=t_p3 + 3.3, kicker="part three  ·  meat chickens", title="the sheds")
    c.ev(type="dim", t0=t_p3, t1=t_p3 + 3.5, ramp=0.6, amount=0.42, blur=0.010)
    c.mark("s1")
    c.say("s1", lead=2.6)
    c.shot(152, a=1.00, to="L1-0.08", note="another breed (title)")
    # "They are built to grow, and fast."
    c.shot(267, a=0.12, to="W1:fast-0.04", note="built to grow")
    c.swoosh(c.t, "crash", flash=0.4, level_db=-7.0)
    c.shot(268, a=0.12, to="L2-0.08", note="and fast")
    # "Their hatchery has a grinder too. And a gas box." / "For the ones not expected to reach weight."
    G([{"n": 154, "frame": [0.10, 0.0, 0.80]}, {"n": 155, "frame": [0.10, 0.0, 0.80]}], to="W2:And-0.05", nat=False)
    t_gb = c.t
    c.shot(160, a=0.20, to="L3-0.08", frame=[0.10, 0.15, 0.80], restore=WEB, note="the gas box")
    c.ev(type="rgb", t=t_gb, dur=0.18, px=6)
    c.snd("glitch", t_gb - 0.02, level_db=-26.0, dur=0.26)
    G([{"n": 161, "frame": [0.15, 0.15, 0.80]}, 162], to="E3+0.25")
    c.mark("ir")
    # the box, inside, in infrared: the same huddle as the opening. Held; a heartbeat slows and stops.
    t_ir = c.t
    c.shot(170, t="31:53.00", dur=9.6, restore=NIGHT, shadow=1.0, fx={"breath": 0.004}, nat_db=-6,
           move={"s0": 1.0, "s1": 1.06}, note="IR: inside the box")
    c.ev(type="lower", t0=t_ir + 0.4, t1=t_ir + 4.2, title="inside the gas box", sub="infrared camera")
    c.snd("swish", t_ir + 0.4, level_db=-11.0)
    c.snd("heartbeat", t_ir - 0.6, seconds=9.0, bpm_start=66.0, bpm_end=42.0, stop_at=7.6, level_db=-19.0)
    c.duck(t_ir - 1.0, c.t - 0.5, depth_db=8.0, attack=1.2, release=2.0)
    c.mark("ir_end")
    c.say("s1b", lead=-0.3)
    c.shot(179, a=0.10, to="E0+0.10", note="day-old chicks, crates")
    t_af = c.t
    c.shot(185, a=0.10, dur=3.6, nat=False, note="aerial: broiler sheds")
    c.swoosh(t_af, "whip", direction=-1, level_db=-7.0)
    c.ev(type="lower", t0=t_af + 0.35, t1=c.t - 0.1, title="a broiler farm", sub="meat chickens")
    c.snd("swish", t_af + 0.35, level_db=-11.0)
    c.mark("s2")
    c.say("s2", lead=0.2)
    # "Forty to sixty thousand to a shed."
    G([196, {"n": 209, "frame": LABEL_BL}], to="L1-0.08")
    c.text(c.anchor("W0:Forty-0.04"), c.anchor("E0+0.5"), "40,000 – 60,000", sub="to a shed", anim="pop", size=0.11)
    # "In the first week, hundreds die every day."
    G([197, 214, {"n": 200, "fx": drain(0.0, 0.8, 0.4, 1.4)}], to="L2-0.08")
    c.snd("heartbeat", c.anchor("L1-0.2"), seconds=5.0, bpm_start=60.0, bpm_end=54.0, level_db=-22.0, seed=9)
    # "The weak are killed by hand." - grey, soft, black bars, into the farmer's own words
    t_k = c.t
    G([{"n": 215, "restore": WEB}, {"n": 216, "restore": WEB}, 218], to="B+0.40", fx=GREY)
    g = c.starts(3)
    c.hit(t_k, 0.9, shake=False, sub=True)
    c.ev(type="censor", t0=g[1], t1=c.t + 0.05, sigma=0.009, ramp=0.15, dark=0.15, desat=1.0)
    c.ev(type="letterbox", t0=t_k - 0.1, t1=c.t + 0.4, ramp=0.5)
    c.mark("farmer")
    FARM = dict(restore=WEB, voice=True, nat_lvl=-21.0, fx={"mono": 0.25})
    t_fa = c.t
    c.shot(223, t="34:25.64", dur=4.48, frame=[0.14, 0.14, 0.72], note="the farmer",
           caps=[("34:25.62", "34:27.68", "I killed 465 in there."),
                 ("34:27.70", "34:30.20", "was near on 1000 birds I killed in 3 sheds.")], **FARM)
    c.shot(224, t="34:30.28", dur=5.76, frame=[0.14, 0.14, 0.72], note="the farmer",
           caps=[("34:30.22", "34:32.14", "it's not just the sick ones I kill."),
                 ("34:32.16", "34:34.55", "I kill stuff that still runs,"),
                 ("34:34.57", "34:36.13", "but I know it's no good.")], **FARM)
    t_neck = c.t
    FARM["fx"] = GREY
    c.shot(227, t="34:40.40", dur=5.32, frame=[0.12, 0.0, 0.72], note="by the neck",
           caps=[("34:40.47", "34:43.66", "but all I do is, I just grab them by the back of the neck...")], **FARM)
    c.shot(228, t="34:45.88", dur=2.24, frame=[0.12, 0.0, 0.72], note="no cheeping",
           caps=[("34:45.74", "34:47.91", "you know you've done it right cos there's no cheeping.")], **FARM)
    c.shot(229, t="34:48.32", dur=6.96, frame=[0.12, 0.0, 0.72], tail=0.3, note="can't chirp",
           caps=[("34:48.28", "34:49.28", "neck's broken."),
                 ("34:49.29", "34:50.29", "can't chirp."),
                 ("34:53.09", "34:55.46", "you know you've done it right when he can't chirp.")], **FARM)
    c.ev(type="censor", t0=t_neck, t1=c.t + 0.05, sigma=0.009, ramp=0.25, dark=0.12, desat=1.0)
    c.ev(type="letterbox", t0=t_neck - 0.3, t1=c.t + 0.4, ramp=0.5)
    c.snd("sub_drop", t_neck, level_db=-16.0)
    c.duck(t_fa - 0.3, c.t, depth_db=9.0)                        # the music steps back for his voice
    c.mark("farmer_end")
    t_wk = c.t
    c.shot(230, a=0.30, dur=4.0, frame=LABEL_BL, nat_db=-4, move={"s0": 1.0, "s1": 1.05}, note="one week old")
    c.text(t_wk + 0.4, c.t - 0.25, "ONE WEEK OLD", anim="rise", size=0.06, pos=[0.5, 0.80], sound=False)
    c.snd("swish", t_wk + 0.35, level_db=-11.0)
    c.mark("s3")
    c.say("s3", lead=-0.62)
    # "They fall, their bodies and faces lying flat, crushed straight into the dirt."
    c.shot(238, a=0.10, to="W0:their-0.05", note="they fall")
    c.shot(240, a=0.20, to="W0:crushed-0.05", note="lying flat")
    t_cr = c.t
    G([198, 203], to="L1-0.08")
    c.ev(type="flash", t=t_cr, attack=0.03, hold=0.0, decay=0.35, peak=0.35)
    c.ev(type="punch", t=t_cr, amt=0.05, attack=1.5, until=c.t)
    c.snd("boom", t_cr, level_db=-14.0)
    # "Their own siblings step over them, crawling across broken backs and deformed limbs."
    c.shot(247, a=0.20, to="W1:crawling-0.05", note="siblings step over")
    t_dd = c.t
    G([{"n": 251, "fx": GREY}, {"n": 241, "fx": GREY}, {"n": 239, "fx": {"mono": 0.6}}, {"n": 205, "fx": {"mono": 0.6}}],
      to="B+0.10")
    g = c.starts(4)
    c.ev(type="censor", t0=t_dd, t1=g[2] + 0.04, sigma=0.009, ramp=0.12, dark=0.12, desat=1.0)
    c.throw("W1:deformed-0.02", "E1+0.05", delay=0.38, fb=0.45, wet_db=-8.0)
    c.mark("s4")
    c.say("s4", lead=0.2)
    # "They grow until there is no floor left." / "The shed is not cleaned for weeks."
    c.shot(242, a=0.20, to="L1-0.08", frame=LABEL_TL, note="no floor left")
    c.shot(265, a=0.10, to="L2-0.08", note="not cleaned")
    # "The ammonia burns their skin."
    G([245, {"n": 249, "a": 0.06}, {"n": 250, "a": 0.06}], to="L3-0.08", fx={"mono": 0.7})
    g = c.starts(3)
    c.ev(type="censor", t0=g[1], t1=c.t + 0.04, sigma=0.008, ramp=0.12, dark=0.10, desat=0.8)
    # "Their lungs breathe heavily." - the frame breathes with them
    t_lu = c.t
    G([{"n": 270, "fx": drain(0.7, 0.2, 0.0, 1.2)}, 272], to="L4-0.08")
    c.ev(type="pulse", t0=t_lu, t1=c.t, bpm=36.0, depth=0.10, ramp=0.4)
    for k in range(2):
        c.snd("breath", t_lu + 0.25 + k * 1.65, kind="in", dur=0.85, level_db=-31.0, seed=6 + k)
        c.snd("breath", t_lu + 1.05 + k * 1.65, kind="out", dur=0.75, level_db=-33.0, seed=16 + k)
    # "Three kilograms in thirty-five days." - the growth, as a line
    t_35 = c.t
    c.shot(266, a=0.10, to="L5-0.08", note="35 days")
    c.ev(type="bar", t0=t_35 + 0.1, t1=c.t + 0.3, left="day 1", right="day 35", **{"from": 0.04, "to": 3.0},
         unit="kg", dur=1.8, decimals=2)
    c.snd("swish", t_35 + 0.1, level_db=-11.0)
    c.snd("ticks", t_35 + 0.4, seconds=1.8, bpm=480.0, level_db=-23.0, accel=0.5)
    c.snd("text_hit", t_35 + 2.2, level_db=-11.0)
    # "Their legs give way under it." / "Their hearts give out." - a heartbeat stops on the word
    c.shot(275, a=0.10, to="L6-0.08", fx={"mono": 0.4}, note="legs give way")
    t_ht = c.t
    c.shot(283, a=0.10, to="B+0.0", fx=drain(0.6, 1.0, 1.0, 1.8), note="hearts give out")
    t_out = c.anchor("W6:out+0.2")
    hb0 = t_ht - 3.5
    c.snd("heartbeat", hb0, seconds=6.0, bpm_start=66.0, bpm_end=52.0, stop_at=round(t_out - hb0 - 0.3, 2),
          level_db=-19.0, seed=12)
    c.ev(type="flash", t=t_out, attack=0.03, hold=0.03, decay=0.5, peak=0.40)
    c.snd("sub_drop", t_out, level_db=-15.0)
    c.mark("s5")
    c.say("s5", lead=0.0)
    # "They struggle to grasp onto life, holding out for a better future for themselves."
    c.shot(295, a=0.40, to="L1-0.10", frame=LABEL_TL, move={"s0": 1.0, "s1": 1.06}, note="holding out")
    # "A future that isn't coming." - the frame stops, the colour leaves
    c.shot(300, a=0.12, to="W1:that-0.05", frame=LABEL_TL, note="a future")
    d301 = fr(c.anchor("B+0.40")) - c.t
    fz301 = round(max(0.0, d301 - 1.0), 2)
    c.shot(301, a=0.12, to="B+0.40", freeze=fz301, frame=LABEL_TL, fx=drain(0.0, 1.0, 1.0, 1.5),
           note="that isn't coming (freeze)")
    t_fz3 = c.t - fz301
    c.ev(type="flash", t=t_fz3, attack=0.02, hold=0.02, decay=0.4, peak=0.55)
    c.ev(type="punch", t=t_fz3, amt=0.05, attack=0.3, until=c.t)
    c.snd("shutter", t_fz3 - 0.01, level_db=-9.5)
    c.throw("W1:coming-0.02", "E1+0.05", delay=0.40, fb=0.48, wet_db=-8.0)
    c.dips.append({"t": round(c.anchor("W1:that-0.1"), 3), "depth_db": 5.0, "attack": 0.4, "hold": 1.6, "release": 2.2})
    c.mark("s6")
    c.say("s6", lead=0.0)
    # "They are tired." / "They are hopeless."
    c.shot(299, a=0.20, to="L1-0.08", frame=LABEL_TL, fx={"mono": 0.3}, note="tired")
    G([{"n": 302, "a": 0.10}, 303], to="L2-0.08", frame=LABEL_TL, fx={"mono": 0.5})
    # "Under the approved label, they get a perch." / "Nothing else changes."
    c.shot(291, a=0.30, to="L3-0.08", frame=LABEL_TL, note="the approved label")
    c.text(c.anchor("W2:perch-0.04"), c.anchor("E2+0.6"), "A PERCH", anim="pop", size=0.09, pos=[0.5, 0.74])
    c.shot(309, a=0.10, to="B+0.15", frame=LABEL_TL, note="nothing else changes (the source fades out)")

    # ---------------------------------------------------------------- NIGHT --------
    c.set_part("night")
    c.mark("night")
    t_p4 = c.t
    c.riser_into(t_p4 + 0.05, 1.6, level_db=-13.0)
    c.hit(t_p4 + 0.05, 0.8, shake=False, boom=True)
    c.ev(type="chapter", t0=t_p4 + 0.05, t1=t_p4 + 2.9, kicker="part four  ·  meat chickens", title="the night")
    c.ev(type="dim", t0=t_p4, t1=t_p4 + 3.1, ramp=0.6, amount=0.42, blur=0.010)
    c.say("n1", lead=1.4)
    c.shot(260, a=0.10, to="L1-0.08", frame=LABEL_BL, nat=False, note="dusk (title)")
    t_d35 = c.anchor("W0:five-0.05")
    c.text(t_d35, c.anchor("E0+0.5"), "DAY 35", anim="pop", size=0.15)
    c.ev(type="flash", t=t_d35, attack=0.03, hold=0.0, decay=0.25, peak=0.35)
    # "At night, when they are calmest, and cannot see."
    G([312, {"n": 322, "t": "39:27.80", "w": 2}], to="L2-0.08", restore=NIGHT)
    # "Caught by hand. Jammed into crates."
    t_cg = c.t
    c.shot(320, a=0.06, to="W2:Jammed-0.05", restore=NIGHT, note="caught by hand")
    c.swoosh(t_cg, "whip", direction=1, level_db=-7.0)
    t_jm = c.t
    G([316, {"n": 317, "a": 0.06}], to="L3-0.08", restore=NIGHT)
    c.swoosh(t_jm, "crash", flash=0.4, level_db=-7.0)
    c.ev(type="shake", t=t_jm, dur=0.6, amp=8.0, rot=0.3, seed=5)
    # "They try to run, try not to confront the situation,"
    G([315, 318, 321], to="L4-0.08", restore=NIGHT)
    for tt in c.starts(3)[1:]:
        c.swoosh(tt, "whip", direction=-1 if int(tt * 10) % 2 else 1, level_db=-9.0)
    # "but they are forced to face it head-on,"
    c.shot(322, t="39:31.56", to="E4+0.35", restore=NIGHT, note="head-on")
    c.throw("W4:head-0.02", "E4+0.05", delay=0.40, fb=0.45, wet_db=-8.0)
    c.mark("worst_pre")
    t_tk = c.t
    c.shot(325, a=1.25, dur=2.2, nat_lvl=-31.0, note="the truck")         # opens on a fade in the source
    c.swoosh(t_tk, "whip", direction=1, level_db=-7.0, flash=0.3)
    # one face in the crate: the frame stops, a red circle, the colour leaves
    t_fc2 = c.t
    c.shot(326, a=0.08, dur=2.4, freeze=1.4, nat_lvl=-31.0, fx=drain(0.0, 1.0, 1.0, 1.4), note="a face in the crate")
    c.ev(type="flash", t=t_fc2 + 1.0, attack=0.02, hold=0.02, decay=0.3, peak=0.6)
    c.snd("shutter", t_fc2 + 0.99, level_db=-8.0)
    c.ev(type="circle", t0=t_fc2 + 1.15, t1=c.t + 0.05, cx=CIRC_CRATE[0], cy=CIRC_CRATE[1], r=CIRC_CRATE[2])
    c.snd("swish", t_fc2 + 1.15, level_db=-11.0)
    c.shot(331, a=0.10, dur=2.0, fx=drain(0.0, 1.0, 0.0, 1.4), nat_lvl=-30.0, note="the line")
    t_sh = c.t
    c.shot(332, a=0.20, dur=3.0, fx=GREY, nat_lvl=-29.0, note="shackles")
    c.ev(type="censor", t0=t_sh, t1=c.t + 0.04, sigma=0.006, ramp=0.2, dark=0.10, desat=1.0)
    c.mark("music_cut")
    # the worst moment: a hit, then only the heart and the ring; heavy blur, grey, black bars
    t_mc = c.t
    c.riser_into(t_mc, 3.2, level_db=-12.0)
    c.hit(t_mc, 1.4, shake=False, sub=True)
    c.snd("ring", t_mc + 0.2, dur=4.0, level_db=-38.0)
    c.snd("heartbeat", t_mc + 0.3, seconds=9.0, bpm_start=58.0, bpm_end=44.0, level_db=-20.0, seed=21)
    c.shot(339, a=0.30, dur=2.4, fx=GREY, nat_lvl=-32.0, note="the trough")
    c.mark("worst")
    c.shot(340, a=0.40, dur=3.2, fx=GREY, nat_lvl=-31.0, note="the blade")
    c.mark("worst_end")
    t_af2 = c.t
    c.shot(345, a=0.30, dur=4.4, fx=GREY, nat_lvl=-34.0, freeze=1.2, fade_out=1.4, note="after")
    c.ev(type="censor", t0=t_mc - 0.04, t1=t_af2 + 0.04, sigma=0.030, ramp=0.1, dark=0.32, desat=1.0)
    c.ev(type="censor", t0=t_af2 - 0.04, t1=c.t, sigma=0.014, ramp=0.2, dark=0.2, desat=1.0)
    c.ev(type="letterbox", t0=t_sh - 0.4, t1=c.t + 1.6, ramp=0.6)
    c.mark("aftermath")
    c.black(1.6)

    # ---------------------------------------------------------------- CLOSE --------
    c.set_part("close")
    c.mark("close")
    c.say("end", lead=0.9)
    c.shot(149, a=0.20, dur=6.0, freeze=2.4, nat_db=-8,
           fx={"sight_fade": {"start": 1.6, "end": 6.0, "cx": 0.62, "cy": 0.40}}, note="the eye")
    c.throw("W0:fades-0.02", "E0+0.05", delay=0.42, fb=0.5, wet_db=-8.0)
    c.mark("eye_end")
    c.black(2.4)
    c.mark("end_card")
    c.card("end", 9.0, line1="a future that isn't coming.",
           line2="footage from dominion (2018)  ·  dominionmovement.com  ·  cc by 4.0", fade_in=1.6, fade_out=2.2)
    c.black(1.0)
    c.mark("end")
    return c


def sound(c):
    m = c.marks
    # (Dec 13 rebuild) the music never stops and never cuts: every change is a crossfade, or
    # happens under a hit. Voices in the footage get the music ducked under them, not removed.
    # cold open: analogue winter's bass lands on the first hit, carries the tease and the line
    c.cue("analogue", m["tease"] - 0.02, src_in=11.0, dur=m["hatchery"] - m["tease"] + 3.5, fade_in=0.08,
          fade_out=3.5, gain_db=-1.0, duck_db=6.0)
    # hatchery: the hymn, grief under the facts, until the grinder's hit takes it away
    c.cue("bleak", m["hatchery"] - 0.4, src_in=0.0, dur=m["grinder"] - m["hatchery"] + 1.9, fade_in=3.5, fade_out=2.0,
          gain_db=0.0, duck_db=6.0)
    # the grinder and the count: bipolar's drone tail
    h3 = VO["h3"]["lines"]
    t_bip = m["h3"] + 0.7 + h3[1]["start"] - 1.2
    c.cue("bipolar", m["grinder"] - 0.1, src_in=106.0, dur=t_bip - m["grinder"] + 4.6, fade_in=1.0, fade_out=4.5,
          gain_db=1.0, duck_db=5.0)
    # from the egg farms through the cages: bipolar's build, taken from its middle so it is already
    # moving; it hands over to analogue winter's bass for the workers' voices
    x1 = m["quotes1"] - 1.5
    c.cue("bipolar", t_bip, src_in=16.0, dur=x1 - t_bip + 3.0, fade_in=4.5, fade_out=3.0, gain_db=0.0, duck_db=6.0)
    # the workers, the trucks: analogue winter, the darkest bed
    x2 = m["free"] - 1.5
    c.cue("analogue", x1, src_in=30.0, dur=x2 - x1 + 3.0, fade_in=3.0, fade_out=3.0, gain_db=-2.0, duck_db=6.0)
    # free range: home, the brightest track, against the words; out under the part-three hit
    x3 = m["card_meat"] - 1.0
    c.cue("home", x2, src_in=4.0, dur=x3 - x2 + 2.2, fade_in=3.0, fade_out=2.2, gain_db=-2.0, duck_db=6.0)
    # the sheds: fever dream from its sparse start; it steps back for the gas box, then carries on
    x4 = m["farmer"] - 1.5
    c.cue("fever", m["card_meat"] - 0.5, src_in=0.0, dur=x4 - m["card_meat"] + 0.5 + 3.0, fade_in=1.5, fade_out=3.0,
          gain_db=0.0, duck_db=6.0)
    # the farmer: analogue winter again, low, under his voice
    x5 = m["s3"] - 3.0
    c.cue("analogue", x4, src_in=60.0, dur=x5 - x4 + 3.0, fade_in=3.0, fade_out=3.0, gain_db=-3.0, duck_db=6.0)
    # "They fall...": horizons, the saddest track, rising out of its long fade-in, through to the night
    x6 = m["night"] - 1.2
    c.cue("horizons", x5, src_in=15.0, dur=x6 - x5 + 3.0, fade_in=3.0, fade_out=3.0, gain_db=-1.0, duck_db=6.0)
    # the night: fever dream's climb (the bass, then the high layer), cut under the hit
    c.cue("fever", x6, src_in=56.0, dur=m["music_cut"] - x6 + 0.12, fade_in=3.0, fade_out=0.12, gain_db=0.0,
          duck_db=6.0)
    # after the hit, a breath of only the heart and the ring; then the hymn, softly, to the end card
    t_b = m["music_cut"] + 1.4
    c.cue("bleak", t_b, src_in=62.0, dur=m["end_card"] - t_b + 1.5, fade_in=4.0, fade_out=2.5, gain_db=-2.0,
          duck_db=6.0)
    # the end card: horizons at full width
    c.cue("horizons", m["end_card"] - 1.0, src_in=118.0, dur=m["end"] - m["end_card"] + 1.0, fade_in=2.5,
          fade_out=3.0, gain_db=-3.0)
    # hearing fades with sight
    c.smother.append({"start": m["close"] + 2.0, "ramp": 3.0, "end": m["end_card"] - 0.5, "ramp_out": 1.5, "cutoff": 420})


def write(c):
    edl = {"fps": FPS, "size": [2560, 1440], "restore": "master", "preset": "slow", "crf": 15,
           "sources": {"m": os.path.relpath(MASTER, HERE)}, "look": {"name": "life"},
           "timeline": c.tl, "captions": [x for x in c.caps if x["kind"] == "voice"], "events": c.events,
           "meta": {"marks": c.marks,      # not read by the renderer; for charts and notes
                    "parts": {p: [round(v[0][0], 3), round(v[-1][0] + v[-1][1], 3)] for p, v in c.parts.items()}}}
    json.dump(edl, open(os.path.join(HERE, "edl.json"), "w"), indent=1)
    mix = {"duration": round(c.t, 3), "vo": c.vo, "music": c.music, "sfx": c.sfx, "nat": c.nat,
           "nat_duck_db": 6.0, "roomtone": {"level_db": -60.0}, "silence": c.silence, "dry": c.dry,
           "smother": c.smother, "music_ref_lufs": -18.0, "vo_fx": c.vo_fx, "music_dips": c.dips,
           "sfx_duck_db": 3.0}
    json.dump(mix, open(os.path.join(HERE, "mix.json"), "w"), indent=1)

    def ts(t):
        h, r = divmod(max(0.0, t), 3600)
        mm, s = divmod(r, 60)
        return f"{int(h):02d}:{int(mm):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)) % 1000:03d}"
    caps = sorted(c.caps, key=lambda x: x["t0"])
    with open(os.path.join(HERE, "ch02.srt"), "w") as f:
        for i, x in enumerate(caps, 1):
            f.write(f"{i}\n{ts(x['t0'])} --> {ts(x['t1'])}\n{x['text']}\n\n")


def report(c):
    for r in c.rows:
        t, d, label, part = r[:4]
        extra = ""
        if len(r) > 4:
            s_in, live, to = r[4:]
            m_, s_ = divmod(s_in, 60)
            extra = f"  src {int(m_)}:{s_:05.2f} +{live:4.2f}  [{to}]"
        print(f"{int(t // 60)}:{t % 60:05.2f}  {d:5.2f}  {part:6s} {label:34s}{extra}")
    print(f"\nduration {int(c.t // 60)}:{c.t % 60:05.2f}  ({c.t:.1f} s)")
    for p, items in c.parts.items():
        shots = [d for _, d, k in items if k == "shot"]
        span = sum(d for _, d, _ in items)
        vo = sum(sum(l["end"] - l["start"] for l in VO[v["file"].split("/")[-1][:-4]]["lines"])
                 for v in c.vo if items[0][0] <= v["at"] < items[-1][0] + items[-1][1])
        if shots:
            print(f"  {p:6s} {span:6.1f}s  shots {len(shots):3d}  ASL {sum(shots) / len(shots):4.2f}s  "
                  f"cuts/min {len(shots) / span * 60:5.1f}  narration {100 * vo / span:3.0f}%")
    print("marks:", {k: round(v, 2) for k, v in c.marks.items()})
    if c.errors:
        print("\nERRORS")
        for e in c.errors:
            print("  ", e)


if __name__ == "__main__":
    cut = build()
    sound(cut)
    report(cut)
    write(cut)
    sys.exit(1 if cut.errors else 0)
