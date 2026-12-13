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
VO = json.load(open(os.path.join(PROJ, "work/ch02/vo/timings.json")))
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
        x, sr = sf.read(os.path.join(PROJ, f"work/ch02/vo/{bid}.wav"), dtype="float32", always_2d=True)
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
        self.vo.append({"file": f"work/ch02/vo/{bid}.wav", "at": at, "gain_db": gain_db})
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
            p = 0.0035 * d                              # under 4 % in 10 s (EDIT_BIBLE 4.3)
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
    c.set_part("cold")
    c.black(0.8)
    # flash-forward: the night catching, before anything else (never harm itself)
    c.shot(314, a=0.30, dur=2.6, restore=NIGHT, fx={"mono": 0.35, "grain": 0.03}, nat_db=-3, lead=0.5,
           note="flash-forward: night catch")
    c.mark("huddle")
    c.say("cold", lead=0.24)
    c.shot(18, a=0.30, to="W0:where-0.06", fx={"breath": 0.004}, nat_db=-4, note="the huddle")
    c.shot(9, a=0.30, to="E0+0.72", freeze=0.56, nat_db=-4, note="one chick")
    c.mark("junction")
    c.black(1.2, "junction")
    c.mark("card_hens")
    c.card("chapter", 4.2, numeral="egg-laying hens", title="the hatchery", fade_in=0.9, fade_out=1.0)
    c.black(0.5)
    c.card("context", 5.6, lines=["Filmed inside Australian hatcheries, farms and slaughterhouses,",
                                  "with hidden cameras, handheld cameras and drones."], fade_in=1.0, fade_out=1.0)
    c.black(0.4)

    # ---------------------------------------------------------------- HATCHERY -----
    c.set_part("one")
    c.mark("hatchery")
    c.say("h1", lead=1.2)
    c.shot(3, a=0.30, to="W0:machine+0.05", nat=False, note="aerial: the hatchery")
    # the sorting room is lit by green fluorescent tubes: take out about half of the cast
    FLUO, FLUO_L = [1.08, 0.92, 1.01], [1.04, 0.96, 1.0]
    G([6, 4, 5, {"n": 8, "a": 0.08}, {"n": 7, "w": 1.6, "wb": FLUO}], to="L2-0.10")
    G([{"n": 10, "wb": FLUO_L}, {"n": 15, "w": 1.4, "wb": FLUO}], to="L3-0.10")
    c.shot(16, a=0.20, to="L4-0.10", wb=FLUO, note="the sorting line")
    G([17, 19], to="L5-0.10")
    c.shot(21, a=0.10, to="B-0.40", note="the yellow ones")
    c.mark("h2")
    c.say("h2", lead=0.0)
    c.shot(32, a=0.30, to="L1-0.08", note="a chick on the belt")
    c.shot(20, a=0.10, to="L2-0.10", restore=WEB, wb=FLUO, note="the other belt")
    G([23, 29], to="L3-0.08")
    G([24, {"n": 22, "fx": drain(0.0, 0.5, 0.4, 2.0)}], to="E3+0.30")
    c.mark("grinder")
    # the grinder: grey, the machine's own sound, no music, no words
    G([25, 27, {"n": 28, "a": 0.06}, {"n": 30, "a": 3.0, "w": 1.2}], dur=5.2, fx=GREY, nat_db=2)
    c.mark("h3")
    c.say("h3", lead=1.0)
    c.shot(33, a=0.30, to="L1-0.10", fx=GREY, note="the empty grate")
    c.shot(46, a=0.10, to="W1:Caged-0.04", fx=drain(1.0, 0.0, 0.0, 2.2), nat=False, note="aerial: an egg farm")
    c.shot(64, a=0.06, to="W1:Free-0.04", nat_db=-3, expo=0.2, note="caged")
    c.shot(112, a=0.30, to="W1:Organic-0.04", nat=False, note="free range")
    c.shot(44, a=0.10, to="L2-0.10", nat=False, note="organic")
    c.shot(31, a=0.20, to="L3-0.10", note="the females go on")
    G([35, {"n": 37, "a": 0.30, "w": 1.5}], to="L4-0.08")
    c.shot(38, a=0.12, to="L5-0.10", note="debeaking")
    G([{"n": 39, "restore": WEB}, 40], to="W5:driven-0.05")
    c.mark("driven")
    c.shot(45, a=0.10, to="B-0.05", nat=False, note="aerial: egg farms")

    # ---------------------------------------------------------------- CAGES --------
    c.set_part("two")
    c.mark("cages")
    c.shot(48, a=0.10, dur=2.6, nat=False, note="aerial: sheds")
    c.say("c1", lead=0.6)
    E = {"expo": 0.2}
    c.shot(51, a=0.04, to="W0:cage-0.38", frame=[0.11, 0.0, 0.78], note="battery cages", **E)
    c.shot(55, a=0.06, dur=0.96, expo=0.10, note="an eye behind the wire")
    G([{"n": 91, "w": 2}, 65], to="L2-0.08", **E)      # the length of one shed
    c.shot(68, a=0.30, to="L3-0.08", note="less than a sheet of paper", **E)
    c.shot(67, a=0.20, to="L4-0.08", note="cannot spread their wings", **E)
    G([69, 71], to="W4:Three-0.05", **E)
    G([{"n": 72, "a": 0.20, "w": 3, "expo": 0.15}, 63], to="L6-0.08", **E)
    G([75, 76], to="L7-0.08", **E)
    G([78, 77, 87], to="B-0.60", **E)
    c.mark("c2")
    c.say("c2", lead=-0.2)
    # "Some die in the cage." / "The others go on living on top of them." / "... die in the waste below."
    G([{"n": 80, "a": 0.06, "fx": drain(0.0, 0.7, 0.2, 0.9)}, {"n": 86, "a": 0.06, "fx": {"mono": 0.7}},
       {"n": 89, "a": 0.06, "fx": {"mono": 0.7}}], to="L1-0.08", **E)
    G([90, 74, 88], to="L2-0.08", fx={"mono": 0.7}, **E)
    G([{"n": 92, "w": 1.3}, 93, 95], to="L3-0.08", fx={"mono": 0.75}, **E)
    G([96, {"n": 97, "w": 2}], to="B+0.20", fx={"mono": 0.8}, expo=0.25)
    c.mark("c3")
    c.say("c3", lead=0.0)
    c.shot(98, a=0.30, to="L1-0.08", expo=0.15, fx=drain(0.8, 0.3, 0.0, 1.5), note="spent")
    G([{"n": 100, "a": 0.06}, {"n": 101, "a": 0.06}, {"n": 102, "a": 0.06}], to="E1+0.0", frame=PILLAR, restore=WEB,
      fx={"mono": 0.3})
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
    c.mark("c4")
    c.say("c4", lead=-3.0)
    G([106, 105], to="W1:or-0.05", fx={"mono": 0.9})
    G([{"n": 107, "fx": drain(0.9, 0.2, 0.0, 1.0)}, 136], to="L2-0.08")
    G([108, 109, 41], to="B+0.10")

    # ---------------------------------------------------------------- FREE RANGE ---
    c.mark("free")
    c.say("f1", lead=0.3)
    c.shot(110, a=0.20, to="W0:bigger-0.05", frame=[0.0, 0.15, 0.85], nat=False, note="aerial: free range")
    c.shot(113, a=0.20, to="L1-0.08", note="the shed")
    G([119, 116], to="L2-0.08")
    c.shot(118, a=0.10, to="L3-0.08", note="thousands")
    G([122, 123], to="L4-0.08")
    c.shot(145, a=0.40, to="L5-0.08", fx=GREY, nat_db=-4, note="shackle line")
    c.shot(120, a=0.10, to="B+0.05", note="ten years")
    c.black(0.6)

    # ---------------------------------------------------------------- THE SHEDS ----
    c.set_part("three")
    c.mark("card_meat")
    c.card("chapter", 4.0, numeral="meat chickens", title="the sheds", fade_in=0.9, fade_out=1.0)
    c.black(0.4)
    c.mark("s1")
    c.say("s1", lead=0.8)
    c.shot(152, a=1.00, to="L1-0.08", note="another breed")
    G([268, 267], to="L2-0.08")
    G([{"n": 154, "frame": [0.10, 0.0, 0.80]}, 155], to="W2:And-0.05", nat=False)
    c.shot(160, a=0.20, to="L3-0.08", frame=[0.10, 0.15, 0.80], restore=WEB, note="the gas box")
    G([{"n": 161, "frame": [0.15, 0.15, 0.80]}, 162], to="E3+0.25")
    c.mark("ir")
    # the box, inside, in infrared: the same huddle as the opening. Held, no words, no music.
    c.shot(170, t="31:53.00", dur=9.6, restore=NIGHT, shadow=1.0, fx={"breath": 0.004}, nat_db=-6,
           note="IR: inside the box")
    c.mark("ir_end")
    c.say("s1b", lead=-0.3)
    c.shot(179, a=0.10, to="E0+0.10", note="day-old chicks, crates")
    c.shot(185, a=0.10, dur=3.6, nat=False, note="aerial: broiler sheds")
    c.mark("s2")
    c.say("s2", lead=0.2)
    G([196, {"n": 209, "frame": LABEL_BL}], to="L1-0.08")
    G([197, 214, 200], to="L2-0.08")
    G([{"n": 215, "restore": WEB}, {"n": 216, "restore": WEB}, 218], to="B+0.40")
    c.mark("farmer")
    FARM = dict(restore=WEB, voice=True, nat_lvl=-21.0, fx={"mono": 0.25})
    c.shot(223, t="34:25.64", dur=4.48, frame=[0.14, 0.14, 0.72], note="the farmer",
           caps=[("34:25.62", "34:27.68", "I killed 465 in there."),
                 ("34:27.70", "34:30.20", "was near on 1000 birds I killed in 3 sheds.")], **FARM)
    c.shot(224, t="34:30.28", dur=5.76, frame=[0.14, 0.14, 0.72], note="the farmer",
           caps=[("34:30.22", "34:32.14", "it's not just the sick ones I kill."),
                 ("34:32.16", "34:34.55", "I kill stuff that still runs,"),
                 ("34:34.57", "34:36.13", "but I know it's no good.")], **FARM)
    c.shot(227, t="34:40.40", dur=5.32, frame=[0.12, 0.0, 0.72], note="by the neck",
           caps=[("34:40.47", "34:43.66", "but all I do is, I just grab them by the back of the neck...")], **FARM)
    c.shot(228, t="34:45.88", dur=2.24, frame=[0.12, 0.0, 0.72], note="no cheeping",
           caps=[("34:45.74", "34:47.91", "you know you've done it right cos there's no cheeping.")], **FARM)
    c.shot(229, t="34:48.32", dur=6.96, frame=[0.12, 0.0, 0.72], tail=0.3, note="can't chirp",
           caps=[("34:48.28", "34:49.28", "neck's broken."),
                 ("34:49.29", "34:50.29", "can't chirp."),
                 ("34:53.09", "34:55.46", "you know you've done it right when he can't chirp.")], **FARM)
    c.mark("farmer_end")
    c.shot(230, a=0.30, dur=4.0, frame=LABEL_BL, nat_db=-4, note="one week old")
    c.mark("s3")
    c.say("s3", lead=-0.62)
    c.shot(238, a=0.10, to="W0:their-0.05", note="they fall")
    c.shot(240, a=0.20, to="W0:crushed-0.05", note="lying flat")
    G([198, 203], to="L1-0.08")
    c.shot(247, a=0.20, to="W1:crawling-0.05", note="siblings step over")
    G([{"n": 251, "fx": {"mono": 0.6}}, 241, 239, 205], to="B+0.10")
    c.mark("s4")
    c.say("s4", lead=0.2)
    c.shot(242, a=0.20, to="L1-0.08", frame=LABEL_TL, note="no floor left")
    c.shot(265, a=0.10, to="L2-0.08", note="not cleaned")
    G([245, 249, 250], to="L3-0.08", fx={"mono": 0.7})
    G([{"n": 270, "fx": drain(0.7, 0.2, 0.0, 1.2)}, 272], to="L4-0.08")
    c.shot(266, a=0.10, to="L5-0.08", note="35 days")
    c.shot(275, a=0.10, to="L6-0.08", fx={"mono": 0.4}, note="legs give way")
    c.shot(283, a=0.10, to="B+0.0", fx={"mono": 0.6}, note="hearts give out")
    c.mark("s5")
    c.say("s5", lead=0.0)
    c.shot(295, a=0.40, to="L1-0.10", frame=LABEL_TL, move={"s0": 1.0, "s1": 1.035}, note="holding out")
    G([{"n": 300, "frame": LABEL_TL}, 301], to="B+0.40")
    c.mark("s6")
    c.say("s6", lead=0.0)
    c.shot(299, a=0.20, to="L1-0.08", frame=LABEL_TL, note="tired")
    G([{"n": 302, "a": 0.10}, 303], to="L2-0.08", frame=LABEL_TL)
    c.shot(291, a=0.20, to="L3-0.08", frame=LABEL_TL, note="the approved label")
    c.shot(309, a=0.10, to="B+0.15", frame=LABEL_TL, note="nothing else changes")

    # ---------------------------------------------------------------- NIGHT --------
    c.set_part("night")
    c.mark("night")
    c.say("n1", lead=0.1)
    c.shot(260, a=0.20, to="L1-0.08", frame=LABEL_BL, shadow=0.8, nat=False, note="dusk")
    G([312, {"n": 322, "t": "39:27.80", "w": 2}], to="L2-0.08", restore=NIGHT)
    c.shot(320, a=0.06, to="W2:Jammed-0.05", restore=NIGHT, note="caught by hand")
    G([316, 324], to="L3-0.08", restore=NIGHT)
    G([315, 318, 321], to="L4-0.08", restore=NIGHT)
    c.shot(322, t="39:31.56", to="B+0.20", restore=NIGHT, note="head-on")
    c.mark("worst_pre")
    c.shot(325, a=0.20, dur=2.4, nat_lvl=-31.0, note="the truck")
    c.shot(326, a=0.08, dur=1.20, nat_lvl=-31.0, note="a face in the crate")
    c.shot(331, a=0.10, dur=2.0, fx=drain(0.0, 1.0, 0.0, 1.8), nat_lvl=-30.0, note="the line")
    c.shot(332, a=0.20, dur=3.4, fx=GREY, nat_lvl=-29.0, note="shackles")
    c.mark("music_cut")
    c.shot(339, a=0.30, dur=2.8, fx=GREY, nat_lvl=-30.0, note="the trough")
    c.mark("worst")
    c.shot(340, a=0.40, dur=4.0, fx=GREY, nat_lvl=-29.0, note="the blade")
    c.mark("worst_end")
    c.shot(345, a=0.30, dur=4.4, fx=GREY, nat_lvl=-34.0, freeze=1.2, fade_out=1.4, note="after")
    c.mark("aftermath")
    c.black(1.6)

    # ---------------------------------------------------------------- CLOSE --------
    c.set_part("close")
    c.mark("close")
    c.say("end", lead=0.9)
    c.shot(149, a=0.20, dur=6.0, freeze=2.4, nat_db=-8,
           fx={"sight_fade": {"start": 1.6, "end": 6.0, "cx": 0.62, "cy": 0.40}}, note="the eye")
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
    # cold open: analogue winter's pad, stopped dead at the junction; its bass returns under the title
    c.cue("analogue", m["huddle"] - 0.3, src_in=0.0, dur=m["junction"] - m["huddle"] + 0.3, fade_in=1.2, fade_out=0.03,
          gain_db=15.0, duck_db=7.0)
    c.cue("analogue", m["card_hens"], src_in=11.0, dur=m["hatchery"] - m["card_hens"] + 3.0, fade_in=0.4, fade_out=3.0,
          gain_db=-3.0)
    # hatchery: home, the life world; out for the grinder
    c.cue("home", m["hatchery"] - 0.2, src_in=0.0, dur=m["grinder"] - m["hatchery"] + 0.2, fade_in=1.5, fade_out=0.6,
          gain_db=-1.0)
    c.mute(m["grinder"] - 0.05, m["h3"] + 1.6 + VO["h3"]["lines"][1]["start"] - 0.4)
    h2 = VO["h2"]["lines"]
    c.dry_line(m["h2"] + h2[1]["start"] - 0.06, m["h2"] + h2[1]["end"] + 0.35, **{"in": 0.5})
    # after the grinder: bipolar builds from near silence, through the cages
    t_bip = m["h3"] + 1.6 + VO["h3"]["lines"][1]["start"] - 0.5
    c.cue("bipolar", t_bip, src_in=0.0, dur=m["quotes1"] - t_bip, fade_in=2.0, fade_out=0.06, gain_db=0.0)
    # the workers speak: no music. Then the dry line, then music back under the truck
    c.cue("bipolar", m["c4"] + VO["c4"]["lines"][1]["start"] - 0.3, src_in=104.0,
          dur=m["free"] - m["c4"] - VO["c4"]["lines"][1]["start"] + 0.6, fade_in=0.8, fade_out=2.5, gain_db=-1.0)
    # free range: home again, ironic; falls away on the slaughter line
    t_fr = m["free"]
    c.cue("home", t_fr, src_in=4.0, dur=m["card_meat"] - t_fr + 1.0, fade_in=1.5, fade_out=2.5, gain_db=-2.0)
    f1 = VO["f1"]["lines"]
    c.dry_line(t_fr + 0.3 + f1[4]["start"] - 0.06, t_fr + 0.3 + f1[5]["start"] - 0.1, **{"in": 0.6})
    # the sheds: fever dream, sparse first; out for the box and for the farmer
    c.cue("fever", m["card_meat"], src_in=0.0, dur=m["ir"] - m["card_meat"] + 0.1, fade_in=1.0, fade_out=0.08)
    c.cue("fever", m["ir_end"], src_in=14.0, dur=m["farmer"] - m["ir_end"], fade_in=2.5, fade_out=0.06, gain_db=-1.0)
    # after the farmer: the build, from the bass entrance, to the cut before the worst moment
    t_b = m["farmer_end"] + 1.0
    c.cue("fever", t_b, src_in=31.0, dur=m["music_cut"] - t_b, fade_in=3.0, fade_out=0.04, gain_db=0.0)
    s5 = VO["s5"]["lines"]
    c.dry_line(m["s5"] + s5[1]["start"] - 0.06, m["s5"] + s5[1]["end"] + 0.5, **{"in": 0.5})
    c.mute(m["music_cut"], m["close"])
    # the close: the bleak midwinter's bass-less ending, then horizons under the end card
    c.cue("bleak", m["close"] - 0.4, src_in=80.0, dur=m["end_card"] - m["close"] + 0.8, fade_in=2.0, fade_out=2.4,
          gain_db=-2.0, duck_db=6.0)
    c.cue("horizons", m["end_card"] - 1.0, src_in=40.0, dur=m["end"] - m["end_card"] + 1.0, fade_in=2.5, fade_out=3.0,
          gain_db=-3.0)
    # hearing fades with sight
    c.smother.append({"start": m["close"] + 2.0, "ramp": 3.0, "end": m["end_card"] - 0.5, "ramp_out": 1.5, "cutoff": 420})


def write(c):
    edl = {"fps": FPS, "size": [2560, 1440], "restore": "master", "preset": "slow", "crf": 15,
           "sources": {"m": os.path.relpath(MASTER, HERE)}, "look": {"name": "life"},
           "timeline": c.tl, "captions": [x for x in c.caps if x["kind"] == "voice"],
           "meta": {"marks": c.marks,      # not read by the renderer; for charts and notes
                    "parts": {p: [round(v[0][0], 3), round(v[-1][0] + v[-1][1], 3)] for p, v in c.parts.items()}}}
    json.dump(edl, open(os.path.join(HERE, "edl.json"), "w"), indent=1)
    mix = {"duration": round(c.t, 3), "vo": c.vo, "music": c.music, "sfx": c.sfx, "nat": c.nat,
           "nat_duck_db": 6.0, "roomtone": {"level_db": -60.0}, "silence": c.silence, "dry": c.dry,
           "smother": c.smother, "music_ref_lufs": -20.0}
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
