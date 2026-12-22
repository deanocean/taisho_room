"""Builds the Taisho room in metres.  +X = along the window wall, +Y = towards the garden, room corner at the origin."""
import bpy, os, sys, json, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); TEX=os.path.join(HERE,'..','assets','tex')
from geo import *
import geo
from numpy import pi,sin,cos
bpy.ops.wm.read_factory_settings(use_empty=True)
# material table, shared with the web viewer
def m(tex=None,col=(1,1,1),rough=.5,metal=0,n=None,ns=1,rt=None,**k): return dict(tex=tex,col=col,rough=rough,metal=metal,n=n,ns=ns,rt=rt,**k)
MATS=dict(
 walnut=m('walnut.jpg',(.60,.70,.74),rough=.36,n='walnut_n.jpg',ns=.5), walnut_dk=m('walnut.jpg',(.40,.45,.47),.38,n='walnut_n.jpg',ns=.5), mahog=m('mahog.jpg',(.56,.54,.52),.27,n='walnut_n.jpg',ns=.35),
 floor=m('floor.jpg',(.85,.8,.78),rt='floor_r.jpg',rough=1,n='floor_n.jpg',ns=.6), table=m('table.jpg',(.84,.92,.98),rough=1,rt='table_r.jpg',n='table_n.jpg',ns=.7,refl=1),
 paper=m('wallpaper.jpg',(.93,.9,.84),rough=.85,n='wallpaper_n.jpg',ns=.6), plaster=m(col=(.72,.67,.58),rough=.95),
 rug=m('rug.jpg',(.80,.75,.72),rough=.97,n='rug_n.jpg',ns=.6,nrep=(3,4.5)), velvet=m('velvet.jpg',(.62,.40,.50),rough=.85,n='velvet_n.jpg',ns=.5,sheen=(.75,.16,.22)),
 drape=m('lace.webp',(.82,.71,.62),rough=.9,trans=.35,opaque=1), sheer=m('lace.webp',(.95,.93,.88),rough=.9,trans=.6,alpha=1),
 por=m(col=(.88,.84,.77),rough=.10), pot=m('pot.jpg',rough=.10), lid=m('lid.jpg',rough=.10), sugar=m('sugar.jpg',rough=.10), cup=m('cup.jpg',rough=.10), plate=m('plate.jpg',rough=.10), saucer=m('saucer.jpg',rough=.10),
 gilt=m(col=(.72,.52,.26),rough=.28,metal=1), gold=m(col=(.86,.62,.28),rough=.20,metal=1), brass=m(col=(.42,.30,.14),rough=.34,metal=1), silver=m(col=(.62,.58,.52),rough=.2,metal=1), iron=m(col=(.10,.09,.08),rough=.45,metal=.8),
 tea=m(col=(.30,.075,.018),rough=.03), linen=m('linen.jpg',rough=.95,n='linen_n.jpg',ns=.7),
 castella=m('castella.jpg',rough=.95,n='castella_n.jpg',ns=.8), crust=m('crust.jpg',rough=.55), cookie=m('cookie.jpg',rough=.9,n='cookie_n.jpg',ns=.8),
 pageL=m('pageL.jpg',rough=.9), pageR=m('pageR.jpg',rough=.9), edges=m('edges.jpg',rough=.95), cover=m(col=(.13,.06,.03),rough=.6),
 spines=m('spines.jpg',(.8,.76,.72),rough=.5), etching=m('etching.jpg',rough=.8), dial=m('clock.jpg',rough=.45), black=m(col=(.012,.01,.009),rough=.35), bisque=m(col=(.75,.70,.60),rough=.6),
 petal_w=m('petal_w.jpg',rough=.7,trans=.3,two=1), petal_p=m('petal_p.jpg',rough=.7,trans=.25,two=1), petal_v=m('petal_v.jpg',rough=.7,trans=.35,two=1), leaf=m('leaf.jpg',rough=.35,trans=.12,two=1), stem=m(col=(.16,.24,.07),rough=.5), bud=m(col=(.86,.84,.72),rough=.7), stamen=m(col=(.85,.60,.14),rough=.7),
 shade=m('shade.jpg',rough=.25,emit=1), vglass=m(col=(.97,.80,.45),rough=.03,glass=1), water=m(col=(.98,.93,.75),rough=.03,glass=1), cglass=m(col=(.95,.97,.96),rough=.02,glass=1), lens=m(col=(.95,.97,.97),rough=.02,glass=1),
 rear=m('glass_upS.jpg',(1,.96,.925),rough=.15,window=1), glass_loL=m('glass_loL.jpg',(1,.96,.925),rough=.15,window=1), glass_loR=m('glass_loR.jpg',(1,.96,.925),rough=.15,window=1), glass_upL=m('glass_upL.jpg',(1,.96,.925),rough=.15,window=1), glass_upR=m('glass_upR.jpg',(1,.96,.925),rough=.15,window=1), glass_loS=m('glass_loS.jpg',(1,.96,.925),rough=.15,window=1), glass_upS=m('glass_upS.jpg',(1,.96,.925),rough=.15,window=1),
)
rng=np.random.default_rng(5); H=2.95; CAP=1.25; X0,Y0=-4.6,-4.2; WD='walnut'
CAPP=[(0,-.05),(.012,-.05),(.016,-.028),(.03,-.02),(.034,-.004),(.05,.0),(.052,.012),(.046,.02),(0,.02)]
def loc(o,d,nr): return np.array([[d[0],nr[0],0],[d[1],nr[1],0],[0,0,1.]]),np.array([*o,0.])
def quad(name,xf,s0,s1,z0,z1,mat,grp,d=0,su=1,sv=1,uv=None):
    V=[(s0,d,z0),(s1,d,z0),(s1,d,z1),(s0,d,z1)]; U=uv or [(s0/su,z0/sv),(s1/su,z0/sv),(s1/su,z1/sv),(s0/su,z1/sv)]
    M,o=xf; f=[0,1,2,3] if np.cross(M@np.array([1,0,0]),M@np.array([0,0,1]))@(M@np.array([0,1,0]))>0 else [3,2,1,0]
    return make(name,V,[f],[U[i] for i in f],mat,grp,smooth=False,xf=xf)
