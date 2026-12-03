# How we turn data into better videos

Written Dec 3, 2026. Based on how paid-ad creative teams, YouTube's own analytics guidance and Instagram's ranking signals say to learn from video performance.

## 1. Measure the right outcome
The platforms push videos that people **watch, rewatch and send**:
- **Instagram:** watch time and completion, then sends per reach, then likes per reach (Mosseri, via SocialPilot 2026).
- **YouTube Shorts:** "viewed vs swiped away" and retention.

**Our score** compares each video to *our own account's* typical result, never to the outside world:
- **Now** (free data): 60% log(views) z-score + 40% like-rate z-score, per platform. Instagram is weighted 0.5, TikTok 0.3, YouTube 0.2.
- **From Dec 16** (vidIQ credits return): add watched %, skip rate, shares per view and saves per view, which are the real ranking signals. Shares and watched % get the most weight.
- **Only videos at least 36 hours old** are judged, because early numbers lie.

## 2. Break every video into its parts (creative tags)
Creative teams group performance by *element*, not by whole video. We control the production, so our tags are exact. Each video gets one value for each layer:

| Layer | Tags | What it predicts |
|---|---|---|
| **Hook** | first-line style, words before the first value, on-screen title | swipe-away / skip rate |
| **Message** | topic (liar, gaslighting…), item style (exact phrases vs "types"), emotional angle | likes, sends |
| **Format** | length, pacing (words/sec), rehook position, loop | watched %, rewatches |
| **Visual** | art vs film-clip ratio, title-card style, cut rate | hook rate |
| **Audio** | voice, music bed, sound effects level | hold rate |
| **Delivery** | post time (Central), weekday, platform | reach |

Tags live in `tags.csv`. Each day's numbers are added to `metrics.csv`.

## 3. Estimate each part's effect honestly
- Average the score for every tag value.
- **Small samples get shrunk toward average:** effect = sum of scores ÷ (videos + 3). One lucky video can't make a rule.
- **A rule needs evidence:** only treat a tag as proven when it beats average across 10 or more videos (creative-testing rule of thumb).
- **Pair "near twins":** two videos identical except one tag are the clearest evidence of that tag's effect.
- **Diagnose with two numbers together:**
  - Many swipes but good hold means fix the **hook**.
  - Good hook but low watched % means fix the **body**: pacing, rehooks, payoff.

## 4. Decide the next videos: exploit plus explore
- **Video 1 (exploit):** the best-known value in every layer.
- **Video 2 (explore):** identical to video 1 except **one** tag. The tag changed is the least-tested layer, or the one with the closest race. This is a simple multi-armed bandit: keep winning while we keep learning.
- **Retire** any tag value scoring below -0.5 across 3 or more videos (for example, holiday themes).

## 5. Fixed quality rules (never tested away)
- Soft audio only, no booms.
- No call to action at the end; seamless loop instead.
- 5 hashtags at most.
- Real facts and studies only; no invented stats or quotes.
- No nude paintings.
- No broken film clips; scan before rendering.
- No photos of real public figures.

## 6. The goal
- **10,000 TikTok followers**, which unlocks Creator Rewards.
- **YouTube Partner Program thresholds:** 1,000 subscribers plus 10M Shorts views in 90 days, or 4,000 watch hours. These rise to 20M views or 8,000 hours on Feb 1, 2027.
- **Tracked daily in `formula.md`.**
- **The "formula"** is the table of tag effects. As it fills in, it predicts a new video's score before we make it.

Sources:
- [Segwise creative tag analytics framework](https://segwise.ai/blog/creative-tag-analytics-framework)
- [YouTube Help: key moments for audience retention](https://support.google.com/youtube/answer/9314415?hl=en)
- [SocialPilot: Instagram Reels algorithm 2026](https://www.socialpilot.co/blog/instagram-reels-algorithm)
- [vidIQ: Shorts algorithm](https://vidiq.com/blog/post/youtube-shorts-algorithm/)
- [LOLA: LLM-assisted content experiments (arXiv)](https://arxiv.org/pdf/2406.02611)
