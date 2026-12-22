"""Small numpy mesh kit on top of bpy."""
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector
R=np.random.default_rng(1)
OBJ=[]            # every created object
def rotz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def rotx(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c.item() if hasattr(c,'item') else c]],float)
def roty(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]],float)
def norm(v): v=np.asarray(v,float); return v/np.linalg.norm(v)
def make(name,V,F,UV,mat,grp,smooth=True,angle=40,xf=None):
    """UV: per loop list (flat) or per vertex array"""
    V=np.asarray(V,float)
    if xf is not None: M,o=xf; V=V@np.asarray(M).T+np.asarray(o)
    me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],[tuple(map(int,f)) for f in F])
    if len(me.polygons)!=len(F): raise ValueError(name)
    li=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',li); UV=np.asarray(UV,float)
    if len(UV)!=len(li) or len(UV)==len(V) and UV.shape[0]==len(V) and len(V)!=len(li): UV=UV[li]
    l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',UV.astype(np.float32).ravel())
    return finish(me,name,mat,grp,smooth,angle)
def finish(me,name,mat,grp,smooth=True,angle=40):
    ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob); ob['mat']=mat; ob['grp']=grp
    if smooth: me.shade_smooth(); me.set_sharp_from_angle(angle=np.radians(angle))
    else: me.shade_flat()
    OBJ.append(ob); return ob
def boxuv(me,su,sv,grain,off):
    """box projection in local coords. grain axis -> v"""
    n=np.empty(len(me.polygons)*3); me.polygons.foreach_get('normal',n); n=n.reshape(-1,3); uv=me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0]
    for p in me.polygons:
        a=int(np.argmax(np.abs(n[p.index]))); ax=[i for i in range(3) if i!=a]
        g=grain if grain in ax else ax[1]; o=[i for i in ax if i!=g][0]
        for l in p.loop_indices:
            c=me.vertices[me.loops[l].vertex_index].co; uv.data[l].uv=((c[o]+c[a]*.37)/su+off[0]+a*.31,c[g]/sv+off[1])
def box(name,c,s,mat,grp,bev=.003,seg=2,grain=None,M=None,o=(0,0,0),su=.55,sv=1.1,off=None):
    """box centred at local c with size s; world = M*local+o"""
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.); bmesh.ops.scale(bm,vec=Vector(s),verts=bm.verts)
    b=min(bev,min(s)*.45)
    if b>0: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=b,segments=seg,profile=.5,affect='EDGES',clamp_overlap=True)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    boxuv(me,su,sv,int(np.argmax(s)) if grain is None else grain,R.uniform(0,1,2) if off is None else off)
    T=Matrix.Translation(Vector(c)); 
    if M is not None: T=Matrix.Translation(Vector(o))@Matrix(np.asarray(M).tolist()).to_4x4()@T
    me.transform(T)
    if T.determinant()<0: me.flip_normals()
    return finish(me,name,mat,grp)
def lathe(name,prof,mat,grp,seg=64,mod=None,xf=None,uvw=(1,1),angle=50,vfun=None,flip=False):
    """prof: [(r,z)] ; mod(theta,t)->radius multiplier"""
    p=np.array(prof,float); n=len(p); inward=((p[1:,0]**2+p[:-1,0]**2+p[1:,0]*p[:-1,0])/3*np.diff(p[:,1])).sum()<0
    if inward: flip=not flip
    if xf is not None and np.linalg.det(np.asarray(xf[0]))<0: flip=not flip
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; t=d/d[-1]
    th=np.linspace(0,2*np.pi,seg+1); V=[];UV=[]
    for j in range(seg+1):
        k=np.ones(n) if mod is None else mod(th[j],t)
        r=p[:,0]*k; V.append(np.c_[r*np.cos(th[j]),r*np.sin(th[j]),p[:,1]]); UV.append(np.c_[np.full(n,j/seg*uvw[0]),(t if vfun is None else vfun(p,t))*uvw[1]])
    V=np.vstack(V); UV=np.vstack(UV); F=[]; L=[]
    for j in range(seg):
        for i in range(n-1):
            a,b,c,e=j*n+i,(j+1)*n+i,(j+1)*n+i+1,j*n+i+1
            f=[a,b,c,e]
            if p[i,0]<1e-7: f=[a,c,e]
            elif p[i+1,0]<1e-7: f=[a,b,c]
            if flip: f=f[::-1]
            L+=[UV[q] for q in f]; F.append([q%(seg*n) for q in f])
    return clean(make(name,V[:seg*n],F,L,mat,grp,angle=angle,xf=xf))
