"""#04 Four Black Fridays - scenes. CMYK newsprint world.
Characters/props are halftone print illustrations pre-rendered once as 2x sprites (crisp, cheap per frame)
and animated with smooth transforms only (no boil, no flicker). Signature: the BLACK FRIDAY rubber stamp.
Canvas 720x1280. Captions (ink slabs) sit at y ~800-1010, so the action lives in y 60-790."""
import math, os, glob, bisect, skia, numpy as np
from lib import *

def ev(E, k, d=99.0): return E.get(k, d)

# ---------------- 3D plates (Blender, toon + ink, RGBA 1080x1920 @30fps, rendered on the RX 6700 XT) ----------------
PLATES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plates_hq")
_PF = {}; _PI = {}
def _plate_files(shot):
    if shot not in _PF:
        fs = sorted(glob.glob(os.path.join(PLATES, shot, "f_*.png")))
        _PF[shot] = [(int(os.path.basename(f)[2:6]), f) for f in fs]
    return _PF[shot]
def _plate_img(f):
    if f not in _PI:
        if len(_PI) > 48: [_PI.pop(k) for k in list(_PI)[:24]]
        _PI[f] = skia.Image.open(f)
    return _PI[f]
def has_plate(shot): return len(_plate_files(shot)) > 0
def plate(cv, shot, fi, dx=0.0, dy=0.0, sc=1.0, rot=0.0, pivot=(360, 640), a=255, flip=False):
    """draw plate frame fi (1-based, fractional -> blend the two nearest frames: smooth at any speed)"""
    files = _plate_files(shot)
    if not files: return False
    nums = [n for n, _ in files]
    if fi < nums[0] - .999 or fi > nums[-1] + .999: return False
    x = min(max(fi, nums[0]), nums[-1])
    j = max(0, bisect.bisect_right(nums, x) - 1); k = min(j + 1, len(nums) - 1)
    w = 0.0 if k == j else (x - nums[j]) / (nums[k] - nums[j])
    cv.save(); cv.translate(pivot[0] + dx, pivot[1] + dy); cv.rotate(rot); cv.scale(-sc if flip else sc, sc); cv.translate(-pivot[0], -pivot[1])
    r = skia.Rect.MakeLTRB(0, 0, W, H)
    p = skia.Paint(AntiAlias=True)
    if a < 255: p.setAlphaf(a / 255)
    cv.drawImageRect(_plate_img(files[j][1]), r, SMP, p)
    if w > 0.01:
        p2 = skia.Paint(AntiAlias=True); p2.setAlphaf(w * a / 255)
        cv.drawImageRect(_plate_img(files[k][1]), r, SMP, p2)
    cv.restore()
    return True
SMP = skia.SamplingOptions(skia.FilterMode.kLinear)

# ---------------- palette ----------------
INK = (18, 16, 22); PAPER = (240, 232, 214); PAPER_D = (214, 204, 182)
CY = ACC; RED = PAIN; MAG = (226, 40, 120)
GOLD = (255, 198, 34); GOLD_L = (255, 236, 140); GOLD_D = (190, 118, 8)
SKIN = (242, 192, 154); SKIN_D = (200, 120, 92)
HAT = (44, 40, 48); NAVY = (30, 44, 92); NAVY_D = (14, 20, 48)
WHITE_P = (250, 248, 240)

# ---------------- sprite system ----------------
SPS = 3.0
_SP = {}
def sprite(key, w, h, fn):
    img = _SP.get(key)
    if img is None:
        s = skia.Surface(int(w * SPS), int(h * SPS)); c = s.getCanvas(); c.clear(skia.ColorTRANSPARENT)
        c.scale(SPS, SPS); fn(c); img = s.makeImageSnapshot(); _SP[key] = img
    return img

SMP = skia.SamplingOptions(skia.FilterMode.kLinear)
def blit(cv, img, x, y, sc=1.0, rot=0.0, ax=.5, ay=.5, a=255, sx=1.0, sy=1.0, over=None, shadow=None):
    """draw a sprite; over(c) draws live parts (eyes, mouth) in the sprite's own local coordinates;
    shadow=(dx, dy, alpha) adds a cached soft drop shadow."""
    if a <= 0: return
    w, h = img.width() / SPS, img.height() / SPS
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(sc * sx, sc * sy)
    if a < 255: cv.saveLayerAlpha(None, int(a))
    if shadow:
        sh = shadow_img(img)
        p0 = skia.Paint(AntiAlias=True); p0.setAlphaf(shadow[2] / 255)
        cv.drawImageRect(sh, skia.Rect.MakeXYWH(-w * ax + shadow[0] / sc, -h * ay + shadow[1] / sc, w, h), SMP, p0)
    cv.drawImageRect(img, skia.Rect.MakeXYWH(-w * ax, -h * ay, w, h), SMP, skia.Paint(AntiAlias=True))
    if over:
        cv.translate(-w * ax, -h * ay); over(cv)
    if a < 255: cv.restore()
    cv.restore()

_SH = {}
def shadow_img(img):
    k = id(img)
    if k not in _SH:
        s = skia.Surface(img.width(), img.height()); c = s.getCanvas(); c.clear(skia.ColorTRANSPARENT)
        p = skia.Paint(); p.setColorFilter(skia.ColorFilters.Blend(col((10, 6, 12)), skia.BlendMode.kSrcIn))
        p.setImageFilter(skia.ImageFilters.Blur(10 * SPS, 10 * SPS))
        c.drawImage(img, 0, 0, SMP, p); _SH[k] = s.makeImageSnapshot()
    return _SH[k]

# ---------------- life: blinks, saccades, springs ----------------
def blink(t, seed=0, period=2.6):
    """eyelid closure 0..1: a quick blink every ~period s (deterministic, smooth)"""
    r = np.random.default_rng(seed)
    off = r.random() * period
    ph = (t + off) % period
    d = 0.14
    return math.sin(math.pi * ph / d) if ph < d else 0.0

def saccade(t, seed=0, rate=0.55, amp=1.0):
    """eye darts: holds a look target, snaps to the next one in 60 ms"""
    k = int(math.floor(t / rate)); u = t / rate - k
    def tg(i):
        r = np.random.default_rng(abs(i) * 31 + seed)
        return (r.uniform(-1, 1) * amp, r.uniform(-.6, .6) * amp)
    a, b = tg(k - 1), tg(k)
    e = ease(min(1, u * rate / 0.06))
    return (lerp(a[0], b[0], e), lerp(a[1], b[1], e))

def spring(t, freq=9.0, damp=5.0):
    """overshoot-and-settle 0 -> 1"""
    if t <= 0: return 0.0
    return 1 - math.exp(-damp * t) * math.cos(freq * t)

def motes(cv, t, n=26, c_=(255, 250, 230), seed=4, box=(0, 0, 720, 800), a=120):
    """slow drifting dust / ink specks (smooth alpha, no twinkle-flicker)"""
    rg = np.random.default_rng(seed)
    for _ in range(n):
        x0, y0 = box[0] + rg.random() * (box[2] - box[0]), box[1] + rg.random() * (box[3] - box[1])
        vx, vy = rg.uniform(-14, 14), rg.uniform(-22, -6); ph = rg.random() * 6.28; r = 1.2 + rg.random() * 2.6
        x = x0 + vx * t + 8 * math.sin(t * .7 + ph); y = y0 + vy * t
        cv.drawCircle(x, y, r, paint(c_, a * (.55 + .45 * math.sin(t * .9 + ph))))

def P(*pts, close=True):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if close: p.close()
    return p
def oval(l, t, r, b): p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(l, t, r, b)); return p
def circ(x, y, r): p = skia.Path(); p.addCircle(x, y, r); return p
def rr(l, t, r, b, rad): return rrect_path(l, t, r, b, rad)
def moved(p, dx, dy): q = skia.Path(p); q.offset(dx, dy); return q

def shade(c, k=0.55): return tuple(int(v * k) for v in c)

def ht(c, path, base, dark=None, ang=-40, lo=0.15, hi=1.0, sp=6.5, edge=4.0, mis=True, hl=None):
    """halftone print fill: misregistered cyan ghost, flat base, rotated dot screen growing toward the shadow
    side (ang = direction of the light, degrees), ink outline."""
    b = path.getBounds()
    if mis: c.drawPath(moved(path, 4.5, 3.5), paint(CY, 80))
    c.drawPath(path, paint(base))
    c.save(); c.clipPath(path, doAntiAlias=True)
    if hl: c.drawPath(moved(path, -b.width() * .12, -b.height() * .1), paint(hl, 60, blur=b.width() * .08))
    dk = dark or shade(base)
    cx, cy = b.centerX(), b.centerY(); R = max(b.width(), b.height()) * .55 + 1
    la = math.radians(ang); lx, ly = math.cos(la), math.sin(la)
    pt = paint(dk)
    ca, sa = math.cos(math.radians(45)), math.sin(math.radians(45))
    n = int(R * 1.5 / sp) + 2
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            u, v = i * sp, j * sp
            x = cx + u * ca - v * sa; y = cy + u * sa + v * ca
            if x < b.left() - sp or x > b.right() + sp or y < b.top() - sp or y > b.bottom() + sp: continue
            d = -((x - cx) * lx + (y - cy) * ly) / R * .5 + .5       # 0 = lit side, 1 = shadow side
            s = clamp((d - lo) / max(1e-3, hi - lo))
            r = sp * .56 * s ** .9
            if r > .45: c.drawCircle(x, y, r, pt)
    c.restore()
    if edge: c.drawPath(path, paint(INK, 255, edge))

def inkline(c, pts, w=5, col_=INK, close=False):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if close: p.close()
    c.drawPath(p, paint(col_, 255, w))

def curve(c, p0, p1, p2, w=5, col_=INK):
    p = skia.Path(); p.moveTo(*p0); p.quadTo(*p1, *p2); c.drawPath(p, paint(col_, 255, w))

# ---------------- cached backgrounds ----------------
_BG = {}
def burst_bg(key, c_in, c_out, rays=18, ray_c=None, dots=True):
    """saturated radial burst plate (comic-print), cached, overscanned for camera moves"""
    if key in _BG: return _BG[key]
    PW, PH = W + 400, H + 400
    s = skia.Surface(PW, PH); c = s.getCanvas()
    cx, cy = PW / 2, PH * .42
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((cx, cy), PH * .75, [col(c_in), col(c_out)])))
    if rays:
        rc = ray_c or shade(c_in, .8)
        for k in range(rays):
            a0 = 2 * math.pi * k / rays; a1 = a0 + math.pi / rays * .55
            c.drawPath(P((cx, cy), (cx + 2000 * math.cos(a0), cy + 2000 * math.sin(a0)),
                         (cx + 2000 * math.cos(a1), cy + 2000 * math.sin(a1))), paint(rc, 70))
    if dots:   # halftone vignette toward the edges
        pt = paint(shade(c_out, .5), 160); sp = 13
        for y in range(0, PH, sp):
            for x in range(0, PW, sp):
                xx = x + (sp / 2 if (y // sp) % 2 else 0)
                d = math.hypot((xx - cx) / (PW * .55), (y - cy) / (PH * .55))
                r = clamp((d - .62) / .5) * sp * .5
                if r > .5: c.drawCircle(xx, y, r, pt)
    rng = np.random.default_rng(len(key) * 7)
    for _ in range(2600):
        c.drawCircle(rng.random() * PW, rng.random() * PH, .8 + rng.random(), paint((0, 0, 0) if rng.random() < .55 else (255, 255, 255), 10 + 10 * rng.random()))
    _BG[key] = s.makeImageSnapshot(); return _BG[key]

def plate_bg(cv, img, dx=0.0, dy=0.0, sc=1.0):
    cv.save(); cv.translate(360 + dx, 540 + dy); cv.scale(sc, sc)
    cv.drawImage(img, -img.width() / 2, -540 - 200 * 1.0 + (img.height() - H - 400) / 2 + 0, SMP)
    cv.restore()

def flat_bg(key, top, bot, fn=None):
    if key in _BG: return _BG[key]
    PW, PH = W + 400, H + 400
    s = skia.Surface(PW, PH); c = s.getCanvas()
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, PH)], [col(top), col(bot)])))
    c.translate(200, 200)
    if fn: fn(c)
    c.translate(-200, -200)
    rng = np.random.default_rng(len(key) * 13)
    for _ in range(3000):
        c.drawCircle(rng.random() * PW, rng.random() * PH, .8 + rng.random(), paint((0, 0, 0) if rng.random() < .55 else (255, 255, 255), 9 + 10 * rng.random()))
    _BG[key] = s.makeImageSnapshot(); return _BG[key]

