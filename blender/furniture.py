# ================= table =================
T=.72; TX0,TX1,TY0,TY1=-3.95,-2.115,-2.305,-1.625; G='furn'
def tabletop():
    # slab with ogee edge; top face has a planar uv, grain along x
    e=[(-.030,-.036),(-.012,-.034),(-.006,-.028),(-.001,-.022),(.0,-.012),(-.003,-.005),(-.009,-.0008),(-.016,0)]
    r=.02; L=[]; n=5
    for (cx,cy,a0) in((TX1-r,TY1-r,0),(TX0+r,TY1-r,90),(TX0+r,TY0+r,180),(TX1-r,TY0+r,270)):
        for i in range(n+1): a=np.radians(a0+90*i/n); L.append((cx,cy,cos(a),sin(a)))
    N=len(L); V=[]
    for(o,z) in e:
        for cx,cy,c,s in L: V.append((cx+c*(r+o),cy+s*(r+o),T+z))
    F=[[k*N+i,k*N+(i+1)%N,(k+1)*N+(i+1)%N,(k+1)*N+i] for k in range(len(e)-1) for i in range(N)]
    V=np.array(V); U=[]
    for f in F: U+=[((V[q,0]-TX0)/(TX1-TX0),(V[q,1]-TY0)/(TY1-TY0)-(V[q,2]-T)*1.2) for q in f]
    top=list(range((len(e)-1)*N,len(e)*N)); 
    make('tableedge',V,F,U,'table',G,angle=60)
    W=V[top]; make('tabletop',W,[list(range(N))],[((x-TX0)/(TX1-TX0),(y-TY0)/(TY1-TY0)) for x,y,z in W],'table','top',smooth=False)
    box('under',((TX0+TX1)/2,(TY0+TY1)/2,T-.034),(TX1-TX0-.06,TY1-TY0-.06,.004),'walnut_dk',G,bev=0)
tabletop()
lx=(-2.215,-3.85); ly=(-2.215,-1.715); s=.078
for y,q in((ly[0]-.012,1),(ly[1]+.012,1)): box('apron',(sum(lx)/2,y,T-.036-.062),(lx[0]-lx[1]-s,.022,.124),'walnut_dk',G); box('apronb',(sum(lx)/2,y-.006*(1 if y<-2 else -1),T-.165),(lx[0]-lx[1]-s,.024,.012),'walnut_dk',G)
for x in(lx[0]+.012,lx[1]-.012): box('apron',(x,sum(ly)/2,T-.036-.062),(.022,ly[1]-ly[0]-s,.124),'walnut_dk',G); box('apronb',(x+.006*(1 if x>-3 else -1),sum(ly)/2,T-.165),(.024,ly[1]-ly[0]-s,.012),'walnut_dk',G)
leg=[(0,0),(.022,0),(.026,.02),(.028,.06),(.034,.075),(.036,.085),(.033,.097),(.022,.108),(.021,.13),(.026,.20),(.034,.30),(.040,.36),(.041,.385),(.036,.41),(.025,.425),(.024,.432),(.037,.440),(.040,.450),(.037,.460),(.026,.468),(.026,.474),(.036,.482),(.038,.495),(.038,.51),(0,.51)]
for x in lx:
    for y in ly: lathe('tleg',leg,'walnut_dk',G,36,xf=(np.eye(3),(x,y,0)),uvw=(.4,.6)); box('tblock',(x,y,(T-.036+.505)/2),(s,s,T-.036-.505),'walnut_dk',G,grain=2,bev=.004)
# ================= rug =================
RX0,RX1,RY0,RY1=-3.35,-.80,-3.95,-.20
def rugf(u,v): e=np.minimum(np.minimum(u,1-u)*2.5,np.minimum(v,1-v)*3.7); return RX0+(RX1-RX0)*u+.004*sin(v*23),RY0+(RY1-RY0)*v+.004*sin(u*17),.010*np.clip(e/.012,0,1)**.5+.0015*sin(u*9+v*13)*np.clip(e/.05,0,1)+.001
grid('rug',rugf,60,80,'rug',G)
# ================= armchair (sdf) =================
def rbox(x,y,z,c,b,r):
    q=[np.abs(p-cc)-bb+r for p,cc,bb in zip((x,y,z),c,b)]; return np.sqrt(sum(np.maximum(k,0)**2 for k in q))+np.minimum(np.maximum(np.maximum(q[0],q[1]),q[2]),0)-r
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def chair(x,y,z):
    ax=np.abs(x)
    # back: leaning, serpentine top, gently crowned
    t=np.radians(13); yb=(y-.27)*cos(t)-(z-.40)*sin(t); zb=(y-.27)*sin(t)+(z-.40)*cos(t)
    top=.535+.022*cos(np.clip(ax/.235,0,1)*pi)-.03*np.clip((ax-.20)/.09,0,1)**2; wd=.265+.018*np.clip(zb/.5,0,1)
    b=rbox(x*.27/wd,yb-.010*np.clip(1-(ax/.22)**2,0,1)*np.clip(sin(np.clip(zb/.5,0,1)*pi),0,1)*-1,zb-(top-.5),(0,.02,.20),(.27,.068,.30),.055)
    roll=np.sqrt((yb-.055)**2+(zb-(top-.055))**2)-.052; roll=np.maximum(roll,np.abs(x)-.285); roll=smin(roll,np.abs(x)-.27,.01) if False else roll
    b=smin(b,roll,.03)
    # arms: scroll cylinder + side panel
    ya=y+.02; cyl=np.sqrt((ax-.315)**2+(z-.552-.02*np.clip(ya,0,.4))**2)-(.068+.004*cos(ya*9)); cyl=np.maximum(cyl,-.375-y)+0; cyl=np.maximum(cyl,y-.30)
    q=np.sqrt(np.maximum(cyl+.012,0)**2)-.012; side=rbox(ax,y,z,(.300,-.02,.30),(.050,.345,.215),.028); a=smin(np.maximum(cyl,-np.inf),side,.022)
    seat=rbox(x,y,z,(0,-.07,.375),(.262,.325,.075),.045)-.012*np.clip(1-(x/.25)**2,0,1)*np.clip(1-((y+.07)/.32)**2,0,1)
    base=rbox(x,y,z,(0,-.02,.225),(.305,.345,.105),.02)
    d=np.minimum(smin(np.minimum(a,b),base,.012),np.minimum(seat,1)); d=smin(d,np.minimum(a,b),.004)
    # soft pull wrinkles
    return d+.0016*sin(x*31+z*9)*sin(z*23+y*17)+.0009*sin(x*67+3*sin(z*31))
