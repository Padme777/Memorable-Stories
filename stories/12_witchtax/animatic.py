# #12 animatic: storyboard stills timed to the VO, slow push-ins, word-synced captions (one text at a time),
# stamps, sepia flashback (19-21), animated ABSURD-O-METER (/tmp/mseq from brand/meter_seq.html), meter SFX.
# Usage: python3 animatic.py  -> /home/claude/witchtax_animatic.mp4
import json, os, re, subprocess, random
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '../..'))
FP = os.path.join(REPO, 'brand/fonts/InterDisplay-Black.otf'); SFX = os.path.join(REPO, 'brand/sfx')
FPS = 15; END = 69.6; OUT = '/home/claude/witchtax_animatic.mp4'; FR = '/tmp/anim'

# shot starts from the shot list table
starts = {}
for ln in open(os.path.join(HERE, 'shotlist.md')):
    m = re.match(r'\|\s*(\d+)\s*\|\s*([\d.]+)–', ln)
    if m: starts[int(m.group(1))] = float(m.group(2))
starts[1] = 0.0
SHOTS = sorted(starts)
def shot_at(t):
    cur = SHOTS[0]
    for s in SHOTS:
        if starts[s] <= t: cur = s
    return cur
def still_path(s): return os.path.join(HERE, 'frame0_preview.png') if s == 1 else f'/tmp/s{s:02d}.png'

NO_CAPTION = {1}                             # hook boxes carry the text there; stamp shots drop captions only once the stamp lands                       # hook boxes / stamp carry the text there (one text at a time)
STAMPS = {4: 'NOT A JOB', 23: 'FINED'}
STAMP_AT = {4: 1.55, 23: 54.37 - 52.3}      # 23: lands on the word 'fined'            # seconds into the shot: lands with the on-screen action (his stamp slam)
FLASHBACK = {19, 20, 21}
KEY = {'SIXTEEN', 'MANDRAKE', 'POOP', 'DOG', 'WHISTLE', 'PURPLE', 'JAIL', 'JAILED', 'WITCH', 'OFFICIAL', 'BRATARA', 'RECEIPTS'}

# caption groups from forced alignment: <=3 words, split on line ends and pauses
words = []
for li, line in enumerate(json.load(open(os.path.join(HERE, 'vo_words.json')))):
    for j, (w, a, b) in enumerate(line): words.append((re.sub(r'\(\d\)', '', w).upper(), a, b, j == len(line) - 1))
groups = []; cur = []
for i, (w, a, b, last) in enumerate(words):
    cur.append((w, a, b))
    gap = words[i + 1][1] - b if i + 1 < len(words) else 9
    if len(cur) == 3 or last or gap > 0.22: groups.append(cur); cur = []
CAPS = []
for k, g in enumerate(groups):
    a = g[0][1]; b = groups[k + 1][0][1] if k + 1 < len(groups) else g[-1][2] + 0.4
    txt = ' '.join(w for w, *_ in g); CAPS.append((a, min(b, g[-1][2] + 0.5), txt, any(w.strip(".,!'\"") in KEY for w, *_ in g)))

def caption(im, txt, col):
    d = ImageDraw.Draw(im); size = 118
    while True:
        F = ImageFont.truetype(FP, size); w = d.textlength(txt, font=F)
        if w <= 940: break
        size -= 6
    d.text(((1080 - w) / 2, 1230), txt, font=F, fill=col, stroke_width=13, stroke_fill=(28, 19, 13))

