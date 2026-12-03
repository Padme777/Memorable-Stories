"""#04 hook v2 - a tower of gold coins on the banker's desk topples toward camera (rigid-body physics).
Toon shading + inked outlines (same look as bf3d.py), desk visible, shadows on, motion blur, RGBA PNG.
  blender.exe -b --factory-startup -P bf_tower.py -- <out_dir> [res_h=1920] [samples=48] [f0] [f1]
Frames 1..NF are written; the simulation pre-rolls PRE frames so frame 1 is already mid-topple.
"""
import bpy, sys, os, math, random
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if len(argv) > 0 else os.path.join("plates", "tower")
RES_H = int(argv[1]) if len(argv) > 1 else 1920
SAMPLES = int(argv[2]) if len(argv) > 2 else 48
PRE = 3                 # sim frames before the first rendered frame (tower already tipping on frame 1)
NF = 72                  # rendered frames (2.4 s)
F0 = int(argv[3]) if len(argv) > 3 else 1
F1 = int(argv[4]) if len(argv) > 4 else NF

sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
sc.render.fps = 30
sc.frame_start, sc.frame_end = 1, PRE + NF + 2

def srgb(c): return tuple(((v / 255) ** 2.2) for v in c)
_l = (0.35, -0.75, 0.62); _n = sum(v * v for v in _l) ** .5
LIGHT_DIR = tuple(v / _n for v in _l)          # toward the light: front-left, above the camera

def toon_mat(name, dark, mid, light, spec=None, spec_thr=0.8, steps=(0.18, 0.62), rim=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial")
    # self-computed toon lighting: N . L from the geometry normal (no BSDF -> no AO / shadows / GPU quirks)
    geo = N.new("ShaderNodeNewGeometry")
    dot = N.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = LIGHT_DIR
    L.new(geo.outputs["Normal"], dot.inputs[0])
    bw = N.new("ShaderNodeMapRange"); bw.inputs["From Min"].default_value = -1.0; bw.inputs["From Max"].default_value = 1.0
    L.new(dot.outputs["Value"], bw.inputs["Value"])
    ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = "CONSTANT"
    e = ramp.color_ramp.elements
    e[0].position = 0.0; e[0].color = (*dark, 1)
    e[1].position = steps[0]; e[1].color = (*mid, 1)
    e3 = e.new(steps[1]); e3.color = (*light, 1)
    L.new(bw.outputs["Result"], ramp.inputs[0])
    col_out = ramp.outputs[0]
    if spec:
        gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.15
        s2 = N.new("ShaderNodeShaderToRGB"); L.new(gl.outputs[0], s2.inputs[0])
        bw2 = N.new("ShaderNodeRGBToBW"); L.new(s2.outputs["Color"], bw2.inputs[0])
        r2 = N.new("ShaderNodeValToRGB"); r2.color_ramp.interpolation = "CONSTANT"
        r2.color_ramp.elements[0].color = (0, 0, 0, 1); r2.color_ramp.elements[1].position = spec_thr
        r2.color_ramp.elements[1].color = (1, 1, 1, 1)
        L.new(bw2.outputs[0], r2.inputs[0])
        mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
        L.new(r2.outputs[0], mix.inputs["Factor"]); L.new(ramp.outputs[0], mix.inputs["A"])
        mix.inputs["B"].default_value = (*spec, 1)
        col_out = mix.outputs["Result"]
    if rim:
        lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
        rr_ = N.new("ShaderNodeValToRGB"); rr_.color_ramp.interpolation = "CONSTANT"
        rr_.color_ramp.elements[0].color = (0, 0, 0, 1); rr_.color_ramp.elements[1].position = rim
        rr_.color_ramp.elements[1].color = (1, 1, 1, 1)
        L.new(lw.outputs["Facing"], rr_.inputs[0])
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"
        L.new(rr_.outputs[0], mx.inputs["Factor"]); L.new(col_out, mx.inputs["A"])
        mx.inputs["B"].default_value = (0.006, 0.005, 0.008, 1)
        col_out = mx.outputs["Result"]
    em = N.new("ShaderNodeEmission"); L.new(col_out, em.inputs["Color"])
    L.new(em.outputs[0], out.inputs["Surface"])
    return m

def ink_mat():
    m = bpy.data.materials.new("ink"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); em = N.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.006, 0.005, 0.008, 1)
    L.new(em.outputs[0], out.inputs["Surface"])
    m.use_backface_culling = True
    return m

GOLD = toon_mat("gold", srgb((168, 94, 6)), srgb((240, 166, 18)), srgb((255, 216, 80)), steps=(0.42, 0.8))
GOLD_EDGE = toon_mat("gold_edge", srgb((150, 84, 6)), srgb((226, 150, 14)), srgb((252, 196, 54)), steps=(0.42, 0.78))
WOOD = toon_mat("desk", srgb((40, 14, 10)), srgb((86, 34, 20)), srgb((130, 58, 34)), steps=(0.45, 0.85))
INK = ink_mat()

def outline(obj, thick):
    obj.data.materials.append(INK)
    mod = obj.modifiers.new("outline", "SOLIDIFY")
    mod.thickness = thick; mod.offset = 1.0; mod.use_flip_normals = True
    mod.material_offset = len(obj.data.materials) - 1; mod.use_rim = False

# ---------------------------------------------------------------- desk (passive collider, visible)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.6, -0.25))
desk = bpy.context.object; desk.name = "desk"; desk.scale = (7.0, 4.2, 0.5)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
desk.data.materials.append(WOOD)
b = desk.modifiers.new("bev", "BEVEL"); b.width = 0.05; b.segments = 2
outline(desk, 0.03)
bpy.ops.rigidbody.object_add(); desk.rigid_body.type = "PASSIVE"; desk.rigid_body.friction = 0.6; desk.rigid_body.restitution = 0.25
desk.rigid_body.collision_shape = "BOX"

