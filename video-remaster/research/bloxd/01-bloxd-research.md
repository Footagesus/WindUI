# Bloxd (bloxd.io): research for a drama documentary

Compiled 2026-12-13. Every number is as of that date unless the row gives another date.

## How to read this file

Labels used everywhere:

- **CONFIRMED**: I read it myself on a primary source: the official site, Bloxd's client code, a public registry, an app store, or the creator's own video description.
- **REPORTED**: a secondary source, a traffic estimate, or a claim the company makes about itself.
- **CLAIM**: one person's own account. It is true that they said it; what they describe is not verified.
- **[unconfirmed]**: fan wiki, a search snippet, or something I could not check.

Notes on the sources:

- **Client code.** The Bloxd game client is one public JavaScript file. On 2026-12-13 it was https://bloxd.io/static/js/bvbs3a.main.145410a6.js. The file name changes with every build. "Client code" quotes below come from that file. Text in `{{...}}` is a placeholder the game fills in.
- **YouTube.** Exact upload dates and view counts come from each channel's public RSS feed, read 2026-12-13. "About N months ago" is YouTube's own rounded date from a search page.
- **Search snippets.** Where a page was blocked, I quote the text a search engine showed for it and mark it [unconfirmed].
- **Titles.** Video titles are quoted without their emojis.
- **Privacy.** Many Bloxd creators are children. This file gives channel names and what they said about Bloxd in public videos. It leaves out ages, emails, real names, other social accounts, locations and other personal details. Keep it that way in the video.

Blocked or unreachable sources are listed in section 16.

---

## 1. The cast

### Arthur (Arthur Baker): founder and owner

| Fact | Status | Source |
|---|---|---|
| A Google case study calls him "UK-based developer Arthur Baker, who developed his first game as a student". It says "He now runs his own game development company, which builds Bloxd, one of the most popular games on CrazyGames." | CONFIRMED (2023 case study) | https://www.google.com/ads/publisher/stories/crazy_games/ |
| BLOXD LTD, company number 14891128, was incorporated on 24 May 2023 in London EC2A. Its director is "BAKER, Arthur Benedict". | CONFIRMED | https://find-and-update.company-information.service.gov.uk/company/14891128/officers |
| The open-source noa voxel engine's README lists "bloxd.io - multiplayer voxel games with editable worlds, by Arthur", linking to github.com/MCArth. | CONFIRMED | https://github.com/fenomas/noa |
| itch.io user MCArth made "DoodleCube" for a 2021 student game jam. | CONFIRMED | https://mcarth.itch.io/doodlecube |
| A June 2025 podcast write-up quotes him: "Being on the web makes Bloxd incredibly accessible. It's easy for players to find us and get stuck in." | REPORTED (news write-up) | https://londonissue.co.uk/2025/06/12/bloxd-founder-arthur-baker-discusses-uk-gaming-industry-with-andy-ross-from-studio-vision-podcast/ |
| The same article reports more than 8 million monthly players and a peak above 17,000 concurrent users. It says Bloxd grew from a bootstrapped prototype into a profitable platform, built on its own web-native JavaScript engine, with a small team. | REPORTED | same as above |
| His public rule from April 2024, quoted in a Greasy Fork report: "Going forward, either using or distributing userscripts will result in your bloxd account being banned." | CONFIRMED that it is quoted there | https://greasyfork.org/en/reports/61132 |
| A fan site lists 11 current developers. Arthur is "Founder and owner"; Weiqing is a former developer, "Original Bloxd Hop developer". | REPORTED (fan site, updated 28 Aug 2026) | https://bloxdhub.com/guides/bloxd-io-developers |
| The fan wiki says he studied at the University of Bath and interned at Microsoft and Improbable. | [unconfirmed]: Fandom is blocked and I only saw this in a snippet. Do not state it on screen without a better source. | https://bloxd-io.fandom.com/wiki/Arthur_Baker |

#### How he deals with the community (what I could verify)

**He shows up in creators' videos.** All of these are friendly collaborations, not fights.

