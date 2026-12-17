# #13 skin scenes in the board's edit look (dark, neon glow, bloom, handheld camera), timed to the VO words.
#  A) 6.6-10.1 s  "every big win turns into SKINS: ELEVEN knives, NINE pairs of gloves" -> inventory wall builds item by item
#  B) 10.1-16.9 s "he promised: win, and he buys the DRAGON LORE, plus an AK WILD LOTUS, over $20,000 for both" -> two cases light up
# Official Valve item images (Steam Market + the Ruby render). No site names/logos (YouTube gambling policy).
import math, os, subprocess, sys, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ST = os.path.dirname(HERE); REPO = os.path.abspath(os.path.join(ST, '../..'))
sys.path.insert(0, os.path.join(ST, 'board2d')); import demo2 as D
FONT = os.path.join(REPO, 'brand/fonts/InterDisplay-Black.otf'); W, H, FPS = 1080, 1920, 30
IMG = {n: Image.open(os.path.join(HERE, n + '.png')).convert('RGBA') for n in
       ['dragon_lore', 'wild_lotus', 'm9_ruby', 'butterfly_lore', 'karambit_gamma', 'butterfly_slaughter', 'gloves_pandora', 'gloves_kimono', 'gloves_snow_leopard', 'gloves_amphibious']}
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
def pop(u, dur=0.28):
    """0 before, overshoot spring after: scale factor for an item that slams in at u=0."""
    if u < 0: return 0.0
    k = min(1, u / dur); return k * (1 + 0.28 * math.exp(-u * 9) * math.sin(u * 22) / max(0.2, k))

def bg(t):
    im = Image.new('RGB', (W, H), (26, 18, 34)); d = ImageDraw.Draw(im)
    for i in range(14):                                         # faint slow-moving diagonal light bands
        x = (i * 160 + t * 40) % (W + 600) - 300
        d.polygon([(x, 0), (x + 60, 0), (x - 540, H), (x - 600, H)], fill=(32, 23, 42))
    return im.convert('RGBA')

def glow_paste(im, src, cx, cy, width, col, ang=0, glow=1.0):
    if width < 4: return
    h = int(src.height * width / src.width); s = src.resize((int(width), max(1, h)), Image.LANCZOS)
    if ang: s = s.rotate(ang, expand=True, resample=Image.BICUBIC)
    if glow > 0:
        g = Image.new('RGBA', s.size, col + (0,)); g.putalpha(s.getchannel('A').point(lambda v: int(v * 0.9 * glow)))
        g = g.resize((max(1, s.width // 4), max(1, s.height // 4))).filter(ImageFilter.GaussianBlur(7)).resize(s.size)
        for _ in range(2): im.alpha_composite(g, (int(cx - s.width / 2), int(cy - s.height / 2)))
    im.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))

def tile(im, cx, cy, w, h, col, k):
    """Our own card (not the CS2 UI): dark rounded panel, neon outline + colour bar, scaled by k."""
    if k <= 0.01: return
    w, h = w * k, h * k; L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=int(22 * k), fill=(38, 30, 50, 235), outline=col + (255,), width=max(2, int(5 * k)))
    d.rectangle((cx - w / 2 + 14 * k, cy + h / 2 - 16 * k, cx + w / 2 - 14 * k, cy + h / 2 - 9 * k), fill=col + (255,))
    gl = L.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(6)).resize((W, H))
    im.alpha_composite(gl); im.alpha_composite(L)

