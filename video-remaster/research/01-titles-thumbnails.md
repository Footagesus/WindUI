# 01: Titles & Thumbnails Playbook

**Project:** a remaster of an animal video about life and death in nature. It contains graphic scenes, and the user holds the rights to it. The target look is the "Visual Venture" channel: dark, cinematic and creepy.
**Compiled:** 2026-12-13
**Scope:** title and thumbnail ("packaging"), YouTube policy guardrails, and an A/B test plan.

---

## How to read this file

**Evidence labels.** Every claim carries one of these:

| Label | Meaning | How much to trust it |
|---|---|---|
| **[RCT]** | Randomised experiment, or a controlled lab experiment | Strongest. Check *where* it was run, because most headline RCTs are on news sites, not YouTube. |
| **[OFFICIAL]** | YouTube's own rule or guidance | Binding for policy; descriptive for metrics |
| **[OBS]** | Large observational dataset (vidIQ, 1of10, etc.) | Correlation only. Studies often disagree. |
| **[PRACT]** | Practitioner opinion or anecdote (the MrBeast document, consultants) | Useful hypotheses, not proof |
| **[INFERENCE]** | My own reasoning from the sources above | Untested. Treat it as something to A/B test. |
| **[UI-OBS]** | Something you can see in the YouTube interface | Check on your own devices |

**Access limits. Please read.**
- This container's network **blocked direct fetches of `support.google.com` and `tubefilter.com`**. So the YouTube Help and policy wording below comes from **search-engine extracts** of those pages, not from reading them in full.
- Several of these policy pages changed during 2026. **Open each linked policy page and re-read it before you publish.**
- The session's **web-search quota ran out** before the niche research was finished. §7 lists what was *not* covered.
- The user banned AI image, video and audio tools, so none were used. All thumbnail concepts below are built from **real frames of the video**.

---

## 0. TL;DR: 12 rules

1. **Optimise for watch time, not raw CTR.**
   - YouTube's Test & Compare tool picks its winner by *watch time share*. YouTube warns that tools which optimise only for click-through rate "may determine a different winning thumbnail than measuring by watch time share" **[OFFICIAL]** ([Test & compare thumbnails](https://support.google.com/youtube/answer/13861714)).
   - So a misleading thumbnail that wins clicks but loses viewers will **lose the test**.
