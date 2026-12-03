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
THEME = dict(base="sepia_gold", cap_style="pop", camera="static", transition="cut")
TITLE_SEG = 22                 # segment index after which the name card holds (None = no hold)
READ_SPEED = 4.8               # TEXT mode only: syllables per second

META = dict(
    id="05_buffett", person="Warren Buffett",
    structure="hidden identity: spite purchase hook, the 12.5-cent letter as the turn, name held to the end",
    world="stylized 3D feature-film 1964 New England mill town, golden hour (AI video plates)",
    character="young Buffett: thick round black glasses, charcoal suit, burgundy tie; old mill owner in tweed",
    camera="character-led follow shots and slow push-ins on faces", metaphor="the letter 12.5 cents lower (spite) -> the mill becomes the empire",
    transitions="hard cuts on the voice", text_style="pop captions top, accent words gold",
    ending="name reveal at the mill door -> closing line on the street -> loop to the furious face", length="~40s")

CAPS = [
    ((0, 0), ["HE BOUGHT A *DYING* MILL|OUT OF *SPITE*"]),
    ((1, 1), ["TODAY IT'S WORTH|*$1 TRILLION*"]),
    ((2, 2), ["*1964*"]),
    ((3, 3), ["A YOUNG INVESTOR OWNS|PART OF A *FAILING* MILL"]),
    ((4, 5), ["THE OWNER ASKS:|“WHAT PRICE?”"]),
    ((6, 6), ["*$11.50*"]),
    ((7, 7), ["*DEAL.*"]),
    ((8, 8), ["THEN THE WRITTEN|OFFER ARRIVES"]),
    ((9, 9), ["*12½¢*|LOWER"]),
    ((10, 10), ["HE'S *FURIOUS*"]),
    ((11, 12), ["SO INSTEAD OF SELLING,|HE *BUYS*"]),
    ((13, 13), ["UNTIL THE MILL|IS *HIS*"]),
    ((14, 14), ["THE LOOMS|KEPT *DYING*"]),
    ((15, 15), ["“THE *DUMBEST* STOCK|I EVER BOUGHT”"]),
    ((16, 18), ["HE KEPT THE MILL'S NAME", "AND BUILT AN|*EMPIRE* INSIDE IT"]),
    ((19, 20), ["HONESTLY? HIS WORST DEAL|BECAME HIS *GREATEST*"]),
    ((21, 21), ["*BERKSHIRE*|*HATHAWAY*"]),
    ((22, 22), ["*WARREN BUFFETT*"]),
    ((23, 23), ["PRIDE BOUGHT|THE MILL"]),
    ((24, 24), ["PATIENCE MADE IT|A *TRILLION*"]),
]

PLAN = [("hook", 0), ("street", 1), ("looms", 3), ("ask", 4), ("letter", 8), ("furious", 10),
        ("buys", 11), ("dying", 14), ("empire", 16), ("honest", 19), ("name", 21), ("closing", 23)]

def EVR(wt, S):
    return {}

BASE = {}                      # per-scene (zoom, pivot x, pivot y); default (1.0, 360, 760)
CAMERA = {}
TRANSITION = {}

MUSIC = dict(bpm=96, chords="Am F C G", build="letter", hats="furious", drop="buys", brk=("honest", "name"))

def sfx(A):
    pass   # no synthetic SFX: the clips' own sound carries the scenes
