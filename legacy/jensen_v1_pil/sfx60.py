import subprocess, wave, numpy as np
import v60sync as T

SR = 44100
LIB = "/mnt/user-data/uploads/sound effects for claude/"
TOTAL = T.TOTAL
track = np.zeros((int(TOTAL * SR) + SR * 6, 2))

def load(rel, start=0.0, dur=None, fade=0.3):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", LIB + rel, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
    x = x[int(start * SR):]
    if dur:
        x = x[:int(dur * SR)].copy()
        n = int(fade * SR)
        if n and len(x) > n:
            x[-n:] *= np.linspace(1, 0, n)[:, None]
    return x / (np.max(np.abs(x)) + 1e-9)

# speech intervals in output time
SPEECH = []
for k, (s0, e0) in enumerate(T.segs):
    a0 = T.ost[k] / T.SP
    SPEECH.append((a0, a0 + (e0 - s0) / T.SP))

def limit_after(t):
    """end time allowed for a sound that starts sounding at t: just before the next phrase."""
    for a0, e0 in SPEECH:
        if a0 <= t < e0:            # hit lands while he is talking: keep it short
            return t + 0.45
        if a0 >= t + 0.05:
            return a0 - 0.03
    return TOTAL


def seg_end_after(t):
    """output time where the phrase that is playing at time t ends"""
    for a0, e0 in SPEECH:
        if a0 - 0.05 <= t < e0:
            return e0
    return t

