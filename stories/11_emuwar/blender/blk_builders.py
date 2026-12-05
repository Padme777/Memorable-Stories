
import bpy, math, random
from mathutils import Vector
exec(bpy.data.texts['ms_helpers'].as_string())
SC=bpy.context.scene
def M(name,base,shadow):
    return bpy.data.materials.get(name) or toon(name,srgb(base),srgb(shadow),bands=(0.42,))
def flat(name,hexc):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value=(*srgb(hexc),1); nt.links.new(e.outputs[0],o.inputs[0]); return m
def col(name):
    c=bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in SC.collection.children: SC.collection.children.link(c)
    return c
def piv(name,c,loc=(0,0,0),parent=None):
    e=bpy.data.objects.new(name,None); c.objects.link(e); e.location=loc; e.parent=parent; e.empty_display_size=0.1; return e
def cube(name,c,loc,size,m,parent=None,rot=(0,0,0),outl=0.012):
    me=bpy.data.meshes.get('UNITCUBE')
    if not me:
        import bmesh; bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.0); me=bpy.data.meshes.new('UNITCUBE'); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me.copy()); c.objects.link(o); o.data.materials.append(m)
    for v in o.data.vertices: v.co=Vector((v.co.x*size[0],v.co.y*size[1],v.co.z*size[2]))
    o.location=loc; o.rotation_euler=rot; o.parent=parent
    if outl: outline(o,outl)
    return o
# ---------------- blocky EMU (faces +X). returns dict of pivots
def blk_emu(pre,c,loc=(0,0,0),face=0.0,s=1.0):
    br=M('B_body','#6b4e3a','#3a2618'); dk=M('B_dark','#4a3326','#24160c'); nk=M('B_neck','#9fb5d1','#5f7896'); lg=M('B_leg','#7a6656','#3e3028'); bk=M('B_beak','#3e3530','#1c1612')
    root=piv(pre,c,loc); root.rotation_euler=(0,0,face); root.scale=(s,s,s)
    body=piv(pre+'_body',c,(0,0,1.0),root)
    cube(pre+'_torso',c,(0,0,0),(0.95,0.62,0.6),br,body)
    random.seed(len(pre))
    for i in range(14):
        a=i/14*2*math.pi; x=math.cos(a)*0.44; y=math.sin(a)*0.29
        cube(pre+f'_tuft{i}',c,(x,y,-0.32),(0.2,0.16,0.26+random.uniform(0,.1)),dk if i%2 else br,body,(math.sin(a)*0.25,-math.cos(a)*0.25*0+0.0,a),0.008)
    cube(pre+'_tail',c,(-0.5,0,0.05),(0.22,0.4,0.34),dk,body,(0,0.3,0),0.01)
    n0=piv(pre+'_n0',c,(0.38,0,0.22),body); prev=n0
    for i in range(4):
        cube(pre+f'_neck{i}',c,(0,0,0.11),(0.17,0.17,0.24),nk,prev); nxt=piv(pre+f'_n{i+1}',c,(0.035,0,0.22),prev); prev=nxt
    head=piv(pre+'_head',c,(0.05,0,0.05),prev)
    cube(pre+'_skull',c,(0.06,0,0.08),(0.34,0.27,0.26),dk,head)
    cube(pre+'_crest',c,(-0.04,0,0.25),(0.12,0.05,0.12),dk,head,(0,-0.3,0),0.006)
    cube(pre+'_beak',c,(0.3,0,0.04),(0.24,0.11,0.07),bk,head)
    for sy in (1,-1):
        cube(pre+f'_eyeW{sy}',c,(0.11,sy*0.138,0.11),(0.13,0.012,0.12),flat('B_white','#ffffff'),head,outl=0.004)
        cube(pre+f'_eyeP{sy}',c,(0.14,sy*0.146,0.10),(0.06,0.012,0.07),flat('B_pupil','#130a06'),head,outl=0)
        cube(pre+f'_brow{sy}',c,(0.1,sy*0.14,0.2),(0.16,0.014,0.03),flat('B_pupil','#130a06'),head,(sy*0.0,0,-0.2),0)
    legs={}
    for sy,sd in ((1,'L'),(-1,'R')):
        hip=piv(pre+f'_hip{sd}',c,(0.02,sy*0.16,-0.25),body)
        cube(pre+f'_thigh{sd}',c,(0,0,-0.12),(0.16,0.13,0.26),dk,hip,outl=0.008)
        cube(pre+f'_shin{sd}',c,(0,0,-0.48),(0.08,0.08,0.56),lg,hip)
        cube(pre+f'_foot{sd}',c,(0.08,0,-0.76),(0.26,0.12,0.05),lg,hip)
        legs[sd]=hip
    return dict(root=root,body=body,neck=[bpy.data.objects[pre+f'_n{i}'] for i in range(4)],head=head,legs=legs)
