"""Memorable Stories - drawing library v4 (Skia), theme-driven.
Palette, background, caption style come from themes.py (the story's THEME).
Brand constants: caption font, accent = win, PAIN red = loss."""
import skia, numpy as np, math, os
import themes as _themes

TH = _themes.load()
W, H, FPS = 720, 1280, 30
ACC = TH["acc"]
ACC_L = TH["acc_l"]
ACC_D = TH["acc_d"]
PAIN = _themes.PAIN
WHITE = TH["ink"]
BGC = TH["bg"]
LIGHT = TH["light"]
FLOOR_Y = 960
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(HERE), "assets")

def _tf_early(p):
    return skia.Typeface.MakeFromFile(p) if os.path.exists(p) else None
_mont = _tf_early('/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf')
def _w(wt):
    VP = skia.FontArguments.VariationPosition
    fa = skia.FontArguments(); fa.setVariationDesignPosition(VP(VP.Coordinates([VP.Coordinate(0x77676874, wt)])))
    return _mont.makeClone(fa)
def _tf(*paths):
    for p in paths:
        if os.path.exists(p): return skia.Typeface.MakeFromFile(p)
    return skia.Typeface('DejaVu Sans', skia.FontStyle.Bold())
FONT = _tf('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf')
FONT_M = _tf('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf')
FONT_MONO = _tf('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf')

def col(c, a=255): return skia.Color(int(c[0]), int(c[1]), int(c[2]), int(max(0, min(255, a))))
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_back(x, s=1.7):
    x = clamp(x) - 1
    return 1 + x * x * ((s + 1) * x + s)
def lerp(a, b, t): return a + (b - a) * t

def paint(c=WHITE, a=255, stroke=0, blur=0, cap=True):
    p = skia.Paint(AntiAlias=True, Color=col(c, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
        if cap: p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p

def glow_path(cv, path, c, w, g=10, a=255):
    cv.drawPath(path, paint(c, a * .55, w + 4, blur=g))
    cv.drawPath(path, paint(c, a, w))

def lin(p0, p1, cols, pos=None):
    return skia.GradientShader.MakeLinear([p0, p1], [col(*c) if isinstance(c[0], tuple) else col(c) for c in cols], pos)

# ---------------- shaded (pseudo-3D) objects ----------------
GREY_T, GREY_B = TH['grey']

def shaded_path(cv, pth, top=GREY_T, bot=GREY_B, rim=(235, 235, 240), rw=3, sweep=None, sweep_c=WHITE, a=255, hl=True):
    b = pth.getBounds()
    if a < 255: cv.saveLayerAlpha(None, int(a))
    sh = skia.GradientShader.MakeLinear([(b.left(), b.top()), (b.left(), b.bottom())], [col(top), col(bot)])
    cv.drawPath(pth, skia.Paint(AntiAlias=True, Shader=sh))
    cv.save(); cv.clipPath(pth, doAntiAlias=True)
    if hl:
        cv.drawRect(skia.Rect.MakeLTRB(b.left(), b.top(), b.right(), b.top() + max(6, b.height() * .16)), paint((255, 255, 255), 20))
    if sweep is not None:
        sx = b.left() - 120 + sweep * (b.width() + 240)
        s2 = skia.GradientShader.MakeLinear([(sx - 60, b.top()), (sx + 60, b.bottom())],
                                            [col(sweep_c, 0), col(sweep_c, 95), col(sweep_c, 0)])
        cv.drawPaint(skia.Paint(Shader=s2))
    cv.restore()
    cv.drawPath(pth, paint(rim, 70, rw + 5, blur=6))
    cv.drawPath(pth, paint(rim, 255, rw))
    if a < 255: cv.restore()

def rrect_path(l, t, r, b, rad=10):
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l, t, r, b), rad, rad)); return p

def shaded_rect(cv, l, t, r, b, rad=10, **kw):
    shaded_path(cv, rrect_path(l, t, r, b, rad), **kw)

def circle_path(x, y, r):
    p = skia.Path(); p.addCircle(x, y, r); return p

# ---------------- text ----------------
def text_w(s, size, font=None): return skia.Font(font or FONT, size).measureText(s)

def text(cv, s, x, y, size, c=WHITE, a=255, align="c", glow=0, font=None, shadow=True):
    f = skia.Font(font or FONT, size)
    w = f.measureText(s)
    x0 = x - w / 2 if align == "c" else (x - w if align == "r" else x)
    if glow: cv.drawString(s, x0, y, f, paint(c, a * .8, blur=glow))
    if shadow: cv.drawString(s, x0 + 3, y + 5, f, paint((0, 0, 0), a * .6))
    cv.drawString(s, x0, y, f, paint(c, a))
    return w

# ---------------- hero ----------------
def _limb(x0, y0, a1, l1, a2, l2, face):
    x1 = x0 + face * l1 * math.sin(a1); y1 = y0 + l1 * math.cos(a1)
    x2 = x1 + face * l2 * math.sin(a1 + a2); y2 = y1 + l2 * math.cos(a1 + a2)
    return (x1, y1), (x2, y2)

def pose_walk(t, speed=7.0, amp=0.5):
    p = t * speed; s = math.sin(p)
    return dict(la=(-amp * s, 0.5), ra=(amp * s, 0.5), ll=(amp * s, 0.15 + max(0, -math.cos(p)) * .6 * (s < 0)),
                rl=(-amp * s, 0.15 + max(0, math.cos(p)) * .6 * (s > 0)), bob=abs(math.cos(p)) * 5)

def pose_idle(t):
    s = math.sin(t * 2.4)
    return dict(la=(-0.25 + .05 * s, 0.3), ra=(0.25 - .05 * s, 0.3), ll=(-0.22, 0.05), rl=(0.22, 0.05), bob=2 * s)