def stamp(im, txt, k):
    size = int(110 * (1.6 - 0.6 * min(1, k)))              # slams in big, settles
    F = ImageFont.truetype(FP, size); d = ImageDraw.Draw(im); w = d.textlength(txt, font=F); pad = int(size * .35); W = int(w + pad * 2); H = int(size * 1.4)
    b = Image.new('RGBA', (W + 20, H + 20), (0, 0, 0, 0)); bd = ImageDraw.Draw(b); col = (226, 48, 47)
    bd.rectangle([6, 6, W + 6, H + 6], fill=(246, 234, 208, 235), outline=col, width=size // 7); bd.text((pad + 6, int(size * .2)), txt, font=F, fill=col)
    b = b.rotate(10, expand=True, resample=Image.BICUBIC); im.alpha_composite(b, (int(620 - b.width / 2), int(1300 - b.height / 2)))

def flashback(im):
    g = im.convert('L')
    sep = Image.merge('RGB', [g.point(lambda v: min(255, int(v * 1.07 + 18))), g.point(lambda v: int(v * 0.9 + 10)), g.point(lambda v: int(v * 0.68))])
    return sep.convert('RGBA')

_cache = {}
def base(s):
    if s not in _cache:
        im = Image.open(still_path(s)).convert('RGBA').resize((1080, 1920))
        _cache[s] = flashback(im) if s in FLASHBACK else im
    return _cache[s]

def frame(i):
    t = i / FPS; s = shot_at(t); s0 = starts[s]; nxt = [starts[x] for x in SHOTS if starts[x] > s0]; s1 = nxt[0] if nxt else END
    k = (t - s0) / max(0.1, s1 - s0); z = 1.0 + 0.05 * k                       # slow push-in, every shot moves
    im = base(s); W, H = int(1080 / z), int(1920 / z); x0, y0 = (1080 - W) // 2, int((1920 - H) * 0.4)
    im = im.crop((x0, y0, x0 + W, y0 + H)).resize((1080, 1920), Image.BILINEAR)
    if s in FLASHBACK:
        random.seed(i); n = Image.effect_noise((540, 960), 30).convert('L').resize((1080, 1920)); im = Image.blend(im, Image.merge('RGBA', [n, n, n, Image.new('L', n.size, 255)]), 0.07)
        d = ImageDraw.Draw(im); d.rectangle([0, 0, 1080, 140], fill=(0, 0, 0, 255)); d.rectangle([0, 1780, 1080, 1920], fill=(0, 0, 0, 255))
    if s in STAMPS and t - s0 > 0.25: stamp(im, STAMPS[s], (t - s0 - 0.25) / 0.15)
    if s not in NO_CAPTION:
        for a, b, txt, key in CAPS:
            if a <= t < b: caption(im, txt, (255, 210, 58) if key else (255, 255, 255)); break
    mp = f'/tmp/mseq/{min(i, len(os.listdir("/tmp/mseq")) - 1):05d}.png'
    if os.path.exists(mp): im.alpha_composite(Image.open(mp).convert('RGBA'), (0, 0))
    im.convert('RGB').save(f'{FR}/{i:05d}.jpg', quality=88)

MUSIC_VOL = 0.6                                  # creator 2026-12-10: 0.22 was inaudible on a phone
def audio_plan(first_input=1, music=None):
    """ffmpeg inputs + filter for VO, beat SFX, fire payoff, quiet fire loop and optional music bed; output label [a].
    Music (bible: no copyrighted songs over 60 s; YouTube Audio Library / royalty-free only) sits ~-20 dB and ducks under the voice."""
    beats = [10.6, 18.4, 25.0, 35.7]; peak = 54.9; k = first_input
    ins = ['-i', os.path.join(HERE, 'vo.mp3')] + sum([['-i', f'{SFX}/beat_{n + 1}.wav'] for n in range(4)], []) + ['-i', f'{SFX}/payoff_fire.wav', '-stream_loop', '-1', '-i', f'{SFX}/fire_loop.wav']
    lead = [0.080, 0.097, 0.112, 0.124]           # sfx v2: ratchet before the clunk -> start early so the clunk lands on the beat
    f = ''.join(f'[{k + n + 1}]adelay={int((b - lead[n]) * 1000)}|{int((b - lead[n]) * 1000)},volume=0.62[b{n}];' for n, b in enumerate(beats))
    f += f'[{k + 5}]adelay={int((peak - 0.35) * 1000)}|{int((peak - 0.35) * 1000)},volume=0.7[p];[{k + 6}]atrim=end={END - peak - 0.6:.2f},adelay={int((peak + 0.6) * 1000)}|{int((peak + 0.6) * 1000)},volume=0.18[fl];'
    if music:
        ins += ['-stream_loop', '-1', '-i', music]
        f += f'[{k}]asplit=2[vo][vok];[{k + 7}]atrim=end={END:.2f},afade=t=in:d=0.4,afade=t=out:st={END - 1.5:.2f}:d=1.5,volume={MUSIC_VOL}[mus];'
        f += '[mus][vok]sidechaincompress=threshold=0.05:ratio=2.5:attack=30:release=400[duck];'   # gentle duck: the song stays audible on phone speakers
        f += '[vo][b0][b1][b2][b3][p][fl][duck]amix=inputs=8:normalize=0,alimiter=limit=0.95[a]'
    else:
        f += f'[{k}][b0][b1][b2][b3][p][fl]amix=inputs=7:normalize=0,alimiter=limit=0.95[a]'
    return ins, f

if __name__ == '__main__':
    os.makedirs(FR, exist_ok=True)
    if not os.environ.get('AUDIO_ONLY'):
        with Pool(os.cpu_count()) as p: p.map(frame, range(int(END * FPS)), chunksize=8)
    ins, f = audio_plan(first_input=1)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', f'{FR}/%05d.jpg'] + ins +
                   ['-filter_complex', f, '-map', '0:v', '-map', '[a]', '-r', '30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '160k', '-t', str(END), OUT], check=True)
    print('wrote', OUT)
