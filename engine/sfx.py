"""Sound palette: synthesised SFX (no licensing issues) + loader for your own SFX files.
All functions return mono float64 arrays at SR, peak-normalised to 1."""
import subprocess, numpy as np
from scipy.signal import butter, sosfilt

SR = 44100
rng = np.random.default_rng(1)

def bp(x, lo, hi, order=2): return sosfilt(butter(order, [lo, hi], btype="band", fs=SR, output="sos"), x)
def lp(x, f, order=2): return sosfilt(butter(order, f, btype="low", fs=SR, output="sos"), x)
def hp(x, f, order=2): return sosfilt(butter(order, f, btype="high", fs=SR, output="sos"), x)
def env_exp(n, tau): return np.exp(-np.arange(n) / (tau * SR))
def tt(d): return np.arange(int(d * SR)) / SR
def norm(x, p=1.0): return x / (np.max(np.abs(x)) + 1e-9) * p

def whoosh(d=0.5, lo=250, hi=5000):
    n = int(d * SR); x = rng.standard_normal(n)
    out = np.zeros(n); k = 8
    for i in range(k):            # stepped band sweep, crossfaded
        a, b = i * n // k, (i + 1) * n // k
        f = lo * (hi / lo) ** (i / (k - 1))
        out[a:b] = bp(x, f * .6, min(f * 1.6, SR / 2 - 100))[a:b]
    e = (np.arange(n) / n) ** 2.2; e[-int(.06 * SR):] *= np.linspace(1, 0, int(.06 * SR))
    return norm(out * e)
def pop(f0=900, f1=480, d=0.08):
    t = tt(d); f = np.linspace(f0, f1, len(t)); ph = 2 * np.pi * np.cumsum(f) / SR
    return norm(np.sin(ph) * env_exp(len(t), 0.025))
def thud(f=70, d=0.35, click=0.3):
    t = tt(d); ph = 2 * np.pi * np.cumsum(np.linspace(f * 1.8, f, len(t))) / SR
    x = np.sin(ph) * env_exp(len(t), 0.09)
    c = lp(rng.standard_normal(len(t)), 2500) * env_exp(len(t), 0.01) * click
    return norm(x + c)
def tick():
    t = tt(0.02); return norm(hp(rng.standard_normal(len(t)), 3000) * env_exp(len(t), 0.003))
def deny():
    t = tt(0.26)
    x = np.sign(np.sin(2 * np.pi * 98 * t)) + np.sign(np.sin(2 * np.pi * 104 * t))
    x = lp(x, 900) * np.minimum(1, (0.26 - t) / 0.05) * (t > 0) * np.minimum(1, t / 0.005)
    x[int(.12 * SR):int(.14 * SR)] *= 0.2
    return norm(x)
def ding():
    t = tt(0.9); x = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((1320, 1), (1980, .5), (2640, .3), (3960, .12)))
    return norm(x * env_exp(len(t), 0.22))
def crackle(d=1.0):
    n = int(d * SR); x = lp(rng.standard_normal(n), 1200) * 0.25
    for _ in range(int(d * 40)):
        i = rng.integers(0, n - 400); x[i:i + 300] += hp(rng.standard_normal(300), 2000) * env_exp(300, 0.001) * rng.uniform(.3, 1)
    e = np.minimum(1, np.arange(n) / (0.08 * SR)) * np.minimum(1, (n - np.arange(n)) / (0.2 * SR))
    return norm(x * e)
def engine(d):
    t = tt(d); f = 52 + 3 * np.sin(2 * np.pi * 0.7 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(ph * k) / k for k in range(1, 7)) + 0.3 * lp(rng.standard_normal(len(t)), 300)
    x = lp(x, 500)
    e = np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.6)
    return norm(x * e)
def paper():
    return norm(bp(rng.standard_normal(int(.22 * SR)), 1500, 7000) * np.hanning(int(.22 * SR)))
def heartbeat():
    out = np.zeros(int(0.9 * SR))
    for t0, g in ((0.0, 1.0), (0.22, 0.7)):
        s = thud(55, .25, .05); i = int(t0 * SR); out[i:i + len(s)] += s * g
    return norm(out)
def glitch(d=0.25):
    n = int(d * SR); x = np.zeros(n)
    for _ in range(14):
        i = rng.integers(0, n - 600); L = rng.integers(200, 600)
        x[i:i + L] += np.sign(np.sin(2 * np.pi * rng.uniform(200, 2000) * tt(L / SR)))[:L] * rng.uniform(.3, 1)
    return norm(hp(x, 300))
def riser(d=1.6):
    t = tt(d)
    return norm(whoosh(d, 300, 9000) * 0.7 + np.sin(2 * np.pi * np.cumsum(np.linspace(200, 900, len(t))) / SR) * (t / d) ** 2 * 0.3)
def typekey():
    n = int(.03 * SR); p = np.zeros(n); q = pop(2200, 1500, .02); p[:len(q)] = q[:n]
    return norm(hp(rng.standard_normal(n), 1800) * env_exp(n, 0.004) + p * .4)

def load(path, start=0.0, dur=None, fade=0.05):
    """load your own SFX file (wav/mp3/ogg) as mono."""
    args = ["ffmpeg", "-v", "error", "-ss", str(start)] + (["-t", str(dur)] if dur else []) + ["-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(args, capture_output=True).stdout, np.float32).astype(np.float64)
    f = min(int(fade * SR), len(x) // 2)
    if f: x[-f:] *= np.linspace(1, 0, f)
    return norm(x)

# ready-made instances
WH, POP, THUD, TICK, DENY, DING, PAPER = whoosh(0.45), pop(), thud(), tick(), deny(), ding(), paper()
POP_LO, KNOCK = pop(520, 300, .09), thud(150, .18, .8)
