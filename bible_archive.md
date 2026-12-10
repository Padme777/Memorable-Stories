# Memorable Stories — Bible ARCHIVE (full history until 2026-12-09)

> Do NOT load this every session. The live rules are in `series_bible.md` (core).
> Open this file only to look up an old lesson, a technical recipe or the machine log
> (`engine/variety.py` reads and writes the ```json video-log``` block here).
> Where this archive and the core disagree, the core wins (e.g. old §4 variety axes are replaced).

Claude's memory for this channel. Upload this file at the start of every new chat, and ask
Claude to update it after each video (or run `python3 engine/variety.py stories/<name> --log`).

## 1. Channel

- **Name:** Memorable Stories, a faceless animated channel with true stories of famous people (struggle → success)
- **Creator:** based in Romania. Platforms: YouTube Shorts, TikTok, Instagram Reels, Facebook Reels
- **Goal:** grow with Shorts → send viewers to long YouTube videos (6–10 min) → monetize through YPP long-form watch hours
- **Monetization reality (from the 3h review of video #1):** TikTok's creator fund isn't available in Romania, so treat it as a place to test hooks. Facebook Stars needs 500+ followers. The YouTube YPP rules change on 1 Feb 2027, so check the current thresholds before planning.
- **Biggest policy risk:** content that's "templated / mass-produced". Every video must differ on at least 4 of the 8 variety axes (section 4).

## 2. Brand constants (never change)

| Constant | Value |
|---|---|
| Channel icon | campfire "S" logo (`assets/channel_icon.png`) |
| Brand color | campfire orange (255, 150, 50): loop bridge and the follow pill only |
| Caption font | Inter Display Black (fallback Poppins Bold) |
| Color meaning | story accent = win / progress, PAIN red (242, 52, 62) = loss / pain |
| Ending habit | a quotable closing line, then a ≤1s brand bridge that loops into frame 0 |
| Format | 9:16, 30fps, **40–50s for Shorts at 4 w/s (≈160–190 words), under 60s so in-app songs work on YouTube**, loudness −14 LUFS |

## 3. Retention rules (learned from analytics)

1. Frame 0 is the hook, with motion **and** sound. The full hook line is readable by 0.5s. (Video #1: most viewers left at 0:01. YouTube: 56.7% swiped away.)
2. Hold the name/payoff until the last 5–8s. (Video #1 revealed "Jensen Huang" at ~10s, and average watch time was 11.2s.)
3. No end card longer than 1s. "Follow" goes in the caption/pinned comment.
4. A new visual every 1.5–2.5s, and nothing frozen for more than 2s.
5. Captions at least 5% of frame height, kept out of the bottom 20% / right 15%.
6. Set a custom cover on TikTok (never the auto-picked frame).
7. **The first line holds BOTH poles of the story** (low point + payoff) within ~2s. Jensen: "He cleaned toilets as a kid. Today his company is worth trillions" got 12.4s avg on TikTok. Warner: "$5.50 an hour. Stocking shelves." (payoff 2s later) got 4.85s. Both lost most viewers at 0:01 on TikTok.
8. **Frame 0 = one big, emotional face or one bold object filling the screen**, saturated colour, motion toward the camera. No wide shots with a small calm character and lots of text.
9. **No verdict before 48h; final verdict at 7 days.** Jensen looked weak at 3h (43% stayed) and recovered at 24h (59% stayed, 1.2K views, burst ~23h after posting).
10. **Never sexualize hooks** (underwear, bikinis, suggestive framing), drawn or real. Animation is not exempt. TikTok makes suggestive content ineligible for For You and can make the whole account ineligible after repeats; Instagram stops recommending it to non-followers. 97–99% of our views come from recommendations. A clearly adult, fully clothed, expressive face is fine. Any female character: clearly adult proportions, never posed suggestively.
11. **Line 1 is a contradiction, not a summary.** Both poles, and they must clash so the viewer asks "how?". "Rejected 1,009 times. That's exactly why KFC exists." beats "rejected 1,009 times, then built KFC". (From the 2026-11-29 reference teardown: all 20 viral shorts open on a paradox, no intro.)
12. **Pace: 4 words/second, zero dead air (creator decision 2026-11-29). Length: see rule 19 (40–50 s).** Earlier trial note: The reference channel runs at ~4 w/s; our scripts ran at ~2.5 w/s (95–110 words in 35–45s, even Warner sped 1.18x). At 3.5 w/s a 35–40s Short holds ~125–140 words. Judge it by the TikTok 0:01 drop and avg watch time vs Warner/Jensen before making it permanent.
13. **One fixed pivot phrase at the turn: "Here's the thing."** (first used in #6). The reference channel uses "You see" in 14 of 20. Same words every video = verbal signature; doesn't count against the variety axes. Creator to confirm the phrase.
14. **Light follows the story:** warm during the setup, cold / night blue exactly at the pivot line, warm again at the payoff. Plan it per scene (Buffett did gold → blue → night gold and it worked).
15. **Fact-check for the odd detail.** While verifying, note the single strangest specific fact (the reference channel's "the river was only 2 ft deep" became its best joke) and build a line on it. Also check that no big Shorts channel has already told the same story/angle before scripting.
16. **Captions: 1–4 words at a time, synced word by word** to the forced alignment (one coloured keyword, pain red / win green, never wrapping, auto-shrink to fit). Frame 0 is the exception: two short boxes with both poles. Full sentences on screen = too much text (creator, 2026-12-01).
17. **No years on screen or in the voice** unless the year is the joke ("back then", "13 years later"). Simple words a 12-year-old gets.
18. **Seconds 2–8 decide % viewed.** Line 2 escalates instead of setting the scene; a twist or new fact every 1–2 lines; never more than ~1.5–2 s on the same frame or face; no camera move that only re-frames a shot we've already seen.
19. **Length 40–50 s at 4 w/s (≈160–190 words)** supersedes "length may pass 60 s": Rocky at 62 s got 42% viewed, Buffett at 37 s got 77%; avg watch time stays ~26–29 s whatever the length.
20. **Trending name in frame 0 and the title** when the subject is trending (GTA 6). Hiding a name nobody needs revealed buys nothing.
21. **Frame 0 = motion with a cause, shot like a film** (creator): a static face that holds for 5 s, head-on wiggles or camera orbits read as amateur. Telephoto, low, slight dutch tilt, the camera only follows the action.
22. **Stay current before every video (creator rule, 2026-12-03).** At the PICK stage, before anything else, check: (a) Claude release notes (support.claude.com release notes) and the Claude Code changelog (code.claude.com/docs/en/changelog) for new models, tools, skills or plugin features we can use; (b) GitHub / trendshift for new or trending Claude skills and plugins for shorts, animation, three.js, Remotion, captions, voice, music; (c) YouTube for new tutorials or channels in our style (search "claude animated shorts", "claude code animation"). Note anything new in §14 Tools radar with the date, say in one line what we can use, and never install a third-party plugin without reading its files first and checking its license. Free web searches first; vidIQ credits only with consent.

## 4. Variety axes (change ≥4 per video vs. each of the last 3)

structure · world · character · camera · metaphor · transitions · text_style · ending

**Structure menu:** hidden-identity reveal · countdown · "guess who" quiz · in medias res · object POV
(the chair / car / chip tells it) · two timelines side by side · "the 5 rejections" · myth vs fact ·
"what $X bought" · the one decision · letter to his younger self · split-screen then vs now

**Visual worlds (engine themes):** diner_red · circuit_green · blueprint · sepia_gold · dusk_violet · chalk_teal
(plus custom: `THEME = dict(base=..., acc=..., bg_style=...)`). A theme is only ~20% of what makes a video
look unique. The character, the signature metaphor and the structure matter more.

**Character families:** stick figure (v1) · The Gentleman pill body (v2) · object-characters (egg,
cooker, map pin, ember: `assets/character_variants*.png`) · silhouette · paper cut-out · icon-person · 3D low-poly

## 5. Video log

| # | Date | Person | Structure | World | Character | Metaphor | Length | 3h / 24h / 7d stats | Lesson |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 2026-11-25 | Jensen Huang | chronological, name at ~10s | navy night, green neon line art | green stick figure | chip that cracks / glows | 73s | 3h: TT 549, 11.2s avg · YT 73, 43.3% stayed · IG 209 · FB 42. **24h: YT 1.2K, 59% stayed, 52 likes, +3 subs · IG 1,348 views, 1,096 reach, 100 likes, 15 shares · FB 277 · TT 579, 12.4s avg, 2.1% finish (dead after 5h)** · **YT 6d (Dec 1): 1.6K views, 60.2% stayed, 0:41 avg = 68% viewed, 64% still at 0:30, 59 likes, 4 shares, +7 subs; India 21%, US 14%, male 25–34** | early reveal = curiosity ends at 11s; silent static first second; 4s logo card |
| 2 | 2026-12-01 00:51 | Colonel Sanders ("He Started at 65 With a $105 Check") | hidden identity, name at end | dark diner street, red | The Gentleman | rejection counter + NO stamps | 55s | **YT <24h: 1.2K views, 66.0% stayed, 0:29 avg (~53%), 20 likes, 1 share, 0 subs** (retention curve not ready yet) | Strong start; check 48h/7d. Which hook version went out: confirm with creator. |
| 3 | 2026-11 | Kurt Warner | price ticker ($5.50/hr -> MVP), blank name tag filled at end | bright night-shift supermarket, 3D Blender aisle -> stadium | paper cut-out stock boy | the aisle becomes the field | 47.8s | ~2h: YT 223, 32.3% stayed, 4 likes, +1 sub · IG 1.3K views (reach shown 84, recheck) · FB 132 · TT 250, 4.85s avg, 1.2% finish, most left at 0:01. **YT 5d (Dec 1): 1.0K views, 41.1% stayed, 0:26 avg = 54% viewed, 22 likes, 0 shares, +1 sub; US 76%, age 13–17 56%** | QC 10/10. Posted 20:15 Bucharest on Thanksgiving. In-app KMFDM song on YT/IG/FB. Hook line held only the low point: TikTok punished it. |
| 4 | 2026-11-27 | Black Friday (the name) | countdown: 4 Black Fridays (1869/1951/1961/1981), the one you know revealed last | CMYK newsprint, 4 era palettes | halftone print caricatures + live eyes/mouths | the BLACK FRIDAY rubber stamp (3D, toon); hook = 3D coin-vortex time tunnel into a TV store | 43.6s | Posted 2026-11-27 ~16:00 Bucharest (FB auto via publisher; IG/YT/TT manual). **YT 4d: 136 views, 28.3% stayed, 0:15 avg = 35% viewed, 1 like, 0 subs. Worst video.** | v7 final: cinematic procedural score, striped-robber shoplifter scene, 3D Black Friday store. Off-format topical test. First video with Blender 3D on the RX 6700 XT (toon + ink outlines) + 4-sub-frame motion blur. AI voice (ElevenLabs v4 Adam), 53.6s take sped 1.18x. |
| 5 | 2026-11-28 | Warren Buffett | spite-deal chain: $11.50 handshake → 12.5¢ lowball → buys the mill → dying looms → glowing empire → name → old Buffett wink | stylized 3D feature-film (AI video: Gemini Veo + MiniMax H3), 1960s New England mill town, warm gold → cold blue → night gold | young Buffett (round black glasses, dark suit) aging to 96 | the mill that dies, then lights up window by window | 36.4s | Posted 2026-11-28 ~21:30 Bucharest (YT manual; TT/FB manual). **YT 3d: 186 views, 41.9% stayed, 0:28 avg = 77% viewed (best %), 7 likes, 0 subs; slow trickle from Shorts feed.** Buffett died 2026-12-01 (see §12). | First AI-video episode after Blender/Unreal looks were rejected. No music, no synthetic SFX: clip audio only. AI label on all platforms. IG paused (account disabled, appeal pending). |
| 6 | 2026-11-30 | Sylvester Stallone (told by his dog Butkus) | dog POV, hidden identity: "sold for $40 / turned down $360,000" hook, name held to the end | code-built 3D world (Three.js), Kodachrome dusk -> night blue at the pivot -> gold | Butkus (2D card, sad/happy faces) + invented 70s owner (full body, never a Stallone likeness) | the $40 leash, handed over and handed back | 61.5s | Posted ~00:00 30 Nov Bucharest. YT: own score (no claim, >60 s). TT: LEGACY (slowed down). IG/FB: Love Me Not (Slowed). AI label everywhere. **YT 2d: 1.2K views, 67.1% stayed (best), 0:26 avg = 42% viewed, only 33% still at 0:30, 19 likes, 0 shares, +1 sub; US 26%, Philippines 18%. Retention cliff 0→8 s (≈100%→45%): hook works, setup loses them.** | 4 w/s + digits in captions. Biggest misses fixed before posting: VO order (wrong take in the buyer file), floating legs/hands, code-drawn hands, colour flicker from texture colour space. See §11 QC checklist. |

| 7 | 2026-12-02 ~05:00 Bucharest (22:00 ET) | GTA origin: "They Almost Cancelled GTA. A Bug Saved It." | contradiction hook with the trending name in frame 0 (no hidden identity), bug → wrong side → name origin reveal | code-built Three.js "bug world": dark green night (version A, chosen over light version B), blue pivot, gold payoff | invented cops, masked getaway driver, 90s programmer, exec, testers, 8 launch-night fans, donut cops | the bug: police cars that drive through you; COP/ROBBER lever | 44.9s | (add 3h / 24h / 7d) | First video with 1–4-word error-box captions synced word by word, no years, 4 w/s at 45 s, synthesized SFX, drift-chase opening. Song "Flower in a Hurricane" added in-app. Thumbnail: donut cops "GTA WAS A BORING COP GAME". |
| 8 | 2026-12-03 ~05:30 Bucharest (22:30 ET Wed) | Fortnite "end of an era": "Fortnite's Last Countdown Hits Zero This Saturday" | news-first: the hot fact in sentence 1 (countdown hits zero Sat, no Chapter 8), then The End 2019 flashback, pivot "Here's the thing", nostalgic close + loop | official Epic art edit (fan content policy) in frame 0's purple/gold key-art style, our graphics only where no art exists | none drawn: official key art/skins/maps only (no licensed collab or real-person art) | the countdown clock 00:03 -> 00:00; the Chapter 1 island swallowed by a lensing black hole | 42.2s | (add 3h / 24h / 7d) | First official-art edit. Creator hated toy-block/3D styles for a game topic: "just use the goddamn image". One focal point per shot, captions top. Synth SFX + in-app trending sound (no baked music). Thumbnail: key art + 00:00 + NO CHAPTER 8. |
| 11 | 2026-12-05 (ready to post) | The Great Emu War, 1932: "Australia Declared War on Emus… and LOST" | absurd-true rollercoaster for a "brainrotted 10-year-old": both poles in line 1 ("war against birds… the birds won"), beat every ~2 s, stakes HUD (ARMY / EMUS / BULLETS / DAY) | blocky 3D (our own toy-block style, no Roblox/Minecraft branding), Blender 5.3 Eevee toon + inverted-hull outlines, red outback + mesas; 2D inserts (telegram, blueprint, newspaper) | blocky soldiers (kid gunner, major), camera guy, blocky emus | the bullet counter draining 10,000 → 140 while EMUS stays undefeated | 47.8s | (add 3h / 24h / 7d) | Exactly 4 w/s via atempo (rubberband sounded scuffed). Canvas 2D, painted stills and organic 3D all rejected before blocky won. Synth music rejected 3x; final = Myuu "Final Boss" (verify terms, credit) + NO MUSIC master. Physics/prop QC caught: floating soldier, reversed peck neck, gun not aimed at emus. Cover = staged face-off render (scared soldier vs giant emu), not a video frame. |

## 6. What worked / what didn't

- ✅ Underdog → giant stories. Quotable closing lines. Color coding. Clean, high-contrast text.
- ✅ v2: hook in frame 0, reveal held to the end, 1s loop bridge, richer pseudo-3D shading.
- ❌ v1: setup before the hook, early name reveal, small text (~4% height), long logo card.
- ⚠️ Both videos share a dark room + hanging lamp + one mascot + top captions. Break that pattern next.
- ⚠️ The reference grid (`assets/reference_pagani_grid.png`) is another channel's style. Learn from its pacing, but don't converge on its look. Copying another channel's look is its own "unoriginal content" risk.

- ✅ v3 (Warner): bright world + paper cut-outs + real 3D plates broke the dark-room pattern. Shelf price-label captions in the lower middle. Creator loved the style and the stop-motion wobble of the figures.
- ❌ v3 first pass: 3D rendered in the 2-CPU cloud at 720p/15 fps looked low-quality and laggy. **Render 3D on the creator's PC** (Claude desktop app + `C:\MemorableStories`, double-click a .bat). Blender 5.3 installed there.
- ❌ Flashes: a baked-in light flicker, a strobe and flash transitions read as glitches. **No flicker or flash effects.** An engine bug also showed a bg-colour frame at every wipe (fixed in render.py).
- ❌ Plates played at non-native speed (20 fps or 8 fps) stuttered. **Fixed: plate() blends neighbouring frames.** Render plates at 30 fps.
- 🎵 Music: the creator prefers a real track at full strength from frame 0 (no muffled build-up), sitting low under the voice (FLAT mode, MUSIC_LEVEL about 0.055). They chose a copyrighted song (KMFDM "Megalomaniac"), so expect a Content ID claim. Keep a claim-free engine-music master.
- 🎙️ ElevenLabs: one line per paragraph, numbers spelled out. 16 lines split into 37 segments, mapped 1:1 in CAPS/PLAN.
- ✅ Instagram is our best platform so far (Jensen: 100 likes, 15 shares). Audience there: 98% male, 18–24 (Warner). YouTube recovers over 24–48h. TikTok decides within ~5h and has killed both videos at 0:01: fix the first second for TikTok.
- 📤 **Publishing workflow that works:** export a NO-MUSIC master (voice + SFX), add the song inside each app (licensed, no claim, links to the sound page). YouTube app: add sound, set Schedule. Instagram: no Schedule on this account → Save draft (keeps music, cover, caption, "Also share on" Facebook Page) and publish at the slot. TikTok: scheduling only on desktop and can't add library sounds there → save a draft in the app. Post at **20:15 Bucharest** (13:15 ET), right after the creator's class, reply to comments in the first hour.
- 📝 Captions: no promises of a long video until the channel has viewers. Instagram: max 5 hashtags. YouTube: keep the name out of the first 3 hashtags. Pin a comment on every platform (as the Page on Facebook). Never paste the caption into the comment box.

- 🎬 v4 (Black Friday) production upgrades that worked: **3D on the RX 6700 XT through the desktop app** (Eevee toon shader = Diffuse→ShaderToRGB→constant ramp + inverted-hull ink outline, motion blur on, RGBA PNG plates, ~1 s/frame at 1080x1920). **Apply scale before the Solidify outline** (non-uniform scale = speckled outlines). **Never teleport keyed objects** (motion blur smears the jump into a streak): wait at the start point at scale 0. Composite plates with their borders outside the frame (a shifted plate shows its edge as a straight cut).
- 🎬 Engine v6: `MB=4` env = real motion blur (sub-frame averaging, 180° shutter); `ink` caption style (black slabs that grow word by word, stamp words inverted); `slide` transition; `newsprint` bg. Live eyes/mouths: characters are sprites drawn once at 3x, with blinks/saccades/mouth drawn live on top (`blit(..., over=fn, shadow=...)`).
- 🪝 Frame 0 of v4: huge panicked face + 3D coins masked around the face (they burst out from behind the head) + boom/stamp/coin cascade from the first frame, both poles in line 1 ("Black Friday crashed Wall Street. Now it's selling you a TV."). Compare TikTok 0:01 drop vs Warner.
- ⚠️ Creator feedback: the R.I.P. tombstone read as corny, replaced by "crumple → bin → paint roller → neon sign". Counted narration ("number two, number three") sounded robotic: put countdown numbers on screen, not in the voice.
- 🎙️ ElevenLabs v4: audio tags in brackets work ([intense, punchy] per clause), turn Auto-tag off, generate line 1 separately several times. No paid ElevenLabs SFX for now (free plan isn't licensed for commercial use): all SFX synthesised in story.sfx().

- 🪝 Creator verdict on v4 draft 1: **coin sound "bad", 3D coin spray "very bad", mouth flapping with no voice = illogical.** Rule: **every motion needs a cause** (logic filter). Fix that shipped: a Blender rigid-body tower of coins on the banker's desk topples toward camera; his jaw drops ONCE on the impact and holds (tremble only); eyes follow the coins. No idle mouth motion on characters who aren't speaking or reacting. Never let 3D objects pass "through" a 2D character: give them a physical place (desk in front, character behind).
- 🔊 Coins: random sine pings sound cheap. Use modal synthesis (strike transient + inharmonic disc modes 1/1.58/2.33/3.12/4.41), 3-5 bounces with shrinking gaps, a wood thump per hit, a granular pile slide, one Euler's-disk spinner; time impacts to the plate's motion energy.
- 🧊 Blender on the RX 6700 XT (AMD): Glossy BSDF / Diffuse lighting in Eevee produced black spikes where stacked coins touch (cloud render was clean). **Robust toon = self-computed N·L from Geometry normal → ramp → Emission** (no BSDF, no shadows, no AO): identical on every GPU. Rigid bodies: space stacked objects by their full evaluated thickness (outline shells count) or they explode; push stacks with a slow kinematic paddle that starts behind them, not inside.

- 🌀 **Shipped hook (v4 final): the coin-vortex time tunnel.** One continuous Blender shot (bf_vortex.py, 114 f, ~1 min on the RX 6700 XT): the banker is a textured card INSIDE the 3D scene, gold coins orbit him on spiral rings (ring rotation integrated from a smooth speed curve, keyed every frame), he is flung out, the camera dives through the tunnel into a store with a TV wall. Frame 0 = big sharp screaming face + coins (Laplacian sharpness checked). Composite opaque plates WITHOUT the engine's extra motion blur (MB=1 for that scene) so frame 0 stays crisp; add a slow push-in after the camera lands so nothing freezes.
- 🧭 Process that worked: storyboard 10 options as rough frames, creator picks; then build, measuring frame-0 sharpness and per-frame motion (no isolated jumps) before showing anything. Research note: faces win first fixations (~100 ms detection); "design complexity" helps, raw clutter hurts; in fast feeds one clear focal point + an organised busy world beats a crowd of equal elements.

- 🔊 **Real SFX library on the creator's PC:** `Desktop\sound effects for claude` (GDC 2026 game-audio bundle, ~125 packs, royalty-free; don't redistribute raw files). v4 used: Ting Coins, Foley Coin Flip, Scratch-card coin taps (layered into a coin swirl whose density/pitch follow the vortex), Effective Trailer Booms (frame-0 hit), 344 Audio metal pass-by + wind rush, Colossal Impacts "Woosh Debris", ESM shopping walla, thermometer beep (scanner). Search it first for any new sound; synthesis is the fallback. Copies live in stories/04_blackfriday/sfx (excluded from the toolkit zip).
- 🪙 Coins now carry an engraved face (rim, beads, LIBERTY ★ GOLD ★ 1869, star, date, laurel, lathe lines) as an overlay emboss map in coin-local coords (u = x·sign(Nz) so both faces read correctly) + procedural reeded edges.

- 📊 **Analytics review 2026-12-01 (YouTube, all videos):** hooks improved (stayed-to-watch 28% → 41% → 60–67% on Jensen/Rocky/KFC). Every video gets ONE ~24h test burst and then flat-lines at ~1–1.6K (97–99% new viewers, 0–4 views in the last 48h): it didn't unlock the next tier, it wasn't punished. Weak points: **% viewed (42–54%) and shares (0–4)**; only Jensen (searched name, shares) brought subs (+7). Fix order: tighter middle + loop, share-worthy facts/trending topics, more volume (3–4 Shorts/week). Topic explainers lose (Black Friday worst on every metric).
- 📱 Platforms (creator, 2026-12-02): TikTok ~80 views max (creator thinks shadow-banned), Instagram good (~2K, except BF and Buffett), Facebook mediocre. **YouTube is the priority.**
- 📣 Follow CTA: no generic spoken "follow for more" (breaks the loop, lowers % viewed). Next video: test ONE specific spoken CTA (~1.5 s, a promise of the next video) and compare follows/1K views and % viewed vs GTA. Bigger lever: a recognisable series ("Game origins", "Famous before famous").

## 7. Ideas backlog

- DONE #6: Stallone / Butkus. Strong options found 2026-11-29 (vidIQ): **Usain Bolt** "his spine is curved, fastest man ever" (search +287%, ~1.2M/mo); **Grandma Moses** "started painting at 78" (late-starter Shorts did 234x in the niche; feeds the "They started after 60" long-form). Sara Blakely script v2 still ready (re-time it to 4 w/s).

- (add story ideas here: person, angle, structure, signature metaphor)
- **Warren Buffett tribute (died 2026-12-01, age 96):** search spike lasts ~2–3 days. Respectful angle, not the spite story again: "He was one of the richest men alive. He's giving 99% of it away" (will: >99% to charity). Also: refresh the old #5 title/description/pinned comment as a memorial. No clickbait about the death.
- **Game origins series** (GTA worked as a format test): other games that began as something else or were saved by an accident. Verify each with 2+ sources.
- **NEXT (script ready): Sara Blakely** — fax machines door to door 7 yrs → $5,000 → youngest self-made female billionaire (2012). Metaphor: slammed doors. Captions printed on fax paper. Female lead, face-first frame 0. See section 9.
- Tom Brady: 199th pick → 7 Super Bowls. Hook: "199 players were picked before him. He won seven Super Bowls." Keeps the football audience.
- Steve Harvey: lived in his car for ~3 years → TV host. Metaphor: the car as his home.
- Jim Carrey: family lived in a van; wrote himself a $10M check, later paid $10M for one movie. Metaphor: the check.
- Chris Gardner: homeless with his toddler son, slept in a subway station bathroom → millionaire. Metaphor: the locked bathroom door.
- Oprah: demoted from the evening news as "unfit for TV" → media empire. Female lead.
- Michael Jordan: myth vs fact ("cut from his team" = put on JV). Structure: myth vs fact.
- Arnold Schwarzenegger: arrived in America with almost nothing and broken English → Mr. Olympia, movie star, governor.
- J.K. Rowling: single mom on welfare, rejected by many publishers → best-selling series. (Avoid the rejection-counter look used for Sanders.)
- (verify every fact with 2+ sources before scripting)
- Nadia Comaneci: "the scoreboard that couldn't show 10" (shows 1.00), digit board metaphor, Romanian angle
- Jan Koum: "the door", food-stamp office door, 1992 vs 2014 split screen (Immigrant founders cluster)

## 9. Next video script (draft v2, 2026-11-29): Sara Blakely, "The doors"

Rewritten for rules 11–15. Hook = contradiction (door-to-door fax sales CAUSED the billion). Pivot phrase "Here's the thing." on line 7 = the light turns night blue. Odd detail: her mom drew the patent sketches. ~135 words ≈ 38–39s at 3.5 w/s (v1: ~103 words for ~40s). Frame 0: extreme close-up of her wincing as a door slams an inch from her nose (SLAM + motion + full hook line on fax paper).

1. She sold fax machines door to door for seven years. That's exactly why she became a billionaire.
2. She'd failed the law school exam. Twice.
3. Every day, doors slammed in her face.
4. One night, she cut the feet off her pantyhose. That was the whole idea.
5. Five thousand dollars. No investors. She wrote the patent herself, and her mom, an artist, drew the sketches.
6. Every hosiery mill said no.
7. Here's the thing. Seven years of slammed doors had made her immune to no.
8. So she kept calling, until one mill owner asked his daughters. They said yes.
9. Then Oprah named it one of her favorite things.
10. Twelve years later: the youngest self-made female billionaire in the world.
11. (creator opinion) Honestly? Those doors were her real business school.
12. Sara Blakely. Spanx.
13. Every no is just practice for the yes.

Sources: Stanford GSB (fax machines 7 yrs, door slams, $5,000, no investors), CNBC (LSAT twice), Yahoo/Forbes (mill owner's daughters, Oprah Nov 2000, youngest self-made female billionaire 2012), National Inventors Hall of Fame fact sheet (wrote her own patent, her mother, an artist, sketched the prototype for the application; mill owner in North Carolina convinced by his daughters), Britannica ($5,000 savings, wrote her own patent application, 2012 billionaire), Fortune (self-funded, $1.2B Blackstone deal 2021). Note: Wikipedia says a patent attorney finalized the application for $750, so say "wrote the patent herself", not "filed it alone".
Visual safety: the product is shown as an object (scissors cutting stockings on a table), never on a body.
Before scripting final: check that no big Shorts channel already did "fax machines door to door → Spanx" (rule 15).

## 8. Long-form plan

- One 6–10 min YouTube video per theme cluster ("They started after 60", "Fired before famous", "Immigrant founders").
  Each long video gets 3–5 Shorts that tease it (pinned comment + related video link).

## 12. Session lessons, 2026-12-01/02 (#7 GTA, bug world)
- **Process:** analytics review → topic (creator wanted GTA 6 + the trailer song) → angle A "the bug that made GTA" (vs "why 13 years", "Lemmings creator") → vidIQ outlier search (5 credits, ~60 left until 27 Dec): 3 small channels told the same bug story that week (10–30K views), so we differentiated with the $1.8B hook, the "wrong side" twist, the toy-car name detail and 45 s length.
- **Facts used (2+ sources each):** started as Race'n'Chase at DMA Design; called awful, crashed, nearly cancelled more than once (Gary Penn: Gamasutra/GameSpot/PCGamesN); police pathfinding bug rammed the player, kept as a feature (TechSpot/Destructoid/PC Gamer); name clashed with a Matchbox slot-car racer (GamesRadar); GTA 6 ~$1.84B by release day = Sensor Tower estimate incl. pre-orders (Fox/80.lv) → always "estimated".
- **Voice:** ElevenLabs Katie (v4) read at ~3.1 w/s; cut by word alignment and tempo ×1.24 to exactly 4 w/s. Changing one line = re-record only that line and splice it (assemble.py takes line 1 from a second file). Check line 1 by ear: pocketsphinx mishears "G.T.A.".
- **Captions:** chunks.py builds 2–4-word chunks from the aligned word times (*red*, +green+ markup), error-dialog style for this world, one line, auto-shrink.
- **Frame 0 iterations (creator):** furious cop face holding 5 s = stale; camera orbit = clunky; head-on chase with a grinning driver + wiggle = "a joke". Shipped: telephoto drift chase (red car slides out of a corner and past the lens, one cop spins out), the cars at constant speed through the curve, tense masked driver. The money line became a midnight-launch crowd (clock flips to 00:00, doors open, fans cheer, board counts to $1.8B), chosen from 5 options. Donut cops (creator idea) illustrate "boring cop game".
- **SFX:** creator's sound library is gone → synthesized in `make_sfx.py` (siren yelp with doppler, engine, tyre squeal, whoosh, metal crash, bell, stamp thud, clicks, crowd), ducked under the voice (−62% while speaking), kept extra low under the first hook words (the siren masked "A bug almost killed GTA"), mix loudnormed to −14 LUFS. Only audio changes → replace vo.mp3 and rerun RENDER.bat without deleting frames (re-mux only).
- **Two looks from one file:** `THEME='A'|'B'` + `T(a,b)` colour switch; two packages with different folder and output names (gta_A / gta_B → gta_final_A/B.mp4). Creator chose A (dark green) over B (light toy-city).
- **Thumbnails:** 5 options rendered from clean frames (captions hidden), text 3 lines bottom-centre ≤80% width, checked on the 3:4 crop. Creator picked the donut cops "GTA WAS A BORING COP GAME".
- **Posting:** ~05:00 Bucharest = ~22:00 ET (good US evening slot). YouTube category Gaming, AI use = Yes, song added in-app, under 60 s.

## 13. Session lessons, 2026-12-02/03 (#8 Fortnite, official-art edit)
- **Topic + facts:** Chapter 7 ends Sat Dec 5, 2 PM ET ("Out of Time" event); no Chapter 8; Fortnite Infinite Season 1 follows; lockers carry over. Fortnite is NOT shutting down: never say or imply it. The End (Oct 13 2019): rocket, black hole, ~2 days offline, Twitter turned into the black hole, ~7M watched, Twitch record (~1.7M), Konami code arcade.
- **Script rule (creator):** start with the hottest news, never save it for last ("This Saturday, Fortnite's countdown hits zero for the last time. There will never be a Chapter Eight.").
- **Look for game topics:** viewers must recognise the game in frame 0. Our own 3D/toy-block worlds and MPFB realistic faces were rejected (uncanny, "no difference", cluttered, "too small"). What worked: Epic's official key art full screen with a countdown board = frame 0, then every shot one official image with motion, one focal point, nothing overlapping, captions at top. Our graphics only where no art exists (switch, phone, counter, arcade, delete bar) and always big and centred.
- **Epic Fan Content Policy:** monetized fan videos OK; no logos as branding (crop map logos out), no implied endorsement, skip licensed collab art (Miku/Teto, musicians, statue likeness). Description must end with: "Fortnite and all related art are trademarks of Epic Games. This video is not endorsed by or affiliated with Epic Games."
- **Image tricks:** inpaint map labels (OpenCV, white low-sat mask + dilate) before distorting a map, or the black hole twists them into "misspelled" words. Gravitational-lens shader (rs = r - R²/r + spin) beats a flat swirl. Split an image in two with canvas clip paths; VHS rewind look (chroma split, scanlines, rolling bar, "◀◀ REWIND / ▶ PLAY OCT. 13 2019") makes a flashback without new art. Vertical whip blur on cuts.
- **QC additions:** reset canvas state every frame (textAlign leaked from one shot and pushed a number off screen); auto-fit big numbers to 940 px; a contact sheet every 0.5 s caught 6 problems the creator would have seen.
- **Audio:** synthesized SFX (clock tick/tock, alarm-clock ring on zero, booms, whooshes, crack, tape rewind, delete-bar beeps, rocket, rumble, power-down, buzz, phone ping, counter ticks, 8-bit blips/lasers, stamp) ducked by sidechain under the voice; final −14 LUFS.
- **Music:** ACE Music free account works only with **ACE-Step v1.5 XL** for downloads + commercial use (ACE Music v1 = no downloads on free). Cloud shell can't reach acemusic.ai; download in the built-in browser to Downloads, then stage. Creator rejected the generated epic track → trending in-app sounds instead. Kids/gaming picks (vidIQ Nov 18–Dec 1): Zany Emote Fortnite, Midnight City (M83), Детство (Rauf & Faik), Tom Odell "When I Close My Eyes", Montagem Diosa (Slowed), Ritmo Salsa. Upload the NO_MUSIC master and add the sound in-app at ~15–20%.
- **Posting:** 05:00–05:30 Bucharest Thursday (22:00 ET Wed) to ride 2 days before Saturday's event. Tags lead with "is fortnite ending" and "fortnite chapter 8". Pinned comment: "What chapter did you start playing in?"

## Machine log

```json video-log
[
 {
  "id": "01_jensen",
  "person": "Jensen Huang",
  "structure": "chronological, name revealed at ~10s",
  "world": "navy night sky, green neon line art",
  "character": "green stick figure",
  "camera": "static",
  "metaphor": "chip that cracks and glows",
  "transitions": "hard cut",
  "text_style": "pop captions top, key word green",
  "ending": "quote line -> 4s logo card",
  "length": "73s"
 },
 {
  "id": "02_sanders",
  "person": "Colonel Harland Sanders",
  "structure": "hidden identity: 1,009 rejections hook, name held to the end",
  "world": "dark diner street, dot grid, hanging lamp, red glow",
  "character": "The Gentleman (red pill body, hat, cane, goatee hidden until reveal)",
  "camera": "slow push-in",
  "metaphor": "rejection counter + NO stamps",
  "transitions": "hard cut + whoosh",
  "text_style": "pop captions top, key word red",
  "ending": "name card -> lesson 'never too late' -> 1s brand bridge loop",
  "length": "54s"
 },
 {
  "id": "03_warner",
  "person": "Kurt Warner",
  "structure": "price ticker: each beat re-prices him ($5.50/hr -> CUT -> 11 passes -> 414 yds -> MVP), blank name tag filled at the end",
  "world": "bright night-shift supermarket, 3D low-poly aisle that turns into a stadium",
  "character": "paper cut-out stock boy with apron and a blank HELLO name tag",
  "camera": "3D dolly down the aisle + lateral drift on paper scenes",
  "metaphor": "the grocery aisle becomes the football field",
  "transitions": "label wipe (paper strip slides across)",
  "text_style": "shelf price-label captions, lower-middle, dark ink on paper, key word on yellow/red label",
  "ending": "name tag hand-lettered -> closing line in the empty aisle -> price-gun beep loops to frame 0",
  "length": "~45s"
 },
 {
  "id": "04_blackfriday",
  "person": "Black Friday (the name itself)",
  "structure": "countdown of four Black Fridays (1869 crash, 1951 sick day, 1961 Philly cops, 1981 'in the black'), the one you know revealed last",
  "world": "CMYK newsprint: halftone dots, ink outlines, misregistered print, four era palettes",
  "character": "halftone print caricatures, one per era (financier, factory worker, traffic cop, ad man)",
  "camera": "newsreel handheld sway + punch-in on every stamp hit",
  "metaphor": "one heavy black rubber stamp BLACK FRIDAY slams down in every era, numbered 1-4",
  "transitions": "newspaper page slides up (vertical push)",
  "text_style": "ink-slab captions: white type stamped on black ink blocks, stamp words inverted, cyan win / red pain",
  "ending": "the stamped page is crumpled into a bin, fished out and paint-rolled into a neon sale sign -> shopping cart -> final unnumbered stamp slam on CURSE -> loop",
  "length": "~44s"
 },
 {
  "id": "05_buffett",
  "person": "Warren Buffett",
  "structure": "hidden identity: spite purchase hook, the 12.5-cent letter as the turn, name held to the end",
  "world": "stylized 3D feature-film 1964 New England mill town, golden hour (AI video plates)",
  "character": "young Buffett: thick round black glasses, charcoal suit, burgundy tie; old mill owner in tweed",
  "camera": "character-led follow shots and slow push-ins on faces",
  "metaphor": "the letter 12.5 cents lower (spite) -> the mill becomes the empire",
  "transitions": "hard cuts on the voice",
  "text_style": "pop captions top, accent words gold",
  "ending": "name reveal at the mill door -> closing line on the street -> loop to the furious face",
  "length": "~40s"
 },
 {
  "id": "06_stallone",
  "person": "Sylvester Stallone (Butkus POV)",
  "structure": "dog-POV hidden identity: $40 sale vs $360,000 refusal hook, pivot 'Here's the thing.', name revealed in the last 4 s",
  "world": "code-built Three.js city: QUIK MART street, flophouse, bar TV, notebook close-up, studio office, night run, theatre stage",
  "character": "Butkus 2D card (sad/thin/happy/side-walk) + invented 70s owner rig (body card + hip-pivot legs), executive, buyer",
  "camera": "dog-height, camera travels between sets (arc through the sky), linear push-ins",
  "metaphor": "the leash: handed to a stranger, handed back after the deal",
  "transitions": "camera travel + light change (amber -> blue -> gold)",
  "text_style": "pop captions top, Inter Display Black, amber accent, red pain words, digits for all numbers",
  "ending": "pair walks off under gold light -> quick travel back to the frame-0 street (loop)",
  "length": "61.5s"
 },
 {
  "id": "07_gta",
  "person": "GTA (the game's origin)",
  "structure": "contradiction hook with the trending name up front, bug -> 'Here's the thing: they picked the wrong side' -> name-origin reveal",
  "world": "code-built Three.js bug world: dark green night city, top-down test level, 90s office, midnight game store",
  "character": "invented cops, masked getaway driver, 90s programmer, exec, testers, launch-night fans",
  "camera": "telephoto drift chase, top-down city, push-ins, CRT close-ups",
  "metaphor": "the bug: police cars that drive straight through you; COP/ROBBER lever",
  "transitions": "hard cuts on the voice between sets",
  "text_style": "1-4 word error-dialog captions synced word by word, pain red / win green",
  "ending": "GRAND THEFT AUTO typed on the CRT -> chase drives back in and lands on frame 0",
  "length": "44.9s"
 },
 {
  "id": "08_fortnite",
  "person": "Fortnite (Chapter 7 finale, 'Out of Time' event)",
  "structure": "news-first hook (countdown hits zero, no Chapter 8) -> what's next (Infinite, skins stay) -> 2019 The End flashback -> 'Here's the thing' -> chapters/islands -> nostalgic close",
  "world": "Epic official art (key art, chapter maps, skins) with code-built motion: push-ins, split, VHS flashback, lensing black hole, phone, arcade",
  "character": "official key art only; no drawn game IP",
  "camera": "push-ins, whip-blur cuts (vertical), push into phone screen",
  "metaphor": "countdown clock; the Chapter 1 island swallowed by a black hole",
  "transitions": "vertical whip blur on cuts, flashes only on impacts",
  "text_style": "purple rotated boxes top, red pain words, gold win words, 2-4 word chunks",
  "ending": "last island pulls back into the frame-0 key art with 00:03 (loop)",
  "length": "42.2s"
 }
]
```

- 04 Black Friday: chill test version uses a fully procedural lo-fi bed (stories/04_blackfriday/gen_chill.py: 82 BPM, Dmaj7-C#m7-Bm7-Amaj7 EP chords, swung dusty drums, vinyl crackle; A major so it matches the A-pentatonic coin blings). Mixed with `--song chill_bed.wav --flat`, SONG_START=0 (default 60 s would be silent on a 48 s bed!), MUSIC_LEVEL=0.055 (music about 7 dB under the voice). Claim-free, so it can be uploaded with the music baked in. Compare its retention against the no-music master.
- 04 Black Friday music feedback: the chill lo-fi bed was rejected ("too loud, elevator music"). The replacement is a procedural hype trap bed (stories/04_blackfriday/gen_hype.py): A harmonic minor (Am F Dm E), about 136 BPM, tempo-fit so the beat starts at 3.0 s and the drop lands on the story's turn, with distorted 808 slides, rolling hats, bell arp, saw lead in the drops, and a strip-down for the opinion line. Mixed with SONG_START=0 and MUSIC_LEVEL=0.075 (about 5 dB under the voice; 0.04 made the narrator too loud). Lesson: tie the music's structure to the story marks, and default to hype over chill for this channel.
- 04 Black Friday v6: the creator called the end-of-vortex TV wall "lazy" (a pale room with an identical grid of screens, frozen after 2.9 s). Rebuilt it in 3D as a dark Black Friday electronics aisle (bf_vortex.py v2 store, make_store_tex.py): a hero TV on a wooden end-cap shelf against a red panel, a red neon BLACK FRIDAY sign, DOORBUSTER edge strips, boxed VISTRA TVs (invented brand), side shelves of angled demo-screen TVs, ceiling light strips, and a "-70%" tag that a coin knocks swinging. Coins flung out of the tunnel fly in over the lens and land on the shelf, with clink SFX at the simulated landing times. The camera creeps and lifts after landing, so it never freezes. NF went from 114 to 120. Lessons: (1) a product shot needs a context prop (shelf, tag, store); a flat grid of screens reads as lazy. (2) If you change anything visible at the tunnel's end, re-render the WHOLE shot: the store shows through the tunnel from frame 1. (3) Coins lying flat at eye height are invisible, so lift the camera a little. The full 120-frame shot renders in about 2 minutes on the RX 6700 XT.


## 7. Session lessons, 2026-11-27 (Black Friday v5 → v7)
- **Music:** chill lo-fi was rejected ("elevator music"). The creator picked **cinematic** (taiko, strings, brass, choir) out of 5 procedural options: phonk / cinematic / disco / synthwave / boombap (`stories/04_blackfriday/gen_songs.py`). Every bed is tempo-fit so the drop lands on the story's turn, strips down for the opinion line, and ends on one ringing chord (no hard stop). Mix with `--song song.wav --flat SONG_START=0 MUSIC_LEVEL=0.11`: the creator wants the narrator *quieter*, so music sits ~4 dB under the voice. SONG_START defaults to 60, which is silent on a short bed!
- **Polish checklist for procedural audio:** attack/release ramps on every note, one continuous crossfading pad, reverb send, kick sidechain, bus compression, soft clip, long cosine fade-out.
- **3D store (hook end):** a flat grid of TVs reads as lazy. Products need context: shelf, price tag, boxes, neon, store aisle. A coin knocks the tag swinging (logic filter). The whole 120-frame shot renders in ~2 min on the RX 6700 XT. Re-render the whole shot if anything visible through the tunnel changes.
- **Shoplifting beat:** the traffic map alone didn't read. Whip-pan to a 1961 storefront with classic striped robbers (mask, beanie, "$" sack). The whistle freezes them and the overtime clock pops below the captions. Keep characters above the caption band.
- **Covers:** keep cover text ≤ ~80% of frame width. The IG grid crops to 3:4 *and* zooms, which cut the edges of the first cover. IG cover can only be changed in the phone app, not on desktop.
- **TikTok AI label** can't be added after posting on this account. Tick it BEFORE posting (or add "🎙️ AI voiceover" to the caption).
- **Next video:** a story chosen for a big 3D showcase, planned from the start around the RX 6700 XT (Blender, multiple full 3D shots).

## 8. Tools & workflow (new)
- **vidIQ (free, 150 credits/month, resets on the 27th):** connected to channel @memorablestoriesofficial. Spend credits ONLY with the creator's consent, mainly on trend / outlier / keyword research (~10 credits per video: 1 outlier + 1 keyword search). Free: balance, channel list, the vidIQ website's tag cards and "Publish tags" button. Findings 2026-11-27: "black friday history" is ~50K/mo with low competition. Breakout format in the niche = **surprising-origin / myth-bust with the twist in the title** (e.g. "The 1 Penny Trap That Invented 99 Cent Prices", 1.9M on a 10K-sub channel). "nvidia's ceo" was trending +546% → retitled the Jensen video.
- **Auto-publisher (C:\MemorableStories\publisher):** `publish.py` + .bat launchers; preview first, publishes only on POST or `--yes`. Facebook Reels + first comment ✅ working (Meta app "MS Publisher" 1137257498911689, permanent Page token in config.json). Instagram upload ❌ "ProcessingFailedError" on rupload, to debug. YouTube ⏸️: OAuth works, but `channels.list(mine)` returns no channel (brand-account identity issue), to debug; YouTube API uploads from unaudited projects are forced private anyway, so the plan is a manual upload + scripted metadata/comment. TikTok stays manual (unaudited apps can only post private).
- **Working rules from the creator:** don't update the bible every prompt, only ask at the finish line when a video is done. Keep token use lean; the creator keeps 3% weekly for emergencies, so ask before heavy work (renders, research, browser automation).

## 9. Session lessons, 2026-11-28 (#5 Buffett, AI-video pipeline)
- **3D direction rejected.** Full-3D Blender town (OSM geography) read dull/empty, Unreal 5.8 + Game Animation Sample read like a game ("black figure walking", clipping). The creator wants a vibrant, playful, character-led stylized 3D feature-film look → **AI video clips** now, edited with the toolkit. Animation can be a bit clunky; atmosphere, faces and colour must be alive. Camera close to the character.
- **AI video tools (free tiers):** Gemini/Veo (best look + native sound, ~4 clips/week, resets weekly ~00:07), **MiniMax Design desktop app** (official, design.minimax.io; 3000 free credits; agent chat UI: Models → Video → tick ONLY the model you want). Costs there: **MiniMax H3 768p = 70 credits/s** (6s = 420), H3 2K 120/s, Kling 240-480/s (too expensive), **Veo 3.1 is members-only** (fails on free credits, nothing charged). H3 Image: 4 variations ≈160 credits. Hailuo web: 768p 5s = 35 credits, slow non-member queue. Kling free queue too long → dropped. Never farm multiple accounts (ToS ban risk).
- **Consistency recipe:** make a character still first (Gemini image / H3 Image), keep 1080x1920 JPG refs in `buffet\veo\refs\` (Hailuo rejects big PNGs), then every clip uses a ref as **exact FIRST FRAME** with a beat-timed prompt (0–2s / 2–4s / 4–6s), "same face the whole time", "no text/logos/extra fingers/morphing/cuts", faces in upper/middle frame.
- **Watermarks:** Hailuo/MiniMax free clips are 768x1344 with a mark in the bottom ~60 px → extract plates with `crop=720:1280:24:0,fps=30`. Because the mark is cut, the platform AI label is mandatory.
- **PLAN THE CLIPS TO THE VOICE (biggest waste this time).** Prompts were written before timing, so 6s clips got stretched/sped/trimmed (1.45x, 0.4x slow-mo read as laggy, jump cuts read as "accelerated"). Next time: lock VO → `render.py info` scene times → one clip per 2-3 consecutive lines with the exact duration and internal "then cut to" beats → generate all clips from one prompt sheet → play at 1.0x. Budget before generating (40s on H3 768p ≈ 2800 credits; use Gemini's weekly quota first).
- **min_scene padding:** the engine pads every scene to ≥2.2s, so one-word lines ("$11.50", "Deal.") as separate scenes create dead silence. Merge them into one continuous scene (one take) instead.
- **Audio:** the creator removed the music and the synthetic whoosh/thud/ding SFX ("bad SFX"). Final = voice + the clips' own sound (`stories/05_buffett/make_ambient.py`, mixed ×2.2 under the voice, loudnorm -14). Build with `NO_MUSIC=1` and `def sfx(A): pass`.
- **Zooms:** linear, tiny (1.00→1.06), continuous across cuts inside one take. Avoid ease-in/out zooms that restart at each cut.
- **Thumbnail:** a frame of the most emotional face (furious young Buffett, fist with crumpled letter) + 3 lines bottom-centre (white "HE BOUGHT IT / OUT OF SPITE", gold "$1 TRILLION"), Inter Display Black with black stroke; check the 3:4 crop.
- **YouTube Studio:** "AI use" → Yes (adds label, no reach hit); Category = Education, education type = None. A "Sorry, we were not able to save your video" error: video stays saved as private → F5 → Content → finish there; the "½" character is a suspect, write "12.5".
- **vidIQ 2026-11-28:** "warren buffett story" +45% demand (~30K/mo, comp 52); "warren buffett" ~1M/mo; "berkshire hathaway history" ~15K; "charlie munger" +37%. vidIQ titles score emotional "bought it out of pure spite" phrasing highest; check them for false claims (one said "revenge on his boss").
- **Instagram** account disabled 2026-11-28, appeal submitted. Don't create a new account; pause IG auto-publishing; post YT/TT/FB.
- **Sonniss** sound packs deleted by the creator (not usable with AI). Don't use them.

## 10. Session lessons, 2026-11-29 (reference teardown + skill)
- **Reference studied:** youtube.com/watch?v=OtbLL6OBNE4, a creator recreating a viral 2D-characters-in-3D-world Shorts channel (29M-view short, 200M+ on 80 shorts) with Claude + Three.js + Remotion. Take the script and process lessons, **not the look** (copying another channel's look = unoriginal-content risk, §6).
- **Their script formula (measured on 20 shorts):** paradox in sentence 1, no intro → escalation → pivot with the same two words ("You see", 14/20) → payoff → twist in the last line. ~4 words/second, basically no dead air. → became rules 11–13.
- **Their visual rules:** lighting follows the story (warm setup, deep night blue at the explanation); 12/20 have one hard cut or none, the camera travels into the next moment instead; ink outlines on ~3/4 of edges; no pure black (purple shadows at sunset); backgrounds blurred so the eye goes to the character. → rule 14.
- **Measure, don't opine:** they turned every 2s of video into a 60-frame contact sheet, tracked the camera with phase correlation, measured brightness/contrast/saturation per shot. Their first tool said "camera still 80% of the time"; a closer check found it moves in 65% (slow push-ins the tracker missed). Lesson: measure reference outliers (w/s, pivot time, reveal time, cuts, motion share) before copying, and sanity-check slow moves. Costs vidIQ credits to find outliers: ask first.
- **Multi-agent tip:** when several agents work on one project, split the files, not just the jobs (each owns its files, merge file by file).
- **New skill `memorable-stories`** (drafted 2026-11-29, save it from the proposal card): holds the stable process (PICK → … → BIBLE), working rules, script craft and policy. The bible stays the channel memory and still gets uploaded every chat; when they disagree, the bible wins.
- PROMPT.md updated: word count now follows the bible (§2 + rule 12), script craft rules added.


## 11. Session lessons, 2026-11-29 (#6 Stallone / Butkus, code-built 3D look)
- **Video #6 "The $40 dog":** told by Butkus (dog POV). Three.js world built in code (2D cards lit in 3D, ink outlines, Kodachrome-dusk palette: amber -> night blue at "Here's the thing" -> gold at Best Picture). Rendered on the creator's RX 6700 XT via `RENDER.bat` (puppeteer-core + installed Chrome, 1 Chrome per worker, workers = CPU threads/2, max 10; ~11 min for 1,845 frames). Voice 4 w/s, 61.5 s (creator: length free, 4 w/s fixed). Music: none yet. Over 60 s => no copyrighted/in-app song on YouTube (claimed Shorts >1 min get blocked); use own procedural score or YouTube Audio Library.
- Creator rules from this video: **4 words/second** (not 3.5), length can pass 60 s; **numbers as digits** in captions ($40, 3.5 days), never fractions like ½; on-screen accents keep color code.
- Black Friday (#4) did the worst of all videos: topic explainers lose to real-person stories in this niche.

### QC checklist before EVERY render on the PC (never skip; mistakes that reached the creator)
1. **Voice:** cut lines only from word-level alignment (pocketsphinx forced alignment), never from silence guesses. Transcribe every separate take first: the "buyer" file once contained the executive's lines. Re-transcribe the final mix at each multi-voice join.
2. **Contact sheet of the whole film:** one frame every 0.5 s, thumbnails large enough to read (>=180 px wide), checked shot by shot, plus full-size frames for any hand/face close-up.
3. **No floating body parts:** a person is either whole or cut by the frame edge. Sleeves and legs must leave the frame; no hand visible during camera travel.
4. **No hand or finger close-ups drawn in code** (they looked bad three times). Show the object (pen, cheque, leash) with the hand off-frame, or a full character.
5. **Contact with the world:** feet on the floor/pavement (no clipping through curbs or stages), animals have legs, props rest on something.
6. **Read every object in 0.5 s:** paper looks like paper, money like money; a back-of-head view needs hair texture, neck and skin-coloured ears (a black blob with orange dots read as glowing eyes).
7. **No colour flicker:** every texture that can be swapped mid-shot gets the same colour space (sRGB); characters do not move in/out of a light while talking.
8. **Text never contradicts the voice** (cash said $15,000 while the voice said $35,000) and captions never strand one word ("subway / stop").
9. **Nothing stale:** no shot longer than ~3 s without a face, a reaction or motion with a cause; no award-prop / text-only frames; no empty sky frames at the end (keep the loop travel under 1 s).
10. **Render hygiene:** before a fresh render delete `frames/` (the renderer resumes and silently reuses old frames); check the GPU line names the Radeon.
11. **Motion continuity, measured:** sample every animated path at 240 Hz and check speed and yaw are continuous (no clamp() that snaps to 0, same speed in arcs and straights). A drift that flipped direction for one frame read as a glitch.
12. **No decorative bounce/wobble** on vehicles or characters without a cause (a sin() bounce at 30 fps read as "dancing").
13. **Props never hide faces or drivers:** check every shot with a card behind geometry (the cabin interior box hid both drivers; an open donut-box lid covered a mouth). A drawn prop must not sit where a facial feature belongs.
14. **Objects fully in frame or clearly cut on purpose:** a half-visible monitor at the frame edge reads as a mistake; a screen we show must be readable. Watch for z-fighting (two surfaces <0.03 apart = striped flicker).

### #6 production + posting notes (2026-11-30)
- **Look/pipeline (current default):** the code-built Three.js film from the reference teardown, our own art direction. 2D character cards lit inside a 3D world, ink outlines (inverted hulls), toon ramp, film grain/vignette pass. Files: toolkit `three_film/` (film.html template, render.mjs, RENDER.bat, preview.mjs). AI-video clips and full Blender were rejected by the creator for this video.
- **Render on the PC:** extract the package, delete `frames/`, double-click RENDER.bat. One headless Chrome per worker (several tabs in one Chrome stalled: background tabs never screenshot), workers = threads/2 (10 on the i7-12th gen), protocolTimeout 5 min + 3 retries. ~11 min for 1,845 frames on the RX 6700 XT. Do not exceed ~14 workers (Chrome WebGL context limit).
- **Voice:** ElevenLabs v4, one paste block per voice (never paste line codes, they get spoken), Auto-tag off, no speed slider on v4. Takes are verified by transcription (pocketsphinx) and cut by word alignment, then gaps capped and tempo set so the whole mix is exactly 4 w/s. Visual timing is re-mapped line by line when the VO changes (toOld() in film.html).
- **Music:** YouTube gets our own score (`three_film/gen_score.py`, tied to story marks, mixed ~11 dB under the voice: music loudnorm -25 LUFS before the -14 mix). Creator feedback: no drum machine under the run, near-silence 40-46 s so the voice carries it, piano eases back in after the reveal, Best Picture is the peak, opinion line strips down. TikTok: "LEGACY (slowed down)" (vidIQ: used on 3D animated rags-to-riches stories, up to 9.4M). IG/FB: "Love Me Not (Slowed)". Compare retention TT vs IG after 48 h.
- **Covers:** clean frame-0 face shifted up so the whole face sits above the text; 3 lines bottom-centre (white, white, amber), max 80% width, checked on the 3:4 crop. YT/IG/FB spoiler: "SOLD HIS DOG / FOR $40. / THEN BECAME ROCKY". TikTok no-spoiler: "... / THEN REFUSED $360,000".
- **vidIQ 2026-11-29 (~30 credits used, ~65 left until 27 Dec):** "i play rocky" ~906K/mo, "sylvester stallone" ~706K, "rocky" ~9.9M, "sylvester stallone motivation" 15.6K comp 37, "sylvester stallone interview" +94%; exact dog-story searches ~0, so titles/tags lead with the name and the film.
- **YouTube Studio:** tags and "Altered or synthetic content" live under Show more; AI use = Yes; category Education.


## 13b. Toolkit repo (2026-12-03)
- Private GitHub repo **Padme777/Memorable-Stories** holds the toolkit, the channel skills (`.claude/skills/`), this bible and CLAUDE.md. Start every new chat by attaching it; cloud sessions load its skills automatically.
- After every video: commit the story sources + the updated bible to the repo (never videos, frames, tokens). The PC copy in `C:\MemorableStories` stays the render workspace.

## 14. Tools radar (update at the PICK stage of every video, rule 22)

### 2026-12-03 check
- **Claude Code 2.1.333-2.1.336 (Nov 30-Dec 3):** cloud sessions now load the plugins/mods in a repository's `.claude/skills` (2.1.335) -> idea: keep the toolkit + our producer skill in a private GitHub repo so every cloud session loads it automatically instead of re-uploading zips. `claude --desktop` now on Linux; `claude mcp add --web` adds a remote MCP server as a claude.ai connector (paid plans). No new image/video features.
- **Models:** Claude Fable 5.2 (Nov 9; 1M context) is the strongest option for long, heavy builds like a full three.js film; Opus 5.5 / Sonnet 5.5 / Haiku 5.5 are current. Projects (beta, Nov 30) is Team/Enterprise only.
- **Claude Desktop release channel (Nov 17):** "Latest" gets new versions about once a day (new features sooner); "Stable" is the default.
- **Competitor skills on GitHub (all make "2D characters in a 3D world" shorts with three.js + Remotion, no AI video):**
  - mromidev/claude-animated-shorts (MIT, ~2,200 stars in its first week, Nov 2026): measured style bible of the reference channel (ink lines, lens blur, lit cards, bean heads 3.5 head-heights, blinks, camera glides, effect sprites) + script formula. Studied 2026-12-03: our Caine v1/v2 failed on story (biography list) and on these look points. Use as a technical benchmark, never copy its look 1:1.
  - thuann-vn/claude-3d-animated-shorts (custom license): real 3D characters, office/home sets, "RicksClips style".
  - fahniazz/claude-shorts-skills: 3D cartoon story shorts, word-synced green-screen captions, Minecraft story videos.
  - luispablovillasenor-afk/shorts-animados-claude: Spanish copy of the same style.
  - iart-ai/motion-skills + tiktok-video-skills (MIT): three.js/GLSL/particles/Remotion helpers, worth a look for effect sprites.
  - remotion-dev/skills: official Remotion skills (we already have the remotion plugin).
- **Market read:** three tutorials (Nov 1-4) on this exact method have 1.6M + 1.0M + 0.63M views and give the skills away, so thousands of new channels now use the same look. The look alone no longer differentiates; story choice (one absurd true event, formula in §10) + execution quality + our own art direction must.

## 15. Session lessons, 2026-12-03/05 (#11 Emu War, blocky 3D)
- New direction: completely absurd TRUE stories, fast and intense, told like to a distracted 10-year-old. No questions to the viewer, just escalating beats.
- Blocky 3D is the code-built style that works: big simple characters, readable silhouettes, toon + outlines. Builders live in stories/11_emuwar/blender/blk_builders.py (text block 'blk' in C:\MemorableStories\emu_blocky.blend).
- Every motion needs a cause and correct physics; props must be held/aimed correctly (the creator checks gun direction, feet on ground, neck direction).
- Pipeline: Blender on the creator's PC renders in the background -> tar -> stage -> cloud composite (2D inserts + transparent HUD/caption overlay + grade + audio).
- Music: the creator prefers a real energetic track (orchestral/epic) over our synthesized beds; always also ship a NO MUSIC master.
- Thumbnails: stage and render a dedicated face-off still with one clear conflict; random video frames read as unclear.


## 16. Session lessons, 2026-12-08/10 (#12 Romania witch tax, first full Blender GPU film)
- **Pipeline that worked:** `shots.py` (sets) + `anim.py` (motion, craft layer: blinks, breathing, handheld drift, impact bursts, shake) → `RENDER_12.bat` on the RX 6700 XT (Eevee, ~2 s/frame, one MP4 per shot, CRF 14) → stage → `final_comp.py` (clips + sepia flashback + captions/stamps/hook/meter overlays + audio plan). Cycles was ~20 h for the film: rejected, Eevee is the standard.
- Start PC renders non-blocking (`subprocess.Popen` with CREATE_NO_WINDOW via the Blender MCP); a blocking call times out at 140 s and kills the ffmpeg step.
- **Craft rules (Ricks Clips teardown, no paid tools):** rich, detailed frames; faces to camera; the camera never rests; anticipation + squash; impact effects; one idea per shot that reads without words; QC for clipping, coplanar faces (render black on AMD), props over faces.
- QC with `qc_sheet.py` contact sheets of the GPU clips, every shot, before comp. Bugs caught by the creator that QC missed: a prop clipping through a desk, the witch facing the wrong way, a floor glitch, a stamp landing before its word (fix the shot cut timing to the word, not the stamp delay).
- Room sets have walls: a camera placed behind the front wall renders a flat colour. Keep the camera inside the room bounds.
- A character "on a TV" = a picture texture from her own close-up render (calm/glare swapped by a value node), never a 3D doll inside a box.
- **Meter:** visible from frame 0 (`appear=0`), needle creeps between beats, word changes only on beats; SFX v2 (`brand/gen_meter_sfx.py`): ratchet + clunk + rising chime per level, riser + boom + crash + ta-da on the payoff. Hook boxes moved to the lower-middle band so they never collide with the meter.
- **Music:** the creator wants it clearly audible (0.22 was inaudible; 0.6 + gentle duck is right).
- **Mistake:** a remote `shutdown /s` was sent without confirmation and couldn't be cancelled. Rule now in the core bible: ask first.
- Known small issues left in #12: campfire ending a bit dark; purple tint on her face in shot 12.
- Upload pack (#12): title "Romania Tried to Tax a Witch… She Cursed Them Back 🔮"; #shorts #truestory #romania #witch #absurd; Entertainment, not made for kids; pinned comment + TikTok/IG caption given in chat. Channel renamed to **Completely Absurd** (@completelyabsurdofficial); Instagram bio + Facebook Page rename done by the creator.
