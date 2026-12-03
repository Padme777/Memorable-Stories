"""Scenes for 'Colonel Sanders'. Each scene: fn(cv, t, D, E) in local seconds; E = event times (local)."""
import math, numpy as np, skia
from lib import *
import lib

_cache = {}
def cached(key, fn):
    if key not in _cache: _cache[key] = fn()
    return _cache[key]

def ev(E, k, default=99.0): return E.get(k, default)

# ======================= A. HOOK: 1,009 NOs =======================
def _far_street(c):
    for i in range(9):
        x = 20 + i * 150
        storefront(c, x, 900, 130, 210, sign=["DINER", "CAFE", "GRILL", "EATS"][i % 4], awn=i % 2 == 0)
def hook(cv, t, D, E):
    far = cached("far_street", lambda: blurred_layer(_far_street, W + 700, H, 4.0))
    pan = -150 * ease(t / D) - 30 * t
    cv.saveLayerAlpha(None, 120); draw_layer(cv, far, -120 + pan * .35, -40); cv.restore()
    floor(cv)
    xs = [40, 290, 540, 790]
    signs = ["DINER", "GRILL", "CAFE", "EATS"]
    no_t = ev(E, "no", D - .6)
    def actors():
        cv.save(); cv.translate(pan, 0)
        for i, x in enumerate(xs):
            storefront(cv, x, FLOOR_Y, 220, 300, sign=signs[i], lit=0.6, sweep=((t * .5 + i * .3) % 1.6) - .2)
        cv.restore()
        hx = 210 + t * 40
        P = pose_walk(t, 6.5, 0.42)
        hands = hero(cv, hx, FLOOR_Y, t, 1.0, old=True, pose=P, ra=(1.0, -0.6), eyes="sad" if t > no_t else "open")
        pressure_cooker(cv, hands[1][0] + 34, hands[1][1] + 60, 0.5, t, glow=0.5)
    spotlight(cv, 360, t, top=420, spread=300, lamp=True)
    reflect(cv, actors); actors()
    # stamps on each door, fast, then the big one
    cv.save(); cv.translate(pan, 0)
    for i, x in enumerate(xs):
        stamp(cv, "NO", x + 110, 860, 60, (t - (0.15 + i * 0.55)), ang=-14 + i * 7)
    cv.restore()
    n = int(1009 * ease_out(clamp(t / max(0.5, no_t))))
    tag(cv, f"REJECTED: {n:,}", 395, 545, 30)
    stamp(cv, "NO", 360, 760, 190, t - no_t, ang=-10)

# ======================= B. EMPIRE: 30,000 =======================
def mini_shop(cv, x, y, s, k):
    if k <= 0: return
    sc = s * ease_back(k)
    cv.save(); cv.translate(x, y); cv.scale(sc, sc)
    shaded_rect(cv, -30, -44, 30, 0, 5, rw=2)
    roof = skia.Path(); roof.moveTo(-36, -44); roof.lineTo(0, -66); roof.lineTo(36, -44); roof.close()
    shaded_path(cv, roof, (110, 112, 122), (60, 62, 70), rw=2)
    cv.drawCircle(0, -24, 10, paint(ACC, 150, blur=6)); cv.drawCircle(0, -24, 9, paint(ACC))
    cv.restore()

def empire(cv, t, D, E):
    rng = np.random.default_rng(7)
    pts = []
    for row in range(7):
        y = 470 + row * 72; s = 0.55 + row * 0.08
        for c_ in range(-6, 7):
            x = 360 + c_ * (78 + row * 8) + (row % 2) * 36
            d = math.hypot(x - 360, (y - 700) * 1.6)
            pts.append((x, y, s, d / 520 + rng.random() * .15))
    z = 1.18 - 0.16 * ease(t / D)
    cv.save(); cv.translate(360, 700); cv.scale(z, z); cv.translate(-360, -700)
    for x, y, s, d in pts:
        mini_shop(cv, x + 12 * math.sin(t * .6), y, s, (t - d * 1.6) / 0.3)
    cv.restore()
    # big sign with his face
    floor(cv, 1110)
    def actors():
        cv.drawLine(360, 1110, 360, 790, paint((235, 235, 240), 255, 10))
        sh = skia.Path(); sh.addCircle(360, 690, 120)
        shaded_path(cv, sh, (90, 92, 102), (30, 31, 37), rw=4, sweep=(t * .45) % 1.4 - .2)
        cv.drawCircle(360, 690, 82, paint(ACC, 150, blur=26)); cv.drawCircle(360, 690, 82, paint(ACC_D))
        cv.save(); cv.translate(360, 690); cv.scale(1 + .04 * math.sin(t * 4), 1 + .04 * math.sin(t * 4))
        text(cv, "?", 0, 46, 140, WHITE, glow=18); cv.restore()
        hero(cv, 150, 1110, t, 1.05, old=True, pose=pose_walk(t, 2.5, .15) | dict(ra=(2.4 + .1 * math.sin(t * 3), 0.2)), look=(1, -1))
    beam(cv, 360, 380, 360, 820, 30, 200, t, 55)
    reflect(cv, actors, 1110); actors()
    n = int(30000 * ease_out(clamp((t - 0.2) / max(0.6, D - 0.6))))
    pill(cv, f"{n:,}+ RESTAURANTS", 360, 1200, 36)

