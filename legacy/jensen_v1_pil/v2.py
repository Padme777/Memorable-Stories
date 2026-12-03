import os, sys, math, random, subprocess
from PIL import Image, ImageDraw, ImageFilter
import short2 as S
from short2 import (W, H, FPS, GREEN, WHITE, RED, GREY, GROUND, BG, font, FONT, MONO, ease,
                    glow_comp, cam, stick, chip, ground_line, beam, tag, sign_box, new_layer, building, toilet)

G, Wt, R = S.G, S.Wt, S.R
DIMG = (40, 120, 60)

def fade(col, k):
    return tuple(int(c * k) for c in col)

def network(ld, seed=42, n=34, shown=None, alpha=1.0, area=(60, 420, W - 60, 1100)):
    rnd = random.Random(seed)
    nodes = [(rnd.randint(area[0], area[2]), rnd.randint(area[1], area[3])) for _ in range(n)]
    shown = n if shown is None else max(1, min(n, shown))
    lc = fade((70, 200, 100), alpha); nc = fade(GREEN, alpha)
    for i in range(shown):
        for j in range(i):
            dx = nodes[i][0] - nodes[j][0]; dy = nodes[i][1] - nodes[j][1]
            if dx * dx + dy * dy < 200 ** 2:
                ld.line((*nodes[i], *nodes[j]), fill=lc, width=2)
    for i in range(shown):
        x, y = nodes[i]
        ld.ellipse((x - 8, y - 8, x + 8, y + 8), fill=nc)

# ---------------- new scenes ----------------
def h1(lt):  # "The man behind the AI boom": jacket figure in front of a glowing AI network
    img = BG.copy()
    l, ld = new_layer()
    network(ld, seed=7, n=40, shown=int(10 + lt * 30), alpha=0.45, area=(40, 330, W - 40, 900))
    img = glow_comp(img, l, 10, 1)
    img = beam(img, W / 2, 30, 50, 260)
    l, ld = new_layer()
    ground_line(ld)
    stick(ld, W / 2, GROUND, 1.35, jacket=True, arms=(0.25, -0.25), legs=(0.2, -0.2))
    l = cam(l, 1 + lt * 0.05, cy=820)
    return glow_comp(img, l)

def title2(lt):  # redesigned name card
    img = BG.copy()
    l, ld = new_layer()
    # circuit traces growing in from the edges
    k = ease(lt / 0.6)
    traces = [((0, 330), (150, 330), (210, 390)), ((W, 360), (560, 360), (500, 420)),
              ((0, 960), (170, 960), (230, 900)), ((W, 990), (540, 990), (480, 930)),
              ((90, 0), (90, 220), (150, 280)), ((630, H), (630, 1100), (570, 1040))]
    for tr in traces:
        pts = [tr[0]]
        total = len(tr) - 1
        prog = k * total
        for i in range(1, len(tr)):
            if prog >= i:
                pts.append(tr[i])
            else:
                f = prog - (i - 1)
                if f > 0:
                    a, b = tr[i - 1], tr[i]
                    pts.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
                break
        if len(pts) > 1:
            ld.line(pts, fill=DIMG, width=4)
            ld.ellipse((pts[-1][0] - 7, pts[-1][1] - 7, pts[-1][0] + 7, pts[-1][1] + 7), fill=GREEN)
    # big faint chip behind
    chip(ld, W // 2, 650, 470, (34, 70, 44), w=5)
    img = glow_comp(img, l, 10, 1)
    # name
    l, ld = new_layer()
    rnd = random.Random(int(lt * 30))
    if lt < 0.35:
        a = rnd.choice([0, 0.3, 0.9, 0, 1.0, 0.5]); jit = rnd.choice([-10, 0, 8])
    else:
        a, jit = 1.0, 0
    z = 1 + max(0, lt - 0.35) * 0.05
    col = fade(GREEN, a) + (int(255 * a),)
    f = font(FONT, 132)
    y = 470
    for ln in ("JENSEN", "HUANG"):
        b = ld.textbbox((0, 0), ln, font=f)
        ld.text(((W - (b[2] - b[0])) / 2 - b[0] + jit, y - b[1]), ln, font=f, fill=col)
        y += (b[3] - b[1]) + 26
    if lt > 0.45:
        k2 = ease((lt - 0.45) / 0.25)
        ft = font(FONT, 50)
        txt = "FOUNDER OF NVIDIA"
        b = ld.textbbox((0, 0), txt, font=ft)
        tw, th = b[2] - b[0], b[3] - b[1]
        ty = y + 40 + int(30 * (1 - k2))
        ca = int(255 * k2)
        ld.rounded_rectangle(((W - tw) / 2 - 26, ty - 18, (W + tw) / 2 + 26, ty + th + 22), radius=14,
                             outline=GREEN + (ca,), width=4, fill=(8, 30, 14, int(220 * k2)))
        ld.text(((W - tw) / 2 - b[0], ty - b[1]), txt, font=ft, fill=WHITE + (ca,))
    l = cam(l, z, cx=W / 2, cy=640)
    img = glow_comp(img, l, 20)
    if 0.35 <= lt < 0.55:
        kk = 1 - (lt - 0.35) / 0.2
        img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (200, 255, 210, int(170 * kk))))
    return img

