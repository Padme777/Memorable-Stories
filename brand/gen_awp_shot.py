# AWP-style sniper shot SFX (synth): sharp crack + low boom + long outdoor tail + bolt-action clicks -> brand/sfx/awp_shot.wav
import numpy as np, wave
sr = 44100; t = np.arange(int(sr * 1.6)) / sr; rng = np.random.default_rng(11)
crack = rng.standard_normal(len(t)) * np.exp(-t * 180)
boom = np.sin(2 * np.pi * (48 + 120 * np.exp(-t * 40)) * t) * np.exp(-t * 6)
tail = np.convolve(rng.standard_normal(len(t)), np.ones(30) / 30, 'same') * np.exp(-t * 3.2) * 0.9
y = 1.2 * crack + 1.0 * boom + tail
for t0, g in ((0.62, 0.35), (0.78, 0.45)):                       # bolt back / forward
    i = int(t0 * sr); n = int(0.025 * sr); y[i:i + n] += rng.standard_normal(n) * np.exp(-np.arange(n) / sr * 250) * g
y = np.tanh(y * 1.4); y = y / np.max(np.abs(y)) * 0.92
w = wave.open('brand/sfx/awp_shot.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((y * 32767).astype('<i2').tobytes()); w.close()
