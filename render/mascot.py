"""Three mascot ideas in the app's own light: a mochi face with a spa headband, a vanity mirror, a snail with a cream-swirl shell."""
from vessels import *
import sys, time
from PIL import Image, ImageDraw, ImageFilter
from mathutils import Vector
INK='#6A3D55'
def img_mat(name, path, rough=.45, sss=.3, coat=.15):
    m = mat(name, '#FFFFFF', rough, sss=sss, coat=coat); nt, b = nodes(m)
    im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(path); nt.links.new(im.outputs['Color'], b.inputs['Base Color']); return m
def rgb(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
def on_lathe(r_at, ang, z):
    """point on a turned surface, ang measured from the front, + is right"""
    r = r_at(z); return Vector((r*math.sin(ang), -r*math.cos(ang), z))
def prof_r(prof):
    p = sorted(prof, key=lambda q: q[1]); zs=[q[1] for q in p]; rs=[q[0] for q in p]
    return lambda z: float(np.interp(z, zs, rs))
def stick_on(o, p, ang, tiltx=0): o.location = p; o.rotation_euler = (tiltx, 0, ang)
def arc_on(name, r_at, a0, a1, z, dip, m, depth, n=9, off=.004):
    pts=[]
    for i in range(n):
        t=i/(n-1); a=a0+(a1-a0)*t; zz=z-dip*(1-(2*t-1)**2); p=on_lathe(r_at,a,zz); d=Vector((math.sin(a),-math.cos(a),0)); p=p+d*off; pts.append((p.x,p.y,p.z,1))
    return curve(name, pts, depth, m)

def mochi(x=0, band='#C6D6C1', skin='#FFE6D6', eyes='open'):
    raw=[(0,0),(.36,0,.16),(.50,.27,.26),(.455,.60,.26),(.25,.80,.25),(0,.83)]; prof=[q for q in fillet(raw,16)]
    r_at=prof_r([q for q in prof if q[0]>.02]); H=.83
    W,Hh=2048,900; im=Image.new('RGB',(W,Hh),rgb(skin)); bl=Image.new('L',(W,Hh),0); d=ImageDraw.Draw(bl)
    for s in (-1,1):
        cx=W/2+s*W*.118; cy=Hh*(1-.335/H); d.ellipse((cx-92,cy-58,cx+92,cy+58),fill=235)
    bl=bl.filter(ImageFilter.GaussianBlur(30)); im.paste(Image.new('RGB',(W,Hh),rgb('#FF9F86')),(0,0),bl); p=os.path.join(HERE,'mas','skin.png'); im.save(p)
    sk=img_mat('skin',p,.5,sss=.35,coat=.08); ink=mat('ink',INK,.16,coat=.8); terry=mat('terry',band,.95,sss=.15,bump=1.0,bscale=52); cr=mat('dab','#FFFFFF',.22,sss=.4,coat=.5)
    obs=[lathe('body',raw,sk,H=H,seg=200)]
    # headband: a soft roll that hugs the head, higher at the front, with a twist
    zc=.655; ring=[]
    th=np.linspace(0,2*np.pi,161)
    path=[]
    for t in th: path.append((t, zc-.0*np.cos(t)))
    n,k=161,28; rows=[]
    for i,t in enumerate(th):
        front=(1+math.cos(t))/2   # 1 at the front
        z=zc-.045+.085*front; r=r_at(z)+.012; c=np.array([r*math.sin(t),-r*math.cos(t),z]); out=np.array([math.sin(t),-math.cos(t),.25]); out/=np.linalg.norm(out); up=np.cross(out,np.array([math.cos(t),math.sin(t),0])); up/=np.linalg.norm(up)
        if up[2]<0: up=-up
        a=np.linspace(0,2*np.pi,k); rows.append(np.stack([c+out*(.042*math.cos(q))+up*(.088*np.sign(math.sin(q))*abs(math.sin(q))**.8) for q in a]))
    obs.append(mesh_grid('band',np.array(rows),1,terry))
    pf=on_lathe(r_at,0,zc+.04)
    for s in (-1,1):
        o=blob('knot',(0,0,0),(.135,.062,.088),terry); o.location=(s*.088,pf.y-.045,pf.z+.065); o.rotation_euler=(-.35,s*-.52,0); obs.append(o)
    o=blob('knotc',(0,0,0),(.05,.06,.07),terry); o.location=(0,pf.y-.075,pf.z+.03); obs.append(o)
    for s in (-1,1):
        a=s*.40; z=.405; p=on_lathe(r_at,a,z); d=Vector((math.sin(a),-math.cos(a),0))
        if eyes=='open':
            o=blob('eye',(0,0,0),(.043,.022,.056),ink); stick_on(o,p+d*.004,a); obs.append(o)
            h=blob('glint',(0,0,0),(.013,.008,.015),mat('gl','#FFFFFF',.2,emit='#FFFFFF',es=.6)); stick_on(h,p+d*.026+Vector((-.012,0,.022)),a); obs.append(h)
        else: obs.append(arc_on('lid',r_at,a-.11,a+.11,z-.01,-.035 if eyes=='happy' else .03,ink,.0135))
    obs.append(arc_on('mouth',r_at,-.12,.12,.325,.034,ink,.0125))
    # dabs of cream
    for a,z,s in ((.70,.30,.052),(-.62,.27,.043),(.08,.545,.036)):
        p=on_lathe(r_at,a,z); d=Vector((math.sin(a),-math.cos(a),0)); o=blob('dab',(0,0,0),(s,s*.5,s*.92),cr); stick_on(o,p+d*.006,a); obs.append(o)
        q=blob('tip',(0,0,0),(s*.45,s*.42,s*.45),cr); stick_on(q,p+d*(s*.42)+Vector((s*.1,0,s*.12)),a); obs.append(q)
    for o in obs: o.location.x+=x
    return obs

def vanity(x=0, frame=APR):
    fr=mat('fr',frame,.36,sss=.15,coat=.3); gl=mat('gl','#FFF8F3',.12,coat=.8,sss=.1); ink=mat('ink2',INK,.16,coat=.8); ch=mat('champ',CHAMP,.25,metal=1); bl=mat('bl','#FFB79E',.6); cm=mat('cm',CREAM,.34,sss=.2,coat=.3)
    zc=.80; obs=[]
    base=lathe('base',[(0,0),(.27,0,.05),(.25,.10,.07),(.06,.155,.05),(.05,.36),(0,.36)],cm); obs.append(base)
    ring=lathe('ring',[(.355,0,.03),(.47,0,.06),(.47,.15,.06),(.355,.15,.03),(.355,0)],fr); ring.rotation_euler=(math.pi/2,0,0); ring.location=(0,.075,zc); obs.append(ring)
    disc=lathe('disc',[(0,.03),(.36,.03),(.36,.10,.02),(.18,.118,.3),(0,.122)],gl); disc.rotation_euler=(math.pi/2,0,0); disc.location=(0,.075,zc); obs.append(disc)
    f=-.062
    for s in (-1,1):
        o=blob('eye',(s*.135,f,zc+.03),(.04,.02,.052),ink); obs.append(o); h=blob('g',(s*.135-.012,f-.02,zc+.052),(.012,.006,.014),mat('gg','#FFFFFF',.2,emit='#FFFFFF',es=.6)); obs.append(h)
        t=bpy.ops.mesh.primitive_torus_add(major_radius=.112,minor_radius=.014,major_segments=64,location=(s*.135,f-.025,zc+.03),rotation=(math.pi/2,0,0)); o=bpy.context.object; o.data.materials.append(ch); [setattr(q,'use_smooth',True) for q in o.data.polygons]; obs.append(o)
        o=blob('ch',(s*.225,f+.012,zc-.105),(.05,.008,.034),bl); obs.append(o)
    obs.append(curve('bridge',[(-.026,f-.03,zc+.045,1),(0,f-.036,zc+.058,1),(.026,f-.03,zc+.045,1)],.012,ch)); obs.append(curve('m',[(-.05,f-.004,zc-.11,1),(0,f-.008,zc-.142,1),(.05,f-.004,zc-.11,1)],.0125,ink))
    for o in obs: o.location.x+=x
    return obs

def snail(x=0):
    b=mat('sn','#FFE9DB',.45,sss=.35,coat=.12); sh=mat('shell',APR,.36,sss=.2,coat=.3); ink=mat('ink3',INK,.16,coat=.8); ch=mat('champ2',CHAMP,.25,metal=1); bl=mat('bl2','#FFA58B',.6); obs=[]
    # foot and neck
    obs.append(curve('foot',[(-.66,0,.035,.18),(-.42,0,.075,.62),(-.05,0,.11,1),(.27,0,.125,1.05),(.43,-.01,.27,.98),(.46,-.02,.50,1.02)],.135,b,res=40))
    head=blob('head',(.47,-.03,.52),(.185,.17,.165),b); obs.append(head)
    # shell: a soft swirl of cream
    cu=bpy.data.curves.new('sw','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.17; cu.bevel_resolution=10; cu.use_fill_caps=True; n=150; sp=cu.splines.new('NURBS'); sp.points.add(n-1); sp.order_u=4; sp.use_endpoint_u=True
    for i in range(n):
        t=i/(n-1); a=2*math.pi*2.7*t+math.pi*.6; R=.245*(1-t)**.85; z=.27+.50*t**.95; sp.points[i].co=(R*math.cos(a),R*math.sin(a),z,1); sp.points[i].radius=1.0*(1-t)**.62+.05
    ob=bpy.data.objects.new('sw',cu); cu.materials.append(sh); bpy.context.collection.objects.link(ob); ob.location=(-.12,0,0); ob.rotation_euler=(0,-.16,0); obs.append(ob)
    for s,(dx,dy) in ((-1,(-.075,-.07)),(1,(.105,-.05))):
        top=(.47+dx*1.5,-.03+dy*1.2,.88); obs.append(curve('st',[(.47+dx*.7,-.03+dy*.6,.62,1),(.47+dx*1.2,-.03+dy,.76,.85),(top[0],top[1],top[2]-.03,.8)],.034,b))
        o=blob('ball',top,(.078,.078,.078),b); obs.append(o); e=blob('eye',(top[0]+.004,top[1]-.058,top[2]+.004),(.036,.028,.044),ink); obs.append(e); h=blob('g',(top[0]-.008,top[1]-.086,top[2]+.02),(.011,.006,.012),mat('gg2','#FFFFFF',.2,emit='#FFFFFF',es=.6)); obs.append(h)
    for sx in (-.095,.10): obs.append(blob('chk',(.47+sx,-.185 if sx<0 else -.18,.49),(.034,.012,.022),bl))
    obs.append(curve('m',[(.435,-.198,.485,1),(.472,-.206,.462,1),(.51,-.198,.485,1)],.0115,ink))
    for o in obs: o.location.x+=x
    return obs

def stage(mode):
    if mode=='am': world('#FFF9F5',.98); area((-5,-6,6),(0,0,1),4,215,'#FFFAF5')
    else: world('#FFF1EA',.92); area((-5,-6,5),(0,0,1),5,70,'#F6EAF2'); area((4,-5,3),(0,0,.8),3,45,'#FFE3CC')
    bpy.ops.mesh.primitive_plane_add(size=30,location=(0,1.3,0),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(mat('wall','#FFEDE3',.9))
    bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,-.0005)); bpy.context.object.data.materials.append(mat('gd','#FFF3EB',.6))
if __name__=='__main__':
    s=reset(); stage('am'); mochi(-1.35); vanity(0); snail(1.45); ortho(0,.55,4.6,1.55,330); t=time.time(); render(os.path.join(HERE,'..','qa','mas1.png'),36); print('time',time.time()-t)