# ======================= C. CHILDHOOD =======================
def childhood(cv, t, D, E):
    # window beam + wall
    shaded_rect(cv, 60, 420, 210, 580, 6, top=(40, 44, 56), bot=(18, 20, 28), rw=3)
    cv.drawLine(135, 420, 135, 580, paint(WHITE, 200, 3)); cv.drawLine(60, 500, 210, 500, paint(WHITE, 200, 3))
    beam(cv, 135, 500, 330, FLOOR_Y, 70, 190, t, 50)
    # framed photo of father (grey), with ribbon
    shaded_rect(cv, 280, 430, 380, 550, 4, rw=3)
    cv.drawCircle(330, 475, 18, paint((150, 150, 158))); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(306, 496, 354, 545), 18, 18), paint((150, 150, 158)))
    rib = skia.Path(); rib.moveTo(352, 430); rib.lineTo(380, 430); rib.lineTo(380, 458); rib.close()
    cv.drawPath(rib, paint((14, 14, 16))); cv.drawPath(rib, paint(WHITE, 160, 1.5))
    floor(cv)
    def actors():
        # stove
        shaded_rect(cv, 430, 720, 660, FLOOR_Y, 10, sweep=(t * .4) % 1.5 - .2)
        shaded_rect(cv, 455, 790, 635, 900, 6, top=(30, 30, 36), bot=(14, 14, 18), rw=2.5)
        cv.drawRect(skia.Rect.MakeLTRB(470, 860, 620, 890), paint(ACC, 70 + 40 * math.sin(t * 8), blur=10))
        shaded_rect(cv, 590, 380, 620, 720, 4, rw=2.5)
        # table + siblings
        shaded_rect(cv, 20, 830, 210, 850, 4, rw=2.5)
        for lx in (40, 190): cv.drawLine(lx, 850, lx, FLOOR_Y, paint(WHITE, 220, 5))
        hero(cv, 70, 900, t + 1, 0.42, tint=GREY_TINT, la=(1.2, 0.6), ra=(1.4 + .2 * math.sin(t * 6), 0.4), ll=(1.4, -1.4), rl=(1.4, -1.4), bob=0)
        hero(cv, 160, 900, t + 2, 0.36, tint=GREY_TINT, la=(1.2, 0.6), ra=(1.5 + .2 * math.sin(t * 5 + 1), 0.3), ll=(1.4, -1.4), rl=(1.4, -1.4), bob=0)
        # kid hero flipping the pan
        fl = math.sin(t * 7)
        hands = hero(cv, 345, FLOOR_Y, t, 0.72, face=1, kid=True, ra=(1.35 + .25 * fl, 0.2), la=(0.9 + .2 * fl, 0.6),
                     ll=(-0.15, 0.05), rl=(0.2, 0.05), look=(1, 0))
        hx, hy = hands[0]
        pan_ = skia.Path(); pan_.addOval(skia.Rect.MakeLTRB(hx + 20, hy - 12, hx + 120, hy + 10))
        cv.drawLine(hx - 5, hy, hx + 24, hy, paint((235, 235, 240), 255, 7))
        shaded_path(cv, pan_, (90, 92, 100), (30, 30, 36), rw=3)
        jump = max(0, math.sin(t * 7 + .6)) * 60
        drumstick(cv, hx + 70, hy - 14 - jump, 0.55, ang=t * 300 % 360 if jump > 5 else 0)
        for i in range(3):
            ph = (t * .8 + i / 3) % 1
            cv.drawCircle(hx + 60 + 14 * math.sin(t * 2 + i), hy - 40 - ph * 120, 8 + ph * 14, paint(WHITE, 70 * (1 - ph), blur=8))
    reflect(cv, actors); actors()
    dust(cv, t, (140, 520, 460, 950), 30)
    pill(cv, "AGE 5", 345, 640, 32, k=(t - 0.1) / 0.3)

# ======================= D. FAILURES =======================
def helmet(cv, x, y, s):
    p = skia.Path(); p.moveTo(x - 70 * s, y); p.cubicTo(x - 70 * s, y - 95 * s, x + 70 * s, y - 95 * s, x + 70 * s, y); p.close()
    shaded_path(cv, p, (120, 124, 112), (46, 48, 42), rw=3)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 92 * s, y - 6 * s, x + 92 * s, y + 10 * s), 8, 8), paint(WHITE))

def gavel(cv, x, y, s, ang):
    cv.save(); cv.translate(x, y); cv.rotate(ang); cv.scale(s, s)
    cv.drawLine(0, 0, 0, 120, paint((220, 210, 200), 255, 12))
    shaded_rect(cv, -60, -26, 60, 26, 10, top=(150, 120, 100), bot=(70, 50, 40))
    cv.restore()

