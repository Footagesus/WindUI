"""The cut as one picture: picture, narration, the footage's own sound and the music on a
shared timeline. No footage is drawn, so the image can live in process/ (public repo).

usage: python3 tools/timeline_chart.py EDL.json MIX.json VO_TIMINGS.json OUT.png
"""
from __future__ import annotations

import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
for n in ("Inter-Regular.ttf", "Inter-Medium.ttf", "Inter-SemiBold.ttf"):
    font_manager.fontManager.addfont(os.path.join(HERE, "fonts", n))
plt.rcParams["font.family"] = "Inter"

SURFACE, INK, INK2, RULE = "#191919", "#efefef", "#9c9c9c", "#2c2c2c"
LIFE, GREY = "#e3d5bf", "#5f5f5f"           # picture: in colour / drained to black and white
# music: the reference categorical order, dark steps (validated: tools of the dataviz method)
TRACKS = [("analogue winter", "analogue_winter", "#338ced"), ("home", "home", "#e76624"),
          ("bipolar", "bipolar", "#00a888"), ("fever dream", "fever_dream", "#d28e05"),
          ("in the bleak midwinter", "bleak_midwinter", "#e24d8b"), ("horizons", "horizons", "#0aac23")]
PART_NAMES = {"cold": "cold open", "one": "the hatchery", "two": "the cages", "three": "the sheds",
              "night": "night", "close": "close"}
MOMENTS = [("junction", "the junction"), ("grinder", "the grinder"), ("ir", "the gas box"),
           ("farmer", "the farmer"), ("worst", "the worst moment"), ("close", "the eye")]


def mono_of(it):
    m = it.get("fx", {}).get("mono", 0.0)
    return max(m["from"], m["to"]) if isinstance(m, dict) else float(m)


def mmss(t):
    return f"{int(t // 60)}:{int(t % 60):02d}"