def kr(o,f,rot): o.rotation_euler=rot; o.keyframe_insert('rotation_euler',frame=f)
def kl(o,f,loc): o.location=loc; o.keyframe_insert('location',frame=f)
def emu_run(E,f0,f1,cycle=10,amp=0.75,ph=0):
    for f in range(f0,f1+1):
        p=2*math.pi*(f+ph)/cycle
        kr(E['legs']['L'],f,(0,amp*math.sin(p),0)); kr(E['legs']['R'],f,(0,-amp*math.sin(p),0))
        kl(E['body'],f,(0,0,1.0+0.07*abs(math.cos(p))-0.03)); kr(E['body'],f,(0,0.12,0))
        kr(E['neck'][0],f,(0,0.25+0.12*math.sin(2*p),0)); kr(E['head'],f,(0,-0.35-0.1*math.sin(2*p),0))
def emu_stand(E,f):
    for sd in 'LR': kr(E['legs'][sd],f,(0,0,0))
    kl(E['body'],f,(0,0,1.0)); kr(E['body'],f,(0,0,0)); kr(E['neck'][0],f,(0,0,0)); kr(E['head'],f,(0,0,0))
def emu_peck(E,fd,d=6):
    for f,a in ((fd-d,0),(fd,1),(fd+d,0)):
        kr(E['neck'][0],f,(0,1.05*a,0)); kr(E['neck'][1],f,(0,0.45*a,0)); kr(E['head'],f,(0,0.25*a,0))
# ---------------- blocky SOLDIER (faces -Y)
KIND={'kid':dict(coat='#a48a52',w=1.0,h=1.0,must=False,hat='slouch'),'major':dict(coat='#a48a52',w=1.25,h=0.96,must=True,hat='slouch'),'lanky':dict(coat='#a48a52',w=0.85,h=1.12,must=False,hat='slouch'),
      'farmer':dict(coat='#cfc3a4',w=1.2,h=0.96,must=True,hat='straw'),'civvy':dict(coat='#4a4038',w=0.9,h=1.06,must=False,hat='cap')}