CH=(rotz(np.radians(17)),(-2.21,.085,0.))
sdfmesh('chair',chair,(-.42,-.42,.09),(.42,.50,1.0),.011,'velvet',G,su=.8,xf=CH,keep=.5)
for sx in(-1,1):
    a=np.linspace(-.35*pi,1.28*pi,40); p=np.c_[sx*(.315+.064*cos(a)),np.full(40,-.374),.552+.064*sin(a)]; p=np.r_[[[sx*.346,-.366,.14]],[[sx*.346,-.366,.40]],p[:1]*[1,1,1],p,[[sx*.255,-.366,.40]],[[sx*.255,-.366,.32]]]; 
    tube('piping',cat(p,3),.0048,'velvet',G,8,xf=CH,uvs=(.05,1.2))
for x in(-.27,.27):
    for y,q in((-.30,0),(.27,1)): lathe('cleg',[(0,0),(.012,0),(.016,.01),(.015,.02),(.022,.06),(.028,.10),(.028,.14)],'walnut_dk',G,20,xf=(CH[0],np.asarray(CH[0])@np.array([x,y,0])+np.array(CH[1])))
# ================= side table (Louis style) =================
sx0,sx1,sy0,sy1=-.655,-.055,-1.135,-.415; cx,cy=(sx0+sx1)/2,(sy0+sy1)/2; MT='mahog'
def outline(k=0.,n=26):
    P=[]
    for i in range(n): y=sy1-(sy1-sy0)*i/(n-1); t=2*i/(n-1)-1; P.append((sx0-k+.030*np.abs(t)**3*0+.022*cos(t*pi)*-1*(1-t**6)-.004+.02*t**6,y+(k if i==0 else -k if i==n-1 else 0)))
    for i in range(1,n): x=sx0+(sx1-sx0)*i/(n-1); t=2*i/(n-1)-1; P.append((x,sy0-k+.012*(1-t**2)-.0))
    for i in range(1,n): y=sy0+(sy1-sy0)*i/(n-1); P.append((sx1,y+(k if i==n-1 else 0)))
    for i in range(1,n-1): x=sx1-(sx1-sx0)*i/(n-1); t=2*i/(n-1)-1; P.append((x,sy1+k-.012*(1-t**2)))
    return P
ol=np.array(outline()); c0=ol.mean(0)
def ring(prof,name):
    n=len(ol); V=[]
    d=np.roll(ol,-1,0)-np.roll(ol,1,0); nn=np.c_[-d[:,1],d[:,0]]; nn/=np.linalg.norm(nn,axis=1)[:,None]; nn*=-1 if ((ol-c0)*nn).sum()<0 else 1
    for o,z in prof: V.append(np.c_[ol+nn*o,np.full(n,z)])
    V=np.vstack(V); F=[[k*n+i,(k+1)*n+i,(k+1)*n+(i+1)%n,k*n+(i+1)%n] for k in range(len(prof)-1) for i in range(n)]; F.append(list(range((len(prof)-1)*n,len(prof)*n))); 
    U=[(V[q,0]/.55,V[q,1]/1.1+V[q,2]*.8) for f in F for q in f]; ob=make(name,V,F,U,MT,G,angle=40); bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); 
    if bm.faces[-1 if False else len(F)-1].normal.z<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bm.to_mesh(ob.data); bm.free(); ob.data.set_sharp_from_angle(angle=np.radians(40))
