"""#04 Black Friday - 3D plates for the print-style composite (toon shading + inked inverted-hull outlines).
Run (Windows, RX 6700 XT):
  blender.exe -b --factory-startup -P bf3d.py -- <shot> <out_dir> [res_h=1920] [samples=32] [f0] [f1]
Shots (transparent RGBA PNG, 30 fps, motion blur on):
  coins_front  70 f  gold coins burst from centre and fly past the camera (hook front layer)
  coins_back   70 f  smaller coins spray outward behind the face (hook back layer)
  coins_rain   80 f  coins tumble down the frame (1869 crash)
  stamp        30 f  rubber stamp falls toward the paper, squashes on impact (f 9), lifts off toward camera
"""
import bpy, sys, os, math, random
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SHOT = argv[0] if len(argv) > 0 else "coins_front"
OUT = argv[1] if len(argv) > 1 else os.path.join("plates", SHOT)
RES_H = int(argv[2]) if len(argv) > 2 else 1920
SAMPLES = int(argv[3]) if len(argv) > 3 else 32
NF = dict(coins_front=70, coins_back=70, coins_rain=80, stamp=30)[SHOT]
F0 = int(argv[4]) if len(argv) > 4 else 1
F1 = int(argv[5]) if len(argv) > 5 else NF

sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
sc.render.fps = 30; sc.frame_start, sc.frame_end = 1, NF