def wains(xf,L,n,z0=.0,z1=CAP,cap=True,base=.17,s0=0,mat=WD):
    """panelled dado along local s (0..L), protruding along +d"""
    M,o=xf; k=dict(M=M,o=o); st=.075; tr=.10; w=L-s0; r0=base+.075; r1=z1-.05-tr
    quad('panel',xf,s0,L,0,z1,mat,'room',d=.004,su=.55,sv=1.1)
    box('rail',((s0+L)/2,.014,(r1+z1)/2),(w,.022,z1-r1),mat,'room',M=M,o=o); box('rail',((s0+L)/2,.014,(base+r0)/2),(w,.022,r0-base),mat,'room',M=M,o=o)
    xs=np.linspace(s0+st/2,L-st/2,n+1)
    for x in xs: box('stile',(x,.014,(r0+r1)/2),(st,.022,r1-r0),mat,'room',bev=.002,M=M,o=o,grain=2)
    pr=[(-.001,0),(-.001,.021),(.004,.021),(.009,.014),(.012,.013),(.018,.004),(.018,0)]
    for a,b in zip(xs[:-1],xs[1:]):
        a+=st/2;b-=st/2; q=[(a,.004,r0),(b,.004,r0),(b,.004,r1),(a,.004,r1)]; det=np.linalg.det(M); q=q if det>0 else q[::-1]
        W=[np.asarray(M)@np.array(p)+o for p in q]; nr=np.asarray(M)@np.array([0,1,0]); mould('ovolo',pr,W,mat,'room',closed=True,up=nr)
    path=[(s0,.0,z1-.0),(L,.0,z1)] ; bp=[(0,0),(.028,0),(.028,base-.045),(.022,base-.035),(.02,base-.012),(.012,base),(0,base)]
    f=lambda p:[np.asarray(M)@np.array(q)+o for q in p]; det=np.linalg.det(M)
    sgn=lambda p:p if det<0 else p[::-1]
    if cap: mould('cap',CAPP,f(sgn(path)),mat,'room')
    mould('base',bp,f(sgn([(s0,0,0),(L,0,0)])),mat,'room')