ring([(-.03,.752),(-.012,.752),(-.006,.756),(-.004,.762),(0,.768),(.001,.774),(-.003,.7795),(-.009,.781)],'sttop')
# cabriole legs
for ex,ey in((-1,-1),(-1,1),(1,-1),(1,1)):
    d=norm([ex,ey,0]); bx,by=cx+ex*(sx1-sx0)/2*.86,cy+ey*(sy1-sy0)/2*.88; z=np.array([.752,.69,.62,.52,.40,.28,.16,.07,.035,.012,.0]); o=np.array([.0,.010,.024,.020,.002,-.016,-.022,-.006,.010,.018,.018]); r=np.array([.030,.032,.031,.025,.019,.0155,.0135,.0125,.016,.017,.012])*1.12
    a=np.arange(16)/16*2*pi; sec=np.c_[np.sign(cos(a))*np.abs(cos(a))**.7,np.sign(sin(a))*np.abs(sin(a))**.7]*.95
    p=cat(np.c_[bx+d[0]*o,by+d[1]*o,z],5); rr=np.interp(np.linspace(0,1,len(p)),np.linspace(0,1,len(r)),r); tube('cab',p,rr,MT,G,sec=sec,up=d,uvs=(.25,.9))
    # knee carving: acanthus ribs
    for s_ in(-1,0,1):
        kk=np.linspace(0,1,14); zz=.735-.25*kk; oo=np.interp(-zz,-z,o)+np.interp(-zz,-z,r)*.97; w=np.cross(d,[0,0,1]); sp=s_*.016*(1-kk)**.7*(1+.5*sin(kk*pi)); q=np.c_[bx+d[0]*oo+w[0]*sp,by+d[1]*oo+w[1]*sp,zz]; tube('carve',q,.0048*(1-kk*.75)*(1+.25*sin(kk*30)),MT,G,8,uvs=(.05,.9))
    tube('toe',cat([(bx+d[0]*.028,by+d[1]*.028,.03),(bx+d[0]*.04,by+d[1]*.04,.018),(bx+d[0]*.036,by+d[1]*.036,.006),(bx+d[0]*.024,by+d[1]*.024,.012)],5),.008,MT,G,8,uvs=(.05,.9))
# aprons with scalloped lower edge
def apron(p0,p1,out,bow):
    L=np.linalg.norm(np.subtract(p1,p0)); d=norm(np.subtract(p1,p0)); n=60; t=np.linspace(0,1,n); u=np.abs(2*t-1); low=.052+.030*np.exp(-(u/.20)**2)+.012*cos(u*pi*3)*(u<.95)+.045*np.clip((u-.72)/.28,0,1)**2
    V=[];
    for i in range(n):
        c=np.array(p0)+d*L*t[i]+np.array(out)*bow*(1-(2*t[i]-1)**2); 
        for o,zz in((0,.753),(0,.753-low[i]+.004),(-.004,.753-low[i]),(-.018,.753-low[i]),(-.022,.753)): V.append((*(c+np.array(out)*o),zz))
    F=[];w=5
    for i in range(n-1):
        for k in range(4): F.append([i*w+k,i*w+k+1,(i+1)*w+k+1,(i+1)*w+k])
    V=np.array(V); s=np.cross(V[F[0][1]]-V[F[0][0]],V[F[0][3]]-V[F[0][0]])@np.array([*out,0]); F=F if s>0 else [f[::-1] for f in F]
    al=lambda q:(V[q,2]/.55,(V[q,:2]@d)/1.1+.3); make('stapron',V,F,[al(q) for f in F for q in f],MT,G,angle=40)
    rim=np.array([(*(np.array(p0)+d*L*t[i]+np.array(out)*(bow*(1-(2*t[i]-1)**2)+.001)),.753-low[i]+.004) for i in range(n)]); tube('strim',rim,.0045,MT,G,8,uvs=(.05,.9))
    # shell + scrolls
    c=np.array(p0)+d*L*.5+np.array(out)*(bow+.002); c3=np.array([*c,.695]); o3=np.array([*out,0.]); d3=np.array([*d,0.])
    if L>.5:
        for a in np.linspace(-.42*pi,.42*pi,9): p=np.array([c3+d3*sin(a)*r-np.array([0,0,1])*(cos(a)*r-.022)*-1+o3*(.010*sin(np.clip(r/.034,0,1)*pi*.8)+.002) for r in np.linspace(.004,.034*(1-.1*abs(a)),9)]); tube('shell',p,np.linspace(.0015,.0052,9),MT,G,8,uvs=(.05,.9))
        lathe('boss',[(0,.012),(.006,.0105),(.010,.006),(.011,0)],MT,G,16,xf=(np.c_[d3,np.cross(o3,d3),o3],c3+o3*.001+np.array([0,0,.016])))
        for sg in(-1,1):
            for x0,s0,fl in((.045,.030,1),(.10,.024,-1),(.148,.018,1)):
                th=np.linspace(0,3.6*pi,60); r=s0*np.exp(-th*.20); p=c3+np.outer(sg*(x0+r*cos(th)),d3)+np.outer(fl*r*sin(th)*.8+.018-(.006 if x0>.05 else 0),[0,0,1])+o3*.004; p+=np.outer(-bow*(2*(x0)/L)**2*np.ones(60),o3); tube('scr',p,.0046*np.exp(-th*.07),MT,G,8,uvs=(.05,.9))