def chart(edl_p, mix_p, vo_p, out):
    edl, mix, vo = json.load(open(edl_p)), json.load(open(mix_p)), json.load(open(vo_p))
    total = mix["duration"]
    fig = plt.figure(figsize=(16, 6.6), dpi=160, facecolor=SURFACE)
    ax = fig.add_axes([0.085, 0.17, 0.895, 0.63], facecolor=SURFACE)
    ax.set_xlim(0, total)
    ax.set_ylim(0, 4.6)
    ax.invert_yaxis()
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_yticks([])
    ticks = list(range(0, int(total) + 1, 30))
    ax.set_xticks(ticks)
    ax.set_xticklabels([mmss(t) for t in ticks], color=INK2, fontsize=8.5)
    ax.tick_params(axis="x", length=0, pad=6)
    for t in ticks:
        ax.axvline(t, color=RULE, lw=0.6, zorder=0)

    lanes = {"picture": (0.35, 0.9), "narration": (1.55, 0.42), "footage sound": (2.35, 0.42), "music": (3.15, 0.7)}
    for name, (y, h) in lanes.items():
        ax.text(-total * 0.012, y + h / 2, name, ha="right", va="center", color=INK, fontsize=10)
    gap = total / (0.895 * 16 * 160) * 2.0          # 2 px of surface between neighbouring marks

    # picture: every shot, in colour or drained; cards outlined
    t = 0.0
    for it in edl["timeline"]:
        if it["type"] == "shot":
            d = (it["out"] - it["in"]) + it.get("freeze_tail", 0.0)
            sh = it.get("trans_in", {}).get("dur", 0.0) if it.get("trans_in", {}).get("type") == "shadow" else 0.0
            d -= sh
            y, h = lanes["picture"]
            col = GREY if mono_of(it) >= 0.5 else LIFE
            ax.add_patch(Rectangle((t - sh, y), max(d + sh - gap, gap), h, color=col, lw=0, zorder=2))
        elif it["type"] == "card":
            d = it["dur"]
            y, h = lanes["picture"]
            ax.add_patch(Rectangle((t + gap, y + 0.08), d - 2 * gap, h - 0.16, fill=False, ec=INK2, lw=0.8, zorder=2))
        else:
            d = it["dur"]
        t += d

    # narration: every spoken line
    y, h = lanes["narration"]
    for v in mix["vo"]:
        bid = os.path.basename(v["file"])[:-4]
        for ln in vo[bid]["lines"]:
            a, b = v["at"] + ln["start"], v["at"] + ln["end"]
            ax.add_patch(Rectangle((a, y), max(b - a - gap, gap), h, color=INK, lw=0, zorder=2))

    # the footage's own sound; the workers' voices brighter
    y, h = lanes["footage sound"]
    for n in mix["nat"]:
        a, b = n["at"] - n.get("lead", 0.0), n["at"] + n["dur"] + n.get("tail", 0.0)
        col = INK if n.get("eq") == "voice" else GREY
        ax.add_patch(Rectangle((a, y), max(b - a - gap, gap), h, color=col, lw=0, zorder=2 + (col == INK)))
    for s in mix["sfx"]:
        if s.get("gen") == "wind":
            a, b = s["at"] + s.get("fade_in", 0.0), s["at"] + s["args"]["seconds"] - s.get("fade_out", 0.0)
            ax.add_patch(Rectangle((a, y + h * 0.3), b - a, h * 0.4, color=GREY, alpha=0.55, lw=0, zorder=1))

    # music: each cue in its track's colour, name on the bar where it fits
    y, h = lanes["music"]
    colour = {key: c for _, key, c in TRACKS}
    used = []
    for c in mix["music"]:
        key = next(k for _, k, _ in TRACKS if k in os.path.basename(c["file"]).replace("in_the_", ""))
        name = next(n for n, k, _ in TRACKS if k == key)
        used.append(key)
        a = c["at"]
        b = a + c.get("dur", total - a)
        b = min(b, total)
        ax.add_patch(Rectangle((a, y), max(b - a - gap, gap), h, color=colour[key], lw=0, zorder=2))
        if b - a > len(name) * 1.9:
            ax.text(a + 1.2, y + h / 2, name, ha="left", va="center", color=SURFACE, fontsize=8, zorder=3,
                    fontweight="medium")
    for a, b in mix["silence"]:                   # music cut to nothing
        ax.add_patch(Rectangle((a, y - 0.06), b - a, h + 0.12, color=SURFACE, lw=0, zorder=4))
        ax.add_patch(Rectangle((a, y + h / 2 - 0.012), b - a, 0.024, color=INK2, lw=0, zorder=5))
        ax.text((a + b) / 2, y + h / 2 - 0.13, "no music", ha="center", va="center", color=INK2, fontsize=6.6,
                zorder=6)
    for d in mix["dry"]:                          # dry lines: the voice alone
        ax.add_patch(Rectangle((d["start"], y - 0.06), d["end"] - d["start"], h + 0.12, color=SURFACE, lw=0,
                               zorder=4))
        ax.text((d["start"] + d["end"]) / 2, y - 0.17, "dry", ha="center", va="center", color=INK2,
                fontsize=7.5)

    # parts along the top, moments as hairlines
    meta = edl.get("meta", {})
    for p, (a, b) in meta.get("parts", {}).items():
        ax.text((a + b) / 2, -0.05, PART_NAMES.get(p, p), ha="center", va="bottom", color=INK, fontsize=9.5,
                fontweight="medium")
        if a > 0:
            ax.axvline(a, color=INK2, lw=0.8, zorder=1, ymin=0.02, ymax=1.0)
    marks = meta.get("marks", {})
    xs = [marks[k] for k, _ in MOMENTS if k in marks]
    for i, (k, label) in enumerate([m for m in MOMENTS if m[0] in marks]):
        x = marks[k]
        ax.plot([x, x], [1.30, 4.30], color=INK2, lw=0.6, ls=(0, (2, 2)), zorder=3.5)
        near_next = i + 1 < len(xs) and xs[i + 1] - x < total * 0.06
        near_prev = i > 0 and x - xs[i - 1] < total * 0.06
        ha, dx = ("right", -total * 0.002) if near_next else ("left", total * 0.002) if near_prev else ("center", 0)
        ax.text(x + dx, 4.45, label, ha=ha, va="center", color=INK2, fontsize=7.5)

    # title and legend
    fig.text(0.085, 0.93, "egg-laying hens and meat chickens: the cut", color=INK, fontsize=15, fontweight="semibold")
    shots = sum(1 for it in edl["timeline"] if it["type"] == "shot")
    fig.text(0.085, 0.885, f"{mmss(total)} · {shots} shots, every one from the Dominion master · narration, "
             f"the footage's own sound and the music on one timeline", color=INK2, fontsize=9.5)
    lx = 0.085
    items = [("in colour", LIFE), ("drained to black and white", GREY), ("workers' voices", INK)]
    items += [(n, c) for n, k, c in TRACKS if k in used]
    for name, col in items:
        fig.patches.append(Rectangle((lx, 0.052), 0.010, 0.022, transform=fig.transFigure, color=col, lw=0))
        fig.text(lx + 0.014, 0.063, name, color=INK2, fontsize=8.5, va="center")
        lx += 0.014 + len(name) * 0.0049 + 0.018
    fig.savefig(out, facecolor=SURFACE)
    return out


if __name__ == "__main__":
    print(chart(*sys.argv[1:5]))
