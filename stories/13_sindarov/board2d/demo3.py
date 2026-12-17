# #13 board demo v3: the chess.com recording as a FLOATING 3D board (perspective tilt + slow orbit + drop shadow),
# slam-timed to the VO, impact jolt, the v2 FX, and FIRE around the board in the hook (matches the burning meter) that a
# tape-rewind sucks away at 3.45 s. All cv2/uint8. Output: /home/claude/board2d_demo_v3.mp4
import math, os, random, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import demo2 as D                                    # reuse: rec frames, segments, fx_layer, big_badge, caption, sqc
W, H = 1080, 1920; BS = 1000; FPS = 30
CX, CY = 540, 930                                    # where the board centre floats

def project(rx, ry, rz, z, cx=CX, cy=CY, dist=2600.0):
    """Board corners (BS square, centred) rotated in 3D and projected -> 4x2 screen points, plus a 3x3 board->screen homography."""
    h = BS / 2; P = np.array([[-h, -h, 0], [h, -h, 0], [h, h, 0], [-h, h, 0]], float)
    cxr, sxr, cyr, syr, czr, szr = math.cos(-rx), math.sin(-rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    Rz = np.array([[czr, -szr, 0], [szr, czr, 0], [0, 0, 1]]); Rx = np.array([[1, 0, 0], [0, cxr, -sxr], [0, sxr, cxr]]); Ry = np.array([[cyr, 0, syr], [0, 1, 0], [-syr, 0, cyr]])
    Q = (Ry @ Rx @ Rz @ P.T).T * z
    s = dist / (dist + Q[:, 2]); pts = np.stack([cx + Q[:, 0] * s, cy + Q[:, 1] * s], 1).astype(np.float32)
    Hm = cv2.getPerspectiveTransform(np.float32([[0, 0], [BS, 0], [BS, BS], [0, BS]]), pts)
    return pts, Hm
def map_pt(Hm, x, y):
    v = Hm @ np.array([x, y, 1.0]); return v[0] / v[2], v[1] / v[2]

# ---------- fire (smooth, no strobe): flame tongues along a polyline + rising embers ----------
RND = random.Random(9)
TONGUES = [(RND.uniform(0, 1), RND.uniform(0.6, 1.3), RND.uniform(0, 6.28), RND.uniform(1.5, 3.2)) for _ in range(46)]
EMBERS = [(RND.uniform(0, 1), RND.uniform(0, 1), RND.uniform(60, 160), RND.uniform(3, 7)) for _ in range(60)]
def fire_layer(edge, t, strength):
    """edge: list of screen points (the board's lower edges). strength 0..1.5."""
    if strength <= 0.01: return None
    L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L)
    seg = [(np.array(edge[i]), np.array(edge[i + 1])) for i in range(len(edge) - 1)]
    lens = [np.linalg.norm(b - a) for a, b in seg]; tot = sum(lens)
    def at(u):
        u *= tot
        for (a, b), l in zip(seg, lens):
            if u <= l: return a + (b - a) * (u / max(1, l))
            u -= l
        return seg[-1][1]
    for u, hs, ph, sp in TONGUES:
        x, y = at(u); hgt = 150 * hs * strength * (0.75 + 0.25 * math.sin(t * sp + ph)); wdt = 46 * hs
        for k, (col, sc) in enumerate((((230, 60, 20), 1.0), ((255, 140, 30), 0.72), ((255, 225, 120), 0.42))):
            hh, ww = hgt * sc, wdt * sc; sway = 14 * math.sin(t * 3.1 + ph) * sc
            d.polygon([(x - ww, y), (x - ww * 0.6, y - hh * 0.45), (x + sway, y - hh), (x + ww * 0.6, y - hh * 0.45), (x + ww, y), (x, y + ww * 0.3)], fill=col + (235,))
    for u, ph, v, s in EMBERS:
        x, y = at(u); age = (t * 0.8 + ph) % 1.0
        d.ellipse([x + 30 * math.sin(age * 9 + ph * 7) - s, y - age * v * 3 * strength - s, x + 30 * math.sin(age * 9 + ph * 7) + s, y - age * v * 3 * strength + s], fill=(255, 200, 90, int(255 * (1 - age))))
    glow = L.resize((W // 4, H // 4)).filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(10)).resize((W, H))
    return Image.alpha_composite(glow, L)


SMOKE = [(RND.uniform(-1, 1), RND.uniform(0.6, 1.4), RND.uniform(0, 6.28)) for _ in range(16)]
STORM = [(RND.uniform(0, W), RND.uniform(0, 1), RND.uniform(250, 600), RND.uniform(3, 8), RND.uniform(0, 6.28)) for _ in range(140)]
def explosion_layer(u, cx, cy, big=1.0):
    """Fireball (layered, expanding, no white flash) + rolling smoke + an ember storm, u seconds after the hit."""
    if u < 0 or u > 2.6: return None
    L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L)
    if u < 1.6:                                                   # smoke rises and spreads
        for dx, sc, ph in SMOKE:
            k = u / 1.6; r = (60 + 160 * k) * sc * big; x = cx + dx * 200 * k * big + 20 * math.sin(ph + u * 3); y = cy - 260 * k * sc * big
            g = int(70 + 30 * sc); d.ellipse([x - r, y - r, x + r, y + r], fill=(g, g - 8, g - 14, int(150 * (1 - k))))
    if u < 0.7:                                                   # fireball: red -> orange -> yellow core, expands then burns out
        k = u / 0.7
        for col, rr in (((200, 40, 20), 1.0), ((255, 120, 20), 0.78), ((255, 200, 70), 0.52), ((255, 240, 170), 0.28)):
            r = (90 + 330 * (1 - (1 - k) ** 2)) * rr * big
            for j in range(9):                                    # lumpy edge
                a = j * math.tau / 9 + rr * 3; rj = r * (0.75 + 0.25 * math.sin(j * 2.3 + u * 9))
                d.ellipse([cx + math.cos(a) * r * 0.35 - rj * 0.7, cy + math.sin(a) * r * 0.35 - rj * 0.7, cx + math.cos(a) * r * 0.35 + rj * 0.7, cy + math.sin(a) * r * 0.35 + rj * 0.7], fill=col + (int(235 * (1 - k ** 2)),))
    for x0, ph, v, s, w in STORM:                                 # ember storm drifting up the whole frame
        age = (u * 0.55 + ph) % 1.0; al = int(255 * (1 - age) * min(1, u / 0.15) * max(0, 1 - max(0, u - 1.9) / 0.7))
        x = x0 + 40 * math.sin(age * 8 + w); y = cy + 200 - age * v * 2.4
        d.ellipse([x - s, y - s, x + s, y + s], fill=(255, 170 + int(60 * (1 - age)), 60, al))
    glow = L.resize((W // 4, H // 4)).filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(8)).resize((W, H))
    return Image.alpha_composite(glow, L)


SHARDS = [(RND.uniform(0, math.tau), RND.uniform(700, 1900), RND.uniform(22, 60), RND.choice([(118, 150, 86), (238, 238, 210), (44, 36, 48), (34, 200, 170)]), RND.uniform(-14, 14)) for _ in range(46)]
def blast_layer(u, cx, cy):
    """The meter's explode, on the board: a dark-rimmed blast ring, big rotating shards of board + !! teal with ink outlines,
    flying out with gravity, then a grey smoke puff. No fire, no white flash."""
    if u < 0 or u > 1.8: return None
    L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L)
    if u < 1.4:
        k = u / 1.4; r = 80 + 260 * k
        for dx, sc, ph in SMOKE[:10]:
            x = cx + dx * 180 * k; y = cy - 160 * k * sc; rr = r * sc * 0.7
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(92, 86, 96, int(170 * (1 - k))))
    if u < 0.35:                                                  # blast disc: ink ring + warm core that shrinks (not a flash)
        k = u / 0.35; r = 60 + 380 * k
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(28, 19, 13, int(255 * (1 - k))), width=int(30 * (1 - k)) + 2)
        r2 = 150 * (1 - k); d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=(255, 205, 90, int(220 * (1 - k))))
    for a, v, s_, col, spin in SHARDS:
        if u > 1.5: break
        x = cx + math.cos(a) * v * u; y = cy + math.sin(a) * v * u + 1800 * u * u * 0.5; ang = spin * u
        al = int(255 * max(0, 1 - u / 1.5))
        pts_ = [(x + math.cos(ang + q) * s_ * m, y + math.sin(ang + q) * s_ * m) for q, m in ((0.3, 1), (2.1, 0.7), (3.6, 1.1), (5.0, 0.6))]
        d.polygon(pts_, fill=col + (al,), outline=(20, 14, 10, al), width=4)
    return L

