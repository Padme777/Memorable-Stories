"""Storyboards, round 2: 10 more dramatic / eye-candy hooks (3 key frames each). Rough boards.
    MS_STORY=stories/04_blackfriday python3 stories/04_blackfriday/hook_boards2.py"""
import os, sys, math
STORY = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(STORY)), "engine")); sys.path.insert(0, STORY)
os.environ.setdefault("MS_STORY", STORY)
import skia, numpy as np
from PIL import Image
from lib import *
import lib as L
import scenes as S
import hook_boards as HB
cap, CAP1, CAP2, tv, face, red_bg, cyan_bg, sepia_bg = HB.cap, HB.CAP1, HB.CAP2, HB.tv, HB.face, HB.red_bg, HB.cyan_bg, HB.sepia_bg
rng = np.random.default_rng

def dark(cv, key, a=(30, 20, 30), b=(8, 6, 10)): S.draw_bg(cv, S.flat_bg(key, a, b))
def bill(cv, x, y, sc, rot, burn=0.0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(sc, sc)
    r = S.rr(-110, -50, 110, 50, 6)
    cv.drawPath(r, paint((120, 170, 110))); cv.drawPath(r, paint(S.INK, 255, 4))
    cv.drawCircle(0, 0, 30, paint((80, 130, 80))); text(cv, "$", 0, 18, 50, (230, 240, 210), shadow=False)
    if burn: cv.drawPath(S.rr(-110, -50, -110 + 220 * burn, 50, 6), paint((30, 20, 16)))
    cv.restore()

# 1 TRADING FLOOR MELTDOWN (many bankers losing it)
def t1(cv, k):
    red_bg(cv, "t1")
    r = rng(3)
    for j, (x, y, z, flip) in enumerate(((110, 520, .55, 1), (610, 500, .55, -1), (230, 380, .42, -1), (500, 360, .42, 1), (360, 300, .36, 1))):
        S.blit(cv, S.sprite("fin_panic_L", 600, 780, lambda c: S.financier(c, "panic", live=True)), x, y + 10 * math.sin(j + k), z,
               (-8 if flip > 0 else 8) + 6 * math.sin(j * 2 + k), sx=flip,
               over=lambda c, j=j: S.fin_face(c, "panic", (math.sin(j + k), .3), 0, 1.0), shadow=(8, 12, 90))
    S.blit(cv, S.sprite("fin_panic_L", 600, 780, lambda c: S.financier(c, "panic", live=True)), 360, 640, .9 + .08 * k, 0,
           over=lambda c: S.fin_face(c, "panic", (0, .2), 0, 1.0), shadow=(14, 20, 110))
    for j in range(40):                               # ticker tape / papers storm
        x, y = r.random() * 720, (r.random() * 1100 + k * 160) % 1100
        cv.save(); cv.translate(x, y); cv.rotate(r.random() * 360)
        cv.drawRect(skia.Rect.MakeLTRB(-30, -6, 30, 6), paint((246, 240, 226))); cv.restore()
    cap(cv, CAP1 if k < 2 else CAP2)
    if k == 2: tv(cv, 360, 300, .55)

# 2 SPINNING NEWSPAPER MONTAGE (classic movie headline spin)
def t2(cv, k):
    dark(cv, "t2", (40, 30, 24), (8, 6, 4))
    for j, (x, y, sc) in enumerate(((180, 300, .4), (560, 330, .38), (300, 760, .36))):
        S.blit(cv, S.sprite("pfront", 620, 860, HB._paper_front), x, y, sc, j * 40 + k * 30, a=150)
    spin = [720, 160, 0][k]; sc = [.35, .8, 1.05][k]
    S.blit(cv, S.sprite("panic_page", 620, 860, lambda c: S.newspaper(c, 620, 860, "WALL STREET HERALD", "PANIC!", "GOLD CRASHES  ·  BLACK FRIDAY  ·  1869", tone=(240, 228, 196), seed=9)),
           360, 480, sc, spin, shadow=(16, 24, 120))
    cap(cv, CAP1)

# 3 GOLD BAR SHATTERS IN SLOW MOTION -> shards reform into letters
def t3(cv, k):
    dark(cv, "t3", (20, 14, 20), (2, 2, 4))
    cv.drawCircle(360, 520, 300, paint((255, 190, 60), 60 + 40 * k, blur=120))
    bar = S.sprite("bar", 220, 110, S.gold_bar)
    if k == 0: S.blit(cv, bar, 360, 520, 2.6, -8, shadow=(20, 30, 100)); cap(cv, CAP1)
    else:
        r = rng(7)
        for j in range(60):
            a = r.random() * 6.28; d = (120 + 380 * r.random()) * (1 if k == 1 else .2); sz = 10 + 30 * r.random()
            x, y = 360 + math.cos(a) * d, 520 + math.sin(a) * d
            if k == 2: x, y = 120 + (j % 12) * 44, 470 + (j // 12) * 26     # shards settling into a word strip
            cv.save(); cv.translate(x, y); cv.rotate(r.random() * 360)
            cv.drawPath(S.P((0, -sz), (sz * .8, sz * .4), (-sz * .7, sz * .6)), paint(S.GOLD)); cv.drawPath(S.P((0, -sz), (sz * .8, sz * .4), (-sz * .7, sz * .6)), paint(S.GOLD_D, 255, 2))
            cv.restore()
        if k == 2: text(cv, "BLACK FRIDAY", 360, 600, 96, S.GOLD, glow=24, shadow=False)
        cap(cv, CAP1 if k == 1 else CAP2)

# 4 LIQUID GOLD MELT (satisfying)
def t4(cv, k):
    dark(cv, "t4", (30, 10, 14), (6, 2, 4))
    top = 240
    sh = skia.GradientShader.MakeLinear([(0, 0), (720, 0)], [col((200, 120, 10)), col((255, 230, 120)), col((210, 140, 20)), col((255, 220, 90))], [0, .35, .7, 1])
    p = skia.Path(); p.moveTo(-10, top)
    r = rng(5); xs = np.linspace(-10, 730, 14)
    for j, x in enumerate(xs):
        dl = (80 + 500 * r.random()) * [0.15, 0.7, 1.2][k]
        p.lineTo(x - 20, top + 60); p.quadTo(x, top + 60 + dl, x + 20, top + 60)
    p.lineTo(730, top); p.lineTo(730, -10); p.lineTo(-10, -10); p.close()
    cv.drawPath(p, skia.Paint(AntiAlias=True, Shader=sh)); cv.drawPath(p, paint(S.INK, 255, 5))
    if k == 2:
        cv.drawPath(S.oval(60, 1000, 660, 1140), skia.Paint(AntiAlias=True, Shader=sh))
        text(cv, "-70%", 360, 1100, 120, S.RED, shadow=False)
    text(cv, "GOLD", 360, 170, 110, (255, 230, 120), glow=20, shadow=False)
    cap(cv, CAP1 if k < 2 else CAP2, y=820)

# 5 GIANT RED ARROW SMASHES DOWN THROUGH WALL STREET
def t5(cv, k):
    sepia_bg(cv, "t5")
    S.blit(cv, S.sprite("facade", 800, 760, lambda c: S.columns_facade(c, 800, 760)), 360, 760, .9, 4 * k)
    ay = [-200, 420, 640][k]
    arrow = S.P((300, ay - 700), (420, ay - 700), (420, ay - 120), (520, ay - 120), (360, ay + 80), (200, ay - 120), (300, ay - 120))
    cv.drawPath(arrow, paint(S.RED, 140, 30, blur=24)); cv.drawPath(arrow, paint(S.RED)); cv.drawPath(arrow, paint(S.INK, 255, 8))
    if k >= 1:
        for j in range(8):
            a = math.pi * (0.1 + 0.8 * j / 7)
            S.inkline(cv, [(360, ay + 80), (360 + math.cos(a) * 260, ay + 80 + math.sin(a) * 120)], 8)
    if k == 2: tv(cv, 360, 300, .6)
    cap(cv, CAP1 if k < 2 else CAP2, y=1000)

# 6 THE VAULT DOOR SWINGS OPEN... EMPTY
def t6(cv, k):
    dark(cv, "t6", (40, 44, 54), (10, 12, 16))
    if k < 2:
        sx = [1.0, .35][k]
        cv.save(); cv.translate(360 - 200 * (1 - sx), 520); cv.scale(sx, 1)
        cv.drawCircle(0, 0, 300, paint((150, 156, 170))); cv.drawCircle(0, 0, 300, paint(S.INK, 255, 10))
        cv.drawCircle(0, 0, 220, paint((120, 126, 140))); cv.drawCircle(0, 0, 220, paint(S.INK, 255, 6))
        for j in range(3): cv.drawLine(0, 0, 150 * math.cos(j * 2.09 + k), 150 * math.sin(j * 2.09 + k), paint(S.INK, 255, 18))
        cv.drawCircle(0, 0, 40, paint((200, 170, 60)))
        cv.restore()
        if k == 1:
            cv.drawPath(S.rr(380, 260, 700, 780, 20), paint((20, 20, 26)))
            text(cv, "EMPTY", 540, 540, 60, S.RED, shadow=False)
        cap(cv, CAP1)
    else:
        cv.drawPath(S.rr(60, 200, 660, 800, 20), paint((30, 150, 200))); tv(cv, 360, 480, .9); cap(cv, CAP2)

# 7 GOLD BRICK SMASHES THROUGH THE BANK WINDOW (slow-mo glass)
def t7(cv, k):
    dark(cv, "t7", (20, 30, 60), (6, 8, 20))
    for x in range(0, 721, 240): cv.drawLine(x, 0, x, 1280, paint((60, 70, 100), 255, 14))
    bar = S.sprite("bar", 220, 110, S.gold_bar)
    sc = [1.2, 2.4, 3.6][k]
    r = rng(11)
    if k >= 1:
        for j in range(40):
            a = r.random() * 6.28; d = (60 + 500 * r.random()) * (k / 2); sz = 20 + 50 * r.random()
            x, y = 360 + math.cos(a) * d, 520 + math.sin(a) * d
            sh = S.P((x, y - sz), (x + sz * .7, y + sz * .5), (x - sz * .6, y + sz * .4))
            cv.drawPath(sh, paint((200, 230, 255), 90)); cv.drawPath(sh, paint((255, 255, 255), 200, 2))
    S.blit(cv, bar, 360, 520, sc, -20 + 10 * k, shadow=(20, 30, 100))
    cap(cv, CAP1 if k < 2 else CAP2)

# 8 BANK DOMINOES -> last one is a TV box
def t8(cv, k):
    sepia_bg(cv, "t8")
    fac = S.sprite("facade", 800, 760, lambda c: S.columns_facade(c, 800, 760))
    for j in range(5):
        fallen = j < [0, 3, 5][k]
        x = 100 + j * 130; y = 760 - j * 50; sc = .22 + j * .05
        S.blit(cv, fac, x, y, sc, 70 if fallen else 0, ay=1.0)
    if k == 2: tv(cv, 560, 420, .7)
    cap(cv, CAP1 if k < 2 else CAP2, y=1000)

# 9 GOLD COIN VORTEX (hypnotic)
def t9(cv, k):
    dark(cv, "t9", (60, 10, 20), (6, 2, 4))
    img = S.sprite("coin", 160, 160, S.coin)
    for j in range(60):
        a = j * .52 + k * .8; d = 30 + j * 9
        S.blit(cv, img, 360 + math.cos(a) * d, 520 + math.sin(a) * d * .9, .25 + j * .012, a * 57, sx=abs(math.cos(a * 1.7)) + .2)
    if k == 2: tv(cv, 360, 520, .55)
    else: HB.face(cv, 360, 520, .32, 1.0)
    cap(cv, CAP1 if k < 2 else CAP2)

# 10 FORTUNES BURN -> embers form "TV -70%"
def t10(cv, k):
    dark(cv, "t10", (30, 14, 10), (4, 2, 2))
    r = rng(4)
    for j in range(9):
        bill(cv, 90 + (j % 3) * 270 + r.uniform(-30, 30), 300 + (j // 3) * 200, 1.0, r.uniform(-25, 25), burn=[0, .6, 1][k] * r.uniform(.5, 1))
    if k >= 1:
        for j in range(6): L.flame(cv, 120 + j * 100, 900, 220 + 60 * math.sin(j), j * .3, seed=j)
    for j in range(80):
        cv.drawCircle(r.random() * 720, (r.random() * 1000 - k * 200) % 1000, 2 + 3 * r.random(), paint((255, 170, 60), 200))
    if k == 2: text(cv, "TV -70%", 360, 520, 120, (255, 200, 90), glow=30, shadow=False)
    cap(cv, CAP1 if k < 2 else CAP2)

BOARDS = [("1  TRADING-FLOOR MELTDOWN", t1), ("2  SPINNING HEADLINES", t2), ("3  GOLD BAR SHATTERS", t3),
          ("4  LIQUID GOLD MELT", t4), ("5  RED ARROW SMASH", t5), ("6  EMPTY VAULT", t6), ("7  BRICK THROUGH WINDOW", t7),
          ("8  BANK DOMINOES", t8), ("9  COIN VORTEX", t9), ("10  FORTUNES BURN", t10)]
for part, sl in ((1, BOARDS[:5]), (2, BOARDS[5:])):
    sheet = Image.new("RGB", (HB.TW * 3 + 20, (HB.TH + 10) * len(sl)), (30, 30, 34))
    for rr_, (name, fn) in enumerate(sl):
        for k in range(3): sheet.paste(HB.tile(fn, k, name), (k * (HB.TW + 10), rr_ * (HB.TH + 10)))
    out = f"/home/claude/hook_boards_r2_{part}.png"; sheet.save(out); print("saved", out)