def clean(ob):
    bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(ob.data); bm.free(); return ob
def cat(P,n=8,closed=False):
    """catmull-rom resample"""
    P=np.array(P,float); m=len(P); out=[]
    idx=(lambda i:P[i%m]) if closed else (lambda i:P[min(max(i,0),m-1)] if 0<=i<m else (2*P[0]-P[1] if i<0 else 2*P[-1]-P[-2]))
    for i in range(m if closed else m-1):
        a,b,c,d=idx(i-1),idx(i),idx(i+1),idx(i+2)
        for k in range(n): t=k/n; out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    if not closed: out.append(P[-1])
    return np.array(out)
def frames(P,closed=False,up=None):
    n=len(P); T=np.array([(P[(i+1)%n]-P[i-1]) if closed else P[min(i+1,n-1)]-P[max(i-1,0)] for i in range(n)]); T/=np.linalg.norm(T,axis=1)[:,None]+1e-12
    N=[]; u=np.array([0,0,1.]) if up is None else np.array(up,float)
    if up is None and abs(T[0]@u)>.9: u=np.array([1.,0,0])
    for t in T: v=u-t*(t@u); v/=np.linalg.norm(v)+1e-12; N.append(v); u=v if up is None else np.array(up,float)
    N=np.array(N); return T,N,np.cross(T,N)
def tube(name,P,r,mat,grp,seg=12,closed=False,sec=None,up=None,xf=None,caps=True,uvs=(1,1),angle=60):
    """sweep circle/section along P. r: scalar, (n,), or (n,2) radii (side, up)"""
    P=np.asarray(P,float); n=len(P); T,N,B=frames(P,closed,up); r=np.broadcast_to(np.asarray(r,float).reshape(-1,1) if np.ndim(r)<2 else np.asarray(r,float),(n,1 if np.ndim(r)<2 else 2)); 
    if r.shape[1]==1: r=np.repeat(r,2,1)
    if sec is None: a=np.arange(seg)/seg*2*np.pi; sec=np.c_[np.cos(a),np.sin(a)]
    sec=np.asarray(sec,float); m=len(sec); V=np.vstack([P[i]+B[i]*(sec[:,:1]*r[i,0])+N[i]*(sec[:,1:]*r[i,1]) for i in range(n)])
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; L=np.r_[L,L[-1]]; F=[];U=[]
    for i in range(n if closed else n-1):
        for j in range(m):
            k=(j+1)%m; i2=(i+1)%n; F.append([i*m+j,i*m+k,i2*m+k,i2*m+j]); U+=[(j/m*uvs[0],L[i]*uvs[1]),((j+1)/m*uvs[0],L[i]*uvs[1]),((j+1)/m*uvs[0],L[i+1]*uvs[1]),(j/m*uvs[0],L[i+1]*uvs[1])]
    if caps and not closed:
        F.append(list(range(m))[::-1]); U+=[(.5+.02*x,.5+.02*y) for x,y in sec[::-1]]; F.append([(n-1)*m+j for j in range(m)]); U+=[(.5+.02*x,.5+.02*y) for x,y in sec]
    ob=make(name,V,F,U,mat,grp,angle=angle); c=V.reshape(n,m,3).mean(1); s=0                    # faces must look away from the path
    for i in range(n if closed else n-1): f=F[i*m]; s+=np.cross(V[f[1]]-V[f[0]],V[f[3]]-V[f[0]])@(V[list(f)].mean(0)-(c[i]+c[(i+1)%n])/2)
    if s<0: ob.data.flip_normals()
    if xf is not None:
        M,o=xf; ob.data.transform(Matrix.Translation(Vector(o))@Matrix(np.asarray(M).tolist()).to_4x4())
        if np.linalg.det(np.asarray(M))<0: ob.data.flip_normals()
    return ob
def grid(name,f,nu,nv,mat,grp,uv=None,xf=None,flip=False,angle=80,closeu=False):
    """f(u,v)->xyz arrays"""
    u,v=np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1),indexing='ij'); V=np.stack(np.broadcast_arrays(*f(u,v)),-1).reshape(-1,3); U=np.stack((u,v) if uv is None else uv(u,v),-1).reshape(-1,2)
    F=[];w=nv+1
    for i in range(nu):
        for j in range(nv): q=[i*w+j,(i+1)*w+j,(i+1)*w+j+1,i*w+j+1]; F.append(q[::-1] if flip else q)
    return make(name,V,F,U,mat,grp,angle=angle,xf=xf)
