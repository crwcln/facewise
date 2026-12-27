"""Every container shape, rendered so the page can tint and label it per product.
Two light passes per part: neutral paint and black paint. Their difference is how much the paint matters at each pixel."""
import sys, time, json, os
from vessels import *
import cv2
OUT=os.path.join(HERE,'out','b'); os.makedirs(OUT,exist_ok=True)
NEU='#E7E7E7'   # about .80 in linear light
MODE={'c':NEU}
def P(name,rough=.36,sss=.14,coat=.28): m=mat(name,MODE['c'],rough,sss=sss,coat=coat); return m
def pumphead(H,w,r=.155,reach=.415):
    z=H+.33
    return [lathe('stem',[(0,H),(.036,H),(.036,z),(0,z)],w),lathe('act',[(0,z-.01),(.118,z-.01,.02),(.118,z+.115,.045),(0,z+.115)],w),curve('spout',[(0,0,z+.065,1),(-.2,0,z+.068,.95),(-reach+.045,0,z+.052,.8),(-reach,0,z,.72)],.05,w)]
# each maker returns body parts and head parts as (object, paint) with paint a = body colour, b = cap colour, f = keeps its own colour
def pump():
    a=P('a'); b=P('b',.34,.15,.3); H=1.24
    return dict(body=[(lathe('body',[(0,0),(.335,0,.045),(.335,H,.17),(.13,H,.02),(.13,H+.05)],a,H=H),'a'),(lathe('collar',[(0,H+.02),(.155,H+.02,.012),(.155,H+.17,.035),(.05,H+.17,.01),(.05,H+.15)],b),'b')],
        head=[(o,'b') for o in pumphead(H,b)],hw=.5,h=1.76,lab=dict(r=.335,z=.556,w=.50,hh=.62))
def slim():
    """airless pump: tall and narrow, small press-down top"""
    a=P('a'); b=P('b',.34,.15,.3); H=.98
    top=[lathe('act',[(0,H+.05),(.105,H+.05,.01),(.112,H+.20,.045),(0,H+.20)],b),curve('nz',[(-.04,0,H+.142,1),(-.13,0,H+.142,.92),(-.178,0,H+.136,.84)],.031,b)]
    return dict(body=[(lathe('body',[(0,0),(.212,0,.035),(.212,H,.04),(0,H)],a,H=H),'a'),(lathe('col',[(0,H),(.150,H,.008),(.150,H+.052,.02),(0,H+.052)],b),'b')],head=[(o,'b') for o in top],hw=.32,h=1.20,lab=dict(r=.212,z=.47,w=.35,hh=.6))
def foam():
    a=P('a'); b=P('b',.34,.15,.3); H=.94; z=H+.16
    top=[lathe('st',[(0,H),(.07,H),(.07,z+.02),(0,z+.02)],b),lathe('act',[(0,z),(.200,z,.03),(.186,z+.17,.07),(0,z+.185)],b),curve('sp',[(-.08,0,z+.088,1),(-.24,0,z+.088,1),(-.335,0,z+.072,.86)],.066,b)]
    return dict(body=[(lathe('body',[(0,0),(.30,0,.05),(.30,H,.16),(.17,H,.02),(.17,H+.03)],a,H=H),'a'),(lathe('col',[(0,H+.01),(.205,H+.01,.012),(.205,H+.13,.03),(0,H+.13)],b),'b')],head=[(o,'b') for o in top],hw=.42,h=1.30,lab=dict(r=.30,z=.42,w=.46,hh=.5))
def flip():
    """toner bottle with a cap"""
    a=P('a'); b=P('b',.34,.15,.3); H=1.02
    return dict(body=[(lathe('body',[(0,0),(.262,0,.045),(.262,H,.13),(.135,H,.015),(.135,H+.03)],a,H=H),'a'),(lathe('cap',[(0,H+.012),(.168,H+.012,.012),(.168,H+.245,.038),(0,H+.245)],b),'b')],hw=.34,h=1.28,lab=dict(r=.262,z=.47,w=.42,hh=.6))
