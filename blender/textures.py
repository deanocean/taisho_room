"""Procedural textures for the Taisho room. Everything is generated; output: ../assets/tex"""
import numpy as np, cv2, os, sys
from PIL import Image, ImageDraw, ImageFont
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','tex'); os.makedirs(OUT,exist_ok=True)
SERIF='/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'
for c in ('/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf',):
    if os.path.exists(c): SERIF=c
def noise(h,w,seed,fx=1.,fy=1.,beta=1.8,lo=0):
    """tileable fBm; fx/fy>1 stretch frequencies along that axis (finer)"""
    rng=np.random.default_rng(seed); n=np.fft.rfft2(rng.normal(size=(h,w)))
    ky=np.fft.fftfreq(h)[:,None]*h/fy; kx=np.fft.rfftfreq(w)[None]*w/fx
    k=np.sqrt(kx**2+ky**2); k[0,0]=1; a=np.where(k<max(lo,.5),0,k**(-beta)); a[0,0]=0
    o=np.fft.irfft2(n*a,s=(h,w)); return (o-o.mean())/o.std()
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def C(*hexes): return [np.array([int(h[i:i+2],16) for i in(0,2,4)],float)/255 for h in hexes]
def mix(a,b,t): t=t[...,None] if np.ndim(t)==2 else t; return a*(1-t)+b*t
def ramp(x,cols):
    x=np.clip(x,0,1)*(len(cols)-1); i=np.minimum(x.astype(int),len(cols)-2); f=(x-i)[...,None]; c=np.array(cols); return c[i]*(1-f)+c[i+1]*f
def save(n,a,q=90):
    a=np.clip(a,0,1); im=Image.fromarray((a*255+.5).astype(np.uint8))
    if n.endswith('.png'): im.save(f'{OUT}/{n}')
    elif n.endswith('.webp'): im.save(f'{OUT}/{n}',quality=q)
    else: im.convert('RGB').save(f'{OUT}/{n}',quality=q,subsampling=0)
def normal(n,h,s,q=88):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*s; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*s
    v=np.dstack([-gx,gy,np.ones_like(h)]); v/=np.linalg.norm(v,axis=2,keepdims=True); save(n,v*.5+.5,q)
def remap(img,dx,dy,mode=0):
    h,w=img.shape[:2]; y,x=np.mgrid[0:h,0:w].astype(np.float32)
    return cv2.remap(img.astype(np.float32),(x+dx.astype(np.float32)) if mode else (x+dx.astype(np.float32))%w,(y+dy.astype(np.float32)) if mode else (y+dy.astype(np.float32))%h,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)

# ---------- wood ----------
def wood(h,w,seed,cols,cath=1.,pore=.35,rings=9):
    """grain runs along the vertical (v) axis"""
    y,x=np.mgrid[0:h,0:w]; u=x/w; v=y/h
    warp=noise(h,w,seed,1.6,.45,2.6)*.026+noise(h,w,seed+1,5,.7,2.2)*.005
    cu=np.abs(((u+warp*1.2)%1)-.5)*2                         # distance from the heart of the board
    f=rings*(cu**1.5+cath*.30*np.sin(2*np.pi*(v+.10*noise(h,w,seed+5,.8,.8,3.)))*(1-cu)**2)
    ring=(f+warp*5)%1; ring=np.where(ring<.78,ring/.78,(1-ring)/.22); ring=ring**1.6
    fib=noise(h,w,seed+2,90,1.6,1.1); fine=noise(h,w,seed+3,220,6,.7); broad=noise(h,w,seed+4,2,1,2.2)
    t=.47+.20*(ring-.4)+.085*fib+.04*fine+.10*broad
    por=ss(1.25,2.1,noise(h,w,seed+6,260,9,.55))*(.4+.6*ring)
    col=ramp(t,cols); col=col*(1-pore*por)[...,None]
    hgt=-por*.9+.18*fib+.2*ring
    return col,hgt,t
def do_wood():
    D=C('24110a','452416','6b3b22','8d5433','a86f48')
    c,h,t=wood(1024,1024,11,D,1.,.45,10); save('walnut.jpg',c); normal('walnut_n.jpg',cv2.GaussianBlur(h,(0,0),.8),.9)
    D=C('1d0c05','43200e','713c1c','985a2d','b57a45')
    c,h,t=wood(1024,1024,31,D,1.2,.35,11); save('mahog.jpg',c)
    # floor: 6 boards across u, grain along v, end joints
    H=W=2048; n=6; out=np.zeros((H,W,3)); hg=np.zeros((H,W)); D=C('150a05','2c170c','482816','62391f','7a4c2c')
    rng=np.random.default_rng(3); bw=W/n
    src=[wood(2048,1024,50+i*7,D,.8,.5,7) for i in range(4)]
    for i in range(n):
        a,b=round(i*bw),round((i+1)*bw); s,sh,_=src[i%4]; off=rng.integers(0,600); cuts=sorted(rng.integers(0,H,2))
        for j in range(2):
            y0,y1=cuts[j],cuts[(j+1)%2]+(H if j else 0); ys=np.arange(y0,y1)%H; o=rng.integers(0,2048); g=rng.uniform(.8,1.18)
            m=(ys+o)%2048; out[ys,a:b]=s[m][:,off:off+b-a]*g; hg[ys,a:b]=sh[m][:,off:off+b-a]*.35
            d=np.minimum(np.arange(len(ys)),np.arange(len(ys))[::-1]); hg[ys,a:b]-=(3*np.exp(-(d/3.)**2))[:,None]; out[ys,a:b]*=(1-.8*np.exp(-(d/2.5)**2))[:,None,None]
        d=np.minimum(np.arange(b-a),np.arange(b-a)[::-1]); hg[:,a:b]-=4*np.exp(-(d/4.)**2); out[:,a:b]*=(1-.85*np.exp(-(d/3.)**2))[None,:,None]
    wear=noise(H,W,77,2,2,2.); out*=(1+.08*wear)[...,None]; save('floor.jpg',out,86); normal('floor_n.jpg',hg,.5)
    save('floor_r.jpg',np.clip(.36+.05*wear+.05*noise(H,W,78,8,8,1.2),0,1)[::2,::2],85)
    # table top: 1.80 m (u, grain) x .72 m (v); worn oak planks
    W,H=3600,1440; D=C('160a05','30180c','4f2a15','6f4123','8c5a34')
    out=np.zeros((H,W,3)); hg=np.zeros((H,W)); ed=[0,275,590,850,1140,1440]
    for i in range(5):
        s,sh,_=wood(3600,1024,200+13*i,D,.7,.5,6); a,b=ed[i],ed[i+1]; o=30+i*60
        p=np.rot90(s)[o:o+b-a]; q=np.rot90(sh)[o:o+b-a]
        out[a:b]=p*(.88+.09*((i*3)%4)); hg[a:b]=q*.5
        d=np.minimum(np.arange(b-a),np.arange(b-a)[::-1]); hg[a:b]-=(4*np.exp(-(d/3.)**2))[:,None]; out[a:b]*=(1-.75*np.exp(-(d/2.2)**2))[:,None,None]
    wear=noise(H,W,91,3,1.2,2.); wear2=noise(H,W,92,10,4,1.6)
    lift=ss(.4,2.2,wear+.5*wear2); out=mix(out,out*1.5+np.array([.05,.03,.015]),lift*.55)
    dk=ss(.8,2.4,-wear+.6*wear2); out*=(1-.4*dk)[...,None]
    rng=np.random.default_rng(9); sc=np.zeros((H,W),np.float32); dn=np.zeros((H,W),np.float32)
    for _ in range(420):
        x,y=rng.uniform(0,W),rng.uniform(0,H); a=rng.normal(0,.5) if rng.random()<.6 else rng.uniform(0,np.pi); L=rng.exponential(70)+10
        cv2.line(sc,(int(x),int(y)),(int(x+L*np.cos(a)),int(y+L*np.sin(a))),float(rng.uniform(.15,.7)),1,cv2.LINE_AA)
    for _ in range(170):
        x,y=rng.integers(0,W),rng.integers(0,H); r=rng.exponential(4)+1.5; cv2.ellipse(dn,(int(x),int(y)),(int(r*rng.uniform(1,3)),int(r)),rng.uniform(-20,20),0,360,float(rng.uniform(.3,.9)),-1,cv2.LINE_AA)
    dn=cv2.GaussianBlur(dn,(0,0),1.6); out=mix(out,np.array([.5,.33,.2]),sc*.35); out*=(1-.55*dn)[...,None]
    e=np.minimum.reduce([np.mgrid[0:H,0:W][0],H-1-np.mgrid[0:H,0:W][0],W-1-np.mgrid[0:H,0:W][1],np.mgrid[0:H,0:W][1]]).astype(float)
    ew=ss(60,0,e+18*wear2); out=mix(out,np.array([.42,.25,.13]),ew*.3)
    save('table.jpg',out,88); hg-=sc*1.1+dn*3; normal('table_n.jpg',hg[::2,::2],.42)
    save('table_r.jpg',np.clip(.36+.07*wear2+.10*dk+.2*sc+.25*dn-.05*lift,.18,.9)[::2,::2],85)

