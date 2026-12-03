import math, random
from PIL import Image, ImageDraw, ImageFilter
import short2 as S
import v2, v4
from short2 import (W, H, GREEN, WHITE, RED, GROUND, BG, font, FONT, MONO, ease, glow_comp, cam, new_layer, tag, sign_box, beam)

AGE15 = [0.4]
DIM = (55, 55, 55)
DIM2 = (35, 35, 35)

def fade(c, k): return tuple(int(x * k) for x in c)

# ---------------- solid character ----------------
_old_stick = S.stick
def stick(ld, x, ground, s=1.0, col=GREEN, w=6, arms=(0.35, -0.35), legs=(0.3, -0.3),
          look=0.0, down=0.0, apron=False, glasses=False, jacket=False, sit=False):
    lw = max(4, int(w * 1.35 * max(0.7, s)))
    r = 54 * s
    leg = 0 if sit else 88 * s
    torso = 84 * s
    hip_y = ground - leg
    neck_y = hip_y - torso
    hx, hy = x, neck_y - r + 4 * s * down
    body_fill = fade(col, 0.22)
    # legs (behind torso)
    if not sit:
        for a in legs:
            fx, fy = x + leg * math.sin(a), hip_y + leg * math.cos(a)
            ld.line((x, hip_y - 6 * s, fx, fy), fill=col, width=lw)
            sg = 1 if a >= 0 else -1
            ld.ellipse((fx + sg * 8 * s - 11 * s, fy - 6 * s, fx + sg * 8 * s + 11 * s, fy + 4 * s), fill=col)
    else:
        ld.line((x, hip_y - 4, x + 58 * s, hip_y - 4), fill=col, width=lw)
        ld.line((x + 58 * s, hip_y - 4, x + 58 * s, hip_y + 50 * s), fill=col, width=lw)
    # torso capsule
    tw = 25 * s
    if jacket:
        ld.rounded_rectangle((x - tw - 4 * s, neck_y + 2, x + tw + 4 * s, hip_y + 4), radius=int(14 * s), fill=(12, 12, 12), outline=WHITE,
                             width=max(3, int(4 * s)))
        ld.line([(x - tw * 0.7, neck_y + 4), (x, neck_y + 44 * s), (x + tw * 0.7, neck_y + 4)], fill=WHITE, width=max(2, int(3 * s)))
        ld.line((x, neck_y + 44 * s, x, hip_y), fill=col, width=max(2, int(3 * s)))
    else:
        ld.rounded_rectangle((x - tw, neck_y + 2, x + tw, hip_y + 4), radius=int(tw), fill=body_fill, outline=col, width=max(3, int(4 * s)))
    # arms
    sh_y = neck_y + 20 * s
    hands = []
    for a in arms:
        side = 1 if a >= 0 else -1
        sx = x + side * tw * 0.75
        hxp = sx + 78 * s * math.sin(a)
        hyp = sh_y + 78 * s * math.cos(a)
        acol = WHITE if jacket else col
        ld.line((sx, sh_y, hxp, hyp), fill=acol, width=lw + (2 if jacket else 0))
        if jacket:
            ld.line((sx, sh_y, hxp, hyp), fill=(12, 12, 12), width=max(2, lw - 3))
        ld.ellipse((hxp - 8 * s, hyp - 8 * s, hxp + 8 * s, hyp + 8 * s), fill=col)
        hands.append((hxp, hyp))
    # swap so hands[0] is the right-hand side like the old version (arms[0] was +right)
    hands = [hands[0], hands[1]]
    if apron:
        ld.rounded_rectangle((x - 22 * s, hip_y - 46 * s, x + 22 * s, hip_y + 30 * s), radius=6, outline=WHITE, width=3, fill=(20, 20, 20))
        ld.line((x - 22 * s, hip_y - 46 * s, x, neck_y + 8), fill=WHITE, width=3)
        ld.line((x + 22 * s, hip_y - 46 * s, x, neck_y + 8), fill=WHITE, width=3)
    # head
    ld.ellipse((hx - r, hy - r, hx + r, hy + r), fill=(6, 6, 6), outline=col, width=max(4, int(6 * s)))
    ld.arc((hx - r * 0.75, hy - r * 0.75, hx + r * 0.75, hy + r * 0.75), 200, 250, fill=fade(col, 0.6), width=max(2, int(3 * s)))
    ey = hy + 4 * s + 12 * s * down
    for dx in (-18, 18):
        ex = hx + (dx + 14 * look) * s
        ld.ellipse((ex - 7 * s, ey - 9 * s, ex + 7 * s, ey + 9 * s), fill=col)
        ld.ellipse((ex - 2 * s + 2 * s, ey - 6 * s, ex + 2 * s + 2 * s, ey - 2 * s), fill=(6, 6, 6))
        if glasses:
            ld.ellipse((ex - 15 * s, ey - 13 * s, ex + 15 * s, ey + 13 * s), outline=WHITE, width=3)
    if glasses:
        ld.line((hx - 3 * s + 14 * look * s, ey, hx + 3 * s + 14 * look * s, ey), fill=WHITE, width=3)
    for a, L in ((-0.45, 24), (-0.1, 30), (0.25, 22)):
        bx = hx + r * math.sin(a); by = hy - r * math.cos(a)
        ld.line((bx, by, bx + L * s * math.sin(a + 0.35), by - L * s), fill=col, width=max(3, int(5 * s)))
    return hands

