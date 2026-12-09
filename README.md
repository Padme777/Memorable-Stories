# memorable-stories-toolkit (private)

Everything needed to make a Memorable Stories Short, kept in one place so every new Claude session loads it.

| Folder | What it is |
|---|---|
| `.claude/skills/` | Channel skills: producer, webgl-film-effects, blender-stylized-looks, video-making |
| `series_bible.md` | Core channel memory: identity, rules, script template, workflow, compact log |
| `bible_archive.md` | Full history: old lessons, recipes, QC checklist, machine log (read on demand) |
| `three_film/` | Code-built Three.js film pipeline (film.html template, render.mjs, RENDER.bat, voice/caption tools) |
| `engine/` | Skia 2.5D engine (render, qc, variety, sync) |
| `stories/` | Past videos' sources (scripts, scenes, SFX generators). `09_caine_v2/` is the latest three_film build |
| `assets/`, `legacy/`, `qc_examples/` | Brand assets, old drawings, QC references |

Render on the PC: copy `three_film/` + a story's `film.html`, `vo.mp3`, `audio_master.m4a` into a NEW folder, double-click `RENDER.bat`.
Windows is case-insensitive: never write `X_FINAL.mp4` next to `x_final.mp4`.
# Memorable Stories toolkit v4

This version combines toolkit 1 (Jensen, PIL), toolkit v3 (Sanders, Skia) and the anti-template /
retention rules. The engine is the same for every video. Each story is a small folder.

```
PROMPT.md            paste into a new chat (with this zip + series_bible.md)
series_bible.md      channel memory: brand, rules, video log, lessons  <- re-upload every time
engine/
  themes.py          6 visual worlds (palette, background, caption style, camera, transition)
  lib.py             Skia drawing library (from v3): characters, props, light, captions (pop/boxed/type)
  sync.py            voice sync: silencedetect on vo.mp3, or TEXT mode from caption syllables
  render.py          renderer: camera moves, transitions, 1080x1920, 1s loop bridge, hook sheet
  sfx.py             synthesised SFX (+ load your own files)
  audio.py           SFX placement (speech-aware), ducking, procedural music or your song
  make.py            the whole pipeline in one command
  qc.py              automatic QC report for ANY Short (yours or a competitor's)
  variety.py         blocks a render if the video is too similar to the last 3
stories/
  _template/         copy this for a new video (runs end-to-end as a demo)
  sanders/           Colonel Sanders ported to v4 (add vo.mp3 to render with the voice)
assets/              channel icon, character variants, reference grid
legacy/jensen_v1_pil/  the original Jensen scripts, kept for their drawings (chip, GPU, network,
                       stock chart, airport, Denny's). Note: v15sync/v60sync import a missing
                       v4sync.py, so mine them for drawings rather than running them.
qc_examples/         QC reports for the two uploaded videos
```

## Quick start

```bash
pip install skia-python numpy scipy pillow --break-system-packages   # + ffmpeg
python3 engine/themes.py                                     # list the visual worlds
python3 engine/make.py stories/_template                     # demo: renders + QC in ~30s
```

## New video

```bash
cp -r stories/_template stories/03_<person>
# 1. put your recording in stories/03_<person>/vo.mp3 (optional: TEXT mode without it)
MS_STORY=stories/03_<person> python3 engine/sync.py          # speech segments -> map CAPS / PLAN
# 2. edit story.py (META, THEME, CAPS, PLAN, EVR, sfx) and scenes.py (new drawings)
MS_STORY=stories/03_<person> python3 engine/render.py hook   # first 3s every 0.25s
MS_STORY=stories/03_<person> python3 engine/render.py sheet all 0.3,0.8 sheet.png
python3 engine/variety.py stories/03_<person>                # must say OK
python3 engine/make.py stories/03_<person> [--song track.mp3 [--flat]] [--no-music]
# after publishing:
python3 engine/variety.py stories/03_<person> --log          # adds it to the bible's machine log
```

Env options: `CUT=long` (slower 4s-ending cut for long-form reuse), `RES=720` (fast previews),
`MS_THEME=blueprint` (try a world without editing story.py).

## Why it's built this way

- **Theme ≠ uniqueness.** Swapping the theme on the Sanders scenes (`demo/` in the chat) shows that
  recolouring alone still reads as the same template. Platforms judge structure, character and ideas,
  so new scenes and META axes are required per video, and variety.py enforces it.
- **QC encodes the analytics.** Video #1 lost people at 0:01 (silent, static open), at ~11s (early
  reveal), and at the 4s logo card. qc.py checks each of these automatically.

## Changes in v5 (video #3, Kurt Warner)

- `lib.py`: new caption style `label` (shelf price labels; `pain_words` in the theme turn a key word red), theme `vignette` strength.
- `render.py`: wipe/iris transitions now keep the outgoing scene underneath (fixes a one-frame bg-colour flash at every wipe).
- `sfx.py`: `typekey()` length bug fixed.
- `stories/03_warner/`: mixed media. `blender/aisle_hq.py` renders the 3D plates on a real GPU (Eevee, Windows:
  `blender.exe -b --factory-startup -P aisle_hq.py -- aisle|stadium plates\<shot> 1920 64`), then `scenes.py`
  composites paper cut-outs on top. `plate()` blends neighbouring frames, so any playback speed is smooth.
  Put rendered frames in `stories/03_warner/plates_hq/<shot>/f_####.jpg` (not included in the zip).
- Music: `--song x.mp3 --flat` with `SONG_START=` and `MUSIC_LEVEL=` (the creator likes full-strength music from frame 0, low under the voice).

## Changes in v6 (video #4, Black Friday)

- `render.py`: `MB=4` env = motion blur (averages 4 sub-frames over a 180° shutter); new `slide` transition (newspaper page push); `TR_LEN` per story.
- `lib.py`: `ink` caption style (rough black ink slabs that grow word by word; theme `stamp_words` render inverted, `pain_words` red, other key words accent); `newsprint` background.
- `stories/04_blackfriday/`: halftone print sprites rendered once at 3x (`sprite()`), live eyes/mouths via `blit(..., over=fn)`, cached soft shadows, `blink()` / `saccade()` / `spring()` helpers, 3D plate compositing (`plate()` blends neighbouring frames, `flip`, masks).
  `blender/bf3d.py` = toon-shaded 3D coins + rubber stamp (Eevee, inverted-hull ink outlines, motion blur, RGBA PNG). Run on the PC:
  `blender.exe -b --factory-startup -P bf3d.py -- stamp|coins_front|coins_back|coins_rain plates\<shot> 1920 48`; put frames in `stories/04_blackfriday/plates_hq/<shot>/` (not in the zip).
- `thumb.py` per story renders both covers at 1080x1920.