def draw_bg(cv, img, dx=0.0, dy=0.0, sc=1.0):
    cv.save(); cv.translate(360 + dx, 640 + dy); cv.scale(sc, sc)
    cv.drawImage(img, -img.width() / 2, -img.height() / 2, SMP); cv.restore()

def shake(cv, tr, amp=12, dur=0.32):
    """decaying impact shake (smooth, no strobe)"""
    if 0 <= tr < dur:
        k = (1 - tr / dur) ** 2
        cv.translate(amp * k * math.sin(tr * 70), amp * .7 * k * math.cos(tr * 55))

# ============================================================ CHARACTERS
def _hat_top(c, x0, x1, y0, y1, brim_y, brim_w, band=(140, 22, 30)):
    crown = P((x0 + 10, y0), (x1 - 10, y0), (x1, y1), (x0, y1))
    ht(c, crown, HAT, dark=(14, 12, 18), ang=-60, lo=.3, hl=(160, 150, 170))
    c.drawPath(P((x0 + 2, y1 - 52), (x1 - 2, y1 - 52), (x1, y1 - 8), (x0, y1 - 8)), paint(band))
    c.drawPath(P((x0 + 2, y1 - 52), (x1 - 2, y1 - 52), (x1, y1 - 8), (x0, y1 - 8)), paint(INK, 255, 4))
    cx = (x0 + x1) / 2
    ht(c, oval(cx - brim_w / 2, brim_y - 26, cx + brim_w / 2, brim_y + 26), HAT, dark=(10, 8, 14), ang=-70, lo=.2)

def financier(c, mood="panic", beard=(118, 84, 62), live=False):
    """1869 Wall Street financier head, 600x780 local, face centre x=300."""
    # collar + cravat
    ht(c, P((150, 690), (450, 690), (500, 780), (100, 780)), (30, 28, 34), ang=-60, lo=.4)
    ht(c, P((205, 640), (300, 700), (250, 760), (170, 700)), WHITE_P, ang=-40, lo=.5, sp=5)
    ht(c, P((395, 640), (300, 700), (350, 760), (430, 700)), WHITE_P, ang=-40, lo=.5, sp=5)
    ht(c, P((265, 690), (335, 690), (322, 772), (278, 772)), (120, 16, 28), ang=-50, lo=.3)
    # ears
    for ex in (150, 450): ht(c, oval(ex - 32, 380, ex + 32, 470), SKIN, SKIN_D, ang=-40, lo=.3)
    # face
    face = oval(162, 210, 438, 668)
    ht(c, face, SKIN, SKIN_D, ang=-35, lo=.42, hl=(255, 230, 210))
    # mutton chops
    for sgn in (-1, 1):
        x = 300 + sgn * 128
        ch = skia.Path(); ch.moveTo(x, 300); ch.quadTo(x + sgn * 22, 470, x - sgn * 10, 600)
        ch.quadTo(x - sgn * 60, 600, x - sgn * 92, 520); ch.quadTo(x - sgn * 40, 470, x - sgn * 8, 300); ch.close()
        ht(c, ch, beard, shade(beard, .5), ang=-40, lo=.25, sp=5.5)
    # brows / eyes
    if mood == "panic":
        if not live:
            for sgn in (-1, 1):
                ex = 300 + sgn * 64
                c.drawCircle(ex, 410, 44, paint(WHITE_P)); c.drawCircle(ex, 410, 44, paint(INK, 255, 5))
                c.drawCircle(ex + sgn * 2, 414, 9, paint(INK))
        # worried brows: inner ends up
        c.drawPath(P((190, 350), (282, 322), (282, 336), (192, 366)), paint(shade(beard, .7)))
        c.drawPath(P((410, 350), (318, 322), (318, 336), (408, 366)), paint(shade(beard, .7)))
    else:   # smirk: half-lidded, villain brows
        for sgn in ((-1, 1) if not live else ()):
            ex = 300 + sgn * 64
            c.drawPath(oval(ex - 38, 388, ex + 38, 436), paint(WHITE_P)); c.drawCircle(ex - sgn * 6, 414, 10, paint(INK))
            c.drawPath(P((ex - 42, 380), (ex + 42, 380), (ex + 42, 408), (ex - 42, 408)), paint(SKIN))
            inkline(c, [(ex - 42, 408), (ex + 42, 408)], 6)
            c.drawPath(oval(ex - 38, 388, ex + 38, 436), paint(INK, 255, 4))
        c.drawPath(P((186, 342), (284, 372), (282, 388), (190, 358)), paint(shade(beard, .7)))
        c.drawPath(P((414, 342), (316, 372), (318, 388), (410, 358)), paint(shade(beard, .7)))
    # nose
    nose = skia.Path(); nose.moveTo(292, 420); nose.quadTo(270, 500, 286, 512); nose.quadTo(322, 528, 330, 500)
    nose.quadTo(318, 470, 306, 420); nose.close()
    ht(c, nose, SKIN, SKIN_D, ang=-40, lo=.2, edge=3.5, mis=False)
    # mustache
    mu = skia.Path(); mu.moveTo(300, 528); mu.quadTo(250, 512, 205, 560); mu.quadTo(250, 548, 300, 552)
    mu.quadTo(350, 548, 395, 560); mu.quadTo(350, 512, 300, 528); mu.close()
    ht(c, mu, beard, shade(beard, .5), ang=-40, lo=.2, sp=5, edge=3.5)
    if live: pass
    elif mood == "panic":
        m = oval(246, 560, 354, 650)
        c.drawPath(m, paint((96, 14, 22))); c.save(); c.clipPath(m, doAntiAlias=True)
        c.drawRect(skia.Rect.MakeLTRB(240, 556, 360, 578), paint(WHITE_P))
        c.drawPath(oval(262, 610, 338, 670), paint((210, 70, 80))); c.restore()
        c.drawPath(m, paint(INK, 255, 5))
    else:
        curve(c, (250, 588), (305, 618), (356, 576), 7)
    _hat_top(c, 172, 428, 10, 250, 238, 380)

def fin_face(c, mood="panic", look=(0, 0), bl=0.0, mo=0.0, beard=(118, 84, 62)):
    """live eyes + mouth for financier(live=True), in sprite-local coords (600x780)"""
    for sgn in (-1, 1):
        ex = 300 + sgn * 64
        if mood == "panic":
            e = oval(ex - 44, 366, ex + 44, 454)
            c.drawPath(e, paint(WHITE_P))
            c.drawCircle(ex + look[0] * 16, 412 + look[1] * 12, 9, paint(INK))
            lid = 366 + 88 * max(bl, 0.0)
        else:
            e = oval(ex - 38, 388, ex + 38, 436)
            c.drawPath(e, paint(WHITE_P)); c.drawCircle(ex + look[0] * 12 - sgn * 4, 416, 10, paint(INK))
            lid = 408 + 28 * bl
        c.save(); c.clipPath(e, doAntiAlias=True)
        c.drawRect(skia.Rect.MakeLTRB(ex - 50, 300, ex + 50, lid), paint(SKIN))
        c.drawLine(ex - 50, lid, ex + 50, lid, paint(INK, 255, 6))
        c.restore()
        c.drawPath(e, paint(INK, 255, 5 if mood == "panic" else 4))
    if mood == "panic":
        hh = 90 * (0.72 + 0.4 * mo); ww = 108 * (1.04 - 0.12 * mo)
        m = oval(300 - ww / 2, 560, 300 + ww / 2, 560 + hh)
        c.drawPath(m, paint((96, 14, 22))); c.save(); c.clipPath(m, doAntiAlias=True)
        c.drawRect(skia.Rect.MakeLTRB(240, 556, 360, 578), paint(WHITE_P))
        c.drawPath(oval(262, 560 + hh * .55, 338, 560 + hh * 1.2), paint((210, 70, 80))); c.restore()
        c.drawPath(m, paint(INK, 255, 5))
    else:
        curve(c, (250, 588), (305, 618 + 6 * mo), (356, 576), 7)
    mu = skia.Path(); mu.moveTo(300, 528); mu.quadTo(250, 512, 205, 560); mu.quadTo(250, 548, 300, 552)
    mu.quadTo(350, 548, 395, 560); mu.quadTo(350, 512, 300, 528); mu.close()
    ht(c, mu, beard, shade(beard, .5), ang=-40, lo=.2, sp=5, edge=3.5, mis=False)

def cop(c, puff=True, live=False):
    """1961 traffic cop head with whistle, 600x760 local."""
    ht(c, P((140, 660), (460, 660), (520, 760), (80, 760)), NAVY, NAVY_D, ang=-60, lo=.3)       # shoulders
    ht(c, P((250, 640), (350, 640), (330, 720), (270, 720)), (230, 232, 236), ang=-40, lo=.5)  # shirt
    c.drawPath(P((285, 650), (315, 650), (308, 740), (292, 740)), paint(INK))                  # tie
    for ex in (152, 448): ht(c, oval(ex - 30, 380, ex + 30, 470), SKIN, SKIN_D, ang=-40, lo=.3)
    face = oval(160, 240, 440, 670)
    ht(c, face, SKIN, SKIN_D, ang=-35, lo=.45, hl=(255, 230, 210))
    if puff:   # puffed cheeks
        for sgn in (-1, 1): ht(c, oval(300 + sgn * 92 - 62, 470, 300 + sgn * 92 + 62, 590), (246, 170, 150), SKIN_D, ang=-40, lo=.4, mis=False, edge=3)
    # brows down (determined) + squint
    for sgn in (-1, 1):
        ex = 300 + sgn * 66
        c.drawPath(P((ex - sgn * 52, 362), (ex + sgn * 48, 384), (ex + sgn * 46, 402), (ex - sgn * 54, 380)), paint((70, 50, 40)))
        if not live:
            c.drawPath(oval(ex - 34, 404, ex + 34, 436), paint(WHITE_P)); c.drawCircle(ex, 422, 11, paint(INK))
            c.drawPath(oval(ex - 34, 404, ex + 34, 436), paint(INK, 255, 4))
    nose = skia.Path(); nose.moveTo(290, 430); nose.quadTo(268, 500, 290, 508); nose.quadTo(320, 516, 326, 496); nose.quadTo(316, 466, 308, 430); nose.close()
    ht(c, nose, (246, 170, 150), SKIN_D, ang=-40, lo=.2, edge=3.5, mis=False)
    mu = skia.Path(); mu.moveTo(300, 514); mu.quadTo(240, 506, 214, 548); mu.quadTo(260, 530, 300, 540); mu.quadTo(340, 530, 386, 548); mu.quadTo(360, 506, 300, 514); mu.close()
    ht(c, mu, (70, 50, 40), (30, 20, 16), ang=-40, lo=.2, sp=5, edge=3.5)
    # whistle
    ht(c, rr(268, 548, 368, 590, 14), (200, 206, 214), (90, 96, 110), ang=-70, lo=.3, hl=(255, 255, 255), sp=5)
    c.drawCircle(372, 569, 20, paint((200, 206, 214))); c.drawCircle(372, 569, 20, paint(INK, 255, 4))
    c.drawRect(skia.Rect.MakeLTRB(300, 552, 322, 562), paint(INK))
    c.drawPath(P((386, 580), (420, 640), (440, 700), close=False), paint((200, 206, 214), 255, 4))
    # cap
    crown = skia.Path(); crown.moveTo(150, 250); crown.quadTo(150, 120, 300, 100); crown.quadTo(450, 120, 450, 250); crown.close()
    ht(c, crown, NAVY, NAVY_D, ang=-60, lo=.3, hl=(120, 140, 200))
    ht(c, rr(150, 230, 450, 272, 10), (20, 22, 30), ang=-60, lo=.4)
    vis = skia.Path(); vis.moveTo(160, 268); vis.quadTo(300, 330, 440, 268); vis.lineTo(440, 280); vis.quadTo(300, 350, 160, 280); vis.close()
    ht(c, vis, (16, 16, 22), ang=-60, lo=.5)
    star = skia.Path()
    for k in range(10):
        r = 34 if k % 2 == 0 else 15; a = -math.pi / 2 + k * math.pi / 5
        (star.moveTo if k == 0 else star.lineTo)(300 + r * math.cos(a), 178 + r * math.sin(a))
    star.close(); ht(c, star, GOLD, GOLD_D, ang=-60, lo=.3, edge=3, mis=False)

