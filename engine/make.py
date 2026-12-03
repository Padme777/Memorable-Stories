"""One command, whole pipeline:
    python3 engine/make.py stories/<name> [--cut yt|long] [--song path.mp3] [--flat] [--no-music] [--skip-render]

Steps: variety check -> render scenes -> loop bridge -> audio mix -> final mux (loudnorm -14 LUFS)
       -> QC report. Output: stories/<name>/out/<cut>/final_<name>_<cut>.mp4 + qc_report.md
"""
import os, sys, subprocess, argparse
HERE = os.path.dirname(os.path.abspath(__file__))

ap = argparse.ArgumentParser()
ap.add_argument("story"); ap.add_argument("--cut", default="yt")
ap.add_argument("--song"); ap.add_argument("--flat", action="store_true"); ap.add_argument("--no-music", action="store_true")
ap.add_argument("--skip-render", action="store_true"); ap.add_argument("--force", action="store_true", help="ignore a failed variety check")
a = ap.parse_args()

story = os.path.abspath(a.story); name = os.path.basename(story)
env = dict(os.environ, MS_STORY=story, CUT=a.cut)
if a.song: env["SONG"] = a.song
if a.flat: env["FLAT"] = "1"
if a.no_music: env["NO_MUSIC"] = "1"
def run(*args): print("$", " ".join(args), flush=True); subprocess.run(args, env=env, check=True)
py = sys.executable

r = subprocess.run([py, f"{HERE}/variety.py", story], env=env)
if r.returncode != 0 and not a.force: sys.exit("variety check failed - change the video (or pass --force)")

out = os.path.join(story, "out", a.cut)
if not a.skip_render:
    run(py, f"{HERE}/render.py", "render")
    run(py, f"{HERE}/render.py", "bridge")
run(py, f"{HERE}/audio.py")
with open(f"{out}/final_list.txt", "w") as f:
    f.write("file 'scenes.mp4'\nfile 'bridge.mp4'\n")
run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{out}/final_list.txt", "-c", "copy", f"{out}/video_only.mp4")
final = f"{out}/final_{name}_{a.cut}.mp4"
run("ffmpeg", "-v", "error", "-y", "-i", f"{out}/video_only.mp4", "-i", f"{out}/mix.wav",
    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=false", "-ar", "48000",
    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", final)
run(py, f"{HERE}/qc.py", final, "--out", out)
print("\nFINAL:", final)
