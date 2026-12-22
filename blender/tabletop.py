# ================= tea things =================
S='small'; I3=np.eye(3); Tz=T+.0004
CR=np.array([.809,-.588,0]); CF=np.array([.588,.809,0])   # image right / away
def flute(n,amp,lo,hi,sharp=.8): return lambda th,t:1+amp*(np.abs(cos(th*n/2))**sharp-.6)*np.clip((t-lo)/.12,0,1)*np.clip((hi-t)/.12,0,1)
def basis(ang): return rotz(ang)
def outer(prof,n=5): return [tuple(p) for p in cat(prof,n)]
def ringg(r,z,o,n=64,w=.0009,mod=None):
    a=np.arange(n)/n*2*pi; k=1 if mod is None else mod(a); tube('rim',np.c_[o[0]+r*k*cos(a),o[1]+r*k*sin(a),np.full(n,z+o[2])],w,'gilt',S,6,closed=True)
def handle(pts,r,o,ang,mat='por',gold=True,sq=1.25):
    """pts in (outward,z) plane"""
    c,s=cos(ang),sin(ang); p=cat([(o[0]+x*c,o[1]+x*s,o[2]+z) for x,z in pts],8); rr=np.interp(np.linspace(0,1,len(p)),np.linspace(0,1,len(r)),r); up=(-s,c,0)
    tube('handle',p,np.c_[rr,rr*sq],mat,S,14,up=up)
    if gold: q=p[4:-4]; T_,N_,B_=frames(q,up=up); rg=rr[4:-4]; sg=np.sign(((q-np.mean(q,0))*B_).sum()) or 1; tube('hgold',q+B_*(rg*.97*sg)[:,None],.0007,'gilt',S,6)
