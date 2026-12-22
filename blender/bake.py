"""python bake.py GROUP LIGHT SPP|export|pano  -- lightmaps (irradiance/pi), geometry and reflection panoramas"""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); BAKE=True
exec(open(os.path.join(HERE,'scene.py')).read().replace('__file__','HERE+"/x"')); exec(open(os.path.join(HERE,'light.py')).read())
import time
OUT=os.path.join(HERE,'..','assets'); RAW=os.environ.get('RAW',os.path.join(HERE,'raw')); os.makedirs(RAW,exist_ok=True)
SIZE=dict(room=(3072,3072),furn=(3072,3072),cloth=(1024,1024),books=(2048,2048),small=(3072,3072),top=(2048,760),extra=(2048,2048),cush=(640,640))
GRP=[*SIZE,'win','lamp','glassy','pend']; BL=f'{RAW}/scene.blend'
def prep():
    """join every group, unwrap it for light maps and freeze the result: later steps all read this file"""
    global OBJ; build_mats(True); keep=[]
    for g in GRP:
        obs=[o for o in OBJ if o['grp']==g]; OBJ=[o for o in OBJ if o['grp']!=g]; bpy.ops.object.select_all(action='DESELECT')
        for o in obs: o.select_set(True)
        bpy.context.view_layer.objects.active=obs[0]
        if len(obs)>1: bpy.ops.object.join()
        ob=bpy.context.view_layer.objects.active; ob.name='J_'+g; ob['grp']=g; keep.append(ob)
        if g in SIZE:
            me=ob.data; b=uvs(me,'UVMap').ravel(); me.uv_layers.new(name='LM').data.foreach_set('uv',b); me.uv_layers.active=me.uv_layers['LM']
            if g not in('top','cush'):
                bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
                if g=='cloth': bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=False,margin=.006,scale=True)
                else: bpy.ops.uv.smart_project(angle_limit=np.radians(66),island_margin=2.2/SIZE[g][0],margin_method='FRACTION',area_weight=.3,scale_to_bounds=False)
                bpy.ops.object.mode_set(mode='OBJECT')
        print('PREP',g)
    bpy.data.libraries.write(BL,set(keep))
def frozen():
    global OBJ
    for o in list(OBJ): bpy.data.objects.remove(o)
    with bpy.data.libraries.load(BL) as (src,dst): dst.objects=[n for n in src.objects if n.startswith('J_')]
    OBJ=geo.OBJ=list(dst.objects)
    for o in OBJ: bpy.context.scene.collection.objects.link(o)
def joined(g): 
    ob=next(o for o in OBJ if o['grp']==g); bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob
    if g in SIZE: ob.data.uv_layers.active=ob.data.uv_layers['LM']
    return ob
