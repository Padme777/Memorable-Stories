// ABSURD-O-METER: the channel's fixed signature HUD (variant B, gauge). Chosen by the creator 2026-12-09.
// Canvas 2D, deterministic: the same t always gives the same frame (safe for parallel rendering).
//
// Usage in any story overlay (needs the 'MSD' font = brand/fonts/InterDisplay-Black.otf loaded):
//   import {absurdMeter} from '../../brand/absurd_meter.js';
//   const BEATS=[[1.2,.15],[6.0,.35],[14.5,.55],[22.0,.75],[41.0,1]];   // [time s, level 0..1], one per story beat
//   absurdMeter(G, t, BEATS);                       // default: top-left, scale 1
//   absurdMeter(G, t, BEATS, {x:880, y:170, s:.9, appear:0.4});
//
// Rules (bible §1): the meter only rises; level 1 = the payoff (needle pins past max, the gauge punches,
// sparks burst from the needle, the glass cracks, ABSURD! swells; no second ABSURD text, no flash).
// One beat per escalation; keep 4-6 beats per video. Never cover faces; keep it out of the caption band.

const INK = '#1c130d', CREAM = '#f6ead0', ORANGE = '#ff9632', RED = '#f2343e';
const ZONES = ['#3ad06a', '#c8d93a', '#ffd23a', '#ff9632', '#f2343e'];
export const WORDS = ['MILD', 'WEIRD', 'WAIT WHAT', 'UNHINGED', 'ABSURD!'];
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));

// target level at time t (step function from the beats)
function target(t, beats) { let v = 0; for (const [bt, lv] of beats) if (t >= bt) v = lv; return v; }

// damped spring from 0..t at 240 Hz: punchy overshoot on every beat, settles in ~0.4 s
export function meterLevel(t, beats, k = 260, d = 14) {
  let x = 0, v = 0; const dt = 1 / 240, n = Math.max(0, Math.round(t / dt));
  for (let i = 0; i < n; i++) { const a = k * (target(i * dt, beats) - x) - d * v; v += a * dt; x += v * dt; }
  return x;
}

function word(lv) { return WORDS[Math.min(4, Math.floor(clamp(lv) * 4.999))]; }

function label(g, s, x, y, size, fill, sw = 0) {
  g.font = `900 ${size}px MSD`; g.textAlign = 'center'; g.textBaseline = 'middle';
  if (sw) { g.lineWidth = sw; g.strokeStyle = INK; g.lineJoin = 'round'; g.strokeText(s, x, y); }
  g.fillStyle = fill; g.fillText(s, x, y);
}

