"""python post.py  -- fill, denoise (Blender's own OIDN compositor node) and encode the baked light"""
import bpy, numpy as np, os, json, sys, cv2
ONLY=sys.argv[1:]
HERE=os.path.dirname(os.path.abspath(__file__)); RAW=os.environ.get('RAW',HERE+'/raw'); OUT=HERE+'/../assets/light'; os.makedirs(OUT,exist_ok=True)
from PIL import Image
def denoise(a):
    h,w=a.shape[:2]; bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; im=bpy.data.images.new('i',w,h,float_buffer=True,alpha=True); im.pixels.foreach_set(np.dstack([a,np.ones((h,w))]).astype(np.float32).ravel()); im.update(); p=os.path.join(RAW,'_t.exr'); im.filepath_raw=p; im.file_format='OPEN_EXR'; im.save(); im=bpy.data.images.load(p)
    g=bpy.data.node_groups.new('c','CompositorNodeTree'); s.compositing_node_group=g; g.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); i=g.nodes.new('CompositorNodeImage'); i.image=im; d=g.nodes.new('CompositorNodeDenoise'); o=g.nodes.new('NodeGroupOutput'); g.links.new(i.outputs[0],d.inputs[0]); g.links.new(d.outputs[0],o.inputs[0])
    c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera=c; s.render.engine='CYCLES'; s.cycles.samples=1; s.render.compositor_device='CPU'; s.render.use_compositing=True; s.render.resolution_x,s.render.resolution_y=w,h; s.render.resolution_percentage=100; s.view_settings.view_transform='Raw'; s.render.image_settings.file_format='OPEN_EXR'; s.render.filepath=os.path.join(RAW,'_o.exr'); bpy.ops.render.render(write_still=True); r=bpy.data.images.load(s.render.filepath); b=np.empty(w*h*4,np.float32); r.pixels.foreach_get(b); return b.reshape(h,w,4)[...,:3]
def fill(a,m):
    """push-pull: smooth colours outside the islands, so the denoiser sees no false texture"""
    if min(m.shape)<2: return a
    h,w=m.shape; ph,pw=h+h%2,w+w%2; A=np.zeros((ph,pw,3),np.float32); M=np.zeros((ph,pw),np.float32); A[:h,:w]=a*m[...,None]; M[:h,:w]=m
    s4=lambda x:x[::2,::2]+x[1::2,::2]+x[::2,1::2]+x[1::2,1::2]; W=s4(M); L=fill(s4(A)/np.maximum(W,1e-6)[...,None],(W>0).astype(np.float32))
    U=cv2.resize(L,(pw,ph),interpolation=cv2.INTER_LINEAR)[:h,:w]; U=U.reshape(h,w,3); return np.where(m[...,None]>0,a,U)
enc=lambda x:np.where(x<=.0031308,12.92*x,1.055*np.maximum(x,1e-9)**(1/2.4)-.055)
def main():
    sc={}
    for l in('day','lamp','ceil'):
        for g in('room','furn','books','cloth','small','top','extra','cush'):
            a=np.load(f'{RAW}/{g}_{l}.npy').astype(np.float32); m=a[...,3]>.5; a=np.nan_to_num(a[...,:3]); a=fill(np.minimum(a,12),m.astype(np.float32)); n=np.abs(np.diff(a,axis=0)).mean(); b=np.maximum(denoise(a),0); b=fill(b,m.astype(np.float32)); print(g,l,'noise',n,np.abs(np.diff(b,axis=0)).mean(),'mean',a[m].mean(),b[m].mean())
            k=float(np.percentile(b[m],99.985)); sc[f'{g}_{l}']=k; e=enc(np.clip(b/k,0,1)); Image.fromarray((e[::-1]*255+.5).astype(np.uint8)).save(f'{OUT}/{g}_{l}.webp',quality=88,method=5)
        a=np.load(f'{RAW}/pano_{l}.npy'); k=float(min(a.max(),6)); sc['pano_'+l]=k; Image.fromarray((enc(np.roll(np.clip(a[::-1]/k,0,1),-a.shape[1]//4,1))*255+.5).astype(np.uint8)).save(f'{OUT}/pano_{l}.webp',quality=90,method=5)
    json.dump(sc,open(OUT+'/scale.json','w'),indent=0)
main()
