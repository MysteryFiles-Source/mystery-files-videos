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
- Playlists: add every episode to "Every Case In Order" (PLLh6ZFXeHx6g). Add text and group chat episodes to "Creepy Text Message Mysteries" (PLG4HaPPV7eUc) with add_video_to_playlist. When 3 or more episodes share another format, suggest a new playlist in the weekly meeting.
- Metadata: category Entertainment (24), 5 to 10 accurate tags, 3 relevant hashtags, default_language en, default_audio_language en. A title that works as a hook. No tag stuffing or unrelated tags.
- If a thumbnail or playlist step fails, still schedule the episode, then report the failure.

## Extras must earn their place
The owner wants extras (playlists and so on) only where they help the channel grow. This section overrides the list above where they differ.
- "Every Case In Order" gets every episode. "Creepy Text Message Mysteries" is private for now: keep adding text and group chat episodes, and the weekly meeting should propose making it public once it holds 3 or more public cases. Do not create other playlists without 3 episodes that fit.
- Thumbnails are part of the growth work, for every episode. In the trend search, also check what current Shorts covers in this niche look like, then use the idea, never someone's design. Use fresh, honest words from the story, not a formula.
- Record each thumbnail's words and approach in log.json as "thumbnail". The weekly review compares them with results and writes what to try next in LEARNINGS.md. Thumbnails mostly matter on the channel page, search and home, less in the Shorts feed, where the first frame does that job. Do not credit a thumbnail with results the data cannot show.
- Custom thumbnails work on this channel since 2026-12-29 (account verified).
