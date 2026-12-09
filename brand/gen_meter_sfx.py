"""ABSURD-O-METER sound kit, synthesized (no licences needed). Writes brand/sfx/*.wav (48 kHz, mono).
   python3 brand/gen_meter_sfx.py            # make the kit
   python3 brand/gen_meter_sfx.py --demo 0.6,2.0,3.4,4.8,6.4   # + demo mix timed to beats -> brand/sfx/demo_mix.wav

Kit (all smooth: soft attacks, no clicks, low-passed noise):
  beat_1..beat_4.wav  needle jump: soft wooden thunk + spring "boing" + rising whoop; pitch rises with the level
  payoff.wav          needle slams: low boom + glass crack + fire whoosh + sparkle
  fire_loop.wav       3 s seamless soft crackle bed to sit under the burning meter (use very low)
Mix them ~6-10 dB under the voice; the payoff can sit ~3 dB under.
"""
import os, sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx")
rng = np.random.default_rng(7)

def t_(d): return np.arange(int(d * SR)) / SR
def env(n, a=0.004, r=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / r)
def lp(x, f): return sosfilt(butter(4, f, "low", fs=SR, output="sos"), x)
def hp(x, f): return sosfilt(butter(4, f, "high", fs=SR, output="sos"), x)
def bp(x, lo, hi): return sosfilt(butter(4, [lo, hi], "band", fs=SR, output="sos"), x)
def fade(x, fi=0.002, fo=0.03):
    n = len(x); a, b = int(fi * SR), int(fo * SR)
    x[:a] *= np.linspace(0, 1, a); x[n - b:] *= np.linspace(1, 0, b); return x
def norm(x, peak=0.89): return x / (np.abs(x).max() + 1e-9) * peak
def save(name, x): wavfile.write(os.path.join(OUT, name), SR, (fade(norm(x)) * 32767).astype(np.int16))

def beat(level):  # level 1..4
    d = 0.55; t = t_(d); n = len(t)
    thunk = np.sin(2 * np.pi * 150 * t) * env(n, .002, .05) + lp(rng.standard_normal(n), 900) * env(n, .001, .015) * .5
    f0 = 330 * 2 ** ((level - 1) * 3 / 12)                       # minor third per level
    boing_f = f0 * (1 + .06 * np.exp(-t * 18) * np.sin(2 * np.pi * 14 * t))   # spring wobble
    boing = np.sin(2 * np.pi * np.cumsum(boing_f) / SR) * env(n, .006, .16) * .55
    whoop_f = f0 * 2 * (0.75 + 0.35 * np.minimum(1, t / .12))
    whoop = np.sin(2 * np.pi * np.cumsum(whoop_f) / SR) * env(n, .02, .09) * .22
    return lp(thunk + boing + whoop, 6000)

def payoff():
    d = 2.6; t = t_(d); n = len(t)
    boom = np.sin(2 * np.pi * np.cumsum(55 + 50 * np.exp(-t * 9)) / SR) * env(n, .003, .45)
    crack = np.zeros(n)
    for k in range(9):                                            # glass: a few sharp ticks, not a smash
        i = int((0.01 + k * 0.018 + rng.random() * .01) * SR); m = int(.05 * SR)
        crack[i:i + m] += hp(rng.standard_normal(m), 2500) * env(m, .0005, .008) * (1 - k / 10)
    whoosh = lp(rng.standard_normal(n), 1400) * np.minimum(1, t / .12) * np.exp(-np.maximum(0, t - .2) / .9) * .6
    crackle = np.zeros(n)
    for _ in range(140):
        i = int(rng.random() * (n - 2000)); m = int(rng.uniform(.002, .008) * SR)
        crackle[i:i + m] += bp(rng.standard_normal(m), 1500, 5000) * env(m, .0003, .002) * rng.uniform(.2, 1) * np.exp(-i / SR / 1.6)
    sparkle = sum(np.sin(2 * np.pi * f * t) * env(n, .005, .35) * .08 for f in (2093, 2637, 3136))
    return boom * .9 + crack * .5 + whoosh + crackle * .45 + sparkle

def fire_loop():
    d = 3.0; n = int(d * SR)
    bed = lp(rng.standard_normal(n), 700) * .35
    for _ in range(260):
        i = int(rng.random() * (n - 1000)); m = int(rng.uniform(.002, .006) * SR)
        bed[i:i + m] += bp(rng.standard_normal(m), 1200, 4500) * env(m, .0003, .0015) * rng.uniform(.1, .7)
    x = int(.25 * SR)                                             # crossfade end into start = seamless loop
    bed[:x] = bed[:x] * np.linspace(0, 1, x) + bed[-x:] * np.linspace(1, 0, x)
    return bed[:-x]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for lv in range(1, 5): save(f"beat_{lv}.wav", beat(lv))
    save("payoff.wav", payoff())
    fl = fire_loop(); wavfile.write(os.path.join(OUT, "fire_loop.wav"), SR, (norm(fl, .6) * 32767).astype(np.int16))
    if "--demo" in sys.argv:
        times = [float(v) for v in sys.argv[sys.argv.index("--demo") + 1].split(",")]
        mix = np.zeros(int((times[-1] + 4) * SR))
        def put(x, at, g):
            i = int(at * SR); mix[i:i + len(x)] += x[:len(mix) - i] * g
        for k, at in enumerate(times[:-1]): put(norm(beat(min(4, k + 1))), at, .5)
        put(norm(payoff()), times[-1], .8)
        loop = np.tile(norm(fl, .6), 3); put(loop, times[-1] + .3, .18)
        wavfile.write(os.path.join(OUT, "demo_mix.wav"), SR, (norm(mix, .8) * 32767).astype(np.int16))
    print("kit ->", OUT, sorted(os.listdir(OUT)))
