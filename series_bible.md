# Completely Absurd (ex Memorable Stories) — Series Bible (CORE)

Claude's live memory for this channel. Read this fully every session; it wins over everything else.
Full history, technical recipes and the machine log live in `bible_archive.md`: open it only when you
need a specific old lesson. Keep this file under ~150 lines: new lessons go here only if they change a
rule; everything else goes to the archive.

## 1. Identity (2026-12-09, replaces "every video looks different")

- **Channel name: COMPLETELY ABSURD**, handle **@completelyabsurdofficial** (rebrand from Memorable Stories, 2026-12-09). **Brand look = 'less is more'** (learned from Ricks Clips, OverSimplified, Alan Becker: one symbol on one flat colour, banner = just the name): dark night `#1d1626`, chunky 3D toy-sign lettering (Bowlby One SC, cream + red ABSURD), **the O in COMPLETELY is the gauge**. Icon `brand/completely_absurd_icon.png` = the gauge alone; banner `brand/completely_absurd_banner.png`; regenerate from `brand/brand_simple.html?v=dark&icon|banner`. No taglines/stamps/clutter on brand art. Same name + icon on YouTube, TikTok, Instagram, Facebook.

- **Promise:** *True stories so absurd they sound made up.* (bio, banner, pinned comments, titles where it fits)
- **Story sources, in this order (creator 2026-12-09):** (1) recent absurd true events (last ~18 months: AI models and AI-driven channels don't know them; find them by web search), (2) games / internet / money (our best data: GTA bug, Fortnite, Bugha), (3) Romania / Eastern Europe (English channels barely cover it), (4) classics ONLY with a new angle (object/animal POV, the overlooked detail, a recent hook). Don't limit to one topic.
- **Audience:** YouTube Shorts first (priority platform), told like to a distracted 10-year-old: fast, intense, escalating.
  IG/FB/TikTok get the same video; TikTok is only a hook test bed (no creator fund in Romania).
- **Why:** before this, every video changed world + character + style (old variety rule), so viewers watched
  (60–67% stayed) but never knew what the channel was: 15 subs from 11.8K views. YouTube's
  "inauthentic content" policy targets repetitive *content*, not a consistent *style*. One style, new story every time.
- **Data behind the niche:** GTA bug origin (most viewed, 1.3K engaged), Emu War (80% viewed), Jensen/Nvidia (7 of 15 subs).
  Topic explainers (Black Friday: 35% viewed) and plain biographies lose.

### Fixed constants (never change without the creator)
| Constant | Value |
|---|---|
| Visual style | **blocky 3D** (Emu War): big simple blocky characters, toon ramp + inverted-hull ink outlines, Blender 5.3 Eevee on the PC. Builders: `stories/11_emuwar/blender/blk_builders.py` = the shared asset library (every video ADDS pieces, never starts over) |
| Voice | **Katie** (ElevenLabs v4, "Advertisements / Commercials", stability 50, similarity 75), female, fixed for every video (creator pick 2026-12-09; female voice also differentiates us from the mostly-male competition). Katie reads at ~2.9 w/s raw |
| Pivot phrase | "Here's the thing." (light turns night blue) |
| Sign-off | last line "…and that's a true story." → ≤1 s loop into the campfire → frame 0 |
| Signature HUD + mascot | **ABSURD-O-METER (gauge)** = the channel's character, no separate mascot (creator 2026-12-09: drawn mascots too goofy). Code `brand/absurd_meter.js`, demo `brand/absurd_meter_demo.html`, sounds `brand/gen_meter_sfx.py` → `brand/sfx/`. Words MILD → WEIRD → WAIT WHAT → UNHINGED → ABSURD!; wakes up on beat 1 (twitch), springs up on each beat (4–6), sweats/rattles from UNHINGED, only rises. **Finale per story** (`finale:`): `fire` (default), `explode` (wars/disasters), `spin` (chaos/no one knows why), `melt` (heat/sticky/slow collapse), `freeze` (stuck in time) + matching `payoff_<finale>.wav`. Rotate finales so it stays spicy; never the same finale 3 videos in a row. Default top-left (s≈0.8, x≈215, y≈330; leave headroom when the finale is `fire`); never on faces or in the caption band; beat SFX 6–10 dB under the voice |
| Captions | 1–4 words, synced word by word, Inter Display Black, one keyword coloured (PAIN red 242,52,62 = loss, accent = win) |
| Brand colour | campfire orange (255,150,50): loop bridge, meter, follow pill |
| Format | 9:16, 30 fps, **~55–70 s at 3.5 w/s (≈200–240 words)** (2026-12-09: creator found 3.75 w/s "too speedy"; Ricks Clips, our benchmark, runs 55–67 s at ~3.7 w/s with long flowing sentences), −14 LUFS. Over 60 s: no in-app copyrighted songs on YouTube, use own/Audio Library music |

### Screen layout + look rules (creator, 2026-12-09)
- **Look = blocky characters in a RICH lit world** (`STYLE='lit'` in `brand/blk_helpers.py`: sun + soft cast shadows + AO + depth of field, Standard view transform so brand colours stay saturated). The quality jump comes from the environment (light, depth, haze, props, sky), not from more detail on the characters (lesson from the Ricks Clips teardown). Every doorway/window shows a real space behind it, never an empty void or sky.
- **Layout:** ABSURD-O-METER **top-left, s≈0.8**; captions **lower-middle (~65% height)**, white Inter Display Black with a thick dark outline, no box, 1–4 words; 2D info cards mid-screen (captions hide while a card is up); **bottom 20% always clear** (YouTube UI). Never cover a face.
- **No readable text inside the 3D scene** (perspective makes it tiny and skewed on a phone). Props carry at most one huge word; everything else is a flat 2D overlay.
- **One piece of text at a time** (besides the meter): no stacked info cards. The word-synced caption IS the info card; a number or list item gets a colour accent in the caption, and the 3D action shows it (the receipt grows). Separate 2D cards only for a single punch word that the voice doesn't say (e.g. a stamp).
- **Don't clutter:** one focal point per shot; check every still at phone size with the meter + captions composited before showing it.

### Animation craft rules (creator, 2026-12-09: "lock in with Blender", no paid AI video; lessons from the Ricks Clips teardown)
- **Rich frames, never plain:** every set is lived-in (props, posters, shelves, people in the background, a window onto a real place). A bare wall = redo.
- **Stage for faces:** characters face the camera or 3/4 (booth/stage staging); never shoot the backs of heads. All characters at human scale next to each other.
- **The camera never rests:** slow push/drift in every shot, a shake on every impact, and a new angle (cut) every ~1–2 s inside long shots.
- **Every action has anticipation + overshoot + squash:** wind-up before the hit, squash on impact, settle after. Faces react (brows snap, jaw drops, head turns to camera).
- **Something always moves:** background people shift, hands fidget, bubbles/steam/rain/flames keep going.
- **Impact FX on every hit:** burst lines (colour = meaning: green good, red bad), dust, small shake.
- **Concept must read without words:** if a beat needs explaining ("not a real job"), show it as a visual contrast (the job parade: green stamps for real jobs, red for the witch).
- **QC before showing:** no clipping (props vs counters/tables, hands vs faces), no coplanar surfaces (render black/flicker), nothing passes in front of a face, check 4 directions + the motion strip.

### What varies every video (the anti-template rule, replaces old §4 axes)
Story, structure, setting/era, palette, side characters, signature metaphor, ending image, meter finale.
`engine/variety.py` checks only these story axes (≥3 of 4 must differ from each of the last 3):
`structure · setting · metaphor · ending`. Never "vary" by changing the style or mascot.

## 2. Script template (fixed)

**Style (from the Ricks Clips teardown, 2026-12-09):** follow ONE main character through the whole story; ~12–15 words per sentence chained with so / but / then / while (one sentence = one drawable mini-scene); physical verbs over institutions; every beat a reversal (the fix makes it worse); no years. Pipeline for the VO: `stories/12_witchtax/align.py` (pocketsphinx forced alignment) + `assemble.py <wps>` (cut by line, cap gaps, atempo to the target speed).

1. **Line 1 = contradiction with both poles**, clash that makes the viewer ask "how?" ("Australia declared war on birds… and lost.") Trending name in line 1 if the subject is trending.
2. **Line 2 escalates**, no scene-setting. A twist/new fact every 1–2 lines (seconds 2–8 decide % viewed).
3. Beats every ~2 s, the ABSURD-O-METER climbs.
4. **"Here's the thing."** → the real reason / the strangest detail (rule: find the one oddest verified fact and build a line on it).
5. Payoff (biggest absurdity last).
6. "…and that's a true story."
- Simple words a 12-year-old gets; no years unless the year is the joke; numbers as digits on screen.
- No viewer questions, no "follow for more" spoken. Hottest fact first for news topics.
- **Fact-check every claim with 2+ sources.**
- **DUPLICATE CHECK (mandatory, before any script; show the creator the result):**
  1. Search YouTube (Shorts filter) and TikTok for the story with 2–3 keyword variants, sorted by upload date.
  2. Count Shorts from the last 30 days that tell the same story: **0 → go · 1–2 → only with a clearly different angle (say which) · 3+ → skip.** Also skip if a channel in our exact niche already did it in the last 90 days with the same angle.
  3. **AI-overused list:** these top every AI "absurd history" list, so assume they're saturated and need a new angle by default: Emu War, Dancing Plague, Molasses Flood, London Beer Flood, Pig War, War of the Bucket, War of the Stray Dog, Hiroo Onoda, Garbo / fake spy network, Ghost Army, Frank Hayes, Sir Nils Olav, Great Stink, Lincoln's elephants, Cadaver Synod, Tarrare. Add every story we see competitors post.

## 3. Retention + visual rules (condensed; details in archive §3)

1. Frame 0 = one big emotional face or bold object, saturated, motion with a cause toward camera, sound from frame 0. Hook readable by 0.5 s.
2. Shot like a film: telephoto, low, slight dutch; camera follows the action, no idle orbits/wiggles.
3. New visual every 1.5–2.5 s; nothing frozen > 2 s; no camera move that only re-frames a seen shot.
4. Light follows the story: warm setup → night blue at the pivot → warm payoff.
5. Every motion needs a cause and correct physics (feet on ground, props held/aimed right, no floating parts, no idle mouths).
6. One focal point per shot; captions out of the bottom 20% / right 15%; never cover faces.
7. No flicker/flash effects. No sexualized hooks, ever.
8. No verdict before 48 h; final verdict at 7 days.

## 4. Lean workflow (token budget matters: creator keeps ~3% weekly for emergencies)

1. **PICK** (cheap): pick from §7 backlog; 1 free web search to verify; vidIQ (~10 credits) only for the finalist and only with consent. Tools radar (rule 22) = one quick check per week, not per video.
2. **SCRIPT** with a cheaper model (Sonnet) on the §2 template. Creator approves.
3. **VOICE:** fixed voice, one paste block, Auto-tag off; cut by word alignment, tempo to exactly 4 w/s.
4. **SHOT LIST** from the asset library: reuse characters/props/sets; build only what's new (add it to `blk_builders.py`).
5. **RENDER** on the PC: one template `.blend` (`C:\MemorableStories\emu_blocky.blend`), background render → tar → stage. Cloud does only compositing (fixed HUD + caption + mascot overlay template, grade, audio).
6. **ONE hook build**, not 5 options: follow rule 3.1, show the creator one frame-0 still before full render.
7. **QC:** contact sheet every 0.5 s + the 14-point checklist (archive §11) → fix → render.
8. **PUBLISH:** since #12 the music is baked into the master (YouTube Audio Library track, `MUSIC_VOL` 0.6 with a sidechain duck; target mix ≈ −16 LUFS, music bed ≈ 6 dB under the voice), so every platform gets the same mix. Thumbnail/cover = `thumbnail.py` (frame-0 face pushed in + meter at ABSURD! + 2 hook boxes under the chin). AI label on every platform. YouTube: category Education (Gaming for game topics), AI use = Yes. Pinned comment on every platform. Cover = a staged face-off still, 3 lines bottom-centre ≤80% width, checked on the 3:4 crop.
9. **BIBLE:** ask once at the finish line. Add one row to §6 here, lessons to the archive, `python3 engine/variety.py stories/NN --log`. Commit sources + bible (never videos/frames/tokens).
- Use Opus/Fable only for new builds (new rig, new engine feature). Routine edits/scripts on Sonnet.
- Don't update the bible every prompt. Ask before heavy work (renders, research, browser automation).

## 5. Monetization reality

- Shorts RPM ≈ $0.03–0.10 per 1,000 views: Shorts are for growth, not money.
- Money = long-form (8–10 min, mid-rolls) + later a product/affiliate. Plan: after ~8 Shorts in one theme, one compiled long-form ("The most absurd wars in history"), teased by those Shorts (pinned comment + related video).
- YPP rules change 1 Feb 2027: check thresholds before planning. Instagram account was disabled (appeal pending): don't create a new one.

## 6. Video log (compact; full rows + stats in archive §5)

| # | Date | Story | Look | Len | Result (YT) |
|---|---|---|---|---|---|
| 1 | 11-25 | Jensen Huang / Nvidia | neon stick figure | 73s | 1.6K, 68% viewed, +7 subs (best subs) |
| 2 | 12-01 | Colonel Sanders | diner, Gentleman | 55s | 1.3K, 54% viewed |
| 3 | 11 | Kurt Warner | paper cut-out + 3D aisle | 48s | 1.1K, 55% viewed |
| 4 | 11-27 | Black Friday | CMYK newsprint + 3D | 44s | 135 views, 36% viewed (worst) |
| 5 | 11-28 | Warren Buffett | AI video | 36s | 188, 78% viewed |
| 6 | 11-30 | Stallone / Butkus | Three.js cards | 62s | 1.2K, 42% viewed |
| 7 | 12-02 | GTA bug origin | Three.js bug world | 45s | 2.2K, 88% viewed (most viewed) |
| 8 | 12-03 | Fortnite last countdown | official Epic art | 42s | 1.5K, 70% viewed |
| 10 | 12 | Bugha, 16-year-old Fortnite champion | Three.js | — | 1.3K, 60% viewed |
| 11 | 12-05 | Great Emu War | **blocky 3D (now the house style)** | 48s | 1.3K, 80% viewed |
| 12 | 12-10 | Romania tried to tax a witch | blocky 3D, full Blender/Eevee GPU render, 31 shots, meter from frame 0, music baked in | ~60s | uploaded 12-10, waiting for results |
Snapshot 2026-12-09: 11.8K views, 6.4K engaged, 66% avg viewed, 59.3% stayed, 15 subs.

## 7. Absurd-true backlog (verify every fact with 2+ sources before scripting)

> ⚠️ The classics below are on the AI-overused list (§2): only with a new angle. Prefer fresh stories (§1 story sources).

- **Pig War (1859):** USA and Britain almost went to war over a shot pig on an island; the only casualty was the pig.
- **War of the Bucket (1325):** two Italian cities fought a battle over a stolen wooden bucket; the bucket is still kept as a trophy.
- **Boston Molasses Flood (1919):** a wave of molasses swept through a city street.
- **Dancing Plague (1518):** people in Strasbourg danced for days and couldn't stop; officials' fix was more music.
- **Hiroo Onoda:** kept fighting WWII in a jungle for 29 years because nobody officially told him it ended.
- **Frank Hayes (1923):** a jockey won a race after he had already died in the saddle.
- **Sir Nils Olav:** a penguin holding real military rank in the Norwegian King's Guard, knighted.
- Game origins series (GTA format): games that started as something else or were saved by an accident.
- (add: story, the contradiction line 1, the oddest detail, sources)

### Hard rules from the creator (2026-12-10)
- **Never render final frames in the cloud.** Final renders = PC GPU only (`RENDER_NN.bat`, Eevee). Cloud = single preview stills + compositing.
- **Ask before any irreversible action on the PC** (shutdown, delete, overwrite). Wait for a clear yes.
- Visual ideas must read **without words** in one look (shot 16 lesson: "officials split into three" confused him; "witch glaring from a TV, officials duck behind a desk" worked).

## 8. Open decisions for the creator
- Series name on screen/title ("Absurd But True #N") + one specific spoken end CTA to test.
