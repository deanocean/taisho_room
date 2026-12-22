"""What the photo does not show: pocket doors, glazed cabinet, carved study chair, ceiling lamp, engine drawing on the empty end of the table."""
MATS.update(
 glass_door=m('glass_door.jpg',(1,.97,.92),rough=.2,window=1,k=.62), olive=m('velvet_olive.jpg',(1,1,1),rough=.85,n='velvet_n.jpg',ns=.5,sheen=(.42,.36,.24)),
 oak=m('mahog.jpg',(.46,.42,.38),.33,n='walnut_n.jpg',ns=.45), oak_lt=m('edges.jpg',(.80,.56,.31),.42), tulip=m('tulip.jpg',rough=.3,emit=1,ceil=1), plan=m('plan.jpg',(.80,.77,.70),rough=.85), planback=m(col=(.62,.64,.62),rough=.9))
I3=np.eye(3)
def comp(a,b): return np.asarray(a[0])@np.asarray(b[0]),np.asarray(a[0])@np.asarray(b[1],float)+np.asarray(a[1],float)
def at(fr,p,M=I3): return comp(fr,(M,p))
def ball(name,p,r,mat,grp,fr,seg=20,sz=1.): a=np.linspace(-pi/2,pi/2,11); return lathe(name,[(max(0,r*cos(t)) if abs(t)<1.57 else 0,r*sz*sin(t)) for t in a],mat,grp,seg,xf=at(fr,p))
def outw(M,path): return path if np.linalg.det(np.asarray(M))<0 else path[::-1]
# ================= pocket doors in a cased opening =================
RM,RO=rear; K=dict(M=RM,o=RO); W3=lambda M,o,P:[np.asarray(M)@np.array(p,float)+np.asarray(o) for p in P]; DM=(D0+D1)/2; cw=.105; DOH=DH-.05
for s0,s1 in((D0,D0+cw),(D1-cw,D1)):
    c=(s0+s1)/2; box('dcase',(c,.026,DH/2),(cw,.058,DH),WD,'room',grain=2,**K); box('dplinth',(c,.034,.11),(cw+.012,.074,.22),WD,'room',grain=2,bev=.006,**K)
    for q in(-.028,0,.028): box('dreed',(c+q,.057,DH/2+.09),(.016,.012,DH-.24),WD,'room',grain=2,bev=.005,seg=3,**K)
box('dhead',(DM,.028,DH+.045),(D1-D0,.062,.15),WD,'room',**K); box('dheadb',(DM,.060,DH-.012),(D1-D0,.014,.018),WD,'room',**K)
mould('dcap',[(0,0),(.066,0),(.070,.012),(.082,.020),(.092,.040),(.096,.052),(0,.052)],W3(RM,RO,outw(RM,[(D0-.02,0,DH+.115),(D1+.02,0,DH+.115)])),WD,'room')
for s in(D0+.03,D1-.03): box('dpost',(s,.014,(DH+.16+H)/2),(.06,.03,H-DH-.16),WD,'room',grain=2,**K)
quad('dvoid',rear,D0,D1,0,DH,'black','room',d=-.045)
def leaf_door(a,b,d,pull):
    """one sliding leaf: tall coloured light over two upright panels"""
    st=.105; t=.034; gz0,gz1=.86,DOH-.115; z=lambda n,z0,z1: box(n,((a+b)/2,d,(z0+z1)/2),(b-a-2*st,t,z1-z0),WD,'room',**K)
    for s0 in(a+st/2,b-st/2): box('dstile',(s0,d,DOH/2+.005),(st,t,DOH-.01),WD,'room',grain=2,**K)
    z('drail',DOH-.115,DOH); z('drail',.68,gz0); z('drail',.012,.20); mid=(a+b)/2; box('dmunt',(mid,d,.44),(.075,t,.48),WD,'room',grain=2,**K)
    pr=[(-.001,0),(-.001,.020),(.005,.019),(.010,.011),(.017,.007),(.019,0)]; rp=[(-.001,0),(-.001,.019),(.006,.017),(.012,.008),(.016,.007),(.034,.013),(.036,.013),(.036,0)]
    def ring4(s0,s1,z0,z1,p,dd): q=W3(RM,RO,[(s0,dd,z0),(s1,dd,z0),(s1,dd,z1),(s0,dd,z1)]); mould('dbead',p,q if np.linalg.det(RM)>0 else q[::-1],WD,'room',closed=True,up=np.asarray(RM)@np.array([0,1,0]))
    ring4(a+st,b-st,gz0,gz1,pr,d); quad('glass_door',rear,a+st,b-st,gz0,gz1,'glass_door','win',d=d+.002,uv=[(1,0),(0,0),(0,1),(1,1)])
    for s0,s1 in((a+st,mid-.0375),(mid+.0375,b-st)): quad('dpanel',rear,s0,s1,.20,.68,WD,'room',d=d+.013,su=.42,sv=.9); ring4(s0,s1,.20,.68,rp,d)
    # flush brass pull
    pt=[(.014*np.sign(cos(t_))*np.abs(cos(t_))**.6,.052*np.sign(sin(t_))*np.abs(sin(t_))**.6) for t_ in np.linspace(0,2*pi,33)[:-1]]; fr=comp(rear,(np.array([[-1,0,0],[0,0,1],[0,1,0.]]),(pull,d+t/2,1.00)))
    extrude('dpull',pt,0,.0022,'brass','extra',xf=fr,bev=.0008); extrude('dpulli',[(x*.62,y*.80) for x,y in pt],.0014,.0026,'black','extra',xf=fr,bev=0)