# ================= room shell =================
XB1,XB0=-.82,-3.28; A=np.radians(40); BD=.569; CX0,CX1=-2.602,-1.498
back=loc((0,0),(-1,0),(0,-1)); wains(back,-XB1,2,s0=0.0); quad('wall',back,0,-XB1,CAP,H,'paper','room',su=.52,sv=.52)
clockw=loc((0,0),(0,-1),(-1,0)); wains(clockw,1.42,4); quad('wall',clockw,0,-Y0,CAP-.02,H,'paper','room',su=.52,sv=.52); quad('wall',clockw,1.42,-Y0,0,CAP,WD,'room',su=.55,sv=1.1)
box('corner',(-.012,-.012,(CAP+H)/2),(.055,.055,H-CAP),WD,'room',grain=2); box('cornerlow',(-.012,-.012,CAP/2),(.05,.05,CAP),WD,'room',grain=2)
box('post',(XB1-.0,-.0,H/2),(.10,.07,H),WD,'room',grain=2); box('post2',(XB1-.045,-.02,H/2),(.03,.06,H),WD,'room',grain=2); box('postL',(XB0+.0,-.0,H/2),(.10,.07,H),WD,'room',grain=2)
leftw=loc((X0,Y0),(0,1),(1,0)); wains(leftw,-Y0,9); quad('wall',leftw,0,-Y0,CAP,H,'paper','room',su=.52,sv=.52)
bl=loc((XB0,0),(-1,0),(0,-1)); wains(bl,XB0-X0,3); quad('wall',bl,0,XB0-X0,CAP,H,'paper','room',su=.52,sv=.52)
rear=loc((0,Y0),(-1,0),(0,1)); D0,D1=.75,1.65  # door
quad('wall',rear,0,-X0,2.15,H,'paper','room',su=.52,sv=.52); wains(rear,D0,2); quad('wall',rear,0,D0,CAP,2.15,'paper','room',su=.52,sv=.52)
WX0,WX1=2.35,3.61; r2=loc((-D1,Y0),(-1,0),(0,1)); wains(r2,-X0-D1,8); quad('wall',rear,D1,WX0,CAP,2.15,'paper','room',su=.52,sv=.52); quad('wall',rear,WX1,-X0,CAP,2.15,'paper','room',su=.52,sv=.52)
M,o=rear; k=dict(M=M,o=o)
for s in(D0+.05,D1-.05): box('jamb',(s,.03,1.09),(.10,.06,2.18),WD,'room',**k)
box('lintel',((D0+D1)/2,.035,2.17),(D1-D0+.06,.075,.12),WD,'room',**k)
for s0,s1,z0,z1 in((D0+.1,D1-.1,0,2.11),): quad('doorback',rear,s0,s1,z0,z1,WD,'room',d=.004,su=.55,sv=1.1)
for z,h in((.12,.24),(.86,.16),(1.4,.12),(2.04,.14)): box('drail',((D0+D1)/2,.016,z),(D1-D0-.2,.024,h),WD,'room',**k)
for s in(D0+.155,(D0+D1)/2,D1-.155): box('dstile',(s,.0165,1.05),(.11,.025,2.1),WD,'room',grain=2,**k)
lathe('knob',[(0,.07),(.018,.068),(.027,.055),(.024,.042),(.012,.034),(.01,.012),(.024,.006),(.026,0)],'brass','furn',24,xf=(np.asarray(M)@np.array([[1,0,0],[0,0,1],[0,-1,0]]),np.asarray(M)@np.array([D1-.155,.028,1.0])+o))
# floor, ceiling
fl=[(X0,Y0),(0,Y0),(0,0),(XB1,0),(CX1,BD),(CX0,BD),(XB0,0),(X0,0)]
make('floor',[(x,y,0) for x,y in fl],[range(8)],[(y/1.9*1.,x/1.9) for x,y in fl],'floor','room',smooth=False)
make('ceiling',[(x,y,H) for x,y in fl],[range(8)[::-1]],[(x,y) for x,y in fl[::-1]],'plaster','room',smooth=False)
crown=[(0,0),(0,-.13),(.014,-.13),(.02,-.10),(.045,-.06),(.08,-.03),(.085,-.012),(.10,-.012),(.10,0)]
mould('crown',crown,[(X0,Y0,H),(X0,0,H),(XB0,0,H),(CX0,BD,H),(CX1,BD,H),(XB1,0,H),(0,0,H),(0,Y0,H)],WD,'room',closed=True)
for x in np.linspace(X0+.75,-.75,4): box('beam',(x,Y0/2,H-.06),(.13,-Y0,.12),WD,'room')
# ================= windows =================
SILL=.775; MID=1.60; TOP=2.62
def window(xf,L,panes,side=False):
    """panes: list of (s0,s1,lower mat,upper mat) glass clear widths"""
    M,o=xf; k=dict(M=M,o=o); B=lambda n,s0,s1,z0,z1,d0,d1,**kk: box(n,((s0+s1)/2,(d0+d1)/2,(z0+z1)/2),(s1-s0,d1-d0,z1-z0),WD,'room',**k,**kk)
    f=lambda p:[np.asarray(M)@np.array(q)+o for q in p]; det=np.linalg.det(M); sg=lambda p:p if det<0 else p[::-1]
    wains(xf,L,2,z1=SILL-.03,cap=False,base=.14); B('sill',-.0,L,SILL-.035,SILL,-.10,.045,bev=.008); mould('sillm',[(0,-.03),(.012,-.03),(.022,-.012),(.03,0),(0,0)],f(sg([(0,0.0,SILL-.034),(L,0.0,SILL-.034)])),WD,'room')
    B('head',0,L,TOP,H-.1,-.06,.03); B('jl',0,panes[0][0]-.05,SILL,TOP,-.10,.03); B('jr',panes[-1][1]+.05,L,SILL,TOP,-.10,.03)
    for p,q in zip(panes[:-1],panes[1:]): B('mullion',p[1]+.05,q[0]-.05,SILL,TOP,-.10,.02)
    for i,(a,b,lo,up) in enumerate(panes):
        a2,b2=a-.05,b+.05
        # lower sash (inner)
        for s0,s1 in((a2,a),(b,b2)): B('sash',s0,s1,SILL,MID+.022,-.055,-.015,grain=2); B('sash',s0,s1,MID-.02,TOP,-.098,-.058,grain=2)
        B('srail',a,b,SILL,SILL+.065,-.055,-.015); B('srail',a,b,MID-.022,MID+.022,-.055,-.012); B('srail',a,b,MID-.02,MID+.02,-.098,-.058); B('srail',a,b,TOP-.05,TOP,-.098,-.058)
        pr=[(-.001,0),(-.001,.012),(.004,.011),(.010,.004),(.010,0)]
        for z0,z1,d,mt in((SILL+.065,MID-.022,-.036,lo),(MID+.02,TOP-.05,-.080,up)):
            q=f([(a,d,z0),(b,d,z0),(b,d,z1),(a,d,z1)]); mould('bead',pr,q if det>0 else q[::-1],WD,'room',closed=True,up=np.asarray(M)@np.array([0,1,0]))
            g=quad(mt,xf,a,b,z0,z1,mt,'win',d=d,uv=[(0,0),(1,0),(1,1),(0,1)] if det<0 else [(1,0),(0,0),(0,1),(1,1)])
        # hardware
        c=(a+b)/2; tube('lift',f([(c-.035,-.012,SILL+.032),(c-.03,.006,SILL+.032),(c+.03,.006,SILL+.032),(c+.035,-.012,SILL+.032)]),.0045,'iron','furn',8); lathe('latch',[(0,.022),(.008,.02),(.012,.01),(.022,.006),(.022,0)],'brass','furn',16,xf=(np.eye(3),f([(c,-.035,MID+.022)])[0])); tube('latchb',f([(c-.03,-.035,MID+.036),(c,-.035,MID+.036),(c+.02,-.02,MID+.034)]),.0035,'brass','furn',8)
