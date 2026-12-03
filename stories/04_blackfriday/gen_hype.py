"""Procedural hype trap bed v2 (polished), locked to this video's timeline. No samples, claim-free.
A harmonic minor (Am F Dm E), ~136 BPM half-time trap. The beat enters at 3.0 s, drops on the 1981 turn,
strips down for the opinion line, returns for the ending.
Polish over v1: every note has attack/release ramps (no clicks), one continuous crossfading pad (no per-bar
restarts), clean sub 808 with gentle saturation, fixed hat sample with subtle humanising, soft filtered lead with
chorus + glide, stereo reverb send, kick-driven sidechain on the music bus, bus compression, soft-clip master.
    python3 stories/04_blackfriday/gen_hype.py -> stories/04_blackfriday/hype_bed.wav"""
import os, wave, numpy as np
from scipy.signal import fftconvolve
SR = 44100
T_IN, T_DROP, T_BRK0, T_BRK1, T_END, TOTAL = 3.0, 27.634, 34.470, 38.487, 42.438, 43.6
T_BUILD = 17.43
BAR = (T_DROP - T_IN) / 14; BEAT = BAR / 4; S16 = BEAT / 4
N = int((TOTAL + 2) * SR)
rng = np.random.default_rng(5)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
tt = lambda d: np.arange(max(1, int(d * SR))) / SR
BUS = {k: np.zeros((N, 2)) for k in ("drums", "bass", "music", "rev")}
KICKS = []
def add(bus, x, t0, g=1.0, pan=0.0, rev=0.0):
    i = int(round(t0 * SR))
    if i >= N or g == 0: return
    if i < 0: x = x[-i:]; i = 0
    j = min(N, i + len(x)); s = x[:j - i] * g
    if s.ndim == 1: s = np.stack([s * np.sqrt(1 - pan), s * np.sqrt(1 + pan)], 1)
    BUS[bus][i:j] += s
    if rev: BUS["rev"][i:j] += s * rev
def ramp(x, a=.004, r=.012):                           # click-free edges
    na, nr = min(len(x) // 2, int(a * SR)), min(len(x) // 2, int(r * SR))
    if na: x[:na] *= np.sin(np.linspace(0, np.pi / 2, na)) ** 2
    if nr: x[-nr:] *= np.cos(np.linspace(0, np.pi / 2, nr)) ** 2
    return x
def filt(x, lo=None, hi=None, order=2):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(x.shape[0], 1 / SR) + 1e-9
    H = np.ones_like(f)
    if hi: H /= np.sqrt(1 + (f / hi) ** (2 * order))
    if lo: H *= (f / lo) ** order / np.sqrt(1 + (f / lo) ** (2 * order))
    if x.ndim == 2: H = H[:, None]
    return np.fft.irfft(X * H, x.shape[0], axis=0)
def saw(f, t, nh=10):
    ph = np.cumsum(np.broadcast_to(f, t.shape)) / SR
    return sum(np.sin(2 * np.pi * h * ph) / h * (1 - h / (nh + 1)) for h in range(1, nh + 1)) * .6

PROG = [(57, (69, 72, 76)), (53, (65, 69, 72)), (50, (62, 65, 69)), (52, (64, 68, 71))]   # Am F Dm E (E has G#)
def section(t):
    if t < T_IN: return "intro"
    if t < T_BUILD: return "verse"
    if t < T_DROP: return "build"
    if t < T_BRK0: return "drop"
    if t < T_BRK1: return "break"
    if t < T_END: return "drop2"
    return "end"

# ---- instruments
def kick():
    t = tt(.45); f = 46 + 110 * np.exp(-t / .03)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .2)
    tk = tt(.006); x[:len(tk)] += .25 * np.sin(2 * np.pi * 1800 * tk) * np.hanning(len(tk) * 2)[len(tk):]
    return ramp(np.tanh(x * 1.4) / np.tanh(1.4), .001, .03)