leaf_door(D0+cw-.02,DM+.004,-.018,DM-.047); leaf_door(DM+.004,D1-cw+.02,-.018,DM+.055); box('dmeet',(DM+.004,.002,DOH/2),(.026,.012,DOH-.02),WD,'room',grain=2,bev=.005,seg=3,**K)
box('dtrack',(DM,-.01,.004),(D1-D0-2*cw,.05,.008),'brass','extra',bev=.002,**K); box('dtop',(DM,-.02,DOH+.03),(D1-D0,.05,.06),WD,'room',**K)
# ================= glazed cabinet against the long wall =================
CB=(np.array([[0,1,0],[1,0,0],[0,0,1.]]),np.array([X0+.056,-3.60,0.])); CW,CD,CT_=1.22,.40,2.06; X='extra'; CM='oak'   # local: s along the wall, d into the room, z
K=dict(M=CB[0],o=CB[1]); bx=lambda n,s0,s1,d0,d1,z0,z1,mat=CM,**k: box(n,((s0+s1)/2,(d0+d1)/2,(z0+z1)/2),(s1-s0,d1-d0,z1-z0),mat,X,**K,**k)
bx('cbk',.02,CW-.02,0,.014,.10,1.92); bx('cbot',.01,CW-.01,.01,CD-.012,.17,.20); bx('ctop',0,CW,0,CD,1.90,1.93)
for s0 in(0,CW-.05):
    bx('cpost',s0,s0+.05,CD-.05,CD,.10,1.90,grain=2); bx('cpostb',s0,s0+.05,0,.05,.10,1.90,grain=2); s1=s0+.013 if s0==0 else s0+.013; bx('csr',s1,s1+.024,.05,CD-.05,.10,.26); bx('csr',s1,s1+.024,.05,CD-.05,1.80,1.90); bx('csm',s1,s1+.024,.05,CD-.05,.985,1.015)
    quad('cside',(CB[0]@np.array([[0,1,0],[1,0,0],[0,0,1.]]),CB[0]@np.array([s0+.025,0,0])+CB[1]),.05,CD-.05,.26,1.80,'cglass','glassy')
    for q in(-1,0,1): tube('creed',W3(*CB,[(s0+.025+q*.011,CD,.24),(s0+.025+q*.011,CD,1.78)]),.0042,CM,X,8)
    for z in(.20,1.83): lathe('croset',[(0,.010),(.005,.009),(.007,.005),(.012,.007),(.017,.005),(.019,0)],CM,X,24,xf=at(CB,(s0+.025,CD,z),np.array([[1,0,0],[0,0,1],[0,1,0.]])))
bx('crail',.05,CW-.05,CD-.04,CD-.004,.10,.20); bx('cfriez',.05,CW-.05,CD-.04,CD-.004,1.80,1.90)
pth=[(0,0,0),(0,CD,0),(CW,CD,0),(CW,0,0)]; pth=outw(CB[0],pth); lift=lambda z:[np.asarray(CB[0])@np.array([a,b,z])+CB[1] for a,b,_ in pth]
mould('cplin',[(-.03,0),(.022,0),(.022,.082),(.016,.092),(.010,.108),(0,.116),(-.03,.116)],lift(0),CM,X); mould('ccorn',[(-.05,0),(.004,0),(.008,.018),(.020,.026),(.026,.050),(.044,.074),(.052,.098),(.060,.104),(.060,.122),(-.05,.122)],lift(1.915),CM,X); bx('ctopb',.02,CW-.02,0,CD-.02,2.02,2.034)
for i in range(38): bx('dentil',.018+i*.0316,.018+i*.0316+.017,CD+.003,CD+.017,1.945,1.965,bev=.0015,seg=1)
for sg in(-1,1):                                                   # carved running scroll on the frieze
    s=np.linspace(.03,.50,90); tube('cvine',W3(*CB,np.c_[CW/2+sg*s,np.full(90,CD-.001),1.85+.017*sin((s-.03)*2*pi/.157)]),.0042,CM,X,8)
    for i in range(6):
        sc=CW/2+sg*(.069+i*.0785); fl=1 if i%2==0 else -1; th=np.linspace(0,2.6*pi,34); r_=.021*np.exp(-th*.17); tube('ccurl',W3(*CB,np.c_[sc+sg*r_*cos(th)*.9,np.full(34,CD-.001),1.85-fl*.006+fl*r_*sin(th)]),.0034*np.exp(-th*.05),CM,X,6)
