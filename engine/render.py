"""Generic renderer. Usage (from anywhere):
    MS_STORY=stories/<name> CUT=yt python3 engine/render.py info|sheet|still|render|only|bridge|hook

The story folder supplies story.py (PLAN, EVR, BASE, CAPS, THEME, META ...) and scenes.py
(SCENES = {name: fn(cv, t, D, E)}). Camera and scene transitions come from the theme
(override per scene with story.CAMERA / story.TRANSITION dicts).
"""
import sys, os, subprocess, math
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import numpy as np, skia
from PIL import Image
import sync as Y
from lib import *
import lib as L
ST = Y.ST
import scenes as SC

CUT = os.environ.get("CUT", "yt")
OUT = os.path.join(Y.OUT_ROOT, CUT); os.makedirs(OUT, exist_ok=True)
CUT_EARLY = 0.06
RES = int(os.environ.get("RES", "1080"))      # output height 1920 (RES=1080) or 1280 (RES=720); drawing stays in 720x1280 units
SS = RES / 720
OW, OH = round(W * SS), round(H * SS)
PLAN = ST.PLAN
T = Y.Timeline(CUT, getattr(ST, "MIN_SCENE", 2.2), [s for _, s in PLAN])
RAWW = Y.raw_caption_words()
S = Y.SEGS

def wt(word, seg):
    """raw time of a caption word inside segment seg (for event timing)"""
    a, b = S[seg][0] - 0.1, S[seg][1] + 0.1
    for t0, lines in RAWW:
        for ln in lines:
            for w, k, t in ln:
                if w == word and a <= t <= b: return t
    raise KeyError(f"caption word {word!r} not found in segment {seg}")

EVR = ST.EVR(wt, S) if callable(getattr(ST, "EVR", None)) else getattr(ST, "EVR", {})

scenes = []
for i, (name, seg) in enumerate(PLAN):
    st = 0.0 if i == 0 else T.out_seg_start(seg) - CUT_EARLY
    scenes.append([name, st, None])
for i in range(len(scenes) - 1): scenes[i][2] = scenes[i + 1][1]
scenes[-1][2] = T.voice_end() + getattr(ST, "TAIL", 0.35)
TOTAL_SCENES = scenes[-1][2]
EVENTS = {}
for name, st, en in scenes:
    EVENTS[name] = {k: T.out(v) - st for k, v in EVR.get(name, {}).items()}

CAPS = T.captions()
for seg in getattr(ST, "HIDE_CAPS_AT_SEG", []):          # e.g. hide "HIS NAME?" when the name card lands
    CAPS.append((T.out(S[seg][0]) - 0.05, []))
CAPS.sort(key=lambda g: g[0])

BASE = getattr(ST, "BASE", {})
CAMERA = getattr(ST, "CAMERA", {})
TRANS = getattr(ST, "TRANSITION", {})
TR_LEN = float(getattr(ST, 'TR_LEN', 0.24))

def _camera(cv, i, name, lt, D):
    bz, px, py = BASE.get(name, (1.0, 360, 760))
    mode = CAMERA.get(name, TH["camera"]); u = ease(lt / D)
    if mode == "static": z, dx, dy, rot = bz, 0, 0, 0
    elif mode == "drift":
        sgn = 1 if i % 2 == 0 else -1
        z, dx, dy, rot = bz * 1.04, sgn * (30 - 60 * u), 0, 0
    elif mode == "handheld":
        z = bz * 1.03
        dx = 4 * math.sin(lt * 1.7) + 2.5 * math.sin(lt * 4.3 + 1)
        dy = 3 * math.sin(lt * 1.3 + 2) + 2 * math.sin(lt * 3.7)
        rot = 0.35 * math.sin(lt * 0.9)
    else: z, dx, dy, rot = bz * (1.0 + 0.055 * u), 0, 0, 0        # push
    mode_t = TRANS.get(name, TH["transition"]) if i > 0 else "cut"
    if mode_t == "punch" and lt < TR_LEN: z *= 1 + 0.14 * (1 - ease_out(lt / TR_LEN))
    cv.translate(px + dx, py + dy); cv.rotate(rot); cv.scale(z, z); cv.translate(-px, -py)
    return mode_t

