"""python render.py out.png [scale%] [spp] [day] [lamp] [x,y,z,tx,ty,tz,lens] [ceiling lamp]  — path-traced still from the photo's viewpoint"""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(HERE,'scene.py')).read().replace('__file__','HERE+"/x"'))
exec(open(os.path.join(HERE,'light.py')).read())
if __name__=='__main__':
    a=sys.argv[1:]; sc=int(a[1]) if len(a)>1 else 100; spp=int(a[2]) if len(a)>2 else 64
    lights(float(a[3]) if len(a)>3 else 1,float(a[4]) if len(a)>4 else 1,float(a[6]) if len(a)>6 else 1); cycles(spp); photo_camera(sc)
    if len(a)>5:  # x,y,z,tx,ty,tz,lens
        v=list(map(float,a[5].split(','))); c=bpy.context.scene.camera; c.location=v[:3]; c.rotation_euler=(Vector(v[3:6])-Vector(v[:3])).to_track_quat('-Z','Y').to_euler(); c.data.lens=v[6]; c.data.dof.use_dof=False
    bpy.context.scene.render.filepath=os.path.abspath(a[0]); bpy.ops.render.render(write_still=True)
