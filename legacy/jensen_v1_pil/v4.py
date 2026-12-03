import os, re, sys, math, random, subprocess, bisect
from PIL import Image, ImageDraw, ImageFilter
import short2 as S
import v2
from short2 import (W, H, FPS, GREEN, WHITE, RED, GREY, GROUND, BG, font, FONT, MONO, ease,
                    glow_comp, cam, stick, chip, ground_line, beam, tag, sign_box, new_layer)
from v2 import network, fade, C, REV

G, Wt, R = S.G, S.Wt, S.R
EV = {}   # scene-relative event times (output seconds), filled by the sync step
def ev(k, d=0.0):
    return EV.get(k, d)

def flash(img, col=(255, 255, 255), a=90):
    return Image.alpha_composite(img, Image.new("RGBA", (W, H), col + (a,)))

def bubble(ld, x, y, text, col=WHITE, size=30, tail=(-1, 1), fg=None):
    f = font(FONT, size)
    b = ld.textbbox((0, 0), text, font=f)
    tw, th = b[2] - b[0], b[3] - b[1]
    x0, y0, x1, y1 = x - tw / 2 - 16, y - th / 2 - 12, x + tw / 2 + 16, y + th / 2 + 14
    ld.rounded_rectangle((x0, y0, x1, y1), radius=14, outline=col, width=3, fill=(8, 8, 8))
    tx = x + tail[0] * 18
    ld.polygon([(tx - 10, y1 - 1), (tx + 10, y1 - 1), (tx + tail[0] * 6 - tail[0] * 22, y1 + 22)], fill=(8, 8, 8), outline=col)
    ld.line((tx - 9, y1 - 1, tx + 9, y1 - 1), fill=(8, 8, 8), width=4)
    ld.text((x - tw / 2 - b[0], y - th / 2 - b[1]), text, font=f, fill=fg or col)

def suit(ld, x, ground, s=0.8, col=WHITE, arms=(0.3, -0.3), look=0.0, down=0.0, case=True, legs=(0.25, -0.25)):
    hands = stick(ld, x, ground, s, col=col, arms=arms, look=look, down=down, legs=legs)
    neck = ground - 85 * s - 80 * s
    ld.polygon([(x - 6 * s, neck + 6), (x + 6 * s, neck + 6), (x + 3 * s, neck + 40 * s), (x, neck + 48 * s), (x - 3 * s, neck + 40 * s)],
               fill=col)
    if case:
        S.suitcase(ld, hands[1][0], hands[1][1], 0.55 * s / 0.8, col=col)
    return hands

def monitor(ld, cx, cy, w=300, h=210, col=WHITE):
    ld.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=10, outline=col, width=5)
    ld.line((cx, cy + h / 2, cx, cy + h / 2 + 40), fill=col, width=5)
    ld.line((cx - 60, cy + h / 2 + 40, cx + 60, cy + h / 2 + 40), fill=col, width=5)

def cube(ld, cx, cy, size, ang, col, w=4):
    pts = []
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1):
                x1 = x * math.cos(ang) - z * math.sin(ang); z1 = x * math.sin(ang) + z * math.cos(ang)
                y1 = y * math.cos(0.5) - z1 * math.sin(0.5); z2 = y * math.sin(0.5) + z1 * math.cos(0.5)
                pts.append((cx + x1 * size, cy + y1 * size))
    for i in range(8):
        for j in range(i + 1, 8):
            if bin(i ^ j).count("1") == 1:
                ld.line((*pts[i], *pts[j]), fill=col, width=w)

def bulb(ld, cx, cy, k=1.0):
    r = 34
    ld.ellipse((cx - r, cy - r, cx + r, cy + r), outline=GREEN, width=5)
    ld.rectangle((cx - 16, cy + r - 2, cx + 16, cy + r + 18), outline=GREEN, width=4)
    for i in range(8):
        a = -math.pi / 2 + (i - 3.5) * 0.4
        r1, r2 = r + 14, r + 14 + 26 * k
        ld.line((cx + r1 * math.cos(a), cy + r1 * math.sin(a), cx + r2 * math.cos(a), cy + r2 * math.sin(a)), fill=GREEN, width=4)

