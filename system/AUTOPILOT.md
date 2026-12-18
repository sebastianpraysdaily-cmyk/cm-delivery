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
Write engine/eps/<name>.json like engine/eps/liar7.json (hook, 5 items {name, g (m/f voice), line, what, fix}, rehook, end loop line, part). ~150-170 words. Facts: no invented stats; advice-style claims only. No CTA at the end.
Render: `A2=/home/claude/work/a2 MODELS=/home/claude/work python3 engine/make_short.py engine/eps/X.json out.mp4` (~3 min each).
Check a contact sheet (ffmpeg fps=1/2.5 tile) for nudity, broken frames, readable captions.

## 4. Post (no approval needed — standing instruction)
Copy to psych/, commit, push; vidiq_video_upload with the raw.githubusercontent URL at that commit.
One draft per video with destinations INSTAGRAM 28729480330085758, TIKTOK _0002o9Tf1R9uCGHFpKWHpm6iOxTt5fWmeNq (PUBLIC_TO_EVERYONE, allowComment true, musicUsageConfirmed true), FACEBOOK_PAGES 1486804861184802 (caption ends with a "who does this remind you of" style question), YOUTUBE UCkx3qwhqdkwJwkhNGRI9VHQ (title "Every Type of X Explained Part N #shorts", privacyStatus public, categoryId 27, publishAt same time).
Times (CT): video 1 at 11:00, video 2 at 19:00. Then vidiq_social_post_publish.
YouTube: 3 uploads/day through vidIQ.

## 5. Report
Short SendUserMessage to Sebastian: what posted, top/bottom performers, follower counts per platform, what's being tested.