def failures(cv, t, D, E):
    floor(cv, 1120)
    cards = [("SOLDIER", "AGE 16", ev(E, "sold16"), ev(E, "x1")), ("LAWYER", "COURTROOM BRAWL", ev(E, "lawyer"), ev(E, "x2"))]
    for i, (name, sub, tin, tx) in enumerate(cards):
        k = ease_back((t - 0.05 - i * 0.18) / 0.35)
        if k <= 0: continue
        x0 = 40 + i * 345; y0 = 430 + (1 - k) * 300
        cv.saveLayerAlpha(None, int(255 * clamp(k)))
        shaded_rect(cv, x0, y0, x0 + 300, y0 + 380, 18, sweep=((t * .5 + i * .5) % 1.6) - .2)
        if i == 0: helmet(cv, x0 + 150, y0 + 190, 1.0)
        else:
            hit = (t - tin) * 6
            gavel(cv, x0 + 160, y0 + 150, 0.9, -40 + 40 * abs(math.sin(clamp(hit, 0, 3 * math.pi))))
            shaded_rect(cv, x0 + 70, y0 + 225, x0 + 230, y0 + 255, 6, top=(150, 120, 100), bot=(70, 50, 40))
        text(cv, name, x0 + 150, y0 + 320, 44)
        text(cv, sub, x0 + 150, y0 + 362, 24, (190, 190, 200), font=FONT_M)
        cv.restore()
        xmark(cv, x0 + 150, y0 + 190, 110, (t - tx) / 0.35)
    arrow(cv, 330, 620, 395, (t - 0.6) / 0.3)
    hx = 100 + 450 * ease(t / D)
    hero(cv, hx, 1120, t, 1.0, pose=pose_walk(t, 6, .35), eyes="sad" if t > ev(E, "x1") else "open")
    spotlight(cv, hx, t, top=860, bottom=1120, spread=130, lamp=False, inten=.8)

# ======================= E. GAS STATION + FIRE + REBUILD =======================
def station(cv, t, D, E):
    burn, rebuild = ev(E, "burn"), ev(E, "rebuild")
    fire = clamp((t - burn) / 0.2) * (1 - clamp((t - rebuild) / 0.35))
    pan = -40 * ease(t / D)
    # night sky + moon
    cv.drawCircle(600, 470, 34, paint((235, 235, 240), 90, blur=20)); cv.drawCircle(600, 470, 30, paint((230, 230, 236)))
    cv.save(); cv.translate(pan, 0)
    floor(cv)
    # road
    cv.drawRect(skia.Rect.MakeLTRB(-600, FLOOR_Y + 120, W + 600, FLOOR_Y + 200), paint((22, 22, 27)))
    for i in range(-6, 12):
        cv.drawLine(i * 120, FLOOR_Y + 160, i * 120 + 60, FLOOR_Y + 160, paint(WHITE, 140, 5))
    def actors():
        rb = clamp((t - rebuild) / 0.6)
        storefront(cv, 380, FLOOR_Y, 300, 330, sign="SANDERS CAFE", lit=1 - fire, sweep=(rb * 1.4 - .2) if t > rebuild else ((t * .4) % 1.6 - .2))
        if fire > 0:
            cv.drawRect(skia.Rect.MakeLTRB(378, FLOOR_Y - 390, 682, FLOOR_Y), paint((0, 0, 0), 120 * fire))
        # pump with glowing globe
        shaded_rect(cv, 290, 790, 350, FLOOR_Y, 8)
        cv.drawCircle(320, 765, 26, paint((255, 245, 220), 140, blur=16))
        shaded_path(cv, circle_path(320, 765, 22), (240, 240, 245), (150, 150, 160), rw=2)
        cv.drawLine(350, 840, 372, 900, paint(WHITE, 220, 4))
        # car pulling in
        cx = lerp(-380, -110, ease_out(t / 1.6))
        car(cv, cx, FLOOR_Y + 2, 0.55, t, spin=-t * 8 * (1 - ease_out(t / 1.6)), sweep=(t * .5) % 1.5 - .2)
        if t < rebuild:
            fl = math.sin(t * 7)
            hands = hero(cv, 120, FLOOR_Y, t, 0.95, ra=(1.4 + .25 * fl, 0.2), la=(0.8 + .2 * fl, 0.6), look=(1, 0),
                         pose=dict(ll=(-.2, .05), rl=(.2, .05)), eyes="sad" if fire > .3 else "open")
            hx, hy = hands[0]
            cv.drawLine(hx - 5, hy, hx + 24, hy, paint((235, 235, 240), 255, 7))
            pan_ = skia.Path(); pan_.addOval(skia.Rect.MakeLTRB(hx + 20, hy - 12, hx + 120, hy + 10))
            shaded_path(cv, pan_, (90, 92, 100), (30, 30, 36), rw=3)
            jump = max(0, math.sin(t * 7 + .6)) * 70
            drumstick(cv, hx + 70, hy - 16 - jump, 0.6, ang=(t * 320) % 360 if jump > 5 else 0)
        else:  # hammering
            hh = math.sin((t - rebuild) * 12)
            hands = hero(cv, 300, FLOOR_Y, t, 0.95, ra=(2.2 + .6 * hh, 0.4), la=(0.6, 0.5), look=(1, -.5), lean=0.1,
                         pose=dict(ll=(-.25, .05), rl=(.25, .05)))
            hx, hy = hands[1]
            cv.save(); cv.translate(hx, hy); cv.rotate(-60 + 50 * hh)
            cv.drawLine(0, 0, 0, -70, paint((220, 210, 200), 255, 8)); shaded_rect(cv, -26, -88, 26, -62, 5)
            cv.restore()
            for i in range(6):
                ph = ((t - rebuild) * 2.2 + i / 6) % 1
                cv.drawCircle(400 + i * 50, FLOOR_Y - 200 - ph * 160, 3 * (1 - ph), paint((255, 255, 255), 255 * (1 - ph)))
    reflect(cv, actors); actors()
    if fire > 0:
        for i in range(9):
            fx = 400 + i * 34 + 10 * math.sin(i * 3.1)
            flame(cv, fx, FLOOR_Y - 120 - (i % 3) * 60, 150 + (i % 4) * 40, t, i, 255 * fire)
        for i in range(8):
            ph = (t * .5 + i / 8) % 1
            cv.drawCircle(420 + i * 30 + 30 * math.sin(t + i), FLOOR_Y - 420 - ph * 260, 30 + ph * 40, paint((60, 60, 66), 90 * fire * (1 - ph), blur=20))
    cv.restore()
    beam(cv, 120, 380, 190, FLOOR_Y, 20, 180, t, 40 * (1 - fire))
    pill(cv, "AGE 40", 130, 610, 32, k=(t - 0.15) / 0.3 if t < burn else 0)

