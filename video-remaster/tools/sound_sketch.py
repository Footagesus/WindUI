"""The film's sound in miniature: Voice A + the user's six tracks + room tone and wind,
laid out on the edit bible's arc (cold open -> huddle -> line -> the worst -> silence
-> grief -> sight fade -> end card). No picture yet; a black listening video carries
lowercase captions and a label naming the beat and the track.

    python3 tools/sound_sketch.py

writes work/sketch/sound_sketch.wav, .ass, .mp4 (720p) and work/sketch/mix_spec.json
"""
import json
import os
import re
import subprocess
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import dsp  # noqa: E402
import mix  # noqa: E402

SR = dsp.SR
OUT = os.path.join(PROJ, "work", "sketch")
VO_WAV = os.path.join(PROJ, "work", "voice_tests", "voiceA_full_inter.wav")
VO_ASS = os.path.join(PROJ, "work", "voice_tests", "voiceA_full_inter.ass")
FONTS = os.path.join(HERE, "fonts")

DUR = 172.0
# where each narration line lands in the sketch (index into the passage's 10 lines)
VO_AT = [3.0, 50.0, 56.5, 74.0, 84.0, 89.0, 96.6, 112.5, 115.5, 127.0]
MUSIC = [
    dict(file="music/music_analogue_winter_REUPLOAD.m4a", src_in=0.0, at=0.0, dur=13.5, fade_in=1.0, fade_out=2.5),
    dict(file="music/music_home.m4a", src_in=1.0, at=17.0, dur=28.0, fade_in=2.5, fade_out=3.0),
    dict(file="music/music_bipolar.m4a", src_in=0.0, at=44.0, dur=27.0, fade_in=0.5, fade_out=4.0),
    dict(file="music/music_fever_dream.m4a", src_in=32.0, at=68.0, dur=33.0, fade_in=4.0, fade_out=0.0),
    dict(file="music/music_in_the_bleak_midwinter.m4a", src_in=79.0, at=109.0, dur=17.0, fade_in=3.0, fade_out=1.0),
    dict(file="music/music_horizons_REUPLOAD.m4a", src_in=0.0, at=123.0, dur=49.0, fade_in=0.0, fade_out=8.0),
]
SILENCE = [[100.5, 109.0]]                       # the worst moment + the aftermath hold
SMOTHER = [dict(start=133.0, ramp=3.0, end=141.0, ramp_out=4.0, cutoff=450.0)]
BEATS = [  # (start, end, label)
    (0.0, 11.0, "cold open  ·  analogue winter"),
    (11.0, 17.0, "title  ·  the bass lands, then silence"),
    (17.0, 44.0, "part one: the huddle  ·  home"),
    (44.0, 68.0, "part two: the line  ·  bipolar"),
    (68.0, 100.5, "part three: the worst  ·  fever dream"),
    (100.5, 109.0, "the worst moment  ·  no music, room tone only"),
    (109.0, 123.0, "aftermath  ·  in the bleak midwinter"),
    (123.0, 141.0, "part four: what remains  ·  horizons"),
    (141.0, DUR, "end card  ·  horizons"),
]
NOTES = [(133.0, 141.0, "sight fades: the world's sound dulls with it")]
END_CARD = (145.0, 163.0, "a future that isn't coming.")


