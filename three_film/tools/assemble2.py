import json,subprocess,re
def segs_of(f,dur):
    out=subprocess.run(["ffmpeg","-hide_banner","-i",f,"-af","silencedetect=n=-35dB:d=0.2","-f","null","-"],capture_output=True,text=True).stderr
    st=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",out)];en=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",out)]
    s=[];t=0
    for a,b in zip(st,en):
        if a>t+0.05:s.append((t,a))
        t=b
    if dur>t+0.05:s.append((t,dur))
    return s
narr=segs_of("narr.mp3",74.684); ex=segs_of("exec.mp3",7.706); bu=segs_of("buyer2.mp3",1.88)
lines=json.load(open("narr_lines_fa.json"))
def within(a,b,S): return [(max(x,a),min(y,b)) for x,y in S if y>a and x<b]
W=[15,16,15,14,15,19,8,9,7,3,14,16,15,8,11,7,13,11,6,6]
order=[]
for i,(a,b) in enumerate(lines):
    order.append(("B%02d"%(i+1),"narr.mp3",within(a,b,narr),W[i]))
    if i==8: order.append(("E1","exec.mp3",within(0.0,2.75,ex),6))
    if i==9: order.append(("E2","exec.mp3",within(2.9,7.7,ex),10))
    if i==13: order.append(("U1","buyer2.mp3",within(0.0,1.7,bu),2))
INNER,LINE,PAD=0.10,0.15,0.03
parts=[];t=0;marks=[]
for name,f,S,w in order:
    start=t
    for k,(a,b) in enumerate(S):
        a=max(0,a-PAD);b=b+PAD
        parts.append((f,a,b));t+=b-a
        if k<len(S)-1: parts.append(("sil",INNER,0));t+=INNER
    marks.append((name,start,t,w))
    parts.append(("sil",LINE,0));t+=LINE
words=sum(m[3] for m in marks)
tempo=t/(words/4.0)
print("raw",round(t,2),"s, words",words,"-> tempo",round(tempo,3))
# build filter
inputs=["narr.mp3","exec.mp3","buyer2.mp3"]
fc=[];n=0
for p in parts:
    if p[0]=="sil": fc.append(f"anullsrc=r=44100:cl=mono,atrim=0:{p[1]}[p{n}]")
    else:
        idx=inputs.index(p[0]); fc.append(f"[{idx}:a]aformat=sample_rates=44100:channel_layouts=mono,atrim={p[1]}:{p[2]},asetpts=PTS-STARTPTS[p{n}]")
    n+=1
fc.append("".join(f"[p{i}]" for i in range(n))+f"concat=n={n}:v=0:a=1,atempo={tempo:.4f},loudnorm=I=-14:TP=-1.5[out]")
open("fc.txt","w").write(";\n".join(fc))
cmd=["ffmpeg","-y","-hide_banner","-loglevel","error"]
for f in inputs: cmd+=["-i",f]
cmd+=["-filter_complex_script","fc.txt","-map","[out]","-ar","44100","-b:a","192k","vo_rocky_4wps.mp3"]
subprocess.run(cmd,check=True)
sch=[(m[0],round(m[1]/tempo,2),round(m[2]/tempo,2),m[3]) for m in marks]
json.dump(sch,open("schedule.json","w"),indent=0)
for s in sch: print(s)
