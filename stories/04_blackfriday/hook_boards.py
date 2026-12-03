"""Storyboards for 10 alternative 3-second hooks (3 key frames each). Rough boards, not final renders.
    MS_STORY=stories/04_blackfriday python3 stories/04_blackfriday/hook_boards.py"""
import os, sys, math
STORY = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(STORY)), "engine")); sys.path.insert(0, STORY)
os.environ.setdefault("MS_STORY", STORY)
import skia, numpy as np
from PIL import Image
from lib import *
import lib as L
import scenes as S

TW, TH = 360, 640
CAP1 = [("BLACK FRIDAY", "s"), ("CRASHED", "p")]
CAP2 = [("NOW", "n"), ("IT'S", "n"), ("SELLING", "n"), ("YOU", "n"), ("A", "n"), ("TV.", "k")]

def cap(cv, words, y=900, size=70):
    f = skia.Font(L.FONT, size); gap = text_w(" ", size)
    ws = [f.measureText(w) for w, _ in words]; tot = sum(ws) + gap * (len(words) - 1)
    sc = min(1.0, 640 / tot); cv.save(); cv.translate(360, y); cv.scale(sc, sc); cv.translate(-360, -y)
    x0 = 360 - tot / 2
    slab = L._ink_slab(x0 - 22, y - size * .9, x0 + tot + 22, y + size * .3, 7)
    cv.drawPath(slab, paint(L.INK_C, 240)); x = x0
    for (w, k), ww in zip(words, ws):
        if k == "s":
            cv.drawRect(skia.Rect.MakeLTRB(x - 8, y - size * .84, x + ww + 8, y + size * .2), paint((246, 240, 226)))
            cv.drawString(w, x, y, f, paint(L.INK_C))
        else:
            cv.drawString(w, x, y, f, paint({"n": (248, 244, 234), "k": S.CY, "p": S.RED}[k]))
        x += ww + gap
    cv.restore()

def red_bg(cv, key="b_red"): S.draw_bg(cv, S.burst_bg(key, (206, 28, 40), (60, 6, 16), rays=20))
def cyan_bg(cv): S.draw_bg(cv, S.burst_bg("tv", (40, 200, 240), (8, 40, 90), rays=16, ray_c=(80, 230, 255)))
def sepia_bg(cv, key="b_sep"): S.draw_bg(cv, S.burst_bg(key, (236, 214, 170), (120, 86, 46), rays=18))
def tv(cv, x=360, y=480, sc=1.0, tag=True):
    S.blit(cv, S.sprite("tv", 520, 420, S.tv_set), x, y, sc)
    S.blit(cv, S.imprint_img(None, "BLACK FRIDAY", c_=S.WHITE_P), x, y - 45 * sc, .9 * sc, -2)
    if tag: S.blit(cv, S.sprite("tag", 300, 200, S.price_tag), x + 120 * sc, y - 230 * sc, .85 * sc, 18, ax=.1)
def face(cv, x, y, z, mo=1.0, look=(0, 0)):
    S.blit(cv, S.sprite("fin_panic_L", 600, 780, lambda c: S.financier(c, "panic", live=True)), x, y, z,
           -2, over=lambda c: S.fin_face(c, "panic", look, 0, mo), shadow=(12, 18, 100))
def label(cv, s):
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, 720, 70), paint((0, 0, 0), 200))
    text(cv, s, 22, 50, 38, (255, 255, 255), align="l", shadow=False)

# ---------------------------------------------------------------- 1 newspaper flip
def _paper_front(c): S.newspaper(c, 620, 860, "THE EVENING LEDGER", "GOLD CRASHES", "BLACK FRIDAY  ·  WALL STREET  ·  SEPT. 24, 1869", tone=(236, 220, 186), seed=4)
def _paper_back(c):
    S.ht(c, S.rr(0, 0, 620, 860, 4), (214, 30, 46), (130, 14, 24), ang=-60, lo=.6, sp=8, edge=3)
    text(c, "BLACK FRIDAY", 310, 130, 82, S.WHITE_P, shadow=False)
    S.blit(c, S.sprite("tv", 520, 420, S.tv_set), 310, 430, .95)
    text(c, "-70%", 310, 760, 150, (255, 230, 80), shadow=False)