REV = {'school': 2.6}
def school2(lt):  # fancy school? -> reform school with bars
    img = BG.copy()
    l, ld = new_layer()
    rev = lt > REV['school']
    ld.ellipse((590, 400, 650, 460), outline=WHITE, width=4)
    ground_line(ld)
    building(ld, 140, 640, 440, 370, sign="KENTUCKY", col=(WHITE if not rev else (190, 190, 190)))
    if rev:  # bars on the windows
        for r in range(2):
            for c in range(4):
                wx = 140 + 30 + c * (440 - 60) / 4
                wy = 640 + 40 + r * 110
                for bx in range(4):
                    ld.line((wx + 10 + bx * 10, wy, wx + 10 + bx * 10, wy + 60), fill=RED, width=3)
        tag(ld, W / 2, 1050, "REFORM SCHOOL", bg=RED, fg=(10, 10, 10), size=38)
    else:
        rnd = random.Random(6)
        for i in range(7):
            sx, sy = rnd.randint(120, 600), rnd.randint(520, 980)
            z = 4 + 7 * (0.5 + 0.5 * math.sin(lt * 5 + i * 1.7))
            ld.line((sx - z, sy, sx + z, sy), fill=GREEN, width=2); ld.line((sx, sy - z, sx, sy + z), fill=GREEN, width=2)
        tag(ld, W / 2, 1050, "BOARDING SCHOOL?", bg=GREEN, size=34)
    walk = math.sin(lt * 9)
    x = 90 + min(lt, 2.4) * 70
    hands = stick(ld, x, GROUND, 0.55, arms=(0.25 + 0.15 * walk, -0.25), legs=(0.3 * walk, -0.3 * walk), look=0.5)
    S.suitcase(ld, hands[0][0], hands[0][1], 0.5)
    sh = S.shake(lt, 8) if REV['school'] < lt < REV['school'] + 0.2 else 0
    l = cam(l, 1 + lt * 0.04, cy=760, dx=sh)
    img = glow_comp(img, l)
    if REV['school'] <= lt < REV['school'] + 0.1:
        img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (255, 90, 90, 90)))
    return img

