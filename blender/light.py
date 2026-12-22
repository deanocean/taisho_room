"""Cycles materials, light and camera"""
def img(n,data=False):
    i=bpy.data.images.load(os.path.join(TEX,n),check_existing=True); 
    i.alpha_mode='CHANNEL_PACKED'
    if data: i.colorspace_settings.name='Non-Color'
    return i
NODE={}; NEW={}
PANO=False; DAY=5.2; LAMP=1.
def build_mats(bake=False):
    for k,d in MATS.items():
        mt=bpy.data.materials.new(k); nt=mt.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; out=N('ShaderNodeOutputMaterial'); uv=N('ShaderNodeUVMap'); uv.uv_map='UVMap'
        def tex(n,data=False,rep=None):
            t=N('ShaderNodeTexImage'); t.image=img(n,data); 
            if rep: mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(*rep,1); L(uv.outputs[0],mp.inputs[0]); L(mp.outputs[0],t.inputs[0])
            else: L(uv.outputs[0],t.inputs[0])
            return t
        col=None; t=None
        if d['tex']:
            t=tex(d['tex']); mx=N('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; L(t.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(*d['col'],1); col=mx.outputs[2]
        if d.get('window') or d.get('emit'):
            e=N('ShaderNodeEmission'); L(col,e.inputs[0]); e.inputs[1].default_value=0
            lp=N('ShaderNodeLightPath'); ma=N('ShaderNodeMath'); ma.operation='MULTIPLY_ADD'; L(lp.outputs['Is Camera Ray'],ma.inputs[0]); L(ma.outputs[0],e.inputs[1]); NODE.setdefault(k if k in('rear','glass_door','tulip') else 'win' if d.get('window') else 'shade',[]).append(ma)
            if d.get('emit'): e.inputs[0].default_value=(1,.6,.2,1); warm=(1,.80,.55,1) if d.get('ceil') else (1,.70,.34,1); mu=N('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; L(col,mu.inputs[6]); mu.inputs[7].default_value=warm; L(mu.outputs[2],e.inputs[0])
            g=N('ShaderNodeBsdfPrincipled'); L(col,g.inputs['Base Color']) if d.get('emit') else g.inputs['Base Color'].__setattr__('default_value',(.02,.02,.02,1)); g.inputs['Roughness'].default_value=d['rough']; ad=N('ShaderNodeAddShader'); L(e.outputs[0],ad.inputs[0]); L(g.outputs[0],ad.inputs[1]); L(ad.outputs[0],out.inputs[0])
        elif d.get('glass'):
            g=N('ShaderNodeBsdfGlass'); g.inputs[0].default_value=(*d['col'],1); g.inputs['IOR'].default_value=1.02 if k in('lens','cglass') else 1.33; g.inputs['Roughness'].default_value=0
            if k in('lens','cglass'):
                tr=N('ShaderNodeBsdfTransparent'); gl=N('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.02; mx=N('ShaderNodeMixShader'); mx.inputs[0].default_value=.06; L(tr.outputs[0],mx.inputs[1]); L(gl.outputs[0],mx.inputs[2]); L(mx.outputs[0],out.inputs[0])
            else: L(g.outputs[0],out.inputs[0])
        else:
            b=N('ShaderNodeBsdfPrincipled'); 
            if col: L(col,b.inputs['Base Color'])
            else: b.inputs['Base Color'].default_value=(*d['col'],1)
            b.inputs['Roughness'].default_value=d['rough']; b.inputs['Metallic'].default_value=0 if bake else d['metal']
            if d['rt']: L(tex(d['rt'],True).outputs[0],b.inputs['Roughness'])
            if d['n'] and not bake: nm=N('ShaderNodeNormalMap'); nm.uv_map='UVMap'; nm.inputs[0].default_value=d['ns']; L(tex(d['n'],True,d.get('nrep')).outputs[0],nm.inputs[1]); L(nm.outputs[0],b.inputs['Normal'])
            if d.get('sheen'): b.inputs['Sheen Weight'].default_value=.6; b.inputs['Sheen Tint'].default_value=(*d['sheen'],1); b.inputs['Sheen Roughness'].default_value=.35; b.inputs['Specular IOR Level'].default_value=.1
            sh=b
            if d.get('trans'):
                tl=N('ShaderNodeBsdfTranslucent'); (L(col,tl.inputs[0]) if col else None); mx=N('ShaderNodeMixShader'); mx.inputs[0].default_value=d['trans']; L(b.outputs[0],mx.inputs[1]); L(tl.outputs[0],mx.inputs[2]); sh=mx
            if d.get('alpha') and not bake:
                tr=N('ShaderNodeBsdfTransparent'); mx=N('ShaderNodeMixShader'); L(t.outputs[1],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(sh.outputs[0],mx.inputs[2]); sh=mx
            L(sh.outputs[0],out.inputs[0])
        mt['key']=k; NEW[k]=mt
    for ob in OBJ:
        if ob.name.startswith('J_'):
            for i,o_ in enumerate(ob.data.materials): ob.data.materials[i]=NEW[o_['key']]
            if ob['grp'] in('glassy','lamp'): ob.visible_shadow=False
            continue
        ob.data.materials.clear(); ob.data.materials.append(NEW[ob['mat']])
        if MATS[ob['mat']].get('glass') : ob.visible_shadow=False
        if ob['mat'] in('shade','tulip'): ob.visible_shadow=False; 
LOBJ={}
def lights(day,lamp,ceil=0.):
    if not LOBJ:
        build_mats(globals().get('BAKE',False))
        for i,p in enumerate(LT):
            l=bpy.data.lights.new(f'ceil{i}','POINT'); l.shadow_soft_size=.03; l.color=(1,.76,.50); ob=bpy.data.objects.new(f'ceil{i}',l); ob.location=p; bpy.context.scene.collection.objects.link(ob); LOBJ[f'ceil{i}']=ob
        # opaque collar under the shade keeps the pool of light shaped like the photo
        for n,z,en in(('bulbA',.46,1.),('bulbB',.46,1.)):
            l=bpy.data.lights.new(n,'POINT'); l.shadow_soft_size=.028; l.color=(1,.70,.42); ob=bpy.data.objects.new(n,l); ob.location=(LX+(.05 if n=='bulbA' else -.05),LY,LZ+z); bpy.context.scene.collection.objects.link(ob); LOBJ[n]=ob
            nt=l.node_tree if l.use_nodes else None
        # shade as real occluder with partial transmission
        occ=lathe('occ',[(a-.006,b-.004) for a,b in SH][::-1],'plaster','none',32,mod=fac,xf=lo); mt=bpy.data.materials.new('occ'); nt=mt.node_tree; nt.nodes.clear(); N=nt.nodes.new; o_=N('ShaderNodeOutputMaterial'); tr=N('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.16,.13,.09,1); df=N('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value=(.8,.7,.5,1); mx=N('ShaderNodeMixShader'); mx.inputs[0].default_value=.4; nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(df.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o_.inputs[0]); occ.data.materials.clear(); occ.data.materials.append(mt); occ.visible_camera=False; occ.visible_glossy=False
        w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.node_tree.nodes['Background'].inputs[1].default_value=0
    def st(e,cam,oth): e.inputs[1].default_value=cam-oth; e.inputs[2].default_value=oth
    for e in NODE['win']: st(e,(DAY if PANO else 2.3)*day,DAY*day)
    for e in NODE['rear']: st(e,2*day,DAY*4*day)
    for e in NODE['shade']: st(e,1.5*lamp,2.*lamp)
    for n in('bulbA','bulbB'): LOBJ[n].data.energy=5.*lamp; LOBJ[n].hide_render=lamp==0
    for e in NODE['glass_door']: st(e,.62*day,.62*day)
    for e in NODE['tulip']: st(e,2.6*ceil,1.5*ceil)
    for i in range(len(LT)): LOBJ[f'ceil{i}'].data.energy=9.*ceil; LOBJ[f'ceil{i}'].hide_render=ceil==0
def cycles(spp,denoise=True):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=denoise; c.max_bounces=8; c.diffuse_bounces=5; c.glossy_bounces=4; c.transmission_bounces=8; c.transparent_max_bounces=12; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4; c.use_light_tree=True
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.25
CAM=np.array([-3.63056794,-3.36474017,1.25]); YAW,PITCH,FPX=np.radians(54),np.radians(7.98),1213
def photo_camera(scale=100,dof=True):
    s=bpy.context.scene; c=bpy.data.cameras.new('cam'); o=bpy.data.objects.new('cam',c); s.collection.objects.link(o); s.camera=o; c.sensor_width=36; c.lens=36*FPX/1248; c.clip_start=.02
    o.location=CAM; o.rotation_euler=(pi/2-PITCH,0,YAW-pi/2); s.render.resolution_x=1248; s.render.resolution_y=832; s.render.resolution_percentage=scale
    c.dof.use_dof=dof; c.dof.focus_distance=1.9; c.dof.aperture_fstop=7.
