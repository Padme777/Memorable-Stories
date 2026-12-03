"""Scenes for the template. Each scene: fn(cv, t, D, E)
t = local seconds, D = scene length, E = event times (local seconds) from story.EVR.
Everything from engine/lib.py is available (theme colors ACC / PAIN / WHITE, hero_stick, hero,
storefront, car, pill, tag, xmark, stamp, arrow, spotlight, dust, floor, reflect, text ...)."""
import math, skia
from lib import *

def ev(E, k, d=99.0): return E.get(k, d)

def big_digit(cv, s, x, y, size, k, crack=0.0, c=None):
    c = c or ACC
    if k <= 0: return
    sc = ease_back(k)
    cv.save(); cv.translate(x, y); cv.scale(sc, sc)
    text(cv, s, 0, 0, size, c, glow=30)
    if crack > 0:                       # a crack runs through the digit
        p = skia.Path(); p.moveTo(-size * .3, -size * .7)
        for i, (dx, dy) in enumerate([(.1, -.5), (-.05, -.35), (.12, -.2), (0, -.05), (.15, .1)]):
            if i / 5 > crack: break
            p.lineTo(dx * size, dy * size)
        cv.drawPath(p, paint(BGC, 255, 10))
    cv.restore()

def hook(cv, t, D, E):
    floor(cv)
    for i, d in enumerate("321"):
        big_digit(cv, d, 180 + i * 180, 560, 200, 1.0 if i == 0 else (t - i * 0.15) / 0.3, c=ACC if i == 0 else WHITE)   # frame 0 already shows the "3"
    hero_stick(cv, 360, FLOOR_Y, t, 1.1, look=(0, -1))
    dust(cv, t, (40, 300, 680, 950), 40)

def bank(cv, t, D, E):
    floor(cv)
    storefront(cv, 380, FLOOR_Y, 260, 330, sign="BANK", awn=False, sweep=(t * .5) % 1.5)
    walk = min(1, t / 1.2)
    hero_stick(cv, 120 + 160 * ease(walk), FLOOR_Y, t, 1.1, pose=pose_walk(t) if walk < 1 else None)
    xmark(cv, 510, 760, 110, (t - ev(E, "no")) / 0.3)
    big_digit(cv, "3", 600, 500, 110, 1.0, crack=clamp((t - ev(E, "no")) / 0.4))

def closed(cv, t, D, E):
    floor(cv)
    storefront(cv, 230, FLOOR_Y, 260, 330, sign="SHOP", lit=1 - clamp((t - ev(E, "shut")) / 0.3))
    stamp(cv, "CLOSED", 360, 760, 70, (t - ev(E, "shut")) / 0.25)
    hero_stick(cv, 150, FLOOR_Y, t, 1.0, eyes="sad")
    big_digit(cv, "2", 600, 500, 110, 1.0, crack=clamp((t - ev(E, "shut")) / 0.4))

def one(cv, t, D, E):
    k = ease_out(t / D)
    big_digit(cv, "1", 360, 700, 300 + 80 * k, t / 0.35)
    for i in range(14):
        a = i / 14 * 2 * math.pi + t * .6
        r = 260 + 40 * math.sin(t * 3 + i)
        cv.drawLine(360 + math.cos(a) * 200, 600 + math.sin(a) * 200, 360 + math.cos(a) * r, 600 + math.sin(a) * r, paint(ACC, 160, 4))

def reveal(cv, t, D, E):
    spotlight(cv, 360, t, top=420, bottom=FLOOR_Y, spread=230, lamp=False)
    floor(cv)
    hero_stick(cv, 360, FLOOR_Y, t, 1.3)
    pill(cv, "YOUR STORY", 360, 560, 54, k=(t - ev(E, "name")) / 0.35)

SCENES = dict(hook=hook, bank=bank, closed=closed, one=one, reveal=reveal)