apron((sx0+.028,sy1-.055),(sx0+.028,sy0+.055),(-1,0),.012); apron((sx0+.055,sy0+.028),(sx1-.055,sy0+.028),(0,-1),0); apron((sx1-.055,sy1-.028),(sx0+.055,sy1-.028),(0,1),0); apron((sx1-.03,sy0+.055),(sx1-.03,sy1-.055),(1,0),0)
# X stretcher and finial
for ex,ey in((-1,-1),(-1,1),(1,-1),(1,1)):
    bx,by=ex*(sx1-sx0)/2*.86,ey*(sy1-sy0)/2*.88; k=np.linspace(.05,.93,24); per=norm([-by,bx]); s=.035*sin(k*2*pi)*ex*ey; tube('stretch',np.c_[cx+bx*k+per[0]*s,cy+by*k+per[1]*s,.185+.018*cos(k*2*pi)],(.0,.0) and np.tile([.017,.011],(24,1)),MT,G,10,up=(0,0,1),uvs=(.1,.9))
lathe('finial',[(0,.29),(.005,.287),(.008,.276),(.006,.268),(.017,.255),(.021,.24),(.016,.225),(.010,.218),(.013,.212),(.026,.207),(.026,.18),(.018,.168),(0,.165)],MT,G,28,xf=(np.eye(3),(cx,cy,0)))
# ================= lamp =================
LX,LY,LZ=-.33,-.60,.781; lo=(np.eye(3),(LX,LY,LZ)); 
rel=lambda th,t:1+.05*np.clip(1-np.abs(t-.20)/.12,0,1)*np.abs(cos(th*8))+.03*np.clip(1-np.abs(t-.62)/.15,0,1)*np.abs(cos(th*6))
lathe('lbase',[(0,0),(.082,0),(.086,.004),(.086,.012),(.080,.018),(.076,.020),(.071,.028),(.060,.038),(.045,.048),(.034,.060),(.027,.072),(.021,.080),(.021,.086),(.027,.091),(.022,.097),(.018,.105),(.020,.13),(.025,.17),(.030,.205),(.031,.222),(.027,.232),(.018,.238),(.017,.244),(.027,.252),(.029,.262),(.023,.272),(.014,.278),(.013,.288),(.022,.297),(.023,.306),(.015,.316),(.012,.33),(.012,.40),(0,.40)],'brass',G,64,mod=rel,xf=lo,angle=35)
def fac(th,t): a=(th%(pi/8))-pi/16; return cos(pi/16)/cos(a)*np.ones_like(t)
SH=[(.018,.578),(.045,.566),(.085,.540),(.125,.506),(.160,.468),(.188,.428),(.206,.392),(.213,.366),(.2145,.338)]; vs=lambda p,t:1-np.interp(p[:,1],[.338,.372,.578],[1,.74,0])
lathe('shade',SH[::-1],'shade','lamp',96,mod=fac,xf=lo,vfun=vs,angle=8,uvw=(1,1))
lathe('shadein',[(a-.003,b-.002) for a,b in SH][::-1],'shade','lamp',96,mod=fac,xf=lo,vfun=vs,angle=8,flip=True)
lathe('srim',[(.2165,.335),(.2175,.338),(.2165,.341),(.212,.341),(.212,.335),(.2165,.335)][::-1],'brass',G,96,mod=fac,xf=lo)
for i in range(16):
    a=i*pi/8; p=[(r*cos(a)*1.0045+.0,r*sin(a)*1.0045,z+.0008) for r,z in SH]; tube('came',np.array(p)+np.array(lo[1]),.0016,'iron',G,6)
lathe('lfin',[(0,.632),(.003,.629),(.005,.620),(.003,.612),(.008,.605),(.010,.598),(.006,.590),(.012,.585),(.026,.580),(.030,.574),(.028,.570),(0,.570)],'brass',G,28,xf=lo)
for a in(-2.6,.5):
    q=np.array([LX+.055*cos(a),LY+.055*sin(a)]); 
    for i in range(20): lathe('bead',[(0,.0022),(.0018,.0012),(.0018,-.0012),(0,-.0022)],'brass',G,6,xf=(np.eye(3),(*q,LZ+.36-i*.0048)))
    lathe('pull',[(0,.012),(.003,.010),(.0045,.004),(.003,-.002),(0,-.003)],'brass',G,12,xf=(np.eye(3),(*q,LZ+.255)))
    tube('arm',[(LX,LY,LZ+.365),(*q,LZ+.362)],.003,'brass',G,8)
# ================= books =================
def book(name,w,h,d,col,M,o,grp=G,lod=0):
    """spine faces -d (local y=0), x width, z height; col = atlas column"""
    k=dict(M=M,o=o); a=(col+.5)/16; t=.0022; ins=.004
    def cov(nm,c,s):
        ob=box(nm,c,s,'spines',grp,bev=.0009,seg=1,**k); uv=ob.data.uv_layers[0].data; r=R.uniform(0,.03)
        for l in uv: l.uv=((col+.18+.6*(l.uv[0]*2%1))/16,.12+r+(l.uv[1]*.9%.1))
    cov('cov',(t/2,d/2,h/2),(t,d,h)); cov('cov',(w-t/2,d/2,h/2),(t,d,h)); n=8
    f=lambda u,v:(w*(.5-.5*cos(u*pi)),-.10*w*sin(u*pi)-.0015*sin(u*pi)*sum(np.exp(-((v-q)/.012)**2) for q in(.05,.25,.5,.74,.95)),h*v)
    grid('spine',f,n,22 if lod else 6,'spines',grp,uv=lambda u,v:((col+.02+.96*u)/16,v),xf=(M,o))
    pg=box('pages',(w/2,d/2-ins/2+.001,h/2),(w-2*t,d-ins,h-2*ins),'edges',grp,bev=0,**k); 