def uvs(me,n): a=np.empty(len(me.loops)*2,np.float32); me.uv_layers[n].data.foreach_get('uv',a); return a.reshape(-1,2)
def bake(g,light,spp):
    W,H_=SIZE[g]; lights(*(float(light==q) for q in('day','lamp','ceil'))); cycles(spp,False); s=bpy.context.scene; s.cycles.use_adaptive_sampling=False; s.cycles.sample_clamp_indirect=3; s.cycles.diffuse_bounces=6
    ob=joined(g); im=bpy.data.images.new('b',W,H_,alpha=True,float_buffer=True)
    for mt in ob.data.materials: n=mt.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; mt.node_tree.nodes.active=n
    s.render.bake.use_pass_direct=True; s.render.bake.use_pass_indirect=True; s.render.bake.use_pass_color=False; s.render.bake.margin=0; s.render.bake.use_clear=True
    t=time.time(); bpy.ops.object.bake(type='DIFFUSE',margin=0,uv_layer='LM'); a=np.empty(W*H_*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(H_,W,4); np.save(f'{RAW}/{g}_{light}.npy',a.astype(np.float16)); print('BAKED',g,light,time.time()-t,a[...,:3][a[...,3]>.5].mean(0),np.percentile(a[...,:3],[50,99,99.9]),(a[...,3]>.5).mean())
def export():
    build_mats(True)
    import struct; blob=bytearray(); idx=[]
    for g in('room','furn','extra','cush','books','cloth','small','top','win','lamp','glassy','pend'):
        ob=joined(g); me=ob.data; me.calc_loop_triangles(); nT=len(me.loop_triangles); tri=np.empty(nT*3,np.int32); me.loop_triangles.foreach_get('loops',tri); tri=tri.reshape(-1,3); mi=np.empty(nT,np.int32); me.loop_triangles.foreach_get('material_index',mi)
        vi=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); P=co.reshape(-1,3)[vi]; N=np.empty(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',N); N=N.reshape(-1,3); U=uvs(me,'UVMap'); L=uvs(me,'LM') if g in SIZE else U*0
        for k,mt in enumerate(me.materials):
            t=tri[mi==k]
            if not len(t): continue
            key=mt['key']; used,inv=np.unique(t,return_inverse=True); rec=np.zeros(len(used),[('p','<f4',3),('n','i1',4),('u','<f4',2),('l','<u2',2)]); rec['p']=P[used]; rec['n'][:,:3]=np.round(N[used]*127); rec['u']=U[used]; rec['l']=np.round(np.clip(L[used],0,1)*65535)
            un,i2=np.unique(rec,return_inverse=True); ix=i2.reshape(-1)[inv.reshape(-1)]; 
            # keep first-use order for cache friendliness
            _,fi=np.unique(ix,return_index=True); order=ix[np.sort(fi)]; rm=np.empty(len(un),np.int64); rm[order]=np.arange(len(order)); un=un[order]; ix=rm[ix]
            it='<u4' if len(un)>65535 else '<u2'; e=dict(g=g,m=key,nv=len(un),ni=len(ix),i32=int(it=='<u4'),o=len(blob)); blob+=un.tobytes(); ib=ix.astype(it).tobytes(); blob+=ib+b'\0'*(-len(ib)%4); idx.append(e)
    open(f'{OUT}/scene.bin','wb').write(blob); json.dump(dict(stride=28,parts=idx,mats=MATS,cam=dict(pos=CAM.tolist(),yaw=float(YAW),pitch=float(PITCH),f=FPX),lamp=[LX,LY,LZ],ceil=[PX,PY,2.42],pivot=list(PV),cup=[-2.875,-1.880,T+.066],room=[X0,Y0,0,0,.35,H]),open(f'{OUT}/scene.json','w')); print('EXPORT',len(blob)/1e6,sum(e['ni'] for e in idx)//3,len(idx))
def pano(spp=48):
    s=bpy.context.scene
    for o in OBJ:
        if o['grp'] in('small','glassy','top'): o.hide_render=True
    c=bpy.data.cameras.new('p'); c.type='PANO'; c.panorama_type='EQUIRECTANGULAR'; o=bpy.data.objects.new('p',c); s.collection.objects.link(o); s.camera=o; o.location=(-2.55,-1.95,1.0); o.rotation_euler=(pi/2,0,0); s.render.resolution_x,s.render.resolution_y=1024,512; s.render.resolution_percentage=100; s.view_settings.view_transform='Raw'; s.render.image_settings.file_format='OPEN_EXR'; global PANO; PANO=True
    for l in('day','lamp','ceil'):
        lights(*(float(l==q) for q in('day','lamp','ceil'))); cycles(spp); s.view_settings.view_transform='Raw'; s.view_settings.look='None'; s.view_settings.exposure=0; s.render.filepath=f'{RAW}/pano_{l}.exr'; bpy.ops.render.render(write_still=True); im=bpy.data.images.load(s.render.filepath); a=np.empty(1024*512*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(512,1024,4)[...,:3]; np.save(f'{RAW}/pano_{l}.npy',a); print('PANO',l,a.mean((0,1)),a.max())
a=sys.argv[1:]
if a[0]!='prep': frozen()
if a[0]=='prep': prep()
elif a[0]=='export': export()
elif a[0]=='pano': pano(int(a[1]))
else:
    if len(a)>3: k=float(a[3]); SIZE[a[0]]=tuple(int(v*k) for v in SIZE[a[0]])
    bake(a[0],a[1],int(a[2]))
