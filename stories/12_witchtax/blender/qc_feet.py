# QC: lowest point of every character (feet/shoes/robe) vs the ground, and a side view of the referee
import bpy, sys, os, math
from mathutils import Vector
sys.argv=['shots.py','14','/tmp/qc_side.png','0.3']
src=open('/home/claude/memorable-stories/stories/12_witchtax/blender/shots.py').read().replace("bpy.ops.render.render(write_still=True); print('wrote', out)","")
__file__='/home/claude/memorable-stories/stories/12_witchtax/blender/shots.py'
exec(src)
bpy.context.view_layer.update()
for root in [o for o in bpy.data.objects if o.type=='EMPTY' and o.parent is None and not o.name.startswith(('ST',))]:
    zs=[(o.matrix_world @ Vector(v)).z for o in bpy.data.objects if o.type=='MESH' and (o.parent==root or (o.parent and o.parent.parent==root) or (o.parent and o.parent.parent and o.parent.parent.parent==root)) for v in o.bound_box]
    if zs: print(f'{root.name}: lowest point z={min(zs):+.3f}  (ground 0.0)')
cam=bpy.data.objects['CAM']; cam.constraints.clear(); cam.location=(3.5,3.5,0.6); d=Vector((0.3,3.5,0.8))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
bpy.context.scene.render.filepath='/tmp/qc_side.png'; bpy.ops.render.render(write_still=True)
