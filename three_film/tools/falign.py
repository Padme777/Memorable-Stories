import re,json,sys
from pocketsphinx import Decoder
L=json.load(open('/home/claude/rocky/lines.json'))
d=Decoder(samprate=16000,bestpath=False,loglevel='FATAL')
extra={'flophouse':'F L AA P HH AW S','butkus':'B AH T K AH S','stallone':'S T AH L OW N','seventies':'S EH V AH N T IY Z','eleven':'IH L EH V AH N','bic':'B IH K'}
words=[]
for i,l in enumerate(L):
  for w in re.findall(r"[a-z']+",l.lower().replace('-',' ')):
    words.append((i,w))
for i,w in words:
  if d.lookup_word(w) is None:
    if w in extra: d.add_word(w,extra[w],True)
    else: print('OOV',w)
d.set_align_text(' '.join(w for _,w in words))
data=open('narr.raw','rb').read()
d.start_utt();d.process_raw(data,full_utt=True);d.end_utt()
segs=[(s.word,s.start_frame/100,(s.end_frame+1)/100) for s in d.seg() if s.word not in ('<s>','</s>','<sil>','(NULL)')]
print(len(segs),'aligned words of',len(words))
# map back to lines
res=[];k=0
for i in range(len(L)):
  n=sum(1 for j,_ in words if j==i);ws=segs[k:k+n];k+=n
  res.append([ws[0][1],ws[-1][2]]);print(f"B{i+1:02d} {ws[0][1]:6.2f}-{ws[-1][2]:6.2f}  {ws[0][0]} .. {ws[-1][0]}")
json.dump(res,open('narr_lines_fa.json','w'))
