// ABSURD-O-METER: the channel's signature HUD and "mascot" (gauge, creator pick 2026-12-09).
// Canvas 2D, deterministic: the same t always gives the same frame (safe for parallel rendering).
//
// Usage in any story overlay (needs the 'MSD' font = brand/fonts/InterDisplay-Black.otf loaded):
//   import {absurdMeter} from '../../brand/absurd_meter.js';
//   const BEATS=[[1.2,.15],[6.0,.35],[14.5,.55],[22.0,.75],[41.0,1]];   // [time s, level 0..1]
//   absurdMeter(G, t, BEATS, {finale:'explode'});   // x, y, s, appear, finale are optional
//
// Personality (always): wakes up on the first beat (needle twitch + jolt), gets more nervous as it climbs
// (rattle, sweat drops from UNHINGED), only rises, 4-6 beats per video.
// FINALE (pick the one that fits the story; rotate so it stays spicy, see bible §1):
//   'fire'    flames burst from the top and keep burning (default; campfire tie-in)
//   'explode' the meter blows apart into pieces (wars, disasters, things going boom)
//   'spin'    needle spins around wildly, dizzy stars (confusing / chaotic / "nobody knows why")
//   'melt'    the meter sags and drips (heat, slow collapse, sticky stories: molasses!)
//   'freeze'  ices over with icicles (stuck in time, frozen, kept going for decades: Onoda)
// No strobe / brightness flicker in any finale (bible rule 3.7): motion only.

const INK = '#1c130d', CREAM = '#f6ead0', ORANGE = '#ff9632', RED = '#f2343e', YEL = '#ffd23a', ICE = '#bfe8ff';
const ZONES = ['#3ad06a', '#c8d93a', '#ffd23a', '#ff9632', '#f2343e'];
export const WORDS = ['MILD', 'WEIRD', 'WAIT WHAT', 'UNHINGED', 'ABSURD!'];
export const FINALES = ['fire', 'explode', 'spin', 'melt', 'freeze'];
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const R = 150;

function stepLevel(t, beats) { let v = 0; for (const [bt, lv] of beats) if (t >= bt) v = lv; return v; }
// Continuous creep (creator 2026-12-09): between beats the needle keeps inching up (CREEP of the way to the next level,
// eased), then each beat jumps the rest with the spring punch. Only ever rises; the word still changes only on beats.
export const CREEP = 0.6;
function target(t, beats) {
  let i = -1; for (let k = 0; k < beats.length; k++) if (t >= beats[k][0]) i = k;
  if (i < 0 || i >= beats.length - 1) return stepLevel(t, beats);
  const [t0, l0] = beats[i], [t1, l1] = beats[i + 1], u = clamp((t - t0) / (t1 - t0));
  return l0 + CREEP * (l1 - l0) * (u * u * (3 - 2 * u)) * 0.35 + CREEP * (l1 - l0) * u * 0.65;   // steady crawl with a gentle ease
}
export function meterLevel(t, beats, k = 260, d = 14) {           // damped spring, 240 Hz, punchy overshoot
  let x = 0, v = 0; const dt = 1 / 240, n = Math.max(0, Math.round(t / dt));
  for (let i = 0; i < n; i++) { const a = k * (target(i * dt, beats) - x) - d * v; v += a * dt; x += v * dt; }
  return x;
}
const zoneOf = lv => Math.min(4, Math.floor(clamp(lv) * 4.999));
function label(g, s, x, y, size, fill, sw = 0) {
  g.font = `900 ${size}px MSD`; g.textAlign = 'center'; g.textBaseline = 'middle';
  if (sw) { g.lineWidth = sw; g.strokeStyle = INK; g.lineJoin = 'round'; g.strokeText(s, x, y); }
  g.fillStyle = fill; g.fillText(s, x, y);
}
function flame(g, bx, base, w, h, sway) {
  g.beginPath(); g.moveTo(bx - w, base);
  g.bezierCurveTo(bx - w, base - h * .45, bx + sway - w * .25, base - h * .7, bx + sway, base - h);
  g.bezierCurveTo(bx + sway + w * .25, base - h * .7, bx + w, base - h * .45, bx + w, base); g.closePath(); g.fill();
}