# ---- teapot
o=(-2.675,-1.865,Tz); aR=np.arctan2(CR[1],CR[0]); fm=flute(12,.045,.18,.92)
PB=outer([(.033,.0),(.039,.0015),(.040,.006),(.034,.011),(.033,.015),(.046,.026),(.062,.046),(.069,.068),(.068,.088),(.060,.108),(.050,.122),(.0455,.130),(.0465,.136),(.049,.139)])
lathe('pot',[(0,.001)]+PB+[(.0475,.1395),(.044,.134),(.043,.125)],'pot',S,192,mod=fm,xf=(rotz(aR+pi/2-pi*.5+pi*1.0),o),vfun=lambda p,t:np.clip(p[:,1]/.140,0,1))
ringg(.0486,.1395,o); ringg(.0398,.004,o,w=.0011)
lidp=outer([(.0465,.139),(.046,.1415),(.041,.146),(.032,.155),(.020,.1615),(.010,.164),(.0065,.167),(.0055,.170)]); lathe('lid',[(.043,.137)]+lidp+[(0,.1715)],'lid',S,128,mod=flute(12,.03,.1,.6),xf=(rotz(.5),o)); ringg(.0463,.1405,o)
lathe('knob',outer([(.0055,.169),(.0085,.173),(.0105,.179),(.0085,.185),(.0045,.189),(.003,.192)])+[(0,.194)],'por',S,32,mod=lambda th,t:1+.05*np.abs(cos(th*4))*(t<.8),xf=(I3,o)); ringg(.0062,.1712,o,24); ringg(.0040,.1895,o,24,.0012)
sp=cat([(o[0]-CR[0]*x,o[1]-CR[1]*x,o[2]+z) for x,z in((.052,.042),(.070,.046),(.084,.064),(.090,.088),(.098,.110),(.112,.126),(.121,.1335))],8); q=np.linspace(0,1,len(sp)); rr=np.interp(q,[0,.15,.35,.6,.85,1],[.024,.020,.0135,.0100,.0082,.0088])
tube('spout',sp,np.c_[rr*.85,rr*1.1],'por',S,28,up=(CR[1],-CR[0],0),caps=False); tube('spouti',sp[-14:][::-1],np.c_[rr[-14:]*.72,rr[-14:]*.95][::-1],'black',S,20,up=(CR[1],-CR[0],0))
T_,N_,B_=frames(sp,up=(CR[1],-CR[0],0)); a=np.arange(28)/28*2*pi; tube('sprim',[sp[-1]+B_[-1]*cos(t)*rr[-1]*.83+N_[-1]*sin(t)*rr[-1]*1.07 for t in a],.0011,'gilt',S,6,closed=True)
handle([(.046,.112),(.052,.122),(.064,.130),(.082,.133),(.098,.122),(.104,.102),(.098,.080),(.084,.060),(.070,.048),(.060,.044)],[.0045,.0052,.0058,.0058,.0055,.0050,.0046,.0044,.005,.006],o,aR)
handle([(.066,.130),(.062,.139),(.069,.144),(.075,.139),(.071,.135)],[.0045,.004,.0032,.0026,.0022],o,aR,gold=False)
# ---- cup & saucer
o=(-2.875,-1.880,Tz); sc=outer([(.0,.004),(.022,.004),(.027,.0045),(.045,.0075),(.066,.0145),(.080,.0205),(.0865,.0225)],6); sm=lambda th,t:1+.018*np.abs(cos(th*6))*np.clip((t-.45)*3,0,1)
planar=lambda R0:(lambda ob:[setattr(l,'uv',(.5+ob.data.vertices[ob.data.loops[i].vertex_index].co.x*0+.5*UVx(ob,i,R0)[0],.5+.5*UVx(ob,i,R0)[1])) for i,l in enumerate(ob.data.uv_layers[0].data)])
def UVx(ob,i,R0): c=ob.data.vertices[ob.data.loops[i].vertex_index].co; return ((c.x-R0[0])/R0[2],(c.y-R0[1])/R0[2])
def plate(name,prof,mat,o,mod,th,seg=144,rot=0):
    n=len(prof); ob=lathe(name,prof+[(r+.0006,z-.001) for r,z in prof[-1:]]+[(r,z-th) for r,z in prof[::-1] if r>prof[-1][0]*.45]+[(prof[-1][0]*.44,0),(prof[-1][0]*.40,0),(prof[-1][0]*.40,.0025),(0,.0025)],mat,S,seg,mod=lambda t,q:mod(t,np.linspace(0,1,len(q))**0*np.r_[np.linspace(0,1,n),np.linspace(1,0,len(q)-n)]),xf=(rotz(rot),o)); planar((o[0],o[1],prof[-1][0]*1.02))(ob); return ob
