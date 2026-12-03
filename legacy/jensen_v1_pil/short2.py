import math, random, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 720, 1280, 30
GREEN = (90, 255, 130)
WHITE = (235, 235, 235)
GREY = (110, 110, 110)
RED = (255, 80, 80)
FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
GROUND = 1010
P = {'s04_reveal': 1.4, 's07_abc': 1.2, 's09_cut': 2.2, 's10_a': 1.8, 's10_b': 3.8, 's10_crack': 0.7, 's11_drop': 0.0, 's11_a': 1.6, 's11_b': 2.8}

_fc = {}
def font(path, size):
    k = (path, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]


SS = 2  # supersampling factor
def shake(t, a, f=38.0):
    return a * math.sin(t * f) * 0.8 + a * 0.35 * math.sin(t * f * 2.3 + 1.1)

class _SSDraw:
    """ImageDraw wrapper that draws at SSx resolution."""
    def __init__(self, img):
        self.d = ImageDraw.Draw(img)
    @staticmethod
    def _sc(v):
        if isinstance(v, (int, float)):
            return v * SS
        return type(v)(_SSDraw._sc(x) for x in v) if isinstance(v, (list, tuple)) else v
    def _kw(self, kw):
        for k in ("width", "radius"):
            if k in kw and kw[k] is not None:
                kw[k] = max(1, int(round(kw[k] * SS)))
        return kw
    def line(self, xy, **kw): kw.setdefault("width", 1); self.d.line(self._sc(list(xy) if not isinstance(xy, tuple) else xy), **self._kw(kw))
    def ellipse(self, xy, **kw): kw.setdefault("width", 1); self.d.ellipse(self._sc(xy), **self._kw(kw))
    def rectangle(self, xy, **kw): kw.setdefault("width", 1); self.d.rectangle(self._sc(xy), **self._kw(kw))
    def rounded_rectangle(self, xy, **kw): kw.setdefault("width", 1); kw.setdefault("radius", 0); self.d.rounded_rectangle(self._sc(xy), **self._kw(kw))
    def polygon(self, xy, **kw):
        if kw.get("outline") is not None: kw.setdefault("width", 2)
        self.d.polygon(self._sc(list(xy)), **self._kw(kw))
    def arc(self, xy, start, end, **kw): kw.setdefault("width", 1); self.d.arc(self._sc(xy), start, end, **self._kw(kw))
    def point(self, xy, fill=None):
        x, y = xy; self.d.rectangle((x * SS, y * SS, x * SS + SS - 1, y * SS + SS - 1), fill=fill)
    def _f(self, f): return font(f.path, int(f.size * SS))
    def text(self, xy, txt, font=None, fill=None, **kw): self.d.text(self._sc(xy), txt, font=self._f(font), fill=fill, **kw)
    def textbbox(self, xy, txt, font=None, **kw):
        b = self.d.textbbox(self._sc(xy), txt, font=self._f(font), **kw)
        return tuple(v / SS for v in b)

def _down(layer):
    if layer.size != (W, H):
        return layer.resize((W, H), Image.LANCZOS)
    return layer

BG = Image.new("RGB", (W, H), (5, 5, 5))
_d = ImageDraw.Draw(BG)
for x in range(0, W, 24):
    for y in range(0, H, 24):
        _d.point((x, y), fill=(34, 34, 34))
BG = BG.convert("RGBA")

def ease(x):
    x = max(0, min(1, x))
    return 1 - (1 - x) ** 3

def glow_comp(base, layer, radius=14, passes=2):
    layer = _down(layer)
    g = layer.filter(ImageFilter.GaussianBlur(radius))
    for _ in range(passes):
        base = Image.alpha_composite(base, g)
    return Image.alpha_composite(base, layer)

def cam(layer, z=1.0, cx=W / 2, cy=H / 2, dx=0, dy=0):
    """Sub-pixel accurate zoom/pan (no integer rounding -> no jitter)."""
    if z == 1.0 and dx == 0 and dy == 0:
        return _down(layer)
    f = layer.size[0] / W
    a = 1.0 / z
    c = f * (cx - (cx + dx) / z)
    e = f * (cy - (cy + dy) / z)
    out = layer.transform(layer.size, Image.AFFINE, (a, 0, c, 0, a, e), resample=Image.BICUBIC)
    return _down(out)

# ---------------- captions ----------------
def caption(img, words, t_in, y=190, big=False):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    k = ease(t_in / 0.2)
    base = 92 if big else 62
    size = int(base * (1.10 - 0.10 * k))
    while True:
        f = font(FONT, size)
        widths = [ld.textbbox((0, 0), w, font=f)[2] for w, _ in words]
        space = int(size * 0.28)
        total = sum(widths) + space * (len(words) - 1)
        if total < W - 70 or size < 30:
            break
        size -= 4
    x = (W - total) // 2
    yy = y + int(14 * (1 - k))
    for (w, c), ww in zip(words, widths):
        ld.text((x + 3, yy + 4), w, font=f, fill=(0, 0, 0, 255))
        ld.text((x, yy), w, font=f, fill=c + (255,))
        x += ww + space
    if k < 1:
        a = layer.getchannel("A").point(lambda v: int(v * k))
        layer.putalpha(a)
    return glow_comp(img, layer, 8, 1)