def _transition_clip(cv, mode_t, lt):
    """clip the new scene while it is revealed (wipe / iris). returns True if a clip is active."""
    if lt >= TR_LEN: return False
    k = ease_out(lt / TR_LEN)
    if mode_t == "wipe":
        cv.save(); cv.clipRect(skia.Rect.MakeLTRB(0, 0, W * k, H)); return True
    if mode_t == "iris":
        p = skia.Path(); p.addCircle(W / 2, H * .5, 30 + 900 * k)
        cv.save(); cv.clipPath(p, doAntiAlias=True); return True
    return False

def _transition_over(cv, mode_t, lt):
    if lt >= TR_LEN: return
    k = lt / TR_LEN
    if mode_t == "flash":
        cv.drawRect(skia.Rect.MakeWH(W, H), paint(LIGHT, 210 * (1 - ease_out(k)) ** 2))
    elif mode_t == "wipe":
        x = W * ease_out(k); cv.drawRect(skia.Rect.MakeLTRB(x - 10, 0, x, H), paint(ACC, 255 * (1 - k)))
    elif mode_t == "iris":
        cv.drawCircle(W / 2, H * .5, 30 + 900 * ease_out(k), paint(ACC, 255 * (1 - k), 8))

def draw_scene(cv, i, lt):
    name, st, en = scenes[i]; D = en - st
    if hasattr(ST, "before_frame"): ST.before_frame(name, lt)
    background(cv)
    cv.save()
    mode_t = _camera(cv, i, name, lt, D)
    SC.SCENES[name](cv, lt, D, EVENTS[name])
    cv.restore()
    return mode_t

def frame(i, lt):
    name, st, en = scenes[i]
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.scale(SS, SS)
    mode_t = TRANS.get(name, TH["transition"]) if i > 0 else "cut"
    clipped = False
    if mode_t == "slide" and lt < TR_LEN:
        # newspaper page push: outgoing scene slides up, new scene rises from below (both fully drawn)
        k = 1 - (1 - min(1, lt / TR_LEN)) ** 2.4
        pname, pst, pen = scenes[i - 1]; pD = pen - pst
        if hasattr(ST, "before_frame"): ST.before_frame(pname, pD)
        cv.save(); cv.translate(0, -H * k)
        background(cv); cv.save(); _camera(cv, i - 1, pname, pD, pD)
        SC.SCENES[pname](cv, pD - 1 / FPS, pD, EVENTS[pname]); cv.restore(); cv.restore()
        cv.save(); cv.translate(0, H * (1 - k))
        cv.drawRect(skia.Rect.MakeLTRB(0, -14, W, 0), paint((0, 0, 0), 120, blur=8))
        draw_scene(cv, i, lt); cv.restore()
        vignette(cv); captions(cv, st + lt, CAPS)
        return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3]
    if mode_t in ("wipe", "iris") and lt < TR_LEN:
        # keep the OUTGOING scene's last frame under the wipe (drawing only the theme background here
        # made a one-frame flash of bg colour at every wipe)
        pname, pst, pen = scenes[i - 1]; pD = pen - pst
        if hasattr(ST, "before_frame"): ST.before_frame(pname, pD)
        background(cv); cv.save(); _camera(cv, i - 1, pname, pD, pD)
        SC.SCENES[pname](cv, pD - 1 / FPS, pD, EVENTS[pname]); cv.restore()
        clipped = _transition_clip(cv, mode_t, lt)
    draw_scene(cv, i, lt)
    if clipped: cv.restore()
    vignette(cv)
    if i > 0: _transition_over(cv, mode_t, lt)
    captions(cv, st + lt, CAPS)
    return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3]

