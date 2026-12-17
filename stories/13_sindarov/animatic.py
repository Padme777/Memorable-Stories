# #13 animatic: cloud key stills timed to the VO, slow push-ins, word-synced captions, !! badge pops (rook + queen),
# tape-rewind whip at 3.45 s, sepia flashback (17-21), ropz post bubble (23), animated ABSURD-O-METER (/tmp/mseq13), meter SFX.
# Usage: python3 animatic.py  -> /home/claude/sindarov_animatic.mp4   (stills: /tmp/s13_NN.png from blender/shots.py)
import json, os, re, subprocess, random, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '../..'))
sys.path.insert(0, os.path.join(REPO, 'brand')); from brilliant_badge import badge
FP = os.path.join(REPO, 'brand/fonts/InterDisplay-Black.otf'); SFX = os.path.join(REPO, 'brand/sfx')
FPS = 15; END = 54.62; OUT = '/home/claude/sindarov_animatic.mp4'; FR = '/tmp/anim13'; MSEQ = '/tmp/mseq13'
starts = {}
for ln in open(os.path.join(HERE, 'shotlist.md')):
    m = re.match(r'\|\s*(\d+)\s*\|\s*([\d.]+)–', ln)
    if m: starts[int(m.group(1))] = float(m.group(2))
starts[1] = 0.0; SHOTS = sorted(starts)
def shot_at(t):
    cur = SHOTS[0]
    for s in SHOTS:
        if starts[s] <= t: cur = s
    return cur
FLASHBACK = {17, 18, 19, 20, 21}
BADGE = {1: 1.05, 14: 26.56}            # shot -> time the !! pops (rook lands / "queen")
REWIND = (3.45, 3.9)
RED = {'ROOK', 'QUEEN', 'QUIT'}; GOLD = {'DRAGON', 'LORE', 'SKINS', 'ELEVEN', 'NINE', 'TWENTY', 'THOUSAND', 'DOLLARS', 'MILLION', 'TWELVE', 'BIRTHDAY', 'SACRIFICE'}
SHOW = {'ROOK': 'ROOOOK', 'QUEEN': 'QUEEEEN'}
words = []
for li, line in enumerate(json.load(open(os.path.join(HERE, 'vo_words.json')))):
    for j, (w, a, b) in enumerate(line): words.append((re.sub(r'\(\d\)', '', w).upper(), a, b, j == len(line) - 1))
groups = []; cur = []
for i, (w, a, b, last) in enumerate(words):
    cur.append((w, a, b)); gap = words[i + 1][1] - b if i + 1 < len(words) else 9
    if len(cur) == 3 or last or gap > 0.22 or w in RED: groups.append(cur); cur = []
CAPS = []
for k, g in enumerate(groups):
    a = g[0][1]; b = groups[k + 1][0][1] if k + 1 < len(groups) else g[-1][2] + 0.4
    CAPS.append((a, min(b, g[-1][2] + 0.5), [w for w, *_ in g]))

def caption(im, ws):
    d = ImageDraw.Draw(im); size = 124
    toks = [(SHOW.get(w, w), (242, 52, 62) if w in RED else (255, 205, 60) if w in GOLD else (255, 255, 255)) for w in ws]
    while True:
        F = ImageFont.truetype(FP, size); w = d.textlength(' '.join(t for t, _ in toks), font=F)
        if w <= 960: break
        size -= 6
    x = (1080 - w) / 2
    for t, c in toks:
        d.text((x, 1235), t, font=F, fill=c, stroke_width=14, stroke_fill=(28, 19, 13)); x += d.textlength(t + ' ', font=F)

def flashback(im):
    g = im.convert('L')
    return Image.merge('RGB', [g.point(lambda v: min(255, int(v * 1.07 + 18))), g.point(lambda v: int(v * 0.9 + 10)), g.point(lambda v: int(v * 0.68))]).convert('RGBA')
_cache = {}
def base(s):
    if s not in _cache:
        im = Image.open(f'/tmp/s13_{s:02d}.png').convert('RGBA').resize((1080, 1920))
        _cache[s] = flashback(im) if s in FLASHBACK else im
    return _cache[s]
