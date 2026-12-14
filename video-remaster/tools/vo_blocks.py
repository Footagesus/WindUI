"""Render a chapter's narration, one WAV per block, with Voice A and the realism chain.

usage: python3 tools/vo_blocks.py film/ch02_chickens/narration.json work/ch02/vo [block_id ...]

Writes <out>/<id>.wav (48 kHz, -16 LUFS) and <out>/timings.json:
  {id: {"file": ..., "dur": s, "lines": [{"text", "start", "end"}, ...]}}
Line times are relative to the start of the block's file (the file has 0.6 s of lead-in).
"""
from __future__ import annotations

import json
import zlib
import os
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(__file__))
import dsp  # noqa: E402
import narrator  # noqa: E402


def main(spec_path, out_dir, only=None):
    spec = json.load(open(spec_path))
    v = narrator.PRESETS[spec.get("voice", "A")]
    os.makedirs(out_dir, exist_ok=True)
    tpath = os.path.join(out_dir, "timings.json")
    timings = json.load(open(tpath)) if os.path.exists(tpath) else {}
    for b in spec["blocks"]:
        if only and b["id"] not in only:
            continue
        lines = [(t, float(p)) for t, p in b["lines"]]
        x, tim = narrator.render(lines, v, rng_seed=zlib.crc32(b["id"].encode()) % 10000)
        x = dsp.normalize_lufs(x, -16.0)
        p = os.path.join(out_dir, f"{b['id']}.wav")
        sf.write(p, x.astype(np.float32), dsp.SR, subtype="PCM_24")
        timings[b["id"]] = {"file": p, "dur": round(len(x) / dsp.SR, 3), "lines": tim}
        words = sum(len(t.split()) for t, _ in lines)
        print(f"{b['id']:5s} {len(x) / dsp.SR:6.2f}s  {words:3d} words", flush=True)
    json.dump(timings, open(tpath, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], set(sys.argv[3:]) or None)
