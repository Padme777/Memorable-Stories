# Demo: the hook (0-3.4 s, 13...Rxf3!!) and the climax (23.6-29.3 s, 33...Qe2+!!) on the 2D board, with VO + meter. -> /home/claude/board2d_demo.mp4
import json, os, subprocess, math, sys
from PIL import Image, ImageDraw, ImageFont
from board2d import Board2D, FONT
HERE = os.path.dirname(os.path.abspath(__file__)); ST = os.path.dirname(HERE)
P = json.load(open(os.path.join(ST, 'positions.json'))); FPS = 30; FR = '/tmp/b2demo'; os.makedirs(FR, exist_ok=True)
BG = (29, 22, 38); BS = 940; BX, BY = 70, 470
F1 = ImageFont.truetype(FONT, 46); FC = ImageFont.truetype(FONT, 124)
def bar(d, y, name, col):   # right-aligned so the meter (top-left) never covers it
    x1 = BX + BS; d.rounded_rectangle((x1 - 66, y, x1, y + 66), radius=10, fill=col); d.text((x1 - 86, y + 33), name, font=F1, fill=(240, 236, 228), anchor='rm')
def caption(im, toks):
    d = ImageDraw.Draw(im); size = 124
    while True:
        F = ImageFont.truetype(FONT, size); w = d.textlength(' '.join(t for t, _ in toks), font=F)
        if w <= 980: break
        size -= 4
    x = (1080 - w) / 2
    for t, c in toks: d.text((x, 1525), t, font=F, fill=c, stroke_width=14, stroke_fill=(28, 19, 13)); x += d.textlength(t + ' ', font=F)
SEGS = [  # (vo start, vo end, board, impact time on the VO clock, captions [(t0,t1,[(word,col)])])
    (0.0, 3.4, Board2D(P['g6_before'], BS).move('Rxf3', 1.05, brilliant=True), 1.33,
     [(0.0, 1.0, [('THE', (255,)*3), ('WORLD', (255,)*3), ('CHAMPION', (255,)*3)]), (1.0, 2.2, [('SACKED', (255,)*3), ('THE', (255,)*3), ('ROOOOK', (242, 52, 62))]), (2.2, 3.4, [('TO', (255,)*3), ('BUY', (255,)*3), ('A', (255,)*3), ('DRAGON LORE', (255, 205, 60))])]),
    (23.6, 29.3, Board2D(P['g12_before'], BS).move('Qe2+', 26.3, brilliant=True), 26.58,
     [(23.6, 25.7, [('HIS', (255,)*3), ('21ST', (255, 205, 60)), ('BIRTHDAY', (255, 205, 60))]), (25.8, 27.3, [('SACKED', (255,)*3), ('HIS', (255,)*3), ('QUEEEEN', (242, 52, 62))]), (27.6, 29.3, [('RESIGNED', (255,)*3), ('ON THE SPOT', (255,)*3)])]),
]
n = 0; audio = []
for a, b, B, hit, caps in SEGS:
    for i in range(int((b - a) * FPS)):
        t = a + i / FPS; im = Image.new('RGBA', (1080, 1920), BG + (255,)); d = ImageDraw.Draw(im)
        bar(d, BY - 90, 'Sindarov', (40, 40, 44)); bar(d, BY + BS + 24, 'Gukesh', (236, 236, 230))
        bimg = B.frame(t)
        u = t - hit; sh = 14 * math.exp(-u * 9) * math.sin(u * 60) if u >= 0 else 0       # impact shake
        z = 1 + (0.10 * min(1, max(0, u) / 1.2) if u >= 0 else 0) + 0.01 * (t - a)         # slow push-in after the hit
        bw = int(BS * z); bimg = bimg.resize((bw, bw)); ox = BX - (bw - BS) // 2 + int(sh); oy = BY - (bw - BS) // 2
        board_layer = Image.new('RGBA', (1080, 1920)); board_layer.alpha_composite(bimg, (max(-2000, ox), max(-2000, oy)))
        mask = Image.new('L', (1080, 1920), 0); ImageDraw.Draw(mask).rectangle((BX - 30, BY - 30, BX + BS + 30, BY + BS + 30), fill=255)
        im.paste(board_layer, (0, 0), Image.composite(board_layer.getchannel('A'), Image.new('L', (1080, 1920), 0), mask))
        for c0, c1, toks in caps:
            if c0 <= t < c1: caption(im, toks); break
        mp = f'/tmp/mseq13/{int(t * 30):05d}.png'
        if os.path.exists(mp): im.alpha_composite(Image.open(mp).convert('RGBA'), (0, 0))
        im.convert('RGB').save(f'{FR}/{n:05d}.jpg', quality=90); n += 1
    audio.append((a, b))
vo = os.path.join(ST, 'vo.mp3'); S = '/home/claude/memorable-stories/brand/sfx'
f = f"[1]atrim=0:3.4,asetpts=PTS-STARTPTS[v1];[1]atrim=23.6:29.3,asetpts=PTS-STARTPTS[v2];[v1][v2]concat=n=2:v=0:a=1[vo];" \
    f"[2]volume=-12dB[s1];[3]atrim=0:3.4,volume=-16dB[s2];[4]adelay={int((26.56-23.6+3.4)*1000)}:all=1,volume=-7dB[s3];[5]adelay=3400:all=1,volume=-12dB[s4];" \
    f"[vo][s1][s2][s3][s4]amix=inputs=5:normalize=0:duration=first[a]"
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', '30', '-i', f'{FR}/%05d.jpg', '-i', vo, '-i', f'{S}/payoff_fire.wav', '-i', f'{S}/fire_loop.wav', '-i', f'{S}/payoff_explode.wav', '-i', f'{S}/beat_1.wav',
                '-filter_complex', f, '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '/home/claude/board2d_demo.mp4'], check=True)
print('ok', n)
