"""Render a chapter's narration with Chatterbox (open model, local CPU), one WAV per
block, every line checked by speech recognition and re-taken if a word is wrong.

usage (TTS venv):
  work/venv_tts/bin/python tools/vo_blocks_cb.py film/ch02_chickens/narration.json work/ch02/vo_cb \
      --ref work/voice_v2/ref_elder.wav [--pause-scale 0.8] [--tries 4] [block_id ...]
      [--exag 0.35 --cfg 0.4 --temp 0.7] [--free bloxd,noa]  (voice style; invented words ASR may mishear)

Same outputs as tools/vo_blocks.py: <out>/<id>.wav (48 kHz, -16 LUFS) and <out>/timings.json
  {id: {"file": ..., "dur": s, "lines": [{"text", "start", "end"}, ...]}}
with 0.6 s of lead-in and 1.2 s of tail in every file. The reference clip sets the timbre;
only our own synthetic clips are ever used as references, never a real person.
"""
from __future__ import annotations

import json
import os
import sys
import zlib

import numpy as np
import soundfile as sf
import torch

sys.path.insert(0, os.path.dirname(__file__))
import asr_check  # noqa: E402
import dsp  # noqa: E402
import voice_lab  # noqa: E402

torch.set_num_threads(4)
LEAD, TAIL = 0.6, 1.2


def take(model, text, ref, seed, exaggeration=0.35, cfg=0.4, temperature=0.7):
    torch.manual_seed(seed)
    w = model.generate(text, audio_prompt_path=ref, exaggeration=exaggeration, cfg_weight=cfg, temperature=temperature)
    y = w.squeeze(0).numpy().astype(np.float64)
    y = dsp.trim_silence(y, model.sr, thresh_db=-45, keep_ms=40)
    return dsp.resample(y, model.sr, dsp.SR)


STYLE = {}   # exaggeration / cfg / temperature overrides from the command line
FREE = ()    # invented words the ASR check may mishear


def best_take(model, text, ref, seed, tries=4, tmp="work/_vo_take.wav"):
    best = None
    for k in range(tries):
        y = take(model, text, ref, seed + 101 * k, **STYLE)
        sf.write(tmp, y.astype(np.float32), dsp.SR)
        heard = asr_check.transcribe(tmp)
        wer, diffs = asr_check.score(text, heard, FREE)
        dur_ok = len(y) / dsp.SR < 0.75 * len(text) / 7.0 + 2.5      # catches run-on babble at the end
        if best is None or (wer, not dur_ok) < (best[1], not best[3]):
            best = (y, wer, diffs, dur_ok, k)
        if wer == 0 and dur_ok:
            break
    return best


def main():
    args = sys.argv[1:]
    spec_path, out_dir = args[0], args[1]
    ref = args[args.index("--ref") + 1]
    ps = float(args[args.index("--pause-scale") + 1]) if "--pause-scale" in args else 0.8
    tries = int(args[args.index("--tries") + 1]) if "--tries" in args else 4
    global FREE
    for flag, key in (("--exag", "exaggeration"), ("--cfg", "cfg"), ("--temp", "temperature")):
        if flag in args:
            STYLE[key] = float(args[args.index(flag) + 1])
    if "--free" in args:
        FREE = tuple(args[args.index("--free") + 1].split(","))
    skip = {i for i, a in enumerate(args) if a in ("--ref", "--pause-scale", "--tries", "--exag", "--cfg", "--temp", "--free")}
    skip |= {i + 1 for i in skip}
    only = {a for i, a in enumerate(args[2:], 2) if i not in skip} or None
    spec = json.load(open(spec_path))
    os.makedirs(out_dir, exist_ok=True)
    tpath = os.path.join(out_dir, "timings.json")
    timings = json.load(open(tpath)) if os.path.exists(tpath) else {}
    from chatterbox.tts import ChatterboxTTS
    model = ChatterboxTTS.from_pretrained(device="cpu")
    report = []
    for b in spec["blocks"]:
        if only and b["id"] not in only:
            continue
        parts, tim, t = [np.zeros(int(LEAD * dsp.SR))], [], LEAD
        seed = zlib.crc32(b["id"].encode()) % 10000
        for li, (text, pause) in enumerate(b["lines"]):
            y, wer, diffs, dur_ok, k = best_take(model, text, ref, seed + li * 7, tries=tries)
            report.append({"block": b["id"], "line": li, "wer": round(wer, 3), "take": k, "diffs": diffs[:4]})
            tim.append({"text": text, "start": round(t, 3), "end": round(t + len(y) / dsp.SR, 3)})
            parts.append(y)
            t += len(y) / dsp.SR
            p = max(0.12, float(pause) * ps)
            parts.append(np.zeros(int(p * dsp.SR)))
            t += p
            print(json.dumps(report[-1]), flush=True)
        parts.append(np.zeros(int(TAIL * dsp.SR)))
        x = voice_lab.finish(np.concatenate(parts))
        rt = dsp.room_tone(len(x) / dsp.SR + 1.0, dsp.SR, level_db=-62.0)[: len(x)]
        x = dsp.normalize_lufs(x + rt, -16.0)
        p = os.path.join(out_dir, f"{b['id']}.wav")
        sf.write(p, x.astype(np.float32), dsp.SR, subtype="PCM_24")
        timings[b["id"]] = {"file": p, "dur": round(len(x) / dsp.SR, 3), "lines": tim}
        json.dump(timings, open(tpath, "w"), indent=1)
        print(f"BLOCK {b['id']} {len(x) / dsp.SR:.2f}s", flush=True)
    rpath = os.path.join(out_dir, "asr_report.json")
    done = {r["block"] for r in report}
    old = [r for r in json.load(open(rpath)) if r["block"] not in done] if os.path.exists(rpath) else []
    json.dump(old + report, open(rpath, "w"), indent=1)


if __name__ == "__main__":
    main()
