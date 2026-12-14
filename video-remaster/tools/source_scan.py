"""Scan the source ranges an EDL plays for frames that will look wrong in the cut:
black, a fade in or out from the source film itself, or a flat frame (a title card,
a dissolve through grey). Every shot item is decoded small (96x54 grey, every 2nd
frame) and each sampled frame is compared with the shot's own typical brightness.

usage: python3 -I tools/source_scan.py EDL.json [--from SECONDS] [--to SECONDS]
Prints one line per flagged shot: its timeline position, source range and the
flagged source times, with a suggested in/out that avoids them.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

import numpy as np

W, H = 96, 54


def frames(path, t0, dur, step=2):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", path, "-t", f"{dur:.3f}",
           "-vf", f"select='not(mod(n\\,{step}))',scale={W}:{H}:flags=area,format=gray",
           "-fps_mode", "passthrough", "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(raw) // (W * H)
    return np.frombuffer(raw[: n * W * H], np.uint8).reshape(n, H, W).astype(np.float32) / 255.0


def main():
    args = sys.argv[1:]
    edl_path = args[0]
    t_from = float(args[args.index("--from") + 1]) if "--from" in args else 0.0
    t_to = float(args[args.index("--to") + 1]) if "--to" in args else 1e9
    edl = json.load(open(edl_path))
    base = os.path.dirname(os.path.abspath(edl_path))
    fps = edl.get("fps", 25)
    srcs = {k: (v if os.path.isabs(v) else os.path.normpath(os.path.join(base, v))) for k, v in edl["sources"].items()}
    t, flagged = 0.0, 0
    for it in edl["timeline"]:
        dur = it.get("dur")
        if it["type"] == "shot":
            live = it["out"] - it["in"]
            dur = live + it.get("freeze_tail", 0.0) - (it.get("trans_in", {}).get("dur", 0.0))
        t_item = t
        t += dur
        if it["type"] != "shot" or t_item < t_from - 1e-6 or t_item > t_to:
            continue
        x = frames(srcs[it["src"]], it["in"], it["out"] - it["in"])
        if len(x) == 0:
            print(f"{t_item:7.2f}  NO FRAMES  src {it['in']:.2f}-{it['out']:.2f}")
            flagged += 1
            continue
        mean = x.mean((1, 2))
        sd = x.std((1, 2))
        ref_m = float(np.percentile(mean, 75))
        ref_s = float(np.percentile(sd, 75))
        times = it["in"] + np.arange(len(x)) * 2 / fps
        bad = (mean < 0.06) | (mean < 0.55 * ref_m) | (sd < 0.35 * ref_s) | (sd < 0.012)
        if bad.any():
            flagged += 1
            idx = np.where(bad)[0]
            head = idx[idx < len(x) / 2]
            tail = idx[idx >= len(x) / 2]
            sug_in = it["in"] + (head.max() + 1) * 2 / fps if len(head) else it["in"]
            sug_out = it["in"] + tail.min() * 2 / fps if len(tail) else it["out"]
            span = ", ".join(f"{times[i]:.2f}(m{mean[i]:.2f} s{sd[i]:.3f})" for i in idx[:6])
            more = f" +{len(idx) - 6}" if len(idx) > 6 else ""
            print(f"{t_item:7.2f}  {it.get('note', '')[:28]:28s} src {it['in']:.2f}-{it['out']:.2f}  "
                  f"ref m{ref_m:.2f} s{ref_s:.3f}  bad: {span}{more}  -> in>={sug_in:.2f} out<={sug_out:.2f}",
                  flush=True)
    print(f"flagged {flagged}")


if __name__ == "__main__":
    main()