# ======================= F. HIGHWAY MAP =======================
def highway(cv, t, D, E):
    hw, van = ev(E, "hwy"), ev(E, "vanish")
    # map plane
    shaded_rect(cv, 30, 400, 690, 1180, 26, top=(30, 31, 38), bot=(16, 16, 20), rw=3)
    p = paint((255, 255, 255), 16, 1.5)
    for y in range(440, 1170, 44): cv.drawLine(40, y, 680, y, p)
    for x in range(60, 690, 44): cv.drawLine(x, 410, x, 1170, p)
    # old road through town
    old = skia.Path(); old.moveTo(430, 410); old.cubicTo(410, 600, 450, 800, 430, 1170)
    cv.drawPath(old, paint((120, 120, 130), 255, 26)); cv.drawPath(old, dash_paint(WHITE, 160, 3, 20, 16))
    # town
    town_a = 1 - 0.6 * clamp((t - van) / 0.5)
    rng = np.random.default_rng(2)
    for i in range(9):
        bx = 470 + (i % 3) * 52 + rng.random() * 10; by = 700 + (i // 3) * 52
        shaded_rect(cv, bx, by, bx + 38, by + 38, 5, rw=2, a=255 * town_a)
    tag(cv, "CORBIN, KY", 540, 670, 28)
    # new highway (bypass), drawn on
    k = ease((t - hw) / 0.8)
    if k > 0:
        pts = [(160, 410), (130, 640), (150, 900), (210, 1170)]
        hp = skia.Path(); hp.moveTo(*pts[0]); hp.cubicTo(*pts[1], *pts[2], *pts[3])
        meas = skia.PathMeasure(hp, False); L = meas.getLength()
        seg = skia.Path(); meas.getSegment(0, L * k, seg, True)
        cv.drawPath(seg, paint(ACC, 120, 46, blur=18)); cv.drawPath(seg, paint((70, 20, 26), 255, 38))
        cv.drawPath(seg, paint(ACC, 255, 4));
        sd = dash_paint(WHITE, 200, 3, 20, 16, -t * 80); cv.drawPath(seg, sd)
        # cars on the new highway
        for i in range(6):
            u = ((t - hw) * .35 + i / 6) % 1
            if u > k: continue
            pos, tan = meas.getPosTan(L * u)
            cv.save(); cv.translate(pos.x(), pos.y()); cv.rotate(math.degrees(math.atan2(tan.y(), tan.x())))
            cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-16, -9, 16, 9), 5, 5), paint(WHITE)); cv.restore()
    # cars on the old road, fading once the highway exists
    om = skia.PathMeasure(old, False); OL = om.getLength()
    for i in range(5):
        u = (t * .3 + i / 5) % 1
        a = 255 * (1 - clamp((t - hw) / 1.0)) if True else 255
        if a <= 2: continue
        pos, tan = om.getPosTan(OL * u)
        cv.save(); cv.translate(pos.x(), pos.y()); cv.rotate(math.degrees(math.atan2(tan.y(), tan.x())))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-16, -9, 16, 9), 5, 5), paint(WHITE, a)); cv.restore()
    # customers bar
    cb = 1 - ease((t - van) / 0.6)
    shaded_rect(cv, 230, 1060, 410, 1090, 10, top=(40, 40, 46), bot=(20, 20, 24), rw=2)
    if cb > 0.01: cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(234, 1064, 234 + 172 * cb, 1086), 8, 8), paint(ACC))
    text(cv, "CUSTOMERS", 320, 1130, 26, (200, 200, 210), font=FONT_M)
    # hero watching from the town
    hero(cv, 590, 1165, t, 0.72, old=False, face=-1, look=(-1, 0), pose=pose_idle(t) | dict(la=(1.6, 0.3)),
         eyes="sad" if t > van else "open")
    spotlight(cv, 590, t, top=900, bottom=1165, spread=100, lamp=False, inten=.7)

# ======================= G. AUCTION =======================
def auction(cv, t, D, E):
    sold, debts = ev(E, "auction"), ev(E, "debts")
    floor(cv)
    def actors():
        storefront(cv, 40, FLOOR_Y, 300, 330, sign="SANDERS CAFE", lit=0.2, sweep=(t * .4) % 1.6 - .2)
        hero(cv, 430, FLOOR_Y, t, 1.0, old=True, face=-1, look=(-1, .3), eyes="sad",
             pose=pose_walk(t, 2.0, .12) | dict(la=(0.15, 0.1), ra=(-0.1, 0.1)), lean=-0.08)
    spotlight(cv, 430, t, top=560, spread=200)
    reflect(cv, actors); actors()
    stamp(cv, "SOLD", 190, 800, 80, t - sold - 0.15, ang=-14)
    # gavel strikes
    strike = clamp((t - sold + 0.25) / 0.25)
    ang = -55 + 55 * ease(strike) - 12 * math.sin(clamp((t - sold) * 10, 0, math.pi))
    shaded_rect(cv, 545, 600, 675, FLOOR_Y, 8)
    shaded_rect(cv, 520, 560, 700, 600, 8, top=(150, 120, 100), bot=(70, 50, 40))
    gavel(cv, 640, 520, 0.95, ang - 90)
    # debt bills flying away
    for i in range(5):
        k = (t - debts - i * 0.08) / 1.0
        if k <= 0: continue
        x = 200 + k * 520 + i * 10; y = 640 - k * 260 + i * 30 + 30 * math.sin(k * 6 + i)
        cv.save(); cv.translate(x, y); cv.rotate(k * 200 + i * 40)
        shaded_rect(cv, -36, -20, 36, 20, 4, top=(200, 200, 205), bot=(120, 120, 128), rw=2)
        text(cv, "$", 0, 12, 30, ACC_D, shadow=False)
        cv.restore()
    pill(cv, "AGE 65", 430, 600, 32, k=(t - 0.1) / 0.3)

