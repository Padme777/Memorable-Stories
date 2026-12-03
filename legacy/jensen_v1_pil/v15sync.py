import os, sys, math, bisect, subprocess
from PIL import Image
import v4sync as B                      # helpers (syl, C, colors) + scene modules
from v4sync import v4, S, v2, REV, EV, syl, C, G, Wt, R
import v6vis as V
V.install()

SP, MAXGAP, TITLE = 1.2, 0.18, 1.8
PADA, PADB, LEAD = 0.03, 0.06, 0.12
VO = "/home/claude/vo4/vo.mp3"
DUR = 85.4726
BLANK = C(("", S.WHITE))
TITLE_PHRASE = (11.37, 12.18)          # "Jensen Huang."

def school_hook(lt):
    img = S.BG.copy()
    l, ld = S.new_layer()
    ld.ellipse((590, 400, 650, 460), outline=S.WHITE, width=4)
    S.ground_line(ld)
    S.building(ld, 140, 640, 440, 370, sign="KENTUCKY")
    walk = math.sin(lt * 9)
    x = 90 + min(lt, 2.2) * 75
    hands = V.stick(ld, x, S.GROUND, 0.6, arms=(0.25 + 0.15 * walk, -0.25), legs=(0.3 * walk, -0.3 * walk), look=0.5)
    S.suitcase(ld, hands[0][0], hands[0][1], 0.5)
    l = S.cam(l, 1 + lt * 0.05, cy=760)
    return S.glow_comp(img, l)

def ten_title(lt):
    return v2.title2(lt)