def blk_soldier(pre,c,kind,loc=(0,0,0),face=0.0):
    K=KIND[kind]; w=K['w']; h=K['h']
    coat=M('B_coat_'+kind,K['coat'],'#5e4c2a' if kind!='civvy' else '#221c18'); skin=M('B_skin','#f2c299','#c08460'); pants=M('B_pants','#8f7744','#54421f'); boot=M('B_boot','#5a3418','#2a1608'); belt=M('B_belt','#4a2e16','#20120a')
    hatm=M('B_hat','#8f7a48','#56461f') if K['hat']=='slouch' else (M('B_straw','#e9c46a','#a9863a') if K['hat']=='straw' else M('B_cap','#5a524a','#2a241e'))
    root=piv(pre,c,loc); root.rotation_euler=(0,0,face)
    hips=piv(pre+'_hips',c,(0,0,0.86*h),root)
    torso=cube(pre+'_torso',c,(0,0,0.36*h),(0.56*w,0.3*w,0.7*h),coat,hips)
    cube(pre+'_belt',c,(0,0,0.06*h),(0.57*w,0.31*w,0.07),belt,hips,outl=0.006)
    for i in range(3): cube(pre+f'_btn{i}',c,(0,-0.155*w,0.18+i*0.16*h),(0.04,0.01,0.04),flat('B_brass','#e2c25a'),hips,outl=0)
    head=piv(pre+'_head',c,(0,0,0.74*h),hips)
    hs=0.46
    cube(pre+'_skull',c,(0,0,hs/2),(hs,hs,hs),skin,head)
    for sx in (1,-1):
        cube(pre+f'_eyeW{sx}',c,(sx*0.1,-hs/2-0.004,hs*0.56),(0.1,0.01,0.11),flat('B_white','#ffffff'),head,outl=0.003)
        cube(pre+f'_eyeP{sx}',c,(sx*0.1,-hs/2-0.012,hs*0.53),(0.05,0.01,0.06),flat('B_pupil','#130a06'),head,outl=0)
        cube(pre+f'_brow{sx}',c,(sx*0.1,-hs/2-0.012,hs*0.72),(0.12,0.01,0.025),flat('B_must','#f4f0e8') if K['must'] else flat('B_pupil','#130a06'),head,outl=0)
    cube(pre+'_nose',c,(0,-hs/2-0.03,hs*0.42),(0.07,0.06,0.07),M('B_nose','#e09070','#a8604a'),head,outl=0.004)
    cube(pre+'_mouth',c,(0,-hs/2-0.01,hs*0.24),(0.12,0.01,0.03),flat('B_pupil','#130a06'),head,outl=0)
    if K['must']: cube(pre+'_must',c,(0,-hs/2-0.03,hs*0.32),(0.26,0.04,0.06),flat('B_must','#f4f0e8'),head,outl=0.004)
    if K['hat']=='slouch':
        cube(pre+'_brim',c,(0,0,hs+0.02),(hs*1.75,hs*1.75,0.04),hatm,head,outl=0.008); cube(pre+'_crown',c,(0,0,hs+0.12),(hs*0.9,hs*0.9,0.18),hatm,head); cube(pre+'_band',c,(0,0,hs+0.055),(hs*0.92,hs*0.92,0.04),belt,head,outl=0)
        cube(pre+'_pin',c,(-hs*0.88,0,hs+0.14),(0.04,hs*0.9,0.26),hatm,head,(0,0.25,0))
    elif K['hat']=='straw':
        cube(pre+'_brim',c,(0,0,hs+0.02),(hs*2.0,hs*2.0,0.04),hatm,head,outl=0.008); cube(pre+'_crown',c,(0,0,hs+0.13),(hs*0.9,hs*0.9,0.2),hatm,head); cube(pre+'_band',c,(0,0,hs+0.06),(hs*0.92,hs*0.92,0.05),M('B_red','#d6402e','#8a2018'),head,outl=0)
    else:
        cube(pre+'_crown',c,(0,0.02,hs+0.06),(hs*1.04,hs*1.04,0.14),hatm,head); cube(pre+'_peak',c,(0,-hs*0.65,hs+0.01),(hs*0.8,hs*0.4,0.03),hatm,head)
    arms={}
    for sx,sd in ((1,'L'),(-1,'R')):
        sh=piv(pre+f'_sh{sd}',c,(sx*(0.28*w+0.1),0,0.66*h),hips)
        cube(pre+f'_arm{sd}',c,(0,0,-0.3*h),(0.19,0.19,0.62*h),coat,sh); cube(pre+f'_hand{sd}',c,(0,0,-0.66*h),(0.15,0.15,0.13),skin,sh)
        arms[sd]=sh
    legs={}
    for sx,sd in ((1,'L'),(-1,'R')):
        hp=piv(pre+f'_hp{sd}',c,(sx*0.14*w,0,0.86*h),root)
        cube(pre+f'_leg{sd}',c,(0,0,-0.4*h),(0.25*w,0.25,0.8*h),pants,hp); cube(pre+f'_boot{sd}',c,(0,-0.04,-0.82*h),(0.27*w,0.36,0.1),boot,hp)
        legs[sd]=hp
    return dict(root=root,hips=hips,head=head,arms=arms,legs=legs,mouth=bpy.data.objects[pre+'_mouth'])