def drop():
    g=clear_glass('glass','#FFF3EA',.1,ior=1.28,tint='#FFF8F2'); lq=P('lq',.3,0,0); m=mat('metal',CHAMP,.26,metal=1); rb=P('rb',.5,.2,0); gl=clear_glass('pip','#FFFFFF',.05,ior=1.2); H=.80
    outer=lathe('glass',[(0,0),(.255,0,.05),(.255,H,.12),(.11,H,.02),(.11,H+.028),(.085,H+.028),(.085,H-.02),(.225,H-.03,.1),(.225,.045,.04),(0,.045)],g,H=H); liq=lathe('liq',[(0,.05),(.219,.05,.04),(.219,.60),(0,.60)],lq)
    top=[(lathe('collar',[(0,H+.03),(.128,H+.03,.008),(.128,H+.21,.02),(.07,H+.21,.01),(.07,H+.2)],m),'f'),(lathe('bulb',[(0,H+.2),(.082,H+.2,.01),(.098,H+.34,.1),(.088,H+.53,.085),(0,H+.53)],rb),'b'),(lathe('pip',[(0,H+.05),(.03,H+.05),(.03,.26,.01),(.012,.16,.005),(0,.16)],gl),'f')]
    return dict(body=[(outer,'f'),(liq,'a')],head=top,hw=.36,h=1.36,under=1,lab=dict(r=.255,z=.346,w=.42,hh=.34))
def oil():
    """clear bottle with a pump, for cleansing oils"""
    g=clear_glass('glass','#FFF6EF',.09,ior=1.26,tint='#FFFAF6'); lq=P('lq',.3,0,0); b=P('b',.34,.15,.3); H=1.06
    outer=lathe('glass',[(0,0),(.285,0,.05),(.285,H,.15),(.12,H,.02),(.12,H+.03),(.09,H+.03),(.09,H-.02),(.255,H-.03,.13),(.255,.045,.04),(0,.045)],g,H=H); liq=lathe('liq',[(0,.05),(.249,.05,.04),(.249,.80),(0,.80)],lq)
    return dict(body=[(outer,'f'),(liq,'a'),(lathe('collar',[(0,H+.02),(.145,H+.02,.012),(.145,H+.16,.035),(.05,H+.16,.01),(.05,H+.14)],b),'b')],head=[(o,'b') for o in pumphead(H-.01,b,reach=.385)],hw=.47,h=1.57,lab=dict(r=.285,z=.44,w=.45,hh=.5))
def spray():
    a=P('a'); b=P('b',.34,.15,.3); H=1.08
    top=[lathe('act',[(0,H+.075),(.098,H+.075,.012),(.104,H+.255,.05),(0,H+.262)],b),blob('nz',(-.062,-.078,H+.178),(.030,.022,.030),mat('nzz','#E9D3C6',.4),24)]
    return dict(body=[(lathe('body',[(0,0),(.225,0,.045),(.225,H,.13),(.10,H,.015),(.10,H+.03)],a,H=H),'a'),(lathe('col',[(0,H+.012),(.128,H+.012,.01),(.128,H+.088,.022),(0,H+.088)],b),'b')],head=[(top[0],'b'),(top[1],'f')],hw=.32,h=1.36,lab=dict(r=.225,z=.50,w=.37,hh=.6))
def tube_():
    a=P('a',.38,.15,.2); b=P('b',.32,.2,.3)
    return dict(body=[(tube('tube',a,.28,1.22,.232,.31,1.33),'a'),(lathe('cap',[(0,0),(.222,0,.03),(.236,.27,.02),(0,.27)],b),'b')],hw=.4,h=1.4,lab=dict(r=.31,z=.70,w=.42,hh=.5,d=.13,flat=1))
def big():
    """larger tube"""
    a=P('a',.4,.12,.2); b=P('b',.36,.15,.3)
    return dict(body=[(tube('tube',a,.24,1.36,.262,.35,1.47),'a'),(lathe('cap',[(0,0),(.25,0,.03),(.266,.23,.02),(0,.23)],b),'b')],hw=.44,h=1.54,lab=dict(r=.345,z=.758,w=.47,hh=.6,d=.15,flat=1))
