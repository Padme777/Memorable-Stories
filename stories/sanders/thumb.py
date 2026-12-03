"""Covers for Colonel Sanders. Run: MS_STORY=stories/sanders python3 stories/sanders/thumb.py
Pattern to copy for each story: one strong object + the hero + two huge contrast lines.
Make TWO covers: a spoiler one (YouTube/IG/FB) and a no-spoiler one (TikTok)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ENGINE = os.path.join(HERE, "..", "..", "engine")
os.environ.setdefault("MS_STORY", HERE); sys.path[:0] = [ENGINE, HERE]
OUTD = os.path.join(HERE, "out"); os.makedirs(OUTD, exist_ok=True)
import skia, math, sys
import lib
from lib import *
from scenes import mini_shop

def make(path, full, bottom):
    lib.FULL = full
    S = 1.5
    surf = skia.Surface(1080, 1920); cv = surf.getCanvas(); cv.scale(S, S)
    background(cv)
    # the empire behind him: rows of glowing restaurants receding to the horizon
    for row in range(6):
        y = 455 + row * 62; s = 0.42 + row * 0.11
        n = 13 - row
        for c in range(n):
            x = 360 + (c - (n - 1) / 2) * (66 + row * 14) + (row % 2) * 10
            mini_shop(cv, x, y, s, 1.0)
    fade = skia.GradientShader.MakeLinear([(0, 420), (0, 560)], [col(BGC, 255), col(BGC, 0)])
    cv.drawRect(skia.Rect.MakeLTRB(0, 380, W, 560), skia.Paint(Shader=fade))
    # red back-light behind the hero + white key light from above
    cv.drawCircle(240, 860, 300, paint(ACC, 110, blur=110))
    spotlight(cv, 240, 1.0, top=520, bottom=1100, spread=250, inten=1.5, lamp=False)
    beam(cv, 720, 420, 300, 1100, 20, 200, 0.3, 40)
    floor(cv, 1100)
    def actors():
        hero(cv, 230, 1100, 0.6, 1.5, old=True, look=(1, -1), eyes="sad", pose=dict(bob=0, ll=(-.2, .1), rl=(.2, .1)))
    reflect(cv, actors, 1100); actors()
    dust(cv, 2.0, (60, 560, 660, 1090), 60)
    # the $105 check: the one strong shaded object
    cv.save(); cv.translate(530, 900); cv.rotate(-9)
    shaded_rect(cv, -175, -105, 175, 105, 16, top=(110, 112, 122), bot=(38, 39, 46), sweep=0.55)
    text(cv, "SOCIAL SECURITY", -150, -58, 24, WHITE, align="l", shadow=False)
    text(cv, "MONTHLY CHECK", -150, -28, 18, (180, 180, 190), align="l", font=FONT_M, shadow=False)
    text(cv, "$105", 0, 62, 104, ACC, glow=22)
    cv.restore()
    vignette(cv, 190)
    # two huge lines: the contrast
    def line(words, y, size):
        tot = sum(text_w(w + " ", size) for w, _ in words) - text_w(" ", size)
        sc = min(1.0, (W - 36) / tot); fs = size * sc
        x = W / 2 - tot * sc / 2
        for w, k in words:
            f = skia.Font(FONT, fs)
            cv.drawString(w, x + 5, y + 8, f, paint((0, 0, 0), 230))
            if k: cv.drawString(w, x, y, f, paint(ACC, 240, blur=24))
            cv.drawString(w, x, y, f, paint(ACC if k else WHITE))
            x += text_w(w + " ", fs)
    L2 = [("THEN", False), ("30,000", True), ("STORES.", False)]
    fsz = min(132, 132 * (W - 36) / (sum(text_w(w + " ", 132) for w, _ in L2) - text_w(" ", 132)))
    line([("BROKE", False), ("AT", False), ("65.", True)], 215, 150)
    line(L2, 335, fsz)
    pill(cv, bottom, 360, 1215, 50, c=WHITE, txt_c=(14, 14, 18))
    surf.makeImageSnapshot().save(path)

make(f"{OUTD}/cover_YouTube.png", True, "COLONEL SANDERS")
make(f"{OUTD}/cover_TikTok_noSpoiler.png", False, "WHO WAS HE?")
print("ok")
