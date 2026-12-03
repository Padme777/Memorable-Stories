"""Automatic QC for any finished Short (yours or a competitor's).
    python3 engine/qc.py video.mp4 [--out folder]

Checks the things the analytics told us matter: first frame (motion + sound), hook sheet,
length, loudness, dead/static stretches, end card length, loop seam, cut rhythm.
Writes qc_report.md + hook_sheet.png + overview_sheet.png and prints a summary.
"""
import sys, os, subprocess, json, re, argparse
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--out"); ap.add_argument("--name")
a = ap.parse_args()
V = a.video; OUT = a.out or os.path.splitext(V)[0] + "_qc"; os.makedirs(OUT, exist_ok=True)
NAME = a.name or os.path.basename(V)

def probe():
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", V], capture_output=True, text=True).stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    has_a = any(s["codec_type"] == "audio" for s in j["streams"])
    n, d = map(int, v["r_frame_rate"].split("/"))
    return float(j["format"]["duration"]), int(v["width"]), int(v["height"]), n / d, has_a

DUR, VW, VH, FPS, HAS_A = probe()

def frames(fps, w=90, h=160, gray=True):
    pf = "gray" if gray else "rgb24"; ch = 1 if gray else 3
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", V, "-vf", f"fps={fps},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", pf, "-"], capture_output=True).stdout
    arr = np.frombuffer(raw, np.uint8)
    return arr.reshape(-1, h, w) if gray else arr.reshape(-1, h, w, ch)

