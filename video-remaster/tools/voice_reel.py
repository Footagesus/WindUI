"""Build a voice-audition reel: every candidate reads the user's own passage
(first two paragraphs), then one candidate reads the full passage.
Output: work/voice_tests/voice_reel.mp4 (1080p, captions + labels burned in)."""
from __future__ import annotations

import os
import subprocess
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(__file__))
import dsp  # noqa: E402
import narrator as N  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "work", "voice_tests")
FONTS = os.path.join(HERE, "fonts")

# The user's passage (two grammar slips fixed: "grasp onto life", "lying flat").
P1 = [("The chicks are huddled together, not knowing where fate will bring them.", 1.25)]
P2 = [("Their bones break from rough handling.", 0.62),
      ("They fall, their bodies and faces lying flat, crushed straight into the dirt.", 0.72),
      ("Their own siblings step over them, crawling across broken backs and deformed limbs.", 1.3)]
P3 = [("Their lungs breathe heavily.", 0.55),
      ("They struggle to grasp onto life, holding out for a better future for themselves.", 0.42),
      ("A future that isn't coming.", 1.35)]
P4 = [("They are tired.", 0.45),
      ("They are hopeless.", 0.72),
      ("They try to run, try not to confront the situation, but they are forced to face it head-on, as their sight slowly fades.", 1.6)]

SHORT = P1 + P2
FULL = P1 + P2 + P3 + P4
FULL_VOICE = "C"

DESC = {"A": "BRITISH  ·  MEASURED STORYTELLER",
        "B": "BRITISH  ·  DEEP, GRAVELLED",
        "C": "AMERICAN  ·  ELDER, FAINT TREMOR",
        "D": "BRITISH  ·  ELDER, FAINT TREMOR"}


def ass_time(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def main():
    os.makedirs(OUT, exist_ok=True)
    sr = dsp.SR
    pieces, events, t = [], [], 0.0

    def gap(sec):
        nonlocal t
        pieces.append(dsp.room_tone(sec + 0.5, sr, level_db=-62.0)[: int(sec * sr)])
        t += sec

    def voice_block(key, lines, title):
        nonlocal t
        v = N.PRESETS[key]
        events.append(("Label", t + 0.15, t + 2.6, title))
        events.append(("Desc", t + 0.45, t + 2.6, DESC[key]))
        gap(2.4)
        x, tim = N.render(lines, v, lead=0.3, tail=0.9)
        x = dsp.normalize_lufs(x, -16.0)
        for d in tim:
            events.append(("Line", t + d["start"] - 0.05, t + d["end"] + 0.35, d["text"]))
        events.append(("Corner", t, t + len(x) / sr, f"VOICE {key}"))
        pieces.append(x)
        t += len(x) / sr
        gap(1.2)

    keys = sys.argv[1] if len(sys.argv) > 1 else "ABCD"
    full = sys.argv[2] if len(sys.argv) > 2 else FULL_VOICE
    for key in keys.replace("-", ""):
        voice_block(key, SHORT, f"VOICE  {key}")
        print("rendered", key, round(t, 1))
    if full != "-":
        voice_block(full, FULL, f"VOICE  {full}  —  FULL PASSAGE")
    audio = np.concatenate(pieces)
    tag = sys.argv[3] if len(sys.argv) > 3 else "voice_reel"
    wav = os.path.join(OUT, f"{tag}.wav")
    sf.write(wav, audio.astype(np.float32), sr, subtype="PCM_24")

    # --- ASS captions ------------------------------------------------------
    bone, ash, dim = "&H00D6E2E8", "&H00C7D3D9", "&H007E878C"
    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Label,Inter Medium,64,{bone},{bone},&H00000000,&H00000000,0,0,0,0,100,100,14,0,1,0,0,5,0,0,40,1
Style: Desc,Inter Light,24,{dim},{dim},&H00000000,&H00000000,0,0,0,0,100,100,6,0,1,0,0,5,0,0,0,1
Style: Line,Inter,44,{ash},{ash},&H00000000,&H64000000,0,0,0,0,100,100,0.5,0,1,0,1.2,2,260,260,150,1
Style: Corner,Inter Light,22,{dim},{dim},&H00000000,&H00000000,0,0,0,0,100,100,5,0,1,0,0,7,70,70,60,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for style, a, b, text in events:
        if style == "Label":
            txt = r"{\fad(500,450)\pos(960,505)}" + text
        elif style == "Desc":
            txt = r"{\fad(600,450)\pos(960,585)}" + text
        elif style == "Line":
            txt = r"{\fad(260,320)}" + text
        else:
            txt = r"{\fad(400,400)}" + text
        lines.append(f"Dialogue: 0,{ass_time(max(0, a))},{ass_time(b)},{style},,0,0,0,,{txt}")
    ass = os.path.join(OUT, f"{tag}.ass")
    with open(ass, "w") as f:
        f.write(hdr + "\n".join(lines) + "\n")

    # --- video: near-black field, living grain, soft vignette, captions -----
    dur = len(audio) / sr
    mp4 = os.path.join(OUT, f"{tag}.mp4")
    vf = (f"noise=alls=3:allf=t,"
          f"vignette=angle=PI/4.2:mode=forward,"
          f"subtitles='{ass}':fontsdir='{FONTS}',scale=1280:720:flags=lanczos,format=yuv420p")
    cmd = ["ffmpeg", "-v", "error", "-y",
           "-f", "lavfi", "-i", f"color=c=0x0c0b0b:s=1920x1080:r=24:d={dur:.3f}",
           "-i", wav, "-vf", vf,
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "28",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", mp4]
    subprocess.run(cmd, check=True)
    print("reel", mp4, round(dur, 1), "s")


if __name__ == "__main__":
    main()
