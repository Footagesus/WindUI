# 04: How top documentary editors cut: pacing, transitions, text, sound and music

**Project:** a remaster of a dark animal video (chicks in a hatchery), re-edited in the style of Visual Venture (VV).
**Compiled:** 2026-12-13
**Scope:** editing craft only: cut rhythm, B-roll, motion, transitions, text, emphasis, sound design, music editing, narration pacing, openings, chapter cards and endings. Colour grading is done (research/03, EDIT_BIBLE §4) and is not repeated here.
**Constraints:**
- every technique must be buildable with FFmpeg 6.1 and Python (numpy, OpenCV, Pillow, scipy);
- no generative AI for picture, music or effects (Higgsfield is banned by the user). The one model in the pipeline is the narrator's voice: a text-to-speech model (Kokoro) that runs on this machine, with no cloud service (EDIT_BIBLE §2.1);
- no "UI creating" (no fake app, website or interface mockups);
- no effects that are overused in the niche;
- no visible artifacts and nothing that is "trying too hard";
- music comes only from the user's six diedlonely tracks (EDIT_BIBLE §6.1).

**Companion files:** `03-visual-venture-and-effects.md` holds VV basics, the cliché table (§B1), FFmpeg traps (§B3) and effects T1–T25. This file goes deeper on editing and does not repeat them. `EDIT_BIBLE.md` holds the rules; §6 of this file maps onto its beat sheet (§3).

**Reference media:** `work/style_refs/manifest.json` lists every downloaded reference. All are gitignored. **Never copy media, frames or spectrograms from `work/` into `research/` or `process/`; this repository is public.**

---

## How to read this file

**Evidence labels.** The labels match research/03, plus three for work I did in this session.

| Label | Meaning |
|---|---|
| **[SOURCE]** | Stated by the linked page. "(extract)" means the page was blocked and the wording comes from a search-engine extract. |
| **[MEASURED]** | My measurement in this session, made on a downloaded reference file (methods in Appendix A). The numbers are mine. Error bars are given where I know them. |
| **[OBSERVED]** | What I saw when viewing frames, contact sheets or spectrograms of the references. This is qualitative. |
| **[TESTED]** | A command or snippet I ran in this session on FFmpeg 6.1.1 (`6.1.1-3ubuntu5`) or numpy, on synthetic input or on the project's own narrator test file. |
| **[PRACT]** | Practitioner opinion: an editor, freelancer or course seller. |
| **[INFERENCE]** | My own reasoning. Check it against the real footage. |
| **[GENERAL]** | General film-craft knowledge that I did not source in this session. |
| **[UNSOURCED]** | A claim I could not back up. |

**What was measured** (details in `work/style_refs/manifest.json`):

| Reference | What it is | Used for |
|---|---|---|
| VV TikTok "Dark Government Secrets That Turned Out True" (91 s) | An official recut of VV long-form footage (@mrdeepdive, the VV TikTok) | Cuts, ASL, motion, host share. Narration measured from a transcript I read off the burned-in captions. |
| VV TikTok "Missing Children Who Solved Their Own Cold Cases" (104 s) | Same account; the newest documentary | Cuts, motion, chapter cards, the icon-led open |
| VV podcast "Photos Taken Moments Before Disaster" (26.7 min) | The full soundtrack of a VV documentary | Narration rate, pauses, music bed, drop-outs, cue changes |
| VV podcast "YouTubers Who Captured Their Final Moments" (25.5 min) | Same | Same |
| VV podcast "Internet's Most DISTURBING Crimes Ever Committed" (101.7 min) | **Probably the audio of the user's reference video** (§1.11) | Same, over a full compilation |
| BBC Earth TikTok "Snakes vs Iguanas" (252 s) | Planet Earth II, the racer-snake sequence | Wildlife pacing, the climax long take, narration-free action |
| BBC Earth TikTok "Arctic fox vs snow geese" (177 s) | Planet Earth, goslings taken by a fox | Hatchlings and predation: elision, narration placement, ending |

**Access limits. Please read.**
- **No YouTube host was contacted**, as instructed. For the reference video I have only the metadata the coordinator passed on.
  - Title: "Horrible Internet Crimes with INSANE Twists", VV, 29 Oct 2025, 1:42:05.
  - Its probable soundtrack is on the VV podcast (§1.11).
- **The VV podcast has no public RSS.** It is hosted on Spotify for Creators with `isRssFeedEnabled:false`, and `anchor.fm/s/1046a8998/podcast/rss` returns 404. I took the MP3s from the `audioUrl` on each public episode page.
- **VV's long-form picture was out of reach.** The only VV picture I could analyse is the two official TikTok recuts. **[INFERENCE]** They appear to reuse long-form footage reframed to 9:16, so per-shot motion and cut rhythm should carry over. The choice of excerpt may favour denser passages. The captions are TikTok-specific.
- **Blocked or unavailable:**
  - Vimeo requires a login (embed-only videos fail in yt-dlp).
  - Reddit, TV Tropes, goodmenproject.com, thenewdaily.com.au and Fiverr returned 403.
  - Fandom and X returned 402.
  - Wikipedia returned 429.
  - Recapio digests are closure notices (the service shut on 1 Dec 2026).
  - `thevisualventure.com`, the domain in VV's hiring address, does not resolve from this sandbox. It must be allowed in the session's network settings before it can be read.
- **No portfolio by a VV editor was found.** Searches name a few VV editors on LinkedIn and RocketReach, but none had a public reel. The peer channels have no official TikTok with long-form footage I could measure.
- **Per-channel detail is thin for several channels.** Most editing evidence lives inside the videos themselves (YouTube). For those channels the sections below say exactly what is and is not sourced.

---

## 0. TL;DR

### 0.1 The defining techniques, and what to do with each

