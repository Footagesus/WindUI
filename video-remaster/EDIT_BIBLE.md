# Edit bible: the chick film remaster

The rules every cut, line, sound and frame follows. Built from `research/01`
(titles and thumbnails), `research/02` (life and death on screen), `research/03`
(Visual Venture and fresh effects) and `research/04` (how Visual Venture and the BBC
Natural History Unit actually cut, measured on their own files), plus the user's own
decisions in this chat.

**Status (13 Dec):** the source is in, and the first chapter is cut (`film/ch02_chickens/`).
The parts marked **[CONFIRM]** were written before the footage arrived; §0.1 and the
chapter's build script supersede them where they differ.

## 0.1 The source (the only footage in this film)
- **What:** *Dominion* (2018), the makers' 4K master (3840×2160, 25 fps, H.264, 1:59:59),
  from the link the user gave. The makers release the film under **CC BY 4.0**; the end
  card of every chapter credits it ("footage from dominion (2018) · dominionmovement.com
  · cc by 4.0").
- **Every frame comes from that master.** No stock footage, no other films, no generated
  or AI-made images, no AI upscaling. Higgsfield is banned outright (the user's rule).
- **Its own sound:** the film's clean track (no narration, no music) carries the real
  sound of each place, including the workers' voices on hidden camera. It runs 8.2 ms
  early against the master (read it at T − 0.0082 s). Aerial and drone shots are digital
  silence on it; they get synthesised wind instead.
- **Chapters, in the order they are cut:** egg-laying hens and meat chickens
  (23:15–41:20) first; the rest of the film chapter by chapter after it.
- **Burned-in text** (location labels, Dominion's own subtitles, blurred timestamps) is
  cropped out or framed away, never shown; the workers' words are recaptioned in Inter
  (§7). Title cards and brand names in the footage are not used.
- **Measured** (`tools/style_analysis.py`, 23:30–41:10): 353 shots, ASL 3.0 s, median
  2.28 s (p10 0.97 s, p90 5.52 s); 317 hard cuts, 11 dissolves, 16 dips to black; 37%
  of the time static, 23% pans or drifts. The cut keeps the film's own pace and its own
  takes; it does not invent motion the camera did not make.

## 0.2 The 13 Dec turn (supersedes §0 rules 1, 4, 6 and 7 where they differ)
The user rejected the restrained first cut: *"the music transitions is abrupt, the voice
sounds funny not human, but largely the visuals have no visual effects, no motion
graphics … no flashes … boring … no sad music."* The new direction:

- **Voice.** Chatterbox (open model, MIT, local CPU) at natural pace (~130 wpm),
  timbre set by one of our own synthetic reference clips (never a real person's
  recording), light finishing only: no pitch shift, no tremor, no slow-down. Every line
  is checked by speech recognition (`tools/asr_check.py`) and re-taken if a word is
  wrong (`tools/vo_blocks_cb.py`). The four candidates sent on 13 Dec are in
  `work/voice_v2/send/`.
- **Punctuation, Visual Venture's way** (measured on his episodes: a riser into a hit
  at every junction, low boom swells on phrase changes, ~5–6 whooshes or swells a
  minute, the odd stutter hit). Picture and sound land together (`Cut.hit`,
  `Cut.swoosh`, `Cut.riser_into`, `Cut.text`, `Cut.throw` in the build script):
  - white flashes on junction cuts and on key words; crash zooms and whip pans
    through cuts; impact shake; punch-ins; freeze + flash + shutter;
  - a brief RGB-split glitch, at most once a minute, always under a glitch sound;
  - kinetic type (Inter SemiBold, bone white): one word or number per beat, never a
    sentence; counters for numbers ("12,000,000"); stacked words for lists;
    lower thirds for places and processes; chapter titles over dimmed footage;
    draw-on circles with a label to point at something in a frozen frame.
  - Effects are synthesised (`tools/sfx.py`): riser, hit, boom, whoosh, reverse swell,
    glitch, shutter, flash pop, text hit, ticks, sub drop, ring, swish.
- **Graphic moments are blurred**, not lingered on: `censor` events (heavy blur, grey,
  darker) with letterbox bars, a hit on the way in and an ear-ring tone after.
- **Music never stops and never cuts.** No dry lines, no hard mutes. Every change is
  an equal-power crossfade of 1–4.5 s, or happens under a hit. The music is more
  present (reference −18 LUFS, ducked ~6 dB under the voice), and sadder: "in the
  bleak midwinter" now carries the hatchery.
- **Voice effects:** an echo-and-hall throw on the last word of a key line, about one
  a minute ("bring them", "waste", "driven away").

---

## 0. The rules that matter most

1. **The narrator is a witness, not a character.** Old man (Voice A), quiet, level and blunt.
   He says what happens and never says how to feel.
2. **Two worlds of colour.** Life is bright, warm and crisp. Graphic parts drain to black
   and white. Colour drains slowly and comes back slowly, never in flickers.
3. **Show the witness, not the wound.** Cut away at contact, then hold the aftermath for
   5–10 s. No slow motion on suffering.
4. **Build, then stop.** The music builds, then cuts 2–4 s before the worst moment. The
   worst moment plays with no music, only room tone.
5. **Only the user's tracks.** These are diedlonely "home", "bipolar", "fever dream",
   "in the bleak midwinter" and "horizons", plus "analogue winter". No other music
   exists in this film. Sound effects are synthesised here; none are downloaded.
6. **One signature effect per sequence**, each used 1–3 times per film. Everything else is
   invisible craft: grain, weave, halation, clarity.
7. **No artifacts.** Nothing that looks digital, glitchy, AI-made or "trying too hard".
8. **Honest packaging.** The title and thumbnail promise only what the film shows. The
   thumbnail never shows harm.
9. **Context inside the film.** One calm line near the start says what this is.
   YouTube requires this to be in the video, not only in the description.

---

## 1. Why the narration hits so hard

The user asked: *why does this hit like that?* Their passage works for eight reasons.
Every line in the film must keep all eight.

| # | What the passage does | Example | Why it works |
|---|---|---|---|
| 1 | **Dramatic irony.** We know, they don't. | "not knowing where fate will bring them" | Suspense comes from the audience knowing what the characters don't (Hitchcock's bomb, research/02 §5.3). Every innocent image after that line becomes unbearable. |
| 2 | **Flat delivery of terrible facts.** | "Their bones break from rough handling." | No adjective tells you it is horrible. The gap between the calm voice and the event forces the viewer to supply the feeling. A feeling you produce yourself lands harder than one you are handed. |
| 3 | **Concrete, physical detail.** | "faces lying flat, crushed straight into the dirt" | Bodies, bones, lungs, faces and dirt. The brain simulates physical sensations; it does not simulate abstractions like "suffering". |
| 4 | **Small, young, helpless subjects.** | "The chicks… their siblings" | Baby features trigger the instinct to protect. Helplessness turns that instinct into pain, because the viewer cannot act. |
| 5 | **Indifference inside the family.** | "Their own siblings step over them" | Family should protect them, and here it cannot. The siblings are witnesses too, which mirrors the viewer: watching, unable to help. |
| 6 | **Short sentences and repetition.** | "They are tired. They are hopeless." | Short declaratives in the present tense feel inevitable and happening now. The repeated "They…" sounds like a list being read out. |
| 7 | **Hope taken back in the same breath.** | "holding out for a better future… a future that isn't coming" | The sentence opens hope and shuts it before the viewer can rest. |
| 8 | **The point of view slips inside at the end.** | "as their sight slowly fades" | After a whole passage outside, the last words put us behind their eyes. The film shows this with the sight-fade effect, so the viewer's own sight fades with them. |

It also never moralises. It does not say who is to blame or what to do. That silence is
where the viewer's conscience goes.

---

## 2. Narration rules

### 2.1 Voice
- **Voice A**: British, measured, an old storyteller. About 112 words per minute, with
  pauses. It is built offline from Kokoro (style `bm_george`) and run through the
  realism chain in `tools/narrator.py`:
  - human pause jitter;
  - formant-preserving pitch drop;
  - proximity EQ, compression and soft saturation;
  - a small-room reverb;
  - continuous room tone, so there is never digital silence.
- **Delivery:** level and close. Never perform the emotion. The picture carries the alarm.

### 2.2 How to write a line
- **Person and tense:** third person ("they", "it", "one of them"), present tense, as in
  the user's passage. The narrator never says "I" or "we".
- **Length:** mostly 4–12 words. At most one long sentence per paragraph, used for the
  turn (as in rule 7 above).
- **Shape of a beat:** what we see → what happens to the body → the consequence → the
  turn.
- **One fact per sentence.** Say each harm once, plainly, and move on.
- **Only what the picture shows.** Never narrate an event the footage does not contain
  (research/02 §5.4). If a line claims a cause ("rough handling"), the footage must
  show it.
- **No invented individual.** Say "a chick" or "one of them", never "she" or "the same
  chick", unless the footage really shows the same animal. The BBC admits its famous
  iguana was cut from several animals (research/04 §2.1); in a film about real handling,
  that would be a false claim.

### 2.3 Banned
- **Judgement adjectives:** horrific, cruel, evil, heartbreaking, sad, tragic, shocking,
  disturbing.
- **Sentimental diminutives:** "poor little", "tiny babies", "innocent souls".
- **Questions, "imagine…", exclamations, and "you" addressed to the viewer.**
- **Moralising or calls to action** inside the narration. If the user wants a closing
  lesson (Visual Venture ends every episode with one), it is one plain sentence on the
  end card, written by the user.
- **Gore beyond what the picture shows.**

### 2.4 Timing
- **Between sentences:** 0.6–1.2 s.
- **Between paragraphs:** 2–4 s.
- **Around a death:**
  - silence for 2–4 s before the line;
  - at least 3 s after it.
- **Never narrate over the worst seconds.** Let the room tone carry them.
- **Density, by part** (research/04 §6.1). Overall it stays about 50–60%.
  | Part | Narration share of runtime | Why |
  |---|---|---|
  | Cold open, parts one and two | 70–80% | Visual Venture's information density (it runs ~88%) |
  | Part three and the worst moment | 20–30%, none over action | The BBC's narration-free action: ~90 s through the snake chase |
  | Part four | about 50% | |
- **No accidental dead air.** Visual Venture's median pause is 0.4 s and it almost never
  leaves 2 s of air (measured, research/04 §1.7). Our old man speaks slower (~110 wpm
  against their ~190), so every gap longer than a breath must be a chosen one.

### 2.5 The user's model passage (kept word for word, two grammar fixes)
> The chicks are huddled together, not knowing where fate will bring them. Their bones
> break from rough handling. They fall, their bodies and faces lying flat, crushed
> straight into the dirt. Their own siblings step over them, crawling across broken
> backs and deformed limbs. Their lungs breathe heavily. They struggle to grasp onto
> life, holding out for a better future for themselves. A future that isn't coming.
> They are tired. They are hopeless. They try to run, try not to confront the
> situation, but they are forced to face it head-on, as their sight slowly fades.

The two fixes were "gasp onto" → "grasp onto" and "laying" → "lying".

**[CONFIRM]** The rest of the film's narration gets written scene by scene, in this exact
voice, once the source footage is in. Every line is checked against the shot it plays
over.

---

## 3. Structure

The final runtime depends on the source footage; Visual Venture episodes run 15–25 min.
The beat sheet below is research/02 §7, adapted from predators to chicks. Here the threat
is the handling and the system, not an animal.

| Beat | Share of runtime | Picture | Grade | Music | Narration |
|---|---|---|---|---|---|
| **Cold open** | 0–4% (30–45 s) | A 3–6 s flash-forward to the line (movement, a hand, the belt; **never harm**), then one chick, alive and whole, in bright colour, held 6–10 s | Life | Room tone first; analogue winter's 11 s pad intro swells under the end of the open and **stops** (the junction, §3.1) | One line: the dramatic-irony line ("not knowing where fate will bring them") |
| **Title + context line** | 1–2% | Black; title; one calm context line | — | Cut to silence on the title | Context, as on-screen text (§7) |
| **Part one: the huddle** | to ~25% | The huddle, warmth, first steps. Introduce **one** chick the viewer can follow (one identifiable individual beats a crowd). | Life, at its most beautiful | home; plant its melody for 20–40 s | Sparse: who they are, where they are |
| Re-hook | ~25% | A first glimpse of the line | Life | Music out for the line | One open question, phrased as a statement |
| **Part two: the line** | 25–50% | Handling and movement. Escalation; release beats in between. | Starts draining at the first harm | bipolar, ducked under the voice; drops out at each near-miss | Blunt and physical |
| **Midpoint** | ~50% | The chick we follow meets the first real harm | Drain to grey (2–3 s) | Silence for the reveal | One line, then nothing |
| **Part three: the worst** | 50–70% | Fewer, longer shots. Intercut the chick with what is coming. | Grey | fever dream builds, then **cuts 2–4 s before** the worst moment | Stops before the worst moment |
| **The worst moment** | ~70% | Cut away at contact, or show it wide or obscured. A second or two at most. | Grey | **None.** Room tone only | None |
| **Aftermath** | 70–73% | Hold 5–10 s on the witnesses: the siblings, the empty space | Grey, living freeze if it holds | Silence, then in the bleak midwinter, softly | The siblings line, after the hold |
| **Part four: what remains** | 73–95% | The survivors; the sight-fade passage | Grey; colour only for life that goes on | in the bleak midwinter → horizons | The closing passage ("…as their sight slowly fades") over the sight fade |
| **End** | 95–100% | Black, then the end card ("a future that isn't coming.") | — | horizons resolves or fades | None. 2–3 s of black before the end screen |

**Re-hooks:** every 2–3 minutes, close one open question and open a new one
(research/02 §4.3).

### 3.1 Cutting rhythm (measured on Visual Venture and the BBC, research/04)
Visual Venture cuts every ~3 s, almost always with a hard cut, and never builds by
cutting faster. The BBC's snake chase does the opposite of the niche cliché: its shots get
**longer** toward the climax (average 2.6 s → 2.9 s → 6.2 s by third) and its longest take
(20.4 s, real time) is the climax itself. This film uses Visual Venture's rhythm for
information and the BBC's for dread.

| | Cold open, parts one and two | Part three and the worst | Part four |
|---|---|---|---|
| Average shot | 3.5–4 s; 6–8 s holds on the chick we follow | 6 → 8 s, lengthening | 5–8 s |
| Cuts per minute | 13–17 | 6–10 | 8–12 |
| Music state change | every beat; at least every 1–2 min | one build, then the cut | one every 2–3 min |

- **The longest take of the film sits just before the worst moment:** 12–20 s, uncut,
  real time, stillness first. The cut away at contact ends it (§0.3). Never stretch it
  with slow motion.
- **Hard cuts by default.** Dissolves (at most 10% of transitions) only for time
  passing, plus the 2–3 shadow dissolves (§5.1). Visual Venture measured 0 dissolves in
  one clip and 2 in the other.
- **Cut on the noun.** When the narrator names something the footage shows, the picture
  changes on the start of that word, or 1–2 frames before it.
- **Home base.** Return to one chick every 20–40 s in parts one and two (Visual Venture
  returns to its host every ~21 s). See the guardrail in §2.2.
- **Action, then reaction.** A look, what is seen, the reaction. Whatever threatens (hands,
  machine, belt) always enters from the same side of the frame.
- **No words over action.** Leave 20–40 s narration-free around each near-miss in part
  two, at least 15 s through the worst moment and its aftermath, and one 30–60 s block in
  part four.
- **J-cuts** at every change of place: the next place's sound arrives 0.5–1.5 s before its
  picture.
- **The junction** (cold open → title): a swell from the track itself, a hard stop, 0.3–1 s
  of room tone, then the title and the next cue start together. Visual Venture's cold
  opens end this way at 38–48 s.

---

## 4. Picture

### 4.1 Two worlds of colour (the user's direction)
| | **Life** | **Grey** |
|---|---|---|
| Used for | Everything alive and unharmed | Graphic parts: harm, injury, death, and the aftermath that follows |
| Look | Bright and warm with vibrance, crisp ("clarity"), clean highlights, fine grain | Black and white with deep blacks and a barely cool neutral tone (never sepia), heavier grain, a wider vignette |
| Code | `look.LIFE` (LUT) + `look.clarity` + halation 0.05 + grain 0.011 | `look.drain` → `look.to_mono` + grain 0.026 + vignette 0.34 |
| Preview | `process/13_grade_life_vs_grey.jpg` | same; the drain is in `process/14_colour_drain_strip.jpg` |

**Rules**
- **Drain:** over 1.5–3 s, starting on the first frame of harm or on the cut into it.
  The tone goes first and the colour after it (`look.drain`), so the halfway point never
  looks washed out.
- **Return:**
  - over 3–4 s, or on a cut to a new place;
  - only when the film moves to life again.
- **Never flicker between worlds.** At most one change of world per scene.
- **Blood reads as grey.** The red-weighted mono mix lifts reds toward mid-grey. This also
  matches YouTube's mitigating factors ("darken, desaturate", research/02 §5.3).

### 4.2 The restraint ladder for graphic moments (in order of preference)
1. Cut away before contact and hold the aftermath.
2. Show it wide, in shadow, or partly hidden.
3. Grey, darker and softer focus, so it matches the surrounding grade.
4. Blur, only as a last resort. Blur reads as censorship.

### 4.3 Base look (on every shot; invisible on its own)
- **Restore:** deblock, light denoise, deband (`look.restore_chain`), for web-quality
  sources.
- **Grain:** dense in the mid-tones, alive frame to frame (`look.GrainBank`). It doubles
  as dither for dark gradients.
- **Halation:** only on hard highlights, life world only.
- **Gate weave:** under 0.35 px.
- **Camera drift:** sub-pixel, under 4% over 10 s, in one float warp. No Ken Burns
  punch-ins. Visual Venture pushes into nearly every B-roll shot at 3–5% per second
  (measured); that is the faceless-channel look, and this film deliberately does not
  copy it.
- **Output:** 2560×1440, so YouTube serves its better codecs (VP9/AV1).

---

## 5. Effects

### 5.1 Signature effects (the budget per film)
| Effect | What it means | Budget | Tool |
|---|---|---|---|
| **Colour drain** | Life leaving the picture | Every graphic passage (it is the film's grammar) | `fx.mono` keyframes |
| **Sight fade** | The point of view slips inside; vision failing | **1×**, the final passage | `fx.sight_fade` |
| **Shadow dissolve** | Darkness swallows one shot into the next | 2–3× | `trans_in: shadow` |
| **Living freeze** | Time stops; the grain keeps breathing | 1–2×, aftermath holds | `freeze_tail` |
| **Hard cut to black + silence** | The world stops | 1–2×, before the worst moment | `black` + `mix.silence` |
| **Dry line** | The music falls away under one sentence; the voice carries on over room tone; the music comes back on a new phrase | 4–8×: the re-hook, near-misses, the midpoint line, the close | `mix` `"dry"` windows |
| **Breathing exposure** | The frame breathes with the chick (under 1%) | 1 sequence | `fx.breath` |

### 5.2 Banned
These read as editing clichés or as digital failure (research/03 §B1):
- orange-and-teal LUTs;
- fake letterbox bars;
- chromatic aberration or RGB split;
- glitch, datamosh, VHS or camcorder overlays;
- light-leak and film-burn packs, dust-and-scratches overlays;
- heavy or pulsing vignettes;
- velocity edits and speed ramps;
- zoom, spin and whip transitions;
- crash zooms and punch-ins;
- camera shake on beats;
- white-flash transitions;
- slow motion on suffering;
- whooshes or risers on cuts;
- typewriter text;
- 3D parallax on stills;
- icon explainers, animated websites, article highlights or any UI (Visual Venture's
  staple; banned by the user);
- uppercase pop captions of 2–3 words;
- AI-generated pictures, footage or effects.

---

## 6. Sound

### 6.1 Music: only the user's tracks (measured, 13 Dec)
**Where the files came from:**
- **bipolar, home, in the bleak midwinter, fever dream:** official uploads on diedlonely's
  SoundCloud.
- **horizons** (diedlonely & théos) and **analogue winter:** only fan re-uploads of the
  originals could be found. horizons is at 97 kb/s. Replace both with official copies
  when YouTube is reachable.

**How they were measured:** `tools/music_analysis.py` writes `work/music_analysis.json`.
The charts are `process/16_music_analysis.png` (energy over time and clean cut points)
and `process/17_music_spectrograms.png`.

| Track | Length | What the measurements show | Job | Where it goes | Cue points |
|---|---|---|---|---|---|
| analogue winter | 1:45 | The darkest sound: nothing above ~2 kHz. An 11 s pad intro, then deep sustained bass notes. No drums. Very steady (LRA 3). | The cold; dread bed | Cold open; the bass entrance lands on the title | intro 0:00–0:11 · bass enters 0:11 · ends 1:36 |
| home | 1:10 | The brightest track (harmonics up to 4–6 kHz). The clearest major key. Calm, steady, sparse. | Innocence, warmth: the life world | Part one: the huddle | break at 0:56 = music out for the re-hook |
| bipolar | 2:13 | A slow 30 s build from near silence, a repeating bass figure, the widest stereo, very dynamic (LRA 14), a 25 s drone tail | Unease, escalation | Part two: the line | build 0:00–0:30 · drone tail 1:46–2:12 under the midpoint drain |
| fever dream | 2:30 | The only minor-key track; less bass, more mid-range. Three stages: sparse notes, then bass from 0:31, then a high layer from 0:58. Decays from 2:00. | The worst; disorientation | Part three | climbs at 0:31 and 0:58 · **cut 2–4 s before the worst moment** |
| in the bleak midwinter | 1:36 | The hymn melody, steady and rhythmic. The bass drops out at 1:20 and the ending is fragile. | Grief | After the aftermath hold; part four | first entry on the bass-less ending (1:20), the full track later |
| horizons | 3:03 | The slowest (~63 bpm) and loudest. A 30 s fade-in, a long wide plateau, a 30 s fade-out. | What remains; the final image | The close and the end card | fade-in 0:00–0:30 · tail 2:30–3:00 over the end card |

**Rules**
- **Level matching first.** The tracks are 11.5 LU apart (analogue winter −11.9 LUFS,
  fever dream −23.4 LUFS). Every cue is normalised to one reference before ducking.
- **Under the voice:** ducked about 10 dB, with a 3 kHz pocket so the words stay clear
  (`tools/mix.py`).
- **Cuts and endings:**
  - cut at phrase ends or into silence, never mid-swell;
  - never loop a track audibly;
  - vary the entry point.
- **Running time.** There are 12:17 of music in total. For a longer film, extend with
  edits at phrase ends and with silence.
- **Change the music's state at every beat** (a new cue, a new section, a filter change or
  a deliberate exit), and at least every 1–2 min in parts one and two. Visual Venture's
  bed changes texture about every 30 s and never stops; ours changes less often, and room
  tone is the bed when the music is out.
- **Dry lines** (§5.1): the music cuts out in 60 ms under one key sentence and returns
  over 0.4 s on a phrase start. Visual Venture does this about once every 4–5 min,
  clustered in the open and the close, and the voice keeps going through every one
  (measured, research/04 §1.8 and A.5).
- **Silence windows:**
  - the worst moment;
  - the title hit;
  - before the closing line.
- **The loudest music belongs to meaning** (horizons at the close), not to the worst
  moment.

### 6.2 Sound design (all synthesised in `tools/sfx.py`; no downloaded effects)
- Continuous room tone under everything. There is never digital silence.
- Wind and a low rumble give the cold.
- Breath, sparingly.
- A low-pass "smother": the world's sound dulls over 1.5 s under the sight fade, so
  hearing fades with sight.
- **Heartbeat: off by default.** It is the most clichéd dread sound. Use it at most once,
  felt more than heard.

### 6.3 Loudness
- Master −14 LUFS integrated, −1 dBTP (true-peak limited, 4× oversampled).
- The voice sits on top. Any music peak above the voice is a mix error.

---

## 7. On-screen text (font: Inter only)
- **Captions:** lowercase, like Visual Venture's (verified, research/03 §A3).
  - Inter Regular, bottom centre, ink colour, a soft shadow, no box.
  - At least 3% of the frame height.
  - Also delivered as an `.srt` for YouTube's CC track.
- **Chapter cards:** lowercase. A kicker in words ("part two"), a hairline and the title
  (`process/07_card_chapter.jpg`).
- **Context card** (sentence case, on black, before anything graphic):
  - first line: *"This film shows real footage of animals in distress."*
  - second line: *"It is shown to witness what happens, not to shock."*
  - **[CONFIRM]** the wording once the footage is known, so it is specific.
- **Specimen label:** Latin name in Inter Italic, with a record line below, over a
  feathered scrim (never a box). Facts only.
- **End card:** "a future that isn't coming." The channel name goes there only if the
  user gives it.

---

## 8. YouTube: graphic content and money

- **Allowed with context:** documentary or educational footage of animals in distress is
  allowed when the context is **inside the video** (the context card and the narration).
  YouTube may still age-restrict it (research/01 §4.1–4.2).
- **Ads are likely limited.** A 2026 update made shocking content showing *young*
  subjects in distress (human or not) ineligible for ad revenue (research/02 §5.1). Chicks
  qualify. The grey grade, the cut-aways and short graphic moments lower the risk, but
  the user should expect limited ads, and possibly an age restriction.
- **Chapters may be switched off** on age-restricted videos. The structure works without
  them.
- **Music rights.** All six tracks are "all rights reserved". Credit diedlonely (and
  théos for horizons) in the description. Content ID may still claim the video's
  revenue for the artist; asking the artist first is the safe route.
- **Packaging words:**
  - fine: dark, brutal, tragic, "never stood a chance";
  - avoid: gore, graphic, 18+, uncensored, sickening, disgusting.

---

## 9. Packaging (draft; finalise after seeing the footage)

### 9.1 Titles
Each title is honest only if the condition next to it is true.

| # | Title | Chars | Formula | Honest if… |
|---|---|---|---|---|
| 1 | A Future That Isn't Coming | 26 | Sadness frame (sad words lift clicks more reliably than fear words) | Always (it is the film's own line) |
| 2 | The Dark Side of the Egg Industry | 33 | Visual Venture's "The Dark Side of…" | The footage is from egg-industry hatcheries **[CONFIRM]** |
| 3 | What Happens to the Chicks No One Wants | 39 | Curiosity gap + mechanism | It shows unwanted chicks and what happens to them **[CONFIRM]** |
| 4 | They Never Stood a Chance | 25 | Sadness, very short | Always |
| 5 | The Short Life of a Factory Chick | 33 | Specific + sadness | It follows chicks from hatch onwards **[CONFIRM]** |
| 6 | Born Into the Machine | 21 | Image-first | Machinery is visible **[CONFIRM]** |

**A/B test arms (YouTube Test & Compare, which judges on watch time):** #1 vs #3 vs #2.

### 9.2 Thumbnails (real frames only; no harm shown, ever)
1. **"One Eye":** an extreme close-up of one chick's eye in the warm life grade, on deep
   black. No text. It reads at phone size.
2. **"The Huddle":** one chick in focus looking at the camera, its siblings soft around
   it, cold steel out of focus behind. No text, or two words that add information.
3. **"Half Grey":** one chick, colour on one side draining to grey on the other. This is
   the film's own device, so the thumbnail promises exactly what the film does.

**Never in a thumbnail:**
- an injured chick;
- hands grabbing a chick;
- anything crushed;
- blood;
- shock text.

YouTube's red line includes any harm caused by humans (research/01 §4.7).

---

## 10. Delivery and QA

- **Picture:** 2560×1440, at the source's frame rate (never converted). H.264 High,
  CRF 15, bt709 tags. Rendered in parallel chunks, then joined.
- **Audio:** 48 kHz, −14 LUFS, −1 dBTP, AAC 320 kb/s in the upload file.
- **QA, picture:**
  - watch on a phone at 50% brightness;
  - check grey passages for blocking and banding;
  - make sure no black crush hides story detail (keep detail above ~8% luma);
  - make sure every text card is readable at 360p.
- **QA, sound:**
  - no clicks at cuts or mutes;
  - the voice is intelligible under the music;
  - the silence windows really are silent of music;
  - loudness is measured, not guessed.
- **QA, story:** every narration line matches its shot, and every packaging promise is
  delivered within the first minute.
- **QA, the mute test and the listen test:** watch the cut with the sound off; it should
  still make sense ("good bones", the editor of Netflix's *The Dinosaurs*). Then listen
  with the picture off, to judge the soundtrack's arc on its own.
- **Before cutting:** measure the source's own shot inventory with
  `tools/style_analysis.py`. The rhythm in §3.1 needs roughly 250–350 usable shots for a
  25–30 min film.
- **Process deliverables** go to `process/` as numbered stills and short clips.

---

## 11. Open items
- **Media access.** Solved for the source: the user gave the Dominion master (§0.1), so
  no YouTube download is needed. The YouTube helper prompts in earlier commits are
  obsolete. YouTube still refuses this server, so the reference video's picture and the
  official copies of horizons and analogue winter remain out of reach.
- **The reference video (`iiAsq09K2Ns`)** is Visual Venture's "Horrible Internet Crimes
  with INSANE Twists" (29 Oct 2025, 1:42:05). Its picture is still out of reach. Its
  soundtrack is probably the podcast episode "Internet's Most DISTURBING Crimes Ever
  Committed" (1:41:44), which was measured (research/04 §1.11). Two official Visual
  Venture recuts were measured for picture. Once the video itself is here, run
  `tools/style_analysis.py` on it and check §3.1 against it.
- **Full narration:** written for the chickens chapter
  (`film/ch02_chickens/narration.json`), every fact checked against the film's own
  subtitles. The other chapters follow, in the same voice.