# ---------- scroll / foliage ornament ----------
def scroll(img,x,y,a,L,sg,rng,col=1.,th=10,depth=0):
    pts=[]; k=0; n=46
    for i in range(n):
        t=i/n; pts.append((x,y)); x+=np.cos(a)*L/n; y+=np.sin(a)*L/n; k=sg*(1.2+9*t*t)/n; a+=k
        if depth<2 and i in(9,20,31):
            leaf(img,x,y,a-sg*1.0,L*.23*(1-.4*t),col,rng,sg)
            if i==20 and depth<1: scroll(img,x,y,a-sg*.8,L*.62,-sg,rng,col,th*.7,depth+1)
    P=np.array(pts)
    for i in range(n-1): cv2.line(img,tuple(int(v*16) for v in P[i]),tuple(int(v*16) for v in P[i+1]),col,max(1,int(th*(1-.6*i/n))),cv2.LINE_AA,4)
    cv2.circle(img,(int(P[-1][0]),int(P[-1][1])),int(th*.9),col,-1,cv2.LINE_AA)
def leaf(img,x,y,a,L,col,rng,sg=1,w=.3):
    t=np.linspace(0,1,14); bend=sg*.5*t**2; wd=L*w*np.sin(np.pi*t**.75)
    cx=x+L*t*np.cos(a+bend); cy=y+L*t*np.sin(a+bend); nx,ny=-np.sin(a+bend),np.cos(a+bend)
    p=np.r_[np.c_[cx+nx*wd,cy+ny*wd],np.c_[cx-nx*wd,cy-ny*wd][::-1]]; cv2.fillPoly(img,[(p*16).astype(np.int32)],col,cv2.LINE_AA,4)
def flower(img,x,y,r,col,n=6,rot=0,hole=0.):
    for i in range(n):
        a=rot+2*np.pi*i/n; leaf(img,x,y,a,r,col,None,0,.36)
    cv2.circle(img,(int(x),int(y)),int(r*.24),hole,-1,cv2.LINE_AA); cv2.circle(img,(int(x),int(y)),int(r*.12),col,-1,cv2.LINE_AA)
def damask(N,seed,th=9):
    big=np.zeros((N*3,N*3),np.float32); rng=np.random.default_rng(seed)
    for ty in range(3):
        for tx in range(3):
            for(ox,oy) in((0,0),(.5,.5)):
                x,y=(tx+ox)*N,(ty+oy)*N
                for sg in(1,-1):
                    scroll(big,x,y,-np.pi/2+sg*.25,N*.42,sg,rng,1.,th); scroll(big,x,y,np.pi/2-sg*.35,N*.36,-sg,rng,1.,th)
                flower(big,x,y,N*.085,1.,8)
                leaf(big,x,y-N*.1,-np.pi/2,N*.17,1.,rng,0)
    return big[N:2*N,N:2*N]
def do_cloth():
    N=1024; d=damask(N,1,9); db=cv2.GaussianBlur(d,(0,0),2.5)
    c=np.array(C('cfc0a4')[0]); b=noise(N,N,5,3,3,1.8); f=noise(N,N,6,60,60,.8)
    save('wallpaper.jpg',c*(1+.016*b+.02*f-.06*(1-db))[...,None]*np.array([1,1,1])); normal('wallpaper_n.jpg',db*3+f*.12,.55)
    # lace: weave + ornament; r=density
    d=damask(N,2,13); rng=np.random.default_rng(12); e=np.zeros((N*3,N*3),np.float32)
    for ty in range(3):
        for tx in range(3):
            for ox,oy,a0 in((.5,.02,1.2),(0,.52,1.2),(.27,.25,.3),(.77,.75,.3),(.25,.75,2.),(.75,.25,2.)):
                for sg in(1,-1): scroll(e,(tx+ox)*N,(ty+oy)*N,-np.pi/2+sg*a0,N*.27,sg,rng,1.,9)
                flower(e,(tx+ox)*N,(ty+oy)*N,N*.05,1.,6)
    d=np.maximum(d,e[N:2*N,N:2*N]); y,x=np.mgrid[0:N,0:N]
    net=.5+.5*np.maximum(np.cos(2*np.pi*x/8),np.cos(2*np.pi*y/8)); orn=cv2.GaussianBlur(d,(0,0),.8)
    edge=np.clip(cv2.GaussianBlur(d,(0,0),2)-orn*.9,0,1)
    a=np.clip(.40+.22*net+.5*orn+edge*.4,0,1); col=np.array(C('efe6d2')[0])*(.86+.14*orn+.03*noise(N,N,8,40,40,.8))[...,None]
    save('lace.webp',np.dstack([np.clip(col,0,1),a]),90)
    # velvet
    b=noise(N,N,21,2,2,2.); m=noise(N,N,22,7,7,1.7); f=noise(N,N,23,120,120,.3)
    c=ramp(.48+.06*b+.05*m+.05*f,C('6c1c2a','862738','9b3446','b04b5a')); save('velvet.jpg',c); normal('velvet_n.jpg',f*.6+m*1.5,.16)
    # linen
    y,x=np.mgrid[0:N,0:N]; wx=noise(N,N,24,3,140,.8); wy=noise(N,N,25,140,3,.8)
    we=np.sin(2*np.pi*x/8)*np.sin(2*np.pi*y/8); c=np.array(C('b6a697')[0])*(1+.07*wx+.07*wy+.09*we)[...,None]; save('linen.jpg',c); normal('linen_n.jpg',we+wx*.5+wy*.5,.4)