def run_caps(img, caps, lt):
    """caps: list of (start, [(word,color)], big?)"""
    cur = None
    for c in caps:
        if lt >= c[0]:
            cur = c
    if cur:
        big = len(cur) > 2 and cur[2]
        img = caption(img, cur[1], lt - cur[0], big=big)
    return img

G = lambda s: (s, GREEN)
Wt = lambda s: (s, WHITE)
R = lambda s: (s, RED)

# ---------------- stickman ----------------
def stick(ld, x, ground, s=1.0, col=GREEN, w=6, arms=(0.35, -0.35), legs=(0.3, -0.3),
          look=0.0, down=0.0, apron=False, glasses=False, jacket=False, sit=False):
    r = 52 * s
    leg = 0 if sit else 85 * s
    torso = 80 * s
    hip_y = ground - leg
    neck_y = hip_y - torso
    hx, hy = x, neck_y - r + 4 * s * down
    # torso / jacket
    if jacket:
        jw = 30 * s
        ld.polygon([(x - jw, neck_y + 4), (x + jw, neck_y + 4), (x + jw * 0.8, hip_y + 6), (x - jw * 0.8, hip_y + 6)],
                   fill=(14, 14, 14), outline=WHITE)
        ld.line([(x - jw, neck_y + 4), (x, neck_y + 40 * s), (x + jw, neck_y + 4)], fill=WHITE, width=3)
        ld.line([(x, neck_y + 40 * s), (x, hip_y)], fill=GREEN, width=3)
    else:
        ld.line((x, neck_y, x, hip_y), fill=col, width=w)
    # arms (angle from straight down, + is to the right)
    sh_y = neck_y + 18 * s
    hands = []
    for a in arms:
        hxp = x + 75 * s * math.sin(a)
        hyp = sh_y + 75 * s * math.cos(a)
        ld.line((x, sh_y, hxp, hyp), fill=(WHITE if jacket else col), width=w + (4 if jacket else 0))
        if jacket:
            ld.line((x, sh_y, hxp, hyp), fill=(14, 14, 14), width=w)
            ld.ellipse((hxp - 5, hyp - 5, hxp + 5, hyp + 5), fill=col)
        hands.append((hxp, hyp))
    if not sit:
        for a in legs:
            ld.line((x, hip_y, x + leg * math.sin(a), hip_y + leg * math.cos(a)), fill=col, width=w)
    else:
        ld.line((x, hip_y, x + 55 * s, hip_y), fill=col, width=w)
    if apron:
        ld.rectangle((x - 26 * s, hip_y - 40 * s, x + 26 * s, hip_y + 34 * s), outline=WHITE, width=4)
        ld.line((x - 26 * s, hip_y - 40 * s, x, neck_y + 6), fill=WHITE, width=3)
        ld.line((x + 26 * s, hip_y - 40 * s, x, neck_y + 6), fill=WHITE, width=3)
    # head
    ld.ellipse((hx - r, hy - r, hx + r, hy + r), fill=(5, 5, 5), outline=col, width=w)
    ey = hy + 4 * s + 12 * s * down
    for dx in (-17, 17):
        ex = hx + (dx + 14 * look) * s
        ld.ellipse((ex - 5 * s, ey - 7 * s, ex + 5 * s, ey + 7 * s), fill=col)
        if glasses:
            ld.ellipse((ex - 14 * s, ey - 12 * s, ex + 14 * s, ey + 12 * s), outline=WHITE, width=3)
    if glasses:
        ld.line((hx - 3 * s + 14 * look * s, ey, hx + 3 * s + 14 * look * s, ey), fill=WHITE, width=3)
    for a, L in ((-0.45, 22), (-0.1, 28), (0.25, 20)):
        bx = hx + r * math.sin(a); by = hy - r * math.cos(a)
        ld.line((bx, by, bx + L * s * math.sin(a + 0.35), by - L * s), fill=col, width=max(3, w - 2))
    return hands

# ---------------- props ----------------
def suitcase(ld, hx, hy, s=1.0, col=WHITE):
    ld.rectangle((hx - 32 * s, hy + 10 * s, hx + 32 * s, hy + 62 * s), outline=col, width=4)
    ld.rectangle((hx - 10 * s, hy, hx + 10 * s, hy + 10 * s), outline=col, width=3)

def airplane(ld, x, y, s=1.0, col=WHITE):
    pts = [(-90, 0), (-70, -10), (60, -10), (90, 0), (60, 10), (-70, 10)]
    ld.polygon([(x + px * s, y + py * s) for px, py in pts], outline=col)
    ld.polygon([(x + px * s, y + py * s) for px, py in [(-5, -10), (25, -60), (40, -60), (25, -10)]], outline=col)
    ld.polygon([(x + px * s, y + py * s) for px, py in [(-5, 10), (25, 55), (40, 55), (25, 10)]], outline=col)
    ld.polygon([(x + px * s, y + py * s) for px, py in [(-85, -2), (-95, -38), (-80, -38), (-65, -8)]], outline=col)

