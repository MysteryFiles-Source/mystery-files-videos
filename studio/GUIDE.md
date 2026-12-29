# Mystery Files episode guide

Series: Fictional Mystery Files. Original animated mystery shorts, strange and funny, fast brainrot-style editing. Audience: teens and adults (not made for kids).

## Every episode
- New mystery, setting, suspects, culprit, twist and ending. Compare with log.json. Never reuse a premise or culprit from the last 30 cases. Detective Raccoon may return but was the culprit in 002, so never again.
- A complete story: hook in the first 2 seconds, suspects or clues, a twist, a payoff.
- Vary the look: palettes, camera moves, music tempo and melody, and structure. Do not just swap words in the last episode. The aura counter is a joke from 002, not a fixture.
- Draw new original characters with code. No existing memes characters, brands, logos, real people, songs or clips.
- Slang from current trends, used lightly. No sexual, hateful, gory, dangerous, self-harm, political or tragic topics. Nothing aimed at young children.
- 1080x1920, 30 fps, 20 to 45 seconds, H.264 and AAC. No full-screen flashing faster than 3 times a second.
- Captions in the top third, clear of the bottom 20% and right edge.

## Kit
- ep1.py: canvas class C (draw helpers at 2x), glow, sky, machine, raccoon, pim, packet, captions.
- ep2.py: fast style, word-pop captions, beats list, music and gibberish voices. `python3 ep2.py check` draws a sheet; `python3 ep2.py full` renders.
- Write each new episode as studio/epNNN.py, importing helpers and defining its own characters, scenes and music.
- Needs only Pillow, numpy, scipy and ffmpeg.
