"""Covers for #03 Kurt Warner. Run: MS_STORY=stories/03_warner python3 stories/03_warner/thumb.py
Concept: the aisle (bottom) is torn open and the stadium shows through (top) - the video's metaphor in one image.
Two covers: spoiler (YouTube/IG/FB, name on it) and no-spoiler (TikTok, 'WHO IS HE?').
All key text sits inside the centre 3:4 area so the IG profile grid crop keeps it."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); ENGINE = os.path.join(HERE, "..", "..", "engine")
os.environ.setdefault("MS_STORY", HERE); sys.path[:0] = [ENGINE, HERE]
OUTD = os.path.join(HERE, "out"); os.makedirs(OUTD, exist_ok=True)
import skia, numpy as np
from lib import *
import scenes as S

def tear_path(y0, amp=26, seed=4, slope=-120):
    rng = np.random.default_rng(seed)
    p = skia.Path(); p.moveTo(-80, -80); p.lineTo(W + 80, -80)
    xs = np.linspace(W + 80, -80, 34)
    for i, x in enumerate(xs):
        y = y0 + slope * (x / W - .5) + (rng.random() - .5) * amp * (1.6 if i % 3 == 0 else 1)
        p.lineTo(float(x), float(y))
    p.close(); return p

def make(path, bottom, spoil):
    surf = skia.Surface(1080, 1920); cv = surf.getCanvas(); cv.scale(1.5, 1.5)
    S.plate(cv, "aisle", 30)                                   # night-shift aisle
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), paint((8, 12, 24), 70))
    tp = tear_path(600)
    cv.save(); cv.clipPath(tp, doAntiAlias=True)               # stadium shows through the tear
    S.plate(cv, "stadium", 150)
    cv.drawCircle(560, 160, 260, paint((255, 230, 150), 70, blur=90))
    S.confetti(cv, 1.3, 70, seed=11, top=-40, bot=620)
    cv.restore()
    sh = skia.Paint(AntiAlias=True); sh.setImageFilter(skia.ImageFilters.DropShadow(0, 10, 8, 8, col((0, 0, 0), 150)))
    cv.saveLayer(None, sh); cv.drawPath(tp, paint(PAPER_W := (252, 252, 248), 255, 14)); cv.restore()
    # the stock boy, big, looking up at the stadium
    S.kid(cv, 230, 1190, 1.6, 0.3, pose=dict(la=(1.15, -0.55), ra=(0.95, -0.4)), prop="box", look=0.8)
    S.label(cv, "$5.50/HR", 368, 840, 64, "acc", ang=-8)
    # headline: the contrast, inside the 3:4 safe area (y ~ 160..1120)
    S.label(cv, "STOCK BOY", 360, 250, 92, "paper", ang=-4)
    S.label(cv, "TO", 360, 345, 50, "ink", ang=3)
    S.label(cv, "SUPER BOWL MVP", 360, 460, 74, "acc", ang=-3)
    # bottom pill (name or the question)
    S.label(cv, bottom, 500, 1075, 54, "ink" if spoil else "pain", ang=-2)
    vignette(cv, 120)
    surf.makeImageSnapshot().save(path)

make(f"{OUTD}/cover_YT_IG_FB.png", "KURT WARNER", True)
make(f"{OUTD}/cover_TikTok_noSpoiler.png", "WHO IS HE?", False)
print("ok")