BADGE_IM = badge(300)
def post_bubble(im, k):
    W, H = 860, 300; b = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
    d.rounded_rectangle((0, 0, W - 1, H - 1), radius=40, fill=(22, 24, 34, 240), outline=(255, 210, 120, 255), width=6)
    d.ellipse((34, 34, 124, 124), fill=(255, 150, 50, 255)); F1 = ImageFont.truetype(FP, 42); F2 = ImageFont.truetype(FP, 70)
    d.text((150, 52), 'ropz', font=F1, fill=(200, 200, 210)); d.text((40, 160), 'Dragon Lore is coming', font=F2, fill=(255, 255, 255))
    sc = min(1, k) ** 0.5; b = b.resize((max(1, int(W * sc)), max(1, int(H * sc)))); im.alpha_composite(b, (int(540 - b.width / 2), int(760 - b.height / 2)))

def frame(i):
    t = i / FPS; s = shot_at(t); s0 = starts[s]; nxt = [starts[x] for x in SHOTS if starts[x] > s0]; s1 = nxt[0] if nxt else END
    k = (t - s0) / max(0.1, s1 - s0); z = 1.0 + 0.06 * k
    im = base(s); W, H = int(1080 / z), int(1920 / z); x0, y0 = (1080 - W) // 2, int((1920 - H) * 0.4)
    im = im.crop((x0, y0, x0 + W, y0 + H)).resize((1080, 1920), Image.BILINEAR)
    if REWIND[0] <= t < REWIND[1]:                          # tape-rewind whip: smear sideways, no flash
        u = (t - REWIND[0]) / (REWIND[1] - REWIND[0]); im = im.filter(ImageFilter.BoxBlur(int(8 + 30 * (1 - abs(2 * u - 1)))))
    if s in FLASHBACK:
        random.seed(i); n = Image.effect_noise((540, 960), 30).convert('L').resize((1080, 1920)); im = Image.blend(im, Image.merge('RGBA', [n, n, n, Image.new('L', n.size, 255)]), 0.07)
        d = ImageDraw.Draw(im); d.rectangle([0, 0, 1080, 140], fill=(0, 0, 0, 255)); d.rectangle([0, 1780, 1080, 1920], fill=(0, 0, 0, 255))
    if s in BADGE and t >= BADGE[s]:
        u = t - BADGE[s]; sc = 1 + 0.35 * (2.718 ** (-u * 7)) * (1 if u > 0.08 else u / 0.08) if u < 1.5 else 1
        b = BADGE_IM.resize((int(BADGE_IM.width * sc * 0.8), int(BADGE_IM.height * sc * 0.8)))
        cx, cy = (330, 830) if s == 1 else (760, 1000)
        im.alpha_composite(b, (int(cx - b.width / 2), int(cy - b.height / 2)))
    if s == 23 and t >= 47.3: post_bubble(im, (t - 47.3) / 0.25)
    for a, b_, ws in CAPS:
        if a <= t < b_ and not (s == 23 and t >= 47.3): caption(im, ws); break
    mp = f'{MSEQ}/{min(i * 2, len(os.listdir(MSEQ)) - 1):05d}.png'      # meter rendered at 30 fps
    im.alpha_composite(Image.open(mp).convert('RGBA'), (0, 0))
    im.convert('RGB').save(f'{FR}/{i:05d}.jpg', quality=88)

if __name__ == '__main__':
    os.makedirs(FR, exist_ok=True)
    with Pool(os.cpu_count()) as p: p.map(frame, range(int(END * FPS)), chunksize=8)
    plan = json.load(open(os.path.join(HERE, 'sfx_plan.json')))['cues']
    ins = ['-i', os.path.join(HERE, 'vo.mp3')]; f = ''; labs = ['[1]']
    for n, cue in enumerate(plan):
        name, at, db = cue[:3]; idx = n + 2
        if name == 'fire_loop.wav': ins += ['-stream_loop', '1', '-i', f'{SFX}/{name}']; f += f'[{idx}]atrim=0:3.5,afade=t=out:st=3.2:d=0.3,volume={db}dB[c{n}];'
        else: ins += ['-i', f'{SFX}/{name}']; f += f'[{idx}]adelay={int(at * 1000)}:all=1,volume={db}dB[c{n}];'
        labs.append(f'[c{n}]')
    f += ''.join(labs) + f'amix=inputs={len(labs)}:normalize=0:duration=first,alimiter=limit=0.9[a]'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', f'{FR}/%05d.jpg'] + ins +
                   ['-filter_complex', f, '-map', '0:v', '-map', '[a]', '-r', '30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '160k', '-t', str(END), OUT], check=True)
    print('wrote', OUT)
