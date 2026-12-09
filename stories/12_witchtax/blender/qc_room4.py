import sys, os, math
shot=os.environ['SHOT']; sys.argv=['shots.py',shot,'/tmp/_x.png','0.2']
src=open('shots.py').read().replace("bpy.ops.render.render(write_still=True); print('wrote', out)","")
__file__=os.path.abspath('shots.py'); exec(src)
from mathutils import Vector
cam=bpy.data.objects['CAM']; cam.constraints.clear(); cam.data.lens=18; cam.data.dof.use_dof=False
P=dict(map(lambda kv:(kv[0],kv[1]),{'16':(1.5,-2),'17':(1.5,-2),'18':(1.5,-2),'20':(0,1),'21':(0,0.3)}.items()))
cx,cy=P.get(shot,(0,0))
for k,a in enumerate((0,90,180,270)):
    r=math.radians(a); cam.location=(cx+0.01,cy,1.6); cam.rotation_euler=(math.radians(88),0,r)
    bpy.context.scene.render.filepath=f'/tmp/q{shot}_{k}.png'; bpy.ops.render.render(write_still=True)
