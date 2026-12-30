# The improvement loop (Mind Mechanics format). Read by the daily autopilot.
Goal: every video beats the last one on the numbers, one change at a time, until there's a repeatable formula.

## DAILY (5:47 AM CT run)
1. **Measure.** Pull every post from the last 3 days on all 4 platforms: views, avg watch %, 3s hold (where available), shares, saves, comments, follows. Append one row per post per platform to system/metrics.csv with its "variables" column (hook type, length, ending, voice, topic, test id).
2. **Score.** Score = (shares + saves) per 1K views × watch %. Compare each post with the running average of its format. Mark the 24h and 72h verdicts in system/tests.csv.
3. **Decide (one variable only).** If the last test has 72h data: keep the winner as the new default and write why in system/FORMULA.md. Pick the NEXT single variable from the test queue below. Never change two things at once.
4. **Make 1 new-format video** (11 AM CT slot) with engine/make_story2.py. The script follows FORMULA.md, plus the one test variable.
   - **Scripts:** POV comedy-drama per the TONE UPDATE in system/DRAMA_BIBLE.md and claude/drama-research-2026-12-20.md (second person, sarcastic narrator punchline every 3-5s, recognizable quotes, one-line tactic name, SAY THIS comeback, reframe punchline, loop line). Standalone, no CTA. Topic priority from OUR data: fake/one-way friends (best share rate 3.5%), then partner DARVO/guilt trips. Before writing, check system/queue/ for pre-rendered episodes and post those first.
   - **Check before posting:** contact sheet, caption fit, loudness around -14 LUFS, file under 95 MB, no Fish free-plan images.
5. **Keep the old format in the 7 PM slot** until the new format beats it on score for 5 posts in a row, then switch both slots.
6. **Hook test:** every 3rd day, post a second hook version as an Instagram Trial Reel (non-followers) on the same day.
7. **Report:** 5 lines in the session reply only (NO push, text or email; Sebastian, Dec 28): what posted, what won, what changed, what's next, plus Today's Note.

## WEEKLY (Sunday run): research
- Outlier scan with Composio GetAnyAPI (~$0.10/week): find 10 new psychology/relationship outliers from small accounts (views at least 5x followers, last 14 days) on TikTok/IG; pull transcripts and stats.
- Extract into system/HOOK_BANK.md: first lines, "lines people hear", asides, endings and share triggers. Mark each as VERIFIED with a link.
- Write a 1-page "what changed this week" doc to the project (claude/weekly-research-YYYY-MM-DD.md), plus 3 new test ideas added to the queue.

## TEST QUEUE (in order; each runs 3 posts)
1. Ending: season clue only vs. clue + hidden replay detail
2. Hook: 4 rapid quotes vs. 1 quote + named twist
3. Length: ~35 s vs. ~45 s vs. ~60 s
4. Payoff: comeback + twist reaction vs. comeback only
5. Narrator energy: calm vs. blunt/savage asides
6. Topic: romantic partner vs. parent vs. friend vs. boss
7. Format: parable/fable (rats-in-the-well style) vs. story
8. (Dec 27 research) Villain-POV hook for the list format: "If I were lying to you, I wouldn't deny it. I'd..." vs "Every type of X, explained."
9. (Dec 27) Hidden-trick ending: narrator uses one tactic on the viewer and reveals it in the last line ("Did you notice?").
10. (Dec 27) Softer relationship red-flag list ("when two people aren't meant to be together").

## OLD-FORMAT TEST LOG (current)
- Dec 27: H1 hook style, 3 posts: concrete visual action tease of #4 (liar13 pattern) vs generic tease ("You've probably believed number four"). Topic held at liar, same music/voices. Slots alternate daily. Verdict Jan 1 (72h on post 3).
- Dec 30: T8 villain-POV hook, 3 posts: A = first-person villain line teasing #4 ("If I were lying to you, I wouldn't hide my phone. I'd hand it to you.") vs B = control, third-person concrete #4 tease. Everything else held (liar topic, gymno1, am_fenrir/af_heart, intensifier and rehooks third person). Dec 30: A liar21 11AM, B liar22 7PM; Dec 31 swap slots; Jan 1 back.