plate('saucer',sc,'saucer',o,sm,.0025,rot=.4); a=np.arange(144)/144*2*pi; ringg(.0868,.0222,o,144,.0009,mod=lambda a:1+.018*np.abs(cos((a-.4)*6)))
o=(o[0],o[1],Tz+.0042); cf=lambda th,t:1+.022*np.abs(cos(th*6))*np.clip((t-.25)*4,0,1)*np.clip((1.02-t)*3,0,1)
CB=outer([(.0215,0),(.0245,.001),(.0245,.005),(.0205,.008),(.024,.012),(.037,.021),(.0455,.036),(.049,.051),(.0535,.063)])
lathe('cup',[(0,.001)]+CB,'cup',S,144,mod=cf,xf=(rotz(aR+1.2),o),vfun=lambda p,t:np.clip(p[:,1]/.064,0,1)); 
lathe('cupin',[(r-.0018,z+.0012) for r,z in CB[24:]]+[(CB[-1][0]-.0006,CB[-1][1]+.0006),CB[-1]],'por',S,144,xf=(I3,o),flip=True); ringg(.0530,.0634,o,96); ringg(.0243,.003,o)
lathe('tea',[(.0484,.0530),(.030,.0532),(0,.0533)],'tea',S,72,xf=(I3,o),angle=180)
handle([(.046,.054),(.054,.058),(.066,.058),(.075,.050),(.075,.038),(.066,.027),(.053,.022),(.040,.0225)],[.0030,.0034,.0036,.0034,.0031,.0029,.003,.0036],o,aR+pi)
handle([(.066,.0585),(.071,.063),(.075,.060)],[.003,.0024,.0018],o,aR+pi,gold=False)
# ---- sugar bowl
o=(-3.005,-1.765,Tz); lathe('sugar',[(0,.001)]+outer([(.022,0),(.026,.001),(.026,.0045),(.0215,.008),(.028,.014),(.039,.026),(.0425,.040),(.039,.053),(.033,.060),(.0335,.0635),(.036,.065)])+[(.034,.0652),(.031,.060)],'sugar',S,144,mod=flute(10,.05,.2,.92),xf=(rotz(aR+pi*.5+pi*.5),o),vfun=lambda p,t:np.clip(p[:,1]/.066,0,1)); ringg(.0357,.0652,o); ringg(.0258,.003,o)
lathe('slid',[(.032,.0635)]+outer([(.0345,.0650),(.0335,.0675),(.028,.0725),(.018,.0785),(.009,.081),(.005,.083)])+[(0,.084)],'lid',S,96,mod=flute(10,.03,.1,.7),xf=(rotz(1.),o)); ringg(.0343,.0662,o)
lathe('sknob',outer([(.0045,.082),(.0068,.0855),(.0075,.089),(.0055,.0935),(.0025,.0965)])+[(0,.0975)],'por',S,24,xf=(I3,o)); ringg(.0047,.0832,o,20); ringg(.0030,.0958,o,20,.001)
for s_ in(0,pi): handle([(.031,.056),(.037,.062),(.048,.066),(.056,.060),(.056,.049),(.049,.040),(.040,.036)],[.0024,.0028,.0030,.0029,.0026,.0026,.0032],o,aR+s_)
# ---- creamer
o=(-2.590,-2.010,Tz); 
CRP=outer([(.019,0),(.0225,.001),(.0225,.0045),(.0175,.008),(.022,.014),(.0315,.026),(.0335,.038),(.029,.052),(.0235,.062),(.0235,.068),(.028,.076)])
def lip(th,t): d=np.cos(th-pi); return (1+.03*np.abs(cos(th*5))*np.clip((t-.2)*5,0,1)*np.clip((.75-t)*5,0,1))*(1+.45*np.clip(d,0,1)**8*np.clip((t-.78)/.22,0,1)**1.5)
cr=lathe('cream',[(0,.001)]+CRP+[(.0268,.0762),(.0225,.0685),(.0222,.062)],'sugar',S,144,mod=lip,xf=(rotz(aR),o),vfun=lambda p,t:np.clip(p[:,1]/.076,0,1))
def lift(ob,o,ang,z0,h):  # raise the pouring lip
    for v in ob.data.vertices:
        d=np.array([v.co.x-o[0],v.co.y-o[1]]); r=np.hypot(*d); 
        if r>1e-6 and v.co.z-o[2]>z0: k=np.clip(-(d@[cos(ang),sin(ang)])/r,0,1); v.co.z+=h*k**6*min((v.co.z-o[2]-z0)/.012,1)