lathe('cbossr',[(0,.013),(.008,.012),(.012,.007),(.022,.009),(.030,.006),(.033,0)],CM,X,32,mod=lambda th,t:1+.10*cos(8*th)*np.clip(t*2,0,1),xf=at(CB,(CW/2,CD-.004,1.85),np.array([[1,0,0],[0,0,1],[0,1,0.]])))
dm=CW/2
for a,b in((.052,dm-.001),(dm+.001,CW-.052)):                      # two glazed doors
    z0,z1=.205,1.795; f_=.046; d0,d1=CD-.026,CD-.002
    for s0 in(a,b-f_): bx('cdst',s0,s0+f_,d0,d1,z0,z1,grain=2)
    bx('cdr',a+f_,b-f_,d0,d1,z0,z0+.06); bx('cdr',a+f_,b-f_,d0,d1,z1-.05,z1); q=W3(*CB,[(a+f_,d0+.012,z0+.06),(b-f_,d0+.012,z0+.06),(b-f_,d0+.012,z1-.05),(a+f_,d0+.012,z1-.05)]); mould('cdb',[(-.001,0),(-.001,.012),(.003,.011),(.008,.004),(.008,0)],q if np.linalg.det(CB[0])>0 else q[::-1],CM,X,closed=True,up=CB[0]@np.array([0,1.,0]))
    quad('cpane',CB,a+f_,b-f_,z0+.06,z1-.05,'cglass','glassy',d=d0+.012)
    for z in(.42,1.0,1.58): e=a if a<.1 else b; tube('chinge',W3(*CB,[(e,CD-.001,z-.028),(e,CD-.001,z+.028)]),.0045,'brass',X,10)
bx('cast',dm-.011,dm+.011,CD-.004,CD+.006,.205,1.795,grain=2,bev=.004); lathe('ckey',[(0,.018),(.006,.017),(.0085,.012),(.005,.007),(.004,.003),(.010,.0)],'brass',X,20,xf=at(CB,(dm+.030,CD-.002,1.0),np.array([[1,0,0],[0,0,1],[0,1,0.]])))
SZ=[.20,.60,.98,1.38]
for z in SZ[1:]: bx('cshelf',.02,CW-.02,.014,CD-.045,z-.020,z,bev=.004)
# --- contents
P=lambda s,d,z:at(CB,(s,d,z)); GL='glassy'; oc=lambda pr,n=5:[tuple(p) for p in cat(pr,n)]
def glassware(name,prof,s,d,z,mat='cglass',seg=40,mod=None): pr=oc(prof); lathe(name,pr,mat,GL,seg,mod=mod,xf=P(s,d,z+.0008))
goblet=[(.0,.002),(.030,.002),(.031,.004),(.010,.008),(.005,.020),(.0045,.055),(.007,.064),(.024,.080),(.033,.105),(.034,.130),(.031,.150)]
decant=[(.0,.002),(.045,.002),(.052,.010),(.054,.050),(.050,.090),(.030,.118),(.014,.135),(.0125,.180),(.020,.190),(.012,.192),(.010,.196),(.020,.210),(.021,.226),(.010,.240),(0,.243)]
vase_=[(.0,.002),(.030,.002),(.032,.008),(.020,.018),(.032,.050),(.045,.095),(.040,.135),(.026,.165),(.030,.185),(.045,.205)]
cut=lambda th,t:1+.035*np.abs(cos(th*8))*np.clip((t-.1)*6,0,1)*np.clip((.65-t)*6,0,1)
for s,d in((.12,.20),(.21,.27),(.24,.14),(.33,.22),(.42,.27)): glassware('gob',goblet,s,d,1.38)
glassware('dec',decant,.74,.20,1.38,mod=cut); glassware('dec',decant,.88,.25,1.38,mod=cut); glassware('vas',vase_,1.05,.20,1.38,'vglass',mod=cut)
glassware('vas',vase_,.14,.22,.20,mod=cut); glassware('dec',decant,.28,.24,.20,'vglass',mod=cut); glassware('vas',[(r*1.35,z*1.15) for r,z in vase_],.47,.20,.20,mod=cut)
def dish(s,z,r,mat,lean=.20):       # china plate standing on edge against the back
    a=np.arange(72)/72*2*pi; pr=[(0,.0),(.60,.0),(.70,.05),(.86,.12),(1.,.17)]; V=[];U=[]
    for q,h in pr[1:]: k=1+.02*np.abs(cos(a*5))*(q>.8); V.append(np.c_[r*q*k*cos(a),r*q*k*sin(a),np.full(72,h*r)]); U.append(np.c_[.5+.49*q*cos(a),.5+.49*q*sin(a)])
    V=np.vstack([[[0,0,0]]]+V); U=np.vstack([[[.5,.5]]]+U); F=[[0,1+i,1+(i+1)%72] for i in range(72)]+[[1+j*72+i,1+(j+1)*72+i,1+(j+1)*72+(i+1)%72,1+j*72+(i+1)%72] for j in range(3) for i in range(72)]
    B=np.array([[1,0,0],[0,sin(-lean)*-1*-1,cos(lean)],[0,cos(lean),sin(lean)]]); B=np.c_[[1,0,0],[0,-sin(lean),cos(lean)],[0,cos(lean),sin(lean)]]; fl=np.linalg.det(CB[0]@B)<0; F=[f[::-1] for f in F] if fl else F
    make('dish',V,F,[U[i] for f in F for i in f],mat,X,angle=60,xf=at(CB,(s,.030+r*sin(lean)*1.0,z+r*cos(lean)),B)); tube('dishrim',W3(*at(CB,(s,.030+r*sin(lean),z+r*cos(lean)),B),np.c_[r*cos(a),r*sin(a),np.full(72,.172*r)]),.0011,'gilt',X,6,closed=True)
