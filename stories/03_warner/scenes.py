"""#03 Kurt Warner - scenes. Paper cut-out characters/props (stop-motion "boil" at 8 fps) composited
over Blender plates (plates/aisle, plates/stadium) and bright paper backdrops.
Each scene: fn(cv, t, D, E). Canvas 720x1280. Captions (shelf labels) live at y ~790-1000,
so the action sits in y 120-780."""
import math, os, glob, skia, numpy as np
from lib import *

HERE = os.path.dirname(os.path.abspath(__file__))
def ev(E, k, d=99.0): return E.get(k, d)

# ---------------- palette (bright paper world) ----------------
MINT = (204, 228, 216); CREAM = (246, 238, 222); SKY = (150, 206, 236)
INK = (22, 24, 30); KRAFT = (196, 152, 98); KRAFT_D = (150, 108, 62)
APRON = (34, 112, 130); SHIRT = (214, 222, 232); JEANS = (52, 74, 112); SKIN = (236, 194, 162)
HAIR = (204, 168, 96); GREYP = (150, 156, 166); GOLD = (255, 196, 40); TURF = (72, 170, 92)
PAPER_W = (252, 252, 248)

def boil(t, amp=1.0, seed=0):
    """stop-motion jitter: changes 8x per second"""
    k = int(math.floor(t * 8)) + seed * 97
    r = np.random.default_rng(abs(k) + 11)
    return (r.random() - .5) * 1.6 * amp, (r.random() - .5) * 2.0 * amp, (r.random() - .5) * 2.0 * amp

def shadow_layer(cv, dx=6, dy=9, blur=5, a=90):
    p = skia.Paint(); p.setImageFilter(skia.ImageFilters.DropShadow(dx, dy, blur, blur, col((0, 0, 0), a)))
    cv.saveLayer(None, p)

def ppath(cv, pth, c, edge=5, a=255):
    """paper piece: white cut edge + flat fill"""
    if edge: cv.drawPath(pth, paint(PAPER_W, a, edge * 2))
    cv.drawPath(pth, paint(c, a))

def prect(cv, l, t, r, b, c, rad=6, edge=5, a=255):
    ppath(cv, rrect_path(l, t, r, b, rad), c, edge, a)

def pline(cv, x0, y0, x1, y1, w, c, edge=5):
    cv.drawLine(x0, y0, x1, y1, paint(PAPER_W, 255, w + edge * 2))
    cv.drawLine(x0, y0, x1, y1, paint(c, 255, w))

def label(cv, s, x, y, size, kind="paper", ang=0.0, k=1.0, font=None):
    """in-scene price label (matches the caption style)"""
    if k <= 0: return
    f = font or FONT
    tw = text_w(s, size, f); sc = lerp(1.7, 1.0, ease_back(min(1, k / 0.2), 2.4)) if k < 1 else 1.0
    bg, fg = {"paper": (PAPER_W, INK), "acc": (ACC, INK), "pain": (PAIN, (255, 255, 255)), "gold": (GOLD, INK),
              "ink": (INK, PAPER_W)}[kind]
    cv.save(); cv.translate(x, y); cv.rotate(ang); cv.scale(sc, sc)
    r = skia.Rect.MakeLTRB(-tw / 2 - 18, -size * .88, tw / 2 + 18, size * .3)
    cv.drawRect(r.makeOffset(5, 8), paint((0, 0, 0), 70, blur=6))
    cv.drawRect(r, paint(bg))
    text(cv, s, 0, 0, size, fg, shadow=False, font=f)
    cv.restore()

# ---------------- cached backdrops ----------------
_C = {}
def grain_bg(c_top, c_bot, key, spots=1600):
    if key in _C: return _C[key]
    s = skia.Surface(W + 240, H + 240); c = s.getCanvas()
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, H + 240)], [col(c_top), col(c_bot)])))
    rng = np.random.default_rng(len(key))
    for _ in range(spots):
        x, y = rng.random() * (W + 240), rng.random() * (H + 240)
        c.drawCircle(x, y, 0.8 + rng.random() * 1.2, paint((0, 0, 0) if rng.random() < .5 else (255, 255, 255), 10 + rng.random() * 12))
    for _ in range(9):   # soft paper fibres
        x, y = rng.random() * (W + 240), rng.random() * (H + 240)
        c.drawOval(skia.Rect.MakeXYWH(x, y, 200 + 200 * rng.random(), 40 + 60 * rng.random()), paint((255, 255, 255), 16, blur=24))
    _C[key] = s.makeImageSnapshot(); return _C[key]

def backdrop(cv, c_top, c_bot, key):
    cv.drawImage(grain_bg(c_top, c_bot, key), -120, -120)

PLATE_DIR = os.path.join(HERE, "plates_hq") if os.path.isdir(os.path.join(HERE, "plates_hq")) else os.path.join(HERE, "plates")
_PL = {}
def _plate_img(p):
    img = _C.get(p)
    if img is None:
        if len(_C) > 60: [_C.pop(k) for k in [k for k in list(_C) if k.endswith((".png", ".jpg"))][:40]]
        img = skia.Image.open(p); _C[p] = img
    return img

def _flicker(f): return f % 37 in (3, 4, 9) or f % 53 in (20, 21)    # tube-flicker frames baked into the aisle render

def plate(cv, shot, fi, dark=0.0, tint=None, zoom=1.0):
    """draw Blender plate at fractional frame fi (1-based). Blends the two nearest good frames, so any playback
    speed is smooth (no repeated/skipped-frame judder). Placeholder if not rendered yet."""
    files = _PL.get(shot)
    if files is None or len(files) < 150:
        files = sorted(glob.glob(os.path.join(PLATE_DIR, shot, "f_*.png")) + glob.glob(os.path.join(PLATE_DIR, shot, "f_*.jpg")))
        files = [(int(os.path.basename(p)[2:6]), p) for p in files]
        if shot == "aisle": files = [(n, p) for n, p in files if not _flicker(n)]
        _PL[shot] = files
    if not files:
        backdrop(cv, (60, 70, 74), (190, 196, 192), "ph_" + shot); return
    nums = [n for n, _ in files]
    x = min(max(float(fi), nums[0]), nums[-1])
    import bisect
    j = bisect.bisect_right(nums, x) - 1; j = max(0, min(j, len(nums) - 1))
    k = min(j + 1, len(nums) - 1)
    w = 0.0 if k == j else (x - nums[j]) / (nums[k] - nums[j])
    rect = skia.Rect.MakeLTRB(-60, -107, W + 60, H + 107); smp = skia.SamplingOptions(skia.FilterMode.kLinear)
    cv.save(); cv.translate(360, 520); cv.scale(zoom, zoom); cv.translate(-360, -520)
    cv.drawImageRect(_plate_img(files[j][1]), rect, smp)
    if w > 0.01:
        pp = skia.Paint(); pp.setAlphaf(w)
        cv.drawImageRect(_plate_img(files[k][1]), rect, smp, pp)
    cv.restore()
    if dark: cv.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 200), paint((6, 10, 22), 255 * dark))
    if tint: cv.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 200), paint(tint[0], tint[1]))

