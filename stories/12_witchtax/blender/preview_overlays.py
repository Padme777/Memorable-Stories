from PIL import Image, ImageDraw, ImageFont
FP='/home/claude/memorable-stories/brand/fonts/InterDisplay-Black.otf'
def card(im,txt,cx,cy,size,bg,fg,rot=0,border=(28,19,13)):
    F=ImageFont.truetype(FP,size); d=ImageDraw.Draw(im); w=d.textlength(txt,font=F); pad=int(size*.45); W=int(w+pad*2); H=int(size*1.45)
    b=Image.new('RGBA',(W+30,H+30),(0,0,0,0)); bd=ImageDraw.Draw(b)
    bd.rectangle([14,14,W+14,H+14],fill=border); bd.rectangle([0,0,W,H],fill=bg,outline=border,width=max(6,size//10)); bd.text((pad,int(size*.18)),txt,font=F,fill=fg)
    b=b.rotate(rot,expand=True,resample=Image.BICUBIC); im.paste(b,(int(cx-b.width/2),int(cy-b.height/2)),b)
def stamp(im,txt,cx,cy,size,col=(226,48,47),rot=12):
    F=ImageFont.truetype(FP,size); d=ImageDraw.Draw(im); w=d.textlength(txt,font=F); pad=int(size*.35); W=int(w+pad*2); H=int(size*1.4)
    b=Image.new('RGBA',(W+20,H+20),(0,0,0,0)); bd=ImageDraw.Draw(b)
    bd.rectangle([6,6,W+6,H+6],fill=(246,234,208,235),outline=col,width=size//7); bd.text((pad+6,int(size*.2)),txt,font=F,fill=col)
    b=b.rotate(rot,expand=True,resample=Image.BICUBIC); im.paste(b,(int(cx-b.width/2),int(cy-b.height/2)),b)
a=Image.open('/tmp/s04.png').convert('RGB').resize((1080,1920)); stamp(a,'NOT A JOB',620,1380,110,rot=10); a.save('/home/claude/witchtax_shot04.png')
b=Image.open('/tmp/s05.png').convert('RGB').resize((1080,1920))
card(b,'TAX 16%',540,1080,86,(246,234,208),(28,19,13),2); card(b,'+ HEALTH',560,1230,96,(226,48,47),(255,255,255),-2); card(b,'+ PENSION',540,1395,108,(255,210,58),(28,19,13),2)
b.save('/home/claude/witchtax_shot05.png')
S=Image.new('RGB',(1080*2+20,1920),'white'); S.paste(a,(0,0)); S.paste(b,(1100,0)); S.resize((S.width//4,S.height//4)).save('/tmp/phone.png'); S.resize((S.width//2,S.height//2)).save('/home/claude/witchtax_shots_04_05_v2.png')
