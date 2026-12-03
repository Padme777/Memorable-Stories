"""#03 Kurt Warner - "$5.50 an hour".
Night-shift grocery stock boy (1994) -> Super Bowl MVP (2000). US audience.
Mixed media: Blender low-poly aisle/stadium plates (blender/aisle.py -> plates/) + Skia paper
cut-outs on top. Signature metaphor: the aisle becomes the field.
No vo.mp3 yet -> TEXT mode. Record VO_SCRIPT (one line per segment, short pause between lines).
"""

VO = "vo.mp3"
TITLE_SEG = 32                 # "Kurt Warner." -> short hold after the name lands
READ_SPEED = 4.9

THEME = dict(
    base="blueprint",
    acc=(255, 204, 0), acc_l=(255, 232, 140), acc_d=(150, 105, 0),        # price-tag / goalpost yellow = win
    ink=(250, 250, 246), bg=(214, 226, 220), bg_style="aisle",            # bright fluorescent mint
    floor=((200, 204, 198), (150, 156, 152)), grey=((205, 210, 208), (150, 156, 158)),
    light=(240, 252, 255), cap_style="label", cap_y=790,
    camera="drift", transition="wipe", vignette=95,
    pain_words=["CUT", "FOOD STAMPS", "CALLED", "DOWN"])

META = dict(
    id="03_warner", person="Kurt Warner",
    structure="price ticker: each beat re-prices him ($5.50/hr -> CUT -> 11 passes -> 414 yds -> MVP), blank name tag filled at the end",
    world="bright night-shift supermarket, 3D low-poly aisle that turns into a stadium",
    character="paper cut-out stock boy with apron and a blank HELLO name tag",
    camera="3D dolly down the aisle + lateral drift on paper scenes",
    metaphor="the grocery aisle becomes the football field",
    transitions="label wipe (paper strip slides across)",
    text_style="shelf price-label captions, lower-middle, dark ink on paper, key word on yellow/red label",
    ending="name tag hand-lettered -> closing line in the empty aisle -> price-gun beep loops to frame 0",
    length="~45s")

VO_SCRIPT = [
    "Five-fifty an hour. Stocking shelves.",
    "Five years later? Super Bowl MVP.",
    "Iowa, 1994. A pro team just cut him.",
    "So he took the night shift. Sweeping floors. Bagging groceries.",
    "Money was so tight, they needed food stamps.",
    "And he told anyone who'd listen: I'll be an NFL quarterback.",
    "No NFL team called.",
    "So he played arena football. Indoors. Three seasons.",
    "Then Europe. Amsterdam.",
    "1999. He's 28. A backup. Eleven NFL passes in his life.",
    "Then the starter goes down.",
    "He throws 41 touchdowns. League MVP.",
    "Super Bowl: 414 yards, a record. The winning touchdown with under two minutes left.",
    "Honestly? I think the night shift made him. Nobody watches you at 2 a.m.",
    "Kurt Warner. Undrafted. Hall of Fame.",
    "Nobody claps for the night shift. Show up anyway.",
]

CAPS = [
    ((0, 1), ["*$5.50*{4} AN HOUR.|STOCKING SHELVES."]),
    ((2, 3), ["5 YEARS LATER?|*SUPER BOWL MVP*{5}"]),
    ((4, 5), ["IOWA, *1994*{4}."]),
    ((6, 6), ["A PRO TEAM|JUST *CUT*{2} HIM."]),
    ((7, 7), ["SO HE TOOK THE|*NIGHT SHIFT*."]),
    ((8, 9), ["SWEEPING FLOORS.|BAGGING GROCERIES."]),
    ((10, 10), ["MONEY WAS SO TIGHT|THEY NEEDED", "*FOOD STAMPS*."]),
    ((11, 11), ["HE TOLD ANYONE|WHO'D LISTEN:"]),
    ((12, 12), ["“I'LL BE AN|*NFL QUARTERBACK*.”"]),
    ((13, 13), ["NO NFL TEAM|*CALLED*{2}."]),
    ((14, 14), ["SO HE PLAYED|*ARENA*{3} FOOTBALL."]),
    ((15, 16), ["INDOORS.|*3*{1} SEASONS."]),
    ((17, 18), ["THEN *EUROPE*{3}.|AMSTERDAM."]),
    ((19, 21), ["*1999*{5}. HE'S *28*{3}.|A BACKUP."]),
    ((22, 22), ["*11*{3} NFL PASSES|IN HIS LIFE."]),
    ((23, 23), ["THEN THE STARTER|GOES *DOWN*{2}."]),
    ((24, 24), ["HE THROWS|*41*{3} TOUCHDOWNS."]),
    ((25, 25), ["LEAGUE *MVP*{3}."]),
    ((26, 27), ["SUPER BOWL:|*414*{5} YARDS.", "A *RECORD*."]),
    ((28, 28), ["THE WINNING TD|WITH *UNDER 2:00*{4} LEFT."]),
    ((29, 30), ["HONESTLY? THE|*NIGHT SHIFT* MADE HIM."]),
    ((31, 31), ["NOBODY WATCHES YOU|AT *2 A.M.*{3}"]),
    ((32, 32), ["*KURT WARNER*{4}."]),
    ((33, 34), ["UNDRAFTED.|*HALL OF FAME*{4}."]),
    ((35, 35), ["NOBODY CLAPS FOR|THE NIGHT SHIFT."]),
    ((36, 36), ["*SHOW UP*{2}|ANYWAY."]),
]