def caption_band(cv, a=70):
    """soft paper glow behind the caption zone so labels stay readable on busy plates"""
    cv.drawRect(skia.Rect.MakeLTRB(-200, 760, W + 200, 1060), paint((255, 255, 255), a, blur=40))

# ---------------- the stock boy (paper cut-out) ----------------
def _limb(x0, y0, a1, l1, a2, l2):
    x1 = x0 + l1 * math.sin(a1); y1 = y0 + l1 * math.cos(a1)
    x2 = x1 + l2 * math.sin(a1 + a2); y2 = y1 + l2 * math.cos(a1 + a2)
    return (x1, y1), (x2, y2)

def kid(cv, x, y, s, t, pose=None, face=1, tag="", prop=None, prop_k=0.0, sad=False, look=0.0, sit=False, a=255):
    """paper stock boy, feet at (x, y), ~350px tall at s=1. angles: radians from straight down, + = towards face."""
    P = dict(la=(0.12, 0.25), ra=(-0.1, 0.2), ll=(0.06, 0.0), rl=(-0.06, 0.0), lean=0.0, bob=0.0)
    if pose: P.update(pose)
    if sit: P.update(ll=(1.45, -1.5), rl=(1.35, -1.45))
    j = boil(t, 1.0, int(x) % 7)
    if a < 255: cv.saveLayerAlpha(None, int(a))
    shadow_layer(cv, 6 * face, 10, 4, 70)
    cv.save(); cv.translate(x + j[1] * .6, y - P["bob"] + j[2] * .4); cv.rotate(j[0] * .5 + math.degrees(P["lean"]) * face)
    cv.scale(s * face, s)
    hip = (0, -150)
    # legs (back leg first)
    for k_, c in (("rl", (40, 60, 96)), ("ll", JEANS)):
        a1, a2 = P[k_]
        (kx, ky), (fx, fy) = _limb(hip[0], hip[1], a1, 76, -a2 if not sit else a2, 76)
        pth = skia.Path(); pth.moveTo(*hip); pth.lineTo(kx, ky); pth.lineTo(fx, fy)
        cv.drawPath(pth, paint(PAPER_W, 255, 36)); cv.drawPath(pth, paint(c, 255, 26))
        shoe = rrect_path(fx - 12, fy - 12, fx + 26, fy + 4, 7); ppath(cv, shoe, (32, 32, 38), 4)
    sh = (2, -266)
    def arm(k_, c):
        a1, a2 = P[k_]
        (ex, ey), (hx, hy) = _limb(sh[0], sh[1], a1, 60, a2, 56)
        pth = skia.Path(); pth.moveTo(*sh); pth.lineTo(ex, ey); pth.lineTo(hx, hy)
        cv.drawPath(pth, paint(PAPER_W, 255, 32)); cv.drawPath(pth, paint(c, 255, 22))
        cv.drawCircle(hx, hy, 12, paint(PAPER_W)); cv.drawCircle(hx, hy, 9, paint(SKIN))
        return hx, hy
    bh = arm("ra", (190, 200, 214))                    # back arm
    # torso: shirt + apron + name tag
    prect(cv, -42, -288, 42, -138, SHIRT, 18, 5)
    ap = skia.Path(); ap.moveTo(-34, -236); ap.lineTo(34, -236); ap.lineTo(38, -126); ap.lineTo(-38, -126); ap.close()
    ppath(cv, ap, APRON, 4)
    cv.drawLine(-28, -236, -20, -284, paint(APRON, 255, 7)); cv.drawLine(28, -236, 20, -284, paint(APRON, 255, 7))
    cv.drawLine(-38, -170, 38, -170, paint((24, 88, 104), 255, 4))           # apron pocket seam
    cv.save(); cv.translate(2, -226); cv.scale(face, 1)
    cv.drawRect(skia.Rect.MakeLTRB(-22, -12, 22, 16), paint(PAPER_W))
    cv.drawRect(skia.Rect.MakeLTRB(-22, -12, 22, -3), paint((40, 70, 150)))
    if tag: text(cv, tag, 0, 12, 12, INK, shadow=False, font=FONT_M)
    cv.restore()
    # neck + head
    cv.drawRect(skia.Rect.MakeLTRB(-10, -300, 12, -282), paint(SKIN))
    hx0, hy0 = 4 + look * 4, -330
    cv.drawCircle(hx0, hy0, 49, paint(PAPER_W)); cv.drawCircle(hx0, hy0, 44, paint(SKIN))
    hair = skia.Path(); hair.moveTo(hx0 - 46, hy0 - 2)
    hair.cubicTo(hx0 - 50, hy0 - 60, hx0 + 40, hy0 - 66, hx0 + 46, hy0 - 14)
    hair.lineTo(hx0 + 30, hy0 - 24); hair.lineTo(hx0 + 14, hy0 - 16); hair.lineTo(hx0 - 4, hy0 - 26); hair.lineTo(hx0 - 30, hy0 - 12); hair.close()
    ppath(cv, hair, HAIR, 3)
    cv.drawCircle(hx0 - 36, hy0 + 2, 9, paint(SKIN)); cv.drawCircle(hx0 - 36, hy0 + 2, 9, paint((200, 160, 130), 255, 2))
    ex = hx0 + 12 + look * 4
    for dx in (0, 22):
        cv.drawCircle(ex + dx, hy0 - 2, 4.6, paint(INK))
        bw = -4 if sad else 0
        cv.drawLine(ex + dx - 6, hy0 - 14 + (bw if dx == 0 else 0), ex + dx + 6, hy0 - 14 + (0 if dx == 0 else bw), paint((120, 90, 50), 255, 3))
    m = skia.Path()
    if sad: m.moveTo(ex + 2, hy0 + 24); m.quadTo(ex + 12, hy0 + 18, ex + 22, hy0 + 24)
    else: m.moveTo(ex + 2, hy0 + 18); m.quadTo(ex + 12, hy0 + 26, ex + 22, hy0 + 18)
    cv.drawPath(m, paint((140, 70, 60), 255, 3.5))
    fh = arm("la", SHIRT)                              # front arm
    # props in local coordinates
    if prop == "box":
        bx, by = fh[0] + 6, fh[1] - 10
        prect(cv, bx - 60, by - 62, bx + 50, by + 18, KRAFT, 4, 5)
        cv.drawRect(skia.Rect.MakeLTRB(bx - 60, by - 30, bx + 50, by - 20), paint((226, 200, 150)))
        cv.drawLine(bx - 50, by - 52, bx - 20, by - 52, paint(KRAFT_D, 255, 3))
    elif prop == "broom":
        ang = prop_k
        tx, ty = fh[0] + 120 * math.sin(ang + 0.5), fh[1] + 150
        pline(cv, fh[0] - 30 * math.sin(ang + 0.5), fh[1] - 90, tx, ty, 8, (170, 120, 70), 3)
        br = skia.Path(); br.moveTo(tx - 34, ty + 30); br.lineTo(tx + 34, ty + 30); br.lineTo(tx + 18, ty - 4); br.lineTo(tx - 18, ty - 4); br.close()
        ppath(cv, br, (232, 196, 90), 3)
    elif prop == "ball":
        football(cv, fh[0] + 6, fh[1] - 14, 0.9, -0.5)
    elif prop == "clip":
        cv.save(); cv.translate(fh[0] + 10, fh[1] - 30); cv.rotate(-12)
        prect(cv, -34, -46, 34, 46, (170, 130, 80), 4, 4); cv.drawRect(skia.Rect.MakeLTRB(-26, -36, 26, 40), paint(PAPER_W))
        for k in range(4): cv.drawLine(-18, -20 + k * 14, 18, -20 + k * 14, paint(GREYP, 255, 3))
        cv.drawRect(skia.Rect.MakeLTRB(-12, -52, 12, -40), paint((120, 124, 132)))
        cv.restore()
    elif prop == "can":
        prect(cv, fh[0] - 16, fh[1] - 46, fh[0] + 18, fh[1] + 4, (60, 150, 90), 4, 4)
        cv.drawRect(skia.Rect.MakeLTRB(fh[0] - 16, fh[1] - 32, fh[0] + 18, fh[1] - 14), paint(CREAM))
    cv.restore(); cv.restore()
    if a < 255: cv.restore()

