import math, random
from PIL import Image, ImageDraw, ImageFilter
import short2 as S

def make_bg():
    W, H = S.W, S.H
    bg = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(bg)
    for y in range(H):
        t = y / H
        # deep purple-navy at the top, slightly warmer toward the bottom (like the logo's sky)
        d.line((0, y, W, y), fill=(int(12 + 10 * t), int(9 + 4 * t), int(34 - 6 * t), 255))
    r = random.Random(17)
    for _ in range(90):
        x, y = r.uniform(0, W), r.uniform(0, H * 0.62)
        b = r.randint(70, 150); z = r.choice([0.8, 0.8, 1.1, 1.5])
        d.ellipse((x - z, y - z, x + z, y + z), fill=(b, b, min(255, b + 25), 255))
    # faint dot grid kept, very subtle, so the blueprint feel survives
    for x in range(0, W, 24):
        for y in range(0, H, 24):
            px = bg.getpixel((x, y))
            d.point((x, y), fill=(min(255, px[0] + 14), min(255, px[1] + 12), min(255, px[2] + 18), 255))
    # warm campfire glow rising from the bottom
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
    gd.ellipse((-160, H - 260, W + 160, H + 260), fill=(255, 120, 40, 34))
    return Image.alpha_composite(bg, gl.filter(ImageFilter.GaussianBlur(90)))

def warm_beam(img, x, alpha=26, wtop=60, wbot=240, bottom=S.GROUND):
    b = Image.new("RGBA", (S.W, S.H), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
    bd.polygon([(x - wtop, 0), (x + wtop, 0), (x + wbot, bottom), (x - wbot, bottom)], fill=(255, 196, 140, int(alpha * 1.1)))
    return Image.alpha_composite(img, b.filter(ImageFilter.GaussianBlur(30)))

def apply(modules):
    nb = make_bg()
    for m in modules:
        if hasattr(m, "BG"): m.BG = nb
        if hasattr(m, "beam"): m.beam = warm_beam
    S.BG = nb; S.beam = warm_beam
