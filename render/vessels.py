from kit import *

CREAM = '#FFF4EA'; APR = '#FFB890'; SAGE = '#C6D6C1'; CHAMP = '#EBCDB0'

def tube(name, m, z0, z1, r0, wide, H, seg=160, n=40):
    th = -1.5*math.pi+2*math.pi*np.arange(seg+1)/seg
    rows = []
    # round at the cap, flat at the seal
    zs = [z0+.0, z0+.012, z0+.03]+list(np.linspace(z0+.06, z1, n))
    for z in zs:
        t = (z-z0)/(z1-z0); e = t**1.15
        a = r0+(wide-r0)*(t**.9); b = r0*(1-e)**.62+.014*e
        if z < z0+.05:
            k = 1-.05*(1-(z-z0)/.05)**2; a *= k; b *= k
        c, s = np.cos(th), np.sin(th)
        p = 2+1.2*t
        x = a*np.sign(c)*np.abs(c)**(2/p); y = b*np.sign(s)*np.abs(s)**(2/p)
        rows.append(np.stack([x, y, np.full_like(x, z)], -1))
    for z in (z1+.004, z1+.1):
        c, s = np.cos(th), np.sin(th); a = wide*1.0; b = .014
        rows.append(np.stack([a*np.sign(c)*np.abs(c)**.6, b*np.sign(s)*np.abs(s)**.6, np.full_like(c, z)], -1))
    c, s = np.cos(th), np.sin(th)
    rows.append(np.stack([wide*.99*np.sign(c)*np.abs(c)**.6, 0*s, np.full_like(c, z1+.106)], -1))
    return mesh_grid(name, np.array(rows), H, m)

def curve(name, pts, depth, m, res=24, taper=None):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = depth; cu.bevel_resolution = 10; cu.use_fill_caps = True; cu.resolution_u = res
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
    for i, p in enumerate(pts):
        bp = sp.bezier_points[i]; bp.co = p[:3]; bp.handle_left_type = bp.handle_right_type = 'AUTO'; bp.radius = p[3] if len(p) > 3 else 1
    ob = bpy.data.objects.new(name, cu); cu.materials.append(m); bpy.context.collection.objects.link(ob); return ob

