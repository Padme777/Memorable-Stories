"""SFX + music + voice mix for one cut.
    MS_STORY=stories/<name> CUT=yt python3 engine/audio.py

Music modes (env):
    (default)                 procedural bed driven by story.MUSIC (no licensing issues)
    SONG=path.mp3             your licensed track, shaped around the story marks (build -> drop -> break -> swell)
    SONG=... FLAT=1           your track at one steady level (MUSIC_LEVEL, default 0.11)
    NO_MUSIC=1                voice + SFX only
Other env: SONG_START (s), MUSIC_GAIN, VOICE_GAIN.

story.MUSIC (all optional):
    dict(bpm=96, chords="Am F C G", build="station", drop=("bigmap", "y1964"),
         brk=("namecard", "lesson"), hats="road")
  A mark is a scene name (its start), (scene, event) or seconds.
story.sfx(A) places sound effects - see stories/_template/story.py.
"""
import os, sys, wave, subprocess, math
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import numpy as np
import render as R
from sfx import *
import sfx as FX

CUT = R.CUT; T = R.T; END = T.END
TOTAL = R.TOTAL_SCENES + END
N = int(TOTAL * SR) + SR
SC = {s[0]: s[1] for s in R.scenes}
EV = R.EVENTS
ST = R.ST
SPEECH = T.speech() if R.Y.MODE == "voice" else []

def at(scene, key=None):
    return SC[scene] + (EV[scene][key] if key else 0.0)

def mark(m, default):
    if m is None: return default
    if isinstance(m, (int, float)): return float(m)
    if isinstance(m, str): return SC[m]
    return at(*m)

def limit_after(t):
    """SFX are trimmed so they never sit on top of the next spoken word."""
    for a0, e0 in SPEECH:
        if a0 - 0.02 <= t < e0: return t + 0.45
        if a0 >= t + 0.05: return a0 - 0.03
    return TOTAL