def shelfrow_(M,o,L,h0,h1,dep,seed,lean=True,fill=1.):
    rg=np.random.default_rng(seed); x=.012; M=np.asarray(M)
    while x<L-.03:
        w=rg.uniform(.020,.046); h=rg.uniform(h0,h1); d=dep*rg.uniform(.85,1); 
        if x+w>L*fill: break
        ln=lean and rg.random()<.10; Mx=M; ox=x
        if ln: a=rg.uniform(.10,.20); Mx=M@roty(-a) ; ox=x+h*sin(a) ; x+=h*sin(a)
        book('b',w,h,d,int(rg.integers(16)),Mx,M@np.array([ox,dep-d-.0,.0005 if not ln else .0005])+np.array(o)); x+=w*(1.03 if ln else 1.0)+rg.uniform(.0004,.002)
def shelfrow(*a,**k):
    n=len(geo.OBJ); shelfrow_(*a,**k)
    for ob in geo.OBJ[n:]: ob['grp']='books'
# right bookcase: along clock wall, y from -1.335 down to -2.75
BY0,BY1=-1.335,-2.78; UF,LF=-.31,-.42; g='furn'
def Bx(n,x0,x1,y0,y1,z0,z1,**k): return box(n,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(abs(x1-x0),abs(y1-y0),abs(z1-z0)),k.pop('mat',WD),G,**k)
Bx('cab',LF+.02,-.0,BY0,BY1,.10,.775); 
bpth=[(0,BY0,0),(LF,BY0,0),(LF,BY1,0),(0,BY1,0)]
mould('cbase',[(0,0),(.026,0),(.026,.085),(.018,.10),(.012,.118),(0,.125)],bpth[::-1],WD,G)
mould('ctop',[(-.05,.765),(.004,.765),(.010,.772),(.022,.780),(.026,.790),(.022,.800),(-.05,.800)],bpth[::-1],WD,G); Bx('ctopp',LF+.02,0,BY0-.02,BY1+.02,.77,.7995)
nd=3; dy=(BY1-BY0)/nd; Mf,of=loc((LF+.02,0),(0,-1),(-1,0))
for i in range(nd):
    y0,y1=BY0+dy*i,BY0+dy*(i+1); a0,a1=-y0,-y1; fw=.055; K=dict(M=Mf,o=of)
    if i==0:
        box('pil',(a0+.026,.012,.445),(.052,.024,.64),WD,G,grain=2,**K); a0+=.056
        for q in range(4): tube('flute',[(LF-.0045,y0-.012-.0095*q,.17),(LF-.0045,y0-.012-.0095*q,.72)],.0030,WD,G,8)
    for s_ in(a0+fw/2+.002,a1-fw/2-.002): box('ds',(s_,.011,.445),(fw,.022,.64),WD,G,grain=2,**K)
    for zz,hh in((.155,.06),(.735,.06)): box('dr',((a0+a1)/2,.011,zz),(a1-a0-.004-2*fw,.022,hh),WD,G,**K)
    q=[(a0+fw+.002,.0,.185),(a1-fw-.002,.0,.185),(a1-fw-.002,.0,.705),(a0+fw+.002,.0,.705)][::-1]; mould('dm',[(-.001,0),(-.001,.025),(.005,.024),(.011,.012),(.016,.010),(.022,.001),(.022,0)],[Mf@np.array(p)+of for p in q],WD,G,closed=True,up=(-1,0,0))
    quad('dp',(Mf,of),a0+fw,a1-fw,.18,.71,WD,G,d=.002,su=.42,sv=.9)
    for zz in(.25,.64): Bx('hinge',LF-.003,LF+.001,y0-.0575 if i==0 else y0-.003,y0-.0615 if i==0 else y0-.007,zz-.025,zz+.025,mat='brass',bev=.001)
    lathe('dk',[(0,.022),(.008,.020),(.010,.014),(.006,.008),(.005,.003),(.010,.0)],'brass',G,20,xf=(np.c_[[0,1,0],[0,0,1],[-1,0,0]] if False else np.array([[0,0,-1],[0,1,0],[1,0,0.]]),(LF-.002,y1+.035,.46)))
SHV=[.80,1.185,1.505,1.80,2.12,2.42]; TOPB=2.46
Bx('bback',-.012,0,BY0,BY1,.80,TOPB,mat='walnut_dk'); 
for y in(BY0-.0125,(BY0+BY1)/2,BY1+.0125): Bx('bside',UF,-.01,y+.0125,y-.0125,.80,TOPB)
for yy in(BY0,(BY0+BY1)/2+.024,BY1+.048): 
    Bx('stile',UF-.018,UF,yy,yy-.048,.80,TOPB,grain=2)
    for q in range(3): tube('fl2',[(UF-.0185,yy-.012-.012*q,.84),(UF-.0185,yy-.012-.012*q,2.38)],.0034,WD,G,8)