PLAN = [
    ("hookA", school_hook, 0.0, 2.75, [(0.0, 2.75, [C(Wt("A SCHOOL IN"), G("KENTUCKY")), C(Wt("ONCE MADE")), C(Wt("A 9-YEAR-OLD"))])]),
    ("hookB", V.toilets_daily, 2.75, 5.3, [(2.75, 3.67, [C(Wt("CLEAN THEIR"), R("TOILETS"))]),
                                         (3.84, 5.04, [C(Wt("EVERY SINGLE DAY"), big=True)])]),
    ("hookC", S.s13, 5.3, "title", [(5.64, 9.81, [C(Wt("THEY HAD NO IDEA")), C(Wt("THAT BOY WOULD")), C(Wt("ONE DAY BUILD")),
                                                  C(Wt("A"), G("TRILLION-DOLLAR"), big=True), C(G("COMPANY"), big=True)]),
                                    (10.38, 10.84, [C(Wt("HIS NAME?"), big=True)])]),
    ("ti", ten_title, "title", None, []),
    ("s01", V.airport, "after_title", 15.0, [(12.86, 14.76, [C(Wt("HIS PARENTS")), C(Wt("SENT HIM TO"), G("AMERICA"))])]),
    ("sch", v2.school2, 15.0, 19.1, [(15.19, 17.04, [C(Wt("HIS UNCLE THOUGHT")), C(Wt("IT WAS A")), C(G("BOARDING SCHOOL"))]),
                                    (17.52, 18.76, [C(Wt("IT WAS A")), C(R("REFORM SCHOOL"), big=True)])]),
    ("s08", V.dennys, 19.1, 23.8, [(19.41, 20.40, [C(Wt("HE"), G("NEVER"), Wt("COMPLAINED"))]), (20.89, 21.64, [C(Wt("AT 15"))]),
                                  (21.82, 23.54, [C(Wt("HE WAS WASHING"), G("DISHES")), C(Wt("AT"), G("DENNY'S"))])]),
    ("lag", v4.lag, 23.8, 30.66, [(24.04, 24.98, [C(Wt("BUT YEARS LATER"))]), (25.14, 26.07, [C(Wt("HE"), G("NOTICED"), Wt("SOMETHING"))]),
                                 (26.63, 28.52, [C(Wt("VIDEO GAMES")), C(Wt("WERE GOING"), G("3D"), big=True)]),
                                 (28.76, 30.48, [C(Wt("AND COMPUTERS")), C(R("COULDN'T KEEP UP"))])]),
    ("idea", v4.idea, 30.66, 34.17, [(30.84, 31.39, [C(Wt("HIS"), G("IDEA?"))]),
                                    (31.85, 33.92, [C(Wt("A CHIP MADE")), C(Wt("ONLY FOR")), C(G("GRAPHICS"), big=True)])]),
    ("s09", S.s09, 34.17, 38.0, [(34.42, 35.08, [C(Wt("AT 30"))]), (35.25, 36.29, [C(Wt("IN A"), G("DENNY'S"), Wt("BOOTH"))]),
                                (36.51, 37.71, [C(Wt("HE STARTED")), C(G("NVIDIA"), big=True)])]),
    ("flop", v4.flop, 38.0, 42.25, [(38.27, 39.62, [C(Wt("THE FIRST CHIP")), C(R("FLOPPED"), big=True)]),
                                   (40.02, 41.97, [C(Wt("THEY WERE")), C(G("30"), Wt("DAYS")), C(Wt("FROM"), R("BANKRUPTCY"))])]),
    ("bet", v4.bet2, 42.25, 45.28, [(42.51, 45.11, [C(Wt("HE BET")), C(G("EVERYTHING"), big=True), C(Wt("ON ONE LAST CHIP"))])]),
    ("mil", v2.million, 45.28, 47.7, [(45.45, 47.45, [C(Wt("IT SOLD")), C(G("A MILLION"), big=True), C(Wt("IN FOUR MONTHS"))])]),
    ("crazy", v4.crazy, 47.7, 51.0, [(47.95, 50.72, [C(Wt("THEN HE HAD")), C(Wt("AN IDEA")), C(Wt("EVERYONE CALLED")), C(R("CRAZY"), big=True)])]),
    ("math", v4.math_money, 51.0, 56.77, [(51.26, 53.84, [C(Wt("WHAT IF")), C(Wt("A GAMING CHIP")), C(Wt("COULD DO")), C(Wt("ANY KIND OF"), G("MATH?"))]),
                                         (54.35, 56.56, [C(Wt("HE POURED")), C(G("YEARS")), C(Wt("AND A"), G("FORTUNE")), C(Wt("INTO IT"))])]),
    ("inv", v4.investors, 56.77, 58.55, [(56.97, 58.33, [C(Wt("INVESTORS")), C(R("HATED IT"), big=True)])]),
    ("empty", v4.empty, 58.55, 61.3, [(58.77, 59.46, [C(Wt("FOR YEARS"))]), (59.64, 61.05, [C(Wt("ALMOST")), C(R("NOBODY USED IT"))])]),
    ("res", v4.research, 61.3, 68.95, [(61.54, 63.02, [C(Wt("THEN IN"), G("2012"))]),
                                      (63.25, 66.89, [C(Wt("RESEARCHERS")), C(Wt("TRAINED AN AI")), C(Wt("ON TWO NVIDIA")), C(G("GAMING CARDS"))]),
                                      (67.27, 68.70, [C(Wt("IT CRUSHED")), C(G("EVERYTHING"), big=True)])]),
    ("rev", v4.revolution, 68.95, 73.75, [(69.19, 71.20, [C(Wt("THE AI")), C(G("REVOLUTION"), big=True), C(Wt("HAD BEGUN"))]),
                                         (71.60, 73.49, [C(Wt("AND IT RAN ON")), C(G("JENSEN'S CHIPS"))])]),
    ("stk", v4.stock2, 73.75, 78.0, [(73.98, 74.39, [C(Wt("TODAY"))]),
                                    (74.61, 77.76, [C(Wt("NVIDIA IS")), C(Wt("ONE OF THE")), C(G("MOST VALUABLE")), C(Wt("COMPANIES ON EARTH"))])]),
    ("les", v4.lesson, 78.0, 85.47, [(78.24, 80.18, [C(Wt("SO NEXT TIME")), C(Wt("PEOPLE"), R("LAUGH")), C(Wt("AT YOUR IDEA"))]),
                                    (80.46, 80.95, [C(G("REMEMBER"))]), (81.44, 81.9, [BLANK])]),
    ("end", S.s14, "end", None, []),
]
EVENTS = {("sch", "school"): 17.85, ("lag", "lag_3d"): 26.63, ("lag", "lag_lag"): 28.9, ("idea", "idea_chip"): 31.85,
          ("crazy", "crazy_word"): 50.1, ("math", "math_years"): 54.35, ("res", "res_crush"): 67.27, ("rev", "rev_chip"): 72.3,
          ("stk", "crown"): 76.6, ("les", "les_freeze"): 80.46, ("les", "les_text"): 81.44, ("les", "les_until"): 84.46}