def ass_time(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def parse_lines(path):
    out = []
    for ln in open(path, encoding="utf-8"):
        m = re.match(r"Dialogue: \d+,([\d:.]+),([\d:.]+),Line,,\d+,\d+,\d+,,(?:\{[^}]*\})?(.*)", ln.strip())
        if m:
            to_s = lambda x: sum(float(p) * 60 ** i for i, p in enumerate(reversed(x.split(":"))))  # noqa: E731
            out.append((to_s(m.group(1)), to_s(m.group(2)), m.group(3)))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    vo, sr = sf.read(VO_WAV, dtype="float64")
    if vo.ndim == 2:
        vo = vo.mean(1)
    if sr != SR:
        vo = dsp.resample(vo, sr, SR)
    lines = parse_lines(VO_ASS)
    assert len(lines) == len(VO_AT), (len(lines), len(VO_AT))

    # room tone at the level the narrator's room really has (the pre-roll before line 1)
    pre = vo[int(0.4 * SR): int((lines[0][0] - 0.3) * SR)]
    rt_rms = float(np.sqrt(np.mean(pre ** 2)))
    rt = dsp.room_tone(DUR + 1.0, SR, level_db=-60.0)[: int(DUR * SR)]
    rt = rt / (np.sqrt(np.mean(rt ** 2)) + 1e-12) * rt_rms
    sf.write(os.path.join(OUT, "roomtone.wav"), np.stack([rt, rt], 1).astype(np.float32), SR)

    vo_items, caps = [], []
    for k, ((a, b, text), at) in enumerate(zip(lines, VO_AT)):
        nxt = lines[k + 1][0] if k + 1 < len(lines) else len(vo) / SR
        s0, s1 = max(0.0, a - 0.12), min(nxt - 0.02, b + 0.30)
        seg = vo[int(s0 * SR): int(s1 * SR)].copy()
        r = int(0.025 * SR)
        seg[:r] *= np.linspace(0, 1, r); seg[-r:] *= np.linspace(1, 0, r)
        p = os.path.join(OUT, f"vo_{k + 1:02d}.wav")
        sf.write(p, np.stack([seg, seg], 1).astype(np.float32), SR)
        vo_items.append({"file": os.path.relpath(p, PROJ), "at": at - 0.12})
        caps.append((at, at + (b - a), text))

    spec = {"duration": DUR, "vo": vo_items, "music": MUSIC, "music_ref_lufs": -20.0,
            "sfx": [{"file": "work/sketch/roomtone.wav", "at": 0.0},
                    {"gen": "wind", "args": {"seconds": DUR, "intensity": 0.22}, "at": 0.0, "gain_db": -8,
                     "fade_in": 3.0, "fade_out": 6.0}],
            "silence": SILENCE, "smother": SMOTHER}
    spec_p = os.path.join(OUT, "mix_spec.json")
    json.dump(spec, open(spec_p, "w"), indent=1)
    wav = os.path.join(OUT, "sound_sketch.wav")
    info, stems = mix.render_mix(spec_p, wav)
    print("mix", info)

    # proof that the silence window has no music in it
    m = stems["music"]
    i, j = int((SILENCE[0][0] + 0.05) * SR), int((SILENCE[0][1] - 0.05) * SR)
    print("music peak inside silence window:", float(np.abs(m[i:j]).max()))

    # listening video
    ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "WrapStyle: 0", "",
           "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, "
           "Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
           "Alignment, MarginL, MarginR, MarginV, Encoding",
           "Style: Line,Inter,46,&H00D6E0E6,&H00D6E0E6,&H00000000,&H64000000,0,0,0,0,100,100,0.3,0,1,0,1.2,2,240,240,150,1",
           "Style: Beat,Inter Light,26,&H00A0A8AC,&H00A0A8AC,&H00000000,&H00000000,0,0,0,0,100,100,2,0,1,0,0,7,80,80,70,1",
           "Style: Note,Inter Light,26,&H006E7A8C,&H006E7A8C,&H00000000,&H00000000,0,0,0,0,100,100,1,0,1,0,0,8,80,80,120,1",
           "Style: End,Inter,60,&H00D6E0E6,&H00D6E0E6,&H00000000,&H00000000,0,0,0,0,100,100,0.5,0,1,0,0,5,0,0,0,1",
           "", "[Events]",
           "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for a, b, lab in BEATS:
        ass.append(f"Dialogue: 0,{ass_time(a + 0.1)},{ass_time(b - 0.1)},Beat,,0,0,0,,{{\\fad(400,400)}}{lab}")
    for a, b, lab in NOTES:
        ass.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},Note,,0,0,0,,{{\\fad(600,600)}}{lab}")
    for a, b, text in caps:
        ass.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b + 0.35)},Line,,0,0,0,,{{\\fad(240,300)}}{text.lower()}")
    a, b, t = END_CARD
    ass.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},End,,0,0,0,,{{\\fad(1500,1800)}}{t}")
    ass_p = os.path.join(OUT, "sound_sketch.ass")
    open(ass_p, "w", encoding="utf-8").write("\n".join(ass) + "\n")

    mp4 = os.path.join(OUT, "sound_sketch_720p.mp4")
    vf = (f"noise=alls=3:allf=t,vignette=PI/4.5,subtitles={ass_p}:fontsdir={FONTS},"
          "scale=1280:720:flags=lanczos,format=yuv420p")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x0b0b0b:s=1920x1080:r=24:d={DUR}",
                    "-i", wav, "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "30",
                    "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", mp4], check=True)
    print("wrote", mp4)


if __name__ == "__main__":
    main()