def hero_stick(cv, x, y, t, s=1.0, face=1, la=None, ra=None, ll=None, rl=None, bob=0, lean=0.0, old=False, kid=False,
         eyes="open", look=(0, 0), a=255, pose=None, prop=None, tint=None):
    """solid, glowing red character. angles (shoulder/hip, elbow/knee) in radians from straight down, + = forward.
    returns world positions of (left hand, right hand)."""
    P = pose_idle(t)
    if pose: P.update(pose)
    for k, v in (("la", la), ("ra", ra), ("ll", ll), ("rl", rl)):
        if v is not None: P[k] = v
    bob = P.get("bob", bob) if bob == 0 else bob
    if a < 255: cv.saveLayerAlpha(None, int(a))
    cv.save(); cv.translate(x, y - bob * s); cv.scale(s, s)
    lw = 17
    # body with lean around the hip
    hip = (0.0, -80.0)
    sh = (hip[0] + face * 90 * math.sin(lean), hip[1] - 90 * math.cos(lean))
    neck = (hip[0] + face * 108 * math.sin(lean), hip[1] - 108 * math.cos(lean))
    body = skia.Path(); body.moveTo(*hip); body.lineTo(*neck)
    legs = skia.Path()
    for k in ("ll", "rl"):
        a1, a2 = P[k]
        (kx, ky), (fx, fy) = _limb(hip[0], hip[1], a1, 42, -a2, 42, face)
        fy = min(fy, 0)
        legs.moveTo(*hip); legs.lineTo(kx, ky); legs.lineTo(fx, fy)
    arms = skia.Path(); hands = []
    for k in ("la", "ra"):
        a1, a2 = P[k]
        (ex, ey), (hx, hy) = _limb(sh[0], sh[1], a1, 40, a2, 38, face)
        arms.moveTo(*sh); arms.lineTo(ex, ey); arms.lineTo(hx, hy); hands.append((hx, hy))
    back_arm = skia.Path(); back_arm.moveTo(*sh)
    C0, CL, CD = (ACC, ACC_L, ACC_D) if tint is None else tint
    gl = tint is None
    for pth in (legs, body, arms):
        if gl: glow_path(cv, pth, C0, lw, 14)
        else: cv.drawPath(pth, paint(C0, 255, lw))
    # head
    hx0 = neck[0] + face * 30 * math.sin(lean) + look[0] * 6
    hy0 = neck[1] - 46 + look[1] * 4
    R = 48
    gr = skia.GradientShader.MakeRadial((hx0 - 12, hy0 - 14), 72, [col(CL), col(C0), col(CD)])
    if gl: cv.drawCircle(hx0, hy0, R + 4, paint(C0, 150, blur=18))
    cv.drawCircle(hx0, hy0, R, skia.Paint(AntiAlias=True, Shader=gr))
    exo = face * 6 + look[0] * 5
    for ex in (-17, 17):
        cx, cy = hx0 + ex + exo, hy0 - 6 + look[1] * 4
        if eyes == "closed":
            pp = skia.Path(); pp.moveTo(cx - 7, cy + 2); pp.quadTo(cx, cy + 8, cx + 7, cy + 2)
            cv.drawPath(pp, paint((30, 6, 8), 255, 3.5))
        elif eyes == "sad":
            cv.drawOval(skia.Rect.MakeXYWH(cx - 6, cy - 4, 12, 13), paint((30, 6, 8)))
            cv.drawCircle(cx + 2, cy, 2.3, paint((255, 255, 255)))
            cv.drawLine(cx - 8 * (1 if ex < 0 else -1), cy - 12, cx + 6 * (1 if ex < 0 else -1), cy - 8, paint((30, 6, 8), 255, 3.5))
        else:
            cv.drawOval(skia.Rect.MakeXYWH(cx - 6, cy - 8, 12, 16), paint((30, 6, 8)))
            cv.drawCircle(cx + 2, cy - 4, 2.5, paint((255, 255, 255)))
    hair_c = (235, 235, 240) if old else C0
    for k, aa in enumerate((-0.45, 0, 0.45)):
        hp = skia.Path(); hp.moveTo(hx0 + 18 * math.sin(aa), hy0 - 43)
        hp.lineTo(hx0 + 30 * math.sin(aa) * 1.6, hy0 - (70 if old else 75) - (6 if k == 1 else 0))
        if tint is None or old: glow_path(cv, hp, hair_c, 7, 8)
    if old:   # white goatee + moustache + glasses
        g = skia.Path(); gx = hx0 + exo * .8
        g.moveTo(gx - 14, hy0 + 22); g.quadTo(gx, hy0 + 30, gx + 14, hy0 + 22); g.lineTo(gx + 4, hy0 + 52); g.lineTo(gx - 4, hy0 + 52); g.close()
        cv.drawPath(g, paint((255, 255, 255), 120, blur=6)); cv.drawPath(g, paint((245, 245, 248)))
        m = skia.Path(); m.moveTo(gx - 16, hy0 + 18); m.quadTo(gx, hy0 + 10, gx + 16, hy0 + 18)
        cv.drawPath(m, paint((245, 245, 248), 255, 6))
        for ex in (-17, 17):
            cv.drawCircle(hx0 + ex + exo, hy0 - 6, 11, paint((20, 20, 24), 255, 3))
        cv.drawLine(hx0 - 6 + exo, hy0 - 7, hx0 + 6 + exo, hy0 - 7, paint((20, 20, 24), 255, 3))
    cv.restore()
    if a < 255: cv.restore()
    return [(x + hx_ * s, y - bob * s + hy_ * s) for hx_, hy_ in hands]

# ---------------- lighting / atmosphere ----------------
def dust(cv, t, box, n=40, seed=3, c=(255, 250, 235), amp=1.0):
    l, tp, r, b = box
    rng = np.random.default_rng(seed)
    for i in range(n):
        u, v, sp = rng.random(3)
        yy = tp + ((v * (b - tp) - t * (8 + sp * 18)) % (b - tp))
        xx = l + u * (r - l) + 8 * math.sin(t * 1.1 + i)
        cv.drawCircle(xx, yy, 1.1 + sp * 1.7, paint(c, (70 + 90 * sp) * amp))

def spotlight(cv, x, t, top=200, bottom=FLOOR_Y, spread=270, lamp=True, inten=1.0, c=LIGHT):
    fl = (0.92 + 0.08 * math.sin(t * 23) * math.sin(t * 7)) * inten
    if lamp:
        cv.drawLine(x, -50, x, top - 40, paint((180, 180, 190), 255, 2))
        lp = skia.Path(); lp.moveTo(x - 46, top); lp.lineTo(x - 18, top - 40); lp.lineTo(x + 18, top - 40); lp.lineTo(x + 46, top); lp.close()
        shaded_path(cv, lp, (70, 70, 78), (34, 34, 40), rw=3, hl=False)
    cone = skia.Path(); cone.moveTo(x - 40, top); cone.lineTo(x + 40, top); cone.lineTo(x + spread, bottom); cone.lineTo(x - spread, bottom); cone.close()
    sh = skia.GradientShader.MakeLinear([(x, top), (x, bottom)], [col(c, 75 * fl), col(c, 8 * fl)])
    p = skia.Paint(AntiAlias=True, Shader=sh); p.setBlendMode(skia.BlendMode.kPlus)
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14))
    cv.drawPath(cone, p)
    cv.drawOval(skia.Rect.MakeLTRB(x - spread, bottom - 26, x + spread, bottom + 26), paint(c, 45 * fl, blur=22))
    rng = np.random.default_rng(5)
    for i in range(36):
        u, v, sp = rng.random(3)
        yy = top + 10 + ((v * (bottom - top) + t * (12 + sp * 20)) % (bottom - top - 10))
        half = 40 + (yy - top) / (bottom - top) * (spread - 40)
        xx = x + (u - .5) * 2 * half + 6 * math.sin(t * 1.3 + i)
        cv.drawCircle(xx, yy, 1.2 + sp * 1.6, paint(c, (90 + 80 * sp) * fl))

def beam(cv, x0, y0, x1, y1, w0, w1, t, a=60, c=LIGHT):
    dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy); nx, ny = -dy / L, dx / L
    p = skia.Path(); p.moveTo(x0 + nx * w0, y0 + ny * w0); p.lineTo(x1 + nx * w1, y1 + ny * w1)
    p.lineTo(x1 - nx * w1, y1 - ny * w1); p.lineTo(x0 - nx * w0, y0 - ny * w0); p.close()
    fl = 0.9 + 0.1 * math.sin(t * 2.3)
    sh = skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)], [col(c, a * fl), col(c, 0)])
    pp = skia.Paint(AntiAlias=True, Shader=sh); pp.setBlendMode(skia.BlendMode.kPlus)
    pp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16)); cv.drawPath(p, pp)

