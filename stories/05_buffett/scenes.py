"""#05 Warren Buffett - the spite mill. Character-led AI video plates (Gemini/Veo clips, stylized 3D feature-film look),
cut to the voice. Each scene plays a window of one clip; captions live at y ~120-300 (top) so faces stay clear.
Canvas 720x1280."""
import math, os, glob, skia
from collections import OrderedDict
from lib import *

HERE = os.path.dirname(os.path.abspath(__file__))
PLATES = os.path.join(HERE, 'plates_hq')
GOLD = (255, 196, 64)
_IMG = OrderedDict()

def _img(p):
    im = _IMG.get(p)
    if im is None:
        im = skia.Image.MakeFromEncoded(skia.Data.MakeFromFileName(p)); _IMG[p] = im
        if len(_IMG) > 90: _IMG.popitem(last=False)
    else: _IMG.move_to_end(p)
    return im

def clip(cv, name, sec, zoom=1.0, pivot=(360, 640), dark=0.0):
    """draw clip `name` at clip-time `sec` (30 fps frames, blended between neighbours for any speed)"""
    n = len(glob.glob(os.path.join(PLATES, name, 'f_*.jpg'))) if name not in _N else _N[name]
    _N[name] = n
    fi = min(max(sec * 30.0 + 1, 1), n); j = int(fi); k = min(j + 1, n); w = fi - j
    rect = skia.Rect.MakeLTRB(0, 0, W, H); smp = skia.SamplingOptions(skia.FilterMode.kLinear)
    cv.save(); cv.translate(*pivot); cv.scale(zoom, zoom); cv.translate(-pivot[0], -pivot[1])
    cv.drawImageRect(_img(os.path.join(PLATES, name, 'f_%04d.jpg' % j)), rect, smp)
    if w > 0.02 and k != j:
        pp = skia.Paint(); pp.setAlphaf(w); cv.drawImageRect(_img(os.path.join(PLATES, name, 'f_%04d.jpg' % k)), rect, smp, pp)
    cv.restore()
    if dark: cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), paint((0, 0, 0), 255 * dark))
_N = {}

def top_shade(cv, a=110):
    """soft dark gradient behind the top caption zone so white captions read on bright skies"""
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, 420), skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [(0, 0), (0, 420)], [col((0, 0, 0), a), col((0, 0, 0), 0)])))

def seg(name, t0, speed=1.0, z0=1.0, z1=1.06, pivot=(360, 600)):
    def fn(cv, t, D, E):
        k = t / max(D, 1e-3)
        clip(cv, name, t0 + t * speed, lerp(z0, z1, k), pivot)
        top_shade(cv)
    return fn

hook    = seg('c04', 7.4, 1.0, 1.10, 1.02, (360, 560))     # frame 0: furious face + crumpled letter
street  = seg('c01', 0.0, 1.0, 1.0, 1.05)                  # walking to the mill
looms   = seg('c02', 2.6, 1.0, 1.0, 1.04)                  # the failing weaving hall
ask     = seg('c03', 0.3, 1.0, 1.0, 1.02)                  # "What price will you sell at?"
price   = seg('c03', 2.5, 1.0, 1.02, 1.04)     # "Eleven fifty." (finger up)
deal    = seg('c03', 4.7, 1.0, 1.04, 1.06)                  # handshake
letter  = seg('c04', 0.0, 1.15, 1.0, 1.05)                 # envelope -> reading -> disbelief
furious = seg('c04', 5.9, 1.0, 1.06, 1.14, (360, 520))     # brows slam down
buys    = seg('c05', 1.3, 1.1, 1.0, 1.04, (360, 560))     # owner leaves, he takes the chair
dying   = seg('c06', 1.5, 1.15, 1.0, 1.06, (360, 520))      # looms stop, gold light fades to blue

empire  = seg('c07', 1.0, 1.0, 1.04, 1.0)                # the mill lights up gold at night

honest  = seg('c07', 3.78, 1.0, 1.0, 1.05, (360, 500))     # the whole mill glows gold

def name(cv, t, D, E):                                      # reveal: the same man today
    clip(cv, 'c08', t, lerp(1.0, 1.04, ease(t / max(D, 1e-3))), (360, 520))
    top_shade(cv, 140)

def closing(cv, t, D, E):                                   # looks out the window, then the wink
    clip(cv, 'c08', max(3.3, 6.55 - D) + t, lerp(1.04, 1.12, ease(t / max(D, 1e-3))), (360, 480))
    top_shade(cv)

def ask(cv, t, D, E):                                       # one continuous office take: ask -> price -> handshake
    t0 = max(0.0, 6.7 - D)
    clip(cv, 'c03', t0 + t, lerp(1.0, 1.06, t / max(D, 1e-3)))
    top_shade(cv)

SCENES = dict(hook=hook, street=street, looms=looms, ask=ask, price=price, deal=deal, letter=letter, furious=furious,
              buys=buys, dying=dying, empire=empire, honest=honest, name=name, closing=closing)