MB = int(os.environ.get("MB", getattr(ST, "MB", 1)))         # motion-blur sub-frames (180-degree shutter)
SHUTTER = float(os.environ.get("SHUTTER", "0.5"))
MB_HI = int(os.environ.get("MB_HI", "16"))
def _mb(i, lt, n):
    acc = None
    for k in range(n):
        off = ((k + 0.5) / n - 0.5) * SHUTTER / FPS
        f = frame(i, max(0.0, lt + off)).astype(np.float32)
        acc = f if acc is None else acc + f
    return acc / n

def frame_mb(i, lt):
    """motion blur: average sub-frames over the shutter. Adaptive: if the frame moves a lot (slides, slams),
    re-render with MB_HI sub-frames so fast motion is a smooth streak, not stepped ghost copies."""
    if MB <= 1: return frame(i, lt)
    a = frame(i, max(0.0, lt - SHUTTER / FPS / 2)).astype(np.float32)
    b = frame(i, max(0.0, lt + SHUTTER / FPS / 2 - 1e-4)).astype(np.float32)
    motion = float(np.abs(a[::4, ::4] - b[::4, ::4]).mean())
    n = MB_HI if motion > 2.5 else MB
    return (_mb(i, lt, n) + 0.5).astype(np.uint8)

def _ffmpeg_writer(path):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)

def render(i):
    name, st, en = scenes[i]
    f0, f1 = round(st * FPS), round(en * FPS)
    tmp = f"{OUT}/tmp_{i:02d}.mp4"
    p = _ffmpeg_writer(tmp)
    for k in range(f1 - f0):
        p.stdin.write(np.ascontiguousarray(frame_mb(i, (f0 + k) / FPS - st)).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, f"{OUT}/s{i:02d}.mp4")
    return name