def vignette(cv, k=None):
    if k is None: k = TH.get("vignette", 220)       # bright worlds want a lighter vignette
    if k <= 0: return
    sh = skia.GradientShader.MakeRadial((W / 2, H * .52), H * .64, [col((0, 0, 0), 0), col((0, 0, 0), 0), col((0, 0, 0), k)], [0, .55, 1])
    cv.drawPaint(skia.Paint(Shader=sh))

_BG_CACHE = {}
def _bg_image(style):
    """static background plate per style, cached (drawn once per process)."""
    if style in _BG_CACHE: return _BG_CACHE[style]
    s = skia.Surface(W, H); c = s.getCanvas(); c.clear(col(BGC))
    rng = np.random.default_rng(17)
    def vgrad(top, bot):
        sh = skia.GradientShader.MakeLinear([(0, 0), (0, H)], [col(top), col(bot)])
        c.drawPaint(skia.Paint(Shader=sh))
    if style == "darkroom":
        p = paint((255, 255, 255), 14)
        for y in range(20, H, 40):
            for x in range(20, W, 40): c.drawCircle(x, y, 1.2, p)
    elif style == "nightsky":
        vgrad(BGC, tuple(min(255, v + 14) for v in BGC[:2]) + (max(0, BGC[2] - 8),))
        for _ in range(130):
            x, y, r = rng.random() * W, rng.random() * H * .72, rng.choice([0.8, 1.0, 1.4, 2.0])
            c.drawCircle(x, y, r, paint((255, 255, 255), 60 + 140 * rng.random()))
        c.drawOval(skia.Rect.MakeLTRB(-200, 1080, W + 200, 1500), paint(ACC_D, 90, blur=70))
    elif style == "blueprint":
        vgrad(BGC, tuple(max(0, v - 8) for v in BGC))
        for i, x in enumerate(range(0, W + 1, 24)):
            c.drawLine(x, 0, x, H, paint(WHITE, 38 if i % 5 == 0 else 14, 1))
        for i, y in enumerate(range(0, H + 1, 24)):
            c.drawLine(0, y, W, y, paint(WHITE, 38 if i % 5 == 0 else 14, 1))
    elif style == "sepia":
        vgrad(tuple(v + 10 for v in BGC), BGC)
        for _ in range(2200):    # paper grain
            c.drawCircle(rng.random() * W, rng.random() * H, 0.9, paint(LIGHT, 10 + 14 * rng.random()))
        c.drawCircle(W / 2, H * .4, 520, paint(ACC_D, 40, blur=160))
    elif style == "dusk":
        sh = skia.GradientShader.MakeLinear([(0, 0), (0, H)], [col(BGC), col(ACC_D), col(BGC)], [0, .78, 1])
        c.drawPaint(skia.Paint(Shader=sh))
        c.drawCircle(W * .72, H * .28, 90, paint(ACC_L, 50, blur=40))
        for _ in range(60):
            c.drawCircle(rng.random() * W, rng.random() * H * .5, 1.1, paint((255, 255, 255), 40 + 90 * rng.random()))
    elif style == "newsprint":
        vgrad(tuple(min(255, v + 6) for v in BGC), tuple(max(0, v - 14) for v in BGC))
        for _ in range(5200):    # newsprint fibre grain
            c.drawCircle(rng.random() * W, rng.random() * H, 0.7 + rng.random() * .8,
                         paint((0, 0, 0) if rng.random() < .6 else (255, 255, 255), 8 + 12 * rng.random()))
        for x in (W * .34, W * .67):   # faint column rules
            c.drawLine(x, 0, x, H, paint((0, 0, 0), 14, 1.4))
    elif style == "chalk":
        vgrad(tuple(v + 6 for v in BGC), BGC)
        for _ in range(26):     # faint erased chalk smudges
            x, y = rng.random() * W, rng.random() * H
            c.drawOval(skia.Rect.MakeXYWH(x, y, 120 + 200 * rng.random(), 30 + 50 * rng.random()), paint(WHITE, 8, blur=18))
    img = s.makeImageSnapshot(); _BG_CACHE[style] = img
    return img

def background(cv, c=None, grid=True, style=None):
    style = style or TH["bg_style"]
    if c is not None and c != BGC:
        cv.clear(col(c)); return
    cv.drawImage(_bg_image(style), 0, 0)

def floor(cv, y=FLOOR_Y, l=-600, r=W + 600):
    sh = skia.GradientShader.MakeLinear([(0, y), (0, H + 100)], [col(TH['floor'][0]), col(TH['floor'][1])])
    cv.drawRect(skia.Rect.MakeLTRB(l, y, r, H + 400), skia.Paint(Shader=sh))
    cv.drawLine(l, y, r, y, paint((200, 200, 210), 150, 2))

def reflect(cv, fn, y=FLOOR_Y, alpha=46, l=-600, r=W + 600):
    """draw fn() mirrored under the floor line, then fade it out"""
    cv.save(); cv.clipRect(skia.Rect.MakeLTRB(l, y + 1, r, H + 600))
    cv.saveLayerAlpha(None, alpha); cv.translate(0, 2 * y); cv.scale(1, -1); fn(); cv.restore()
    fade = skia.GradientShader.MakeLinear([(0, y), (0, y + 260)], [col(BGC, 0), col(BGC, 255)])
    cv.drawRect(skia.Rect.MakeLTRB(l, y + 1, r, H + 600), skia.Paint(Shader=fade))
    cv.restore()

def blurred_layer(draw_fn, w=W + 600, h=H, blur=3.2):
    s = skia.Surface(w, h); c = s.getCanvas(); c.clear(skia.ColorTRANSPARENT)
    draw_fn(c)
    img = s.makeImageSnapshot()
    s2 = skia.Surface(w, h); c2 = s2.getCanvas(); c2.clear(skia.ColorTRANSPARENT)
    p = skia.Paint(); p.setImageFilter(skia.ImageFilters.Blur(blur, blur)); c2.drawImage(img, 0, 0, skia.SamplingOptions(), p)
    return s2.makeImageSnapshot()

def draw_layer(cv, img, x, y=0):
    cv.drawImage(img, x, y, skia.SamplingOptions(skia.FilterMode.kLinear))

# ---------------- metaphor widgets ----------------
def xmark(cv, x, y, size, k, c=PAIN, w=16):
    """red X drawn on with progress k (0..1)"""
    if k <= 0: return
    sc = 1 + 0.35 * (1 - ease_back(min(1, k * 1.6)))
    cv.save(); cv.translate(x, y); cv.scale(sc, sc)
    for i, (a0, b0) in enumerate((((-1, -1), (1, 1)), ((1, -1), (-1, 1)))):
        kk = clamp(k * 2 - i)
        if kk <= 0: continue
        p = skia.Path(); p.moveTo(a0[0] * size, a0[1] * size)
        p.lineTo(lerp(a0[0], b0[0], kk) * size, lerp(a0[1], b0[1], kk) * size)
        glow_path(cv, p, c, w, 14)
    cv.restore()

