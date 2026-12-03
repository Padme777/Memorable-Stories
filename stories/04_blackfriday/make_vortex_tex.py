"""Textures for the 3D vortex shot (rendered from the 2D art so the 3D world matches the print look).
    MS_STORY=stories/04_blackfriday python3 stories/04_blackfriday/make_vortex_tex.py -> blender/tex/*.png"""
import os, sys
STORY = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(STORY)), "engine")); sys.path.insert(0, STORY)
os.environ.setdefault("MS_STORY", STORY)
import skia
from lib import *
import scenes as S
OUT = os.path.join(STORY, "blender", "tex"); os.makedirs(OUT, exist_ok=True)

def save(surf, name):
    surf.makeImageSnapshot().save(os.path.join(OUT, name), skia.kPNG); print("saved", name)

# banker card: screaming face + coat, transparent background, 3x detail
W_, H_ = 1500, 2100
s = skia.Surface(W_, H_); c = s.getCanvas(); c.clear(skia.ColorTRANSPARENT); c.scale(2.0, 2.0)
S.blit(c, S.sprite("coat", 700, 300, S._coat), 375, 900, 1.07)
S.blit(c, S.sprite("fin_panic_L", 600, 780, lambda cc: S.financier(cc, "panic", live=True)), 375, 470, 1.18,
       over=lambda cc: S.fin_face(cc, "panic", (0.0, 0.15), 0.0, 1.0))
save(s, "banker.png")

# TV screen: BLACK FRIDAY over a hot gradient, -70%
s = skia.Surface(1600, 900); c = s.getCanvas()
c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (1600, 900)], [col((20, 210, 250)), col((40, 60, 200)), col((230, 40, 150))])))
c.drawPath(S.P((0, 0), (520, 0), (140, 900), (0, 900)), paint((255, 255, 255), 40))
c.save(); c.scale(2.6, 2.6); S.blit(c, S.imprint_img(None, "BLACK FRIDAY", c_=S.WHITE_P), 307, 130, 0.95, -2); c.restore()
text(c, "-70%", 800, 780, 220, (255, 226, 70), glow=20, shadow=False)
save(s, "screen.png")

# sale banner
s = skia.Surface(1600, 400); c = s.getCanvas(); c.clear(col(S.RED))
text(c, "BLACK FRIDAY SALE", 800, 255, 150, S.WHITE_P, shadow=False)
save(s, "banner.png")

# ---------------------------------------------------------------- coin emboss map v2 (bold, high contrast, reads at 80 px)
import math
N = 1024; C = N / 2
s = skia.Surface(N, N); c = s.getCanvas(); c.clear(col((150, 150, 150)))
HI, LO, GROOVE = (255, 255, 255), (0, 0, 0), (20, 20, 20)
def relief(draw, off=8):
    c.save(); c.translate(off, off); draw(LO); c.restore()
    c.save(); c.translate(-off * .7, -off * .7); draw(HI); c.restore()
    draw((190, 190, 190))
for r_ in range(80, 380, 14):                              # lathe lines (visible, not noise)
    c.drawCircle(C, C, r_, paint((128, 128, 128), 255, 2.5))
c.drawCircle(C, C, 500, paint(GROOVE, 255, 18))           # dark outer groove
relief(lambda k: c.drawCircle(C, C, 462, paint(k, 255, 38)), 9)            # thick raised rim
c.drawCircle(C, C, 418, paint(GROOVE, 255, 10))           # dark inner groove
def beads(k):
    for i in range(48):
        a = 2 * math.pi * i / 48; c.drawCircle(C + 440 * math.cos(a), C + 440 * math.sin(a), 11, paint(k))
relief(beads, 4)
def star(k, cx=C, cy=C - 150, r1=95, r2=40):
    p = skia.Path()
    for i in range(10):
        r = r1 if i % 2 == 0 else r2; a = -math.pi / 2 + i * math.pi / 5
        (p.moveTo if i == 0 else p.lineTo)(cx + r * math.cos(a), cy + r * math.sin(a))
    p.close(); c.drawPath(p, paint(k))
relief(star, 8)
relief(lambda k: text(c, "1869", C, C + 110, 230, k, shadow=False), 10)
c.drawLine(C - 300, C + 175, C + 300, C + 175, paint(GROOVE, 255, 10))
s.makeImageSnapshot().save(os.path.join(OUT, "coin_face.png"), skia.kPNG); print("saved coin_face.png")
