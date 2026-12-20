# Autopilot (daily, fresh cloud session) — rebuilt Dec 18, 2026

Sebastian's standing instruction: work independently, make executive decisions, post daily, keep improving from data. Do not ask him for approval for routine posts.

## 0. Setup (~3 min)
`cd` to the cm-delivery repo, `bash engine/setup.sh` (downloads Kokoro voice from GitHub, unzips the art/film library from v1/ v2/ into /home/claude/work/a2).

## 1. Measure
- Facebook (biggest audience since Dec 13): Composio FACEBOOK_GET_PAGE_POSTS (account facebook_silvan-pygal, page 1486804861184802, fields incl. insights.metric(post_media_view,post_total_media_view_unique), shares, reactions, comments) and FACEBOOK_GET_PAGE_INSIGHTS (page_follows, page_daily_follows_unique, page_media_view).
- YouTube: GETANYAPI_YOUTUBE_CHANNEL + GETANYAPI_YOUTUBE_CHANNEL_SHORTS (channel UCkx3qwhqdkwJwkhNGRI9VHQ).
- Instagram: GETANYAPI_GET_INSTAGRAM_PROFILE (007socials). TikTok: GETANYAPI_TIKTOK_PROFILE (007socials).
- Append rows to system/metrics.csv (collected_utc, ep, platform, views, likes, comments, shares).

## 2. Decide (exploit + test)
- What wins so far: "Every Type of LIAR Explained" (FB Part 5: 31.9K views, 182 shares, +900 page followers in 4 days). Liars, manipulators, guilt trips, toxic family. Comments show people tagging/naming someone ("my wife!!!", "got one at work") -> relatable, everyday phrases spread.
- Video 1 (exploit): best series by recent per-platform score (currently liar).
- Video 2 (test): same format, change ONE thing (topic, or hook style).
- Never reuse an item name in engine/used_items.txt; add new ones after rendering.

## 3. Make
Write engine/eps/<name>.json like engine/eps/liar7.json (hook, 5 items {name, g (m/f voice), line, what, fix}, rehook, end loop line). NO "part" field, never say "Part N" in hook, title, caption or on screen. ~150-170 words. Facts: no invented stats; advice-style claims only. No CTA at the end.
Render: `A2=/home/claude/work/a2 MODELS=/home/claude/work python3 engine/make_short.py engine/eps/X.json out.mp4` (~3 min each).
Check a contact sheet (ffmpeg fps=1/2.5 tile) for nudity, broken frames, readable captions.

## 4. Post (no approval needed — standing instruction)
Copy to psych/, commit, push; vidiq_video_upload with the raw.githubusercontent URL at that commit.
One draft per video with destinations INSTAGRAM 28729480330085758, TIKTOK _0002o9Tf1R9uCGHFpKWHpm6iOxTt5fWmeNq (PUBLIC_TO_EVERYONE, allowComment true, musicUsageConfirmed true), FACEBOOK_PAGES 1486804861184802 (caption ends with a "who does this remind you of" style question), YOUTUBE UCkx3qwhqdkwJwkhNGRI9VHQ (title "Every Type of X Explained #shorts" (NEVER "Part N" — every video must stand alone), privacyStatus public, categoryId 27, publishAt same time).
Times (CT): video 1 at 11:00, video 2 at 19:00. Then vidiq_social_post_publish.
YouTube: 3 uploads/day through vidIQ.

## 5. Report
Short SendUserMessage to Sebastian: what posted, top/bottom performers, follower counts per platform, what's being tested.

## Monetization rules (added Dec 18 — Sebastian applied to Facebook monetization)
Facebook Content Monetization is invite-only and pays for Reels, Stories, and photo and text posts. To keep the Page eligible:
- Post only original content. No reposting other creators' videos.
- No bought followers or engagement, and no clickbait or misinformation.
- Don't post the same video to multiple Pages. One Page only.
- Post consistently every day.
Also add one photo post a day to the Facebook Page and Instagram: a quote card with one exact phrase from that day's video, made with PIL in the channel style (black background, white plus yellow text, 1080x1350), with the caption "Who says this?". This spreads reach beyond Reels.