dish(.17,.98,.115,'plate'); dish(.42,.98,.095,'saucer'); dish(.90,.98,.125,'plate')
for s,d,k in((.29,.24,1.),(.55,.20,1.),(1.07,.22,1.25)):          # tea bowls and a lidded jar
    if k>1: lathe('jar',oc([(0,.001),(.034,.001),(.036,.006),(.050,.040),(.058,.080),(.050,.115),(.034,.130),(.036,.136),(.030,.146),(.010,.158),(.011,.168),(0,.174)]),'sugar',X,48,xf=P(s,d,.98))
    else: lathe('bowl',oc([(0,.002),(.018,.002),(.019,.008),(.034,.022),(.041,.045),(.043,.058)])+oc([(.041,.057),(.036,.040),(.022,.016),(0,.012)]),'cup',X,48,xf=P(s,d,.98))
Mbk=np.c_[[0,1.,0],[-1.,0,0],[0,0,1.]]
def cbooks(s0,s1,z,h0,h1,seed,fill=1.):
    """spines towards the room"""
    o=CB[0]@np.array([s0,CD-.075,z])+CB[1]; shelfrow(Mbk,o,s1-s0,h0,h1,.18,seed,fill=fill)
cbooks(.66,1.17,.60,.20,.30,301); cbooks(.62,1.17,.20,.21,.31,302,.92); cbooks(.05,.26,.60,.18,.25,303)
def pframe(s,d,z,w_,h_,mat='brass',lean=.16):
    B=np.c_[[1,0,0],[0,-sin(lean),cos(lean)],[0,cos(lean),sin(lean)]]; fr=at(CB,(s,d,z),B); q=[(-w_/2,.001,0),(w_/2,.001,0),(w_/2,h_,0),(-w_/2,h_,0)]; f0=[0,1,2,3] if np.linalg.det(fr[0])>0 else [3,2,1,0]
    uv=[(.12,.02),(.88,.02),(.88,.98),(.12,.98)]; make('pfpic',[(x*.86,y*.9+h_*.05,.002) for x,y,_ in q],[f0],[uv[i] for i in f0],'etching',X,smooth=False,xf=fr)
    for a_,b_ in((0,1),(1,2),(2,3),(3,0)): tube('pfr',W3(*fr,[q[a_],q[b_]]),.0065,mat,X,10)
    for x,y,_ in q: ball('pfb',(x,y,0),.0085,mat,X,fr,12)