def install():
    S.stick = stick
    v2.stick = stick
    v4.stick = stick

# ---------------- environment helpers ----------------
def floor_grid(ld, y0=GROUND, vx=W / 2, col=DIM2):
    for i in range(-8, 9):
        ld.line((vx + i * 40, y0, vx + i * 160, H), fill=col, width=2)
    yy = y0
    step = 18
    while yy < H:
        ld.line((0, yy, W, yy), fill=col, width=2)
        step *= 1.35; yy += step

def lamp(ld, x, y_top, col=WHITE):
    ld.line((x, max(0, y_top - 70), x, y_top), fill=col, width=3)
    ld.polygon([(x - 46, y_top + 46), (x + 46, y_top + 46), (x + 18, y_top), (x - 18, y_top)], outline=col)
    ld.line((x - 46, y_top + 46, x + 46, y_top + 46), fill=col, width=4)

def puddle(ld, x, y, w, col=(90, 90, 90)):
    ld.ellipse((x - w, y - 8, x + w, y + 8), outline=col, width=2)

# ---------------- improved scenes ----------------
def bathroom(lt, counter=False):
    img = BG.copy()
    img = beam(img, 260, 34, 40, 240)
    l, ld = new_layer()
    # back wall tiles
    for yy in range(420, GROUND, 46):
        ld.line((0, yy, W, yy), fill=DIM2, width=2)
    for xx in range(0, W, 46):
        ld.line((xx, 420, xx, GROUND), fill=DIM2, width=2)
    ld.line((0, 420, W, 420), fill=DIM, width=3)
    floor_grid(ld, GROUND, 360)
    ld.line((0, GROUND, W, GROUND), fill=(110, 110, 110), width=3)
    lamp(ld, 260, 350)
    # stalls on the right
    for i, sx in enumerate((420, 520, 620)):
        ld.rectangle((sx, 560, sx + 8, GROUND), outline=WHITE, width=3)
        if i < 2:
            # open door ajar
            ld.polygon([(sx + 8, 580), (sx + 60, 600), (sx + 60, GROUND - 40), (sx + 8, GROUND - 10)], outline=(170, 170, 170))
    ld.line((420, 560, W, 560), fill=WHITE, width=3)
    # toilets inside stalls
    for tx in (468, 568, 668):
        ld.rectangle((tx - 4, GROUND - 130, tx + 40, GROUND - 82), outline=WHITE, width=3)
        ld.ellipse((tx - 34, GROUND - 92, tx + 40, GROUND - 66), outline=WHITE, width=3)
        ld.polygon([(tx - 28, GROUND - 78), (tx + 34, GROUND - 78), (tx + 18, GROUND), (tx - 8, GROUND)], outline=WHITE)
    # mirror + sink on the left
    ld.rounded_rectangle((40, 470, 150, 600), radius=10, outline=(170, 170, 170), width=3)
    ld.line((60, 490, 90, 520), fill=(90, 90, 90), width=2)
    ld.rectangle((30, 640, 160, 664), outline=WHITE, width=3)
    ld.line((95, 664, 95, GROUND), fill=WHITE, width=3)
    # bucket
    ld.polygon([(330, GROUND - 80), (400, GROUND - 80), (390, GROUND), (340, GROUND)], outline=WHITE)
    ld.arc((330, GROUND - 120, 400, GROUND - 40), 200, 340, fill=WHITE, width=3)
    for i in range(3):
        ld.arc((338 + i * 6, GROUND - 86, 392 - i * 6, GROUND - 74), 0, 180, fill=(120, 170, 200), width=2)
    # kid mopping
    m = math.sin(lt * 6.5)
    hands = stick(ld, 200, GROUND, 1.05, arms=(0.75 + 0.25 * m, 0.95 + 0.25 * m), down=0.6, look=0.5)
    hx, hy = hands[0]
    mx = 300 + 46 * m
    ld.line((hx, hy - 50, mx, GROUND - 16), fill=WHITE, width=5)
    for i in range(-4, 5):
        ld.line((mx, GROUND - 16, mx + i * 8 + 4 * m, GROUND + 2), fill=WHITE, width=3)
    puddle(ld, 290, GROUND + 18, 70)
    puddle(ld, 250, GROUND + 50, 40, (70, 70, 70))
    rnd = random.Random(7)
    for i in range(5):
        sx, sy = rnd.randint(440, 700), rnd.randint(840, 990)
        sz = 3 + 7 * (0.5 + 0.5 * math.sin(lt * 4 + i * 1.9))
        ld.line((sx - sz, sy, sx + sz, sy), fill=WHITE, width=2); ld.line((sx, sy - sz, sx, sy + sz), fill=WHITE, width=2)
    if counter:
        day = 1 + int(min(1, lt / 2.0) * 364)
        tag(ld, 560, 470, f"DAY {day}", bg=(235, 235, 235), size=34)
    l = cam(l, 1.04 + lt * 0.05, cx=300, cy=860)
    return glow_comp(img, l)

