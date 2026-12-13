"""Make the "untouched" twin of an EDL: the same cut and the same timing, but none of
the finishing - no grade, no white balance, no reframing or camera moves, no colour
drains, no grain, vignette, clarity or halation, no flashes, shakes, blur or graphics,
no captions. Rendered next to the finished cut it shows, frame for frame, what the
edit did to the footage (a before/after for the process reel).

usage: python3 tools/raw_variant.py EDL_IN EDL_OUT
"""
import json
import os
import sys

# A look that maps every colour to itself (see look.Look.apply).
IDENTITY_LOOK = dict(name="raw", exposure=0.0, contrast=1.0, toe=1e-5, shoulder=0.995, white=1.0, black=0.0,
                     sat=1.0, vibrance=0.0, sat_shadow_drop=0.0, sat_high_drop=0.0, bleach=0.0,
                     shadow_tint=(0.0, 0.0, 0.0), high_tint=(0.0, 0.0, 0.0),
                     green_desat=0.0, red_density=0.0, red_desat=0.0)

# Everything that decides *when* things happen stays (so the two renders line up frame for
# frame); everything that decides how a frame looks goes: move, frame (reframing), fx, wb,
# exposure, restore.
KEEP_ITEM = {"type", "src", "in", "out", "speed", "freeze_tail", "dur", "trans_in", "fade_in", "fade_out",
             "card", "numeral", "title", "line1", "line2", "label", "lines", "note"}


def raw_variant(edl):
    out = {k: v for k, v in edl.items() if k not in ("events", "captions")}
    out["look"] = IDENTITY_LOOK
    out.update(events=[], captions=[], grain=0.0, grain_mono=0.0, halation=0.0, clarity=0.0,
               vignette=0.0, vignette_mono=0.0, mono=0.0, weave_px=0.0, restore="none")
    tl = []
    for it in edl["timeline"]:
        it2 = {k: v for k, v in it.items() if k in KEEP_ITEM}
        if it.get("type", "shot") == "shot":
            it2["restore"] = "none"
        tl.append(it2)
    out["timeline"] = tl
    return out


if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        edl = json.load(f)
    raw = raw_variant(edl)
    # sources are relative to the EDL's folder; the twin may be written anywhere
    base = os.path.dirname(os.path.abspath(sys.argv[1]))
    raw["sources"] = {k: os.path.normpath(os.path.join(base, v)) for k, v in edl["sources"].items()}
    with open(sys.argv[2], "w") as f:
        json.dump(raw, f, indent=1)
    print(sys.argv[2], len(edl["timeline"]), "items")