# ---------- rug ----------
def do_rug():
    q=(1000,1500); W,H=q[0]*2,q[1]*2   # quarter mirrored
    R=C('8c3239','74262f','33334a','d6c6a4','b99a6c','66705c','ab6c60','4c3c3a')
    im=np.zeros((q[1],q[0],3),np.float32); im[:]=R[0]; rng=np.random.default_rng(4)
    def fl(x,y,r,c1,c2,c3,n=8,rot=0):
        for k,(c,s) in enumerate(((c1,1),(c2,.68),(c3,.34))):
            for i in range(n):
                a=rot+2*np.pi*(i+.5*(k%2))/n; leaf(im,x,y,a,r*s,tuple(c),rng,0,.34)
        cv2.circle(im,(int(x),int(y)),max(1,int(r*.15)),tuple(c1),-1,cv2.LINE_AA)
    def vine(x,y,a,L,sg,c,depth=0):
        n=40
        for i in range(n):
            x2,y2=x+np.cos(a)*L/n,y+np.sin(a)*L/n; cv2.line(im,(int(x),int(y)),(int(x2),int(y2)),tuple(c),3,cv2.LINE_AA); x,y=x2,y2; a+=sg*(2.6)/n*(1+i/n)
            if i%8==5: leaf(im,x,y,a+sg*(-1)**i*1.1,20,tuple(R[5] if i%16<8 else R[4]),rng,1); 
        fl(x,y,17,R[3],R[6],R[2],6)
        if depth<1: vine(x,y,a+2.2,L*.8,-sg,c,depth+1)
    B=(16,60,96,250,290,330)          # border bands in px (outer->inner)
    # field
    for _ in range(110):
        x,y=rng.uniform(300,q[0]),rng.uniform(300,q[1]); vine(x,y,rng.uniform(0,6.3),rng.uniform(90,150),rng.choice([-1,1]),R[4])
    for _ in range(520): fl(rng.uniform(330,q[0]),rng.uniform(330,q[1]),rng.uniform(13,24),R[3],[R[6],R[2],R[4]][rng.integers(3)],R[0],int(rng.integers(5,8)),rng.uniform(0,1))
    for i,x in enumerate(np.linspace(360,q[0],6)):
        for j,y in enumerate(np.linspace(360,q[1],9)):
            if (i+j)%2==0: fl(x,y,40,R[3],R[2],R[6],8,.2)
            else: fl(x,y,30,R[2],R[4],R[3],6)
    # medallion & corner
    cx,cy=q
    def med(s,c):
        t=np.linspace(np.pi,1.5*np.pi,160); r=1+.075*np.abs(np.sin(t*8))*1.5
        p=np.c_[cx+np.cos(t)*300*s*r,cy+np.sin(t)*430*s*r]; p=np.r_[p,[[cx+9,cy+9]]]; cv2.fillPoly(im,[p.astype(np.int32)],tuple(c),cv2.LINE_AA)
    med(1.06,R[3]); med(1.03,R[2]); 
    for t in np.linspace(np.pi+.08,1.5*np.pi-.08,8): fl(cx+np.cos(t)*265,cy+np.sin(t)*385,30,R[3],R[6],R[2],7,t)
    for t in np.linspace(np.pi+.2,1.5*np.pi-.2,6): fl(cx+np.cos(t)*225,cy+np.sin(t)*320,15,R[4],R[0],R[3],5,t)
    med(.66,R[3]); med(.64,R[0])
    for t in np.linspace(np.pi,1.5*np.pi,6): fl(cx+np.cos(t)*150,cy+np.sin(t)*215,30,R[3],R[2],R[4],8,t); fl(cx+np.cos(t+.15)*95,cy+np.sin(t+.15)*140,18,R[4],R[2],R[3],6,t)
    med(.24,R[3]); med(.22,R[2]); fl(cx,cy,60,R[3],R[0],R[4],8)
    t=np.linspace(0,np.pi/2,120); r=1+.09*np.abs(np.sin(t*8)); 
    for s,c in((1.05,R[3]),(1.02,R[7]),(.97,R[2])):
        p=np.c_[B[5]+np.cos(t)*215*s*r,B[5]+np.sin(t)*300*s*r]; cv2.fillPoly(im,[np.r_[p,[[B[5],B[5]]]].astype(np.int32)],tuple(c),cv2.LINE_AA)
    for t in np.linspace(.15,1.4,5): fl(B[5]+np.cos(t)*165,B[5]+np.sin(t)*230,26,R[3],R[6],R[4],7,t)
    for t in np.linspace(.3,1.3,3): fl(B[5]+np.cos(t)*85,B[5]+np.sin(t)*120,20,R[4],R[3],R[0],6,t)
    # border
    field=im.copy(); yy,xx=np.mgrid[0:q[1],0:q[0]]; e=np.minimum(xx,yy)
    bc=[R[1],R[3],R[2],R[3],R[1],R[3]]; prev=0
    for b,c in zip(B,(R[1],R[3],R[2],R[3],R[2],R[0])): im[(e>=prev)&(e<b)]=c; prev=b
    for a,b,c in((62,94,R[0]),(252,288,R[0])): im[(e>=a+3)&(e<b-3)]=c
    for b in B[1:]: im[(np.abs(e-b)<2.5)]=R[3]
    m=(B[2]+B[3])/2
    def both(x,y,f):  f(x,y); f(y,x)
    for i,s in enumerate(np.arange(m,q[1]+60,96)):
        if i%2==0: both(s,m,lambda x,y:fl(x,y,56,R[2],R[0],R[4],9,.1))
        else:
            both(s,m,lambda x,y:fl(x,y,38,R[0],R[6],R[3],7))
        for sg in(-1,1): 
            both(s+48,m+sg*48,lambda x,y:fl(x,y,16,R[2],R[4],R[0],5)); 
            leaf(im,s+48,m,sg*1.2,42,tuple(R[5]),rng,1); leaf(im,m,s+48,np.pi/2+sg*1.2,42,tuple(R[5]),rng,1)
            leaf(im,s+20,m+sg*62,sg*.3,40,tuple(R[7]),rng,1); leaf(im,m+sg*62,s+20,np.pi/2-sg*.3,40,tuple(R[7]),rng,1)
    for s in np.arange(78,q[1]+30,34): both(s,78,lambda x,y:fl(x,y,14,R[3],R[2],R[4],5))
    for s in np.arange(270,q[1]+30,36): both(s,270,lambda x,y:fl(x,y,15,R[3],R[2],R[4],5))
    for s in np.arange(38,q[1]+30,26): both(s,38,lambda x,y:cv2.circle(im,(int(x),int(y)),8,tuple(R[0]),-1,cv2.LINE_AA)); 
    f=im; f=np.hstack([f,f[:,::-1]]); f=np.vstack([f,f[::-1]])
    n1=noise(H,W,60,3,3,1.5)*5; n2=noise(H,W,61,3,3,1.5)*5; k1=noise(H,W,64,200,200,.2)*1.3
    f=remap(f,n1+k1,n2+k1[::-1])
    y,x=np.mgrid[0:H,0:W]; kn=.5+.5*np.sin(np.pi*x/2)*np.sin(np.pi*y/2)
    ab=noise(H,W,62,1,30,1.); fi=noise(H,W,63,220,220,.2); g=noise(H,W,65,3,3,1.8)
    f=f*(1+.06*ab+.10*fi+.07*g-.08*kn)[...,None]; gr=f.mean(2,keepdims=True); f=mix(f,gr,.10)
    save('rug.jpg',cv2.resize(f,(1400,2100),interpolation=cv2.INTER_AREA),86); normal('rug_n.jpg',(fi*.5+kn)[:1024,:1024],.5)

# ---------- stained glass ----------
def garden(h,w,seed,sky=.55,green=1.):
    y=np.mgrid[0:h,0:w][0]/h; b=noise(h,w,seed,3,3,2.2); c=noise(h,w,seed+1,7,7,2.2)
    leafy=ramp(.5+.2*b+.17*c,C('4d6b43','7c9a68','a9bf92','d8e2c6','f6f7ec')); s=np.array([.97,.98,.98])
    t=ss(sky-.35,sky+.3,y+.09*b)*green; return mix(np.ones((h,w,3))*s,leafy,t*.85)
def bez(*p,n=24):
    t=np.linspace(0,1,n)[:,None]; p=[np.array(q,float) for q in p]
    if len(p)==3: return (1-t)**2*p[0]+2*t*(1-t)*p[1]+t*t*p[2]
    return (1-t)**3*p[0]+3*t*(1-t)**2*p[1]+3*t*t*(1-t)*p[2]+t**3*p[3]