def layoffs(lt):  # half the company disappears
    img = BG.copy()
    l, ld = new_layer()
    ground_line(ld)
    xs = [75 + i * 82 for i in range(8)]
    k = ease((lt - (REV.get('lay', 0.7) - 0.25)) / 0.6)
    for i, x in enumerate(xs):
        if i == 3:
            continue
        gone = i % 2 == 0
        if gone:
            if k >= 1:
                continue
            stick(ld, x, GROUND + int(140 * k), 0.55, col=fade(WHITE, 1 - k), arms=(0.2, -0.2), w=5)
        else:
            stick(ld, x, GROUND, 0.55, col=WHITE, arms=(0.2, -0.2), w=5, down=0.5)
    stick(ld, xs[3], GROUND, 0.62, arms=(0.15, -0.15), down=0.4)
    if lt > REV.get('lay', 0.7):
        f = font(FONT, 150)
        txt = "-50%"
        b = ld.textbbox((0, 0), txt, font=f)
        ld.text(((W - (b[2] - b[0])) / 2 - b[0], 520 - b[1]), txt, font=f, fill=RED)
    img = glow_comp(img, l)
    if REV.get('lay', 0.7) <= lt < REV.get('lay', 0.7) + 0.1:
        img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (255, 90, 90, 80)))
    return img

REV['untested'] = 2.4
def bet(lt):  # pushes everything onto one untested chip
    img = BG.copy()
    img = beam(img, 430, 28, 50, 240)
    l, ld = new_layer()
    ground_line(ld)
    ld.rectangle((260, 880, 640, 900), outline=WHITE, width=5)
    ld.line((300, 900, 300, GROUND), fill=WHITE, width=5); ld.line((600, 900, 600, GROUND), fill=WHITE, width=5)
    push = ease(lt / 0.7)
    cx = int(290 + 150 * push)
    hands = stick(ld, 150 + int(60 * push), GROUND, 1.0, arms=(1.45 - 0.2 * push, 0.3), look=0.8)
    chip(ld, cx + 30, 820, 110, GREEN, w=4)
    if lt > REV['untested']:
        on = int((lt - REV['untested']) * 6) % 2 == 0
        if on:
            tag(ld, cx + 30, 660, "UNTESTED", bg=RED, fg=(10, 10, 10), size=40)
        f = font(FONT, 70)
        for i, (qx, qy) in enumerate(((cx - 90, 560), (cx + 140, 600))):
            ld.text((qx, qy - 10 * math.sin(lt * 5 + i)), "?", font=f, fill=WHITE)
    l = cam(l, 1.05 + lt * 0.04, cx=400, cy=840)
    return glow_comp(img, l)

REV['flat'] = 1.1
def ecg(lt):  # heartbeat monitor goes flat
    img = BG.copy()
    l, ld = new_layer()
    x0, x1, y0, y1 = 80, 640, 560, 960
    ld.rounded_rectangle((x0 - 20, y0 - 20, x1 + 20, y1 + 20), radius=22, outline=WHITE, width=5)
    f = font(MONO, 34)
    ld.text((x0 + 10, y0 + 6), "NVIDIA", font=f, fill=WHITE)
    base = (y0 + y1) // 2 + 30
    flat = lt > REV['flat']
    head = x0 + ((lt * 380) % (x1 - x0))
    pts = []
    for x in range(x0, x1, 3):
        y = base
        if not flat or x < x0 + 1:
            ph = (x - x0 + lt * 380) % 190
            if 60 < ph < 70: y = base - 25
            elif 70 <= ph < 80: y = base + 30
            elif 80 <= ph < 92: y = base - 130
            elif 92 <= ph < 104: y = base + 60
            elif 104 <= ph < 112: y = base - 10
        pts.append((x, y))
    col = RED if flat else GREEN
    ld.line(pts, fill=col, width=6)
    if flat:
        bl = int((lt - REV['flat']) * 4) % 2 == 0
        if bl:
            tag(ld, W / 2, 1040, "FLATLINE", bg=RED, fg=(10, 10, 10), size=38)
    img = glow_comp(img, l, 16)
    if REV['flat'] <= lt < REV['flat'] + 0.12:
        img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (255, 70, 70, 90)))
    return img

