import sys, math
sys.argv=['shots.py','14','/tmp/s14.png','0.4']
src=open('shots.py').read()
__file__=os.path.abspath('shots.py') if 'os' in dir() else None
import os; __file__=os.path.abspath('shots.py'); exec(src)  # renders the real shot 14 first
from mathutils import Vector
cam=bpy.data.objects['CAM']; cam.constraints.clear(); cam.data.lens=24
for bpy.context.scene.cycles.samples in (12,): pass
for k,(x,y) in enumerate([(3.5,3.5),(-3.5,3.5),(0.3,7.5),(0.3,-0.5)]):
    cam.location=(x,y,1.2); d=Vector((0.3,3.5,1.0))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    bpy.context.scene.render.filepath=f'/tmp/qa{k}.png'; bpy.ops.render.render(write_still=True)
