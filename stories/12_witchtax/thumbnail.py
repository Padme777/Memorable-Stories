# #12 cover/thumbnail (1080x1920): shot 1 frame at 1.5 s pushed in 1.12x on the witch + meter at ABSURD! (on fire)
# + the two hook boxes under her chin (face stays clear). Check it at phone-grid size before using.
#   python3 thumbnail.py <clips_dir> <out.jpg>      (meter frames from meter_seq30.py in /tmp/mseq30)
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animatic as A
CLIPS = sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/uploads/renders/12'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/Completely Absurd 12 thumbnail.jpg'
W, H = 1080, 1920
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '1.5', '-i', f'{CLIPS}/shot01.mp4', '-frames:v', '1', '-vf', f'scale={W}:{H}', '/tmp/th_base.png'], check=True)
base = Image.open('/tmp/th_base.png').convert('RGBA')
z = 1.12; bw, bh = int(W * z), int(H * z); base = base.resize((bw, bh), Image.LANCZOS).crop(((bw - W) // 2, (bh - H) // 2 - 40, (bw - W) // 2 + W, (bh - H) // 2 - 40 + H))
m = Image.open('/tmp/mseq30/01680.png').convert('RGBA')        # meter peak frame (ABSURD!, flames)
m = m.resize((int(m.width * 1.35), int(m.height * 1.35)), Image.LANCZOS); base.alpha_composite(m, (0, 0))
for txt, cy, fill, ink, rot in (('ROMANIA TAXED A WITCH', 1240, (246, 234, 208, 255), (28, 19, 13), 2), ('SHE CURSED THEM', 1420, (226, 48, 47, 255), (255, 255, 255), -2)):
    F = ImageFont.truetype(A.FP, 78); w = ImageDraw.Draw(base).textlength(txt, font=F); Wb, Hb = int(w + 70), 124
    b = Image.new('RGBA', (Wb + 26, Hb + 26), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
    bd.rectangle([16, 16, Wb + 16, Hb + 16], fill=(28, 19, 13, 255)); bd.rectangle([4, 4, Wb + 4, Hb + 4], fill=fill, outline=(28, 19, 13), width=7)
    bd.text((39, 20), txt, font=F, fill=ink)
    b = b.rotate(rot, expand=True, resample=Image.BICUBIC); base.alpha_composite(b, (int(540 - b.width / 2), int(cy - b.height / 2)))
base.convert('RGB').save(OUT, quality=92); base.convert('RGB').resize((180, 320), Image.LANCZOS).save('/tmp/th_small.png'); print('ok', OUT)
