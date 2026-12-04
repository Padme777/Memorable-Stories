"""Five procedural music beds for #04 (no samples, claim-free), all locked to the video timeline:
beat enters at 3.0 s, tempo-fit so the drop lands on the 1981 turn, strip-down for the opinion line, final hit at voice end.
    python3 stories/04_blackfriday/gen_songs.py [phonk|cinematic|disco|synthwave|boombap ...] -> song_<style>.wav"""
import os, sys, wave, numpy as np
from scipy.signal import fftconvolve
SR = 44100
T_IN, T_BUILD, T_DROP, T_BRK0, T_BRK1, T_END, TOTAL = 2.6, 11.6, 13.42, 43.71, 47.05, 50.85, 51.1   # Bugha: drop on 'sending people back to the lobby', strip-down for 'honestly', final hit at voice end   # Buffett: drop on 'he buys', strip-down for 'honestly'
N = int((TOTAL + 2) * SR)
HERE = os.path.dirname(os.path.abspath(__file__))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
tt = lambda d: np.arange(max(1, int(d * SR))) / SR

def ramp(x, a=.003, r=.015):
    na, nr = min(len(x) // 2, int(a * SR)), min(len(x) // 2, int(r * SR))
    sh = (lambda v: v[:, None]) if x.ndim == 2 else (lambda v: v)
    if na: x[:na] *= sh(np.sin(np.linspace(0, np.pi / 2, na)) ** 2)
    if nr: x[-nr:] *= sh(np.cos(np.linspace(0, np.pi / 2, nr)) ** 2)
    return x
def filt(x, lo=None, hi=None, order=2):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(x.shape[0], 1 / SR) + 1e-9; H = np.ones_like(f)
    if hi: H /= np.sqrt(1 + (f / hi) ** (2 * order))
    if lo: H *= (f / lo) ** order / np.sqrt(1 + (f / lo) ** (2 * order))
    return np.fft.irfft(X * (H[:, None] if x.ndim == 2 else H), x.shape[0], axis=0)
def phase(f, t): return np.cumsum(np.broadcast_to(f, t.shape)) / SR
def saw(f, t, nh=10):
    ph = phase(f, t); return sum(np.sin(2 * np.pi * h * ph) / h * (1 - h / (nh + 1)) for h in range(1, nh + 1)) * .6
def sqr(f, t, nh=9):
    ph = phase(f, t); return sum(np.sin(2 * np.pi * h * ph) / h for h in range(1, nh + 1, 2)) * .7

class Song:
    def __init__(s, bars, seed=1):
        s.BAR = (T_DROP - T_IN) / bars; s.BEAT = s.BAR / 4; s.S16 = s.BEAT / 4
        s.bus = {k: np.zeros((N, 2)) for k in ("drums", "bass", "music", "rev")}; s.kicks = []
        s.rng = np.random.default_rng(seed)
        s.nz = s.rng.standard_normal(int(2 * SR))
    def add(s, bus, x, t0, g=1.0, pan=0.0, rev=0.0):
        i = int(round(t0 * SR))
        if i >= N or g == 0: return
        if i < 0: x = x[-i:]; i = 0
        j = min(N, i + len(x)); v = x[:j - i] * g
        if v.ndim == 1: v = np.stack([v * np.sqrt(1 - pan), v * np.sqrt(1 + pan)], 1)
        s.bus[bus][i:j] += v
        if rev: s.bus["rev"][i:j] += v * rev
    def sec(s, t):
        for name, edge in (("intro", T_IN), ("verse", T_BUILD), ("build", T_DROP), ("drop", T_BRK0), ("break", T_BRK1), ("drop2", T_END)):
            if t < edge: return name
        return "end"
    def bars(s):
        b = 0
        while True:
            t0 = T_IN + b * s.BAR
            if t0 >= T_END - .01: return
            yield b, t0, s.sec(t0 + .01), t0 + s.BAR > T_DROP - .01 and t0 < T_DROP
            b += 1
    # ---- shared instruments
    def kick(s, f_end=46, f_hi=120, dec=.2, click=.25, drive=1.4):
        t = tt(dec * 2.4); f = f_end + f_hi * np.exp(-t / .03)
        x = np.sin(2 * np.pi * phase(f, t)) * np.exp(-t / dec)
        tk = tt(.006); x[:len(tk)] += click * np.sin(2 * np.pi * 1800 * tk) * np.linspace(1, 0, len(tk))
        return ramp(np.tanh(x * drive) / np.tanh(drive), .001, .03)
    def noise_hit(s, d, lo, hi, dec, a=.0005):
        t = tt(d); return ramp(filt(s.nz[:len(t)].copy(), lo, hi) * np.exp(-t / dec), a, .01)
    def hat(s, open_=False, vel=1.0): return s.noise_hit(.3 if open_ else .06, 7500, 15000, .09 if open_ else .013 + .006 * vel) * vel
    def clap(s):
        t = tt(.35); n = s.nz[5000:5000 + len(t)]
        env = sum((t >= o) * np.exp(-np.maximum(0, t - o) / .008) for o in (0, .009, .019)) * .45 + (t >= .026) * np.exp(-np.maximum(0, t - .026) / .12)
        x = filt(n, 1000, 6000) * env; tb = tt(.14); x[:len(tb)] += .35 * np.sin(2 * np.pi * 190 * tb) * np.exp(-tb / .04)
        return ramp(x, .001, .03)
    def snare(s, body=190, dec=.12, tone=.5):
        t = tt(.4); x = filt(s.nz[9000:9000 + len(t)], 700, 7000) * np.exp(-t / dec)
        x += tone * np.sin(2 * np.pi * body * t) * np.exp(-t / .05); return ramp(x, .001, .03)
    def sub(s, m, d, slide_to=None, drive=1.6, octv=-24):
        t = tt(d); f = np.full(len(t), hz(m + octv))
        if slide_to is not None and d > .25:
            k = np.clip((t - (d - .22)) / .16, 0, 1); k = k * k * (3 - 2 * k); f = hz(m + octv) * (hz(slide_to + octv) / hz(m + octv)) ** k
        x = np.tanh(drive * np.sin(2 * np.pi * phase(f, t))) / np.tanh(drive)
        return ramp(x * (.6 + .4 * np.exp(-t / .6)), .003, .03)
    def pad(s, chords_at, lo=120, hi=900, vol_fn=None, det=.003):
        """continuous crossfading saw pad. chords_at: list of (t0, (midi...))"""
        t = np.arange(N) / SR; out = np.zeros((N, 2)); xf = int(.1 * SR)
        for i, (t0, ch) in enumerate(chords_at):
            t1 = chords_at[i + 1][0] if i + 1 < len(chords_at) else TOTAL + 1
            a, b = int(t0 * SR), min(N, int(t1 * SR) + xf)
            if a >= N or t0 >= TOTAL: break
            seg = np.zeros((b - a, 2)); st = t[a:b] - t0
            for m in ch:
                seg[:, 0] += saw(np.full(b - a, hz(m) * (1 + det)), st, 8); seg[:, 1] += saw(np.full(b - a, hz(m) * (1 - det)), st, 8)
            w = np.ones(b - a); n = min(xf, len(w) // 2)
            if i: w[:n] = np.sin(np.linspace(0, np.pi / 2, n)) ** 2
            w[-n:] = np.cos(np.linspace(0, np.pi / 2, n)) ** 2
            out[a:b] += seg * w[:, None]
        out = filt(out, lo, hi)
        if vol_fn is not None: out *= vol_fn(t)[:, None]
        return out
    def riser(s, d):
        t = tt(d); k = t / d; n = s.rng.standard_normal(len(t))
        x = filt(n, 600, 2500) * (1 - k) + filt(n, 2500, 9000) * k + .25 * np.sin(2 * np.pi * phase(200 + 900 * k ** 2, t))
        return ramp(x * k ** 2.2, .05, .02)
    def impact(s):
        t = tt(2.6); x = filt(s.rng.standard_normal(len(t)), 3000, 12000) * np.exp(-t / .8) * .5
        x += np.sin(2 * np.pi * phase(40 + 60 * np.exp(-t / .08), t)) * np.exp(-t / .7); return ramp(x, .001, .3)
    def ir(s, sec_=2.2, seed=0):
        r = np.random.default_rng(seed); t = tt(sec_); x = r.standard_normal(len(t)) * np.exp(-t / (sec_ / 6.9)); x[:int(.012 * SR)] = 0
        return filt(x, 300, 6000) / np.sqrt(np.sum(x ** 2))
    def finish(s, name, rev_len=2.2, rev_amt=.55, duck_depth=.4, harsh=.25, fade=.6):
        rv = s.bus["rev"]
        wet = np.stack([fftconvolve(rv[:, 0], s.ir(rev_len, 1))[:N], fftconvolve(rv[:, 1], s.ir(rev_len, 2))[:N]], 1) * rev_amt
        duck = np.ones(N)
        for tk in s.kicks:
            i = int(tk * SR); j = min(N, i + int(.28 * SR))
            duck[i:j] = np.minimum(duck[i:j], 1 - duck_depth * np.exp(-np.arange(j - i) / SR / .09))
        duck = np.convolve(duck, np.ones(64) / 64, mode="same")
        mix = s.bus["drums"] + filt(s.bus["bass"], None, 300) * (.85 + .15 * duck)[:, None] + (s.bus["music"] + wet) * duck[:, None]
        mix /= np.max(np.abs(mix)) + 1e-9; mix *= .9
        env = np.max(np.abs(mix), 1); e = np.zeros(N); a_, r_ = np.exp(-1 / (.005 * SR / 32)), np.exp(-1 / (.12 * SR / 32)); v = 0.0
        for i in range(0, N, 32):
            m = env[i:i + 32].max(); c = a_ if m > v else r_; v = c * v + (1 - c) * m; e[i:i + 32] = v
        thr = .45; g = np.where(e > thr, (thr + (e - thr) / 2.5) / np.maximum(e, 1e-9), 1); mix *= g[:, None]
        mix = filt(mix, 28, None); mix = mix - harsh * filt(mix, 2600, 5200)
        mix = np.tanh(mix * 1.15) / np.tanh(1.15); mix = mix[:int(TOTAL * SR)]
        fo = int(fade * SR); mix[-fo:] *= (np.cos(np.linspace(0, np.pi / 2, fo)) ** 2)[:, None]; mix *= .9 / np.max(np.abs(mix))
        out = os.path.join(HERE, f"song_{name}.wav")
        with wave.open(out, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
        print("saved", out, "bpm", round(60 / s.BEAT, 1))

def chords_timeline(s, prog, intro_chord=None):
    out = [(0.0, intro_chord or prog[0])]
    b = 0
    while T_IN + b * s.BAR < TOTAL + 1: out.append((T_IN + b * s.BAR, prog[b % len(prog)])); b += 1
    return out
def vol_curve(points): return lambda t: np.interp(t, [p[0] for p in points], [p[1] for p in points])
STD_VOL = [(0, 0), (2.4, 1), (T_DROP - .35, 1), (T_DROP - .3, .25), (T_DROP, 1), (T_BRK0, 1), (T_BRK0 + .4, .7), (TOTAL - .2, 1), (TOTAL, 0)]

# ======================================================================================== 1. PHONK
def phonk():
    s = Song(6, 11)                                          # ~133 BPM, double-time hats feel
    PROG = [45, 41, 43, 40]                                   # A F G E roots (A minor)
    RIFF = [(0, 81), (3, 79), (6, 77), (8, 76), (10, 77), (12, 79), (14, 76)]   # cowbell riff per bar (16ths, midi)
    def cowbell(m, d=.28):
        t = tt(d); f = hz(m)
        x = sqr(f, t, 7) * .6 + sqr(f * 1.48, t, 7) * .4
        x = filt(x, 500, 4000) * np.exp(-t / .07); return ramp(np.tanh(2.5 * x), .001, .02)
    def memph_pad(t): return vol_curve(STD_VOL)(t)
    s.bus["music"] += s.pad(chords_timeline(s, [(57, 60, 64), (53, 57, 60), (55, 59, 62), (52, 56, 59)]), 150, 700, memph_pad) * .07
    s.add("bass", s.sub(45, 1.8, drive=3), 0.0, .7)
    for k in range(int(T_IN / (s.BEAT / 2))): s.add("drums", s.hat(vel=.7), k * s.BEAT / 2, .1 * (k / 12) ** 1.5, pan=.2)
    s.add("music", s.riser(1.3), T_IN - 1.35, .2, rev=.3)
    for b, t0, sec, pre in s.bars():
        root = PROG[b % 4]; nxt = PROG[(b + 1) % 4]; full = sec in ("drop", "drop2"); brk = sec == "break"
        kp = [0] if brk else [0, 6 * s.S16, 10 * s.S16] + ([13 * s.S16] if full else [])
        if pre: kp = [0, 6 * s.S16]
        for i, k in enumerate(kp):
            s.add("drums", s.kick(dec=.22, drive=2.2), t0 + k, .75 if not brk else .45); s.kicks.append(t0 + k)
            end = kp[i + 1] if i + 1 < len(kp) else (s.BAR if not pre else 12 * s.S16)
            s.add("bass", s.sub(root, end - k, nxt + 12 * (nxt < 43) if full and i == len(kp) - 1 else None, drive=3.2), t0 + k, .8 if not brk else .5)
        if not brk:
            s.add("drums", s.snare(210, .1, .6), t0 + 4 * s.S16, .4, rev=.2); s.add("drums", s.snare(210, .1, .6), t0 + 12 * s.S16, .4, rev=.2)
            n16 = 16 if sec != "verse" else 8
            for k in range(n16):
                ts = t0 + k * s.BAR / n16
                if pre and ts > T_DROP - .45: continue
                s.add("drums", s.hat(vel=1 if k % 2 == 0 else .6), ts, .12, pan=.25)
            if b % 2 and not pre:
                for k in range(6): s.add("drums", s.hat(vel=.8), t0 + 3 * s.BEAT + k * s.BEAT / 6, .08, pan=-.2)
        # cowbell riff: quiet in verse, loud in drops, off in the break
        if sec in ("verse", "build", "drop", "drop2"):
            g = {"verse": .05, "build": .07, "drop": .13, "drop2": .13}[sec]
            for o, m in RIFF:
                if pre and o > 8: continue
                mm = m + (root - 45) * (sec != "verse") if False else m + {45: 0, 41: -4, 43: -2, 40: -5}[root]
                s.add("music", cowbell(mm), t0 + o * s.S16, g, pan=.15, rev=.25)
        if pre: s.add("music", s.riser(s.BAR * 1.2), T_DROP - s.BAR * 1.2 - .3, .25, rev=.3)
        if brk and t0 + s.BAR > T_BRK1 - .01: s.add("music", s.riser(s.BAR), T_BRK1 - s.BAR, .2, rev=.3)
    for tc in (T_DROP, T_BRK1): s.add("drums", s.impact(), tc, .4, rev=.3)
    s.add("drums", s.kick(drive=2.2), T_END, .8); s.add("bass", s.sub(45, 1.2, drive=3), T_END, .75); s.add("drums", s.impact(), T_END, .45, rev=.4)
    s.finish("phonk", rev_amt=.4, duck_depth=.35)

# ======================================================================================== 2. EPIC CINEMATIC (v2 polished)
def cinematic():
    s = Song(7, 21)                                          # ~106 BPM
    PROG = [(50, 57, 62, 65), (46, 53, 58, 62), (48, 55, 60, 64), (45, 52, 57, 61)]   # Dm Bb C A
    def ens(m, d, att=.02, rel=.08, bright=2600, voices=3, vib=.0035):
        """string ensemble note: detuned voices, delayed vibrato, soft attack"""
        t = tt(d); out = np.zeros((len(t), 2))
        for v in range(voices):
            det = 1 + (v - (voices - 1) / 2) * .004; pv = v * 1.7
            f = hz(m) * det * (1 + vib * np.sin(2 * np.pi * (5.1 + .3 * v) * t + pv) * np.clip((t - .12) / .25, 0, 1))
            x = saw(f, t, 12); pan = (v / max(1, voices - 1) - .5) * .8
            out[:, 0] += x * np.sqrt(1 - pan); out[:, 1] += x * np.sqrt(1 + pan)
        out = filt(out, 180, bright) / voices
        e = np.minimum(1, t / att) * np.minimum(1, (d - t) / rel); return out * e[:, None]
    def choir(ch, d):
        t = tt(d); src = np.zeros((len(t), 2))
        for i, m in enumerate(ch):
            for v, dt in enumerate((-.003, .003)):
                src[:, v] += saw(hz(m) * (1 + dt) * (1 + .003 * np.sin(2 * np.pi * 4.6 * t + i)), t, 14)
        x = .6 * filt(src, 550, 900, 3) + .35 * filt(src, 1000, 1400, 3) + .12 * filt(src, 2300, 2900, 3)   # "ah" formants
        e = np.minimum(1, t / .5) * np.minimum(1, (d - t) / .4); return x * e[:, None]
    def brass(ch, d=.9, swell=.12):
        t = tt(d); x = sum(saw(hz(m) * (1 + .002 * i), t, 14) for i, m in enumerate(ch))
        dark, bright = filt(x, 100, 700), filt(x, 100, 2600)
        e = np.minimum(1, t / swell); k = .35 + .65 * np.exp(-np.maximum(0, t - swell) / .35) * e
        y = (dark * (1 - k) + bright * k) * e * np.minimum(1, (d - t) / .25)
        return np.tanh(1.2 * y)
    def timp(m=38, g=1.0):
        t = tt(1.6); f = hz(m) * (1 + .06 * np.exp(-t / .05))
        x = (np.sin(2 * np.pi * phase(f, t)) + .4 * np.sin(2 * np.pi * phase(f * 1.5, t))) * np.exp(-t / .55)
        x += .25 * filt(s.nz[:len(t)].copy(), 80, 1200) * np.exp(-t / .03); return ramp(np.tanh(1.3 * x * g), .001, .1)
    def taiko(big=1.0):
        t = tt(1.4); f = 48 + 60 * np.exp(-t / .045)
        x = np.sin(2 * np.pi * phase(f, t)) * np.exp(-t / .4) + .3 * filt(s.nz[3000:3000 + len(t)].copy(), 100, 800) * np.exp(-t / .07)
        return ramp(np.tanh(1.5 * x * big), .001, .12)
    def cymbal_swell(d):
        t = tt(d); x = filt(s.rng.standard_normal(len(t)), 4000, 14000) * (t / d) ** 3; return ramp(x, .05, .02)
    def piano(m, d=1.6, vel=.8):
        t = tt(d); f = hz(m)
        x = sum(np.sin(2 * np.pi * f * h * t * (1 + .0004 * h * h)) * np.exp(-t * (1.2 + h * .8)) / h ** 1.2 for h in range(1, 7))
        return ramp(x * vel, .002, .1)
    # low strings bed: sustained root + fifth, swells per bar (continuous, crossfaded)
    lows = s.pad(chords_timeline(s, [(c[0] - 12, c[0], c[1] - 12) for c in PROG]), 60, 700,
                 vol_curve([(0, 0), (1.5, .8), (T_IN, 1), (T_DROP - .35, 1), (T_DROP - .3, .2), (T_DROP, 1.1), (T_BRK0, 1), (T_BRK0 + .4, .6),
                            (T_BRK1, 1.1), (T_END, 1.1), (T_END + .05, 0), (TOTAL, 0)]), det=.003)
    s.bus["bass"] += lows * .16
    # intro: one deep hit, a quiet piano heartbeat, swell into the beat
    s.add("drums", taiko(1.3), 0.0, .6, rev=.5)
    for k, m in enumerate((74, 69, 74, 77)): s.add("music", piano(m, 1.4, .6), .5 + k * .6, .07, pan=.2, rev=.6)
    s.add("music", cymbal_swell(2.0), T_IN - 2.05, .18, rev=.4); s.add("music", s.riser(1.8), T_IN - 1.85, .12, rev=.5)
    for b, t0, sec, pre in s.bars():
        ch = PROG[b % 4]; full = sec in ("drop", "drop2"); brk = sec == "break"
        # ostinato (the engine of the piece): 8ths in the verse, 16ths from the build
        if sec != "intro":
            pat = [0, 12, 7, 12, 0, 12, 7, 15] * 2
            step = s.S16 if sec != "verse" else 2 * s.S16
            for k in range(int(s.BAR / step + .01)):
                ts = t0 + k * step
                if pre and ts > T_DROP - .35: continue
                acc = 1.0 if (k * step / s.S16) % 4 == 0 else .7
                g = {"verse": .07, "build": .085, "drop": .1, "drop2": .1, "break": .045}[sec] * acc
                s.add("music", ens(ch[0] + 12 + pat[k % 16], step * .85, .006, .03, 2400, 3, 0), ts, g, rev=.35)
        # long high strings line in build / drops
        if sec in ("build", "drop", "drop2"):
            top = [ch[3] + 12, ch[2] + 12][b % 2]
            s.add("music", ens(top, s.BAR * 1.02, .25, .25, 3200, 4), t0, .05 if sec == "build" else .07, rev=.55)
        if full: s.add("music", choir(tuple(m + 12 for m in ch[1:]), s.BAR * 1.02), t0, .045, rev=.6)
        if brk: s.add("music", choir(tuple(m + 12 for m in ch[1:]), s.BAR * 1.02), t0, .03, rev=.7)
        # percussion
        if full:
            for k, g in ((0, 1.0), (3, .6), (6, .7), (8, .9), (11, .6), (14, .7)): s.add("drums", taiko(g), t0 + k * s.S16, .45 * g, rev=.35)
            s.add("drums", timp(ch[0] - 12), t0, .35, rev=.4); s.kicks.append(t0)
            if b % 2 == 0: s.add("music", brass(tuple(m + 12 for m in ch[1:]), s.BAR * .95), t0, .06, rev=.45)
        elif sec == "build":
            s.add("drums", taiko(.9), t0, .38, rev=.4); s.add("drums", taiko(.6), t0 + 8 * s.S16, .25, rev=.4); s.kicks.append(t0)
        elif sec == "verse" or brk:
            s.add("drums", timp(ch[0] - 12, .8), t0, .25, rev=.5)
        if pre:   # timpani roll crescendo + cymbal swell into the drop
            n = 18
            for k in range(n):
                ts = t0 + 4 * s.S16 + k * (s.BAR - 4 * s.S16 - .32) / n
                s.add("drums", timp(38, .5 + .5 * k / n), ts, .08 + .22 * k / n, rev=.4)
            s.add("music", cymbal_swell(s.BAR), T_DROP - s.BAR - .3, .25, rev=.4)
        if brk and t0 + s.BAR > T_BRK1 - .01: s.add("music", cymbal_swell(s.BAR * .9), T_BRK1 - s.BAR * .9, .2, rev=.4)
    for tc in (T_DROP, T_BRK1):
        s.add("drums", taiko(1.3), tc, .55, rev=.5); s.add("drums", s.impact(), tc, .3, rev=.5)
        s.add("music", brass((62, 65, 69, 74), 1.6, .05), tc, .08, rev=.5)
    # ---- ending: roll -> one big orchestral D minor chord that rings out over the loop bridge
    n = 16
    for k in range(n): s.add("drums", timp(38, .5 + .5 * k / n), T_END - 1.0 + k * .95 / n, .1 + .2 * k / n, rev=.4)
    s.add("music", cymbal_swell(1.2), T_END - 1.2, .25, rev=.4)
    END_CH = (50, 57, 62, 65, 69, 74)
    s.add("drums", taiko(1.5), T_END, .65, rev=.6); s.add("drums", timp(38, 1.2), T_END, .45, rev=.6)
    s.add("music", brass((62, 65, 69, 74), 2.4, .04), T_END, .1, rev=.7)
    for m in END_CH[2:]: s.add("music", ens(m + 12, 2.4, .03, 1.2, 3000, 3), T_END, .035, rev=.7)
    s.add("music", choir((62, 65, 69, 74), 2.4), T_END, .05, rev=.8)
    s.add("bass", ens(38, 2.4, .02, 1.2, 600, 2) , T_END, .25)
    s.finish("cinematic", rev_len=3.4, rev_amt=.75, duck_depth=.12, harsh=.3, fade=1.1)

# ======================================================================================== 3. DISCO HOUSE
def disco():
    s = Song(12, 31)                                         # ~117 BPM
    PROG = [(57, 60, 64, 67), (50, 53, 57, 60), (55, 59, 62, 65), (52, 55, 59, 62)]   # Am7 Dm7 G7 Em7
    def stab(ch, d=.22):
        t = tt(d); x = sum(np.sin(2 * np.pi * hz(m) * t) + .5 * np.sin(4 * np.pi * hz(m) * t) + .25 * np.sin(6 * np.pi * hz(m) * t) for m in ch)
        return ramp(filt(x, 200, 3000) * np.exp(-t / .1), .002, .03)
    def funk_bass(m, d):
        t = tt(d); f = hz(m - 24); x = saw(f, t, 8); cut = 300 + 1500 * np.exp(-t / .05)
        x = filt(x, None, 900) * .7 + np.sin(2 * np.pi * f * t) * .6
        return ramp(x * np.exp(-t / .3), .002, .02)
    BASSPAT = [(0, 0), (3, 12), (4, 0), (6, 7), (8, 0), (10, 12), (11, 10), (14, 7)]
    s.bus["music"] += s.pad(chords_timeline(s, [tuple(m + 12 for m in c) for c in PROG]), 200, 1500, vol_curve(STD_VOL)) * .04
    s.add("music", s.riser(1.5), T_IN - 1.55, .2, rev=.3)
    for k in range(8): s.add("drums", s.hat(vel=.6), T_IN - 2 + k * .25, .05 + .01 * k, pan=.2)
    for b, t0, sec, pre in s.bars():
        ch = PROG[b % 4]; full = sec in ("drop", "drop2"); brk = sec == "break"
        if not brk:
            for k in range(4):
                if pre and k == 3: continue
                s.add("drums", s.kick(f_end=50, dec=.17, drive=1.6), t0 + k * s.BEAT, .75); s.kicks.append(t0 + k * s.BEAT)
            for k in (1, 3):
                if not (pre and k == 3): s.add("drums", s.clap(), t0 + k * s.BEAT, .38, rev=.3)
            for k in range(4):
                if pre and k == 3: continue
                s.add("drums", s.hat(True, .8), t0 + k * s.BEAT + 2 * s.S16, .09 if sec != "verse" else .06, pan=.25, rev=.1)
            if sec != "verse":
                for k in range(16):
                    if pre and k > 11: continue
                    s.add("drums", s.hat(vel=.6 if k % 2 else .4), t0 + k * s.S16, .05, pan=-.2)
        else:
            s.add("drums", s.kick(f_end=50, dec=.17), t0, .5); s.kicks.append(t0)
        # bass
        if not (pre):
            for o, iv in BASSPAT:
                if brk and o > 0: continue
                s.add("bass", funk_bass(ch[0] + iv, s.S16 * 1.6), t0 + o * s.S16, .55 if not brk else .4)
        # chord stabs on the offbeats (the disco "and")
        if sec != "intro":
            for k in range(4):
                if pre and k == 3: continue
                s.add("music", stab(ch), t0 + k * s.BEAT + 2 * s.S16, (.07 if sec == "verse" else .1) * (.6 if brk else 1), pan=.2 if k % 2 else -.2, rev=.3)
        if full:  # string-like riser line on top
            mel = [76, 74, 72, 74, 76, 79, 76, 74]
            for k, m in enumerate(mel):
                t = tt(s.BEAT / 2 * .95); x = np.stack([saw(hz(m) * 1.004, t), saw(hz(m) * .996, t)], 1); x = filt(x, 300, 3500) * np.minimum(1, t / .02)[:, None]
                s.add("music", ramp(x, .01, .05), t0 + k * s.BEAT / 2, .05, rev=.4)
        if pre: s.add("music", s.riser(s.BAR * 1.2), T_DROP - s.BAR * 1.2 - .3, .25, rev=.3)
        if brk and t0 + s.BAR > T_BRK1 - .01: s.add("music", s.riser(s.BAR), T_BRK1 - s.BAR, .2, rev=.3)
    for tc in (T_DROP, T_BRK1): s.add("drums", s.impact(), tc, .35, rev=.3)
    s.add("drums", s.kick(f_end=50), T_END, .8); s.add("music", stab(PROG[0], .8), T_END, .15, rev=.5); s.add("drums", s.impact(), T_END, .4, rev=.4)
    s.finish("disco", rev_amt=.45, duck_depth=.5)

# ======================================================================================== 4. SYNTHWAVE
def synthwave():
    s = Song(10, 41)                                         # ~97 BPM
    PROG = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]   # Am F C G
    def pluck(m, d=.3):
        t = tt(d); x = np.stack([saw(hz(m) * 1.005, t), saw(hz(m) * .995, t)], 1)
        x = filt(x, 200, 2500) * np.exp(-t / .12)[:, None]; return ramp(x, .002, .03)
    def gated_snare():
        t = tt(.32); x = filt(s.nz[12000:12000 + len(t)], 400, 8000) * (t < .26) * (.7 + .3 * np.exp(-t / .1))
        x += .5 * np.sin(2 * np.pi * 180 * t) * np.exp(-t / .06); return ramp(x, .001, .02)
    def lead(m, d):
        t = tt(d); f = hz(m) * (1 + .006 * np.sin(2 * np.pi * 5.5 * t) * np.clip((t - .15) / .2, 0, 1))
        x = np.stack([sqr(f * 1.003, t), sqr(f * .997, t)], 1); x = filt(x, 250, 2200) * np.minimum(1, t / .03)[:, None]
        return ramp(np.tanh(x), .01, .06)
    s.bus["music"] += s.pad(chords_timeline(s, [tuple(m for m in c) for c in PROG]), 150, 1300, vol_curve(STD_VOL), det=.005) * .07
    s.add("music", s.riser(1.6), T_IN - 1.65, .2, rev=.4)
    MEL = [(0, 76, 6), (6, 74, 2), (8, 72, 4), (12, 71, 4), (16, 72, 6), (22, 74, 2), (24, 76, 8)]
    for b, t0, sec, pre in s.bars():
        ch = PROG[b % 4]; full = sec in ("drop", "drop2"); brk = sec == "break"
        # driving 8th bass
        if not brk:
            for k in range(8):
                if pre and k > 5: continue
                t = tt(s.BEAT / 2 * .9); x = saw(hz(ch[0] - 24), t, 6); x = filt(x, None, 600 if sec != "verse" else 400) * np.exp(-t / .2)
                s.add("bass", ramp(x, .002, .02), t0 + k * s.BEAT / 2, .5)
        # arp 16ths
        if sec != "intro":
            seq = [0, 1, 2, 1, 0, 2, 1, 2]
            for k in range(16):
                if pre and k > 11: continue
                m = ch[seq[k % 8]] + 12 + 12 * (k // 8 % 2 if full else 0)
                s.add("music", pluck(m), t0 + k * s.S16, (.045 if sec == "verse" else .06) * (.7 if brk else 1), pan=-.35 if k % 2 else .35, rev=.4)
        if not brk and sec != "verse":
            for k in (0, 2):
                if not (pre and k == 2): s.add("drums", s.kick(f_end=48, dec=.2), t0 + k * s.BEAT, .7); s.kicks.append(t0 + k * s.BEAT)
            for k in (1, 3):
                if not (pre and k == 3): s.add("drums", gated_snare(), t0 + k * s.BEAT, .4, rev=.6)
            for k in range(8):
                if not (pre and k > 5): s.add("drums", s.hat(vel=.7), t0 + k * s.BEAT / 2, .07, pan=.2)
        elif sec == "verse":
            s.add("drums", s.kick(f_end=48, dec=.2), t0, .55); s.kicks.append(t0)
        if full:
            ph = int(round((t0 - (T_DROP if sec == "drop" else T_BRK1)) / s.BAR)) % 2
            for o, m, ln in MEL:
                if ph * 16 <= o < ph * 16 + 16: s.add("music", lead(m, ln * s.S16 * .97), t0 + (o - ph * 16) * s.S16, .09, rev=.5)
        if pre: s.add("music", s.riser(s.BAR), T_DROP - s.BAR - .3, .25, rev=.4)
        if brk and t0 + s.BAR > T_BRK1 - .01: s.add("music", s.riser(s.BAR), T_BRK1 - s.BAR, .2, rev=.4)
    for tc in (T_DROP, T_BRK1): s.add("drums", s.impact(), tc, .35, rev=.4)
    s.add("drums", s.kick(f_end=48), T_END, .8); s.add("drums", gated_snare(), T_END, .4, rev=.8); s.add("drums", s.impact(), T_END, .4, rev=.5)
    s.finish("synthwave", rev_len=2.8, rev_amt=.65, duck_depth=.3)

# ======================================================================================== 5. BOOM BAP
def boombap():
    s = Song(9, 51)                                          # ~88 BPM
    PROG = [(57, 60, 64, 67), (53, 57, 60, 64), (50, 53, 57, 60), (52, 56, 59, 62)]   # Am7 Fmaj7 Dm7 E7
    def piano(m, d=1.4, vel=1.0):
        t = tt(d); f = hz(m)
        x = sum(np.sin(2 * np.pi * f * h * t * (1 + .0004 * h * h)) * np.exp(-t * (1.6 + h * .9)) / h ** 1.1 for h in range(1, 8))
        x[:200] += s.nz[:200] * .05; return ramp(x * vel, .002, .1)
    def dusty_kick(): return filt(s.kick(f_end=52, f_hi=90, dec=.18, click=.1, drive=1.8), None, 3000)
    def dusty_snare(): return filt(s.snare(200, .14, .45), 200, 6000)
    MOTIF = [(0, 0), (3, 2), (6, 1), (8, 3), (11, 2), (14, 1)]          # chord-tone indices per bar, 16ths
    s.add("music", s.riser(1.2), T_IN - 1.25, .12, rev=.3)
    for k, m in enumerate((76, 72, 69, 64)): s.add("music", piano(m, 1.2, .7), .4 + k * .5, .1, rev=.5)
    for b, t0, sec, pre in s.bars():
        ch = PROG[b % 4]; full = sec in ("drop", "drop2"); brk = sec == "break"
        for o, i in MOTIF:
            if pre and o > 8: continue
            s.add("music", piano(ch[i] + 12, 1.0, .9 if o == 0 else .7), t0 + o * s.S16 + s.rng.uniform(0, .006), (.11 if full else .09) * (.8 if brk else 1), pan=-.15, rev=.35)
        s.add("music", sum(piano(m, s.BAR, .5) for m in ch), t0, .05 if not brk else .07, pan=.2, rev=.4)
        sw = s.S16 * .18
        if not brk:
            kp = [0, 7 * s.S16 + sw, 10 * s.S16] if sec != "verse" else [0, 10 * s.S16]
            for k in kp:
                if pre and k > 8 * s.S16: continue
                s.add("drums", dusty_kick(), t0 + k, .8); s.kicks.append(t0 + k)
            for k in (4, 12):
                if not (pre and k == 12): s.add("drums", dusty_snare(), t0 + k * s.S16 + .01, .5, rev=.2)
            for k in range(8):
                if pre and k > 5: continue
                s.add("drums", s.hat(vel=.8 if k % 2 == 0 else .5), t0 + k * 2 * s.S16 + (sw if k % 2 else 0), .1, pan=.25)
            s.add("bass", s.sub(ch[0], s.BAR * .95, drive=1.3, octv=-24), t0, .45)
        else:
            s.add("bass", s.sub(ch[0], s.BAR * .95, drive=1.1), t0, .3)
        if full:  # vinyl scratch-ish accent
            t = tt(.18); x = filt(s.nz[20000:20000 + len(t)], 800, 4000) * np.sin(np.pi * t / .18) * (1 + np.sin(2 * np.pi * 18 * t))
            s.add("music", ramp(x, .005, .02), t0 + 15 * s.S16, .05)
        if pre: s.add("music", s.riser(s.BAR), T_DROP - s.BAR - .3, .15, rev=.3)
    crack = np.zeros(N); idx = s.rng.integers(0, N, int(TOTAL * 10)); crack[idx] = s.rng.uniform(.05, .3, len(idx)); crack = filt(crack, 1000, 7000)
    s.bus["music"] += np.stack([crack, crack], 1) * .5 + np.stack([filt(s.rng.standard_normal(N), 2000, 6000)] * 2, 1) * .004
    for tc in (T_DROP, T_BRK1): s.add("drums", s.impact(), tc, .25, rev=.3)
    s.add("drums", dusty_kick(), T_END, .8); s.add("music", sum(piano(m, 2.0) for m in (57, 64, 69, 72)), T_END, .1, rev=.6)
    s.finish("boombap", rev_len=1.6, rev_amt=.4, duck_depth=.25, harsh=.15)

STYLES = dict(phonk=phonk, cinematic=cinematic, disco=disco, synthwave=synthwave, boombap=boombap)
if __name__ == "__main__":
    for n in (sys.argv[1:] or list(STYLES)): STYLES[n]()
