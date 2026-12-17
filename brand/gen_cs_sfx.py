# Synth SFX v2 for #13 (no samples, claim-free): awp_shot.wav (crack + thump + slapback echoes + tail + bolt), dink.wav (helmet headshot ping),
# scope.wav (scope-in zoom click), halo_ding.wav (soft bell for the brother's halo). -> brand/sfx/
import numpy as np, wave
from scipy.signal import butter, sosfilt
sr = 44100; rng = np.random.default_rng(7)
def save(nm, y):
    y = y / np.max(np.abs(y)) * 0.92; w = wave.open(f'brand/sfx/{nm}', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((y * 32767).astype('<i2').tobytes()); w.close()
def bp(x, lo, hi): return sosfilt(butter(4, [lo, hi], 'band', fs=sr, output='sos'), x)
def lp(x, f): return sosfilt(butter(4, f, 'low', fs=sr, output='sos'), x)
def hp(x, f): return sosfilt(butter(4, f, 'high', fs=sr, output='sos'), x)
T = lambda s: np.arange(int(sr * s)) / sr
# AWP: supersonic crack, chest thump, falling boom, two slapback echoes off walls, outdoor tail, bolt cycle
t = T(2.2); n = rng.standard_normal(len(t))
crack = hp(n, 2500) * np.exp(-t * 260) * 1.6
thump = lp(n, 160) * np.exp(-t * 18) * 5.0
boom = np.sin(2 * np.pi * np.cumsum(38 + 90 * np.exp(-t * 30)) / sr) * np.exp(-t * 7) * 1.1
mid = bp(n, 300, 1800) * np.exp(-t * 35) * 1.2
shot = crack + thump + boom + mid
y = shot.copy()
for d, g, f in ((0.11, 0.45, 2500), (0.26, 0.3, 1500), (0.47, 0.18, 900)):   # slapback echoes, darker each time
    i = int(d * sr); y[i:] += lp(shot, f)[:len(y) - i] * g
y += lp(n, 700) * np.exp(-t * 2.6) * 0.5 * (1 - np.exp(-t * 40))             # rolling outdoor tail
for t0, g, f in ((0.78, 0.5, 3200), (0.86, 0.35, 2200), (1.02, 0.6, 3600), (1.08, 0.4, 2600)):   # bolt up/back/forward/down: metal clicks
    i = int(t0 * sr); m = int(0.04 * sr); k = np.arange(m) / sr
    y[i:i + m] += (bp(rng.standard_normal(m), f * 0.7, f * 1.4) * np.exp(-k * 160) + np.sin(2 * np.pi * f * 1.9 * k) * np.exp(-k * 90) * 0.3) * g
save('awp_shot.wav', np.tanh(y * 1.3))
# headshot "dink": inharmonic metal ping
t = T(0.6); y = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((2950, 1.0, 14), (4420, 0.6, 18), (6170, 0.4, 24), (8800, 0.2, 30)))
y += hp(rng.standard_normal(len(t)), 4000) * np.exp(-t * 300) * 0.8; save('dink.wav', y)
# scope-in: short zoom swish + lens click
t = T(0.35); n = rng.standard_normal(len(t))
y = bp(n, 1200, 5000) * np.sin(np.pi * np.clip(t / 0.18, 0, 1)) ** 2 * 0.5
i = int(0.16 * sr); m = int(0.03 * sr); y[i:i + m] += bp(rng.standard_normal(m), 2000, 6000) * np.exp(-np.arange(m) / sr * 200) * 1.2; save('scope.wav', y)
# halo ding: soft bell + shimmer, slow decay
t = T(3.2); y = np.zeros_like(t)
for f, a, d in ((1046.5, 1.0, 1.4), (1568, 0.5, 1.8), (2093, 0.35, 2.2), (2637, 0.2, 2.8), (1049, 0.6, 1.2), (1043.5, 0.6, 1.2)):
    y += a * np.sin(2 * np.pi * f * t) * np.exp(-t * d)
y *= 1 - np.exp(-t * 300); save('halo_ding.wav', y)
print('ok')
