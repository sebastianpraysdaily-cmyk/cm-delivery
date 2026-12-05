# Daily routine (runs every morning at 8:30 AM Central, no prompting needed)

Standing instruction from Sebastian, Dec 3, 2026: "I want you to work on your own independently, improving each time, run executive decisions and posting them." He also said to take analytics, human behavior, visuals, audio, hooks and rehooks into account. Read METHOD.md first.

## 1. Measure (about $0.002 on Composio)
- Instagram: GETANYAPI_INSTAGRAM_USER_REELS with handle `007socials` (returns views, likes, comments).
- YouTube: GETANYAPI_YOUTUBE_CHANNEL_SHORTS with channel_id `UCkx3qwhqdkwJwkhNGRI9VHQ`, sort `latest`.
- From Dec 16 (vidIQ credits renew): also vidiq_instagram_my_post_analytics and vidiq_tiktok_my_post_analytics, for watched %, skip rate, shares and saves.
- Match each post to its `ep` by caption or title, then append rows to `metrics.csv`.

## 2. Learn
- Run `python3 analyze.py`, which rewrites `formula.md`.
- Read the hook and body diagnosis. If watch data exists: a high skip rate means fix the hook; a low watched % means fix pacing and rehooks.

## 3. Decide two videos
- **Video 1 (exploit):** the best value in every layer of `formula.md`.
- **Video 2 (test):** the same as video 1, but change one tag (the least-tested layer).
- Add both videos to `tags.csv` before rendering, with all the columns filled in.
- Retired values: holiday themes. Never repeat an item title already used; check episodes.json.

## 4. Make
Pipeline is at `/home/claude/stoic`:
1. Write the script into episodes.json using the generator pattern in `system/generator_template.py` (copy it, replace the ep() calls and the pools; render loop: `system/run_template.sh` with the new ep ids). Fields: hook, tag, music, h1, h2, 5 items (name, gender, line, what, fix), mid rehook, loop end.
2. Make the shots file.
3. Run `vo2.py EP`, then `build2.py EP`, then `node render2.js EP`. Keep `"soft": true` set.

Checks before posting:
- Make a contact sheet (1 frame every 2 seconds) and look at it.
  - No nudity. Never use `paris`.
  - No broken clips. If render.log shows `ENOENT fr/N`, swap out shot N's film clip and retire that clip.
  - Captions readable.
- Length should be 57–62 seconds.
- Copy each video to `cm-delivery/psych/`, commit and push.
- Upload using the raw URL at that commit hash.
- Free disk afterwards: delete only this run's `eps/EP/fr` folders. Never touch old videos without asking Sebastian.

## 5. Post
Use vidIQ. Accounts:
- IG `28729480330085758`
- TikTok `_0002o9Tf1R9uCGHFpKWHpm6iOxTt5fWmeNq` (PUBLIC_TO_EVERYONE, comments on, music confirmed)
- YouTube `UCkx3qwhqdkwJwkhNGRI9VHQ` (public, title ending in "#shorts")
- Facebook Page `1486804861184802` ("007socials", connected Dec 5). Post every new video here too, at the same slot as Instagram. Old winners already fill a 3:00 PM CT Facebook slot through Dec 12.

Captions: hook sentence plus 5 hashtags at most. No call to action.

Times:
- Video 1 at **11:00 AM CT**, video 2 at **7:00 PM CT**. Data so far: 11:00 is our best slot, and YouTube posts made after 11 PM get almost no views.
- Instagram and TikTok: set per-destination publishAt, then publish only those two publicationIds.
- YouTube: vidIQ ignores publishAt and goes live immediately. Create a send_later for each slot time that publishes only the YouTube publicationId. If it complains about publishAt, set it to null with privacyStatus public.
- Free plan allows 3 YouTube uploads per day; the count resets at 08:00 UTC.

## 6. Report
Send Sebastian one short message covering:
- what posted today and the times
- yesterday's top and bottom video with their scores
- the one thing being tested
- progress toward the goal (followers, YouTube views)

## 7. Keep the loop alive
Last step every run: schedule tomorrow's 8:30 AM CT run with send_later. The message says "Daily content run: follow system/DAILY_ROUTINE.md in cm-delivery." If anything fails, still schedule tomorrow and tell Sebastian what broke.

## Extra data source: the dashboards Sebastian is signed into (added Dec 3)
The built-in browser (`mcp__remote-devices__Claude_Browser__*`) has Sebastian signed in to:
- **YouTube Studio:** studio.youtube.com/channel/UCkx3qwhqdkwJwkhNGRI9VHQ. Read each Short's "Average percentage viewed" and "viewed vs swiped away" from video insights.
- **Instagram:** use the Professional dashboard / insights per reel to read watch time, shares, saves and skip rate.

TikTok isn't signed in yet: his account was locked for too many attempts on Dec 3.

These sites may need approval each time. Call request_access with scope "site" first. If the computer is offline or approval doesn't come, skip this step and use the GetAnyAPI numbers.

Add these numbers as extra columns in metrics.csv (`watched_pct`, `swiped_pct`, `shares`, `saves`). analyze.py should weight them heavily once at least 5 videos have them.

## SEO and packaging rules (added Dec 5, from research; see project doc longform-packaging-seo.md)
- **Titles:** under 55 characters, with the key words first. Keep our proven "Every ___ Explained" format. The title should open a question, not just label the topic.
- **Search phrase:** say it out loud in the first 3 seconds (YouTube reads the transcript), put it in the first line of the description, and show it as on-screen text in the hook.
- **Tags:** only 3 to 5 honest ones, plus common misspellings. YouTube's own help page says tags play only a minimal role.
- **Long-form:**
  - Chapters starting at 0:00, at least 3, each named the way people search for it.
  - Check auto-captions in YouTube Studio and fix any wrong words.
  - Thumbnails:
    - pass the 50% test (main text and image still readable in the top half, since TV crops the bottom)
    - one subject, at least 50% empty space, only black, white and yellow
    - make viewers wonder and feel something, not just show the topic
- **Change a title** if both click rate and impressions are below average 24 hours after posting. Otherwise wait for the channel's usual pickup window.

## Long-form + chapter Shorts (added Dec 5)
- Season 1 "He Was Perfect. That Was the First Red Flag." goes live Dec 5 at 11:00 CT on YouTube and Facebook. The URL gets written to longform/LIVE.md.
- The 8 chapter Shorts (`psych/s1_chapters/short_ch1..8.mp4` in this repo) take the 7:00 PM slot, one per day starting Dec 6, on IG, TikTok, YouTube and Facebook. Order: ch3 (sister), ch6 (Maya's turn), ch4, ch1, ch5, ch7, ch2, ch8. Caption: chapter hook + "Full story: He Was Perfect. That Was the First Red Flag. (on YouTube)". No spoken call to action.
- The daily exploit/test pair moves to 11:00 AM plus one extra on days with room. YouTube allows 3 uploads a day.
- Score each platform separately; topic preferences differ by platform.
