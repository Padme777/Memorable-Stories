---
name: "blender-stylized-looks"
description: "Use when building Blender shots for Memorable Stories through the Blender MCP: Blender 5.3 toon shading, ink lines, painterly and comic looks on the RX 6700 XT."
---

# Blender stylized looks (Memorable Stories)

The creator's PC: Windows, Blender 5.3, AMD RX 6700 XT, connected through the MCP for Blender tools (get_scene_info, look, execute_blender_code). The series bible always wins over this skill.

## Working loop with the MCP
1. `get_addon_status` once; `get_scene_info` before changing anything.
2. Build with `execute_blender_code` in small steps (one object or material per call), naming everything clearly.
3. Check after every step with `look`: camera mode for framing, `angles` for floating feet / props hiding faces (bible QC #3, #5, #13), `frames` for motion strips (QC #11, #12).
4. Look up exact node/operator names with the API lookup before using a new 5.3 node: do not guess node identifiers from memory.
5. Final renders still go through the creator's RENDER pipeline; MCP is for building and checking.

## Look 1: Toon with real light and shadow (Blender 5.3 Eevee)
- Blender 5.3 added Eevee Material Lighting nodes for stylized shading, so toon shaders can react to real lights and cast shadows instead of the old Shader-to-RGB single-value trick.
- AMD caution (bible): Glossy/Diffuse BSDF lighting once produced black spikes on this GPU. Before a full shot, test one frame with the new nodes on the RX 6700 XT; if artefacts appear, fall back to the bible's robust toon (self-computed N.L from Geometry normal -> ramp -> Emission).
- 2-3 hard bands, coloured (never grey) shadows: warm light / purple-blue shadow at dusk; shadow lift ~0.2 so faces never go muddy.
- Optional add-on: 'Make it Toon!' (free edition, Blender 5.3+), installed by the creator; its step 1 'Look' alone gives a complete look.

## Look 2: Ink lines
- Quick: Solidify inverted hull (apply scale first, bible) for characters.
- Better: Line Art modifier / Grease Pencil lines driven by Geometry Nodes so hand-drawn-looking lines stick to the 3D animation (Spider-Verse technique). Vary thickness by distance; ink colour dark purple/brown, not pure black.
- Line boil: change line noise seed every 2 frames for a drawn feel.

## Look 3: Painterly (Arcane-like 'moving painting', our own palette)
- Painted textures with visible brush strokes; crisp silhouettes, soft interiors.
- Camera projection: paint (or generate) one background plate, project it from a camera onto simple geometry, then move the camera a little for parallax. Cheap and beautiful for establishing shots.
- Compositor: Kuwahara filter node for the painterly smear on backgrounds; keep faces sharper.
- Use for memories, flashbacks, nostalgia.

## Look 4: Comic print (Spider-Verse-like, our own palette)
- Halftone dots in shadows, slight colour misregistration, flat fills, 2D FX (speed lines, impact stars) layered over 3D.
- Animate characters on twos (key every 2nd frame, constant interpolation) while the camera moves smoothly.
- Never reproduce a film's characters, logos or exact palette (bible: no copied looks).

## Mood mapping inside one video
Present = Look 1 (+ outlines). Memories = Look 3, warm grade. Pivot line ('Here's the thing.') = cold night-blue light and sharper ink (bible rule 14). Payoff = warm gold. Switch looks with a dissolve or camera move, never a flash.

## Always (from the bible)
- Frame 0: one big expressive face or bold object, saturated, motion toward camera with a cause.
- Every motion has a cause; no idle mouths; no decorative bounce.
- Invented characters only: no real-person likeness unless the story allows, no game/film IP (skins, logos, mascots).
- Render 30 fps, RGBA plates, check frame-0 sharpness, contact sheet every 0.5 s.