PLAN = [("hook", 0), ("tease", 2), ("cut", 4), ("night", 7), ("stamps", 10), ("dream", 11), ("nocall", 13),
        ("arena", 14), ("europe", 17), ("backup", 19), ("down", 23), ("td41", 24), ("superbowl", 26),
        ("opinion", 29), ("reveal", 32), ("lesson", 35)]

def EVR(wt, S):
    def w(word, seg):
        try: return wt(word, seg)
        except KeyError: return S[seg][0]
    return {
        "tease": dict(mvp=w("SUPER BOWL MVP", 3)),
        "cut": dict(team=S[6][0], cut=w("CUT", 6)),
        "night": dict(sweep=S[8][0], bag=S[9][0]),
        "stamps": dict(fs=w("FOOD STAMPS", 10)),
        "dream": dict(qb=S[12][0]),
        "arena": dict(indoor=S[15][0], three=S[16][0]),
        "europe": dict(ams=S[18][0]),
        "backup": dict(age=S[20][0], bk=S[21][0], p11=S[22][0]),
        "down": dict(down=w("DOWN", 23)),
        "td41": dict(mvp=S[25][0]),
        "superbowl": dict(yds=S[27][0], rec=w("RECORD", 27), win=S[28][0]),
        "opinion": dict(am=w("2 A.M.", 31)),
        "reveal": dict(name=S[32][0], hof=S[34][0]),
        "lesson": dict(show=S[36][0]),
    }

BASE = {}
CAMERA = dict(hook="static", superbowl="static", night="static", opinion="static", lesson="static", reveal="push")
TRANSITION = dict(tease="cut", superbowl="cut", reveal="cut", lesson="cut", down="punch", td41="punch")

MUSIC = dict(bpm=92, chords="Dm Bb F C", build="arena", hats="backup", drop="td41", brk=("opinion", "reveal"))

def sfx(A):
    F = A.FX; place, at, SC = A.place, A.at, A.SC
    beep = F.pop(1900, 1850, .11)                          # price-gun / scanner beep: the motif
    place(beep, SC["hook"] + 0.0, 0.45)                    # frame 0: sound + motion
    place(F.thud(90, .25, .6), SC["hook"] + 0.03, 0.35)
    A.whoosh_into(["cut", "night", "stamps", "dream", "arena", "europe", "backup", "superbowl", "opinion"])
    place(F.riser(0.8), SC["tease"] - 0.4, 0.18, fit=False)
    place(F.DING, at("tease", "mvp"), 0.25)
    place(F.PAPER, at("cut", "cut") - 0.1, 0.35); place(F.DENY, at("cut", "cut") + 0.05, 0.25)
    for k in range(4): place(F.PAPER, at("night", "sweep") + k * 0.35, 0.14)
    for k in range(3): place(F.POP, at("night", "bag") + 0.1 + k * 0.2, 0.14)
    for k in range(6): place(F.TICK, SC["stamps"] + 0.1 + k * 0.12, 0.2)
    place(F.DENY, at("stamps", "fs"), 0.22)
    place(F.whoosh(0.5, 300, 3000), at("dream", "qb") + 0.1, 0.18)
    place(F.thud(60, .3, .2), SC["nocall"] + 0.1, 0.25)
    for k in range(3): place(F.POP_LO, at("arena", "three") + k * 0.22, 0.2)
    place(F.whoosh(0.9, 200, 2200), SC["europe"] + 0.1, 0.16)
    place(F.DING, at("europe", "ams"), 0.15)
    for k in range(11): place(F.TICK, at("backup", "p11") + k * 0.07, 0.2)
    place(F.thud(50, .5, .3), at("down", "down"), 0.4)
    for k in range(12): place(F.TICK, SC["td41"] + 0.2 + k * 0.1, 0.18)
    place(beep, at("td41", "mvp"), 0.35); place(F.DING, at("td41", "mvp") + 0.1, 0.2)
    place(F.riser(1.4), SC["superbowl"], 0.2, fit=False)
    for k in range(14): place(F.TICK, at("superbowl", "yds") + k * 0.08, 0.2)
    place(F.thud(55, .5, .4), at("superbowl", "rec"), 0.35)
    place(F.whoosh(1.0, 200, 5000), at("superbowl", "win"), 0.22)
    place(F.glitch(0.2), SC["opinion"] + 0.4, 0.06)
    for k in range(5): place(F.typekey(), at("reveal", "name") + 0.1 + k * 0.13, 0.25)
    place(F.DING, at("reveal", "hof"), 0.22)
    place(beep, A.R.TOTAL_SCENES - 0.05, 0.3, fit=False)   # beep at the seam -> loops into frame 0

# ElevenLabs take is a little slow -> slightly faster Shorts cut to land under 50s
CUTS = {"yt": dict(SP=1.32, MAXGAP=0.14, TITLE=1.2, END=1.0, LEAD=0.12)}