Lc=CX1-CX0; cw=loc((CX1,BD),(-1,0),(0,-1)); mg=.095; w=.41
window(cw,Lc,[(mg,mg+w,'glass_loR','glass_upR'),(Lc-mg-w,Lc-mg,'glass_loL','glass_upL')])
sL=np.hypot(CX1-XB1,BD); dr=norm([XB1-CX1,-BD]); nr=np.array([-dr[1]*-1*-1,dr[0]*-1]); nr=np.array([dr[1],-dr[0]]); nr=nr if nr@np.array([-1,-1])>0 else -nr
window(loc((XB1,0),-dr,nr),sL,[(.16,sL-.12,'glass_loS','glass_upS')])
dl=norm([XB0-CX0,-BD]); nl=np.array([dl[1],-dl[0]]); nl=nl if nl@np.array([1,-1])>0 else -nl
window(loc((CX0,BD),dl,nl),sL,[(.12,sL-.16,'glass_loS','glass_upS')])
for x in(CX0,CX1): box('bpost',(x,BD-.012,(SILL+H)/2),(.075,.07,H-SILL),WD,'room',grain=2,M=rotz(0),o=(0,0,0)); 
for x in(CX0,CX1): box('bpostl',(x,BD-.012,SILL/2-.02),(.05,.05,SILL-.04),WD,'room',grain=2)
# header above the bay opening + rear window (light behind the camera)
for s,z,ww,h in(((WX0+WX1)/2,CAP-.0,WX1-WX0,.04),((WX0+WX1)/2,2.13,WX1-WX0+.1,.07)): box('rw',(s,.02,z),(ww,.07,h),WD,'room',M=rear[0],o=rear[1])
for i in range(2):
    a=WX0+.05+i*.62; quad('gr',rear,a,a+.54,CAP+.03,2.09,'rear','win',d=-.01,uv=[(1,0),(0,0),(0,1),(1,1)])
for s in(WX0+.02,(WX0+WX1)/2,WX1-.02): box('rwm',(s,.012,1.68),(.075,.05,.86),WD,'room',grain=2,M=rear[0],o=rear[1])
exec(open(os.path.join(HERE,'furniture.py')).read()); exec(open(os.path.join(HERE,'tabletop.py')).read())
json.dump(MATS,open(os.path.join(HERE,'mats.json'),'w'),indent=0)