lift(cr,o,aR,.063,.006); a=np.arange(96)/96*2*pi; k=np.clip(cos(a-pi),0,1); rr=.0275*(1+.45*k**8); tube('rim',np.c_[o[0]+rr*cos(a+aR),o[1]+rr*sin(a+aR),o[2]+.0763+.006*k**6],.0009,'gilt',S,6,closed=True); ringg(.0223,.003,o)
handle([(.024,.066),(.031,.074),(.042,.076),(.050,.068),(.049,.054),(.040,.042),(.031,.036)],[.0024,.0029,.0031,.0029,.0026,.0026,.0032],o,aR)
# ---- cake plate
o=(-2.745,-2.075,Tz); pm=lambda th,t:1+.022*np.abs(cos(th*8))*np.clip((t-.5)*3,0,1)
plate('plate',outer([(0,.0045),(.040,.0045),(.066,.0048),(.074,.0062),(.088,.0108),(.103,.0150),(.109,.0160)],6),'plate',o,pm,.003,rot=.2,seg=192); ringg(.1093,.0157,o,192,.0011,mod=lambda a:1+.022*np.abs(cos((a-.2)*8)))
Px=lambda x,y,z=0.:np.array([o[0]+CR[0]*x+CF[0]*y,o[1]+CR[1]*x+CF[1]*y,o[2]+.0048+z])
def cake(c,ang,w=.066,d=.032,h=.050):
    M=rotz(ang); u=np.linspace(0,1,2)
    def bump(ob,a,s):
        for v in ob.data.vertices: q=v.co*90; v.co+=v.normal*a*(sin(q.x*1.3+s)*sin(q.y*1.1+q.z)+.6*sin(q.z*2.1+q.x*1.7+s))
    def cut(name,z0,z1,mat,b,s=0.):
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.); bmesh.ops.scale(bm,vec=(w+s,d+s,z1-z0),verts=bm.verts); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=b,segments=3,profile=.5,affect='EDGES'); bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.008],cuts=7,use_grid_fill=True); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); boxuv(me,.075,.075,2,R.uniform(0,1,2)); me.transform(Matrix.Translation(Vector(c)+Vector((0,0,(z0+z1)/2)))@Matrix(M.tolist()).to_4x4()); ob=finish(me,name,mat,S,angle=180); bump(ob,.0004,z0*99)
    cut('ccrust',0,.0035,'crust',.0010,.0003); cut('cake',.003,h-.003,'castella',.0014); cut('ctop',h-.0042,h,'crust',.0014,.0006)
cake(Px(-.018,-.018),aR+.13-.30); cake(Px(.020,.030),aR-.17)
def cookie(c,tilt,rot,r=.021):
    M=rotz(rot)@rotx(tilt); lathe('cookie',[(0,0),(r*.96,0),(r,.002),(r*.99,.005),(r*.94,.0068),(r*.8,.0080),(r*.5,.0088),(0,.0092)],'cookie',S,72,mod=lambda th,t:1+.05*(np.abs(cos(th*9))-.5)*np.clip(t*3,0,1),xf=(M,c),uvw=(1,.4))
cookie(Px(.034,-.030,.0008),0.02,.3); cookie(Px(.060,.012,.0015),.10,aR-.6,.019)
# ---- fork
def fork(o,ang):
    M=rotz(ang); L=.192; xf=(M,o); zc=lambda x:.0022+.010*np.exp(-((x-.055)/.022)**2)+.0035*np.clip((x-.10)/.08,0,1)*0+.004*np.exp(-((x-.004)/.018)**2)
    hx=np.linspace(.052,L,30); w=np.interp(hx,[.052,.062,.09,.15,.180,.192],[.0042,.0024,.0022,.0042,.0055,.0030]); P=np.c_[hx,0*hx,zc(hx)]; tube('fh',P,np.c_[w,w*0+.00125],'gold',S,14,up=(0,0,1),xf=xf)
    f=lambda u,v:(.030+.026*u,(v-.5)*2*np.interp(u,[0,.35,.75,1],[.0100,.0100,.0072,.0040]),zc(.030+.026*u)+.0008*(1-(2*v-1)**2)*0+.0011)
    grid('fp',f,12,10,'gold',S,xf=xf); grid('fpb',lambda u,v:(f(u,v)[0],f(u,v)[1],f(u,v)[2]-.0018),12,10,'gold',S,xf=xf,flip=True)
    for s_ in(-1,1): e=np.linspace(0,1,14); q=f(e,np.full(14,.5+.5*s_)); tube('fe',np.c_[q[0],q[1],q[2]-.0009],.0010,'gold',S,8,xf=xf)
    for i in range(4): y=-.0088+i*.00587; x=np.linspace(-.006,.032,12); tube('tine',np.c_[x,y*(1-.05*(1-x/.03)),zc(x)+.0002],np.c_[np.interp(x,[-.006,.0,.032],[.0006,.0012,.0014]),np.full(12,.0009)],'gold',S,8,up=(0,0,1),xf=xf)