pframe(.42,.20,.60,.13,.18); pframe(.70,.24,.98,.10,.135,'mahog')
# ================= carved study chair =================
# the opening view (light.py CAM, 1.25 m high) is what you see from this seat
CF_=(rotz(np.radians(144)),np.array([-3.525,-3.22,.0])); CK=X; WM='oak'
cb=lambda n,c,s,mat=WM,fr=CF_,**k: box(n,c,s,mat,CK,M=fr[0],o=fr[1],**k)
def ct(n,pts,r,mat=WM,fr=CF_,seg=12,k=8,**kw): p=cat(pts,k) if len(pts)>2 else np.array(pts,float); rr=r if np.ndim(r)==0 else np.interp(np.linspace(0,1,len(p)),np.linspace(0,1,len(r)),r); return tube(n,W3(*fr,p),rr,mat,CK,seg,**kw)
def cl(n,prof,p,mat=WM,fr=CF_,seg=28,**k): return lathe(n,prof,mat,CK,seg,xf=at(fr,p),**k)
SF,SB,SY0,SY1=.300,.250,-.275,.245         # half widths front/back, depth
fw=lambda y:SF+(SB-SF)*(y-SY0)/(SY1-SY0)
turn=[(0,0),(.013,0),(.016,.008),(.014,.020),(.018,.040),(.026,.075),(.030,.110),(.027,.150),(.020,.180),(.017,.192),(.025,.200),(.028,.208),(.025,.216),(.018,.224),(.019,.250),(.027,.285),(.029,.300),(.022,.316),(.030,.324),(.030,.335),(0,.335)]
armt=[(0,0),(.022,0),(.024,.010),(.016,.020),(.014,.030),(.021,.050),(.026,.080),(.022,.112),(.014,.140),(.013,.150),(.020,.158),(.021,.166),(.013,.176),(.016,.190),(.018,.205),(0,.205)]
for sg in(-1,1):
    x=sg*(SF-.030); cl('chl',turn,(x,SY0+.030,0)); cb('chb',(x,SY0+.030,.375),(.056,.056,.085),bev=.005,grain=2); cl('chrs',[(0,.007),(.006,.006),(.009,.002),(.016,.004),(.019,0)],(0,0,0),fr=comp(CF_,(np.array([[1,0,0],[0,0,-1],[0,1,0.]]),(x,SY0+.002,.378))),seg=20)
    cl('cha',armt,(sg*(SF-.026),SY0+.050,.418))
    ct('chrl',[(sg*(SB-.02),SY1+.085,0),(sg*(SB-.02),SY1+.035,.17),(sg*(SB-.02),SY1-.005,.34),(sg*(SB-.02),SY1,.46)],[.018,.021,.026,.028],sec=np.array([(-1,-1),(1,-1),(1,1),(-1,1)])*.86)
    ct('chst',[(sg*(SF-.030),SY0+.03,.205),(sg*(SF-.040),-.05,.205),(sg*(SB-.02),SY1+.028,.205)],[.010,.014,.017,.012,.017,.014,.010])
    # side rail
    a_=np.array([sg*(SF-.030),SY0+.05,.375]); b_=np.array([sg*(SB-.022),SY1,.375]); ang=np.arctan2(*(b_-a_)[:2]); cb('chsr',(0,0,0),(.034,np.linalg.norm(b_-a_),.078),fr=comp(CF_,(rotz(-ang),(a_+b_)/2)))
    ct('chsb',[a_+[sg*.017,0,-.030],b_+[sg*.017,0,-.030]],.006,seg=8)
cb('chfr',(0,SY0+.026,.375),(2*SF-.11,.034,.078)); cb('chbr',(0,SY1,.375),(2*SB-.09,.034,.078)); ct('chfb',[(-(SF-.055),SY0+.010,.345),(SF-.055,SY0+.010,.345)],.006,seg=8); ct('chsx',[(-(SF-.05),-.03,.205),(0,-.03,.205),(SF-.05,-.03,.205)],[.010,.015,.012,.021,.012,.015,.010])
sx=np.linspace(-1,1,60); extrude('chscal',[(x_*(SF-.06),.340) for x_ in(-1,1)]+[(x_*(SF-.06),.332-.030*np.exp(-(x_/.22)**2)-.014*np.abs(cos(x_*pi*1.5))) for x_ in sx[::-1]],-.009,.009,WM,CK,xf=comp(CF_,(np.array([[1,0,0],[0,0,-1],[0,1,0.]]),(0,SY0+.026,0))),bev=.003)
# buttoned seat: diamond tufts
def seat(u,v):
    a_=2*u-1; b_=2*v-1; y=SY0+.012+(SY1-SY0-.012)*v; e=np.clip(1-np.maximum(np.abs(a_),np.abs(b_))**7,0,1)**.45
    p_=(a_*2.55+b_*2.05)/1.; q_=(a_*2.55-b_*2.05); fd=lambda t:np.abs(t-np.round(t)); cr=np.exp(-(fd(p_)/.085)**1.3); cr2=np.exp(-(fd(q_)/.085)**1.3); bt=np.exp(-((fd(p_)**2+fd(q_)**2)/.030)); m_=np.clip((1-np.maximum(np.abs(a_),np.abs(b_)))/.16,0,1)
    z=.418+e*(.074+.012*(1-a_**2)*(1-b_**2))-m_*(.013*np.maximum(cr,cr2)+.026*bt)*1.; return a_*(fw(y)-.012+.010*np.sin(e*pi/2)-.010),y,z
grid('chseat',seat,120,110,'olive','cush',uv=lambda u,v:(u*.75,v*.65),xf=CF_,angle=180)
for i in range(-6,7):
    for j in range(-6,7):
        a_=(i+j)/2/2.55; b_=(i-j)/2/2.05
        if max(abs(a_),abs(b_))<.88: y=SY0+.012+(SY1-SY0-.012)*(b_+1)/2; z=.418+.074+.012*(1-a_**2)*(1-b_**2)-.0385*min(1,(1-max(abs(a_),abs(b_)))/.16); ball('chbt',(a_*(fw(y)-.012),y,z+.001),.0095,'olive',CK,CF_,14,.55)
nail=lambda p,fr=CF_,M=I3: lathe('nail',[(0,.0032),(.0028,.0026),(.0045,.001),(.0048,-.001)],'gold',CK,8,xf=comp(fr,(M,p)))
fN=np.array([[1,0,0],[0,0,-1],[0,1,0.]])
for x_ in np.linspace(-(SF-.02),SF-.02,30): nail((x_,SY0+.0135,.424),M=fN)
for sg in(-1,1):
    for t_ in np.linspace(.03,.97,26): y=SY0+(SY1-SY0)*t_; nail((sg*(fw(y)-.0135),y,.424),M=np.array([[0,0,sg],[sg,0,0],[0,1,0.]]) if True else I3)
