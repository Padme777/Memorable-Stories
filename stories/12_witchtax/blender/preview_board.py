# Storyboard preview: each still at 1080x1920 with its caption (one at a time), meter state and any 2D punch card.
from PIL import Image, ImageDraw, ImageFont
FP='/home/claude/memorable-stories/brand/fonts/InterDisplay-Black.otf'
def caption(im,txt,col=(255,255,255)):
    d=ImageDraw.Draw(im); size=120
    while True:
        F=ImageFont.truetype(FP,size); w=d.textlength(txt,font=F)
        if w<=940: break
        size-=6
    d.text(((1080-w)/2,1230),txt,font=F,fill=col,stroke_width=13,stroke_fill=(28,19,13))
def stamp(im,txt,cx,cy,size,col=(226,48,47),rot=10):
    F=ImageFont.truetype(FP,size); d=ImageDraw.Draw(im); w=d.textlength(txt,font=F); pad=int(size*.35); W=int(w+pad*2); H=int(size*1.4)
    b=Image.new('RGBA',(W+20,H+20),(0,0,0,0)); bd=ImageDraw.Draw(b)
    bd.rectangle([6,6,W+6,H+6],fill=(246,234,208,235),outline=col,width=size//7); bd.text((pad+6,int(size*.2)),txt,font=F,fill=col)
    b=b.rotate(rot,expand=True,resample=Image.BICUBIC); im.paste(b,(int(cx-b.width/2),int(cy-b.height/2)),b)
import sys
BATCH=sys.argv[1] if len(sys.argv)>1 else 'a'
B=[('03','CASH.',None,None),('04',None,None,'NOT A JOB'),('05','16%','/tmp/m_mild.png',None),('06','BRATARA','/tmp/m_mild.png',None),
   ('07','DOWN TO THE DANUBE','/tmp/m_mild.png',None),('08','MANDRAKE','/tmp/m_weird.png',None),('09','TO CURSE THE OFFICIALS','/tmp/m_weird.png',None)]
if BATCH=='b': B=[('10','HER NEXT SPELL','/tmp/m_weird.png',None),('11','CAT POOP','/tmp/m_wait.png',None),('12','ALWAYS WORK.','/tmp/m_wait.png',None),('13','NOBODY LAUGHED','/tmp/m_wait.png',None),('14','A SWISS REFEREE','/tmp/m_wait.png',None),('15','NEVER WHISTLE AGAIN','/tmp/m_unh.png',None)]
if BATCH=='c': B=[('16',"HERE'S THE THING",'/tmp/m_unh.png',None),('17','PURPLE','/tmp/m_unh.png',None),('18','BLOCK EVIL ENERGY','/tmp/m_unh.png',None),
                  ('19','SURVIVED WORSE','/tmp/m_unh.png',None),('20','JAIL','/tmp/m_unh.png',None),('21','A WITCH OF HIS OWN','/tmp/m_unh.png',None)]
if BATCH=='d': B=[('22','A NEW BILL','/tmp/m_unh.png',None),('23',None,'/tmp/m_unh.png','FINED'),('24','OR EVEN JAILED','/tmp/m_fire0.png',None),('25','RECEIPTS','/tmp/m_fire.png',None),
                  ('26',"DIDN'T FLINCH",'/tmp/m_fire.png',None),('27','BLAME THE CARDS','/tmp/m_fire.png',None),('28','THEIR BIRTHDAY','/tmp/m_fire.png',None),('29','OFFICIAL','/tmp/m_fire.png',None),('30','A TRUE STORY.','/tmp/m_fire.png',None)]
FLASHBACK={'19','20','21'}
def flashback(im):
    # grainy sepia + black bars (flashback grammar, shots 19-21); bars stay outside the caption band and the meter
    import random
    g=im.convert('L'); sep=Image.merge('RGB',[g.point(lambda v:min(255,int(v*1.07+18))),g.point(lambda v:int(v*0.9+10)),g.point(lambda v:int(v*0.68))])
    random.seed(1); n=Image.effect_noise(im.size,28).convert('L'); sep=Image.blend(sep,Image.merge('RGB',[n,n,n]),0.08)
    d=ImageDraw.Draw(sep); d.rectangle([0,0,1080,140],fill=(0,0,0)); d.rectangle([0,1780,1080,1920],fill=(0,0,0))
    return sep.convert('RGBA')
tiles=[]
for s,cap,met,st in B:
    im=Image.open(f'/tmp/s{s}.png').convert('RGBA').resize((1080,1920))
    if BATCH=='c' and s in FLASHBACK: im=flashback(im)
    if met: im.alpha_composite(Image.open(met).convert('RGBA'))
    if st: stamp(im,st,620,1300,110)
    if cap: caption(im,cap,(255,210,58) if cap in ('16%','BRATARA','MANDRAKE','CAT POOP','NEVER WHISTLE AGAIN','PURPLE','JAIL','A WITCH OF HIS OWN','OR EVEN JAILED','OFFICIAL') else (255,255,255))
    tiles.append(im.convert('RGB'))
W=360;H=640;S=Image.new('RGB',(W*len(B)+10*(len(B)-1),H+50),'white'); d=ImageDraw.Draw(S); F=ImageFont.truetype(FP,28)
for i,(t,(s,*_)) in enumerate(zip(tiles,B)): S.paste(t.resize((W,H)),(i*(W+10),50)); d.text((i*(W+10)+6,10),'shot '+s,font=F,fill=(28,19,13))
S.save({'a':'/home/claude/witchtax_board_03_09.png','b':'/home/claude/witchtax_board_10_15.png','c':'/home/claude/witchtax_board_16_21.png','d':'/home/claude/witchtax_board_22_30.png'}[BATCH])
