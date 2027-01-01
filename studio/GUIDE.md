# Wrong Window Files episode guide (style 2, from case 003)

Series and channel: Wrong Window Files (@wrongwindowfiles, renamed from BYTT on 2026-12-29; earlier called Mystery Files). Every title ends in "| Wrong Window Files NNN". The pale smiling face in the lit window is the channel mascot: he may be hidden somewhere now and then, but he is not the answer to every case. Original mystery shorts told through made-up phone screens. Creepy setup, funny escalation, eerie last line. Audience: teens and adults (not made for kids).

The owner did not like cases 001 and 002: the art looked too simple, the stories and jokes were weak, and the pacing and captions were off. Do not go back to flat cartoon animals, sunburst backgrounds, aura counters or word-by-word pop captions. Case 003 (studio/ep3.py) is the model for quality.

## Story
- First message lands in the first half second and is already wrong ("why are you cooking in the dark").
- One simple impossible idea, escalated 4 or 5 times. Characters react like real, funny people. Jokes come from character and underreaction, not from slang lists.
- A visual shock near the middle, a turn that is funnier than expected, and a last line that changes what came before and makes people rewatch.
- Read the whole script as a conversation first. Cut any line that does not scare, amuse or move the story.
- New premise, names, relationships and ending each time. Compare with log.json. Do not repeat a doppelganger, roommate or "unknown number" ending within 30 cases.

## Screens
- Rotate the main format: group chat, search history, shared notes app, doorbell alerts, delivery tracking, dating chat, work chat, calendar invites, reviews, voice-note transcript, camera roll, family location, smart-home log. Use 3 or more kinds of screen per episode.
- Include at least one detailed drawn picture with light, shadow, depth and grain, like kitchen() in ep3.py.
- Invented interfaces only. No real app names, logos, look-alike layouts, brands, real people, real phone numbers or addresses. Never make something that could pass as real evidence or real news.
- Change the color theme, layout details, music and tempo every time.

## Pacing and captions
- 28 to 45 seconds. Short messages, 1 to 2.2 seconds each, longer for long lines. Typing dots before replies. Everything must be readable once at normal speed.
- Message text at least 54 px. Big captions only for the hook and 2 or 3 key moments.
- Key content between y=300 and y=1450, clear of the bottom 20% and right edge.

## Limits
- 1080x1920, 30 fps, H.264 and AAC, under 40 MB. No full-screen flashing faster than 3 times a second.
- No sexual, hateful, gory, self-harm, real-tragedy or political content. Nothing aimed at young children.
- Needs only Pillow, numpy, scipy, ffmpeg and the Inter font. `python3 ep3.py check` draws a sheet; `python3 ep3.py full` renders.

## Keep improving
- The owner loves the case 003 style. Keep what works and raise the craft every episode.
- Before writing, read studio/LEARNINGS.md and apply it. Look at frames of the last two episodes and make this one better in at least one clear way (sharper hook, better picture, smoother motion, stronger sound, tighter script, better last line).
- Try one small new idea per episode and write it in the "experiment" field in log.json so the weekly review can compare results.
- End on something that makes people want to rewatch or comment honestly. No engagement bait, fake claims, or asking for spam comments.

## YouTube extras for every episode
- Thumbnail: use studio/thumb.py. The episode's strongest drawn shot, 1 to 4 huge words, one short text bubble. 9:16, under 2 MB, saved as thumbs/case-NNN.jpg. Keep faces and words between y=620 and y=3200 (YouTube crops to 4:5 on some pages). LOOK at it at small size. Never show something that is not in the episode. Change the crop, layout and accent color each time.
- After upload, set it with Zapier action upload_video_thumbnail (video_id, thumbnail = the GitHub Pages link to the jpg).
- Metadata: category Entertainment (24), 5 to 10 accurate tags, 3 relevant hashtags, default_language en, default_audio_language en. A title that works as a hook. No tag stuffing or unrelated tags.
- If the thumbnail step fails, still schedule the episode, then report the failure.

## Extras must earn their place
The owner wants extras only where they help the channel grow. This section overrides the list above where they differ.
- Thumbnails are part of the growth work, for every episode. In the trend search, also check what current Shorts covers in this niche look like, then use the idea, never someone's design. Use fresh, honest words from the story, not a formula.
- Record each thumbnail's words and approach in log.json as "thumbnail". The weekly review compares them with results and writes what to try next in LEARNINGS.md. Thumbnails mostly matter on the channel page, search and home, less in the Shorts feed, where the first frame does that job. Do not credit a thumbnail with results the data cannot show.
- Custom thumbnails work on this channel since 2026-12-29 (account verified).
- NO PLAYLISTS for now, by the owner's decision on 2026-12-29. Do not create, fill, publish or link to playlists. The two existing ones are private and stay that way until the owner asks.

## STYLE 3 (2026-12-31): REALISTIC FOOTAGE. This overrides anything above that conflicts
The owner asked for far more realistic videos built on current memes. Case 006 (studio/ep6.py with studio/cam.py) is now the quality model.
- At least half of every episode is realistic footage made with cam.py: doorbell, hallway, garage, baby monitor, dashcam, store camera, trail camera, video call, body of a found phone clip. Build real 3D scenes. Phone screens are glue between shots, at most two chat scenes of 6 to 8 seconds.
- Open ON footage with the hook text already on screen in the very first frame. Never start on an empty screen (case 003 did).
- No cute drawn characters, googly eyes, toy-like towns or flat cartoons (case 005 did). They look aimed at children and are not realistic.
- Every episode starts from a trend or meme that is live THIS week. Search first, name the trend in the first line, then make it go wrong. Retell the idea in our own words and pictures: no copied clips, sounds, characters, brands or real people. If a trend is fading, skip it. Record it in log.json as "trend".
- Real cameras are imperfect: noise, blown highlights, lens curve, 12 fps, small glitches, eye shine, things half seen. Hide the scare in the background before it is pointed out.
- Vary the camera, place, colour (night vision, daylight, warm indoor), figure and scare each time. A hooded figure may not be the threat again within 10 cases. The story must still be funny.
- Because it can look real: status must include containsSyntheticMedia true, and the description must say it is fictional and computer-made. Never present it as real, never imitate a real case, place, person or news.
- Render time: cam.render takes about 8 CPU seconds a frame at 432x768, so about 15 minutes for 200 frames on 2 cores. Test with a few frames first, render in the background and poll, save frames to disk so a stopped render can continue. Keep total footage under 20 seconds. Use CRF 26 (grain makes big files).

## Numbering and paid footage (2026-12-31)
- Case 007 is reserved for 2027-01-02, because case 008 was made early for 2027-01-03. Use the smallest number above 006 that is not in log.json.
- Case 008 uses paid Runway footage. The automatic daily task must NEVER call Runway or spend credits. Paid episodes are made only when the owner approves a budget for that episode.
- Lessons from 008: generated people sometimes get doubled, so cut around it; describe one man with the same hair and clothes in every prompt; 1080x1920 clips must be 8 seconds; a spoken first line over the strange image is a strong hook.
