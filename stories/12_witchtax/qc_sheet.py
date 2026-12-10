# Contact sheet of rendered shot clips (6 frames each) -> /tmp/v.png.   python3 qc_sheet.py 1 2 16 ...
import sys, subprocess, os
from PIL import Image
shots = sys.argv[1:]; W, H = 120, 213; N = 6
S = Image.new('RGB', (N * (W + 3), len(shots) * (H + 3)), 'white')
for r, s in enumerate(shots):
    f = f'/mnt/user-data/uploads/renders/12/shot{s}.mp4'
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
    for i in range(N):
        t = d * (0.04 + 0.92 * i / (N - 1)); out = f'/tmp/sh_{s}_{i}.png'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', f, '-frames:v', '1', '-vf', f'scale={W}:{H}', out])
        S.paste(Image.open(out), (i * (W + 3), r * (H + 3)))
S.save('/tmp/v.png'); print('ok')