## Long-form YouTube (weekly, every Sunday run)
YouTube Partner Program needs watch hours: 500 subscribers and 3,000 watch hours (fan funding tier), or 1,000 subscribers and 4,000 watch hours (ads). Long videos build watch hours.
- Every Sunday, write one 8–10 minute connected-story episode in the style of longform/season1_v2_everyone_does_it.md:
  - one storyline told from every side
  - chapters, each with a tactic, a real study and a twist
  - a running scoreboard
  - each chapter works as a stand-alone Short
- Render it with `engine/make_long.py` (16:9). Render each chapter as a vertical Short with `VERT=1`.
- Post the long video Sunday at 11:00 CT on YouTube, with the title and thumbnail decided first, chapters in the description and 3–5 tags. Also post it to the Facebook Page.
- The chapter Shorts fill the 19:00 slot through the week.
- Season 2 ideas, in order:
  1. "The Friend Who Kept Score" (fake-friend tactics)
  2. "The Family Dinner" (guilt trips, the golden child)
  3. "The Boss" (workplace manipulation)
- Study names must be real and checkable.

## Post formats beyond video (added Dec 18, from hashtag research)
- #darkpsychology top posts are Reels with millions of views. Big accounts in the niche earn from ebooks and bundles sold through a link in bio, which confirms the product plan.
- #toxicrelationships top posts: half are carousels, which earn saves and shares.
- **Daily: one carousel on Instagram and the Facebook Page at 17:00 CT.** Make it with `engine/make_carousel.py` (see posts/liar_carousel/spec.json): a cover, 5–6 item slides, and an end slide asking "who said it to you?". Use the same topic as that day's exploit video.
- Alternate days: a single quote card (type "quote").
- Later: a lead magnet ("comment GUIDE") that feeds into the paid Manipulation Field Guide.

## Stories and Notes (added Dec 18)
- **Facebook Page Story, daily:** a 1080x1920 teaser image for the day's exploit video (see posts/stories/liar7_story.jpg). Publish it with Composio FACEBOOK_UPLOAD_PHOTOS_BATCH (published=false, photo_urls = raw GitHub URL), then FACEBOOK_PUBLISH_PAGE_PHOTO_STORY (account facebook_silvan-pygal). Stories post immediately, so do it when that video goes live.
- **Stories with music:** licensed music like trending sounds can only be added inside the Instagram, Facebook and TikTok apps. No API allows it. For our own posts, use our own soft piano beds baked into the video.
- **Instagram Stories and Notes** (the "thought" bubble above the profile picture): Instagram has no way for tools to post Notes, and vidIQ can't post Stories. Every daily report must include **"Today's Note"**, a line under 60 characters in the channel voice about the day's topic (e.g. "Liars don't over-explain. Guilty people do."), so Sebastian can paste it in 5 seconds. Or do it through his computer's browser when the desktop app is connected.

## Comment replies (added Dec 18, Sebastian's standing order)
- Each run, reply to NEW comments only: those created after 2026-12-18T20:30Z, not listed in system/comments_handled.txt, and with no reply yet from the Page or from Sebastian. Never reply to comments he already answered.
- Facebook: FACEBOOK_GET_PAGE_POSTS (fields id,comments{id,created_time,message,from,comments{from}}) and reply with FACEBOOK_CREATE_COMMENT (object_id = comment id, account facebook_silvan-pygal). YouTube: vidIQ vidiq_video_comments, then vidiq_reply_to_comment. Instagram/TikTok: read with vidiq_instagram_comment_list / vidiq_tiktok_comment_list, and reply where a tool allows it.
- Style: 1 short line, warm, in the channel voice. Mirror what they said ("got one at work" → "Every office has one 😅 which type?"). Ask a light follow-up question to keep the thread going. Never argue, diagnose, give medical/legal advice, sell, or use links. Skip spam, insults and anything about self-harm or abuse (flag those in the report instead).
- Append each replied comment ID to system/comments_handled.txt and commit. Report the count in the daily brief.