def toilets_hook(lt): return bathroom(lt, counter=False)
def toilets_daily(lt): return bathroom(lt, counter=True)

def airport(lt):
    img = BG.copy()
    l, ld = new_layer()
    # departures board
    ld.rectangle((60, 335, 380, 425), outline=WHITE, width=3, fill=(10, 10, 10))
    fm = font(MONO, 26)
    ld.text((76, 344), "DEPARTURES", font=fm, fill=(150, 150, 150))
    rnd = random.Random(int(lt * 10))
    dest = "USA" if lt > 0.7 else "".join(rnd.choice("ABCDEFGHJKLMNPRSTUVWXYZ") for _ in range(3))
    ld.text((76, 382), f"GATE 7   {dest}", font=fm, fill=GREEN if lt > 0.7 else WHITE)
    # big window with mullions
    x0, y0, x1, y1 = 40, 455, 680, 880
    ld.rectangle((x0, y0, x1, y1), outline=WHITE, width=5)
    for xm in (253, 467):
        ld.line((xm, y0, xm, y1), fill=WHITE, width=5)
    ld.line((x0, y0 + 300, x1, y0 + 300), fill=(120, 120, 120), width=3)
    # runway lights
    for i in range(9):
        lx = 70 + i * 70
        ld.ellipse((lx - 4, y0 + 330, lx + 4, y0 + 338), fill=(200, 200, 120))
    # stars
    rs = random.Random(5)
    for _ in range(25):
        ld.point((rs.randint(x0 + 10, x1 - 10), rs.randint(y0 + 10, y0 + 280)), fill=(150, 150, 150))
    # plane taking off through the window
    p = ease(lt / 2.2)
    px = 120 + 520 * p
    py = y0 + 300 - 220 * p
    ang = -0.32
    def tr(dx, dy, s=1.15):
        return (px + (dx * math.cos(ang) - dy * math.sin(ang)) * s, py + (dx * math.sin(ang) + dy * math.cos(ang)) * s)
    body = [(-95, 0), (-75, -12), (70, -12), (100, 0), (70, 12), (-75, 12)]
    ld.polygon([tr(*q) for q in body], outline=WHITE)
    ld.polygon([tr(*q) for q in [(-5, -12), (25, -62), (42, -62), (28, -12)]], outline=WHITE)
    ld.polygon([tr(*q) for q in [(-5, 12), (25, 58), (42, 58), (28, 12)]], outline=WHITE)
    ld.polygon([tr(*q) for q in [(-88, -2), (-100, -40), (-84, -40), (-68, -9)]], outline=WHITE)
    for i in range(6):
        ld.ellipse((*tr(-50 + i * 20, -3, 1.15), *[c + 5 for c in tr(-50 + i * 20, -3, 1.15)]), fill=(200, 200, 120))
    # floor + seats
    ld.line((0, GROUND, W, GROUND), fill=(110, 110, 110), width=3)
    floor_grid(ld, GROUND, 360)
    for sx in (70, 150):
        ld.rounded_rectangle((sx, GROUND - 90, sx + 66, GROUND - 60), radius=6, outline=(170, 170, 170), width=3)
        ld.rectangle((sx, GROUND - 150, sx + 12, GROUND - 60), outline=(170, 170, 170), width=3)
        ld.line((sx + 33, GROUND - 60, sx + 33, GROUND), fill=(170, 170, 170), width=3)
    # kid with suitcase looking at the plane
    walk = math.sin(lt * 8) if lt < 1.2 else 0
    kx = 420 + min(lt, 1.2) * 40
    hands = stick(ld, kx, GROUND, 1.0, arms=(0.2 + 0.1 * walk, -0.25), legs=(0.28 * walk, -0.28 * walk), look=-0.3 + 0.6 * p, down=-0.3)
    hx, hy = hands[0]
    ld.rounded_rectangle((hx - 36, hy + 8, hx + 36, hy + 78), radius=8, outline=WHITE, width=4)
    ld.rectangle((hx - 12, hy - 4, hx + 12, hy + 8), outline=WHITE, width=3)
    for wx in (hx - 24, hx + 24):
        ld.ellipse((wx - 6, hy + 78, wx + 6, hy + 90), outline=WHITE, width=2)
    l = cam(l, 1.02 + lt * 0.04, cx=360, cy=720)
    return glow_comp(img, l)

