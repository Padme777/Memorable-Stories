"""Textures for the Black Friday electronics store at the end of the vortex shot (v2 store).
    python3 stories/04_blackfriday/make_store_tex.py -> blender/tex/{hero,demo1..3,neon,tag,box,strip,poster}.png
Invented brand only (VISTRA); no real logos."""
import os, sys, math
STORY = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(STORY)), "engine")); sys.path.insert(0, STORY)
os.environ.setdefault("MS_STORY", STORY)
import skia
from lib import *
OUT = os.path.join(STORY, "blender", "tex"); os.makedirs(OUT, exist_ok=True)
def save(s, n): s.makeImageSnapshot().save(os.path.join(OUT, n), skia.kPNG); print("saved", n)
def grad(c, pts, cols, w, h):
    c.drawRect(skia.Rect(0, 0, w, h), skia.Paint(Shader=skia.GradientShader.MakeLinear(pts, [col(x) for x in cols])))
def poly(c, pts, color, a=255, blur=0):
    p = skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]; p.close(); c.drawPath(p, paint(color, a, blur=blur) if blur else paint(color, a))
def ridge(w, h, base, amp, seed, n=40):
    import random; r = random.Random(seed); pts = [(0, h)]
    ys = [base + amp * (0.5 * math.sin(i * .35 + seed) + 0.3 * math.sin(i * .9 + seed * 2) + 0.2 * r.uniform(-1, 1)) for i in range(n + 1)]
    pts += [(w * i / n, ys[i]) for i in range(n + 1)] + [(w, h)]; return pts

W, H = 1600, 900
# hero TV: vivid sunset demo picture + a "BLACK FRIDAY -70%" corner ribbon
s = skia.Surface(W, H); c = s.getCanvas()
grad(c, [(0, 0), (0, H)], [(40, 20, 90), (200, 50, 120), (255, 140, 60), (255, 210, 120)], W, H)
c.drawCircle(1050, 560, 170, paint((255, 235, 170), 255)); c.drawCircle(1050, 560, 260, paint((255, 200, 120), 90, blur=60))
for k, (base, amp, cc) in enumerate(((560, 70, (150, 50, 120)), (650, 60, (100, 30, 100)), (740, 50, (55, 18, 70)), (830, 30, (25, 8, 40)))):
    poly(c, ridge(W, H, base, amp, k + 3), cc)
for i in range(7): c.drawRect(skia.Rect(980 - i * 12, 640 + i * 26, 1120 + i * 12, 646 + i * 26), paint((255, 220, 150), 120 - i * 14))
c.save(); c.translate(0, 0); c.rotate(-45)
c.drawRect(skia.Rect(-420, 250, 420, 420), paint((230, 20, 40), 255))
text(c, "BLACK FRIDAY", 0, 322, 66, (255, 255, 255), shadow=False); text(c, "-70%", 0, 398, 70, (255, 226, 70), shadow=False)
c.restore()

poly(c, [(0, 0), (420, 0), (120, H), (0, H)], (255, 255, 255), 22)              # glass sheen
save(s, "hero.png")

# demo screens for the small TVs (generic, colourful, readable when small)
def demo(name, sky, sun, layers, extra=None):
    s = skia.Surface(W, H); c = s.getCanvas(); grad(c, [(0, 0), (0, H)], sky, W, H)
    if sun: c.drawCircle(*sun, paint((255, 250, 220), 255))
    for k, (base, amp, cc) in enumerate(layers): poly(c, ridge(W, H, base, amp, k * 7 + len(name)), cc)
    if extra: extra(c)
    poly(c, [(0, 0), (420, 0), (120, H), (0, H)], (255, 255, 255), 22)
    save(s, name)
demo("demo1.png", [(10, 60, 140), (40, 170, 230), (150, 230, 250)], (400, 250, 90),
     [(600, 40, (20, 120, 200)), (700, 30, (10, 80, 160)), (800, 20, (5, 40, 100))])
def city(c):
    import random; r = random.Random(4)
    for i in range(22):
        x = i * 75; h_ = r.randint(200, 560); c.drawRect(skia.Rect(x, H - h_, x + 68, H), paint((20, 10, 40), 255))
        for wy in range(H - h_ + 20, H - 20, 40):
            for wx in (x + 12, x + 40):
                if r.random() < .55: c.drawRect(skia.Rect(wx, wy, wx + 14, wy + 18), paint(r.choice([(255, 80, 200), (60, 220, 255), (255, 220, 90)]), 230))