# ---- speech segments ----
sil = [tuple(map(float, l.split())) for l in open("/home/claude/vo4/sil.txt")]
segs, prev = [], 0.0
for a, b in sil:
    if a > prev + 0.05:
        segs.append((max(0.0, prev - PADA) if prev > 0 else 0.0, min(DUR, a + PADB)))
    prev = b
if prev < DUR - 0.05:
    segs.append((prev - PADA, DUR))
starts = [s for s, e in segs]
title_seg = max(i for i, (s, e) in enumerate(segs) if s <= TITLE_PHRASE[0] + 0.05)
base_gaps = []
for i in range(len(segs) - 1):
    base_gaps.append(TITLE if i == title_seg else min(MAXGAP, max(0.0, segs[i + 1][0] - segs[i][1])))
extra = [0.0] * len(base_gaps)
MIN_SCENE, CUT_EARLY = 2.4, 0.06

def gap_index(T):
    i = bisect.bisect_right(starts, T) - 1
    return i if (0 <= i < len(segs) - 1 and segs[i][1] <= T < segs[i + 1][0]) else None

def build():
    ost, pos = [], 0.0
    for i, (s, e) in enumerate(segs):
        ost.append(pos); pos += e - s
        if i < len(base_gaps): pos += base_gaps[i] + extra[i]
    def comp(T):
        i = bisect.bisect_right(starts, T) - 1
        if i < 0: return 0.0
        s, e = segs[i]
        if T <= e: return ost[i] + (T - s)
        g = (base_gaps[i] + extra[i]) if i < len(base_gaps) else 0
        return ost[i] + (e - s) + min(T - e, g)
    def bound(T):
        i = gap_index(T)
        return comp(T) if i is None else ost[i + 1] - CUT_EARLY
    out = lambda T: comp(T) / SP
    t_title_st = out(TITLE_PHRASE[0]) - 0.25
    t_title_en = (ost[title_seg] + segs[title_seg][1] - segs[title_seg][0] + TITLE) / SP
    scenes = []
    for name, fn, a, b, segl in PLAN:
        if a == "title":
            st, en = t_title_st, t_title_en
        elif a == "end":
            st = scenes[-1][2]; en = st + 1.6
        else:
            st = t_title_en if a == "after_title" else (bound(a) / SP if a > 0 else 0.0)
            en = t_title_st if b == "title" else bound(b) / SP
        a_num = a if isinstance(a, (int, float)) else -1
        caps = []
        for s0, s1, groups in segl:
            wts = [sum(syl(w[0]) for w in g[0]) + 0.4 for g in groups]
            tot, cum = sum(wts), 0.0
            for k, (g, w) in enumerate(zip(groups, wts)):
                T = s0 + (s1 - s0) * cum / tot
                t = out(T) - st - (LEAD if (k > 0 or s0 > a_num + 0.05) else 0)
                caps.append((max(0.0, t), g[0], g[1])); cum += w
        scenes.append([name, st, en, fn, caps, b if isinstance(b, (int, float)) else None])
    for i in range(1, len(scenes)):
        d = scenes[i][1] - scenes[i - 1][2]
        if abs(d) > 1e-6:
            scenes[i][4] = [(max(0.0, c[0] + d),) + tuple(c[1:]) for c in scenes[i][4]]
            scenes[i][1] = scenes[i - 1][2]
    return scenes, out, ost