# back, leaning
BF=comp(CF_,(rotx(-np.radians(9)),(0,SY1,.44))); bp=[(0,0),(.024,0),(.024,.055),(.018,.062),(.025,.070),(.018,.080),(.016,.110),(.022,.170),(.026,.215),(.021,.255),(.016,.275),(.026,.284),(.026,.293),(.018,.302),(.020,.330),(.024,.335),(.024,.62),(.018,.628),(.027,.640),(.027,.650),(.014,.660),(.012,.668),(.022,.680),(.029,.700),(.027,.718),(.017,.734),(.006,.741),(.0,.744)]
for sg in(-1,1): cl('chbp',bp,(sg*SB,0,0),fr=BF)
cb('chr1',(0,0,.045),(2*SB-.03,.026,.040),fr=BF); cb('chr2',(0,0,.180),(2*SB-.03,.028,.045),fr=BF); cb('chr3',(0,0,.560),(2*SB-.03,.028,.045),fr=BF)
sp=[(0,0),(.006,0),(.007,.010),(.012,.022),(.014,.036),(.009,.050),(.006,.056),(.011,.062),(.006,.068),(.008,.082),(.007,.096),(0,.096)]
for x_ in np.linspace(-.185,.185,6): cl('chsp',sp,(x_,0,.063),fr=BF,seg=16)
for sg in(-1,1): cb('chbs',(sg*.150,0,.370),(.036,.026,.340),fr=BF,grain=2); cl('chss',[(r_,z_*3.45) for r_,z_ in sp],(sg*.205,0,.200),fr=BF,seg=16)
def bpad(sd):
    def f(u,v): a_=2*u-1; b_=2*v-1; e=np.clip(1-np.maximum(np.abs(a_),np.abs(b_))**5,0,1)**.5; return a_*.133,sd*(.006+.024*e),.370+b_*.168
    return f
grid('chpad',bpad(-1),30,34,'olive',CK,uv=lambda u,v:(u*.35,v*.45),xf=BF,angle=180); grid('chpadb',bpad(1),12,12,'olive',CK,uv=lambda u,v:(u*.35,v*.45),xf=BF,angle=180,flip=True)
for t_ in np.linspace(-1,1,20):
    for q in(-1,1): nail((t_*.128,-.0135,.370+q*.163),BF,fN); nail((q*.128,-.0135,.370+t_*.163),BF,fN)
def crest(x,y,z):       # pierced, carved cresting
    ax=np.abs(x); top=.030+.075*np.exp(-(ax/.085)**2)+.026*np.exp(-((ax-.155)/.040)**2)-.012*np.exp(-((ax-.105)/.022)**2); d=np.maximum((z-top)*.75,-z-.006); d=np.maximum(d,ax-.232)
    hole=np.minimum(np.sqrt(((ax-.045)/1.5)**2+(z-.036)**2)-.0135,np.sqrt(((ax-.155)/1.7)**2+(z-.024)**2)-.0095); d=np.maximum(d,-hole); rel=.0035*np.cos(np.clip(np.abs(d)/.010,0,1)*pi)-.0035+.004*np.exp(-((np.sqrt(ax**2+(z-.066)**2)-.014)/.006)**2)+.005*np.exp(-(ax**2+(z-.066)**2)/.00005)
    q=np.stack([d+.006,np.abs(y)-(.012+rel)+.006]); return np.sqrt((np.maximum(q,0)**2).sum(0))+np.minimum(q.max(0),0)-.006
sdfmesh('chcrest',crest,(-.245,-.028,-.012),(.245,.028,.125),.0042,WM,CK,su=.5,xf=comp(BF,(I3,(0,0,.585))),keep=.5)
# arms and padded rests
for sg in(-1,1):
    ap=[np.array([sg*(SB-.004),SY1+.040,.700]),np.array([sg*(SB+.022),SY1-.07,.690]),np.array([sg*(SF+.004),-.06,.672]),np.array([sg*(SF-.004),SY0+.06,.655]),np.array([sg*(SF-.018),SY0-.012,.640])]
    ct('charm',ap,np.array([.018,.020,.021,.023,.024]),seg=14,up=(0,0,1)); th=np.linspace(-.5*pi,1.7*pi,30); r_=.026*np.exp(-(th+pi/2)*.10); ce=np.array([SY0-.006,.622])
    ct('chvol',np.c_[np.full(30,sg*(SF-.018)),ce[0]-r_*cos(th)*1.0,ce[1]+r_*sin(th)],np.tile([.020,.010],(30,1)) if False else .012,seg=10,k=1); cl('chvb',[(0,.026),(.010,.024),(.014,.018),(.014,-.018),(.010,-.024),(0,-.026)],(0,0,0),fr=comp(CF_,(roty(pi/2),(sg*(SF-.018),ce[0],ce[1]))),seg=20)
    pp=cat(ap,12)[8:36]; w_=np.clip(np.sin(np.linspace(.0,1,len(pp))*pi),0,1)**.35; tube('chapad',W3(*CF_,pp+[0,0,.020]),np.c_[.004+.027*w_,.002+.020*w_],'olive',CK,18,up=(0,0,1),uvs=(.12,.9))
    for i in range(2,len(pp)-2,1):
        for q in(-1,1): nail(pp[i]+[q*.0265,0,.012],M=np.array([[0,0,q],[q,0,0],[0,1,0.]]))
