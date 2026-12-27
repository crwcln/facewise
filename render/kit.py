"""Shared helpers: lathe-turned bottles, materials, lights and cameras (1 unit = 10 cm)."""
import bpy, math, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
TILT = math.radians(9)

def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple((x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4) for x in c) + (1.0,)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'
    s.cycles.use_denoising = True
    try: s.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception as e: print('denoiser', e)
    s.cycles.max_bounces = 8; s.cycles.transmission_bounces = 8; s.cycles.glossy_bounces = 4
    s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False
    s.cycles.sample_clamp_indirect = 3
    s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'
    s.render.threads_mode = 'AUTO'
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    return s

def world(col, strength):
    bg = bpy.context.scene.world.node_tree.nodes.get('Background')
    if bg is None:
        nt = bpy.context.scene.world.node_tree
        bg = nt.nodes.new('ShaderNodeBackground'); out = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0], out.inputs[0])
    bg.inputs[0].default_value = lin(col); bg.inputs[1].default_value = strength

def fillet(pts, seg=10):
    out = []; n = len(pts)
    for i, q in enumerate(pts):
        x, y = q[0], q[1]; rad = q[2] if len(q) > 2 else 0
        if i in (0, n-1) or rad <= 0: out.append((x, y)); continue
        p0 = np.array(pts[i-1][:2], float); p = np.array((x, y), float); p1 = np.array(pts[i+1][:2], float)
        a = p0-p; b = p1-p; la = np.linalg.norm(a); lb = np.linalg.norm(b); a /= la; b /= lb
        ang = math.acos(float(np.clip(a@b, -1, 1)))
        d = min(rad/math.tan(ang/2), la*.495, lb*.495); r = d*math.tan(ang/2)
        t0 = p+a*d; t1 = p+b*d
        c = p+(a+b)/np.linalg.norm(a+b)*(r/math.sin(ang/2))
        a0 = math.atan2(t0[1]-c[1], t0[0]-c[0]); a1 = math.atan2(t1[1]-c[1], t1[0]-c[0])
        da = (a1-a0+math.pi) % (2*math.pi)-math.pi
        for k in range(seg+1):
            th = a0+da*k/seg; out.append((c[0]+r*math.cos(th), c[1]+r*math.sin(th)))
    return out

def mesh_grid(name, rows, H, mat, closed_u=True):
    """rows: array (m, n, 3); u goes round, v follows height/H"""
    m, n, _ = rows.shape
    verts = rows.reshape(-1, 3).tolist()
    faces = [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for i in range(m-1) for j in range(n-1)]
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    uv = me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index; i, j = divmod(vi, n)
            uv.data[li].uv = (j/(n-1), verts[vi][2]/H)
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    if mat: me.materials.append(mat)
    wn = ob.modifiers.new('wn', 'WEIGHTED_NORMAL'); wn.keep_sharp = True
    return ob

def lathe(name, pts, mat, H=None, seg=160, rib=0, ribn=0):
    prof = fillet(pts); H = H or max(p[1] for p in prof)
    th = -1.5*math.pi+2*math.pi*np.arange(seg+1)/seg
    rows = np.zeros((len(prof), seg+1, 3))
    for i, (r, z) in enumerate(prof):
        rr = r*(1+rib*np.cos(ribn*th)) if rib else r
        rows[i, :, 0] = rr*np.cos(th); rows[i, :, 1] = rr*np.sin(th); rows[i, :, 2] = z
    return mesh_grid(name, rows, H, mat)

def clear_glass(name, col, rough=.12, ior=1.3, ink=None, inkcol='#70425A', tint=None):
    """Glass that lets light through to whatever is inside it (shadow and diffuse rays pass)."""
    m = bpy.data.materials.new(name); nt, b = nodes(m)
    b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = rough; b.inputs['IOR'].default_value = ior; b.inputs['Transmission Weight'].default_value = 1
    lp = nt.nodes.new('ShaderNodeLightPath'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = lin(tint or col)
    mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; nt.links.new(lp.outputs['Is Shadow Ray'], mx.inputs[0]); nt.links.new(lp.outputs['Is Diffuse Ray'], mx.inputs[1])
    ms = nt.nodes.new('ShaderNodeMixShader'); out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    nt.links.new(mx.outputs[0], ms.inputs[0]); nt.links.new(b.outputs[0], ms.inputs[1]); nt.links.new(tr.outputs[0], ms.inputs[2]); last = ms
    if ink:
        im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(HERE, ink)); im.image.colorspace_settings.name = 'Non-Color'; im.extension = 'CLIP'
        d = nt.nodes.new('ShaderNodeBsdfPrincipled'); d.inputs['Base Color'].default_value = lin(inkcol); d.inputs['Roughness'].default_value = .5
        # print on the outside only, so it is not seen again through the back
        geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Normal'], sep.inputs[0])
        lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0; nt.links.new(sep.outputs['Y'], lt.inputs[0])
        f = nt.nodes.new('ShaderNodeMath'); f.operation = 'MULTIPLY'; nt.links.new(im.outputs['Color'], f.inputs[0]); nt.links.new(lt.outputs[0], f.inputs[1])
        m2 = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(f.outputs[0], m2.inputs[0]); nt.links.new(ms.outputs[0], m2.inputs[1]); nt.links.new(d.outputs[0], m2.inputs[2]); last = m2
    nt.links.new(last.outputs[0], out.inputs[0]); return m

