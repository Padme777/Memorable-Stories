"""Colonel Sanders - ported from toolkit v3 (the unpublished 54s video).
Drop the ElevenLabs take in this folder as vo.mp3 to render with voice; without it the
engine runs in TEXT mode (timing from caption syllables) for previews."""

VO = "vo.mp3"
THEME = "diner_red"
TITLE_SEG = 27                 # "Colonel Harland Sanders." -> hold after it
N_SEGS = 31
HIDE_CAPS_AT_SEG = [27]        # hide "HIS NAME?" when the name card lands

META = dict(
    id="02_sanders", person="Colonel Harland Sanders",
    structure="hidden identity: 1,009 rejections hook, name held to the end",
    world="dark diner street, dot grid, hanging lamp, red glow",
    character="The Gentleman (red pill body, hat, cane, goatee hidden until reveal)",
    camera="slow push-in", metaphor="rejection counter + NO stamps",
    transitions="hard cut + whoosh", text_style="pop captions top, key word red",
    ending="name card -> lesson 'never too late' -> 1s brand bridge loop", length="54s")

# ---------------- captions: (segment range, groups) ----------------
CAPS = [
    ((0, 0), ["LEGEND SAYS|*1,009*{5} RESTAURANTS", "TOLD HIM|*NO.*"]),
    ((1, 2), ["TODAY, HIS FACE|IS ON OVER", "*30,000*{4}|OF THEM"]),
    ((3, 3), ["HE WAS *5*{1}|WHEN HIS FATHER DIED"]),
    ((4, 4), ["HE *COOKED* FOR HIS|LITTLE BROTHER & SISTER"]),
    ((5, 5), ["THEN CAME THE|*FAILURES*"]),
    ((6, 6), ["SOLDIER|AT *16*{2}"]),
    ((7, 7), ["*LAWYER*,|UNTIL A COURTROOM BRAWL"]),
    ((8, 8), ["AT *40*{2}, HE RAN|A GAS STATION IN KENTUCKY", "AND STARTED FRYING|*CHICKEN*", "FOR HUNGRY|DRIVERS"]),
    ((9, 9), ["IT *BURNED*|DOWN"]),
    ((10, 10), ["HE *REBUILT*|IT"]),
    ((11, 11), ["THEN A NEW *HIGHWAY*|SKIPPED HIS TOWN"]),
    ((12, 12), ["THE CUSTOMERS|*VANISHED*"]),
    ((13, 13), ["AT *65*{3}, HE AUCTIONED|HIS RESTAURANT", "TO PAY|HIS *DEBTS*"]),
    ((14, 14), ["ALL HE HAD|LEFT:"]),
    ((15, 16), ["A *$105*{7}|SOCIAL SECURITY CHECK"]),
    ((17, 17), ["SO HE LOADED A|*PRESSURE COOKER*", "INTO HIS CAR,|AND *DROVE*"]),
    ((18, 18), ["RESTAURANT AFTER|*RESTAURANT*"]),
    ((19, 19), ["SLEEPING IN THE|*BACK SEAT*"]),
    ((20, 20), ["“YOU'RE|*TOO OLD.*”"]),
    ((21, 21), ["“NOBODY NEEDS ANOTHER|*CHICKEN RECIPE.*”"]),
    ((22, 22), ["“WHY WOULD I|*PAY YOU?*”"]),
    ((23, 23), ["HE KEPT|*DRIVING*"]),
    ((24, 24), ["BY *1964*{5}", "MORE THAN *600*{3}|RESTAURANTS", "SOLD HIS|*CHICKEN*"]),
    ((25, 25), ["HE SOLD THE|COMPANY", "FOR|*$2 MILLION*{5}"]),
    ((26, 26), ["HIS NAME?"]),
    ((28, 28), ["HE DIDN'T START|AT *20*{2}"]),
    ((29, 29), ["HE STARTED|AT *65*{3}"]),
    ((30, 30), ["IT'S NEVER|*TOO LATE*"]),
]

# scene -> first voice segment
PLAN = [("hook", 0), ("empire", 1), ("childhood", 3), ("failures", 5), ("station", 8), ("highway", 11), ("auction", 13),
        ("check", 14), ("road", 17), ("rejections", 20), ("bigmap", 23), ("million", 25), ("namecard", 26), ("lesson", 28)]

