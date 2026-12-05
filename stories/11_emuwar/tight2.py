import json,numpy as np,sys,subprocess
A=json.load(open(sys.argv[1]));raw=np.fromfile(sys.argv[2],dtype=np.int16);out=sys.argv[3];drop=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 and sys.argv[4] else []
SR=int(sys.argv[5]) if len(sys.argv)>5 else 16000;LG=0.09;WG=0.07;TH=0.25;fade=int(0.008*SR)
pieces=[];sched=[];t=0
def seg(a,b):
  x=raw[int(a*SR):int(b*SR)].astype(float);n=min(fade,len(x)//2)
  x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n);return x
for i,ws in enumerate(A):
  if i in drop: continue
  # split line into chunks at gaps > WG
  chunks=[[ws[0][1],ws[0][2]]]
  for w in ws[1:]:
    if w[1]-chunks[-1][1]>TH: chunks.append([w[1],w[2]])
    else: chunks[-1][1]=w[2]
  st=t
  for j,(a,b) in enumerate(chunks):
    x=seg(max(0,a-0.02),b+0.03);pieces.append(x);t+=len(x)/SR
    if j<len(chunks)-1: pieces.append(np.zeros(int(WG*SR)));t+=WG
  sched.append([i+1,st,t]);pieces.append(np.zeros(int(LG*SR)));t+=LG
y=np.concatenate(pieces).astype(np.int16);y.tofile('tmp.raw')
json.dump(sched,open(out+'.sched.json','w'))
print('tight length',round(t,2))