## LIMITS (don't break)
- **New scene images:** nothing from Fish's free plan in posted videos (personal-use only). Until Sebastian buys Fish Plus or vidIQ credits refill (Jan 15), reuse the 4 vidIQ kitchen scenes + clip1 with new crops and moves. Flag in the report when a video looked repetitive.
- **Voices:** Chatterbox with assets/voice_refs; set up with engine/setup.sh.
- **Spending:** no credits or money without Sebastian's OK. GetAnyAPI under $0.25/week is pre-approved for research.

## CASE FILE format (true-crime / 911), added Dec 21
- Engine: rnd/truecrime/pizza/render.py (re-voiced) and rnd/truecrime/volusia/ (real audio). Pace: narration atempo 1.12-1.15, short gaps.
- REAL AUDIO ONLY (Sebastian Dec 21: re-voiced calls feel robotic). REAL AUDIO RULE: use 911 audio ONLY from the agency's OWN official channel or website (sheriff/police/city account). Never from news stations, Storyful, or other creators (Content ID claims). Import via vidiq_video_upload (YouTube link, free). Transcribe with faster-whisper; show only lines whisper confirms; cut out any victim screaming or graphic parts.
- Choose cases with a clever or hopeful outcome. Skip graphic violence, children, open court cases. Leave out suspect names and anything about immigration/politics. Credit the agency on the last screen. Never contact agencies (Sebastian's rule).

## CASE FILE PRODUCTION (daily, 5:30 PM CT slot; see system/MULTICHANNEL.md)
1. Find a case: GETANYAPI_YOUTUBE_SEARCH (~$0.0003) for agency channels (channel name has Sheriff/Police/County). Prefer scam calls (manipulation niche) and clever/hopeful 911 calls. Log used video IDs in system/casefiles_used.txt; never reuse.
   Backlog already found: Eaton County Sheriff lJPSMroYHS0 (scam recording), Phoenix PD KqqE-UCcbMM (pizza 911), Pinal County SO ZkM6SV6WgiQ (dispatcher saves sergeant), Hennepin County SO KDlQBRfPSgE (911 fire call).
2. Import with vidiq_video_upload(url=YouTube link) -> poll -> curl the videoUrl to src.mp4 (gitignored).
3. Transcribe: faster-whisper medium.en (load audio with soundfile, not av). Use ONLY lines the model hears clearly; cut profanity, screams, graphic parts.
4. Copy the newest case dir (rnd/truecrime/scammer/) to rnd/truecrime/<slug>/, edit lines.json (narration), SEQ in build_audio.py, header/labels/cards/rows/source text in render.py. Hook banner = the most out-of-pocket real line or premise.
5. Narration: voices.py then atempo 1.12. Render. Re-transcribe the output and confirm on-screen text matches; fix or drop mismatches.
6. Keep under ~60s. Post (IG, FB, YT; TikTok when settings exist) with caption crediting the agency, <=5 hashtags, no CTA.

## MANIPULATION X-RAY (approved for mass posting by Sebastian, Dec 21)
- Engine: rnd/xray/ (copy dir per episode). Same sourcing rules as Case Files (official agency audio only, never contact agencies, verify every on-screen line with faster-whisper medium.en, cut profanity, phone numbers and addresses).
- Tag each scammer line that shows a tactic (AUTHORITY, URGENCY, FEAR, ISOLATION, SECRECY, CONTROL, CONFUSION, GUILT); 3 tags per episode; edit ORDER/TAGS in render.py.
- STYLE: classy, not tacky (Sebastian). No shakes, flashes, glitch or red screen tint. Thin lines, clean type, restrained color.
- Cadence: 1 X-Ray/day at 2:30 PM CT, plus 1 Case File at 5:30 PM CT. Track both vs the old-format control.

## DEC 22 DIRECTION CHANGE (Sebastian) — overrides the slots above
- PAUSE making new formats (drama episodes, Case Files, X-Rays, niche tests). Already-scheduled ones still post and get measured; make no new ones until the old format shows progress.
- The OLD list format ("Every type of X") is what gets traction (~1K views/post avg). Post it in BOTH daily slots (11 AM and 7 PM CT), same topics and voices people liked.
- engine/make_short.py v2 is now the standard for it: the voice starts straight on the curiosity line (the "Every type of X, explained." sentence is dropped automatically; the title card still shows it on screen), depth-parallax "living paintings", slow push-in + blood-red duotone on the character's quoted line, bloom/grain/flicker, reverb on character lines, low drone + soft whooshes + item ticks. Captions should also start on the curiosity line, not "Every type of X, explained".
- Run engine/make_depth.py first if new images are added to a2/img.
