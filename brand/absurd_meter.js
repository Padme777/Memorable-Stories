// ABSURD-O-METER: the channel's fixed signature HUD (variant B, gauge). Chosen by the creator 2026-12-09.
// Canvas 2D, deterministic: the same t always gives the same frame (safe for parallel rendering).
//
// Usage in any story overlay (needs the 'MSD' font = brand/fonts/InterDisplay-Black.otf loaded):
//   import {absurdMeter} from '../../brand/absurd_meter.js';
//   const BEATS=[[1.2,.15],[6.0,.35],[14.5,.55],[22.0,.75],[41.0,1]];   // [time s, level 0..1], one per story beat
//   absurdMeter(G, t, BEATS);                       // default: top-left, scale 1
//   absurdMeter(G, t, BEATS, {x:880, y:170, s:.9, appear:0.4});
//
// Rules (bible §1): the meter only rises; level 1 = the payoff (needle pins past max, shake, ABSURD! stamp).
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
  const x = o.x ?? 215, y = o.y ?? 240, s = o.s ?? 1, appear = o.appear ?? (beats[0]?.[0] ?? 0) - 0.15;
  if (t < appear) return;
  const pop = clamp((t - appear) / 0.25), popS = 0.6 + 0.4 * (1 + 2.7 * Math.pow(pop - 1, 3) + 1.7 * Math.pow(pop - 1, 2));
  const lv = meterLevel(t, beats), tl = target(t, beats);
  const maxed = tl >= 0.999, peakT = maxed ? beats.find(b => b[1] >= 0.999)[0] : 1e9, sinceP = t - peakT;
  const shake = maxed ? 6 * Math.exp(-sinceP * 2.5) + 1.5 : lv * 1.2;          // pinned needle keeps trembling
  const jx = Math.sin(t * 61) * shake * 0.6, jy = Math.cos(t * 53) * shake * 0.4;

  g.save(); g.translate(x + jx, y + jy); g.scale(s * popS, s * popS); g.globalAlpha = pop;
  const R = 150;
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
  // current word under the gauge, flips on each change
  const w = word(lv), col = ZONES[Math.min(4, Math.floor(clamp(lv) * 4.999))];
  label(g, w, 0, 68, w.length > 7 ? 44 : 52, col, 10);
  // steam puffs after the peak
  if (maxed && sinceP < 1.6) for (let i = 0; i < 3; i++) {
    const k = (sinceP * 1.4 + i * 0.33) % 1, px = (i - 1) * 120 + Math.sin(k * 6 + i) * 12, py = -200 - k * 110;
    g.globalAlpha = pop * (1 - k) * 0.85; g.beginPath(); g.arc(px, py, 18 + k * 30, 0, Math.PI * 2); g.fillStyle = CREAM; g.fill();
  }
  g.restore();
  // ABSURD! stamp pops beside the meter at the payoff
  if (maxed && sinceP >= 0 && sinceP < (o.stampHold ?? 1.6)) {
    const k = 1 + 1.3 * Math.exp(-sinceP * 14), a = clamp(sinceP / 0.06) * clamp(((o.stampHold ?? 1.6) - sinceP) / 0.25);
    g.save(); g.translate(x + (o.stampDx ?? 0) * s, y + (o.stampDy ?? 190) * s); g.rotate(-0.1); g.scale(k * s, k * s); g.globalAlpha = a;
    g.beginPath(); g.roundRect(-185, -58, 370, 116, 16); g.fillStyle = CREAM; g.fill(); g.lineWidth = 10; g.strokeStyle = RED; g.stroke();
    label(g, 'ABSURD!', 0, 4, 76, RED); g.restore();
  }
}