def stamp(cv, word, x, y, size, k, ang=-12, c=PAIN):
    """rubber stamp slam: scale from 1.8 -> 1 with overshoot"""
    if k <= 0: return
    sc = lerp(1.9, 1.0, ease_back(min(1, k / 0.18), 2.2))
    a = 255 * clamp(k / 0.06)
    cv.save(); cv.translate(x, y); cv.rotate(ang); cv.scale(sc, sc)
    tw = text_w(word, size)
    r = skia.Rect.MakeLTRB(-tw / 2 - 22, -size * .86, tw / 2 + 22, size * .26)
    cv.drawRRect(skia.RRect.MakeRectXY(r, 12, 12), paint(c, a * .5, 10, blur=10))
    cv.drawRRect(skia.RRect.MakeRectXY(r, 12, 12), paint(c, a, 7))
    text(cv, word, 0, 0, size, c, a, glow=14, shadow=False)
    cv.restore()

def pill(cv, s, x, y, size=34, c=ACC, txt_c=(20, 6, 8), k=1.0):
    if k <= 0: return
    tw = text_w(s, size); sc = ease_back(k)
    cv.save(); cv.translate(x, y); cv.scale(sc, sc)
    r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-tw / 2 - 24, -size * .95, tw / 2 + 24, size * .45), size * .7, size * .7)
    cv.drawRRect(r, paint(c, 150, blur=14)); cv.drawRRect(r, paint(c))
    text(cv, s, 0, 0, size, txt_c, shadow=False)
    cv.restore()

def tag(cv, s, x, y, size=30, k=1.0):
    """grey shaded label card (UI style)"""
    if k <= 0: return
    tw = text_w(s, size); sc = ease_back(k)
    cv.save(); cv.translate(x, y); cv.scale(sc, sc)
    shaded_rect(cv, -tw / 2 - 18, -size * .95, tw / 2 + 18, size * .42, 8, rw=2.5)
    text(cv, s, 0, 0, size, WHITE, shadow=False)
    cv.restore()

def arrow(cv, x0, y, x1, k, c=WHITE, w=6):
    if k <= 0: return
    xe = lerp(x0, x1, ease_out(k))
    p = skia.Path(); p.moveTo(x0, y); p.lineTo(xe, y)
    p.moveTo(xe - 18, y - 16); p.lineTo(xe, y); p.lineTo(xe - 18, y + 16)
    glow_path(cv, p, c, w, 8, 230)

def counter_str(v, prefix="", suffix="", dec=0):
    s = f"{v:,.{dec}f}"
    return prefix + s + suffix

# ---------------- props ----------------
def storefront(cv, x, y, w=210, h=300, sign="DINER", awn=True, lit=0.0, sweep=None, a=255, logo=False):
    """shaded restaurant facade, bottom-left at (x, y)"""
    if a < 255: cv.saveLayerAlpha(None, int(a))
    shaded_rect(cv, x, y - h, x + w, y, 8, sweep=sweep)
    # sign board
    shaded_rect(cv, x + 18, y - h - 52, x + w - 18, y - h + 4, 8, top=(90, 92, 102), bot=(40, 41, 48), rw=2.5)
    if logo:
        cv.drawCircle(x + 40, y - h - 24, 14, paint(ACC, 160, blur=8)); cv.drawCircle(x + 40, y - h - 24, 12, paint(ACC))
        text(cv, sign, x + w / 2 + 14, y - h - 12, 26, WHITE, shadow=False)
    else:
        text(cv, sign, x + w / 2, y - h - 12, 28, WHITE, shadow=False)
    # window + door
    shaded_rect(cv, x + 18, y - h + 40, x + w * .55, y - h + 150, 6, top=(40, 44, 54), bot=(18, 20, 26), rw=2)
    if lit > 0:
        cv.drawRect(skia.Rect.MakeLTRB(x + 22, y - h + 44, x + w * .55 - 4, y - h + 146), paint((255, 236, 200), 60 * lit))
    shaded_rect(cv, x + w * .62, y - 170, x + w - 20, y, 5, top=(52, 54, 62), bot=(22, 23, 28), rw=2.5)
    cv.drawCircle(x + w * .62 + 12, y - 85, 4, paint(WHITE))
    if awn:
        aw = skia.Path(); aw.moveTo(x - 8, y - h + 30); aw.lineTo(x + w + 8, y - h + 30); aw.lineTo(x + w - 4, y - h + 6); aw.lineTo(x + 4, y - h + 6); aw.close()
        shaded_path(cv, aw, (110, 112, 122), (60, 62, 70), rw=2.5)
    if a < 255: cv.restore()

def pressure_cooker(cv, x, y, s=1.0, t=0, steam=True, glow=0.0):
    """pot with lid, gauge and handle, bottom-center at (x,y)"""
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    if glow: cv.drawCircle(0, -45, 80, paint(ACC, 70 * glow, blur=30))
    body = skia.Path(); body.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-60, -78, 60, 0), 14, 14))
    shaded_path(cv, body, (112, 114, 124), (34, 35, 41), rw=3)
    lid = skia.Path(); lid.moveTo(-66, -78); lid.cubicTo(-60, -112, 60, -112, 66, -78); lid.close()
    shaded_path(cv, lid, (140, 142, 152), (60, 62, 70), rw=3)
    cv.drawLine(66, -84, 128, -96, paint((235, 235, 240), 255, 10))
    cv.drawCircle(0, -106, 10, paint((40, 40, 46))); cv.drawCircle(0, -106, 10, paint(WHITE, 255, 3))
    nd = -0.8 + 0.25 * math.sin(t * 5)
    cv.drawLine(0, -106, 7 * math.sin(nd), -106 - 7 * math.cos(nd), paint(ACC, 255, 2.5))
    if steam:
        for i in range(3):
            ph = (t * 0.7 + i / 3) % 1
            yy = -120 - ph * 90; xx = -10 + i * 10 + 10 * math.sin(t * 2 + i * 2 + ph * 4)
            cv.drawCircle(xx, yy, 6 + ph * 14, paint(WHITE, 70 * (1 - ph), blur=7))
    cv.restore()

def drumstick(cv, x, y, s=1.0, ang=0.0):
    cv.save(); cv.translate(x, y); cv.rotate(ang); cv.scale(s, s)
    meat = skia.Path(); meat.addOval(skia.Rect.MakeLTRB(-34, -26, 22, 26))
    shaded_path(cv, meat, (170, 150, 130), (80, 66, 54), rim=(245, 240, 235), rw=2.5)
    cv.drawLine(18, 0, 50, 0, paint((240, 236, 230), 255, 9))
    cv.drawCircle(52, -5, 7, paint((240, 236, 230))); cv.drawCircle(52, 5, 7, paint((240, 236, 230)))
    cv.restore()