def toilet(ld, x, ground, s=1.0, col=WHITE):
    ld.rectangle((x + 10 * s, ground - 150 * s, x + 70 * s, ground - 90 * s), outline=col, width=4)
    ld.ellipse((x - 45 * s, ground - 100 * s, x + 50 * s, ground - 70 * s), outline=col, width=4)
    ld.polygon([(x - 38 * s, ground - 85 * s), (x + 42 * s, ground - 85 * s), (x + 20 * s, ground), (x - 10 * s, ground)],
               outline=col)

def mop(ld, hand, floor_x, ground, col=WHITE):
    ld.line((hand[0], hand[1] - 40, floor_x, ground - 14), fill=col, width=5)
    for i in range(-3, 4):
        ld.line((floor_x, ground - 14, floor_x + i * 9, ground), fill=col, width=3)

def chip(ld, cx, cy, size, col, crack=0.0, w=6):
    s = size // 2
    ld.rounded_rectangle((cx - s, cy - s, cx + s, cy + s), radius=max(4, size // 20), outline=col, width=w)
    ld.rectangle((cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2), outline=col, width=max(2, w - 2))
    pl = max(8, size // 10)
    for i in range(6):
        p = -s + s // 6 + i * (2 * s - s // 3) // 5
        for (x1, y1, x2, y2) in ((cx + p, cy - s, cx + p, cy - s - pl), (cx + p, cy + s, cx + p, cy + s + pl),
                                 (cx - s, cy + p, cx - s - pl, cy + p), (cx + s, cy + p, cx + s + pl, cy + p)):
            ld.line((x1, y1, x2, y2), fill=col, width=max(2, w - 1))
    if crack > 0:
        pts = [(cx - s + 10, cy - s + 40), (cx - 40, cy - 30), (cx + 10, cy + 10), (cx - 20, cy + 50), (cx + 60, cy + s - 10)]
        n = max(2, int(len(pts) * crack + 0.999))
        ld.line(pts[:n], fill=(255, 255, 255), width=7, joint="curve")

def building(ld, x, y, w, h, col=WHITE, sign=None, lit=()):
    ld.rectangle((x, y, x + w, y + h), outline=col, width=5)
    ld.polygon([(x - 20, y), (x + w / 2, y - 110), (x + w + 20, y)], outline=col)
    ld.line([(x - 20, y), (x + w / 2, y - 110), (x + w + 20, y)], fill=col, width=5)
    cols, rows = 4, 2
    i = 0
    for r in range(rows):
        for c in range(cols):
            wx = x + 30 + c * (w - 60) / cols
            wy = y + 40 + r * 110
            fillc = (60, 140, 80) if i in lit else None
            ld.rectangle((wx, wy, wx + 50, wy + 60), outline=col, width=3, fill=fillc)
            i += 1
    ld.rectangle((x + w / 2 - 35, y + h - 110, x + w / 2 + 35, y + h), outline=col, width=4)
    if sign:
        f = font(MONO, 30)
        b = ld.textbbox((0, 0), sign, font=f)
        sw = b[2] - b[0] + 40
        ld.rectangle((x + w / 2 - sw / 2, y - 170, x + w / 2 + sw / 2, y - 122), outline=col, width=3, fill=(10, 10, 10))
        ld.text((x + w / 2 - (b[2] - b[0]) / 2 - b[0], y - 162 - b[1] + 4), sign, font=f, fill=col)

def bunk(ld, x, ground, col=WHITE):
    ld.line((x, ground, x, ground - 330), fill=col, width=5)
    ld.line((x + 260, ground, x + 260, ground - 330), fill=col, width=5)
    for yy in (ground - 120, ground - 290):
        ld.rectangle((x, yy - 24, x + 260, yy), outline=col, width=4)

def sign_box(ld, cx, y, text, col=WHITE, size=30, fill=(10, 10, 10)):
    f = font(MONO, size)
    b = ld.textbbox((0, 0), text, font=f)
    sw = b[2] - b[0] + 40
    ld.rectangle((cx - sw / 2, y, cx + sw / 2, y + size + 22), outline=col, width=3, fill=fill)
    ld.text((cx - (b[2] - b[0]) / 2 - b[0], y + 11 - b[1] + 2), text, font=f, fill=col)

def tag(ld, cx, y, text, bg=GREEN, fg=(5, 5, 5), size=34):
    f = font(FONT, size)
    b = ld.textbbox((0, 0), text, font=f)
    tw = b[2] - b[0]
    ld.rounded_rectangle((cx - tw / 2 - 16, y, cx + tw / 2 + 16, y + size + 18), radius=8, fill=bg)
    ld.text((cx - tw / 2 - b[0], y + 6 - b[1] + 4), text, font=f, fill=fg)

def ground_line(ld, y=GROUND):
    ld.line((40, y + 2, W - 40, y + 2), fill=(80, 80, 80), width=3)

def beam(img, x, alpha=26, wtop=60, wbot=240, bottom=GROUND):
    b = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(b)
    bd.polygon([(x - wtop, 0), (x + wtop, 0), (x + wbot, bottom), (x - wbot, bottom)], fill=(255, 255, 255, alpha))
    return Image.alpha_composite(img, b.filter(ImageFilter.GaussianBlur(30)))

def new_layer():
    l = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    return l, _SSDraw(l)

# ================= SCENES =================
# each: (duration, draw_fn(lt) -> RGBA image, caps)

def s01(lt):  # kid with suitcase, plane overhead
    img = BG.copy()
    l, ld = new_layer()
    px = -200 + lt * 560
    airplane(ld, px, 560 - lt * 40, 1.6)
    for i in range(8):  # contrail
        ld.line((px - 160 - i * 40, 562 - lt * 40 + (i % 2) * 4, px - 180 - i * 40, 560 - lt * 40), fill=(90, 90, 90), width=3)
    ground_line(ld)
    walk = math.sin(lt * 9)
    x = 300 + lt * 40
    hands = stick(ld, x, GROUND, 1.3, arms=(0.25 + 0.15 * walk, -0.25 - 0.15 * walk), legs=(0.3 * walk, -0.3 * walk), look=0.4)
    suitcase(ld, hands[0][0], hands[0][1], 1.2)
    l = cam(l, 1 + lt * 0.04, cy=800)
    return glow_comp(img, l)

def s02(lt):  # toilets + mop
    img = BG.copy()
    img = beam(img, 260)
    l, ld = new_layer()
    ground_line(ld)
    for i in range(3):
        toilet(ld, 440 + i * 120, GROUND, 1.15)
    m = math.sin(lt * 10)
    hands = stick(ld, 210, GROUND, 1.15, arms=(0.7 + 0.25 * m, 0.9 + 0.25 * m), down=0.6, look=0.5)
    mop(ld, hands[0], 330 + 40 * m, GROUND)
    if lt > 0.3:
        for i in range(3):
            ld.arc((300 + i * 30 + 40 * m, GROUND - 6, 360 + i * 30 + 40 * m, GROUND + 8), 0, 180, fill=GREY, width=2)
    l = cam(l, 1.05 + lt * 0.06, cx=330, cy=850)
    return glow_comp(img, l)

def s03(lt):  # title card
    img = BG.copy()
    l, ld = new_layer()
    rnd = random.Random(int(lt * 30))
    if lt < 0.35:
        a = rnd.choice([0, 0.25, 0.8, 0, 1.0, 0.4]); jit = rnd.choice([-8, 0, 6])
    else:
        a, jit = 1.0, 0
    z = 1 + max(0, lt - 0.35) * 0.04
    col = tuple(int(c * a) for c in GREEN) + (int(255 * a),)
    f = font(FONT, int(112 * z))
    y = 520
    for ln in ("JENSEN", "HUANG"):
        b = ld.textbbox((0, 0), ln, font=f)
        ld.text(((W - (b[2] - b[0])) / 2 - b[0] + jit, y - b[1]), ln, font=f, fill=col)
        y += (b[3] - b[1]) + 24
    if a > 0:
        tag(ld, W / 2, y + 30, "FOUNDER OF NVIDIA", bg=(235, 235, 235), size=34)
    img = glow_comp(img, l, 18)
    if 0.35 <= lt < 0.55:
        k = 1 - (lt - 0.35) / 0.2
        img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (200, 255, 210, int(170 * k))))
    return img

def s04(lt):  # school at night
    img = BG.copy()
    l, ld = new_layer()
    ld.ellipse((590, 400, 650, 460), outline=WHITE, width=4)
    ground_line(ld)
    lit = (1, 6) if lt > P['s04_reveal'] else ()
    building(ld, 140, 640, 440, 370, sign="KENTUCKY", lit=lit)
    walk = math.sin(lt * 9)
    x = 90 + lt * 70
    hands = stick(ld, x, GROUND, 0.55, arms=(0.25 + 0.15 * walk, -0.25), legs=(0.3 * walk, -0.3 * walk), look=0.5)
    suitcase(ld, hands[0][0], hands[0][1], 0.5)
    if lt > P['s04_reveal']:
        tag(ld, W / 2, 1050, "FOR TROUBLED KIDS", bg=GREEN, size=34)
    l = cam(l, 1 + lt * 0.05, cy=760)
    return glow_comp(img, l)

def s05(lt):  # roommate
    img = BG.copy()
    l, ld = new_layer()
    ground_line(ld)
    bunk(ld, 360, GROUND)
    # roommate sitting on lower bunk
    rh = stick(ld, 470, GROUND - 124, 1.05, col=WHITE, sit=True, arms=(0.5, -0.2), look=-0.6)
    sx0, sy0 = 470, GROUND - 124 - 84 + 19
    for i in range(3):  # scars on arm
        fx = 0.35 + i * 0.18
        mx = sx0 + (rh[0][0] - sx0) * fx; my = sy0 + (rh[0][1] - sy0) * fx
        ld.line((mx - 9, my - 6, mx + 9, my + 6), fill=RED, width=3)
    hands = stick(ld, 180, GROUND, 1.0, arms=(0.2, -0.2), look=0.7, down=0.2)
    suitcase(ld, hands[0][0], hands[0][1], 0.9)
    if lt > 0.9:
        tag(ld, 520, 560, "AGE 17", bg=(235, 235, 235), size=32)
    l = cam(l, 1.02 + lt * 0.05, cx=380, cy=800)
    return glow_comp(img, l)

def s06(lt):  # bathrooms close-up, fast scrubbing
    img = BG.copy()
    l, ld = new_layer()
    ground_line(ld)
    for i in range(3):
        toilet(ld, 470 + i * 120, GROUND, 1.2)
    m = math.sin(lt * 16)
    hands = stick(ld, 250, GROUND, 1.1, arms=(0.8 + 0.3 * m, 1.0 + 0.3 * m), down=0.7, look=0.6)
    mop(ld, hands[0], 380 + 50 * m, GROUND)
    # bucket
    ld.polygon([(110, GROUND - 70), (170, GROUND - 70), (160, GROUND), (120, GROUND)], outline=WHITE)
    # sparkles
    rnd = random.Random(int(lt * 8))
    for _ in range(6):
        sx, sy = rnd.randint(420, 700), rnd.randint(820, 990)
        ld.line((sx - 8, sy, sx + 8, sy), fill=WHITE, width=2); ld.line((sx, sy - 8, sx, sy + 8), fill=WHITE, width=2)
    sh = shake(lt, 3)
    l = cam(l, 1.12, cx=360, cy=860, dx=sh)
    return glow_comp(img, l)

def s07(lt):  # teaching to read
    img = BG.copy()
    img = beam(img, 380, 30, 50, 300)
    l, ld = new_layer()
    ground_line(ld)
    ld.rectangle((200, GROUND - 120, 560, GROUND - 96), outline=WHITE, width=4)  # bed
    stick(ld, 300, GROUND - 120, 0.85, sit=True, arms=(0.9, 0.6), look=0.5, down=0.4)
    stick(ld, 470, GROUND - 120, 1.0, col=WHITE, sit=True, arms=(-0.9, -0.6), look=-0.5, down=0.4)
    # book
    bx, by = 385, GROUND - 205
    ld.polygon([(bx - 60, by), (bx, by + 12), (bx, by + 62), (bx - 60, by + 50)], outline=WHITE)
    ld.polygon([(bx + 60, by), (bx, by + 12), (bx, by + 62), (bx + 60, by + 50)], outline=WHITE)
    for i in range(3):
        ld.line((bx - 50, by + 16 + i * 11, bx - 10, by + 24 + i * 11), fill=GREY, width=2)
        ld.line((bx + 10, by + 24 + i * 11, bx + 50, by + 16 + i * 11), fill=GREY, width=2)
    if lt > P['s07_abc']:  # little letters floating up
        f = font(FONT, 34)
        for i, ch in enumerate("ABC"):
            yy = by - 30 - (lt - P['s07_abc']) * 120 - i * 30
            ld.text((bx - 40 + i * 30, yy), ch, font=f, fill=GREEN)
    l = cam(l, 1.25 + lt * 0.06, cx=385, cy=880)
    return glow_comp(img, l)

def s08(lt):  # Denny's dishes
    img = BG.copy()
    l, ld = new_layer()
    ground_line(ld)
    sign_box(ld, W / 2, 470, "DENNY'S", col=WHITE, size=40)
    ld.rectangle((300, GROUND - 210, 660, GROUND), outline=WHITE, width=5)  # counter
    ld.rectangle((340, GROUND - 230, 520, GROUND - 200), outline=WHITE, width=4)  # sink
    m = math.sin(lt * 14)
    hands = stick(ld, 200, GROUND, 1.1, arms=(1.3 + 0.15 * m, 1.1 - 0.15 * m), apron=True, look=0.7, down=0.3)
    # plate stack growing
    n = 3 + int(lt * 4)
    for i in range(n):
        ld.ellipse((540, GROUND - 230 - i * 16, 640, GROUND - 210 - i * 16), outline=WHITE, width=3)
    # plate being washed
    ld.ellipse((hands[0][0] + 10, GROUND - 250, hands[0][0] + 110, GROUND - 225), outline=GREEN, width=4)
    for i in range(4):  # bubbles
        bx = 380 + ((i * 47 + int(lt * 60)) % 120)
        by = GROUND - 250 - ((i * 31 + int(lt * 90)) % 60)
        ld.ellipse((bx, by, bx + 12, by + 12), outline=GREY, width=2)
    if lt > 0.6:
        tag(ld, 150, 1050, "AGE 15", size=32)
    l = cam(l, 1 + lt * 0.05, cy=800)
    return glow_comp(img, l)

def s09(lt):  # booth, napkin, NVIDIA
    img = BG.copy()
    l, ld = new_layer()
    if lt < P['s09_cut']:
        ground_line(ld)
        sign_box(ld, W / 2, 470, "1993", col=GREEN, size=40)
        # booth backs
        ld.rounded_rectangle((60, 640, 140, GROUND), radius=20, outline=WHITE, width=5)
        ld.rounded_rectangle((580, 640, 660, GROUND), radius=20, outline=WHITE, width=5)
        stick(ld, 200, 900, 0.75, col=WHITE, sit=True, arms=(0.9, 0.4), look=0.6)
        stick(ld, 520, 900, 0.75, col=WHITE, sit=True, arms=(-0.9, -0.4), look=-0.6)
        hands = stick(ld, 360, 900, 0.8, sit=True, arms=(0.6 + 0.15 * math.sin(lt * 12), -0.6), glasses=True, down=0.5)
        ld.rectangle((150, 860, 570, 884), outline=WHITE, width=5, fill=(5, 5, 5))  # table
        ld.line((360, 884, 360, GROUND), fill=WHITE, width=5)
        ld.rectangle((320, 846, 420, 860), outline=WHITE, width=2)  # napkin
        l = cam(l, 1.2 + lt * 0.1, cx=360, cy=880)
        return glow_comp(img, l)
    # close-up napkin -> NVIDIA
    lt2 = lt - P['s09_cut']
    ld.polygon([(160, 900), (560, 900), (600, 1040), (120, 1040)], outline=WHITE)
    k = ease(lt2 / 0.6)
    chip(ld, 360, 700, int(220 * (0.6 + 0.4 * k)), GREEN, w=6)
    if lt2 > 0.5:
        f = font(FONT, 96)
        b = ld.textbbox((0, 0), "NVIDIA", font=f)
        ld.text(((W - (b[2] - b[0])) / 2 - b[0], 880 - b[1] - 40), "NVIDIA", font=f, fill=GREEN)
    img = glow_comp(img, l, 20)
    if 0.5 <= lt2 < 0.66:
        img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (210, 255, 220, 120)))
    return img

