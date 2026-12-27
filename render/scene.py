"""The bathroom shelf, by morning and by night."""
from vessels import *
import random

def leaf_mesh(m):
    n, k = 10, 8; rows = []
    for i in range(n+1):
        t = i/n; w = .085*math.sin(math.pi*t**.75)**.9 if 0 < t < 1 else 0
        rows.append([[w*(2*j/k-1), .05*(2*j/k-1)**2*w/.085+.05*t*t, .27*t] for j in range(k+1)])
    ob = mesh_grid('leaf', np.array(rows), 1, m); ob.hide_render = False
    return ob

def plant(x, y, m_leaf, m_stem, m_vase, seed=4, scale=1):
    from mathutils import Vector, Matrix
    obs = [lathe('vase', [(0, 0), (.19, 0, .05), (.25, .34, .22), (.13, .56, .12), (.145, .64, .01), (.12, .64, .01), (.10, .56, .1), (0, .3)], m_vase, seg=240, rib=.028, ribn=26)]
    rnd = random.Random(seed); base = leaf_mesh(m_leaf)
    stems = [((.02, 0, .5), (.10, -.05, 1.3), (.34, -.08, 2.15)), ((-.02, 0, .5), (-.14, -.02, 1.25), (-.10, -.06, 2.5)), ((0, .02, .5), (-.2, .03, 1.0), (-.52, -.02, 1.75)), ((.03, 0, .5), (.24, 0, .95), (.60, -.05, 1.5))]
    for si, st in enumerate(stems):
        p0, p1, p2 = [Vector(p) for p in st]
        obs.append(curve('stem', [tuple(p0)+(1,), tuple(p1)+(.8,), tuple(p2)+(.35,)], .013, m_stem))
        nleaf = 13 if si < 2 else 9
        for i in range(nleaf):
            t = .2+.8*i/(nleaf-1); p = (1-t)**2*p0+2*t*(1-t)*p1*1+t*t*p2; p = p0.lerp(p1, min(1, t*2)).lerp(p1.lerp(p2, max(0, t*2-1)), t)
            tan = (p2-p0).normalized(); side = 1 if i % 2 else -1
            ob = base.copy(); ob.data = base.data; bpy.context.collection.objects.link(ob)
            s = (1.05-.45*t)*(.85+.3*rnd.random()); ob.scale = (s, s, s); ob.location = p
            ob.rotation_euler = (rnd.uniform(-.5, .35), side*(.95-.35*t)+rnd.uniform(-.2, .2)+math.atan2(tan.x, tan.z), rnd.uniform(-.6, .6)); obs.append(ob)
    bpy.data.objects.remove(base)
    for o in obs:
        o.location.x = o.location.x*scale+x; o.location.y = o.location.y*scale+y; o.location.z *= scale; o.scale = [q*scale for q in o.scale]
    return obs

def mushroom(x, y, on):
    shade = mat('shade', '#FFD8BE' if not on else '#FFD3AE', .32, sss=.3, coat=.35, emit='#FFC08A' if on else None, es=.42 if on else 0)
    st = mat('stem', CREAM, .32, sss=.2, coat=.35, emit='#FFD9B8' if on else None, es=.12 if on else 0)
    a = lathe('st', [(0, 0), (.30, 0, .05), (.27, .10, .06), (.13, .34, .3), (.115, .84), (0, .84)], st)
    b = lathe('dome', [(0, .76), (.50, .76, .02), (.57, .80, .05), (.545, 1.04, .22), (.30, 1.21, .22), (0, 1.235)], shade)
    for o in (a, b): o.location = (x, y, 0)