def football(cv, x, y, s=1.0, ang=0.0):
    cv.save(); cv.translate(x, y); cv.rotate(math.degrees(ang)); cv.scale(s, s)
    b = skia.Path(); b.addOval(skia.Rect.MakeLTRB(-30, -18, 30, 18))
    ppath(cv, b, (150, 84, 44), 4)
    cv.drawLine(-12, 0, 12, 0, paint(PAPER_W, 255, 3))
    for k in range(4): cv.drawLine(-8 + k * 5.3, -5, -8 + k * 5.3, 5, paint(PAPER_W, 255, 2.5))
    cv.restore()

def price_gun(cv, x, y, s=1.0, recoil=0.0):
    cv.save(); cv.translate(x + recoil * 18, y - recoil * 6); cv.rotate(-8 - recoil * 10); cv.scale(s, s)
    shadow_layer(cv)
    body = skia.Path(); body.moveTo(-90, -40); body.lineTo(70, -40); body.quadTo(96, -40, 96, -14); body.lineTo(96, 10)
    body.lineTo(-90, 10); body.close()
    ppath(cv, body, (250, 214, 40), 5)
    grip = skia.Path(); grip.moveTo(20, 8); grip.lineTo(56, 8); grip.lineTo(70, 110); grip.lineTo(34, 110); grip.close()
    ppath(cv, grip, (60, 64, 74), 5)
    cv.drawRect(skia.Rect.MakeLTRB(-60, -30, 30, -4), paint((40, 46, 40)))
    text(cv, "8.88", -15, -9, 22, (120, 255, 150), shadow=False, font=FONT_MONO)
    trig = skia.Path(); trig.moveTo(10, 14); trig.quadTo(-8, 40, 12, 60); ppath(cv, trig, (60, 64, 74), 3)
    cv.drawRect(skia.Rect.MakeLTRB(-104, -34, -86, 4), paint(PAPER_W))         # label roll mouth
    cv.restore(); cv.restore()

def flat_shelves(cv, y0=300, y1=780, seed=3, dim=0.0):
    """frontal shelf unit behind the action (cached)"""
    key = f"shelf{seed}{y0}{y1}"
    if key not in _C:
        s = skia.Surface(W + 240, H); c = s.getCanvas(); c.clear(skia.ColorTRANSPARENT)
        rng = np.random.default_rng(seed)
        c.drawRect(skia.Rect.MakeLTRB(0, y0 - 20, W + 240, y1), paint((176, 186, 190)))
        rows = 4; hh = (y1 - y0) / rows
        PACK = [(214, 60, 50), (250, 180, 30), (50, 110, 200), (240, 240, 230), (60, 160, 90), (240, 120, 40), (130, 70, 170), (40, 170, 180)]
        for r in range(rows):
            yb = y0 + (r + 1) * hh
            x = 6
            while x < W + 230:
                w = rng.choice([30, 38, 46]); h = hh * rng.uniform(.5, .82); cc = PACK[rng.integers(len(PACK))]
                for _ in range(rng.integers(2, 5)):
                    if x > W + 230: break
                    if rng.random() > .08:
                        c.drawRect(skia.Rect.MakeLTRB(x, yb - 8 - h, x + w - 3, yb - 8), paint(cc))
                        c.drawRect(skia.Rect.MakeLTRB(x + 3, yb - 8 - h * .7, x + w - 6, yb - 8 - h * .45), paint((255, 255, 255), 120))
                    x += w
                x += 6
            c.drawRect(skia.Rect.MakeLTRB(0, yb - 9, W + 240, yb), paint((236, 238, 240)))
            c.drawRect(skia.Rect.MakeLTRB(0, yb, W + 240, yb + 10), paint((250, 210, 40)))
        _C[key] = s.makeImageSnapshot()
    cv.drawImage(_C[key], -120, 0)
    if dim: cv.drawRect(skia.Rect.MakeLTRB(-120, y0 - 20, W + 120, y1 + 10), paint((10, 14, 24), 255 * dim))

def tile_floor(cv, y=780, c1=(236, 236, 228), c2=(206, 210, 206)):
    cv.drawRect(skia.Rect.MakeLTRB(-150, y, W + 150, H + 100), paint(c1))
    for i in range(-3, 12):
        for jj in range(0, 8):
            if (i + jj) % 2: continue
            x0 = -150 + i * 90; yy = y + jj * 70
            cv.drawRect(skia.Rect.MakeLTRB(x0, yy, x0 + 90, yy + 70), paint(c2))
    cv.drawLine(-150, y, W + 150, y, paint(PAPER_W, 255, 4))

def confetti(cv, t, n=60, seed=4, top=-50, bot=800):
    rng = np.random.default_rng(seed)
    cols = [GOLD, (255, 255, 255), (60, 140, 230), PAIN, (90, 200, 120)]
    for i in range(n):
        u, v, sp, ph = rng.random(4)
        yy = top + ((v * (bot - top) + t * (140 + sp * 160)) % (bot - top))
        xx = u * W + 30 * math.sin(t * 2 + i)
        cv.save(); cv.translate(xx, yy); cv.rotate(t * 200 * (sp - .5) + ph * 360)
        cv.scale(1, abs(math.cos(t * 6 + i)))
        cv.drawRect(skia.Rect.MakeLTRB(-7, -4, 7, 4), paint(cols[i % len(cols)]))
        cv.restore()

def digit_counter(cv, val, x, y, size, kind="acc", suffix=""):
    label(cv, f"{int(val)}{suffix}", x, y, size, kind)

# =========================== SCENES ===========================