def s10(lt):  # flop / bankrupt / bet everything
    img = BG.copy()
    l, ld = new_layer()
    if lt < P['s10_a']:
        c = lt - (P['s10_crack'] - 0.7)
        crack = 0 if c < 0.7 else min(1, (c - 0.7) / 0.25)
        dim = 1.0 if c < 1.0 else max(0.25, 1 - (c - 1.0) * 1.5)
        col = tuple(int(cc * dim) for cc in (GREEN if c < 1.0 else WHITE))
        sh = shake(lt, 14) if 0.95 < c < 1.15 else 0
        chip(ld, W // 2 + sh, 700, 300, col, crack)
        return glow_comp(img, l, 20 if c < 1.0 else 8)
    if lt < P['s10_b']:
        t2 = lt - P['s10_a']
        day = 30 if t2 < 0.25 else max(1, 30 - int((t2 - 0.25) * 16))
        cx, cy = W // 2, 720
        sh = shake(lt, 4) if t2 > 0.25 else 0
        ld.rounded_rectangle((cx - 190 + sh, cy - 220, cx + 190 + sh, cy + 220), radius=18, outline=WHITE, width=6)
        ld.line((cx - 190 + sh, cy - 120, cx + 190 + sh, cy - 120), fill=WHITE, width=6)
        for rx in (-100, 100):
            ld.line((cx + rx + sh, cy - 250, cx + rx + sh, cy - 190), fill=WHITE, width=8)
        f = font(MONO, 230)
        txt = str(day)
        b = ld.textbbox((0, 0), txt, font=f)
        ld.text((cx - (b[2] - b[0]) / 2 - b[0] + sh, cy + 50 - (b[3] - b[1]) / 2 - b[1]), txt, font=f,
                fill=RED if day <= 10 else GREEN)
        return glow_comp(img, l, 14)
    t3 = lt - P['s10_b']
    img = beam(img, W // 2)
    ground_line(ld)
    stick(ld, W // 2, GROUND, 1.15, arms=(0.12, -0.12), legs=(0.18, -0.18), down=min(1, t3 * 2))
    l = cam(l, 1 + t3 * 0.06, cy=850)
    return glow_comp(img, l)

def s11(lt):  # last chip -> gamers -> AI
    img = BG.copy()
    l, ld = new_layer()
    if lt < P['s11_a']:
        dd = lt - P['s11_drop']
        drop = ease(dd / 0.25)
        y = 520 + 200 * drop
        sh = shake(lt, 10) if 0.25 < dd < 0.45 else 0
        ld.line((140, 900, 580, 900), fill=WHITE, width=5)
        chip(ld, W // 2 + sh, int(y), 220, GREEN)
        if dd > 0.45:  # rays
            k = ease((dd - 0.45) / 0.5)
            for i in range(14):
                a = i / 14 * 2 * math.pi
                r1, r2 = 170, 170 + 260 * k
                ld.line((W / 2 + r1 * math.cos(a), 720 + r1 * math.sin(a), W / 2 + r2 * math.cos(a), 720 + r2 * math.sin(a)),
                        fill=GREEN, width=4)
        img = glow_comp(img, l, 22)
        if 0.25 <= dd < 0.4:
            img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (210, 255, 220, 110)))
        return img
    if lt < P['s11_b']:  # controller
        t2 = lt - P['s11_a']
        z = 0.9 + 0.15 * ease(t2 / 0.4)
        cx, cy = W / 2, 720
        def PT(x, y): return (cx + x * z, cy + y * z)
        ld.rounded_rectangle((*PT(-230, -110), *PT(230, 110)), radius=int(90 * z), outline=GREEN, width=7)
        ld.line((*PT(-150, 0), *PT(-70, 0)), fill=GREEN, width=12); ld.line((*PT(-110, -40), *PT(-110, 40)), fill=GREEN, width=12)
        for bx, by in ((110, -35), (160, 0), (110, 35), (60, 0)):
            x0, y0 = PT(bx - 16, by - 16); x1, y1 = PT(bx + 16, by + 16)
            ld.ellipse((x0, y0, x1, y1), outline=GREEN, width=5)
        return glow_comp(img, l, 18)
    # neural network
    t3 = lt - P['s11_b']
    rnd = random.Random(42)
    nodes = [(rnd.randint(60, W - 60), rnd.randint(420, 1100)) for _ in range(34)]
    shown = min(len(nodes), int(min(1, t3 / 0.9) * len(nodes)) + 1)
    for i in range(shown):
        for j in range(i):
            dx = nodes[i][0] - nodes[j][0]; dy = nodes[i][1] - nodes[j][1]
            if dx * dx + dy * dy < 200 ** 2:
                ld.line((*nodes[i], *nodes[j]), fill=(70, 200, 100), width=2)
    for i in range(shown):
        x, y = nodes[i]
        ld.ellipse((x - 9, y - 9, x + 9, y + 9), fill=GREEN)
    l = cam(l, 1 + t3 * 0.08)
    return glow_comp(img, l, 16)

def s12(lt):  # empty booth + plaque
    img = BG.copy()
    img = beam(img, W / 2, 34, 40, 260, 900)
    l, ld = new_layer()
    ground_line(ld)
    ld.rounded_rectangle((60, 640, 140, GROUND), radius=20, outline=WHITE, width=5)
    ld.rounded_rectangle((580, 640, 660, GROUND), radius=20, outline=WHITE, width=5)
    ld.rectangle((150, 860, 570, 884), outline=WHITE, width=5)
    ld.line((360, 884, 360, GROUND), fill=WHITE, width=5)
    # plaque on wall
    pk = 0.5 + 0.5 * math.sin(lt * 6)
    ld.rounded_rectangle((280, 520, 440, 620), radius=10, outline=GREEN, width=5)
    for i in range(3):
        ld.line((305, 548 + i * 22, 415, 548 + i * 22), fill=(70, int(160 + 60 * pk), 100), width=4)
    l = cam(l, 1 + lt * 0.12, cx=360, cy=640)
    return glow_comp(img, l)

def s13(lt):  # reveal: leather jacket + chip skyscraper
    img = BG.copy()
    l, ld = new_layer()
    rise = ease(lt / 0.8)
    top = int(1010 - 640 * rise)
    bx0, bx1 = 330, 660
    ld.rectangle((bx0, top, bx1, GROUND), outline=WHITE, width=5)
    ld.line((bx0 + 165, top, bx0 + 165, top - 70), fill=WHITE, width=4)
    rnd = random.Random(5)
    rows = max(0, (GROUND - top - 30) // 50)
    for r in range(rows):
        for c in range(5):
            x = bx0 + 22 + c * 62
            y = GROUND - 60 - r * 50
            on = rnd.random() < min(1, lt / 2.0)
            chip(ld, x + 20, y + 18, 26, GREEN if on else (70, 70, 70), w=2)
    ground_line(ld)
    stick(ld, 190, GROUND, 1.25, jacket=True, arms=(0.25, -0.25), legs=(0.22, -0.22), look=0.0)
    z = 1.18 - 0.18 * ease(lt / 1.2)
    l = cam(l, z, cx=360, cy=760)
    return glow_comp(img, l)

def s14(lt):  # end card
    img = BG.copy()
    l, ld = new_layer()
    stick(ld, W / 2, 860, 1.2, jacket=True, arms=(0.25, -1.9 + 0.3 * math.sin(lt * 10)))
    f = font(FONT, 58)
    for i, (txt, c) in enumerate((("FOLLOW FOR", WHITE), ("MORE STORIES", GREEN))):
        b = ld.textbbox((0, 0), txt, font=f)
        ld.text(((W - (b[2] - b[0])) / 2 - b[0], 960 + i * 80 - b[1]), txt, font=f, fill=c)
    img = glow_comp(img, l)
    if lt < 0.12:
        img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (255, 255, 255, 110)))
    return img

SCENES = [
    ("s01", 2.4, s01, [(0, [Wt("AT"), G("9"), Wt("YEARS OLD")]), (0.8, [Wt("HE WAS SENT")]), (1.5, [Wt("TO"), G("AMERICA")])]),
    ("s02", 2.0, s02, [(0, [Wt("AND ENDED UP")]), (0.7, [Wt("CLEANING")]), (1.2, [G("TOILETS")], True)]),
    ("s03", 2.0, s03, []),
    ("s04", 3.0, s04, [(0, [Wt("HIS UNCLE THOUGHT")]), (0.7, [Wt("IT WAS A"), G("PREP SCHOOL")]), (1.4, [Wt("IT WASN'T")])]),
    ("s05", 2.4, s05, [(0, [Wt("HIS"), G("ROOMMATE")]), (0.8, [Wt("WAS 17")]), (1.4, [Wt("WITH"), R("KNIFE SCARS")])]),
    ("s06", 2.2, s06, [(0, [Wt("HIS JOB")]), (0.5, [Wt("EVERY SINGLE DAY")]), (1.2, [G("BATHROOMS")], True)]),
    ("s07", 2.6, s07, [(0, [Wt("HE"), G("NEVER"), Wt("COMPLAINED")]), (1.0, [Wt("HE TAUGHT HIM")]), (1.7, [Wt("TO"), G("READ")], True)]),
    ("s08", 2.8, s08, [(0, [Wt("AT 15")]), (0.6, [Wt("HE WASHED"), G("DISHES")]), (1.6, [Wt("AT"), G("DENNY'S")])]),
    ("s09", 3.6, s09, [(0, [Wt("YEARS LATER")]), (0.8, [Wt("IN A"), G("DENNY'S"), Wt("BOOTH")]), (1.6, [Wt("HE STARTED")]),
                       (2.7, [Wt("A CHIP COMPANY")])]),
    ("s10", 5.6, s10, [(0, [Wt("THEIR FIRST CHIP")]), (0.8, [R("FLOPPED")], True), (1.8, [G("30"), Wt("DAYS")]),
                       (2.4, [Wt("FROM")]), (2.9, [R("BANKRUPT")], True), (3.8, [Wt("HE BET")]), (4.4, [G("EVERYTHING")], True)]),
    ("s11", 4.0, s11, [(0, [Wt("ON ONE LAST CHIP")]), (0.6, [G("IT WORKED")], True), (1.6, [Wt("FIRST"), G("GAMERS")]),
                       (2.8, [Wt("THEN...")]), (3.2, [G("AI")], True)]),
    ("s12", 2.8, s12, [(0, [Wt("THAT"), G("DENNY'S"), Wt("BOOTH?")]), (1.2, [Wt("IT HAS A")]), (1.7, [G("PLAQUE"), Wt("NOW")])]),
    ("s13", 4.0, s13, [(0, [Wt("THE KID WHO")]), (0.6, [Wt("CLEANED"), G("TOILETS")]), (1.6, [Wt("BUILT A")]),
                       (2.2, [G("TRILLION-DOLLAR")], True), (3.2, [G("COMPANY")], True)]),
    ("s14", 1.6, s14, []),
]

def frame(scene, lt):
    name, dur, fn, caps = scene
    img = fn(lt)
    img = run_caps(img, caps, lt)
    return img.convert("RGB")

def render(idx):
    scene = SCENES[idx]
    name, dur = scene[0], scene[1]
    tmp = f"out/tmp_{name}.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp],
                         stdin=subprocess.PIPE)
    for i in range(int(round(dur * FPS))):
        p.stdin.write(frame(scene, i / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, f"out/{name}.mp4")
    return name

if __name__ == "__main__":
    os.makedirs("out", exist_ok=True)
    mode = sys.argv[1]
    if mode == "preview":
        os.makedirs("prev", exist_ok=True)
        tiles = []
        for sc in SCENES:
            for frac in (0.3, 0.85):
                im = frame(sc, sc[1] * frac)
                tiles.append(im.resize((240, 427)))
        cols = 7
        rows = (len(tiles) + cols - 1) // cols
        sheet = Image.new("RGB", (240 * cols, 427 * rows))
        for i, t in enumerate(tiles):
            sheet.paste(t, ((i % cols) * 240, (i // cols) * 427))
        sheet.save("prev/sheet.png")
    elif mode == "full":
        from multiprocessing import Pool
        with Pool(os.cpu_count()) as pool:
            for n in pool.imap_unordered(render, range(len(SCENES))):
                print("done", n, flush=True)
        with open("out/list.txt", "w") as f:
            for sc in SCENES:
                f.write(f"file '{sc[0]}.mp4'\n")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "out/list.txt", "-c", "copy",
                        "jensen_huang_short.mp4"], check=True)