def car(cv, x, y, s=1.0, t=0.0, spin=0.0, sweep=None, driver=None, night=0.0):
    """1940s rounded car, bottom-center at (x,y), facing right. driver: callable(cv) drawn inside window."""
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    body = skia.Path()
    body.moveTo(-210, -40); body.cubicTo(-212, -92, -180, -100, -150, -104)
    body.cubicTo(-120, -170, 40, -180, 80, -110); body.cubicTo(150, -104, 205, -96, 210, -60)
    body.lineTo(210, -40); body.close()
    if driver:
        cv.save(); cv.clipPath(body, doAntiAlias=True); cv.restore()
    shaded_path(cv, body, (96, 98, 110), (30, 31, 37), rw=3.5, sweep=sweep)
    win = skia.Path(); win.moveTo(-120, -110); win.cubicTo(-100, -158, 20, -162, 60, -112); win.close()
    cv.drawPath(win, paint((16, 18, 24)))
    if driver: cv.save(); cv.clipPath(win, doAntiAlias=True); driver(cv); cv.restore()
    cv.drawPath(win, paint((235, 235, 240), 255, 2.5))
    cv.drawLine(-30, -110, -30, -150, paint((235, 235, 240), 200, 3))
    cv.drawCircle(196, -78, 9, paint((255, 245, 210)))
    if night: beam(cv, 200, -78, 520, -20, 8, 70, t, 70 * night)
    for wx in (-130, 130):
        cv.drawCircle(wx, -36, 40, paint((14, 14, 18)))
        cv.drawCircle(wx, -36, 40, paint((235, 235, 240), 255, 4))
        cv.drawCircle(wx, -36, 18, paint((120, 122, 132)))
        for k in range(4):
            aa = spin + k * math.pi / 2
            cv.drawLine(wx, -36, wx + 30 * math.cos(aa), -36 + 30 * math.sin(aa), paint((200, 200, 210), 255, 3))
    cv.restore()

# ---------------- captions ----------------
# Caption looks are part of the theme (cap_style): "pop" (word pops, key word big + glow),
# "boxed" (each line on a dark plate, key word on an accent pill), "type" (typewriter reveal).
# Minimum size is 64 px = 5% of 1280 so text reads on a phone. Keep CAP_TOP >= 100 and text
# out of the bottom 20% / right 15% where platform buttons sit.
CAP_TOP = TH.get("cap_y", 120)
CAP_STYLE = TH.get("cap_style", "pop")
CAP_MIN = 64

def _cur_group(t, groups):
    cur = None
    for g in groups:
        if g[0] <= t + 1e-6: cur = g
    return cur

def captions(cv, t, groups, style=None):
    """groups: list of (t_show, lines[(text, key, t_word)]). Shows the latest group whose first word time <= t."""
    cur = _cur_group(t, groups)
    if cur is None or not cur[1]: return
    style = style or CAP_STYLE
    first = cur is groups[0]
    if style == "boxed": return _caps_boxed(cv, t, cur[1], first)
    if style == "type": return _caps_type(cv, t, cur[1], first)
    if style == "label": return _caps_label(cv, t, cur[1], first)
    if style == "ink": return _caps_ink(cv, t, cur[1], first)
    return _caps_pop(cv, t, cur[1], first)

def _line_layout(ln, base, ksz_short, ksz_long, margin=50):
    has_key = any(k for _, k, _ in ln)
    short = sum(len(w) for w, _, _ in ln) <= 14
    ksz = ksz_short if (has_key and short) else ksz_long
    sizes = [ksz if k else base for _, k, _ in ln]
    widths = [text_w(w + " ", s) for (w, _, _), s in zip(ln, sizes)]
    tot = sum(widths) - text_w(" ", sizes[-1])
    sc = min(1.0, (W - margin) / tot)
    return sizes, widths, tot, sc

def _caps_pop(cv, t, lines, first):
    y = CAP_TOP
    for ln in lines:
        sizes, widths, tot, sc = _line_layout(ln, CAP_MIN, 108, 78)
        y += max(sizes) * sc * 0.98
        x = W / 2 - tot * sc / 2
        for (w, k, tw), s, ww in zip(ln, sizes, widths):
            kk = 1.0 if (first and tw <= 0.7) else (t - tw) / 0.2   # frame 0: fully visible
            if kk <= 0: x += ww * sc; continue
            a = 255 * ease(kk * 1.6); pop = 0.55 + 0.45 * ease_back(kk)
            fs = s * sc; c = ACC if k else WHITE
            cx = x + text_w(w, fs) / 2
            cv.save(); cv.translate(cx, y - fs * .35); cv.scale(pop, pop); cv.translate(-cx, -(y - fs * .35))
            f = skia.Font(FONT, fs)
            if k: cv.drawString(w, x, y, f, paint(ACC, a * .85, blur=20))
            cv.drawString(w, x + 3, y + 5, f, paint((0, 0, 0), a * .7))
            cv.drawString(w, x, y, f, paint(c, a))
            cv.restore()
            x += ww * sc
        y += 8

def _caps_boxed(cv, t, lines, first):
    y = CAP_TOP
    for ln in lines:
        sizes, widths, tot, sc = _line_layout(ln, CAP_MIN, 92, 76, margin=90)
        lh = max(sizes) * sc
        t0 = ln[0][2]
        kl = 1.0 if (first and t0 <= 0.7) else (t - t0) / 0.18
        if kl <= 0: y += lh * 1.25; continue
        x0 = W / 2 - tot * sc / 2
        grow = ease_out(kl)
        pad = 22
        cv.save()
        cv.translate(W / 2, y + lh * .55); cv.scale(1, 0.4 + 0.6 * grow); cv.translate(-W / 2, -(y + lh * .55))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0 - pad, y - 4, x0 + tot * sc + pad, y + lh * 1.08), 14, 14),
                     paint((0, 0, 0), 175 * grow))
        x = x0; base_y = y + lh * .86
        for (w, k, tw), s, ww in zip(ln, sizes, widths):
            kk = 1.0 if (first and tw <= 0.7) else (t - tw) / 0.14
            fs = s * sc
            if kk > 0:
                a = 255 * ease(kk * 1.4)
                if k:
                    wpx = text_w(w, fs)
                    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 8, base_y - fs * .82, x + wpx + 8, base_y + fs * .14), 10, 10), paint(ACC, a))
                    cv.drawString(w, x, base_y, skia.Font(FONT, fs), paint((12, 12, 16), a))
                else:
                    cv.drawString(w, x, base_y, skia.Font(FONT, fs), paint(WHITE, a))
            x += ww * sc
        cv.restore()
        y += lh * 1.25

PAIN_WORDS = set(w.upper() for w in TH.get("pain_words", []))
LABEL_INK = (22, 24, 30)

