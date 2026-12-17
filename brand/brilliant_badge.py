# Our own "!!" brilliant-move badge (teal, cream ring, dark outline, glow + burst lines). Not chess.com's icon.
# python3 brand/brilliant_badge.py out.png [size]   -> RGBA PNG; the overlay pops it in with overshoot.
import sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
def badge(S=360):
    F = __file__.rsplit('/', 1)[0] + '/fonts/InterDisplay-Black.otf'
    W = int(S * 1.6); im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); c = W / 2
    glow = Image.new('RGBA', (W, W), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    g.rounded_rectangle((c - S * .56, c - S * .56, c + S * .56, c + S * .56), radius=S * .3, fill=(60, 255, 220, 170))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(S * .09)))
    d = ImageDraw.Draw(im)
    for i in range(12):                                   # burst lines
        a = i * math.pi / 6 + math.pi / 12; r0, r1 = S * .62, S * (.76 if i % 2 else .7)
        d.line([(c + math.cos(a) * r0, c + math.sin(a) * r0), (c + math.cos(a) * r1, c + math.sin(a) * r1)], fill=(255, 240, 200, 255), width=max(4, S // 40))
    h = S / 2
    d.rounded_rectangle((c - h, c - h, c + h, c + h), radius=S * .27, fill=(20, 14, 10, 255))
    d.rounded_rectangle((c - h * .9, c - h * .9, c + h * .9, c + h * .9), radius=S * .23, fill=(28, 205, 175, 255), outline=(255, 248, 230, 255), width=max(6, S // 24))
    f = ImageFont.truetype(F, int(S * .56))
    d.text((c, c - S * .02), '!!', font=f, fill=(255, 255, 255, 255), anchor='mm', stroke_width=max(6, S // 30), stroke_fill=(12, 70, 60, 255))
    return im
if __name__ == '__main__':
    badge(int(sys.argv[2]) if len(sys.argv) > 2 else 360).save(sys.argv[1] if len(sys.argv) > 1 else 'brilliant.png')