def hook(cv, t, D, E):
    # frame 0: 3D aisle dolly + label slams onto the box with a beep
    plate(cv, "aisle", 1 + max(0, t) * 30)
    caption_band(cv, 50)
    k = (t + 0.12) / 0.3                                    # label lands at ~0.06s; mid-flight on frame 0
    kid(cv, 240, 785, 1.25, t, pose=dict(la=(1.15, -0.55), ra=(0.95, -0.4), bob=4 * max(0, 1 - abs(k - 0.6) * 3)), prop="box")
    price_gun(cv, 590, 380, 1.0, recoil=max(0, 1 - abs(t + 0.02) / 0.18))
    if k > 0:
        # label flies from gun mouth to the box
        u = ease_out(min(1, k))
        lx, ly = lerp(485, 352, u), lerp(380, 505, u)
        label(cv, "$5.50/HR", lx, ly, 54, "acc", ang=lerp(-20, -7, u), k=max(0.01, (t + 0.12) / 0.5))
    label(cv, "10:00 PM", 150, 230, 40, "ink", ang=-4, k=(t - 0.55) / 0.3)
    label(cv, "NIGHT SHIFT", 190, 290, 34, "paper", ang=3, k=(t - 0.85) / 0.3)
    if t > 1.2:   # second gun shot: a label lands on the shelf behind him
        label(cv, "RESTOCK", 560, 610, 34, "acc", ang=6, k=(t - 1.2) / 0.3)

def tease(cv, t, D, E):
    plate(cv, "stadium", 150, tint=((255, 220, 120), 30))
    confetti(cv, t, 70)
    m = ev(E, "mvp", 0.6)
    # a price tag on a string swings, flips from $5.50 to MVP
    sw = math.sin(t * 3.2) * 9 * math.exp(-t * .6)
    cv.save(); cv.translate(360, 120); cv.rotate(sw)
    cv.drawLine(0, 0, 0, 200, paint(PAPER_W, 255, 4))
    fl = clamp((t - m + 0.15) / 0.3)
    sx = abs(math.cos(fl * math.pi)) if fl < 1 else 1.0
    cv.save(); cv.translate(0, 360); cv.scale(max(0.02, sx), 1)
    shadow_layer(cv, 8, 14, 8, 90)
    tg = skia.Path(); tg.moveTo(-150, -150); tg.lineTo(110, -150); tg.lineTo(170, -60); tg.lineTo(170, 150); tg.lineTo(-150, 150); tg.close()
    tg = skia.Path(); tg.moveTo(-60, -170); tg.lineTo(60, -170); tg.lineTo(150, -90); tg.lineTo(150, 160); tg.lineTo(-150, 160); tg.lineTo(-150, -90); tg.close()
    back = fl >= 0.5
    ppath(cv, tg, GOLD if back else PAPER_W, 6)
    cv.drawCircle(0, -120, 14, paint((60, 60, 60))); cv.drawCircle(0, -120, 9, paint(PAPER_W))
    if back:
        text(cv, "MVP", 0, 50, 120, INK, shadow=False)
        text(cv, "SUPER BOWL", 0, 110, 34, INK, shadow=False, font=FONT_M)
    else:
        text(cv, "$5.50", 0, 40, 92, INK, shadow=False)
        text(cv, "PER HOUR", 0, 100, 32, (110, 110, 120), shadow=False, font=FONT_M)
    cv.restore(); cv.restore()
    cv.restore()

def cut(cv, t, D, E):
    backdrop(cv, CREAM, (232, 220, 196), "cream")
    team, ct = ev(E, "team", 1.2), ev(E, "cut", 1.8)
    # calendar block tears to 1994
    ck = clamp((team - t) / 0.5) if t < team else 0
    cal_s = lerp(0.62, 1.0, ck) if t >= team - 0.5 else 1.0
    cx, cy = (lerp(150, 360, ck), lerp(250, 470, ck)) if t >= team - 0.5 else (360, 470)
    cv.save(); cv.translate(cx, cy); cv.scale(cal_s, cal_s)
    shadow_layer(cv)
    prect(cv, -150, -170, 150, 170, PAPER_W, 8, 5)
    cv.drawRect(skia.Rect.MakeLTRB(-150, -170, 150, -96), paint(PAIN))
    text(cv, "IOWA", 0, -116, 44, (255, 255, 255), shadow=False)
    text(cv, "1994", 0, 70, 128, INK, shadow=False)
    for k in range(6): cv.drawCircle(-110 + k * 44, -170, 8, paint((90, 90, 96)))
    cv.restore(); cv.restore()
    tr = clamp(t / 0.45)                                    # old page (1993) flies off
    if tr < 1:
        cv.save(); cv.translate(360 + 260 * ease(tr), 470 - 300 * ease(tr)); cv.rotate(40 * tr)
        prect(cv, -150, -96, 150, 170, PAPER_W, 8, 5, a=255 * (1 - tr)); text(cv, "1993", 0, 70, 128, INK, 255 * (1 - tr), shadow=False)
        cv.restore()
    if t > team - 0.3:
        rk = clamp((t - team + 0.3) / 0.35)
        cv.save(); cv.translate(lerp(900, 430, ease_out(rk)), 470); cv.rotate(3)
        shadow_layer(cv)
        prect(cv, -190, -250, 190, 250, (250, 250, 244), 10, 5)
        text(cv, "QB DEPTH CHART", 0, -190, 30, INK, shadow=False)
        for i, w in enumerate((200, 170, 220)):
            y = -120 + i * 80
            text(cv, f"QB{i + 1}", -150, y + 12, 28, INK, shadow=False, align="l", font=FONT_M)
            cv.drawRect(skia.Rect.MakeLTRB(-70, y - 6, -70 + w, y + 10), paint(GREYP))
        cv.restore(); cv.restore()
        # QB4 strip = him, gets snipped and falls
        y4 = 470 + 120
        sk = clamp((t - ct) / 0.25)
        fall = max(0, t - ct - 0.2)
        cv.save(); cv.translate(lerp(900, 430, ease_out(rk)) + fall * 60, y4 + 300 * fall * fall + 14); cv.rotate(3 + fall * 70)
        prect(cv, -180, -34, 180, 34, (255, 246, 210), 4, 4)
        text(cv, "QB4", -140, 12, 28, INK, shadow=False, align="l", font=FONT_M)
        cv.save(); cv.translate(40, 22); cv.scale(0.32, 0.32)
        cv.drawCircle(0, -100, 50, paint(SKIN)); cv.drawCircle(-6, -140, 44, paint(HAIR)); cv.drawCircle(0, -96, 44, paint(SKIN))
        cv.restore()
        text(cv, "UNDRAFTED", 110, 10, 22, (120, 120, 130), shadow=False, font=FONT_M)
        cv.restore()
        if t > ct - 0.35:   # scissors
            u = clamp((t - ct + 0.35) / 0.45)
            sx = lerp(80, 720, u); oa = 22 * abs(math.sin(u * 14))
            cv.save(); cv.translate(sx, y4 - 20)
            for sgn in (1, -1):
                cv.save(); cv.rotate(sgn * oa)
                bl = skia.Path(); bl.moveTo(0, 0); bl.lineTo(-90, sgn * -8); bl.lineTo(-90, sgn * 4); bl.close()
                ppath(cv, bl, (200, 206, 214), 3)
                cv.drawCircle(26, sgn * 16, 16, paint(PAPER_W)); cv.drawCircle(26, sgn * 16, 12, paint(PAIN, 255, 7))
                cv.restore()
            cv.restore()
        label(cv, "CUT", 470, 470, 96, "pain", ang=-10, k=(t - ct - 0.05) / 0.3)