| Date | Channel | Title | Views | What the description says | URL |
|---|---|---|---|---|---|
| about Apr 2026 | Not Joha YT | I Did a Manhunt With the Bloxd.io Owner! | 37,854 | "I tried a 1v2 manhunt with Bloxd.io owner Arthur, along with a few other YouTubers like Cyrex and Not Axe." | https://www.youtube.com/watch?v=qgMExwvsbBk |
| about Apr 2026 | Not Joha YT | I Interviewed the Owner of Bloxd.io. | 13,404 | "I interviewed the Bloxd.io owner, Arthur Benedict Baker. I asked him many questions about trending topics..." | https://www.youtube.com/watch?v=aNlXd7WuMgg |
| about Apr 2026 | Cyrex ExD | Owner Of Bloxd vs Cyrex | 17,737 | (Discord link only) | https://www.youtube.com/watch?v=0oQeCkQfDfY |
| about Apr 2026 | Cyrex ExD | Playing Bloxd.io Arthur Owner of the game !!! (stream) | 27,899 | (links only) | https://www.youtube.com/watch?v=kWEV-CPfp4U |
| 2026-10-31 | Cyrex ExD | The OWNER Of Bloxd Joined My PvP Server | 20,842 | "Arthur, the OWNER of Bloxd, joined my PvP server!" | https://www.youtube.com/watch?v=rduSX4ZIzzg |
| 2026-12-05 | Not Joha YT | Press This Button In Bloxd.io = Win 10,000 SUPER GEMS! | 11,006 | "I challenged three players, including Arthur, the owner of Bloxd.io" | https://www.youtube.com/watch?v=Ofs-YwP5w-c |
| 2026-12-06 | Not Johayed (Not Joha's second channel) | I Asked Arthur About NEW Updates While Playing Bloxd.io! | 11,050 | "I also asked him some questions about HyperRank, new ranks, upcoming updates" | https://www.youtube.com/watch?v=N6vvOCu9Waw |

- I could not watch the 6 Dec video, so what Arthur said about HyperRank is [unconfirmed]. It is the closest thing to a public developer comment on HyperRank that I found. Watch it before scripting.
- Older examples:
  - Bluepandaiscool, "Arthur Caught me CHEATING in Bloxd.io!", about 1 year ago, 20,652 views: https://www.youtube.com/watch?v=DphaJogVINI
  - GGcraftflame, "This is how I trapped Arthur the owner of bloxd.io", about 1 year ago, 9,428 views: https://www.youtube.com/watch?v=vOML50gY9_0

**Bloxd runs a creator programme.**

- The in-game "YouTuber cape" is "For players with the YouTuber rank and {{tierRank}}". A creator cape is "Earned with {{tierRank}} when a game you publish gets enough players". Client code. CONFIRMED.
- bloxd.cc, "Bloxd Creator Program", offers the YouTuber rank with "in-game perks, a creator-only Discord, and video promotion". https://bloxd.cc/youtubers
  - Requirements: "Over 2,500 subscribers"; "Over 200,000 video views (or 350,000 shorts views) on Bloxd content"; "6+ Bloxd videos posted in the last 3 months"; "Videos do not actively promote Bloxd rulebreaking".
  - "Existing creators have until October 20, 2026 to meet the updated requirements below."
  - The page lists 59 creators. It does not say who runs it, so whether it is official is [unconfirmed]. It does take applications for an in-game rank.

**Owner-as-celebrity content.**

- Fake "Arthur" accounts circulated. Donkyo, "There Is No Arthur YouTube Account | Bloxd.io", about 2 years ago, 6,956 views: "We've been fooled, these updates were fake." https://www.youtube.com/watch?v=3lEYUozrPr0 (CLAIM)
- "Face reveal" videos exist, about 2–3 years old. https://www.youtube.com/watch?v=Stdt-xF8W5o and https://www.youtube.com/watch?v=Hwfo4f4NM6E
  - Not needed for the story. The first uploader writes: "I do not want to give away Arthur's personal information".

**Silence on HyperRank.** I found no public statement from Bloxd or Arthur about the HyperRank backlash.

- The official YouTube channel's newest upload is from 24 Nov 2026. That is a week before HyperRank launched (RSS feed, read 13 Dec 2026). https://www.youtube.com/@playbloxd
- Its community posts are quizzes and polls, all about 1 month old. https://www.youtube.com/@playbloxd/posts
- Official announcements probably happen on Discord. I could not read it.

### Weiqing: the other name in the origin story

| Fact | Status | Source |
|---|---|---|
| itch.io user "Weiqiiing" submitted "bloxdhop.io" to the Games Innovation Challenge 2021 jam: "Play through colourful obbys and make your way to the end of the maps!" | CONFIRMED | https://weiqiiing.itch.io/bloxdhopio |
| A fan site lists Weiqing as a former developer: "Original Bloxd Hop developer". | REPORTED | https://bloxdhub.com/guides/bloxd-io-developers |
| The fan wiki's 2021 page says the game began as a parkour game by Weiqing called BloxdHop.io, and "Weiqing later handed the ownership of the game to Arthur". | [unconfirmed] (snippet) | https://bloxd-io.fandom.com/wiki/Bloxd.io_History/2021 |
| The fan wiki's Arthur page says "Arthur's first gamemode was Bloxd Hop, being made with his game engine, along with Weiqing." | [unconfirmed] (snippet) | https://bloxd-io.fandom.com/wiki/Arthur_Baker |
| A fan Google Site says Weiqing created it in January 2021 and later handed ownership to Arthur. | [unconfirmed] | https://sites.google.com/3rcs.org/bloxd-io/home |
| Badar34YT's history video (2026-10-26): "It began as a tiny parkour game called BloxdHop." | CLAIM (creator) | https://www.youtube.com/watch?v=FWPdak9Xs14 |

I found nothing else public about Weiqing. Treat Weiqing as a handle, not a person to profile.

### The creators in the drama (YouTube about pages, 2026-12-13)

| Channel | Subscribers | Total views | Role in the story | URL |
|---|---|---|---|---|
| Bloxd io mayhem | 26.8K | 7,056,221 | Top creator. Posted a "permanently banned" video about 1 year ago. Now a Bloxd Awards judge. | https://www.youtube.com/@BloxdMayhem |
| Cyrex ExD | 26K | 5,941,393 | Plays with Arthur. Asked "HyperRank is Pay to Win?" on 11 Dec. Target of small "EXPOSED" videos. | https://www.youtube.com/@cyrex-bloxd |
| Bloxd (official) | 23.9K | 5,255,137 | Official channel. No uploads since 24 Nov 2026. | https://www.youtube.com/@playbloxd |
| Not Joha YT | 20.8K | 5,908,412 | Interviewed Arthur. Made the HyperRank giveaway and "Mom's credit card" skit videos. | https://www.youtube.com/@NotJohaYT |
| Bloxd man | 18.2K | 7,349,970 | Posted "So, no more Bloxd.io" on 2 Nov 2026. | https://www.youtube.com/@Bloxdman |
| Bloxd Beast | 17.1K | 9,025,312 | The most-viewed Bloxd creator channel I found. | https://www.youtube.com/@Bloxdio-Beast-e |
| Cazozozop Bloxd | 4.38K | 895,338 | Made the "ULTRA RANK" parody. | https://www.youtube.com/@Cazozozop |
| Its_Slither | 3.76K | 477,989 | "Bloxd.io Is OFFICIALLY Pay To Win..." | https://www.youtube.com/@its_slither |
| Badar34YT | 2.54K | 376,412 | Perma-ban, apology and copyright strike arc. | https://www.youtube.com/@badar34_yt |
| C_Bloxd | 1.69K | 106,086 | Runs the community "Bloxd Awards 2026". | https://www.youtube.com/@C_Bloxd |
| The_Bi11iona1re | 1.48K | 287,721 | Hacked-client video that says it "won" against a copyright strike. | https://www.youtube.com/@thebi11iona1re |
| FrogType | 840 | 76,767 | "so bloxd perma banned me #froginnocent" | https://www.youtube.com/@FrogType |
| Bloxdio_Tiger | 160 | 6,488 | "Is Bloxdio Dying?". The channel was created 17 Nov 2026. | https://www.youtube.com/@Bloxd_Tiger |

---

## 2. Origin: who made Bloxd, and when

| Date | Event | Status | Source |
|---|---|---|---|
| 2021-01-14 to 2021-03-18 | Games Innovation Challenge 2021 runs on itch.io. Run by NSE (UK student esports) and sponsored by Barclays. Theme "Competitive Games". Open to UK university students. £5,000 prize pool. | CONFIRMED | https://itch.io/jam/games-innovation-challenge |
| 2021-01-21, 12:42:56 UTC | **bloxd.io** is registered. | CONFIRMED (registry) | https://rdap.identitydigital.services/rdap/domain/bloxd.io |
| 2021-01-21, 12:43:00 UTC | **bloxdhop.io** is registered **4 seconds later**, at the same registrar. Both domains were bought together. Who bought them is not public. | CONFIRMED (registry) | https://rdap.identitydigital.services/rdap/domain/bloxdhop.io |
| 2021-01-28 | The official Discord server: "Established January 28th, 2021". | CONFIRMED | https://discord.com/servers/bloxd-io-804347688946237472 |
| 2021-03-17 | **doodlecube.io** and **eviltower.io** are registered, the day before the jam closes. | CONFIRMED (registry) | https://rdap.identitydigital.services/rdap/domain/doodlecube.io and https://rdap.identitydigital.services/rdap/domain/eviltower.io |
| by 2021-03-18 | Jam entries "bloxdhop.io" by Weiqiiing, "DoodleCube" by MCArth (Arthur) and "Evil Tower" by zhivko.n. All three are names of Bloxd's first modes. | CONFIRMED | https://itch.io/jam/games-innovation-challenge/entries |
| April 2021 | None of the three appears among the reported winners. Zen Tower (York) came 2nd and Found Guys VS (LCC) came 3rd. I could not confirm the 1st-place winner. | REPORTED | https://www.cs.york.ac.uk/news-events/news/2021/games-innovation-challenge-second-place and https://www.arts.ac.uk/colleges/london-college-of-communication/stories/BA-Hons-Games-Design-student-collaborates-with-fashion-students-to-win-Games-Innovation-award |
| Feb or Mar 2021 | CrazyGames says "Bloxd.io came out in March 2021", but its release-date field says February 2021. The page URL is still /game/bloxdhop-io. Developer: "Arthur". | CONFIRMED (the page contradicts itself) | https://www.crazygames.com/game/bloxdhop-io |
| 2023-05-24 | BLOXD LTD is incorporated. | CONFIRMED | https://find-and-update.company-information.service.gov.uk/company/14891128 |

- The fan-site list of "The Original Four" modes is BloxdHop, Evil Tower, Doodle Cube and Cube Warfare (https://sites.google.com/3rcs.org/bloxd-io/home). The client code still names "Evil Tower" and "Doodle Cube" as modes. CONFIRMED.
- Tech: noa engine, which "Uses Babylon.js" (https://github.com/fenomas/noa). Job ads list TypeScript, React, WebGL and Node (https://hitmarker.net/jobs/bloxd-new-grad-software-engineer-4583245). Players can write JavaScript in "code blocks, code boards and World Code" (https://github.com/Bloxdy/code-api).

**The tension to use on screen.** The primary sources show:

- BloxdHop under Weiqiiing's itch.io account.
- DoodleCube under Arthur's.
- bloxd.io and bloxdhop.io registered together in the same minute.

Fan sources disagree about who "made" Bloxd: Weiqing, Arthur, or both. Present it as a question, not an answer.

---

## 3. Conflict 1: HyperRank, the "pay to win" Christmas update (December 2026)

### What HyperRank is (CONFIRMED from Bloxd's own client code and store)

| Item | Exact text or value | Source |
|---|---|---|
| Two monthly subscriptions in the code | "Super Rank (monthly)" usdListPrice 3.99; "Hyper Rank (monthly)" usdListPrice 11.99. Only the hyper_rank subscription is offered in the store's offerings. | client code |
| Super Rank retired | "Super Rank (retired) ends on {{date}}. Upgrade to HyperRank" | client code |
| Refund offer | "Your Super Rank ({{time}} left) ends now and comes back as {{amount}} SuperGems. Unless you have Hyper Rank, its perks stop too, including colourful name, capes, ad-free play and {{superFriendLimit}} friends" | client code |
| Map vote | "Your HyperRank vote counts x2"; "Get HyperRank for your vote to count twice"; "Make your vote count twice" | client code |
| Upsell line | "HyperRank also gives you more homes, Protectors and plots." | client code |
| Where map votes apply | "Session-based games, e.g. Bedwars" | client code |
| "Bigger limits" list | Homes, Protectors, "Protector time" ("Days while offline"), Plots, "Map vote power", "Market listings", "Buy orders" (SMP, "also Skyblock & Worlds"), Friends | client code |
| What happens if you stop paying | "Plots past {{limit}} are locked"; "It's saved. Get HyperRank back to use it."; "This plot is locked until its owner has HyperRank again."; "Homes past {{count}} are locked" | client code |
| Block Pass | "Block Pass · {{season}}: Hyper track"; "{{multiplier}}× XP boosts, not {{freeMultiplier}}×"; "Hyper rewards from tiers you've already reached unlock at once". Season 1 items are Christmas themed (ugly sweater, reindeer pet, snowman set). | client code |
| AI helper | "Get Super Bot.xd usage with HyperRank or SuperGems."; "More Super Bot.xd usage every week, plus all HyperRank perks." | client code |
| Store A/B test | "Whether the Store's front page sells more with HyperRank at half width beside featured characters and a mix of characters below." | client code |
| Official store description | "Get HyperRank on Bloxd: the Block Pass Hyper track, a colourful name, capes, no adverts and more friends. Monthly or paid in SuperGems, or gifted to a friend." | https://bloxd.io/store/hyperrank |
| App Store price | "Hyper Rank" in-app purchase $11.99 | https://apps.apple.com/us/app/bloxd-io/id6720761703 |

The client code URL for every row above is https://bloxd.io/static/js/bvbs3a.main.145410a6.js.

### Release date and exact numbers (REPORTED / [unconfirmed])

- The fan wiki says HyperRank was added on "1 December, 2026, with the Christmas Quest Update". It gives the price as "$11.99USD or 1600 Supergems per month" and lists "Map vote power x2". Its Update Log has an entry "HyperRank & Christmas". Source: https://bloxd-io.fandom.com/wiki/Hyper_Rank and https://bloxd-io.fandom.com/wiki/Update_Log. [unconfirmed]: search snippets only.
- A creator confirms the 1 December launch day. Not Johayed, 2026-12-01: "The HYPER RANK update is FINALLY HERE in Bloxd.io!" https://www.youtube.com/watch?v=X5UquNRACeE
- A search engine's copy of the store page showed homes going from 3 to 7, friends from 100 to 200, and "4× XP boosts, not 2×". [unconfirmed]: I could not render the page myself.
- The fan wiki says that from 13 Nov 2026, Super Rank was bought with SuperGems. https://bloxd-io.fandom.com/wiki/Super_Rank [unconfirmed]

### The promise it broke (the "before")

- VIVERSE (May 2026, a Bloxd partner) says Super Rank launched on 18 Dec 2024 with "purely cosmetic perks" and "no pay-to-win". https://news.viverse.com/?p=9448 (REPORTED)
- A fan guide, updated 26 Sep 2026: "Super Rank is cosmetic only — it gives no boosts, perks or advantages in any game mode." https://bloxdhub.com/guides/how-to-get-ranks-in-bloxd (REPORTED)
- Fair note: a map vote and bigger base limits do not change combat stats. "Pay to win" is the creators' opinion. The verifiable fact is that paying now buys non-cosmetic advantages: a double vote, more homes, more plots, more protectors and more protector time while offline.

### Leaks, launch and reaction (RSS dates and views)

| Date | Channel | Title | Views | Key line | URL |
|---|---|---|---|---|---|
| 2026-11-19 | Cyrex ExD | Bloxd.io's New Update Has $65 Skins?! | 11,765 | (title) | https://www.youtube.com/watch?v=em0RxHkxyqw |
| 2026-11-26 | Cyrex ExD | Bloxd.io Is Hiding SECRET Christmas Skins (+ New Secret Santa Mode) | 20,224 | "Note: Secret Santa is on staging" | https://www.youtube.com/watch?v=0BQf-jLAVFQ |
| 2026-11-27 | Not Johayed | NEW HYPER RANK & CHRISTMAS UPDATE LEAKED! (Bloxd.io) | 5,608 | "the upcoming Hyper Rank, Christmas Battle Pass" | https://www.youtube.com/watch?v=iKBCFBrlzG0 |
| 2026-11-28 | Not Joha YT | I Bought HYPER RANK With My Mom's Credit Card | 33,512 | A fictional animated skit | https://www.youtube.com/watch?v=Z8YNuun5zwU |
| 2026-11-29 | Not Johayed | You Can BUY HYPER RANK Early?! (Bloxd.io) | 6,368 | "players have apparently found a way to access it early using a browser extension" | https://www.youtube.com/watch?v=dC7dsCzPYDM |
| 2026-12-01 | Not Johayed | I Bought EVERYTHING in the HYPER RANK Update! | 11,032 | "spent nearly 10,000 Super Gems". A search page showed this same video as "New Hyper Rank IS TRASH?! (Bloxd.io)", probably a title test. | https://www.youtube.com/watch?v=X5UquNRACeE |
| 2026-12-01 | Not Joha YT | I Gave HYPER RANK to a Random Subscriber | 30,318 | Giveaway | https://www.youtube.com/watch?v=xIeCgztZ4Is |
| 2026-12-01 | Cazozozop Bloxd | Bloxd.io's new rank: ULTRA RANK | 7,301 | "For those who didnt understand, this is a parody, not a real rank" | https://www.youtube.com/watch?v=udM5SxkjiJ0 |
| 2026-12-01 | Fan forum thread | "Hyper Rank released and im NOT happy about it" | n/a | It says HyperRank holders get more homes and plots, calls it pay to win, and says some players started a boycott. | https://bloxd-io.fandom.com/f/p/4400000000000069218 [unconfirmed: blocked page, search snippet] |
| 2026-12-08 | Its_Slither | Bloxd.io Is OFFICIALLY Pay To Win... | 6,731 | "This update in Bloxd.io has received huge amounts of backlash not only because of how much the rank costs, but also the fact that the game has become pay to win! Bloxd.io should've kept super! :( #bringbacksuperrank!" | https://www.youtube.com/watch?v=TFCOY9Ur1JU |
| 2026-12-08 | Bloxdio_Tiger | Is Bloxdio Dying? | 5,934 | "the insane prices of the new Hyper Rank and the massive price increases on skins" | https://www.youtube.com/watch?v=MtdzkmCZC2Q |
| 2026-12-11 | Cyrex ExD | I Returned to Bloxd.io After 2 Weeks... HyperRank is Pay to Win? | 13,334 | "everything changed: the new HyperRank, the Christmas update" | https://www.youtube.com/watch?v=Eh48_FrjRSc |
| about 2026-12-12 | Potato24 | Heres What bloxd SHOULD ADD to make HYPERRANK WORTH it! | 848 | (title) | https://www.youtube.com/watch?v=4Manrwm2DgY |

- **"Ultra Rank" is not real.** The only "Ultra Rank" source is Cazozozop's parody. The client code has no "Ultra" rank. Do not present it as real.
- **The giveaway economy ran at the same time.** Many creators gave HyperRank away for comments and subscriptions. Examples: FrogType's "Hyper rank give away" (2026-11-27, https://www.youtube.com/watch?v=Mg7lt9q9UzU) and Pika YT's "12K SPECIAL + HYPER RANK GIVEAWAY" stream (https://www.youtube.com/watch?v=oZO5cgNDS5c).
- **Developer response:** none found in public. See section 1, "Silence on HyperRank". The only built-in "response" is the refund flow, which turns leftover Super Rank time into SuperGems.

---

## 4. Conflict 2: bans and contested perma-bans

### What Bloxd's own ban messages say (client code, CONFIRMED)

- "You've been permanently banned for {{reason}}."
- Reasons in the code include:
  - "miscellaneous rule breaking"
  - "ban evasion"
  - "hacking"
  - "autoclicking"
  - "cheating"
  - "hateful language (racism, homophobia, transphobia, etc.)"
  - "putting a child at risk (asking for pictures, to meet up or to keep a secret)"
- "You've been banned for {{duration}} for {{reason}}. Please don't do it again. Please turn off any extensions or userscripts you have enabled."

### Badar34YT: ten weeks, in his own words (RSS dates; all CLAIM unless noted)

| Date | Title | Views | His words | URL |
|---|---|---|---|---|
| 2026-10-03 | I GOT PERMANENTLY BANNED FROM BLOXD.IO… I QUIT | 3,199 | "I got PERMANENTLY BANNED from Bloxd.io for "miscellaneous rule breaking (against the rules)" — and I genuinely don't understand why." | https://www.youtube.com/watch?v=XVjXV7IWlyc |
| 2026-10-05 | EXPOSED BLOXDIO'S MODERATION SYSTEM!! WHY EVERYONE GETTING BANNED? | 1,950 | "I received a PERMANENT BAN, submitted an appeal ... But my appeal was REJECTED." | https://www.youtube.com/watch?v=8M11lRtPGXk |
| 2026-10-09 | I JUST WANTED TO KEEP PLAYING BLOXD.IO… | 1,812 | "I GOT IP BANNED FROM BLOXD.IO… My appeal was denied." | https://www.youtube.com/watch?v=z2Mgbyj_epk |
| 2026-10-13 | STREAMING UNTIL I GET BANNED! (BAN EVADING) | 1,356 | "After everything that happened with my main accounts" | https://www.youtube.com/watch?v=NJDzMR_hpZQ |
| 2026-10-15 | I RAGEBAITED BLOXD.IO… AND GOT BANNED?! | 3,355 | "How long does Bloxd.io actually take to ban someone after ban evasion?" | https://www.youtube.com/watch?v=d5InrxzSqFg |
| 2026-10-26 | The Untold Story of Bloxd.io (Arthur,Weiqing,Bloxdhop.io) | 2,003 | His history video | https://www.youtube.com/watch?v=FWPdak9Xs14 |
| 2026-11-01 | Bloxd.io Took Everything From Me After 5 Years... | 2,811 | "My plots were removed. My bases were gone." and "whenever I join a lobby and say "I'm Badar"... I get banned. Instantly." | https://www.youtube.com/watch?v=XIhU6ruIZGo |
| 2026-11-09 | IM SORRY.. (The Truth About My Ban) | 2,434 | "I evaded a ban." "I used hacks once, only to make a video." "I publicly discussed and criticized an admin decision without knowing that was against the rules." "To the Bloxd team: I'm sorry." | https://www.youtube.com/watch?v=rfq5mWJM128 |
| 2026-11-12 | BLOXD.IO LIVE, Back After 30 Days... Playing in Secret | 732 | "this time I'm playing in secret" | https://www.youtube.com/watch?v=mAFuYUjiB1A |
| 2026-11-17 | Bloxd.io Live, They Haven't Caught Me Yet | 397 | "Round 2 of the secret comeback" | https://www.youtube.com/watch?v=laQLTDY-hHU |
| 2026-12-13 | I Got a Copyright Strike By Arthur..(Bloxd.io VS Me) | 1,405 | See section 5. | https://www.youtube.com/watch?v=Yv3InG-RTMM |

- **CONFIRMED:** "miscellaneous rule breaking" is a real ban reason in Bloxd's client code. It matches the reason he quotes.
- He asks viewers several times not to harass Bloxd staff. Respect that in the edit.

### Other ban claims

| Date | Channel | Title | Views | Line | URL |
|---|---|---|---|---|---|
| 2026-12-10 | FrogType | so bloxd perma banned me #froginnocent | 3,019 | There is no description. The search snippet, from his speech, starts: "Um if you seen my most recent video I got banned from Blox because Blox is trash game and they make trash updates..." The reason is not public. | https://www.youtube.com/watch?v=Yp_Duy5rMTU |
| 2026-12-12 | FrogType | Pov you close your fav game for the last time | 1,468 | Follow-up | https://www.youtube.com/watch?v=98waApMlSFo |
| about 1 year ago | Bloxd io mayhem | I Got PERMAMENTLY Banned From Bloxd.io... | 19,357 | "I think they took my last video personally guys..." | https://www.youtube.com/watch?v=pJKLmLlqOig |
| about 1 year ago | Bloxd io mayhem | I Got BANNED on Bloxd.io for Hacking... | 8,998 | (title) | https://www.youtube.com/watch?v=vNUUWElnm-Y |
| about 1 year ago | Cyrex ExD | bloxd.io is banning players... (it's not fair) | 6,886 | (title) | https://www.youtube.com/watch?v=tDY5_bfldlM |
| about Apr 2026 | Cyrex ExD | I Got BANNED For Being "Too Good" | 23,308 | (title) | https://www.youtube.com/watch?v=Nof_3b9e2E0 |
| about Nov 2026 | Not Nova YT (collab) | I GOT PERMANENTLY BANNED FROM BLOXD.IO... (FOREVER?!) | 4,446 | (title) | https://www.youtube.com/watch?v=lALJuhsTpQ0 |
| about Dec 2026 | Elektro King | I CHEATED in Bloxd.io… And Now I'm QUITTING FOREVER | 3,560 | "I cheated in Bloxd.io… and eventually, I had to quit." | https://www.youtube.com/watch?v=S8BqOLGVJTM |
| 2026-10-15 | Trustpilot reviewer | "I cannot chat!" | n/a | "I was banned from chat for 1 day" | https://www.trustpilot.com/review/bloxd.io |

- Context: FrogType appeared in Cyrex's survival series a month earlier. Cyrex: "Shoutout to my new ally FrogType" (2026-11-07). https://www.youtube.com/watch?v=vZrcgih1aTI
- Mayhem is still a top creator and a Bloxd Awards judge, so his ban was apparently lifted or temporary. [unconfirmed]
- **"Ban wave":** I found no official announcement of a ban wave. These are separate individual claims. Say "a string of creators say they were banned", not "a ban wave".

---

## 5. Conflict 3: copyright strikes

| Date | Who | What | Status | URL |
|---|---|---|---|---|
| 2026-12-13 | Badar34YT (2.54K subs) | "I got a copyright strike from the Bloxd.io team... and I'm sorry. 2.5k subs YouTuber VS a million dollar game." He covers "why I haven't uploaded for almost a month, the appeal I sent to the Bloxd team, and why I've decided to quit Bloxd.io content." "This was my mistake and I take responsibility for it." "My appeal and why I'm deleting the video." | CLAIM. He does not name the struck video. | https://www.youtube.com/watch?v=Yv3InG-RTMM |
| about 1 year ago | The_Bi11iona1re (1.48K subs) | Title: "Ultimate Bloxd Hacked Client? (WON COPYRIGHT STRIKE) Rise Client (hacking on bloxd)", 7,854 views. Description snippet: "WON AGAINST ARTHUR's CEASE AND DESIST AND COPYRIGHT STRIKES". His recent uploads promote the "Rise" cheat client on Minecraft servers. | CLAIM. No other source for a cease and desist. | https://www.youtube.com/watch?v=yUxbfGtGfWk |
| date not confirmed (before Apr 2024) | Gexk0 | Short: "I was COPYRIGHT STRIKED BY ARTHUR (from bloxd) HIMSELF" | CLAIM | https://www.youtube.com/shorts/fb6pcZUcGlU |

- "A million dollar game" is Badar's own phrase. Bloxd's public accounts show net assets of £407,387, and no revenue figure is published. See section 11.
- The YouTuber rank requires "Videos do not actively promote Bloxd rulebreaking". https://bloxd.cc/youtubers
- I found no news coverage and no Bloxd statement about any strike.

---

## 6. Conflict 4: creator feuds and "EXPOSED" videos

- **Cyrex vs the owner is not a feud.** The "vs" videos are PvP matches and streams with Arthur (see section 1). On 31 Oct 2026 Cyrex celebrated that Arthur "joined my PvP server".
  - Tiny channels made it look like drama. Curbex MC, "reacting to the cyrex vs bloxd owner" (about 2 months ago, 5 views): https://www.youtube.com/watch?v=IZ0aBiKlIVc
  - SteveTweaks, "@cyrex-bloxd you are Cooked" (about 2 months ago, 540 views): https://www.youtube.com/watch?v=m5ilqdhwUrA
- **"Cyrex EXPOSED"** comes from two very small channels accusing Cyrex of using AI. Both are CLAIMS. I found no reply from Cyrex. Low impact; use only as texture.
  - RemasteredBloxd, "Cyrex EXPOSED? The truth about his editing..." (about 1 month ago, 163 views): "how one of the largest creators on Bloxd, Cyrex, has used AI to edit his latest few videos". https://www.youtube.com/watch?v=xBnMv3iK09o
  - "Cyrex EXPOSED! | youtuber or ai kiddo!| a bloxd.io documentry" (about 3 weeks ago, 275 views): "exposing cyrex about his ai made thumnails, ai edited videos and much more". https://www.youtube.com/watch?v=G6erctN_qdw
- **Not Joha and the owner** are friendly. These are interviews, challenges and bloopers. Example: "Funny Moments With The OWNER of Bloxd.io! (Bloopers & Uncut Footage)" (2026-12-05): https://www.youtube.com/watch?v=txM2QXuyj84
- **In-game rivalries as content:**
  - Mayhem, "How We SINGLE-HANDEDLY DESTROYED Cyrex's Tribe!" (about 1 year ago, 41,479): https://www.youtube.com/watch?v=GMP8BRyqejU
  - Cyrex, "I Made a Truce With My Worst Enemy in Bloxd.io Survival" (2026-11-07): https://www.youtube.com/watch?v=vZrcgih1aTI
- **A top creator walks away.** Bloxd man (18.2K subs) posted these:
  - "This update broke my Texture packs. Tysm Oliver!!!" (2026-10-14): https://www.youtube.com/watch?v=Y2mKHY9oUoA. "Oliver" is a current developer on the fan list.
  - "So, no more Bloxd.io" (2026-11-02, 15,038): https://www.youtube.com/watch?v=i_5Xr9CrIdY
  - "So, I made my own Bloxd.io" (2026-11-14, 13,112): https://www.youtube.com/watch?v=VHkniTGRXhM
  - The descriptions give no reasons. Why he left is [unconfirmed].
- **Community awards.** C_Bloxd runs the community "Bloxd Awards 2026".
  - 16 categories, including "Creator of the Year".
  - Judges: C_Bloxd, Crownix, Bloxd Mayhem, Bloxd Man and Dubbed.
  - Nominees are chosen through community participation, and the ceremony will be livestreamed. No date was given.
  - https://c-bloxd.github.io/bloxd-awards/ (CONFIRMED)

---

## 7. Hacks, userscripts and cheat clients

- **April 2024 rule.** "We've also made the decision to ban both the use and distribution of userscripts." The reason given was Discord accounts hacked through malicious userscripts. https://greasyfork.org/en/reports/61132 (CONFIRMED that it is quoted there)
- **Ban message.** "Please turn off any extensions or userscripts you have enabled." Client code. CONFIRMED.
- **Cheat-client videos are their own genre.** All are creators' own claims.
  - YTKingDream, "THIS is The BEST Client on Bloxd.io!" (about 2 years ago, 26,676): https://www.youtube.com/watch?v=HTSZKysRu8A
  - The_Bi11iona1re's "Rise Client" video (section 5).
- **Cheating accusations as content:**
  - bloxdio maverick, "Exposing Whether Bloxd's Top Players Are Cheating" (about 9 months ago, 25,872): https://www.youtube.com/watch?v=YchBGBqsWVs
  - Click-speed "exposé" shorts, for example "He Said 16 CPS... My Secret Counter Said 56" (https://www.youtube.com/shorts/sXA100lRUMQ).
- **Creators police it themselves.** Cyrex's custom server shows "live CPS on screen, so nobody can auto-click." https://www.youtube.com/watch?v=rduSX4ZIzzg

---

## 8. Schools, Chromebooks and the 39 domains

### Bloxd's own alternate addresses (client code, CONFIRMED)

The client code holds this list of 39 hostnames:

bloxdk12.com, bloxd.com, bloxd.dev, doodlecube.io, bloxdhop.io, eviltower.io, playbloxd.com, buildminecreate.com, buildhub.work, buildhub.club, skillhub.vip, classcraft.space, classcraft.site, collabspace.space, creativebuilding.site, creativebuilding.space, unbloxd.com, unbloxd.site, bloxdunblocked.com, bloxdunblocked.space, unblockedbloxd.com, unblockedbloxd.us, bloxdunblocked.org, bloxdunblocked.work, bloxed.net, bloxdio.space, bedwars.space, bedwarsonline.net, iogamesunblocked.com, unblockedgames.club, math.wales, math.cymru, geometry.com.de, trigonometry.website, geometry.quest, geometries.top, maths.icu, geologies.top, archeology.top

- On 2026-12-13 I loaded 7 of them: math.wales, trigonometry.website, bloxdk12.com, classcraft.space, unblockedbloxd.com, eviltower.io and doodlecube.io. All 7 served the page titled "Bloxd.io - Play Free Online Games!".
  - For the five I saved (math.wales, trigonometry.website, bloxdk12.com, classcraft.space, unblockedbloxd.com), the HTML was byte-for-byte the same as bloxd.io's.
- The code also has an enum entry, BLOXD_K12_COM="bloxdk12.com".
- **Inference, not fact:** that these addresses exist to get past school web filters. The names ("k12", "unblocked", "math", "geometry", "classcraft") point that way. Say "the names suggest", not "Bloxd admits".

### What others say

- VIVERSE (May 2026, a partner, promotional) mentions "40+ unblocked game domains". It says the game works on a locked-down Chromebook "without any workarounds". https://news.viverse.com/?p=9448 (REPORTED)
- KidsGuard, a parental-control vendor blog (March 2026): "They create dozens of different web addresses (URLs) that all lead to the same game"; "over 40 known mirror domains"; used to "bypass school and home filters". https://mcsrichard.github.io/kidsguard/blog-how-to-block-bloxd-io.html (REPORTED)
- Coolmath Games hosts it at https://bloxdio.coolmathgames.com/ (CONFIRMED).
- Client text for young players: "If you're under 13, please ask an adult to review and approve it for you." Client code. CONFIRMED.
- **GAP:** I found no school or district notice that names Bloxd. A San Diego Unified block on gaming sites (Axios, 5 Aug 2026) appeared only as a search snippet, and the page was blocked. [unconfirmed]

---

## 9. Other controversy context

- **"Minecraft clone."** Players argue about it in the comments on Bloxd's itch.io page (https://bloxd.itch.io/bloxdio/comments).
  - Contrast: Mojang DMCA'd 92 Eaglercraft repositories, which reused real Minecraft code: "Their code goes against our EULA and Terms of Use by modifying and reposting source code and the game." https://torrentfreak.com/mojang-targets-repositories-of-browser-based-minecraft-copy-eaglercraft-230224/
  - Bloxd runs on its own noa-based engine. The noa README even lists Mojang's "Minecraft Classic" as a noa project: "(I'm as surprised as you are)". https://github.com/fenomas/noa
- **Copying Roblox hits.**
  - "99 Nights: Forest Escape (bloxd.io)" on CrazyGames, released December 2025: 8.7 from 319,557 votes. https://www.crazygames.com/game/99-nights-bloxd-io
  - The Roblox original, 99 Nights in the Forest, peaked at 14.2M concurrent players. https://www.pcgamer.com/games/survival-crafting/with-a-peak-player-count-of-14-2-million-99-nights-in-the-forest-has-an-audience-other-multiplayer-games-would-kill-for-to-find-these-behemoth-playerbases-you-need-to-be-on-a-platform-like-roblox/
- **A sponsored tournament that never happened.** The Ray Browser x Cyrex Super Rank PvP tournament (16 Aug 2025) was postponed indefinitely. https://raybrowser.com/blog/ray-browser-bloxd-pvp-tournament-super-rank
- **Player reviews.** Trustpilot: 2.9 out of 5 from 129 reviews. One 1-star review on 29 Nov 2026 is titled "Bloxd was good not is" and says "dont play bloxd in 2026". https://www.trustpilot.com/review/bloxd.io

---

## 10. Numbers (with dates)

| Metric | Value | Date | Status | Source |
|---|---|---|---|---|
| CrazyGames rating | 8.4 (8,294,984 votes); "7M likes and 1.3M dislikes" | 2026-12-13 | CONFIRMED | https://www.crazygames.com/game/bloxdhop-io |
| CrazyGames .io FAQ | "What are the most popular .io Games? 1. Bloxd.io" | 2026-12-13 | CONFIRMED | https://www.crazygames.com/t/io |
| Official Discord | 163,565 members, 4,661 online | 2026-12-13 | CONFIRMED | https://discord.com/servers/bloxd-io-804347688946237472 |
| Official YouTube @playbloxd | 23.9K subscribers; 5,255,137 views; 134 videos; joined 17 Jun 2024 | 2026-12-13 | CONFIRMED | https://www.youtube.com/@playbloxd |
| Official trailer | "Bloxd Official Trailer", 226,169 views | 2026-12-13 | CONFIRMED | https://www.youtube.com/watch?v=2N4m-PXYZqM |
| Official TikTok @playbloxd | 1,462 followers; 36,300 likes; 65 videos | 2026-12-13 | CONFIRMED | https://www.tiktok.com/@playbloxd |
| YouTube #bloxd | 61K videos, 5.5K channels | 2026-12-13 | CONFIRMED | https://www.youtube.com/hashtag/bloxd |
| Google Play | 500K+ downloads; 4.0 stars from 4.18K reviews; "Publish your creations and share them with 8M+ players" | 2026-12-13 | CONFIRMED | https://play.google.com/store/apps/details?id=io.bloxd.play |
| App Store | 4.1 from 478 ratings; seller BLOXD LTD | 2026-12-13 | CONFIRMED | https://apps.apple.com/us/app/bloxd-io/id6720761703 |
| Web visits (Similarweb) | 11.8M in Nov 2026; US 43.27% | Nov 2026 | REPORTED (estimate) | https://www.similarweb.com/website/bloxd.io/ |
| Web visits (Semrush) | 6.57M in Nov 2026; average visit 19:25 | Nov 2026 | REPORTED (estimate; disagrees with Similarweb) | https://www.semrush.com/website/bloxd.io/overview/ |
| Monthly players | "more than 6 million" | older profile | REPORTED (company) | https://builtin.com/company/bloxd |
| Monthly players | "over 8 million"; peak above 17,000 concurrent | June 2025 | REPORTED | https://londonissue.co.uk/2025/06/12/bloxd-founder-arthur-baker-discusses-uk-gaming-industry-with-andy-ross-from-studio-vision-podcast/ |
| Monthly players | "15 million monthly players"; "11-person founding team" | job ad, year unclear | REPORTED (company) | https://hitmarker.net/jobs/bloxd-new-grad-software-engineer-4583245 |
| Concurrent players | about 14,766 average, 27,049 24-hour peak (citing WebGameDB) | May 2026 | REPORTED | https://news.viverse.com/?p=9448 |
| Concurrent players | 17,886 average, 29,676 peak; "most popular game on CrazyGames" in June 2026 | June 2026 | REPORTED (cites no source) | https://www.industry.co.id/read/151848/crazygames-bloxd-jadi-game-terpopuler-juni-2026-raih-jutaan-suara-pemain |
| Trustpilot | 2.9 out of 5, 129 reviews | 2026-12-13 | CONFIRMED | https://www.trustpilot.com/review/bloxd.io |

---

## 11. Company and money

- **Accounts to 31 May 2025** (filed 27 Feb 2026, unaudited, small company). CONFIRMED. https://find-and-update.company-information.service.gov.uk/company/14891128/filing-history
  - Principal activity: "development of multiplayer web games and to generate revenue by selling advertising space & license agreements".
  - Average employees: 6 (previous period 3).
  - Net assets £407,387 (previous £234,738). Cash £225,438.
  - £330,000 of intellectual property was bought. The filing does not say what it is.
  - No profit and loss account and no revenue figure were filed.
- **CrazyGames** (Google case study): "Today 99% of our revenue is coming from digital advertisements". "Each year we pay out millions of euro to game developers". Bloxd's share is unknown. https://www.google.com/ads/publisher/stories/crazy_games/
- **Ads in the client code:** about 8 ad networks, including Playwire, Venatus, AdinPlay, Aditude, GameDistribution, GameMonetize and Google. Ranked Bedwars plays an ad before matchmaking ("playAdBeforeMatchmaking"). CONFIRMED.
- **Purchases in the client code and stores:**
  - SuperGem packs from $4.99 to $199.99.
  - "New player deal: Twice the SuperGems, same price".
  - "Limited time: Buy any pack & get 30 days of Super Rank!"
  - Payments go through the App Store, Google Play, Xsolla and Discord.
  - CONFIRMED.
- **Companies House filings** show a share sub-division (20 Oct 2023) and EMI share options (37,647 in the 2025 accounts). CONFIRMED.
- **Company profile:** "self-funded and profitable". https://builtinlondon.uk/company/bloxd (REPORTED)

---

## 12. Screenshot moments (URL plus the exact sentence)

1. https://bloxd.io/static/js/bvbs3a.main.145410a6.js: "Your HyperRank vote counts x2"
2. Same file: "HyperRank also gives you more homes, Protectors and plots."
3. Same file: "Super Rank (retired) ends on {{date}}. Upgrade to HyperRank"
4. Same file: "This plot is locked until its owner has HyperRank again."
5. Same file: "Whether the Store's front page sells more with HyperRank at half width beside featured characters and a mix of characters below."
6. Same file: "You've been permanently banned for {{reason}}." next to "reasonMiscellaneous":"miscellaneous rule breaking"
7. https://news.viverse.com/?p=9448: "purely cosmetic perks" / "no pay-to-win". Put it beside line 1.
8. https://bloxdhub.com/guides/how-to-get-ranks-in-bloxd: "Super Rank is cosmetic only — it gives no boosts, perks or advantages in any game mode."
9. https://www.youtube.com/watch?v=TFCOY9Ur1JU (description): "Bloxd.io should've kept super! :( #bringbacksuperrank!"
10. https://www.youtube.com/watch?v=udM5SxkjiJ0 (description): "For those who didnt understand, this is a parody, not a real rank"
11. https://www.youtube.com/watch?v=XVjXV7IWlyc (description): "I got PERMANENTLY BANNED from Bloxd.io for "miscellaneous rule breaking (against the rules)" — and I genuinely don't understand why."
12. https://www.youtube.com/watch?v=rfq5mWJM128 (description): "I evaded a ban." / "I used hacks once, only to make a video." / "I publicly discussed and criticized an admin decision without knowing that was against the rules."
13. https://www.youtube.com/watch?v=Yv3InG-RTMM (description): "I got a copyright strike from the Bloxd.io team... and I'm sorry. 2.5k subs YouTuber VS a million dollar game."
14. https://greasyfork.org/en/reports/61132: "Going forward, either using or distributing userscripts will result in your bloxd account being banned."
15. https://rdap.identitydigital.services/rdap/domain/bloxd.io next to https://rdap.identitydigital.services/rdap/domain/bloxdhop.io: registered "2021-01-21T12:42:56" and "2021-01-21T12:43:00", four seconds apart.
16. https://weiqiiing.itch.io/bloxdhopio: "Play through colourful obbys and make your way to the end of the maps!"
17. https://github.com/fenomas/noa: "bloxd.io - multiplayer voxel games with editable worlds, by Arthur"
18. https://www.google.com/ads/publisher/stories/crazy_games/: "UK-based developer Arthur Baker, who developed his first game as a student"
19. https://math.wales: the browser tab reads "Bloxd.io - Play Free Online Games!"
20. https://bloxd.cc/youtubers: "Videos do not actively promote Bloxd rulebreaking"
21. https://find-and-update.company-information.service.gov.uk/company/14891128/filing-history (accounts to 31 May 2025): "to generate revenue by selling advertising space & license agreements"

---

## 13. Timeline

| Date | Event | Source |
|---|---|---|
| 2021-01-14 | Student game jam opens (UK universities only) | https://itch.io/jam/games-innovation-challenge |
| 2021-01-21 | bloxd.io and bloxdhop.io registered, 4 seconds apart | RDAP links in section 2 |
| 2021-01-28 | Official Discord established | https://discord.com/servers/bloxd-io-804347688946237472 |
| 2021-03-17 | doodlecube.io and eviltower.io registered | RDAP links in section 2 |
| 2021-03-18 | Jam closes. bloxdhop.io, DoodleCube and Evil Tower were entered. | https://itch.io/jam/games-innovation-challenge/entries |
| Feb/Mar 2021 | Bloxd appears on CrazyGames (page dates disagree) | https://www.crazygames.com/game/bloxdhop-io |
| 2023 | Google case study on Arthur Baker | https://www.google.com/ads/publisher/stories/crazy_games/ |
| 2023-05-24 | BLOXD LTD incorporated | https://find-and-update.company-information.service.gov.uk/company/14891128 |
| 2024-04-04 | Userscript ban quoted on Greasy Fork | https://greasyfork.org/en/reports/61132 |
| 2024-06-17 | Official YouTube channel created | https://www.youtube.com/@playbloxd |
| 2024-12-18 | Super Rank launches, "no pay-to-win" (per VIVERSE) | https://news.viverse.com/?p=9448 |
| 2025-05-31 | Year end: 6 staff, £407,387 net assets | Companies House filing history |
| 2025-06-12 | Arthur's podcast write-up: 8M+ monthly players | London Issue link in section 1 |
| 2025-08-16 | Ray Browser x Cyrex Super Rank tournament postponed | https://raybrowser.com/blog/ray-browser-bloxd-pvp-tournament-super-rank |
| Dec 2025 | "99 Nights: Forest Escape (bloxd.io)" released on CrazyGames | https://www.crazygames.com/game/99-nights-bloxd-io |
| about Apr 2026 | Arthur in Not Joha's manhunt and interview, and in Cyrex's "Owner Of Bloxd vs Cyrex" | section 1 |
| 2026-10-03 | Badar34YT: permanently banned for "miscellaneous rule breaking" | https://www.youtube.com/watch?v=XVjXV7IWlyc |
| 2026-10-14 | Bloxd man: "This update broke my Texture packs. Tysm Oliver!!!" | https://www.youtube.com/watch?v=Y2mKHY9oUoA |
| 2026-10-20 | Grace period ends for the updated YouTuber-rank requirements | https://bloxd.cc/youtubers |
| 2026-10-31 | Arthur joins Cyrex's PvP server | https://www.youtube.com/watch?v=rduSX4ZIzzg |
| 2026-11-02 | Bloxd man: "So, no more Bloxd.io" | https://www.youtube.com/watch?v=i_5Xr9CrIdY |
| 2026-11-09 | Badar34YT apologises | https://www.youtube.com/watch?v=rfq5mWJM128 |
| 2026-11-19 | "$65 Skins?!" (Cyrex) | https://www.youtube.com/watch?v=em0RxHkxyqw |
| 2026-11-24 | Last upload on the official YouTube channel before HyperRank | https://www.youtube.com/@playbloxd |
| 2026-11-27 | HyperRank and the Christmas pass leak | https://www.youtube.com/watch?v=iKBCFBrlzG0 |
| 2026-12-01 | HyperRank launches with the Christmas update ($11.99/month; vote counts x2). The "ULTRA RANK" parody goes up. A fan-forum complaint thread opens. | sections 3 and 4 |
| 2026-12-05 | Arthur in Not Joha's 10,000 SuperGems challenge | https://www.youtube.com/watch?v=Ofs-YwP5w-c |
| 2026-12-06 | Not Johayed asks Arthur about HyperRank (content unverified) | https://www.youtube.com/watch?v=N6vvOCu9Waw |
| 2026-12-08 | "Bloxd.io Is OFFICIALLY Pay To Win..." and "Is Bloxdio Dying?" | https://www.youtube.com/watch?v=TFCOY9Ur1JU and https://www.youtube.com/watch?v=MtdzkmCZC2Q |
| 2026-12-10 | FrogType: "so bloxd perma banned me #froginnocent" | https://www.youtube.com/watch?v=Yp_Duy5rMTU |
| 2026-12-11 | Cyrex: "HyperRank is Pay to Win?" | https://www.youtube.com/watch?v=Eh48_FrjRSc |
| 2026-12-13 | Badar34YT: "I Got a Copyright Strike By Arthur..(Bloxd.io VS Me)". He quits Bloxd content. | https://www.youtube.com/watch?v=Yv3InG-RTMM |

---

## 14. Story angles (for 6–10 minutes)

1. **"From 'no pay-to-win' to 'your vote counts x2'."** The rank story runs from Super Rank (Dec 2024, cosmetic) to HyperRank (1 Dec 2026, $11.99/month). HyperRank buys a double map vote, more homes, plots and protectors, and an AI helper. Stop paying and your plots lock. Strongest evidence: the client-code strings and the store A/B test line.
2. **"Ten weeks of Badar."** One small creator goes from perma-ban, through a rejected appeal, an "exposé", ban evasion on stream and an apology, to a copyright strike and quitting. It is all in his own words, with dates. Tell it with sympathy: he admits rule-breaking and asks people not to harass staff.
3. **"math.wales."** A blocky game hides behind 39 web addresses in its own code: math.wales, trigonometry.website, bloxdk12.com. Its partner advertises "40+ unblocked game domains", and parents' blogs teach how to block it. This is the "why kids play it" chapter.
4. **"Who made Bloxd?"** A UK student game jam in 2021. Weiqing's BloxdHop and Arthur's DoodleCube. Two domains bought four seconds apart. None of the entries won. By 2026 it is a profitable UK company with millions of monthly players.
5. **"The owner who plays with his YouTubers."** Arthur appears in creators' videos. There is a YouTuber rank (2,500 subs), creator capes and HyperRank giveaways. The same creator economy produces the ban and strike stories.

### Best 15-second hooks

- **Drama hook (recommended).** Every claim in it is sourced: client code, store, RSS dates and the video title.
  > "On December 1st, a free browser game with millions of players started selling a vote that counts twice. Eleven ninety-nine a month. Twelve days later, its YouTubers were calling it pay to win, and one of them uploaded a video called 'I Got a Copyright Strike By Arthur.' This is Bloxd."
- **Mystery hook:**
  > "This website is called math.wales. It isn't about maths. It's one of 39 web addresses written into Bloxd's own code, and every one of them opens the same blocky game."

---

## 15. Not confirmed (do not state as fact)

- What Arthur said about HyperRank in Not Johayed's 6 Dec video. I could not watch it.
- Any official Bloxd statement on HyperRank, bans or strikes. Discord was not reachable, and the official YouTube has nothing.
- The exact HyperRank limits (homes 3 to 7, friends 100 to 200, 4× XP). They come from a search engine's copy of the store and the fan wiki.
- HyperRank's release date of 1 Dec 2026. Fan wiki, matched by creator videos, but not by an official post I could read.
- That Weiqing "handed ownership" to Arthur. Fan sources only.
- Arthur's education and internships. Fan wiki only.
- Who won 1st place in the 2021 jam.
- Which video got Badar34YT's copyright strike. He does not say.
- That The_Bi11iona1re received, and "won" against, a cease and desist. His claim only.
- The reason for FrogType's ban, and whether Mayhem's earlier ban was lifted.
- Why Bloxd man left.
- Whether bloxd.cc is run by Bloxd.
- That the alternate domains exist to get past school filters. This is an inference from their names and from VIVERSE and KidsGuard.
- A school district that blocked Bloxd by name. Not found.
- "Ultra Rank". It is a parody, not a real rank.
- A "ban wave". There is no official source; only individual claims.

## 16. Blocked or not reached

- **Fandom** (bloxd-io.fandom.com): HTTP 402. I used search snippets only.
- **Reddit** (www and old): unable to fetch.
- **Wayback Machine:** unable to fetch.
- **SocialBlade:** 403.
- **Axios:** 403.
- **YouTube watch pages:** redirected to a bot check. I used channel pages, search pages, RSS feeds and oEmbed instead. I did not use YouTube's internal API, and I downloaded no video or audio.
- **Wikipedia** "Draft:Bloxd.io": 404 (a declined draft exists on mirrors).
- **TikTok:** profile counts only; no hashtag totals.
- **Discord:** I could read only the public server-directory page, not channels or announcements.
- **The "Andy Ross Podcast" episode page:** 410. I used the London Issue write-up instead.
- **CrazyGames-related publisher page** (srand.publisher-collective.com): outside this session's allowed network.
