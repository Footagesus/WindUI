# 03: Visual Venture's style, and effects that are fresh and free of artifacts

**Project:** a remaster of a dark animal video about life and death in nature. The user holds the rights. The style target is the YouTube channel "Visual Venture".
**Compiled:** 2026-12-13
**Constraints:** every effect is built by hand with FFmpeg 6.1 and Python (numpy, OpenCV, Pillow). There are no AI tools and no third-party effect packs. Higgsfield was not used. The score is limited to the four tracks the user chose (see file 02).
**Companion files:** `01-titles-thumbnails.md` (packaging and YouTube policy) and `02-life-and-death-storytelling.md` (how nature films handle predation and death). This file does not repeat them.

---

## How to read this file

**Evidence labels**

| Label | Meaning |
|---|---|
| **[SOURCE]** | Stated by the linked page. Every page fetch was blocked (see below), so the wording comes from search-engine extracts of the page, not from reading it in full. |
| **[TESTED]** | I ran it in this session on **FFmpeg 6.1.1** (Ubuntu build `6.1.1-3ubuntu5`, the user's major and minor version) or in numpy 2.x with Pillow, on a synthetic 1920x1080 test plate. The plate has a dusk gradient sky, a bright moon, black tree silhouettes, red berries, a brown fur patch and two eyeshine dots. Numbers given are my measurements. **Nothing was tested on the real footage.** |
| **[PRACT]** | Editor or practitioner opinion. |
| **[INFERENCE]** | My own reasoning. Check it against the real footage. |
| **[GENERAL]** | General film-craft knowledge that I did not source in this session. |
| **[UNSOURCED]** | A claim from the brief that I could not back with a source before the search budget ran out. |

**Access limits. Please read.**
- **WebFetch was blocked for every host I tried:** `youtube.com`, `noembed.com`, `thetvdb.com`, `careers-page.com`, `vidiq.com`, `yt.careers`, `creatordb.app`, `sponsorradar.com` and `ffmpeg.org`. All of them failed DNS resolution, so I stopped fetching, as the sandbox instructed.
  - Because `youtube.com` was blocked, **I could not open the reference video, its description, its transcript or any music credits.**
  - Because `ffmpeg.org` was blocked, the filter options below come from the binary's own help (`ffmpeg -h filter=NAME`) and from tests I ran.
- **The search tool refused Reddit domains**, so I could not read r/editors, r/VideoEditing or r/AfterEffects threads.
- **The shared web-search budget (200 calls) ran out** partway through Part B. Several clichés on the brief's list are therefore marked [UNSOURCED].

---

## 0. TL;DR

### 0.1 Visual Venture's style in 10 points
1. **What it is.** "Dark internet documentaries" ([SOURCE] [TVDB](https://thetvdb.com/series/visual-venture), [village.ai](https://village.ai/company/visualventure)). It is run by **Gerard Christian** ([SOURCE] [YouTube Wiki](https://youtube.fandom.com/wiki/Visual_Venture)), who co-founded it with **Sammie**, a professional commercial video editor ([SOURCE] [ShoutoutLA](https://shoutoutla.com/meet-visual-venture/)). It is about internet culture, not nature.
2. **Length and format.** Long-form episodes of about **15–25 minutes** ([SOURCE] an older hiring post on [ytjobs.co](https://ytjobs.co/job/2870)); for example, one 2025 episode runs **19 min** ([TVDB](https://thetvdb.com/series/visual-venture/episodes/11068896)). There are also compilations of about 1.5 hours ([TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/WebVideo/VisualVenture)).
3. **Cadence.** Roughly **weekly**. TVDB lists 56 uploads for 2025 ([series page](https://thetvdb.com/series/visual-venture)), and the founders kept to weekly uploads from the start ([ShoutoutLA](https://shoutoutla.com/meet-visual-venture/)).
4. **Structure.** Case files and lists ("Internet Mysteries That Were FINALLY Solved", "Disturbing Moments Captured Live on TV"; [TVDB 2025](https://thetvdb.com/series/visual-venture/allseasons/official)). **Every episode ends with a lesson for the viewer, followed by the channel's name** ([TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/WebVideo/VisualVenture)).
5. **Built on voiceover.** Editors "turn voiceovers/scripts into documentary-style videos" ([SOURCE] [careers-page](https://www.careers-page.com/visualventure/job/Y63W5W95), [onlinejobs.ph](https://www.onlinejobs.ph/jobseekers/job/Video-Editor-Motion-Graphic-Designer-16M-Subscribers-on-YouTube-1613022)).
6. **Visuals are motion graphics of the evidence**, not character animation. That means After Effects "animated websites, article highlights, UI visuals", plus sourced B-roll and images ([SOURCE] same job posts).
7. **Pacing.** "Quick pacing and deliberate cuts", aimed at retention ([SOURCE] same job posts).
8. **Captions are all lowercase** ([SOURCE] [TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/WebVideo/VisualVenture)).
9. **Music is a core skill.** Gerard was in a band signed to a major label ([SOURCE] [ShoutoutLA](https://shoutoutla.com/meet-visual-venture/)). **I could not verify any per-video music credits.**
10. **Tone: protective, not exploitative.** The stated mission is to raise awareness and keep people safe online ([SOURCE] [TVDB](https://thetvdb.com/series/visual-venture), [CreatorDB](https://creatordb.app/creatorstats/visualventure/)). Its top sponsor is Aura ([SOURCE] [SponsorRadar](https://sponsorradar.com/channels/visualventure)).

**Scale.** About **2.03M subscribers and 176 videos** as of 3 Nov 2026 ([vidIQ](https://vidiq.com/youtube-stats/channel/UCt3JiNkefsfbA2N4SgEkoiQ/)). It passed 1M on 2 Apr 2025 and 2M on 7 Oct 2026. Its top video, "How the Internet Destroyed Generation Alpha", has 3.9M+ views ([YouTube Wiki](https://youtube.fandom.com/wiki/Visual_Venture)).

**The reference video `iiAsq09K2Ns` could not be identified.** The details are in §A7.

### 0.2 The 12 best recipes in this file (full entries are in §B4)

| # | Technique | Main tool |
|---|---|---|
| 1 | Luma-weighted living grain (T1) | `noise` + `maskedmerge` |
| 2 | Bone-and-slate split-tone, a cold grade that avoids orange-and-teal (T4) | `colorbalance` |
| 3 | Shadow-first dissolve ("darkness swallows") and highlight-first rise (T15) | `xfade` custom |
| 4 | Hard cut to black plus a click-free silence drop (T16) | `aeval` |
| 5 | Living freeze-frame: the image holds, the grain keeps moving (T7) | `loop`, then grain |
| 6 | Eyeshine isolation: "only the eyes remain" (T14) | RGB `exposure` + soft luma key |
| 7 | Halation on hard highlights (T2) | `gblur` glow + `screen` blend in RGB |
| 8 | Specimen-label lower thirds (T21) | `drawbox` + `drawtext` |
| 9 | Lowercase serif chapter cards with long fades (T20) | `drawtext` with an `alpha` fade |
| 10 | Shape and motion match cuts that carry meaning, aligned in Pillow (T19) | Pillow affine |
| 11 | One aspect-ratio shift at the climax (T18) | animated `overlay` |
| 12 | Silver-retention ("bleach-bypass") grade for the violent passages only (T5) | `hue=s=0` + `overlay` blend + `eq` |

Close runners-up: sub-pixel gate weave (T3), breathing exposure (T11), step-printing (T9) and imperceptible drift (T25).

**Most likely to look cheap:** slit-scan (T10), selective colour (T23), faux "field journal" paper (T22), heat shimmer (T24), iris (T17) and cloud shadows (T13).

### 0.3 Six FFmpeg traps that cause "weird-looking artifacts" [TESTED]
1. **`st()`/`ld()` in an `xfade` custom expression corrupts the frame.** It produces horizontal streaks, because `xfade` runs on multiple threads. Write the expression inline, or run single-threaded.
2. **RGB-meaning blends can be run in YUV.** If FFmpeg negotiates YUV for screen or overlay blends, the result has a strong magenta cast. Force `format=gbrp` on both inputs of the blend.
3. **`zoompan` jitters on slow push-ins.** It uses integer positions. Upscale 4x first, or use a float affine transform in Pillow or OpenCV.
4. **`tmix` weights run oldest to newest.**
5. **`xfade` rejects inputs whose timebase or frame rate differ.**
6. **Darkening only the luma leaves shadows oversaturated.** Darken in RGB instead.

The full list is in §B3.

---

# PART A: Visual Venture

## A1. The channel at a glance

| Item | Finding | Label and source |
|---|---|---|
| Creator | Gerard Christian, "an American documentarian… known for documentaries covering internet culture" | [SOURCE] [YouTube Wiki](https://youtube.fandom.com/wiki/Visual_Venture) |
| Founders | Gerard (music background; "in a band signed to a major record label") and Sammie ("a professional commercial video editor") | [SOURCE] [ShoutoutLA interview](https://shoutoutla.com/meet-visual-venture/) |
| Created | Channel 14 Jun 2021 (vidIQ shows 13 Jun 2021); first video 3 Aug 2021 | [SOURCE] [YouTube Wiki](https://youtube.fandom.com/wiki/Visual_Venture), [TVDB](https://thetvdb.com/series/visual-venture) |
| Self-description | "YouTube documentaries about the dark sides of the internet", to raise awareness and help people stay safe online | [SOURCE] [TVDB](https://thetvdb.com/series/visual-venture), [village.ai](https://village.ai/company/visualventure), [CreatorDB](https://creatordb.app/creatorstats/visualventure/) |
| Topics | Discord, Roblox, Reddit, Genshin Impact, EDP445, VRChat, the furry community, creepy apps, banned YouTube channels, internet crimes | [SOURCE] TVDB episode pages ([Discord](https://www.thetvdb.com/series/visual-venture/episodes/10590851), [Reddit](https://www.thetvdb.com/series/visual-venture/episodes/10590852), [Roblox](https://thetvdb.com/series/visual-venture/episodes/10590856), [Creepy Apps](https://thetvdb.com/series/visual-venture/episodes/10855474), [2024 season](https://thetvdb.com/series/visual-venture/seasons/official/2024)) |
| Audio feed | The podcast "The Dark Sides of Internet Culture" | [SOURCE] [Spotify](https://open.spotify.com/show/0tGzjQKupsPu0rMg8sVUcC) |
| Business | Top sponsor Aura (20 sponsored videos at that snapshot). CreatorDB lists Outloud Talent as its representation. | [SOURCE] [SponsorRadar](https://sponsorradar.com/channels/visualventure), [CreatorDB](https://creatordb.app/creatorstats/visualventure/) |
| Is the style recognisable and copied? | Yes. Third parties publish "How I Edit Documentary Video LIKE Visual Venture in After Effects" tutorials (Part 2; Part 1 is at youtu.be/bXBhFPiuLZY). | [SOURCE] [YouTube listing](https://www.youtube.com/watch?v=Nz4iNDxxTvU) |

## A2. Format, structure and cadence
- **Length.** One hiring post says the channel makes documentaries of roughly **15–25 minutes** [SOURCE] ([ytjobs.co](https://ytjobs.co/job/2870)). That post was about 1,341 days old at indexing, so the figure may be dated. The search extract did not name the page; this listing is my best match.
  - Example: "The Teacher Who Became FBI's Most Wanted Criminal" (5 Apr 2025) runs **19 min** ([TVDB](https://thetvdb.com/series/visual-venture/episodes/11068896)).
  - Recent compilations run "around one hour and a half" ([TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/WebVideo/VisualVenture)).
- **Cadence.**
  - TVDB lists **56 episodes in 2025** (Jan–Dec), slightly more than one a week ([TVDB series page](https://thetvdb.com/series/visual-venture)).
  - Third-party snapshots give 98 videos (Jun 2025, [vidIQ](https://vidiq.com/youtube-stats/channel/UCt3JiNkefsfbA2N4SgEkoiQ)), 143 (Apr 2026, [SpeakRJ](https://www.speakrj.com/audit/report/UCt3JiNkefsfbA2N4SgEkoiQ/youtube)) and 176 (Nov 2026, vidIQ).
  - In the interview the founders say they "dedicated themselves to weekly videos bringing in less than 1,000 views" for about a year, and "pivoted their content over and over" ([ShoutoutLA](https://shoutoutla.com/meet-visual-venture/)).
- **Episode shapes** [SOURCE] ([TVDB 2025 aired order](https://thetvdb.com/series/visual-venture/allseasons/official)):
  - **Lists:** "Internet Mysteries That Were FINALLY Solved", "Disturbing Moments Captured Live on TV".
  - **Single-case stories:** "How a Blind Kid Became an FBI Wanted Hacker", "The Teacher Who Became FBI's Most Wanted Criminal".
  - **"Dark side of a platform" explainers:** Discord, Roblox, Reddit.
  - File 01 §3.1 analyses the title patterns.
- **Ending.** "Each episode ends with a lesson that [Gerard] recommends that viewers take away… followed by a Title Drop." He "always ends his videos by giving lessons related to the content before namedropping the title of his channel" [SOURCE] ([TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/WebVideo/VisualVenture)).
- **Not verified:** cold-open length, chapter use, where the sponsor read sits, and the time before the first title card. Log these yourself with §A8 and the homework in file 02 §4.6.

## A3. Narration and on-screen text
- **Voiceover-led.** The editor's job is to turn "voiceovers" and "scripts" into documentary-style video [SOURCE] ([careers-page](https://www.careers-page.com/visualventure/job/Y63W5W95), [onlinejobs.ph](https://www.onlinejobs.ph/jobseekers/job/Video-Editor-Motion-Graphic-Designer-16M-Subscribers-on-YouTube-1613022)). TV Tropes refers to Gerard as the host who delivers the closing lesson. **I could not hear the voice**, so its tone (calm? close-miked?) is unverified.
- **Lowercase captions.** "Gerard renders the captions and subtitles in his videos in all lowercase" [SOURCE] ([TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/WebVideo/VisualVenture)). This is the one typographic trait I could verify. It reads as understated and diary-like, so carry it into the chapter cards (T20) [INFERENCE].
- **Titles** are calm Title Case statements with no question marks, 23–49 characters long (file 01 §3.1).

## A4. Visual style: verified compared with inferred

| Trait | Status |
|---|---|
| After Effects motion graphics: "animated websites, article highlights, and UI visuals" | **[SOURCE]** job posts ([careers-page](https://www.careers-page.com/visualventure/job/Y63W5W95), [onlinejobs.ph](https://www.onlinejobs.ph/jobseekers/job/Video-Editor-Motion-Graphic-Designer-16M-Subscribers-on-YouTube-1613022)) |
| Sourced B-roll and still images | **[SOURCE]** same posts |
| "Quick pacing and deliberate cuts"; "pacing, storytelling, and viewer retention"; "match the channel's editing style" | **[SOURCE]** same posts |
| Premiere Pro for the edit, After Effects for the graphics | **[SOURCE]** same posts |
| Is it 2D animation? | **Not as a house style.** The posts ask for motion graphics, not character animation [SOURCE]. Some episodes may use other assets; check against the reference. |
| Colour palette, typefaces other than the lowercase captions, camera moves, transition grammar, thumbnail look | **Not verified.** I could not view any video (youtube.com was blocked). File 01 §2.6 proposes a thumbnail grammar [INFERENCE]. |

**Note.** A posting from about March 2026 on onlinejobs.ph listed "1500" for 35 hours a week as an independent contractor [SOURCE]. The currency is not stated in the extract; I assume USD per month. The structure is a channel run by its founders with contract editors.

## A5. Music and sound design
- **What is verified:** Gerard's background is music (a band on a major label), and the founders name "Gerard from his music background, and Sammie from her video editing background" as what sets them apart ([SOURCE] [ShoutoutLA](https://shoutoutla.com/meet-visual-venture/)).
- **What is not verified:**
  - Whether he scores the videos himself.
  - Which libraries he uses (I found no Epidemic Sound or Artlist credit).
  - The style of the music.
  - These need the video descriptions, which were blocked.
- **For this project:** the score is fixed to the user's four tracks (file 02). The sound-design recipes in this file (T16, plus the low-pass "smother" in §A9) use only FFmpeg audio filters, so they add no new music.

## A6. Audience and growth timeline

| Date | Subscribers | Videos | Source |
|---|---|---|---|
| 2 Apr 2025 | 1M milestone | — | [YouTube Wiki](https://youtube.fandom.com/wiki/Visual_Venture) |
| 19 Jun 2025 | 1.11M | 98 | [vidIQ](https://vidiq.com/youtube-stats/channel/UCt3JiNkefsfbA2N4SgEkoiQ) (as quoted in file 01) |
| Undated (probably mid-to-late 2025, given 102 videos) | 1.15M | 102 | [YT.Careers](https://yt.careers/youtube_channels/819) |
| 2 Apr 2026 | ~1.6M; 194.7M views | 143 | [SpeakRJ](https://www.speakrj.com/audit/report/UCt3JiNkefsfbA2N4SgEkoiQ/youtube) (a modelled estimate) |
| 7 Oct 2026 | 2M milestone | — | [YouTube Wiki](https://youtube.fandom.com/wiki/Visual_Venture) |
| 3 Nov 2026 | ~2.03M (+~40k over 28 days) | 176 | [vidIQ](https://vidiq.com/youtube-stats/channel/UCt3JiNkefsfbA2N4SgEkoiQ/) |

- Treat aggregator figures as approximate. They are snapshots and estimates, not official counts.
- Most-viewed video: "How the Internet Destroyed Generation Alpha" (18 May 2024), with 3.9M+ views ([YouTube Wiki](https://youtube.fandom.com/wiki/Visual_Venture)).
- Latest upload seen by vidIQ: "Things You Should NEVER Google" (31 Oct 2026).

## A7. The reference video: `https://youtu.be/iiAsq09K2Ns`
- **Result: I could not identify it.** I could not confirm its title, topic, description, transcript or any discussion of it.
- **What I tried:**
  1. WebFetch on `youtube.com/watch?v=iiAsq09K2Ns` (blocked: DNS).
  2. The noembed oEmbed proxy (blocked: DNS).
  3. Five web searches for the ID alone, the `watch?v=` and `youtu.be/` forms, and the ID with "Visual Venture". None of them returned the video.
- **Is it a Visual Venture video at all?** Unconfirmed.
  - Visual Venture covers internet culture, and I found no animal-themed episode in TVDB extracts or the Spotify feed. The closest are "The Dark Side of the Furry Community" (2024) and an "animals as CIA spies" segment inside a conspiracy episode.
  - The reference may therefore be a video in the VV *style* from another channel, or a VV episode I could not see.
- **Next step:**
  - Open the link and paste into this file the title, upload date, length, chapter list and description (especially any music credits).
  - Or allow `www.youtube.com` in the session's network settings and ask for this section to be completed.
  - Then run the measurements in §A8 on any copy you are entitled to analyse.

## A8. Measure the reference instead of guessing [TESTED syntax, FFmpeg 6.1.1]
Run these on the reference, then on your own cut, and compare.

```bash
# 1) Hard cuts -> average shot length (ASL = duration / (cuts + 1)).
#    Threshold 0.30 misses dissolves; check by eye.
ffmpeg -i ref.mp4 -vf "select='gt(scene,0.30)',metadata=print:file=cuts.txt" -an -f null -
grep -c pts_time cuts.txt

# 2) Brightness over time (average picture level, 1 sample/s)
ffmpeg -i ref.mp4 -vf "fps=1,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=yavg.txt" -an -f null -

# 3) Loudness and dynamic range (Integrated LUFS "I", Loudness Range "LRA")
ffmpeg -i ref.mp4 -af ebur128=framelog=quiet -f null -

# 4) How often, and for how long, it goes (near) silent
ffmpeg -i ref.mp4 -af silencedetect=n=-45dB:d=0.5 -f null -

# 5) Dominant palette (16 colours)
ffmpeg -i ref.mp4 -vf "fps=0.2,scale=320:-1,palettegen=max_colors=16" -frames:v 1 -update 1 palette.png
```

On my test files, the cut detector found a hard cut at exactly 2.0 s. `silencedetect` reported a 2.49 s gap where I had inserted one. `ebur128` reported I = −22.5 LUFS and LRA = 8.3 LU.

## A9. What makes this kind of video feel creepy and cinematic, translated to a nature film [INFERENCE unless labelled]

Visual Venture is about the internet, so this section takes the traits verified in A1–A5 and maps them onto a predation film. File 02 holds the nature-documentary evidence; it is cross-referenced rather than repeated.

**1. Pacing works through contrast.**
- VV cuts quickly, with "deliberate cuts", whenever it is delivering information [SOURCE]. Against that, any long hold feels heavy.
- Build two speeds:
  - **Information pace:** 2–4 s shots, labels and evidence inserts.
  - **Dread pace:** 6–15 s near-static holds.
- File 02 §4.5 recommends fewer, longer shots in suspense, with aftermath shots as the longest holds in the film.
- Never let the two speeds mix inside a single beat.

**2. Restraint is the scariest effect.**
- Show the witness, not the wound (Herzog, file 02).
- Use the music-stops-at-the-event principle (Steven Price on *Our Planet*, file 02).
- Use a hard cut to black at the kill (T16).
- Graphic animal violence also has policy and age-restriction costs (file 01).

**3. Contrast in tone and voice.**
- A calm, understated voice describing something terrible reads as uncanny. VV's lowercase captions and calm statement titles push in the same direction.
- Keep the narration level and close. Let the *picture* carry the alarm.

**4. Darkness and negative space.**
- Keep the average picture level low.
- Let the subject sit small at the edge of a dark frame, so that 60–80% of the frame is empty.
- Make the viewer *search* the dark. Eyeshine (T14) and the shadow-first dissolve (T15) turn this into a motif.
- **Watch for three things:**
  - YouTube re-encoding and phones at low brightness swallow near-black detail.
  - Keep story-critical detail above roughly 8–10% luma.
  - Always dither dark gradients with grain (T1) [PRACT].

**5. Sound carries half the fear.**
- **Pre-lap the predator.** Hear it before you see it (a J-cut).
- **Drop to room tone** at the decisive moment (T16).
- **Muffle the world** as the prey "loses" its hearing at the end. Crossfade from the dry mix to a low-passed copy over 1–2 s:
  - Graph: `[0:a]asplit[d][w];[d]afade=t=out:st=T:d=1.5[d2];[w]lowpass=f=500,lowpass=f=500,afade=t=in:st=T:d=1.5[w2];[d2][w2]amix=inputs=2:normalize=0`.
  - [TESTED] The share of energy above 2 kHz fell from 28% to about 0%.
- Phone speakers reproduce little deep bass, so give drones some content in the 100–300 Hz range [GENERAL].
- Do not stack whooshes, risers or heartbeats on cuts [PRACT].

**Mapping Visual Venture's DNA onto the nature film**

| Visual Venture (verified) | Nature-film version |
|---|---|
| Evidence motion graphics: websites, article highlights, UI | Specimen labels (T21); a highlight sweep over a real study sentence (T22); clean map plates |
| Lowercase captions | Lowercase chapter cards and captions (T20) |
| 15–25 min case files and lists | 3–5 escalating "cases" (hunts and deaths) in about 15–25 min |
| Closing lesson, then the channel name | A closing reflection on what this death sustains, then a quiet end card |
| Quick, deliberate cuts aimed at retention | The two-speed pacing above |
| A founder with a music background | Silence and the four chosen tracks used as instruments (T16; file 02) |
| A protective mission, "awareness" | Explain, don't exploit (PBS on gratuitous content; file 02) |

---

# PART B: Effects

## B1. Overused and cliché effects, and what to use instead

| Effect | Why it reads as a cliché | Evidence | Use instead |
|---|---|---|---|
| Generic orange-and-teal LUT | Called "the scourge of film critics" and an "incredibly overused" technique; critics argue grading has flattened modern colour | [SOURCE] [Priceonomics](https://priceonomics.com/?p=8293), [AV Club](https://avclub.com/here-s-how-filmmakers-use-color-to-manipulate-audiences-1798285421), [Fstoppers](https://fstoppers.com/lighting/how-balance-color-tones-blue-and-orange-look-587391), [LA Film School](https://www.lafilm.edu/?p=32474), [Digital Camera World](https://www.digitalcameraworld.com/uk/photography/video-editing/has-color-grading-gone-too-far-this-youtube-video-hits-on-a-subject-ive-pondered-for-years); background: [PetaPixel](https://petapixel.com/2017/02/23/orange-teal-look-popular-hollywood/) | T4 bone-and-slate; T5 silver retention for set pieces only; T6 monochrome |
| Fake letterbox plus "cinematic" text | Bars as "a generic convention of cinema" and a "cinematic cheat code". PremiumBeat suggests cropping instead, and notes the YouTube player adds bars anyway. | [SOURCE] [PremiumBeat](https://www.premiumbeat.com/blog/png-overlays-youtube-uploads/), [On Screen](https://onscreenblog.substack.com/p/the-death-of-widescreen), [Fstoppers, "Please, Don't Use Black Bars on Videos Anymore"](https://fstoppers.com/video-editing/please-dont-use-black-bars-videos-anymore-239593) | T18: one aspect-ratio change, used as a story event |
| Chromatic aberration / RGB split | Copies a lens *flaw*; "no redeeming qualities" when it runs constantly. Compared on forums to the Auto-Tune fad. | [SOURCE] [PC Gamer](https://www.pcgamer.com/chromatic-aberration-is-the-actual-worst), [PC Gamer, six effects](https://www.pcgamer.com/six-terrible-graphical-effects-that-need-to-stop), [NeoGAF](https://www.neogaf.com/threads/why-do-games-keep-using-chromatic-aberration-and-vignetting.1266534/page-2) | T2 halation, a *physical* film behaviour, used only on highlights |
| Heavy or pulsing vignettes | Same complaint thread ("chromatic aberration and vignetting"). The pulsing variant is [UNSOURCED]. | [SOURCE] NeoGAF (above) | T11 breathing exposure at 2–4%; T14 eyeshine isolation |
| Velocity edits and speed ramps on the beat | CapCut itself lists velocity edits as "trending strongly". Template editing "can lead to videos that look similar". There is an op-ed against TikTok "edits". | [SOURCE] [CapCut trends](https://www.capcut.com/help/latest-capcut-editing-trends), [Qoo10](https://www.qoo10.co.id/en/tech/97674/capcuts-ai-push-makes-fast-edits-look-cinematic-but-the-results-can-feel-repetitive/), [Cornell Sun](https://www.cornellsun.com/article/2026/08/hater-friday-stop-making-tiktok-edits) | T9 step-printing; T7 living freeze |
| Zoom, spin and whip "travel" transitions | "Almost cliché, 'Sam Kolder-ish'"; widely sold as free preset packs | [SOURCE] [Fstoppers](https://fstoppers.com/vfx/art-creating-captivating-travel-films-210692), [Motion Array](https://motionarray.com/learn/premiere-pro/sam-kolder-transition-premiere-pro/), [4K Shooters](https://4kshooters.net/2018/06/14/download-these-dope-sam-kolder-style-free-premiere-pro-transitions) | Straight cuts; T15; T19 |
| Visible transitions in general | Descript argues most YouTube transitions should be straight cuts, because a visible transition draws attention to the edit. Soundstripe says overuse "can make your YouTube videos seem amateurish" and names overused fades and checkerboards. | [SOURCE] [Descript](https://descript.com/blog/article/youtube-transitions-that-will-level-up-your-video), [Soundstripe](https://www.soundstripe.com/blogs/4-ways-to-avoid-overused-youtube-transitions), [Artlist](https://artlist.io/blog/essential-video-transitions-youtubers-need-to-start-using/) | Cuts; one signature transition (T15) |
| Crash zooms and punch-ins; lazy match cuts; stock "M31" LUT; gimbal barrel rolls; robotic gimbal moves | Fstoppers' "9 Video Gimmicks" list | [SOURCE] [Fstoppers](https://fstoppers.com/originals/9-video-gimmicks-avoid-2020-445421) | T25 imperceptible drift; T19 only where the match *means* something |
| Star wipes, glittery flares, page curls; spinning or flying titles | Editing-advice articles say "nothing signals 'amateur' more than" star wipes, flares and page curls, and that spinning or flying titles are dated. The common rule is "less is more". (The search extract did not tie each quote to a specific page among these.) | [SOURCE] [Videomaker](https://www.videomaker.com/article/c1/15667-overused-conventions/), [Videomaker](https://www.videomaker.com/videonews/2013/12/10-video-editing-habits-to-give-up/), [Videomaker](https://www.videomaker.com/article/c15/8736-take-5-five-video-no-nos/), [MotionElements](https://www.motionelements.com/blog/articles/10-video-editing-mistakes-to-avoid), [Finchley](https://finchley.co.uk/finchley-learning/common-mistakes-to-avoid-when-using-video-editing-effects), [Lightworks](https://lwks.com/blog/common-video-editing-mistakes-and-how-to-avoid-them-part-one) | T20 static serif cards |
| The faceless-documentary toolkit: 15 fps "stop-motion" comps, light leaks and textures, 3D camera moves on stills, AI images | This is what tutorials for the SunnyV2 and MagnatesMedia styles teach. Many channels now share one look. | [SOURCE] digests: [SunnyV2 style](https://recapio.com/digest/how-to-edit-documentary-video-like-sunnyv2-in-after-effects-tutorial-hindi-english-by-harshvardhan-v), [doc style](https://recapio.com/digest/how-to-make-documentary-editing-style-after-effects-tutorial-by-bart-vfx), [MagnatesMedia](https://recapio.com/digest/documentary-style-editing-breakdown-magnatesmedia-how-to-edit-documentary-in-after-effects-by-pradee), [MagnatesMedia 3D](https://recapio.com/digest/how-to-edit-3d-documentaries-like-magnatesmedia-in-after-effects-by-bethecut-studio) | Real footage plus T1–T3; no parallax tricks on stills |
| Simulating camera and film flaws "to look cinematic" (overlay grain, CA, lens dirt) | Chasing a "cinematic" feel pushes designers to imitate equipment flaws, though "an FPS player is a person, not a camera" | [SOURCE] [PC Gamer, six effects](https://www.pcgamer.com/six-terrible-graphical-effects-that-need-to-stop) | Only *motivated, measured* emulation (T1–T3), never overlay packs |
| Camera shake on every beat; white-flash transitions; glitch and datamosh; VHS and camcorder overlays; film-burn and light-leak packs; heavy bloom and glow; Twixtor slow-mo; dust-and-scratches packs; typewriter subtitle pops; whoosh or riser on every cut | Widely recognised as "edit" clichés, but **not sourced in this session** (the search budget ran out; Reddit was not searchable) | [UNSOURCED] | See the T-numbers in §B4 |

## B2. Ground rules: fresh but not cheap [PRACT / INFERENCE]
1. **Motivate every effect** with something in the story or the physics: light, time, attention or death. If you can't say why it is there, cut it.
2. **Keep one base look for the whole film** (T1 + T3 + T4, all invisible on their own). Add **one signature effect per sequence**, and use each strong signature effect at most 1–3 times per film.
3. **Physical beats digital.**
   - Emulate things real film and real light do: grain, halation, weave, silver retention, step-printing, light from off-screen sources.
   - Avoid digital-failure looks: glitch, RGB split, datamosh, VHS.
4. **Stay below conscious perception wherever you can.** Weave under 1 px, breathing under 4%, drift under 4% over 10 s.
5. **Judge on a phone, after compression.** Export a test, upload it unlisted, and watch it on a phone at 50% brightness before you lock any look.
6. **Accessibility.**
   - No flashes faster than 3 per second (see T12).
   - Lowercase text must still be at least ~3% of the frame height.

## B3. Artifact traps I hit or measured in FFmpeg 6.1.1 [TESTED]

| # | Symptom | Cause (measured) | Fix |
|---|---|---|---|
| 1 | Horizontal streaks and garbage in `xfade` custom transitions | `st()`/`ld()` variables are shared across `xfade` slice threads (a race condition). The multi-threaded output differed by up to **254** code levels from a single-threaded or inline run. With `-filter_complex_threads 1` the output was identical. `geq` with `st`/`ld` was **not** affected (0 difference). | Write `xfade` expressions **inline** (no `st`/`ld`), as in T15 and T17, or add `-filter_complex_threads 1`. |
| 2 | `xfade` fails: "First input link main timebase (1/12288) do not match…" | MP4 and lavfi sources have different timebases | Put `fps=24,settb=AVTB,setsar=1,format=yuv444p` on **both** inputs |
| 3 | Colour fringes on keyed or custom transitions | In `xfade` and `geq`, `X` and `Y` are *plane* coordinates, so chroma planes are half size in 4:2:0 | Run custom transitions and keys in `yuv444p` or `gbrp`, and convert to `yuv420p` at the end |
| 4 | Strong **magenta cast** after a screen, overlay or grainmerge blend | When `eq` (YUV-only) sat upstream, FFmpeg negotiated YUV for the blend, so it screened the U and V planes | Force `format=gbrp` immediately before **both** blend inputs |
| 5 | Garish, oversaturated shadows when darkening | `eq` brightness and gamma change luma only, and leave chroma as it was | Darken in RGB: `format=gbrpf32le,exposure=exposure=-1` or `colorchannelmixer` gains |
| 6 | Stair-stepping on slow push-ins | `zoompan` uses integer positions aligned to chroma: **55 of 95 frames** had no forward motion (or moved backward) during a 4% push at native resolution | Upscale 4x before `zoompan` (0 bad frames), or use Pillow/OpenCV float affine (perfectly smooth; T25) |
| 7 | "Echo" lags instead of trailing | `tmix` weights run **oldest → newest** (measured) | Use ascending weights, e.g. `'0.1 0.15 0.25 0.4 0.65 1'` |
| 8 | A key catches fur and soil | `huesaturation` "reds" also keeps browns (measured on the fur patch) | Use `colorhold` (keeps the key colour, greys everything else; measured) with `similarity` 0.08–0.15 |
| 9 | `zscale` error "no path between colorspaces" | The source has no colour tags | Put `setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv` first |
| 10 | Huge files and mushy YouTube grain | Grain is costly: CRF 16 with `-tune grain` gave **78–84 Mb/s** on the synthetic 1080p plate | Keep grain modest (σ 2.5–4.5). Make it slightly *larger* (blur σ 0.6–0.9) rather than stronger. Uploading in 4K is a common creator practice to get a higher YouTube bitrate [PRACT]. |
| 11 | Clicks when muting | A volume step on a non-zero waveform | Use sample-accurate ramps with `aeval` (T16) |
| 12 | Opacity "does nothing" or does too much | In `blend`, `normal` cross-fades top and bottom by opacity, while other modes give top + (mode − top) × opacity (both measured) | Know which input is *top* (the first input) |
| 13 | Grey "black" bars or titles | Range mismatches | lavfi `color=black` gives Y=16 (correct for TV range; measured). Convert full-range PNG overlays to TV range before compositing [INFERENCE]. |

## B4. The techniques (25)
Each entry gives **Look**, **Purpose**, **When**, **Recipe**, **Failure mode** and **Cheapness risk**.

**Running a recipe.** Save a multi-line filtergraph to a `.txt` file and run:

```
ffmpeg -i in.mov -filter_complex_script fx.txt -map "[out]" -map 0:a? -c:a copy ...
```

FFmpeg 6.1.1 accepts newlines in the script [TESTED].

---

### Base look (the "print"): use throughout

#### T1. Luma-weighted living grain [TESTED]
- **Look:** fine, moving, slightly clumpy grain. It is strongest in the midtones, almost absent in deep blacks, and light in highlights. It is luma-only, so there are no colour speckles.
- **Purpose:** makes the image feel photographed and physical, and **dithers banding** in dark skies. In my test of the full print chain, the grain hid the gradient stepping that was visible in the clean plate.
- **When:** the whole film at a low base level. Raise it in memory or aftermath passages. Keep it constant within a scene.
- **Recipe (FFmpeg):**

```
[0:v]format=yuv444p,split=3[base][g][m];
[g]lutyuv=y=128:u=128:v=128,noise=c0s=14:c0f=t,gblur=sigma=0.65:planes=1[grain];
[m]lutyuv=y='255*pow(clip(4*((val-16)/219)*(1-(val-16)/219),0,1),0.7)':u=128:v=128[mask];
[base]split[b1][b2];
[b2][grain]blend=c0_mode=grainmerge:c1_mode=normal:c2_mode=normal[grained];
[b1][grained][mask]maskedmerge=planes=1,format=yuv420p[out]
```

- **Measured strength:** grain σ at mid-grey (8-bit TV range): `c0s=10` → **3.1**, `c0s=14` → **4.5**, `c0s=20` → **6.5**.
  - The mask shapes it: with `c0s=28`, σ was 1.6 at Y=20, 9.1 at Y=126 and 2.7 at Y=225.
  - Frame-to-frame correlation was 0.00, so the grain is truly temporal.
  - **Range:** `c0s` 8–16 for a 1080p delivery, about 12–20 for a 4K upload.
- **numpy alternative [TESTED]:**

```python
def luma_grain(rgb_u8, rng, strength=4.0, softness=0.65):
    f = rgb_u8.astype(np.float32)
    y = (0.2126*f[...,0] + 0.7152*f[...,1] + 0.0722*f[...,2]) / 255.0
    w = np.clip(4*y*(1-y), 0, 1) ** 0.7                 # peak in mids
    n = rng.standard_normal(y.shape).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), softness)           # or a separable numpy blur
    n *= strength / (n.std() + 1e-6)
    return np.clip(f + (n*w)[..., None], 0, 255).astype(np.uint8)  # same offset on R,G,B
```

- **Failure modes:**
  - A looping grain *overlay* (a repeating pattern) or the `p` (pattern) flag.
  - Chroma grain, which blotches under compression.
  - Grain applied *before* scaling, which smears it. **Always apply grain last, at delivery resolution.**
  - Too much grain, which YouTube turns into crawling mush.
- **Cheapness risk:** Low.

#### T2. Halation on hard highlights [TESTED]
- **Look:** a thin, warm red-orange glow bleeds into the dark around specular highlights (the moon, eyeshine, sun through leaves, glints on water). The core of the highlight stays neutral.
- **Purpose:** photochemical realism. Light feels hot and dangerous against the dark.
- **When:** night scenes, backlit dust and eyeshine. Not on flat daylight.
- **Recipe, fast gamma version (about 20 fps at 1080p):**

```
[0:v]format=gbrp,split[base][h];
[h]format=yuv444p,lutyuv=y='clip((val-195)*255/40,0,255)':u=128:v=128,format=gbrp,
gblur=sigma=10,
colorchannelmixer=rr=1:rg=0:rb=0:gr=0:gg=0.32:gb=0:br=0:bg=0:bb=0.06,format=gbrp[glow];
[base][glow]blend=all_mode=screen:all_opacity=0.5,format=yuv420p[out]
```

- **Recipe, linear-light version** (a smoother and more physical falloff; about 4 fps at 1080p):

```
[0:v]setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv,
zscale=t=linear:npl=100,format=gbrpf32le,split[base][h];
[h]geq=r='max(0.2126*r(X,Y)+0.7152*g(X,Y)+0.0722*b(X,Y)-0.80,0)':g='max(0.2126*r(X,Y)+0.7152*g(X,Y)+0.0722*b(X,Y)-0.80,0)':b='max(0.2126*r(X,Y)+0.7152*g(X,Y)+0.0722*b(X,Y)-0.80,0)',
gblur=sigma=9,
colorchannelmixer=rr=1:rg=0:rb=0:gr=0:gg=0.30:gb=0:br=0:bg=0:bb=0.06[glow];
[base][glow]blend=all_mode=addition:all_opacity=0.6,
zscale=t=bt709:m=bt709:r=tv,format=yuv420p[out]
```

- **Ranges:** threshold 190–210 (8-bit) or 0.75–0.9 (linear); σ 6–14 px at 1080p; green gain 0.25–0.40; blue gain 0.03–0.08; opacity 0.3–0.6.
- **Failure modes:**
  - Too wide or too strong, which becomes generic bloom or the "dreamy" glow.
  - A threshold set so low that the whole sky glows.
  - Magenta, if the blend runs in YUV (trap 4).
- **Cheapness risk:** Low to Medium.

#### T3. Sub-pixel gate weave [TESTED]
- **Look:** the whole frame drifts by fractions of a pixel, more vertically than horizontally. You feel it more than see it.
- **Purpose:** the subliminal instability of a projected print, and quiet unease in locked-off shots.
- **When:** the whole film at low amplitude, or only in archival, memory or aftermath passages. Apply it *before* titles so text stays stable.
- **Recipe:**

```
perspective=x0='(0.20*sin(2*PI*in/23.3)+0.10*sin(2*PI*in/6.7+1.3))':y0='(0.30*sin(2*PI*in/19.1+0.7)+0.15*sin(2*PI*in/5.3+2.1))':x1='W+(0.20*sin(2*PI*in/23.3)+0.10*sin(2*PI*in/6.7+1.3))':y1='(0.30*sin(2*PI*in/19.1+0.7)+0.15*sin(2*PI*in/5.3+2.1))':x2='(0.20*sin(2*PI*in/23.3)+0.10*sin(2*PI*in/6.7+1.3))':y2='H+(0.30*sin(2*PI*in/19.1+0.7)+0.15*sin(2*PI*in/5.3+2.1))':x3='W+(0.20*sin(2*PI*in/23.3)+0.10*sin(2*PI*in/6.7+1.3))':y3='H+(0.30*sin(2*PI*in/19.1+0.7)+0.15*sin(2*PI*in/5.3+2.1))':interpolation=cubic:eval=frame
```

- **Measured:** in a test where the sine amplitudes summed to 0.34 px (x) and 0.53 px (y), peak-to-peak motion was **0.6 px horizontal and 1.0 px vertical**, with mean steps of 0.07 and 0.13 px per frame. The recipe above uses slightly smaller amplitudes (0.30 and 0.45 px). I found no border artifacts: edge columns and rows matched the interior.
- **Ranges per component:** x 0.1–0.3 px, y 0.2–0.5 px. Use 2–3 periods that don't share a common multiple.
- **numpy alternative:** offsets from smoothed noise, plus `Image.transform(..., Image.AFFINE, (1,0,-dx,0,1,-dy), resample=BICUBIC)` [TESTED].
- **Failure modes:**
  - Whole-pixel jitter (`crop` with `random`) reads as cheap camera shake.
  - A single sine reads as mechanical.
  - More than about 1.5 px makes viewers seasick.
- **Cheapness risk:** Low.

#### T4. Bone-and-slate split-tone (the cold grade that is not orange-and-teal) [TESTED]
- **Look:**
  - Highlights lean to warm ivory, like bone (low saturation).
  - Shadows lean to cold slate, a blue-grey.
  - Saturation drops 10–25%.
- **Purpose:** a cold, deathly, bone-and-ash palette that does not drift into the orange-and-teal cliché.
- **When:** the base grade. Push it further in carcass and aftermath scenes.
- **Recipe:**

```
format=gbrp,colorbalance=rs=-0.02:gs=0:bs=0.025:rh=0.045:gh=0.03:bh=-0.005:pl=1,eq=saturation=0.8
```

- **Ranges:**
  - Shadows: `bs` 0.01–0.04, `rs` −0.01 to −0.03.
  - Highlights: `rh` 0.02–0.05, `gh` 0.015–0.035, `bh` 0 to −0.02.
  - Saturation: 0.7–0.9.
- **Failure modes:**
  - Shadows that are too blue or green become teal, which is the cliché.
  - Highlights that are too yellow look sepia and "vintage".
  - Leaving out `pl=1` shifts brightness.
- **Cheapness risk:** Low.

#### T5. Silver-retention ("bleach-bypass") grade for the violent passages [TESTED]
- **Look:** desaturated, harder contrast, metallic highlights and dense blacks.
- **Purpose:** the switch to the harsh look tells the viewer "now it is real".
- **When:** the hunt and kill, and drought. Switch it on at a **scene boundary**, never mid-shot.
- **Recipe:**

```
[0:v]format=gbrp,split[c][g];
[g]hue=s=0,format=gbrp[gray];
[c][gray]blend=all_mode=overlay:all_opacity=0.4,format=yuv444p,eq=saturation=0.6:gamma=1.08,format=yuv420p[out]
```

- **Ranges:** opacity 0.3–0.6; saturation 0.5–0.7; gamma 1.0–1.12, to stop the midtones collapsing on dark footage.
- **Failure modes:** at 0.65 opacity my dark test plate crushed to green-black mud. It also amplifies noise and compression blocks in shadows. Overdone, it looks like a "gritty" preset.
- **Cheapness risk:** Medium.

#### T6. Monochrome "after" sequences with a colour-filter bias [TESTED]
- **Look:** black-and-white with a red-filter bias (darker skies, lighter reds) and a gentle S-curve.
- **Purpose:** aftermath, memory and finality. It drains the blood colour while keeping the event.
- **When:** carcasses, scavengers and flashbacks. Use it for whole sequences, not single shots.
- **Recipe:**

```
format=gbrp,colorchannelmixer=rr=0.62:rg=0.32:rb=0.06:gr=0.62:gg=0.32:gb=0.06:br=0.62:bg=0.32:bb=0.06,curves=master='0/0 0.25/0.21 0.75/0.80 1/1',format=yuv420p
```

- **Weights:** neutral ≈ 0.30/0.59/0.11; red filter ≈ 0.6/0.35/0.05; green filter (lighter foliage) ≈ 0.25/0.65/0.10. The `monochrome` filter is an alternative.
- **Failure modes:** a flat `hue=s=0` looks muddy, and toggling between B&W and colour feels like a filter switch.
- **Cheapness risk:** Low to Medium.

---

### Time

#### T7. Living freeze-frame [TESTED]
- **Look:** time stops on the decisive instant, but the grain and weave keep moving. An optional sub-pixel push of 1–2% (T25) can run underneath.
- **Purpose:** forced contemplation. Time stops for the prey.
- **When:** contact, the last look, the instant before a strike. Hold 1.5–3 s, once or twice per film.
- **Recipe:** hold the frame **before** T1 and T3 (here 48 extra frames at frame 60):

```
[0:v]loop=loop=48:size=1:start=60,setpts=N/FRAME_RATE/TB[held]; [held] ... T3 ... T1 ...
```

- **Measured:** 144 frames became 192. The held frames still differ frame to frame (mean absolute difference 1.5, against 1.9 while moving), so the image stays alive.
- **Choosing the frame:** pick the sharpest one, with the least motion blur. Let the ambience continue or drop to room tone.
- **Failure modes:**
  - Freezing a frame that has grain baked in gives a "paused video" look.
  - A blurred frame turns to mush.
  - Do not add a record-scratch, a whoosh or a white flash.
- **Cheapness risk:** Low.

#### T8. Frame echo / temporal ghosting [TESTED]
- **Look:** moving subjects leave short, soft trails while the static scene stays clean.
- **Purpose:** the trace of a life passing, a swarm read as a single organism, or "something leaving".
- **When:** **locked-off shots only**: bats at dusk, fish shoals, a final movement.
- **Recipe:**

```
[0:v]split[a][b];[b]tmix=frames=6:weights='0.1 0.15 0.25 0.4 0.65 1'[e];[a][e]blend=all_mode=normal:all_opacity=0.6
```

  - Weights run oldest → newest. The present frame keeps 60%.
- **Light trails (fireflies, bioluminescence):** `format=gbrp,lagfun=decay=0.95`.
  - Decay is applied per frame. I measured exactly 0.9× per frame at `decay=0.9`, a half-life of about 6.6 frames.
  - Range 0.93–0.97, which gives a half-life of about 0.4–1 s at 24 fps.
- **Failure modes:**
  - On handheld or panning shots the whole frame doubles and looks drunk.
  - Weights in descending order produce a lagging ghost.
  - `lagfun` in YUV shifts colours.
- **Cheapness risk:** Medium.

#### T9. Step-printing (no interpolation) [TESTED]
- **Look:** half-speed motion with each frame printed 2–3 times, giving a dreamlike stutter. A real-time "staccato" version is also possible.
- **Purpose:** dissociation and shock at the moment of death, without the smooth Twixtor cliché.
- **When:** the strike or fall, or final breaths, for 2–5 s.
- **Recipe:**
  - Half speed: `setpts=2*PTS,fps=24`. My test gave 72 frames for 3 s.
  - Staccato: `fps=8,fps=24`.
  - Optional smear: `tmix=frames=2:weights='0.5 1'`.
- **Failure modes:**
  - On low motion it reads as dropped frames.
  - Pans judder.
  - **Never use `minterpolate` for slow motion.** Its optical-flow warping and tearing is the artifact the user banned.
- **Cheapness risk:** Medium.

#### T10. Slit-scan time displacement [TESTED in numpy]
- **Look:** each row of the frame shows a slightly different moment, so moving subjects bend and stretch while the static background stays intact.
- **Purpose:** wrongness, as if time itself were melting.
- **When:** **once at most.** A snake's glide, a jellyfish, a decay time-lapse.
- **Recipe:** a ring buffer of the last N frames. Each output row takes a *fractional* delay and blends between neighbouring frames.

```python
profile = 0.5 - 0.5*np.cos(np.pi*np.linspace(0, 1, H))   # top = now, bottom = maxlag ago
delay = maxlag*profile; lo = np.floor(delay).astype(int); fr = (delay - lo)[:, None, None]
out = ring[(n - lo) % N, rows]*(1 - fr) + ring[(n - lo - 1) % N, rows]*fr
```

  - Use `maxlag` 6–24 frames. A radial profile around a point is the alternative.
- **Failure modes:**
  - Subtle versions look like rolling-shutter "jello", which reads as a camera defect.
  - Strong versions look like a music-video gimmick.
  - Integer delays tear into bands.
  - Camera pans bend the whole frame.
- **Cheapness risk:** **High.**

---

### Light and exposure

#### T11. Breathing exposure [TESTED]
- **Look:** a very slow rise and fall in gamma, ±2–4% over a period of 5–9 s.
- **Purpose:** life inside stillness. The frame itself seems to breathe.
- **When:** long holds on a sleeping or dying animal, a den, a nest.
- **Recipe:** `eq=gamma='1+0.04*sin(2*PI*t/7)':eval=frame`. This measured ±3.5 code values at mid-grey. Amplitude range 0.02–0.05.
- **Failure modes:**
  - Fast or deep breathing looks like auto-exposure hunting, or the pulsing-vignette cliché.
  - It can reveal banding; follow it with T1.
- **Cheapness risk:** Low to Medium.

#### T12. Motivated flicker: fire, lightning, light through the canopy [TESTED]
- **Look:** irregular brightness from a light source off screen.
- **Purpose:** a threat implied but not shown (a storm, a fire, movement in the foliage).
- **Recipe, smooth random flicker:** `eq=gamma='st(1,0.82*ld(1)+0.18*(random(0)-0.5)); 1+0.9*ld(1)':eval=frame`.
  - Measured lag-1 autocorrelation was 0.87, so it is smooth rather than white noise.
  - At 0.9 the standard deviation was ±8.8 code values. Use 0.3–0.5 for subtle flicker.
  - `st`/`ld` are safe here because `eq` evaluates once per frame.
- **Recipe, lightning:** `eq=brightness='0.22*exp(-12*(t-T0))*gte(t,T0)':gamma_b='1+0.25*exp(-12*(t-T0))*gte(t,T0)':eval=frame`.
  - In my test the average luma went 66 → 119 and decayed over about 5 frames.
  - Delay the thunder 0.5–3 s.
- **Safety:** keep flashes under 3 per second (WCAG 2.3.1 "Three Flashes or Below Threshold", https://www.w3.org/WAI/WCAG21/Understanding/three-flashes-or-below-threshold.html; not re-checked this session). You can screen a pass with `photosensitivity=frames=12:threshold=1` [TESTED syntax].
- **Failure modes:** sine-periodic flicker reads as an electrical strobe. Flicker is also a seizure risk.
- **Cheapness risk:** Medium.

#### T13. A passing shadow: cloud or wing [TESTED in numpy]
- **Look:** a large, very soft darkening sweeps across the ground.
- **Purpose:** foreboding. Something passes overhead (a raptor, or weather turning).
- **Recipe:**
  - Build a low-frequency noise field (I used a 4×12 grid upsampled to 3× the frame width).
  - Threshold it with a smoothstep and use it as a gain of at most 0.3 (about −0.5 stop).
  - Apply it **in linear light**, to the **ground only**, through a feathered mask.
  - Drift it 2–8 px per frame.
- **Failure modes:** my first test used small blobs and looked like camouflage or a dirty lens. Shadows on the *sky* are physically wrong. The drift direction must match any visible wind.
- **Cheapness risk:** Medium to High.

#### T14. Eyeshine isolation: "only the eyes remain" [TESTED]
- **Look:** the frame drops about 1 stop while the brightest points (eyeshine, wet glints) stay.
- **Purpose:** the predator has noticed you. The effect is grounded in real biology (the reflective eye layer).
- **Recipe:**

```
[0:v]format=gbrpf32le,split=3[a][b][m];
[b]exposure=exposure=-1.0[dark];
[m]format=yuv444p,lutyuv=y='clip((val-185)*255/35,0,255)':u=128:v=128,gblur=sigma=2.5,format=gbrpf32le[k];
[dark][a][k]maskedmerge,format=yuv420p[out]
```

- **Ranges:** darken by −0.7 to −1.5 EV; key threshold 175–200; blur σ 1.5–3.
- **Failure modes:**
  - Darkening only the luma in YUV made the shadows garish (trap 5).
  - The key can catch the moon or sky.
  - It looks fake if the eyes were not already bright in the footage.
- **Cheapness risk:** Low.

---

### Transitions and structure

#### T15. Shadow-first dissolve ("darkness swallows") and highlight-first rise [TESTED]
- **Look:**
  - **Out:** the outgoing shot's darkest areas go to black first, then the mids. The last highlights, such as eyes or the moon, linger and then vanish.
  - **In:** the next shot rises from black, highlights first.
- **Purpose:** night or death taking the world. It replaces the plain crossfade and fade-to-black, and it pairs well with T14.
- **When:** chapter ends, dusk, after a death.
- **Recipe:** in `xfade`, `P` runs 1 → 0 (measured). Prepare both inputs with `fps=24,settb=AVTB,setsar=1,format=yuv444p`, then:

```
# out: shot A sinks into black (B = color=c=black ...)
xfade=transition=custom:duration=2:offset=OFF:expr='A+(B-A)*clip(((1-P)*1.25-0.125-(a0(X,Y)-16)/219)/0.25+0.5,0,1)'
# in: shot B rises out of black (A = black)
xfade=transition=custom:duration=2:offset=OFF:expr='A+(B-A)*clip(((b0(X,Y)-16)/219-(1.125-(1-P)*1.25))/0.25+0.5,0,1)'
```

  - The edge softness is 0.25; the useful range is 0.15–0.35. Duration 1.5–3 s.
  - Render these as short separate segments. They cost about 2 s per second of output at 960x540.
- **Failure modes:**
  - `st`/`ld` caused the streak corruption in my first attempt (trap 1).
  - Timebase errors (trap 2).
  - Running in 4:2:0 shifts the chroma (trap 3).
  - Under 0.8 s it looks like a glitch.
- **Cheapness risk:** Low.

#### T16. Hard cut to black plus a silence drop [TESTED audio]
- **Look and sound:** a cut to pure black with all sound removed, apart from optional faint room tone, for 1.5–4 s. Return on one small sound *before* the picture comes back.
- **Purpose:** the film refuses to show the event. Absence does the work.
- **When:** the kill or the death, at most 2–3 times per film.
- **Recipe:**
  - Picture: concatenate a `color=c=black:s=1920x1080:r=24:d=2.5` segment.
  - Sound: a 30 ms duck to silence at T1 and a 400 ms return at T2:

```
aeval=exprs='val(ch)*(1-clip((t-T1)/0.03,0,1)+clip((t-T2)/0.4,0,1))':c=same
```

  - Measured: −21 dBFS → digital silence within 30 ms, with no step.
  - Room-tone bed: `anoisesrc=color=brown:amplitude=0.003:sample_rate=48000:d=3,lowpass=f=500`. This measured −65 dBFS RMS.
- **Failure modes:**
  - More than about 5 s of digital silence makes viewers think the video broke (a retention risk).
  - Abrupt volume steps click.
  - Overuse makes it predictable.
- **Cheapness risk:** Low.

#### T17. Feathered iris-in, off-centre [TESTED]
- **Look:** a soft circular opening from black, centred on the subject (an eye, a burrow).
- **Purpose:** peering, being watched, voyeurism.
- **Recipe** (centre at 0.66W, 0.74H; feather 0.12 of the diagonal; cosine ease; written inline for thread safety):

```
xfade=transition=custom:duration=3:offset=OFF:expr='A+(B-A)*(0.5-0.5*cos(PI*clip(((1-P)*1.15-hypot(X-0.66*W,Y-0.74*H)/hypot(W,H))/0.12,0,1)))'
```

- **Failure modes:** a hard-edged, centred iris looks like a silent film or a cartoon. An iris-*out* at the end reads as comedy.
- **Cheapness risk:** Medium to High.

#### T18. An aspect-ratio shift as a story event [TESTED]
- **Look:** for example, the film runs at 2.39:1 (bars of 138 px at 1080p), and at the climax the bars ease away over 1.5 s.
- **Purpose:** the frame itself reacts, opening up or closing in.
- **Precedents [GENERAL]:** *Mommy* (Dolan) opens its 1:1 frame; *The Dark Knight* switches to IMAX ratios; *The Grand Budapest Hotel* gives each era its own ratio.
- **Recipe:**

```
[0:v]setsar=1[v];
color=c=black:s=1920x138:r=24[bar];
[bar]split[bt][bb];
[v][bt]overlay=x=0:y='-138*(0.5-0.5*cos(PI*clip((t-2.0)/1.5,0,1)))':eval=frame:shortest=1[v1];
[v1][bb]overlay=x=0:y='H-138+138*(0.5-0.5*cos(PI*clip((t-2.0)/1.5,0,1)))':eval=frame:shortest=1,format=yuv420p[out]
```

  - Swap the sign of the motion to close in instead. The bars measured as true black (Y=16).
- **Failure modes:**
  - Permanent fake letterbox with "cinematic" text is exactly the cliché in §B1.
  - Bouncy or overshooting bars.
  - Lower thirds that collide with the bars.
  - Using it more than once.
- **Cheapness risk:** Low if it happens once and is motivated; Medium otherwise.

#### T19. Shape and motion match cuts that carry meaning [TESTED math]
- **Look:** a shape (eye, moon, ripple, a ring of vultures) lands exactly where the previous shot's shape was.
- **Purpose:** rhyme carries the meaning: life → death, predator → prey, the cycle.
- **When:** 2–4 times, at turning points.
- **Recipe:**
  - Measure the centroid and equivalent radius of the key shape in both frames (threshold, or a hand-drawn mask).
  - Warp the incoming shot so its shape sits on the outgoing one, then ease back to an untouched frame over 12–24 frames.
  - Scale ≤ 1.15. Never expose the frame edges.

```python
s = scale**(1-p); tx = dst[0] + (src[0]-dst[0])*p; ty = dst[1] + (src[1]-dst[1])*p
img.transform(size, Image.AFFINE, (1/s, 0, src[0]-tx/s, 0, 1/s, src[1]-ty/s), resample=Image.BICUBIC)
```

  - Test: at p=0 the shape landed exactly on the target (600, 200; r 50.5); at p=1 the frame was untouched.
- **Failure modes:**
  - "Lazy match cuts", which Fstoppers lists as a gimmick: shapes matched for their own sake.
  - Resampling softness.
  - Black edges.
- **Cheapness risk:** Medium.

---

### The documentary layer (Visual Venture's DNA)

#### T20. Lowercase serif chapter cards [TESTED]
- **Look:** small lowercase serif text in bone white (#E6E1D6), with an italic second line at 70% opacity and lots of empty black. It fades in over 1.2 s, holds about 3 s and fades out over 1.8 s. Nothing moves.
- **Purpose:** consistent with VV's lowercase captions; quiet authority; a pause for breath between chapters.
- **Recipe:**

```
drawtext=fontfile=SERIF.ttf:text='chapter two':fontcolor=0xE6E1D6:fontsize=h*0.034:x=(w-text_w)/2:y=(h-text_h)/2-h*0.012:alpha='if(lt(t,0.6),0,if(lt(t,1.8),(t-0.6)/1.2,if(lt(t,4.6),1,if(lt(t,6.4),(6.4-t)/1.8,0))))'
```

  - Use font size 0.03–0.04×h.
  - Free (SIL Open Font License) serifs such as EB Garamond, Cormorant Garamond or Libre Caslon [GENERAL]. I tested with Liberation Serif.
  - Use `textfile=` to avoid escaping problems.
- **Failure modes:**
  - Typewriter pops, glitch reveals, or "trailer" tracking-in.
  - Hairline weights that shimmer after compression.
  - Pure #FFF on pure black.
  - Text too small for phones.
- **Cheapness risk:** Low.

#### T21. Specimen-label lower thirds [TESTED]
- **Look:** a thin vertical rule, then three lines, all stable and small:
  - the common name ("spotted hyena");
  - the Latin binomial in italics (*Crocuta crocuta*: genus capitalised, species lowercase);
  - a catalogue line ("No. 0417 · Serengeti · dry season").
- **Purpose:** clinical detachment is creepier than emotion. This is VV's "evidence card" translated into biology.
- **Recipe:** one `drawbox` rule (2 px, at 55% opacity) plus three `drawtext` layers in sizes 40/32/22 px at 1080p. Each uses an `alpha` fade expression (0.5–1 s).
- **Failure modes:**
  - A label on every animal makes it a textbook.
  - Wrong taxonomy; check names against a taxonomic authority.
  - Boxes, drop shadows or animated labels.
  - On busy backgrounds, use a soft gradient behind the text, not a box.
- **Cheapness risk:** Low.

#### T22. Evidence inserts: study excerpts, field notes, maps [TESTED sweep / INFERENCE layout]
- **Look:** a clean scan of a **real, cited** sentence from a study, with a soft marker highlight sweeping across it. Alternatively, a plain map with a single route line, or your own handwriting.
- **Purpose:** credibility. This is VV's "animated websites, article highlights" adapted to nature.
- **Recipe:**
  - Render two stills in Pillow, one plain and one highlighted, at 2× and then downscale.
  - Run `xfade=transition=wiperight:duration=0.8` between them. Tested: it reveals the highlight left to right.
  - Hold the insert 3–6 s with no camera move.
  - My test text was a **placeholder**. Never put an invented quote on screen.
- **Failure modes:**
  - "Old paper" with coffee stains and burnt edges looks like a treasure map.
  - Handwriting *fonts*.
  - Inserts everywhere turn it into a Vox clone.
  - Text that can't be read on a phone.
  - An excerpt with no citation.
- **Cheapness risk:** **High** if faux-aged; Medium if clean.

---

### Use sparingly or not at all

#### T23. Hold one colour (keep a single red) [TESTED]
- **Recipe:** `colorhold=color=0xAA1614:similarity=0.12:blend=0.06`. This kept the red berries and turned the brown fur fully grey.
  - With `huesaturation=saturation=-1:colors=y+g+c+b+m:strength=3` the fur leaked colour.
- **Use it for:** a non-gore red, such as a single berry, a bird or a leaf.
- **Failure modes:**
  - It is a famous cliché (the *Sin City* or "girl in the red coat" homage).
  - **Emphasising blood risks age restriction** (file 01).
  - Keys flicker on noisy footage.
- **Cheapness risk:** **High.**

#### T24. Heat shimmer for drought [TESTED]
- **Recipe:**

```
[0:v]split=3[v][xm0][ym0];
[xm0]geq=lum='128+3*sin(2*PI*(Y/37+T*0.9))*(Y/H)':cb=128:cr=128[xm];
[ym0]geq=lum='128+2*sin(2*PI*(X/53+Y/41+T*0.6))*(Y/H)':cb=128:cr=128[ym];
[v][xm][ym]displace=edge=smear,format=yuv420p[out]
```

  - The `(Y/H)` factor confines the shimmer to the lower frame. Amplitude 1–3 px.
- **Failure modes:** a whole-frame wobble is the dream or flashback cliché.
- **Cheapness risk:** Medium to High.

#### T25. Imperceptible drift instead of the Ken Burns punch-in [TESTED]
- **Look:** a 1–4% scale change over 8–15 s with an eased start and end, slow enough that it is felt rather than noticed.
- **Recipe:** Pillow `Image.transform(..., Image.AFFINE, (1/z,0,cx-cx/z,0,1/z,cy-cy/z), resample=BICUBIC)` with a smoothstep-eased `z`. This was perfectly smooth in my test. Alternatively, `scale=7680:-1:flags=lanczos,zoompan=...` (trap 6).
- **Failure modes:** `zoompan` at native resolution stair-steps. Fast zooms are the punch-in cliché.
- **Cheapness risk:** Low.

## B5. Ranking and cheapness risk

| Rank | Technique | Cheapness risk | Notes |
|---|---|---|---|
| 1 | T1 living grain | Low | Base layer; fixes banding |
| 2 | T4 bone-and-slate | Low | Base grade; avoids orange-and-teal |
| 3 | T15 shadow-first dissolve / rise | Low | Signature transition |
| 4 | T16 black plus silence | Low | Replaces gore |
| 5 | T7 living freeze | Low | 1–2 per film |
| 6 | T14 eyeshine isolation | Low | Night motif |
| 7 | T2 halation | Low–Med | Highlights only |
| 8 | T21 specimen labels | Low | VV evidence DNA |
| 9 | T20 lowercase serif cards | Low | VV caption DNA |
| 10 | T19 meaningful match cuts | Med | 2–4 per film |
| 11 | T18 aspect-ratio shift | Low (once) | Climax only |
| 12 | T5 silver retention | Med | Violent passages only |
| — | T3, T11, T9, T25, T6, T12, T8 | Low–Med | Supporting cast |
| — | T13, T17, T22, T24 | Med–High | Only with a strong reason |
| — | T10 slit-scan, T23 colour hold | High | At most once, if at all |

## B6. Pipeline order and delivery [TESTED where marked]

**Order of operations**
1. **Conform** at the native frame rate. Don't convert 25↔24↔30.
2. **Repair** any source banding: `deband=1thr=0.02:2thr=0.02:3thr=0.02:range=16:blur=1` or `gradfun`.
3. **Grade:**
   - Primary corrections in RGB or float.
   - Then the sequence look: T4, T5 or T6.
4. **Optical effects:** T2, T14.
5. **Time effects:** T7, T8, T9, T10. Do these *before* grain and weave.
6. **Reframing:** T25, T18.
7. **Transitions:** T15, T17, T16.
8. **Weave:** T3.
9. **Text:** T20, T21, T22. Place text after the weave so it stays stable.
10. **Grain** last, at delivery resolution: T1.

**Default print chain (grade + halation + weave + grain), one script [TESTED]**
- It runs at about 5 fps at 1080p including the x264 encode.
- Note the explicit `format=gbrp` lines, which prevent trap 4.

```
[0:v]format=gbrp,
colorbalance=rs=-0.02:bs=0.025:rh=0.045:gh=0.03:bh=-0.005:pl=1,
eq=saturation=0.82,format=gbrp,
split[base][h];
[h]format=yuv444p,lutyuv=y='clip((val-195)*255/40,0,255)':u=128:v=128,format=gbrp,gblur=sigma=9,
colorchannelmixer=rr=1:rg=0:rb=0:gr=0:gg=0.32:gb=0:br=0:bg=0:bb=0.06,format=gbrp[glow];
[base][glow]blend=all_mode=screen:all_opacity=0.4,
perspective=x0='(0.20*sin(2*PI*in/23.3)+0.10*sin(2*PI*in/6.7+1.3))':y0='(0.30*sin(2*PI*in/19.1+0.7)+0.15*sin(2*PI*in/5.3+2.1))':x1='W+(0.20*sin(2*PI*in/23.3)+0.10*sin(2*PI*in/6.7+1.3))':y1='(0.30*sin(2*PI*in/19.1+0.7)+0.15*sin(2*PI*in/5.3+2.1))':x2='(0.20*sin(2*PI*in/23.3)+0.10*sin(2*PI*in/6.7+1.3))':y2='H+(0.30*sin(2*PI*in/19.1+0.7)+0.15*sin(2*PI*in/5.3+2.1))':x3='W+(0.20*sin(2*PI*in/23.3)+0.10*sin(2*PI*in/6.7+1.3))':y3='H+(0.30*sin(2*PI*in/19.1+0.7)+0.15*sin(2*PI*in/5.3+2.1))':interpolation=cubic:eval=frame,
format=yuv444p,split=3[b0][g][m];
[g]lutyuv=y=128:u=128:v=128,noise=c0s=13:c0f=t,gblur=sigma=0.65:planes=1[grain];
[m]lutyuv=y='255*pow(clip(4*((val-16)/219)*(1-(val-16)/219),0,1),0.7)':u=128:v=128[mask];
[b0]split[b1][b2];
[b2][grain]blend=c0_mode=grainmerge:c1_mode=normal:c2_mode=normal[grained];
[b1][grained][mask]maskedmerge=planes=1,format=yuv420p[out]
```

**Intermediates and delivery**
- **Between passes:** use lossless or near-lossless intermediates, such as FFV1 or ProRes 422 HQ (`prores_ks -profile:v 3`). Pipe `rgb48le` into numpy for steps that need 16-bit precision.
- **Final encode:**

```
-c:v libx264 -preset slow -crf 15-18 -tune grain -pix_fmt yuv420p
-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv
-c:a aac -b:a 320k -movflags +faststart
```

- **Loudness:** keep dynamics. Check with `ebur128`, and stay quieter than the platform's normalisation target rather than limiting hard [PRACT].
- **Accessibility:** screen any lightning or flicker passages (T12).

## B7. Open items
1. **The reference video** (§A7). Paste its title and description here, or allow `youtube.com`.
2. **Visual Venture's palette, typography, transitions and music credits** are unverified. Log 2–3 episodes using §A8 and file 02 §4.6.
3. **The [UNSOURCED] clichés in §B1.** Another search session could back them with editor-forum sources; Reddit needs a different access route.
4. **Every [TESTED] number comes from synthetic plates.** Re-tune thresholds (T2, T14, T15) on the real footage, because its blacks and highlights will sit at different levels.

---

## Sources

**Visual Venture**
- TheTVDB, the series page and episode pages: https://thetvdb.com/series/visual-venture · https://thetvdb.com/series/visual-venture/allseasons/official · https://thetvdb.com/series/visual-venture/seasons/official/2024 · https://thetvdb.com/series/visual-venture/episodes/11068896 · https://thetvdb.com/series/visual-venture/episodes/10855474 · https://www.thetvdb.com/series/visual-venture/episodes/10590851 · https://www.thetvdb.com/series/visual-venture/episodes/10590852 · https://thetvdb.com/series/visual-venture/episodes/10590856
- YouTube Wiki (fan wiki): https://youtube.fandom.com/wiki/Visual_Venture
- TV Tropes: https://tvtropes.org/pmwiki/pmwiki.php/WebVideo/VisualVenture
- ShoutoutLA interview "Meet Visual Venture": https://shoutoutla.com/meet-visual-venture/
- Job posts: https://www.careers-page.com/visualventure/job/Y63W5W95 · https://www.onlinejobs.ph/jobseekers/job/Video-Editor-Motion-Graphic-Designer-16M-Subscribers-on-YouTube-1613022 · https://ytjobs.co/job/2870
- Stats: https://vidiq.com/youtube-stats/channel/UCt3JiNkefsfbA2N4SgEkoiQ/ · https://www.speakrj.com/audit/report/UCt3JiNkefsfbA2N4SgEkoiQ/youtube · https://yt.careers/youtube_channels/819 · https://sponsorradar.com/channels/visualventure · https://creatordb.app/creatorstats/visualventure/ · https://village.ai/company/visualventure
- Podcast feed: https://open.spotify.com/show/0tGzjQKupsPu0rMg8sVUcC
- Third-party style tutorial: https://www.youtube.com/watch?v=Nz4iNDxxTvU
- Channel: https://www.youtube.com/@VisualVenture (not reachable from this session)

**Overused effects**
- Fstoppers: https://fstoppers.com/originals/9-video-gimmicks-avoid-2020-445421 · https://fstoppers.com/video-editing/please-dont-use-black-bars-videos-anymore-239593 · https://fstoppers.com/vfx/art-creating-captivating-travel-films-210692 · https://fstoppers.com/lighting/how-balance-color-tones-blue-and-orange-look-587391
- PremiumBeat: https://www.premiumbeat.com/blog/png-overlays-youtube-uploads/
- On Screen: https://onscreenblog.substack.com/p/the-death-of-widescreen
- PC Gamer: https://www.pcgamer.com/chromatic-aberration-is-the-actual-worst · https://www.pcgamer.com/six-terrible-graphical-effects-that-need-to-stop
- NeoGAF: https://www.neogaf.com/threads/why-do-games-keep-using-chromatic-aberration-and-vignetting.1266534/page-2
- Orange and teal: https://priceonomics.com/?p=8293 · https://avclub.com/here-s-how-filmmakers-use-color-to-manipulate-audiences-1798285421 · https://www.lafilm.edu/?p=32474 · https://www.digitalcameraworld.com/uk/photography/video-editing/has-color-grading-gone-too-far-this-youtube-video-hits-on-a-subject-ive-pondered-for-years · https://petapixel.com/2017/02/23/orange-teal-look-popular-hollywood/
- CapCut and TikTok edits: https://www.capcut.com/help/latest-capcut-editing-trends · https://www.qoo10.co.id/en/tech/97674/capcuts-ai-push-makes-fast-edits-look-cinematic-but-the-results-can-feel-repetitive/ · https://www.cornellsun.com/article/2026/08/hater-friday-stop-making-tiktok-edits
- Transitions: https://www.soundstripe.com/blogs/4-ways-to-avoid-overused-youtube-transitions · https://descript.com/blog/article/youtube-transitions-that-will-level-up-your-video · https://artlist.io/blog/essential-video-transitions-youtubers-need-to-start-using/ · https://motionarray.com/learn/premiere-pro/sam-kolder-transition-premiere-pro/ · https://4kshooters.net/2018/06/14/download-these-dope-sam-kolder-style-free-premiere-pro-transitions
- Videomaker: https://www.videomaker.com/article/c1/15667-overused-conventions/ · https://www.videomaker.com/videonews/2013/12/10-video-editing-habits-to-give-up/ · https://www.videomaker.com/article/c15/8736-take-5-five-video-no-nos/
- Faceless-documentary tutorials (Recapio digests): https://recapio.com/digest/how-to-edit-documentary-video-like-sunnyv2-in-after-effects-tutorial-hindi-english-by-harshvardhan-v · https://recapio.com/digest/how-to-make-documentary-editing-style-after-effects-tutorial-by-bart-vfx · https://recapio.com/digest/documentary-style-editing-breakdown-magnatesmedia-how-to-edit-documentary-in-after-effects-by-pradee · https://recapio.com/digest/how-to-edit-3d-documentaries-like-magnatesmedia-in-after-effects-by-bethecut-studio

**Technical**
- FFmpeg 6.1.1 built-in filter help (`ffmpeg -h filter=xfade|tmix|lagfun|noise|blend|maskedmerge|perspective|eq|colorhold|huesaturation|colorbalance|deband|photosensitivity|exposure`), read locally because ffmpeg.org was blocked.
- WCAG 2.1 SC 2.3.1, Three Flashes or Below Threshold: https://www.w3.org/WAI/WCAG21/Understanding/three-flashes-or-below-threshold.html (not re-checked this session)
- Companion research: `01-titles-thumbnails.md`, `02-life-and-death-storytelling.md` (this folder)