2. **Accurate packaging is something the algorithm needs, not only an ethics point.** YouTube: "Make sure your title accurately represents the video. If not, viewers may stop watching, which can impact discoverability." **[OFFICIAL]** ([Thumbnail & title tips](https://support.google.com/youtube/answer/12340300?hl=en))
3. **Deliver what the title and thumbnail promise within the first minute.**
   - The MrBeast production guide treats the first minute as the point where viewers check whether the thumbnail and title's promise is real.
   - Among the reasons it gives for viewers dropping off is a mismatch with the "clickbait". **[PRACT]** ([Simon Willison's notes](https://simonwillison.net/2024/Sep/15/how-to-succeed-in-mrbeast-production/), [PDF copy](https://prog.sijanec.eu/dir/How-To-Succeed-At-MrBeast-Production.pdf))
4. **Negative framing lifts clicks, and sadness does so more reliably than fear.**
   - In about 22.7k Upworthy headline A/B tests, each extra negative word raised CTR by 2.3% (a relative increase).
   - Sadness words drove the effect. Anger words had no effect. Fear words were reported as *lowering* clicks.
   - **[RCT]** in news, not YouTube ([Robertson et al. 2023](https://www.nature.com/articles/s41562-023-01538-4), [Nieman Lab](https://www.niemanlab.org/2023/03/negative-words-in-news-headlines-generate-more-clicks-but-sad-words-are-more-effective-than-angry-or-scary-ones/))
5. **Don't end a title with a question mark.**
   - Question headlines "at best, do not increase intended engagement, and, at worst, backfire" **[RCT]** ([Engaging News Project](https://engagingnewsproject.org/research/clickbait-headlines/)).
   - In vidIQ's 2026 title study, titles ending in a question got 0.82× average views **[OBS]** ([vidIQ](https://vidiq.com/research/youtube-title-formulas-study/)).
6. **Keep titles short with the hook first: target 30–55 characters, cap at 60.** **[OFFICIAL + OBS]**, see §2.1.
7. **Specific story frames beat generic hype.** In vidIQ's study of 4M+ uploads from 2026, "caught on camera" titles got more than 4× average views **[OBS]** ([vidIQ](https://vidiq.com/research/youtube-title-formulas-study/)).
8. **Thumbnail: one animal, eyes visible, one bright accent on dark.** **[RCT lab + OBS + INFERENCE]**, see §2.5.
9. **Use no thumbnail text by default; at most 3 words; never repeat the title.** **[OBS + PRACT]**, see §2.5.
10. **Imply death; never show it in the thumbnail.**
    - Graphic or violent thumbnails can be removed and can earn a strike **[OFFICIAL]** ([Thumbnails policy](https://support.google.com/youtube/answer/9229980?hl=en)).
    - The ad rules allow "non-graphic depictions of animal violence in the natural world" **[OFFICIAL]** ([Advertiser-friendly guidelines](https://support.google.com/youtube/answer/6162278?hl=en)).
11. **Put the educational context in the narration.** For violent content, context "must appear in the images or audio of the video itself. Providing it in the title or description is insufficient." **[OFFICIAL]** ([Violent or graphic content policies](https://support.google.com/youtube/answer/2802008?hl=en))
12. **Test 3 thumbnails first, then 3 titles,** using YouTube's native A/B test. **[OFFICIAL tool]** ([A/B test titles & thumbnails](https://support.google.com/youtube/answer/16391400?hl=en)). See §6.

---

## 1. What actually drives click-through: the evidence

### 1.1 YouTube's own guidance [OFFICIAL]

**What CTR is**
- Impressions CTR is how often viewers watched a video after seeing its thumbnail.
- It is calculated only from views that came from *counted impressions*. So "if you divide the total views on your video by the number of impressions, you may not see the same number as the click-through rate." ([Impressions & CTR FAQ](https://support.google.com/youtube/answer/7628154))

**Benchmark**
- For half of all channels and videos, impressions CTR falls between **2% and 10%**.
- This was verified in the French version of the FAQ: "Pour la moitié des chaînes et vidéos YouTube, le taux de clics … peut varier entre 2 % et 10 %" ([FR](https://support.google.com/youtube/answer/7628154?hl=fr), [EN](https://support.google.com/youtube/answer/7628154)).

**Context changes CTR**
- "If a video gets a lot of impressions (such as if it appears on the homepage), it's natural for the CTR to be lower. Videos where most of the impressions are from sources like your channel page may have a higher rate."
- "It's also common for videos with fewer impressions and views to have higher click-through rates and average view duration … because they've been viewed by a narrower, more loyal audience." ([FAQ](https://support.google.com/youtube/answer/7628154))
- **Implication:** a CTR drop while impressions climb usually means the video is reaching colder audiences. It is not automatically a packaging failure.

**Don't react to noise**
- "Avoid checking your click-through-rate immediately after uploading."
- Act only when a change is "statistically significant". ([FAQ](https://support.google.com/youtube/answer/7628154); see also [Check your impressions](https://support.google.com/youtube/answer/9314486))

**Test & Compare (thumbnails)**
- You can compare up to three thumbnails. Results are based on **watch time share**.
- Result labels:
  - "Winner": "clearly outperformed the other thumbnails based on watch time share".
  - "Preferred": "likely outperformed … not enough for us to confidently declare it a winner".
- YouTube's reasoning: it "believes that evaluating winning thumbnails by watch time share will best support creators' growth".
- Not available for Shorts. ([Test & compare thumbnails](https://support.google.com/youtube/answer/13861714))

**A/B testing titles**
- You can now test **up to three titles, three thumbnails, or combinations of both**.
- The option with the most watch time is shown to everyone. If there is no clear winner, the first version you uploaded is kept.
- YouTube "optimizes tests for overall watch time over other metrics, like click-through-rate". ([A/B test titles & thumbnails](https://support.google.com/youtube/answer/16391400?hl=en))
- Search Engine Journal reported that title testing rolled out globally in late 2025 ([SEJ](https://www.searchenginejournal.com/youtube-title-a-b-testing-rolls-out-globally-to-creators)).

**Why YouTube uses watch time instead of CTR**
- YouTube's Creator Liaison wrote: "Thumbnail Test & Compare returns watch time rather than separate metrics on click-through rate (CTR) and retention (AVP), because watch time includes both!" ([YouTube blog, Rene Ritchie, June 2024](https://blog.youtube/creator-and-artist-stories/renes-top-five-june-14-2024/))

**YouTube's title tips**
- "Make sure your title accurately represents the video. If not, viewers may stop watching, which can impact discoverability."
- "Be succinct. Viewers may only see part of your title. So aim to keep it short and put the most important words near the beginning. Save episode numbers and branding for the end." ([Thumbnail & title tips](https://support.google.com/youtube/answer/12340300?hl=en))

**Thumbnail specs**
- "Have a resolution of 1280x720 (with minimum width of 640 pixels)". A 16:9 ratio is recommended.
- Accepted formats are JPG, GIF and PNG. The file limit is 2 MB on mobile and 50 MB on desktop.
- Custom thumbnails need a verified account.
- Thumbnails must follow the Community Guidelines. YouTube may disable custom thumbnails in some search results when they are deemed inappropriate. ([Add custom thumbnails](https://support.google.com/youtube/answer/72431?hl=en))

**Takeaway [INFERENCE]:** YouTube measures packaging by *clicks that turn into watch time*. The best thumbnail is the most intriguing **honest** one: it should attract the viewers who will stay for a dark nature documentary, not every viewer.

### 1.2 Controlled experiments and lab research [RCT]

**Robertson et al. (2023), "Negativity drives online news consumption", *Nature Human Behaviour* 7:812–822** ([Nature](https://www.nature.com/articles/s41562-023-01538-4), [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC10202797/))
- **Design.** Randomised A/B tests from the Upworthy Research Archive (N = 22,743 tests). About 105,000 headline variants, about 5.7M clicks, more than 370M impressions. Average CTR was 1.39% and the median 1.07%.
- **Finding.**
  - "For a headline of average length, each additional negative word increased the click-through rate by 2.3%."
  - Positive words *decreased* CTR.
  - [INFERENCE] The 2.3% is a *relative* lift: from about 1.39% to about 1.42%, not +2.3 points. A press release phrased it as "1.4 to 2.3 percent". That reading is misleading.
- **Emotion breakdown.**
  - Sadness words drove the clicks. Anger had no significant effect. Coverage reports that fear and joy words *reduced* clicks.
  - Nieman Lab's headline: "sad words are more effective than angry or scary ones".
  - The fear result comes from secondary summaries and should be confirmed in the paper's tables. ([Nieman Lab](https://www.niemanlab.org/2023/03/negative-words-in-news-headlines-generate-more-clicks-but-sad-words-are-more-effective-than-angry-or-scary-ones/), [Harvard Chan summary](https://www.hsph.harvard.edu/chc/2023/05/01/negative-news-headline-more-clicks/), [Psychology Today](https://www.psychologytoday.com/us/blog/the-ant-and-the-grasshopper/202303/bad-news-negativity-increases-online-news-consumption))
- **Limits.**
  - The data is news headlines from 2013–2015, not YouTube, and the effect of emotional words weakened over time as the novelty wore off ([Nieman Lab](https://www.niemanlab.org/2023/03/negative-words-in-news-headlines-generate-more-clicks-but-sad-words-are-more-effective-than-angry-or-scary-ones/)).
  - Upworthy itself argues the archive is a decade old and that a headline containing negative words isn't necessarily negative ([Upworthy response](https://www.upworthy.com/upworthy-negative-headlines-study)).
- **Use for us [INFERENCE].**
  - Negative framing ("dark", "brutal", "never stood a chance") is supported.
  - **Do not assume fear words ("horrifying", "terrifying") are the best choice.** A *sadness/tragedy* framing (prey, odds, loss) has the better experimental support. Test them against each other (§6).

**Scacco & Muddiman (2016), Engaging News Project** ([report](https://engagingnewsproject.org/research/clickbait-headlines/), [journalism.co.uk](https://www.journalism.co.uk/readers-perceive-question-based-headlines-more-negatively-study-shows/))
- **Design.** Experiment with 2,057 US adults, comparing traditional, forward-reference and question headlines.
- **Finding.**
  - Question headlines slightly *lowered* anticipated engagement and raised negative expectations of the article.
  - Forward-reference headlines ("This is why…") made no difference.
  - The authors' conclusion: question headlines "at best, do not increase intended engagement, and, at worst, backfire."
- **Use for us.** Write titles as statements. Questions are tolerable inside a thumbnail, but don't end the title with one.

**Molina, Sundar et al. (2021), CHI '21, "Does Clickbait Actually Attract More Clicks? Three Clickbait Studies You Must Read"** ([paper PDF](https://pike.psu.edu/publications/chi21.pdf), [Penn State news](https://www.psu.edu/news/research/story/clickbait-headlines-might-not-lure-readers-much-may-confuse-ai))
- **Finding.** "Clickbait did not generate more curiosity than non-clickbait."
- In real sharing data, three of four classifier models found that "demonstrative adjectives, lists and 'wh' words attracted more engagement" than non-clickbait headlines.
- The authors suggest clickbait has become so common that it no longer stands out.
- **Use for us.** Generic curiosity-bait ("You won't believe…") is not reliably effective. "Wh" framings (*Why* / *How* / *What*) and specific lists have some support.

**Munger, Luca, Nagler & Tucker (2020), *Public Opinion Quarterly* 84(1):49–73** ([PDF](https://pacscenter.stanford.edu/wp-content/uploads/2019/05/clickbait_POQ-71.pdf/), [CSMaP summary](https://csmapnyu.org/research/the-null-effects-of-clickbait-headlines-on-polarization-trust-and-learning))
- **Finding.** Clickbait headlines had **null** effects on trust, learning and polarisation. Older adults preferred clickbait.
- **Use for us.** Clickbait is not catastrophic in a lab. On YouTube, though, the cost of a mismatch shows up in watch time (§1.1), not in surveys.

**Banerjee & Urminsky (2025), *Marketing Science* 44(3):566–592** ([INFORMS](https://pubsonline.informs.org/doi/references/10.1287/mksc.2021.0018), [working paper](https://home.uchicago.edu/ourminsky/Banerjee_Urminsky_Headlines.pdf))
- **Design.** Thousands of Upworthy headline experiments.
- **Finding.** Text cues from past research and industry advice "do impact the effectiveness of headlines overall, but the prior research and industry advice does not always provide useful guidance as to the direction of the effects."
- **Use for us.** Popular title rules are hypotheses. **A/B test them; don't trust them.**

**Loewenstein (1994), "The Psychology of Curiosity", *Psychological Bulletin* 116(1):75–98** ([PDF](https://www.cmu.edu/dietrich/sds/docs/loewenstein/PsychofCuriosity.pdf))
- This is a theoretical review, not an RCT. It is the source of the "curiosity gap" idea: curiosity is "a form of cognitively induced deprivation that arises from the perception of a gap in knowledge or understanding."
- **Use for us [INFERENCE].** The gap has to be specific enough to feel answerable ("Why do 999 in 1,000 die?"). Vague teasers can't create a perceived gap.

**New, Cosmides & Tooby (2007), *PNAS* 104(42):16598–16603** ([PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC2034212), [UCSB release](https://news.ucsb.edu/2007/012307/national-academy-sciences-highlights-ucsb-study-visual-attention))
- **Design.** Lab change-detection experiments.
- **Finding.**
  - Human attention includes "a high-level category-specialized system that monitors animals in an ongoing manner."
  - Changes to animals (and people) were detected faster and more accurately than changes to vehicles and other objects.
  - Press coverage reports that 34% of changes to inanimate objects were missed, against 11% for animals and people.
- **Use for us [INFERENCE].** A single, clearly visible animal is a strong attention anchor. Clutter wastes that advantage.

**The eye-contact effect** ([Senju & Johnson 2009, *TiCS*](https://pubmed.ncbi.nlm.nih.gov/19217822/), [Dalmaso et al. 2020 review](https://link.springer.com/content/pdf/10.3758/s13423-020-01730-x.pdf), [Hietanen 2018 review](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2018.01587/full))
- **Finding.**
  - Faces with direct gaze get preferential processing.
  - Attention is harder to pull away from direct-gaze faces than from faces with averted gaze or closed eyes.
  - The visual-search evidence for this is contested (Hietanen).
- **Limits.** This research is on *human* faces. Applying it to animal eyes is my **[INFERENCE]**.

### 1.3 Large observational datasets [OBS]: correlation only, and they conflict

**vidIQ thumbnail study (July 2026)** ([vidIQ Research](https://vidiq.com/research/youtube-thumbnail-study/))
- 500 "breakout" thumbnails across 30 niches.
- Faces: "Face use climbs from 69% overall to 80% of the top overperformers, while high contrast stays flat near 56%." 89% of all breakouts (92% of the top 50) used a face, high contrast, or both.
- Text:
  - No text was the most common single pattern (28%), followed by 1–3 words (24%).
  - Among thumbnails with text, the median was 5 words.
- Descriptive only, not causal.

**vidIQ title-formulas study (July 2026)** ([vidIQ Research](https://vidiq.com/research/youtube-title-formulas-study/))
- More than 4M uploads from 2026. Headline: "specific story frames beat generic title formulas."
- Average-view multiples by frame:
  - "caught on camera": above 4×
  - "transformation": above 3×
  - "insider": above 2.5×
  - "age/tenure", "forbidden" and "warning": around 2× or less
  - titles ending in a question: **0.82×**
- Observational.

**1of10 (2025 dataset of 300k+ videos)** ([1of10 blog](https://1of10.com/blog/what-actually-makes-a-youtube-video-go-viral-in-2025))
- Faces:
  - Thumbnails with and without faces perform about the same overall. Multiple faces beat a single face.
  - Faces only clearly help channels with 200K+ subscribers, and the effect varies by niche.
- Text: 84% of thumbnails include text, and those get about **19% fewer views**.
- Titles: the team argues long titles compete with the thumbnail and add reading friction.
- Secondary write-ups report:
  - titles of 30 characters or fewer got about 60% more views;
  - 5–8 words was the strongest range;
  - numbers in titles were reported as *harmful*.
  - These figures are unverified, and the write-ups disagree on sample size. ([Quasa write-up](https://quasa.io/media/youtube-s-biggest-thumbnail-title-study-ever-323-000-videos-62-6-billion-views-and-the-brutal-truth-about-what-actually-gets-clicks), [SEJ on faces](https://www.searchenginejournal.com/do-faces-help-youtube-thumbnails-heres-what-the-data-says/563944/))

**Title-length studies**
- AIR Media-Tech (2026, 11 niches): 30–50 characters is the "universal sweet spot" ([AIR](https://air.io/en/audience-growth/how-to-write-a-youtube-title-that-gets-clicked-research-across-11-niches)).
- OverseerOS: across 942 breakout titles, the median length was 55 characters ([OverseerOS](https://www.overseeros.com/blog/best-youtube-title-length)).
- vidIQ's blog recommends 60–70 characters so titles "display fully on most devices" **[PRACT]** ([vidIQ blog](https://vidiq.com/blog/post/youtube-video-title/)).

**CollabPals creator-vote tests** ([CollabPals](https://www.collabpals.com/research/youtube-thumbnail-tests))
- A big face beat no face 63 times in 100. Higher contrast won 61 times in 100.
- These are *stated preferences* from creators, not real-feed CTR.

**What the observational data agrees on:**
- Few words or none on the thumbnail.
- Short titles.
- Specific framing beats generic framing.
- Questions do not help.

**Where it disagrees:**
- Whether faces help, which is irrelevant here; we have animals.
- Whether contrast is a differentiator. It looks like table stakes rather than an advantage.

### 1.4 Practitioner evidence [PRACT]

**MrBeast, "How to Succeed in MrBeast Production" (leaked in 2024)**
- **Status.** A 36-page onboarding document.
  - Creator Handbook notes it was not officially confirmed.
  - Benzinga, citing Business Insider, reports that two former employees confirmed it.
  - Sources: [Creator Handbook](https://www.creatorhandbook.net/leaked-document-allegedly-reveals-mrbeasts-secrets-to-youtube-success-the-key-takeaways/), [Benzinga](https://benzinga.com/z/41018088), [Sherwood](https://www.sherwood.news/culture/mrbeast-youtube-leaked-internal-success-document)
- **Metrics.** The three metrics it tells staff to care about are CTR, average view duration (AVD) and average view percentage (AVP) ([Creator Handbook](https://www.creatorhandbook.net/leaked-document-allegedly-reveals-mrbeasts-secrets-to-youtube-success-the-key-takeaways/)).
  - The document's overall goal: "Your goal here is to make the best YOUTUBE videos possible." ([repost](https://www.alexanderjarvis.com/memo-how-to-succeed-in-mrbeast-production/))
- **Titles and thumbnails come first.**
  - "CTR is what dictates what we do for videos."
  - Its example: "I Spent 50 Hours In My Front Yard" wouldn't get clicked, but "I Spent 50 Hours In Ketchup" would. The document calls the ketchup version "easily 100x more viral" for similar effort. ([Simon Willison](https://simonwillison.net/2024/Sep/15/how-to-succeed-in-mrbeast-production/), [Dexerto](https://jamtest.dexerto.com/youtube/leaked-mrbeast-pdf-reveals-youtubers-secrets-to-video-success-2900841))
  - The production team starts from the title and thumbnail ([GIGAZINE](https://gigazine.net/gsc_news/en/20240917-mrbeast-youtube-production)).
  - YouTube-published material reportedly describes the team drafting around 50 thumbnail concepts per video ([Social Media Today](https://www.socialmediatoday.com/news/youtube-shares-insights-mrbeasts-team-creates-compelling-thumbnail/709817/)).
- **Expectations and the first minute.**
  - The first minute must confirm what the thumbnail promised.
  - The document gives an example of losing 21M of 60M viewers in the first minute and calls that reasonably good.
  - Its "World's Largest Bouncy Castle" example: viewers who click that title and land on an unrelated field leave.
  - Among its explanations for drop-off is a mismatch with the "clickbait". ([Simon Willison](https://simonwillison.net/2024/Sep/15/how-to-succeed-in-mrbeast-production/), [PDF copy](https://prog.sijanec.eu/dir/How-To-Succeed-At-MrBeast-Production.pdf))
- **"Clickbait-ability".** I could **not** find this term in any source I could reach. The PDF host was not fetchable from this container, and secondary coverage doesn't quote it. If it is in the PDF, check its exact wording before quoting it.
- **Use for us [INFERENCE].** The ketchup example is about the *concept being visually extreme in one image*, not about deceit. Our concept, life and death in nature, already passes that test. The job is to pick the single most extreme **honest** frame and to open the video with the matching scene (or a clear tease of it) inside 60 seconds.

**Paddy Galloway (consultant to MrBeast and others)**
- "So what I mean by package is basically title and thumbnail. If we can't title and thumbnail an idea that can be clickable for our audience, it's not an idea anymore."
- This quote comes from interview transcripts and summaries ([Medium summary of the Creator Science interview](https://medium.com/@ammarsheikhs/meet-the-godfather-of-youtube-strategy-paddy-galloway-interview-fcfc652bec2c), [Creator Science episode](https://podcast.creatorscience.com/paddy-galloway/), [Colin & Samir](https://www.colinandsamir.com/resources/the-new-rules-of-youtube-from-paddy-galloway)).
- I did not verify it against the original audio.

### 1.5 Hard evidence vs opinion: summary

| Claim | Status |
|---|---|
| YouTube picks A/B winners by watch time, not CTR | **Hard** [OFFICIAL] |
| Half of channels have CTR of 2–10%; CTR falls as impressions widen | **Hard** [OFFICIAL] |
| Misleading titles make viewers leave, which hurts discoverability | **Hard** [OFFICIAL] |
| Negative words raise CTR; positive words lower it | **Hard** [RCT], but from news, 2013–15 |
| Sadness beats fear and anger as an emotion word | **Moderate** [RCT]; the fear result is from secondary sources |
| Question headlines don't help and may hurt | **Moderate** [RCT survey experiment + OBS] |
| Generic clickbait creates curiosity | **Not supported** [RCT] |
| Animals and eyes capture attention | **Lab evidence** [RCT]; applying it to thumbnails is [INFERENCE] |
| Short titles (about 30–55 characters) perform better | **Weak to moderate** [OBS, conflicting] |
| 0–3 words of thumbnail text | **Weak to moderate** [OBS + PRACT] |
| Faces help | **Conflicting** [OBS]; not relevant here |
| High contrast helps | **Conflicting** [OBS]; treat it as table stakes |
| Packaging first, then 50 concepts, then deliver in the first minute | **Opinion** [PRACT] from the most successful practitioners |

---

## 2. Mechanics

### 2.1 Title length and truncation

- **Official guidance:** "Viewers may only see part of your title… put the most important words near the beginning." **[OFFICIAL]** ([Title tips](https://support.google.com/youtube/answer/12340300?hl=en))
- **No official cut-off number exists.** Truncation depends on the surface (home, search, up-next), the device and the font size. Measure it on your own phone. **[UI-OBS]**
- **The evidence points to 30–55 characters:**
  - AIR Media-Tech: 30–50 ([AIR](https://air.io/en/audience-growth/how-to-write-a-youtube-title-that-gets-clicked-research-across-11-niches)).
  - OverseerOS: median of 55 among breakouts ([OverseerOS](https://www.overseeros.com/blog/best-youtube-title-length)).
  - 1of10, reported: 30 characters or fewer outperform ([Quasa](https://quasa.io/media/youtube-s-biggest-thumbnail-title-study-ever-323-000-videos-62-6-billion-views-and-the-brutal-truth-about-what-actually-gets-clicks)).
  - Visual Venture's own titles that I could verify run **23–49 characters and 4–8 words** (§3.1).
- **Rule [INFERENCE]:**
  - Put the hook noun or adjective in the first ~30 characters.
  - Stay at or under 55 characters, with 60 as the hard cap.
  - Leave out the brand and series tag. YouTube says to put branding at the end.

### 2.2 Word choice

- **Curiosity gap.** Open a *specific* gap that the video closes.
  - Loewenstein's information-gap theory needs a perceived gap ([PDF](https://www.cmu.edu/dietrich/sds/docs/loewenstein/PsychofCuriosity.pdf)).
  - Generic clickbait doesn't create more curiosity ([CHI '21](https://pike.psu.edu/publications/chi21.pdf)).
  - Good: "How One Mistake Gets You Eaten". Weak: "You Won't Believe What Happens".
- **Specificity.** Specific story frames beat formulas ([vidIQ](https://vidiq.com/research/youtube-title-formulas-study/)). Visual Venture uses exact numbers: "372 Days", "37 Million" ([TheTVDB](https://thetvdb.com/series/visual-venture/allseasons/official), [2023 season](https://thetvdb.com/series/visual-venture/seasons/official/2023)).
- **Stakes.** Life and death is the strongest possible stake. Name who is at risk, such as prey, babies or the odds.
  - Mainstream outlets frame the Planet Earth II iguana clip this way: "These baby iguanas must run for their lives – or they'll be constricted to death by snakes" ([Discover Wildlife](https://www.discoverwildlife.com/tv/baby-iguanas-vs-racer-snakes-planet-earth-ii)).
  - Vice's headline was "Watch a baby iguana run for its life from a terrifying pit of snakes" ([Vice](https://www.vice.com/en/article/watch-a-baby-iguana-run-for-its-life-from-a-terrifying-pit-of-snakes)).
- **Negative and sad words.** Supported by the RCT evidence (§1.2). Candidates include *tragic, doomed, never stood a chance, born to be eaten, the odds, the last*. **[RCT → INFERENCE]**
- **Fear words.** *Horrifying* and *terrifying* are a genre convention (§3), but the Upworthy data suggests fear words may *not* add clicks. Use at most one fear word, and test it. **[RCT → INFERENCE]**
- **Superlatives.** Common across the genre: "Africa's Deadliest" (Real Wild), "World's Deadliest" (Nat Geo), "The Worst…" (Visual Venture) (§3).
  - A vidIQ "superlative ~1.5×" figure only appears in a secondary AI summary, so treat it as unverified ([vidIQ study page](https://vidiq.com/research/youtube-title-formulas-study/)).
  - Use at most one superlative per title, and only if the claim is defensible.
- **"Wh" words and lists.** *Why / How / What* and lists drew more engagement in real sharing data ([Penn State](https://www.psu.edu/news/research/story/clickbait-headlines-might-not-lure-readers-much-may-confuse-ai)). Visual Venture leans heavily on "How X Destroyed Y" (§3.1).
- **Numbers.** The evidence is mixed. 1of10 reportedly found numbers *hurt* ([Quasa](https://quasa.io/media/youtube-s-biggest-thumbnail-title-study-ever-323-000-videos-62-6-billion-views-and-the-brutal-truth-about-what-actually-gets-clicks)). Use a number only when it is a striking *fact* ("1 in 1,000"), not a list count ("Top 10").
- **Questions.** Avoid ending the title with "?" ([ENP](https://engagingnewsproject.org/research/clickbait-headlines/), [vidIQ 0.82×](https://vidiq.com/research/youtube-title-formulas-study/)).
- **"Caught on camera".** The strongest frame in vidIQ's data (>4×). Using it is *honest* here because we have real footage ([vidIQ](https://vidiq.com/research/youtube-title-formulas-study/)).

### 2.3 Capitalisation

- **No credible data found.** None of the sources I reached measured capitalisation (the Quasa and 1of10 summaries are explicitly silent on it).
- Visual Venture's titles, as listed on TheTVDB, use plain Title Case, not ALL CAPS ([TheTVDB 2024](https://www.thetvdb.com/series/visual-venture/seasons/official/2024)).
- **Recommendation [PRACT/INFERENCE]:** use Title Case, with at most one ALL-CAPS word. Shouty all-caps titles clash with the cinematic brand and wear out fast, just as the Upworthy emotional words did ([Nieman Lab](https://www.niemanlab.org/2023/03/negative-words-in-news-headlines-generate-more-clicks-but-sad-words-are-more-effective-than-angry-or-scary-ones/)).

### 2.4 Make title and thumbnail complement each other

- Viewers see the title next to the thumbnail. So thumbnail text should add information beyond the title rather than repeat it ([TechSmith guide](https://www.techsmith.com/blog/youtube-thumbnail-sizes/)) **[PRACT]**.
- Long titles "compete with the thumbnail" ([1of10](https://1of10.com/blog/what-actually-makes-a-youtube-video-go-viral-in-2025)) **[OBS/PRACT]**.
- Packaging means title and thumbnail *together* ([Paddy Galloway](https://medium.com/@ammarsheikhs/meet-the-godfather-of-youtube-strategy-paddy-galloway-interview-fcfc652bec2c)) **[PRACT]**.
- **Working division of labour [INFERENCE]:**
  - **The thumbnail shows the *threat*:** a predator stare, an unaware prey animal, a silhouette.
  - **The title states the *stakes or the mechanism*:** "They Never Stood a Chance", "How Nature Decides Who Lives and Who Dies".
  - Together they open one gap: *what happens next / why*.
- **Never repeat a title word in the thumbnail text.**

### 2.5 Thumbnail legibility

- **Small-size test.**
  - Thumbnails are uploaded at 1280×720 ([YouTube Help](https://support.google.com/youtube/answer/72431?hl=en)) but are often seen much smaller, in sidebars and on phones. **[UI-OBS]**
  - **Procedure [INFERENCE]:** shrink the thumbnail to about 160 px wide. Can you name the animal and feel the threat within 1 second?
- **A single focal subject.** The animal-attention system responds to the animal, not to the scene ([New et al. 2007](https://pmc.ncbi.nlm.nih.gov/articles/PMC2034212)) **[RCT → INFERENCE]**. Use one hero animal, or one hero plus a clearly secondary threat.
- **Eyes.** A visible eye with a catchlight, ideally looking into the lens.
  - The direct-gaze attention effect is human research ([Senju & Johnson](https://pubmed.ncbi.nlm.nih.gov/19217822/)); applying it to animal eyes is **[INFERENCE]**.
  - In the observational data, faces are common among breakout thumbnails ([vidIQ](https://vidiq.com/research/youtube-thumbnail-study/)) **[OBS]**.
- **Contrast.**
  - High contrast is present in about 56% of breakout thumbnails but doesn't rise with performance ([vidIQ](https://vidiq.com/research/youtube-thumbnail-study/)).
  - Creators chose higher contrast 61/100 times ([CollabPals](https://www.collabpals.com/research/youtube-thumbnail-tests)).
  - Treat contrast as **necessary but not sufficient**.
  - In a *dark* style, the contrast must come from **luminance**: a bright subject or edge on black.
- **Colour against the dark and light UI.**
  - YouTube offers dark and light themes. **[UI-OBS]** ([youtube.com](https://www.youtube.com/))
  - A thumbnail that is mostly near-black with no bright edge will melt into dark mode. A bright rim light, a lit eye or a sunset sky fixes this. **[INFERENCE]**
  - **Procedure:** check every candidate on a black and on a white background at about 160 px wide.
  - Use one saturated accent colour (amber eyes, red sky) against a desaturated scene. That fits the creepy brand and still pops. **[INFERENCE]**
- **Text: 0–3 words (4 at most).**
  - Most breakouts have no text, or 1–3 words ([vidIQ](https://vidiq.com/research/youtube-thumbnail-study/)).
  - Thumbnails with text correlate with about 19% fewer views ([1of10](https://1of10.com/blog/what-actually-makes-a-youtube-video-go-viral-in-2025)).
  - vidIQ's blog recommends 3–5 words ([vidIQ blog](https://vidiq.com/blog/post/youtube-thumbnail-design-tips/)).
  - **Default to no text.** If you use text, use 1–2 words in off-white, top-left or top-centre, at no more than about 15% of the frame height. Never use text that repeats the title.
- **Safe zones [UI-OBS, check yourself]** ([youtube.com](https://www.youtube.com/)):
  - The **duration badge** sits in the **bottom-right** corner.
  - On desktop, hover icons ("Watch later" / "Add to queue") appear in the **top-right**.
  - A red **progress bar** runs along the **bottom edge** of videos a viewer has partly watched.
  - Keep the eye, the animal's face and any text **out of the bottom-right quarter and off the bottom edge**.
- **Source frames.** Build thumbnails from real frames of the video. This is honest under the misleading-metadata policy (§4.4), and AI generation is banned on this project.
  - Use the sharpest frame you can find (scrub for motion blur), traditional upscaling, denoising and grading, and dodge/burn for the eyes.
  - [INFERENCE] If you composite two plates, both must come from the *same real event*. Don't place a predator next to prey it never encountered.

### 2.6 Translating the Visual Venture look into thumbnails [INFERENCE]

- **What I could verify about Visual Venture:**
  - It makes documentaries "about the dark sides of the internet" ([TheTVDB](https://thetvdb.com/series/visual-venture)).
  - Its title patterns are covered in §3.1.
- **What I could not verify:** I could not view its thumbnails in this session.
- **Next step:** put 10 screenshots of its top thumbnails in `video-remaster/reference/` for a side-by-side style audit.
- **Proposed visual grammar:**
  - Low-key lighting with crushed blacks.
  - A desaturated cold palette (teal, charcoal) with **one** warm or red accent.
  - A vignette and light film grain.
  - Generous negative space.
  - A single creepy focal point.
  - Optional small, restrained serif or condensed text.

---

## 3. The niche: real titles and recurring patterns

> **Rule followed:** view counts appear only where a source showed them. Most of the titles below have *no* verified view count.

### 3.1 Visual Venture (the style target)

**About the channel**
- Its listing describes it as making documentaries "about the dark sides of the internet". It started in August 2021 ([TheTVDB](https://thetvdb.com/series/visual-venture)).
- vidIQ's stats snapshot (data updated 19 Jun 2025): joined 13 Jun 2021, 98 videos, 1.11M subscribers ([vidIQ](https://vidiq.com/youtube-stats/channel/UCt3JiNkefsfbA2N4SgEkoiQ)).
- A modelled third-party estimate (2 Apr 2026): about 1.6M subscribers, 143 videos, 194.7M channel views. This is an estimate, not an official count ([SpeakRJ audit](https://www.speakrj.com/audit/report/UCt3JiNkefsfbA2N4SgEkoiQ/youtube)).

**Titles I verified on TheTVDB episode listings**

| Title | Year | Characters | Source |
|---|---|---|---|
| Your Brain After 372 Days Without Social Media... | 2021 | 49 | [all seasons](https://thetvdb.com/series/visual-venture/allseasons/official) |
| How Cancel Culture Destroyed an Entire Generation | 2022 | 49 | [2022](https://www.thetvdb.com/series/visual-venture/seasons/official/2022) |
| The Dark World of VRChat (ft. iamLucid) | 2023 | 39 | [2023](https://thetvdb.com/series/visual-venture/seasons/official/2023) |
| How One Hack Exposed 37 Million Cheating Husbands | 2023 | 49 | [2023](https://thetvdb.com/series/visual-venture/seasons/official/2023) |
| The Dark Side of the Furry Community | 2024 | 36 | [2024](https://www.thetvdb.com/series/visual-venture/seasons/official/2024) |
| How the Internet Destroyed Generation Alpha | 2024 | 43 | [2024](https://www.thetvdb.com/series/visual-venture/seasons/official/2024) |
| How Social Media Destroyed Gen Z | 2024 | 32 | [2024](https://www.thetvdb.com/series/visual-venture/seasons/official/2024) |
| The Worst TikTok Trends | 2024 | 23 | [2024](https://www.thetvdb.com/series/visual-venture/seasons/official/2024) |
| How Brain Rot Ruined Generation Alpha | 2025 | 37 | [series page](https://thetvdb.com/series/visual-venture) |
| Laws That Exist Because of One Terrible Incident | 2026 | 48 | [2026](https://www.thetvdb.com/series/visual-venture/seasons/official/2026) |
| Exploring the Dark World of Discord | n/a | 35 | [episode listing](https://thetvdb.com/series/visual-venture/episodes/10653800) |
| The Toxic World of Twitter | n/a | 26 | [episode listing](https://thetvdb.com/series/visual-venture/episodes/10653797) |

**Visual Venture patterns**
1. **"The Dark Side of X" / "The Dark World of X" / "The Toxic World of X".** "Dark" is the brand word.
2. **"How X Destroyed/Ruined Y".** A causal story with a strongly negative verb.
3. **"How One [small cause] [huge effect]".** A specific number creates scale.
4. **Second person plus an exact number:** "Your Brain After 372 Days…".
5. **Origin or consequence:** "Laws That Exist Because of One Terrible Incident".
6. **A plain superlative:** "The Worst…".

All of them are statements (no question marks), in Title Case, **23–49 characters long, 4–8 words**.

### 3.2 Wildlife and dark-nature channels

**BBC Earth: Planet Earth II, the "iguana vs snakes" chase**
- The clip was uploaded to YouTube on 7 Nov 2016 ([Snopes](https://www.snopes.com/bbc-accused-of-faking-shots-for-planet-earth-2/)).
- Reported views:
  - almost 4M "on YouTube alone" ([Nerdist, Nov 2016](https://archive.nerdist.com/planet-earth-iis-sea-iguana-and-snake-chase-captivates-the-internet));
  - more than 7.06M in its first month ([Know Your Meme](https://amp.knowyourmeme.com/memes/planet-earth-iguana));
  - "over nine million times on YouTube alone" ([BGR, Feb 2017](https://bgr.com/?p=5555194)).
- The scene went viral on **suspense, a chase and an underdog baby animal**, not on gore.
- **Pattern:** "[Prey] vs [Predators]".

**Nat Geo WILD: "Bird of Prey Attacks Baby Seals | World's Deadliest"**
- Source: [Amara listing](https://amara.org/videos/HVxZbogXcYuR/info/bird-of-prey-attacks-baby-seals-worlds-deadliest/). No view count was shown.
- **Pattern:** "[Predator] Attacks [Baby Prey] | [Series]".

**Real Wild**
- About the channel: launched in 2008, part of the Little Dot Studios network ([Little Dot](https://blog.littledotstudios.com/en-gb/news-views/real-wild)). vidIQ snapshot (20 Dec 2024): 837 videos, 1.82M subscribers ([vidIQ](https://vidiq.com/youtube-stats/channel/UCbq-4OJxnziD3awH-aTezeA)).
- Titles:
  - "Apex Predators Of The African Wild | Africas Deadliest | Real Wild" was published 25 Jun 2022. A third-party YouTube mirror showed **about 523K views** (snapshot date unknown) ([mirror page](https://yt.dorper.me/v/yt/ViWH8_kBIvs)).
  - "Why Hippos Are One Of The Most Dangerous Animals | The Dark Side Of Hippos | Real Wild" ([LunarCrush tracker](https://lunarcrush.ai/mdx/creator/youtube/realwild)). Note "The Dark Side Of…", the same frame Visual Venture uses.
  - "The Greenland Shark: The Search for a 400-Year-Old Monster" ([LunarCrush](https://lunarcrush.ai/mdx/creator/youtube/realwild)).
  - "The Secret Life of Dingos" (Jan 2025) ([LunarCrush](https://lunarcrush.ai/mdx/creator/youtube/realwild)).

**Animalogic**
- Over 410M lifetime views, by its own statement ([Underknown](https://underknown.com/animalogic/)). About 2.1M subscribers ([vidIQ](https://vidiq.com/youtube-stats/channel/UCwg6_F2hDHYrqbNSGjmar4w)).
- **I could not retrieve its top video titles** (search quota exhausted).

**BBC Wildlife magazine** uses the genre vocabulary in a mainstream outlet: "15 brutal, savage wildlife photos showcasing wild animals at their most ferocious and powerful" ([Discover Wildlife](https://www.discoverwildlife.com/animal-facts/brutal-animals-photos)).

**Not researched** (quota exhausted): Bizarre Beasts, Nat Geo WILD's top-viewed list, and the "most brutal / horrifying" compilation channels. See §7.

### 3.3 Patterns that recur, and what they suggest

| Pattern | Examples (verified) | Fit for our video |
|---|---|---|
| **"The Dark Side of X"** | Visual Venture "The Dark Side of the Furry Community"; Real Wild "The Dark Side Of Hippos" | Excellent: the style and the genre overlap |
| **"[Adjective] World of X"** | "The Dark World of VRChat", "The Toxic World of Twitter" | Good, e.g. "the merciless world of predators" |
| **"How X [negative verb] Y"** | "How Social Media Destroyed Gen Z" | Excellent for a mechanism framing |
| **Superlative plus geography or role** | "Africa's Deadliest", "World's Deadliest", "The Worst…" | Good, one per title |
| **Versus / attack on a baby or underdog** | PE2 iguana vs snakes; "Bird of Prey Attacks Baby Seals" | Excellent for stakes, if the scene exists |
| **Exact number as a hook** | "372 Days", "37 Million", "400-Year-Old Monster" | Good, but the fact must be true and shown |
| **Why-explainer** | "Why Hippos Are One Of The Most Dangerous Animals" | Good. "Wh" framing has some support (§2.2). |
| **Missing from the verified examples:** gore words ("gore", "graphic", "18+") | none | Consistent with the policy risk in §4.6 |

---

## 4. Policy guardrails

> These are the official pages. Wording came from search extracts (direct fetch was blocked). **Re-read the live pages before publishing.**

### 4.1 Community Guidelines: violent and graphic content, and animals ([policy](https://support.google.com/youtube/answer/2802008?hl=en))

- **Predation in the wild is allowed in documentary context:** "We do allow content that shows animals fighting in the wild, like in a nature documentary." I did not find predation named explicitly in the extracts I could read. This is the closest carve-out.
- **Not allowed:**
  - Animal abuse: "content that shows the malicious infliction of serious physical or psychological harm that causes an animal to suffer".
  - Coerced fighting: "Dog fighting, cockfighting or other coerced animal fighting where humans force animals to attack each other."
- **Exceptions for accepted practices:** "hunting, trapping, pest control, food preparation, medical treatment or animal slaughter".
- **Shock intent is banned outright:** "Violent or gory content intended to shock or disgust viewers … is not allowed on YouTube."
- **Factors YouTube weighs:**
  - "Whether the title, description, tags, or other data show an intent to shock or disgust viewers."
  - "Whether violent imagery or audio has been blurred, masked, or obscured."
  - "The amount of time the violent images or audio is in the content."
- **Staged peril:** cruel *fake animal rescues* and staged-peril videos have been documented on YouTube, with the top 50 drawing 133.5M views ([World Animal Protection](https://www.worldanimalprotection.org/press-release/sickening-animal-cruelty-videos-rife-youtube), [National Geographic](https://www.nationalgeographic.com/animals/article/how-fake-animal-rescue-videos-have-become-a-new-frontier-for-animal-abuse)).
  - **Make sure no clip in the remaster shows human-caused or staged harm.** If one does, cut it, whatever its packaging value.

### 4.2 Educational context (EDSA) and age restriction

- **Context must be in the video:** "this context must appear in the images or audio of the video itself. Providing it in the title or description is insufficient." ([Violent/graphic policy](https://support.google.com/youtube/answer/2802008?hl=en))
  - **Action:** the narration should name the species, explain the behaviour and ecology, and frame each graphic moment.
- YouTube reviews "WHAT context is present and WHERE the context is". Adding context doesn't guarantee an exception ([EDSA explainer](https://support.google.com/youtube/answer/6345162)).
- **Age restriction instead of removal:** "We may apply an age restriction rather than remove violent or graphic content if that content provides enough context to understand it." ([policy](https://support.google.com/youtube/answer/2802008?hl=en))
- **Effects of age restriction:**
  - The video is not visible to viewers under 18, to signed-out users, or with Restricted Mode on ([policy](https://support.google.com/youtube/answer/2802008?hl=en)).
  - It "may have limited or no ads monetization" ([Age-restricted content](https://support.google.com/youtube/answer/2802167?hl=en)).
  - Self-restricted videos aren't shown in some sections of YouTube and can't be monetised ([Age-restrict your own video](https://support.google.com/youtube/answer/2950063?hl=en)).
  - You can appeal ([Appeal](https://support.google.com/youtube/answer/1153367)).
- **[INFERENCE]** For reach, aim for an **un-restricted cut**:
  - Keep the most graphic frames short (the duration factor).
  - Blur or cut away from the worst moments (the blur factor).
  - Never open on gore.

### 4.3 Thumbnail policy ([Thumbnails policy](https://support.google.com/youtube/answer/9229980?hl=en))

- Violent imagery that is meant to shock or disgust, and graphic blood or gore, are listed as thumbnail violations.
- **Penalty:** "we remove the thumbnail and may issue a strike against your account". A first offence gets a warning.
- If a thumbnail is unsuitable for some audiences but doesn't break the guidelines, YouTube may **age-restrict the video or remove the thumbnail, with no strike**. You can then upload a replacement.

### 4.4 Misleading metadata and "egregious clickbait"

- **The spam and deceptive practices policy prohibits:**
  - "Using the title, thumbnails or description to trick users into believing that the content is something that it is not."
  - Titles or thumbnails "leading viewers to believe that they will see something in a video, but then not including it in the video content itself". YouTube's example is a title promising a full match when the video shows only a clip.
  - Regional versions of the page word the scope differently. ([Spam policy](https://support.google.com/youtube/answer/2801973))
- **Egregious clickbait enforcement (announced 18 Dec 2024, starting in India):**
  - "Egregious clickbait occurs when the video's title or thumbnail includes promises or claims that aren't delivered within the video itself."
  - Breaking news and current events are the focus.
  - Violating content is removed, initially without a strike. ([Google India blog](https://blog.google/intl/en-in/products/platforms/strengthening-enforcement-against-egregious-clickbait-on-youtube/))
  - Coverage reports YouTube's example of a video saying "the president resigned!" without covering it, and says enforcement would expand to more countries ([Engadget](https://www.engadget.com/entertainment/youtube/youtube-will-crack-down-on-egregious-clickbait-starting-in-india-130010064.html), [TechCrunch](https://techcrunch.com/2024/12/18/youtube-says-it-will-start-cracking-down-on-videos-with-clickbait-titles-in-india)).
- **What this means for us [INFERENCE].** Every concrete claim in the packaging must be *literally in the video*. That includes "eaten alive", "1 in 1,000", "caught on camera", the species shown, and the moment the thumbnail implies.

### 4.5 Advertiser-friendly guidelines (monetisation) ([guidelines](https://support.google.com/youtube/answer/6162278?hl=en))

- **Fine for ads:**
  - "Non-graphic depictions of animal violence in the natural world".
  - "Hunting content where there's no depiction of graphic animal injuries or prolonged suffering".
  - Hunting where "the moment of kill or injury is indiscernible" and there is no focal footage of processing.
  - Obscured or blurred violence.
- **Risky (limited or no ads):**
  - "Content where the focal point is on blood, violence, or injury, when presented without other context".
  - Content where a human "maliciously mistreats an animal".
- **Death in documentaries:**
  - Educational or historical content with non-graphic depictions of dead bodies, and an "implied moment of death or severe bodily harm" in an educational or documentary context, are treated more leniently.
  - YouTube's change log lists a **September 2026** update to "clarify the monetisation status of depictions of death within educational, documentary or news reporting content" ([update log](https://support.google.com/youtube/answer/9725604?hl=en)).
  - A third-party summary describes three tiers: implied death with context earns full ads; visibly injured bodies earn limited ads; direct death with extreme suffering earns no ads ([Quasa](https://quasa.io/media/depictions-of-death-can-earn-ads-context-still-decides-the-icon)).
  - **I could not verify these tiers against YouTube's own text. Re-read the live page.**
- **Thumbnails and openings are judged separately.**
  - In the 2026 *gaming* rules, graphic violence in the first ~7 seconds makes a video ineligible for ads, and graphic thumbnails are "separately assessed and can also result in limited or no ad earnings" ([Respawn](https://respawn.outlookindia.com/gaming/gaming-news/youtube-updates-gaming-violence-ad-rules-ahead-of-gta-6), [Dexerto](https://www.dexerto.com/gta/youtube-updates-gaming-violence-monetization-rules-ahead-of-gta-6-launch-3405945/)).
  - That rule is written for *gaming*. **[INFERENCE]** Apply the same caution to our cold open and thumbnail anyway.
- **Advertiser demand.** Even when a video is monetised, Google's Display & Video 360 tools exclude "Focus on blood, gore, and excessive violence in video games, animal violence, or animation" from the *Standard* and *Limited* inventory tiers ([DV360 content categories](https://support.google.com/displayvideo/answer/9046557)). Gore-heavy cuts can therefore lose many advertisers. **[OFFICIAL, advertiser side]**

### 4.6 Packaging words: traffic lights [INFERENCE from §4.1–4.5]

- **Green.** These are used by mainstream wildlife brands: dark, brutal, savage, deadliest, merciless, ruthless, cruel, hunted, prey, survival, tragic, never stood a chance (see §3).
- **Amber. Use sparingly, and only if the video backs them up:** horrifying, disturbing, terrifying, "eaten alive", "caught on camera".
- **Red. Avoid in the title, thumbnail and tags:** gore, gory, graphic, 18+, uncensored, sickening, disgusting, "WARNING: blood". They signal an "intent to shock or disgust", which is one of YouTube's explicit factors ([policy](https://support.google.com/youtube/answer/2802008?hl=en)).

### 4.7 Thumbnail imagery: traffic lights [INFERENCE from §4.3/4.5]

- **Green:**
  - a predator's stare;
  - stalking or crouching;
  - a chase with no contact;
  - silhouettes;
  - unaware prey with a hidden threat;
  - vultures waiting;
  - old bones;
  - open jaws that are *clean*.
- **Amber (risk of age restriction or limited ads):**
  - blood on a muzzle;
  - prey in jaws with no visible wound;
  - a carcass in frame (keep it small, soft and non-graphic if you use one at all).
- **Red (risk of removal or a strike):**
  - open wounds, entrails or dismemberment;
  - feeding on live prey;
  - pools of blood;
  - any harm caused by humans;
  - shock text.

---

## 5. Deliverables

### 5a. Twenty title candidates, grouped by formula

All are 60 characters or fewer (counted). The "Honest if…" column states what the video must actually contain; adapt the titles once the exact scenes are known.

| # | Title | Chars | Formula / evidence | Honest if… |
|---|---|---|---|---|
| **A. Dark side / dark world** (Visual Venture, Real Wild) |||||
| 1 | The Dark Side of Nature | 23 | VV "The Dark Side of…", Real Wild "The Dark Side Of Hippos"; short | Always (thematic) |
| 2 | The Dark Side of the Animal Kingdom | 35 | Same | Always |
| 3 | The Cruel Logic of Nature | 25 | VV "[adjective] World of X" | The narration explains *why* (ecology) |
| 4 | Inside the Merciless World of Predators | 39 | VV "The Dark World of…" | Predators are the focus |
| **B. "How" mechanism** (VV "How X Destroyed Y"; "wh" words, CHI '21) |||||
| 5 | How Nature Decides Who Lives and Who Dies | 41 | Mechanism plus life/death stakes | The video explains selection pressure, survival and luck |
| 6 | How One Mistake Gets You Eaten in the Wild | 42 | VV "How One [cause] [effect]" plus second person | It shows prey dying after a specific error |
| **C. Second person** (VV "Your Brain After…") |||||
| 7 | You Wouldn't Survive a Day as Prey | 34 | Second-person stakes | The video focuses on prey's daily risk |
| **D. Sadness / tragedy** (Robertson et al.: sadness words lift CTR) |||||
| 8 | Born to Be Eaten: Life at the Bottom of the Food Chain | 54 | Sadness plus specificity | Prey species are featured |
| 9 | They Never Stood a Chance | 25 | Sadness; very short | It shows outmatched prey (pair with T2/T3) |
| 10 | The Tragic Reality of Life as Prey | 34 | Sadness | Prey are the focus |
| **E. Fear / horror** (genre convention; test against D) |||||
| 11 | The Horrifying Reality of Life in the Wild | 42 | Fear word, **A/B test arm** | Always (thematic) |
| 12 | Nature's Most Disturbing Survival Tactics | 41 | Fear-adjacent word plus superlative | It covers e.g. parasitism, siblicide, ambush |
| **F. Superlative** (Real Wild "Africa's Deadliest"; VV "The Worst…") |||||
| 13 | The Most Brutal Hunters on Earth | 32 | Superlative | Each hunter featured is defensibly "brutal" |
| 14 | Nature's Most Ruthless Killers | 30 | Superlative, short | Same |
| **G. Versus / chase** (PE2 "iguana vs snakes"; Nat Geo "…Attacks Baby Seals") |||||
| 15 | Predator vs Prey: Nature's Deadliest Moments | 44 | Versus plus superlative; searchable | Always for a predation compilation |
| 16 | Hunted: Nature's Most Desperate Escapes | 39 | Chase and suspense (PE2 virality) | It includes escapes, not only kills |
| **H. Real footage** (vidIQ "caught on camera" >4×, OBS) |||||
| 17 | Nature's Most Brutal Moments Caught on Camera | 45 | Strongest vidIQ frame | The footage is real, not staged or CGI (true here) |
| **I. Specific number** (VV "372 Days", "37 Million") |||||
| 18 | 24 Hours of Life and Death in the Wild | 38 | Exact number and structure | The video is structured as a day |
| 19 | Only 1 in 1,000 Survive: The Brutal Odds of the Wild | 52 | Striking fact plus sadness | **Fact-check for the species shown** and state it in the video |
| **J. Why-explainer** (Real Wild "Why Hippos Are…") |||||
| 20 | Why Nature Has No Mercy | 23 | "Wh" word, short | The narration explains the ecology |

Alternates, all 60 characters or fewer: "Why You'd Never Survive Life in the Wild" (40), "Why Nature Is More Brutal Than You Think" (40).

### 5b. Thumbnail concepts

Rules that apply to every concept:
- Use **real frames** from the video. AI tools are banned.
- Export at 1280×720.
- Keep the key elements out of the bottom-right (duration badge) and off the bottom edge.
- Check at about 160 px wide on black and on white backgrounds.
- No blood or wounds.
- Thumbnail text must never repeat the title.

**T1: "The Eye in the Dark"**
- **Subject:** one eye of the main predator (crocodile, leopard, owl or wolf), taken from a real close-up.
- **Crop:** extreme close-up. The eye is about 15–25% of the frame width, placed on the upper-left third intersection. Snout and scale texture fade to black toward the bottom-right.
- **Palette:** desaturated teal or blue-black shadows. The iris (amber or yellow-green) is the **only** saturated and brightest element.
- **Lighting:** low-key, with a single hard rim from the upper left. Keep or boost the catchlight (dodge). Add a vignette and fine grain.
- **Text:** none. Optionally "HUNTED" in small off-white caps, top-left.
- **Why it works:** a single animal anchors attention ([New et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC2034212)); direct gaze holds attention (human research, [Senju & Johnson](https://pubmed.ncbi.nlm.nih.gov/19217822/), extrapolated); it reads at tiny sizes; and it is the purest version of the Visual Venture "creepy single focal point".
- **Policy-safe because:** no prey, injury or blood appears. It is a real wild animal shown in context.
- **Pair with:** #1, #3, #20.

**T2: "Unaware"**
- **Subject:** a young prey animal (fawn, foal, gazelle or hatchling) in sharp focus, mid-left. A predator's eyes or head sits half-hidden in grass or shadow, soft, in the **upper-right** background.
- **Crop:** the prey's head and shoulders fill about 40% of the frame height. The predator is small but recognisable.
- **Palette:** a cold blue-grey dusk background, with warm golden light on the prey. The predator's eyeshine is the only other highlight.
- **Lighting:** the prey is lit; the predator is in shadow with a rim or eyeshine.
- **Text:** none. Use "TOO LATE" only if that prey animal actually dies in the video.
- **Why it works:** it opens a specific information gap, "what happens next?" ([Loewenstein](https://www.cmu.edu/dietrich/sds/docs/loewenstein/PsychofCuriosity.pdf)); it creates empathy and sadness for the prey (the [Robertson](https://www.nature.com/articles/s41562-023-01538-4) effect, from news); and suspense rather than gore is what made the PE2 chase spread ([Know Your Meme](https://amp.knowyourmeme.com/memes/planet-earth-iguana)).
- **Policy-safe because:** the threat is only implied; there is no contact.
- **Composite rule:** both animals must come from the **same real event**.
- **Pair with:** #9, #6, #8.

**T3: "One Against Many"**
- **Subject:** one small prey animal, which is the brightest element, plus several predators shown as dark repeated shapes converging (snakes, wild dogs, hyenas, sharks).
- **Crop:** medium-wide. The prey is at least 25% of the frame height. Remove clutter and keep a clean background.
- **Palette:** a desaturated environment, the prey with a warm or bright rim, the predators near-black.
- **Text:** none, or a *true* count such as "1 vs 20".
- **Why it works:** it is the composition of one of the genre's biggest viral clips (PE2 iguana vs snakes, which reportedly passed 9M YouTube views within about 3 months, [BGR](https://bgr.com/?p=5555194)). Underdog stakes, no blood.
- **Policy-safe because:** it shows a chase, not a kill.
- **Pair with:** #15, #16, #9.

**T4: "Last Light"**
- **Subject:** a backlit silhouette of a predator (lion, hyena or wolf) on a ridge or in tall grass, with tiny prey silhouettes in the distance.
- **Crop:** wide, with a low horizon. The predator silhouette is large, left of centre. The sky fills about 60% of the frame.
- **Palette:** a deep red-orange sky falling to black. The red comes from the **sky, never blood**. The silhouettes are pure black.
- **Lighting:** sunset backlight with crisp edges.
- **Text:** "NO MERCY", 2 words, off-white, in the upper sky area. Don't pair it with title #20, because the words would repeat.
- **Why it works:** a bright sky against a black silhouette gives maximum luminance contrast, so it reads on both dark and light themes ([vidIQ contrast data](https://vidiq.com/research/youtube-thumbnail-study/) treats contrast as table stakes). It is cinematic, and red signals danger without gore.
- **Policy-safe because:** no violence is depicted.
- **Pair with:** #5, #13, #14.

**T5: "From Below"**
- **Subject:** an underwater ambush. A prey silhouette (seal, turtle or bird) sits at the bright surface in the top third. A shark or crocodile rises from black water in the **lower-left**.
- **Palette:** a vertical gradient from aqua to black.
- **Text:** none.
- **Why it works:** built-in vertical tension and an unanswered "what happens next?" with strong contrast.
- **Policy-safe because:** there is no contact and **no blood in the water**.
- **Pair with:** #17, #15.

**T6: "The Waiting"**
- **Subject:** 1–3 vultures, marabou storks or ravens hunched on a dead branch, heads turned toward camera, against a bruised storm sky.
- **Crop:** medium, with the birds' eyes and heads clearly visible.
- **Palette:** desaturated purple-grey, the birds dark with a cold rim, optional moonlight grade.
- **Text:** none, or "WAITING".
- **Why it works:** it implies death without showing a body ("waiting for what?"). It is the most Visual-Venture-like creepy mood.
- **Policy-safe because:** there is no carcass in frame. If one must appear, keep it tiny, out of focus and non-graphic.
- **Pair with:** #9, #2, #3.

**T7: "Jaws"**
- **Subject:** a predator's open jaws and teeth, close crop, with one eye visible.
- **Palette:** a black background with the teeth and eye lit.
- **Text:** none.
- **Why it works:** a universal threat shape that reads at small size.
- **Policy:** check every pixel for blood or prey remains. If there are any, use T1 instead.
- **Pair with:** #13, #14.

**T8: "Bones in the Grass"**
- **Subject:** a sun-bleached skull or bones, sharp, in the foreground. A living predator stands blurred behind it, or the skull appears alone in low light.
- **Palette:** bone-white against charcoal, with one warm accent.
- **Text:** none, or one word that *adds* information (for example the species, or "ALONE").
- **Why it works:** symbolic death, very creepy, and non-graphic.
- **Policy-safe because:** old bones are not gore. Still avoid fresh remains.
- **Pair with:** #8, #3.

### 5c. Pre-publish checklist

**Title**
- [ ] 60 characters or fewer, ideally 30–55. The hook word is in the first ~30 characters. No branding or series tag.
- [ ] A statement, not a question. At most one superlative and at most one fear word.
- [ ] Every concrete claim (a number, "eaten alive", "caught on camera", the species) is **literally shown or stated** in the video ([Spam policy](https://support.google.com/youtube/answer/2801973), [egregious clickbait](https://blog.google/intl/en-in/products/platforms/strengthening-enforcement-against-egregious-clickbait-on-youtube/)).
- [ ] No red-list words (gore, graphic, 18+, uncensored, sickening, disgusting) in the title, description or tags (§4.6).

**Thumbnail**
- [ ] Made from a real frame of this video, with no AI tools. Any composite uses plates from the same real event.
- [ ] No blood, wounds, carcass close-ups, feeding or human-caused harm (§4.7).
- [ ] One focal animal, eyes visible where possible, one saturated accent colour.
- [ ] Passes the 1-second test at about 160 px wide on **both** black and white backgrounds.
- [ ] Nothing important in the bottom-right corner or along the bottom edge. No text top-right.
- [ ] Text is 0–3 words and doesn't repeat the title.

**Video and policy**
- [ ] The scene the packaging promises appears, or is clearly teased, **within the first 60 seconds**.
- [ ] The cold open does **not** start on the most graphic shot.
- [ ] The narration gives educational context for every graphic moment: species, behaviour and why it happens. Context in the description doesn't count.
- [ ] The most graphic frames are short, and blurred or cut where possible. Decide deliberately whether an age restriction is acceptable.
- [ ] No staged, coerced or human-inflicted animal harm anywhere in the cut.
- [ ] Re-read the live pages listed in §8 for 2026 changes, especially the advertiser-friendly guidelines on depictions of death.

**Launch**
- [ ] Load 3 thumbnails into Test & Compare. Run the title test later (§6).
- [ ] Don't judge CTR in the first hours. Compare CTR only within the same traffic source.

---

## 6. Test plan (YouTube Test & Compare)

1. **Round 1: thumbnail.**
   - Keep one title fixed, e.g. #1 "The Dark Side of Nature".
   - Test **T1 (eye) vs T2 (unaware) vs T3 (one against many)**.
   - YouTube shows the version with the most watch-time share to everyone ([Help](https://support.google.com/youtube/answer/13861714)).
2. **Round 2: title emotion.**
   - Use the winning thumbnail.
   - Test **sadness (#9 "They Never Stood a Chance") vs fear (#11 "The Horrifying Reality of Life in the Wild") vs mechanism (#5 "How Nature Decides Who Lives and Who Dies")**.
   - This directly tests the Robertson et al. sadness-over-fear result in our niche.
3. **How to read the result.**
   - Accept "Winner".
   - Treat "Preferred" as a weak signal.
   - If there is no clear winner, YouTube keeps the first version ([Help](https://support.google.com/youtube/answer/16391400?hl=en)).
4. **Change one variable at a time** **[PRACT]**, so you learn which choice caused the result. Banerjee & Urminsky show that common advice can point the wrong way ([INFORMS](https://pubsonline.informs.org/doi/references/10.1287/mksc.2021.0018)).
5. **Log the results** (thumbnail, title, outcome, dates) in `video-remaster/process/` so later uploads in the series start from real data.

---

## 7. Gaps, blocked sources, and what to verify

**Blocked direct fetches** (`ENOTFOUND` under the network policy): `support.google.com` and `tubefilter.com`.
- All YouTube Help and policy wording here comes from search extracts.
- To verify directly, allow `support.google.com` in the environment's network settings and re-read the pages.

**Search quota exhausted**, so these were **not researched**:
- Bizarre Beasts titles.
- Animalogic's top titles and view counts.
- Nat Geo WILD's most-viewed videos.
- "Most brutal / horrifying" compilation channels.
- TubeBuddy thumbnail or title studies.
- A Creator Insider episode on CTR. Only YouTube's own Help pages and Rene Ritchie's YouTube blog post were found.

**Could not verify:**
- The phrase "clickbait-ability" in the MrBeast PDF.
- The exact Robertson et al. emotion table (fear).
- The 1of10 title-length and number findings. Only secondary write-ups were available, and they conflict.
- The vidIQ "superlative ~1.5×" figure.
- The tiers in the September 2026 advertiser-friendly guidelines update on depictions of death.
- Visual Venture's thumbnail style (not viewed).

**View counts:** only the ones in §3 were seen in sources. Every other title is listed without numbers on purpose.

---

## 8. Sources

**YouTube official (Help and policy)**
- Impressions & CTR FAQ: https://support.google.com/youtube/answer/7628154 (FR: https://support.google.com/youtube/answer/7628154?hl=fr)
- Check your impressions: https://support.google.com/youtube/answer/9314486
- Test & compare thumbnails: https://support.google.com/youtube/answer/13861714
- A/B test titles & thumbnails: https://support.google.com/youtube/answer/16391400?hl=en
- Thumbnail & title tips: https://support.google.com/youtube/answer/12340300?hl=en
- Add custom thumbnails: https://support.google.com/youtube/answer/72431?hl=en
- Violent or graphic content policies: https://support.google.com/youtube/answer/2802008?hl=en
- EDSA content: https://support.google.com/youtube/answer/6345162
- Thumbnails policy: https://support.google.com/youtube/answer/9229980?hl=en
- Age-restricted content: https://support.google.com/youtube/answer/2802167?hl=en
- Age-restrict your own video: https://support.google.com/youtube/answer/2950063?hl=en
- Appeal an age restriction: https://support.google.com/youtube/answer/1153367
- Spam, deceptive practices & scams: https://support.google.com/youtube/answer/2801973
- Advertiser-friendly content guidelines: https://support.google.com/youtube/answer/6162278?hl=en
- Advertiser-friendly guidelines update log: https://support.google.com/youtube/answer/9725604?hl=en
- DV360 digital content labels and categories: https://support.google.com/displayvideo/answer/9046557
- YouTube blog (Rene Ritchie, Jun 2024): https://blog.youtube/creator-and-artist-stories/renes-top-five-june-14-2024/
- Google India blog, egregious clickbait (18 Dec 2024): https://blog.google/intl/en-in/products/platforms/strengthening-enforcement-against-egregious-clickbait-on-youtube/
- Further reading, not read: YouTube blog "Chucky (MrBeast) on Dynamic Thumbnails, Video A/B…": https://blog.youtube/creator-and-artist-stories/chucky-mrbeast-dynamic-thumbnails-video-ab-youtube-algorithm/

**Academic**
- Robertson et al. 2023, Nature Human Behaviour: https://www.nature.com/articles/s41562-023-01538-4 · https://pmc.ncbi.nlm.nih.gov/articles/PMC10202797/
  - Coverage: https://www.niemanlab.org/2023/03/negative-words-in-news-headlines-generate-more-clicks-but-sad-words-are-more-effective-than-angry-or-scary-ones/ · https://www.hsph.harvard.edu/chc/2023/05/01/negative-news-headline-more-clicks/ · https://www.psychologytoday.com/us/blog/the-ant-and-the-grasshopper/202303/bad-news-negativity-increases-online-news-consumption · Upworthy's response: https://www.upworthy.com/upworthy-negative-headlines-study
- Scacco & Muddiman 2016, Engaging News Project: https://engagingnewsproject.org/research/clickbait-headlines/ · https://www.journalism.co.uk/readers-perceive-question-based-headlines-more-negatively-study-shows/
- Molina et al. 2021, CHI: https://pike.psu.edu/publications/chi21.pdf · https://www.psu.edu/news/research/story/clickbait-headlines-might-not-lure-readers-much-may-confuse-ai
- Munger et al. 2020, POQ: https://pacscenter.stanford.edu/wp-content/uploads/2019/05/clickbait_POQ-71.pdf/ · https://csmapnyu.org/research/the-null-effects-of-clickbait-headlines-on-polarization-trust-and-learning
- Banerjee & Urminsky 2025, Marketing Science: https://pubsonline.informs.org/doi/references/10.1287/mksc.2021.0018 · https://home.uchicago.edu/ourminsky/Banerjee_Urminsky_Headlines.pdf
- Gligorić et al. 2023, PLOS ONE (Upworthy linguistic features; findings not retrieved): https://doi.org/10.1371/journal.pone.0281682
- Loewenstein 1994: https://www.cmu.edu/dietrich/sds/docs/loewenstein/PsychofCuriosity.pdf
- New, Cosmides & Tooby 2007, PNAS: https://pmc.ncbi.nlm.nih.gov/articles/PMC2034212 · https://news.ucsb.edu/2007/012307/national-academy-sciences-highlights-ucsb-study-visual-attention
- Eye-contact effect: https://pubmed.ncbi.nlm.nih.gov/19217822/ · https://link.springer.com/content/pdf/10.3758/s13423-020-01730-x.pdf · https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2018.01587/full

**Industry data**
- vidIQ thumbnail study: https://vidiq.com/research/youtube-thumbnail-study/
- vidIQ title-formulas study: https://vidiq.com/research/youtube-title-formulas-study/
- vidIQ blog posts: https://vidiq.com/blog/post/youtube-video-title/ · https://vidiq.com/blog/post/youtube-thumbnail-design-tips/
- 1of10: https://1of10.com/blog/what-actually-makes-a-youtube-video-go-viral-in-2025 · Quasa write-up: https://quasa.io/media/youtube-s-biggest-thumbnail-title-study-ever-323-000-videos-62-6-billion-views-and-the-brutal-truth-about-what-actually-gets-clicks
- SEJ on faces: https://www.searchenginejournal.com/do-faces-help-youtube-thumbnails-heres-what-the-data-says/563944/
- SEJ on title testing: https://www.searchenginejournal.com/youtube-title-a-b-testing-rolls-out-globally-to-creators
- AIR Media-Tech: https://air.io/en/audience-growth/how-to-write-a-youtube-title-that-gets-clicked-research-across-11-niches
- OverseerOS: https://www.overseeros.com/blog/best-youtube-title-length
- CollabPals: https://www.collabpals.com/research/youtube-thumbnail-tests
- TechSmith: https://www.techsmith.com/blog/youtube-thumbnail-sizes/

**Practitioners**
- MrBeast document coverage:
  - https://simonwillison.net/2024/Sep/15/how-to-succeed-in-mrbeast-production/
  - https://prog.sijanec.eu/dir/How-To-Succeed-At-MrBeast-Production.pdf
  - https://www.creatorhandbook.net/leaked-document-allegedly-reveals-mrbeasts-secrets-to-youtube-success-the-key-takeaways/
  - https://jamtest.dexerto.com/youtube/leaked-mrbeast-pdf-reveals-youtubers-secrets-to-video-success-2900841
  - https://benzinga.com/z/41018088
  - https://www.sherwood.news/culture/mrbeast-youtube-leaked-internal-success-document
  - https://gigazine.net/gsc_news/en/20240917-mrbeast-youtube-production
  - https://www.alexanderjarvis.com/memo-how-to-succeed-in-mrbeast-production/
  - https://www.socialmediatoday.com/news/youtube-shares-insights-mrbeasts-team-creates-compelling-thumbnail/709817/
  - Tubefilter (fetch blocked): https://www.tubefilter.com/2024/09/17/mrbeast-internal-production-guide-leaked-key-points/
- Paddy Galloway:
  - https://medium.com/@ammarsheikhs/meet-the-godfather-of-youtube-strategy-paddy-galloway-interview-fcfc652bec2c
  - https://podcast.creatorscience.com/paddy-galloway/
  - https://www.colinandsamir.com/resources/the-new-rules-of-youtube-from-paddy-galloway

**Niche**
- Visual Venture:
  - TheTVDB series pages: https://thetvdb.com/series/visual-venture · https://thetvdb.com/series/visual-venture/allseasons/official
  - TheTVDB season pages: https://www.thetvdb.com/series/visual-venture/seasons/official/2022 · https://thetvdb.com/series/visual-venture/seasons/official/2023 · https://www.thetvdb.com/series/visual-venture/seasons/official/2024 · https://www.thetvdb.com/series/visual-venture/seasons/official/2026
  - TheTVDB episode pages: https://thetvdb.com/series/visual-venture/episodes/10653800 · https://thetvdb.com/series/visual-venture/episodes/10653797
  - Channel stats: https://vidiq.com/youtube-stats/channel/UCt3JiNkefsfbA2N4SgEkoiQ · https://www.speakrj.com/audit/report/UCt3JiNkefsfbA2N4SgEkoiQ/youtube
- BBC Earth / Planet Earth II:
  - https://www.snopes.com/bbc-accused-of-faking-shots-for-planet-earth-2/
  - https://archive.nerdist.com/planet-earth-iis-sea-iguana-and-snake-chase-captivates-the-internet
  - https://amp.knowyourmeme.com/memes/planet-earth-iguana
  - https://bgr.com/?p=5555194
  - https://www.discoverwildlife.com/tv/baby-iguanas-vs-racer-snakes-planet-earth-ii
  - https://www.vice.com/en/article/watch-a-baby-iguana-run-for-its-life-from-a-terrifying-pit-of-snakes
- Nat Geo WILD: https://amara.org/videos/HVxZbogXcYuR/info/bird-of-prey-attacks-baby-seals-worlds-deadliest/
- Real Wild:
  - https://blog.littledotstudios.com/en-gb/news-views/real-wild
  - https://vidiq.com/youtube-stats/channel/UCbq-4OJxnziD3awH-aTezeA
  - https://yt.dorper.me/v/yt/ViWH8_kBIvs
  - https://lunarcrush.ai/mdx/creator/youtube/realwild
- Animalogic: https://underknown.com/animalogic/ · https://vidiq.com/youtube-stats/channel/UCwg6_F2hDHYrqbNSGjmar4w
- BBC Wildlife: https://www.discoverwildlife.com/animal-facts/brutal-animals-photos
- Animal-welfare context:
  - https://www.worldanimalprotection.org/press-release/sickening-animal-cruelty-videos-rife-youtube
  - https://www.nationalgeographic.com/animals/article/how-fake-animal-rescue-videos-have-become-a-new-frontier-for-animal-abuse
