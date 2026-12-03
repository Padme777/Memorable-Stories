---
name: "webgl-film-effects"
description: "Use when building or upgrading a code-built Three.js film (film.html) for Memorable Stories: shaders, fog, grain, particles, camera damping, deterministic frame rendering."
---

# WebGL film effects (Three.js / GLSL / particles)

Condensed and adapted for the Memorable Stories `three_film/` pipeline (film.html rendered frame by frame by render.mjs in headless Chrome on the RX 6700 XT). Based on iart-ai/webgl-animation-skills (threejs-animation, shader-glsl, particle-system), MIT License, Copyright (c) 2026 iart.ai.

## Rule zero: every frame is a pure function of time

The renderer screenshots frame N at time t = N/30. So:
- Drive ALL motion from one clock value `t` passed into `frame(t)`. No `Date.now()`, no `clock.getDelta()` accumulation, no wall-clock.
- Seed every random number (mulberry32 with a fixed seed). Same t must give the same pixels, or resumed renders and workers will flicker.
- Particle sims: step with a fixed timestep from 0 to t (or derive position analytically from t + per-particle seed). Never integrate with real frame time.
- GLTF clips: `mixer.setTime(t)` (absolute), never `mixer.update(dt)`.
- Verify: render the same t twice and diff; render start / mid / end stills before a full render.

```js
function mulberry32(a){return()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
```

## Camera: smooth, motivated moves