def place(snd, at, gain, align=0.0, fit=True):
    start = max(0.0, at - align)
    snd = snd.copy()
    if fit:
        end = limit_after(max(start, at - 0.02))
        n = int(max(0.08, end - start) * SR)
        if n < len(snd):
            snd = snd[:n]
            f = min(int(0.12 * SR), n // 2)
            snd[-f:] *= np.linspace(1, 0, f)[:, None] ** 2
    i = int(start * SR)
    j = min(len(track), i + len(snd))
    track[i:j] += snd[:j - i] * gain

WH = load("Cinematic Sound Design - Ultra Transitions & Impacts/Woosh Sweep Slide Infographics Basic.wav")
WH_BIG = load("Cinematic Sound Design - Colossal Impacts/Woosh Debris.wav", dur=1.6)
SWEEP = load("Cinematic Sound Design - Colossal Impacts/Impact Cut Sweep.wav", dur=2.6)
BOOM_T = load("Federico Soler - Effective Trailer Booms Vol. 2/EffectiveTrailer_Booms_Vol2_011.wav", dur=3.2, fade=1.2)
BOOM_U = load("Federico Soler - Effective Trailer Booms Vol. 2/EffectiveTrailer_Booms_Vol2_075.wav", dur=4.5, fade=1.8)
BOOM_C = load("Federico Soler - Effective Trailer Booms Vol. 2/EffectiveTrailer_Booms_Vol2_214.wav", dur=5.0, fade=2.0)
BOOM_S = load("Federico Soler - Effective Trailer Booms Vol. 2/EffectiveTrailer_Booms_Vol2_075.wav", dur=1.6, fade=0.8)
GLITCH = load("The Noisery - Rich Glitch/UIGlitch_Designed_Glitch_Corrupted_Data Error_The Noisery_Rich Glitch_06.wav", 1.2, 1.4, 0.3)
GLITCH_S = load("The Noisery - Rich Glitch/UIGlitch_Designed_Glitch_Corrupted_Data Error_The Noisery_Rich Glitch_06.wav", 1.6, 0.35, 0.1)
POP = load("Cinematic Sound Design - Interface & Infographics/Interface Pop High Short.wav")
SNAP = load("Cinematic Sound Design - Interface & Infographics/Interface Accept Glassy Snap.wav")
DENY = load("Cinematic Sound Design - System & UI Feedback Elements/Interface Deny Low Fat Dark.wav")
SHARDS = load("Epic Stock Media - Elemental Mutation Whooshes and Impacts/GLASMvmt_Whoosh Glass Crystal Fragments Sharp Shards Dry 05_ESM_EMWI.wav", 1.42, 1.0, 0.4)
ELEC = load("Epic Stock Media - Elemental Mutation Whooshes and Impacts/ELECMisc_Impact Electric Tonal Deep Movement Motion Hiss Glitch 01_ESM_EMWI.wav", dur=2.5, fade=1.0)
CLOCK = load("344 Audio - Antique Clocks/CLOCKTick_Crooked Antique Clock_344 Audio_Antique Clocks.wav", 3.98, 0.16, 0.05)
COIN = load("Cinematic Sound Design - Hybrid Game & UI Elements/Foley Coin Flip Single Fast.wav")
DOWNER = load("344 Audio - Bass Drops & Downers Vol. 3/DSGNBass_Tone Downer (Reverb)_344 Audio_Bass Drops and Downers Vol 3.wav", dur=3.0, fade=1.2)
TYPE = load("344 Audio - Antique Typewriter/COMType_Typewriter Space Key, Typewriter 05_344 Audio_Antiques - Typewriter.wav")
CHORD = load("Cinematic Sound Design - Ultra Transitions & Impacts/Impact Hit Rapid Chord Reverb.wav", dur=3.0, fade=1.2)

SC = {n: T.SCN[n][1] for n in T.SCN}
EV = T.EV

for n in ["s09", "crazy", "inv"]:
    place(WH, SC[n], 0.30, align=len(WH) / SR, fit=False)  # whoosh leads into the cut
for n in ["les"]:
    place(WH_BIG[:int(0.75 * SR)] * np.linspace(0.3, 1, int(0.75 * SR))[:, None], SC[n], 0.30, align=0.75, fit=False)
place(BOOM_S, SC["sch"] + EV["school"], 0.52, align=0.26) # reform school reveal
place(GLITCH, SC["lag"] + EV["lag_lag"], 0.22)            # LAG
place(POP, SC["idea"] + 0.05, 0.35, align=0.02)           # lightbulb
place(SNAP, SC["idea"] + EV["idea_chip"], 0.35)           # chip makes it smooth
place(SHARDS, SC["flop"] + T.S.P["s10_crack"], 0.45, align=0.07)  # break lands on the crack
t = SC["flop"] + T.S.P["s10_a"] + 0.25
while t < SC["bet"] - 0.1:                                # countdown ticks
    place(CLOCK, t, 0.45); t += 0.125
place(COIN, SC["mil"] + 0.15, 0.30)
for k in range(9):                                        # counter ticks
    place(TYPE, SC["mil"] + 0.25 + k * 0.14, 0.22, align=0.02)
place(SNAP, SC["mil"] + 1.5, 0.40)                        # 1,000,000
place(DENY, SC["inv"] + 0.75, 0.45, align=0.03)           # "YOU'RE BURNING CASH."
place(SWEEP, SC["res"] + EV["res_crush"], 0.40, align=1.06)
place(BOOM_C, seg_end_after(SC["res"] + EV["res_crush"] + 0.5) + 0.02, 0.6, align=0.26)  # boom after "everything"
place(ELEC, SC["rev"] + EV["rev_chip"], 0.35, align=0.03)
place(POP, SC["stk"] + EV["crown"], 0.30, align=0.02)
place(DOWNER, SC["les"] + EV["les_freeze"], 0.32, align=0.18)      # doubters freeze
for i in range(4):                                        # lesson lines type in
    place(TYPE, SC["les"] + EV["les_text"] + i * 0.28, 0.30, align=0.02)
tu = seg_end_after(SC["les"] + EV["les_until"] + 0.1) + 0.02

TOTAL = TOTAL + 1.6

ARP = load("Cinematic Sound Design - System & UI Feedback Elements/Interface Arp Reveal Down Long.wav")
place(ARP, SC["ti"] + 0.33, 0.30, align=0.0)          # techy reveal on the name flash
place(SNAP, SC["ti"] + 0.47, 0.30)                    # "FOUNDER OF NVIDIA" slides in
track = track[:int(TOTAL * SR)]
pk = np.max(np.abs(track))
if pk > 0.95: track *= 0.95 / pk
with wave.open("sfx60.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((track * 32767).astype(np.int16).tobytes())
print("ok", round(pk, 2))