# ======================= H. $105 CHECK =======================
def check(cv, t, D, E):
    amt = ev(E, "amt")
    spotlight(cv, 360, t, top=420, bottom=1180, spread=330)
    floor(cv, 1180)
    k = ease_back(t / 0.45)
    cv.save(); cv.translate(360, 700 + (1 - k) * 160); cv.rotate(-4 + 1.5 * math.sin(t * 1.2)); cv.scale(.9 + .1 * k, .9 + .1 * k)
    shaded_rect(cv, -310, -175, 310, 175, 16, top=(96, 98, 108), bot=(36, 37, 44), sweep=(t * .5) % 1.6 - .2)
    text(cv, "U.S. TREASURY", -280, -120, 26, (200, 200, 210), align="l", font=FONT_M, shadow=False)
    text(cv, "SOCIAL SECURITY", -280, -86, 30, WHITE, align="l", shadow=False)
    text(cv, "PAY TO THE ORDER OF", -280, -10, 20, (170, 170, 180), align="l", font=FONT_M, shadow=False)
    text(cv, "HARLAND SANDERS", -280, 34, 38, WHITE, align="l", shadow=False)
    cv.drawLine(-280, 50, 120, 50, paint(WHITE, 160, 2))
    cv.drawLine(-280, 130, -40, 130, paint(WHITE, 160, 2))
    sig = skia.Path(); sig.moveTo(-270, 120)
    for i in range(14): sig.lineTo(-260 + i * 15, 120 - 14 * math.sin(i * 1.7))
    cv.drawPath(sig, paint(WHITE, 200, 2.5))
    shaded_rect(cv, 70, -140, 290, -60, 10, top=(30, 30, 36), bot=(16, 16, 20), rw=2.5)
    v = 105 * ease_out(clamp((t - amt) / 0.9))
    text(cv, f"${v:,.2f}", 180, -84, 50, ACC, glow=16, shadow=False)
    text(cv, "MONTHLY", 180, -30, 20, (190, 190, 200), font=FONT_M, shadow=False)
    cv.restore()
    def actors():
        hero(cv, 360, 1180, t, 0.95, old=True, la=(2.7, 0.2), ra=(2.7, 0.2), look=(0, -1), pose=dict(bob=2 * math.sin(t * 3)))
    reflect(cv, actors, 1180); actors()

# ======================= I. ROAD TRIP + SLEEP IN CAR =======================
def _far_town(c):
    for i in range(12):
        x = i * 120
        h = 160 + (i * 53) % 120
        shaded_rect(c, x, 900 - h, x + 100, 900, 4, rw=2)
def road(cv, t, D, E):
    sl = ev(E, "sleep")
    night = clamp((t - sl + 0.3) / 0.6)
    spd = 1 - ease((t - sl + 0.2) / 0.9)
    # distance travelled (integrate speed)
    dist = t * 340 if t < sl - 0.2 else (sl - 0.2) * 340 + 340 * 0.9 * 0.5 * (1 + 0 * t)
    if t >= sl - 0.2:
        u = clamp((t - sl + 0.2) / 0.9); dist = (sl - 0.2) * 340 + 340 * 0.9 * (u - u ** 3 / 3 + u ** 4 / 4 * 0)  # smooth stop
    if night > 0:
        cv.drawPaint(paint((6, 6, 16), 200 * night))
        cv.drawCircle(560, 470, 40, paint((235, 235, 240), 120 * night, blur=24)); cv.drawCircle(560, 470, 34, paint((232, 232, 238), 255 * night))
        cv.drawCircle(574, 462, 30, paint((10, 10, 20), 255 * night))
        rng = np.random.default_rng(1)
        for i in range(40):
            x, y = rng.random() * W, 400 + rng.random() * 380
            cv.drawCircle(x, y, 1.4, paint(WHITE, 200 * night * (.6 + .4 * math.sin(t * 3 + i))))
    far = cached("far_town", lambda: blurred_layer(_far_town, 1440, H, 4.5))
    cv.saveLayerAlpha(None, 110); x0 = -(dist * .25) % 1440
    draw_layer(cv, far, x0 - 1440, 40); draw_layer(cv, far, x0, 40); cv.restore()
    RY = 1010
    floor(cv, RY)
    cv.drawRect(skia.Rect.MakeLTRB(0, RY + 40, W, RY + 120), paint((20, 20, 25)))
    for i in range(-1, 8):
        x = i * 130 - dist % 130
        cv.drawLine(x, RY + 80, x + 70, RY + 80, paint(WHITE, 150, 5))
    # restaurants passing in the midground
    names = ["DINER", "GRILL", "CAFE", "EATS", "BBQ", "INN"]
    for i in range(6):
        x = 760 + i * 420 - dist * 0.85
        if -300 < x < W + 50 and x < 760 + 2000:
            storefront(cv, x, RY, 220, 290, sign=names[i], lit=0.4 + .6 * night, a=230)
            if spd > 0.3: stamp(cv, "NO", x + 110, RY - 120, 46, (760 + i * 420 - dist * .85 < 300) * 1.0, ang=-12)
    def drv(c):
        face_icon(c, -45 if t < sl else -100, -126, 30, old=True, eyes="closed" if t > sl + 0.1 else "open", glow=False)
    def actors():
        bob = 3 * math.sin(t * 18) * spd
        car(cv, 330, RY + 30 - bob, 1.0, t, spin=dist / 40, sweep=(t * .5) % 1.6 - .2, driver=drv, night=night)
        pressure_cooker(cv, 320, RY + 30 - 150 - bob, 0.55, t, glow=0.8)
        cv.drawLine(290, RY - 120 - bob, 350, RY - 120 - bob, paint(WHITE, 200, 3))
    actors()
    if t > sl:
        for i in range(3):
            ph = ((t - sl) * .7 + i / 3) % 1
            text(cv, "Z", 230 - 40 * ph + i * 6, RY - 160 - ph * 160, 30 + 20 * ph, WHITE, 255 * (1 - ph) * clamp((t - sl) / .3))
    # passing lamp posts (foreground, fast)
    for i in range(3):
        x = (i * 420 - dist * 1.4) % 1260 - 200
        cv.drawLine(x, 1280, x, 760, paint((150, 150, 160), 255, 12))
        cv.drawCircle(x + 30, 760, 14, paint((255, 245, 220), 160 + 80 * night, blur=12))
    vignette(cv, 120)

