"""Rocky / Butkus - procedural score for the YouTube master (claim-free).
Arc tied to the locked VO (4 w/s):
  0.00  sad piano + soft pad (sound from frame 0)
 11.48  low string pulse enters (fight), hit on the knockdown ~15.8
 24.91  office: darker tension pad (Dm)
 37.35  "Here's the thing": strip down to one held note
 40.98  the run: pulse + kick, rising strings
 45.07  "Me.": release into major, warm
 51.47  Best Picture: full swell (drums, brass pad, choir pad)
 54.63  opinion line: strip to piano
 57.18  reveal: last swell, ring out to 61.49
Polish: attack/release on every note, crossfading pads, reverb send, kick sidechain, soft clip, cosine fade-out.
"""
import numpy as np, scipy.signal as ss, wave, sys
SR = 44100; DUR = 61.49; N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N); REV = np.zeros(N)
rng = np.random.default_rng(7)
mf = lambda m: 440.0 * 2 ** ((m - 69) / 12)

def put(sig, t0, pan=0.0, rev=0.25):
    i = int(t0 * SR)
    if i >= N: return
    if i < 0: sig = sig[-i:]; i = 0
    sig = sig[:N - i]
    gl, gr = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    L[i:i + len(sig)] += sig * gl; R[i:i + len(sig)] += sig * gr; REV[i:i + len(sig)] += sig * rev

def env(n, a, r):
    e = np.ones(n); a = max(1, int(a * SR)); r = max(1, int(r * SR))
    e[:a] = np.linspace(0, 1, a); e[-r:] *= np.linspace(1, 0, r) ** 2; return e

def piano(m, dur, vel=.5):
    f = mf(m); n = int((dur + .6) * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + .0004 * k * k)
        if fk > 9000: break
        s += np.sin(2 * np.pi * fk * t) / k ** 1.3 * np.exp(-t * (.7 + .45 * k))
    s += rng.standard_normal(n) * np.exp(-t * 60) * .02
    return s * env(n, .004, .35) * vel

def pad(ms, dur, amp=.12, bright=5.0, a=1.2, r=1.5, det=.0012):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for m in ms:
        for d in (-det, 0, det):
            f = mf(m) * (1 + d); ph = rng.random() * 6.28
            for k in range(1, 14):
                if f * k > 8000: break
                s += np.sin(2 * np.pi * f * k * t + ph * k) / k * np.exp(-k / bright)
    vib = 1 + .02 * np.sin(2 * np.pi * 5.2 * t)
    return s * vib * env(n, a, r) * amp / (len(ms) * 3)

def kick(v=.9):
    n = int(.35 * SR); t = np.arange(n) / SR
    f = 45 + 70 * np.exp(-t * 30); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 9) * v

def hat(v=.12):
    n = int(.05 * SR); x = rng.standard_normal(n); b, a = ss.butter(2, 7000 / (SR / 2), 'high')
    return ss.lfilter(b, a, x) * np.exp(-np.arange(n) / SR * 80) * v

def clap(v=.35):
    n = int(.25 * SR); t = np.arange(n) / SR; x = rng.standard_normal(n); b, a = ss.butter(2, [900 / (SR / 2), 4000 / (SR / 2)], 'band')
    return (ss.lfilter(b, a, x) * np.exp(-t * 18) + np.sin(2 * np.pi * 185 * t) * np.exp(-t * 25) * .4) * v

def boom(v=.8):  # low impact for the knockdown / swells
    n = int(1.8 * SR); t = np.arange(n) / SR
    f = 32 + 40 * np.exp(-t * 6); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2) * v

CH = {'Am': (45, [57, 60, 64]), 'F': (41, [53, 57, 60]), 'C': (36, [55, 60, 64]), 'G': (43, [55, 59, 62]), 'Dm': (38, [57, 62, 65]), 'E': (40, [56, 59, 64])}

def arps(prog, t0, t1, step, vel=.42, up=12):
    t = t0; i = 0; L_ = (t1 - t0) / len(prog)
    for c in prog:
        root, tri = CH[c]; pat = [root + 12 + 12, tri[0] + up, tri[1] + up, tri[2] + up, tri[1] + up, tri[0] + up]
        tt = t; j = 0
        while tt < t + L_ - 1e-3:
            put(piano(pat[j % len(pat)], step * 1.8, vel * (1.0 if j % 6 == 0 else .8)), tt, pan=.25 * np.sin(j), rev=.35)
            tt += step; j += 1
        put(piano(root + 12, L_, vel * .7), t, pan=-.2, rev=.3)
        t += L_

def pads(prog, t0, t1, amp, bright=4.0, oct=0):
    Lc = (t1 - t0) / len(prog)
    for k, c in enumerate(prog):
        root, tri = CH[c]
        put(pad([m + oct for m in tri] + [root + 12], Lc + 1.2, amp, bright, a=.9, r=1.4), t0 + k * Lc - .3, pan=0, rev=.4)

# ---- 1. sad open (0 - 37.35): piano arps + soft pad, sound from frame 0
arps(['Am', 'F', 'C', 'G'] * 2 + ['Am', 'F'], 0.0, 37.35, .42, .40)
pads(['Am', 'F', 'C', 'G'] * 2 + ['Am', 'F'], 0.0, 37.35, .10, 3.0)
# low string pulse for the fight (11.48 - 19.2) + knockdown hit
for k in range(int((19.2 - 11.48) / .42)):
    t = 11.48 + k * .42; put(pad([33], .38, .16 * (0.6 + 0.4 * k / 18), 6.0, a=.02, r=.2), t, rev=.15)