sfx_track = np.zeros(N)
def place(snd, t, g, align=0.0, fit=True):
    s0 = max(0.0, t - align); snd = snd.copy()
    if fit:
        e = limit_after(t)
        n = int(max(0.08, e - s0) * SR)
        if n < len(snd):
            snd = snd[:n]; f = min(int(0.08 * SR), n // 2); snd[-f:] *= np.linspace(1, 0, f) ** 2
    i = int(s0 * SR); j = min(N, i + len(snd))
    if j > i: sfx_track[i:j] += snd[:j - i] * g

class _A:      # what story.sfx(A) receives
    pass
A = _A()
A.place, A.at, A.SC, A.EV, A.T, A.R, A.FX, A.TOTAL = place, at, SC, EV, T, R, FX, TOTAL
A.scene_len = lambda name: [e - s for n, s, e in R.scenes if n == name][0]
A.whoosh_into = lambda names, g=0.20: [place(WH, SC[n], g, align=len(WH) / SR, fit=False) for n in names]
if hasattr(ST, "sfx"): ST.sfx(A)
else:   # sensible default: a whoosh into every cut
    A.whoosh_into([n for n, _, _ in R.scenes[1:]])

# ---------------- voice + ducking ----------------
def load_wav(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)
vpath = f"{R.OUT}/voice.wav"
voice = load_wav(vpath) if os.path.exists(vpath) else np.zeros(1)
if np.max(np.abs(voice)) > 1e-4: voice = norm(voice, 0.89)
vo = np.zeros(N); vo[:min(N, len(voice))] = voice[:N]
venv = np.abs(vo); k = int(0.12 * SR)
venv = np.convolve(venv, np.ones(k) / k, mode="same"); venv = np.minimum(1, venv / 0.05)
venv = np.convolve(venv, np.ones(k) / k, mode="same")
sfx_track *= (1 - 0.4 * venv)

MU = getattr(ST, "MUSIC", {})
T_LAST = T.voice_end()
T_DROP = mark(MU.get("drop"), TOTAL * 0.62)
_brk = MU.get("brk")
T_BRK0, T_BRK1 = (mark(_brk[0], T_LAST), mark(_brk[1], T_LAST)) if _brk else (T_LAST, T_LAST)
T_BUILD = mark(MU.get("build"), TOTAL * 0.2)
T_HATS = mark(MU.get("hats"), TOTAL * 0.4)

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
def chord(name):
    minor = name.endswith("m"); r = NOTE[name.rstrip("m")]
    root = 57 + ((r - 9) % 12) - (12 if (r - 9) % 12 > 6 else 0)
    return (root, root + (3 if minor else 4), root + 7), root - 12

def music():
    rng_m = np.random.default_rng(3)
    bpm = MU.get("bpm", 96); beat = 60 / bpm; bar = 4 * beat
    prog = [chord(c) for c in MU.get("chords", "Am F C G").split()]
    off = T_DROP % bar
    M = np.zeros((N, 2))
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    def add(sig, t0, g, pan=0.0):
        i = int(t0 * SR)
        if i >= N or i + len(sig) <= 0: return
        if i < 0: sig = sig[-i:]; i = 0
        j = min(N, i + len(sig)); s = sig[:j - i] * g
        M[i:j, 0] += s * (1 - pan); M[i:j, 1] += s * (1 + pan)
    def inten(t):
        if t < T_BUILD: return 0.45
        if t < T_HATS: return 0.6
        if t < T_DROP: return 0.7 + 0.25 * (t - T_HATS) / max(1, T_DROP - T_HATS)
        if T_BRK0 <= t < T_BRK1: return 0.55
        if t < T_LAST: return 0.85
        return 1.0
    in_brk = lambda t: T_BRK0 <= t < T_BRK1
    for b in range(-1, int(TOTAL / bar) + 3):
        t0 = off + (b - 1) * bar
        if t0 > TOTAL: break
        ch, root = prog[b % len(prog)]; I = inten(max(0, t0 + 0.1))
        swell = t0 >= T_LAST - bar * 0.5
        d = bar + 0.6; t = tt(d)
        e = np.minimum(1, t / 0.5) * np.minimum(1, (d - t) / 0.6)
        bright = 3 + 5 * I; pad = np.zeros(len(t))
        for m in ch + (ch[0] + 12,):
            for det in (-0.004, 0.004):
                f = hz(m) * (1 + det)
                pad += sum(np.sin(2 * np.pi * f * h * t + det * 100) / h * math.exp(-h / bright) for h in range(1, 8))
        add(norm(pad * e) * (0.5 + 0.5 * I), t0, 0.16 * (1.25 if swell else 1))
        if t0 + bar > T_BUILD and not in_brk(t0):
            for k in range(8):
                ts = t0 + k * beat / 2
                if T_DROP - 0.25 <= ts < T_DROP: continue
                m = (ch + (ch[0] + 12,))[k % 4] + 12
                tp = tt(0.35); x = (np.sin(2 * np.pi * hz(m) * tp) + 0.3 * np.sin(4 * np.pi * hz(m) * tp)) * env_exp(len(tp), 0.12)
                add(x, ts, 0.05 * (0.6 + 0.6 * I), pan=0.3 if k % 2 else -0.3)
        if T_HATS <= t0 + bar and not in_brk(t0) and t0 < T_LAST + bar:
            n16 = 16 if t0 >= T_DROP - 0.1 else 8
            for k in range(n16):
                ts = t0 + k * bar / n16
                if T_DROP - 0.25 <= ts < T_DROP or ts < T_HATS: continue
                x = hp(rng_m.standard_normal(int(.04 * SR)), 7000) * env_exp(int(.04 * SR), 0.008)
                add(x, ts, 0.035 * (1.3 if k % 2 == 0 else .8))
        if (T_DROP - 0.1 <= t0 < T_BRK0) or (t0 >= T_LAST - 0.1):
            for k in range(4):
                tp = tt(0.4); f = 45 + 80 * np.exp(-tp / 0.03)
                add(np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(len(tp), 0.12), t0 + k * beat, 0.30)
            for k in range(8):
                ts = t0 + k * beat / 2; tp = tt(beat / 2)
                f = hz(root - 12 + (12 if k % 2 else 0))
                x = (np.sin(2 * np.pi * f * tp) + 0.25 * np.sin(6 * np.pi * f * tp)) * np.minimum(1, (beat / 2 - tp) / 0.03) * np.minimum(1, tp / 0.005)
                add(x, ts, 0.16)
    add(riser(1.6), T_DROP - 0.25 - 1.6, 0.10)
    add(hp(rng_m.standard_normal(int(1.6 * SR)), 4000) * env_exp(int(1.6 * SR), 0.45), T_DROP, 0.05)
    fo = int(1.2 * SR); M[N - SR - fo:N - SR] *= np.linspace(1, 0, fo)[:, None]; M[N - SR:] = 0
    M *= (1 - 0.45 * venv)[:, None]
    return M

def _song(path, start):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(TOTAL + 1), "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
    S_ = np.zeros((N, 2)); S_[:min(N, len(x))] = x[:N]
    S_ /= np.sqrt(np.mean(S_[:int(TOTAL * SR)] ** 2)) + 1e-9
    return S_

def song_shaped(path, start):
    S_ = _song(path, start); t = np.arange(N) / SR
    lpd = np.stack([lp(S_[:, 0], 700, 4), lp(S_[:, 1], 700, 4)], 1)
    k = np.clip((t - (T_DROP - 3.0)) / 3.0, 0, 1) * 0.25
    k = np.where(t >= T_DROP, 1.0, k); k = np.convolve(k, np.ones(400) / 400, mode="same")
    S_ = lpd * (1 - k)[:, None] + S_ * k[:, None]
    g = np.interp(t, [0, T_DROP - 0.3], [0.040, 0.060])
    g = np.where((t >= T_DROP - 0.3) & (t < T_DROP), 0.012, g)
    g = np.where((t >= T_DROP) & (t < T_BRK0), 0.072, g)
    g = np.where((t >= T_BRK0) & (t < T_BRK1), 0.045, g)
    g = np.where((t >= T_BRK1) & (t < T_LAST), 0.055, g)
    g = np.where(t >= T_LAST, np.interp(t, [T_LAST, T_LAST + 0.8], [0.055, 0.12]), g)
    g = np.convolve(g, np.ones(2000) / 2000, mode="same")
    fo = int(1.4 * SR); e = int(TOTAL * SR); g[e - fo:e] *= np.linspace(1, 0, fo); g[e:] = 0
    return S_ * (g * (1 - 0.55 * venv))[:, None]

def song_flat(path, start, level):
    S_ = _song(path, start)
    low = np.stack([lp(S_[:, 0], 200, 4), lp(S_[:, 1], 200, 4)], 1); high = S_ - low
    out = (low + high * (1 - 0.35 * venv)[:, None]) * level
    fo = int(0.3 * SR); e = int(TOTAL * SR); out[e - fo:e] *= np.linspace(1, 0.4, fo)[:, None]; out[e:] = 0
    fi = int(0.02 * SR); out[:fi] *= np.linspace(0.4, 1, fi)[:, None]
    return out

def write(path, x):
    x = x[:int(TOTAL * SR)]
    pk = np.max(np.abs(x))
    if pk > 0.98: x = x * 0.98 / pk
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    VG = float(os.environ.get("VOICE_GAIN", 1))
    st = np.stack([vo, vo], 1) * VG + np.stack([sfx_track, sfx_track], 1) * 0.9
    song = os.environ.get("SONG") or getattr(ST, "SONG", None)
    if os.environ.get("NO_MUSIC"): mu = np.zeros_like(st)
    elif song and os.environ.get("FLAT"): mu = song_flat(song, float(os.environ.get("SONG_START", 60)), float(os.environ.get("MUSIC_LEVEL", 0.11)))
    elif song: mu = song_shaped(song, float(os.environ.get("SONG_START", 60))) * float(os.environ.get("MUSIC_GAIN", 1))
    else: mu = music() * float(os.environ.get("MUSIC_GAIN", 1))
    write(f"{R.OUT}/mix.wav", st + mu)
    print("audio ok", CUT, round(TOTAL, 2))