APOSE={'down':{'L':(0,0,0),'R':(0,0,0)},'salute':{'R':(-0.3,0,2.4)},'up':{'L':(0,0,-2.8),'R':(0,0,2.8)},'point':{'R':(-1.5,0,0)},'hold':{'L':(-1.3,0,0),'R':(-1.3,0,0)},'fist':{'R':(0,0,2.6)},'slam':{'R':(-1.2,0,0)},'shrug':{'L':(0,0,-0.6),'R':(0,0,0.6)}}
def apose(S,name,f):
    P=APOSE[name]
    for sd in 'LR': kr(S['arms'][sd],f,P.get(sd,(0,0,0)))


F=lambda t:int(round(t*30))+1
P=math.pi
def dress(c,o,sunpos=(7,85,16)):
    random.seed(int(o.x)+3); mesa=M('B_mesa','#e09058','#bf6a3a'); bush=M('B_bush','#6f8a34','#3e5418'); cloud=flat('B_cloud','#fff4e2')
    for i in range(12): w=random.uniform(6,12); h=random.uniform(3,8); cube(f'{c.name}_mesa{i}',c,o+Vector((-60+i*11+random.uniform(-3,3),70+random.uniform(-5,5),h/2-0.2)),(w,6,h),mesa,outl=0.03)
    for i in range(30): r=random.uniform(0.3,0.7); cube(f'{c.name}_bush{i}',c,o+Vector((random.uniform(-25,25),random.uniform(6,40),r/2)),(r,r,r*0.8),bush,outl=0.012)
    for i in range(7):
        x=random.uniform(-30,30); y=random.uniform(55,75); z=random.uniform(14,24)
        for k in range(3): cube(f'{c.name}_cl{i}_{k}',c,o+Vector((x+k*2.2,y,z+(k%2)*0.8)),(3.0,2,1.4),cloud,outl=0)
    cube(f'{c.name}_sun',c,o+Vector(sunpos),(5,0.5,5),flat('B_sun','#fff3c0'),outl=0)
def wheat_at(c,o):
    for m_ in (bpy.data.meshes['WHEAT_stem'],bpy.data.meshes['WHEAT_ear']):
        ob=bpy.data.objects.new(m_.name+'_'+c.name,m_); c.objects.link(ob); ob.location=o
def blk_gun(pre,c,loc,rot,parent=None):
    st=M('B_steel','#4c5258','#22262a'); wd=M('B_wood','#9a6232','#5a3418'); r=piv(pre,c,loc,parent); r.rotation_euler=rot
    cube(pre+'_shroud',c,(0.25,0,0),(0.55,0.1,0.1),st,r); cube(pre+'_barrel',c,(0.62,0,0),(0.2,0.04,0.04),st,r); cube(pre+'_drum',c,(0.12,0,0.09),(0.22,0.22,0.05),st,r)
    cube(pre+'_stock',c,(-0.2,0,-0.03),(0.3,0.07,0.1),wd,r); cube(pre+'_grip',c,(-0.04,0,-0.1),(0.05,0.05,0.12),wd,r)
    for s in (1,-1): cube(pre+f'_leg{s}',c,(0.42,s*0.07,-0.13),(0.025,0.025,0.26),st,r,(s*0.35,0,0))
    return r