// the meter body in plate-local coordinates (dial hub at (0,20))
function body(g, t, lv, st) {
  const { maxed, sinceP, finale, needleA } = st;
  g.beginPath(); g.roundRect(-190, -205, 380, 300, 34); g.fillStyle = 'rgba(28,19,13,.93)'; g.fill();
  g.lineWidth = 8; g.strokeStyle = CREAM; g.stroke();
  label(g, 'ABSURD-O-METER', 0, -168, 34, CREAM);
  for (let i = 0; i < 5; i++) {
    g.beginPath(); g.arc(0, 20, R - 22, Math.PI + i * Math.PI / 5 + 0.015, Math.PI + (i + 1) * Math.PI / 5 - 0.015);
    g.lineWidth = 34 + (maxed && i === 4 ? 14 * clamp(sinceP / .12) : 0); g.strokeStyle = ZONES[i]; g.stroke();
  }
  g.beginPath(); g.arc(0, 20, R, Math.PI, 0); g.lineWidth = 7; g.strokeStyle = CREAM; g.stroke();
  for (let i = 0; i <= 10; i++) { const a = Math.PI + i * Math.PI / 10, r0 = i % 2 ? R - 48 : R - 56;
    g.beginPath(); g.moveTo(Math.cos(a) * r0, 20 + Math.sin(a) * r0); g.lineTo(Math.cos(a) * (R - 42), 20 + Math.sin(a) * (R - 42));
    g.lineWidth = 5; g.strokeStyle = CREAM; g.stroke(); }
  if (maxed && sinceP >= 0 && (finale === 'fire' || finale === 'melt')) {     // cracked glass
    g.save(); g.globalAlpha *= clamp(sinceP / .12) * .85; g.lineWidth = 3; g.strokeStyle = CREAM; g.lineCap = 'round';
    for (const c of [[[30, -5], [52, -38], [68, -40]], [[30, -5], [14, -30], [8, -50]], [[30, -5], [62, 4]], [[52, -38], [44, -58]]]) {
      g.beginPath(); g.moveTo(...c[0]); for (const q of c.slice(1)) g.lineTo(...q); g.stroke(); }
    g.restore();
  }
  g.save(); g.translate(0, 20); g.rotate(needleA);
  g.beginPath(); g.moveTo(-14, -9); g.lineTo(R - 30, -3); g.lineTo(R - 30, 3); g.lineTo(-14, 9); g.closePath();
  g.fillStyle = CREAM; g.fill(); g.lineWidth = 4; g.strokeStyle = INK; g.stroke(); g.restore();
  g.beginPath(); g.arc(0, 20, 20, 0, Math.PI * 2); g.fillStyle = ORANGE; g.fill(); g.lineWidth = 5; g.strokeStyle = INK; g.stroke();
  const w = WORDS[zoneOf(st.step)];
  if (maxed && sinceP >= 0 && finale === 'freeze') { /* FROZEN! is drawn over the ice */ }
  else if (maxed && sinceP >= 0) {
    const k = 1 + 0.9 * Math.exp(-sinceP * 7) * Math.cos(sinceP * 22);
    g.save(); g.translate(0, 72); g.rotate(Math.sin(t * 9) * 0.06); g.scale(k, k); label(g, w, 0, 0, 56, RED, 12); g.restore();
  } else label(g, w, 0, 68, w.length > 7 ? 44 : 52, ZONES[zoneOf(st.step)], 10);
}

let _off = null;                                                     // offscreen copy for the explode finale
function offscreen() { if (!_off) { _off = document.createElement('canvas'); _off.width = 440; _off.height = 360; } return _off; }