def night(cv, t, D, E):
    plate(cv, "aisle", 70 + t * 20)
    caption_band(cv, 40)
    sw, bag = ev(E, "sweep", 1.5), ev(E, "bag", 2.5)
    label(cv, "10:00 PM", 140, 220, 46, "ink", ang=-4, k=t / 0.3)
    if t < bag - 0.15:
        ph = math.sin(t * 7) * 0.45
        kid(cv, 420 + 10 * math.sin(t * 1.4), 770, 0.95, t, face=-1, pose=dict(la=(0.75 + ph * .3, -0.6), ra=(0.5 + ph * .3, -0.3), lean=0.08),
            prop="broom", prop_k=ph)
        for i in range(5):     # dust puffs
            ph2 = (t * 1.6 + i / 5) % 1
            cv.drawCircle(300 - ph2 * 120 + i * 12, 770 - ph2 * 40, 8 + ph2 * 18, paint((255, 255, 255), 140 * (1 - ph2), blur=5))
    else:
        u = t - bag
        kid(cv, 470, 770, 0.95, t, face=-1, pose=dict(la=(0.9 + 0.3 * math.sin(u * 9), -0.6), ra=(0.6, -0.4)))
        # paper grocery bag filling up
        shadow_layer(cv)
        bg = skia.Path(); bg.moveTo(170, 520); bg.lineTo(330, 520); bg.lineTo(340, 770); bg.lineTo(160, 770); bg.close()
        items = [((205, 470, 245, 560), (240, 240, 230)), ((250, 450, 300, 560), (60, 150, 90)), ((185, 490, 225, 560), (214, 60, 50)), ((280, 480, 320, 560), (250, 180, 30))]
        for i, (r, c) in enumerate(items):
            kk = clamp((u - i * 0.18) / 0.25)
            if kk <= 0: continue
            dy = (1 - ease_back(kk)) * -160
            prect(cv, r[0], r[1] + dy, r[2], r[3] + dy, c, 4, 4)
        ppath(cv, bg, KRAFT, 5)
        cv.drawLine(160, 560, 340, 560, paint(KRAFT_D, 255, 3))
        cv.restore()

def stamps(cv, t, D, E):
    backdrop(cv, (228, 238, 232), (200, 220, 210), "mint")
    fs = ev(E, "fs", 1.4)
    # register slot + receipt printing down
    shadow_layer(cv)
    prect(cv, 160, 150, 560, 230, (70, 76, 88), 14, 5)
    cv.drawRect(skia.Rect.MakeLTRB(200, 200, 520, 214), paint((20, 22, 28)))
    cv.restore()
    L = clamp(t / 1.1) * 470
    cv.save(); cv.clipRect(skia.Rect.MakeLTRB(0, 207, W, 207 + L + 4))
    shadow_layer(cv, 4, 6, 3, 50)
    zz = skia.Path(); zz.moveTo(215, 207)
    zz.lineTo(505, 207); zz.lineTo(505, 207 + L)
    for k in range(15): zz.lineTo(505 - (k + .5) * 19.33, 207 + L + (8 if k % 2 == 0 else 0))
    zz.lineTo(215, 207 + L); zz.close()
    cv.drawPath(zz, paint(PAPER_W))
    rows = [("MILK", "1.89"), ("BREAD", "0.99"), ("EGGS", "0.89"), ("RICE", "1.29"), ("BEANS", "0.59"), ("DIAPERS", "8.99")]
    for i, (a_, b_) in enumerate(rows):
        yy = 260 + i * 52
        text(cv, a_, 240, yy, 30, INK, shadow=False, align="l", font=FONT_MONO)
        text(cv, b_, 480, yy, 30, INK, shadow=False, align="r", font=FONT_MONO)
    cv.drawLine(240, 586, 480, 586, paint(INK, 255, 2))
    text(cv, "TOTAL", 240, 630, 34, INK, shadow=False, align="l", font=FONT_MONO)
    text(cv, "14.64", 480, 630, 34, INK, shadow=False, align="r", font=FONT_MONO)
    cv.restore(); cv.restore()
    # coupon booklet fans out (generic, no official marks)
    k = clamp((t - fs + 0.1) / 0.4)
    if k > 0:
        for i, (v, c) in enumerate((("$1", (186, 214, 176)), ("$5", (214, 196, 226)), ("$10", (236, 206, 170)))):
            a_ = lerp(0, -18 + i * 18, ease_back(k))
            cv.save(); cv.translate(560, 640); cv.rotate(a_ + 8); cv.translate(0, -90)
            shadow_layer(cv)
            prect(cv, -80, -46, 80, 46, c, 6, 4)
            cv.drawRect(skia.Rect.MakeLTRB(-70, -36, 70, 36), paint(INK, 120, 2))
            text(cv, v, 0, 16, 46, INK, shadow=False)
            cv.restore(); cv.restore()
        label(cv, "FOOD STAMPS", 560, 470, 40, "pain", ang=-6, k=(t - fs) / 0.3)

def dream(cv, t, D, E):
    backdrop(cv, MINT, (186, 214, 200), "mint2")
    flat_shelves(cv, 250, 700, seed=5)
    tile_floor(cv, 700)
    qb = ev(E, "qb", 1.6)
    # customers (grey paper silhouettes) with a cart
    for i, (x, f) in enumerate(((110, 1), (620, -1))):
        turn = clamp((t - qb) / 0.3)
        cv.save(); cv.translate(x, 740); cv.scale(0.8 * f, 0.8)
        j = boil(t, 1, i + 3); cv.rotate(j[0])
        shadow_layer(cv)
        prect(cv, -40, -280, 40, -60, GREYP, 20, 4); cv.drawCircle(0, -320, 44, paint(PAPER_W)); cv.drawCircle(0, -320, 40, paint((170, 176, 186)))
        if turn > 0:
            cv.drawCircle(18 * turn, -326, 5, paint(INK)); cv.drawCircle(34 * turn, -326, 5, paint(INK))
        pline(cv, -20, -60, -24, 0, 18, (110, 116, 126), 3); pline(cv, 20, -60, 24, 0, 18, (110, 116, 126), 3)
        cv.restore(); cv.restore()
    throw = clamp((t - qb - 0.2) / 0.5)
    pose = dict(la=(0.25, 0.3), ra=(-0.2, 0.2))
    if t > qb - 0.2:
        wind = clamp((t - qb + 0.2) / 0.4)
        pose = dict(la=(lerp(0.2, -2.4, wind) if throw <= 0 else lerp(-2.4, 1.4, ease_out(throw)), -0.4), ra=(0.6, -0.2), lean=-0.06 * wind)
    kid(cv, 360, 740, 1.0, t, pose=pose, prop="ball" if throw <= 0 else None, look=0.5)
    if throw > 0:
        u = clamp((t - qb - 0.2) / 1.1)
        bx, by = lerp(400, 820, u), 400 - 260 * math.sin(u * math.pi) * 0.8
        football(cv, bx, by, 1.0, -0.6 + u * 1.2)
    # speech bubble
    bk = clamp((t - qb + 0.05) / 0.3)
    if bk > 0:
        cv.save(); cv.translate(360, 230); sc = ease_back(bk); cv.scale(sc, sc)
        shadow_layer(cv)
        b = rrect_path(-250, -80, 250, 70, 34); b.moveTo(-30, 66); b.lineTo(10, 66); b.lineTo(-40, 130); b.close()
        ppath(cv, b, PAPER_W, 6)
        text(cv, "I'LL BE AN", 0, -16, 46, INK, shadow=False)
        text(cv, "NFL QB!", 0, 44, 58, INK, shadow=False)
        cv.restore(); cv.restore()

