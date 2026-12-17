# #13 board demo v2: the creator's own chess.com screen recording (rec/the_rook_rec.mp4, board cropped 870x870 @178,8),
# retimed so each piece lands exactly on the spoken word, plus impact FX drawn on top (their board is never altered):
# anticipation pull-back, punch-zoom, decaying shake, shockwave rings, radial impact streaks, board-chip debris with gravity,
# sparks, cracks around the square, our big !! pop that settles onto chess.com's own icon. No flashes.
# Frames: /tmp/recframes_NNNN.png (ffmpeg -vf crop=870:870:178:8). Output: /home/claude/board2d_demo_v2.mp4
import json, math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ST = os.path.dirname(HERE); REPO = os.path.abspath(os.path.join(ST, '../..'))
sys.path.insert(0, os.path.join(REPO, 'brand')); from brilliant_badge import badge
FONT = os.path.join(REPO, 'brand/fonts/InterDisplay-Black.otf'); SFX = os.path.join(REPO, 'brand/sfx')
FPS = 30; BG = (29, 22, 38); BS = 1000; BX, BY = 40, 430; Q = BS / 8
REC = lambda n: f'/tmp/recframes_{n:04d}.png'
_c = {}
def rec(n):
    if n not in _c: _c[n] = Image.open(REC(n)).convert('RGBA').resize((BS, BS), Image.LANCZOS)
    return _c[n]
def sqc(f, r): return ((f + 0.5) * Q, (7.5 - r) * Q)          # square centre in board pixels, White at the bottom

# Each segment: VO window, the board frame to show at time t, the impact time (= the spoken word), the target square.
def hook_board(t):  return 6 if t < 1.41 else 30               # 6: before 13...Rxf3 ; 30: rook on f3 with chess.com's !!
def queen_board(t):
    if t < 26.56 - 0.2: return 399                              # before 33...Qe2+ (33.Bf2 highlighted)
    if t < 26.56: return 400 + int((t - (26.56 - 0.2)) / 0.2 * 6)   # chess.com's own slide, 6 frames, retimed to land on "queen"
    return 440
SEGS = [dict(a=0.0, b=3.4, board=hook_board, hit=1.41, sq=sqc(5, 2), dark=(40, 40, 44),
             caps=[(0.0, 1.0, [('THE', 0), ('WORLD', 0), ('CHAMPION', 0)]), (1.0, 2.2, [('SACKED', 0), ('THE', 0), ('ROOOOK', 2)]), (2.2, 3.4, [('TO', 0), ('BUY', 0), ('A', 0), ('DRAGON', 1), ('LORE', 1)])]),
        dict(a=23.6, b=29.3, board=queen_board, hit=26.56, sq=sqc(4, 1), dark=(40, 40, 44),
             caps=[(23.6, 25.7, [('HIS', 0), ('21ST', 1), ('BIRTHDAY', 1)]), (25.8, 27.3, [('SACKED', 0), ('HIS', 0), ('QUEEEEN', 2)]), (27.6, 29.3, [('RESIGNED', 0), ('ON', 0), ('THE', 0), ('SPOT', 0)])])]
COLS = [(255, 255, 255), (255, 205, 60), (242, 52, 62)]

def debris(seed, n=34):
    rnd = random.Random(seed); out = []
    for i in range(n):
        a = rnd.uniform(0, math.tau); v = rnd.uniform(500, 1500); s = rnd.uniform(10, 26)
        col = rnd.choice([(118, 150, 86), (238, 238, 210), (60, 52, 60), (255, 220, 120)])
        out.append((a, v, s, col, rnd.uniform(-12, 12), rnd.uniform(0, 1)))
    return out
DEB = debris(13); SPARK = debris(7, 26)
CRACK = [[(0, 0)] + [(math.cos(a0 + j * 0.25 * ((-1) ** j)) * (40 + 38 * j), math.sin(a0 + j * 0.25 * ((-1) ** j)) * (40 + 38 * j)) for j in range(1, 4)]
         for a0 in [k * math.tau / 7 + 0.3 for k in range(7)]]