demo("demo2.png", [(20, 0, 50), (120, 20, 140), (255, 60, 150)], None, [], city)
demo("demo3.png", [(90, 190, 255), (180, 230, 255), (240, 250, 255)], (1200, 200, 80),
     [(560, 60, (90, 200, 90)), (660, 50, (50, 160, 70)), (780, 40, (25, 110, 50))])

# neon sign: BLACK FRIDAY, red tube with glow, transparent background
s = skia.Surface(2400, 600); c = s.getCanvas(); c.clear(skia.ColorTRANSPARENT)
f = skia.Font(FONT, 300); txt = "BLACK FRIDAY"; tw = f.measureText(txt); x0 = 1200 - tw / 2; y0 = 410
def tube(width, color, a, blur=0):
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=width, Color=col(color, a), StrokeJoin=skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    c.drawString(txt, x0, y0, f, p)
tube(60, (255, 20, 40), 120, 40); tube(26, (255, 40, 60), 230, 10); tube(12, (255, 120, 130), 255); tube(4, (255, 235, 235), 255)
save(s, "neon.png")

# price tag: red card with hole, -70%, struck old price, new price
s = skia.Surface(600, 820); c = s.getCanvas(); c.clear(skia.ColorTRANSPARENT)
rr = skia.RRect.MakeRectXY(skia.Rect(40, 40, 560, 780), 50, 50); c.drawRRect(rr, paint((215, 18, 36), 255))
c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(64, 64, 536, 756), 36, 36), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=8, Color=col((255, 255, 255), 200)))
c.drawCircle(300, 130, 34, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kClear))
c.drawCircle(300, 130, 34, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=8, Color=col((240, 200, 60))))
text(c, "-70%", 300, 395, 160, (255, 255, 255), shadow=False)
text(c, "$899", 300, 530, 96, (255, 190, 190), shadow=False)
c.drawRect(skia.Rect(185, 492, 415, 504), paint((255, 255, 255), 255))
text(c, "$269", 300, 690, 150, (255, 226, 70), shadow=False)
save(s, "tag.png")

# TV box print (invented brand)
s = skia.Surface(1000, 640); c = s.getCanvas(); grad(c, [(0, 0), (0, 640)], [(30, 32, 44), (14, 14, 20)], 1000, 640)
c.drawRect(skia.Rect(0, 520, 1000, 640), paint((230, 20, 40), 255))
c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(380, 90, 940, 420), 12, 12), paint((5, 5, 8), 255))
c.save(); c.clipRect(skia.Rect(396, 104, 924, 406)); grad(c, [(396, 104), (924, 406)], [(30, 200, 250), (120, 40, 200), (255, 60, 140)], 1000, 640); c.restore()
text(c, "VISTRA", 190, 200, 96, (255, 255, 255), shadow=False); text(c, "4K ULTRA HD", 190, 270, 46, (180, 220, 255), shadow=False)
text(c, "65\"", 190, 400, 120, (255, 226, 70), shadow=False); text(c, "DOORBUSTER DEAL", 500, 598, 60, (255, 255, 255), shadow=False)
save(s, "box.png")

# shelf edge strip
s = skia.Surface(2000, 160); c = s.getCanvas(); c.clear(col((255, 210, 30)))
for i in range(-2, 40): poly(c, [(i * 60, 0), (i * 60 + 30, 0), (i * 60 - 10, 160), (i * 60 - 40, 160)], (20, 20, 20), 255)
c.drawRect(skia.Rect(330, 20, 1670, 140), paint((255, 210, 30), 255))
text(c, "DOORBUSTER  •  TODAY ONLY", 1000, 106, 74, (20, 20, 20), shadow=False)
save(s, "strip.png")

# wall poster
s = skia.Surface(800, 1200); c = s.getCanvas(); c.clear(col((215, 18, 36)))
for i in range(-10, 30): poly(c, [(i * 80, 0), (i * 80 + 40, 0), (i * 80 - 360, 1200), (i * 80 - 400, 1200)], (190, 10, 30), 255)
text(c, "UP TO", 400, 330, 130, (255, 255, 255), shadow=False); text(c, "70%", 400, 640, 330, (255, 226, 70), shadow=False)
text(c, "OFF", 400, 860, 190, (255, 255, 255), shadow=False); text(c, "BLACK FRIDAY", 400, 1060, 92, (20, 10, 14), shadow=False)
save(s, "poster.png")