d=np.array([-2.800+0,-2.235])-np.array([-2.903,-2.029]); fork((-2.905,-2.035,Tz),np.arctan2(-.215,.030))
# ---- napkin
nL,nB,nR,nF=[np.array(p) for p in((-3.23,-1.963),(-3.087,-1.835),(-2.962,-2.060),(-3.105,-2.166))]
def nap(z0,th,ins,seed,sh=(0,0)):
    ph=np.random.default_rng(seed).uniform(0,6,6)
    def f(u,v,top=1):
        U=ins+(1-2*ins)*u; V=ins+(1-2*ins)*v; e=np.minimum(np.minimum(u,1-u)*.26,np.minimum(v,1-v)*.20); r=np.clip(e/(th*.9),0,1); k=np.sqrt(np.clip(1-(1-r)**2,0,1)); wob=.0016*sin(U*7+ph[0]+V*3)+.0012*sin(V*11+ph[1])+.0009*sin(U*19+V*13+ph[2])
        p=[(1-U)*(1-V)*nL[i]+U*(1-V)*nF[i]+U*V*nR[i]+(1-U)*V*nB[i]+sh[i]+.0025*sin((U if i else V)*9+ph[3+i]) for i in(0,1)]
        mid=z0+th*.5+np.clip(wob,-.002,.004)*min(z0-T+.002,.008)/.008; return p[0],p[1],mid+(1 if top else -1)*k*th*.5
    grid('nap',f,70,56,'linen',S,uv=lambda u,v:(u*2.6,v*2.),angle=180); grid('napb',lambda u,v:f(u,v,0),70,56,'linen',S,uv=lambda u,v:(u*2.6,v*2.),flip=True,angle=180)
nap(T+.0006,.0042,.0,1); nap(T+.0048,.0042,.006,2,(.001,-.002)); nap(T+.0090,.0040,.012,3,(-.001,.001))
# ---- fountain pen
def pen(p0,p1,z):
    d=norm([p1[0]-p0[0],p1[1]-p0[1],0]); n=np.array([0,0,1.]); M=np.c_[np.cross(n,d),n,d]; M=M if np.linalg.det(M)>0 else np.c_[-np.cross(n,d),n,d]; xf=(M,(p0[0],p0[1],z))
    lathe('pen',[(0,0),(.003,.0004),(.0044,.002),(.0052,.006),(.0056,.012),(.0060,.058),(.0063,.0585),(.0063,.0605),(.0060,.061),(.0060,.0625),(.0063,.063),(.0063,.065),(.0057,.0655),(.0055,.10),(.0044,.124),(.0046,.1255),(.0044,.127),(.0030,.135),(.0012,.1385),(.0004,.1405),(0,.1405)],'gold',S,40,xf=xf,angle=30)
    tube('clip',cat([(0,.0050,.004),(0,.0082,.006),(0,.0084,.012),(0,.0078,.034),(0,.0072,.041),(0,.0080,.045)],5),np.c_[np.linspace(.0016,.0011,26),np.full(26,.0006)],'gold',S,8,up=(0,1,0),xf=xf); lathe('clipb',[(0,.0015),(.0016,.0008),(.0016,-.0008),(0,-.0015)],'gold',S,12,xf=(M,np.array(xf[1])+M@np.array([0,.0077,.043])))