def stamp(im, text, cx, cy, k, col=(255, 205, 60), size=150, ang=-6):
    if k <= 0.01: return
    F = ImageFont.truetype(FONT, int(size * k)); d0 = ImageDraw.Draw(im); w = d0.textlength(text, font=F)
    L = Image.new('RGBA', (int(w + 80), int(size * k * 1.5)), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.text((40, 10), text, font=F, fill=col + (255,), stroke_width=max(4, int(16 * k)), stroke_fill=(28, 19, 13, 255))
    L = L.rotate(ang, expand=True, resample=Image.BICUBIC); im.alpha_composite(L, (int(cx - L.width / 2), int(cy - L.height / 2)))

def camera(im, t, t0, punch_times):
    """Slow push-in + handheld drift + punch-in on every hit."""
    z = 1 + 0.05 * (t - t0)
    for pt in punch_times:
        u = t - pt
        if u >= 0: z += 0.06 * math.exp(-u * 7)
    sx = 16 * math.sin(t * 1.1) + 5 * math.sin(t * 2.3); sy = 12 * math.cos(t * 0.9)
    for pt in punch_times:
        u = t - pt
        if 0 <= u < 0.5: sx += 14 * math.exp(-u * 9) * math.sin(u * 60); sy += 10 * math.exp(-u * 9) * math.cos(u * 50)
    a = np.asarray(im.convert('RGB'))[:, :, ::-1]
    M = cv2.getRotationMatrix2D((W / 2, H / 2 - 100), 0.9 * math.sin(t * 0.8), z); M[0, 2] += sx; M[1, 2] += sy
    a = cv2.warpAffine(a, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    small = cv2.resize(a, (W // 4, H // 4)); hi = cv2.threshold(small, 225, 255, cv2.THRESH_TOZERO)[1]     # bloom
    a = cv2.addWeighted(a, 1.0, cv2.resize(cv2.GaussianBlur(hi, (0, 0), 6), (W, H)), 0.5, 0)
    return Image.fromarray(a[:, :, ::-1]).convert('RGBA')

# ---------------- A: inventory wall ----------------
T_SKINS, T_ELEVEN, T_NINE = 7.42, 8.18, 9.01
KNIVES = [('butterfly_lore', (255, 200, 60)), ('karambit_gamma', (60, 230, 170)), ('butterfly_slaughter', (255, 80, 90))]
GLOVES = [('gloves_pandora', (170, 90, 255)), ('gloves_kimono', (255, 70, 80)), ('gloves_snow_leopard', (230, 220, 200)), ('gloves_amphibious', (80, 150, 255))]
def frame_A(t):
    im = bg(t)
    k = pop(t - T_SKINS, 0.3)                                   # the Ruby slams in first, spinning, big
    if k > 0:
        u = t - T_SKINS; ang = 25 * math.exp(-u * 5) * math.cos(u * 8) - 8
        glow_paste(im, IMG['m9_ruby'], 540, 700 + 6 * math.sin(t * 3), 540 * k, (255, 40, 50), ang, 1.2)
    for i, (n, col) in enumerate(KNIVES):                       # 3 knives on "eleven knives", 0.12 s apart
        kk = pop(t - (T_ELEVEN + 0.12 * i)); cx = 250 + 290 * i
        tile(im, cx, 1040, 260, 210, col, kk); glow_paste(im, IMG[n], cx, 1030, 220 * kk, col, -20, 0.6)
    for i, (n, col) in enumerate(GLOVES):                       # 4 gloves on "nine pairs of gloves"
        kk = pop(t - (T_NINE + 0.1 * i)); cx = 210 + 220 * i
        tile(im, cx, 1280, 200, 170, col, kk); glow_paste(im, IMG[n], cx, 1272, 170 * kk, col, 0, 0.5)
    stamp(im, '×11', 880, 900, pop(t - T_ELEVEN - 0.35), (255, 255, 255), 100, 8)
    stamp(im, '×9', 900, 1160, pop(t - T_NINE - 0.35), (255, 255, 255), 90, 8)
    return camera(im, t, 6.6, [T_SKINS, T_ELEVEN, T_NINE])

# ---------------- B: the promise, two cases ----------------
T_DL, T_WL, T_PRICE = 13.04, 14.43, 15.40
def silhouette(src):
    s = Image.new('RGBA', src.size, (8, 6, 12, 0)); s.putalpha(src.getchannel('A')); return s
SIL = {n: silhouette(IMG[n]) for n in ('dragon_lore', 'wild_lotus')}
def case(im, cy, name, col, t_on, t):
    k = smooth((t - t_on) / 0.25); L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L)
    c = tuple(int(40 + (v - 40) * k) for v in col)
    d.rounded_rectangle((90, cy - 190, 990, cy + 190), radius=26, fill=(30, 24, 40, 220), outline=c + (255,), width=6)
    d.rectangle((120, cy + 150, 960, cy + 165), fill=c + (255,))
    gl = L.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(8 if k > 0.5 else 3)).resize((W, H)); im.alpha_composite(gl); im.alpha_composite(L)
    if k < 1:                                                                               # locked: floating black silhouette + light sweep
        glow_paste(im, SIL[name], 540, cy - 10 + 12 * math.sin(t * 2.2 + cy), 800, (0, 0, 0), -6 + 2 * math.sin(t * 1.6 + cy), 0)
        sw = Image.new('RGBA', (W, H)); ds = ImageDraw.Draw(sw); x = -300 + ((t * 900 + cy) % 1700)
        ds.polygon([(x, cy - 190), (x + 110, cy - 190), (x - 40, cy + 190), (x - 150, cy + 190)], fill=col + (int(70 * (1 - k)),))
        m = Image.new('L', (W, H)); ImageDraw.Draw(m).rounded_rectangle((96, cy - 184, 984, cy + 184), radius=22, fill=255)
        sw.putalpha(Image.fromarray(np.minimum(np.asarray(sw.getchannel('A')), np.asarray(m)))); im.alpha_composite(sw)
    if k > 0:
        u = t - t_on; sc = 1 + 0.12 * math.exp(-u * 7)
        s = IMG[name].copy(); s.putalpha(s.getchannel('A').point(lambda v: int(v * k)))
        glow_paste(im, s, 540, cy - 10 + 6 * math.sin(t * 2.5), 800 * sc, col, -6, 1.1 * k)
def frame_B(t):
    im = bg(t)
    case(im, 720, 'dragon_lore', (255, 190, 50), T_DL, t)
    case(im, 1170, 'wild_lotus', (60, 220, 120), T_WL, t)
    stamp(im, '$20,000+', 540, 950, pop(t - T_PRICE, 0.25), (255, 205, 60), 160, -7)
    return camera(im, t, 10.1, [T_DL, T_WL, T_PRICE])

def overlay(im, t):
    for a, b, ws in CAPS:
        if a <= t < b: D.caption(im, ws); break
    mp = f'/tmp/mseq13/{int(round(t * 30)):05d}.png'
    if os.path.exists(mp): im.alpha_composite(Image.open(mp).convert('RGBA'), (0, 0))
    return im

# captions from the VO words (1-3 words, key words coloured like the rest of the video)
RED = {'NINE', 'ELEVEN'}; GOLD = {'SKINS', 'DRAGON', 'LORE', 'WILD', 'LOTUS', 'TWENTY', 'THOUSAND', 'DOLLARS', 'KNIVES', 'GLOVES'}
words = [(w.split('(')[0].upper(), a, b) for li in (1, 2) for w, a, b in json.load(open(os.path.join(ST, 'vo_words.json')))[li]]
CAPS = []; g = []
for i, (w, a, b) in enumerate(words):
    g.append((w, a, b))
    if len(g) == 3 or i + 1 == len(words) or words[i + 1][1] - b > 0.2 or w in GOLD or w in RED or (i + 1 < len(words) and (words[i + 1][0] in RED or words[i + 1][0] in ('DRAGON', 'WILD', 'TWENTY'))):
        nxt = words[i + 1][1] if i + 1 < len(words) else b + 0.4
        CAPS.append((g[0][1], nxt, [(x, 1 if x in GOLD else 2 if x in RED else 0) for x, _, _ in g])); g = []

if __name__ == '__main__':
    FR = '/tmp/skins13'; os.makedirs(FR, exist_ok=True); n = 0; A0, A1, B1 = 6.6, 10.1, 16.95
    for i in range(int((B1 - A0) * FPS)):
        t = A0 + i / FPS
        overlay(frame_A(t) if t < A1 else frame_B(t), t).convert('RGB').save(f'{FR}/{n:05d}.jpg', quality=90); n += 1
    S = os.path.join(REPO, 'brand/sfx'); off = A0
    cues = [('impact_slam.wav', 7.42, -10), ('beat_1.wav', 7.42, -9), ('whoosh.wav', 8.1, -14), ('whoosh.wav', 8.95, -14), ('impact_slam.wav', 13.04, -11), ('impact_slam.wav', 14.43, -11), ('beat_2.wav', 16.09, -9), ('impact_slam.wav', 15.4, -9)]
    ins = ['-i', os.path.join(ST, 'vo.mp3')]; f = f'[1]atrim={A0}:{B1},asetpts=PTS-STARTPTS[vo];'; labs = ['[vo]']
    for j, (nm, at, db) in enumerate(cues):
        ins += ['-i', f'{S}/{nm}']; f += f'[{j + 2}]adelay={int((at - off) * 1000)}:all=1,volume={db}dB[c{j}];'; labs.append(f'[c{j}]')
    f += ''.join(labs) + f'amix=inputs={len(labs)}:normalize=0:duration=first,alimiter=limit=0.9[a]'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', '30', '-i', f'{FR}/%05d.jpg'] + ins + ['-filter_complex', f, '-map', '0:v', '-map', '[a]',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '/home/claude/skins_scenes_v1.mp4'], check=True)
    print('ok', n)