def nocall(cv, t, D, E):
    backdrop(cv, (232, 228, 214), (210, 204, 188), "wall")
    # wall phone, silent; a clock whose hands spin = time passing
    shadow_layer(cv)
    prect(cv, 140, 300, 340, 620, (238, 226, 196), 18, 5)
    hs = skia.Path(); hs.moveTo(110, 280); hs.lineTo(170, 280); hs.lineTo(170, 640); hs.lineTo(110, 640); hs.close()
    prect(cv, 100, 290, 170, 640, (226, 212, 180), 30, 5)
    for r in range(4):
        for c in range(3): cv.drawCircle(210 + c * 50, 400 + r * 50, 16, paint((200, 186, 156)))
    cord = skia.Path(); cord.moveTo(135, 640)
    for k in range(18): cord.quadTo(150 + (20 if k % 2 else -20), 660 + k * 9, 135, 668 + k * 9)
    cv.drawPath(cord, paint((200, 186, 156), 255, 5))
    cv.restore()
    for i in range(3):          # no ring: dashed ring arcs fade
        cv.drawArc(skia.Rect.MakeXYWH(60 - i * 20, 260 - i * 20, 320 + i * 40, 420 + i * 40), -60, 40, False, paint(GREYP, 60, 4))
    cx, cy = 530, 420
    shadow_layer(cv)
    cv.drawCircle(cx, cy, 120, paint(PAPER_W)); cv.drawCircle(cx, cy, 108, paint((250, 250, 246)))
    cv.restore()
    cv.drawCircle(cx, cy, 108, paint(INK, 255, 6))
    for k in range(12):
        a_ = k / 12 * 2 * math.pi
        cv.drawLine(cx + 90 * math.sin(a_), cy - 90 * math.cos(a_), cx + 100 * math.sin(a_), cy - 100 * math.cos(a_), paint(INK, 255, 4))
    am = t * 14; ah = t * 1.2
    cv.drawLine(cx, cy, cx + 80 * math.sin(am), cy - 80 * math.cos(am), paint(INK, 255, 5))
    cv.drawLine(cx, cy, cx + 55 * math.sin(ah), cy - 55 * math.cos(ah), paint(INK, 255, 8))
    label(cv, "0 CALLS", 360, 720, 50, "pain", ang=-3, k=(t - 0.25) / 0.3)

def arena(cv, t, D, E):
    backdrop(cv, (40, 46, 70), (24, 26, 44), "arena")
    ind, three = ev(E, "indoor", 1.2), ev(E, "three", 1.8)
    # roof arc + spot rigs
    roof = skia.Path(); roof.moveTo(-40, 330); roof.quadTo(360, 60, 760, 330); roof.lineTo(760, 360); roof.quadTo(360, 90, -40, 360); roof.close()
    ppath(cv, roof, (120, 130, 150), 4)
    for i in range(5):
        x = 120 + i * 120; y = 230 - 40 * math.sin(i / 4 * math.pi)
        beam(cv, x, y, x + (i - 2) * 30, 640, 6, 70, t, 40)
        cv.drawCircle(x, y, 10, paint((255, 250, 220)))
    # tiny field with rebound nets at the ends (arena football)
    fld = skia.Path(); fld.moveTo(80, 560); fld.lineTo(640, 560); fld.lineTo(700, 720); fld.lineTo(20, 720); fld.close()
    ppath(cv, fld, TURF, 5)
    for k in range(1, 8):
        u = k / 8
        cv.drawLine(80 + u * 560, 560, 20 + u * 680, 720, paint(PAPER_W, 200, 3))
    for side in (-1, 1):
        nx = 360 + side * 310
        cv.drawRect(skia.Rect.MakeLTRB(nx - 12, 470, nx + 12, 600), paint((200, 200, 206), 120))
        for k in range(6): cv.drawLine(nx - 12, 470 + k * 22, nx + 12, 470 + k * 22, paint(PAPER_W, 160, 2))
        cv.drawLine(nx, 470, nx, 600, paint(GOLD, 255, 4))
    # crowd dots
    rng = np.random.default_rng(3)
    for i in range(140):
        x, y = rng.random() * W, 380 + rng.random() * 150
        cv.drawCircle(x, y + 3 * math.sin(t * 6 + i), 7, paint([(250, 210, 40), (230, 230, 240), (90, 120, 200)][i % 3], 200))
    kid(cv, 230, 690, 0.45, t, pose=dict(la=(-2.2 + 3.4 * clamp(((t * 1.2) % 1.6) / 0.4), -0.4), ra=(0.5, -0.2)))
    u = ((t * 1.2) % 1.6) / 1.6
    football(cv, lerp(260, 640, u), 560 - 200 * math.sin(u * math.pi), 0.6, u * 2)
    label(cv, "INDOORS", 360, 200, 44, "paper", ang=-3, k=(t - ind) / 0.3)
    for i, yr in enumerate(("'95", "'96", "'97")):
        label(cv, yr, 200 + i * 160, 300, 50, "acc", ang=(-6, 4, -3)[i], k=(t - three - i * 0.22) / 0.3)