def _caps_label(cv, t, lines, first):
    """shelf price-label captions: each line is a paper label slapped on (slight tilt, barcode stub).
    key word = accent label (dark ink); key word listed in theme pain_words = PAIN red label (white ink)."""
    y = CAP_TOP
    for li, ln in enumerate(lines):
        sizes, widths, tot, sc = _line_layout(ln, CAP_MIN, 96, 78, margin=120)
        lh = max(sizes) * sc
        t0 = ln[0][2]
        kl = 1.0 if first else (t - t0) / 0.16          # opening group: whole hook readable on frame 0
        if kl <= 0: y += lh * 1.32; continue
        x0 = W / 2 - tot * sc / 2 + 14
        ang = (-1.6, 1.2, -0.8)[li % 3]
        slap = ease_back(min(1.0, kl), 2.4)
        cv.save()
        cv.translate(W / 2, y + lh * .5); cv.rotate(ang); cv.scale(0.7 + 0.3 * slap, 0.7 + 0.3 * slap)
        cv.translate(-W / 2, -(y + lh * .5))
        pad = 18; L, R = x0 - pad - 26, x0 + tot * sc + pad
        r = skia.Rect.MakeLTRB(L, y - 6, R, y + lh * 1.12)
        cv.drawRect(r.makeOffset(5, 8), paint((0, 0, 0), 70 * min(1, kl), blur=6))
        cv.drawRect(r, paint((252, 252, 248), 255 * min(1, kl * 2)))
        for k in range(7):                           # barcode stub on the left edge
            bx = L + 6 + k * 3.2
            cv.drawLine(bx, y + 6, bx, y + lh * 1.0, paint(LABEL_INK, 200, 1.2 + (k % 3) * 0.7, cap=False))
        x = x0; base_y = y + lh * .86
        for (w, k, tw), s, ww in zip(ln, sizes, widths):
            kk = 1.0 if first else (t - tw) / 0.12
            fs = s * sc
            if kk > 0:
                a = 255 * ease(kk * 1.5)
                f = skia.Font(FONT, fs)
                if k:
                    wpx = text_w(w, fs); pain = w.upper().strip(".,!?:;\u201c\u201d\"'") in PAIN_WORDS
                    cc = PAIN if pain else ACC
                    cv.drawRect(skia.Rect.MakeLTRB(x - 8, y - 2, x + wpx + 8, y + lh * 1.08), paint(cc, a))
                    cv.drawString(w, x, base_y, f, paint((255, 255, 255) if pain else LABEL_INK, a))
                else:
                    cv.drawString(w, x, base_y, f, paint(LABEL_INK, a))
            x += ww * sc
        cv.restore()
        y += lh * 1.32

STAMP_WORDS = set(w.upper() for w in TH.get("stamp_words", []))
INK_C = (16, 14, 18)

def _ink_slab(l, t, r, b, seed):
    """rough-edged ink block (deterministic per line -> no boil/flicker)"""
    rg = np.random.default_rng(seed); p = skia.Path()
    n = max(6, int((r - l) / 26))
    p.moveTo(l, t)
    for i in range(1, n + 1): p.lineTo(l + (r - l) * i / n, t + rg.uniform(-3, 3))
    for i in range(1, 4): p.lineTo(r + rg.uniform(-4, 4), t + (b - t) * i / 4)
    for i in range(1, n + 1): p.lineTo(r - (r - l) * i / n, b + rg.uniform(-3, 3))
    for i in range(1, 4): p.lineTo(l + rg.uniform(-4, 4), b - (b - t) * i / 4)
    p.close(); return p

def _caps_ink(cv, t, lines, first):
    """ink-slab captions: each line stamped as white type on a rough black ink block (slam with overshoot).
    key word: cyan (win) / PAIN red (theme pain_words) / inverted paper-white slab with ink type (stamp_words)."""
    y = CAP_TOP
    for li, ln in enumerate(lines):
        sizes, widths, tot, sc = _line_layout(ln, CAP_MIN, 98, 80, margin=84)
        lh = max(sizes) * sc
        t0 = ln[0][2]
        kl = 1.0 if first else (t - t0) / 0.14
        if kl <= 0: y += lh * 1.3; continue
        x0 = W / 2 - tot * sc / 2
        ang = (-1.4, 1.0, -0.7)[li % 3]
        slam = lerp(1.35, 1.0, ease_back(min(1.0, kl), 2.6)) if not first else 1.0
        a0 = 255 * min(1.0, kl * 3)
        cv.save()
        cv.translate(W / 2, y + lh * .5); cv.rotate(ang); cv.scale(slam, slam); cv.translate(-W / 2, -(y + lh * .5))
        pad = 20
        if first: right = x0 + tot * sc
        else:   # slab grows with the words as they are spoken (no empty "redacted" bar)
            right = x0
            for (w_, k_, tw_), ww_ in zip(ln, widths):
                right += ww_ * sc * clamp((t - tw_) / 0.07)
            right = min(right, x0 + tot * sc)
        slab = _ink_slab(x0 - pad, y - 4, right + pad, y + lh * 1.1, 31 + li * 7 + int(len(ln[0][0])))
        sh_ = skia.Path(slab); sh_.offset(6, 9); cv.drawPath(sh_, paint((0, 0, 0), a0 * .35, blur=7))
        cv.drawPath(slab, paint(INK_C, a0 * .94))
        x = x0; base_y = y + lh * .86
        for (w, k, tw), s, ww in zip(ln, sizes, widths):
            kk = 1.0 if first else (t - tw) / 0.1
            fs = s * sc
            if kk > 0:
                a = 255 * ease(kk * 1.5); f = skia.Font(FONT, fs)
                wu = w.upper().strip(".,!?:;“”\"'")
                if k and (wu in STAMP_WORDS):
                    wpx = text_w(w, fs)
                    cv.drawRect(skia.Rect.MakeLTRB(x - 8, y + 2, x + wpx + 8, y + lh * 1.04), paint((246, 240, 226), a))
                    cv.drawString(w, x, base_y, f, paint(INK_C, a))
                elif k:
                    cc = PAIN if wu in PAIN_WORDS or w.upper() in PAIN_WORDS else ACC
                    cv.drawString(w, x, base_y, f, paint(cc, a * .55, blur=10))
                    cv.drawString(w, x, base_y, f, paint(cc, a))
                else:
                    cv.drawString(w, x, base_y, f, paint((248, 244, 234), a))
            x += ww * sc
        cv.restore()
        y += lh * 1.3

def _caps_type(cv, t, lines, first):
    y = CAP_TOP
    for li, ln in enumerate(lines):
        sizes, widths, tot, sc = _line_layout(ln, CAP_MIN, 100, 76)
        y += max(sizes) * sc * 0.98
        x = W / 2 - tot * sc / 2
        cursor_x = None
        for wi, ((w, k, tw), s, ww) in enumerate(zip(ln, sizes, widths)):
            fs = s * sc
            if first and tw <= 0.7: n = len(w)
            else: n = int(clamp((t - tw) / max(0.03 * len(w), 0.08)) * len(w) + 0.999) if t >= tw else 0
            if n <= 0: break
            part = w[:n]; f = skia.Font(FONT, fs); c = ACC if k else WHITE
            if k: cv.drawString(part, x, y, f, paint(ACC, 170, blur=16))
            cv.drawString(part, x + 3, y + 5, f, paint((0, 0, 0), 170))
            cv.drawString(part, x, y, f, paint(c))
            cursor_x = x + text_w(part, fs) + 6
            x += ww * sc
        if cursor_x is not None and li == len(lines) - 1 and int(t * 3) % 2 == 0:
            cv.drawRect(skia.Rect.MakeLTRB(cursor_x, y - 52, cursor_x + 8, y + 6), paint(ACC, 220))
        y += 8

GREY_TINT = ((150, 152, 162), (215, 216, 224), (70, 72, 82))