pen((-3.113,-1.905),(-3.035,-2.080),T+.0195)
# ---- open book
bw=norm([.142,-.265,0]); bu=np.array([-bw[1],bw[0],0]); bc=np.array([-2.300,-2.030,T]); Mb=np.c_[bw,bu,[0,0,1.]]; xf=(Mb,bc); PW,PH=.150,.205
def leafz(x,h): return .004+h*(1-np.exp(-x/.016))*(1-.22*(x/PW)**2)+.0022*sin(x*30)
for s_,mt,h in((-1,'pageL',.0215),(1,'pageR',.0165)):
    def f(u,v,s_=s_,h=h): x=PW*u; return s_*x,(v-.5)*PH,leafz(x,h)*np.ones_like(v)+.0008*sin(v*6)*u
    grid(mt,f,40,6,mt,S,uv=(lambda u,v:(1-u,v)) if s_<0 else (lambda u,v:(u,v)),flip=(s_<0),xf=xf,angle=180)
    for i,(k,dx) in enumerate(((.75,.0015),(.45,.0030),(.2,.0042))): grid('under',lambda u,v:(s_*(PW+dx)*u,(v-.5)*(PH-.0004*i),leafz(PW*u,h)*0+.004+(leafz(PW*u,h)-.004)*k),20,2,'edges',S,flip=(s_<0),xf=xf,angle=180)
    x=np.linspace(0,1,24)
    grid('fore',lambda u,v:(s_*(PW+.0045*(1-v)),(u-.5)*PH,.003+(leafz(PW,h)-.003)*v),4,8,'edges',S,uv=lambda u,v:(u*.5,v*.10),flip=(s_>0) is False,xf=xf)
    for e in(-1,1): grid('head',lambda u,v:(s_*(PW+.0045*(1-v))*u,e*(PH/2-.0002),.003+(leafz(PW*u,h)-.003)*v),24,8,'edges',S,uv=lambda u,v:(u*.5,v*.10),flip=(s_*e>0),xf=xf)
    box('cover',(s_*(PW/2+.004),0,.0017),(PW+.008,PH+.010,.0030),'cover',S,bev=.0008,seg=1,M=Mb,o=bc)
# ---- spectacles: folded flat, lying on the lower rims
gc=np.array([-2.488,-2.140,T]); gd=norm([.165,-.105,0]); gd=norm([.150,-.128,0]); gp=np.array([-gd[1],gd[0],0]); tl=np.radians(68); up_=gp*sin(tl)+np.array([0,0,1])*cos(tl); r=.0215; w='silver'
hh=r*cos(tl)+.0012
for s_ in(-1,1):
    c=gc+gd*s_*.0315+np.array([0,0,hh]); a=np.arange(56)/56*2*pi; tube('rimg',[c+gd*cos(t)*r*1.06+up_*sin(t)*r for t in a],.0009,w,S,8,closed=True)
    nn=np.cross(gd,up_); disc('lens',1.,'lens','glassy',(np.c_[gd*r*1.05,up_*r*.99,nn*.001],c),48)
    h=c+gd*s_*(r*1.06+.001); tube('hinge',[h,h+gd*s_*.004],.0014,w,S,8); e=h+gd*s_*.004; tube('temple',cat([e,e+gp*.014-gd*s_*.004+[0,0,.001],e+gp*.030-gd*s_*.050+[0,0,-hh*.3],e+gp*.032-gd*s_*.080+[0,0,-hh+.0014+.002*(s_>0)],e+gp*.024-gd*s_*.092+[0,0,-hh+.0014+.002*(s_>0)]] if True else [],8),.0008,w,S,8)