def board_pose(seg, t):
    """Flat and face-on before the move (readable, gentle float) -> anticipation -> slam -> the board tips back into a
    dramatic 3D incline and slowly orbits after the move."""
    u = t - seg['hit']; a = seg['a']; q = seg is D.SEGS[1]; sgn = -1 if q else 1
    rx = 0.06 + 0.02 * math.sin((t - a) * 1.6); ry = 0.03 * math.sin((t - a) * 0.9) * sgn; rz = 0.015 * math.sin((t - a) * 1.1); z = 0.93 + 0.01 * (t - a)
    if -0.22 < u < 0:                                   # anticipation: a small lift away from the camera
        k = math.sin(math.pi * (u + 0.22) / 0.22 * 0.5); z -= 0.05 * k; rx -= 0.05 * k
    if u >= 0:                                          # slam toward camera, then tip back into the incline + slow orbit
        k = math.exp(-u * 6); e = 1 - math.exp(-u * 3.2)
        rx = rx * (1 - e) + 0.55 * e - 0.18 * k * math.cos(u * 22)
        ry = ry * (1 - e) + sgn * (0.22 * e + 0.12 * math.sin(u * 0.6) * e)
        rz = rz * (1 - e) + sgn * 0.06 * e + sgn * 0.28 * k * math.cos(u * 9); z = z * (1 - e) + 0.97 * e + 0.14 * k   # whip-spin on impact
    return rx, ry, rz, z