# ---------------------------------------------------------------- coin prototype (mesh only; rigid bodies on copies)
R, T = 0.42, 0.075
PITCH = T + 2 * 0.022 + 0.012      # coin + outline shell on both faces + margin: no initial overlap
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=R, depth=T, end_fill_type='TRIFAN')
proto = bpy.context.object; proto.name = "coin_proto"
proto.data.materials.append(GOLD); proto.data.materials.append(GOLD_EDGE)
for p in proto.data.polygons:   # side faces get the darker edge material (reeded rim look)
    p.material_index = 0 if abs(p.normal.z) > 0.5 else 1
    p.use_smooth = abs(p.normal.z) < 0.5
mesh = proto.data
bpy.data.objects.remove(proto, do_unlink=True)

rnd = random.Random(11)
coins = []
def add_coin(loc, rot):
    o = bpy.data.objects.new("coin", mesh); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    coins.append(o)
    return o

# three tall stacks leaning just past their tipping point toward camera: gravity topples them (no shove)
for sx, n, lean, ph in ((-1.4, 14, 0.02, 0), (-0.47, 17, 0.024, 1), (0.47, 16, 0.024, 1), (1.4, 13, 0.02, 2)):
    off = 0.0
    for k in range(n):
        z = PITCH / 2 + k * PITCH
        off += lean * (1 + k / n)                       # curved lean: the top overhangs the most
        jitter = Vector((rnd.uniform(-.008, .008), rnd.uniform(-.008, .008), 0))
        add_coin(Vector((sx + 0.15 * off * (ph - 1), 1.0 - off, z)) + jitter,
                 Euler((rnd.uniform(-.01, .01), rnd.uniform(-.01, .01), rnd.uniform(0, 6.28))))
# a few loose coins already on the desk
for k in range(7):
    add_coin(Vector((rnd.uniform(-2.0, 2.0), rnd.uniform(-0.6, 0.2), T / 2)), Euler((0, 0, rnd.uniform(0, 6.28))))

sc.rigidbody_world  # ensure exists
if sc.rigidbody_world is None: bpy.ops.rigidbody.world_add()
rw = sc.rigidbody_world
rw.substeps_per_frame = 30; rw.solver_iterations = 30
rw.point_cache.frame_start = 1; rw.point_cache.frame_end = PRE + NF + 2
for o in coins:
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.rigidbody.object_add()
    rb = o.rigid_body; rb.type = "ACTIVE"; rb.mass = 0.03; rb.friction = 0.45; rb.restitution = 0.35
    rb.collision_shape = "CYLINDER"; rb.collision_margin = 0.004
    rb.linear_damping = 0.05; rb.angular_damping = 0.1
    o.select_set(False)

# a slow kinematic hand pushes the upper half of the stacks from behind: they bend and pour toward camera
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 1.5, 1.6)); pad = bpy.context.object; pad.name = "push"
pad.scale = (3.4, 0.2, 0.8); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
pad.hide_render = True
bpy.ops.rigidbody.object_add(); pad.rigid_body.type = "PASSIVE"; pad.rigid_body.kinematic = True
pad.rigid_body.collision_shape = "BOX"
for f_, y_, z_ in ((1, 1.78, 1.25), (6, 1.48, 1.3), (14, 0.75, 1.4), (18, 0.6, 3.2)):
    pad.location = (0, y_, z_); pad.keyframe_insert("location", frame=f_)

# ---------------------------------------------------------------- camera / light
cam_d = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam_d.sensor_fit = "HORIZONTAL"; cam_d.sensor_width = 36; cam_d.lens = 40
cam.location = (0, -2.9, 1.25); cam.rotation_euler = Euler((math.radians(88), 0, 0))
sun_d = bpy.data.lights.new("sun", "SUN"); sun_d.energy = 5.5; sun_d.angle = math.radians(2)
sun_d.use_shadow = False          # toon look: no cast shadows (avoids shadow-acne speckles on the coin faces)
sun = bpy.data.objects.new("sun", sun_d); sc.collection.objects.link(sun)
sun.rotation_euler = Euler((math.radians(38), math.radians(12), math.radians(18)))
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.0

# ---------------------------------------------------------------- bake + render
r = sc.render
r.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE_NEXT"
ee = sc.eevee
for k_, v_ in (("taa_render_samples", SAMPLES), ("use_shadows", os.environ.get("BF_SHADOWS", "0") == "1"), ("use_raytracing", False), ("shadow_ray_count", 2), ("shadow_step_count", 6)):
    try: setattr(ee, k_, v_)
    except Exception: pass
try: r.use_motion_blur = True; r.motion_blur_shutter = 0.5
except Exception: pass
r.film_transparent = True
r.resolution_x = round(RES_H * 9 / 16); r.resolution_y = RES_H; r.resolution_percentage = 100
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.image_settings.compression = 40
sc.view_settings.view_transform = "Standard"

print("BAKING", len(coins), "coins", flush=True)
sc.frame_set(1)
bpy.ops.ptcache.bake_all(bake=True)
print("BAKED", flush=True)
os.makedirs(OUT, exist_ok=True)
for f in range(F0, F1 + 1):
    sc.frame_set(PRE + f)
    r.filepath = os.path.join(os.path.abspath(OUT), f"f_{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"FRAME {f}/{NF}", flush=True)
print("SHOT DONE tower")
