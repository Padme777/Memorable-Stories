"""#04 "Four Black Fridays" - one-off topical test for Black Friday (27 Nov 2026).
Countdown structure: the same name was stamped on four different days in history.
World: CMYK newsprint (halftone dots, ink outlines, process-cyan accent). Signature metaphor:
one heavy black rubber stamp "BLACK FRIDAY" that slams down in every era.
Voice: ElevenLabs v4 "Adam - Distinct, Deep and Engaging" (AI voice -> TikTok AI label).

Facts (sources): 1869 gold crash, Gould & Fisk (History.com, PolitiFact/AP); 1951 Factory Management
and Maintenance sick-day use (Snopes, ADS-L / Bonnie Taylor-Blake); Philadelphia police 1950s-61, crowds
before the Army-Navy game, extra-long shifts, shoplifters (History.com, Britannica, Snopes); "Big Friday"
rename attempt (History.com, Britannica, CNN); "in the black" explanation not found before 1981 (Snopes).
"""

VO = "vo.mp3"
TITLE_SEG = None
MIN_SCENE = 1.4                # short punchy hook scenes
TR_LEN = 0.30

THEME = dict(
    base="chalk_teal",
    acc=(0, 172, 236), acc_l=(150, 226, 252), acc_d=(0, 86, 128),      # process cyan = win / the "happy" meaning
    ink=(246, 240, 226), bg=(236, 228, 210), bg_style="newsprint",
    floor=((210, 200, 180), (170, 160, 140)), grey=((200, 192, 176), (140, 132, 118)),
    light=(255, 248, 232), cap_style="ink", cap_y=800,
    camera="handheld", transition="slide", vignette=120,
    pain_words=["CRASHED", "CRASHES", "VANISH", "“SICK”", "JAMMED", "SHOPLIFTERS", "NOBODY", "DIED", "INSULT", "CURSE"],
    stamp_words=["BLACK FRIDAY", "BLACK", "FRIDAY"])

META = dict(
    id="04_blackfriday", person="Black Friday (the name itself)",
    structure="countdown of four Black Fridays (1869 crash, 1951 sick day, 1961 Philly cops, 1981 'in the black'), the one you know revealed last",
    world="CMYK newsprint: halftone dots, ink outlines, misregistered print, four era palettes",
    character="halftone print caricatures, one per era (financier, factory worker, traffic cop, ad man)",
    camera="newsreel handheld sway + punch-in on every stamp hit",
    metaphor="one heavy black rubber stamp BLACK FRIDAY slams down in every era, numbered 1-4",
    transitions="newspaper page slides up (vertical push)",
    text_style="ink-slab captions: white type stamped on black ink blocks, stamp words inverted, cyan win / red pain",
    ending="the stamped page is crumpled into a bin, fished out and paint-rolled into a neon sale sign -> shopping cart -> final unnumbered stamp slam on CURSE -> loop",
    length="~44s")

VO_SCRIPT = [
    "Black Friday crashed Wall Street. Now it's selling you a TV.",
    "Eighteen sixty-nine. Two ruthless financiers try to corner America's gold.",
    "Gold crashes. Fortunes vanish. Wall Street calls it Black Friday.",
    "Nineteen fifty-one. Half the factory calls in \"sick\" after Thanksgiving.",
    "Their bosses call that Black Friday too.",
    "Nineteen sixty-one, Philadelphia. Streets jammed. Shoplifters everywhere. Cops on extra-long shifts.",
    "And the cops' name for that day? Black Friday.",
    "Stores try \"Big Friday.\" Nobody buys it.",
    "Then, in nineteen eighty-one, a new story appears: stores go \"into the black.\"",
    "That's the version you were told. And it came last.",
    "Honestly? This name should've died. Marketing turned an insult into a holiday.",
    "So today, while you shop... remember: this name started as a curse.",
]