def fx_layer(u, cx, cy):
    """Impact effects u seconds after the hit, centred on (cx, cy) in frame pixels."""
    L = Image.new('RGBA', (1080, 1920)); d = ImageDraw.Draw(L)
    if u < 0: return L
    for j, crack in enumerate(CRACK):                      # cracks stay (fade a little)
        k = min(1, u / 0.08); pts = [(cx + x * k, cy + y * k) for x, y in crack]
        d.line(pts, fill=(30, 22, 18, int(200 * max(0, 1 - max(0, u - 0.5) / 0.5))), width=6, joint='curve')   # gone by 1 s so the position reads
    if u < 0.6:                                           # two shockwave rings
        for lag, w in ((0, 16), (0.08, 8)):
            v = u - lag
            if v > 0:
                r = 40 + 900 * (1 - (1 - min(1, v / 0.6)) ** 3); al = int(230 * (1 - min(1, v / 0.6)))
                d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 244, 214, al), width=max(2, int(w * (1 - v / 0.6) + 2)))
    if u < 0.28:                                          # radial impact streaks
        al = int(255 * (1 - u / 0.28))
        for k in range(14):
            a = k * math.tau / 14 + 0.12; r0 = 70 + 500 * u; r1 = r0 + 160 * (1 - u / 0.28) + 40
            d.polygon([(cx + math.cos(a - 0.05) * r0, cy + math.sin(a - 0.05) * r0), (cx + math.cos(a) * r1, cy + math.sin(a) * r1),
                       (cx + math.cos(a + 0.05) * r0, cy + math.sin(a + 0.05) * r0)], fill=(255, 236, 170, al))
    for a, v, s, col, spin, ph in DEB:                    # chips with gravity
        if u > 1.1: break
        x = cx + math.cos(a) * v * u; y = cy + math.sin(a) * v * u + 2200 * u * u * 0.5
        al = int(255 * max(0, 1 - u / 1.1)); ang = spin * u + ph * 6
        pts = [(x + math.cos(ang + q) * s, y + math.sin(ang + q) * s) for q in (0.785, 2.356, 3.927, 5.498)]
        d.polygon(pts, fill=col + (al,), outline=(20, 14, 10, al))
    for a, v, s, col, spin, ph in SPARK:                  # bright sparks (short streaks)
        if u > 0.45: break
        x = cx + math.cos(a) * v * 1.3 * u; y = cy + math.sin(a) * v * 1.3 * u
        d.line([(x, y), (x - math.cos(a) * 40, y - math.sin(a) * 40)], fill=(255, 250, 200, int(255 * (1 - u / 0.45))), width=5)
    if u < 0.5:                                           # dust puff
        g = Image.new('RGBA', (1080, 1920)); gd = ImageDraw.Draw(g); r = 60 + 220 * u
        gd.ellipse([cx - r, cy - r * 0.6, cx + r, cy + r * 0.6], fill=(240, 226, 196, int(140 * (1 - u / 0.5))))
        L = Image.alpha_composite(g.filter(ImageFilter.GaussianBlur(18)), L)
    return L

BADGE = badge(420)
def big_badge(im, u, cx, cy):
    """Our big !! pops over the square on impact, then shrinks onto chess.com's own icon (top-right of the square) and fades."""
    if u < 0 or u > 1.3: return
    k = min(1, max(0, (u - 0.55) / 0.4)); k = k * k * (3 - 2 * k)
    pop = 1 + 0.45 * math.exp(-u * 8) * math.cos(u * 18)
    size = (300 * (1 - k) + 70 * k) * pop
    b = BADGE.resize((int(size), int(size))); al = 1 - max(0, (u - 1.0) / 0.3)
    if al < 1: b.putalpha(b.getchannel('A').point(lambda v: int(v * al)))
    tx, ty = cx + Q * 0.42, cy - Q * 0.42; x = (cx + 120) * (1 - k) + tx * k; y = (cy - 190) * (1 - k) + ty * k     # pops up-right so the piece stays visible
    im.alpha_composite(b, (int(x - b.width / 2), int(y - b.height / 2)))

FB = ImageFont.truetype(FONT, 46)
def caption(im, toks):
    d = ImageDraw.Draw(im); size = 124
    while True:
        F = ImageFont.truetype(FONT, size); w = d.textlength(' '.join(t for t, _ in toks), font=F)
        if w <= 980: break
        size -= 4
    x = (1080 - w) / 2
    for t, c in toks: d.text((x, 1525), t, font=F, fill=COLS[c], stroke_width=14, stroke_fill=(28, 19, 13)); x += d.textlength(t + ' ', font=F)