export function absurdMeter(g, t, beats, o = {}) {
  const x = o.x ?? 215, y = o.y ?? 440, s = o.s ?? 1, appear = o.appear ?? (beats[0]?.[0] ?? 0) - 0.15;
  if (t < appear) return;
  const pop = clamp((t - appear) / 0.25), popS = 0.6 + 0.4 * (1 + 2.7 * Math.pow(pop - 1, 3) + 1.7 * Math.pow(pop - 1, 2));
  const lv = meterLevel(t, beats), tl = target(t, beats);
  const maxed = tl >= 0.999, peakT = maxed ? beats.find(b => b[1] >= 0.999)[0] : 1e9, sinceP = t - peakT;
  const shake = maxed ? 6 * Math.exp(-sinceP * 2.5) + 1.5 : lv * 1.2;          // pinned needle keeps trembling
  const jx = Math.sin(t * 61) * shake * 0.6, jy = Math.cos(t * 53) * shake * 0.4;

  const punch = maxed && sinceP >= 0 ? 1 + 0.22 * Math.exp(-sinceP * 6) * Math.cos(sinceP * 18) : 1;
  g.save(); g.translate(x + jx, y + jy); g.scale(s * popS * punch, s * popS * punch); g.globalAlpha = pop;
  const R = 150;
  // FIRE at the payoff: flames burst out of the top of the plate (behind it), then keep burning low.
  // Motion comes from shape sway only, never brightness flicker (bible rule 3.7).
  if (maxed && sinceP >= 0) {
    const env = sinceP < 0.15 ? sinceP / 0.15 * 1.35 : 0.6 + 0.75 * Math.exp(-(sinceP - 0.15) * 3);
    const base = -190, tongues = [[-150, .55], [-95, .8], [-35, 1], [25, .9], [85, 1.15], [140, .85], [170, .6]];
    for (const [layer, colr, sc] of [[0, RED, 1], [1, ORANGE, .72], [2, '#ffd23a', .42]]) {
      g.fillStyle = colr;
      tongues.forEach(([bx, hk], i) => {
        const ph = i * 1.7 + layer * 0.5, h = 170 * hk * env * sc * (0.82 + 0.18 * Math.sin(t * (7 + i) + ph));
        const w = (34 + 10 * hk) * (0.6 + 0.4 * sc), sway = Math.sin(t * (5 + i * 0.7) + ph) * 14 * env;
        g.beginPath(); g.moveTo(bx - w, base);
        g.bezierCurveTo(bx - w, base - h * .45, bx + sway - w * .25, base - h * .7, bx + sway, base - h);
        g.bezierCurveTo(bx + sway + w * .25, base - h * .7, bx + w, base - h * .45, bx + w, base);
        g.closePath(); g.fill();
      });
    }
    // embers drifting up
    for (let i = 0; i < 8; i++) {
      const k = ((sinceP * 0.9 + i * 0.137) % 1), ex = -150 + i * 45 + Math.sin(k * 9 + i) * 18, ey = base - 40 - k * 260 * env;
      g.globalAlpha = pop * (1 - k); g.beginPath(); g.arc(ex, ey, 6 * (1 - k) + 2, 0, Math.PI * 2); g.fillStyle = i % 2 ? '#ffd23a' : ORANGE; g.fill();
    }
    g.globalAlpha = pop;
  }
  // plate
  g.beginPath(); g.roundRect(-190, -205, 380, 300, 34); g.fillStyle = 'rgba(28,19,13,.93)'; g.fill();
  g.lineWidth = 8; g.strokeStyle = CREAM; g.stroke();
  label(g, 'ABSURD-O-METER', 0, -168, 34, CREAM);
  // coloured zones
  for (let i = 0; i < 5; i++) {
    g.beginPath(); g.arc(0, 20, R - 22, Math.PI + i * Math.PI / 5 + 0.015, Math.PI + (i + 1) * Math.PI / 5 - 0.015);
    g.lineWidth = 34; g.strokeStyle = ZONES[i]; g.stroke();
  }
  g.beginPath(); g.arc(0, 20, R, Math.PI, 0); g.lineWidth = 7; g.strokeStyle = CREAM; g.stroke();
  // ticks
  for (let i = 0; i <= 10; i++) { const a = Math.PI + i * Math.PI / 10, r0 = i % 2 ? R - 48 : R - 56;
    g.beginPath(); g.moveTo(Math.cos(a) * r0, 20 + Math.sin(a) * r0); g.lineTo(Math.cos(a) * (R - 42), 20 + Math.sin(a) * (R - 42));
    g.lineWidth = 5; g.strokeStyle = CREAM; g.stroke(); }
  // needle (overshoots past max at the payoff: up to 8% beyond the red)
  const nv = clamp(lv, -0.02, 1.08), na = Math.PI + nv * Math.PI + (maxed ? Math.sin(t * 47) * 0.035 : 0);
  g.save(); g.translate(0, 20); g.rotate(na);
  g.beginPath(); g.moveTo(-14, -9); g.lineTo(R - 30, -3); g.lineTo(R - 30, 3); g.lineTo(-14, 9); g.closePath();
  g.fillStyle = CREAM; g.fill(); g.lineWidth = 4; g.strokeStyle = INK; g.stroke(); g.restore();
  g.beginPath(); g.arc(0, 20, 20, 0, Math.PI * 2); g.fillStyle = ORANGE; g.fill(); g.lineWidth = 5; g.strokeStyle = INK; g.stroke();
  // the gauge "breaks" at the payoff: red zone swells, glass cracks (stays cracked)
  if (maxed && sinceP >= 0) {
    const sw = clamp(sinceP / 0.12);
    g.beginPath(); g.arc(0, 20, R - 22, Math.PI * 1.8 + 0.015, Math.PI * 2 - 0.015); g.lineWidth = 34 + 14 * sw; g.strokeStyle = RED; g.stroke();
    g.save(); g.globalAlpha = pop * sw * 0.85; g.lineWidth = 3; g.strokeStyle = CREAM; g.lineCap = 'round';
    for (const c of [[[30, -5], [52, -38], [68, -40]], [[30, -5], [14, -30], [8, -50]], [[30, -5], [62, 4]], [[52, -38], [44, -58]]]) {
      g.beginPath(); g.moveTo(...c[0]); for (const q of c.slice(1)) g.lineTo(...q); g.stroke(); }
    g.restore();
  }
  // current word under the gauge; at the payoff it punches up big and wobbles
  const w = word(lv), col = ZONES[Math.min(4, Math.floor(clamp(lv) * 4.999))];
  if (maxed && sinceP >= 0) {
    const k = 1 + 0.9 * Math.exp(-sinceP * 7) * Math.cos(sinceP * 22);
    g.save(); g.translate(0, 72); g.rotate(Math.sin(t * 9) * 0.06); g.scale(k, k); label(g, w, 0, 0, 56, RED, 12); g.restore();
  } else label(g, w, 0, 68, w.length > 7 ? 44 : 52, col, 10);
  g.restore();
  // spark burst from the needle tip at the payoff (no flash/strobe: bible rule 3.7)
  if (maxed && sinceP >= 0 && sinceP < 0.7) {
    const k = sinceP / 0.7, tipA = Math.PI * 2.08, tx = x + Math.cos(tipA) * (R - 30) * s, ty = y + (20 + Math.sin(tipA) * (R - 30)) * s;
    g.save(); g.lineCap = 'round';
    for (let i = 0; i < 14; i++) {
      const a = -Math.PI * 0.95 + i * Math.PI * 1.25 / 13 + Math.sin(i * 7.3) * 0.12, sp = (220 + 120 * Math.abs(Math.sin(i * 3.1))) * s;
      const r0 = sp * k, r1 = sp * k + 75 * s * (1 - k);
      g.globalAlpha = 1 - k; g.lineWidth = (14 - 8 * k) * s; g.strokeStyle = [ORANGE, '#ffd23a', RED][i % 3];
      g.beginPath(); g.moveTo(tx + Math.cos(a) * r0, ty + Math.sin(a) * r0); g.lineTo(tx + Math.cos(a) * r1, ty + Math.sin(a) * r1); g.stroke();
    }
    g.restore();
  }
}