# ---------------------------------------------------------------- materials
def toon_mat(name, dark, mid, light, spec=None, spec_thr=0.82):
    """cel shading: Diffuse -> ShaderToRGB -> constant 3-step ramp (+ hard specular)"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial")
    dif = N.new("ShaderNodeBsdfDiffuse"); dif.inputs["Color"].default_value = (1, 1, 1, 1)
    s2r = N.new("ShaderNodeShaderToRGB"); L.new(dif.outputs[0], s2r.inputs[0])
    bw = N.new("ShaderNodeRGBToBW"); L.new(s2r.outputs["Color"], bw.inputs[0])
    ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = "CONSTANT"
    e = ramp.color_ramp.elements
    e[0].position = 0.0; e[0].color = (*dark, 1)
    e[1].position = 0.18; e[1].color = (*mid, 1)
    e3 = e.new(0.62); e3.color = (*light, 1)
    L.new(bw.outputs[0], ramp.inputs[0])
    col_out = ramp.outputs[0]
    if spec:
        gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.18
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
    try: m.use_backface_culling_shadow = True
    except Exception: pass
    return m

def srgb(c): return tuple(((v / 255) ** 2.2) for v in c)
GOLD = toon_mat("gold", srgb((150, 84, 6)), srgb((240, 170, 20)), srgb((255, 222, 96)), spec=srgb((255, 252, 230)), spec_thr=0.7)
GOLD_EMB = toon_mat("gold_emb", srgb((120, 66, 4)), srgb((200, 130, 10)), srgb((246, 196, 60)))
WOOD = toon_mat("wood", srgb((86, 48, 22)), srgb((150, 96, 56)), srgb((212, 160, 112)))
KNOB = toon_mat("knob", srgb((90, 10, 18)), srgb((170, 30, 40)), srgb((236, 100, 110)), spec=srgb((255, 220, 220)), spec_thr=0.78)
RUBBER = toon_mat("rubber", srgb((8, 8, 10)), srgb((28, 26, 30)), srgb((60, 58, 66)))
INK = ink_mat()

def outline(obj, thick=0.035):
    obj.data.materials.append(INK)
    mod = obj.modifiers.new("outline", "SOLIDIFY")
    mod.thickness = thick; mod.offset = 1.0; mod.use_flip_normals = True
    mod.material_offset = len(obj.data.materials) - 1; mod.use_rim = False

def shade_smooth(o):
    for p in o.data.polygons: p.use_smooth = True

# ---------------------------------------------------------------- coin
def make_coin(name):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1.0, depth=0.16)
    c = bpy.context.object; c.name = name
    c.data.materials.append(GOLD)
    bev = c.modifiers.new("bev", "BEVEL"); bev.width = 0.05; bev.segments = 3; bev.limit_method = "ANGLE"
    shade_smooth(c)
    # raised rim ring + "$" emboss on both faces
    for z, rx in ((0.08, 0), (-0.08, math.pi)):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.82, minor_radius=0.05, location=(0, 0, z * 1.0))
        ring = bpy.context.object; ring.data.materials.append(GOLD_EMB); ring.parent = c; shade_smooth(ring)
        bpy.ops.object.text_add(location=(0, 0, z), rotation=(rx, 0, 0))
        t = bpy.context.object; t.data.body = "$"; t.data.align_x = "CENTER"; t.data.align_y = "CENTER"
        t.data.size = 1.25; t.data.extrude = 0.03; t.data.materials.append(GOLD_EMB); t.parent = c
    outline(c, 0.06)
    return c

def make_stamp():
    parts = []
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.45)); blk = bpy.context.object
    blk.scale = (3.0, 1.4, 0.55); blk.data.materials.append(WOOD)
    b = blk.modifiers.new("bev", "BEVEL"); b.width = 0.06; b.segments = 3
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.09)); rub = bpy.context.object
    rub.scale = (2.9, 1.3, 0.18); rub.data.materials.append(RUBBER)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.22, depth=1.2, location=(0, 0, 1.3)); neck = bpy.context.object
    neck.data.materials.append(WOOD); shade_smooth(neck)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.6, location=(0, 0, 2.15)); knob = bpy.context.object
    knob.scale = (1, 1, 0.82); knob.data.materials.append(KNOB); shade_smooth(knob)
    root = bpy.data.objects.new("stamp", None); sc.collection.objects.link(root)
    for o in (blk, rub, neck, knob):          # bake scale so the inked outline has even thickness (no speckles)
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for o in (blk, rub, neck, knob):
        o.parent = root; outline(o, 0.04); parts.append(o)
    return root

# ---------------------------------------------------------------- camera / light / render
cam_d = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam_d.lens = 35
sun_d = bpy.data.lights.new("sun", "SUN"); sun_d.energy = 4.0; sun = bpy.data.objects.new("sun", sun_d); sc.collection.objects.link(sun)
sun.rotation_euler = Euler((math.radians(40), math.radians(-35), math.radians(20)))
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.0

rnd = random.Random(7)
def key_loc_rot(o, f, loc, rot):
    o.location = loc; o.rotation_euler = rot
    o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)

def linear_all():
    for o in bpy.data.objects:
        ad = o.animation_data
        if not ad or not ad.action: continue
        try:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
        except AttributeError:   # layered actions (Blender 4.4+/5.x)
            for layer in ad.action.layers:
                for strip in layer.strips:
                    for cb in strip.channelbags:
                        for fc in cb.fcurves:
                            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"

if SHOT.startswith("coins"):
    cam.location = (0, -14, 0); cam.rotation_euler = Euler((math.radians(90), 0, 0))
    proto = make_coin("coin0")
    n = dict(coins_front=16, coins_back=22, coins_rain=18)[SHOT]
    coins = [proto]
    for i in range(1, n):
        c = proto.copy(); c.data = proto.data; sc.collection.objects.link(c); coins.append(c)
        for ch in proto.children:
            cc = ch.copy(); sc.collection.objects.link(cc); cc.parent = c
    for i, c in enumerate(coins):
        r = random.Random(100 + i * 13 + len(SHOT))
        spin = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))).normalized() * r.uniform(8, 16)
        rot0 = Euler((r.uniform(0, 6.28), r.uniform(0, 6.28), r.uniform(0, 6.28)))
        if SHOT == "coins_front":      # from the centre, fly toward and past the camera
            a = r.uniform(0, 2 * math.pi); spread = r.uniform(3.0, 7.5)
            p0 = Vector((r.uniform(-.4, .4), 6 + r.uniform(0, 4), r.uniform(-.6, .4)))
            p1 = Vector((math.cos(a) * spread, -16, math.sin(a) * spread * 1.4 + 1.0))
            delay = r.uniform(0, 30); dur = r.uniform(38, 60)
        elif SHOT == "coins_back":     # spray outward behind the face
            a = r.uniform(0, 2 * math.pi)
            p0 = Vector((0, 10, 0.6)); p1 = Vector((math.cos(a) * 14, 12 + r.uniform(-2, 4), math.sin(a) * 20))
            delay = r.uniform(0, 34); dur = r.uniform(40, 60)
        else:                          # rain: tumble down the frame
            x = r.uniform(-4.5, 4.5); y = r.uniform(-4, 6)
            p0 = Vector((x, y, 9 + r.uniform(0, 6))); p1 = Vector((x + r.uniform(-1, 1), y, -11))
            delay = r.uniform(0, 40); dur = r.uniform(26, 40)
        f_a = 1 + delay; f_b = f_a + dur
        steps = 8
        for k in range(steps + 1):
            u = k / steps; f = f_a + (f_b - f_a) * u
            uu = u * u if SHOT == "coins_rain" else 1 - (1 - u) ** 1.6
            loc = p0.lerp(p1, uu)
            rot = Euler((rot0.x + spin.x * u, rot0.y + spin.y * u, rot0.z + spin.z * u))
            key_loc_rot(c, f, loc, rot)
        # before launch: wait at the start point at scale 0 (no teleport -> no motion-blur streak)
        key_loc_rot(c, max(0, f_a - 1), p0, rot0)
        c.scale = (0, 0, 0); c.keyframe_insert("scale", frame=max(0, f_a - 1))
        c.scale = (1, 1, 1); c.keyframe_insert("scale", frame=f_a)
    linear_all()
else:   # stamp
    cam.location = (0, -3.9, 3.3); cam.rotation_euler = Euler((math.radians(52), 0, 0)); cam_d.sensor_fit = 'HORIZONTAL'; cam_d.sensor_width = 36; cam_d.lens = 30
    st = make_stamp()
    # paper plane at z=0 (not rendered): stamp face touches z=0 at impact frame 9
    keys = [(1, (0.2, -2.0, 4.6), 1.0, (0.35, -0.1, 0.12)), (5, (0.05, -0.5, 1.6), 1.0, (0.12, 0, 0.05)), (8, (0, 0.0, 0.2), 1.0, (0.03, 0, 0.02)),
            (9, (0, 0, 0.0), 0.86, (0, 0, 0)), (11, (0, 0, 0.02), 1.0, (0, 0, 0)),
            (16, (0.3, -0.9, 1.6), 1.0, (-0.25, 0.08, 0.15)), (26, (1.0, -3.0, 4.4), 1.0, (-0.6, 0.2, 0.35)), (30, (1.4, -3.6, 5.6), 1.0, (-0.7, 0.2, 0.4))]
    for f, loc, sz, rot in keys:
        st.location = loc; st.rotation_euler = Euler(rot); st.scale = (1, 1, sz)
        st.keyframe_insert("location", frame=f); st.keyframe_insert("rotation_euler", frame=f); st.keyframe_insert("scale", frame=f)

r = sc.render
r.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE_NEXT"
ee = sc.eevee
for k_, v_ in (("taa_render_samples", SAMPLES), ("use_shadows", False), ("use_raytracing", False)):
    try: setattr(ee, k_, v_)
    except Exception: pass
try:
    r.use_motion_blur = True; r.motion_blur_shutter = 0.5
except Exception:
    try: ee.use_motion_blur = True; ee.motion_blur_shutter = 0.5
    except Exception: pass
r.film_transparent = True
r.resolution_x = round(RES_H * 9 / 16); r.resolution_y = RES_H; r.resolution_percentage = 100
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.image_settings.compression = 40
sc.view_settings.view_transform = "Standard"
os.makedirs(OUT, exist_ok=True)
for f in range(F0, F1 + 1):
    sc.frame_set(f)
    r.filepath = os.path.join(os.path.abspath(OUT), f"f_{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"FRAME {f}/{NF}", flush=True)
print("SHOT DONE", SHOT)
