# Shared blocky-3D helpers for every Completely Absurd video (the house style).
# Works in Eevee AND Cycles, on any GPU or CPU: the toon look is self-computed N.L -> hard bands -> Emission
# (bible: robust toon, no BSDF, so the RX 6700 XT and the cloud render identically).
# Usage inside Blender:  exec(open('<repo>/brand/blk_helpers.py').read())
import bpy, bmesh, math
from mathutils import Vector

LIGHT_DIR = Vector((-0.45, -0.75, 0.55)).normalized()   # key light direction used by every toon material
INK = '#2a1630'                                          # outline colour: dark purple, never pure black
OUTL_SCALE = 1.0                                         # global outline thickness multiplier (per shot/camera distance)

def srgb(h):
    h = h.lstrip('#'); return tuple((int(h[i:i+2], 16) / 255) ** 2.2 for i in (0, 2, 4))

STYLE = 'toon'   # 'toon' = flat 2-band emission (robust, no cast shadows) | 'lit' = real light, cast shadows, AO (diorama look)

def toon(name, base, shadow, bands=(0.42,), light=None):
    """2-band toon. base/shadow = hex. Shadow colour is coloured (never grey). STYLE='lit' -> soft lit material instead."""
    m = bpy.data.materials.get(name)
    if m: return m
    if STYLE == 'lit':
        m = bpy.data.materials.new(name); m.use_nodes = True; bs = m.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value = (*srgb(base), 1); bs.inputs['Roughness'].default_value = 0.75
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
    geo = nt.nodes.new('ShaderNodeNewGeometry'); dot = nt.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    L = light or LIGHT_DIR; dot.inputs[1].default_value = (L.x, L.y, L.z)
    nt.links.new(geo.outputs['Normal'], dot.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'
    e = ramp.color_ramp.elements; e[0].color = (*srgb(shadow), 1); e[1].position = bands[0]; e[1].color = (*srgb(base), 1)
    maprange = nt.nodes.new('ShaderNodeMapRange'); maprange.inputs['From Min'].default_value = -1; maprange.inputs['From Max'].default_value = 1
    nt.links.new(dot.outputs['Value'], maprange.inputs['Value']); nt.links.new(maprange.outputs['Result'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], em.inputs['Color']); nt.links.new(em.outputs[0], out.inputs[0])
    return m

def flat(name, hexc, strength=1.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (*srgb(hexc), 1); e.inputs['Strength'].default_value = strength
    nt.links.new(e.outputs[0], o.inputs[0]); return m

def ink_mat():
    """Inverted-hull outline: the flipped hull's near side is back-facing -> transparent, far side -> ink (Eevee + Cycles)."""
    m = bpy.data.materials.get('INK')
    if m: return m
    m = bpy.data.materials.new('INK'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); geo = nt.nodes.new('ShaderNodeNewGeometry')
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb(INK), 1)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(geo.outputs['Backfacing'], mix.inputs['Fac']); nt.links.new(em.outputs[0], mix.inputs[1]); nt.links.new(tr.outputs[0], mix.inputs[2])
    lp = nt.nodes.new('ShaderNodeLightPath'); mix2 = nt.nodes.new('ShaderNodeMixShader')     # outlines never cast shadows (camera rays only)
    nt.links.new(lp.outputs['Is Camera Ray'], mix2.inputs['Fac']); nt.links.new(tr.outputs[0], mix2.inputs[1]); nt.links.new(mix.outputs[0], mix2.inputs[2])
    nt.links.new(mix2.outputs[0], out.inputs[0])
    try: m.surface_render_method = 'DITHERED'
    except Exception: pass
    m.use_backface_culling = False
    return m

def outline(o, thick=0.012):
    if o.type != 'MESH' or thick <= 0: return
    if 'INK' not in o.data.materials: o.data.materials.append(ink_mat())
    s = o.modifiers.new('ink', 'SOLIDIFY'); s.thickness = thick * OUTL_SCALE; s.offset = 1; s.use_flip_normals = True
    s.material_offset = len(o.data.materials) - 1; s.use_rim = False

def col(name):
    sc = bpy.context.scene; c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c

def piv(name, c, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); c.objects.link(e); e.location = loc; e.parent = parent; e.rotation_euler = rot
    e.empty_display_size = 0.1; return e

def cube(name, c, loc, size, m, parent=None, rot=(0, 0, 0), outl=0.012):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); c.objects.link(o); me.materials.append(m)
    o.location = loc; o.rotation_euler = rot; o.parent = parent
    outline(o, outl); return o

def text(name, c, body, loc, size, m, parent=None, rot=(math.pi / 2, 0, 0), extrude=0.01, font=None):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.extrude = extrude; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    if font: cu.font = bpy.data.fonts.load(font, check_existing=True)
    o = bpy.data.objects.new(name, cu); c.objects.link(o); cu.materials.append(m); o.location = loc; o.rotation_euler = rot; o.parent = parent
    return o

def camera(name, c, loc, target, lens=35, roll=0.0):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 500
    cm = bpy.data.objects.new(name, cd); c.objects.link(cm); cm.location = loc
    d = Vector(target) - Vector(loc); cm.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cm.rotation_euler.rotate_axis('Z', roll)
    bpy.context.scene.camera = cm; return cm

def render_setup(w=1080, h=1920, engine='CYCLES', samples=24, bg='#1d1626'):
    sc = bpy.context.scene; sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    sc.render.engine = 'CYCLES' if engine == 'CYCLES' else 'BLENDER_EEVEE'
    if engine == 'CYCLES':
        sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
        sc.cycles.max_bounces = 2; sc.cycles.transparent_max_bounces = 16
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    w_ = sc.world or bpy.data.worlds.new('W'); sc.world = w_; w_.use_nodes = True
    w_.node_tree.nodes['Background'].inputs['Color'].default_value = (*srgb(bg), 1)

def lit_setup(sun_dir=(-0.5, -0.8, 0.9), sun_col='#ffd9a8', sun_power=4.5, sky_top='#7fb4e6', sky_hor='#ffd2a0', fill=0.9):
    """Real lighting for STYLE='lit': warm sun with soft shadows, sky gradient world as fill, AO."""
    sc = bpy.context.scene
    ld = bpy.data.lights.new('SUN', 'SUN'); ld.energy = sun_power; ld.color = srgb(sun_col); ld.angle = math.radians(6)
    lo = bpy.data.objects.new('SUN', ld); sc.collection.objects.link(lo)
    lo.rotation_euler = Vector(sun_dir).to_track_quat('Z', 'Y').to_euler()
    w = sc.world; nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = fill
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.45; ramp.color_ramp.elements[0].color = (*srgb(sky_hor), 1)
    ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (*srgb(sky_top), 1)
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; mr.inputs['From Max'].default_value = 1
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color']); nt.links.new(bg.outputs[0], out.inputs[0])
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'   # keep the brand colours saturated
    sc.cycles.max_bounces = 4; sc.cycles.samples = max(sc.cycles.samples, 48)

def dof(cam, target_obj, fstop=2.8):
    cam.data.dof.use_dof = True; cam.data.dof.focus_object = target_obj; cam.data.dof.aperture_fstop = fstop