def cop_eyes(c, look=(0, 0), bl=0.0):
    for sgn in (-1, 1):
        ex = 300 + sgn * 66
        e = oval(ex - 34, 404, ex + 34, 436)
        c.drawPath(e, paint(WHITE_P)); c.drawCircle(ex + look[0] * 12, 422 + look[1] * 5, 11, paint(INK))
        c.save(); c.clipPath(e, doAntiAlias=True); lid = 404 + 32 * bl
        c.drawRect(skia.Rect.MakeLTRB(ex - 40, 380, ex + 40, lid), paint(SKIN)); c.drawLine(ex - 40, lid, ex + 40, lid, paint(INK, 255, 5)); c.restore()
        c.drawPath(e, paint(INK, 255, 4))

def glove(c):
    """white glove, palm toward camera, 320x380"""
    palm = rr(70, 150, 250, 330, 50)
    fingers = []
    for k, (x, top) in enumerate(((82, 40), (126, 14), (170, 20), (212, 52))):
        fingers.append(rr(x, top, x + 40, 200, 20))
    th = skia.Path(); th.moveTo(70, 230); th.quadTo(10, 180, 22, 150); th.quadTo(44, 140, 90, 200); th.close()
    for f in fingers + [th, palm]: ht(c, f, WHITE_P, (170, 172, 184), ang=-50, lo=.35, sp=5.5)
    ht(c, rr(80, 310, 240, 372, 14), NAVY, NAVY_D, ang=-50, lo=.3)

def worker(c):
    """1951 factory worker in bed, head + blanket, thermometer, winking. 600x640"""
    ht(c, rr(20, 400, 580, 640, 40), (220, 70, 70), (130, 30, 30), ang=-60, lo=.35)           # blanket
    for k in range(6): c.drawLine(20, 430 + k * 36, 580, 430 + k * 36, paint(WHITE_P, 120, 6))
    ht(c, rr(60, 330, 540, 440, 50), WHITE_P, (190, 190, 200), ang=-50, lo=.4)               # pillow
    face = oval(190, 150, 410, 440)
    ht(c, face, SKIN, SKIN_D, ang=-35, lo=.45)
    c.save(); c.clipPath(face, doAntiAlias=True)
    rg = np.random.default_rng(5)
    for _ in range(160):   # stubble
        x, y = 210 + rg.random() * 180, 350 + rg.random() * 90
        c.drawCircle(x, y, 1.6, paint((90, 70, 60), 160))
    c.restore()
    # eyes: left open, right winking
    curve(c, (318, 292), (344, 274), (372, 292), 6)
    inkline(c, [(228, 252), (284, 246)], 9); inkline(c, [(316, 246), (374, 256)], 9)
    nose = skia.Path(); nose.moveTo(296, 300); nose.quadTo(280, 350, 298, 356); nose.quadTo(322, 360, 322, 340); nose.quadTo(312, 320, 306, 300); nose.close()
    ht(c, nose, (246, 160, 140), SKIN_D, ang=-40, lo=.2, edge=3.5, mis=False)
    curve(c, (262, 392), (300, 410), (338, 388), 6)
    # thermometer
    c.drawPath(P((310, 396), (420, 330), (428, 342), (318, 406)), paint(WHITE_P)); c.drawPath(P((310, 396), (420, 330), (428, 342), (318, 406)), paint(INK, 255, 3))
    c.drawPath(P((316, 400), (370, 368), (372, 374), (320, 404)), paint(RED)); c.drawCircle(426, 334, 9, paint(RED))
    # flat cap
    cap = skia.Path(); cap.moveTo(180, 230); cap.quadTo(190, 120, 310, 116); cap.quadTo(420, 120, 430, 210); cap.quadTo(330, 200, 180, 230); cap.close()
    ht(c, cap, (150, 120, 90), (80, 60, 40), ang=-60, lo=.3)
    bill = skia.Path(); bill.moveTo(180, 230); bill.quadTo(150, 250, 170, 262); bill.quadTo(260, 236, 330, 206); bill.close()
    ht(c, bill, (130, 100, 72), (70, 50, 34), ang=-60, lo=.3)

def worker_eye(c, look=(0, 0), bl=0.0):
    e = oval(230, 270, 282, 306)
    c.drawPath(e, paint(WHITE_P)); c.drawCircle(256 + look[0] * 10, 290 + look[1] * 4, 9, paint(INK))
    c.save(); c.clipPath(e, doAntiAlias=True); lid = 270 + 36 * bl
    c.drawRect(skia.Rect.MakeLTRB(220, 250, 292, lid), paint(SKIN)); c.drawLine(220, lid, 292, lid, paint(INK, 255, 4)); c.restore()
    c.drawPath(e, paint(INK, 255, 4))

def adman(c, live=False):
    """1981 ad man, head + shoulders, big glasses, grin. 600x760"""
    ht(c, P((120, 640), (480, 640), (540, 760), (60, 760)), (150, 110, 70), (90, 60, 34), ang=-60, lo=.3)   # brown suit
    ht(c, P((240, 630), (360, 630), (330, 700), (270, 700)), (240, 236, 210), ang=-40, lo=.5)
    ht(c, P((282, 650), (318, 650), (344, 760), (256, 760)), (60, 150, 140), (20, 80, 74), ang=-40, lo=.3, sp=5)   # wide tie
    for ex in (152, 448): ht(c, oval(ex - 30, 360, ex + 30, 450), SKIN, SKIN_D, ang=-40, lo=.3)
    face = oval(160, 200, 440, 650)
    ht(c, face, SKIN, SKIN_D, ang=-35, lo=.45, hl=(255, 230, 210))
    hair = skia.Path(); hair.moveTo(156, 330); hair.quadTo(140, 170, 300, 160); hair.quadTo(460, 166, 446, 320)
    hair.quadTo(420, 236, 330, 232); hair.quadTo(250, 250, 190, 250); hair.quadTo(170, 280, 156, 330); hair.close()
    ht(c, hair, (60, 40, 30), (20, 12, 8), ang=-60, lo=.2, hl=(200, 170, 140))
    for sgn in (-1, 1):   # big 80s glasses
        ex = 300 + sgn * 70
        g = rr(ex - 58, 350, ex + 58, 450, 26)
        c.drawPath(g, paint((200, 230, 240), 120))
        if not live: c.drawCircle(ex - sgn * 4, 402, 11, paint(INK))
        c.drawPath(P((ex - 40, 362), (ex - 10, 362), (ex - 40, 420)), paint((255, 255, 255), 120))
        c.drawPath(g, paint(INK, 255, 8))
        inkline(c, [(ex - 50, 330), (ex + 40, 322)], 9)
    inkline(c, [(286, 396), (314, 396)], 8)
    nose = skia.Path(); nose.moveTo(294, 440); nose.quadTo(272, 500, 294, 508); nose.quadTo(320, 512, 326, 492); nose.quadTo(316, 470, 308, 440); nose.close()
    ht(c, nose, SKIN, SKIN_D, ang=-40, lo=.2, edge=3.5, mis=False)
    grin = skia.Path(); grin.moveTo(214, 540); grin.quadTo(300, 640, 386, 540); grin.quadTo(300, 572, 214, 540); grin.close()
    c.drawPath(grin, paint(WHITE_P)); c.drawPath(grin, paint(INK, 255, 5))
    for k in range(1, 6): x = 214 + k * 29; c.drawLine(x, 548 + abs(k - 3) * -2, x, 574 + (6 - abs(k - 3) * 8), paint(INK, 200, 2.5))

def adman_eyes(c, look=(0, 0), bl=0.0):
    for sgn in (-1, 1):
        ex = 300 + sgn * 70
        if bl > 0.5: inkline(c, [(ex - 30, 402), (ex + 30, 402)], 6)
        else: c.drawCircle(ex + look[0] * 14, 402 + look[1] * 8, 11, paint(INK))

# ============================================================ PROPS
def coin(c, edge=False):
    """gold coin 160x160"""
    ht(c, circ(80, 80, 74), GOLD, GOLD_D, ang=-45, lo=.3, hl=GOLD_L, sp=5.5, edge=5)
    c.drawCircle(80, 80, 56, paint(GOLD_D, 255, 4))
    text(c, "$", 80, 108, 78, GOLD_D, shadow=False)
    c.drawPath(P((40, 50), (60, 36), (70, 46), (48, 62)), paint((255, 255, 255), 170))

def gold_bar(c):
    """gold bar 220x110"""
    top = P((40, 10), (180, 10), (210, 40), (10, 40)); front = P((10, 40), (210, 40), (200, 100), (20, 100))
    ht(c, front, GOLD, GOLD_D, ang=-60, lo=.25, sp=5.5, edge=4)
    ht(c, top, GOLD_L, GOLD, ang=-60, lo=.6, sp=5.5, edge=4)

def stamp_body(c):
    """rubber stamp, 420x460: knob, neck, wooden block, black rubber"""
    ht(c, oval(150, 10, 270, 120), (150, 30, 36), (80, 10, 16), ang=-60, lo=.3, hl=(255, 150, 150))
    ht(c, rr(186, 100, 234, 230, 14), (120, 76, 44), (60, 34, 18), ang=-60, lo=.3)
    ht(c, P((60, 230), (360, 230), (400, 360), (20, 360)), (150, 96, 56), (80, 46, 22), ang=-60, lo=.3, hl=(230, 190, 150))
    ht(c, rr(20, 360, 400, 420, 8), (40, 36, 40), (10, 8, 12), ang=-60, lo=.4)
    c.drawRect(skia.Rect.MakeLTRB(28, 420, 392, 446), paint(INK))

_IMPRINT_NOISE = None
def imprint_img(num=None, word="BLACK FRIDAY", c_=INK, w=560, h=200):
    key = f"imp_{word}_{num}_{c_}"
    def fn(c):
        rg = np.random.default_rng(hash(key) % 1000)
        c.saveLayer(None, None)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(14, 14, w - 14, h - 14), 18, 18), paint(c_, 255, 12))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(34, 34, w - 34, h - 34), 10, 10), paint(c_, 255, 4))
        tw = text_w(word, 92); sc = min(1.0, (w - 120 - (90 if num else 0)) / tw)
        f = skia.Font(FONT, 92 * sc)
        x0 = (w - (90 if num else 0)) / 2 - tw * sc / 2 + 6
        c.drawString(word, x0, h / 2 + 33 * sc, f, paint(c_))
        if num:
            c.drawCircle(w - 84, h / 2, 50, paint(c_)); text(c, str(num), w - 84, h / 2 + 30, 86, PAPER, shadow=False)
        # distress: knock out specks + dry streaks (deterministic)
        er = skia.Paint(AntiAlias=True); er.setBlendMode(skia.BlendMode.kClear)
        for _ in range(900):
            c.drawCircle(rg.random() * w, rg.random() * h, .6 + rg.random() * 2.4, er)
        for _ in range(16):
            y = rg.random() * h; c.drawRect(skia.Rect.MakeXYWH(rg.random() * w, y, 30 + rg.random() * 90, 1.5 + rg.random() * 2), er)
        c.restore()
    return sprite(key, w, h, fn)

def splatter(cv, x, y, tr, seed=1, n=16, rad=300, c_=INK):
    if tr < 0: return
    rg = np.random.default_rng(seed); k = ease_out(min(1, tr / 0.12))
    for _ in range(n):
        a = rg.random() * 2 * math.pi; d = rad * (.55 + .5 * rg.random()); r = 3 + rg.random() * 9
        cv.drawCircle(x + math.cos(a) * d * k, y + math.sin(a) * d * .55 * k, r * (0.4 + .6 * k), paint(c_, 230))

