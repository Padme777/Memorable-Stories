"""Procedural chill lo-fi bed (no samples, no licensing): electric piano 7th chords, warm bass, dusty swung drums,
vinyl crackle. Key of A major (Dmaj7 - C#m7 - Bm7 - Amaj7) so it sits under the hook's A-pentatonic coin blings.
    python3 stories/04_blackfriday/gen_chill.py -> stories/04_blackfriday/chill_bed.wav (48 s, stereo 44.1 kHz)"""
import os, wave, numpy as np
SR = 44100; BPM = 82; BEAT = 60 / BPM; BAR = 4 * BEAT; DUR = 48.0
N = int(DUR * SR); L = np.zeros(N); Rr = np.zeros(N)
rng = np.random.default_rng(7)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def tt(d): return np.arange(int(d * SR)) / SR
def add(x, t0, g=1.0, pan=0.0):
    i = int(t0 * SR)
    if i >= N: return
    if i < 0: x = x[-i:]; i = 0
    j = min(N, i + len(x)); s = x[:j - i] * g
    L[i:j] += s * (1 - pan) ** .5; Rr[i:j] += s * (1 + pan) ** .5
def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)): acc = (1 - a) * x[i] + a * acc; y[i] = acc
    return y
def lp_fast(x, fc):                                   # 2-pole via FFT (fast for long buffers)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / (1 + (f / fc) ** 4), len(x))
def hp_fast(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X * ((f / fc) ** 4 / (1 + (f / fc) ** 4)), len(x))

# --- electric piano (FM-ish tine: carrier + decaying modulator, tremolo)
def ep(m, d=2.4, vel=1.0):
    t = tt(d); f = hz(m)
    idx = 1.6 * np.exp(-t / 0.35) * vel
    x = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t)) * np.exp(-t / 1.4)
    x += 0.25 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t / 0.08)            # tine "bark"
    x *= 1 + 0.18 * np.sin(2 * np.pi * 4.6 * t)                               # tremolo
    x[:int(.004 * SR)] *= np.linspace(0, 1, int(.004 * SR))
    rel = int(.15 * SR); x[-rel:] *= np.linspace(1, 0, rel)
    return x * vel
CHORDS = [  # (voicing midi notes, bass root midi)
    ((62, 66, 69, 73, 76), 38),   # Dmaj9-ish
    ((61, 64, 68, 71, 75), 37),   # C#m7(9)
    ((59, 62, 66, 69, 73), 35),   # Bm9
    ((57, 61, 64, 68, 71), 45),   # Amaj9
]
SW = 0.62                                             # swing amount for 8ths
def sw(k8):                                           # time of k-th 8th note within a bar, swung
    beat, half = divmod(k8, 2); return beat * BEAT + (SW * BEAT if half else 0)

nbars = int(DUR / BAR) + 1
for b in range(nbars):
    t0 = b * BAR; notes, root = CHORDS[b % 4]
    # piano: chord on 1 (slight strum), a softer re-voice on the "and" of 2
    for j, m in enumerate(notes):
        add(ep(m, 2.6, .55 + .1 * rng.random()), t0 + j * .012 + rng.uniform(0, .006), .16, pan=-.25 + .12 * j)
    for j, m in enumerate(notes[1:4]):
        add(ep(m + 12 * (j == 2), 1.2, .35), t0 + sw(3) + j * .01, .11, pan=.2)
    # bass: root on 1, fifth/octave pickup, root on 3
    for tb, mm, d in ((0, root, BEAT * 1.6), (sw(3), root + 7, BEAT * .4), (2 * BEAT, root, BEAT * 1.5), (sw(7), root + 12, BEAT * .35)):
        t = tt(d); f = hz(mm)
        x = (np.sin(2 * np.pi * f * t) + .22 * np.sin(4 * np.pi * f * t)) * np.minimum(1, t / .01) * np.minimum(1, (d - t) / .05)
        add(lp_fast(x, 420), t0 + tb, .19)
    # drums (dusty, swung): kick on 1 and the "and" of 2 (some bars), snare/rim on 2 and 4, hats on swung 8ths
    for tk in ([0, sw(3)] if b % 2 == 0 else [0, sw(5)]):
        t = tt(.32); f = 48 + 70 * np.exp(-t / .03)
        add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .12), t0 + tk, .38)
    for ts in (BEAT, 3 * BEAT):
        t = tt(.22); nz = rng.standard_normal(len(t))
        sn = hp_fast(lp_fast(nz, 5200), 900) * np.exp(-t / .06) + .5 * np.sin(2 * np.pi * 185 * t) * np.exp(-t / .04)
        add(sn, t0 + ts + rng.uniform(0, .008), .22)
    for k in range(8):
        t = tt(.06); h = hp_fast(rng.standard_normal(len(t)), 7000) * np.exp(-t / (.012 if k % 2 else .02))
        add(h, t0 + sw(k) + rng.uniform(-.004, .004), (.07 if k % 2 == 0 else .045) * rng.uniform(.8, 1.1), pan=.35)
    # a quiet pentatonic motif every other bar (A pentatonic, matches the coin blings)
    if b % 2 == 1:
        for k, m in enumerate((76, 73, 71, 69)):
            add(ep(m, .9, .4), t0 + sw(2 + k), .06, pan=-.3)

mix = np.stack([L, Rr], 1)
# vinyl: faint hiss + sparse crackle
hiss = lp_fast(rng.standard_normal(N), 5000) * 0.012
crk = np.zeros(N); idx = rng.integers(0, N, int(DUR * 9)); crk[idx] = rng.uniform(.05, .25, len(idx)) * rng.choice([-1, 1], len(idx))
crk = lp_fast(crk, 6000)
mix += np.stack([hiss + crk, hiss * .9 + crk], 1)
# tape warmth: gentle lowpass + soft saturation, short fades
mix = np.stack([hp_fast(lp_fast(mix[:, 0], 7500), 55), hp_fast(lp_fast(mix[:, 1], 7500), 55)], 1)
mix = np.tanh(mix * 1.6) / 1.6
fi = int(.02 * SR); mix[:fi] *= np.linspace(0, 1, fi)[:, None]
fo = int(2.0 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
mix *= 0.9 / np.max(np.abs(mix))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chill_bed.wav")
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("saved", out, round(DUR, 1), "s")