def million(lt):  # chip glows, counter to 1,000,000
    img = BG.copy()
    l, ld = new_layer()
    k = ease(lt / 0.4)
    chip(ld, W // 2, 560, int(120 + 60 * k), GREEN, w=5)
    for i in range(12):
        a = i / 12 * 2 * math.pi
        r1, r2 = 140, 140 + 120 * k
        ld.line((W / 2 + r1 * math.cos(a), 560 + r1 * math.sin(a), W / 2 + r2 * math.cos(a), 560 + r2 * math.sin(a)),
                fill=GREEN, width=4)
    c = ease((lt - 0.2) / 1.3)
    n = int(1_000_000 * c)
    txt = f"{n:,}"
    f = font(MONO, 104 if n < 1_000_000 else 112)
    b = ld.textbbox((0, 0), txt, font=f)
    ld.text(((W - (b[2] - b[0])) / 2 - b[0], 800 - b[1]), txt, font=f, fill=GREEN if n >= 1_000_000 else WHITE)
    fs = font(FONT, 36)
    b = ld.textbbox((0, 0), "CHIPS SOLD", font=fs)
    ld.text(((W - (b[2] - b[0])) / 2 - b[0], 940 - b[1]), "CHIPS SOLD", font=fs, fill=(180, 180, 180))
    if lt > 1.6:
        tag(ld, W / 2, 1030, "IN 4 MONTHS", size=38)
    img = glow_comp(img, l, 18)
    if 1.5 <= lt < 1.62:
        img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (210, 255, 220, 100)))
    return img

def gamers_ai(lt):  # reuse controller -> network from s11
    S.P['s11_a'] = 0.0
    return S.s11(lt)

REV['crown'] = 3.4
STOCK_TAG = "#1 MOST VALUABLE COMPANY"
def stock(lt):  # NVDA chart rising to #1
    img = BG.copy()
    l, ld = new_layer()
    x0, x1, y0, y1 = 100, 640, 420, 980
    ld.line((x0, y0, x0, y1), fill=(120, 120, 120), width=3)
    ld.line((x0, y1, x1, y1), fill=(120, 120, 120), width=3)
    for gy in range(y0, y1, 80):
        ld.line((x0, gy, x1, gy), fill=(30, 30, 30), width=1)
    f = font(MONO, 34)
    ld.text((x0 + 14, y0 - 4), "NVDA", font=f, fill=WHITE)
    fs = font(FONT, 26)
    ld.text((x0 - 10, y1 + 14), "1999", font=fs, fill=(150, 150, 150))
    b = ld.textbbox((0, 0), "TODAY", font=fs)
    ld.text((x1 - (b[2] - b[0]), y1 + 14), "TODAY", font=fs, fill=(150, 150, 150))
    # curve: flat with wiggles, a dip, then exponential
    def yv(u):
        wig = 0.012 * math.sin(u * 40) + 0.008 * math.sin(u * 97)
        dip = -0.03 * math.exp(-((u - 0.45) / 0.04) ** 2)
        expo = (math.exp(6.2 * u) - 1) / (math.exp(6.2) - 1)
        return max(0, min(1, 0.03 + 0.92 * expo + wig + dip))
    prog = ease(lt / 2.8)
    N = 140
    pts = []
    for i in range(int(N * prog) + 1):
        u = i / N
        pts.append((x0 + (x1 - x0) * u, y1 - (y1 - y0 - 60) * yv(u)))
    if len(pts) > 1:
        fill_l = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        fd = ImageDraw.Draw(fill_l)
        fd.polygon(pts + [(pts[-1][0], y1), (x0, y1)], fill=(90, 255, 130, 34))
        img = Image.alpha_composite(img, fill_l)
        ld.line(pts, fill=GREEN, width=6, joint="curve")
        hx, hy = pts[-1]
        ld.ellipse((hx - 11, hy - 11, hx + 11, hy + 11), fill=GREEN)
    if lt > REV['crown']:
        kk = ease((lt - REV['crown']) / 0.25)
        tag(ld, W / 2, int(1060 + 30 * (1 - kk)), STOCK_TAG, size=34)
    img = glow_comp(img, l, 14)
    if REV['crown'] <= lt < REV['crown'] + 0.1:
        img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (210, 255, 220, 100)))
    return img