def stamp_slam(cv, x, y, tr, num=None, sc=1.0, rot=-6, word="BLACK FRIDAY"):
    """the signature move. tr = time relative to impact (s). Body falls in big (toward camera), squashes,
    lifts off toward camera; imprint stays from impact on."""
    body = sprite("stamp", 420, 460, stamp_body)
    imp = imprint_img(num, word)
    if tr >= 0:
        bounce = 1 + 0.06 * (1 - ease_out(min(1, tr / 0.18)))
        splatter(cv, x, y, tr, seed=int(x + y) % 97)
        blit(cv, imp, x, y, sc * .84 * bounce, rot, a=255 * min(1, tr / 0.03 + .4))
    shot = "stamp2" if has_plate("stamp2") else ("stamp" if has_plate("stamp") else None)
    if shot:
        if tr >= 0: gloss(cv, imp, x, y, sc * .84, rot, tr)
        # plate impact point (rubber centre at frame 9) is at canvas (360, 693)
        plate(cv, shot, 9 + tr * 30, dx=x - 360, dy=y - 693, sc=sc, rot=rot, pivot=(360, 693))
        return
    if -0.28 <= tr < 0:
        k = ease(1 + tr / 0.28)
        blit(cv, body, x, y - 240 * sc * (1 - k) - 30 * sc, sc * lerp(2.3, 1.15, k), rot, ay=.88, a=255 * min(1, (tr + .28) / .08))
    elif 0 <= tr < 0.12:
        blit(cv, body, x, y - 30 * sc, sc * 1.15, rot, ay=.88, sy=1 - 0.12 * math.sin(math.pi * tr / 0.12))
    elif 0.12 <= tr < 0.5:
        k = ease((tr - 0.12) / 0.38)
        blit(cv, body, x + 40 * k, y - 30 * sc - 520 * k, sc * lerp(1.15, 2.4, k), rot + 14 * k, ay=.88, a=255 * (1 - k ** 3))

def gloss(cv, imp, x, y, sc, rot, tr):
    """wet-ink sheen sweeping across a fresh imprint (0.1-0.6 s after impact)"""
    u = (tr - 0.1) / 0.5
    if not 0 < u < 1: return
    w, h = imp.width() / SPS, imp.height() / SPS
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(sc, sc)
    cv.clipRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h))
    sx = -w / 2 - 80 + u * (w + 160)
    cv.drawPath(P((sx, -h / 2), (sx + 50, -h / 2), (sx - 10, h / 2), (sx - 60, h / 2)), paint((255, 255, 255), 70 * math.sin(math.pi * u)))
    cv.restore()

def newspaper(c, w, h, mast, head, sub="", cols=3, tone=PAPER, seed=3):
    """generic newspaper page (fictional masthead, placeholder text bars)"""
    ht(c, rr(0, 0, w, h, 4), tone, PAPER_D, ang=-60, lo=.7, sp=7, edge=3)
    text(c, mast, w / 2, 70, 44, INK, shadow=False, font=FONT_M)
    c.drawLine(24, 92, w - 24, 92, paint(INK, 255, 4)); c.drawLine(24, 100, w - 24, 100, paint(INK, 255, 1.5))
    tw = text_w(head, 92); s = min(1.0, (w - 48) / tw)
    text(c, head, w / 2, 190, 92 * s, INK, shadow=False)
    if sub: text(c, sub, w / 2, 236, 30, INK, shadow=False, font=FONT_M)
    rg = np.random.default_rng(seed); cw = (w - 48) / cols
    for k in range(cols):
        x0 = 24 + k * cw + 8
        for j in range(int((h - 290) / 18)):
            ln = cw - 16 - (rg.random() * 40 if rg.random() < .2 else 0)
            c.drawRect(skia.Rect.MakeXYWH(x0, 270 + j * 18, ln, 7), paint(INK, 70))

def tv_set(c):
    """flat TV on a stand, 520x420"""
    ht(c, rr(10, 10, 510, 330, 16), (26, 26, 32), (8, 8, 10), ang=-60, lo=.4, hl=(120, 120, 140))
    scr = rr(32, 30, 488, 310, 6)
    c.drawPath(scr, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(32, 30), (488, 310)], [col((40, 220, 250)), col((10, 60, 140)), col((200, 40, 140))])))
    c.save(); c.clipPath(scr, doAntiAlias=True)
    c.drawPath(P((32, 30), (220, 30), (60, 310), (32, 310)), paint((255, 255, 255), 50)); c.restore()
    ht(c, P((230, 330), (290, 330), (300, 380), (220, 380)), (40, 40, 46), ang=-60, lo=.3)
    ht(c, rr(150, 376, 370, 404, 10), (40, 40, 46), ang=-60, lo=.3)

def price_tag(c, txt="-70%"):
    """swinging sale tag 300x200 (string hole at left)"""
    tg = P((60, 20), (290, 20), (290, 180), (60, 180), (10, 100))
    ht(c, tg, RED, (140, 20, 30), ang=-60, lo=.4, edge=5)
    c.drawCircle(46, 100, 12, paint(PAPER)); c.drawCircle(46, 100, 12, paint(INK, 255, 4))
    text(c, txt, 178, 128, 80, WHITE_P, shadow=False)

def columns_facade(c, w=800, h=760, tone=(226, 204, 160)):
    """Greek-temple bank facade (generic Wall Street)"""
    ped = P((40, 160), (w / 2, 20), (w - 40, 160))
    ht(c, ped, tone, shade(tone, .62), ang=-60, lo=.45)
    ht(c, rr(30, 160, w - 30, 210, 4), tone, shade(tone, .62), ang=-60, lo=.5)
    for k in range(6):
        x = 80 + k * (w - 160) / 5
        ht(c, rr(x - 32, 210, x + 32, h - 70, 4), tone, shade(tone, .55), ang=-30, lo=.35, sp=6)
        for j in range(1, 4): c.drawLine(x - 32 + j * 16, 220, x - 32 + j * 16, h - 80, paint(INK, 90, 2))
    ht(c, rr(10, h - 70, w - 10, h, 4), tone, shade(tone, .62), ang=-60, lo=.5)

def car_top(c, body=(60, 160, 220)):
    """car seen from above, 90x170"""
    ht(c, rr(8, 6, 82, 164, 24), body, shade(body, .5), ang=-60, lo=.35, sp=5, edge=3.5)
    c.drawPath(rr(18, 40, 72, 72, 8), paint((30, 40, 60))); c.drawPath(rr(18, 112, 72, 136, 8), paint((30, 40, 60)))
    c.drawPath(rr(14, 74, 76, 110, 6), paint(shade(body, .8)))
    c.drawCircle(18, 12, 6, paint((255, 240, 160))); c.drawCircle(72, 12, 6, paint((255, 240, 160)))

def tombstone(c):
    """380x520"""
    t = skia.Path(); t.moveTo(30, 520); t.lineTo(30, 190); t.quadTo(30, 20, 190, 20); t.quadTo(350, 20, 350, 190); t.lineTo(350, 520); t.close()
    ht(c, t, (150, 156, 170), (70, 74, 90), ang=-50, lo=.35, hl=(230, 235, 245))
    text(c, "R.I.P.", 190, 170, 64, INK, shadow=False)
    text(c, "BLACK", 190, 270, 60, INK, shadow=False); text(c, "FRIDAY", 190, 336, 60, INK, shadow=False)
    text(c, "1869 - ?", 190, 420, 40, INK, shadow=False, font=FONT_M)

def cart(c):
    """shopping cart with boxes, 520x460"""
    for (l, t_, r_, b_, cc) in ((90, 60, 230, 220, (230, 70, 70)), (220, 30, 380, 220, CY), (360, 90, 470, 220, GOLD), (150, 0, 280, 90, (120, 200, 90))):
        ht(c, rr(l, t_, r_, b_, 6), cc, shade(cc, .5), ang=-60, lo=.4, sp=6)
        c.drawLine((l + r_) / 2, t_, (l + r_) / 2, b_, paint(WHITE_P, 200, 8))
    basket = P((40, 200), (500, 200), (450, 360), (100, 360))
    c.drawPath(basket, paint((210, 214, 224), 70))
    for k in range(9): x = 40 + k * 57.5; c.drawLine(x, 200, 100 + k * 43.75, 360, paint((90, 96, 110), 255, 4))
    for k in range(4): y = 200 + k * 53; c.drawLine(40 + k * 20, y, 500 - k * 17, y, paint((90, 96, 110), 255, 4))
    c.drawPath(basket, paint(INK, 255, 6))
    inkline(c, [(500, 200), (530, 130), (560, 130)], 8)
    inkline(c, [(100, 360), (90, 400), (460, 400)], 8)
    for x in (120, 430): c.drawCircle(x, 420, 26, paint(INK)); c.drawCircle(x, 420, 10, paint((150, 150, 160)))

def ledger_page(c, w=600, h=520):
    ht(c, rr(0, 0, w, h, 6), (236, 238, 220), (190, 196, 170), ang=-60, lo=.7, sp=7, edge=3)
    for j in range(13): c.drawLine(20, 80 + j * 34, w - 20, 80 + j * 34, paint((90, 150, 190), 120, 2))
    for x in (90, w - 170): c.drawLine(x, 40, x, h - 20, paint((200, 60, 60), 150, 2))
    text(c, "LEDGER", 140, 56, 34, INK, align="l", shadow=False, font=FONT_M)

# ============================================================ SCENES
def coins_burst(cv, t, n=16, cx=360, cy=560, seed=7, speed=1.0, a=255):
    img = sprite("coin", 160, 160, coin)
    rg = np.random.default_rng(seed)
    for k in range(n):
        ang = rg.random() * 2 * math.pi; spd = (260 + 420 * rg.random()) * speed; z0 = rg.random() * .8
        tt = (t * (0.9 + .4 * rg.random()) + z0)
        d = spd * tt; zz = .35 + tt * 1.35
        x = cx + math.cos(ang) * d; y = cy + math.sin(ang) * d * .9 - 60 * tt
        spin = abs(math.cos(tt * (5 + 6 * rg.random()) + k))
        blit(cv, img, x, y, .55 * zz, rg.random() * 360, sx=max(.12, spin), a=a)

def _coat(c):
    """banker's coat/shoulders behind the desk, 700x300"""
    ht(c, P((120, 40), (580, 40), (700, 300), (0, 300)), (34, 30, 40), (12, 10, 16), ang=-60, lo=.35)
    ht(c, P((300, 20), (400, 20), (380, 140), (320, 140)), WHITE_P, ang=-40, lo=.5, sp=5)
    ht(c, P((330, 40), (370, 40), (362, 150), (338, 150)), (120, 16, 28), ang=-50, lo=.3, sp=5)

def scn_hook(cv, t, D, E):
    """frame 0: the banker behind his desk, a tower of gold already toppling at camera (Blender rigid-body
    physics). Logic: the coins fall because the tower tips; his jaw drops ONCE as it collapses and stays open;
    his eyes follow the coins down to the camera. No idle mouth motion."""
    tt = max(0.0, t)
    draw_bg(cv, burst_bg("hook2", (206, 28, 40), (60, 6, 16), rays=20), sc=1.0 + .03 * tt)
    # impact shake when the towers hit the desk (~0.35 s), decaying, no strobe
    cv.save(); shake(cv, tt - 0.38, 9, .4)
    jaw = spring(tt - 0.34, 11, 7)                       # 0 -> 1 once, small overshoot, then holds
    mo = lerp(-1.1, 1.0, jaw) + 0.04 * math.sin(tt * 31) * jaw   # held scream with a fear tremble
    look = (lerp(0.15, 0.0, ease(clamp((tt - .5) / .5))), lerp(0.9, 0.35, ease(clamp((tt - .3) / .6))))
    face = sprite("fin_panic_L", 600, 780, lambda c: financier(c, "panic", live=True))
    over = lambda c: fin_face(c, "panic", look, 0.0, mo)
    z = 1.0 + 0.05 * ease_out(clamp(tt / 1.8))
    blit(cv, sprite("coat", 700, 300, _coat), 360, 760, 1.0)
    blit(cv, face, 360, 330 + 8 * jaw, z, -2 + 2.5 * math.sin(tt * 1.8), over=over, shadow=(12, 18, 100))
    # sweat drops only after the shock lands
    if tt > .4:
        for k, (sx_, sy_, dx) in enumerate(((200, 250, -1), (530, 230, 1))):
            ph = ((tt - .4) * 1.2 + k * .4) % 1.0
            cv.drawPath(oval(sx_ + dx * 50 * ph - 8, sy_ + 90 * ph * ph - 12, sx_ + dx * 50 * ph + 8, sy_ + 90 * ph * ph + 12),
                        paint((200, 240, 255), 220 * (1 - ph)))
    if not plate(cv, "tower", 1 + tt * 30):
        coins_burst(cv, tt, 10, seed=3, speed=.8)
    cv.restore()