def b1(cv, k):
    red_bg(cv, "b1")
    if k == 0:
        S.blit(cv, S.sprite("pfront", 620, 860, _paper_front), 360, 480, 1.08, -6, shadow=(16, 24, 120)); cap(cv, CAP1)
    elif k == 1:
        S.blit(cv, S.sprite("pfront", 620, 860, _paper_front), 360, 480, 1.0, -3, sx=.18, shadow=(16, 24, 120)); cap(cv, CAP1)
    else:
        S.blit(cv, S.sprite("pback", 620, 860, _paper_back), 360, 480, 1.04, 3, shadow=(16, 24, 120)); cap(cv, CAP2)

# ---------------------------------------------------------------- 2 coin flip
def _coin_face(c, side):
    S.ht(c, S.circ(250, 250, 236), S.GOLD, S.GOLD_D, ang=-45, lo=.3, hl=S.GOLD_L, sp=7, edge=8)
    c.drawCircle(250, 250, 196, paint(S.GOLD_D, 255, 8))
    if side == "heads":
        text(c, "1869", 250, 200, 70, S.GOLD_D, shadow=False)
        text(c, "WALL ST.", 250, 300, 62, S.GOLD_D, shadow=False)
        S.inkline(c, [(120, 120), (220, 260), (180, 330), (300, 420)], 9)    # crack
    else:
        text(c, "-70%", 250, 290, 140, S.RED, shadow=False)
def b2(cv, k):
    red_bg(cv, "b2")
    if k == 0: S.blit(cv, S.sprite("coinH", 500, 500, lambda c: _coin_face(c, "heads")), 360, 470, 1.25, -12, shadow=(20, 30, 120)); cap(cv, CAP1)
    elif k == 1: S.blit(cv, S.sprite("coinH", 500, 500, lambda c: _coin_face(c, "heads")), 360, 470, 1.2, 30, sx=.12, shadow=(20, 30, 120)); cap(cv, CAP1)
    else:
        cyan_bg(cv); S.blit(cv, S.sprite("coinT", 500, 500, lambda c: _coin_face(c, "tails")), 360, 470, 1.25, 8, shadow=(20, 30, 120)); cap(cv, CAP2)

# ---------------------------------------------------------------- 3 price-tag slap
def _gun(c):
    S.ht(c, S.P((40, 60), (300, 60), (300, 150), (160, 150), (140, 300), (80, 300), (100, 150), (40, 150)), (230, 210, 40), (150, 120, 10), ang=-60, lo=.4)
    c.drawRect(skia.Rect.MakeLTRB(60, 80, 200, 130), paint((40, 40, 46)))
def b3(cv, k):
    red_bg(cv, "b3")
    face(cv, 360, 470, 1.35, 1.0, (0.2 * k, 0))
    if k == 0: cap(cv, CAP1)
    elif k == 1:
        S.blit(cv, S.sprite("gun", 340, 320, _gun), 600, 250, 1.0, -20, shadow=(10, 16, 100))
        S.blit(cv, S.sprite("tag", 300, 200, S.price_tag), 470, 230, .8, -10, ax=.1); cap(cv, CAP2)
    else:
        S.blit(cv, S.sprite("tag", 300, 200, S.price_tag), 300, 300, .95, -14, ax=.1); cap(cv, CAP2)
        cv.drawCircle(560, 200, 40, paint((255, 255, 255), 200)); text(cv, "BEEP", 560, 215, 30, S.INK, shadow=False)

# ---------------------------------------------------------------- 4 stamp hits the lens
def b4(cv, k):
    if k == 0:
        sepia_bg(cv, "b4"); S.plate(cv, "stamp2", 6, sc=1.9, dy=180)
        cap(cv, CAP1)
    elif k == 1:
        cv.drawRect(skia.Rect.MakeLTRB(0, 0, 720, 1280), paint((24, 22, 26)))
        cv.save(); cv.translate(720, 0); cv.scale(-1, 1)                    # the rubber face, mirrored: we ARE the paper
        S.blit(cv, S.imprint_img(None, "BLACK FRIDAY", c_=(60, 58, 64)), 360, 560, 1.25, 0)
        cv.restore(); cap(cv, CAP1)
    else:
        S.page_scene(cv, 1.2, 0.3, "pg1869", "THE EVENING LEDGER", "GOLD PANIC", "WALL STREET  ·  SEPT. 24, 1869", 1,
                     tone=(236, 220, 186), bgk=("pg1", (70, 50, 30), (24, 16, 10))); cap(cv, CAP1)

