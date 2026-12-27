"""Dewey: the bathroom mirror, off the wall. Rendered in layers so the page can make him blink, look around and wave."""
from mascot2 import *
import cv2
OUT=os.path.join(HERE,'out','dewey'); os.makedirs(OUT,exist_ok=True)
def rcurve(name,pts,d,m):
    """a stroke with round ends"""
    a,b=pts[0],pts[-1]; return [curve(name,pts,d,m),blob(name+'0',a[:3],(d,d,d),m,24),blob(name+'1',b[:3],(d*(b[3] if len(b)>3 else 1),)*3,m,24)]
def soft_blush():
    m=bpy.data.materials.new('blush'); nt,b=nodes(m); b.inputs['Base Color'].default_value=lin('#FF9C82'); b.inputs['Roughness'].default_value=.7
    tc=nt.nodes.new('ShaderNodeTexCoord'); ln=nt.nodes.new('ShaderNodeVectorMath'); ln.operation='LENGTH'; nt.links.new(tc.outputs['Object'],ln.inputs[0])
    r=nt.nodes.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs['From Min'].default_value=.15; r.inputs['From Max'].default_value=1.0; r.inputs['To Min'].default_value=.9; r.inputs['To Max'].default_value=0; nt.links.new(ln.outputs['Value'],r.inputs[0])
    tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader'); out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]
    nt.links.new(r.outputs[0],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(b.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0]); return m
def disc_xz(name,loc,rx,rz,m):
    bpy.ops.mesh.primitive_circle_add(vertices=48,radius=1,fill_type='NGON',location=loc,rotation=(math.pi/2,0,0)); o=bpy.context.object; o.scale=(rx,rz,1); o.data.materials.append(m); o.name=name; return o
def mk():
    mats(); MATS['gl']=mat('gl2','#FDEDE4',.12,coat=.8,sss=.08); MATS['blush']=soft_blush(); MATS['lens']=mat('lens','#FFFFFF',.15,emit='#FFFFFF',es=.25)
def parts(cx,f,zc,k,rim=.0165,lens=True):
    M=MATS; gap,gr=.148,.128; P={q:[] for q in('glasses','blush','mouth','open','shut','happy')}
    for s in (-1,1):
        ex=cx+s*gap*k
        if lens: P['glasses'].append(disc_xz('lens',(ex,f+.0035*k,zc),gr*k,gr*k,M['lens']))
        bpy.ops.mesh.primitive_torus_add(major_radius=gr*k,minor_radius=rim*k,major_segments=96,minor_segments=20,location=(ex,f-.03*k,zc),rotation=(math.pi/2,0,0)); o=bpy.context.object; o.data.materials.append(M['ch']); [setattr(q,'use_smooth',True) for q in o.data.polygons]; P['glasses'].append(o)
        P['blush'].append(disc_xz('bl',(cx+s*(gap+.085)*k,f+.002*k,zc-.170*k),.098*k,.066*k,M['blush']))
        P['open']+=[blob('eye',(ex,f,zc),(.046*k,.022*k,.060*k),M['ink']),blob('g',(ex-.015*k,f-.021*k,zc+.025*k),(.0145*k,.006*k,.0165*k),M['wh'])]
        for nm,up in(('shut',-1),('happy',1)):
            n=11; P[nm]+=(rcurve(nm,[(ex+(-1+2*i/(n-1))*.052*k,f-.006*k,zc-.014*k*up+up*.036*k*(1-(2*i/(n-1)-1)**2),1) for i in range(n)],.0145*k,M['ink']))
    g=(gap-gr)*k; n=9; P['glasses'].append(curve('bridge',[(cx+(-1+2*i/(n-1))*(g+.012*k),f-.032*k,zc+.03*k+.022*k*(1-(2*i/(n-1)-1)**2),1) for i in range(n)],rim*.86*k,M['ch']))
    n=17; P['mouth']+=rcurve('m',[(cx+(-1+2*i/(n-1))*.066*k,f-.006*k,zc-.168*k-.036*k*(1-abs(2*i/(n-1)-1)**2.2),1) for i in range(n)],.0145*k,M['ink']); return P
def glints(cx,f,zc,w,h):
    o=[]
    for (x0,z0,x1,z1,d) in ((.16,-.36,.30,-.20,.017),(.245,-.355,.315,-.275,.0125)):
        o+=rcurve('gl',[(cx+x0*w,f,zc+z0*h,1),(cx+(x0+x1)/2*w,f,zc+(z0+z1)/2*h,1),(cx+x1*w,f,zc+z1*h,1)],d,MATS['wh'])
    return o