def scn_vortex(cv, t, D, E):
    """3D time tunnel (Blender, rendered on the RX 6700 XT): coins swirl around the banker, he is flung out,
    the camera dives through the tunnel into a store with a wall of TVs. Opaque plate, captions on top."""
    tt = max(0.0, t)
    push = 1.0 + 0.045 * ease(clamp((tt - 2.75) / 1.2))       # keeps drifting in after the landing: never frozen
    cv.save(); cv.translate(360, 560); cv.scale(push, push); cv.translate(-360, -560)
    ok = plate(cv, "vortex", 1 + tt * 30, sc=1.0)
    cv.restore()
    if not ok: scn_hook(cv, t, D, E)

def scn_tv(cv, t, D, E):
    draw_bg(cv, burst_bg("tv", (40, 200, 240), (8, 40, 90), rays=16, ray_c=(80, 230, 255)), sc=1.0 + .04 * t)
    tv = sprite("tv", 520, 420, tv_set); tag = sprite("tag", 300, 200, price_tag)
    k = ease_back(min(1, t / 0.35), 1.6)
    blit(cv, tv, 360, 470, (0.6 + 0.62 * k) * (1 + .04 * t), -2)
    # BLACK FRIDAY on the screen
    blit(cv, imprint_img(None, "BLACK FRIDAY", c_=WHITE_P), 360, 425, 0.92 * k * (1 + .04 * t), -2, a=255 * clamp((t - .15) / .1))
    sw = 18 * math.sin(t * 7) * math.exp(-t * 1.5)
    blit(cv, tag, 470, 230, 0.85 * ease_back(clamp((t - .2) / .3)), 20 + sw, ax=.1, ay=.5)
    for k2 in range(5):   # sparkle stars
        ph = (t * 1.3 + k2 * .21) % 1.0; x = 140 + k2 * 110; y = 200 + (k2 % 2) * 460
        s = 18 * math.sin(math.pi * ph)
        cv.drawPath(P((x, y - s * 2), (x + s * .5, y), (x, y + s * 2), (x - s * .5, y)), paint(WHITE_P, 230))
        cv.drawPath(P((x - s * 2, y), (x, y + s * .5), (x + s * 2, y), (x, y - s * .5)), paint(WHITE_P, 230))

def year_card(cv, t, year, num, tone, dy=0):
    """big stamped year with the countdown badge"""
    k = ease_back(min(1, t / 0.25), 2.0)
    br = 1 + 0.035 * t                                   # keeps drifting toward camera: never frozen
    cv.save(); cv.translate(360, 300 + dy); cv.rotate(-4 + 1.2 * math.sin(t * 2.2)); cv.scale(lerp(1.6, 1.0, k) * br, lerp(1.6, 1.0, k) * br)
    a = 255 * min(1, t / .06)
    text(cv, year, 0, 70, 220, INK, a, shadow=False)
    cv.drawCircle(250, -110, 62, paint(RED, a)); text(cv, f"#{num}", 250, -82, 64, WHITE_P, a, shadow=False)
    cv.restore()

def scn_e1869(cv, t, D, E):
    tc = ev(E, "corner", 1.2)
    def deco(c):
        columns_facade(c, 800, 760)
    bg = flat_bg("e1869", (238, 214, 160), (176, 134, 76))
    draw_bg(cv, bg, sc=1.0 + .03 * t)
    fac = sprite("facade", 800, 760, deco)
    blit(cv, fac, 360, 560 + 10 * t, 0.98, a=255 if t >= tc else 120)
    if t < tc + 0.25:
        a = 255 * (1 - clamp((t - tc) / .25))
        cv.saveLayerAlpha(None, int(a)); year_card(cv, t, "1869", 1, None, dy=-20); cv.restore()
    if t >= tc:
        u = t - tc
        bar = sprite("bar", 220, 110, gold_bar)
        n = min(9, int(u / 0.16) + 1)
        for k in range(n):
            row = [0, 0, 0, 0, 1, 1, 1, 2, 2][k]; col_i = [0, 1, 2, 3, 0, 1, 2, 0, 1][k]
            x = 360 + (col_i - (3 - row) / 2 * 1.0 - .0) * 150 - 0; y = 700 - row * 80
            x = 360 + (col_i - [1.5, 1.0, .5][row]) * 150
            drop = 1 - ease_out(clamp((u - k * .16) / .18))
            blit(cv, bar, x, y - 160 * drop, 0.75, a=255 * (1 - drop * .6))
        smirk = sprite("fin_smirk_L", 600, 780, lambda c: financier(c, "smirk", live=True))
        smirk2 = sprite("fin_smirk2_L", 600, 780, lambda c: financier(c, "smirk", beard=(60, 50, 46), live=True))
        k2 = spring(u * .9, 10, 6)
        lk = (0.9, 0.3) if u > .3 else saccade(t, 5, .4, .8)
        o1 = lambda c: fin_face(c, "smirk", lk, blink(t, 11, 2.0), 0.6)
        o2 = lambda c: fin_face(c, "smirk", (0.9, 0.3), blink(t + .7, 12, 2.3), 0.6, beard=(60, 50, 46))
        blit(cv, smirk, 130 - 200 * (1 - k2), 470 + 6 * math.sin(t * 5), 0.52, 6 + 2 * math.sin(t * 3), over=o1, shadow=(10, 14, 90))
        blit(cv, smirk2, 590 + 200 * (1 - k2), 470 + 6 * math.sin(t * 5 + 1), 0.52, -6 - 2 * math.sin(t * 3), sx=-1, over=o2, shadow=(-10, 14, 90))
        # rising price line (greed)
        g = ev(E, "gold", tc + 1.5)
        pass

def scn_crash(cv, t, D, E):
    bg = flat_bg("crash", (70, 14, 22), (20, 4, 8))
    draw_bg(cv, bg, sc=1.02)
    # plunging price chart
    pts = [(40, 260), (130, 230), (210, 250), (290, 200), (360, 215)]
    k = clamp(t / 0.9)
    pts2 = pts + [(lerp(360, 680, k), lerp(215, 760, ease(k)))]
    p = skia.Path(); p.moveTo(*pts2[0])
    for q in pts2[1:]: p.lineTo(*q)
    cv.drawPath(p, paint(RED, 140, 22, blur=12)); cv.drawPath(p, paint(RED, 255, 12))
    ex, ey = pts2[-1]
    cv.drawPath(P((ex, ey + 30), (ex - 26, ey - 10), (ex + 26, ey - 10)), paint(RED))
    for j in range(5): cv.drawLine(30, 200 + j * 130, 690, 200 + j * 130, paint(WHITE_P, 30, 2))
    text(cv, "GOLD", 60, 170, 58, GOLD, align="l", shadow=False)
    # coins tumbling down + bars sliding off
    img = sprite("coin", 160, 160, coin); bar = sprite("bar", 220, 110, gold_bar)
    rg = np.random.default_rng(5)
    if False:
        for k2 in range(14):
            x = 60 + rg.random() * 600; v = 500 + rg.random() * 500; t0 = rg.random() * .5
            y = 120 + (t - t0) * v + 200 * (t - t0) ** 2
            if t > t0 and y < 1400: blit(cv, img, x, y, .42, (t - t0) * 300 * (1 if k2 % 2 else -1), sx=max(.15, abs(math.cos(t * 6 + k2))))
    for k2 in range(3):
        tt = t - .2 - k2 * .15
        if tt > 0: blit(cv, bar, 200 + k2 * 160, 560 + 600 * tt * tt, .7, 30 * tt * (1 if k2 % 2 else -1))
    face = sprite("fin_panic_L", 600, 780, lambda c: financier(c, "panic", live=True))
    lk = (lerp(-.2, .8, ease(clamp(t / .9))), lerp(-.4, .9, ease(clamp(t / .9))))   # eyes ride the plunging line
    over = lambda c: fin_face(c, "panic", lk, 0.0, 1.0 + 0.04 * math.sin(t * 29))
    blit(cv, face, 360, 560, .55 + .05 * t, -6 * math.sin(t * 9) * math.exp(-t * 2), over=over, shadow=(10, 16, 100))

def page_scene(cv, t, slam_t, key, mast, head, sub, num, tone=PAPER, bgk=("pg", (60, 50, 44), (20, 16, 14)), extra=None, rot=-3):
    bg = flat_bg(bgk[0], bgk[1], bgk[2]); draw_bg(cv, bg, sc=1.03)
    pg = sprite(key, 620, 860, lambda c: newspaper(c, 620, 860, mast, head, sub, tone=tone, seed=len(key)))
    cv.save(); shake(cv, t - slam_t, 14, .35)
    blit(cv, pg, 360, 470 + 10 * math.sin(t * .8), 1.0 + .03 * t, rot)
    if extra: extra(cv, t)
    stamp_slam(cv, 360, 560, t - slam_t, num, 1.0, -8)
    cv.restore()

def scn_stamp1(cv, t, D, E):
    page_scene(cv, t, ev(E, "slam", .6), "pg1869", "THE EVENING LEDGER", "GOLD PANIC", "WALL STREET  ·  SEPT. 24, 1869", 1,
               tone=(236, 220, 186), bgk=("pg1", (70, 50, 30), (24, 16, 10)))

def scn_e1951(cv, t, D, E):
    ts = ev(E, "sick", 1.0)
    def deco(c):
        c.drawRect(skia.Rect.MakeLTRB(0, 820, W + 400, H + 400), paint((40, 90, 86)))
        for k in range(9): c.drawRect(skia.Rect.MakeXYWH(40 + k * 130, 160, 70, 480), paint((60, 140, 132), 120))
    draw_bg(cv, flat_bg("e1951", (130, 200, 186), (50, 110, 104), deco), sc=1.0 + .03 * t)
    if t < ts + 0.25:
        a = 255 * (1 - clamp((t - ts) / .25))
        cv.saveLayerAlpha(None, int(a)); year_card(cv, t, "1951", 2, None, dy=-20); cv.restore()
    # punch-card rack: 8 cards, 4 vanish ("half the factory")
    rk = ease_out(clamp((t - ts + .1) / .3)) if t >= ts - .1 else 0
    if rk > 0:
        cv.save(); cv.translate(0, 0)
        ht_rack = sprite("rack", 640, 300, _rack)
        blit(cv, ht_rack, 360, 230, 1.0, a=255 * rk)
        for k in range(8):
            x = 80 + k * 80; gone = k % 2 == 1
            u = clamp((t - ts - .4 - k * .05) / .25) if gone else 0
            if u < 1: blit(cv, sprite("card", 60, 170, _card), x, 225 - 260 * ease(u), 1.0, a=255 * (1 - u))
        cv.restore()
        bed = sprite("worker", 600, 640, worker)
        k3 = spring(t - ts - .5, 9, 5)
        over = lambda c: worker_eye(c, saccade(t, 31, .5, .8), blink(t, 32, 2.0))
        blit(cv, bed, 360, 600 + 300 * (1 - k3), .92, -2 + 1.5 * math.sin(t * 2), sy=1 + .012 * math.sin(t * 3), over=over, shadow=(10, 18, 90))
        ta = ev(E, "thx", ts + 1.6)
        if t > ta: blit(cv, sprite("cal", 220, 240, _calendar), 600, 470, ease_back(clamp((t - ta) / .3)), 8)

def _rack(c):
    ht(c, rr(0, 0, 640, 300, 12), (150, 150, 140), (80, 80, 74), ang=-60, lo=.5)
    text(c, "TIME CARDS", 320, 50, 40, INK, shadow=False, font=FONT_M)
    for k in range(8): c.drawRect(skia.Rect.MakeXYWH(50 + k * 80, 120, 60, 150), paint((60, 60, 56)))

def _card(c):
    ht(c, rr(2, 2, 58, 168, 4), (236, 222, 170), (190, 170, 110), ang=-60, lo=.6, sp=5, edge=3)
    for j in range(6): c.drawLine(10, 40 + j * 20, 50, 40 + j * 20, paint(INK, 120, 2))