put(boom(.7), 15.8, rev=.3)
# office tension (24.91 - 37.35)
put(pad([50, 53, 57], 12.6, .07, 2.5, a=2.0, r=2.0), 24.91, rev=.4)
# ---- 2. "Here's the thing" (37.35 - 40.98): one held note
put(piano(69, 3.5, .35), 37.4, rev=.6); put(pad([57], 3.6, .06, 2.0, a=.5, r=1.2), 37.4, rev=.5)
# ---- 3+4. (40.98 - 51.47): voice carries it. A quiet held pad from the pivot, then piano eases back in after "Me."
bpm = 120; b = 60 / bpm
put(pad([57, 64], 8.6, .035, 2.0, a=1.5, r=2.0), 37.6, rev=.5)
arps(['C', 'G', 'Am', 'F'], 45.6, 51.47, .36, .22)
for k, c in enumerate(['C', 'G', 'Am', 'F']):
    root, tri = CH[c]; Lc = (51.47 - 45.6) / 4
    put(pad(tri + [root + 12], Lc + 1.0, .03 + .012 * k, 4.0, a=1.0, r=1.2), 45.6 + k * Lc, rev=.45)
# ---- 5. Best Picture swell (51.47 - 54.63)
put(boom(.9), 51.47, rev=.5)
for k, c in enumerate(['F', 'G', 'C']):
    root, tri = CH[c]; t = 51.47 + k * 1.05
    put(pad(tri + [root + 12, tri[2] + 12], 1.3, .42, 9.0, a=.08, r=.5), t, rev=.45)       # brass-ish
    put(pad([m + 12 for m in tri], 1.3, .16, 1.6, a=.3, r=.6), t, rev=.6); put(piano(root + 24, 1.0, .55), t, rev=.5); put(piano(tri[2] + 12, 1.0, .45), t, rev=.5)                  # choir-ish
for k in range(int((54.63 - 51.47) / (b / 2))):
    t = 51.47 + k * b / 2
    if k % 2 == 0: put(kick(1.0), t, rev=.05)
    if k % 4 == 2: put(clap(.42), t, rev=.3)
    put(hat(.10), t + b / 4, pan=-.3, rev=.05)
# ---- 6. opinion line (54.63 - 57.06): strip down to piano
arps(['Am', 'F'], 54.63, 57.06, .45, .2)
put(pad([57, 60, 64], 2.6, .03, 2.5, a=.6, r=1.0), 54.63, rev=.5)
# ---- 7. reveal + ring out (57.18 - 61.49)
put(boom(.7), 57.18, rev=.5)
for k, c in enumerate(['C', 'F', 'G']):
    root, tri = CH[c]; t = 57.18 + k * .84
    put(pad(tri + [root + 12], 1.0, .16, 7.0, a=.06, r=.4), t, rev=.45)
    put(piano(root + 24, .8, .45), t, rev=.4)
root, tri = CH['C']
put(pad(tri + [root + 12, 72], 2.0, .16, 5.0, a=.05, r=1.6), 59.7, rev=.6)
for m in [48, 55, 60, 64, 67, 72]: put(piano(m, 1.6, .35), 59.7, rev=.6)

# ---- sidechain from the kick pattern (duck pads a little on each kick)
kenv = np.zeros(N)
for t0, t1, step in [(51.47, 54.63, b)]:
    for t in np.arange(t0, t1, step):
        i = int(t * SR); n = int(.25 * SR); kenv[i:i + n] = np.maximum(kenv[i:i + n], np.linspace(.35, 0, n)[:N - i])
L *= 1 - kenv * .6; R *= 1 - kenv * .6
# ---- reverb send (stereo, decorrelated exponential noise IR)
irn = int(2.4 * SR); tt = np.arange(irn) / SR
irL = rng.standard_normal(irn) * np.exp(-tt * 2.6); irR = rng.standard_normal(irn) * np.exp(-tt * 2.6)
bb, aa = ss.butter(1, 5000 / (SR / 2)); irL = ss.lfilter(bb, aa, irL); irR = ss.lfilter(bb, aa, irR)
irL /= np.abs(irL).sum() ** .5 * 6; irR /= np.abs(irR).sum() ** .5 * 6
L += ss.fftconvolve(REV, irL)[:N]; R += ss.fftconvolve(REV, irR)[:N]
# ---- bus: gentle compression via soft clip, fade-out
mx = np.max(np.abs(np.stack([L, R]))); L /= mx; R /= mx
L = np.tanh(L * 1.6) / np.tanh(1.6); R = np.tanh(R * 1.6) / np.tanh(1.6)
fo = int(1.2 * SR); fade = .5 + .5 * np.cos(np.linspace(0, np.pi, fo)); L[-fo:] *= fade; R[-fo:] *= fade
fi = int(.01 * SR); L[:fi] *= np.linspace(0, 1, fi); R[:fi] *= np.linspace(0, 1, fi)
out = (np.stack([L, R], 1) * .89 * 32767).astype(np.int16)
with wave.open(sys.argv[1] if len(sys.argv) > 1 else 'score.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
print('ok', DUR)
