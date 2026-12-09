# Frame 0 composite: the lit 3D still + the two hook boxes (readable by 0.5 s). python3 hook_frame0.py <still.png> <out.png>
import sys
from PIL import Image, ImageDraw, ImageFont
FP = '/home/claude/memorable-stories/brand/fonts/InterDisplay-Black.otf'
im = Image.open(sys.argv[1]).convert('RGBA').resize((1080, 1920))
def box(txt, cy, fill, ink, rot):
    F = ImageFont.truetype(FP, 64); d = ImageDraw.Draw(im); w = d.textlength(txt, font=F); W, H = int(w + 64), 104
    b = Image.new('RGBA', (W + 24, H + 24), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
    bd.rectangle([14, 14, W + 14, H + 14], fill=(28, 19, 13, 255))                 # hard drop shadow
    bd.rectangle([4, 4, W + 4, H + 4], fill=fill, outline=(28, 19, 13), width=6); bd.text((36, 18), txt, font=F, fill=ink)
    b = b.rotate(rot, expand=True, resample=Image.BICUBIC); im.alpha_composite(b, (int(540 - b.width / 2), int(cy - b.height / 2)))
box('ROMANIA TAXED A WITCH', 250, (246, 234, 208, 255), (28, 19, 13), 2)
box('SHE CURSED THEM BACK', 400, (226, 48, 47, 255), (255, 255, 255), -2)
im.convert('RGB').save(sys.argv[2]); print('wrote', sys.argv[2])