def _calendar(c):
    ht(c, rr(0, 20, 220, 240, 10), WHITE_P, (190, 190, 200), ang=-60, lo=.6)
    c.drawRect(skia.Rect.MakeLTRB(0, 20, 220, 80), paint(RED)); text(c, "NOV", 110, 66, 40, WHITE_P, shadow=False)
    text(c, "FRI", 110, 140, 44, INK, shadow=False, font=FONT_M)
    text(c, "THX+1", 110, 205, 40, INK, shadow=False)
    c.drawPath(oval(20, 96, 200, 226), paint(RED, 255, 6))

def scn_stamp2(cv, t, D, E):
    boss = sprite("adman_boss", 600, 760, adman)
    def extra(cv_, t_):
        pass
    page_scene(cv, t, ev(E, "slam", .7), "pg1951", "TRADE MONTHLY", "THE DAY AFTER", "FOR FACTORY BOSSES  ·  NOV. 1951", 2,
               tone=(214, 232, 224), bgk=("pg2", (30, 70, 66), (10, 26, 24)), rot=3)

def scn_y1961(cv, t, D, E):
    def deco(c):
        # Philadelphia dusk skyline: generic towers + a city-hall style clock tower
        rg = np.random.default_rng(4)
        for k in range(14):
            x = k * 90 - 40; h = 300 + rg.random() * 380
            c.drawRect(skia.Rect.MakeXYWH(x, 900 - h, 80, h + 400), paint((20, 26, 60)))
            for j in range(int(h / 40)):
                for i in range(3):
                    if rg.random() < .45: c.drawRect(skia.Rect.MakeXYWH(x + 10 + i * 24, 920 - h + j * 40, 12, 18), paint((255, 220, 120), 200))
        tx = 560
        c.drawRect(skia.Rect.MakeXYWH(tx - 60, 260, 120, 900), paint((26, 30, 66)))
        c.drawPath(P((tx - 50, 260), (tx, 120), (tx + 50, 260)), paint((26, 30, 66)))
        c.drawCircle(tx, 330, 34, paint((255, 236, 170), 220))
        c.drawRect(skia.Rect.MakeXYWH(tx - 4, 80, 8, 50), paint((26, 30, 66)))
    draw_bg(cv, flat_bg("e1961", (60, 70, 160), (230, 120, 90), deco), dy=-20 * t, sc=1.05)
    # headlights glow band
    for k in range(7):
        x = 60 + k * 100 + 30 * math.sin(t + k)
        cv.drawCircle(x, 1150, 50, paint((255, 240, 180), 120, blur=30))
    face = sprite("cop_L", 600, 760, lambda c: cop(c, live=True)); gl = sprite("glove", 320, 380, glove)
    k = spring(t, 11, 6)
    cv.save(); shake(cv, t, 8, .3)
    puff = 1 + 0.025 * max(0, math.sin(t * 17)) * clamp(1 - t / 1.4)
    over = lambda c: cop_eyes(c, (0.15 * math.sin(t * 2), 0), blink(t + .6, 21, 2.2))
    blit(cv, face, 320, 450, 1.05 + .08 * t, -3, sx=puff, over=over, shadow=(16, 24, 110))
    blit(cv, gl, 610, 650, (0.6 + .3 * k) * (1 + .1 * t), 14 - 10 * k, shadow=(12, 18, 100))
    cv.restore()
    # whistle sound lines
    for j in range(3):
        a = 255 * clamp(1 - t / 1.2)
        cv.drawLine(470 + j * 30, 560 - j * 40, 520 + j * 40, 520 - j * 60, paint(WHITE_P, a, 8))
    year_card(cv, t, "1961", 3, None, dy=-170) if t < 0.0 else None

def jam_map(cv, t):
    def deco(c):
        c.drawPaint(paint((214, 206, 186)))
        for x in (120, 360, 600):
            c.drawRect(skia.Rect.MakeXYWH(x - 50, -400, 100, 2200), paint((70, 72, 80)))
        for y in (240, 560, 880):
            c.drawRect(skia.Rect.MakeXYWH(-400, y - 50, 1600, 100), paint((70, 72, 80)))
        for x in (120, 360, 600):
            for y in range(-400, 1800, 60): c.drawRect(skia.Rect.MakeXYWH(x - 3, y, 6, 30), paint((240, 230, 180), 160))
        rg = np.random.default_rng(9)
        for bx in (0, 240, 480, 720):
            for by in (0, 320, 640, 960):
                c.drawRect(skia.Rect.MakeXYWH(bx - 60 + 20, by + 20, 160, 160), paint((180 + rg.integers(0, 40), 160, 130)))
    draw_bg(cv, flat_bg("jam", (214, 206, 186), (190, 180, 160), deco), sc=1.0 + .05 * t)
    cols = [(60, 160, 220), (230, 70, 70), (255, 198, 34), (120, 200, 90), (240, 240, 240), (170, 90, 200)]
    rg = np.random.default_rng(12)
    for lane in range(3):
        x = 120 + lane * 240
        for k in range(9):
            img = sprite(f"car{(k + lane) % 6}", 90, 170, lambda c, b=cols[(k + lane) % 6]: car_top(c, b))
            target = 1180 - k * 175
            y = target + 900 * (1 - ease_out(clamp(t / (0.9 + k * .12)))) + (lane % 2) * 40
            blit(cv, img, x + 25, y, .82)
    for lane in range(3):
        y = 240 + lane * 320
        for k in range(6):
            img = sprite(f"car{(k + lane + 3) % 6}", 90, 170, lambda c, b=cols[(k + lane + 3) % 6]: car_top(c, b))
            x = 680 - k * 120 - 800 * (1 - ease_out(clamp(t / (1.0 + k * .1))))
            blit(cv, img, x, y - 25, .82, 90)
    # red jam halos
    for (x, y) in ((120, 560), (360, 240), (600, 880), (360, 560)):
        cv.drawCircle(x, y, 70 + 10 * math.sin(t * 4), paint(RED, 70 * clamp(t / .8), 10))

# ---------------------------------------------------------------- classic cartoon robber (striped shirt, mask, beanie, swag sack)
STRIPE_D = (24, 24, 30); PANTS = (34, 34, 42); SACK = (178, 128, 66); SACK_D = (130, 88, 40)
def _limb(cv, p0, a1, l1, a2, l2, w, c):
    """two-segment limb; angles from straight down (radians, + = forward/+x). returns end point"""
    p1 = (p0[0] + l1 * math.sin(a1), p0[1] + l1 * math.cos(a1)); p2 = (p1[0] + l2 * math.sin(a2), p1[1] + l2 * math.cos(a2))
    for ww, cc in ((w + 10, INK), (w, c)):
        pt = paint(cc, 255, ww); pt.setStrokeCap(skia.Paint.kRound_Cap); pt.setStrokeJoin(skia.Paint.kRound_Join)
        pa = skia.Path(); pa.moveTo(*p0); pa.lineTo(*p1); pa.lineTo(*p2); cv.drawPath(pa, pt)
    return p2
def _shoe(cv, p, tilt, c=(30, 30, 36)):
    cv.save(); cv.translate(*p); cv.rotate(tilt)
    cv.drawPath(rr(-14, -12, 44, 14, 12), paint(c)); cv.drawPath(rr(-14, -12, 44, 14, 12), paint(INK, 255, 5)); cv.restore()
def robber(cv, x, y, sc, u, startled=0.0, look=0.0, face=1, carry="tv"):
    """hip at (x, y). u drives the tiptoe cycle. startled 0..1 = frozen by the whistle. look -1..1 = eyes back/forward"""
    ph = 2 * math.pi * u * 1.5 * (1 - startled)
    bob = -10 * abs(math.sin(ph)) * (1 - startled) - 46 * startled
    cv.save(); cv.translate(x, y + bob); cv.scale(face * sc, sc)
    cv.drawOval(skia.Rect(-90, 190 - bob, 110, 214 - bob), paint((0, 0, 0), 60))      # shadow stays on the ground
    # swag sack over the back shoulder (behind everything)
    cv.save(); cv.translate(-88, -215); cv.rotate(-8 + 4 * math.sin(ph + .6) * (1 - startled) + 10 * startled)
    if carry == "tv":
        cv.save(); cv.rotate(-18); cv.drawPath(rr(-34, -150, 70, -60, 8), paint((60, 50, 44))); cv.drawPath(rr(-34, -150, 70, -60, 8), paint(INK, 255, 5))
        cv.drawPath(rr(-22, -140, 44, -76, 10), paint((150, 200, 190))); cv.drawLine(10, -150, -10, -185, paint(INK, 255, 4)); cv.drawLine(20, -150, 40, -188, paint(INK, 255, 4)); cv.restore()
    sk = P((-80, 10), (-96, -40), (-70, -95), (-20, -112), (40, -100), (78, -50), (84, 20), (50, 70), (-40, 72))
    cv.drawPath(sk, paint(SACK)); cv.drawPath(P((-80, 10), (-40, 72), (50, 70), (84, 20), (40, 40), (-30, 40)), paint(SACK_D))
    cv.drawPath(sk, paint(INK, 255, 6))
    cv.drawPath(P((-26, -108), (6, -138), (30, -106)), paint(SACK)); cv.drawPath(P((-26, -108), (6, -138), (30, -106)), paint(INK, 255, 5))
    text(cv, "$", 0, 30, 96, (250, 246, 230), shadow=False)
    cv.restore()
    # back leg + back arm (holding the sack neck)
    ab = 0.42 * math.sin(ph + math.pi) * (1 - startled) - .1 * startled
    e = _limb(cv, (-12, 0), ab, 100, ab - 0.5 - 0.3 * max(0, math.sin(ph + math.pi + 1)), 100, 40, shade(PANTS, .75))
    _shoe(cv, e, -28 if math.sin(ph + math.pi) > 0 else -8)
    _limb(cv, (-4, -175), math.pi + .9, 70, math.pi + .1, 62, 32, shade(STRIPE_D, 1.0))
    # torso: striped shirt, leaning forward
    cv.save(); cv.rotate(10)
    body = rr(-58, -205, 60, 18, 44)
    cv.save(); cv.clipPath(body, doAntiAlias=True)
    cv.drawRect(skia.Rect(-80, -230, 80, 40), paint((246, 244, 238)))
    for k in range(-9, 2): cv.drawRect(skia.Rect(-80, k * 26 - 2, 80, k * 26 + 11), paint(STRIPE_D))
    cv.drawRect(skia.Rect(-80, -10, 80, 40), paint(PANTS))
    cv.restore(); cv.drawPath(body, paint(INK, 255, 6)); cv.restore()
    # front leg
    af = 0.42 * math.sin(ph) * (1 - startled) + .15 * startled
    e = _limb(cv, (14, 0), af, 100, af - 0.5 - 0.3 * max(0, math.sin(ph + 1)), 100, 40, PANTS)
    _shoe(cv, e, -28 if math.sin(ph) > 0 else -8)
    # front arm: sneaky "tiptoe" arm, flies up when startled
    sw = .25 * math.sin(ph) * (1 - startled)
    _limb(cv, (58, -170), lerp(1.2 + sw, 2.6, startled), 66, lerp(.1 + sw, 3.3, startled), 60, 32, STRIPE_D)
    # head
    cv.save(); cv.translate(62, -262); cv.rotate(6 - 8 * startled)
    cv.drawCircle(0, 0, 64, paint(SKIN)); cv.drawCircle(0, 0, 64, paint(INK, 255, 6))
    rg = np.random.default_rng(4)
    for _ in range(26):
        a_ = rg.uniform(.2, 2.4); r_ = rg.uniform(40, 56); cv.drawCircle(r_ * math.cos(a_), r_ * math.sin(a_) + 6, 2.2, paint((90, 80, 80), 200))
    cv.drawCircle(64, 6, 14, paint(SKIN)); cv.drawPath(P((52, -6), (74, 2), (56, 20), close=False), paint(INK, 255, 4))   # nose
    # beanie
    cv.drawPath(P((-66, -14), (-60, -48), (-30, -76), (10, -82), (48, -68), (68, -30), (66, -14)), paint((26, 26, 32)))
    cv.drawPath(rr(-70, -26, 70, -4, 8), paint((48, 48, 58))); cv.drawPath(rr(-70, -26, 70, -4, 8), paint(INK, 255, 4))
    # mask
    cv.drawPath(rr(-50, 2, 68, 34, 14), paint((16, 16, 20)))
    for ex in (8, 44):
        er = 12 + 5 * startled
        cv.drawCircle(ex, 18, er, paint(WHITE_P))
        px = ex + 5 * look * (1 - startled); cv.drawCircle(px, 19, 5.5 - 2 * startled, paint(INK))
    if startled > .3:
        for ex in (8, 44): cv.drawLine(ex - 12, -12 - 6 * startled, ex + 12, -16 - 6 * startled, paint(INK, 255, 5))
        cv.drawOval(skia.Rect(24, 40, 40, 58), paint(INK))                                     # "o" mouth
        cv.drawPath(P((-58, -40), (-50, -60), (-42, -40)), paint((120, 200, 255), 255 * startled))  # sweat drop
    else:
        pa = skia.Path(); pa.moveTo(16, 46); pa.quadTo(32, 54, 48, 40); cv.drawPath(pa, paint(INK, 255, 5))    # sly smirk
    cv.restore()
    cv.restore()