def mini():
    """small tube with a tall cap: spot treatments, eye creams"""
    a=P('a',.38,.15,.2); b=P('b',.32,.2,.3)
    return dict(body=[(tube('tube',a,.33,.92,.142,.205,1.02),'a'),(lathe('cap',[(0,0),(.118,0,.025),(.138,.32,.015),(0,.32)],b),'b')],hw=.29,h=1.08,lab=dict(r=.205,z=.60,w=.29,hh=.34,d=.09,flat=1))
def lidded(r,h,lh,z,name):
    a=P('a',.3,.25,.35); b=P('b',.36,.12,.25); c=mat('cr','#FFF9F3',.3,sss=.5); t=.06
    base=[(lathe('jar',[(0,0),(r,0,.05),(r,h,.03),(r-t,h,.012),(r-t,h-.12,.02),(0,h-.12)],a,H=h),'a'),(swirl(c,r-t-.02,h-.068),'f')]
    lid=[(lathe('lid',[(0,h-.015),(r+.017,h-.015,.012),(r+.017,h+lh,.05),(0,h+lh)],b),'b')]
    return dict(body=base,head=lid,hw=r+.085,h=h+lh+.08,lab=dict(r=r,z=z,w=r*1.5,hh=h*.78))
def jar(): return lidded(.415,.36,.24,.169,'jar')
def tub(): return lidded(.46,.60,.22,.285,'tub')
def pot(): return lidded(.285,.26,.17,.122,'pot')
def stick():
    a=P('a',.36,.15,.3); b=P('b',.36,.15,.3)
    def ov(o): o.scale=(1.18,.86,1); return o
    return dict(body=[(ov(lathe('base',[(0,0),(.158,0,.03),(.158,.262,.01),(0,.262)],b)),'b'),(ov(lathe('cap',[(0,.27),(.166,.27,.012),(.166,.93,.075),(0,.93)],a,H=.93)),'a')],hw=.30,h=1.0,lab=dict(r=.196,z=.585,w=.31,hh=.42,d=.14))
def bar():
    a=P('a',.42,.35,.12); import bmesh
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,.232)); o=bpy.context.object; o.scale=(.78,.27,.46); bpy.ops.object.transform_apply(scale=True)
    bv=o.modifiers.new('b','BEVEL'); bv.width=.12; bv.segments=14; o.data.materials.append(a)
    for p in o.data.polygons: p.use_smooth=True
    return dict(body=[(o,'a')],hw=.48,h=.54,lab=dict(r=.5,z=.235,w=.56,hh=.3,d=.0,flat=1))
def rinse():
    b=mat('bowl',CREAM,.32,sss=.2,coat=.35); w=mat('water','#DDEBE4',.04,trans=.55,ior=1.33,bump=.35,bscale=5)
    return dict(body=[(lathe('bowl',[(0,0),(.25,0,.03),(.25,.04,.02),(.50,.30,.14),(.52,.44,.012),(.49,.44,.012),(.46,.30,.14),(.23,.08,.02),(0,.08)],b),'f'),(lathe('water',[(0,.375),(.484,.375)],w),'f')],hw=.62,h=.54,lab=None)
ALL2=dict(pump=pump,slim=slim,foam=foam,oil=oil,flip=flip,drop=drop,spray=spray,tube=tube_,big=big,mini=mini,jar=jar,tub=tub,pot=pot,stick=stick,bar=bar,rinse=rinse)
def rig(mode):
    if mode=='am': world('#FFF9F5',.98); area((-5,-6,6),(0,0,1),4,215,'#FFFAF5')
    else: world('#FFF1EA',.92); area((-5,-6,5),(0,0,1),5,70,'#F6EAF2'); area((4,-5,3),(0,0,.8),3,45,'#FFE3CC'); point((1.66,.55,.8),15,'#FFC288',.25); point((1.66,.1,1.5),9,'#FFC896',.3)