export function absurdMeter(g, t, beats, o = {}) {
  // COLD OPEN (experiment #13): o.cold={until,rw,finale}. Slams to ABSURD! with its own finale (default fire) for the hook, then a tape-rewind
  // spin back to MILD over rw seconds; after that the normal beats run (put a [until+rw, 0] beat first).
  if (o.cold && t < o.cold.until + o.cold.rw) {
    const c = o.cold, base = { ...o, cold: null };
    if (t < c.until) {
      if (!c.ignite) return absurdMeter(g, t, [[0, 1]], { ...base, finale: c.finale ?? 'fire' });   // finale from frame 0
      if (t < c.ignite) return absurdMeter(g, t, [[0, 0]], base);                                  // calm at MILD until the hit
      const u = t - c.ignite;                                                                       // 0 -> 100 INSTANTLY on the hit, needle overshoots and rattles
      return absurdMeter(g, t, [[0, 0], [c.ignite, 1]], { ...base, finale: c.finale ?? 'fire', lv: 1 + 0.07 * Math.exp(-u * 8) * Math.cos(u * 34) });
    }
    const u = clamp((t - c.until) / c.rw), e = u * u * (3 - 2 * u);
    return absurdMeter(g, t, [[-9, 0]], { ...base, lv: .96 * (1 - e), spinA: -2 * Math.PI * e, step: u < .5 ? .96 : 0 });
  }
  const x = o.x ?? 215, y = o.y ?? 440, s = o.s ?? 1, finale = o.finale ?? 'fire';
  const appear = o.appear ?? (beats[0]?.[0] ?? 0) - 0.15;
  if (t < appear) return;
  const pop = clamp((t - appear) / 0.25), popS = 0.6 + 0.4 * (1 + 2.7 * Math.pow(pop - 1, 3) + 1.7 * Math.pow(pop - 1, 2));
  const lv = o.lv ?? meterLevel(t, beats), tl = o.lv ?? target(t, beats);
  const maxed = tl >= 0.999; let peakT = maxed ? beats.find(b => b[1] >= 0.999)[0] : 1e9;
  if (maxed && o.punches) for (const pt of o.punches) if (t >= pt && pt > peakT) peakT = pt;   // re-punch the finale (#13)
  const sinceP = t - peakT;
  const sinceW = t - (beats[0]?.[0] ?? 0);

  // personality: wake-up jolt on beat 1, nervous rattle that grows near the top
  const wake = sinceW >= 0 && sinceW < .5 ? Math.sin(sinceW * 40) * 10 * Math.exp(-sinceW * 9) : 0;
  const nerv = lv > .7 && !maxed ? (lv - .7) * 14 : 0;
  let shake = maxed ? 6 * Math.exp(-sinceP * 2.5) + 1.5 : lv * 1.2 + nerv;
  if (maxed && finale === 'freeze') shake = sinceP < .25 ? 4 * (1 - sinceP / .25) : 0;          // frozen solid
  const jx = Math.sin(t * 61) * shake * .6, jy = Math.cos(t * 53) * shake * .4 + wake * .3;

  let needleA = Math.PI + clamp(lv, -0.02, 1.08) * Math.PI + (o.spinA ?? 0);
  if (sinceW >= 0 && sinceW < .5) needleA += Math.sin(sinceW * 55) * .12 * Math.exp(-sinceW * 8);   // twitch awake
  if (maxed && finale === 'fire') needleA += Math.sin(t * 47) * .035;
  if (maxed && finale === 'spin') { const sp = Math.max(0, sinceP); needleA += 40 * (1 - Math.exp(-sp / 2.2)) + 0.8 * sp + 0.15 * Math.sin(sp * 7); }   // wild spin that settles into a slow dizzy turn
  if (maxed && finale === 'melt') needleA += clamp(sinceP / 1.5) * .9;                             // needle droops
  const st = { maxed, sinceP, finale, needleA, step: o.step ?? stepLevel(t, beats) };
  const punch = maxed && sinceP >= 0 && finale !== 'freeze' ? 1 + 0.22 * Math.exp(-sinceP * 6) * Math.cos(sinceP * 18) : 1;
  const rot = wake * .004 + (maxed && finale === 'spin' ? Math.sin(sinceP * 5) * .12 : 0);

  // EXPLODE: short build-up, then the meter flies apart in 6 pieces (drawn from an offscreen copy)
  if (maxed && finale === 'explode' && sinceP > .18) {
    const k = sinceP - .18, oc = offscreen(), og = oc.getContext('2d');
    og.setTransform(1, 0, 0, 1, 0, 0); og.clearRect(0, 0, 440, 360); og.translate(220, 245); body(og, t, lv, st);
    const pieces = [[0, 0, 147, 180, -1.0, -1.3], [147, 0, 146, 180, .1, -1.6], [293, 0, 147, 180, 1.1, -1.2],
                    [0, 180, 147, 180, -1.3, -.4], [147, 180, 146, 180, .2, -.2], [293, 180, 147, 180, 1.4, -.5]];
    g.save(); g.translate(x, y); g.scale(s, s);
    for (let i = 0; i < 9; i++) {                                    // smoke behind the pieces
      const a = i / 9 * Math.PI * 2, r = 60 + 200 * (1 - Math.exp(-k * 4)), sz = 50 + 30 * Math.sin(i * 2.3) + 50 * k;
      g.globalAlpha = clamp(1 - k / 1.4) * .85; g.fillStyle = i % 3 ? '#5a4a40' : '#3a2e28';
      g.beginPath(); g.arc(Math.cos(a) * r, -60 + Math.sin(a) * r * .7, sz, 0, Math.PI * 2); g.fill();
    }
    pieces.forEach(([sx, sy, sw, sh, vx, vy], i) => {
      const px = sx - 220 + sw / 2 + vx * 520 * k, py = sy - 245 + sh / 2 + vy * 520 * k + 1400 * k * k, a = (i % 2 ? 1 : -1) * k * (3 + i);
      g.save(); g.globalAlpha = clamp(1 - (k - .9) / .4); g.translate(px, py); g.rotate(a); g.drawImage(oc, sx, sy, sw, sh, -sw / 2, -sh / 2, sw, sh); g.restore();
    });
    if (k > .5) {                                                    // what's left: a smoking hub with a bent needle
      const a2 = clamp((k - .5) / .3); g.globalAlpha = a2;
      for (let i = 0; i < 3; i++) { const w = ((t * .6 + i / 3) % 1); g.globalAlpha = a2 * (1 - w) * .7; g.fillStyle = '#6b5a50';
        g.beginPath(); g.arc(Math.sin(w * 6 + i) * 14, 60 - w * 120, 14 + w * 26, 0, Math.PI * 2); g.fill(); }
      g.globalAlpha = a2; g.save(); g.translate(0, 70); g.rotate(-2.2); g.beginPath(); g.moveTo(0, -5); g.lineTo(60, -3); g.lineTo(80, 25); g.lineTo(74, 28); g.lineTo(56, 4); g.lineTo(0, 5); g.closePath();
      g.fillStyle = CREAM; g.fill(); g.lineWidth = 4; g.strokeStyle = INK; g.stroke(); g.restore();
      g.beginPath(); g.arc(0, 70, 20, 0, Math.PI * 2); g.fillStyle = ORANGE; g.fill(); g.lineWidth = 5; g.strokeStyle = INK; g.stroke();
    }
    g.globalAlpha = 1; const kk = 1 + .8 * Math.exp(-k * 7) * Math.cos(k * 20);
    g.save(); g.translate(0, -60); g.rotate(Math.sin(t * 9) * .07); g.scale(kk, kk); label(g, 'ABSURD!', 0, 0, 84, RED, 14); g.restore();
    g.restore();
    return;
  }

  g.save(); g.translate(x + jx, y + jy); g.rotate(rot);
  const sag = maxed && finale === 'melt' ? clamp(sinceP / 2) : 0;
  g.scale(s * popS * punch * (1 + sag * .06), s * popS * punch * (1 + sag * .18)); g.globalAlpha = pop;

  if (maxed && finale === 'fire' && sinceP >= 0) {                  // FIRE behind the plate
    const env = sinceP < 0.15 ? sinceP / 0.15 * 1.35 : 0.6 + 0.75 * Math.exp(-(sinceP - 0.15) * 3);
    const tongues = [[-150, .55], [-95, .8], [-35, 1], [25, .9], [85, 1.15], [140, .85], [170, .6]];
    for (const [layer, colr, sc] of [[0, RED, 1], [1, ORANGE, .72], [2, YEL, .42]]) {
      g.fillStyle = colr;
      tongues.forEach(([bx, hk], i) => { const ph = i * 1.7 + layer * .5;
        flame(g, bx, -190, (34 + 10 * hk) * (.6 + .4 * sc), 170 * hk * env * sc * (.82 + .18 * Math.sin(t * (7 + i) + ph)), Math.sin(t * (5 + i * .7) + ph) * 14 * env); });
    }
    for (let i = 0; i < 8; i++) { const k = (sinceP * .9 + i * .137) % 1;
      g.globalAlpha = pop * (1 - k); g.beginPath(); g.arc(-150 + i * 45 + Math.sin(k * 9 + i) * 18, -230 - k * 260 * env, 6 * (1 - k) + 2, 0, Math.PI * 2);
      g.fillStyle = i % 2 ? YEL : ORANGE; g.fill(); }
    g.globalAlpha = pop;
  }
  if (sag > 0) {                                                     // MELT drips behind the bottom edge
    g.fillStyle = 'rgba(28,19,13,.93)';
    [[-150, 1], [-95, .6], [-30, 1.3], [40, .8], [105, 1.1], [160, .7]].forEach(([dx, k]) => {
      const L = 30 + 150 * k * sag; g.beginPath(); g.roundRect(dx - 16, 60, 32, L, 16); g.fill();
      g.beginPath(); g.arc(dx, 60 + L, 20, 0, Math.PI * 2); g.fill(); });
  }

  body(g, t, lv, st);

  if (lv > .7 && !maxed) for (let i = 0; i < 2; i++) {              // nervous sweat drops
    const k = (t * 1.3 + i * .5) % 1, dx = i ? 200 : -200;
    g.globalAlpha = pop * (1 - k); g.fillStyle = '#7fd0ff';
    g.beginPath(); g.ellipse(dx, -150 + k * 120, 9, 14, 0, 0, Math.PI * 2); g.fill(); g.globalAlpha = pop;
  }
  if (maxed && finale === 'spin' && sinceP >= 0) for (let i = 0; i < 4; i++) {   // dizzy stars
    const a = sinceP * 6 + i * Math.PI / 2;
    g.save(); g.translate(Math.cos(a) * 150, -225 + Math.sin(a) * 28); g.rotate(sinceP * 4); g.fillStyle = YEL; g.beginPath();
    for (let p = 0; p < 10; p++) { const r = p % 2 ? 9 : 22, aa = p * Math.PI / 5; g.lineTo(Math.cos(aa) * r, Math.sin(aa) * r); }
    g.closePath(); g.fill(); g.lineWidth = 4; g.strokeStyle = INK; g.stroke(); g.restore();
  }
  if (maxed && finale === 'freeze' && sinceP >= 0) {                // ice sheet, frost, icicles
    const k = clamp(sinceP / .35);
    g.save(); g.globalAlpha = pop * .55 * k; g.beginPath(); g.roundRect(-190, -205, 380, 300, 34); g.fillStyle = ICE; g.fill(); g.restore();
    g.save(); g.globalAlpha = pop * k; g.lineWidth = 4; g.strokeStyle = '#ffffff'; g.lineCap = 'round';
    for (const [cx, cy, a] of [[-150, -170, .5], [160, -150, 2.4], [-120, 60, -.8], [140, 50, 3.6]]) for (let b = 0; b < 3; b++) {
      const aa = a + (b - 1) * .5; g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + Math.cos(aa) * 40 * k, cy + Math.sin(aa) * 40 * k); g.stroke(); }
    g.restore();
    g.fillStyle = ICE; g.strokeStyle = '#ffffff'; g.lineWidth = 3;
    [[-160, .7], [-110, 1], [-50, .6], [10, 1.2], [70, .8], [125, 1], [170, .5]].forEach(([dx, h]) => {
      const L = 70 * h * clamp((sinceP - .1) / .6); if (L <= 0) return;
      g.beginPath(); g.moveTo(dx - 15, 93); g.lineTo(dx + 15, 93); g.lineTo(dx, 93 + L); g.closePath(); g.fill(); g.stroke(); });
    label(g, 'FROZEN!', 0, 72, 56, '#1f7fc4', 12);                  // readable on top of the ice
  }
  g.restore();

  if (maxed && (finale === 'fire' || finale === 'melt') && sinceP >= 0 && sinceP < .7) {   // sparks from the needle tip
    const k = sinceP / .7, tipA = Math.PI * 2.08, tx = x + Math.cos(tipA) * (R - 30) * s, ty = y + (20 + Math.sin(tipA) * (R - 30)) * s;
    g.save(); g.lineCap = 'round';
    for (let i = 0; i < 14; i++) {
      const a = -Math.PI * .95 + i * Math.PI * 1.25 / 13 + Math.sin(i * 7.3) * .12, sp = (220 + 120 * Math.abs(Math.sin(i * 3.1))) * s;
      const r0 = sp * k, r1 = sp * k + 75 * s * (1 - k);
      g.globalAlpha = 1 - k; g.lineWidth = (14 - 8 * k) * s; g.strokeStyle = [ORANGE, YEL, RED][i % 3];
      g.beginPath(); g.moveTo(tx + Math.cos(a) * r0, ty + Math.sin(a) * r0); g.lineTo(tx + Math.cos(a) * r1, ty + Math.sin(a) * r1); g.stroke();
    }
    g.restore();
  }
}