def frame(seg, t):
    u = t - seg['hit']; rx, ry, rz, z = board_pose(seg, t)
    sh = (24 * math.exp(-u * 7) * math.sin(u * 70), 18 * math.exp(-u * 7) * math.cos(u * 55)) if u >= 0 else (0, 0)
    pts, Hm = project(rx, ry, rz, z, CX + sh[0], CY + sh[1])
    bg = np.zeros((H, W, 3), np.uint8); bg[:] = (38, 22, 29)                                  # BGR of (29,22,38)
    # drop shadow far below the board (it floats)
    spts, _ = project(rx * 0.3, ry, rz, z * 0.95, CX + 40, CY + 120 + (18 if u < 0 else 0))
    sh_img = np.zeros((H // 4, W // 4), np.uint8); cv2.fillConvexPoly(sh_img, (spts / 4).astype(np.int32), 150)
    sh_img = cv2.resize(cv2.GaussianBlur(sh_img, (0, 0), 9), (W, H)); bg = (bg * (1 - sh_img[..., None] / 255 * 0.7)).astype(np.uint8)
    rec = np.asarray(D.rec(seg['board'](t)).convert('RGB'))[:, :, ::-1]
    warped = cv2.warpPerspective(rec, Hm, (W, H), flags=cv2.INTER_LINEAR)
    mask = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(mask, pts.astype(np.int32), 255)
    out = np.where(mask[..., None] > 0, warped, bg)
    cv2.polylines(out, [pts.astype(np.int32)], True, (40, 30, 24), 10, cv2.LINE_AA)            # board rim
    sx, sy = seg['sq']; cx, cy = map_pt(Hm, sx, sy)
    # ZOOM ON THE SAC: right after the hit the camera dives onto the square and pulls it toward screen centre
    if u >= 0:
        e = 1 - math.exp(-u * 9); zs = 1 + 0.6 * e * (1 - 0.25 * min(1, max(0, (u - 1.3) / 1.2)))
        px, py = cx + (540 - cx) * 0.85 * e, cy + (880 - cy) * 0.85 * e
        M = np.float32([[zs, 0, px - zs * cx], [0, zs, py - zs * cy]])
        out = cv2.warpAffine(out, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(38, 22, 29))
        pts = (pts - np.float32([cx, cy])) * zs + np.float32([px, py]); cx, cy = px, py
    im = Image.fromarray(out[:, :, ::-1]).convert('RGBA')
    hook = seg is D.SEGS[0]
    if u >= 0 and hook:                                                                          # HOOK: the board edges catch fire on the brilliancy (matches the burning meter); no fire on the rook itself
        st = min(1, u / 0.15) * (0.9 + 0.2 * math.sin(t * 2.3)) + 0.8 * math.exp(-u * 3)
        if t > 3.1: st *= max(0, 1 - (t - 3.1) / 0.3)                                            # the rewind sucks it away
        dn = lambda p: (p[0], p[1] + 22)
        for e_, k_ in (([dn(pts[0]), dn(pts[3]), dn(pts[2]), dn(pts[1])], 1.0), ([tuple(pts[0]), tuple(pts[1])], 0.55)):
            f = fire_layer(e_, t + k_, st * k_)
            if f: im = Image.alpha_composite(im, f)
    if u >= 0 and not hook:                                                                      # QUEEN: an explosion like the meter's (shards + blast + smoke), no flames
        ex = blast_layer(u, cx, cy)
        if ex: im = Image.alpha_composite(im, ex)
    im = Image.alpha_composite(im, D.fx_layer(u, cx, cy))
    D.big_badge(im, u, cx, cy)
    for c0, c1, toks in seg['caps']:
        if c0 <= t < c1: D.caption(im, toks); break
    mp = f'/tmp/mseq13/{int(round(t * 30)):05d}.png'
    if os.path.exists(mp): im.alpha_composite(Image.open(mp).convert('RGBA'), (0, 0))
    return im

if __name__ == '__main__':
    FR = '/tmp/b2demo3'; os.makedirs(FR, exist_ok=True); n = 0
    for seg in D.SEGS:
        for i in range(int(round((seg['b'] - seg['a']) * FPS))):
            frame(seg, seg['a'] + i / FPS).convert('RGB').save(f'{FR}/{n:05d}.jpg', quality=90); n += 1
    vo = os.path.join(D.ST, 'vo.mp3'); d2 = 3.4 - 23.6; S = D.SFX
    f = ("[1]atrim=0:3.4,asetpts=PTS-STARTPTS[v1];[1]atrim=23.6:29.3,asetpts=PTS-STARTPTS[v2];[v1][v2]concat=n=2:v=0:a=1[vo];"
         "[2]adelay=1410:all=1,volume=-12dB[s1];[3]atrim=0:2.0,adelay=1410:all=1,afade=t=out:st=3.1:d=0.3,volume=-12dB[s2];"
         f"[4]adelay=1410:all=1,volume=-6dB[s3];[4]adelay={int((26.56 + d2) * 1000)}:all=1,volume=-6dB[s4];[5]adelay={int((26.56 + d2) * 1000)}:all=1,volume=-8dB[s5];"
         "[6]adelay=3100:all=1,volume=-9dB[s6];"
         "[vo][s1][s2][s3][s4][s5][s6]amix=inputs=7:normalize=0:duration=first,alimiter=limit=0.9[a]")
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', '30', '-i', f'{FR}/%05d.jpg', '-i', vo, '-i', f'{S}/payoff_fire.wav', '-stream_loop', '1', '-i', f'{S}/fire_loop.wav',
                    '-i', f'{S}/impact_slam.wav', '-i', f'{S}/payoff_explode.wav', '-i', f'{S}/rewind.wav',
                    '-filter_complex', f, '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '/home/claude/board2d_demo_v3.mp4'], check=True)
    print('ok', n)
