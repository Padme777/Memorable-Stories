import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import short2 as S
import v6vis as V

OW, OH = 1080, 1920
K = 2                       # supersample
W, H = OW * K, OH * K
GREEN = (90, 255, 130); WHITE = (240, 240, 240); DARK = (6, 6, 6)
FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
def f(sz): return ImageFont.truetype(FONT, int(sz * K))
def P(v): return v * K

bg = Image.new("RGBA", (W, H), (5, 5, 5, 255))
d = ImageDraw.Draw(bg)
for x in range(0, W, P(34)):
    for y in range(0, H, P(34)):
        d.ellipse((x, y, x + K * 2, y + K * 2), fill=(38, 38, 38))

def glow(base, layer, r=22, passes=2):
    g = layer.filter(ImageFilter.GaussianBlur(r * K))
    for _ in range(passes):
        base = Image.alpha_composite(base, g)
    return Image.alpha_composite(base, layer)

# light beams
beams = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(beams)
for cx, wt, wb, a in ((300, 70, 330, 30), (790, 70, 360, 36)):
    bd.polygon([(P(cx - wt), 0), (P(cx + wt), 0), (P(cx + wb), P(1600)), (P(cx - wb), P(1600))], fill=(255, 255, 255, a))
bg = Image.alpha_composite(bg, beams.filter(ImageFilter.GaussianBlur(P(40))))

# ---------- illustration ----------
art = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ad = ImageDraw.Draw(art)
GROUND = 1500
ad.line((P(40), P(GROUND + 3), P(OW - 40), P(GROUND + 3)), fill=(110, 110, 110), width=P(4))
# left: a proper toilet (side view, facing right) next to the kid
def toilet(ad, x, g, sc=1.0, col=WHITE):
    q = lambda v: P(v * sc)
    X = lambda v: P(x) + q(v)
    Y = lambda v: P(g) - q(v)
    lw = P(5)
    # tank with lid and flush lever
    ad.rounded_rectangle((X(-70), Y(330), X(-10), Y(170)), radius=q(10), outline=col, width=lw)
    ad.rounded_rectangle((X(-78), Y(345), X(-2), Y(328)), radius=q(6), outline=col, width=lw)
    ad.line((X(-20), Y(300), X(8), Y(306)), fill=col, width=lw)
    # raised lid leaning on the tank
    ad.rounded_rectangle((X(-14), Y(320), X(6), Y(178)), radius=q(8), outline=col, width=lw)
    # seat (thin ellipse) and bowl
    ad.ellipse((X(-14), Y(186), X(130), Y(160)), outline=col, width=lw)
    ad.line((X(-12), Y(170), X(-12), Y(150)), fill=col, width=lw)
    bowl = [(-12, 150), (130, 168), (124, 130), (108, 105), (82, 88), (56, 82)]
    ad.line([(X(a), Y(b)) for a, b in bowl], fill=col, width=lw, joint="curve")
    ad.line((X(-12), Y(150), X(-12), Y(110)), fill=col, width=lw)
    ad.line((X(-12), Y(110), X(14), Y(90)), fill=col, width=lw)
    # pedestal down to the base
    ad.line((X(14), Y(90), X(18), Y(0)), fill=col, width=lw)
    ad.line((X(56), Y(82), X(66), Y(0)), fill=col, width=lw)
    ad.rounded_rectangle((X(4), Y(10), X(80), Y(-2)), radius=q(5), outline=col, width=lw)
    # water line + shine
    ad.arc((X(20), Y(176), X(118), Y(160)), 200, 340, fill=(130, 180, 210), width=P(3))
    ad.line((X(96), Y(140), X(104), Y(122)), fill=(170, 170, 170), width=P(3))

toilet(ad, 110, GROUND, 1.0)
hands = V.stick(ad, P(300), P(GROUND), 1.55 * K, arms=(0.75, 0.95), down=0.5, look=0.6)
hx, hy = hands[0]
mx = P(420)
ad.line((hx, hy - P(70), mx, P(GROUND - 20)), fill=WHITE, width=P(7))
for i in range(-4, 5):
    ad.line((mx, P(GROUND - 20), mx + P(i * 11), P(GROUND + 2)), fill=WHITE, width=P(4))
# arrow
x0, y0, x1, y1 = 470, 1250, 620, 1158
L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L
bx, by = x1 - 48 * ux, y1 - 48 * uy
ad.line((P(x0), P(y0), P(bx), P(by)), fill=GREEN, width=P(11))
ad.polygon([(P(x1), P(y1)), (P(bx - 26 * uy), P(by + 26 * ux)), (P(bx + 26 * uy), P(by - 26 * ux))], fill=GREEN)
# right: giant glowing chip with a crown
cx, cy, cs = 800, 1220, 300
S.chip(ad, P(cx), P(cy), P(cs), GREEN, w=P(9))
cr = [(cx - 115, 1030), (cx - 115, 930), (cx - 60, 985), (cx, 900), (cx + 60, 985), (cx + 115, 930), (cx + 115, 1030)]
ad.polygon([(P(x), P(y)) for x, y in cr], fill=GREEN)
for x in (cx - 115, cx, cx + 115):
    yy = 930 if x != cx else 900
    ad.ellipse((P(x - 13), P(yy - 26), P(x + 13), P(yy)), fill=GREEN)
# sparkles
rnd = random.Random(3)
for i in range(16):
    x, y = rnd.randint(560, 1040), rnd.randint(820, 1450)
    z = rnd.randint(5, 13)
    ad.line((P(x - z), P(y), P(x + z), P(y)), fill=WHITE, width=P(3)); ad.line((P(x), P(y - z), P(x), P(y + z)), fill=WHITE, width=P(3))
bg = glow(bg, art, 16)

# ---------- headline ----------
tl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(tl)
def center(txt, y, font, fill, shadow=True):
    b = td.textbbox((0, 0), txt, font=font)
    x = (W - (b[2] - b[0])) / 2 - b[0]
    if shadow: td.text((x + P(5), y + P(7)), txt, font=font, fill=(0, 0, 0, 255))
    td.text((x, y - b[1] * 0), txt, font=font, fill=fill)
    return b
center("HE CLEANED", P(170), f(132), WHITE)
center("TOILETS.", P(330), f(150), (255, 80, 80))
# highlighted box line
txt = "NOW HE RUNS AI"
fb = f(88)
b = td.textbbox((0, 0), txt, font=fb)
tw, th = b[2] - b[0], b[3] - b[1]
bx0, by0 = (W - tw) / 2 - P(40), P(560)
td.rounded_rectangle((bx0, by0, bx0 + tw + P(80), by0 + th + P(70)), radius=P(22), fill=GREEN + (255,))
td.text(((W - tw) / 2 - b[0], by0 + P(35) - b[1]), txt, font=fb, fill=DARK)
bg = glow(bg, tl, 10, 1)
# bottom line
bl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd2 = ImageDraw.Draw(bl)
fs = f(64)
for i, (t, c) in enumerate((("THE JENSEN HUANG", WHITE), ("STORY", GREEN))):
    bb = bd2.textbbox((0, 0), t, font=fs)
    x = (W - (bb[2] - bb[0])) / 2 - bb[0]
    bd2.text((x + P(4), P(1610 + i * 86) + P(5)), t, font=fs, fill=(0, 0, 0, 255))
    bd2.text((x, P(1610 + i * 86)), t, font=fs, fill=c)
bg = glow(bg, bl, 8, 1)

out = bg.convert("RGB").resize((OW, OH), Image.LANCZOS)
out.save("jensen_huang_thumbnail.png")
print("ok")