# ======================= J. REJECTIONS =======================
def rejections(cv, t, D, E):
    FY = 1100
    floor(cv, FY)
    quotes = [("TOO OLD.", ev(E, "q1"), ev(E, "x1")), ("ANOTHER RECIPE?", ev(E, "q2"), ev(E, "x2")), ("PAY YOU?", ev(E, "q3"), ev(E, "x3"))]
    hit = max([0] + [clamp(1 - (t - x) / 0.4) * (t >= x) for _, _, x in quotes])
    def actors():
        shaded_rect(cv, 430, 900, 720, FY, 8)
        hero(cv, 570, 900 + 10, t, 0.8, tint=GREY_TINT, face=-1, la=(0.9, 2.2), ra=(0.9, 2.2), look=(-1, 0),
             pose=dict(ll=(-.1, 0), rl=(.1, 0)) if t < ev(E, "q3") else dict(ra=(1.6, 0.0), la=(0.9, 2.2)))
        hands = hero(cv, 190, FY, t, 0.9, old=True, la=(1.1, 0.5), ra=(1.2, 0.4), lean=-0.15 * hit, look=(1, 0),
                     eyes="sad" if hit > 0 else "open", pose=dict(ll=(-.2, .05), rl=(.25, .05)))
        pressure_cooker(cv, hands[0][0] + 30, hands[0][1] + 40, 0.42, t, glow=.6)
    spotlight(cv, 300, t, top=640, bottom=FY, spread=260, lamp=False)
    reflect(cv, actors, FY); actors()
    for i, (q, tq, tx) in enumerate(quotes):
        k = ease_back((t - tq) / 0.3)
        if k <= 0: continue
        y = 420 + i * 120
        cv.save(); cv.translate(360, y + 40); cv.scale(k, k); cv.translate(-360, -(y + 40))
        shaded_rect(cv, 80, y, 640, y + 92, 18)
        tri = skia.Path(); tri.moveTo(560, y + 92); tri.lineTo(590, y + 92); tri.lineTo(600, y + 116); tri.close()
        cv.drawPath(tri, paint((40, 41, 48)));
        text(cv, q, 330, y + 62, 40)
        cv.restore()
        xmark(cv, 590, y + 46, 30, (t - tx) / 0.3, w=10)

# ======================= K. MAP: 600 RESTAURANTS =======================
US = [(-124.7, 48.4), (-123.9, 46.2), (-124.2, 42.0), (-124.4, 40.4), (-122.4, 37.2), (-120.6, 34.6), (-117.1, 32.5), (-114.7, 32.7),
      (-111.0, 31.3), (-108.2, 31.3), (-106.5, 31.8), (-104.5, 29.6), (-103.0, 29.0), (-101.4, 29.8), (-99.5, 27.5), (-97.4, 25.9),
      (-97.2, 27.7), (-95.0, 29.3), (-93.8, 29.7), (-90.0, 29.1), (-89.0, 30.2), (-85.4, 29.7), (-83.7, 29.9), (-82.8, 27.9),
      (-81.8, 26.1), (-80.4, 25.2), (-80.1, 26.8), (-81.4, 30.7), (-79.2, 33.2), (-75.5, 35.2), (-76.0, 37.0), (-75.1, 38.8),
      (-74.0, 40.5), (-71.9, 41.3), (-70.0, 41.7), (-70.6, 42.6), (-70.2, 43.7), (-67.0, 44.8), (-67.8, 47.1), (-69.2, 47.4),
      (-71.5, 45.0), (-74.9, 45.0), (-76.8, 43.6), (-79.0, 43.3), (-79.2, 42.5), (-82.5, 41.7), (-83.1, 42.3), (-82.4, 43.0),
      (-82.6, 45.3), (-84.7, 46.5), (-88.4, 48.3), (-89.6, 48.0), (-95.2, 49.0), (-123.3, 49.0)]