def gpu(ld, x, y, s=1.0, col=WHITE, on=False):
    w, h = 210 * s, 90 * s
    ld.rounded_rectangle((x, y, x + w, y + h), radius=8, outline=col, width=4)
    for fx in (x + w * 0.3, x + w * 0.7):
        r = 30 * s
        ld.ellipse((fx - r, y + h / 2 - r, fx + r, y + h / 2 + r), outline=GREEN if on else col, width=3)
        ld.line((fx - r * 0.7, y + h / 2, fx + r * 0.7, y + h / 2), fill=GREEN if on else col, width=2)
        ld.line((fx, y + h / 2 - r * 0.7, fx, y + h / 2 + r * 0.7), fill=GREEN if on else col, width=2)
    for i in range(10):
        ld.line((x + 20 + i * 15 * s, y + h, x + 20 + i * 15 * s, y + h + 10 * s), fill=col, width=2)

# ---------------- scenes ----------------
def lag(lt):  # he noticed something: games going 3D, computers lag
    img = BG.copy()
    l, ld = new_layer()
    ground_line(ld)
    monitor(ld, 470, 640, 300, 220)
    ld.rectangle((380, 880, 560, 900), outline=WHITE, width=4)  # desk
    ld.line((400, 900, 400, GROUND), fill=WHITE, width=4); ld.line((540, 900, 540, GROUND), fill=WHITE, width=4)
    stick(ld, 600, GROUND, 0.8, col=WHITE, arms=(-0.9, -0.7), look=-0.6, sit=False)
    stick(ld, 160, GROUND, 1.0, arms=(0.2, -0.2), look=0.7)
    t3d = ev('lag_3d', 1.0)
    tlag = ev('lag_lag', 2.0)
    if lt > t3d:
        stepped = math.floor((lt - t3d) * 2.5) / 2.5 if lt > tlag else (lt - t3d)
        jit = random.Random(int(lt * 12)).randint(-12, 12) if lt > tlag else 0
        cube(ld, 470 + jit, 630, 55, stepped * 2.2, GREEN if lt <= tlag else (160, 160, 160))
        if lt > tlag:
            rnd = random.Random(int(lt * 10))
            for _ in range(4):
                gy = rnd.randint(545, 730)
                ld.rectangle((330, gy, 610, gy + rnd.randint(3, 9)), fill=(120, 120, 120))
            if int((lt - tlag) * 5) % 2 == 0:
                tag(ld, 470, 470, "LAG", bg=RED, fg=(10, 10, 10), size=44)
    else:
        ld.text((420, 610), "...", font=font(FONT, 40), fill=(150, 150, 150))
    l = cam(l, 1.05 + lt * 0.04, cx=380, cy=760)
    return glow_comp(img, l)

def idea(lt):  # lightbulb -> chip makes game smooth
    img = BG.copy()
    l, ld = new_layer()
    ground_line(ld)
    tchip = ev('idea_chip', 0.8)
    hands = stick(ld, 170, GROUND, 1.0, arms=(0.2, -0.2), look=0.6)
    if lt < tchip + 0.4:
        k = ease(lt / 0.25)
        bulb(ld, 170, 560 - 20 * k, k)
    monitor(ld, 480, 640, 300, 220)
    if lt > tchip:
        k = ease((lt - tchip) / 0.3)
        chip(ld, 480, 930, int(60 + 40 * k), GREEN, w=4)
        ld.line((480, 870, 480, 770), fill=GREEN, width=4)
        cube(ld, 480, 630, 60, lt * 3.0, GREEN)
    else:
        cube(ld, 480, 630, 55, math.floor(lt * 2.5) / 2.5 * 2.2, (150, 150, 150))
    img2 = glow_comp(img, l)
    if tchip <= lt < tchip + 0.1:
        img2 = flash(img2, (210, 255, 220), 100)
    return img2