# ---------------- plan ----------------
def auto(groups, dur, lead=0.0):
    """groups: list of (list_of_words, big?) -> caption cues spread by word count."""
    wts = [sum(len(w[0].split()) for w in g[0]) + 0.6 for g in groups]
    tot = sum(wts)
    t = lead
    span = dur * 0.96 - lead
    out = []
    for g, w in zip(groups, wts):
        out.append((t, g[0], g[1]))
        t += span * w / tot
    return out

def C(*words, big=False):
    return (list(words), big)

PLAN = [
    ("h1", 2.0, h1, [C(Wt("THE MAN BEHIND")), C(Wt("THE"), G("AI BOOM"))]),
    ("h2", 2.8, S.s02, [C(Wt("USED TO SCRUB")), C(G("TOILETS"), big=True), C(Wt("AT A SCHOOL FOR")), C(R("TROUBLED KIDS"))]),
    ("ti", 1.3, title2, []),
    ("s01", 2.8, S.s01, [C(Wt("AT"), G("9"), Wt("YEARS OLD")), C(Wt("HIS PARENTS SENT HIM")), C(Wt("TO"), G("AMERICA"))]),
    ("sch", 4.8, school2, [C(Wt("HIS UNCLE THOUGHT")), C(Wt("HE'D FOUND A")), C(G("FANCY"), Wt("BOARDING SCHOOL")),
                           C(Wt("IT WAS A")), C(R("REFORM SCHOOL"), big=True), C(Wt("IN KENTUCKY"))]),
    ("s05", 2.7, S.s05, [C(Wt("HIS"), G("ROOMMATE")), C(Wt("WAS 17")), C(Wt("COVERED IN")), C(R("KNIFE SCARS"))]),
    ("s06", 3.8, S.s06, [C(Wt("EVERY SINGLE DAY")), C(Wt("THE 9-YEAR-OLD")), C(Wt("CLEANED THE")), C(G("BATHROOMS"), big=True),
                         C(Wt("HE"), G("NEVER"), Wt("COMPLAINED"))]),
    ("s08", 2.5, S.s08, [C(Wt("AT 15")), C(Wt("HE WAS WASHING"), G("DISHES")), C(Wt("AT"), G("DENNY'S"))]),
    ("s09", 5.2, S.s09, [C(Wt("THEN, AT 30")), C(Wt("HE SAT IN A")), C(G("DENNY'S"), Wt("BOOTH")), C(Wt("WITH TWO FRIENDS")),
                         C(Wt("AND STARTED A COMPANY")), C(G("NVIDIA"), big=True)]),
    ("s10", 5.1, S.s10, [C(Wt("THEIR FIRST CHIP?")), C(R("A DISASTER"), big=True), C(Wt("NOBODY WANTED IT")),
                         C(Wt("THEY WERE")), C(G("30"), Wt("DAYS")), C(Wt("FROM GOING")), C(R("BANKRUPT"), big=True)]),
    ("lay", 2.0, layoffs, [C(Wt("HE LAID OFF")), C(R("HALF"), Wt("THE COMPANY"))]),
    ("bet", 4.8, bet, [C(Wt("THEN HE BET")), C(G("EVERYTHING"), big=True), C(Wt("ON ONE LAST CHIP")), C(Wt("THEY COULDN'T EVEN")),
                       C(Wt("AFFORD TO")), C(R("TEST IT"))]),
    ("ecg", 2.2, ecg, [C(Wt("IF IT FAILED")), C(Wt("NVIDIA WAS")), C(R("DEAD"), big=True)]),
    ("mil", 2.6, million, [C(Wt("IT SOLD")), C(G("A MILLION"), big=True), C(Wt("IN FOUR MONTHS"))]),
    ("gai", 4.0, gamers_ai, [C(G("GAMERS")), C(Wt("MADE NVIDIA BIG")), C(Wt("BUT JENSEN SAW")), C(Wt("WHAT NOBODY ELSE DID")),
                             C(G("AI"), big=True)]),
    ("stk", 5.4, stock, [C(Wt("TODAY")), C(Wt("MOST OF THE WORLD'S")), C(G("AI")), C(Wt("RUNS ON HIS CHIPS")), C(Wt("NVIDIA BECAME")),
                         C(Wt("THE MOST VALUABLE")), C(G("COMPANY ON EARTH"))]),
    ("s12", 2.6, S.s12, [C(Wt("THAT"), G("DENNY'S"), Wt("BOOTH?")), C(Wt("IT HAS A")), C(G("PLAQUE"), Wt("NOW"))]),
    ("s13", 3.4, S.s13, [C(Wt("THE KID WHO")), C(Wt("CLEANED"), G("TOILETS")), C(Wt("NOW POWERS")), C(Wt("THE WORLD'S"), G("AI"), big=True)]),
    ("end", 1.6, S.s14, []),
]