def store61_deco(c):
    c.drawPaint(paint((120, 54, 46)))
    for y in range(0, 900, 34):
        c.drawLine(-200, y, 920, y, paint((96, 40, 34), 255, 3))
        for x in range(-200 + (y // 34 % 2) * 40, 920, 80): c.drawLine(x, y, x, y + 34, paint((96, 40, 34), 255, 3))
    c.drawRect(skia.Rect(-200, 860, 920, 1500), paint((150, 150, 158)))
    for x in range(-200, 920, 160): c.drawLine(x, 860, x - 60, 1500, paint((128, 128, 136), 255, 4))
    c.drawRect(skia.Rect(-200, 852, 920, 872), paint((110, 110, 118)))
    # shop window (warm interior) + door
    c.drawPath(rr(30, 300, 500, 790, 6), paint((60, 44, 36))); c.drawRect(skia.Rect(46, 316, 484, 774), paint((255, 226, 160)))
    c.drawRect(skia.Rect(46, 640, 484, 774), paint((200, 150, 100)))
    for k, x in enumerate((110, 250, 390)):      # 1961 boxy TVs on display
        c.drawPath(rr(x - 52, 548, x + 52, 640, 10), paint((92, 62, 40))); c.drawPath(rr(x - 40, 560, x + 30, 628, 12), paint((170, 210, 200)))
        c.drawCircle(x + 42, 576, 5, paint((40, 30, 20))); c.drawCircle(x + 42, 598, 5, paint((40, 30, 20)))
        c.drawLine(x - 8, 548, x - 30, 506, paint(INK, 255, 4)); c.drawLine(x + 8, 548, x + 30, 506, paint(INK, 255, 4))
    c.drawRect(skia.Rect(30, 220, 690, 296), paint((214, 30, 46)))
    text(c, "TV  &  RADIO", 360, 278, 58, (250, 246, 230), shadow=False)
    c.drawPath(rr(530, 330, 690, 852, 4), paint((60, 44, 36))); c.drawRect(skia.Rect(546, 346, 674, 852), paint((34, 26, 24)))
    c.drawPath(rr(120, 340, 410, 400, 8), paint((230, 40, 50))); text(c, "SALE!", 265, 386, 50, (255, 240, 120), shadow=False)
def store61_glass(cv):
    for x0 in (90, 300): cv.drawPath(P((x0, 316), (x0 + 60, 316), (x0 - 40, 774), (x0 - 100, 774)), paint((255, 255, 255), 50))
    cv.drawPath(rr(30, 300, 500, 790, 6), paint(INK, 255, 8))

def jam_store(cv, t, ts, tc):
    draw_bg(cv, flat_bg("store61", (120, 54, 46), (150, 150, 158), store61_deco), sc=1.0 + .03 * t)
    u = max(0.0, t - ts + .15)
    st = ease_back(clamp((t - tc) / .18), 2.0) if t > tc else 0.0
    st = min(1.0, st) if t <= tc + .18 else 1.0
    # robber #2 inside the window, lifting a TV off the display
    lift = ease(clamp((u - .1) / .6))
    cv.save(); cv.clipRect(skia.Rect(46, 316, 484, 774))
    robber(cv, 120, 700, .5, u * .3, st, look=-1, face=1, carry="tv")
    cv.restore(); store61_glass(cv)
    # robber #3 peeking out of the doorway
    peek = ease(clamp((u - .25) / .4))
    cv.save(); cv.clipRect(skia.Rect(546, 346, 674, 852)); robber(cv, lerp(720, 640, peek), 730, .55, 0, st, look=1, face=-1); cv.restore()
    # main robber tiptoes across the sidewalk, glancing back over his shoulder
    x = 270 + 120 * ease_out(clamp(u / 1.6)) + 30 * u * (1 - st)
    look = -1 if (u % 1.2) < .55 else 1
    robber(cv, x, 650, .9, u, st, look)
    if st > .2: text(cv, "!", x + 150, 330 - 30 * st, 110, RED, 255 * st, shadow=False)

def scn_jam(cv, t, D, E):
    ts = ev(E, "shop", 1.2); tc = ev(E, "cops", 2.2)
    t0 = ts - .12; k = ease(clamp((t - t0) / .28))                        # whip from the street map to the storefront
    if k < 1:
        cv.save(); cv.translate(-720 * k, 0); jam_map(cv, t); cv.restore()
    if k > 0:
        cv.save(); cv.translate(720 * (1 - k), 0); jam_store(cv, t, ts, tc); cv.restore()
    if t > tc:   # clock spinning: extra-long shifts
        k2 = ease_back(clamp((t - tc) / .3), 1.6)
        cv.save(); cv.translate(360, 1130); cv.scale(k2 * .8, k2 * .8)
        cv.drawCircle(0, 0, 120, paint(WHITE_P)); cv.drawCircle(0, 0, 120, paint(INK, 255, 8))
        for j in range(12): a = j * math.pi / 6; cv.drawLine(96 * math.cos(a), 96 * math.sin(a), 108 * math.cos(a), 108 * math.sin(a), paint(INK, 255, 5))
        u = (t - tc) * 6
        cv.drawLine(0, 0, 60 * math.sin(u / 12), -60 * math.cos(u / 12), paint(INK, 255, 10))
        cv.drawLine(0, 0, 92 * math.sin(u), -92 * math.cos(u), paint(RED, 255, 6))
        cv.restore()

def scn_stamp3(cv, t, D, E):
    slam = ev(E, "slam", 1.3)
    def deco(c):
        pass
    draw_bg(cv, flat_bg("pg3", (30, 40, 90), (10, 12, 30)), sc=1.03)
    pg = sprite("log1961", 620, 860, lambda c: _logbook(c))
    cv.save(); shake(cv, t - slam, 14, .35)
    blit(cv, pg, 360, 470, 1.0 + .02 * t, 2)
    if t < slam - 0.28:   # cop holds the stamp up, waiting
        face = sprite("cop_np_L", 600, 760, lambda c: cop(c, puff=False, live=True))
        over = lambda c: cop_eyes(c, (0.6, -0.8), blink(t, 22, 2.0))
        blit(cv, face, 360, 600 + 14 * math.sin(t * 2), .62, 0, over=over, shadow=(10, 16, 100))
        body = sprite("stamp", 420, 460, stamp_body)
        blit(cv, body, 470, 300 - 10 * math.sin(t * 3), .6, 18 + 6 * math.sin(t * 3))
    stamp_slam(cv, 360, 560, t - slam, 3, 1.0, -6)
    cv.restore()

def _logbook(c):
    ht(c, rr(0, 0, 620, 860, 6), (236, 232, 214), (190, 186, 160), ang=-60, lo=.7, sp=7, edge=3)
    text(c, "POLICE TRAFFIC LOG", 310, 76, 44, INK, shadow=False, font=FONT_M)
    text(c, "PHILADELPHIA  ·  FRI. NOV. 24, 1961", 310, 124, 26, INK, shadow=False, font=FONT_M)
    for j in range(18):
        c.drawLine(30, 170 + j * 38, 590, 170 + j * 38, paint((90, 150, 190), 110, 2))
        c.drawRect(skia.Rect.MakeXYWH(40, 150 + j * 38, 120 + (j * 37) % 300, 8), paint(INK, 60))

def scn_bigfri(cv, t, D, E):
    tn = ev(E, "nobody", 1.1)
    def deco(c):
        c.drawRect(skia.Rect.MakeLTRB(0, 740, W + 400, H + 400), paint((190, 180, 160)))
        ht(c, rr(160, 180, 960, 760, 8), (196, 120, 90), (120, 60, 44), ang=-60, lo=.5)
        for k in range(3):
            c.drawRect(skia.Rect.MakeXYWH(220 + k * 250, 420, 200, 300), paint((140, 200, 220)))
            c.drawRect(skia.Rect.MakeXYWH(220 + k * 250, 420, 200, 300), paint(INK, 255, 6))
    draw_bg(cv, flat_bg("bigfri", (150, 200, 230), (230, 220, 200), deco), sc=1.0 + .03 * t)
    # banner
    sag = ease(clamp((t - tn) / .5))
    k = ease_back(clamp(t / .35), 1.4)
    cv.save(); cv.translate(360, 330)
    if sag > 0:
        cv.translate(-280, -60); cv.rotate(28 * sag); cv.translate(280, 60)
    cv.scale(k, k)
    banner = P((-300, -90), (300, -90), (280, 0), (300, 90), (-300, 90), (-280, 0))
    gc = tuple(int(lerp(a, b, sag)) for a, b in zip(CY, (150, 156, 160)))
    cv.drawPath(moved(banner, 6, 9), paint((0, 0, 0), 60, blur=6))
    cv.drawPath(banner, paint(gc)); cv.drawPath(banner, paint(INK, 255, 6))
    text(cv, "BIG FRIDAY!", 0, 34, 96, WHITE_P, shadow=False)
    cv.restore()
    if sag < 1:
        for j in range(6):
            ph = (t * 1.2 + j * .17) % 1.0; x = 90 + j * 110; y = 200 + (j % 2) * 300; s = 16 * math.sin(math.pi * ph) * (1 - sag)
            cv.drawPath(P((x, y - s * 2), (x + s * .5, y), (x, y + s * 2), (x - s * .5, y)), paint(WHITE_P, 230))
    # crowd walking past, ignoring (silhouettes)
    for j in range(5):
        x = ((t * 120 + j * 170) % 900) - 90; y = 760
        cv.save(); cv.translate(x, y + 4 * math.sin(t * 9 + j))
        cv.drawPath(rr(-34, -150, 34, 0, 18), paint((40, 40, 50)))
        cv.drawCircle(0, -180, 30, paint((40, 40, 50)))
        cv.restore()

def scn_y1981(cv, t, D, E):
    def deco(c):
        c.drawRect(skia.Rect.MakeLTRB(0, 820, W + 400, H + 400), paint((120, 80, 46)))
        for k in range(12): c.drawRect(skia.Rect.MakeXYWH(k * 100, 0, 50, 820), paint((210, 160, 90), 60))
    draw_bg(cv, flat_bg("e1981", (240, 200, 130), (200, 130, 70), deco), sc=1.0 + .03 * t)
    ts = ev(E, "story", 1.0)
    if t < ts + .25:
        a = 255 * (1 - clamp((t - ts) / .25))
        cv.saveLayerAlpha(None, int(a)); year_card(cv, t, "1981", 4, None, dy=-30); cv.restore()
    if t > ts - .1:
        u = t - ts + .1
        k = ease_back(clamp(u / .35), 1.5)
        man = sprite("adman_L", 600, 760, lambda c: adman(c, live=True))
        over = lambda c: adman_eyes(c, (-.4, -.9) if u > .3 else (0, 0), blink(t, 41, 2.2))
        blit(cv, man, 360, 520 + 300 * (1 - spring(u, 9, 5)), .95, -2 + 2 * math.sin(t * 2.5), over=over, shadow=(12, 18, 100))
        # typed "new story" paper sliding up
        n = int(clamp((u - .2) / .9) * 18)
        msg = "IN THE BLACK!"[:max(0, min(13, n))]
        if n > 0:
            cv.save(); cv.translate(360, 170); cv.rotate(-3)
            cv.drawPath(rr(-250, -60, 250, 60, 6), paint(WHITE_P)); cv.drawPath(rr(-250, -60, 250, 60, 6), paint(INK, 255, 5))
            text(cv, msg, -220, 24, 64, INK, align="l", shadow=False, font=FONT_MONO)
            cv.restore()

def scn_ledger(cv, t, D, E):
    tb = ev(E, "black", .3); slam = ev(E, "slam", 1.2)
    draw_bg(cv, flat_bg("led", (120, 80, 46), (50, 30, 16)), sc=1.03)
    pg = sprite("ledger", 600, 520, ledger_page)
    cv.save(); shake(cv, t - slam, 12, .35)
    blit(cv, pg, 360, 440, 1.05, -2)
    rows = ["-4,210", "-3,880", "-2,960", "-1,470", "+6,300", "+9,840"]
    k = clamp((t - tb + .2) / .9)
    cv.save(); cv.translate(360, 440); cv.rotate(-2); cv.translate(-300, -260)
    for j, r in enumerate(rows):
        black = k * 7 > j + 1
        c_ = INK if (black or j >= 4) else RED
        text(cv, r, 560, 130 + j * 68, 52, c_, align="r", shadow=False, font=FONT_MONO)
    # ink flood bar (red -> black)
    cv.drawRect(skia.Rect.MakeLTRB(20, 460, 20 + 560 * k, 486), paint(INK))
    cv.restore()
    stamp_slam(cv, 360, 600, t - slam, 4, 1.0, -7, word="BLACK FRIDAY")
    cv.restore()

def scn_told(cv, t, D, E):
    tl = ev(E, "last", 1.4)
    draw_bg(cv, flat_bg("told", (240, 232, 214), (214, 204, 182)), sc=1.0)
    years = ["1869", "1951", "1961", "1981"]
    for j in range(4):
        y = 140 + j * 165; tj = .12 + j * .2
        if t < tj: continue
        tr = t - tj
        dim = t > tl and j < 3
        a = 255 * (0.35 if dim else 1.0)
        sc = .62 * (1 + (.12 * ease_out(clamp((t - tl) / .3)) if (j == 3 and t > tl) else 0))
        fl = 4 * math.sin(t * 2.4 + j)
        blit(cv, imprint_img(j + 1, "BLACK FRIDAY"), 420, y + fl, sc * lerp(1.4, 1.0, ease_back(clamp(tr / .2), 2.2)), -4 + j * 2 + 1.2 * math.sin(t * 1.7 + j), a=a)
        text(cv, years[j], 120, y + 22 + fl, 54, INK, a, shadow=False)
    if t > tl:
        k = ease_out(clamp((t - tl) / .35))
        cv.drawPath(rr(60, 140 + 3 * 165 - 90, 680, 140 + 3 * 165 + 90, 30), paint(CY, 255 * k, 10))
        text(cv, "THE ONE YOU KNOW", 360, 140 + 3 * 165 + 150, 44, CY, 255 * k, shadow=False)

def _ball(c):
    """crumpled paper ball 220x220"""
    rg = np.random.default_rng(6); pts = []
    for k in range(18):
        a = k / 18 * 2 * math.pi; r = 86 + rg.uniform(-12, 10)
        pts.append((110 + r * math.cos(a), 110 + r * math.sin(a)))
    ht(c, P(*pts), (236, 232, 214), (170, 164, 140), ang=-50, lo=.35, sp=5.5, edge=4.5)
    for _ in range(9):
        x0, y0 = 110 + rg.uniform(-60, 60), 110 + rg.uniform(-60, 60)
        inkline(c, [(x0, y0), (x0 + rg.uniform(-40, 40), y0 + rg.uniform(-40, 40)), (x0 + rg.uniform(-40, 40), y0 + rg.uniform(-40, 40))], 2.5, (90, 86, 70))
    c.drawPath(P((80, 96), (150, 84), (156, 110), (86, 126)), paint(INK, 200))     # ink smudge of the stamp

def _bin(c):
    """metal waste bin 300x360"""
    body = P((30, 60), (270, 60), (240, 350), (60, 350))
    ht(c, body, (160, 168, 180), (80, 86, 100), ang=-30, lo=.3, sp=6, hl=(240, 245, 255))
    for k in range(7): x = 60 + k * 30; c.drawLine(x - 12 + k * 1.5, 70, x - 4 + k * 1.2, 340, paint(INK, 120, 3))
    ht(c, rr(18, 40, 282, 76, 14), (190, 196, 206), (100, 106, 120), ang=-60, lo=.4)

def _roller(c):
    """paint roller 360x420 (cyan-magenta glossy paint)"""
    drum = rr(20, 20, 340, 120, 50)
    c.drawPath(drum, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(20, 0), (340, 0)], [col(CY), col(MAG), col(GOLD)])))
    c.drawPath(drum, paint(INK, 255, 5))
    for k in range(6): c.drawLine(50 + k * 50, 30, 40 + k * 50, 110, paint(WHITE_P, 90, 6))
    inkline(c, [(340, 70), (370, 70), (370, 170), (200, 200), (200, 260)], 9, (90, 96, 110))
    ht(c, rr(176, 250, 224, 410, 20), (40, 40, 46), ang=-60, lo=.4)