def EVR(wt, S):
    """event times in RAW voice time. wt(word, seg) = when a caption word is spoken; S = segments."""
    return {
        "hook": dict(no=wt("NO.", 0)),
        "failures": dict(sold16=S[6][0], x1=S[6][1] - 0.2, lawyer=S[7][0], x2=wt("BRAWL", 7) + 0.15),
        "station": dict(burn=S[9][0] + 0.05, rebuild=S[10][0] + 0.05),
        "highway": dict(hwy=wt("HIGHWAY", 11), vanish=wt("VANISHED", 12)),
        "auction": dict(auction=wt("AUCTIONED", 13), debts=wt("DEBTS", 13)),
        "check": dict(amt=wt("$105", 15)),
        "road": dict(sleep=S[19][0]),
        "rejections": dict(q1=S[20][0], x1=S[20][1] - 0.15, q2=S[21][0], x2=S[21][1] - 0.15, q3=S[22][0], x3=S[22][1] - 0.15),
        "bigmap": dict(y1964=wt("1964", 24), c600=wt("600", 24)),
        "million": dict(two=wt("$2 MILLION", 25)),
        "namecard": dict(name=S[27][0]),
        "lesson": dict(a20=wt("20", 28), a65=wt("65", 29), late=S[30][0]),
    }

# per-scene camera base: (zoom, pivot x, pivot y)
BASE = dict(hook=(1.25, 360, 980), childhood=(1.2, 360, 980), station=(1.22, 330, 980), auction=(1.2, 360, 980),
            road=(1.12, 360, 1020), rejections=(1.12, 360, 1100), namecard=(1.05, 360, 1150), failures=(1.04, 360, 1000))

def before_frame(name, t):
    import lib
    lib.FULL = name == "lesson"            # the Colonel look (white hat, goatee) only after the reveal

MUSIC = dict(bpm=96, chords="Am F C G", build="station", hats="road", drop=("bigmap", "y1964"), brk=("namecard", "lesson"))

def sfx(A):
    F = A.FX; place, at, SC, EV = A.place, A.at, A.SC, A.EV
    A.whoosh_into(["empire", "childhood", "failures", "station", "highway", "auction", "check", "road", "rejections", "bigmap", "million", "lesson"])
    for i in range(4): place(F.THUD, SC["hook"] + 0.15 + i * 0.55, 0.22)
    place(F.thud(55, .5, .5), at("hook", "no"), 0.5)
    for i in range(7): place(F.POP, SC["empire"] + 0.25 + i * 0.22, 0.10)
    place(F.crackle(A.scene_len("childhood")) * 0.5, SC["childhood"], 0.18, fit=False)
    for i in range(2): place(F.POP_LO, SC["failures"] + 0.05 + i * 0.18, 0.25)
    place(F.DENY, at("failures", "x1"), 0.30); place(F.THUD, at("failures", "x1"), 0.25)
    for k in range(3): place(F.KNOCK, at("failures", "lawyer") + 0.26 + k * 0.52, 0.28)
    place(F.DENY, at("failures", "x2"), 0.30); place(F.THUD, at("failures", "x2"), 0.25)
    place(F.POP, SC["station"] + 0.15, 0.2)
    place(F.crackle(1.0), at("station", "burn"), 0.42, fit=False)
    place(F.whoosh(0.35, 150, 1500), at("station", "burn"), 0.25, align=0.3)
    for k in range(3): place(F.KNOCK, at("station", "rebuild") + 0.13 + k * 0.52, 0.30)
    place(F.whoosh(0.8, 300, 3000), at("highway", "hwy") + 0.7, 0.2, align=0.7)
    place(F.thud(48, .5, .1), at("highway", "vanish"), 0.32)
    place(F.KNOCK, at("auction", "auction"), 0.45); place(F.THUD, at("auction", "auction") + 0.15, 0.3)
    for k in range(3): place(F.PAPER, at("auction", "debts") + k * 0.09, 0.2)
    for k in range(8): place(F.TICK, at("check", "amt") + k * 0.1, 0.25)
    place(F.DING, at("check", "amt") + 0.9, 0.22)
    place(F.engine(EV["road"]["sleep"] + 0.8), SC["road"], 0.20, fit=False)
    for k in range(3): place(F.whoosh(0.4, 200, 2500), SC["road"] + 1.0 + k * 1.25, 0.10, fit=False)
    for q, x in (("q1", "x1"), ("q2", "x2"), ("q3", "x3")):
        place(F.POP_LO, at("rejections", q), 0.22); place(F.DENY, at("rejections", x), 0.30)
    for k in range(6): place(F.POP, SC["bigmap"] + 0.6 + k * 0.18, 0.09)
    place(F.thud(60, .4, .3), at("bigmap", "y1964"), 0.30)
    for k in range(10): place(F.TICK, at("bigmap", "c600") + k * 0.11, 0.22)
    place(F.DING, at("bigmap", "c600") + 1.15, 0.2)
    for k in range(8): place(F.TICK, at("million", "two") + k * 0.1, 0.24)
    place(F.DING, at("million", "two") + 0.9, 0.24)
    place(F.POP_LO, at("lesson", "a20"), 0.2); place(F.DENY, at("lesson", "a20") + 0.35, 0.22)
    place(F.whoosh(0.9, 200, 4000), at("lesson", "a65") + 0.7, 0.16, align=0.9)
    place(F.DING, at("lesson", "a65") + 0.75, 0.16)
    place(F.POP, A.R.TOTAL_SCENES + 0.12, 0.14, fit=False)