def face_icon(cv, x, y, R, old=True, eyes="open", look=(0, 0), glow=True):
    k = R / 64.0
    if glow: cv.drawCircle(x, y, R * 1.08, paint(ACC, 150, blur=R * .35))
    gr = skia.GradientShader.MakeRadial((x - R * .3, y - R * .35), R * 1.5, [col(ACC_L), col(ACC), col(ACC_D)])
    cv.drawCircle(x, y, R, skia.Paint(AntiAlias=True, Shader=gr))
    _gent_eyes(cv, x + look[0] * 3 * k, y - 6 * k, 8.5 * k, 22 * k, look, eyes, old)
    if old and FULL: _gent_goatee(cv, x, y + 30 * k, 0.8 * k)
    cv.save(); cv.translate(x, y - R + 6 * k); cv.scale(k, k); _gent_hat(cv, 0, 0, 1.0, plain=not FULL); cv.restore()

def face_icon_stick(cv, x, y, R, old=True, eyes="open", look=(0, 0), glow=True):
    """the hero's head alone (for signs / car window)"""
    gr = skia.GradientShader.MakeRadial((x - R * .25, y - R * .3), R * 1.5, [col(ACC_L), col(ACC), col(ACC_D)])
    if glow: cv.drawCircle(x, y, R * 1.08, paint(ACC, 150, blur=R * .35))
    cv.drawCircle(x, y, R, skia.Paint(AntiAlias=True, Shader=gr))
    k = R / 48.0
    for ex in (-17, 17):
        cx, cy = x + (ex + look[0] * 5) * k, y - 6 * k
        if eyes == "closed":
            pp = skia.Path(); pp.moveTo(cx - 7 * k, cy + 2 * k); pp.quadTo(cx, cy + 8 * k, cx + 7 * k, cy + 2 * k)
            cv.drawPath(pp, paint((30, 6, 8), 255, 3.5 * k))
        else:
            cv.drawOval(skia.Rect.MakeXYWH(cx - 6 * k, cy - 8 * k, 12 * k, 16 * k), paint((30, 6, 8)))
            cv.drawCircle(cx + 2 * k, cy - 4 * k, 2.5 * k, paint((255, 255, 255)))
    if old:
        g = skia.Path(); gx = x + look[0] * 4 * k
        g.moveTo(gx - 14 * k, y + 22 * k); g.quadTo(gx, y + 30 * k, gx + 14 * k, y + 22 * k)
        g.lineTo(gx + 4 * k, y + 52 * k); g.lineTo(gx - 4 * k, y + 52 * k); g.close()
        cv.drawPath(g, paint((245, 245, 248)))
        m = skia.Path(); m.moveTo(gx - 16 * k, y + 18 * k); m.quadTo(gx, y + 10 * k, gx + 16 * k, y + 18 * k)
        cv.drawPath(m, paint((245, 245, 248), 255, 6 * k))
        for ex in (-17, 17):
            cv.drawCircle(x + (ex + look[0] * 5) * k, y - 6 * k, 11 * k, paint((20, 20, 24), 255, 3 * k))
        for kk, aa in enumerate((-0.45, 0, 0.45)):
            hp = skia.Path(); hp.moveTo(x + 18 * math.sin(aa) * k, y - 43 * k)
            hp.lineTo(x + 30 * math.sin(aa) * 1.6 * k, y - (70 + (6 if kk == 1 else 0)) * k)
            cv.drawPath(hp, paint((240, 240, 245), 255, 7 * k))

def dash_paint(c=WHITE, a=200, w=4, on=18, off=14, phase=0):
    p = paint(c, a, w); p.setPathEffect(skia.DashPathEffect.Make([on, off], phase)); return p

def arc_path(p0, p1, lift, k=1.0, n=40):
    """quadratic arc from p0 to p1, drawn up to fraction k"""
    cx, cy = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 - lift
    p = skia.Path(); p.moveTo(*p0)
    m = max(1, int(n * clamp(k)))
    for i in range(1, m + 1):
        u = i / n
        x = (1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * cx + u * u * p1[0]
        y = (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * cy + u * u * p1[1]
        p.lineTo(x, y)
    return p, (x, y)

def flame(cv, x, y, h, t, seed=0, a=255):
    """teardrop flame: red outer, white core, flickering"""
    f = 1 + 0.12 * math.sin(t * 13 + seed * 2.1) + 0.06 * math.sin(t * 29 + seed)
    hh = h * f; w = h * .38
    sway = 0.12 * h * math.sin(t * 6 + seed)
    p = skia.Path(); p.moveTo(x, y)
    p.cubicTo(x - w * 1.3, y - hh * .25, x - w * .4 + sway, y - hh * .7, x + sway * 1.5, y - hh)
    p.cubicTo(x + w * .5 + sway, y - hh * .6, x + w * 1.3, y - hh * .25, x, y); p.close()
    cv.drawPath(p, paint(ACC, a * .6, blur=18))
    sh = skia.GradientShader.MakeLinear([(x, y), (x, y - hh)], [col((255, 230, 220), a), col(ACC, a), col(ACC_D, a * .2)], [0, .45, 1])
    cv.drawPath(p, skia.Paint(AntiAlias=True, Shader=sh))


# ---------------- THE GENTLEMAN (current hero) ----------------
FULL = True   # False = Colonel look hidden (grey hat, no goatee) until the name reveal
def _gent_eyes(cv, x, y, r, gap, look, mode, specs):
    for ex in (-gap, gap):
        cx = x + ex
        if mode == "closed":
            pp = skia.Path(); pp.moveTo(cx - r * 1.3, y); pp.quadTo(cx, y + r * 1.2, cx + r * 1.3, y)
            cv.drawPath(pp, paint((30, 6, 8), 255, r * .5))
        else:
            cv.drawCircle(cx, y, r * 1.6, paint(WHITE))
            cv.drawCircle(cx + look[0] * r * .45, y + 1 + look[1] * r * .3, r * .8, paint((30, 6, 8)))
            cv.drawCircle(cx + look[0] * r * .45 + r * .2, y - r * .2 + look[1] * r * .3, r * .28, paint(WHITE))
            if mode == "sad":
                sg = -1 if ex < 0 else 1
                cv.drawLine(cx - sg * r * 1.7, y - r * 2.7, cx + sg * r * 1.3, y - r * 2.0, paint((30, 6, 8), 255, r * .55))
        if specs: cv.drawCircle(cx, y, r * 2.1, paint((20, 20, 24), 255, r * .5))
    if specs: cv.drawLine(x - gap + r * 2.1, y, x + gap - r * 2.1, y, paint((20, 20, 24), 255, r * .5))

def _gent_goatee(cv, x, y, k):
    m = skia.Path(); m.moveTo(x - 30 * k, y); m.quadTo(x, y - 16 * k, x + 30 * k, y)
    cv.drawPath(m, paint((245, 245, 248), 255, 10 * k))
    g = skia.Path(); g.moveTo(x - 20 * k, y + 2 * k); g.quadTo(x, y + 12 * k, x + 20 * k, y + 2 * k)
    g.lineTo(x + 6 * k, y + 48 * k); g.lineTo(x - 6 * k, y + 48 * k); g.close()
    cv.drawPath(g, paint(WHITE, 120, blur=8 * k)); cv.drawPath(g, paint((245, 245, 248)))

def _gent_hat(cv, x, y, k, grey=False, plain=False):
    brim = skia.Path(); brim.addOval(skia.Rect.MakeLTRB(x - 120 * k, y - 16 * k, x + 120 * k, y + 16 * k))
    crown = skia.Path(); crown.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 66 * k, y - 84 * k, x + 66 * k, y + 4 * k), 16 * k, 16 * k))
    hat = skia.Op(brim, crown, skia.PathOp.kUnion_PathOp)
    if plain:
        shaded_path(cv, hat, (120, 122, 132), (54, 55, 62), rw=3)
        cv.drawRect(skia.Rect.MakeLTRB(x - 66 * k, y - 24 * k, x + 66 * k, y - 8 * k), paint((28, 28, 32)))
    else:
        shaded_path(cv, hat, (250, 250, 252), (170, 170, 180), rw=3)
        cv.drawRect(skia.Rect.MakeLTRB(x - 66 * k, y - 24 * k, x + 66 * k, y - 8 * k), paint((150, 150, 158) if grey else ACC))

