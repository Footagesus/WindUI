# THE BLOXD.IO SITUATION: shot list (v1, for approval)

Drama documentary, about 6 minutes, 1920x1080 at 30 fps. Every scene is a true 3D scene,
built with Remotion and React Three Fiber. There are no flat 2D shots.
The script is in `narration.json`. Sources for every fact are in `research/bloxd/01-bloxd-research.md`.

## The system that applies to every shot

**Four depth planes, in every scene**

| Plane | Z | What is on it | Motion |
|---|---|---|---|
| Far background | -800 | Dark grunge or paper canvas, a halftone dot grid, warm or cyan atmospheric bokeh | Slow continuous drift; never static |
| Mid background | -400 | Blurred editorial props: torn clippings of our captured pages, maths worksheets, redacted documents, source-code panels, glowing UI grids | Natural parallax (about 0.5x the hero's), slow float and rotation |
| Hero | 0 | Framed media cards with thickness (polaroid, torn print, 3D browser window, 3D laptop), cutouts with an animated paper/ink border, halftone shading and rim light | Spring physics; enters with directional momentum (fly-in on Z, whip, paper unfold) |
| Foreground | +250 | Out-of-focus dust bokeh, light leaks passing the lens | Drifts across the lens; adds real depth of field |

**Light**
- A warm key light from the top left casts soft shadows (shadow-mapped) from every hero and mid element onto the layer behind it.
- A soft drop-shadow layer adds a second, wider shadow (a multi-layer shadow).
- A cool rim light from behind outlines the edges of cards and cutouts.

**Camera**
- A single virtual camera moves through each scene. Elements are never animated in isolation.
- Moves are dolly push-ins, lateral tracks, orbits and whip-pans between depth planes.
- Easing is either spring() or cubic-bezier(0.16, 1, 0.3, 1). Nothing is linear.
- Handheld sway runs at all times: low-frequency noise on rotation X/Y of about 0.3 degrees, so no frame is ever still.

**Transitions**
- Scenes join with whip-pans that carry the camera's momentum.
- Directional motion blur and chromatic aberration scale with the camera's speed.
- A one- or two-frame light flash marks a hit.

**Post-processing**
- Depth of field follows the focal point of each beat.
- Subtle bloom, 35 mm film grain and a deep vignette.
- Grade: warm highlights, teal-black shadows, slightly crushed blacks.

**Typography**
- Headlines in Anton or Bebas Neue, as condensed heavy caps with a paper or ink texture.
- Documents in a typewriter face (Special Elite).
- Code panels in a mono face.
- Handwriting in Permanent Marker.
- No Inter or Arial anywhere.

**Editorial tools**
- Highlighter sweeps (yellow multiply, red for danger) and hand-drawn ink circles.
- Red string connecting pins, rolling-digit counters, and ink stamps ("BANNED").

**Sound**
- Narration: a calm young male voice, cloned only from our own synthetic reference.
- Music: the user's diedlonely tracks.
- Effects (all synthesised): whoosh on every whip, paper flap on drops, typing and mouse clicks on screens, pin taps, pops on counters, a thump on stamps.

## Scenes

The time column is approximate until the narration is recorded.

| # | Time | Lines (narration.json) | Far (-800) | Mid (-400) | Hero (0) | FG (+250) | Camera | Focal point |
|---|---|---|---|---|---|---|---|---|
| S01 | 0:00 | o1: "This website is called math dot wales..." | Dark plaster wall with a halftone grid, warm desk-lamp bokeh | Blurred maths worksheets and graph paper floating at angles | 3D laptop on a desk slab: lit aluminium, keys, glossy bezel. The browser types `math.wales`, the cursor clicks and Bloxd loads | Dust in the lamp beam, warm light leak | Low 3/4 view, then a spring dolly push-in with sway. A snap zoom on the address bar at "It isn't about maths". On "Click it", a push through the screen until the LCD subpixels fill the frame, then a whip into S02 | Laptop screen; the focus pulls to the address bar |
| S02 | 0:12 | o2: "...thirty-nine different web addresses..." | Halftone grid with faint cyan UI-grid glow | Blurred source-code panels (the domain list as code) | About 39 paper tags with domain names in typewriter type, hung along a Z tunnel. A rolling "39" counter card waits at the end | Dust, chromatic aberration at speed | Fly-through: the camera dollies forward down the tunnel with exponential speed ramps. Each named domain gets a brake and a push, then it whips on | The tag being named; racks to the counter |
| S03 | 0:27 | o3: "It started as a handful of student games..." | Dark corkboard grunge | Pinned, blurred newspaper-style clippings of our page captures | Evidence wall: hanging polaroids (game-jam page, 15M players card, ban thumbnails, copyright-strike thumbnail, $11.99 HyperRank). Red strings link them | Dust, light leak sweep | Lateral track along the wall, with a spring push-in to each polaroid as it is named. Polaroids swing on their strings. A pull-back at "how did a few student games end up here?" | Each polaroid in turn |
| S04 | 0:47 | (title, under music) | Halftone and torn paper | Floating strips of the bloxd.io homepage, blurred | THE BLOXD.IO SITUATION as a thick 3D type slab with ink texture, rim lit | Light leak, dust | Spring push-in with a slight orbit. A flash on the hit, then a whip into chapter 1 | Title |
| S05 | 0:52 | c1a: "January twenty twenty-one..." | Paper wall | Blurred "lockdown" clippings and a calendar page | 3D browser window with the itch.io jam page. A highlighter on "Games Innovation Challenge 2021" and "18 Entries". A £5,000 rolling counter card flies in | Dust | Dolly in on the browser, then lateral tracks to the highlights. The counter enters on a Z fly-in | Highlight in turn |
| S06 | 1:10 | c1b: "three of them look very familiar..." | Paper wall | Blurred itch thumbnails | Three game cards (Bloxd Hop, DoodleCube, Evil Tower) unfold out of the jam page as physical prints. Podium cards for 2nd and 3rd place slide in behind | Dust | An orbit around the three cards as each is named, then a rack to the podium | Card being named |
| S07 | 1:25 | c1c: "M C Arth was Arthur Baker..." | Dark grunge | Blurred GitHub code panels | Browser cards: the Google for Publishers quote (yellow highlighter sweep) and the noa README ("bloxd.io ... by Arthur", red ink circle). No photo of any real person | Dust | A push-in to the quote, then a whip-pan to the README with a spring settle | Quote, then README line |
| S08 | 1:45 | c2a: "What happened next..." | Halftone grid | Blurred growth charts | CrazyGames page in a 3D browser. Rolling counters: 8,294,984 ratings and 7M likes. A ".IO GAMES #1" ribbon card | Dust, CA on whips | A whip in, then a dolly up the page and a push to each counter | Counters |
| S09 | 2:00 | c2b: "a company was registered in London..." | Paper | Redacted-document props | Companies House page (BLOXD LTD, incorporated 2023) in a browser. A job-ad quote card stamped "COMPANY CLAIM" (15M monthly players). Discord card with a 163,565 counter. Google Play card | Dust | Lateral track across the cards with a push on each | Card in turn |
| S10 | 2:20 | c2c: "where it gets played..." | Chalkboard-dark grunge | Blurred maths worksheets | Domain strips pinned to the wall (math.cymru, classcraft.space, unblockedbloxd.com). The VIVERSE "40+ unblocked game domains" quote, highlighted. The bloxd.io under-13 consent dialog as a 3D card | Dust | An orbit across the strips, a push to the quote, then a push to "Ask an adult" | Quote, then consent |
| S11 | 2:45 | c3a: "THE RULES" | Dark grunge | Redacted rulebook pages | Chapter slab "THE RULES", then a typewriter document card with the userscript quote and a red highlighter | Dust | Spring push-in, then a dolly down the document | Quote |
| S12 | 3:05 | c3b: "permanently banned..." | Dark corkboard | Blurred ban dialogs | Ban thumbnails as polaroids. A red "BANNED" ink stamp slams on with camera shake | Dust | Track, with a shake on each stamp | Polaroids |
| S13 | 3:15 | c3c: "copyright strike..." | Dark grunge | Blurred YouTube UI grid | Badar's thumbnail polaroid, the YouTube search page in a browser, and a quote card from his own description | Dust | A push in, then a whip to the quote, then a pull-back on "who holds the power" | Quote |
| S14 | 3:40 | c4a: "Super Rank..." | Warm paper | Blurred price tags | Super Rank card at $3.99, with a "purely cosmetic" quote stamp | Dust | Dolly with a slow orbit | Price |
| S15 | 3:50 | c4b: "HyperRank. Eleven ninety-nine..." | Halftone, deep blue | Blurred perk icons | HyperRank store page in a 3D browser. A red highlighter on "$11.99/month recurring". Perk cards fly out in Z with rolling digits (homes 3→7, protectors 8→16, 90 days, plots 5→12, map vote x2). A 3x price slab. A callback to the under-13 dialog | Light leak, dust | A whip in, a hard push to the price, then a fly-through of the perk cards and a whip to the dialog | Price, then perks |
| S16 | 4:25 | c4c: "The reaction was instant..." | Dark corkboard | Blurred comment-like cards | Backlash thumbnails (pay to win, Is Bloxd actually bad?) as polaroids, joined by red string to the HyperRank card | Dust | Lateral track, then a pull-back to reveal the web | Thumbnail in turn |
| S17 | 4:45 | c5a: "turning into a platform..." | Halftone | Blurred game tiles | Google Play page in a browser with a highlighter on "New games ... every day". A creator-cape card | Dust | A dolly with an orbit | Highlight |
| S18 | 5:00 | c5b: "Ninety Nine Nights..." | Dark forest-green grunge | Blurred game tiles | Card for the "99 Nights: Forest Escape (bloxd.io)" page. A typographic card: "Roblox original: 14.2M players at its peak" | Dust | A push in, then a whip | Card |
| S19 | 5:15 | end: "Five years ago..." | Dark plaster with lamp bokeh (callback to S01) | Worksheets | The camera pulls back out of the subpixels to reveal the laptop showing math.wales, with the evidence wall softly behind | Dust | A reverse of the S01 push-in, ending on a slow drift and a fade with grain | Laptop |

## How it gets made

1. Record the narration with an ASR check on every line, then derive scene timings.
2. Build the modular 3D components:
   - Stage (lights, shadows, post);
   - CameraRig (keys, spring and bezier easing, sway, whip blur);
   - Backdrop, MidProps and Particles;
   - Card, Polaroid with string, RedString;
   - Browser3D with highlighter, ink circle and cursor;
   - Laptop with an LCD pixel shader;
   - Counter with rolling digits, TitleSlab, Stamp and Cutout.
3. Render single test stills of key beats, check depth, shadows and lighting, and fix them.
4. Only after you approve: render scene by scene, check each, then the music and SFX mix and the final export.