for _ in range(4):
    scenes, out_t, ost = build()
    changed = False
    for name, st, en, fn, caps, b in scenes:
        if name in ("ti", "end") or b is None: continue
        if en - st < MIN_SCENE - 1e-3:
            gi = gap_index(b)
            if gi is not None:
                extra[gi] += (MIN_SCENE - (en - st)) * SP; changed = True
    if not changed: break
scenes, out_t, ost = build()
TOTAL = scenes[-1][2]
SCN = {s[0]: s for s in scenes}
def rel(name, T): return out_t(T) - SCN[name][1]
for (sc, key), T in EVENTS.items():
    EV[key] = rel(sc, T)
REV['school'] = EV['school']; REV['crown'] = EV['crown']
S.P['s09_cut'] = rel("s09", 37.1) - 0.5
S.P['s10_crack'] = rel("flop", 39.1)
S.P['s10_a'] = rel("flop", 40.02) - 0.08
S.P['s10_b'] = 99
V.AGE15[0] = rel("s08", 20.89) - 0.1
LAST_VOICE = out_t(85.31)

def frame_of(i, lt):
    name, st, en, fn, caps, b = scenes[i]
    return S.frame((name, en - st, fn, caps), lt)

def render(i):
    name, st, en, fn, caps, b = scenes[i]
    f0, f1 = round(st * S.FPS), round(en * S.FPS)
    tmp = f"v15_out/tmp_{name}.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{S.W}x{S.H}", "-r", str(S.FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k in range(f1 - f0):
        p.stdin.write(frame_of(i, k / S.FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, f"v15_out/{name}.mp4")
    return name

def build_audio():
    parts, labels = [], []
    for i, (s, e) in enumerate(segs):
        parts.append(f"[0:a]atrim={s:.4f}:{e:.4f},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=mono[p{i}]")
        labels.append(f"[p{i}]")
        if i < len(base_gaps):
            g = base_gaps[i] + extra[i]
            if g > 0:
                parts.append(f"anullsrc=r=44100:cl=mono,atrim=0:{g:.4f}[g{i}]"); labels.append(f"[g{i}]")
    fc = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(labels)}:v=0:a=1,atempo={SP},apad=whole_dur={TOTAL:.3f}[out]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VO, "-filter_complex", fc, "-map", "[out]", "-c:a", "aac", "-b:a", "192k",
                    "v15_out/voice.m4a"], check=True)

if __name__ == "__main__":
    os.makedirs("v15_out", exist_ok=True)
    if sys.argv[1] == "info":
        for name, st, en, fn, caps, b in scenes:
            print(f"{name:6s} {st:6.2f} {en - st:5.2f}s", [(round(c[0] + st, 2), " ".join(w[0] for w in c[1])) for c in caps][:2])
        print("TOTAL", round(TOTAL, 2), "last voice", round(LAST_VOICE, 2), "crush", round(SCN['res'][1] + EV['res_crush'], 2))
    elif sys.argv[1] == "preview":
        names = sys.argv[2].split(","); fr = [float(x) for x in sys.argv[3].split(",")]
        tiles = []
        for i, sc in enumerate(scenes):
            if sc[0] in names:
                for f in fr: tiles.append(frame_of(i, (sc[2] - sc[1]) * f).resize((300, 533)))
        cols = min(6, len(tiles)); rows = (len(tiles) + cols - 1) // cols
        sh = Image.new("RGB", (300 * cols, 533 * rows))
        for k, t in enumerate(tiles): sh.paste(t, ((k % cols) * 300, (k // cols) * 533))
        sh.save("v15_sheet.png")
    else:
        build_audio()
        from multiprocessing import Pool
        with Pool(os.cpu_count()) as pool:
            for n in pool.imap_unordered(render, range(len(scenes))): print("done", n, flush=True)
        with open("v15_out/list.txt", "w") as f:
            for sc in scenes: f.write(f"file '{sc[0]}.mp4'\n")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "v15_out/list.txt", "-c", "copy",
                        "v15_out/video.mp4"], check=True)
        print("TOTAL", TOTAL)