# ---------------------------------------------------------------- 5 gold bar -> TV
def _floor(c):
    c.drawRect(skia.Rect.MakeLTRB(0, 820, 1120, 1700), paint((226, 222, 214)))
    for x in range(-200, 1400, 160): c.drawLine(x, 820, x - 300, 1700, paint((180, 176, 170), 255, 3))
def b5(cv, k):
    S.draw_bg(cv, S.flat_bg("b5", (40, 34, 50), (20, 16, 26), _floor))
    bar = S.sprite("bar", 220, 110, S.gold_bar)
    if k == 0: S.blit(cv, bar, 360, 420, 2.4, -14, shadow=(20, 40, 120)); cap(cv, CAP1)
    elif k == 1:
        for j, (dx, dy, r) in enumerate(((-120, 40, -30), (90, 20, 25), (-20, -60, 10), (150, -40, 50))):
            cv.save(); cv.clipRect(skia.Rect.MakeXYWH(360 + dx - 90, 700 + dy - 60, 180, 120))
            S.blit(cv, bar, 360 + dx, 700 + dy, 1.8, r); cv.restore()
        cap(cv, CAP1)
    else: tv(cv, 360, 560, 1.15); cap(cv, CAP2)

# ---------------------------------------------------------------- 6 split screen
def crowd(cv, y, n, c_, seed):
    rg = np.random.default_rng(seed)
    for j in range(n):
        x = 30 + j * (660 / n) + rg.uniform(-10, 10); h = rg.uniform(120, 170)
        cv.drawPath(S.rr(x - 26, y - h, x + 26, y, 16), paint(c_)); cv.drawCircle(x, y - h - 26, 24, paint(c_))
def b6(cv, k):
    cv.save(); cv.clipRect(skia.Rect.MakeLTRB(0, 0, 720, 640))
    sepia_bg(cv, "b6"); S.blit(cv, S.sprite("facade", 800, 760, lambda c: S.columns_facade(c, 800, 760)), 360, 330, .7)
    crowd(cv, 640, 9, (70, 50, 30), 3); text(cv, "1869", 120, 120, 70, S.INK, shadow=False); cv.restore()
    cv.save(); cv.clipRect(skia.Rect.MakeLTRB(0, 640, 720, 1280)); cv.translate(0, 0)
    cv.drawRect(skia.Rect.MakeLTRB(0, 640, 720, 1280), paint((30, 150, 200)))
    tv(cv, 360, 900, .8); crowd(cv, 1280, 9, (20, 30, 60), 5); text(cv, "TODAY", 140, 740, 64, S.WHITE_P, shadow=False); cv.restore()
    crack = S.P((0, 640), (140, 620), (230, 660), (380, 610), (500, 668), (720, 630), close=False)
    cv.drawPath(crack, paint(S.INK, 255, 14 if k else 0))
    cap(cv, CAP1 if k < 2 else CAP2, y=640 if k else 640)

# ---------------------------------------------------------------- 7 ticker board
def flap(cv, x, y, ch, c_=(246, 240, 226), bg=(26, 24, 30), half=0.0):
    cv.drawPath(S.rr(x, y, x + 96, y + 150, 10), paint(bg)); cv.drawLine(x, y + 75, x + 96, y + 75, paint((0, 0, 0), 255, 4))
    text(cv, ch, x + 48, y + 115, 110, c_, shadow=False)
def b7(cv, k):
    S.draw_bg(cv, S.flat_bg("b7", (50, 40, 34), (16, 12, 10)))
    text(cv, "GOLD  ·  SEPT. 24, 1869", 360, 260, 40, (240, 200, 90), shadow=False)
    vals = ["$160", "$133", "TV-70"][k]
    cols = [(246, 240, 226), S.RED, S.CY][k]
    x0 = 360 - len(vals) * 52
    for j, ch in enumerate(vals): flap(cv, x0 + j * 104, 330, ch, cols)
    if k == 1: S.inkline(cv, [(120, 300), (300, 420), (260, 470), (520, 560)], 10)
    text(cv, "(exact 1869 prices: verify before use)", 360, 600, 26, (200, 190, 170), shadow=False)
    cap(cv, CAP1 if k < 2 else CAP2)