def dewey(w=.84,h=1.02,z0=.075,k=1.12):
    M=MATS; zc=z0+h/2+.075; f=-.055
    P=parts(0,f,zc+.085,k); P['body']=[ring('ring',pill_pts(w,h),.078,M['fr'],(0,0,zc),1.2),slab('gl',w-.02,h-.02,.02,M['gl'],(0,0,zc))]+[blob('foot',(s*.165,-.03,.055),(.112,.14,.064),M['cm']) for s in(-1,1)]+glints(0,f+.004,zc,w,h)
    y=zc-.13
    P['armU']=[curve('aU',[(w/2+.02,.02,y,1),(w/2+.13,.01,y+.005,1),(w/2+.215,0,y+.075,1),(w/2+.25,0,y+.20,1.02)],.052,M['fr']),blob('hU',(w/2+.255,0,y+.235),(.072,.064,.072),M['cm'])]
    P['armD']=[curve('aD',[(-w/2-.02,.02,y,1),(-w/2-.10,.01,y-.03,1),(-w/2-.145,0,y-.10,1),(-w/2-.15,-.01,y-.20,1.02)],.052,M['fr']),blob('hD',(-w/2-.15,-.012,y-.235),(.072,.064,.072),M['cm'])]
    return P,(w/2+.02,y,zc)
def rig(mode):
    if mode=='am': world('#FFF9F5',.98); area((-5,-6,6),(0,0,1),4,215,'#FFFAF5')
    else:
        world('#FFF1EA',.92); area((-5,-6,5),(0,0,1),5,70,'#F6EAF2'); area((4,-5,3),(0,0,.8),3,45,'#FFE3CC'); point((1.66,.55,.8),15,'#FFC288',.25); point((1.66,.1,1.5),9,'#FFC896',.3)
def room():
    bpy.ops.mesh.primitive_plane_add(size=30,location=(0,1.3,0),rotation=(math.pi/2,0,0)); wl=bpy.context.object; wl.data.materials.append(mat('wall','#FFF1E8',.9)); wl.visible_camera=False
    bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,-.0005)); gd=bpy.context.object; gd.data.materials.append(mat('gd','#FFF3EB',.6)); gd.visible_camera=False
def layer(P,seen,lit,path,spp):
    """draw only `seen`; `lit` parts stay in the light but out of the picture; the rest are away"""
    for k,obs in P.items():
        for o in obs: o.hide_render=not(k in seen or k in lit); o.visible_camera=k in seen
    render(path,spp,True)
if __name__=='__main__':
    ppu=int(sys.argv[1]); spp=int(sys.argv[2]); t=time.time()
    if 'body' in sys.argv[3]:
        for mode in('am','pm'):
            s=reset(); rig(mode); room(); mk(); P,(sx,sy,zc)=dewey(); W,Ht=1.62,1.42; ortho(0,(Ht/2-.10)/math.cos(TILT),W,Ht,ppu)
            all_=('body','glasses','blush','mouth')
            layer(P,all_,(),f'{OUT}/body_{mode}.png',spp)
            for a in('armU','armD'): layer(P,(a,),(),f'{OUT}/{a}_{mode}.png',spp)
            for e in('open','shut','happy'): layer(P,(e,),all_,f'{OUT}/{e}_{mode}.png',spp)
            json_={'w':W,'h':Ht,'b':.10*1,'sx':sx,'sy':sy}; import json; json.dump(json_,open(f'{OUT}/meta.json','w'))
    if 'head' in sys.argv[3]:
        # head only, bigger features: the logo
        for nm,ey in(('head','open'),('head-happy','happy')):
            s=reset(); rig('am'); room(); mk(); w,h=.94,1.04; zc=.7; P=parts(0,-.055,zc+.055,1.32,rim=.0215); P['body']=[ring('ring',pill_pts(w,h),.084,MATS['fr'],(0,0,zc),1.2),slab('gl',w-.02,h-.02,.02,MATS['gl'],(0,0,zc))]+glints(0,-.05,zc,w,h)
            ortho(0,zc/1.0,1.24,1.24,ppu*1.7); layer(P,('body','glasses','blush','mouth',ey),(),f'{OUT}/{nm}.png',spp)
    print('time',time.time()-t)