- Damped follow (frame-rate correct): `cur.lerp(goal, 1 - Math.exp(-lambda*dt))`, lambda 3-8. In a deterministic film, compute the damped path by stepping it at a fixed 1/240 s from 0 to t, or use an eased curve of t directly.
- Curved travel between sets: `THREE.CatmullRomCurve3(points)` + `curve.getPointAt(easedP)`. Use `getPointAt` (arc-length), not `getPoint`, so speed stays constant in curves (bible QC #11).
- Telephoto feel: low FOV (18-28), camera low, slight roll (dutch). The camera follows action; it never moves only to reframe (bible rules 18, 21).

## Shaders for the look

Cosine palette (fast, good-looking gradients, skies, light shifts):
```glsl
vec3 pal(float t, vec3 a, vec3 b, vec3 c, vec3 d){ return a + b*cos(6.28318*(c*t + d)); }
```
Value noise + fbm (no textures):
```glsl
float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
float noise(vec2 p){ vec2 i=floor(p), f=fract(p); vec2 u=f*f*(3.0-2.0*f);
  return mix(mix(hash(i),hash(i+vec2(1,0)),u.x), mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),u.x), u.y); }
float fbm(vec2 p){ float v=0.0,a=0.5; for(int i=0;i<5;i++){ v+=a*noise(p); p*=2.0; a*=0.5; } return v; }
```
Uses in our films:
- Story light (bible rule 14): one `u_mood` uniform 0 = warm setup, 1 = night-blue pivot, 2 = gold payoff; mix palettes by it. Change it on the pivot line, never flicker.
- Drifting fog / haze cards: fbm(uv*3 + t*0.05) as alpha on a large plane behind characters, so backgrounds soften and the face stays the focal point.
- Domain warp for skies, smoke, energy: `q = vec2(fbm(p), fbm(p+vec2(5.2,1.3))); n = fbm(p + 4.0*q + t*0.1);`
- Grain/vignette post pass: hash(uv + floor(t*30.0)) for per-frame grain (deterministic because t is fixed per frame).
- Crisp SDF shapes (stamps, badges, UI): `float d = length(p)-r; float m = smoothstep(fwidth(d), -fwidth(d), d);`
- Transitions: noise dissolve `edge = smoothstep(prog-0.05, prog, noise(uv*20.0))`. NO strobe or flash transitions (bible: they read as glitches).
- Glitch / chromatic split only when the story motivates it (e.g. a game crashing), offset RGB by ~0.005.

Wiring: `new THREE.ShaderMaterial({ uniforms:{u_time:{value:0}}, vertexShader, fragmentShader })`; set `u_time = t` inside `frame(t)`. GLSL loops need constant bounds; keep fbm at 5 octaves or fewer; avoid branches, prefer mix/step/smoothstep.

## Particles

Force model: semi-implicit Euler (velocity first, then position), drag ~0.99, clamp dt to 1/30. Compose forces as functions returning [ax, ay].

Recipes:
| Effect | Recipe |
|---|---|
| Confetti / launch-night celebration | burst + gravity + air drag + ROTATING FLAT RECTS (round dots don't read as confetti) |
| Snow / dust motes | continuous spawn + slow fall + sine sway + size-varied depth |
| Smoke | continuous, upward, size grows, alpha fades |
| Sparks / impact | short-life burst, additive blending, fast fade |
| Swirl / magic / portal | curl noise (divergence-free, no clumping) |

Curl noise:
```js
function curl(n2, x, y, e=1e-2){ return [(n2(x,y+e)-n2(x,y-e))/(2*e), -(n2(x+e,y)-n2(x-e,y))/(2*e)]; }
```
Thousands of particles: `THREE.Points` + ShaderMaterial, animate in the vertex shader from u_time and a per-particle seed attribute; `blending: THREE.AdditiveBlending, depthWrite: false` for glow; `discard` outside `length(gl_PointCoord-0.5) > 0.5` for round soft points; `gl_PointSize = size * (10.0 / -mv.z)` for perspective.

Logic filter (bible): every particle burst needs a cause on screen (an impact, a door opening, a cheer). No decorative ambient fireworks.

## Stylized looks (post-processing passes)

Run these as full-screen passes after the scene render (EffectComposer / custom ShaderPass, or render to a target then a full-screen quad). Each pass is a pure function of the input image (+ u_time = t), so frames stay deterministic.

**Screen-space outlines (preferred over inverted hulls for full scenes).** Inverted hulls give one fixed width and break on sharp concave corners. Edge-detect instead: render depth + normals to a target, run Sobel on both, draw ink where either jumps.
```glsl
// tDepth, tNormal, texel = 1.0/resolution
float d(vec2 o){ return texture2D(tDepth, vUv + o*texel).r; }
vec3  n(vec2 o){ return texture2D(tNormal, vUv + o*texel).rgb; }
float sobelD = abs(d(vec2(-1,0)) - d(vec2(1,0))) + abs(d(vec2(0,-1)) - d(vec2(0,1)));
float sobelN = length(n(vec2(-1,0)) - n(vec2(1,0))) + length(n(vec2(0,-1)) - n(vec2(0,1)));
float ink = step(u_depthThresh, sobelD) + step(u_normalThresh, sobelN);
col = mix(col, u_inkColor, clamp(ink,0.,1.));   // ink colour: deep purple/brown, never pure black
```
Wobble the line for a hand-drawn feel: offset vUv by (noise(vUv*40.0 + floor(t*12.0)) - 0.5) * 1.5 * texel before sampling (boiling lines, changes 12x per second).

**Painterly (Kuwahara).** Smears detail into paint blobs: for each pixel, take the 4 quadrants around it, pick the quadrant with the lowest colour variance, output its mean. Radius 4-6 px at 1080x1920. Use for memory/flashback sequences and backgrounds; keep faces sharper (lower radius or mask).
```glsl
// per quadrant q: mean m_q and variance s_q over a (r+1)^2 box; output m of min s_q
```

**Pencil / sketch.** Luminance to hatching: sample a tiling hatch texture (or procedural lines `step(0.5, fract((uv.x+uv.y)*density))`) and darken where luminance is low; add a second hatch angle for the darkest tones; paper grain from fbm. Good for 'the idea on paper' beats.

**Comic print (Spider-Verse-like, our own palette).** Halftone dots in shadows (`length(fract(uv*dotScale)-0.5) < radius*(1.0-lum)`), slight CMY misregistration (offset R and B by 1-2 px), flat colour fills. Use for game/pop-culture stories. Never copy a film's exact palette or characters.

**Animate on twos.** For a drawn, snappy feel quantize character time only: `tc = floor(t*12.0)/12.0` for character poses and line boil, while the camera keeps smooth `t`. Mixing smooth camera with stepped characters reads as stylized, not laggy.

**Mood mapping (one film, several looks).** Present = clean toon + outlines; memories/flashbacks = Kuwahara + warm grade; the pivot line = cold night-blue grade + sharper ink. Transition between looks with a noise-dissolve on u_progress over 6-10 frames, never a flash.

## Many objects

`InstancedMesh` + `setMatrixAt(i, dummy.matrix)` + `instanceMatrix.needsUpdate = true` for crowds of props, cars, coins, screens. Per-instance colour: `setColorAt` + `instanceColor.needsUpdate`.

## Performance and memory (long renders)

- Reuse geometries/materials; merge static geometry with `BufferGeometryUtils.mergeGeometries`.
- Prefer baked or matcap/toon lighting over many real-time lights; each shadow light is expensive.
- When swapping sets, `dispose()` geometries, materials AND each texture map; `scene.remove()` frees nothing on the GPU. Watch `renderer.info.memory` across a long render: if textures keep climbing, something leaks (leads to context loss = black frames).
- Textures that can swap mid-shot share one colour space (sRGB), or colours flicker (bible QC #7).

## Before rendering

1. Stills at start / pivot / end render (no black canvas, no console or shader-compile errors).
2. Same t twice = same pixels.
3. Contact sheet every 0.5 s (bible QC #2).
4. Motion paths sampled at 240 Hz: speed and yaw continuous.