# ---------------------------------------------------------------- 8 chart ride
def b8(cv, k):
    S.draw_bg(cv, S.flat_bg("b8", (20, 18, 40), (60, 20, 40)))
    for j in range(12): cv.drawLine(360, 300, -400 + j * 140, 1280, paint((255, 255, 255), 30, 2))
    if k < 2:
        drop = [(0, 600), (200, 560), (360, 520), (520, 540 + 420 * k), (720, 600 + 900 * k)]
        p = skia.Path(); p.moveTo(*drop[0]); [p.lineTo(*q) for q in drop[1:]]
        cv.drawPath(p, paint(S.RED, 160, 60, blur=20)); cv.drawPath(p, paint(S.RED, 255, 34))
        text(cv, "GOLD", 120, 470, 60, S.GOLD, shadow=False); cap(cv, CAP1)
    else:
        S.blit(cv, S.sprite("cart", 560, 460, S.cart), 360, 560, 1.2); cap(cv, CAP2)

# ---------------------------------------------------------------- 9 building collapse
def b9(cv, k):
    sepia_bg(cv, "b9"); fac = S.sprite("facade", 800, 760, lambda c: S.columns_facade(c, 800, 760))
    if k == 0: S.blit(cv, fac, 360, 520, .95); cap(cv, CAP1)
    elif k == 1:
        S.blit(cv, fac, 360, 600, .95, 7)
        for j in range(30): cv.drawCircle(80 + j * 21, 900 + 30 * math.sin(j), 30 + 10 * math.sin(j * 3), paint((210, 190, 160), 200))
        cap(cv, CAP1)
    else:
        for j in range(30): cv.drawCircle(80 + j * 21, 860 + 30 * math.sin(j), 24, paint((190, 170, 140), 220))
        tv(cv, 360, 520, 1.1); cap(cv, CAP2)

# ---------------------------------------------------------------- 10 eye reflection
def b10(cv, k):
    if k == 0:
        cv.drawRect(skia.Rect.MakeLTRB(0, 0, 720, 1280), paint(S.SKIN))
        cv.drawPath(S.oval(-60, 260, 780, 860), paint(S.WHITE_P)); cv.drawPath(S.oval(-60, 260, 780, 860), paint(S.INK, 255, 14))
        cv.drawCircle(360, 560, 230, paint((90, 60, 40))); cv.drawCircle(360, 560, 120, paint(S.INK))
        p = skia.Path(); p.moveTo(250, 520); p.lineTo(320, 500); p.lineTo(370, 530); p.lineTo(470, 650)
        cv.drawPath(p, paint(S.RED, 255, 14)); cv.drawCircle(300, 480, 30, paint((255, 255, 255), 200))
        cv.drawPath(S.P((-60, 260), (780, 260), (780, 330), (-60, 330)), paint((80, 60, 40)))
        cap(cv, CAP1)
    elif k == 1: red_bg(cv, "b10"); face(cv, 360, 470, 1.35, 1.0); cap(cv, CAP1)
    else: cyan_bg(cv); tv(cv, 360, 480, 1.2); cap(cv, CAP2)

BOARDS = [("1  NEWSPAPER FLIP", b1), ("2  COIN FLIP", b2), ("3  PRICE-TAG SLAP", b3), ("4  STAMP HITS THE LENS", b4),
          ("5  GOLD BAR -> TV", b5), ("6  SPLIT SCREEN 1869/TODAY", b6), ("7  TICKER BOARD CRASH", b7),
          ("8  RIDING THE CRASH", b8), ("9  BUILDING COLLAPSES", b9), ("10  EYE REFLECTION", b10)]
KEYS = ["0.0s", "~1.0s", "~2.0s"]

def tile(fn, k, name):
    s = skia.Surface(TW, TH); cv = s.getCanvas(); cv.scale(TW / 720, TH / 1280)
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, 720, 1280), paint((0, 0, 0)))
    fn(cv, k); L.vignette(cv)
    label(cv, f"{name}   {KEYS[k]}" if k == 0 else KEYS[k])
    return Image.fromarray(s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3])

if __name__ == "__main__":
  for part, sl in ((1, BOARDS[:5]), (2, BOARDS[5:])):
    sheet = Image.new("RGB", (TW * 3 + 20, (TH + 10) * len(sl)), (30, 30, 34))
    for r, (name, fn) in enumerate(sl):
        for k in range(3): sheet.paste(tile(fn, k, name), (k * (TW + 10), r * (TH + 10)))
    out = f"/home/claude/hook_boards_{part}.png"; sheet.save(out); print("saved", out)