| # | Technique (who) | Verdict | Why, in one line |
|---|---|---|---|
| 1 | **Narration fills ~88% of runtime with no dead air** (VV: median pause 0.4 s, at most 0.13 pauses over 2 s per minute) | **ADAPT** | Keep Voice A's slow rate, but make every gap deliberate; no accidental air. |
| 2 | **Two densities** (VV ~190 words per runtime minute vs BBC 20–58) | **ADOPT** | Dense in information passages and nearly silent in the action: our film needs both. |
| 3 | **A music bed under ~99–100% of runtime, changing texture about every 30 s** (VV) | **ADAPT** | We have 12:17 of music, so room tone is the bed; change the music *state* at every beat instead. |
| 4 | **The dry line: the bed drops out under a key sentence for 1.5–6.5 s, the voice carries on** (VV, 17 of 18 measured drops) | **ADOPT** | Subtle, almost never copied, and it is EDIT_BIBLE's "music out for the line". |
| 5 | **A cold open of about 40 s that ends on a stop; the body starts on a new cue** (VV); a **flash-forward** before the ident (BBC fox) | **ADOPT** | Gives the hook a shape. Flash-forward to the line, never to harm. |
| 6 | **Home base: the edit returns to the host every ~21 s** (VV, median) | **ADAPT** | Our host is the chick we follow: return to it every 20–40 s in parts one and two. |
| 7 | **Picture changes on the noun** (VV: about 6 icon states in a 10.5 s take, each on a noun) | **ADAPT** | Cut real footage on the noun. Never icons. |
| 8 | **Shots lengthen into the climax; the longest take sits at the climax** (BBC snakes: ASL 2.6 → 3.6 → 5.1 s by third; a 20.4 s take) | **ADOPT** | The opposite of the faster-faster cliché, and it reads as confidence. |
| 9 | **A real-time hold before the strike** (BBC: about 10 s of a frozen hatchling inside that 20.4 s take) | **ADOPT** | Dread without any effect. |
| 10 | **No words over action** (BBC: about 90 s of the final chase and about 34 s of the fox kill with no narration) | **ADOPT** | Already EDIT_BIBLE law; the BBC numbers say how long it can run. |
| 11 | **Action and reaction, eyeline matches, fixed screen direction** (BBC editor Matt Meech) | **ADOPT** | Builds a sequence the viewer can follow. Keep the threat on one side of frame. |
| 12 | **Hard cuts by default** (VV 92–100% of transitions, BBC 67–90%) | **ADOPT** | Dissolves only for time passing, plus the 2–3 shadow dissolves (T15). |
| 13 | **Chapter cards: small kicker, then title, then a hairline** (VV: year above a gold uppercase title) | **ADAPT** | Same structure in lowercase Inter (already built, `process/07_card_chapter.jpg`). |
| 14 | **Constant motion on every B-roll shot: 3–4 %/s push-ins, 100–300 px/s pans** (VV) | **AVOID** | This is the Ken Burns look. EDIT_BIBLE allows drift under 0.4 %/s. |
| 15 | **Animated websites, article highlights, icon explainers, UI frames** (VV's staple) | **AVOID** | The user's "no UI" rule, and the most-copied faceless-channel look. |
| 16 | **Uppercase 2–3-word pop captions** (VV TikTok) | **AVOID** | A platform cliché, and it clashes with lowercase full-line captions. |
| 17 | **Whooshes and risers on cuts, white flashes, shake, speed ramps, 0.3× slow motion, zoom transitions** (niche-wide) | **AVOID** | Named as overused in the sources (§3.1), and already banned in EDIT_BIBLE §5.2. |

### 0.2 New since research/03
- **The reference video is identified** (from the coordinator's metadata), and **its soundtrack is probably on VV's podcast** (§1.11).
  - The video's description calls the podcast "For Demonetized Videos", so the podcast appears to carry the videos' own audio.
  - **[MEASURED]** Over the first 60 s of each, the long-term spectrum of VV's TikTok audio matches the podcast audio band by band, within 0.4 dB. This supports the idea but does not prove it.
- **VV's narration is twice as dense as ours.**
  - **[MEASURED]** VV: about 180–200 words per minute of runtime. Voice A: about 97 on the test file.
  - **[SOURCE]** VV scripts run 4,500–6,500 words ([careers-page, scriptwriter](https://www.careers-page.com/visualventure/job/RY647X5X)).
- **[MEASURED]** VV's music never stops: there is **no internal silence anywhere in 154 minutes of VV audio**. Instead of silence, the bed drops out under a line.

### 0.3 Five numbers to edit by
1. **Shot length by section.** Information passages: ASL 3–4 s. Dread: 6–10 s. One climax take: 12–20 s. Overall about 10–13 cuts/min. (VV runs 15–19; BBC 14.5–17.4.)
2. **Narration density.** About 75% of runtime in parts one and two, about 25% in part three, about 50% in part four. That gives about 50% overall, inside EDIT_BIBLE §2.4's 50–60%.
3. **Music state changes at every beat**, and at least every 1–2 min in parts one and two. There are none inside the worst moment.
4. **Dry lines:** 4–8 per film, each 2–6 s long.
5. **Silence before the strike:** 2–4 s. EDIT_BIBLE asks for 2–4 s; BBC measured about 2 s.

---

## 1. Visual Venture: how it is edited (measured)

### 1.1 The method in one sentence
**[INFERENCE from §1.2–1.10]** A narration track running at about 190 words per minute drives the whole edit:
- the picture changes on its nouns about every 3 s;
- the edit returns to the host about every 20 s;
- the music bed changes texture about every 30 s;
- about every 3 minutes, the bed drops out under one key line.

**[SOURCE]** The editor job asks for "documentary-style videos with fast pacing and intentional edits" and the "ability to match the editing style of the 'Visual Venture' channel". Editors are paid "by the number of minutes edited" ([careers-page, video editor](https://www.careers-page.com/visualventure/job/Y63W5W95)).

### 1.2 Cut rhythm [MEASURED]

| | Gov secrets (91 s) | Missing children (104 s) |
|---|---|---|
| Hard cuts / gradual transitions | 29 / 0 | 24 / 2 |
| Shots | 30 | 27 |
| ASL / median | **3.03 s / 2.75 s** | **3.86 s / 2.96 s** |
| p10–p90 | 1.86–4.23 s | 2.09–6.14 s |
| Longest shot | 7.6 s | 9.2 s |
| Shots ≥ 6 s | 3% | 15% |
| Cuts per minute | **19.1** | **15.0** |
| ASL by third | 2.84 / 3.34 / 3.02 s | 4.47 / 3.26 / 4.09 s |

- **Visual changes outpace cuts.** **[OBSERVED]** The first 10.5 s of "Missing Children" is one continuous motion-graphics take (checked at 2 fps). It moves through about 6 icon states, each on a noun in the narration:
  - a female symbol;
  - $ signs;
  - children as dots;
  - a cage;
  - a photo;
  - a red warning triangle.
- **There is no acceleration curve.** The ASL is flat across thirds. VV paces evenly; it does not build by cutting faster. **[INFERENCE]** On only two clips, this is a weak signal.

### 1.3 B-roll, stills and the host [MEASURED] / [OBSERVED]
- **The host is home base.** **[MEASURED]**
  - Host shots are 12–13% of runtime.
  - The edit returns to the host at 10.5, 43.6, 60.6, 80.9 and 102.9 s ("Missing Children") and at 16.5, 26.9, 40.5, 62.5 and 88.2 s ("Gov secrets"). The gaps run 10–33 s, **median 21 s**.
  - Host shots are told apart from B-roll by histogram distance: 0.06–0.10 against at least 0.53.
- **The host set.** **[OBSERVED]** A man in a black cap and glasses, at a podcast mic, in a dark room lit by warm practical lamps.
- **What the B-roll is.** **[OBSERVED]**
  - white line icons glowing on black, with red accents;
  - red-boxed silhouettes with names;
  - article text with a yellow highlighter sweep;
  - document scans;
  - torn-edge photos;
  - archival interview clips with their own subtitles;
  - dark, moody stock footage (hands, red-lit blur, candles, hallways);
  - one fake app window labelled "visual venture" framing a face.
- **The picture is dark.** **[MEASURED]**
  - Median frame luma (0–255): "Missing Children" 45, with 44% of shots more than half near-black; "Gov secrets" 57, with 20%.
  - For comparison: BBC fox 88.5, BBC snakes 106.
- **The 9:16 layout.** **[OBSERVED]**
  - The documentary picture sits in a band at about 28–72% of frame height, cropped to about 5:4, with a blurred copy filling above and below.
  - A two-line title header in white and red.
  - This is TikTok packaging, not the long-form frame.

### 1.4 Motion [MEASURED]
- **Host shots push in slowly:** 0.9–4.1 %/s (7 shots measured: 2.82, 3.38, 1.84, 0.88, 4.13, 2.27, 2.75; one other was static).
- **B-roll is almost never static.**
  - 16 of 16 measured shots move in "Missing Children"; 20 of 23 in "Gov secrets".
  - The median |zoom| of moving shots is **3.3–4.0 %/s**, often with pans of 100–300 px/s (in 1080-wide pixels).
- **Compare:** BBC's median |zoom| is about 1.35 %/s, and that comes from real camera moves.
- **For us:** EDIT_BIBLE §4.3 caps drift at 4% per 10 s, which is 0.4 %/s. **VV's stills move about 10× faster than our ceiling.** This is the clearest place where we deliberately do not copy VV (§3.1).

### 1.5 Transitions [MEASURED]
- **Hard cuts are 100% of transitions in "Gov secrets"** and 92% in "Missing Children" (2 dissolve-like transitions).
- **[OBSERVED]** No whip, zoom or glitch transitions appear in either clip. VV's energy comes from motion inside shots and from graphics, not from transition effects.

### 1.6 Text and typography [OBSERVED] unless marked
- **Chapter cards:**
  - a small white year above a gold, uppercase, condensed title, with a hairline rule ("1991 / HEIDI RETIRES", "1995 / A STRANGER NEXT DOOR");
  - sometimes laid over torn-edge photos.
- **TikTok captions:** bold uppercase white, 2–3 words at a time, changing every 0.4–1.5 s. This is TikTok packaging. **[SOURCE]** Long-form VV captions are all lowercase (research/03 §0.1, citing TV Tropes).
- **Evidence text:** article screenshots with a yellow highlighter sweep, and document scans. **[SOURCE]** The editor job asks for After Effects work "animating websites, highlighting articles, and building UI visuals" ([careers-page](https://www.careers-page.com/visualventure/job/Y63W5W95)). That is exactly what the user has banned for us.

### 1.7 Narration [MEASURED] unless marked

| | TikTok gov (91 s) | Photos ep. (26.7 min) | YouTubers ep. (25.5 min) | Compilation (101.7 min) |
|---|---|---|---|---|
| Speech share of runtime | 0.92 | 0.88 | 0.86 | 0.88 |
| Words per runtime minute | **182 (exact count)** | ~196 (estimate) | ~181 (estimate) | ~203 (estimate) |
| Words per minute while speaking | ~198 | ~223 | ~211 | ~231 |
| Median pause | 0.35 s | 0.40 s | 0.40 s | 0.41 s (0.35–0.52 by chunk) |
| p90 pause | 0.53 s | 0.55–1.05 s | 0.78–1.19 s | 0.67–1.19 s |
| Pauses over 2 s | 0 | 0 | 5 | 13 (0.13 per min) |

**How the numbers were made:**
- The exact count: I read the burned-in captions of "Gov secrets". It has 234 narration words plus 42 interview words: 276 words in 91 s.
- The estimates: syllable nuclei detected per second, times VV's own ratio of 1.087 words per detected syllable (calibrated on the exact count).
  - Expect ±15%.
  - The detector merges fast syllables, so its words-per-syllable ratio depends on the voice. On Voice A it is 0.76.

**What the numbers show:**
- **The TikToks are not sped up.** **[MEASURED]** Their syllable rate (3.0–3.1 per second while speaking) is at or below the long-form rate (3.2–3.6).
- **VV cold opens.** **[MEASURED]**
  - In both single episodes, every 30 s block of the first 5 min holds 83–96% speech, except the block that contains the cold-open junction (76% in "YouTubers").
  - The near-gaps cluster at **38–48 s**: the junction between cold open and title.
  - The compilation's minutes 1–2.5 drop to 52–58% speech, which looks like a slower compilation intro.
- **The script.** **[SOURCE]** "Write a 4,500–6,500 word script that matches our writing style", based on "heavy, in-depth research" ([careers-page, scriptwriter](https://www.careers-page.com/visualventure/job/RY647X5X)). At the measured rate, that is 23–36 min of film, which matches the episode lengths.
- **Compare Voice A.**
  - EDIT_BIBLE §2.1: about 112 wpm "with pauses".
  - **[MEASURED]** On `work/voice_tests/voiceA_full_inter.wav`: 96 words in 59.6 s, about 97 words per runtime minute, with a speech share of 0.60.
  - VV packs about twice as many words into each minute.

### 1.8 Music editing [MEASURED] unless marked
- **The bed is always there.** A stereo bed (side channel above −50 dBFS) plays under **99.1–99.9% of runtime** in all three episodes, and under 93–99% in the TikToks.
- **There is no silence.** **No internal silence** (the full mix below −50 dBFS for at least 0.25 s) occurs anywhere in 154 min. The only silences are at file ends.
- **Texture changes about every 30 s.**
  - A side-channel novelty curve puts the median gap between bed changes at **28–32 s** (p10–p90 21–50 s) in all three episodes (Appendix A.4). The narration is mono and centred, so it cancels in the side channel, leaving the music.
  - This counts section changes inside a track as well as new tracks.
  - **[OBSERVED]** A visual check of one 5-minute window (Photos, 5:00–10:00) shows about 6 distinct cues and about 11 change points.
- **Dry lines** (the bed drops out under the voice):
  - 28 abrupt falls (at least 15 dB within 1 s) in the two single episodes (52 min).
  - 18 are sustained (at least 12 dB below the preceding level). Their median length is **4.0 s** (IQR 1.5–6.4 s; one of 38 s near an episode's end).
  - **The narration continues through 17 of the 18.**
  - The drops cluster: 3–5 in the first 50 s, 3–6 in the last ~5 min, and about 1 per 5 min in between.
- **Swell, then stop, then a new cue.** **[OBSERVED, spectrogram]**
  - In the first 45 s of "Photos", two tonal swells of about 3–4 s play under the voice.
  - The second ends at about 44 s in a ~0.3 s near-gap. A new bass-led cue and the narration then start together.
  - This is the cold open → body junction.
- **Hits and impacts: not measured reliably.** My transient detector also fired on speech onsets (11 false "impacts" on the voice-only narrator file), so I report no impact counts.
- **Who makes the music.** **[SOURCE]** Gerard Christian has a music background (a band signed to a major label) ([ShoutoutLA](https://shoutoutla.com/meet-visual-venture/)). I found no music credits.

### 1.9 Sound design
- **[OBSERVED, spectrograms]** There is broadband stereo texture in places, for example a 16 s passage of dense high-frequency clicks at 7:52–8:08 in "Photos". This fits camera-shutter or glitch SFX for a photo-themed episode, but the cause is unverified.
- **[OBSERVED]** Wide-band transients at section junctions.
- **[INFERENCE]** VV's sound design sits inside a continuous bed. It is texture and junction punctuation, not silence-based.

### 1.10 Structure, openings and endings
- **[MEASURED]** The cold open runs about 40 s and ends at a music junction (§1.7, §1.8).
- **[SOURCE]** Episodes end with a lesson for the viewer, then the channel name (research/03 §0.1).
- **[OBSERVED]** Chapter cards mark time jumps (years) inside a case.
- **[SOURCE]** The podcast holds about 120 episodes since May 2025, mostly 18–35 min long, plus 90–105 min compilations ([Spotify for Creators profile](https://creators.spotify.com/pod/profile/visual-venture/)).

### 1.11 The reference video and its probable audio
- **The video:** "Horrible Internet Crimes with INSANE Twists", VV, uploaded 29 Oct 2025, 1:42:05 (metadata from the coordinator). Its description links the Spotify show `0tGzjQKupsPu0rMg8sVUcC`, and the episodes above come from that show.
- **The best match on the podcast:** "Internet's Most DISTURBING Crimes Ever Committed", published 19 Oct 2025, 1:41:43.7 ([episode page](https://creators.spotify.com/pod/profile/visual-venture/episodes/Internets-Most-DISTURBING-Crimes-Ever-Committed-e39n8qt)). It is downloaded to `work/style_refs/vv_ref_candidate_internet_crimes_compilation/`.
- **Evidence for the match:** the same subject; a length within 21.3 s; the podcast is linked from the video; and no other compilation in the 120-episode list comes closer.
- **Not confirmed.**
  - The titles differ, and the podcast date is 10 days before the YouTube date.
  - To confirm: if the YouTube description opens "One click can destroy a life. One stream can end a career…", which is how the podcast episode's description opens, they are the same programme.
- **[MEASURED]** Its numbers (§1.7, §1.8) match the single episodes: 0.88 speech share, about 203 words per runtime minute, a bed under 99.9%, bed changes every ~30 s, and 21 bed drops in 101.7 min.

---

## 2. Other editors, channel by channel

### 2.1 BBC Natural History Unit: Planet Earth II "Islands" (racer snakes) and Planet Earth (arctic fox)
These are the closest structural analogues to our film: young animals and hatchlings in mortal danger.

**What the sources say:**
- **Silent-film grammar.**
  - **[SOURCE]** The editor Matthew Meech: "Cutting wildlife films are like cutting silent movies, it's all about action/reaction."
  - Narration should not turn the picture into "wallpaper for the commentary".
  - There can be "about 20 hours of footage for a five-minute clip".
  - He draws on Hitchcock, Nolan, Scorsese and Spielberg ([Inquirer](https://technology.inquirer.net/55260/planet-earth-ii-features-hollywood-like-chase-sequence/amp)).
- **A Hollywood structure.** **[SOURCE, extract; page 403]** An analysis counts **28 shots over 2.04 min** in the chase. That is an ASL of about 4.4 s, laid out in six beats from exposition to escape:
  - shot/counter-shot sets the snakes frame left and the iguana frame right;
  - eyeline matches link them;
  - a tracking shot anchors the run ([goodmenproject](https://goodmenproject.com/environment-2/planet-earth-ii-how-to-edit-animals/)).
- **Composite individuals.** **[SOURCE, extract]** The producer Elizabeth White: "It wasn't the same iguana, no … often we have to augment it with other clips" ([The New Daily](https://www.thenewdaily.com.au/entertainment/tv/2017/06/14/truth-documentary-iguana-snakes-chase-nature)).
- **Shooting ratio.** **[SOURCE, extract]** About 400 field hours over two trips, with two cameras covering the iguana's and the snakes' points of view ([inkl](https://www.inkl.com/news/snakes-versus-dragons-how-we-filmed-this-sequence-for-planet-earth-ii)).
- **Restraint.**
  - **[SOURCE]** The cinematographer Jonathan Jones criticises other nature shows because "there are lots of flash frames".
  - "It usually takes about a month of shooting to get five minutes of used footage" ([Musicbed](https://musicbed.com/blog/?p=1446)).
- **Recognition.** **[SOURCE]** The sequence won a BAFTA "Must-See Moment" award ([Discover Wildlife](https://www.discoverwildlife.com/news/racer-snakes-versus-iguana-wins-bafta)).

**What I measured:**

| | Snakes vs Iguanas (252 s) | Arctic fox (177 s) |
|---|---|---|
| Hard cuts / gradual | 66 / 7 (90% hard) | 29 / 14 (67% hard) |
| ASL / median | 3.41 / 2.36 s | 4.03 / 3.94 s |
| p10–p90 | 1.29–6.56 s | 1.00–6.58 s |
| Longest shot | **20.4 s, at the climax (165 s)** | 16.5 s |
| ASL by third | **2.56 → 3.61 → 5.13 s** | 4.8 / 3.46 / 4.02 s |
| Cuts per minute | 17.4 | 14.5 |
| Narration | about 85 words, about 20 per runtime minute | **171 words exactly, 58 per runtime minute** |

**Patterns:**
- **Shot length grows toward the climax.** **[MEASURED]**
  - Shots per 15 s window fall from 5–8 early on to **1–3 in the final chase**.
  - **[OBSERVED]** The 20.4 s take is genuine: about 10 s of a frozen, waiting hatchling, then the bolt, then the run.
  - Earlier, the edit holds 8.5 s on the snake ball during a kill.
- **No words over action.** **[MEASURED]**
  - Snakes: there is no narration from 75–132 s or from 144–236 s, so **the whole final chase (about 90 s) runs without words**.
  - Fox: no words from 30–46 s; from about 58–92 s, through the hunt, the kill and the carry (about 34 s); and from 125–140 s.
- **Silence before the eruption.** **[OBSERVED, spectrogram]** A near-silent drop of about 2 s at about 30 s comes right before the first chase erupts at about 32 s. Loud blocks follow, with abrupt drops at about 112, 176 and 236 s (the escape), and the ending is quiet.
- **A flash-forward cold open.** **[OBSERVED]** The fox piece opens on the climax: the fox with a gosling, and the line "Sometimes one mouth simply isn't enough." Then come the ident and a restart: "At the goose colony, it's high summer…". **The kill itself is elided.**
- **A reassurance line and a cyclical end.** **[OBSERVED, from the subtitles]**
  - After the losses: "The vast majority of the goslings are still flourishing."
  - Later: "But the mother has given her cubs the best possible start in life."
  - The piece ends with the geese heading south.
- **Music share.** **[MEASURED]** In the fox piece, a stereo bed (music or ambience) is present in about 54% of runtime, against VV's 99%. The snakes upload is mono, so its bed could not be measured.

### 2.2 Netflix nature series editors: *The Dinosaurs* and *Nightmares of Nature*
**[SOURCE]** Ben Lavington Martin, lead editor of *The Dinosaurs* ([Art of the Cut](https://borisfx.com/blog/aotc/art-of-the-cut-the-dinosaurs/)):
- **The mute test:** if you mute a sequence "and it still basically makes sense, then you've got really good bones."
- **Pacing:** "rhythm is everything". It is "about controlling the pace rather than simply just accelerating it."
- **Sound:** "the sound design is more than half the experience". Music adds "emotion and shape" once picture and sound design are in place.
- **Narration** must "genuinely add something rather than just handholding the audience". Narration that arrives late is "a huge gift".
- **Animals:** the audience should "read the behavior" and "see the intention in the creatures".

**[SOURCE]** The composers Stuart Roslyn and Chris Elmslie (minus5db) on *Nightmares of Nature* ([No Film School](https://nofilmschool.com/nightmares-of-nature-music-interview)):
- "horror relies heavily on sound design and moments of silence to build suspense and tension";
- the score is "driven more by sound-design than conventional melody";
- "We approached this by identifying the moments that needed punctuation and built everything else around them."

### 2.3 LEMMiNO
| Area | What is known |
|---|---|
| Pacing | **[SOURCE]** "If the pacing and presentation feels right, and it feels like I've gone through all the major beats of a story, then that's gonna have to be good enough." "The initial draft for my videos is often three or four times longer than the final script." ([Q&A](https://rosetta.to/u/lemmino/3-000-000-q-a)) |
| Tools | **[SOURCE]** ([FAQ](https://www.lemmi.no/faq)) <ul><li>Audition: narration</li><li>FL Studio and Ableton: music and SFX</li><li>Photoshop</li><li>After Effects: motion graphics</li><li>Cinema 4D or Blender: 3D</li><li>Unreal Engine</li><li>Premiere or Resolve</li></ul> |
| Music | **[SOURCE]** He sometimes scores videos himself: "I occasionally score my videos with my own music" ([background music](https://www.lemmi.no/p/background-music)). He also credits tracks per video:<ul><li>**9 Epidemic Sound tracks** for the Kryptos video, which is at least 47 min long ([Kryptos page](https://www.lemmi.no/p/the-unbreakable-kryptos-code)), so a new track every 5 min or more;</li><li>**19 tracks (1 own, 18 Epidemic)** for the Book Depository video ([page](https://www.lemmi.no/p/the-kennedy-assassination-inside-the-book-depository)).</li></ul> |
| Picture | **[SOURCE]** He prefers frame rate to resolution and stays at 1080p ([Q&A](https://rosetta.to/u/lemmino/4-000-000-q-a)). Cut rate and motion are **[UNSOURCED]**: the videos are on YouTube only. |
| For us | **ADOPT** the cue rate for the calm parts: about one track per 5 min (Kryptos) is a calmer, more cinematic model than VV's ~30 s changes. The Book Depository runtime was not found, so its rate is unknown. **AVOID** his signature 3D and motion-graphics look: we lack the means, and it would be "trying too hard" here. |

### 2.4 Nexpo
- **[SOURCE, extract]** Ryan, born 1994; the series "Disturbing Things From Around The Internet" ([Fandom](https://youtube.fandom.com/wiki/Nexpo)). He also hosts the audio podcast *Late Nights with Nexpo* for Ballen Studios ([thepodcasting.org](https://thepodcasting.org/late-nights-with-nexpo-a-spine-chilling-podcast-from-ballen-studios/)).
- **[SOURCE, weak: an AI-generated profile]** "High-end cinematic editing", with the narration voice as the hard part to copy ([OutlierKit](https://outlierkit.com/channel/nexpo)).
- **[UNSOURCED]** Slow eerie pacing, drones, analogue-horror textures. I found no measurable copy.
- **For us:** nothing specific to take. Its analogue-horror relatives (VHS, static, interrupted broadcasts) are banned here (EDIT_BIBLE §5.2).

### 2.5 Barely Sociable
- **[SOURCE, extract]** Anonymous; feature-length videos, uploaded rarely. A reviewer says they "lack the stimulating visuals of a typical documentary, relying instead on narration and plot twists" ([Medium](https://hiitselsie.medium.com/down-the-youtube-rabbit-hole-exploring-the-dark-and-weird-side-of-youtube-56603ddf4bac); [Fandom](https://youtube.fandom.com/wiki/Barely_Sociable)).
- **For us:** **[INFERENCE]** proof that a dark, investigative film can hold an audience on voice and structure with plain visuals. Our film has the opposite asset (strong footage), so the lesson runs in reverse: let the footage carry stretches without voice.

### 2.6 Fern
- **[SOURCE]** "The channel makes its own animations to reenact the events it references." "Most videos also come with a distinctly animated intro sequence." The music "increases the production value" ([Plugged In, 17 Apr 2026](https://www.pluggedin.com/youtube-reviews/fern/)).
- **[SOURCE]** Dozens of Fiverr gigs sell "Fern style" 3D documentaries, including at least one that does it "using an AI tool" ([Fiverr](https://fiverr.com/emmynatjason/make-a-3d-animation-fern-style-using-an-ai-tool)).
- **For us: AVOID.** 3D reenactment is out of scope, and the look is now mass-produced, often with AI.

### 2.7 MagnatesMedia
- **[SOURCE, extract]** It sells an official editing course "taught by the MagnatesMedia team" ([Whop](https://whop.com/joined/magnates/products/editingcourse/)). A large market of "MagnatesMedia style" gigs exists ([Fiverr search](https://www.fiverr.com/gigs/magnatesmedia)).
- research/03 already covers its faceless toolkit (15 fps animation, light leaks, 3D camera moves on stills); it is not repeated here.
- **For us: AVOID the toolkit.** It is sold as a course and copied as a gig. That is the definition of overused.

### 2.8 SunnyV2
- **[SOURCE, extract]** Freelancers sell the "SunnyV2 documentary style" as pacing, stock footage, on-screen text and music ([Fiverr](https://www.fiverr.com/mohsinnjamil/do-sunnyv2-style-video-editing)). Nothing in it is specific enough to build.
- **[UNSOURCED]** The "rise and fall" title formula with fast stock-footage montage.
- **For us:** nothing to take.

### 2.9 Wendigoon
- **[SOURCE]** "Normally most of my videos come out around an hour long": "three or four days of research", "a day of filming", "a few days to edit". "Up until the last couple of videos it's just been me" ([Tubefilter, 2022](https://www.tubefilter.com/2022/06/29/creators-on-the-rise-wendigoon/)).
- **[SOURCE, extract]** A talking-head format; later "iceberg" videos run about 2–4.4 hours.
- **For us:** **[INFERENCE]** a voice the viewer trusts can carry very long runtimes with minimal cutting. Our trusted voice is the narrator's restraint (EDIT_BIBLE §0.1).

### 2.10 Lazy Masquerade
- **[SOURCE, extract]** One listed episode runs 30 min. Series include "Disturbing Things I Found on the Internet [Vol.14]"; one episode credits a music contributor, Nicolas Gasparini ([TVDB](https://www.thetvdb.com/series/lazy-masquerade/episodes/11474256)).
- **[UNSOURCED]** Soft-spoken narration over ambient beds.
- **For us:** nothing measurable.

### 2.11 Internet Historian
- **[SOURCE, extract]** "The Triggering of Shia" is where "his unique editing style and sense of humor really come through" ([TV Tropes YMMV](https://www.tvtropes.org/pmwiki/pmwiki.php/YMMV/InternetHistorian)).
- **[GENERAL]** Comedy grammar: a hard music stop on the punchline, freeze frames, deadpan narration over absurd footage.
- **For us:** **AVOID** every comic device. One structural cousin survives: the hard stop as punctuation. VV's dry line (§1.8) is the dark version of it.

---

## 3. Overused versus fresh

### 3.1 Overused across the niche: AVOID

| Device | Evidence that it is overused | Status here |
|---|---|---|
| Dramatic zooms, screen shake, 0.3× slow motion, white flash frames, chromatic aberration, reverse playback, duplicated copies of the subject, oversized text, particle bursts, phonk crescendos | **[SOURCE]** listed one by one in "Stop Making TikTok Edits", which asks editors to "Let the man turn around" because "Editing should enhance a moment, not hold it hostage" ([Cornell Daily Sun, 28 Aug 2026](https://cornellsun.com/article/2026/08/hater-friday-stop-making-tiktok-edits)) | Banned (EDIT_BIBLE §5.2) |
| Predictable wipes, flicks and zoom transitions | **[SOURCE, extract]** "Once viewers can predict the wipe, flick, or zoom before it happens, the transition stops feeling satisfying" ([CapCut](https://www.capcut.com/create/video-transition-trends-viral-short-form-edits)). Repeated fades and wipes leave "a lasting negative impression" ([Soundstripe](https://www.soundstripe.com/blogs/4-ways-to-avoid-overused-youtube-transitions)) | Banned |
| Flash frames in nature films | **[SOURCE]** "there are lots of flash frames" (Jonathan Jones, [Musicbed](https://musicbed.com/blog/?p=1446)) | Banned |
| Animated websites, article highlights, UI windows, icon explainers | **[SOURCE]** VV's own job brief ([careers-page](https://www.careers-page.com/visualventure/job/Y63W5W95)); the cliché table in research/03 §B1. **[OBSERVED]** in both VV recuts | Banned by the user |
| Constant 3–4 %/s push-ins and pans on stills | **[MEASURED]** VV B-roll median 3.3–4.0 %/s; **[SOURCE]** the faceless toolkit in research/03 | Drift under 0.4 %/s only |
| 3D reenactment "Fern style"; "MagnatesMedia style"; "SunnyV2 style" | **[SOURCE]** sold as Fiverr gigs and courses (§2.6–2.8) | Out of scope |
| Uppercase 2–3-word pop captions | **[OBSERVED]** VV TikTok; standard short-form packaging | Lowercase full lines (EDIT_BIBLE §7) |
| Whooshes and risers on every cut; heartbeat | **[UNSOURCED]** as niche-wide data. EDIT_BIBLE already bans the first and limits the heartbeat to one use | Banned / 1× |
| Torn-paper photo cut-outs, paper textures | **[OBSERVED]** in VV. **[INFERENCE]** a staple of faceless channels | Not used |

### 3.2 Distinctive and still fresh: ADOPT or ADAPT
- **The dry line** (§1.8, E1): drop the music under a key sentence. Measured in VV, rarely named in tutorials, and invisible as an "effect".
- **The climax long take** (§2.1, E7): the longest shot of the film goes at its peak. It is the opposite of "cut faster to build", which is the niche default.
- **A real-time wait** before the strike (E7): the BBC's 10 s frozen hatchling.
- **Narration-free action blocks** of 30–90 s (E8). Faceless channels almost never let the voice stop.
- **Home-base returns** to one individual (E5).
- **Silence used sparingly as a structural device** (E9), when VV never uses it. The contrast with VV's wall-to-wall bed is itself the fresh part.
- **A cyclical ending and a perspective line** (E19).

---

## 4. Technique catalogue

Each entry gives:
- **Look/sound:** what it looks or sounds like;
- **Who, how often:** who does it, with numbers;
- **AE/PR:** the After Effects or Premiere build;
- **FFmpeg/numpy:** the equivalent here;
- **Overused?** and **Fits?** (does it fit the user's constraints);
- **Ours:** where it goes in our film.

The FFmpeg lines in E1, E2, E13 and E17 and the numpy snippets in E1, E4 and E15 were **[TESTED]** on FFmpeg 6.1.1 or numpy, on synthetic input or the narrator test file. The rest (`xfade`, `hflip`, `trim`, stream copies) are standard filters, not re-tested here. Times in filter strings are seconds; replace the capitals with numbers. The traps in research/03 §B3 still apply.

### E1. Dry line: the music drops out under a key sentence
- **Look/sound:** the bed falls away for 2–6 s, the narrator's sentence lands dry over room tone, and the music returns on a phrase start, often a new cue.
- **Who, how often:** VV. 18 sustained drop-outs in 52 min; median 4.0 s; the voice continues in 17 of 18; clustered in the open and close (§1.8).
- **AE/PR:** keyframe the music clip's volume to −∞ dB over 2–3 frames at the line; bring it back with a short fade or a new clip at the phrase start.
- **FFmpeg** (one window per filter instance; chain several, or use numpy):
  ```
  aeval='val(ch)*(1-clip((t-T0)/0.06,0,1)+clip((t-T1)/0.4,0,1))':c=same
  ```
  Tested: full level at T0−0.1 s, half at T0+0.03 s, zero from T0+0.1 s to T1, full again at T1+0.45 s.
- **numpy** (for `tools/mix.py`), tested:
  ```python
  def dry_line_gain(n, sr, windows, out_s=0.06, in_s=0.4, floor=0.0):
      g = np.ones(n, np.float32)
      for t0, t1 in windows:
          a, b = int(t0 * sr), int(t1 * sr)
          fo, fi = int(out_s * sr), int(in_s * sr)
          down = floor + (1 - floor) * 0.5 * (1 + np.cos(np.linspace(0, np.pi, fo)))
          up = floor + (1 - floor) * 0.5 * (1 - np.cos(np.linspace(0, np.pi, fi)))
          g[a:a + fo] = np.minimum(g[a:a + fo], down)
          g[a + fo:b] = np.minimum(g[a + fo:b], floor)
          g[b:b + fi] = np.minimum(g[b:b + fi], up)
      return g
  music *= dry_line_gain(len(music), sr, [(61.2, 64.8)])[:, None]
  ```
- **Overused?** No. **Fits?** Yes: it uses no new sound, so room tone (EDIT_BIBLE §6.2) fills the gap.
- **Ours:**
  - the re-hook ("music out for the line");
  - each near-miss in part two;
  - the midpoint line;
  - 4–8 times per film in total.

### E2. Music state changes on beat boundaries (a cue sheet)
- **Look/sound:** the music never sits unchanged through a beat change. Each beat gets a new cue, section, filter state or a deliberate exit.
- **Who, how often:**
  - VV changes texture every ~30 s, with about 6 cues per 5 min (§1.8).
  - LEMMiNO uses about one new track per 5 min in the Kryptos video (§2.3).
  - BBC fox has a bed in about 54% of runtime.
- **AE/PR:** music clips on the timeline, cut at bar lines, with crossfades.
- **FFmpeg:** place a section S–E of a track at film time T, fading in over 20 ms and out over 1.5 s at a phrase end:
  ```
  [1:a]atrim=start=S:end=E,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,
       afade=t=out:st=E_MINUS_S_MINUS_1.5:d=1.5,adelay=T_MS:all=1[c1];
  [c1][c2][c3]amix=inputs=3:normalize=0:dropout_transition=0[music]
  ```
  Use `normalize=0`, or amix rescales every input. Compute `st` in Python.
- **Cut points:** take phrase ends from `work/music_analysis.json` ("clean cut points", EDIT_BIBLE §6.1).
- **Overused?** No. **Fits?** Yes. It also stretches 12:17 of music across the film without audible loops.
- **Ours:** at least one state change per beat in EDIT_BIBLE §3, and at least every 1–2 min in parts one and two. Hold steady through part three's build until the cut.

### E3. Swell, then stop, then a new cue (the junction)
- **Look/sound:** a 3–4 s swell, a 0.3–1 s near-gap, then a new cue and the next sentence (or the title) start together.
- **Who, how often:** VV, at the cold open → body junction at about 38–48 s (§1.7, §1.8).
- **AE/PR:** cut the music at the swell's peak; leave a gap; start the next clip on its downbeat.
- **FFmpeg:** E2 with `afade=t=out:d=0.03` at the peak, then the next cue's `adelay` set 0.3–1.0 s later. Room tone continues underneath.
- **Overused?** The riser version is (whooshes and risers). The *stop* is not. **Fits?** Yes, if the swell comes from the track itself (analogue winter's 0:00–0:11 build), not from a downloaded riser.
- **Ours:** cold open → title. EDIT_BIBLE already plans "cut to silence on the title" with analogue winter's bass on the title. This confirms the junction shape.

### E4. Cut on the noun (real footage, not icons)
- **Look/sound:** the picture changes as the narrator names the thing shown ("the line", "the hands", "the crates").
- **Who, how often:** VV, with about 6 icon changes in 10.5 s on nouns (§1.2).
- **AE/PR:** add markers on the narration waveform; snap cuts to the markers.
- **numpy** (tested): mark nouns by hand, then snap each mark to the nearest word onset. A mark placed 120 ms late snapped back to within 0–25 ms.
  ```python
  def snap_to_onset(x, sr, t_mark, search=0.3, hop_s=0.005):
      a = max(0, int((t_mark - search) * sr)); b = min(len(x), int((t_mark + search) * sr))
      hop = int(hop_s * sr); seg = x[a:b]; n = len(seg) // hop
      lvl = 20 * np.log10(np.sqrt((seg[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
      return (a + (np.argmax(lvl[2:] - lvl[:-2]) + 1) * hop) / sr
  ```
- **Timing:** **[GENERAL]** put the picture cut on the onset, or 1–2 frames before it, so the image is registered when the word lands.
- **Overused?** As icons, yes. With real footage it is plain good editing. **Fits?** Yes.
- **Ours:** parts one and two, wherever a line names something the footage shows.

### E5. Home base: return to the chick we follow
- **Look/sound:** among the B-roll, one recurring individual whose face and state the viewer tracks.
- **Who, how often:**
  - VV returns to the host every 10–33 s (median 21 s) (§1.3).
  - BBC fox and snakes return to one individual through each sequence.
  - EDIT_BIBLE §3 asks for "one chick the viewer can follow".
- **AE/PR:** none; this is an edit rule.
- **Build:** tag anchor shots in the EDL, and check the gaps between them in Python (list differences of anchor start times).
- **Guardrail:** **[SOURCE]** the BBC built its iguana from several animals ("It wasn't the same iguana", §2.1). **[INFERENCE]** In a film about real handling, do not say or imply "she" or "the same chick" unless continuity is real. Say "a chick" or "one of them".
- **Overused?** No. **Fits?** Yes.
- **Ours:** every 20–40 s in parts one and two, and at the midpoint.

### E6. Shot length by section, lengthening into the climax
- **Look/sound:** brisk in information and escalation, slower in dread, the longest takes at the peak.
- **Who, how often:**
  - BBC snakes: ASL 2.56 → 3.61 → 5.13 s by third; shots per 15 s fall from 6–8 to 1–3.
  - VV is flat at about 3–4 s.
  - **[SOURCE]** "controlling the pace rather than simply just accelerating it" (Lavington Martin, §2.2).
- **AE/PR:** none; an edit rule.
- **Check:** measure the render's cuts with `scdet` (research/03 §A8), and compare ASL per beat with §6.1. Before that, **measure the source's own shot inventory** with the same tool: the plan in §6 needs about 250–350 usable shots for a 25–30 min cut.
- **Overused?** The opposite (faster and faster) is the cliché. **Fits?** Yes.

### E7. The climax long take and the real-time wait
- **Look/sound:** one take of 12–20 s, uncut, in real time. Stillness first (waiting), then the event, with no cutaway.
- **Who, how often:** BBC snakes, 20.4 s, about 10 s of a frozen hatchling, then the bolt (§2.1).
- **AE/PR:** use the full take; resist trimming the "dead" lead-in.
- **FFmpeg:** use `trim` from the source with no speed change. If a take is too short, end it on a living freeze (T7). **Never stretch suffering with slow motion** (EDIT_BIBLE §5.2).
- **Overused?** No. **Fits?** Yes.
- **Ours:** part three: the longest take of the film just before the worst moment. The cut-away at contact (EDIT_BIBLE §0.3) ends it.

### E8. Narration-free action blocks
- **Look/sound:** picture plus natural sound, with or without music, and no words for 20–90 s.
- **Who, how often:**
  - BBC snakes: about 90 s through the final chase.
  - BBC fox: about 34 s through the hunt and kill.
  - VV: never.
  - **[SOURCE]** "you don't want to make the pictures just wallpaper for the commentary" (Meech).
- **Build:** script and EDL. Leave narration out of these windows in the cue sheet.
- **Overused?** No: the niche fills every second with voice. **Fits?** Yes.
- **Ours:**
  - 20–40 s around each near-miss in part two;
  - the worst moment plus the aftermath hold: at least 15 s with no words;
  - one 30–60 s block in part four.

### E9. Silence (or near-silence) before the strike
- **Look/sound:** the music and most of the ambience drop to room tone 2–4 s before the event.
- **Who, how often:**
  - BBC snakes: about 2 s before the first chase.
  - **[SOURCE]** *Nightmares of Nature*: silence builds suspense.
  - VV: never.
- **AE/PR:** a volume keyframe to −∞, leaving the room-tone track running.
- **FFmpeg/numpy:** research/03 T16 (the `aeval` ramp to room tone), or E1 with `floor=0`.
- **Overused?** As a cut to full digital black-and-silence, sometimes. With room tone it is not. **Fits?** Yes: EDIT_BIBLE "build, then stop".

### E10. Action and reaction, eyelines, fixed screen direction
- **Look/sound:** look → what is seen → reaction. The threat (hands, machine, line) always enters from the same side of frame.
- **Who, how often:** BBC: shot/counter-shot; snakes frame left, iguana frame right; eyeline matches (§2.1).
- **AE/PR:** choose shots for direction; flip only as a last resort.
- **FFmpeg:** `hflip` only on shots with no readable text, logos or asymmetric machinery, and never to change what happened. **[INFERENCE]** Prefer choosing shots over flipping.
- **Overused?** No. **Fits?** Yes.

### E11. Flash-forward cold open
- **Look/sound:** open on an image from later in the film with one line, cut to the title, then restart at the beginning.
- **Who, how often:** BBC fox (§2.1). VV opens with its case hook, then a junction at about 40 s.
- **Build:** EDL order only.
- **Ours:**
  - open on 3–6 s of the line (movement, a hand, the conveyor). **Never on harm**, to keep EDIT_BIBLE §0.8's honest-packaging rule.
  - the dramatic-irony line;
  - then the title;
  - then back to the huddle.
- **Overused?** The "3 days earlier" caption version is. A silent restart is not. **Fits?** Yes.

### E12. Hard cuts by default; dissolves only for time
- **Who, how often:**
  - VV: 92–100% hard.
  - BBC snakes: 90% hard. BBC fox: 67% hard (its dissolves mark time passing across the season).
- **FFmpeg:** `xfade=transition=fade:duration=0.8:offset=O` for time passage, or the shadow dissolve (research/03 T15) 2–3× per film.
- **Budget:** at most 10% of transitions.
- **Overused?** Dissolve-everything is. **Fits?** Yes.

### E13. Chapter cards (VV structure, our type)
- **Look:** a small kicker ("part two"), a hairline, then the title, lowercase Inter (EDIT_BIBLE §7). VV uses year, title, hairline, gold uppercase (§1.6).
- **Timing:**
  - **[GENERAL]** on screen at least 2.5 s, or 1 s plus 0.3 s per word, whichever is longer;
  - 0.4 s fades;
  - land it on a phrase start or in silence (E3).
- **FFmpeg** (a Pillow PNG with alpha; tested: invisible before T0, full from T0+0.4 s, gone 3.4 s after T0):
  ```
  -loop 1 -t 3.4 -i card.png
  [2:v]format=rgba,fade=t=in:st=0:d=0.4:alpha=1,fade=t=out:st=3.0:d=0.4:alpha=1,
       setpts=PTS-STARTPTS+T0/TB[card];
  [base][card]overlay=0:0:eof_action=pass[v]
  ```
- **Overused?** Gold uppercase cards are VV's own. Ours keep the structure without the costume. **Fits?** Yes.

### E14. Captions: full lowercase lines, not pop words
- **Look:** one or two lines, sentence chunks, lowercase Inter, bottom centre.
- **Timing:** **[GENERAL]** at most about 42 characters per line; 1.2–6 s each; reading speed at most about 17–20 characters per second.
- **FFmpeg:** `subtitles=captions.ass` (libass), as the voice tests already do. Deliver an `.srt` too (EDIT_BIBLE §7).
- **Overused?** Pop captions are (§3.1). **Fits?** Yes.

### E15. Pause shaping (deliberate air, not dead air)
- **Look/sound:** every gap in the voice has a chosen length per beat.
  - VV: a median of about 0.4 s and almost nothing over 2 s.
  - EDIT_BIBLE: 0.6–1.2 s between sentences and 2–4 s between paragraphs; 2–4 s around a death.
- **Build:**
  - The narration is generated by `tools/narrator.py`, so set pause targets there first.
  - For a recorded or rendered stem, use the numpy shaper (tested on `voiceA_full_inter.wav`).
    - It found 19 pauses (median 0.43 s, max 1.36 s).
    - Capping sentence gaps at 0.45 s gave 55.95 s from 59.63 s.
    - Speech is never stretched; pauses are refilled with room tone and 20 ms fades.
  ```python
  # pauses: interior gaps whose 10 ms RMS stays below -45 dBFS for >= 0.15 s
  # target(L) -> new length; e.g. information: min(L, 0.6) if L < 1.5 else 1.2
  y = shape_pauses(x, sr, find_pauses(x, sr), target, tone=room_tone)
  ```
  The full functions are in Appendix A.3.
- **Avoid** FFmpeg `silenceremove` for this. It clips breaths and consonant tails.
- **Overused?** VV-style removal of all air is overused in faceless channels. Shaping by beat is not. **Fits?** Yes.

### E16. Room-tone continuity (the bed when the music is out)
- **Look/sound:** a constant, barely audible room or wind bed. The soundtrack is never empty.
- **Why it matters:** **[MEASURED]** VV never has an empty soundtrack (its music bed is always there). We have 12:17 of music for a 25–30 min film, so room tone does that job.
- **Build:** already in EDIT_BIBLE §6.2 (`tools/sfx.py`).
- **[INFERENCE]** Loop with random offsets and 2 s equal-power crossfades so no loop point repeats audibly.

### E17. J-cuts and L-cuts on natural sound
- **Look/sound:** the next scene's sound arrives 0.5–1.5 s before its picture (J), or the last scene's sound carries over (L).
- **Who:** **[GENERAL]** standard documentary craft.
- **FFmpeg** (tested: 4 s + 4 s gives 7.2 s; qsin/qsin is an equal-power pair):
  ```
  [a1][a2]acrossfade=d=0.8:c1=qsin:c2=qsin
  ```
  Put the picture cut at the end of the crossfade (J) or at its start (L).
- **Overused?** No. **Fits?** Yes.
- **Ours:** every change of place: the huddle → the line, the line → the worst.

### E18. Mute test and listen test (QA)
- **Rule:** **[SOURCE]** a sequence that still makes sense muted has "good bones" (Lavington Martin). **[GENERAL]** The reverse check: listen without picture to judge the soundtrack's arc.
- **FFmpeg:**
  ```
  ffmpeg -i film.mp4 -an -c:v copy qa_mute.mp4
  ffmpeg -i film.mp4 -vn -c:a aac -b:a 160k qa_listen.m4a
  ```
- **Fits?** Yes. Add it to EDIT_BIBLE §10.

### E19. A perspective line and a cyclical ending
- **Look/sound:**
  - one plain line of fact after the loss (BBC fox: "The vast majority of the goslings are still flourishing.");
  - then an image that closes the cycle (the geese head south).
  - VV ends instead on a lesson, then the channel name.
- **Ours:**
  - one factual perspective line in part four, never a feeling (EDIT_BIBLE §2.3);
  - a cycle image, if the footage has one, for example the next batch arriving **[CONFIRM]**;
  - then horizons and the end card.

### E20. AVOID entries (no build given)
- **A1. Icons, animated websites, article highlights, UI frames.** The user's rule; VV's staple (§1.3, §1.6).
- **A2. Constant push-ins and pans of 3–4 %/s on every shot.** Use research/03 T25 drift (under 0.4 %/s) instead.
- **A3. Pop captions of 2–3 uppercase words.**
- **A4. Whooshes, risers, flashes, shake, zoom and whip transitions, speed ramps, 0.3× slow motion.**
- **A5. Fern-style 3D reenactment.** Also torn-paper cut-outs.

---

## 5. Pacing numbers

### 5.1 Measured in this session

| Reference | ASL (median) | Cuts/min | Longest shot | Words per runtime min | Speech share | Music/bed share | Silences |
|---|---|---|---|---|---|---|---|
| VV TikTok gov | 3.03 s (2.75) | 19.1 | 7.6 s | 182 (exact) | 0.92 | 0.99 | 0 |
| VV TikTok kids | 3.86 s (2.96) | 15.0 | 9.2 s | — | 0.90 | 0.93 | 0 |
| VV podcast, 2 episodes | — | — | — | 181–196 | 0.86–0.88 | 0.99 | 0 |
| VV compilation (probable reference) | — | — | — | ~203 | 0.88 | 0.999 | 0 |
| BBC PE2 snakes | 3.41 s (2.36) | 17.4 | 20.4 s | ~20 | — | (mono) | about 2 s before the chase |
| BBC PE fox | 4.03 s (3.94) | 14.5 | 16.5 s | 58 (exact) | — | ~0.54 | — |
| Voice A test file (ours) | — | — | — | ~97 | 0.60 | — | — |

### 5.2 Published benchmarks
- **Faceless YouTube scene lengths.** **[SOURCE]** A vendor sample of 33 sessions and 4,412 scenes ([Overseeros](https://www.overseeros.com/blog/how-often-should-visuals-change-youtube-video)):
  - median scene **3.62 s**;
  - p10 1.54 s, p25 2.30 s, p75 5.25 s, p90 7.46 s;
  - openings run faster (3.1–3.2 s) than the rest (3.7 s);
  - the page cautions that this describes practice, not what is optimal.
- **Long videos.** **[SOURCE, extract]** A vendor analysis of 100 long-form channels says that in videos over 25 min, visuals change every 20–40 s, "only on topic or tone shift" ([AIR](https://air.io/en/youtube-hacks/advanced-retention-editing-cutting-patterns-that-keep-viewers-past-minute-8)). It is vendor data with an undisclosed method.
- **Feature documentaries.** **[SOURCE]** They average **491 shots**, the fewest of any genre. The average shot across films fell from about 10 s in the 1950s to a little over 4 s today ([Stephen Follows](https://stephenfollows.com/p/many-shots-average-movie)).
- **Cut rate by genre.** **[SOURCE, extract]** An informal count: about 50 cuts/min in action, 22 in emotional scenes, 14 in drama ([Creator Game](https://thecreatorgame.beehiiv.com/p/how-your-cuts-ruin-the-video)).
- **Narration rate.** **[SOURCE, extracts]** Narration guides give 120–150 wpm, about 135–150 for documentary and about 140 for long-form ([Videomaker](https://www.videomaker.com/article/f5/7356-writing-effective-narration/), [Edge Studio](https://edgestudio.com/?p=2132), [Vexub](https://vexub.com/blog/voiceover-tips-engaging-videos)). VV's ~200 is far above that; our ~112 is below it.

### 5.3 What this means for a 25–30 min film
**[INFERENCE]** The plan in §6.1 gives:
- about 290–350 shots;
- an overall ASL of about 5 s, or 10–13 cuts per minute;
- roughly 1,400–1,800 words of narration, a quarter to a third of a VV script.

That sits between VV (about 450 shots and about 5,000 words at this length) and a feature documentary. In parts one and two it reads as VV-paced, and in part three onward as BBC-paced.

---

## 6. For our chick film

### 6.1 Global settings
| Setting | Parts one–two | Part three and the worst | Part four | Source |
|---|---|---|---|---|
| ASL | 3.5–4 s, with 6–8 s holds on the followed chick | 6–8 s, one 12–20 s climax take | 5–8 s | VV §1.2; BBC §2.1 |
| Cuts per minute | 13–17 | 6–10 | 8–12 | same |
| Narration share of runtime | 70–80% (about 80–90 words per runtime min) | 20–30%, none over action | about 50% | VV §1.7; BBC; EDIT_BIBLE §2.4 |
| Sentence pauses | 0.6–0.8 s (EDIT_BIBLE's low end) | 1.0–1.2 s; 2–4 s around a death | 0.8–1.2 s | VV §1.7; EDIT_BIBLE §2.4 |
| Music state change | each beat, and at least every 1–2 min (E2) | a single build, then the cut | slow: 1 change per 2–3 min | VV; LEMMiNO |
| Dry lines (E1) | 3–5 | 0–1 | 1–2 | VV |
| Home-base return (E5) | every 20–40 s | the chick is the sequence | as needed | VV §1.3 |
| Transitions | hard cuts | hard cuts; 1 cut to black | hard cuts; 1–2 shadow dissolves | §4 E12 |
| Motion on stills | drift under 0.4 %/s only | none | drift only | EDIT_BIBLE §4.3 |

### 6.2 Beat by beat (EDIT_BIBLE §3)
| Beat | Take from | Concrete instructions |
|---|---|---|
| **Cold open** (0–4%; aim for 30–45 s) | BBC fox flash-forward; VV's ~40 s open and junction | <ul><li>3–6 s of the line, not harm (E11).</li><li>Then the chick alive, in colour, held 6–10 s.</li><li>One line (dramatic irony).</li><li>Sound: room tone first. analogue winter's 11 s pad intro (0:00–0:11) enters under the last ~11 s of the cold open and is the swell. Stop it at 0:11 (E3).</li></ul> |
| **Title + context** (1–2%) | VV junction (E3) | <ul><li>Title on 0.3–1 s of room tone only.</li><li>Then analogue winter resumes from 0:11, its bass entrance, under the context card. This reconciles EDIT_BIBLE's "cut to silence on the title" with "the bass entrance lands on the title".</li><li>Context card: sentence case, at least 3 s (EDIT_BIBLE §7).</li></ul> |
| **Part one: the huddle** (to ~25%) | VV density and home base; cut on the noun | <ul><li>ASL 3.5–4 s; cut on nouns (E4).</li><li>Return to the followed chick every 20–40 s (E5).</li><li>Plant home's melody for 20–40 s.</li><li>A state change (E2) at each new place.</li><li>Narration 70–80% of runtime; Voice A pace; 0.6–0.8 s gaps.</li></ul> |
| **Re-hook** (~25%) | VV dry line | <ul><li>home's break at 0:56 = music out (E1) under the open-question line.</li><li>One 4–6 s glimpse of the line.</li></ul> |
| **Part two: the line** (25–50%) | VV for information; BBC for near-misses | <ul><li>Information stretches: ASL 3–4 s, bipolar ducked.</li><li>Each near-miss: a 20–40 s narration-free block (E8) with a dry line or drop-out (E1).</li><li>Action and reaction with fixed screen direction (E10).</li><li>J-cuts into each new location (E17).</li></ul> |
| **Midpoint** (~50%) | BBC restraint | <ul><li>One 6–10 s hold.</li><li>Drain to grey (EDIT_BIBLE §4.1).</li><li>bipolar's drone tail, then silence for the reveal.</li><li>One line, then nothing.</li></ul> |
| **Part three: the worst** (50–70%) | BBC snakes curve | <ul><li>ASL lengthens: 6 → 8 s.</li><li>fever dream builds (climbs at 0:31 and 0:58).</li><li>Narration stops before the climax.</li><li>The **longest take of the film** (12–20 s; E7): stillness first.</li><li>Cut the music 2–4 s before the worst moment (E9).</li></ul> |
| **The worst moment** (~70%) | BBC fox elision | <ul><li>1–2 s at most; cut away at contact.</li><li>Room tone only.</li><li>No words.</li></ul> |
| **Aftermath** (70–73%) | BBC hold; living freeze | <ul><li>Hold 5–10 s on the witnesses (T7 if needed).</li><li>Silence, then in the bleak midwinter from its bass-less 1:20 ending.</li><li>The siblings line comes only after the hold.</li></ul> |
| **Part four: what remains** (73–95%) | BBC perspective line; LEMMiNO's slow cue rate | <ul><li>ASL 5–8 s.</li><li>One factual perspective line (E19).</li><li>One 30–60 s narration-free block.</li><li>in the bleak midwinter → horizons, changed no more than every 2–3 min.</li><li>The sight fade with the closing passage.</li></ul> |
| **End** (95–100%) | BBC cycle; VV ending position | <ul><li>A cycle image if the footage has one [CONFIRM].</li><li>Black, then the end card ("a future that isn't coming.") on horizons' tail.</li><li>Any closing lesson is the user's, on the card (EDIT_BIBLE §2.3).</li></ul> |

### 6.3 Proposed additions to EDIT_BIBLE (for the user to accept or reject)
1. **§5.1:** add the **dry line** (E1), 4–8 per film. It is the measured VV device that fits our rules.
2. **§3 or §4:** "the **longest take of the film** sits just before the worst moment" (E7), and an ASL curve per beat (§6.1).
3. **§6.1:** a **music state change at every beat**, and at least every 1–2 min in parts one and two (E2).
4. **§2.4:** narration density per part (§6.1 row 3) instead of one 50–60% figure. The overall average stays the same.
5. **§2.2:** a continuity guardrail: no "she" or "the same chick" unless continuity is real (E5).
6. **§10 (QA):** the mute and listen tests (E18), and a source shot inventory (E6) before the cut.

---

## 7. Sources

**Visual Venture:**
- [Careers: video editor](https://www.careers-page.com/visualventure/job/Y63W5W95)
- [Careers: documentary scriptwriter](https://www.careers-page.com/visualventure/job/RY647X5X)
- [Careers: social media](https://www.careers-page.com/visualventure/job/X9877883)
- [Careers index](https://www.careers-page.com/visualventure)
- [ShoutoutLA](https://shoutoutla.com/meet-visual-venture/)
- [Spotify for Creators profile](https://creators.spotify.com/pod/profile/visual-venture/)
- [Spotify show](https://open.spotify.com/show/0tGzjQKupsPu0rMg8sVUcC)
- Episode pages: [Photos](https://creators.spotify.com/pod/profile/visual-venture/episodes/Photos-Taken-Moments-Before-Disaster-e3tcvc6), [YouTubers](https://creators.spotify.com/pod/profile/visual-venture/episodes/YouTubers-Who-Captured-Their-Final-Moments-e3qujp1), [Compilation](https://creators.spotify.com/pod/profile/visual-venture/episodes/Internets-Most-DISTURBING-Crimes-Ever-Committed-e39n8qt)
- TikTok [@mrdeepdive](https://www.tiktok.com/@mrdeepdive): [gov](https://www.tiktok.com/@mrdeepdive/video/7709326343883803934), [kids](https://www.tiktok.com/@mrdeepdive/video/7716587844097051935)

**BBC NHU:**
- [Inquirer: Meech](https://technology.inquirer.net/55260/planet-earth-ii-features-hollywood-like-chase-sequence/amp)
- [goodmenproject](https://goodmenproject.com/environment-2/planet-earth-ii-how-to-edit-animals/) (extract)
- [The New Daily](https://www.thenewdaily.com.au/entertainment/tv/2017/06/14/truth-documentary-iguana-snakes-chase-nature) (extract)
- [inkl](https://www.inkl.com/news/snakes-versus-dragons-how-we-filmed-this-sequence-for-planet-earth-ii) (extract)
- [Musicbed](https://musicbed.com/blog/?p=1446)
- [Discover Wildlife](https://www.discoverwildlife.com/news/racer-snakes-versus-iguana-wins-bafta)
- TikTok @bbcearth: [snakes](https://www.tiktok.com/@bbcearth/video/7642365337400397078), [fox](https://www.tiktok.com/@bbcearth/video/7623457149615639830)

**Netflix nature:**
- [Art of the Cut: The Dinosaurs](https://borisfx.com/blog/aotc/art-of-the-cut-the-dinosaurs/)
- [No Film School: Nightmares of Nature](https://nofilmschool.com/nightmares-of-nature-music-interview)

**Channels:**
- LEMMiNO: [FAQ](https://www.lemmi.no/faq), [background music](https://www.lemmi.no/p/background-music), [Kryptos](https://www.lemmi.no/p/the-unbreakable-kryptos-code), [Book Depository](https://www.lemmi.no/p/the-kennedy-assassination-inside-the-book-depository), [Q&A 3M](https://rosetta.to/u/lemmino/3-000-000-q-a), [Q&A 4M](https://rosetta.to/u/lemmino/4-000-000-q-a)
- Nexpo: [Fandom](https://youtube.fandom.com/wiki/Nexpo), [thepodcasting.org](https://thepodcasting.org/late-nights-with-nexpo-a-spine-chilling-podcast-from-ballen-studios/), [OutlierKit](https://outlierkit.com/channel/nexpo)
- Barely Sociable: [Medium](https://hiitselsie.medium.com/down-the-youtube-rabbit-hole-exploring-the-dark-and-weird-side-of-youtube-56603ddf4bac), [Fandom](https://youtube.fandom.com/wiki/Barely_Sociable)
- Fern: [Plugged In](https://www.pluggedin.com/youtube-reviews/fern/), [Fiverr](https://fiverr.com/emmynatjason/make-a-3d-animation-fern-style-using-an-ai-tool)
- MagnatesMedia: [Whop](https://whop.com/joined/magnates/products/editingcourse/), [Fiverr](https://www.fiverr.com/gigs/magnatesmedia)
- SunnyV2: [Fiverr](https://www.fiverr.com/mohsinnjamil/do-sunnyv2-style-video-editing)
- Wendigoon: [Tubefilter](https://www.tubefilter.com/2022/06/29/creators-on-the-rise-wendigoon/)
- Lazy Masquerade: [TVDB](https://www.thetvdb.com/series/lazy-masquerade/episodes/11474256)
- Internet Historian: [TV Tropes YMMV](https://www.tvtropes.org/pmwiki/pmwiki.php/YMMV/InternetHistorian)

**Overused and benchmarks:**
- [Cornell Daily Sun](https://cornellsun.com/article/2026/08/hater-friday-stop-making-tiktok-edits)
- [CapCut](https://www.capcut.com/create/video-transition-trends-viral-short-form-edits)
- [Soundstripe](https://www.soundstripe.com/blogs/4-ways-to-avoid-overused-youtube-transitions)
- [Overseeros](https://www.overseeros.com/blog/how-often-should-visuals-change-youtube-video)
- [AIR](https://air.io/en/youtube-hacks/advanced-retention-editing-cutting-patterns-that-keep-viewers-past-minute-8)
- [Stephen Follows](https://stephenfollows.com/p/many-shots-average-movie)
- [Creator Game](https://thecreatorgame.beehiiv.com/p/how-your-cuts-ruin-the-video)
- Narration rate: [Videomaker](https://www.videomaker.com/article/f5/7356-writing-effective-narration/), [Edge Studio](https://edgestudio.com/?p=2132), [Vexub](https://vexub.com/blog/voiceover-tips-engaging-videos)

---

## Appendix A. How the numbers were measured

The scripts ran in a temporary scratch folder and are not in the repository. The methods are below so the numbers can be redone, for example on the real reference video once YouTube is reachable. Run any Python that reads downloads with `python3 -I`.

### A.1 Shots, cuts and ASL (OpenCV)
- **Per frame:** a 64 px thumbnail of the picture region; an HSV histogram (16×4×4, L1-normalised); the Bhattacharyya distance `hd`; the mean absolute pixel difference `pd`.
- **Hard cut:** `hd > 0.30`, and `pd > max(6, 3 × median of ±8 neighbours)`, and `pd` is a local maximum. Cuts must be more than 3 frames apart.
- **Gradual transition:** a run of `hd > 0.04` lasting 6–24 frames, whose end-to-end distance is over 0.45.
- **Cross-check:** FFmpeg `scdet` at threshold 8 on the same crop found 32 triggers against my 29 cuts ("Gov secrets"; about 4 were adjacent-frame duplicates) and 21 against 24 plus 2 gradual ("Missing Children").

### A.2 Motion per shot
- **Method:** ORB (500 features), brute-force matching with crossCheck, then `cv2.estimateAffinePartial2D` (RANSAC, 1.5 px) between frames a+2 and min(b−2, a+10).
- **Zoom** = `hypot(M00, M10) − 1`, per second. **Pan** = centre translation, in 1080-wide pixels per second.
- **Filtering:** estimates above 500 px/s on dark icon frames were discarded.

### A.3 Narration: speech share, pauses and rate (no ML)
- **Preparation:** decode to 16 kHz stereo. Mid = (L+R)/2. Hop 10 ms, window 25 ms.
- **Voiced frames:** normalised autocorrelation ≥ 0.45 at a lag in the 75–400 Hz pitch range (on mid low-passed at 900 Hz), and within 30 dB of the 95th-percentile level.
- **Syllable nuclei:** peaks of the smoothed 300–2500 Hz envelope, with prominence ≥ 2.5 dB and at least 70 ms apart, inside voiced runs.
- **Words** = nuclei × a calibration from a clip with a known transcript: 1.087 for VV, 0.76 for Voice A.
- **Speech regions:** voiced runs merged across gaps under 0.3 s.
- **Pause shaper** (E15), tested:
  ```python
  def find_pauses(x, sr, floor_db=-45.0, min_len=0.15, hop_s=0.01):
      hop = int(hop_s * sr); n = len(x) // hop
      rms = np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)
      quiet = 20 * np.log10(rms) < floor_db
      out, i = [], 0
      while i < n:
          if quiet[i]:
              j = i
              while j < n and quiet[j]:
                  j += 1
              if (j - i) * hop_s >= min_len and i > 0 and j < n:
                  out.append((i * hop_s, j * hop_s))
              i = j
          else:
              i += 1
      return out

  def shape_pauses(x, sr, pauses, target, xf=0.02, tone=None):
      f = int(xf * sr)
      ramp = 0.5 * (1 - np.cos(np.linspace(0, np.pi, f))).astype(np.float32)
      pieces, cur = [], 0
      for a, b in pauses:
          ia, ib = int(a * sr), int(b * sr)
          pieces.append(x[cur:ia])
          new = int(target(b - a) * sr)
          fill = np.resize(tone if tone is not None else x[ia:ib], new).astype(np.float32)
          if new > 2 * f:
              fill[:f] *= ramp; fill[-f:] *= ramp[::-1]
          pieces.append(fill); cur = ib
      pieces.append(x[cur:])
      return np.concatenate(pieces)
  ```

### A.4 The music bed, drop-outs and cue changes (the side-channel trick)
- **The trick:** a narrator mixed mono-centred cancels in the side channel (L−R)/2. So the side level shows the stereo bed with the voice removed.
- **Bed present:** side above −50 dBFS in 0.5 s windows.
- **Drop-out:** the side level falls at least 15 dB within 1 s from above −40 dB. It counts as sustained if it stays at least 12 dB below the preceding median.
- **Cue and section changes:**
  - features per 0.5 s hop (2 s window) on the side channel: a 12-bin chroma plus 10 log-band energies;
  - a Foote checkerboard kernel (±8 s, Hann-tapered) on the cosine self-similarity matrix;
  - peaks with prominence ≥ 0.12 and at least 20 s apart.
  - The 20 s minimum gap biases the median upward, so treat the ~30 s result as typical, not exact.
- **Silence:** the full mix below −50 dBFS for at least 0.25 s.
- **What fails:** mono uploads (the BBC snakes TikTok), and music that fools the voicing test (BBC speech shares are inflated). For BBC, narration was counted from burned-in subtitles instead.
- **Spectrum check:**
  - A Welch long-term spectrum showed no narrow tonal peak near 1 kHz. The bright ~1 kHz band in `showspectrumpic` images is a display effect, not content.
  - Over the first 60 s of each, the VV TikTok and podcast spectra agree within 0.4 dB in every band (60–300, 300–800, 800–1300, 1300–3000 and 3000–8000 Hz).

### A.5 Cross-check on the real source (Dominion, 23:30–41:10)
- **Method:** `tools/style_analysis.py` on the 4K master, the same cut detector as A.1.
- **Result:** 353 shots, ASL 3.0 s, median 2.28 s, p10–p90 0.97–5.52 s; 317 hard cuts, 11 dissolves, 16 dips to black, no flashes.
- **Against Visual Venture:** the same ~3 s average shot as VV's measured episodes (§1), so the footage can be cut at VV's rhythm without stretching or speeding anything.
- **Against the cut:** the chickens chapter (`film/ch02_chickens/build.py`) averages 2.8 s a shot. Its montage passages run nearer 2 s and its long takes (the infrared gas box, the farmer, the eye) run 5–12 s.
