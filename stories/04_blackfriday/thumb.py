"""Covers for #04 (1080x1920). All text inside the centre 3:4 area (y 240-1680) for the IG grid crop.
    MS_STORY=stories/04_blackfriday python3 stories/04_blackfriday/thumb.py
-> cover_spoiler.png (YouTube / Instagram / Facebook) + cover_tiktok.png (no-spoiler)"""
import os, sys
STORY_HERE = HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "engine")); sys.path.insert(0, HERE)
os.environ.setdefault("MS_STORY", HERE)
import skia
from lib import *
import lib as L
import scenes as S

OW, OH = 1080, 1920
def slab_line(cv, words, y, size, ang=-2.0):
    """one ink-slab caption line; words = [(text, kind)] kind: n (white), k (cyan), p (red), s (inverted stamp)"""
    f = skia.Font(L.FONT, size); gap = text_w(" ", size)
    ws = [f.measureText(w) for w, _ in words]; tot = sum(ws) + gap * (len(words) - 1)
    x0 = 540 - tot / 2
    cv.save(); cv.translate(540, y); cv.rotate(ang); cv.translate(-540, -y)
    slab = L._ink_slab(x0 - 30, y - size * .92, x0 + tot + 30, y + size * .3, int(y))
    sh = skia.Path(slab); sh.offset(9, 13); cv.drawPath(sh, paint((0, 0, 0), 110, blur=10))
    cv.drawPath(slab, paint(L.INK_C, 245))
    x = x0
    for (w, k), ww in zip(words, ws):
        if k == "s":
            cv.drawRect(skia.Rect.MakeLTRB(x - 12, y - size * .86, x + ww + 12, y + size * .22), paint((246, 240, 226)))
            cv.drawString(w, x, y, f, paint(L.INK_C))
        else:
            c_ = {"n": (248, 244, 234), "k": S.CY, "p": S.RED}[k]
            if k != "n": cv.drawString(w, x, y, f, paint(c_, 150, blur=14))
            cv.drawString(w, x, y, f, paint(c_))
        x += ww + gap
    cv.restore()

def base(cv, key):
    cv.save(); cv.scale(1.5, 1.5)
    S.plate(cv, "vortex", 4)
    cv.restore()

def front_coins(cv):
    cv.save(); cv.scale(1.5, 1.5)
    cv.saveLayer(None, None)
    S.plate(cv, "coins_front", 40)
    hole = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((360, 430), 330, [col((0, 0, 0)), col((0, 0, 0)), col((0, 0, 0), 0)], [0, .62, 1]))
    hole.setBlendMode(skia.BlendMode.kDstOut); cv.drawCircle(360, 430, 330, hole)
    cv.restore(); cv.restore()

def save(s, path):
    s.makeImageSnapshot().save(path, skia.kPNG)
    print("saved", path)

# --- spoiler cover (YT / IG / FB): the twist is in the text
s = skia.Surface(OW, OH); cv = s.getCanvas()
base(cv, "cov1")
slab_line(cv, [("BLACK FRIDAY", "s")], 1250, 100, -2.5)
slab_line(cv, [("WAS", "n"), ("A", "n"), ("CRASH", "p")], 1400, 108, 1.5)
cv.save(); cv.scale(1.5, 1.5)
S.blit(cv, S.imprint_img(1, "BLACK FRIDAY"), 500, 1060, .62, -10, a=0)   # (kept clean: no extra imprint)
cv.restore()
for k, (yr, x) in enumerate((("1869", 220), ("1951", 430), ("1961", 650), ("1981", 860))):
    cv.drawCircle(x, 1585, 74, paint(S.RED if k == 0 else L.INK_C)); cv.drawCircle(x, 1585, 74, paint((246, 240, 226), 255, 6))
    text(cv, yr, x, 1604, 50, (246, 240, 226), shadow=False)
save(s, os.path.join(STORY_HERE, "cover_spoiler.png"))

# --- no-spoiler cover (TikTok): question only
s = skia.Surface(OW, OH); cv = s.getCanvas()
base(cv, "cov2")
slab_line(cv, [("WHY", "n"), ("IS", "n"), ("IT", "n"), ("CALLED", "n")], 1250, 88, -2.0)
slab_line(cv, [("BLACK FRIDAY?", "s")], 1400, 96, 1.5)
slab_line(cv, [("NOT", "n"), ("WHAT", "n"), ("YOU", "k"), ("THINK", "n")], 1580, 72, -1.0)
save(s, os.path.join(STORY_HERE, "cover_tiktok.png"))