def blk_truck(pre,c,loc,face=0.0):
    ol=M('B_olive','#7d8c4a','#3f4a22'); dk=M('B_tyre','#2a2622','#100c0a'); gl=flat('B_glass','#bfe3ee'); rim=M('B_rim','#a69a6a','#5e5434'); lamp=flat('B_lamp','#fff6d0')
    root=piv(pre,c,loc); root.rotation_euler=(0,0,face); body=piv(pre+'_body',c,(0,0,0),root)
    cube(pre+'_bed',c,(-0.8,0,0.95),(1.9,1.5,0.22),ol,body)
    for s in (1,-1): cube(pre+f'_side{s}',c,(-0.8,s*0.72,1.2),(1.9,0.07,0.3),ol,body)
    cube(pre+'_cab',c,(0.6,0,1.45),(0.95,1.4,1.0),ol,body)
    for s in (1,-1): cube(pre+f'_win{s}',c,(0.65,s*0.705,1.62),(0.6,0.02,0.36),gl,body,outl=0.004)
    cube(pre+'_wind',c,(1.08,0,1.62),(0.02,1.2,0.36),gl,body,outl=0.004)
    cube(pre+'_hood',c,(1.5,0,1.15),(0.9,1.1,0.55),ol,body); cube(pre+'_grille',c,(1.96,0,1.13),(0.06,0.8,0.48),M('B_grille','#3a3a2a','#1a1a10'),body)
    for s in (1,-1): cube(pre+f'_lamp{s}',c,(1.98,s*0.48,1.33),(0.06,0.18,0.18),lamp,body,outl=0.006)
    for s in (1,-1):
        for fx in (1.35,-1.1): cube(pre+f'_fend{s}{fx}',c,(fx,s*0.78,0.8),(0.95,0.34,0.12),ol,body)
    wheels=[]
    for fx in (1.35,-1.1):
        for s in (1,-1):
            w=piv(pre+f'_w{fx}{s}',c,(fx,s*0.78,0.42),root); cube(pre+f'_tyre{fx}{s}',c,(0,0,0),(0.8,0.26,0.8),dk,w); cube(pre+f'_tyre2{fx}{s}',c,(0,0,0),(0.8,0.26,0.8),dk,w,(0,P/4,0))
            cube(pre+f'_hub{fx}{s}',c,(0,s*0.13,0),(0.36,0.03,0.36),rim,w,outl=0.006); wheels.append(w)
    return root,body,wheels
def ball(o,f0,start,vel,g=9.8,frames=30,ground=None):
    for k in range(frames+1):
        t=k/30; p=Vector(start)+Vector(vel)*t+Vector((0,0,-0.5*g*t*t))
        if ground is not None and p.z<ground: p.z=ground
        kl(o,f0+k,p)
def camera(name,c,f0,f1,l0,l1,t0,t1,lens=30,shake=None,extra=None):
    cd=bpy.data.cameras.new(name); cm=bpy.data.objects.new(name,cd); c.objects.link(cm); cd.lens=lens; cd.clip_end=600
    tg=bpy.data.objects.new(name+'_t',None); c.objects.link(tg); tc=cm.constraints.new('TRACK_TO'); tc.target=tg; tc.track_axis='TRACK_NEGATIVE_Z'; tc.up_axis='UP_Y'
    for f,l,t in ((f0,l0,t0),(f1,l1,t1)): kl(cm,f,l); kl(tg,f,t)
    for (f,l,t) in (extra or []): kl(cm,f,l); kl(tg,f,t)
    if shake:
        for fa,fb,amp in shake:
            for f in range(fa,fb,2): kl(cm,f,Vector(l0).lerp(Vector(l1),(f-f0)/max(1,f1-f0))+Vector((random.uniform(-amp,amp),0,random.uniform(-amp,amp))))
    mk=SC.timeline_markers.new(name,frame=f0); mk.camera=cm; return cm,tg
def shock(S,f):
    pre=S['root'].name
    for sx in (1,-1):
        for nm,k in (('_eyeW',1.4),('_eyeP',0.6)):
            o=bpy.data.objects[pre+nm+str(sx)]; o.scale=(1,1,1); o.keyframe_insert('scale',frame=f-1); o.scale=(k,1,k); o.keyframe_insert('scale',frame=f)
    m=S['mouth']; m.scale=(1,1,1); m.keyframe_insert('scale',frame=f-1); m.scale=(0.7,1,4); m.keyframe_insert('scale',frame=f)
def talk(S,f0,f1):
    m=S['mouth']
    for f in range(f0,f1,3): m.scale=(1,1,1+3.5*abs(math.sin(f*1.7))); m.keyframe_insert('scale',frame=f)
def puff(name,c,p0,f,mat_,dz=0.6,grow=2.5,life=18,size=0.15):
    o=cube(name,c,p0,(size,size,size),mat_,outl=0); o.scale=(0.001,)*3; o.keyframe_insert('scale',frame=f-1); o.keyframe_insert('location',frame=f-1)
    o.scale=(1,1,1); o.keyframe_insert('scale',frame=f); o.location=Vector(p0)+Vector((0,0,dz)); o.scale=(grow,)*3; o.keyframe_insert('scale',frame=f+life); o.keyframe_insert('location',frame=f+life)
    o.scale=(0.001,)*3; o.keyframe_insert('scale',frame=f+life+1); return o