def show(objs,on):
    for o,_ in objs: o.hide_render=not on
def rd(p): return cv2.imread(p,-1)
def emit(c,s):
    m=bpy.data.materials.new('e'); nt=m.node_tree if m.use_nodes else None; m.use_nodes=True; nt=m.node_tree; [nt.nodes.remove(n) for n in list(nt.nodes)]
    e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(c,c,c,1); e.inputs[1].default_value=s; o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0],o.inputs[0]); return m
if __name__=='__main__':
    ppu,spp=float(sys.argv[1]),int(sys.argv[2]); which=sys.argv[3].split(',') if len(sys.argv)>3 and sys.argv[3]!='all' else list(ALL2); meta={}
    for k in which:
        for mode in('am','pm'):
            t0=time.time(); p=f'{OUT}/{k}_{mode}'
            for tag,c in (('w',NEU),('k','#000000')):
                MODE['c']=c; s=reset(); s.cycles.max_bounces=8; D=ALL2[k](); rig(mode); body=D['body']; head=D.get('head',[]); hw,h=D['hw'],D['h']
                bpy.ops.mesh.primitive_plane_add(size=30,location=(0,1.3,0),rotation=(math.pi/2,0,0)); wl=bpy.context.object; wl.data.materials.append(mat('wall','#FFF1E8',.9)); wl.visible_camera=False
                bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,-.0005)); gd=bpy.context.object; gd.data.materials.append(mat('gd','#FFF3EB',.6)); gd.visible_camera=False
                W=2*hw+.34; bot=.17; top=h*math.cos(TILT)+.15; H=bot+top; ortho(0,((top-bot)/2)/math.cos(TILT),W,H,ppu)
                s.render.image_settings.color_depth='16'
                n=spp if tag=='w' else max(8,spp//2)
                show(head,False); show(body,True); pass
                s.cycles.samples=n; render16=lambda path: (setattr(s.cycles,'samples',n),setattr(s.cycles,'use_adaptive_sampling',True),setattr(s.cycles,'adaptive_threshold',.02),setattr(s.render,'film_transparent',True),setattr(s.render.image_settings,'file_format','PNG'),setattr(s.render.image_settings,'color_mode','RGBA'),setattr(s.render.image_settings,'color_depth','16'),setattr(s.render,'filepath',path),bpy.ops.render.render(write_still=True))
                render16(p+f'_b{tag}.png')
                if head: show(head,True); show(body,False); render16(p+f'_h{tag}.png'); show(body,True)
                if tag=='w':
                    # contact shadow at half size
                    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,.15,-.001)); fl=bpy.context.object; fl.scale=(14,2.2,1); fl.data.materials.append(mat('fl','#FFF6F0',.5)); fl.is_shadow_catcher=True; wl.hide_render=True; gd.hide_render=True
                    s.render.resolution_percentage=50; n=24; render16(p+'_s.png'); s.render.resolution_percentage=100; bpy.data.objects.remove(fl)
                    if mode=='am' and any(q!='a' for _,q in body):
                        # where the cap colour goes
                        world('#000000',0); [setattr(l.data,'energy',0) for l in bpy.data.objects if l.type=='LIGHT']; wl.hide_render=gd.hide_render=True; show(head,False)
                        e1,e0=emit(1,1),emit(0,0)
                        for o,q in body: o.data.materials.clear(); o.data.materials.append(e1 if q=='b' else e0)
                        n=12; s.cycles.use_denoising=False; render16(f'{OUT}/{k}_m.png')
            meta[k]=dict(w=round(W,4),h=round(H,4),vis=round(h,3),head=bool(head),under=D.get('under',0),lab=D['lab'],gw=round(2*(D['hw']-.085)+.07,3)); print('done',k,mode,round(time.time()-t0,1),flush=True)
        mf=f'{OUT}/meta.json'; old=json.load(open(mf)) if os.path.exists(mf) else {}; old.update(meta); json.dump(old,open(mf,'w'))