tube('bridge',cat([gc+gd*-.0095+[0,0,hh]+up_*.004,gc+[0,0,hh]+up_*.0105,gc+gd*.0095+[0,0,hh]+up_*.004],8),.0010,w,S,8)
for s_ in(-1,1): q=gc+gd*s_*.0085+np.array([0,0,hh]); tube('pad',[q-up_*.002,q-up_*.009],.0013,w,S,8)
# ================= vase & flowers =================
o=np.array([-2.352,-1.835,Tz]); G2='glassy'; VP=outer([(.0245,0),(.0265,.002),(.0265,.007),(.0225,.013),(.0265,.030),(.0330,.055),(.0325,.072),(.0220,.092),(.0165,.101),(.0175,.112),(.0245,.124),(.0265,.128)])
vm=lambda th,t:1+.035*np.abs(cos(th*6))*np.clip(1-np.abs(t-.45)/.3,0,1); lathe('vase',[(0,.0015)]+VP,'vglass',G2,96,mod=vm,xf=(I3,o)); lathe('vasein',[(0,.009)]+[(rr_-.0022,max(z,.010)) for rr_,z in VP[14:]],'vglass',G2,96,mod=vm,xf=(I3,o),flip=True)
lathe('water',[(.0,.0100),(.021,.0102)]+[(rr_-.0026,z) for rr_,z in VP[16:] if z<.068]+[(.0295,.068),(0,.0676)],'water',G2,64,xf=(I3,o)); a=np.arange(64)/64*2*pi; tube('vrim',np.c_[o[0]+.0262*cos(a),o[1]+.0262*sin(a),np.full(64,o[2]+.1282)],.0011,'gilt',S,6,closed=True); tube('vfoot',np.c_[o[0]+.0262*cos(a),o[1]+.0262*sin(a),np.full(64,o[2]+.0045)],.0012,'gilt',S,6,closed=True)
Fw=lambda x,y,z:o+CR*x-CF*y+np.array([0,0,z])     # y: toward the viewer
def onb(n): n=norm(n); a=norm(np.cross([0,0,1.],n) if abs(n[2])<.95 else [1,0,0]); return np.c_[a,np.cross(n,a),n]
rf=np.random.default_rng(21)
def petal(M,c,az,open_,L,W,mat,cup=.35,ruf=.0,curl=.0,notch=0.,off=0.):
    ph=rf.uniform(0,6,3)
    def f(u,v):
        s=u*2-1; sh=np.sin(np.pi*np.clip(v,0,1)**.62*.86+.10)**.75; w=W*sh*np.clip(v*4+.25,0,1); r=L*v*(1-notch*np.exp(-(s/.25)**2)*v**6-.10*s**2*v**3); th=open_+curl*v**2
        rad=off+r*sin(open_)+curl*L*v**3*.3; h=r*cos(open_)-curl*L*.35*v**3; x=w*s*.5
        lift_=cup*(x**2)/(W*.5); h=h+lift_*sin(open_)+ruf*L*v**2*sin(s*7+ph[0])*.5+.02*L*sin(v*5+s*3+ph[1]); rad=rad-lift_*cos(open_)+ruf*L*v**2*sin(s*9+ph[2])*.3
        return rad*cos(az)-x*sin(az),rad*sin(az)+x*cos(az),h
    grid('petal',f,8,8,mat,S,xf=(M,c),angle=180)
def camellia(c,n,r=.036):
    M=onb(n)
    for k,(cnt,op,L,W) in enumerate(((7,1.42,1.0,.98),(6,1.18,.92,.92),(5,.90,.72,.75))):
        for i in range(cnt): petal(M,np.array(c),2*pi*(i+.5*(k%2))/cnt+rf.normal(0,.06),op+rf.normal(0,.05),r*L,r*W,'petal_w',cup=.45,ruf=.035,curl=.10,notch=.10,off=.002)
    for i in range(46): a=rf.uniform(0,2*pi); q=rf.uniform(0,.0062); p=np.array([q*cos(a),q*sin(a),0]); e=p*1.6+[0,0,rf.uniform(.010,.0145)]; tube('sta',[M@p+c,M@e+c],.00035,'petal_w',S,5); lathe('ant',[(0,.0011),(.0010,0),(0,-.0011)],'stamen',S,6,xf=(I3,M@e+np.array(c)))
def rosef(c,n,r,mat):
    M=onb(n)
    for k,(cnt,op,L,W) in enumerate(((6,1.30,1.,1.05),(6,1.05,.95,1.0),(5,.78,.90,.92),(5,.52,.84,.80),(4,.30,.78,.62),(3,.12,.70,.42))):
        for i in range(cnt): petal(M,np.array(c)-M[:,2]*r*.35,2*pi*(i+.37*k)/cnt+rf.normal(0,.08),op+rf.normal(0,.05),r*L*1.05,r*W,mat,cup=.75,ruf=.03,curl=.22,off=r*.04)
def sweetpea(c,n,r,mat):
    M=onb(n)
    for az,op,L,W in((0,.95,1.05,1.75),(.35,.75,.95,1.3)): petal(M,np.array(c),az+pi/2,op,r*L,r*W,mat,cup=.25,ruf=.16,curl=.35,notch=.12)
    for az in(-.75,.75): petal(M,np.array(c),-pi/2+az,.75,r*.75,r*.72,mat,cup=.7,ruf=.08,curl=-.25)
    petal(M,np.array(c),-pi/2,.55,r*.55,r*.42,mat,cup=1.2)