def proj(lon, lat): return 360 + (lon + 96) * 11.2, 600 - (lat - 37.5) * 13.5
def us_path():
    p = skia.Path(); p.moveTo(*proj(*US[0]))
    for q in US[1:]: p.lineTo(*proj(*q))
    p.close(); return p
CITIES = [(-84.1, 36.9), (-86.2, 39.8), (-87.6, 41.9), (-83.0, 40.0), (-84.5, 39.1), (-90.2, 38.6), (-111.9, 40.8), (-97.5, 35.5),
          (-80.0, 40.4), (-93.3, 44.9), (-104.9, 39.7), (-118.2, 34.0), (-122.4, 37.8), (-75.2, 39.9), (-73.9, 40.7), (-95.4, 29.8)]
def bigmap(cv, t, D, E):
    yr, cnt = ev(E, "y1964"), ev(E, "c600")
    up = us_path()
    shaded_path(cv, up, (70, 72, 82), (28, 29, 35), rw=3.5, sweep=(t * .35) % 1.6 - .2)
    cv.save(); cv.clipPath(up, doAntiAlias=True)
    for y in range(400, 800, 30): cv.drawLine(0, y, W, y, paint(WHITE, 14, 1.2))
    cv.restore()
    home = proj(*CITIES[0])
    # travel arcs from Corbin
    for i, c in enumerate(CITIES[1:]):
        k = (t - 0.1 - i * 0.18) / 0.5
        if k <= 0: continue
        p1 = proj(*c)
        pth, end = arc_path(home, p1, 60 + abs(p1[0] - home[0]) * .25, ease_out(k))
        cv.drawPath(pth, dash_paint(ACC, 230, 3.5, 10, 8)); cv.drawPath(pth, paint(ACC, 70, 6, blur=6))
        if k >= 1:
            cv.drawCircle(*p1, 9, paint(ACC, 160, blur=8)); cv.drawCircle(*p1, 6, paint(ACC)); cv.drawCircle(*p1, 6, paint(WHITE, 255, 2))
    # many small pins filling in after "1964"
    rng = np.random.default_rng(11)
    b = up.getBounds(); n_on = int(140 * ease_out(clamp((t - cnt) / 1.4)))
    pins = []
    while len(pins) < 140:
        x, y = b.left() + rng.random() * b.width(), b.top() + rng.random() * b.height()
        if up.contains(x, y): pins.append((x, y))
    for x, y in pins[:n_on]:
        cv.drawCircle(x, y, 4.5, paint(ACC, 140, blur=5)); cv.drawCircle(x, y, 3, paint((255, 200, 196)))
    face_icon(cv, home[0], home[1] - 28, 18, old=True, glow=True)
    pill(cv, "1964", 360, 830, 40, k=(t - yr) / 0.3)
    v = int(600 * ease_out(clamp((t - cnt) / 1.2)))
    if t > cnt:
        text(cv, f"{v}+", 280, 1000, 120, ACC, glow=22)
        text(cv, "RESTAURANTS", 280, 1060, 36, WHITE)
    floor(cv, 1200)
    def actors():
        hero(cv, 600, 1200, t, 0.92, old=True, pose=pose_idle(t) | dict(ra=(2.6 + .08 * math.sin(t * 3), 0.1)), look=(-1, -1), face=-1)
    reflect(cv, actors, 1200); actors()

# ======================= L. $2 MILLION =======================
def million(cv, t, D, E):
    two = ev(E, "two")
    # rotating light rays
    cv.save(); cv.translate(360, 620); cv.rotate(t * 8)
    for i in range(12):
        p = skia.Path(); p.moveTo(0, 0); p.lineTo(700, -60); p.lineTo(700, 60); p.close()
        cv.save(); cv.rotate(i * 30); pp = paint((255, 245, 230), 16, blur=10); pp.setBlendMode(skia.BlendMode.kPlus); cv.drawPath(p, pp); cv.restore()
    cv.restore()
    floor(cv, 1120)
    def actors():
        # briefcase opening with cash
        op = ease_back((t - 0.1) / 0.5)
        shaded_rect(cv, 170, 900, 550, 1120, 16, sweep=(t * .5) % 1.6 - .2)
        cv.drawLine(310, 900, 310, 860, paint(WHITE, 255, 7)); cv.drawLine(410, 900, 410, 860, paint(WHITE, 255, 7)); cv.drawLine(310, 860, 410, 860, paint(WHITE, 255, 7))
        for i in range(5):
            kk = clamp((t - 0.2 - i * 0.1) / 0.3)
            if kk <= 0: continue
            y = 900 - 26 * i * ease_back(kk) - 10
            shaded_rect(cv, 210 + (i % 2) * 10, y - 22, 510 - (i % 2) * 10, y, 4, top=(210, 212, 216), bot=(130, 132, 140), rw=2)
            text(cv, "$", 360, y - 3, 22, ACC_D, shadow=False)
        hero(cv, 625, 1120, t, 0.95, old=True, la=(2.6 + .2 * math.sin(t * 8), 0.3), ra=(2.6 + .2 * math.sin(t * 8 + 1), 0.3), look=(-1, -1), face=-1,
             pose=dict(bob=abs(math.sin(t * 8)) * 14))
    reflect(cv, actors, 1120); actors()
    v = 2_000_000 * ease_out(clamp((t - two) / 0.9))
    if t > two - 0.1:
        sc = ease_back((t - two + 0.1) / 0.3)
        cv.save(); cv.translate(360, 700); cv.scale(sc, sc)
        text(cv, f"${v:,.0f}", 0, 0, 104, ACC, glow=24)
        cv.restore()
    else:
        tag(cv, "COMPANY SOLD", 360, 690, 40, k=(t - 0.05) / 0.3)