for z in SHV[1:]: Bx('shelf',UF+.008,-.01,BY0-.02,BY1+.02,z-.022,z)
Bx('frieze',UF-.018,-.0,BY0,BY1,2.40,TOPB); mould('corn',[(0,2.44),(.008,2.44),(.014,2.455),(.035,2.475),(.050,2.50),(.055,2.515),(0,2.515)],[(0,BY0,0),(UF-.018,BY0,0),(UF-.018,BY1,0),(0,BY1,0)][::-1],WD,G); Bx('ctp',UF-.018,0,BY0,BY1,2.46,2.512)
mb=(BY0+BY1)/2; Mr=np.array([[0,1,0],[-1,0,0],[0,0,1.]])
for i,z in enumerate(SHV[:-1]):
    hmax=SHV[i+1]-z-.03
    for j,(ya,yb) in enumerate(((BY0-.05,mb+.025),(mb-.025,BY1+.05))): shelfrow(Mr,(UF+.035,ya,z),ya-yb,min(.215,hmax*.70),min(.27,hmax*.93),.19,100+i*10+j,fill=[1.,.96,1.,.9,1.][i])
# left bookcase against the window wall
QX0,QX1,QF=-4.0,-3.035,-.30
def Lx(n,x0,x1,y0,y1,z0,z1,**k): return Bx(n,x0,x1,y0,y1,z0,z1,**k)
Lx('lcab',QX0,QX1+.03,-.40,-.0,.09,.735,mat='walnut_dk'); Lx('lcb',QX0,QX1+.045,-.415,0,0,.09,mat='walnut_dk'); Lx('lct',QX0,QX1+.05,-.42,0,.735,.76,mat='walnut_dk',bev=.007)
Mz,oz=loc((QX1+.03,-.40),(-1,0),(0,-1)); 
for i in range(2):
    a,b=i*.49,i*.49+.49
    for s_ in(a+.032,b-.032): box('lds',(s_,.009,.42),(.06,.018,.60),'walnut_dk',G,grain=2,M=Mz,o=oz)
    for zz in(.15,.69): box('ldr',((a+b)/2,.009,zz),(.366,.018,.06),'walnut_dk',G,M=Mz,o=oz)
Lx('lbk',QX0,QX1,-.012,0,.76,1.40,mat='walnut_dk')
for x in(QX0,QX1-.022):   # curved end panels
    pts=[(-.0,.76),(-.385,.76)]+[(-.385+.085*np.clip(t*1.3,0,1)**1.5+.012*sin(t*pi*2),.76+t*.22) for t in np.linspace(.05,1,14)]+[(-.30,1.36)]+[(-.30+.03*(1-cos(t)),1.36+.05*sin(t)) for t in np.linspace(.1,pi/2,8)]+[(-.13,1.415),(0,1.43)]
    extrude('lend',[(-p[0],p[1]) for p in pts][::1],0,.022,'walnut_dk',G,xf=(np.array([[0,0,1],[-1,0,0],[0,1,0.]]),(x,0,0)))
for z in(1.09,1.385): Lx('lsh',QX0+.02,QX1-.02,-.295,-.01,z-.022,z,mat='walnut_dk')
Ml=np.array([[1,0,0],[0,1,0],[0,0,1.]]); shelfrow(Ml,(QX0+.024,-.27,.76),QX1-QX0-.05,.19,.27,.18,71); shelfrow(Ml,(QX0+.024,-.26,1.09),QX1-QX0-.05,.17,.225,.17,72)
# small bisque bust on top
bo=(np.eye(3),(-3.14,-.16,1.385)); lathe('bust',[(0,0),(.034,0),(.036,.008),(.03,.018),(.018,.028),(.016,.04),(.03,.052),(.042,.068),(.040,.085),(.022,.098),(.0155,.108),(.016,.120),(.024,.135),(.0265,.152),(.023,.170),(.012,.183),(0,.186)],'bisque',G,32,mod=lambda th,t:1+.10*cos(2*th)*np.exp(-((t-.45)/.12)**2),xf=bo)
# books on side table
Mb=rotz(np.radians(-78))@np.array([[0,0,1],[1,0,0],[0,1,0.]]).T@np.eye(3)
def lay(o,ang,w,h,d,col): # lying: spine toward the room
    c,s=cos(ang),sin(ang); Mq=np.c_[[0,0,1.],[c,s,0],[s,-c,0]]; Mq=Mq if np.linalg.det(Mq)>0 else np.c_[[0,0,1.],[c,s,0],[-s,c,0]]; book('sb',w,h,d,col,Mq,o,lod=1)