def lf(c,d,L,W,droop=.3,fold=.25):
    d=norm(d); s=norm(np.cross(d,[0,0,1.])); n=np.cross(s,d); f=lambda u,v:[c[i]+d[i]*L*v+s[i]*(u*2-1)*W*.5*np.sin(pi*np.clip(v,0,1)**.8)**.9+n[i]*(np.abs(u*2-1)*W*fold*np.sin(pi*v)-droop*L*v**2) for i in range(3)]; grid('leaf',f,8,14,'leaf',S,angle=180)
def stem(e,bend=(0,0),r=.0013,z0=.014):
    b=o+np.array([bend[0],bend[1],z0]); nk=o+np.array([(e[0]-o[0])*.18,(e[1]-o[1])*.18,.112]); tube('stem',cat([b,b*.5+nk*.5+[0,0,0],nk,nk*.35+np.array(e)*.65,e],7),r,'stem',S,8)
c=Fw(-.004,.026,.156); camellia(c,-CF*.95+[0,0,.42]+CR*.0); stem(c,(.008,-.01),.0017)
c=Fw(-.052,.004,.166); rosef(c,-CR*.45-CF*.7+np.array([0,0,.75]),.022,'petal_p'); stem(c,(.012,.004),.0015)
for x,y,z,rr_,nx in((.046,.010,.180,.021,.4),(.055,.012,.150,.022,.6),(.062,-.004,.222,.021,.7),(.036,-.012,.196,.018,.1)): c=Fw(x,y,z); sweetpea(c,CR*nx-CF*.55+np.array([0,0,.55]),rr_,'petal_v' if z<.21 else 'petal_w'); stem(c,(-.01+.1*x,.006),.0011)
for i in range(46):
    a=rf.uniform(0,6.3); q=rf.uniform(0,1)**.6; c=Fw(-.012+.030*q*cos(a),-.018+.012*sin(a*2),.206+.020*q*sin(a)); lathe('bud',[(0,.0036),(.0022,.0029),(.0034,.0006),(.0028,-.002),(0,-.0032)],'bud',S,8,xf=(onb(rf.normal(size=3)+[0,0,1]),c)); tube('bst',[Fw(-.008,-.014,.165),c*.6+Fw(-.008,-.014,.180)*.4,c],.0005,'stem',S,5)
stem(Fw(-.008,-.014,.168),(.004,.012))
def sprig(p0,p1,n,L):
    p0,p1=np.array(p0),np.array(p1); P=cat([p0,(p0+p1)/2+[0,0,.004],p1],8); tube('sprig',P,.0008,'stem',S,6)
    for i in range(n): t=.3+.7*i/(n-1); q=P[int(t*(len(P)-1))]; lf(q,norm(p1-p0)*.6+rf.normal(size=3)*.5+CR*(.6 if i%2 else -.6),L*(1.1-.4*t),L*.45,.1)
sprig(Fw(-.010,-.01,.150),Fw(-.045,-.014,.238),8,.014); sprig(Fw(.015,-.005,.150),Fw(.082,.004,.186),8,.015); sprig(Fw(.01,-.01,.16),Fw(.088,-.01,.168),6,.013)
for a,b,L,W in((Fw(-.022,.014,.142),-CR*1.-CF*.45+np.array([0,0,-.02]),.050,.023),(Fw(-.045,.0,.158),-CR+CF*.2+np.array([0,0,.35]),.034,.018),(Fw(.034,.010,.142),CR-CF*.5+np.array([0,0,.05]),.042,.020),(Fw(.040,-.01,.158),CR+CF*.3+np.array([0,0,.1]),.044,.021),(Fw(.0,-.02,.150),CF+np.array([0,0,.3]),.045,.021),(Fw(-.03,-.02,.15),CF-CR*.8+np.array([0,0,.2]),.045,.021)): lf(a,b,L,W); tube('ls',[Fw(0,0,.120),(Fw(0,0,.125)+a)/2+[0,0,.004],a+norm(b)*.004],.0009,'stem',S,6)