def sub808(root, d, slide_to=None):
    t = tt(d); fr = lambda m: hz(m - 24 + (12 if m < 52 else 0))
    f = np.full(len(t), fr(root))
    if slide_to is not None and d > .25:
        k = np.clip((t - (d - .22)) / .16, 0, 1); k = k * k * (3 - 2 * k)
        f = fr(root) * (fr(slide_to) / fr(root)) ** k
    x = np.sin(2 * np.pi * np.cumsum(f) / SR)
    x = np.tanh(1.6 * x) / np.tanh(1.6)                  # warm, not buzzy
    x *= .6 + .4 * np.exp(-t / .6)
    return ramp(x, .003, .03)
_clap_nz = rng.standard_normal(int(.35 * SR))
def clap():
    t = tt(.35); nz = _clap_nz[:len(t)]
    env = sum((t >= o) * np.exp(-np.maximum(0, t - o) / .008) for o in (0, .009, .019)) * .45 + (t >= .026) * np.exp(-np.maximum(0, t - .026) / .12)
    x = filt(nz, 1000, 6000) * env
    tb = tt(.14); x[:len(tb)] += .35 * np.sin(2 * np.pi * 190 * tb) * np.exp(-tb / .04)
    return ramp(x, .001, .03)
_hat_nz = filt(rng.standard_normal(int(.3 * SR)), 8000, 15000)
def hat(open_=False, vel=1.0):
    d = .28 if open_ else .06; t = tt(d)
    return ramp(_hat_nz[:len(t)] * np.exp(-t / (.09 if open_ else .014 + .006 * vel)) * vel, .0005, .01)
def bell(m, d=.9):
    t = tt(d); f = hz(m)
    x = np.sin(2 * np.pi * f * t + 1.1 * np.exp(-t / .12) * np.sin(2 * np.pi * f * 2 * t)) * np.exp(-t / .38)
    x += .2 * np.sin(2 * np.pi * f * 4.01 * t) * np.exp(-t / .1)
    return ramp(x, .002, .08)
def lead(m, d, prev=None):
    t = tt(d); f = np.full(len(t), hz(m))
    if prev is not None: k = np.minimum(1, t / .06); f = hz(prev) * (hz(m) / hz(prev)) ** (k * k * (3 - 2 * k))
    f = f * (1 + .005 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - .15) / .2, 0, 1))
    l = saw(f * 1.004, t) + .7 * saw(f * .5, t, 6); r = saw(f * .996, t) + .7 * saw(f * .5, t, 6)
    x = np.stack([l, r], 1)
    x = filt(x, 180, 1900, 2)
    env = np.minimum(1, t / .025) * (.8 + .2 * np.exp(-t / .2))
    x *= env[:, None]
    nr = int(.06 * SR); x[-nr:] *= np.cos(np.linspace(0, np.pi / 2, nr))[:, None] ** 2
    return np.tanh(x * 1.2)
def riser(d):
    t = tt(d); nz = rng.standard_normal(len(t)); k = t / d
    x = filt(nz, 600, 2500) * (1 - k) + filt(nz, 2500, 9000) * k
    x += .3 * np.sin(2 * np.pi * np.cumsum(200 + 900 * k ** 2) / SR)
    return ramp(x * k ** 2.2, .05, .02)
def impact():
    t = tt(2.6); x = filt(rng.standard_normal(len(t)), 3000, 12000) * np.exp(-t / .8) * .5
    x += np.sin(2 * np.pi * np.cumsum(40 + 60 * np.exp(-t / .08)) / SR) * np.exp(-t / .7)
    return ramp(x, .001, .3)