# 28 speech segments (sync.py) mapped phrase by phrase
CAPS = [
    ((0, 0), ["*BLACK FRIDAY*{4}|*CRASHED*{2} WALL STREET."]),
    ((1, 1), ["NOW IT'S SELLING|YOU A *TV.*{2}"]),
    ((2, 2), ["*1869.*{5}"]),
    ((3, 3), ["2 RUTHLESS FINANCIERS|TRY TO CORNER", "AMERICA'S *GOLD.*"]),
    ((4, 4), ["GOLD *CRASHES.*|FORTUNES *VANISH.*"]),
    ((5, 5), ["WALL STREET CALLS IT|*BLACK FRIDAY.*{4}"]),
    ((6, 6), ["*1951.*{5}"]),
    ((7, 7), ["HALF THE FACTORY|CALLS IN *“SICK”*", "AFTER|THANKSGIVING."]),
    ((8, 8), ["THEIR BOSSES CALL THAT|*BLACK FRIDAY* TOO."]),
    ((9, 9), ["*1961,*{5}|PHILADELPHIA."]),
    ((10, 10), ["STREETS *JAMMED.*", "*SHOPLIFTERS*|EVERYWHERE.", "COPS ON|*EXTRA-LONG*{4} SHIFTS."]),
    ((11, 11), ["AND THE COPS' NAME|FOR THAT DAY?"]),
    ((12, 12), ["*BLACK FRIDAY.*{4}"]),
    ((13, 13), ["STORES TRY|*“BIG FRIDAY.”*{3}"]),
    ((14, 14), ["*NOBODY*{3} BUYS IT."]),
    ((15, 16), ["THEN, IN *1981,*{5}|A NEW STORY APPEARS:"]),
    ((17, 18), ["STORES GO|*“INTO THE BLACK.”*{4}"]),
    ((19, 19), ["THAT'S THE VERSION|*YOU* WERE TOLD."]),
    ((20, 20), ["AND IT CAME|*LAST.*{2}"]),
    ((21, 22), ["HONESTLY? THIS NAME|SHOULD'VE *DIED.*"]),
    ((23, 23), ["MARKETING TURNED|AN *INSULT* INTO", "A *HOLIDAY.*{3}"]),
    ((24, 25), ["SO TODAY,|WHILE YOU *SHOP...*"]),
    ((26, 27), ["REMEMBER: THIS NAME|STARTED AS A *CURSE.*{2}"]),
]

PLAN = [("vortex", 0), ("e1869", 2), ("crash", 4), ("stamp1", 5), ("e1951", 6), ("stamp2", 8),
        ("y1961", 9), ("jam", 10), ("stamp3", 11), ("bigfri", 13), ("y1981", 15), ("ledger", 17),
        ("told", 19), ("rebrand", 21), ("shop", 24)]

def EVR(wt, S):
    def w(word, seg):
        try: return wt(word, seg)
        except KeyError: return S[seg][0]
    return {
        "e1869": dict(corner=S[3][0], gold=w("GOLD.", 3)),
        "crash": dict(vanish=w("FORTUNES", 4)),
        "stamp1": dict(slam=w("BLACK FRIDAY.", 5)),
        "e1951": dict(sick=S[7][0], thx=w("AFTER", 7)),
        "stamp2": dict(slam=w("BLACK FRIDAY", 8)),
        "jam": dict(shop=w("SHOPLIFTERS", 10), cops=w("COPS", 10)),
        "stamp3": dict(slam=S[12][0]),
        "bigfri": dict(nobody=S[14][0]),
        "y1981": dict(story=S[16][0]),
        "ledger": dict(black=w("“INTO THE BLACK.”", 17), slam=S[18][0]),
        "told": dict(last=S[20][0]),
        "rebrand": dict(died=w("DIED.", 22), mkt=S[23][0], holiday=w("HOLIDAY.", 23)),
        "shop": dict(shop=S[25][0], rem=S[26][0], curse=w("CURSE.", 27)),
    }

BASE = {}
CAMERA = dict(vortex="static", stamp1="static", stamp2="static", stamp3="static", told="push")
TRANSITION = dict(stamp1="punch", stamp2="punch", stamp3="punch", ledger="punch", told="cut", rebrand="slide")

