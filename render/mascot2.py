"""The mirror, refined: round on a stand, pill with feet and arms, pill on a stand."""
from mascot import *
def pill_pts(w,h,seg=48):
    R=w/2; p=[]
    for i in range(seg+1): a=math.pi*i/seg; p.append((R*math.cos(a),h/2-R+R*math.sin(a)))
    for i in range(seg+1): a=math.pi+math.pi*i/seg; p.append((R*math.cos(a),-h/2+R+R*math.sin(a)))
    return p
def ring(name,pts,depth,m,loc,flat=1.0):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=depth; cu.bevel_resolution=12; sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1); sp.use_cyclic_u=True; sp.use_smooth=True
    for q,(a,b) in zip(sp.points,pts): q.co=(a,0,b,1)
    o=bpy.data.objects.new(name,cu); cu.materials.append(m); bpy.context.collection.objects.link(o); o.location=loc; o.scale=(1,flat,1); return o
def slab(name,w,h,d,m,loc,bevel=.03):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=d; cu.bevel_depth=bevel; cu.bevel_resolution=8; sp=cu.splines.new('POLY'); pts=pill_pts(w,h); sp.points.add(len(pts)-1); sp.use_cyclic_u=True
    for q,p in zip(sp.points,pts): q.co=(p[0],p[1],0,1)
    o=bpy.data.objects.new(name,cu); cu.materials.append(m); o.rotation_euler=(math.pi/2,0,0); o.location=loc; bpy.context.collection.objects.link(o); return o
def glass_mat():
    """pale glass with a soft diagonal sheen printed in it, so it reads as a mirror at any size"""
    m=mat('mg','#FFF8F3',.1,coat=.9,sss=.08); nt,b=nodes(m); tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,math.radians(33),0); nt.links.new(tc.outputs['Window'] if False else tc.outputs['Object'],mp.inputs[0])
    return m
MATS={}
def mats():
    MATS.update(fr=mat('fr',APR,.36,sss=.15,coat=.3),gl=mat('gl','#FFF6F0',.1,coat=.9,sss=.08),ink=mat('ink',INK,.16,coat=.8),ch=mat('champ',CHAMP,.24,metal=1),bl=mat('bl','#FFB29A',.6),cm=mat('cm',CREAM,.34,sss=.2,coat=.3),wh=mat('wh','#FFFFFF',.2,emit='#FFFFFF',es=.6),sh=mat('sheen','#FFFFFF',.12,emit='#FFFFFF',es=.55))
def face(cx,f,zc,k=1.0,eyes='open',look=0,smile=1.0,gap=.148,gr=.128):
    M=MATS; obs=[]
    for s in (-1,1):
        ex=cx+s*gap*k; ez=zc
        if eyes=='open' or (eyes=='wink' and s<0):
            o=blob('eye',(ex+look*k,f,ez),(.044*k,.022*k,.058*k),M['ink']); obs+= [o,blob('g',(ex+look*k-.014*k,f-.021*k,ez+.024*k),(.0135*k,.006*k,.0155*k),M['wh'])]
        else:
            up=1 if eyes in('happy','wink') else -1; n=9; pts=[(ex+(-1+2*i/(n-1))*.05*k,f-.006*k,ez-.012*k*up+up*.034*k*(1-(2*i/(n-1)-1)**2),1) for i in range(n)]; obs.append(curve('lid',pts,.0135*k,M['ink']))
        bpy.ops.mesh.primitive_torus_add(major_radius=gr*k,minor_radius=.0165*k,major_segments=72,minor_segments=16,location=(ex,f-.034*k,ez),rotation=(math.pi/2,0,0)); o=bpy.context.object; o.data.materials.append(M['ch']); [setattr(q,'use_smooth',True) for q in o.data.polygons]; obs.append(o)
        obs.append(blob('ch',(cx+s*(gap+.092)*k,f+.013*k,zc-.158*k),(.054*k,.008*k,.036*k),M['bl']))
    g=(gap-gr)*k; n=7; obs.append(curve('bridge',[(cx+(-1+2*i/(n-1))*(g+.01*k),f-.036*k,zc+.03*k+.02*k*(1-(2*i/(n-1)-1)**2),1) for i in range(n)],.0135*k,M['ch']))
    n=13; obs.append(curve('m',[(cx+(-1+2*i/(n-1))*.056*k,f-.006*k,zc-.158*k-.036*k*smile*(1-(2*i/(n-1)-1)**2),1) for i in range(n)],.0135*k,M['ink'])); return obs
def round_stand(x):
    M=MATS; zc=.70; o=[lathe('base',[(0,0),(.25,0,.05),(.235,.095,.06),(.075,.135,.05),(.07,.30),(0,.30)],M['cm'])]
    n=96; pts=[(.40*math.cos(2*math.pi*i/n),.40*math.sin(2*math.pi*i/n)) for i in range(n)]; o.append(ring('ring',pts,.075,M['fr'],(0,.0,zc),1.15))
    d=lathe('disc',[(0,0),(.40,0),(.40,.05,.02),(.2,.066,.3),(0,.07)],M['gl']); d.rotation_euler=(math.pi/2,0,0); d.location=(0,.03,zc); o.append(d)
    o+=face(0,-.05,zc+.045,1.0); [setattr(q.location,'x',q.location.x+x) for q in o]; return o
def pill_body(x,w=.78,h=1.02,z0=.075,wave=True,feet=True,**kw):
    M=MATS; zc=z0+h/2+.07; o=[ring('ring',pill_pts(w,h),.075,M['fr'],(0,0,zc),1.2),slab('gl',w-.02,h-.02,.02,M['gl'],(0,.0,zc))]
    if feet:
        for s in (-1,1): o.append(blob('foot',(s*.155,-.03,.055),(.105,.135,.062),M['cm']))
    if wave:
        o.append(curve('armR',[(w/2+.05,0,zc-.12,1),(w/2+.17,-.01,zc-.09,1),(w/2+.235,-.02,zc+.05,1.05)],.05,M['fr'])); o.append(blob('hR',(w/2+.24,-.02,zc+.075),(.066,.06,.066),M['cm']))
        o.append(curve('armL',[(-w/2-.05,0,zc-.13,1),(-w/2-.15,-.01,zc-.19,1),(-w/2-.17,-.03,zc-.30,1.05)],.05,M['fr'])); o.append(blob('hL',(-w/2-.17,-.032,zc-.325),(.066,.06,.066),M['cm']))
    o+=face(0,-.062,zc+.10,1.0,**kw); [setattr(q.location,'x',q.location.x+x) for q in o]; return o
if __name__=='__main__':
    s=reset(); stage('am'); mats(); round_stand(-1.55); pill_body(-.15); pill_body(1.25,w=.86,h=.90,wave=False,eyes='happy'); ortho(0,.6,4.6,1.55,300); t=time.time(); render(os.path.join(HERE,'..','qa','mas2.png'),32); print('time',time.time()-t)