def _bowtie(cv, x, y, k):
    tie = skia.Path(); tie.moveTo(x, y); tie.lineTo(x - 26 * k, y - 14 * k); tie.lineTo(x - 26 * k, y + 14 * k); tie.close()
    tie.moveTo(x, y); tie.lineTo(x + 26 * k, y - 14 * k); tie.lineTo(x + 26 * k, y + 14 * k); tie.close()
    cv.drawPath(tie, paint((16, 16, 20))); cv.drawPath(tie, paint(WHITE, 220, 2.5))

def hero(cv, x, y, t, s=1.0, face=1, la=None, ra=None, ll=None, rl=None, bob=0, lean=0.0, old=False, kid=False,
         eyes="open", look=(0, 0), a=255, pose=None, prop=None, tint=None, cane=None):
    """the Gentleman: red coat body, no arms, white hat, bow tie; old = glasses + white goatee + cane.
    Returns 'hand' points (where props float) using the same arm angles as the old stick hero."""
    P = pose_idle(t)
    if pose: P.update(pose)
    for kk, v in (("la", la), ("ra", ra), ("ll", ll), ("rl", rl)):
        if v is not None: P[kk] = v
    bob = P.get("bob", bob) if bob == 0 else bob
    # prop anchor points (same geometry as before, arms are not drawn)
    hands = []
    sh0 = (face * 90 * math.sin(lean), -80 - 90 * math.cos(lean))
    for kk in ("la", "ra"):
        a1, a2 = P[kk]
        _, (hx, hy) = _limb(sh0[0], sh0[1], a1, 40, a2, 38, face)
        hands.append((x + hx * s, y - bob * s + hy * s))
    grey = tint is not None
    C0, CL, CD = (ACC, ACC_L, ACC_D) if not grey else tint
    G = 0.80 * s
    if a < 255: cv.saveLayerAlpha(None, int(a))
    cv.save(); cv.translate(x, y - bob * s); cv.rotate(lean * face * 40); cv.scale(G, G)
    # feet (walk from leg angles)
    for kk, ox in (("ll", -1), ("rl", 1)):
        a1 = P[kk][0]
        fx = ox * 24 + face * 70 * math.sin(a1); lift = max(0.0, P[kk][1] - 0.2) * 22
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(fx - 24, -22 - lift, fx + 24, -lift), 9, 9), paint((24, 24, 30)))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(fx - 24, -22 - lift, fx + 24, -lift), 9, 9), paint(WHITE, 160, 2))
    # coat (kid = shorter, rounder)
    sw = 8 * math.sin(P["ll"][0] * 2) if abs(P["ll"][0]) > 0.05 else 0
    top = -200 if kid else -250
    coat = skia.Path(); coat.moveTo(-72 + sw, -14); coat.lineTo(-90, top + 50)
    coat.cubicTo(-80, top, 80, top, 90, top + 50); coat.lineTo(72 + sw, -14); coat.close()
    b = coat.getBounds()
    if not grey: cv.drawPath(coat, paint(C0, 150, blur=22))
    shg = skia.GradientShader.MakeLinear([(0, b.top()), (0, b.bottom())], [col(CL), col(C0), col(CD)], [0, .35, 1])
    cv.drawPath(coat, skia.Paint(AntiAlias=True, Shader=shg))
    cv.save(); cv.clipPath(coat, doAntiAlias=True)
    cv.drawCircle(-30, top + 40, 70, paint(WHITE, 40, blur=30))
    cv.drawLine(0, top + 30, 0, -14, paint(CD, 140, 4))               # coat opening
    for by in (top + 90, top + 140): cv.drawCircle(14, by, 6, paint(WHITE, 200))
    cv.restore()
    # cane (back side, old only)
    if (old if cane is None else cane) and not grey:
        cx0 = -face * 112 + 3 * math.sin(t * 3)
        cv.drawLine(cx0, top + 80, cx0 - face * 8, 0, paint((240, 240, 245), 255, 9))
        hk = skia.Path(); hk.moveTo(cx0, top + 80); hk.cubicTo(cx0, top + 40, cx0 + face * 44, top + 40, cx0 + face * 44, top + 70)
        cv.drawPath(hk, paint((240, 240, 245), 255, 9))
    # head
    hr = 72 if kid else 64
    hx0 = face * 4 + look[0] * 6; hy0 = top - 50 + look[1] * 4 - (6 if kid else 0)
    head = skia.Path(); head.addCircle(hx0, hy0, hr)
    if not grey: cv.drawCircle(hx0, hy0, hr + 5, paint(C0, 150, blur=18))
    gh = skia.GradientShader.MakeRadial((hx0 - hr * .3, hy0 - hr * .35), hr * 1.5, [col(CL), col(C0), col(CD)])
    cv.drawPath(head, skia.Paint(AntiAlias=True, Shader=gh))
    ex = hx0 + face * 5
    _gent_eyes(cv, ex, hy0 - 6, 8.5 if not kid else 10, 22 if not kid else 26, look, eyes, old and not grey)
    if old and not grey and FULL: _gent_goatee(cv, ex, hy0 + 30, 0.8)
    elif old and not grey:
        pass
    elif not kid and not grey:
        m = skia.Path(); m.moveTo(ex - 22, hy0 + 30); m.quadTo(ex, hy0 + 20, ex + 22, hy0 + 30)
        cv.drawPath(m, paint((40, 8, 12), 255, 7))                   # dark moustache when young
    elif kid:
        sm = skia.Path(); sm.moveTo(ex - 14, hy0 + 26); sm.quadTo(ex, hy0 + 38, ex + 14, hy0 + 26)
        cv.drawPath(sm, paint((30, 6, 8), 255, 5))
    if not kid: _bowtie(cv, 0, top + 24, 1.0)
    if not kid and not grey: _gent_hat(cv, hx0, hy0 - hr + 6, 1.0, plain=not FULL)
    elif kid and not grey:   # kid: little cowlick spikes instead of the hat
        for kk, aa in enumerate((-0.4, 0, 0.4)):
            hp = skia.Path(); hp.moveTo(hx0 + 26 * math.sin(aa), hy0 - hr + 4); hp.lineTo(hx0 + 44 * math.sin(aa), hy0 - hr - 26 - (8 if kk == 1 else 0))
            glow_path(cv, hp, C0, 9, 8)
    cv.restore()
    if a < 255: cv.restore()
    return hands