# ---- continuous pad (crossfading chords, slow filter swell per section)
def build_pad():
    t = np.arange(N) / SR; out = np.zeros((N, 2)); xf = int(.12 * SR)
    bars = [(0.0, PROG[0][1])] + [(T_IN + b * BAR, PROG[b % 4][1]) for b in range(int((TOTAL - T_IN) / BAR) + 2)]
    for i, (t0, ch) in enumerate(bars):
        t1 = bars[i + 1][0] if i + 1 < len(bars) else TOTAL + 1
        a, b_ = int(t0 * SR), min(N, int(t1 * SR) + xf)
        if a >= N or t0 >= TOTAL: break
        seg_t = t[a:b_]; seg = np.zeros((b_ - a, 2))
        for m in ch:
            for det, ch_ in ((1.003, 0), (.997, 1)):
                seg[:, ch_] += saw(np.full(b_ - a, hz(m - 12) * det), seg_t - t0, 8)
        w = np.ones(b_ - a); n = min(xf, len(w) // 2)
        w[:n] = np.sin(np.linspace(0, np.pi / 2, n)) ** 2; w[-n:] = np.cos(np.linspace(0, np.pi / 2, n)) ** 2
        if i == 0: w[:n] = 1
        out[a:b_] += seg * w[:, None]
    # section brightness via two filtered versions blended
    dark, bright = filt(out, 120, 600), filt(out, 120, 1600)
    k = np.interp(t, [0, T_IN, T_BUILD, T_DROP - .3, T_DROP, T_BRK0, T_BRK0 + .5, T_BRK1, T_END], [0, .1, .2, .7, 1, 1, .3, .6, 1])
    vol = np.interp(t, [0, 2.4, T_IN, T_DROP - .35, T_DROP - .3, T_DROP, TOTAL - .2, TOTAL], [0, 1, .8, .9, .25, 1, 1, 0])
    return (dark * (1 - k)[:, None] + bright * k[:, None]) * vol[:, None]
BUS["music"] += build_pad() * .11; BUS["rev"] += BUS["music"] * .5

# ---- intro (0-3 s): sub hit at frame 0, rising pad and hats -> leaves room for the hook SFX
add("bass", sub808(57, 1.8), 0.0, .8)
for k in range(int(T_IN / (BEAT / 2))):
    add("drums", hat(vel=.7), k * BEAT / 2, .1 * (k / 12) ** 1.5, pan=.2, rev=.1)
add("music", riser(1.3), T_IN - 1.35, .22, rev=.4)

LEAD_MEL = [(0, 76, 3), (3, 77, 3), (6, 76, 2), (8, 72, 4), (12, 74, 2), (14, 72, 2),
            (16, 71, 3), (19, 72, 3), (22, 71, 2), (24, 68, 6), (30, 64, 2)]
nb = int((T_END - T_IN) / BAR) + 1; prev_note = None
for b in range(nb):
    t0 = T_IN + b * BAR; sec = section(t0 + .01); root, ch = PROG[b % 4]; nxt = PROG[(b + 1) % 4][0]
    if t0 >= T_END - .01: break
    full = sec in ("drop", "drop2"); brk = sec == "break"
    pre = sec == "build" and t0 + BAR > T_DROP - .01
    kp = [0] if brk else ([0, 6 * S16, 10 * S16] + ([14 * S16] if full and b % 2 else []))
    if pre: kp = [0, 6 * S16]
    for i, k in enumerate(kp):
        add("drums", kick(), t0 + k, .7 if not brk else .45); KICKS.append(t0 + k)
        end = kp[i + 1] if i + 1 < len(kp) else (BAR if not pre else 12 * S16)
        add("bass", sub808(root, end - k, nxt if (full and i == len(kp) - 1) else None), t0 + k, .75 if not brk else .5)
    if not brk:
        add("drums", clap(), t0 + 2 * BEAT, .42, rev=.25)
        if full and b % 2: add("drums", clap(), t0 + 15 * S16, .15, rev=.2)
        step = S16 if sec != "verse" else 2 * S16
        for k in range(int(BAR / step + .01)):
            ts = t0 + k * step
            if pre and ts > T_DROP - .45: continue
            v = (1.0 if (k * step / S16) % 4 == 0 else .7 if (k * step / S16) % 2 == 0 else .5) * rng.uniform(.92, 1.0)
            add("drums", hat(vel=v), ts + rng.uniform(0, .003), .13 * v, pan=.22, rev=.05)
        if (full or sec == "build") and b % 2 == 1 and not pre:
            n = 6 if b % 4 == 1 else 8
            for k in range(n):
                add("drums", hat(vel=.6 + .4 * k / n), t0 + 3 * BEAT + k * BEAT / n, .09 + .04 * k / n, pan=-.2 + .4 * k / n, rev=.05)
        if full: add("drums", hat(True, .8), t0 + 2 * BEAT + 2 * S16, .05, pan=.3, rev=.15)
    if sec != "intro":
        for k in range(8):
            m = (ch + (ch[0] + 12,))[[0, 1, 2, 3, 2, 1, 2, 3][k]]
            add("music", bell(m), t0 + k * BEAT / 2, (.05 if sec == "verse" else .065) * (.7 if brk else 1),
                pan=-.4 if k % 2 else .4, rev=.45)
    if full:
        ph = int(round((t0 - T_DROP) / BAR)) % 2 if t0 >= T_DROP else 0
        if sec == "drop2": ph = int(round((t0 - T_BRK1) / BAR)) % 2
        for o, m, ln in LEAD_MEL:
            if ph * 16 <= o < ph * 16 + 16:
                add("music", lead(m, ln * S16 * .98, prev_note), t0 + (o - ph * 16) * S16, .1, rev=.35); prev_note = m
    else: prev_note = None
    if pre:
        ts = t0 + 8 * S16; k = 0
        while ts < T_DROP - .32:
            add("drums", clap() * .55, ts, .1 + .2 * (ts - t0) / BAR, rev=.2); ts += max(.05, S16 * (2 - 1.4 * (ts - t0) / BAR))
        add("music", riser(BAR * 1.2), T_DROP - BAR * 1.2 - .3, .25, rev=.3)
    if brk and t0 + BAR > T_BRK1 - .01:
        add("music", riser(BAR), T_BRK1 - BAR, .2, rev=.3)
for tc in (T_DROP, T_BRK1): add("drums", impact(), tc, .4, rev=.3)
add("drums", kick(), T_END, .8); add("bass", sub808(57, 1.2), T_END, .75); add("drums", impact(), T_END, .45, rev=.4)

# ---- mix: reverb, sidechain, bus glue, master
def ir(sec_=2.2, seed=0):
    r = np.random.default_rng(seed); t = tt(sec_)
    x = r.standard_normal(len(t)) * np.exp(-t / (sec_ / 6.9) * 1.0); x[:int(.012 * SR)] = 0
    return filt(x, 300, 6000) / np.sqrt(np.sum(x ** 2))
rv = BUS["rev"]
wet = np.stack([fftconvolve(rv[:, 0], ir(2.2, 1))[:N], fftconvolve(rv[:, 1], ir(2.2, 2))[:N]], 1) * .55
t = np.arange(N) / SR
duck = np.ones(N)
for tk in KICKS:
    i = int(tk * SR); n = int(.28 * SR); j = min(N, i + n)
    duck[i:j] = np.minimum(duck[i:j], 1 - .45 * np.exp(-np.arange(j - i) / SR / .09))
duck = np.convolve(duck, np.ones(64) / 64, mode="same")
def comp(x, thr=.35, ratio=3.0, att=.005, rel=.12):
    env_in = np.max(np.abs(x), 1); env = np.zeros(N); a, r_ = np.exp(-1 / (att * SR)), np.exp(-1 / (rel * SR)); e = 0.0
    step = 32
    for i in range(0, N, step):                       # block envelope follower (fast enough)
        v = env_in[i:i + step].max(); c = a if v > e else r_; e = c * e + (1 - c) * v; env[i:i + step] = e
    g = np.where(env > thr, (thr + (env - thr) / ratio) / np.maximum(env, 1e-9), 1)
    return x * g[:, None]
music = (BUS["music"] + wet) * duck[:, None]
drums = BUS["drums"]; bass = filt(BUS["bass"], None, 260) * (.85 + .15 * duck)[:, None]
mix = drums + bass + music
mix = mix / np.max(np.abs(mix)) * .9
mix = comp(mix, .45, 2.5)
mix = filt(mix, 28, None)
mix = mix - .25 * (filt(mix, 2600, 5200) )            # tame harshness in the 3-5 kHz band
mix = np.tanh(mix * 1.15) / np.tanh(1.15)
mix = mix[:int(TOTAL * SR)]
fo = int(.6 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 2
mix *= .9 / np.max(np.abs(mix))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hype_bed.wav")
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("saved", out, "bpm", round(60 / BEAT, 1))