def scn_rebrand(cv, t, D, E):
    """'This name should've died' -> crumple + toss in the bin; 'Marketing turned an insult into a holiday'
    -> pulled back out, unfolded, paint roller turns it into a glossy neon sale sign."""
    td = ev(E, "died", 1.36); tm = ev(E, "mkt", 1.9); th = ev(E, "holiday", 3.4)
    m = ease(clamp((t - tm - .35) / .9))
    draw_bg(cv, flat_bg("rebrand", (44, 40, 56), (18, 16, 24)), sc=1.0 + .02 * t)
    if m > 0:
        cv.save(); cv.saveLayerAlpha(None, int(255 * m))
        draw_bg(cv, burst_bg("rebrand_neon", (60, 20, 90), (10, 6, 24), rays=16, ray_c=(110, 40, 150)), sc=1.0 + .02 * t)
        cv.restore(); cv.restore()
    page = sprite("log1961", 620, 860, lambda c: _logbook(c))
    imp = imprint_img(3, "BLACK FRIDAY")
    bin_ = sprite("bin", 300, 360, _bin); ball = sprite("ball", 220, 220, _ball)
    BX, BY = 560, 700                                   # bin position
    t_cr0, t_cr1 = 0.35, 0.75; t_land = td
    wob = math.exp(-6 * max(0, t - t_land)) * math.sin(max(0, t - t_land) * 30) if t > t_land else 0
    show_bin = t < tm + .6
    if show_bin:
        blit(cv, bin_, BX, BY + 300 * ease(clamp((t - tm - .2) / .4)), .8 + .02 * t, 3 * wob + 1.5 * math.sin(t * 3), ay=.2, shadow=(10, 14, 80))
    # page -> crumple -> ball arc -> bin
    if t < t_cr1:
        k = ease(clamp((t - t_cr0) / (t_cr1 - t_cr0)))
        cv.save(); cv.translate(360, 440); cv.rotate(-3 + 40 * k); cv.scale(lerp(.78, .25, k), lerp(.78, .22, k) * (1 + .15 * math.sin(k * 9)))
        blit(cv, page, 0, 0, 1.0); blit(cv, imp, 0, 90, 1.0, -6)
        cv.restore()
        if k > .5: blit(cv, ball, 360, 440, .9 * (k - .5) * 2, k * 200)
    elif t < t_land:
        u = (t - t_cr1) / max(.05, t_land - t_cr1)
        x = lerp(360, BX, u); y = lerp(440, BY + 10, u) - 260 * math.sin(math.pi * u)
        blit(cv, ball, x, y, lerp(.9, .6, u), 360 * u)
    elif t < tm:
        pass                                              # in the bin
    # pulled back out, unfolded
    if t >= tm:
        u = clamp((t - tm) / .45)
        if u < 1:
            x = lerp(BX, 360, ease(u)); y = lerp(BY, 440, ease(u)) - 120 * math.sin(math.pi * u)
            blit(cv, ball, x, y, lerp(.6, 1.0, u), -200 * u)
        else:
            k = spring(t - tm - .45, 10, 6)
            cv.save(); cv.translate(360, 440); cv.rotate(2); cv.scale(.78 * k, .78 * k)
            blit(cv, page, 0, 0, 1.0); blit(cv, imp, 0, 90, 1.0, -6)
            cv.restore()
            # roller sweep: left -> right, leaves the neon sign behind
            r0 = tm + .75; rk = clamp((t - r0) / .8)
            if t > r0:
                rx = lerp(-40, 760, ease(rk))
                cv.save(); cv.clipRect(skia.Rect.MakeLTRB(-200, -200, rx, H + 200))
                _neon(cv, t, 360, 440)
                cv.restore()
                if rk < 1: blit(cv, sprite("roller", 380, 420, _roller), rx, 300, .95, 90, ax=.5, ay=.17, shadow=(10, 16, 90))
    if t > th:   # soft confetti
        rg = np.random.default_rng(8)
        for j in range(30):
            x = rg.random() * 720; v = 180 + rg.random() * 220; y = -40 + (t - th) * v + rg.random() * 160
            cv.save(); cv.translate(x + 20 * math.sin(t * 3 + j), y); cv.rotate((t - th) * 220 + j * 40)
            cv.drawRect(skia.Rect.MakeLTRB(-9, -4, 9, 4), paint([CY, MAG, GOLD, WHITE_P][j % 4]))
            cv.restore()
    motes(cv, t, 18, (255, 220, 255), 9, a=90)

def _neon(cv, t, x, y):
    """glossy neon sale sign (steady glow, no flicker)"""
    cv.save(); cv.translate(x, y); cv.rotate(-3)
    r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-300, -170, 300, 170), 30, 30)
    cv.drawRRect(r, paint((14, 10, 26), 245))
    cv.drawRRect(r, paint(MAG, 210, 20, blur=18)); cv.drawRRect(r, paint((255, 175, 215), 255, 6))
    text(cv, "BLACK FRIDAY", 0, -14, 80, CY, glow=18, shadow=False)
    text(cv, "SALE", 0, 104, 104, (255, 255, 255), glow=22, shadow=False)
    sx = -300 + ((t * 260) % 900)                         # slow gloss sweep
    cv.save(); cv.clipRRect(r, doAntiAlias=True)
    cv.drawPath(P((sx, -170), (sx + 60, -170), (sx - 40, 170), (sx - 100, 170)), paint((255, 255, 255), 40)); cv.restore()
    cv.restore()

def scn_shop(cv, t, D, E):
    tsh = ev(E, "shop", .7); tr = ev(E, "rem", 1.5); tc = ev(E, "curse", 2.6)
    old = ease(clamp((t - tr) / .6))
    draw_bg(cv, burst_bg("shop", (40, 200, 240), (8, 40, 90), rays=16, ray_c=(80, 230, 255)), sc=1.0 + .03 * t)
    if old > 0:
        cv.saveLayerAlpha(None, int(255 * old))
        draw_bg(cv, burst_bg("shop_old", (236, 220, 186), (120, 90, 50), rays=16), sc=1.0 + .03 * t)
        cv.restore()
    c_ = sprite("cart", 560, 460, cart)
    k = ease_out(clamp(t / 1.4))
    if old < 1:
        blit(cv, c_, 360 - 40 * (1 - k), 520, (.55 + .5 * k), -3 + 2 * math.sin(t * 6) * (1 - k), a=255 * (1 - old))
    if old > 0:   # the old names fade back: the cop's face, fading in sepia
        face = sprite("cop_L", 600, 760, lambda c: cop(c, live=True))
        blit(cv, face, 360, 430, .72 + .05 * (t - tr), -2, a=170 * old)
    # final beat: the stamp slams BLACK FRIDAY on "curse" (no number: the name itself)
    cv.save(); shake(cv, t - tc, 12, .35)
    stamp_slam(cv, 360, 560, t - tc, None, 1.05, -6)
    cv.restore()

SCENES = dict(vortex=scn_vortex, hook=scn_hook, tv=scn_tv, e1869=scn_e1869, crash=scn_crash, stamp1=scn_stamp1, e1951=scn_e1951,
              stamp2=scn_stamp2, y1961=scn_y1961, jam=scn_jam, stamp3=scn_stamp3, bigfri=scn_bigfri, y1981=scn_y1981,
              ledger=scn_ledger, told=scn_told, rebrand=scn_rebrand, shop=scn_shop)