PINK,GRN,YEL,RED,AMB,OLV=C('d9929c','a9c76f','dccb62','b83340','e0bb58','b9ab55')
class Glass:
    def __init__(s,w,h,seed,sky,green,ppm=1500):
        s.k=ppm; s.w,s.h=w,h; s.W,s.H=int(w*ppm),int(h*ppm); s.seed=seed; s.sky,s.green=sky,green
        s.tint=np.ones((s.H,s.W,3),np.float32)*np.array([.985,1,.975],np.float32); s.lead=np.zeros((s.H,s.W),np.float32); s.col=np.zeros((s.H,s.W),np.float32); s.rng=np.random.default_rng(seed)
        s.shade=np.ones((s.H,s.W),np.float32)
    def P(s,p): p=np.array(p,float); return np.c_[p[:,0]*s.k,(s.h-p[:,1])*s.k]
    def piece(s,p,c,th=5):
        q=(s.P(p)*16).astype(np.int32); c=np.clip(np.array(c)*s.rng.uniform(.9,1.08),0,1); cv2.fillPoly(s.tint,[q],tuple(float(v) for v in c),cv2.LINE_AA,4); cv2.fillPoly(s.col,[q],1.,cv2.LINE_AA,4); cv2.fillPoly(s.lead,[q],0.,cv2.LINE_AA,4)
        cv2.polylines(s.lead,[q],True,1.,th,cv2.LINE_AA,4)
    def line(s,p,th=5): cv2.polylines(s.lead,[(s.P(p)*16).astype(np.int32)],False,1.,th,cv2.LINE_AA,4)
    def grid(s,xs,ys,x0=0,x1=None,y0=0):
        x1=x1 or s.w
        for x in xs: s.line([(x,y0),(x,s.h)])
        for y in ys: s.line([(x0,y),(x1,y)])
    def tulip(s,cx,cy,k=1.):
        f=lambda pts:[(cx+x*k,cy+y*k) for x,y in pts]
        for m in(1,-1):
            a=bez((0,-.005),(m*.03,.0),(m*.062,.022),(m*.078,.052)); b=bez((m*.078,.052),(m*.05,.05),(m*.028,.045),(m*.012,.028)); s.piece(f(np.r_[a,b]),GRN)
            a=bez((0,-.005),(m*.02,-.003),(m*.04,.002)); b=bez((m*.04,.002),(m*.038,-.03),(m*.012,-.036)); s.piece(f(np.r_[a,b]),YEL)
        a=bez((0,.115),(.03,.075),(.03,.03),(0,-.003)); s.piece(f(np.r_[a,a[::-1]*[-1,1]]),PINK)
        a=bez((0,-.003),(.022,-.03),(.024,-.065),(0,-.105)); s.piece(f(np.r_[a,a[::-1]*[-1,1]]),PINK*np.array([1,.93,.95]))
    def border(s,l=.03,r=.03,b=.032,t=0):
        for x0,x1,y0,y1 in((0,l,0,s.h),(s.w-r,s.w,0,s.h),(0,s.w,0,b),(0,s.w,s.h-t,s.h)):
            if x1>x0 and y1>y0:
                s.piece([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],AMB)
                if y1-y0>x1-x0:
                    for y in np.arange(y0+.12,y1,.13): s.line([(x0,y),(x1,y)],4)
    def fan(s,cx,y0,k=1.):
        f=lambda pts:[(cx+x*k,y0+y*k) for x,y in pts]
        for m in(1,-1):
            a=bez((m*.02,.075),(m*.05,.135),(m*.09,.12),(m*.125,.085)); b=bez((m*.125,.085),(m*.09,.092),(m*.055,.085),(m*.035,.05)); s.piece(f(np.r_[a,b]),OLV)
            o=bez((m*.095,.012),(m*.215,-.004),(m*.225,.12),(m*.15,.128)); i=bez((m*.15,.128),(m*.19,.10),(m*.17,.03),(m*.095,.012)); s.piece(f(np.r_[o,i]),GRN)
            a=bez((m*.155,.128),(m*.185,.145),(m*.21,.14),(m*.22,.16)); b=bez((m*.22,.16),(m*.235,.12),(m*.20,.10),(m*.18,.105)); s.piece(f(np.r_[a,b]),GRN*.9)
            s.line(f(bez((m*.095,.012),(m*.05,.0),(0,.0))))
            a=bez((0,.03),(m*.035,.05),(m*.065,.085),(m*.05,.12)); b=bez((m*.05,.12),(m*.02,.10),(0,.06)); s.piece(f(np.r_[a,b]),PINK*.93)
        a=bez((0,.185),(.03,.13),(.028,.08),(0,.035)); s.piece(f(np.r_[a,a[::-1]*[-1,1]]),PINK)
        s.piece(f([(0,.05),(.02,.02),(0,-.012),(-.02,.02)]),RED)
    def corner(s,m,x0,y0,k=1.):  # m=+1: grows to the right from the left border
        f=lambda pts:[(x0+m*x*k,y0+y*k) for x,y in pts]
        o=bez((.13,.135),(.02,.17),(-.01,.045),(.045,.0)); i=bez((.045,.0),(.03,.05),(.04,.115),(.11,.105)); s.piece(f(np.r_[o,i]),GRN)
        o=bez((.045,.0),(.13,-.012),(.2,.055),(.34,.022)); i=bez((.34,.022),(.24,.028),(.14,-.02),(.06,-.004)); s.piece(f(np.r_[o,i]),OLV)
        t=np.linspace(0,2*np.pi,30); s.piece(f(np.c_[.125+.03*np.cos(t),.108+.034*np.sin(t)]),PINK*np.array([.98,.86,.9]))
        s.line(f(bez((.13,.074),(.12,.03),(.22,.03),(.34,.026)))); s.line(f(bez((.02,.13),(.0,.19),(-.03,.16),(-.03,.13))))
    def out(s,name):
        H,W=s.H,s.W; rp=noise(H,W,s.seed+9,9,7,2.6); rq=noise(H,W,s.seed+10,7,10,2.6); bg=garden(H,W,s.seed+3,s.sky,s.green)
        bg=remap(bg,rp*14,rq*14,1); g=np.roll(rp,3,0)-np.roll(rp,-3,0); g=g/g.std(); hl=1+.02*rp-.035*g-.03*np.clip(np.abs(g)-1.2,0,3)
        streak=1+.10*noise(H,W,s.seed+11,3,9,1.7)*s.col+.018*noise(H,W,s.seed+12,50,50,1.2)
        a=bg*hl[...,None]*(s.tint**1.0)*streak[...,None]
        sh=cv2.GaussianBlur(s.lead,(0,0),5); a*=(1-.35*sh)[...,None]
        L=np.clip(s.lead,0,1); ld=np.array([.035,.032,.03]); a=mix(np.clip(a,0,1),ld,L); 
        save(name,a,92)
def do_glass():
    w,h=.44,.76
    for nm,m in(('L',1),('R',-1)):
        g=Glass(w,h,100+m,.75,.8); xs=[.035+.115*i for i in range(1,4)]; xs=xs if m==1 else [w-x for x in xs]
        g.grid(xs,[.21,.40,.585]); g.border(.035 if m==1 else 0,.035 if m==-1 else 0,.036)
        cx=xs[1]+m*.0; g.piece([(cx,.53+.055+.06),(cx+.031,.585),(cx,.525),(cx-.031,.585)],PINK*np.array([1,.93,.93]))
        g.corner(m,.045 if m==1 else w-.045,.045); g.out(f'glass_lo{nm}.jpg')
        g=Glass(w,.94,110+m,1.25,.5); g.grid(xs,[.20,.40,.70]); g.border(.035 if m==1 else 0,.035 if m==-1 else 0,0,.036); g.tulip(xs[1]-m*.0,.36,1.08); g.out(f'glass_up{nm}.jpg')
    w=.62; c=w/2
    g=Glass(w,.76,130,.45,1.); xs=[c-.125*1.0,c,c+.125]; g.grid(xs+[c-.255,c+.255],[.205,.40,.585]); g.border(.05,.05,.045); g.tulip(c,.555,1.1); g.fan(c,.065,1.0); g.out('glass_loS.jpg')
    g=Glass(w,.94,131,1.0,.6); g.grid(xs+[c-.255,c+.255],[.20,.40,.70]); g.border(.05,.05,0,.036); g.tulip(c,.36,1.15); g.out('glass_upS.jpg')

# ---------- porcelain decals ----------
def rose(im,x,y,r,cols,rng):
    """layered-petal rose, im: float RGBA"""
    a0=rng.uniform(0,6.3)
    for k,(s,n) in enumerate(((1.,7),(.8,6),(.6,5),(.42,4),(.24,3))):
        for i in range(n):
            a=a0+k*.6+2*np.pi*i/n+rng.normal(0,.1); px,py=x+np.cos(a)*r*s*.45,y+np.sin(a)*r*s*.45
            c=np.array(cols[0])*(1-k/6)+np.array(cols[1])*(k/6); 
            for q,(f,b) in enumerate(((1.,.80),(.86,1.04))):
                col=np.clip(c*b*rng.uniform(.95,1.04),0,1); cv2.ellipse(im,(int(px*8),int(py*8)),(int(r*s*.62*f*8),int(r*s*.5*f*8)),np.degrees(a)+90,0,360,(*[float(v) for v in col],1.),-1,cv2.LINE_AA,3)
def spray(W,H,items,seed,bg=None,leaves=26,scale=1.):
    im=np.zeros((H,W,4),np.float32); im[...,:3]=.8; rng=np.random.default_rng(seed); cx,cy=W/2,H/2
    G=C('6f7f55','8b9468','566a48','a3a374')
    for _ in range(leaves):
        a=rng.uniform(0,6.3); d=rng.uniform(.25,.95); x=cx+np.cos(a)*W*.42*d; y=cy+np.sin(a)*H*.40*d
        cv2.line(im,(int(cx),int(cy)),(int(x),int(y)),(.55,.56,.42,1.),max(1,int(W/420)),cv2.LINE_AA); g=G[rng.integers(4)]
        for s in(-.6,0,.6): leaf(im,x,y,a+s,W*.05*rng.uniform(.6,1.2),(*[float(v) for v in g],.9),rng,1)
    for _ in range(leaves):
        a=rng.uniform(0,6.3); d=rng.uniform(.5,1.); x=cx+np.cos(a)*W*.44*d; y=cy+np.sin(a)*H*.42*d; c=[C('c9a4b8')[0],C('e2c27a')[0],C('cf8c92')[0],C('a99cc0')[0]][rng.integers(4)]
        for i in range(5): cv2.circle(im,(int(x+np.cos(i*1.257)*W*.011),int(y+np.sin(i*1.257)*W*.011)),max(1,int(W*.009)),(*[float(v) for v in c],1.),-1,cv2.LINE_AA)
        cv2.circle(im,(int(x),int(y)),max(1,int(W*.005)),(.9,.75,.35,1.),-1,cv2.LINE_AA)
    pal={'r':(C('d9808c')[0],C('8e2b45')[0]),'p':(C('f2cfc4')[0],C('d98f7a')[0]),'y':(C('f3dcae')[0],C('d9a055')[0]),'m':(C('c98aa0')[0],C('7a3458')[0])}
    for x,y,r,c in items: rose(im,W*x,H*y,W*r,pal[c],rng)
    im=cv2.GaussianBlur(im,(0,0),W/900); return im
