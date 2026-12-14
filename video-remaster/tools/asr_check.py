"""Speech check: transcribe narration takes with Whisper (open model, runs locally)
and score them against the script, so a synthetic take that skips, repeats or
invents words is caught before it reaches the mix.

Run with the TTS venv:
  work/venv_tts/bin/python tools/asr_check.py SCRIPT.txt WAV [WAV ...]   (one expected text for all)
  work/venv_tts/bin/python tools/asr_check.py --json CHECKS.json          ([{"wav":..., "text":...}, ...])
Prints one JSON line per file: word error rate, the transcript, and the differences.
"""
from __future__ import annotations

import difflib
import json
import re
import sys

import numpy as np
import soundfile as sf
import torch

torch.set_num_threads(4)
MODEL = "openai/whisper-base.en"
_pipe = None

UK_US = {"colour": "color", "grey": "gray", "favour": "favor", "behaviour": "behavior", "labour": "labor",
         "neighbour": "neighbor", "centre": "center", "metre": "meter", "litre": "liter", "kilogrammes": "kilograms"}
_ONES = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
         "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
         "seventeen": 17, "eighteen": 18, "nineteen": 19}
_TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
_SCALE = {"hundred": 100, "thousand": 1000, "million": 1000000}


def _numbers(tokens):
    """Spelled-out numbers -> digits ('three hundred' -> '300', 'twelve million' -> '12000000'),
    and digit strings with scale words folded the same way, so 'twelve million' == '12 million'."""
    out, i = [], 0
    while i < len(tokens):
        t = tokens[i]
        if t in _ONES or t in _TENS or t.isdigit() or (t == "a" and i + 1 < len(tokens) and tokens[i + 1] in _SCALE):
            total, cur, j, used = 0, 0, i, False
            while j < len(tokens):
                w = tokens[j]
                if w in _ONES:
                    cur += _ONES[w]
                elif w in _TENS:
                    cur += _TENS[w]
                elif w.isdigit():
                    cur += int(w)
                elif w == "a" and j + 1 < len(tokens) and tokens[j + 1] in _SCALE and not used:
                    cur += 1
                elif w in _SCALE and (cur or used):
                    if _SCALE[w] == 100:
                        cur *= 100
                    else:
                        total += cur * _SCALE[w]
                        cur = 0
                else:
                    break
                used = True
                j += 1
            if used and j > i:
                out.append(str(total + cur))
                i = j
                continue
        out.append(t)
        i += 1
    return out


def norm(s):
    s = s.lower().replace("’", "'").replace("-", " ")
    s = re.sub(r"(\d),(\d)", r"\1\2", s)
    s = re.sub(r"[^a-z0-9' ]+", " ", s)
    return _numbers([UK_US.get(w, w) for w in s.split()])


def pipe():
    global _pipe
    if _pipe is None:
        from transformers import pipeline
        _pipe = pipeline("automatic-speech-recognition", model=MODEL, device="cpu")
    return _pipe


def transcribe(path):
    x, sr = sf.read(path, dtype="float32", always_2d=True)
    x = x.mean(1)
    if sr != 16000:
        import librosa
        x = librosa.resample(x, orig_sr=sr, target_sr=16000)
    out = pipe()({"raw": x, "sampling_rate": 16000}, return_timestamps=True)
    return out["text"].strip()


def score(expected, got, free=()):
    """Word error rate of `got` against `expected`. Words in `free` are invented names
    (e.g. 'bloxd') that ASR can't spell: a replacement of only such words by up to
    two heard words per name is not counted as an error."""
    a, b = norm(expected), norm(got)
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    edits, diffs = 0, []
    free = {w.lower() for w in free}
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "replace" and free and all(w in free for w in a[i1:i2]) and (j2 - j1) <= 2 * (i2 - i1):
            continue
        if op != "equal":
            edits += max(i2 - i1, j2 - j1)
            diffs.append(f"{op}: {' '.join(a[i1:i2])!r} -> {' '.join(b[j1:j2])!r}")
    return edits / max(1, len(a)), diffs


def main():
    if sys.argv[1] == "--json":
        checks = json.load(open(sys.argv[2]))
    else:
        text = open(sys.argv[1]).read()
        checks = [{"wav": w, "text": text} for w in sys.argv[2:]]
    for c in checks:
        got = transcribe(c["wav"])
        wer, diffs = score(c["text"], got)
        print(json.dumps({"wav": c["wav"], "wer": round(wer, 3), "heard": got, "diffs": diffs[:8]}), flush=True)


if __name__ == "__main__":
    main()