def europe(cv, t, D, E):
    backdrop(cv, SKY, (120, 186, 222), "sea")
    ams = ev(E, "ams", 1.0)
    # stylised land blobs (not real maps)
    us = skia.Path(); us.moveTo(-120, 320); us.cubicTo(60, 280, 200, 300, 250, 380); us.cubicTo(270, 470, 230, 560, 140, 620)
    us.cubicTo(60, 660, -60, 640, -120, 600); us.close()
    eu = skia.Path(); eu.moveTo(520, 260); eu.cubicTo(600, 240, 760, 250, 840, 300); eu.lineTo(840, 640); eu.cubicTo(700, 660, 600, 600, 560, 520)
    eu.cubicTo(520, 440, 480, 330, 520, 260); eu.close()
    shadow_layer(cv, 5, 8, 4, 60); ppath(cv, us, (246, 236, 210), 6); ppath(cv, eu, (240, 226, 196), 6); cv.restore()
    text(cv, "USA", 90, 580, 40, (170, 150, 120), shadow=False)
    text(cv, "EUROPE", 650, 600, 34, (170, 150, 120), shadow=False)
    p0, p1 = (150, 430), (590, 360)
    u = clamp(t / max(0.4, ams - 0.05))
    pth = skia.Path(); pth.moveTo(*p0)
    N = 40; last = p0
    for i in range(1, int(N * u) + 1):
        s_ = i / N
        x = lerp(p0[0], p1[0], s_); y = lerp(p0[1], p1[1], s_) - 190 * math.sin(s_ * math.pi)
        pth.lineTo(x, y); last = (x, y)
    pd = paint(INK, 255, 5); pd.setPathEffect(skia.DashPathEffect.Make([16, 12], 0)); cv.drawPath(pth, pd)
    for (x, y), nm in ((p0, "IOWA"), (p1, "AMSTERDAM")):
        cv.drawCircle(x, y, 14, paint(PAPER_W)); cv.drawCircle(x, y, 10, paint(PAIN))
    label(cv, "IOWA", p0[0] + 10, p0[1] + 64, 34, "paper", ang=-3)
    # paper plane at the head of the line
    s_ = u; s2 = min(1, s_ + 0.02)
    x2 = lerp(p0[0], p1[0], s2); y2 = lerp(p0[1], p1[1], s2) - 190 * math.sin(s2 * math.pi)
    ang = math.degrees(math.atan2(y2 - last[1], x2 - last[0] + 1e-6))
    cv.save(); cv.translate(*last); cv.rotate(ang)
    pl = skia.Path(); pl.moveTo(34, 0); pl.lineTo(-26, -20); pl.lineTo(-14, 0); pl.lineTo(-26, 20); pl.close()
    ppath(cv, pl, PAPER_W, 3); cv.drawLine(34, 0, -14, 0, paint(GREYP, 255, 2))
    cv.restore()
    label(cv, "AMSTERDAM", 560, 230, 46, "acc", ang=4, k=(t - ams) / 0.3)
    label(cv, "1998", 640, 300, 40, "ink", ang=-4, k=(t - ams - 0.2) / 0.3)

def backup(cv, t, D, E):
    backdrop(cv, (214, 222, 236), (186, 196, 214), "locker")
    age, bk, p11 = ev(E, "age", 0.6), ev(E, "bk", 1.2), ev(E, "p11", 2.0)
    for i in range(6):          # lockers
        x = -40 + i * 140
        prect(cv, x, 180, x + 128, 640, (150, 170, 196), 6, 4)
        for k in range(5): cv.drawLine(x + 30, 220 + k * 10, x + 98, 220 + k * 10, paint((110, 128, 156), 255, 3))
        text(cv, str(10 + i), x + 64, 340, 34, (110, 128, 156), shadow=False)
    prect(cv, 60, 600, 660, 640, (180, 130, 80), 6, 5)             # bench
    pline(cv, 110, 640, 110, 760, 14, (120, 90, 60), 3); pline(cv, 610, 640, 610, 760, 14, (120, 90, 60), 3)
    kid(cv, 330, 760, 0.95, t, sit=True, prop="clip", pose=dict(la=(0.9, -0.9), ra=(0.5, -0.5)), look=0.6 if t > p11 else 0)
    label(cv, "AGE 28", 170, 150, 48, "paper", ang=-5, k=(t - age) / 0.3)
    label(cv, "BACKUP", 540, 150, 48, "ink", ang=4, k=(t - bk) / 0.3)
    if t > p11 - 0.1:
        for i in range(11):
            kk = clamp((t - p11 - i * 0.07) / 0.2)
            if kk <= 0: continue
            cv.save(); cv.translate(80 + i * 56, 260); s_ = ease_back(kk); cv.scale(s_, s_); football(cv, 0, 0, 0.7, -0.4); cv.restore()
        label(cv, "11 PASSES", 360, 360, 56, "acc", ang=-3, k=(t - p11 - 0.8) / 0.3)

def down(cv, t, D, E):
    backdrop(cv, (244, 244, 238), (222, 224, 220), "board")
    d = ev(E, "down", 0.8)
    shadow_layer(cv)
    prect(cv, 80, 170, 640, 720, (252, 252, 250), 10, 6)
    cv.restore()
    text(cv, "DEPTH CHART", 360, 240, 42, INK, shadow=False)
    for i, nm in enumerate(("QB1", "QB2")):
        y = 360 + i * 200
        text(cv, nm, 140, y + 16, 46, INK, shadow=False, align="l")
        cv.drawRect(skia.Rect.MakeLTRB(260, y - 60, 600, y + 60), paint((230, 232, 236)))
    # starter card falls off QB1
    f = max(0, t - d)
    cv.save(); cv.translate(430 + f * 120, 360 + 900 * f * f); cv.rotate(f * 120)
    shadow_layer(cv)
    prect(cv, -160, -55, 160, 55, (200, 204, 212), 8, 5)
    cv.drawCircle(-110, 0, 34, paint(GREYP)); cv.drawRect(skia.Rect.MakeLTRB(-60, -12, 120, 12), paint(GREYP))
    cv.restore(); cv.restore()
    # his card slides up from QB2 to QB1
    u = ease_out(clamp((t - d - 0.25) / 0.45))
    cv.save(); cv.translate(430, lerp(560, 360, u))
    shadow_layer(cv)
    prect(cv, -160, -55, 160, 55, (255, 240, 180), 8, 5)
    cv.save(); cv.translate(-110, 34); cv.scale(0.3, 0.3)
    cv.drawCircle(4, -330, 44, paint(SKIN)); cv.drawCircle(0, -350, 44, paint(HAIR)); cv.drawCircle(4, -322, 42, paint(SKIN))
    cv.drawCircle(16, -330, 6, paint(INK)); cv.drawCircle(36, -330, 6, paint(INK))
    cv.restore()
    text(cv, "THE STOCK BOY", 30, 10, 24, INK, shadow=False, font=FONT_M)
    cv.restore(); cv.restore()
    label(cv, "YOU'RE IN", 470, 150, 50, "acc", ang=5, k=(t - d - 0.6) / 0.3)

def td41(cv, t, D, E):
    backdrop(cv, (92, 186, 110), (64, 150, 82), "turf")
    mvp = ev(E, "mvp", 2.0)
    for k in range(9):                    # yard lines in perspective
        y = 380 + k * k * 9 + k * 30
        cv.drawLine(-100, y, W + 100, y, paint(PAPER_W, 200, 3 + k * .6))
    # goalpost
    shadow_layer(cv, 5, 8, 3, 60)
    pline(cv, 360, 520, 360, 400, 14, GOLD, 4); pline(cv, 220, 400, 500, 400, 14, GOLD, 4)
    pline(cv, 220, 400, 220, 170, 12, GOLD, 4); pline(cv, 500, 400, 500, 170, 12, GOLD, 4)
    cv.restore()
    n = int(clamp(t / max(0.5, mvp - 0.15)) * 41)
    for i in range(4):                    # footballs flying through the uprights
        ph = (t * 1.5 + i / 4) % 1
        bx = lerp(200 + i * 90, 360 + (i - 1.5) * 30, ph); by = lerp(820, 230, ph) - 120 * math.sin(ph * math.pi)
        football(cv, bx, by, lerp(1.1, 0.45, ph), ph * 6 + i)
    label(cv, f"{n} TD", 360, 640, 104, "acc", ang=-3)
    if t > mvp - 0.05:
        label(cv, "LEAGUE MVP", 360, 150, 66, "gold", ang=4, k=(t - mvp) / 0.3)
        confetti(cv, t - mvp, 40, seed=9, top=-40, bot=760)

