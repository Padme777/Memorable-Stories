"""TEMPLATE story - copy this folder to stories/<NN_person>/ and fill it in.

Placeholder content (a "countdown" structure demo, not a real biography) so the whole
pipeline runs end-to-end in TEXT mode:  python3 engine/make.py stories/_template

Workflow for a real story:
 1. Write the voice script, record it (your own voice is best), save as vo.mp3 here.
 2. Run  MS_STORY=stories/<name> python3 engine/sync.py  -> lists the speech segments.
 3. Map captions to segments in CAPS, scenes to their first segment in PLAN.
 4. Write one function per scene in scenes.py (all new drawings live there).
 5. Fill META with what makes THIS video different, run variety.py, then make.py.
"""

VO = "vo.mp3"                  # missing -> TEXT mode (timing from caption syllables)
THEME = "circuit_green"        # or dict(base="blueprint", cap_style="pop", camera="handheld")
TITLE_SEG = None               # segment index after which the name card holds (None = no hold)
READ_SPEED = 4.8               # TEXT mode only: syllables per second

META = dict(
    id="00_template", person="(placeholder)",
    structure="countdown: 3 times he almost quit, #1 is the reveal",
    world="navy night sky, green neon",
    character="stick figure with glow (hero_stick)",
    camera="lateral drift", metaphor="countdown digits that crack",
    transitions="punch-in", text_style="pop captions",
    ending="name pill -> loop back to the big 3", length="~16s demo")

CAPS = [
    ((0, 0), ["*3*{1} TIMES HE|ALMOST *QUIT*"]),
    ((1, 1), ["NUMBER *3*{1}:|THE BANK SAID *NO*"]),
    ((2, 2), ["NUMBER *2*{1}:|HIS SHOP *CLOSED*"]),
    ((3, 3), ["NUMBER *1*{1}?|THAT'S HOW HE GOT *FAMOUS*"]),
    ((4, 4), ["HIS NAME?", "YOUR STORY|*GOES HERE*"]),
]

PLAN = [("hook", 0), ("bank", 1), ("closed", 2), ("one", 3), ("reveal", 4)]

def EVR(wt, S):
    return {
        "bank": dict(no=wt("NO", 1)),
        "closed": dict(shut=wt("CLOSED", 2)),
        "reveal": dict(name=wt("GOES HERE", 4)),
    }

BASE = {}                      # per-scene (zoom, pivot x, pivot y); default (1.0, 360, 760)
CAMERA = dict(reveal="static")             # per-scene overrides of the theme camera
TRANSITION = dict(reveal="flash")          # per-scene overrides of the theme transition

MUSIC = dict(bpm=104, chords="Em C G D", build="bank", hats="closed", drop="one", brk=None)

def sfx(A):
    F = A.FX; place, at, SC = A.place, A.at, A.SC
    A.whoosh_into(["bank", "closed", "one", "reveal"])
    place(F.thud(60, .45, .4), SC["hook"] + 0.05, 0.45)          # frame-0 hit: sound from the first frame
    place(F.DENY, at("bank", "no"), 0.3)
    place(F.KNOCK, at("closed", "shut"), 0.4)
    place(F.glitch(), SC["one"] + 0.1, 0.2)
    place(F.DING, at("reveal", "name"), 0.25)