def nodes(mat):
    mat.use_nodes = True; nt = mat.node_tree
    b = nt.nodes.get('Principled BSDF')
    if b is None:
        b = nt.nodes.new('ShaderNodeBsdfPrincipled'); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(b.outputs[0], o.inputs[0])
    return nt, b

def mat(name, col, rough=.42, metal=0, sss=0, coat=0, trans=0, ior=1.45, emit=None, es=0, ink=None, inkcol='#70425A', noise=None, bump=0, bscale=40):
    m = bpy.data.materials.new(name); nt, b = nodes(m); I = b.inputs
    I['Base Color'].default_value = lin(col); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal
    I['IOR'].default_value = ior; I['Transmission Weight'].default_value = trans
    if sss:
        I['Subsurface Weight'].default_value = sss; I['Subsurface Radius'].default_value = (1, .6, .45); I['Subsurface Scale'].default_value = .08
    if coat:
        I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .18
    if emit:
        I['Emission Color'].default_value = lin(emit); I['Emission Strength'].default_value = es
    src = None
    if noise:
        t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = noise[1]; t.inputs['Detail'].default_value = 5
        tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], t.inputs['Vector'])
        r = nt.nodes.new('ShaderNodeMix'); r.data_type = 'RGBA'; r.inputs['A'].default_value = lin(col); r.inputs['B'].default_value = lin(noise[0])
        c = nt.nodes.new('ShaderNodeMapRange'); c.inputs['From Min'].default_value = .35; c.inputs['From Max'].default_value = .65
        nt.links.new(t.outputs[0], c.inputs[0]); nt.links.new(c.outputs[0], r.inputs['Factor']); src = r.outputs['Result']
        nt.links.new(src, I['Base Color'])
    if bump:
        t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = bscale; t.inputs['Detail'].default_value = 6
        tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], t.inputs['Vector'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .02
        nt.links.new(t.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], I['Normal'])
    if ink:
        im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(HERE, ink)); im.image.colorspace_settings.name = 'Non-Color'
        im.extension = 'CLIP'
        d = nt.nodes.new('ShaderNodeBsdfPrincipled'); d.inputs['Base Color'].default_value = lin(inkcol); d.inputs['Roughness'].default_value = .5
        mx = nt.nodes.new('ShaderNodeMixShader'); out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
        nt.links.new(im.outputs['Color'], mx.inputs[0]); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(d.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs[0])
    return m

def area(loc, target, size, power, col, size_y=None):
    from mathutils import Vector
    l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size = size; l.size_y = size_y or size; l.energy = power; l.color = lin(col)[:3]
    o = bpy.data.objects.new('a', l); o.location = loc
    o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(o); return o

def point(loc, power, col, r=.1):
    l = bpy.data.lights.new('p', 'POINT'); l.energy = power; l.color = lin(col)[:3]; l.shadow_soft_size = r
    o = bpy.data.objects.new('p', l); o.location = loc; bpy.context.collection.objects.link(o); return o

def sun(direction, strength, col, angle):
    from mathutils import Vector
    l = bpy.data.lights.new('s', 'SUN'); l.energy = strength; l.color = lin(col)[:3]; l.angle = math.radians(angle)
    o = bpy.data.objects.new('s', l); o.rotation_euler = Vector(direction).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(o); return o

def ortho(cx, cz, w, h, ppu):
    """Orthographic camera tilted down; frame is w x h units on the plane facing the camera, centred on (cx, 0, cz)."""
    s = bpy.context.scene; c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(w, h); c.clip_end = 200
    o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o)
    d = 40; o.location = (cx, -d*math.cos(TILT), cz+d*math.sin(TILT)); o.rotation_euler = (math.pi/2-TILT, 0, 0)
    s.camera = o; s.render.resolution_x = round(w*ppu); s.render.resolution_y = round(h*ppu); s.render.resolution_percentage = 100
    return o

def render(path, spp, transparent=False):
    s = bpy.context.scene; s.cycles.samples = spp; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .02
    s.render.film_transparent = transparent; s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'; s.render.image_settings.color_depth = '8'
    s.render.filepath = path; bpy.ops.render.render(write_still=True)
