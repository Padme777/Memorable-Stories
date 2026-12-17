# Forced word alignment of the VO against lines.json (pocketsphinx). usage: python3 align.py vo16.raw words.json
import re,json,sys
from pocketsphinx import Decoder
L=json.load(open('lines.json'));raw=sys.argv[1];outf=sys.argv[2]
d=Decoder(samprate=16000,bestpath=False,loglevel='FATAL')
extra={'bratara':'B R AH T AA R AH','danube':'D AE N Y UW B','mandrake':'M AE N D R EY K','ropz':'R AA P S','vitality':'V AY T AE L AH T IY'}
norm=lambda l:l.lower().replace('-',' ').replace('"','')
words=[(i,w) for i,l in enumerate(L) for w in re.findall(r"[a-z']+",norm(l))]
for i,w in words:
  if d.lookup_word(w) is None:
    if w in extra: d.add_word(w,extra[w],True)
    else: print('OOV',w)
d.set_align_text(' '.join(w for _,w in words))
data=open(raw,'rb').read()
d.start_utt();d.process_raw(data,full_utt=True);d.end_utt()
segs=[(s.word,s.start_frame/100,(s.end_frame+1)/100) for s in d.seg() if s.word not in ('<s>','</s>','<sil>','(NULL)')]
print(len(segs),'aligned of',len(words))
out=[];k=0
for i in range(len(L)):
  n=sum(1 for j,_ in words if j==i);ws=segs[k:k+n];k+=n
  out.append(ws);print(f"L{i+1:02d} {ws[0][1]:6.2f}-{ws[-1][2]:6.2f} {ws[0][0]}..{ws[-1][0]}  ({len(ws)}w, {len(ws)/(ws[-1][2]-ws[0][1]):.2f} w/s)")
json.dump(out,open(outf,'w'))