def dennys(lt):
    img = BG.copy()
    l, ld = new_layer()
    # back wall + order window
    ld.line((0, 455, W, 455), fill=DIM, width=3)
    sign_box(ld, W / 2, 395, "DENNY'S", col=WHITE, size=36)
    ld.rectangle((380, 470, 680, 610), outline=WHITE, width=4)
    ld.line((380, 540, 680, 540), fill=(120, 120, 120), width=2)
    fs = font(FONT, 22)
    ld.text((400, 488), "ORDER UP", font=fs, fill=(170, 170, 170))
    ld.ellipse((620, 500, 650, 520), outline=WHITE, width=3)  # bell
    for i, tx in enumerate((410, 470, 530, 590)):  # order tickets
        ld.rectangle((tx, 550, tx + 40, 600), outline=(170, 170, 170), width=2)
        for j in range(3):
            ld.line((tx + 6, 560 + j * 12, tx + 34, 560 + j * 12), fill=(110, 110, 110), width=2)
    lamp(ld, 120, 420)
    # counter + sink
    ld.rectangle((250, GROUND - 200, 700, GROUND), outline=WHITE, width=5)
    for xx in range(250, 700, 40):
        ld.line((xx, GROUND - 190, xx, GROUND - 10), fill=DIM2, width=2)
    ld.rectangle((290, GROUND - 230, 470, GROUND - 196), outline=WHITE, width=4)
    ld.line((380, GROUND - 300, 380, GROUND - 236), fill=WHITE, width=4)
    ld.line((380, GROUND - 300, 410, GROUND - 300), fill=WHITE, width=4)
    if int(lt * 8) % 2 == 0:
        ld.line((408, GROUND - 296, 408, GROUND - 236), fill=(120, 170, 200), width=2)
    # checkered floor
    for i in range(0, W, 48):
        for j, yy in enumerate(range(GROUND, GROUND + 96, 48)):
            if (i // 48 + j) % 2 == 0:
                ld.rectangle((i, yy, i + 48, yy + 48), outline=DIM, width=2)
    m = math.sin(lt * 8)
    hands = stick(ld, 175, GROUND, 1.1, arms=(1.3 + 0.15 * m, 1.1 - 0.15 * m), apron=True, look=0.7, down=0.3)
    n = 4 + int(lt * 5)
    for i in range(n):
        ld.ellipse((520, GROUND - 232 - i * 16, 640, GROUND - 210 - i * 16), outline=WHITE, width=3)
    ld.ellipse((hands[0][0] + 10, GROUND - 252, hands[0][0] + 120, GROUND - 224), outline=GREEN, width=4)
    for i in range(6):
        bx = 300 + ((i * 47 + int(lt * 60)) % 150)
        by = GROUND - 250 - ((i * 31 + int(lt * 90)) % 80)
        ld.ellipse((bx, by, bx + 12, by + 12), outline=(150, 150, 150), width=2)
    for i in range(3):  # steam
        sx = 330 + i * 40
        pts = [(sx + 10 * math.sin(lt * 4 + k + i), GROUND - 250 - k * 22) for k in range(6)]
        ld.line(pts, fill=(80, 80, 80), width=2)
    if lt > AGE15[0]:
        tag(ld, 150, 1050, "AGE 15", size=34)
    l = cam(l, 1.02 + lt * 0.05, cy=800)
    return glow_comp(img, l)