lay((-.375,-.985,.7815),np.radians(8),.034,.235,.165,13); lay((-.365,-.985,.8160),np.radians(3),.030,.225,.160,3)
# ================= clock =================
KY,KZ0,KZ1=-.715,1.60,2.50; Mk,ok=loc((0,0),(0,-1),(-1,0)); K=dict(M=Mk,o=ok); kk=-KY; hw=.142; E='walnut_dk'
box('kback',(kk,.008,(KZ0+KZ1)/2),(2*hw,.016,KZ1-KZ0),E,G,**K)
for s_ in(-1,1): box('kside',(kk+s_*(hw-.009),.06,(KZ0+KZ1)/2),(.018,.115,KZ1-KZ0),E,G,grain=2,**K); box('kstile',(kk+s_*(hw-.019),.124,(KZ0+KZ1)/2),(.038,.018,KZ1-KZ0),E,G,grain=2,**K); lathe('kcol',[(0,0),(.006,0),(.0075,.02),(.005,.04),(.0062,.2),(.005,.38),(.0075,.40),(.006,.42),(0,.42)],E,G,16,xf=(np.eye(3),(-.137,KY+s_*(hw-.012),1.64)))
for z,h in((KZ0+.02,.045),(KZ1-.02,.045),(2.135,.03),(1.872,.028)): box('krail',(kk,.124,z),(2*hw-.076,.018,h),E,G,**K)
box('kbot',(kk,.062,KZ0-.008),(2*hw+.02,.145,.02),E,G,bev=.006,**K); box('ktop',(kk,.062,KZ1+.008),(2*hw+.03,.15,.02),E,G,bev=.006,**K); box('ktop2',(kk,.055,KZ1+.03),(2*hw-.03,.12,.03),E,G,bev=.008,**K)
extrude('kbr',[(-.135,0),(-.115,-.03),(-.075,-.052),(.075,-.052),(.115,-.03),(.135,0)],0,.11,E,G,xf=(np.array([[0,0,-1],[-1,0,0],[0,1,0.]]),(-.012,KY,KZ0-.018)),bev=.004)
extrude('kcrest',[(-.12,0),(-.10,.045),(-.05,.055),(-.03,.10),(0,.125),(.03,.10),(.05,.055),(.10,.045),(.12,0)][::-1],0,.02,E,G,xf=(np.array([[0,0,-1],[-1,0,0],[0,1,0.]]),(-.10,KY,KZ1+.045)),bev=.004)
for s_ in(-1,1): lathe('kfin',[(0,-.045),(.003,-.042),(.007,-.03),(.004,-.02),(.009,-.008),(.009,0)],E,G,16,xf=(np.eye(3),(-.115,KY+s_*(hw-.01),KZ0-.018)))
Mc=np.array([[0,0,-1],[-1,0,0],[0,1,0.]])        # local x=viewer right, y=up, z=out
DZ=2.003; DR=.104; ko=(-.118,KY,DZ)
def disc(name,r,mat,grp,xf,n=64,uvs=1.,z=0): a=np.arange(n)/n*2*pi; return make(name,np.c_[r*cos(a),r*sin(a),np.full(n,z)],[list(range(n))],[(.5+.5*uvs*cos(t),.5+.5*uvs*sin(t)) for t in a],mat,grp,smooth=False,xf=xf)
box('kplate',(kk,.112,DZ),(2*hw-.07,.006,.29),E,G,**K); disc('dial',DR,'dial',G,(Mc,ko)); lathe('bez',[(DR-.004,0),(DR-.003,.007),(DR+.004,.012),(DR+.010,.007),(DR+.011,-.004)],'brass',G,72,xf=(Mc,ko))
def hand(a,L,w,z): 
    c,s=cos(pi/2-a),sin(pi/2-a); p=[(-.018,w*.5),(L*.55,w*.35),(L*.72,w*1.25),(L*.84,w*.4),(L,0),(L*.84,-w*.4),(L*.72,-w*1.25),(L*.55,-w*.35),(-.018,-w*.5)][::-1]; extrude('hand',[(x*c-y*s,x*s+y*c) for x,y in p],z,z+.0012,'black',G,xf=(Mc,ko),bev=0)