def blob(name, loc, scale, m, seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg//2, location=loc); o = bpy.context.object; o.name = name; o.scale = scale
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(m); return o

# every maker returns {layer: [objects]}, plus the framing (half width, height)
def wash():
    b = mat('wash', SAGE, .36, sss=.12, coat=.25, ink='l_wash.png'); w = mat('pump', CREAM, .34, sss=.15, coat=.3)
    H = 1.24
    body = [lathe('body', [(0, 0), (.335, 0, .045), (.335, H, .17), (.13, H, .02), (.13, H+.05)], b, H=H),
            lathe('collar', [(0, H+.02), (.155, H+.02, .012), (.155, H+.17, .035), (.05, H+.17, .01), (.05, H+.15)], w)]
    z = H+.33
    head = [lathe('stem', [(0, H), (.036, H), (.036, z), (0, z)], w),
            lathe('act', [(0, z-.01), (.118, z-.01, .02), (.118, z+.115, .045), (0, z+.115)], w),
            curve('spout', [(0, 0, z+.065, 1), (-.2, 0, z+.068, .95), (-.37, 0, z+.052, .8), (-.415, 0, z+.0, .72)], .05, w)]
    return {'body': body, 'head': head}, (.5, 1.76)

def treat():
    g = clear_glass('glass', '#FFF3EA', .1, ior=1.28, ink='l_treat.png', tint='#FFF8F2'); lq = mat('serum', '#FFDAC3', .3)
    m = mat('metal', CHAMP, .26, metal=1); rb = mat('rubber', CREAM, .5, sss=.2); gl = clear_glass('pip', '#FFFFFF', .05, ior=1.2)
    H = .80
    outer = lathe('glass', [(0, 0), (.255, 0, .05), (.255, H, .12), (.11, H, .02), (.11, H+.028), (.085, H+.028), (.085, H-.02), (.225, H-.03, .1), (.225, .045, .04), (0, .045)], g, H=H)
    liq = lathe('liq', [(0, .05), (.219, .05, .04), (.219, .60), (0, .60)], lq)
    top = [lathe('collar', [(0, H+.03), (.128, H+.03, .008), (.128, H+.21, .02), (.07, H+.21, .01), (.07, H+.2)], m),
           lathe('bulb', [(0, H+.2), (.082, H+.2, .01), (.098, H+.34, .1), (.088, H+.53, .085), (0, H+.53)], rb),
           lathe('pip', [(0, H+.05), (.03, H+.05), (.03, .26, .01), (.012, .16, .005), (0, .16)], gl)]
    return {'body': [outer, liq], 'head': top}, (.36, 1.36)

def swirl(m, r=.335, z=.292):
    n, k = 60, 200; th = 2*math.pi*np.arange(k+1)/k; rows = []
    for i in range(n+1):
        rr = r*i/n; f = i/n
        h = .03*(1-f)**1.5+.013*np.sin(th*1-22*f)*(1-f*.4)*min(1, f*5)
        rows.append(np.stack([rr*np.cos(th), rr*np.sin(th), z+h], -1))
    return mesh_grid('swirl', np.array(rows), 1, m)

def cream():
    b = mat('jar', CREAM, .3, sss=.25, coat=.35, ink='l_cream.png'); l = mat('lid', APR, .36, sss=.12, coat=.25); c = mat('cr', '#FFF9F3', .3, sss=.5)
    base = [lathe('jar', [(0, 0), (.415, 0, .05), (.415, .36, .03), (.355, .36, .012), (.355, .24, .02), (0, .24)], b, H=.36), swirl(c)]
    lid = [lathe('lid', [(0, .345), (.432, .345, .012), (.432, .60, .05), (0, .60)], l)]
    return {'body': base, 'head': lid}, (.5, .68)

def sun_():
    t = mat('tube', '#FBD3BB', .38, sss=.15, coat=.2, ink='l_sun.png'); c = mat('cap', CREAM, .32, sss=.2, coat=.3)
    return {'body': [tube('tube', t, .28, 1.22, .232, .31, 1.33),
            lathe('cap', [(0, 0), (.222, 0, .03), (.236, .27, .02), (0, .27)], c)]}, (.4, 1.4)

def shave():
    t = mat('tube', '#DCD3CC', .4, sss=.12, coat=.2, ink='l_shave.png'); c = mat('cap', '#B9CBB4', .36, sss=.15, coat=.3)
    return {'body': [tube('tube', t, .24, 1.36, .262, .35, 1.47),
            lathe('cap', [(0, 0), (.25, 0, .03), (.266, .23, .02), (0, .23)], c)]}, (.44, 1.54)

def balm():
    b = mat('jar', CREAM, .3, sss=.25, coat=.35, ink='l_balm.png'); l = mat('lid', SAGE, .36, sss=.12, coat=.25)
    return {'body': [lathe('jar', [(0, 0), (.285, 0, .04), (.285, .26, .02), (0, .26)], b, H=.26),
            lathe('lid', [(0, .25), (.298, .25, .012), (.298, .43, .045), (0, .43)], l)]}, (.38, .52)

def rinse():
    b = mat('bowl', CREAM, .32, sss=.2, coat=.35); w = mat('water', '#DDEBE4', .04, trans=.55, ior=1.33, bump=.35, bscale=5)
    return {'body': [lathe('bowl', [(0, 0), (.25, 0, .03), (.25, .04, .02), (.50, .30, .14), (.52, .44, .012), (.49, .44, .012), (.46, .30, .14), (.23, .08, .02), (0, .08)], b),
            lathe('water', [(0, .375), (.484, .375)], w)]}, (.62, .54)

ALL = {'wash': wash, 'treat': treat, 'cream': cream, 'sun': sun_, 'shave': shave, 'balm': balm, 'rinse': rinse}
