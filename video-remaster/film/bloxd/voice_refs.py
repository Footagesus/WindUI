"""Make synthetic Kokoro reference clips for the Bloxd narrator (young American male),
then Chatterbox test reads with each. Only our own synthetic clips are ever used as
references. Refs (system python, needs kokoro_onnx):  python3 film/bloxd/voice_refs.py OUT
Test reads (TTS venv, Chatterbox):       work/venv_tts/bin/python film/bloxd/voice_refs.py OUT --cb"""
import os
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))
import dsp  # noqa: E402
import narrator as N  # noqa: E402
import voice_lab as VL  # noqa: E402

REF_TEXT = ("So here's the thing about this game. Nobody really planned for it to get this big. "
            "It started as a tiny parkour project, and within a couple of years, millions of people were playing it every month.")
TEST = ["This is Bloxd. A block game you play in a browser tab. No download, no account, nothing.",
        "And somehow, it became one of the most played games on the planet.",
        "But over the last few weeks, something changed."]
REFS = {
    "ref_michael": N.Voice("ref_michael", {"am_michael": 1.0}, "en-us", 1.0),
    "ref_fenrir": N.Voice("ref_fenrir", {"am_fenrir": 1.0}, "en-us", 1.0),
    "ref_puck": N.Voice("ref_puck", {"am_puck": 1.0}, "en-us", 1.0),
    "ref_mix": N.Voice("ref_mix", {"am_michael": 0.6, "am_fenrir": 0.4}, "en-us", 1.0),
}

if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for key, v in ([] if "--cb" in sys.argv else REFS.items()):
        x = VL.kokoro_take(v, [(REF_TEXT, 0.0)])
        x = x / (np.max(np.abs(x)) + 1e-9) * 0.7
        sf.write(os.path.join(out, key + ".wav"), x.astype(np.float32), dsp.SR)
        print(key, round(len(x) / dsp.SR, 1), "s")
    if "--cb" in sys.argv:
        import torch
        from chatterbox.tts import ChatterboxTTS
        torch.set_num_threads(4)
        model = ChatterboxTTS.from_pretrained(device="cpu")
        for key in REFS:
            parts = []
            for i, line in enumerate(TEST):
                torch.manual_seed(7 + i)
                w = model.generate(line, audio_prompt_path=os.path.join(out, key + ".wav"), exaggeration=0.5,
                                   cfg_weight=0.45, temperature=0.75)
                y = dsp.trim_silence(w.squeeze(0).numpy().astype(np.float64), model.sr, thresh_db=-45, keep_ms=40)
                parts += [dsp.resample(y, model.sr, dsp.SR), np.zeros(int(0.45 * dsp.SR))]
            y = VL.finish(np.concatenate(parts))
            sf.write(os.path.join(out, "cb_" + key + ".wav"), y.astype(np.float32), dsp.SR, subtype="PCM_24")
            print("cb", key, round(len(y) / dsp.SR, 1), "s")