def extrude(name,poly,z0,z1,mat,grp,xf=None,bev=.003,seg=2,su=.55,sv=1.1,grain=1):
    """flat polygon (ccw, xy) extruded in z, bevelled"""
    bm=bmesh.new(); vs=[bm.verts.new((x,y,z0)) for x,y in poly]; f=bm.faces.new(vs); r=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(0,0,z1-z0),verts=[g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if bev: 
        es=[e for e in bm.edges if len(e.link_faces)==2 and abs(abs(e.link_faces[0].normal.z)-abs(e.link_faces[1].normal.z))>.5]; bmesh.ops.bevel(bm,geom=es,offset=bev,segments=seg,profile=.5,affect='EDGES',clamp_overlap=True)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); boxuv(me,su,sv,grain,R.uniform(0,1,2))
    if xf is not None:
        M,o=xf; me.transform(Matrix.Translation(Vector(o))@Matrix(np.asarray(M).tolist()).to_4x4())
        if np.linalg.det(np.asarray(M))<0: me.flip_normals()
    return finish(me,name,mat,grp)
def mould(name,prof,path,mat,grp,closed=False,up=(0,0,1),xf=None,su=.55,sv=1.1):
    """profile [(out,up)] swept with mitred corners; 'out' is to the right of the path direction"""
    P=np.array(path,float); n=len(P); prof=np.array(prof,float); m=len(prof); up=np.array(up,float); V=[]
    d=[norm(P[(i+1)%n]-P[i]) for i in range(n if closed else n-1)]
    for i in range(n):
        a=d[i-1] if (closed or i>0) else d[0]; b=d[i%len(d)] if (closed or i<n-1) else d[-1]
        na,nb=np.cross(a,up),np.cross(b,up); h=norm(na+nb); k=1/max(h@na,.2); V.append(P[i]+h*k*prof[:,:1]+up*prof[:,1:])
    V=np.vstack(V); F=[];U=[]; pd=np.r_[0,np.cumsum(np.hypot(*np.diff(np.vstack([prof,prof[:1]]),axis=0).T))]; o=R.uniform(0,1,2); L=0
    for i in range(n if closed else n-1):
        l=np.linalg.norm(P[(i+1)%n]-P[i])
        for j in range(m):
            k=(j+1)%m; i2=(i+1)%n; F.append([i*m+j,i2*m+j,i2*m+k,i*m+k][::-1]); U+=[(o[0]+pd[j]/su,o[1]+L/sv),(o[0]+pd[j]/su,o[1]+(L+l)/sv),(o[0]+pd[j+1]/su,o[1]+(L+l)/sv),(o[0]+pd[j+1]/su,o[1]+L/sv)][::-1]
        L+=l
    if not closed: 
        F.append(list(range(m))); U+=[tuple(o+q/su) for q in prof]; F.append([(n-1)*m+j for j in range(m)][::-1]); U+=[tuple(o+q/su) for q in prof[::-1]]
    ob=make(name,V,F,U,mat,grp,angle=35,xf=xf); bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bm.to_mesh(ob.data); bm.free(); ob.data.set_sharp_from_angle(angle=np.radians(35)); return ob
def sdfmesh(name,f,lo,hi,res,mat,grp,su=.8,xf=None,keep=.45):
    from skimage.measure import marching_cubes
    ax=[np.arange(l,h+res,res) for l,h in zip(lo,hi)]; X,Y,Z=np.meshgrid(*ax,indexing='ij'); D=f(X,Y,Z); v,t,_,_=marching_cubes(D,0,spacing=(res,)*3); v+=np.array(lo)
    for _ in range(2):                                    # project on the surface
        e=1e-3; q=[f(*(v+np.eye(3)[i]*e).T)-f(*(v-np.eye(3)[i]*e).T) for i in range(3)]; g=np.stack(q,-1)/(2*e); g/=np.linalg.norm(g,axis=1)[:,None]**2+1e-9; v-=g*np.clip(f(*v.T),-.004,.004)[:,None]
    ob=make(name,v,t[:,::-1],np.zeros((len(v),2)),mat,grp,angle=180); vol=sum((np.cross(v[a],v[b])@v[c]) for a,b,c in t[::50,::-1])
    if vol<0: ob.data.flip_normals()
    m=ob.modifiers.new('d','DECIMATE'); m.ratio=keep; dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); ob.modifiers.clear(); ob.data=me; me.shade_smooth()
    boxuv(me,su,su,2,(0,0))
    if xf is not None: M,o=xf; me.transform(Matrix.Translation(Vector(o))@Matrix(np.asarray(M).tolist()).to_4x4())
    return ob