# ================= three-light ceiling lamp =================
PX,PY=-2.817,-1.965; PF=(I3,np.array([PX,PY,0.])); PB='brass'; LT=[]
pl=lambda n,prof,mat=PB,seg=48,**k: lathe(n,prof,mat,X,seg,xf=PF,**k)
pl('pcan',[(0,2.831),(.062,2.831),(.064,2.824),(.058,2.815),(.040,2.806),(.022,2.796),(.012,2.780),(.012,2.770),(0,2.770)]); pl('prod',[(.0065,2.775),(.0065,2.560)],seg=16)
for z in(2.70,2.62): pl('pring',[(0,z+.012),(.009,z+.010),(.013,z),(.009,z-.010),(0,z-.012)],seg=24)
pl('pbody',[(0,2.575),(.012,2.572),(.017,2.560),(.011,2.548),(.016,2.538),(.034,2.520),(.046,2.496),(.047,2.480),(.040,2.462),(.024,2.446),(.018,2.436),(.028,2.428),(.030,2.418),(.020,2.408),(.014,2.396),(.019,2.384),(.016,2.372),(.007,2.362),(.009,2.352),(.005,2.342),(0,2.338)],mod=lambda th,t:1+.035*np.abs(cos(th*6))*np.clip(1-np.abs(t-.36)/.12,0,1))
def tul(k,flip=False):
    def f(u,v):
        a_=-2*pi*u; t=1-v; r_=.027+.030*np.sin(np.clip(t/.55,0,1)*pi/2)+.034*np.clip((t-.45)/.55,0,1)**1.8; fr_=np.clip((t-.62)/.38,0,1)**1.5; r_=r_*(1+.13*fr_*cos(8*a_))+.0; z=-.125*t+.012*fr_*cos(8*a_)*-1; rr=r_-(.002 if flip else 0); return rr*cos(a_),rr*sin(a_),z
    return f
for i in range(3):
    a_=np.radians(100+120*i); fr=(rotz(a_),PF[1]); g=lambda P_:W3(*fr,[(x,0,z) for x,z in P_])
    tube('parm',cat(g([(.030,2.480),(.075,2.462),(.125,2.482),(.170,2.545),(.215,2.565),(.245,2.525),(.248,2.480)]),9),.0062,PB,X,12); th=np.linspace(0,3.2*pi,46); r_=.040*np.exp(-th*.20)
    tube('pscr',g(np.c_[.118+r_*cos(th+.5),2.545+r_*sin(th+.5)]),.0038,PB,X,8); r_=.028*np.exp(-th*.20); tube('pscr2',g(np.c_[.185-r_*cos(th),2.490+r_*sin(th)]),.0034,PB,X,8); tube('pleaf',cat(g([(.040,2.435),(.080,2.415),(.118,2.440),(.130,2.478)]),8),np.linspace(.0045,.002,25),PB,X,8)
    sfr=comp(fr,(roty(-.20),(.248,0,2.490))); lathe('pcup',[(0,.012),(.010,.010),(.014,.0),(.012,-.008),(.026,-.016),(.032,-.026),(.032,-.040),(.029,-.040),(.024,-.022),(0,-.018)],PB,X,32,xf=sfr)
    sh=at(sfr,(0,0,-.022)); grid('ptul',tul(0),96,22,'tulip','lamp',xf=sh,angle=180,flip=True); grid('ptuli',tul(0,True),96,22,'tulip','lamp',xf=sh,angle=180); lathe('pbulb',[(0,-.105),(.012,-.101),(.020,-.088),(.020,-.072),(.013,-.052),(.010,-.035),(0,-.035)],'tulip','lamp',20,xf=sh,vfun=lambda p,t:t*0+.52); LT.append((sh[0]@np.array([0,0,-.085])+sh[1]).tolist())
# ================= engine drawing on the empty end of the table =================
PLC=(rotz(np.radians(4)),np.array([-3.585,-1.945,T])); PWD,PHT=.56,.42; S='small'
def sheet(u,v):
    x=(u-.5)*PWD; y=(v-.5)*PHT; e=np.clip((np.abs(u-.5)-.40)/.10,0,1); fold=np.minimum(np.abs(u-1/3),np.abs(u-2/3)); return x-np.sign(x)*.004*e**2,y,.0012+.0013*np.exp(-(fold/.012)**1.4)+.0011*np.exp(-(np.abs(v-.5)/.014)**1.4)+(.016*e**2.2)*(.35+.65*np.where(u>.5,v,1-v))+.0005*(1+sin(u*13+v*7))
