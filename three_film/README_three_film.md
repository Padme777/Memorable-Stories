# three_film: the code-built 3D Shorts pipeline (first used on #6 Stallone / Butkus)

2D character cards lit inside a 3D world built in code (Three.js), ink outlines, toon light, film grain.
`film.html` is the #6 film and the template for the next one: copy the folder, replace the sets, characters, CAPS and camera keys.

## Flow
1. **Voice (ElevenLabs v4):** one paste block per voice, Auto-tag off. Never paste line codes (they get spoken).
2. **Verify + cut the voice:** `tools/falign.py` (pocketsphinx forced alignment, word-level) -> line bounds;
   transcribe every separate take first (a file once held the wrong lines). `tools/assemble2.py` joins the takes,
   caps the gaps and sets the tempo so the mix is exactly 4 words/second; writes `schedule.json`.
3. **Captions + timing:** CAPS in film.html use the schedule times. If the VO changes, OLDS/NEWS + toOld() re-time the visuals line by line.
4. **QC before any render (bible §11):** `node preview.mjs <t> <t> ...` renders single frames; make a contact sheet every 0.5 s and check every point of the checklist.
5. **Render on the PC:** extract, delete `frames/`, double-click `RENDER.bat` (1 Chrome per worker, workers = CPU threads/2, max ~14). Output `rocky_final.mp4` (voice only).
6. **YouTube music:** `tools/gen_score.py` -> loudnorm -25 LUFS -> mix with the VO at -14 LUFS -> `yt_audio.wav`; `YT_MUSIC.bat` muxes it into `rocky_youtube.mp4` (no re-render).
7. **Covers:** clean frame 0 (captions hidden), face fully above the text, 3 lines bottom-centre, check the 3:4 crop.
