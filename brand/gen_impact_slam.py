# Heavy board-slam SFX (sub thump + wood crack + debris clatter), 1.2 s -> brand/sfx/impact_slam.wav
import numpy as np, wave
sr = 44100; t = np.arange(int(sr * 1.2)) / sr; rng = np.random.default_rng(5)
thump = np.sin(2 * np.pi * (55 + 90 * np.exp(-t * 30)) * t) * np.exp(-t * 7)
crack = rng.standard_normal(len(t)) * np.exp(-t * 60); crack = np.convolve(crack, [1, -0.9], 'same')
clat = np.zeros_like(t)
for k in range(14):
    t0 = 0.05 + rng.uniform(0, 0.6); i0 = int(t0 * sr); n = int(0.03 * sr)
    seg = rng.standard_normal(n) * np.exp(-np.arange(n) / sr * 120) * rng.uniform(0.1, 0.35)
    clat[i0:i0 + n] += seg[: len(clat) - i0]
y = 1.0 * thump + 0.55 * crack + clat
y = np.tanh(y * 1.6); y = y / np.max(np.abs(y)) * 0.9
w = wave.open('brand/sfx/impact_slam.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((y * 32767).astype('<i2').tobytes()); w.close()