def set_internal(durs):
    """shot-change points that depend on scene length (fractions of scene)."""
    REV['school'] = durs['sch'] * 0.54
    REV['untested'] = durs['bet'] * 0.5
    REV['flat'] = durs['ecg'] * 0.5
    REV['crown'] = durs['stk'] * 0.62
    S.P['s09_cut'] = durs['s09'] * 0.8
    S.P['s10_a'] = durs['s10'] * 0.55
    S.P['s10_crack'] = durs['s10'] * 0.55 * 0.35
    S.P['s10_b'] = durs['s10'] + 10
    S.P['s11_b'] = durs['gai'] * 0.75

def build(durs=None):
    durs = durs or {p[0]: p[1] for p in PLAN}
    set_internal(durs)
    scenes, t = [], 0.0
    for name, d0, fn, groups in PLAN:
        d = durs[name]
        caps = auto(groups, d) if groups else []
        scenes.append((name, t, t + d, fn, caps))
        t += d
    return scenes, t

SCENES, TOTAL = build()

def render(i):
    set_internal({s[0]: s[2] - s[1] for s in SCENES})
    name, st, en, fn, caps = SCENES[i]
    f0, f1 = round(st * FPS), round(en * FPS)
    sc = (name, en - st, fn, caps)
    tmp = f"v2_out/tmp_{name}.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k in range(f1 - f0):
        p.stdin.write(S.frame(sc, k / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, f"v2_out/{name}.mp4")
    return name

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "preview":
        tiles = []
        for name, st, en, fn, caps in SCENES:
            d = en - st
            for frac in (0.3, 0.85):
                tiles.append(S.frame((name, d, fn, caps), d * frac).resize((240, 427)))
        cols = 8
        rows = (len(tiles) + cols - 1) // cols
        sheet = Image.new("RGB", (240 * cols, 427 * rows))
        for i, t in enumerate(tiles):
            sheet.paste(t, ((i % cols) * 240, (i // cols) * 427))
        sheet.save("v2_sheet.png")
    elif mode == "full":
        os.makedirs("v2_out", exist_ok=True)
        from multiprocessing import Pool
        with Pool(os.cpu_count()) as pool:
            for n in pool.imap_unordered(render, range(len(SCENES))):
                print("done", n, flush=True)
        with open("v2_out/list.txt", "w") as f:
            for sc in SCENES:
                f.write(f"file '{sc[0]}.mp4'\n")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "v2_out/list.txt", "-c", "copy",
                        "jensen_huang_v2_draft.mp4"], check=True)
        print("TOTAL", TOTAL)