def gold(W,H,seed,rep=8):
    """tileable swag band in muted gold & blossoms"""
    im=np.zeros((H,W,4),np.float32); im[...,:3]=C('b7976a')[0]; rng=np.random.default_rng(seed); G=(*[float(v) for v in C('b08d5c')[0]],1.)
    for i in range(rep):
        for sg in(1,-1):
            x0=(i+.5)*W/rep; s=W/rep; p=bez((x0,H*.3),(x0+sg*s*.25,H*.95),(x0+sg*s*.5,H*.35)); cv2.polylines(im,[(p*8).astype(np.int32)],False,G,max(1,H//50),cv2.LINE_AA,3)
            for k in range(3,24,3): leaf(im,*p[k],sg*(k%2*2-1)*1.+(0 if sg>0 else np.pi),H*.16,(*[float(v) for v in (C('a9a273')[0] if k%2 else C('c2a274')[0])],1.),rng,1)
        for d in(-.12,0,.12): flower(im,x0+d*s,H*(.36+abs(d)*1.2),H*.13,(*[float(v) for v in (C('cf9a94')[0] if d else C('c0905c')[0])],1.),5,rng.uniform(0,1),hole=(.9,.75,.4,1.))
    return cv2.GaussianBlur(im,(0,0),.7)
def over(base,im,x,y,w,h):
    im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA); X=(np.arange(w)+x)%base.shape[1]; Y=np.clip(np.arange(h)+y,0,base.shape[0]-1); a=im[...,3:]*.93; b=base[np.ix_(Y,X)]; base[np.ix_(Y,X)]=b*(1-a)+im[...,:3]*a
def do_china():
    por=np.array(C('f1ebdf')[0]); big=spray(1200,900,[(.33,.52,.085,'p'),(.47,.40,.095,'r'),(.50,.63,.10,'y'),(.64,.50,.095,'p'),(.36,.33,.06,'m'),(.62,.32,.06,'r'),(.75,.60,.055,'y'),(.24,.62,.05,'r')],5,leaves=30)
    sm=spray(700,600,[(.42,.5,.11,'r'),(.58,.44,.12,'m'),(.52,.64,.09,'y')],6,leaves=14); band=gold(2048,150,3,8)
    # wrap maps: u around axis (0..1), v from bottom (image bottom) to top
    def wrap(n,W,H,ops):
        b=np.ones((H,W,3))*por*(1+.012*noise(H,W,9,2,2,2)[...,None])
        for im,x,y,w,h in ops: over(b,im,int(x*W-w*W/2),int(y*H-h*H/2),int(w*W),int(h*H))
        save(n,b,90)
    wrap('pot.jpg',2048,1024,[(big,.25,.47,.27,.52),(big[:,::-1],.75,.47,.27,.52),(band,.5,.18,1.,.10)])
    wrap('lid.jpg',1024,512,[(sm,(i+.5)/4,.62,.2,.5) for i in range(4)])
    wrap('sugar.jpg',1024,512,[(sm,.25,.5,.25,.62),(sm,.75,.5,.25,.62)])
    cb=gold(1024,200,8,4); wrap('cup.jpg',2048,512,[(cb,.25,.42,.5,.42),(cb,.75,.42,.5,.42)])
    # plates: planar maps
    for n,k,s in(('plate.jpg',5,1),('saucer.jpg',4,2)):
        N=1024; b=np.ones((N,N,3))*por
        for i in range(k):
            a=2*np.pi*i/k+.6; r=.39*N; im=cv2.warpAffine(sm,cv2.getRotationMatrix2D((350,300),-np.degrees(a)-90,1.),(700,600)); w=int(N*.21); over(b,im,int(N/2+np.cos(a)*r-w/2),int(N/2+np.sin(a)*r-w*.43),w,int(w*.86))
        t=np.linspace(0,2*np.pi,300); cv2.polylines(b,[np.c_[N/2+np.cos(t)*N*.295,N/2+np.sin(t)*N*.295].astype(np.int32)],True,tuple(C('c9ab78')[0]),2,cv2.LINE_AA); save(n,b,90)

# ---------- paper things ----------
TXT=("It was in the reign of the emperor that the old house upon the hill was first furnished in the western manner, with windows of coloured glass "
 "and a table brought by ship from Liverpool. The rain had ceased a little before noon, and the light, falling through the leaded panes, lay in pale squares upon the boards. "
 "She set down the cup, and for some time listened to the clock, whose slow brass pendulum seemed to divide the silence rather than to break it. "
 "Beyond the garden wall the camellias were already out, and the maid had cut a few of them that morning together with sweet peas. "
 "There was sponge cake from the shop by the bridge, still faintly warm, and tea of the kind her father used to buy. ").split()
def text(d,x0,y0,w,h,fs,lead,start=0):
    f=ImageFont.truetype(SERIF,fs); i=start; y=y0
    while y+lead<y0+h:
        line=[]
        while d.textlength(' '.join(line+[TXT[i%len(TXT)]]),f)<w: line.append(TXT[i%len(TXT)]); i+=1
        gap=(w-sum(d.textlength(t,f) for t in line))/(len(line)-1); x=x0
        for t in line: d.text((x,y),t,(62,50,40),f); x+=d.textlength(t,f)+gap
        y+=lead
    return i
def engraving(W,H,seed,tower=False):
    y,x=np.mgrid[0:H,0:W]/H; tone=.93-.12*ss(0,.4,y); n=noise(H,W,seed,3,3,1.7); n2=noise(H,W,seed+1,14,14,1.2); rng=np.random.default_rng(seed)
    def blob(cx,cy,rx,ry,d):
        nonlocal tone; r=np.sqrt(((x-cx)/rx)**2+((y-cy)/ry)**2)+.16*n2+.08*n; m=ss(1.05,.85,r); tone=tone*(1-m)+m*np.clip(d+.28*(-(x-cx)/rx-(y-cy)/ry)*.5+.14*n2,0,1)
    A=W/H; tone=np.where(y>.68+.03*n,.72+.10*n2,tone); hill=ss(.0,.02,y-(.52+.07*np.sin(x*3)+.03*n)); tone=np.where(y<.7,tone*(1-.25*hill),tone)
    if tower:
        for cx,wd,t in((.5*A,.12,.2),(.3*A,.09,.42),(.72*A,.1,.36)):
            m=(abs(x-cx)<wd)&(y>t)&(y<.8); tone=np.where(m,.55-.25*np.sign(x-cx)*.6+.05*n2,tone); r=(y<t)&(y>t-.13)&(abs(x-cx)<wd*(1-(t-y)/.13)); tone=np.where(r,.25,tone)
            for yy in np.arange(t+.06,.74,.09): tone=np.where((abs(x-cx)<wd*.28)&(abs(y-yy)<.022),.12,tone)
    else:
        for cx,wd in((.42*A,.17),(.60*A,.10)):
            m=(abs(x-cx)<wd)&(y>.5)&(y<.72); tone=np.where(m,.7-.2*(x>cx+.06),tone); r=(y<=.5)&(y>.38)&(abs(x-cx)<wd*1.15*(1-(.5-y)/.3)); tone=np.where(r,.35,tone)
            for q in(-.09,0,.09): tone=np.where((abs(x-cx-q)<.014)&(abs(y-.6)<.035),.15,tone)
    for _ in range(9 if not tower else 7): 
        cx=rng.choice([rng.uniform(0,.27),rng.uniform(.74,1.)])*A; cy=rng.uniform(.5,.66); s=rng.uniform(.10,.2); blob(cx,cy,s,s*1.25,.34); tone=np.where((abs(x-cx)<.012)&(y>cy)&(y<cy+s*1.9),.2,tone)
    ink=np.ones((H,W)); X,Y=x*H,y*H
    for ang,th,p in((.5,.85,4.2),(-.6,.58,4.6),(1.5,.36,4.4)):
        ph=(X*np.sin(ang)+Y*np.cos(ang)+2*n)/p; w=np.clip((th-tone)*1.5,0,.75); ink=np.minimum(ink,1-ss(1-w-.12,1-w+.12,.5+.5*np.cos(2*np.pi*ph)*1.)*(w>0.02))
    f=np.minimum.reduce([x,A-x,y,1-y]); f=ss(.0,.07,f+.02*n2); return 1-(1-ink)*f
def do_paper():
    for nm in('pageL','pageR'):
        W,H=900,1240; n=noise(H,W,41,3,3,1.8); base=np.array(C('e6d8b8')[0])*(1+.02*n)[...,None]
        im=Image.fromarray((np.clip(base,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(im); f=ImageFont.truetype(SERIF,20)
        d.text((W/2,70),'THE  HOUSE  UPON  THE  HILL' if nm=='pageL' else 'AFTERNOON  TEA',(70,56,44),f,anchor='mm')
        if nm=='pageL': text(d,95,105,W-190,H-210,23,31)
        else: i=text(d,95,105,W-190,330,23,31,60); text(d,95,930,W-190,210,23,31,140)
        d.text((W/2,H-60),'112' if nm=='pageL' else '113',(70,56,44),f,anchor='mm'); a=np.asarray(im)/255.
        if nm=='pageR': e=engraving(700,440,12); a=a.copy(); a[450:890,100:800]*=mix(np.array([.22,.17,.13]),np.ones(3),e)
        ed=np.minimum.reduce([np.mgrid[0:H,0:W][1],W-np.mgrid[0:H,0:W][1],np.mgrid[0:H,0:W][0],H-np.mgrid[0:H,0:W][0]]); a=mix(a,a*np.array([.82,.72,.55]),ss(60,0,ed+7*n)*.4); save(nm+'.jpg',a,90)
    N=512; r=np.random.default_rng(2).normal(size=(N,1)); r=np.repeat(r,N,1)+.35*noise(N,N,44,6,160,.6); save('edges.jpg',np.array(C('c3a878')[0])*(1+.11*r)[...,None])
    # etching with mat
    W,H=520,700; b=np.ones((H,W,3))*np.array(C('dccba4')[0])*(1+.02*noise(H,W,45,3,3,1.8))[...,None]; e=engraving(330,470,33,True); b[110:580,95:425]=np.array(C('cdb98e')[0])*mix(np.array([.2,.16,.13]),np.ones(3),e); cv2.rectangle(b,(88,103),(432,587),tuple(C('8f7a55')[0]),1,cv2.LINE_AA); save('etching.jpg',b)
    # clock face
    N=1024; S=N/2; b=np.ones((N,N,3))*np.array(C('e9dcbd')[0]); n=noise(N,N,46,3,3,1.8); yy,xx=np.mgrid[0:N,0:N]; R=np.hypot(xx-S,yy-S)/S
    b*=(1+.03*n-.16*ss(.6,1,R))[...,None]; im=Image.fromarray((np.clip(b,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(im); K=(30,24,20)
    for i in range(60):
        a=np.radians(i*6); r0,r1=(.86,.92) if i%5 else(.83,.93); d.line([S+np.sin(a)*S*r0,S-np.cos(a)*S*r0,S+np.sin(a)*S*r1,S-np.cos(a)*S*r1],K,3 if i%5 else 9)
    for r in(.86,.925): d.ellipse([S-S*r,S-S*r,S+S*r,S+S*r],outline=K,width=3)
    f=ImageFont.truetype(SERIF.replace('Regular','Bold'),112)
    for i in range(1,13): a=np.radians(i*30); d.text((S+np.sin(a)*S*.70,S-np.cos(a)*S*.70),str(i),K,f,anchor='mm')
    d.ellipse([S-S*.42,S-S*.42,S+S*.42,S+S*.42],outline=(150,125,85),width=3)
    for q in(-1,1): d.ellipse([S+q*190-17,S+120-17,S+q*190+17,S+120+17],fill=(60,45,30),outline=(150,115,60),width=5)
    save('clock.jpg',np.asarray(im)/255.)
    # book spines atlas, 16 columns; each 128 x 1024
    cols=C('5a2a1a','6e1f1e','2a3a33','7a4a28','24303a','8a6a42','4a1a1c','3a2a20','80302a','32443c','6b5030','2a2430','93502e','5c1e22','3e4a3a','7c2622'); rng=np.random.default_rng(8)
    A=np.zeros((1024,2048,3)); nn=noise(1024,2048,48,20,8,1.3); n2=noise(1024,2048,49,4,3,1.8); G=np.array(C('c39a4e')[0]); names=['KOKORO','SANSHIRO','POEMS','HISTORY','ESSAYS','VOYAGES','GARDENS','BOTANY','LETTERS','TALES','MEMOIRS','ATLAS','DRAMA','MUSIC','ARCHITECTURE','TRAVELS']
    for i in range(16):
        c=cols[i]; s=np.ones((1024,128,3))*c; g=np.zeros((1024,128),np.float32); x=np.arange(128)
        for y in(40,56,250,264,520,760,774,960,976): g[y-2-(i%3):y+2+(i%2)]=1
        lab=Image.new('L',(190,64),0); d=ImageDraw.Draw(lab); fs=44
        while ImageFont.truetype(SERIF,fs).getlength(names[i])>184: fs-=2
        d.text((95,32),names[i],255,ImageFont.truetype(SERIF,fs),anchor='mm'); l=np.asarray(lab)/255.
        if i%2: s[285:495]=np.array(C('3a1210','1d1a18','5a1418')[i%3])
        rl=np.rot90(l); g[295:485,32:96]=np.maximum(g[295:485,32:96],rl)
        for y in(150,640,865): 
            f=np.zeros((128,128),np.float32); flower(f,64,64,34,1.,4+i%5,.3); g[y-64:y+64]=np.maximum(g[y-64:y+64],f*(.9 if i%3 else 0))
        s=mix(s,G,g*np.clip(.72+.3*nn[:,i*128:(i+1)*128],0,1)); w=ss(20,0,np.minimum(x,127-x))[None]*np.ones((1024,1)); ye=np.minimum(np.arange(1024),1023-np.arange(1024))[:,None]; w=np.maximum(w*.6,ss(40,0,ye)*.9)
        s=mix(s,c*1.45+.06,w*np.clip(.5+.4*n2[:,i*128:(i+1)*128],0,1)*.6); s*=(1+.09*nn[:,i*128:(i+1)*128]+.07*n2[:,i*128:(i+1)*128])[...,None]; A[:,i*128:(i+1)*128]=s
    save('spines.jpg',A,90)

def do_misc():
    N=1024; a=noise(N,N,51,40,40,.9); b=noise(N,N,52,110,110,.4); c=noise(N,N,53,3,3,1.8); hole=ss(.9,2.2,a+.5*b)
    save('castella.jpg',ramp(.55+.06*c+.05*b-.34*hole,C('c0903c','dfb458','efd07c','f6dd96','fbe9b0'))); normal('castella_n.jpg',-hole*2+b*.25,.5)
    save('crust.jpg',ramp(.5+.12*c+.10*a+.05*b,C('4a1f0a','6e3212','8d481c','a7602b'))); save('cookie.jpg',ramp(.5+.12*c+.10*a+.06*b,C('b5834a','cfa06a','dfb984','ebcda0'))); normal('cookie_n.jpg',a+b*.4,.25)
    # lampshade: u around 16 ribs (one tile = 4 panels), v bottom->top (image bottom = rim)
    W,H=2048,1024; t=np.ones((H,W,3))*np.array(C('f4dfa2')[0]); st=noise(H,W,55,6,3,1.7); t*=(1+.06*st+.03*noise(H,W,56,40,40,.8))[...,None]; t=t.astype(np.float32); L=np.zeros((H,W),np.float32); J=C('7fae6a','c2506a','d99a3a','7a8fc0','b0405a','8fb58a')
    def pc(p,c,s=None): q=(np.array(p)*16).astype(np.int32); cv2.fillPoly(t,[q],tuple(float(v) for v in c),cv2.LINE_AA,4); cv2.polylines(L,[q],True,1.,6,cv2.LINE_AA,4)
    y0=int(H*.74); t[y0:]*=np.array([.93,.87,.74],np.float32)
    n=16
    for i in range(n+1): cv2.line(L,(int(i*W/n),0),(int(i*W/n),y0),1.,6,cv2.LINE_AA)
    for y in(H*.10,H*.36,y0): cv2.line(L,(0,int(y)),(W,int(y)),1.,6,cv2.LINE_AA)
    k=n
    for i in range(k):
        x=(i+.5)*W/k; r=W/k*.40; y=(y0+H)/2; th=np.linspace(0,2*np.pi,30)
        pc(np.c_[x+r*np.cos(th),y+r*1.55*np.sin(th)],J[i%6]*.95); pc(np.c_[x+r*.5*np.cos(th),y+r*.8*np.sin(th)],J[(i+2)%6])
        for s in(-1,1): pc([(x+s*W/k*.5,y0+4),(x+s*r*.72,y-r*1.1),(x+s*W/k*.5,y)],J[(i+(s>0))%2*0]*1.02)
        cv2.line(L,(int(x),y0),(int(x),int(y-r*1.55)),1.,5,cv2.LINE_AA)
    cv2.line(L,(0,H-4),(W,H-4),1.,10); t=mix(np.clip(t*(1+.05*st)[...,None],0,1),np.array([.05,.04,.03]),np.clip(L,0,1)); save('shade.jpg',t,91)
    # petals: v base->tip
    N=512; y,x=np.mgrid[0:N,0:N]/N; v=1-y; ve=noise(N,N,57,60,2,1.); 
    def pet(n,c0,c1,c2): save(n,(ramp(v+.03*ve,[*C(c0,c1,c2)]))*(1+.03*ve)[...,None])
    pet('petal_w.jpg','ecc9a8','f6dcd6','fbeee9'); pet('petal_p.jpg','b23a5c','dd6a86','ee9fae'); pet('petal_v.jpg','e6d9ee','cdaede','b99ad2'); 
    m=ss(.03,.0,abs(x-.5)); s=ss(.06,0,np.abs(((v-abs(x-.5)*.9)*9)%1-.5)); save('leaf.jpg',ramp(.45+.12*noise(N,N,58,3,3,1.6)+.25*m+.10*s,C('10240f','1f4020','376032','5f8a4a')))
# ---------- back of the room: pocket-door glass, study chair, ceiling lamp, engine drawing ----------
def do_back():
    # tall light of a pocket door: narrow olive/amber border, hammered clear glass, three jewels on the centre line
    w,h=.50,1.12; g=Glass(w,h,140,1.,0.); c=w/2; xs=[.045,.118,c,w-.118,w-.045]; ys=[.045,.20,.36,.76,.92,h-.045]
    for a,b in((0,.022),(.022,.045)):
        for x0,x1,y0,y1 in((a,b,a,h-a),(w-b,w-a,a,h-a),(a,w-a,a,b),(a,w-a,h-b,h-a)): g.piece([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],OLV*[.62,.78,.45] if a==0 else AMB*[.95,.92,.72],4)
    for x in xs: g.line([(x,.045 if x!=xs[0] and x!=xs[-1] else 0),(x,h-.045 if x!=xs[0] and x!=xs[-1] else h)],5)
    for y in ys: g.line([(0,y),(w,y)],5)
    f=lambda cx,cy,k,p:[(cx+x*k,cy+y*k) for x,y in p]
    for cy,m in((.86,1),(.26,-1)):
        for sg in(1,-1):
            a=bez((0,-.02*m),(sg*.03,.0),(sg*.055,.012*m),(sg*.075,.05*m)); b=bez((sg*.075,.05*m),(sg*.04,.052*m),(sg*.02,.04*m),(0,.075*m)); g.piece(f(c,cy,1,np.r_[a,b]),OLV*[.80,.95,.55]); g.piece(f(c,cy,1,np.r_[bez((0,-.10*m),(sg*.02,-.07*m),(sg*.045,-.05*m),(sg*.05,-.002*m)),bez((sg*.05,-.002*m),(sg*.03,-.008*m),(0,-.02*m))]),YEL*[.95,.86,.62])
        g.piece(f(c,cy,1,[(0,.105*m),(.030,.030*m),(0,-.040*m),(-.030,.030*m)]),RED)
    g.piece(f(c,.56,1,[(0,.135),(.062,0),(0,-.135),(-.062,0)]),AMB*[1.,.95,.78]); g.piece(f(c,.56,1,[(0,.085),(.038,0),(0,-.085),(-.038,0)]),np.array([.93,.90,.80])); 
    for y in(.56-.135-.02,.56+.135+.02): g.piece(f(c,y,1,[(0,.02),(.013,0),(0,-.02),(-.013,0)]),RED)
    H,W=g.H,g.W; y=np.mgrid[0:H,0:W][0]/H; hall=ramp(.62-.42*y+.06*noise(H,W,150,2,2,2.4),C('5a4836','988671','cabfaa','eee7d6'))
    cell=noise(H,W,151,40,75,2.2); cell=cv2.GaussianBlur(cell,(0,0),1.6); e=np.roll(cell,3,0)-np.roll(cell,-3,0)+.6*(np.roll(cell,2,1)-np.roll(cell,-2,1)); e/=e.std()   # hammered surface
    a=remap(hall,cell*22,cell*30,1)*(1+.13*e*(1-.55*g.col))[...,None]*g.tint; a*=(1-.35*cv2.GaussianBlur(g.lead,(0,0),5))[...,None]
    save('glass_door.jpg',mix(np.clip(a,0,1),np.array([.05,.045,.04]),np.clip(g.lead,0,1)),91)
    # worn olive-brown velvet
    N=1024; b=noise(N,N,61,2,2,2.); m=noise(N,N,62,7,7,1.7); fi=noise(N,N,63,120,120,.3); save('velvet_olive.jpg',ramp(.46+.09*b+.07*m+.05*fi,C('1d160d','32291a','4a3d27','6a5a3c')))
    # frosted tulip shade: v 0 (ruffle) .. 1 (fitter); lit from inside, pressed ribs along v
    W,H=1024,512; y,x=np.mgrid[0:H,0:W]; v=1-y/H; u=x/W; t=.50+.50*np.exp(-((v-.52)/.26)**2)-.16*ss(.16,0,v); t*=1+.05*np.cos(2*np.pi*u*32)*ss(.95,.3,v)+.02*noise(H,W,64,8,3,1.6); save('tulip.jpg',np.clip(t[...,None]*np.array([1.,.965,.89]),0,1),92)
    do_plan()
def do_plan():
    """general arrangement of a passenger tender engine (2-6-0), drawn from scratch in millimetres: side elevation, plan, end view"""
    W,H=2560,1920; ink=np.zeros((H,W),np.float32); wash=np.zeros((H,W),np.float32); k=.1175; PI=np.pi
    class V:
        def __init__(s,ox,oy): s.o=(ox,oy)
        def p(s,q): q=np.array(q,float); return np.c_[s.o[0]+q[:,0]*k,s.o[1]-q[:,1]*k]
        def l(s,q,t=3,c=1.,cl=False): cv2.polylines(ink,[(s.p(q)*16).astype(np.int32)],cl,c,t,cv2.LINE_AA,4)
        def f(s,q,c=.35): cv2.fillPoly(wash,[(s.p(q)*16).astype(np.int32)],c,cv2.LINE_AA,4)
        def r(s,x0,y0,x1,y1,t=3,c=1.,w=0):
            q=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; (s.f(q,w) if w else 0); s.l(q,t,c,True)
        def c(s,x,y,r,t=3,c=1.): a=np.linspace(0,2*PI,90); s.l(np.c_[x+r*np.cos(a),y+r*np.sin(a)],t,c)
        def d(s,q,t=2,c=.75,on=14,off=8):  # chain line
            a,b=s.p(q); L=np.hypot(*(b-a)); n=int(L/(on+off)); u=(b-a)/L
            for i in range(n+1): m=a+u*i*(on+off); e=a+u*min(L,i*(on+off)+on); cv2.line(ink,tuple(int(z*16) for z in m),tuple(int(z*16) for z in e),c,t,cv2.LINE_AA,4)
    im=Image.new('L',(W,H)); dr=ImageDraw.Draw(im); JP=next((p for p in('/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf','/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc') if os.path.exists(p)),SERIF)
    tx=lambda x,y,s,z,a='mm':dr.text((x,y),s,255,ImageFont.truetype(JP,z),anchor=a)
    def dim(v,x0,x1,y,s=None):
        v.l([(x0,y),(x1,y)],2,.8); [v.l([(x,y-140),(x,y+140)],2,.8) for x in(x0,x1)]; a=v.p([((x0+x1)/2,y)])[0]; tx(a[0],a[1]-15,s or f'{int(x1-x0)}',23)
    # --- side elevation; engine faces left, rail at y=0
    e=V(215,735); e.l([(-300,0),(17300,0)],4)
    def wheel(x,r,n,t=4,crank=None):
        e.c(x,r,r,t); e.c(x,r,r-75,2); e.c(x,r,r*.16 if n>8 else r*.2,3)
        for i in range(n): a=2*PI*i/n+.1; e.l([(x+np.cos(a)*r*.17,r+np.sin(a)*r*.17),(x+np.cos(a)*(r-80),r+np.sin(a)*(r-80))],2)
        e.d([(x,-250),(x,2*r+220)],2,.55)
    DW=(3700,5650,7600); wheel(1500,470,10)
    for x in DW: wheel(x,800,16)
    TW=(11800,13550,15300)
    for x in TW: wheel(x,430,10)
    for x in DW: e.c(x+190,610,95,3); a=np.linspace(PI+.5,2*PI-1.5,16)+.9; e.f([(x+np.cos(z)*700,800+np.sin(z)*700) for z in a],.5)
    e.r(3890,565,7790,655,3,1,.4); e.r(2180,820,2300,900,3); e.l([(2250,865),(5840,640)],4); e.l([(2250,820),(5840,590)],3); e.r(980,560,2050,1160,4,1,.45); e.r(1100,1160,1930,1420,3,1,.3); e.l([(2050,865),(2650,865)],4); e.c(2560,865,80,3); a=np.linspace(0,2*PI,40); e.l(np.c_[3300+260*np.cos(a),1330+150*np.sin(a)],3); e.l([(1930,1290),(3050,1330)],3)
    e.r(450,1080,9350,1210,3); e.l([(700,1620),(2200,1620),(2450,1720),(8200,1720)],4)                         # frame, running board
    e.r(1000,1800,2350,3060,4,1,.35); e.r(2350,1830,6700,3040,4,1,.22); e.l([(6700,3040),(8350,3090)],4); e.l([(6700,1720),(6850,1250),(8350,1250)],4); e.f([(6700,3040),(8350,3090),(8350,1250),(6850,1250),(6700,1720)],.28)
    for x in(3100,3900,4700,5500,6300): e.l([(x,1830),(x,3040)],2); e.l([(x+45,1830),(x+45,3040)],2)
    a=np.linspace(PI/2,1.5*PI,20); e.l(np.c_[1000+150*np.cos(a),2430+560*np.sin(a)],4); e.c(1130,3400,0,1)
    e.l([(1380,3060),(1420,3620),(1330,3680),(1330,3760),(1880,3760),(1880,3680),(1790,3620),(1830,3060)],4); e.f([(1380,3060),(1420,3700),(1790,3700),(1830,3060)],.5)                   # chimney
    a=np.linspace(0,PI,30)
    for x,ww,hh in((3400,430,560),(5100,480,600)): q=np.c_[x+ww*np.sign(np.cos(a))*np.abs(np.cos(a))**.6,3040+hh*np.sin(a)**.6]; e.l(q,4); e.f(q,.4)
    e.l([(6250,3060),(6250,3420),(6330,3520),(6410,3420),(6410,3060)],3); e.l([(6250,3240),(6410,3240)],2); e.l([(2400,2780),(8300,2830)],2)
    e.r(8350,1210,9900,3180,4,1,.3); a=np.linspace(0,1,20); q=np.r_[np.c_[8180+1950*a,3560+110*np.sin(PI*a)],[(10130,3480),(8180,3480)]]; e.l(q,4,1,True); e.f(q,.5); e.l([(8350,3180),(8350,3480)],4); e.l([(9900,3180),(9900,3480)],4); e.r(8560,2350,9080,3050,3); e.r(9200,2350,9720,3050,3); e.l([(700,1080),(450,1080),(450,760),(150,420),(950,420),(980,560)],3); e.r(60,820,180,1330,3); e.l([(180,1090),(450,1090)],5)
    e.l([(9350,1080),(10700,1080)],3); e.r(10650,900,16650,1080,3); e.r(10650,1080,16500,2520,4,1,.3); e.l([(10650,2520),(10850,2900),(14500,2900),(14700,2520)],4); q=[(11000,2900),(11900,3200),(13400,3230),(14300,2900)]; e.l(q,3); e.f(q,.55); e.r(10900,560,16200,900,3); e.r(16650,760,16900,1180,3)
    for x in np.arange(10900,16500,700): e.l([(x,1130),(x,2470)],1,.6)
    for x in np.arange(10800,16450,180): e.c(x,2440,16,2,.8); e.c(x,1140,16,2,.8)
    e.d([(-200,2430),(9000,2430)],2,.6); dim(e,1500,3700,-520); dim(e,3700,5650,-520); dim(e,5650,7600,-520); dim(e,7600,11800,-520); dim(e,11800,13550,-520); dim(e,13550,15300,-520); dim(e,60,16900,-1000)
    # --- plan
    p=V(215,1085); p.d([(-300,0),(17300,0)],2,.8); p.r(700,-1250,8350,1250,4,1,.14); p.r(1000,-620,6700,620,3,1,.3); p.r(6700,-690,8350,690,3,1,.3); p.r(8180,-1330,10130,1330,4,1,.4); p.r(10650,-1300,16500,1300,4,1,.25); p.r(10850,-760,14500,760,3); p.r(300,-1150,700,1150,3); p.r(60,-1000,180,-800,3); p.r(60,800,180,1000,3); p.l([(180,-900),(300,-900)],4); p.l([(180,900),(300,900)],4); p.c(1605,0,275,4); p.c(1605,0,210,2); p.c(3400,0,430,4); p.c(5100,0,480,4); p.c(5100,0,300,2); p.c(6330,0,80,3); p.c(15400,0,300,3); p.r(10130,-420,10650,420,3)
    for x in(3100,3900,4700,5500,6300): p.l([(x,-620),(x,620)],2)
    for sg in(-1,1):
        p.r(980,sg*680,2050,sg*1180,3,1,.3)
        for x in DW: p.r(x-800,sg*980,x+800,sg*1110,2,.8)
        for x in TW: p.r(x-430,sg*980,x+430,sg*1110,2,.6)
    # --- end view and title block
    f=V(2090,1765); f.l([(-1700,0),(1700,0)],3); f.d([(0,-200),(0,3950)],2,.8); f.c(0,2430,620,4); f.c(0,2430,470,3); f.c(0,2430,60,3); f.r(-1250,860,1250,1210,4,1,.35); f.l([(-1250,1620),(1250,1620)],4); f.l([(-1330,3180),(-1330,1620)],2); f.l([(1330,3180),(1330,1620)],2); a=np.linspace(0,1,20); f.l(np.c_[-1330+2660*a,3180+480*np.sin(PI*a)**.7],3); f.l([(-230,3040),(-190,3760),(190,3760),(230,3040)],4)
    for sg in(-1,1): f.r(sg*560,0,sg*690,940,3); f.c(sg*980,870,300,3); f.c(sg*980,1290,130,3); f.c(sg*900,1090,140,3); f.l([(sg*1040,860),(sg*1040,500)],3)
    for i in range(8): b=PI*i/4; f.c(545*np.cos(b),2430+545*np.sin(b),22,2)
    b=V(230,1735)                                    # valve-gear detail left of the title
    b.r(0,0,2600,1300,3,1,.25); b.r(300,220,2300,1080,3); b.r(1150,220,1350,1080,3,1,.6); b.l([(-300,650),(3900,650)],3); b.c(4400,650,520,4); b.c(4400,650,300,3); b.c(4400,650,120,3); b.d([(-450,650),(5200,650)],2,.6); dim(b,0,2600,-420); tx(b.o[0]+280,b.o[1]-185,'汽筩詳細',25)
    T0,T1=1010,1700; cv2.rectangle(ink,(T0,1530),(T1,1810),1.,3,cv2.LINE_AA)
    for y in(1650,1730): cv2.line(ink,(T0,y),(T1,y),1.,2,cv2.LINE_AA)
    for x in(1240,1470): cv2.line(ink,(x,1650),(x,1810),1.,2,cv2.LINE_AA)
    tx((T0+T1)/2,1592,'旅客用蒸汽機關車 組立圖',52); [tx(x,y,s,28) for x,y,s in((1125,1690,'縮尺 1/40'),(1355,1690,'大正九年四月'),(1585,1690,'第 二〇三 號'),(1125,1770,'製圖'),(1355,1770,'檢圖'),(1585,1770,'單位 粍'))]
    tx(1230,150,'車輪配置 2-6-0　　動輪直徑 1600　　軌間 1067',34); tx(1230,1285,'平面圖',28); tx(1830,1745,'正面圖',26)
    for m,t in((46,5),(62,2)): cv2.rectangle(ink,(m,m),(W-m,H-m),1.,t,cv2.LINE_AA)
    n=noise(H,W,71,3,3,1.8); n2=noise(H,W,72,60,60,.7); L=np.clip(np.maximum(ink,np.asarray(im)/255.)*(.90+.10*n2),0,1); base=ramp(.45+.07*n+.03*n2,C('16304f','23456b','33597f','55789a')); base=mix(base,base*1.35+.03,wash)
    y,x=np.mgrid[0:H,0:W]; col=mix(base,np.array(C('dfe6e4')[0]),L*.90); fold=np.zeros((H,W))
    for q in(W/3,2*W/3): fold+=np.exp(-((x-q)/3.)**2)
    fold+=np.exp(-((y-H/2)/3.)**2); col=mix(col,np.array([.62,.68,.72]),np.clip(fold*(.30+.12*n2),0,.6)); d=np.minimum.reduce([x,y,W-1-x,H-1-y]).astype(float); col=mix(col,np.array([.66,.68,.66]),ss(16,0,d+6*n2+4*n)*.45); save('plan.jpg',col,90)
if __name__=='__main__':
    for n in(sys.argv[1:] or['wood','cloth','rug','glass','china','paper','misc','back']): globals()['do_'+n](); print(n)