def crazy(lt):  # presents the idea, everyone confused
    img = BG.copy()
    img = beam(img, 200, 26, 50, 220)
    l, ld = new_layer()
    ground_line(ld)
    ld.rectangle((60, 520, 330, 700), outline=WHITE, width=4)  # presentation board
    chip(ld, 195, 610, 90, GREEN, w=3)
    stick(ld, 220, GROUND, 0.95, arms=(-2.3, -0.3), look=0.8)
    xs = [380, 455, 530, 605]
    tc = ev('crazy_word', 2.0)
    for i, x in enumerate(xs):
        suit(ld, x, GROUND, 0.62, arms=((0.3, -0.3) if i != 1 else (0.9, -0.9)), look=-0.6, case=False, down=0.3)
    if lt > tc - 0.1:
        bubble(ld, 470, 470, '"CHIPS ARE FOR GAMES."', size=31)
    l = cam(l, 1.04 + lt * 0.03, cy=800)
    return glow_comp(img, l)

def math_money(lt):  # formulas fly into chip, then years + fortune poured in
    img = BG.copy()
    l, ld = new_layer()
    t2 = ev('math_years', 2.4)
    chip(ld, W // 2, 780, 200, GREEN, w=5)
    rnd = random.Random(3)
    items = ["x²", "∑", "π", "√2", "3.14", "f(x)", "dy/dx", "42", "∫", "e^x", "7×8", "0101"] if lt < t2 else \
            ["$", "$", "$", "$", "$", "$", "$", "$"]
    f = font(FONT, 44)
    for i, it in enumerate(items):
        a = rnd.random() * 2 * math.pi
        sp = 0.7 + rnd.random() * 0.6
        ph = (lt * sp + i / len(items)) % 1.0
        r = 520 * (1 - ph)
        x = W / 2 + r * math.cos(a); y = 780 + r * math.sin(a) * 0.9
        col = WHITE if lt < t2 else GREEN
        try:
            ld.text((x - 20, y - 20), it, font=f, fill=fade(col, min(1, ph * 3)))
        except Exception:
            pass
    if lt > t2:
        yr = 2006 + min(5, int((lt - t2) * 3))
        fm = font(MONO, 90)
        b = ld.textbbox((0, 0), str(yr), font=fm)
        ld.text(((W - (b[2] - b[0])) / 2 - b[0], 470 - b[1]), str(yr), font=fm, fill=WHITE)
    img = glow_comp(img, l, 14)
    if t2 <= lt < t2 + 0.08:
        img = flash(img)
    return img

def board_room(ld, lt, frozen=False, laugh=True):
    # stock line dropping behind
    col = (90, 90, 90) if frozen else WHITE
    ld.rectangle((60, 900, 660, 924), outline=col, width=4)
    xs = [130, 280, 430, 580]
    walk = 0 if frozen else ease((lt - 0.6) / 0.8)
    for i, x in enumerate(xs):
        if i == 3:
            x = x + int(220 * walk)
        shake = 0 if frozen else (0.6 * math.sin(lt * 18) if i == 0 else 0)
        suit(ld, x, 900, 0.85, col=col, arms=((0.9, -0.9) if i == 1 else (0.3, -0.3)), look=(shake if i == 0 else -0.3),
             case=(i == 3), legs=((0.3 * math.sin(lt * 10), -0.3 * math.sin(lt * 10)) if (i == 3 and not frozen) else (0.25, -0.25)))
    return xs

def investors(lt):  # boardroom hates it
    img = BG.copy()
    l, ld = new_layer()
    # red stock line falling behind
    pts = [(60 + i * 30, 380 + i * 9 + 25 * math.sin(i * 1.3)) for i in range(21)]
    n = int(len(pts) * min(1, lt / 1.0)) + 1
    if n > 1:
        ld.line(pts[:n], fill=(150, 40, 40), width=5)
    board_room(ld, lt)
    if lt > 0.15:
        bubble(ld, 300, 560, '"NOBODY ASKED FOR THIS."', size=32)
    if lt > 0.75:
        bubble(ld, 420, 450, '"YOU\'RE BURNING CASH."', size=34, col=RED)
    l = cam(l, 1.02 + lt * 0.05, cy=760)
    return glow_comp(img, l)

def empty(lt):  # almost nobody used it
    img = BG.copy()
    img = beam(img, W / 2, 22, 40, 200)
    l, ld = new_layer()
    ground_line(ld)
    ld.rectangle((300, 860, 420, GROUND), outline=(120, 120, 120), width=4)  # pedestal
    chip(ld, 360, 800, 90, (60, 140, 80), w=3)
    for i in range(5):  # cobweb
        ld.line((40, 300, 40 + 150 * math.cos(i * 0.35), 300 + 150 * math.sin(i * 0.35)), fill=(90, 90, 90), width=2)
    for r in (50, 95, 140):
        ld.arc((40 - r, 300 - r, 40 + r, 300 + r), 0, 90, fill=(90, 90, 90), width=2)
    tx = -80 + lt * 330
    rot = lt * 6
    for k in range(7):  # tumbleweed
        a = rot + k * 0.9
        ld.arc((tx - 45, GROUND - 92 + 4 * math.sin(lt * 9), tx + 45, GROUND - 2), math.degrees(a), math.degrees(a) + 120,
               fill=(160, 140, 110), width=3)
    rnd = random.Random(4)
    for i in range(16):
        bx, by = rnd.randint(150, 570), rnd.randint(500, 980)
        ld.ellipse((bx + 14 * math.sin(lt * 0.8 + i) - 2, by - (lt * 12 + i * 7) % 60 - 2, bx + 14 * math.sin(lt * 0.8 + i) + 2,
                    by - (lt * 12 + i * 7) % 60 + 2), fill=(120, 120, 120))
    l = cam(l, 1.0 + lt * 0.05, cy=800)
    return glow_comp(img, l)

def research(lt):  # 2012: researchers + two gaming cards -> AI brain #1
    img = BG.copy()
    l, ld = new_layer()
    tb = ev('res_crush', 3.0)
    if lt < tb:
        sign_box(ld, W / 2, 420, "2012", col=GREEN, size=44)
        ground_line(ld)
        for i, x in enumerate((110, 230)):
            stick(ld, x, GROUND, 0.8, col=WHITE, glasses=True, arms=(0.9, 0.6), look=0.7)
        plug = ease((lt - 0.6) / 0.6)
        ld.rounded_rectangle((330, 700, 640, 980), radius=12, outline=WHITE, width=5)  # computer case
        for j in range(2):
            gpu(ld, 360 + int(140 * (1 - plug)) * 0, 730 + j * 120 - int(160 * (1 - plug)), 1.1, on=plug >= 1)
        l = cam(l, 1.0 + lt * 0.04, cy=780)
        return glow_comp(img, l)
    t2 = lt - tb
    k = ease(t2 / 0.3)
    # brain
    cx, cy = W / 2, 560
    ld.ellipse((cx - 150, cy - 110, cx + 4, cy + 110), outline=GREEN, width=5)
    ld.ellipse((cx - 4, cy - 110, cx + 150, cy + 110), outline=GREEN, width=5)
    for i in range(4):
        ld.arc((cx - 130 + i * 15, cy - 70 + i * 30, cx - 30, cy - 20 + i * 30), 180, 360, fill=GREEN, width=3)
        ld.arc((cx + 30, cy - 70 + i * 30, cx + 130 - i * 15, cy - 20 + i * 30), 180, 360, fill=GREEN, width=3)
    fa = font(FONT, 54)
    # scoreboard
    rows = [("GPU AI", 1.0, GREEN), ("OTHERS", 0.42, (130, 130, 130)), ("OTHERS", 0.38, (130, 130, 130))]
    fl = font(FONT, 30)
    for i, (name, v, col) in enumerate(rows):
        y = 760 + i * 80
        ld.text((70, y + 4), name, font=fl, fill=col)
        ld.rectangle((230, y, 230 + int(380 * v * k), y + 46), fill=col)
    if t2 > 0.35:
        tag(ld, 620, 700, "#1", size=44)
    sh = S.shake(lt, 10) if 0.3 < t2 < 0.6 else 0
    l = cam(l, 1.0, dx=sh)
    img = glow_comp(img, l, 16)
    if t2 < 0.1:
        img = flash(img, (210, 255, 220), 110)
    return img

def revolution(lt):  # network spreads, then everything flows into his chip
    img = BG.copy()
    l, ld = new_layer()
    tc = ev('rev_chip', 2.0)
    network(ld, seed=11, n=60, shown=int(5 + lt * 40), alpha=0.9 if lt < tc else 0.45, area=(30, 330, W - 30, 1180))
    if lt > tc:
        k = ease((lt - tc) / 0.4)
        rnd = random.Random(11)
        nodes = [(rnd.randint(30, W - 30), rnd.randint(330, 1180)) for _ in range(60)]
        for (x, y) in nodes[:int(60 * k)]:
            ld.line((x, y, W / 2, 760), fill=(60, 170, 90), width=2)
        chip(ld, W // 2, 760, int(120 + 80 * k), GREEN, w=6)
    img = glow_comp(img, l, 14)
    if tc <= lt < tc + 0.1:
        img = flash(img, (210, 255, 220), 100)
    return img

def lesson(lt):  # laughing investors -> frozen; green figure in spotlight; lesson text
    img = BG.copy()
    tf = ev('les_freeze', 2.2)
    tt = ev('les_text', 2.9)
    tu = ev('les_until', 5.0)
    frozen = lt > tf
    if frozen:
        img = beam(img, 360, 40, 60, 230, 1180)
    l, ld = new_layer()
    ld.line((40, 1182, W - 40, 1182), fill=(80, 80, 80), width=3)
    xs = [80, 190, 530, 640]
    for i, x in enumerate(xs):
        suit(ld, x, 1180, 0.6, col=(80, 80, 80) if frozen else WHITE, arms=((0.9, -0.9) if i in (1, 2) else (0.3, -0.3)),
             look=(0.6 if i < 2 else -0.6), case=False)
    stick(ld, 360, 1180, 1.05, jacket=True, arms=(0.25, -0.25), legs=(0.2, -0.2), col=GREEN if frozen else (60, 140, 80))
    if lt > tt:
        lines = ["BEING EARLY", "LOOKS EXACTLY", "LIKE BEING", "WRONG"]
        f = font(FONT, 70)
        for i, ln in enumerate(lines):
            if lt > tt + i * 0.28:
                col = RED if ln == "WRONG" else WHITE
                b = ld.textbbox((0, 0), ln, font=f)
                ld.text(((W - (b[2] - b[0])) / 2 - b[0], 330 + i * 86 - b[1]), ln, font=f, fill=col)
    if lt > tu:
        f2 = font(FONT, 86)
        txt = "UNTIL IT DOESN'T."
        b = ld.textbbox((0, 0), txt, font=f2)
        sc = min(1, (W - 60) / (b[2] - b[0]))
        f2 = font(FONT, int(86 * sc))
        b = ld.textbbox((0, 0), txt, font=f2)
        ld.text(((W - (b[2] - b[0])) / 2 - b[0], 720 - b[1]), txt, font=f2, fill=GREEN)
    img = glow_comp(img, l)
    if tu <= lt < tu + 0.12:
        img = flash(img, (210, 255, 220), 130)
    if tf <= lt < tf + 0.08:
        img = flash(img)
    return img

def flop(lt):
    return S.s10(lt)

def stock2(lt):
    v2.STOCK_TAG = "ONE OF EARTH'S MOST VALUABLE"
    return v2.stock(lt)

def bet2(lt):
    REV['untested'] = 999
    return v2.bet(lt)