grid('plan',sheet,90,60,'plan',S,xf=PLC,angle=180); grid('planb',lambda u,v:(sheet(u,v)[0],sheet(u,v)[1],sheet(u,v)[2]-.0004),90,60,'planback',S,xf=PLC,angle=180,flip=True)
pf=lambda x,y,z,a=0:comp(PLC,(rotz(np.radians(a)),(x,y,z)))
def roll(x,y,a,L,r,z0): # rolled spare sheets
    fr=pf(x,y,z0+r,a); th=np.linspace(0,5.2*pi,90); rr=r*(1-.30*th/th[-1]); sec=np.c_[rr*cos(th),rr*sin(th)]
    for rs,mt,fl in((0,'planback',1),(-.0006,'plan',0)): grid('roll',lambda u,v:(L*(u-.5),np.interp(v,np.linspace(0,1,90),(rr+rs)*cos(th)),np.interp(v,np.linspace(0,1,90),(rr+rs)*sin(th))),6,90,mt,S,uv=lambda u,v:(u*.8+.1,v*.35+.02),xf=fr,angle=180,flip=bool(fl))
    for q in(-.18,.18): t2=np.arange(24)/24*2*pi; tube('ribbon',W3(*fr,np.c_[np.full(24,q*L),(r+.0006)*cos(t2),(r+.0006)*sin(t2)]),np.tile([.004,.0008],(24,1)) if False else .0014,'cover',S,6,closed=True)
roll(.02,.258,-2,.50,.020,.0004)
# boxwood scale, pencil, set square, dividers and a brass weight
fr=pf(.075,-.178,.0042,-3); extrude('scale',[(-.0155,0),(.0155,0),(.0135,.0035),(.0020,.0075),(-.0020,.0075),(-.0135,.0035)],-.15,.15,'oak_lt',S,xf=comp(fr,(np.c_[[0,1.,0],[0,0,1.],[1.,0,0]],(0,0,0))),bev=.0004,grain=2)
for i in range(31): box('tick',(-.145+i*.29/30,-.0118 if i%5 else -.0106,.0044),(.0005,.0030 if i%5 else .0052,.0010),'black',S,bev=0,M=fr[0],o=fr[1])
fr=pf(.155,-.060,.0072,38); a6=np.arange(6)/6*2*pi; hx=np.c_[cos(a6),sin(a6)]; Mx=lambda P_:W3(*fr,P_); tube('pencil',Mx([(-.080,0,0),(.066,0,0)]),.0037,'crust',S,sec=hx,angle=20); tube('pcone',Mx([(.066,0,0),(.082,0,-.001)]),[.0036,.0010],'edges',S,12); tube('plead',Mx([(.082,0,-.001),(.0865,0,-.0014)]),[.0010,.0002],'black',S,8); tube('pferr',Mx([(-.092,0,0),(-.080,0,0)]),.0039,'gold',S,14)
def setsq():       # pierced pear-wood 45 degree set square
    o_=[(0,0),(.150,0),(0,.150)]; i_=[(.022,.022),(.097,.022),(.022,.097)]; V=[(x,y,z) for z in(0,.0024) for x,y in o_+i_]; F=[]
    for k_ in range(3): n_=(k_+1)%3; F+=[[6+k_,6+n_,9+n_,9+k_],[k_,3+k_,3+n_,n_],[k_,n_,6+n_,6+k_],[3+k_,9+k_,9+n_,3+n_]]
    make('setsq',V,F,[(V[q][0]/.3+V[q][2]*3,V[q][1]/.6) for f in F for q in f],'oak_lt',S,smooth=False,xf=pf(-.262,-.188,.0042,7))
setsq()
fr=pf(.090,.085,.0060,-62); 
for sg in(-1,1): tube('divl',W3(*fr,[(0,sg*.002,0),(.040,sg*.008,0),(.075,sg*.014,-.0008)]),[.0034,.0030,.0024],'brass',S,10); tube('divs',W3(*fr,[(.075,sg*.014,-.0008),(.125,sg*.0225,-.0030)]),[.0019,.0004],'silver',S,8)
lathe('divh',[(0,.0045),(.0055,.004),(.0065,.001),(.0065,-.001),(.0055,-.004),(0,-.0045)],'brass',S,20,xf=fr); tube('divt',W3(*fr,[(-.016,0,0),(-.004,0,0)]),.0022,'brass',S,10)
lathe('weight',[(0,.0),(.021,0),(.0225,.002),(.0225,.018),(.020,.021),(.008,.023),(.005,.028),(.0085,.034),(.0085,.039),(.005,.043),(0,.044)],'gold',S,40,xf=pf(-.228,.168,.0052))