def sfx(A):
    """Claim-free sound design, all synthesised (layered + light room reverb)."""
    import numpy as np
    F = A.FX; place, at, SC = A.place, A.at, A.SC
    SR = F.SR; rng = np.random.default_rng(42)
    def tt(d): return np.arange(int(d * SR)) / SR
    def env(n, tau): return np.exp(-np.arange(n) / (tau * SR))
    def verb(x, d=0.35, mix=0.2, seed=1):
        ir = np.random.default_rng(seed).standard_normal(int(d * SR)) * env(int(d * SR), d / 5)
        ir = F.lp(ir, 5000); w = np.convolve(x, ir)[:len(x) + int(d * SR)]
        out = np.zeros(len(w)); out[:len(x)] += x
        return F.norm(out + mix * F.norm(w))
    def stampsnd():
        n = int(.55 * SR); x = np.zeros(n)
        b = F.thud(55, .45, .5); x[:len(b)] += b * 1.0
        k = F.bp(rng.standard_normal(int(.06 * SR)), 500, 1800) * env(int(.06 * SR), .012); x[:len(k)] += F.norm(k) * .7
        sl = F.hp(rng.standard_normal(int(.03 * SR)), 2500) * env(int(.03 * SR), .006); x[:len(sl)] += F.norm(sl) * .45
        return verb(x, .3, .16, 2)
    # ---- physically modelled gold coins (modal synthesis): strike transient + inharmonic disc modes,
    #      bounce sequences with shrinking gaps, settle rattle, granular pile slide
    MODES = ((1.0, 1.0, .09), (1.58, .55, .06), (2.33, .4, .045), (3.12, .25, .03), (4.41, .14, .02))
    def coin_hit(f0, amp=1.0, seed=0):
        r = np.random.default_rng(seed); L = int(.35 * SR); x = np.arange(L) / SR
        s_ = np.zeros(L)
        for ratio, a_, tau in MODES:
            f = f0 * ratio * r.uniform(.985, 1.015)
            s_ += a_ * np.sin(2 * np.pi * f * x + r.random() * 6) * np.exp(-x / (tau * r.uniform(.8, 1.3)))
        tr = F.hp(r.standard_normal(int(.004 * SR)), 2500) * np.exp(-np.arange(int(.004 * SR)) / (.0008 * SR))
        s_[:len(tr)] += F.norm(tr) * .6
        thump = F.lp(r.standard_normal(int(.02 * SR)), 600) * np.exp(-np.arange(int(.02 * SR)) / (.004 * SR))
        s_[:len(thump)] += F.norm(thump) * .35                      # the wood desk under the coin
        return s_ * amp
    def coin_drop(out, t0, f0, amp, seed, bounces=4, spin=False):
        r = np.random.default_rng(seed); t = t0; a_ = amp; gap = r.uniform(.09, .15)
        for b_ in range(bounces):
            h = coin_hit(f0 * r.uniform(.97, 1.03), a_, seed * 7 + b_); i = int(t * SR)
            if i < len(out): out[i:i + len(h)] += h[:max(0, len(out) - i)]
            t += gap; gap *= r.uniform(.5, .65); a_ *= r.uniform(.45, .6)
        if spin:                                                   # Euler's-disk rattle: faster and softer
            g = .045
            for k in range(26):
                h = coin_hit(f0 * 1.02, a_ * .5 * (1 - k / 30), seed * 13 + k)[:int(.06 * SR)]; i = int(t * SR)
                if i < len(out): out[i:i + len(h)] += h[:max(0, len(out) - i)]
                t += g; g *= .9
    def pile_slide(d, seed=5):
        r = np.random.default_rng(seed); n = int(d * SR); out = np.zeros(n)
        for _ in range(int(d * 140)):
            h = coin_hit(r.uniform(2400, 4200), r.uniform(.04, .16), int(r.integers(1e6)))[:int(.05 * SR)]
            i = int(r.random() * (n - len(h))); out[i:i + len(h)] += h
        out += F.norm(F.bp(r.standard_normal(n), 2500, 7000)) * .05
        e = np.minimum(1, np.arange(n) / (.05 * SR)) * np.minimum(1, (n - np.arange(n)) / (.25 * SR))
        return out * e
    def avalanche(dur=2.0, seed=3, n=26):
        """tower collapse: slide at the start, a dense burst of drops when the tower hits the desk,
        a few coins rolling toward camera, one last spinner"""
        r = np.random.default_rng(seed); out = np.zeros(int((dur + .8) * SR))
        sl = pile_slide(.55, seed); out[:len(sl)] += sl * .9
        for k in range(n):
            t0 = .45 + r.gamma(2.0, .13)                           # impacts cluster at 0.45-1.0 s (plate frames 14-30)
            coin_drop(out, min(t0, dur - .3), r.uniform(1500, 2600), r.uniform(.35, 1.0), seed * 100 + k, int(r.integers(3, 6)))
        coin_drop(out, 1.45, 1750, .7, seed + 999, 3, spin=True)       # the last coin spins out before the TV
        return verb(F.norm(out), .35, .18, 3)
    def coins(n=16, d=0.9, seed=3):                                # small falls elsewhere (same model)
        r = np.random.default_rng(seed); out = np.zeros(int((d + .8) * SR))
        for k in range(n): coin_drop(out, r.random() * d, r.uniform(1600, 2800), r.uniform(.3, 1), seed * 50 + k, int(r.integers(2, 5)))
        return verb(F.norm(out), .3, .16, 3)
    def whistle(d=0.32):
        x = tt(d); f = 2950 + 160 * np.sign(np.sin(2 * np.pi * 36 * x))
        s_ = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.18 * F.hp(rng.standard_normal(len(x)), 3500)
        e = np.minimum(1, x / 0.015) * np.minimum(1, (d - x) / 0.04)
        one = F.norm(s_ * e); gap = np.zeros(int(.09 * SR))
        return verb(np.concatenate([one * .9, gap, one]), .3, .15, 4)
    def horn(f=330, d=.35):
        x = tt(d); s_ = np.sign(np.sin(2 * np.pi * f * x)) + np.sign(np.sin(2 * np.pi * f * 1.26 * x))
        return F.norm(F.lp(s_, 1800) * np.minimum(1, x / .02) * np.minimum(1, (d - x) / .05))
    def street(d):
        n = int(d * SR); w = np.cumsum(rng.standard_normal(n)); w -= np.convolve(w, np.ones(400) / 400, "same")
        mur = F.bp(rng.standard_normal(n), 250, 1400) * (0.6 + 0.4 * np.sin(2 * np.pi * .7 * tt(d)) ** 2)
        x = F.norm(mur) * .7 + F.norm(F.lp(w, 300)) * .4
        for k in range(5):
            h = horn(rng.uniform(280, 420), rng.uniform(.18, .4)); i = int(rng.uniform(.1, d - .5) * SR)
            x[i:i + len(h)] += h * rng.uniform(.25, .5)
        e = np.minimum(1, tt(d) / .3) * np.minimum(1, (d - tt(d)) / .4)
        return F.norm(x * e)
    def crumple(d=.45):
        return F.norm(F.crackle(d) * .8 + F.hp(rng.standard_normal(int(d * SR)), 1500) * .2 * np.hanning(int(d * SR)))
    def clang():
        x = tt(.9); s_ = sum(np.sin(2 * np.pi * f * x) * a_ * np.exp(-x / tau) for f, a_, tau in ((212, 1, .3), (497, .7, .2), (983, .5, .12), (1641, .3, .08)))
        return verb(F.norm(s_ + F.thud(90, .2, .8)[:len(s_)] if False else s_), .3, .2, 5)
    def squelch(d=.8):
        x = tt(d); n = F.lp(rng.standard_normal(len(x)), 900) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * x) ** 2)
        return F.norm(n * np.minimum(1, x / .05) * np.minimum(1, (d - x) / .1))
    def kaching():
        b = F.ding(); dr = F.bp(rng.standard_normal(int(.18 * SR)), 1500, 6000) * env(int(.18 * SR), .05)
        out = np.zeros(len(b) + int(.1 * SR)); out[:len(dr)] += F.norm(dr) * .5; out[int(.08 * SR):int(.08 * SR) + len(b)] += b
        return verb(F.norm(out), .4, .2, 6)
    STAMP, COINS, WHISTLE = stampsnd(), coins(), whistle()
    BOOM = verb(F.norm(F.thud(42, .9, .2) + 0.4 * F.lp(rng.standard_normal(int(.9 * SR)), 200) * env(int(.9 * SR), .2)), .5, .25, 7)

    # ---- frame 0 -> 3.6 s: one continuous vortex shot, built from REAL recordings
    #      (creator's GDC 2026 game-audio bundle, royalty-free; raw files are not redistributed in the toolkit)
    import os
    SFXD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx")
    def S_(name, start=0.0, dur=None): return F.load(os.path.join(SFXD, name), start, dur)
    def repitch(x, k):                                     # k > 1 = higher/faster
        idx = np.arange(0, len(x) - 1, k); return np.interp(idx, np.arange(len(x)), x)
    if os.path.exists(os.path.join(SFXD, "ting_coins.wav")):
        coin_src = [S_("ting_coins.wav"), S_("coin_flip.wav"), S_("coin_tap.wav")]
        def coin_swirl(dur, seed=5):
            """layered real coin recordings, density + pitch follow the vortex speed (0.55 -> 9 rad/s)"""
            r = np.random.default_rng(seed); n = int(dur * SR); out = np.zeros(n + SR)
            t_ = 0.0
            while t_ < dur - .2:
                u = min(1.0, max(0.0, (t_ - 0.75) / 1.15)); u = u ** 3 * (u * (u * 6 - 15) + 10)
                src = coin_src[int(r.integers(0, 3))]
                x = repitch(src, r.uniform(.9, 1.15) + .25 * u) * r.uniform(.25, .7)
                i = int(t_ * SR); j = min(len(out), i + len(x)); out[i:j] += x[:j - i]
                t_ += r.exponential(1 / (2.5 + 11 * u))
            e = np.minimum(1, np.arange(len(out)) / (.01 * SR)); e[n:] *= np.linspace(1, 0, len(out) - n)
            return F.norm(out * e)
        ting_hi = F.hp(S_("ting_coins.wav"), 3000)
        def bling(f0, amp=1.0):
            """game coin pickup: short note then a higher ringing note (triangle + sine, bright attack)"""
            def tone(f, d, tau):
                tt_ = np.arange(int(d * SR)) / SR
                tri = 2 / np.pi * np.arcsin(np.sin(2 * np.pi * f * tt_))
                x = (0.6 * tri + 0.4 * np.sin(2 * np.pi * 2 * f * tt_)) * np.exp(-tt_ / tau)
                x[:int(.003 * SR)] *= np.linspace(0, 1, int(.003 * SR)); return x
            a_ = tone(f0, .055, .05); b_ = tone(f0 * 4 / 3, .32, .09)
            out = np.zeros(len(a_) + len(b_)); out[:len(a_)] += a_; out[int(.045 * SR):int(.045 * SR) + len(b_)] += b_
            return out * amp
        PENTA = [1, 9 / 8, 5 / 4, 3 / 2, 5 / 3]
        def payout(dur, seed=9):
            """cascade of pickups: faster and higher as the vortex spins up (slot-machine / runner-game payout)"""
            r = np.random.default_rng(seed); n = int(dur * SR); out = np.zeros(n + SR)
            t_, k = 0.0, 0
            while t_ < dur - .15:
                u = min(1.0, max(0.0, (t_ - 0.6) / 1.3)); u = u ** 3 * (u * (u * 6 - 15) + 10)
                octave = 2 ** min(1.0, (k // 5) / 6)               # climbs about an octave over the shot
                f0 = 880 * PENTA[k % 5] * octave
                x = bling(f0, r.uniform(.55, .85)); i = int(t_ * SR); j = min(len(out), i + len(x)); out[i:j] += x[:j - i]
                if r.random() < .35:                                # a real metal ting on some pickups
                    y = ting_hi * r.uniform(.15, .3); j2 = min(len(out), i + len(y)); out[i:j2] += y[:j2 - i]
                t_ += 1 / (5 + 19 * u) * r.uniform(.85, 1.15); k += 1
            e = np.ones(len(out)); e[n:] = np.linspace(1, 0, len(out) - n)
            return verb(F.norm(out * e), .35, .2, 9)
        place(S_("boom.wav", 0.25, 3.0), SC["vortex"], 0.5, fit=False)            # boom lands ON frame 0
        place(S_("powerup.wav"), SC["vortex"], 0.38, fit=False)                   # bright reward stinger
        place(payout(2.0), SC["vortex"], 0.4, fit=False)                          # the coin payout cascade
        place(coin_swirl(2.9), SC["vortex"] + 0.05, 0.2, fit=False)               # real coins underneath
        place(S_("metal_passby.wav"), SC["vortex"] + 1.2, 0.32, fit=False)        # the banker is flung past
        place(S_("wind_rush.wav"), SC["vortex"] + 1.72, 0.4, fit=False)           # the dive
        place(S_("woosh_debris.wav"), SC["vortex"] + 1.85, 0.32, fit=False)
        place(S_("twinkle.wav"), SC["vortex"] + 2.72, 0.3, fit=False)             # arrive: twinkle
        mall = S_("mall.wav", 0.0, 1.2); mall = mall * np.minimum(1, np.arange(len(mall)) / (.25 * SR))
        place(mall, SC["vortex"] + 2.75, 0.2, fit=False)
        place(S_("beep.wav"), SC["vortex"] + 3.0, 0.28, fit=False)                # price-scanner beep
        # store v2: a coin strikes the hanging price tag, then the coins land on the shelf (times from bf_vortex.py COIN LANDINGS)
        place(S_("coin_flip.wav", 0.0, 0.5), SC["vortex"] + 2.95, 0.22, fit=False)
        for k, tl in enumerate((2.998, 3.078, 3.158, 3.238, 3.318, 3.398, 3.528)):
            place(S_("coin_tap.wav", 0.0, 0.4), SC["vortex"] + tl, 0.16 - 0.012 * k, fit=False)
            place(S_("coin_tap.wav", 0.0, 0.25), SC["vortex"] + tl + 0.11, 0.06, fit=False)   # little bounce
    else:                                                                        # claim-free synthetic fallback
        place(BOOM, SC["vortex"], 0.4, fit=False); place(coins(10, .35, 41), SC["vortex"], 0.42, fit=False)
    A.whoosh_into(["e1869", "crash", "e1951", "y1961", "jam", "bigfri", "y1981", "told", "rebrand", "shop"], 0.15)
    # ---- 1869
    place(STAMP, SC["e1869"] + 0.03, 0.32, fit=False)
    for k in range(6): place(F.thud(120, .14, .9), at("e1869", "corner") + 0.1 + k * 0.16, 0.12, fit=False)  # gold bars clunk down

    place(BOOM, SC["crash"] + 0.05, 0.4, fit=False)
    for k in range(3): place(F.thud(110, .2, .8), SC["crash"] + 0.25 + k * 0.15, 0.2, fit=False)   # gold bars hit
    # ---- the four stamp slams
    for s_ in ("stamp1", "stamp2", "stamp3"):
        place(F.whoosh(0.25, 300, 3000), at(s_, "slam") - 0.25, 0.14, fit=False)
        place(STAMP, at(s_, "slam"), 0.62, fit=False)
    # ---- 1951
    place(STAMP, SC["e1951"] + 0.03, 0.3, fit=False)
    place(F.DING, SC["e1951"] + 0.55, 0.12, fit=False)
    for k in range(4): place(F.PAPER, at("e1951", "sick") + 0.4 + k * 0.1, 0.12, fit=False)
    # ---- 1961: whistle, street, horns, clock
    place(WHISTLE, SC["y1961"] + 0.02, 0.3, fit=False)
    place(street(A.scene_len("jam") + A.scene_len("y1961")), SC["y1961"], 0.10, fit=False)
    place(F.whoosh(0.35), at("jam", "shop") - 0.14, 0.14, fit=False)                    # whip pan to the storefront
    place(WHISTLE, at("jam", "cops"), 0.18, fit=False)
    for k in range(10): place(F.TICK, at("jam", "cops") + 0.15 + k * 0.1, 0.14, fit=False)
    # ---- Big Friday flop
    place(F.DING, SC["bigfri"] + 0.2, 0.1, fit=False)
    place(F.DENY, at("bigfri", "nobody"), 0.2, fit=False)
    # ---- 1981 typewriter + ledger slam
    for k in range(13): place(F.typekey(), at("y1981", "story") + 0.12 + k * 0.07, 0.22, fit=False)
    place(F.DING, at("y1981", "story") + 1.05, 0.12, fit=False)
    place(F.whoosh(0.25, 300, 3000), at("ledger", "slam") - 0.25, 0.14, fit=False)
    place(STAMP, at("ledger", "slam"), 0.58, fit=False)
    # ---- told: four imprint pops
    for k in range(4): place(F.POP_LO, SC["told"] + 0.12 + k * 0.2, 0.2, fit=False)
    place(F.DING, at("told", "last"), 0.12, fit=False)
    # ---- rebrand: crumple, toss, clang / roller squelch, ka-ching
    place(crumple(), SC["rebrand"] + 0.35, 0.3, fit=False)
    place(F.whoosh(0.4, 500, 4000), at("rebrand", "died") - 0.45, 0.12, fit=False)
    place(clang(), at("rebrand", "died"), 0.28, fit=False)
    place(F.whoosh(0.3, 400, 5000), at("rebrand", "mkt"), 0.12, fit=False)
    place(squelch(), at("rebrand", "mkt") + 0.75, 0.18, fit=False)
    place(kaching(), at("rebrand", "holiday"), 0.28, fit=False)
    # ---- shop: beep, then the final slam on "curse"
    place(F.pop(1900, 1850, .11), at("shop", "shop"), 0.25, fit=False)
    place(F.riser(0.7), at("shop", "curse") - 0.7, 0.12, fit=False)
    place(STAMP, at("shop", "curse"), 0.65, fit=False)
    place(BOOM, at("shop", "curse"), 0.3, fit=False)

# ElevenLabs take is 53.6 s raw -> ~1.18x with tight pauses lands at ~44 s
CUTS = {"yt": dict(SP=1.18, MAXGAP=0.14, TITLE=1.2, END=0.8, LEAD=0.12)}
MUSIC = dict(bpm=100, chords="Am F C G", build="y1961", hats="jam", drop="y1981", brk=("rebrand", "shop"))