def tiles_sheet(tiles, path, cols=6):
    cols = min(cols, len(tiles)); rows = (len(tiles) + cols - 1) // cols
    sh = Image.new("RGB", (270 * cols, 480 * rows))
    for k, t in enumerate(tiles): sh.paste(t, ((k % cols) * 270, (k // cols) * 480))
    sh.save(path)

def sheet(names, fracs, path):
    tiles = []
    for i, (name, st, en) in enumerate(scenes):
        if name in names or names == ["all"]:
            for f in fracs: tiles.append(Image.fromarray(frame(i, (en - st) * f)).resize((270, 480), Image.LANCZOS))
    tiles_sheet(tiles, path)

def frame_at(t):
    for i, (name, st, en) in enumerate(scenes):
        if st <= t < en: return frame(i, t - st)
    return frame(len(scenes) - 1, scenes[-1][2] - scenes[-1][1] - 1 / FPS)

# ---------------- 1s loop bridge: brand flash that walks back into frame 0 ----------------
BRAND = (255, 150, 50)      # brand constant: campfire orange (channel icon)
ICON = None
def bridge_frame(lt):
    global ICON
    if ICON is None:
        ip = os.path.join(ASSETS, "channel_icon.png")
        ICON = skia.Image.open(ip) if os.path.exists(ip) else False
    E_ = T.END; tl = lt - E_                     # opening scene time runs -E_ .. 0
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.scale(SS, SS)
    name, st, en = scenes[0]; D = en - st
    if hasattr(ST, "before_frame"): ST.before_frame(name, tl)
    background(cv)
    bz, px, py = BASE.get(name, (1.0, 360, 760))
    cv.save(); cv.translate(px, py); cv.scale(bz, bz); cv.translate(-px, -py)
    SC.SCENES[name](cv, tl, D, EVENTS[name])
    cv.restore()
    vignette(cv)
    a = clamp(lt / 0.12) * (1 - clamp((lt - (E_ - 0.32)) / 0.2))
    if a > 0:
        cv.saveLayerAlpha(None, int(255 * a))
        cv.drawRect(skia.Rect.MakeWH(W, H), paint((6, 4, 10), 150))
        sc = ease_back(lt / 0.3)
        cv.save(); cv.translate(360, 560); cv.scale(sc, sc)
        cv.drawCircle(0, 0, 150, paint(BRAND, 120, blur=40))
        if ICON:
            cv.save(); pth = skia.Path(); pth.addCircle(0, 0, 120); cv.clipPath(pth, doAntiAlias=True)
            cv.drawImageRect(ICON, skia.Rect.MakeLTRB(-120, -120, 120, 120), skia.SamplingOptions(skia.FilterMode.kLinear)); cv.restore()
        cv.drawCircle(0, 0, 124, paint(BRAND, 255, 6))
        cv.restore()
        text(cv, "MEMORABLE", 360, 790, 64, (245, 240, 230))
        text(cv, "STORIES", 360, 862, 64, BRAND, glow=14)
        pill(cv, "FOLLOW FOR MORE STORIES", 360, 975, 32, c=BRAND, txt_c=(20, 10, 6), k=(lt - 0.08) / 0.3)
        cv.restore()
    if lt > E_ - 0.2: captions(cv, 0.0, CAPS)    # the opening caption lands = frame 0 of the next loop
    return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3]

def render_bridge(path):
    n = round(T.END * FPS)
    p = _ffmpeg_writer(path)
    for k in range(n): p.stdin.write(np.ascontiguousarray(bridge_frame(k / FPS)).tobytes())
    p.stdin.close(); p.wait()

def concat_scenes():
    with open(f"{OUT}/list.txt", "w") as f:
        for i in range(len(scenes)): f.write(f"file 's{i:02d}.mp4'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-c", "copy", f"{OUT}/scenes.mp4"], check=True)

def make_voice():
    if Y.MODE == "voice":
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", Y.VO, "-filter_complex", T.audio_filter(), "-map", "[out]", "-ar", "44100", f"{OUT}/voice.wav"], check=True)
    else:   # text mode: silent voice track of the right length
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", f"{TOTAL_SCENES:.3f}", f"{OUT}/voice.wav"], check=True)

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "info"
    if cmd == "info":
        print(f"story={os.path.basename(Y.STORY_DIR)} mode={Y.MODE} cut={CUT} theme={TH['name']} "
              f"bg={TH['bg_style']} caps={TH['cap_style']} camera={TH['camera']} transition={TH['transition']}")
        for name, st, en in scenes: print(f"  {name:12s} {st:6.2f} {en - st:5.2f}", {k: round(v, 2) for k, v in EVENTS[name].items()})
        print("TOTAL scenes", round(TOTAL_SCENES, 2), "+ end", T.END)
    elif cmd == "sheet":       # sheet all 0.2,0.6 out.png
        sheet(sys.argv[2].split(","), [float(x) for x in sys.argv[3].split(",")], sys.argv[4])
    elif cmd == "hook":        # first 3 s every 0.25 s: the frames that decide the swipe
        tiles_sheet([Image.fromarray(frame_at(k * 0.25)).resize((270, 480), Image.LANCZOS) for k in range(12)], sys.argv[2] if len(sys.argv) > 2 else f"{OUT}/hook_sheet.png")
    elif cmd == "still":
        i = [s[0] for s in scenes].index(sys.argv[2])
        Image.fromarray(frame(i, float(sys.argv[3]))).save(sys.argv[4])
    elif cmd == "bridge":
        render_bridge(f"{OUT}/bridge.mp4")
    elif cmd == "only":
        for i in map(int, sys.argv[2].split(",")): render(i); print("re", i)
        concat_scenes()
    elif cmd == "render":
        from multiprocessing import Pool
        with Pool(os.cpu_count()) as pool:
            for n in pool.imap_unordered(render, range(len(scenes))): print("done", n, flush=True)
        concat_scenes(); make_voice()
        print("ok", round(TOTAL_SCENES, 2))