# ======================= M. NAME CARD =======================
def namecard(cv, t, D, E):
    nm = ev(E, "name")
    lib.FULL = t >= nm
    spotlight(cv, 360, t, top=380, bottom=1150, spread=260, inten=1.2 + 0.8 * clamp(1 - (t - nm) / 0.6) * (t >= nm))
    floor(cv, 1150)
    def actors():
        hero(cv, 360, 1150, t, 1.1, old=True, pose=pose_idle(t) | dict(la=(0.3, 1.9), ra=(0.3, 1.9)), look=(0, 0))
    reflect(cv, actors, 1150); actors()
    fl = clamp(1 - (t - nm) / 0.45) * (t >= nm)
    if fl > 0:   # reveal flash + sparkles around him
        cv.drawCircle(360, 900, 260, paint(WHITE, 170 * fl, blur=60))
        for i in range(14):
            a_ = i / 14 * 2 * math.pi; r_ = 120 + 260 * (1 - fl)
            cv.drawCircle(360 + r_ * math.cos(a_), 880 + r_ * math.sin(a_) * .8, 5 * fl + 1, paint(WHITE, 255 * fl))
    k = ease_back((t - nm) / 0.35)
    if k > 0:
        cv.save(); cv.translate(360, 560); cv.scale(k, k)
        r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-320, -120, 320, 110), 26, 26)
        cv.drawRRect(r, paint(ACC, 150, blur=30)); cv.drawRRect(r, paint(ACC))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-312, -112, 312, -60), 20, 20), paint((255, 255, 255), 30))
        text(cv, "COLONEL", 0, -48, 46, (255, 225, 220), shadow=False)
        text(cv, "HARLAND SANDERS", 0, 34, 56, WHITE, shadow=True)
        cv.restore()
        tag(cv, "FOUNDER OF KFC", 360, 735, 30, k=(t - nm - 0.35) / 0.3)

# ======================= N. LESSON: timeline 20 -> 65 =======================
def lesson(cv, t, D, E):
    a20, a65, late = ev(E, "a20"), ev(E, "a65"), ev(E, "late")
    sun = ease((t - late) / 0.9)
    if sun > 0:
        sh = skia.GradientShader.MakeRadial((360, 1000), 700 * (0.5 + 0.5 * sun), [col((255, 220, 210), 150 * sun), col(ACC, 90 * sun), col(BGC, 0)], [0, .35, 1])
        cv.drawPaint(skia.Paint(Shader=sh))
    Y = 1000
    x_of = lambda age: 70 + (age - 10) * 7.6
    shaded_rect(cv, 40, Y - 8, 680, Y + 14, 10, rw=2.5)
    for age in range(10, 91, 10):
        cv.drawLine(x_of(age), Y + 14, x_of(age), Y + 34, paint(WHITE, 200, 3))
        text(cv, str(age), x_of(age), Y + 72, 28, (180, 180, 190), font=FONT_M, shadow=False)
    text(cv, "AGE", 360, Y + 120, 26, (150, 150, 160), font=FONT_M, shadow=False)
    # 20 marker (dim, crossed out)
    k20 = ease_back((t - a20) / 0.3)
    if k20 > 0:
        cv.drawCircle(x_of(20), Y + 3, 22 * k20, paint((120, 120, 130))); cv.drawCircle(x_of(20), Y + 3, 22 * k20, paint(WHITE, 255, 3))
        xmark(cv, x_of(20), Y - 70, 30, (t - a20 - 0.35) / 0.3, w=10)
    # glowing marker travels to 65
    mv = ease((t - a65 + 0.2) / 0.9)
    age_now = lerp(20, 65, mv)
    mx = x_of(age_now)
    if t > a65 - 0.2:
        cv.drawCircle(mx, Y + 3, 30, paint(ACC, 170, blur=16)); cv.drawCircle(mx, Y + 3, 22, paint(ACC)); cv.drawCircle(mx, Y + 3, 22, paint(WHITE, 255, 3))
        if mv >= 1: pill(cv, "65", mx, Y - 455, 40, k=(t - a65 - 0.7) / 0.3)
    walking = 0 < mv < 1
    hx = mx if t > a65 - 0.2 else x_of(20) + 0
    P = pose_walk(t, 7, .4) if walking else pose_idle(t)
    if t > late: P = P | dict(ra=(2.9, 0.1))
    def actors():
        hero(cv, hx, Y - 10, t, 1.15, old=True, pose=P, look=(0, -1) if t > late else (1, 0))
    actors()
    beam(cv, 360, 380, hx, Y - 10, 30, 160, t, 50 + 40 * sun)
    dust(cv, t, (60, 420, 660, 980), 40, amp=0.6 + sun)

SCENES = dict(hook=hook, empire=empire, childhood=childhood, failures=failures, station=station, highway=highway,
              auction=auction, check=check, road=road, rejections=rejections, bigmap=bigmap, million=million,
              namecard=namecard, lesson=lesson)