def bars(d):
    for y, name, col in ((BY - 86, 'Sindarov', (40, 40, 44)), (BY + BS + 20, 'Gukesh', (236, 236, 230))):
        x1 = BX + BS; d.rounded_rectangle((x1 - 62, y, x1, y + 62), radius=10, fill=col); d.text((x1 - 80, y + 31), name, font=FB, fill=(240, 236, 228), anchor='rm')

def frame(seg, t):
    im = Image.new('RGBA', (1080, 1920), BG + (255,)); bars(ImageDraw.Draw(im))
    u = t - seg['hit']; sx, sy = seg['sq']
    # camera: slow push toward the square, small pull-back just before the hit, punch-in on impact, decaying shake
    push = 0.035 * min(1, (t - seg['a']) / max(0.1, seg['hit'] - seg['a']))
    pre = -0.025 * math.sin(math.pi * min(1, max(0, (u + 0.18) / 0.18))) if -0.18 < u < 0 else 0
    punch = (0.13 * math.exp(-u * 5) + 0.05 * min(1, u / 0.3)) if u >= 0 else 0
    z = 1 + push + pre + punch
    sh = (22 * math.exp(-u * 7) * math.sin(u * 70), 16 * math.exp(-u * 7) * math.cos(u * 55)) if u >= 0 else (0, 0)
    b = rec(seg['board'](t)); bw = int(BS * z); b = b.resize((bw, bw), Image.BILINEAR)
    ox = BX + sx - sx * z + sh[0]; oy = BY + sy - sy * z + sh[1]         # zoom around the target square
    clip = Image.new('RGBA', (1080, 1920)); clip.alpha_composite(b, (int(ox), int(oy)) if ox > -bw and oy > -bw else (0, 0))
    m = Image.new('L', (1080, 1920), 0); ImageDraw.Draw(m).rounded_rectangle((BX - 6, BY - 6, BX + BS + 6, BY + BS + 6), radius=10, fill=255)
    im.paste(clip, (0, 0), Image.composite(clip.getchannel('A'), Image.new('L', (1080, 1920), 0), m))
    cx, cy = ox + sx * z, oy + sy * z
    im = Image.alpha_composite(im, fx_layer(u, cx, cy))
    big_badge(im, u, cx, cy)
    for c0, c1, toks in seg['caps']:
        if c0 <= t < c1: caption(im, toks); break
    mp = f'/tmp/mseq13/{int(round(t * 30)):05d}.png'
    if os.path.exists(mp): im.alpha_composite(Image.open(mp).convert('RGBA'), (0, 0))
    return im

if __name__ == '__main__':
    FR = '/tmp/b2demo2'; os.makedirs(FR, exist_ok=True); n = 0
    for seg in SEGS:
        for i in range(int(round((seg['b'] - seg['a']) * FPS))):
            frame(seg, seg['a'] + i / FPS).convert('RGB').save(f'{FR}/{n:05d}.jpg', quality=90); n += 1
    vo = os.path.join(ST, 'vo.mp3'); d2 = 3.4 - 23.6     # offset of segment 2 in the output
    f = ("[1]atrim=0:3.4,asetpts=PTS-STARTPTS[v1];[1]atrim=23.6:29.3,asetpts=PTS-STARTPTS[v2];[v1][v2]concat=n=2:v=0:a=1[vo];"
         f"[2]volume=-12dB[s1];[3]atrim=0:3.4,afade=t=out:st=3.1:d=0.3,volume=-16dB[s2];"
         f"[4]adelay={int(1.41 * 1000)}:all=1,volume=-6dB[s3];[4]adelay={int((26.56 + d2) * 1000)}:all=1,volume=-6dB[s4];"
         f"[5]adelay={int((26.56 + d2) * 1000)}:all=1,volume=-8dB[s5];"
         "[vo][s1][s2][s3][s4][s5]amix=inputs=6:normalize=0:duration=first,alimiter=limit=0.9[a]")
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', '30', '-i', f'{FR}/%05d.jpg', '-i', vo, '-i', f'{SFX}/payoff_fire.wav', '-i', f'{SFX}/fire_loop.wav',
                    '-i', f'{SFX}/impact_slam.wav', '-i', f'{SFX}/payoff_explode.wav',
                    '-filter_complex', f, '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '/home/claude/board2d_demo_v2.mp4'], check=True)
    print('ok', n)