hand(2*pi*(10+8/60)/12,.060,.0055,.003); hand(2*pi*8/60,.088,.0042,.0052); lathe('hub',[(0,.009),(.004,.008),(.005,.003),(.005,0)],'brass',G,16,xf=(Mc,ko))
# scalloped lower door opening
n=24; t=np.linspace(-1,1,n); prof=1.862-.030*np.abs(t)**3-.012*cos(t*pi*2)*(np.abs(t)<.8); P=[(x*.104,z-KZ0) for x,z in zip(t,prof)]; extrude('kscal',P+[(.104,1.88-KZ0),(-.104,1.88-KZ0)],0,.010,E,G,xf=(Mc,(-.116,KY,KZ0)),bev=.002)
quad('kglass',(Mk,ok),kk-.105,kk+.105,KZ0+.04,1.865,'cglass','glassy',d=.121)
PV=(-.075,KY,2.02)
pend=[tube('prod',[(0,0,0),(0,-.27,0)],.0022,'brass','pend',8,xf=(Mc,PV)),lathe('pbob',[(0,.005),(.022,.0045),(.031,.002),(.033,0),(.031,-.002),(0,-.004)],'gold','pend',48,xf=(Mc,(PV[0],PV[1],PV[2]-.283))),lathe('pbob2',[(.022,.0052),(.024,.0062),(.026,.0052)],'brass','pend',48,xf=(Mc,(PV[0],PV[1],PV[2]-.283)))]
# ================= etching =================
MA=np.array([[1,0,0],[0,0,-1],[0,1,0.]]); fx0,fx1,fz0,fz1=-.516,-.248,1.574,1.934; fr=[(fx0,-.004,fz0),(fx1,-.004,fz0),(fx1,-.004,fz1),(fx0,-.004,fz1)]
mould('frame',[(0,0),(0,.020),(.005,.022),(.012,.017),(.020,.014),(.022,.008),(.022,0)],fr if np.cross([1,0,0],[0,-1,0])[2]>0 else fr[::-1],'mahog',G,closed=True,up=(0,-1,0))
i=.02; make('etch',[(fx0+i,-.010,fz0+i),(fx1-i,-.010,fz0+i),(fx1-i,-.010,fz1-i),(fx0+i,-.010,fz1-i)],[[0,1,2,3]],[(0,0),(1,0),(1,1),(0,1)],'etching',G,smooth=False)
# ================= curtains =================
CT=2.66
def curtain(name,mir,edges,mat,u0,u1,yoff,seed,nf=9,full=1.75,amp=1.):
    """edges: rows (z, outer x, inner x). u=0 outer, u=1 inner"""
    e=np.array(edges)[::-1]; from scipy.interpolate import PchipInterpolator as PC; fo,fi=PC(e[:,0],e[:,1]),PC(e[:,0],e[:,2]); W0=abs(e[-1,2]-e[-1,1]); rg=np.random.default_rng(seed); ph=rg.uniform(0,6.3,8)
    def f(u,v):
        u=u0+(u1-u0)*u; z=.015+(CT-.015)*v; w=fi(z)-fo(z); k=np.abs(w)/W0                         # compression at the tie
        g=u+.018*sin(2*pi*u*3+ph[0]+z*.8)+.010*sin(2*pi*u*7+ph[1]-z*1.1); x=fo(z)+w*g
        a=(.030+.016*sin(ph[2]+u*9))*np.clip(.55+.55*(1-k),.4,1.)*amp*np.clip(.55+z*.3,0,1.1); s=sin(2*pi*nf*g+ph[3]+.35*sin(z*2+ph[4])); 
        y=yoff+a*np.sign(s)*np.abs(s)**.8+.010*sin(2*pi*nf*2.3*g+ph[5]+z)*(1-.4*k); x=x+.35*a*cos(2*pi*nf*g+ph[3])*np.sign(w)*.6
        y=y-.035*np.exp(-((z-1.07)/.16)**2)*0-.05*np.clip(1-abs(z-1.45)/.5,0,1)*(1-k)*0; hem=(.006*np.abs(sin(u*70)) if mat=='sheer' else 0)*0
        return x,y,z+hem
    U=W0*full*(u1-u0)
    return grid(name,f,int(150*(u1-u0))+20,110,mat,'cloth',uv=lambda u,v:(u*U/.62+(.3 if mir else 0),v*CT/.62),angle=180)
EL=[(CT,-3.24,-2.36),(2.2,-3.20,-2.43),(1.85,-3.15,-2.52),(1.5,-3.10,-2.63),(1.25,-3.04,-2.72),(1.10,-2.985,-2.765),(.95,-2.985,-2.745),(.6,-2.99,-2.70),(.015,-3.00,-2.60)]
ER=[(CT,-.80,-1.62),(2.2,-.80,-1.555),(1.95,-.80,-1.49),(1.6,-.805,-1.36),(1.3,-.81,-1.20),(1.10,-.83,-1.10),(1.0,-.83,-1.105),(.6,-.82,-1.17),(.015,-.80,-1.24)]
curtain('dl',0,EL,'drape',0,.52,-.075,1); curtain('sl',0,EL,'sheer',.46,1,-.062,1); curtain('dr',1,ER,'drape',0,.42,-.075,4); curtain('sr',1,ER,'sheer',.36,1,-.062,4)
for (xa,xb,mi) in((-3.0,-2.755,1),(-.815,-1.115,-1)):
    c=(xa+xb)/2; hw_=abs(xa-xb)/2+.012; n=64
    def f(u,v,c=c,hw_=hw_,mi=mi): a=u*2*pi; r=.0035*sin(a*11)+.004*sin(v*pi); return c+(hw_+r)*cos(a),-.07+(.058+r)*sin(a)-.0,1.085+.035*cos(a)*mi+(v-.5)*.085+.003*sin(a*5)
    ob=grid('tie',f,n,8,'drape','cloth',uv=lambda u,v:(u*1.3,v*.16+.1),angle=180,flip=False)
tube('rod',[(-3.38,-.075,CT+.02),(-.72,-.075,CT+.02)],.014,'brass',G,16)
for x in(-3.40,-.70): lathe('rodf',[(0,.03),(.016,.025),(.024,.010),(.022,-.005),(.012,-.02),(0,-.02)],'brass',G,20,xf=(np.array([[0,0,1],[0,1,0],[-1,0,0.]]),(x,-.075,CT+.02)))