def superbowl(cv, t, D, E):
    yds, rec, win = ev(E, "yds", 0.5), ev(E, "rec", 1.8), ev(E, "win", 2.6)
    fi = 1 + t * 30
    plate(cv, "stadium", fi)
    caption_band(cv, 40)
    label(cv, "SUPER BOWL", 360, 150, 52, "ink", ang=-3, k=(t - 0.1) / 0.3)
    if t > yds - 0.1:
        v = 414 * ease_out(clamp((t - yds) / 1.1))
        label(cv, f"{int(v)} YDS", 360, 300, 96, "acc", ang=2)
    label(cv, "RECORD", 560, 420, 50, "gold", ang=-10, k=(t - rec) / 0.3)
    if t > win - 0.1:
        u = clamp((t - win) / 1.0)
        # the winning bomb: dashed arc across the field
        pth = skia.Path(); p0, p1 = (110, 700), (620, 520); last = p0; pth.moveTo(*p0)
        for i in range(1, int(40 * u) + 1):
            s_ = i / 40; x = lerp(p0[0], p1[0], s_); y = lerp(p0[1], p1[1], s_) - 260 * math.sin(s_ * math.pi); pth.lineTo(x, y); last = (x, y)
        pd = paint(PAPER_W, 255, 6); pd.setPathEffect(skia.DashPathEffect.Make([18, 12], 0)); cv.drawPath(pth, pd)
        football(cv, last[0], last[1], 0.8, -0.6 + u * 1.2)
        label(cv, "TD!", 610, 470, 64, "acc", ang=8, k=(t - win - 1.0) / 0.3)
        clock = max(0, 120 - (t - win) * 3)
        label(cv, f"4TH  {int(clock // 60)}:{int(clock % 60):02d}", 160, 470, 36, "ink", ang=-4)

def opinion(cv, t, D, E):
    fl = 0.0
    plate(cv, "aisle", 120 + t * 8, dark=0.32 + fl)
    caption_band(cv, 35)
    am = ev(E, "am", 1.8)
    # alone, small, stocking; broom leaning on the shelf
    pline(cv, 590, 520, 640, 770, 8, (170, 120, 70), 3)
    br = skia.Path(); br.moveTo(610, 800); br.lineTo(670, 800); br.lineTo(656, 768); br.lineTo(626, 768); br.close(); ppath(cv, br, (232, 196, 90), 3)
    kid(cv, 330, 770, 0.8, t, face=1, pose=dict(la=(2.0 + 0.2 * math.sin(t * 2), -0.3), ra=(1.6, -0.2), lean=-0.05), prop="can")
    label(cv, "2:00 AM", 160, 220, 48, "ink", ang=-4, k=(t - am) / 0.3)
    label(cv, "NO CROWD", 520, 300, 38, "paper", ang=4, k=(t - am - 0.25) / 0.3)

def reveal(cv, t, D, E):
    nm, hof = ev(E, "name", 0.2), ev(E, "hof", 1.5)
    backdrop(cv, APRON, (24, 90, 106), "apron")
    for k in range(3): cv.drawLine(-100, 700 + k * 6, W + 100, 700 + k * 6, paint((24, 88, 104), 255, 2))   # stitching
    j = boil(t, 1.0, 2)
    cv.save(); cv.translate(360 + j[1], 430 + j[2]); cv.rotate(-3 + j[0])
    shadow_layer(cv, 10, 16, 8, 100)
    prect(cv, -280, -190, 280, 190, PAPER_W, 14, 0)
    cv.drawRect(skia.Rect.MakeLTRB(-280, -190, 280, -70), paint((40, 70, 150)))
    cv.restore()
    text(cv, "HELLO", 0, -112, 70, (255, 255, 255), shadow=False)
    text(cv, "MY NAME IS", 0, -82, 26, (220, 230, 255), shadow=False, font=FONT_M)
    # hand-lettered name: revealed left -> right like a marker stroke
    u = clamp((t - nm) / 0.7)
    if u > 0:
        tw = text_w("KURT", 150)
        cv.save(); cv.clipRect(skia.Rect.MakeLTRB(-tw / 2 - 10, -70, -tw / 2 - 10 + (tw + 20) * u, 190))
        cv.save(); cv.skew(-0.12, 0); text(cv, "KURT", 0, 100, 150, INK, shadow=False); cv.restore()
        cv.restore()
        cv.drawCircle(-tw / 2 + tw * u, 60, 6, paint(INK)) if u < 1 else None
    cv.restore()
    label(cv, "WARNER", 360, 700, 60, "paper", ang=3, k=(t - nm - 0.6) / 0.3)
    if t > hof - 0.1:
        k = clamp((t - hof) / 0.3)
        cv.save(); cv.translate(560, 220); cv.rotate(12); s_ = ease_back(k); cv.scale(s_, s_)
        shadow_layer(cv)
        star = skia.Path()
        for i in range(16):
            r = 110 if i % 2 == 0 else 92; a_ = i / 16 * 2 * math.pi
            (star.moveTo if i == 0 else star.lineTo)(r * math.cos(a_), r * math.sin(a_))
        star.close(); ppath(cv, star, GOLD, 5)
        cv.restore()
        text(cv, "HALL OF", 0, -10, 30, INK, shadow=False); text(cv, "FAME", 0, 26, 40, INK, shadow=False)
        text(cv, "2017", 0, 58, 26, INK, shadow=False, font=FONT_M)
        cv.restore()

def lesson(cv, t, D, E):
    # back in the aisle, same framing as frame 0 so the loop closes
    plate(cv, "aisle", 1 + max(0.0, D - t) * 20, dark=0.18 * (1 - clamp((t - D + 0.6) / 0.5)))
    caption_band(cv, 50)
    sh = ev(E, "show", 1.4)
    kid(cv, 240, 785, 1.25, t, pose=dict(la=(1.15, -0.55), ra=(0.95, -0.4), bob=3 * math.sin(t * 5) if t > sh else 0), prop="box",
        look=0.4 if t > sh else 0)
    price_gun(cv, 590, 380, 1.0)

SCENES = dict(hook=hook, tease=tease, cut=cut, night=night, stamps=stamps, dream=dream, nocall=nocall, arena=arena,
              europe=europe, backup=backup, down=down, td41=td41, superbowl=superbowl, opinion=opinion, reveal=reveal,
              lesson=lesson)