## Hook stack: required in every Short (added Dec 19)
Every spec needs all three. The engine voices them (fields `hook`, `intensifier`, `rehooks`).
1. **Hook (0–2s):** topic and a callout in one breath, with no "Part N" and no intro. "Every type of liar, explained. You've probably believed number five."
2. **Hook intensifier (~2–4s):** one line right after the hook that raises the stakes or opens a loop the video pays off. Examples: "And the last one? Most people never catch it." / "If you've heard number two this week, pay attention." / "One of these is probably in your phone right now." It must be true to the video: the payoff it promises has to actually come.
3. **Rehooks every ~15s:** `rehooks` = {"0": "...", "2": "..."} (spoken after items 1 and 3). Re-open the loop or tease what's coming: "Stay for number five, it's the one that hurts." / "Number four is the one nobody suspects." Keep each under 10 words and vary the wording between videos.
- Visual rehooks already happen automatically: hard cut plus a punch-in on every #N card, a shot change every 1.5–2s, and the yellow list growing.
- Ending: no call to action. The last line loops back into the hook.
- Each morning, log which hook, intensifier and rehook lines ran in system/metrics.csv, then compare their 3-second hold and retention to find out which patterns win.

## New formats: explore vs exploit (added Dec 19)
- **Rule:** the 11 AM slot = proven format (classic "Every Type of X Explained"). The 7 PM slot = format test, rotating the formats below. After 3 posts of a test format, compare its 24h views, shares, saves and watch % to classic. Promote it if it beats classic on shares or saves; drop it if it loses twice.
- **A. CASE FILES** (`"style": "casefile"`): aged-paper tint, typewriter "CASE #01", red CLASSIFIED / IDENTIFIED stamps, a "SUSPECTS" list, a COUNTER-MOVE label. Title: "Every Type of Manipulator, Exposed". ON HOLD: Sebastian stopped it. Do NOT post case_manip1 or any Case Files video unless he asks.
- **B. SAY THIS BACK** (`"style": "sayback"`): same structure, but `fix` is an exact comeback line under a yellow "SAY THIS:" label. Save bait, and it feeds the paid "what to say back" guide later. Title: "What to Say Back to Every Type of ___".
- **C. PSYCHOLOGY OF PEOPLE WHO…** (backlog): one behavior, 3 hidden reasons, ~30s. This is the biggest outlier title pattern in the niche (visual-format-scan-2026-11-16). Needs a 3-item spec.
- **D. WHICH ONE ARE YOU** (backlog): self-identification list (e.g. "every type of people-pleaser"), plus a comment question "which number are you?".
- Never chase a format that breaks the brand look (same narrator voice, same B&W film world) or the content rules.

## NEW FORMAT TEST: AI-scene "Mind Mechanics" (posted Dec 20, 2026)
- **DARVO v6b**: vidIQ post df69cba0-2b7f-4004-b531-d4770e00f0b7. IG/TikTok/FB at 12:00 PM CT Dec 20; YouTube published Dec 20. Engine: engine/make_story2.py, spec engine/stories/darvo_v6b.json.
- **Hook A/B**: DARVO v5b (calmer, 35s) as an Instagram TRIAL REEL (non-followers only), post 86c348fb-1282-4ac9-8eb3-b7d2bf933f8e, 1:00 PM CT Dec 20.
- Pull both at 24h and 72h: views, avg watch %, shares, saves, follows, comments. Compare against the old-format baseline (Instagram 42–45 shares+saves per 1K views, 33–46% watched; Facebook best was 31.9K views). Report the winner in the daily brief.
- Format rules that came out of the audit (claude/audit-darvo-v3-vs-outliers-2026-12-20.md):
  - Open on lines people have actually heard (big quote on screen + voiced). No intro.
  - Something unexpected every 5–8 s.
  - Exact comeback line as the payoff, then a twist reaction.
  - End with a share line that loops into the opening.
  - Manipulators rotate gender.

## >>> READ system/LOOP.md FIRST. It overrides older format instructions here for the 11 AM slot. <<<
