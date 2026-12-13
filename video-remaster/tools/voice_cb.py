"""Chatterbox narrator test (open model by Resemble AI, MIT licence, runs locally on CPU).

Run with the TTS venv:  work/venv_tts/bin/python tools/voice_cb.py OUT_DIR [REF_WAV ...]

Makes one sample per engine/voice. A reference wav, when given, sets the
timbre; we only ever pass our own synthetic Kokoro clips, never a real
person's recording. Output is raw (no processing) so the comparison is fair;
tools/narrator.py applies the same light finishing to every candidate.
"""
from __future__ import annotations

import json
import os
import sys
import time

import torch
import torchaudio as ta

torch.set_num_threads(4)

LINES = [
    "The chicks are huddled together, not knowing where fate will bring them.",
    "The males will never lay an egg. So they are waste.",
    "They struggle to grasp onto life, holding out for a better future for themselves.",
    "A future that isn't coming.",
]
PAUSES = [1.0, 0.9, 0.7, 0.0]


def join(chunks, sr):
    out = []
    for w, p in zip(chunks, PAUSES):
        out.append(w)
        out.append(torch.zeros(1, int(p * sr)))
    return torch.cat(out, dim=1)


def run(model, name, out_dir, **kw):
    t = time.time()
    chunks = [model.generate(line, **kw) for line in LINES]
    wav = join(chunks, model.sr)
    path = os.path.join(out_dir, f"{name}.wav")
    ta.save(path, wav, model.sr)
    took = time.time() - t
    print(json.dumps({"name": name, "seconds_audio": round(wav.shape[1] / model.sr, 2), "seconds_cpu": round(took, 1)}),
          flush=True)


def main():
    out_dir = sys.argv[1]
    refs = sys.argv[2:]
    os.makedirs(out_dir, exist_ok=True)
    torch.manual_seed(7)

    from chatterbox.tts import ChatterboxTTS
    m = ChatterboxTTS.from_pretrained(device="cpu")
    # calm, deliberate read: low exaggeration, lower cfg = slower pacing
    run(m, "cb_default", out_dir, exaggeration=0.35, cfg_weight=0.4, temperature=0.7)
    for r in refs:
        tag = os.path.splitext(os.path.basename(r))[0]
        run(m, f"cb_{tag}", out_dir, audio_prompt_path=r, exaggeration=0.35, cfg_weight=0.4, temperature=0.7)
    del m

    from chatterbox.tts_turbo import ChatterboxTurboTTS
    t = ChatterboxTurboTTS.from_pretrained(device="cpu")
    run(t, "cbt_default", out_dir, temperature=0.7)
    for r in refs:
        tag = os.path.splitext(os.path.basename(r))[0]
        run(t, f"cbt_{tag}", out_dir, audio_prompt_path=r, temperature=0.7)


if __name__ == "__main__":
    main()