def pill(name, w, h, d, r, m, y, z, x=0, seg=40, bevel=.02):
    """Upright pill (stadium) slab for the mirror and its frame."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = d; cu.bevel_depth = bevel; cu.bevel_resolution = 6
    sp = cu.splines.new('POLY'); R = w/2; pts = []
    for i in range(seg+1): a = math.pi*i/seg; pts.append((R*math.cos(a), h/2-R+R*math.sin(a)))
    for i in range(seg+1): a = math.pi+math.pi*i/seg; pts.append((R*math.cos(a), -h/2+R+R*math.sin(a)))
    sp.points.add(len(pts)-1); sp.use_cyclic_u = True
    for q, p in zip(sp.points, pts): q.co = (p[0], p[1], 0, 1)
    ob = bpy.data.objects.new(name, cu); cu.materials.append(m); ob.rotation_euler = (math.pi/2, 0, 0); ob.location = (x, y, z); bpy.context.collection.objects.link(ob); return ob

WALLY = .95
def terrazzo():
    m = bpy.data.materials.new('terrazzo'); nt, b = nodes(m); b.inputs['Roughness'].default_value = .34; b.inputs['Coat Weight'].default_value = .25; b.inputs['Coat Roughness'].default_value = .2
    tc = nt.nodes.new('ShaderNodeTexCoord'); prev = None; base = lin('#FFFAF5')
    for scale, thr, cols in ((9, .36, ('#FBDCCB', '#E4ECDF', '#F5E6E8', '#FCEDE2')), (19, .33, ('#F9D6C3', '#DCE6D7', '#F0DFE4', '#FFFFFF'))):
        v = nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = scale; nt.links.new(tc.outputs['Object'], v.inputs['Vector'])
        lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = thr; nt.links.new(v.outputs['Distance'], lt.inputs[0])
        ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'; e = ramp.color_ramp.elements
        e[0].position = 0; e[0].color = lin(cols[0]); e[1].position = .28; e[1].color = lin(cols[1])
        for p, c in ((.5, cols[2]), (.72, cols[3])): x = e.new(p); x.color = lin(c)
        sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(v.outputs['Color'], sp.inputs[0]); nt.links.new(sp.outputs[0], ramp.inputs[0])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['A'].default_value = base
        if prev: nt.links.new(prev, mx.inputs['A'])
        nt.links.new(lt.outputs[0], mx.inputs['Factor']); nt.links.new(ramp.outputs[0], mx.inputs['B']); prev = mx.outputs['Result']
    nt.links.new(prev, b.inputs['Base Color']); return m
def build(mode):
    on = mode == 'pm'
    s = reset(); s.cycles.max_bounces = 6
    wall = mat('wall', '#FFF1E8', .9, bump=.1, bscale=6)
    stone = terrazzo()
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, WALLY, 0), rotation=(math.pi/2, 0, 0)); bpy.context.object.data.materials.append(wall)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, (WALLY-.75)/2, -.13)); o = bpy.context.object; o.scale = (40, WALLY+.75, .26)
    bpy.ops.object.transform_apply(scale=True); bv = o.modifiers.new('b', 'BEVEL'); bv.width = .045; bv.segments = 6; o.data.materials.append(stone)
    for p in o.data.polygons: p.use_smooth = True
    # Dewey's body: the mirror itself. His face is drawn in separate layers so it can move.
    from dewey import mk, ring, pill_pts, slab, glints, MATS
    mk(); ring('ring', pill_pts(1.56, 2.16), .088, MATS['fr'], (0, WALLY-.10, 2.18), 1.2); slab('gl', 1.50, 2.10, .02, MATS['gl'], (0, WALLY-.09, 2.18))
    lf = mat('leaf', '#C6D8BF', .5, sss=.2); sm = mat('stm', '#BCCBB0', .6); vs = mat('vase', CREAM, .5, sss=.15)
    plant(-1.72, .26, lf, sm, vs)
    mushroom(1.66, .28, on)
    # towels, seen on wide screens
    tw = [mat('t1', SAGE, .95, bump=.6, bscale=60), mat('t2', '#FFD9C6', .95, bump=.6, bscale=60), mat('t3', CREAM, .95, bump=.6, bscale=60)]
    for i, (w, m) in enumerate(zip((1.25, 1.18, 1.1), tw)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(3.25+.02*i, .15, .13+.235*i)); o = bpy.context.object; o.scale = (w, .8, .22); bpy.ops.object.transform_apply(scale=True)
        bv = o.modifiers.new('b', 'BEVEL'); bv.width = .1; bv.segments = 8; o.data.materials.append(m)
        for p in o.data.polygons: p.use_smooth = True
    if not on:
        world('#FFF9F5', .98)
        area((-5, -6, 6), (0, 0, 1), 4, 170, '#FFFAF5')
        # sun through a paned window, with a branch outside
        d = np.array([.78, .62, -.52]); d = d/np.linalg.norm(d)
        sun(tuple(d), 1.35, '#FFF6EE', 1.4)
        blk = mat('blk', '#808080', 1)
        def bar(cx, cz, w, h, dist=9):
            c = np.array([cx, WALLY, cz])-d*dist
            bpy.ops.mesh.primitive_cube_add(size=1, location=tuple(c)); o = bpy.context.object; o.scale = (w, .02, h); o.data.materials.append(blk)
            o.visible_camera = False; o.visible_diffuse = False; o.visible_glossy = False; o.visible_transmission = False
        # opening spans x -1.9..1.5, z .9..3.9 as seen on the wall
        bar(-21.9, 0, 40, 60); bar(21.6, 0, 40, 60); bar(0, 24.0, 90, 40); bar(0, -19.4, 90, 40)
        bar(-.2, 2.4, .09, 9); bar(0, 2.45, 9, .09)
        base = leaf_mesh(blk); rnd = random.Random(7)
        for i in range(34):
            t = i/33; cx = -2.6+2.6*t; cz = 4.1-1.25*t+.5*math.sin(3*t)
            c = np.array([cx+rnd.uniform(-.15, .15), WALLY, cz+rnd.uniform(-.2, .2)])-d*rnd.uniform(4.5, 6)
            ob = base.copy(); bpy.context.collection.objects.link(ob); ob.location = tuple(c); q = rnd.uniform(1.6, 2.6); ob.scale = (q, q, q); ob.rotation_euler = (rnd.uniform(-.6, .6), rnd.uniform(1.2, 2.6), rnd.uniform(-.7, .7))
            ob.visible_camera = False; ob.visible_diffuse = False; ob.visible_glossy = False; ob.visible_transmission = False
        bpy.data.objects.remove(base)
    else:
        world('#FFF1EA', .92)
        area((-5, -6, 5), (0, 0, 1), 5, 70, '#F6EAF2')
        area((4, -5, 3), (0, 0, .8), 3, 45, '#FFE3CC')
        point((1.66, .28, .66), 13, '#FFC288', .2)
        point((1.66, -.1, 1.5), 7, '#FFC896', .3)
    return s

if __name__ == '__main__':
    import sys, time
    mode, ppu, spp, out = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    build(mode)
    if len(sys.argv) > 5:
        x = -.95
        for k in sys.argv[5].split(','):
            parts, (hw, h) = ALL[k]()
            x += hw*.82
            for obs in parts.values():
                for o in obs: o.location.x += x; o.location.y -= .22
            x += hw*.82
    ortho(0, 1.42, 8.2, 4.9, ppu)
    t = time.time(); render(out, spp); print('time', mode, time.time()-t)
