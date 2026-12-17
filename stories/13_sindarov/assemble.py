# Cut the VO by line (from word alignment), cap the gaps, then tempo-fit to TARGET words/second.
# usage: python3 assemble.py [target_wps]   -> vo.mp3 (+ vo_lines.json with the new line times)
import json,subprocess,sys
W=json.load(open('words.json')); target=float(sys.argv[1]) if len(sys.argv)>1 else 3.75
GAPS={6:0.40,7:0.30,8:0.28}; GAP=0.14; PRE=0.04; POST=0.06; nwords=sum(len(l) for l in W)
parts=[(max(0,l[0][1]-PRE),l[-1][2]+POST) for l in W]
dur=sum(b-a for a,b in parts)+sum(GAPS.get(i,GAP) for i in range(len(parts)-1))
import os; tempo=float(os.environ['TEMPO']) if 'TEMPO' in os.environ else dur/(nwords/target); print(f'cut length {dur:.2f}s -> tempo x{tempo:.3f} -> {dur/tempo:.2f}s')
f=[];lab=[]
for i,(a,b) in enumerate(parts):
  f.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={b-a-0.015:.3f}:d=0.015[s{i}]")
  lab.append(f"[s{i}]")
  if i<len(parts)-1: f.append(f"anullsrc=r=44100:cl=mono,atrim=0:{GAPS.get(i,GAP)}[g{i}]"); lab.append(f"[g{i}]")
f.append(''.join(lab)+f"concat=n={len(lab)}:v=0:a=1,aformat=sample_rates=44100:channel_layouts=mono,atempo={tempo:.4f},loudnorm=I=-16:TP=-1.5[out]")
subprocess.run(['ffmpeg','-y','-v','error','-i','vo_raw.mp3','-filter_complex',';'.join(f),'-map','[out]','-ar','44100','-b:a','192k','vo.mp3'],check=True)
t=0;out=[]
for i,(a,b) in enumerate(parts):
  out.append([[w,(t+(s-a))/tempo,(t+(e-a))/tempo] for w,s,e in W[i]]); t+=(b-a)+GAPS.get(i,GAP)
json.dump(out,open('vo_words.json','w'))
print('done', subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','vo.mp3'],capture_output=True,text=True).stdout.strip())
