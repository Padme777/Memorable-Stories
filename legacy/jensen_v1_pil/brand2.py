import inspect, math, random
from PIL import Image, ImageDraw, ImageFilter
import short2 as S
import v2

ORANGE = (255, 150, 50)

# --- title card: frame, circuit traces, chip and tag in campfire orange; the name keeps the story color ---
src = inspect.getsource(v2.title2)
rep = [("fill=DIMG", "fill=(150, 80, 30)"),
       ("pts[-1][0] + 7, pts[-1][1] + 7), fill=GREEN)", "pts[-1][0] + 7, pts[-1][1] + 7), fill=(255, 150, 50))"),
       ("(34, 70, 44), w=5)", "(80, 46, 22), w=5)"),
       ("(200, 255, 210, int(170 * kk))", "(255, 215, 170, int(170 * kk))"),
       ("def title2(lt):", "def title2_orange(lt):")]
for a, b in rep:
    assert a in src, a
    src = src.replace(a, b)
ns = dict(vars(v2)); exec(src, ns)
title2_orange = ns["title2_orange"]

# --- embers drifting up at big moments ---
def embers(img, t, seed=0):
    """t = seconds since the moment started; embers rise and fade over ~1.6s"""
    if t < 0 or t > 1.8:
        return img
    l = Image.new("RGBA", (S.W, S.H), (0, 0, 0, 0)); d = ImageDraw.Draw(l)
    r = random.Random(seed)
    for i in range(22):
        x0 = r.uniform(40, S.W - 40); y0 = r.uniform(S.H * 0.65, S.H + 40)
        sp = r.uniform(260, 520); delay = r.uniform(0, 0.5); sway = r.uniform(10, 26); ph = r.uniform(0, 6.28)
        tt = t - delay
        if tt < 0: continue
        life = tt / 1.3
        if life > 1: continue
        y = y0 - sp * tt; x = x0 + sway * math.sin(tt * 3 + ph)
        a = (1 - life) * min(1, tt / 0.15)
        z = 2.5 + 3.5 * (1 - life)
        col = (255, int(150 + 80 * (1 - life)), int(60 + 60 * (1 - life)))
        d.ellipse((x - z, y - z, x + z, y + z), fill=col + (int(255 * a),))
    g = l.filter(ImageFilter.GaussianBlur(5))
    return Image.alpha_composite(Image.alpha_composite(img, g), l)

def with_embers(fn, times, seed):
    def f(lt):
        img = fn(lt)
        for k, t0 in enumerate(times):
            img = embers(img, lt - t0, seed + k)
        return img
    return f