def sheet(times, path, cols=6, label=True):
    tiles = []
    for t in times:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", V, "-frames:v", "1", "-vf", "scale=270:480", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(raw) == 270 * 480 * 3: tiles.append((t, Image.frombytes("RGB", (270, 480), raw)))
    cols = min(cols, len(tiles)); rows = (len(tiles) + cols - 1) // cols
    sh = Image.new("RGB", (270 * cols, 480 * rows))
    from PIL import ImageDraw
    for k, (t, im) in enumerate(tiles):
        if label:
            d = ImageDraw.Draw(im); d.rectangle((0, 450, 80, 480), fill=(0, 0, 0)); d.text((6, 456), f"{t:.2f}s", fill=(255, 255, 0))
        sh.paste(im, ((k % cols) * 270, (k // cols) * 480))
    sh.save(path)

res = []   # (status, check, value, target, note)
def add(ok, check, value, target, note=""):
    if ok is not None: ok = bool(ok)
    res.append(("PASS" if ok is True else "WARN" if ok is None else "FAIL", check, value, target, note))

# 1. length
add(True if 30 <= DUR <= 50 else None if DUR <= 60 else False, "Length", f"{DUR:.1f}s", "35-50s for Shorts",
    "shorter videos finish more often" if DUR > 50 else "")
# 2. resolution
add(True if (VW, VH) == (1080, 1920) else None, "Resolution", f"{VW}x{VH} @ {FPS:.0f}fps", "1080x1920, 30fps",
    "720p works but looks soft on big phones" if VH < 1920 else "")

# 3-4. audio: first frame + loudness
if HAS_A:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", V, "-t", "0.12", "-ac", "1", "-ar", "44100", "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    db0 = 20 * np.log10(np.sqrt(np.mean(x.astype(np.float64) ** 2)) + 1e-9) if len(x) else -120
    add(db0 > -40, "Sound in the first 0.12s", f"{db0:.0f} dBFS", "louder than -40 dBFS", "silent first frame = easy swipe" if db0 <= -40 else "")
    log = subprocess.run(["ffmpeg", "-nostats", "-i", V, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", log); TP = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", log)
    if I:
        lufs = float(I[-1]); add(abs(lufs + 14) <= 2, "Integrated loudness", f"{lufs:.1f} LUFS", "-14 LUFS (+-2)")
    if TP:
        tp = float(TP[-1]); add(tp <= -0.5, "True peak", f"{tp:.1f} dBTP", "<= -1 dBTP")
else:
    add(False, "Audio track", "none", "voice/music from frame 0")

# 5-8. motion analysis at 10 fps
F = frames(10).astype(np.float32)
diff = np.abs(np.diff(F, axis=0)).mean(axis=(1, 2))          # per 0.1s
def first_move():
    for k, d in enumerate(diff):
        if d > 1.5: return (k + 1) / 10
    return None
fm = first_move()
add(fm is not None and fm <= 0.5, "First visible motion", f"{fm:.1f}s" if fm is not None else "never", "<= 0.5s",
    "a static first second is where most viewers leave" if not fm or fm > 0.5 else "")
# static stretches (rolling 1s window with almost no change)
win = np.convolve(diff, np.ones(10) / 10, mode="valid")
static = win < 0.6
runs, cur, start = [], 0, 0
for k, s in enumerate(static):
    if s:
        if cur == 0: start = k
        cur += 1
    elif cur: runs.append((start / 10, (start + cur + 9) / 10)); cur = 0
if cur: runs.append((start / 10, (start + cur + 9) / 10))
longest = max(runs, key=lambda r: r[1] - r[0]) if runs else None
ld = (longest[1] - longest[0]) if longest else 0.0
add(ld < 2.0, "Longest near-static stretch", f"{ld:.1f}s" + (f" at {longest[0]:.1f}s" if longest else ""), "< 2s", "nothing moving = attention drops")
# end card: static tail
tail = 0.0
for d in diff[::-1]:
    if d < 0.8: tail += 0.1
    else: break
add(tail <= 1.2, "Static ending", f"{tail:.1f}s", "<= 1s", "a long logo card kills completion and loops" if tail > 1.2 else "")
# loop seam
seam = float(np.abs(F[0] - F[-1]).mean())
add(seam < 12, "Loop seam (first vs last frame)", f"{seam:.1f}", "< 12 (lower = smoother loop)", "the last frame should flow into the first" if seam >= 12 else "")
# cut rhythm: big jumps
cuts = [(k + 1) / 10 for k, d in enumerate(diff) if d > 12]
merged = []
for c in cuts:
    if not merged or c - merged[-1] > 0.35: merged.append(c)
gaps = np.diff([0.0] + merged + [DUR]) if merged else np.array([DUR])
add(True if gaps.max() <= 6 else None, "Hard cuts", f"{len(merged)} cuts, longest shot {gaps.max():.1f}s", "a new visual every 1.5-2.5s, no shot > 6s",
    "motion inside long shots counts too - see static check")
# activity per second (for the report)
act = [float(diff[i * 10:(i + 1) * 10].mean()) for i in range(int(len(diff) / 10))]

sheet([k * 0.25 for k in range(12)], f"{OUT}/hook_sheet.png")
step = max(1.0, DUR / 18)
sheet([k * step for k in range(int(DUR / step) + 1)][:18], f"{OUT}/overview_sheet.png")

fails = sum(r[0] == "FAIL" for r in res); warns = sum(r[0] == "WARN" for r in res)
with open(f"{OUT}/qc_report.md", "w") as f:
    f.write(f"# QC report: {NAME}\n\n**{len(res) - fails - warns} pass, {warns} warn, {fails} fail**\n\n")
    f.write("| | Check | Value | Target | Note |\n|---|---|---|---|---|\n")
    for s, c, v, t, n in res: f.write(f"| {s} | {c} | {v} | {t} | {n} |\n")
    f.write("\n## Activity per second (0 = frozen)\n\n```\n")
    for i, v in enumerate(act): f.write(f"{i:3d}s {'#' * min(60, int(v * 4))} {v:.1f}\n")
    f.write("```\n\n## Manual checks (look at hook_sheet.png)\n\n"
            "- [ ] The full hook line is readable by 0.5s\n- [ ] Caption letters >= 5% of frame height\n"
            "- [ ] No text in the bottom 20% or right 15% (platform buttons)\n- [ ] Name/payoff is held until the last 5-8s (or the structure is deliberately different)\n"
            "- [ ] Every fact on screen is in the source list\n- [ ] Custom cover exported\n")
print(f"QC {NAME}: {len(res) - fails - warns} pass, {warns} warn, {fails} fail  ->  {OUT}/qc_report.md")
for s, c, v, t, n in res: print(f"  {s:4s}  {c:34s} {v:28s} target {t}")
