import re,json,sys
from pocketsphinx import Decoder
L=json.load(open('lines.json'));raw=sys.argv[1];outf=sys.argv[2]
d=Decoder(samprate=16000,bestpath=False,loglevel='FATAL')
extra={'emus':'IY M Y UW Z','emu':'IY M Y UW','kilometres':'K IH L AA M AH T ER Z','bugha':'B UW G AH','fortnite':'F AO R T N AY T',"tfue's":'T IY F Y UW Z',"mongraal's":'M AA N G R AA L Z','caine':'K EY N',"caine's":'K EY N Z','dalmatians':'D AE L M EY SH AH N Z','mummy':'M AH M IY',"mummy's":'M AH M IY Z','knighthood':'N AY T HH UH D'}
words=[(i,w) for i,l in enumerate(L) for w in re.findall(r"[a-z']+",l.lower().replace('-',' '))]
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
  out.append(ws);print(f"L{i+1:02d} {ws[0][1]:6.2f}-{ws[-1][2]:6.2f} {ws[0][0]}..{ws[-1][0]}")
json.dump(out,open(outf,'w'))
