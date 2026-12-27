"""Render each bottle on its own, in morning and night light, as transparent layers."""
import sys, time, json, os
from vessels import *
import cv2
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
ppu, spp = float(sys.argv[1]), int(sys.argv[2]); which = sys.argv[3].split(',') if len(sys.argv) > 3 else list(ALL)
SH = np.array([0x5C, 0x7A, 0xA8][::1])  # shadow tint, BGR of a warm brown
meta = {}
def rig(mode):
    if mode == 'am':
        world('#FFF9F5', .98); area((-5, -6, 6), (0, 0, 1), 4, 215, '#FFFAF5')
    else:
        world('#FFF1EA', .92); area((-5, -6, 5), (0, 0, 1), 5, 70, '#F6EAF2'); area((4, -5, 3), (0, 0, .8), 3, 45, '#FFE3CC')
        point((1.66, .55, .8), 15, '#FFC288', .25); point((1.66, .1, 1.5), 9, '#FFC896', .3)
def render_half(path):
    s = bpy.context.scene; s.cycles.samples = 24; s.render.film_transparent = True; s.render.image_settings.color_mode = 'RGBA'; s.render.filepath = path; bpy.ops.render.render(write_still=True)
for k in which:
    for mode in ('am', 'pm'):
        t0 = time.time(); s = reset(); s.cycles.max_bounces = 8
        parts, (hw, h) = ALL[k](); rig(mode)
        # the real shelf and wall shape the light but stay out of the picture
        bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 1.3, 0), rotation=(math.pi/2, 0, 0)); wl = bpy.context.object; wl.data.materials.append(mat('wall', '#FFF1E8', .9)); wl.visible_camera = False
        bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -.0005)); gd = bpy.context.object; gd.data.materials.append(mat('gd', '#FFF3EB', .6)); gd.visible_camera = False
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, .15, -.001)); fl = bpy.context.object; fl.scale = (14, 2.2, 1); fl.data.materials.append(mat('fl', '#FFF6F0', .5)); fl.is_shadow_catcher = True; fl.hide_render = True
        W = 2*hw+.34; bot = .17; top = h*math.cos(TILT)+.05+.1; H = bot+top
        cam = ortho(0, ((top-bot)/2)/math.cos(TILT), W, H, ppu)
        meta[k] = {'w': round(W, 4), 'h': round(H, 4), 'b': bot, 'head': 'head' in parts}
        for o in parts.get('head', []): o.hide_render = True
        p = f'{OUT}/_{k}_{mode}'
        render(p+'_b.png', spp, True); a = cv2.imread(p+'_b.png', -1).astype(np.float32)/255
        if 'head' in parts:
            for o in parts['head']: o.hide_render = False
            for o in parts['body']: o.hide_render = True
            render(p+'_h.png', spp, True); cv2.imwrite(f'{OUT}/{k}-top_{mode}.png', cv2.imread(p+'_h.png', -1)); os.remove(p+'_h.png')
            for o in parts['body']: o.hide_render = False
        # shadow on the shelf: small and soft, so half size is plenty
        fl.hide_render = False; wl.hide_render = True; gd.hide_render = True; s.render.resolution_percentage = 50
        render_half(p+'_s.png'); sh = cv2.imread(p+'_s.png', -1).astype(np.float32)[..., 3]/255; m = a[..., 3]
        ms = cv2.resize(m, (sh.shape[1], sh.shape[0]), interpolation=cv2.INTER_AREA); hp = ppu/2
        free = (ms < .004).astype(np.float32); r = max(2, hp/22)
        num = cv2.GaussianBlur(sh*free, (0, 0), r); den = cv2.GaussianBlur(free, (0, 0), r); As = np.where(free > 0, sh, num/np.maximum(den, 1e-3))
        hh = As.shape[0]; cut = max(0, int(hh-(bot+.2)*hp)); ramp = int(.06*hp)+1; As[:cut] = 0; As[cut:cut+ramp] *= np.linspace(0, 1, ramp)[:, None]
        ex = int(.1*hp)+1; As *= np.minimum(1, np.minimum(np.arange(As.shape[1]), np.arange(As.shape[1])[::-1])/ex)[None, :]
        As = cv2.resize(cv2.GaussianBlur(As, (0, 0), 1), (m.shape[1], m.shape[0]), interpolation=cv2.INTER_LINEAR)
        As = np.clip(As*1.0, 0, 1)*(1-m); oa = m+As; tint = (SH/255.).reshape(1, 1, 3)
        col = (a[..., :3]*m[..., None]+tint*As[..., None])/np.maximum(oa, 1e-4)[..., None]
        cv2.imwrite(f'{OUT}/{k}_{mode}.png', (np.dstack([np.clip(col, 0, 1), oa])*255+.5).astype(np.uint8))
        for q in ('_b.png', '_s.png'): os.remove(p+q)
        print('done', k, mode, round(time.time()-t0, 1), flush=True)
old = json.load(open(f'{OUT}/meta.json')) if os.path.exists(f'{OUT}/meta.json') else {}
old.update(meta); json.dump(old, open(f'{OUT}/meta.json', 'w'))
