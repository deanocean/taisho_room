import * as T from './lib/three.module.min.js';
const $=s=>document.querySelector(s), A='./assets/', q=new URLSearchParams(location.search);
const still=matchMedia('(prefers-reduced-motion:reduce)').matches||q.has('still');
const canvas=$('#view');

// ---------- loading, with real byte progress ----------
let got=0; const EXPECT=44.2e6;
const tick=n=>{got+=n;$('#bar').style.width=Math.min(98,got/EXPECT*100)+'%'};
async function bytes(u){const r=await fetch(u);if(!r.ok)throw Error(u+' '+r.status);
  const rd=r.body.getReader(),c=[];let n=0;for(;;){const{done,value}=await rd.read();if(done)break;c.push(value);n+=value.length;tick(value.length)}
  const o=new Uint8Array(n);n=0;for(const x of c){o.set(x,n);n+=x.length}return o}
const json=async u=>JSON.parse(new TextDecoder().decode(await bytes(u)));
const image=async u=>{const t=/webp$/.test(u)?'image/webp':'image/jpeg';return createImageBitmap(new Blob([await bytes(u)],{type:t}),{imageOrientation:'flipY',premultiplyAlpha:'none',colorSpaceConversion:'none'})};
const texs={};
function tex(u,{srgb=true,repeat=true,ch=0}={}){const k=u+srgb+ch;return texs[k]??=image(u).then(i=>{const t=new T.Texture(i);t.flipY=false;t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace;if(repeat)t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=Math.min(8,R.capabilities.getMaxAnisotropy());t.channel=ch;t.needsUpdate=true;return t})}

let R;try{R=new T.WebGLRenderer({canvas,antialias:false,powerPreference:'high-performance'})}catch(e){$('#msg').textContent='這個瀏覽器無法開啟 WebGL，請換用最新版的 Chrome、Edge、Safari 或 Firefox。';throw e}
R.toneMapping=T.NoToneMapping;R.outputColorSpace=T.LinearSRGBColorSpace;R.autoClear=true;R.info.autoReset=false;
const scene=new T.Scene(),root=new T.Group();root.rotation.x=-Math.PI/2;scene.add(root);scene.background=new T.Color(0x000000);
const V=(x,y,z)=>new T.Vector3(x,z,-y);                 // room metres (z up) -> three

// ---------- light state, shared by every material ----------
const U={uDay:{value:new T.Color(1,1,1)},uLamp:{value:1},uCeil:{value:1},envB:{value:null},envC:{value:null},kA:{value:1},kB:{value:1},kC:{value:1},bMin:{value:new T.Vector3()},bMax:{value:new T.Vector3()},probe:{value:V(-2.55,-1.95,1.0)},tRefl:{value:null},mRefl:{value:new T.Matrix4()}};
const HEAD=`uniform vec3 uDay;uniform float uLamp,uCeil,kA,kB,kC;uniform sampler2D envB,envC;uniform vec3 bMin,bMax,probe;varying vec3 vW;vec3 gA=vec3(.35),gB=vec3(.35),gC=vec3(.35);
#ifdef LM2
uniform sampler2D lmB,lmC;uniform float lkA,lkB,lkC;
#endif
#ifdef PLANAR
uniform sampler2D tRefl;uniform mat4 mRefl;
#endif
float occ(vec3 l,float r){return clamp(pow(dot(l,vec3(.33))/r,.6),0.02,1.);}
`;
function patch(m,extra={}){
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,U,extra.u||{});
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vW;').replace('#include <project_vertex>','#include <project_vertex>\nvW=(modelMatrix*vec4(transformed,1.)).xyz;');
    let env=T.ShaderChunk.envmap_physical_pars_fragment
      .replace(/return PI \* envMapColor\.rgb \* envMapIntensity;/,'return vec3(0.);')           // diffuse light is all in the baked maps
      .replace(/vec4 envMapColor = textureCubeUV\(\s*envMap,\s*envMapRotation \* reflectVec,\s*roughness\s*\);\s*return envMapColor\.rgb \* envMapIntensity;/,`
        vec3 iv=1./reflectVec,a=(bMax-vW)*iv,b=(bMin-vW)*iv,mx=max(a,b);float d=max(min(mx.x,min(mx.y,mx.z)),.0);
        vec3 pv=normalize(vW+reflectVec*d-probe);
        vec3 eA=textureCubeUV(envMap,pv,roughness).rgb*kA*uDay*max(occ(gA,.16),metalness*.55),eB=textureCubeUV(envB,pv,roughness).rgb*kB*uLamp*max(occ(gB,.05),metalness*.35),eC=textureCubeUV(envC,pv,roughness).rgb*kC*uCeil*max(occ(gC,.10),metalness*.45);
        #ifdef PLANAR
          vec4 p=mRefl*vec4(vW,1.);vec3 wn=inverseTransformDirection(normal,viewMatrix);vec2 c=p.xy/p.w+wn.xz*.05;vec3 r=vec3(0.);float l=1.2+roughness*6.,w=0.;
          for(int i=-3;i<=3;i++){float g=exp(-float(i*i)*.16);r+=g*textureLod(tRefl,c+vec2(0.,float(i)*.011*roughness/.36),l).rgb;w+=g;}
          return r/w*envMapIntensity;
        #endif
        return (eA+eB+eC)*envMapIntensity;`);
    if(!env.includes('mx.x')||!env.includes('return vec3(0.);')||!T.ShaderChunk.lights_fragment_maps.includes('vec3 lightMapIrradiance = lightMapTexel.rgb'))console.warn('env patch missed');
    s.fragmentShader=HEAD+s.fragmentShader.replace('#include <envmap_physical_pars_fragment>',env)
      .replace('#include <lights_fragment_maps>',T.ShaderChunk.lights_fragment_maps.replace(/vec3 lightMapIrradiance = lightMapTexel\.rgb \* lightMapIntensity;/,`
        gA=lightMapTexel.rgb*lkA;gB=texture2D(lmB,vLightMapUv).rgb*lkB;gC=texture2D(lmC,vLightMapUv).rgb*lkC;vec3 lightMapIrradiance=(gA*uDay+gB*uLamp+gC*uCeil)*PI;`))
      .replace('#include <opaque_fragment>',(extra.frag||'')+'\n#include <opaque_fragment>');
  };
  m.customProgramCacheKey=()=>JSON.stringify(m.defines||{})+(extra.frag||'')+'v2';return m}

// ---------- build ----------
let pend=new T.Group(),top,steam,lampMesh,winMats=[],shadeMat,tulipMat,tulipMesh,hit=[];
async function build(){
  const [S,sc,bin]=await Promise.all([json(A+'scene.json'),json(A+'light/scale.json'),bytes(A+'scene.bin')]);
  const [x0,y0,x1,z0,y1,z1]=[S.room[0],S.room[1],S.room[2],S.room[3],S.room[4],S.room[5]];
  U.bMin.value.set(x0,0,-y1);U.bMax.value.set(x1,z1,-y0);U.kA.value=sc.pano_day;U.kB.value=sc.pano_lamp;U.kC.value=sc.pano_ceil;
  const pm=new T.PMREMGenerator(R),env=async n=>{const t=await tex(A+`light/pano_${n}.webp`,{repeat:false});t.mapping=T.EquirectangularReflectionMapping;return pm.fromEquirectangular(t).texture};
  const envA=await env('day');U.envB.value=await env('lamp');U.envC.value=await env('ceil');
  const M=S.mats,buf=bin.buffer;
  const mats=async(k,g)=>{const d=M[k],col=new T.Color(...d.col),L=['room','furn','books','cloth','small','top','extra','cush'].includes(g);
    const map=d.tex?await tex(A+'tex/'+d.tex):null;
    if(d.window){const m=new T.MeshBasicMaterial({map,color:col});m.userData.base=col.clone().multiplyScalar(d.k??(k==='rear'?2:2.5));winMats.push(m);return m}
    if(d.ceil){tulipMat=new T.MeshBasicMaterial({map,color:col});return tulipMat}
    if(d.emit){shadeMat=new T.MeshBasicMaterial({map,color:col});return shadeMat}
    const o={color:col,roughness:d.rough,metalness:d.metal,envMap:envA,map};
    if(d.n){o.normalMap=await tex(A+'tex/'+d.n,{srgb:false});if(d.nrep){o.normalMap=o.normalMap.clone();o.normalMap.repeat.set(...d.nrep);o.normalMap.needsUpdate=true}o.normalScale=new T.Vector2(d.ns,d.ns)}
    if(d.rt)o.roughnessMap=await tex(A+'tex/'+d.rt,{srgb:false});
    const x={u:{},frag:''};let def={};
    if(L){o.lightMap=await tex(A+`light/${g}_day.webp`,{repeat:false,ch:1});x.u.lmB={value:await tex(A+`light/${g}_lamp.webp`,{repeat:false,ch:1})};x.u.lkA={value:sc[g+'_day']};x.u.lkB={value:sc[g+'_lamp']};x.u.lmC={value:await tex(A+`light/${g}_ceil.webp`,{repeat:false,ch:1})};x.u.lkC={value:sc[g+'_ceil']};def.LM2=1}
    if(d.two||g==='cloth')o.side=T.DoubleSide;
    if(d.alpha){o.transparent=true;o.depthWrite=false}
    if(d.glass){o.color=new T.Color(0,0,0);o.transparent=true;o.blending=T.AdditiveBlending;o.depthWrite=false;o.side=T.DoubleSide}
    if(d.sheen)x.frag=`{float f=pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),2.6);outgoingLight+=(gA*uDay+gB*uLamp+gC*uCeil)*vec3(${d.sheen.join(',')})*f*.42;}`;
    if(d.opaque)o.alphaTest=0;
    const m=new T.MeshStandardMaterial(o);if(g==='top')def.PLANAR=1;m.defines={...m.defines,...def};if(d.opaque)x.frag+='diffuseColor.a=1.;';return patch(m,x)};
  for(const p of S.parts){
    const g=new T.BufferGeometry(),ib=new T.InterleavedBuffer(new Float32Array(buf,p.o,p.nv*7),7),ibb=new T.InterleavedBuffer(new Int8Array(buf,p.o,p.nv*28),28),ibs=new T.InterleavedBuffer(new Uint16Array(buf,p.o,p.nv*14),14);
    g.setAttribute('position',new T.InterleavedBufferAttribute(ib,3,0));g.setAttribute('normal',new T.InterleavedBufferAttribute(ibb,3,12,true));g.setAttribute('uv',new T.InterleavedBufferAttribute(ib,2,4));g.setAttribute('uv1',new T.InterleavedBufferAttribute(ibs,2,12,true));
    const io=p.o+p.nv*28;g.setIndex(new T.BufferAttribute(p.i32?new Uint32Array(buf,io,p.ni):new Uint16Array(buf,io,p.ni),1));
    const d=M[p.m],m=new T.Mesh(g,await mats(p.m,p.g));m.name=p.g+':'+p.m;m.matrixAutoUpdate=false;
    if(p.g==='pend'){const v=S.pivot;m.position.set(-v[0],-v[1],-v[2]);m.updateMatrix();pend.position.set(...v);pend.add(m);continue}
    if(p.g==='top')top=m;if(d.alpha)m.renderOrder=2;
    if(d.glass){m.renderOrder=5;if(p.m==='vglass'||p.m==='water'){            // absorption pass: tint what is behind the glass
      const a=new T.Mesh(g,new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.MultiplyBlending,premultipliedAlpha:true,uniforms:{c:{value:p.m==='water'?new T.Color(.97,.95,.88):new T.Color(.96,.80,.47)}},vertexShader:'varying vec3 n,v;void main(){vec4 p=modelViewMatrix*vec4(position,1.);n=normalMatrix*normal;v=-p.xyz;gl_Position=projectionMatrix*p;}',fragmentShader:'uniform vec3 c;varying vec3 n,v;void main(){float k=abs(dot(normalize(n),normalize(v)));gl_FragColor=vec4(pow(c,vec3(.55/max(k,.16))),1.);}'}));a.renderOrder=4;a.matrixAutoUpdate=false;root.add(a)}}
    root.add(m);if(!d.glass)hit.push(m);if(p.m==='shade')lampMesh=m;if(p.m==='tulip')tulipMesh=m}
  root.add(pend);
  // steam
  steam=new T.Mesh(new T.PlaneGeometry(.12,.24).translate(0,.115,0),new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{t:{value:0},l:{value:1}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
   fragmentShader:`varying vec2 u;uniform float t,l;float h(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
   float w(vec2 p,float s){float y=p.y;p.x+=(n(vec2(y*3.-t*.35,s))-.5)*.55*y+(n(vec2(y*9.-t*.7,s+4.))-.5)*.16*y;float r=abs(n(vec2(p.x*7.+s,y*2.6-t*.42))-.5)*2.;float e=smoothstep(.16+.24*y,.0,abs(p.x));return pow(1.-r,5.)*e;}
   void main(){vec2 p=vec2(u.x-.5,u.y);float a=w(p,1.)+.8*w(p+vec2(.06,0.),7.)+.6*w(p-vec2(.07,0.),13.);a*=smoothstep(.0,.16,u.y)*smoothstep(1.,.35,u.y);gl_FragColor=vec4(vec3(.62,.60,.57)*l,clamp(a*.30,0.,.6));}`}));
  steam.position.copy(V(...S.cup));steam.renderOrder=6;scene.add(steam);
  return S}

// ---------- planar reflection of the polished table ----------
const HT=.72,rcam=new T.PerspectiveCamera(),rrt=new T.WebGLRenderTarget(16,16,{type:T.HalfFloatType,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});U.tRefl.value=rrt.texture;
const bias=new T.Matrix4().set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1);
function reflect(){if(!top||cam.position.y<HT+.01)return;
  const f=new T.Vector3();cam.getWorldDirection(f);const p=cam.position.clone();p.y=2*HT-p.y;f.y*=-1;rcam.position.copy(p);rcam.up.set(0,-1,0);rcam.lookAt(p.clone().add(f));rcam.updateMatrixWorld();rcam.projectionMatrix.copy(cam.projectionMatrix);
  // mirrored up vector flips handedness of x only: undo it in the projection lookup
  U.mRefl.value.copy(bias).multiply(rcam.projectionMatrix).multiply(rcam.matrixWorldInverse);
  const pl=new T.Plane(new T.Vector3(0,1,0),-HT-.0002).applyMatrix4(rcam.matrixWorldInverse),c=new T.Vector4(pl.normal.x,pl.normal.y,pl.normal.z,pl.constant),e=rcam.projectionMatrix.elements,k=new T.Vector4((Math.sign(c.x)+e[8])/e[0],(Math.sign(c.y)+e[9])/e[5],-1,(1+e[10])/e[14]);
  c.multiplyScalar(2/c.dot(k));e[2]=c.x;e[6]=c.y;e[10]=c.z+1;e[14]=c.w;
  top.visible=false;R.setRenderTarget(rrt);R.clear();R.render(scene,rcam);top.visible=true}

// ---------- final image: glow, film curve, vignette, grain ----------
const rt=new T.WebGLRenderTarget(16,16,{type:T.HalfFloatType,samples:4,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});
const post=new T.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{t:{value:rt.texture},px:{value:new T.Vector2()},s:{value:0},ex:{value:1.}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',
 fragmentShader:`varying vec2 u;uniform sampler2D t;uniform vec2 px;uniform float s,ex;
 #define toneMappingExposure ex
 #define saturate(a) clamp(a,0.,1.)
 ${T.ShaderChunk.tonemapping_pars_fragment.replace(/#ifndef saturate[\s\S]*?#endif/,'').replace('uniform float toneMappingExposure;','')}
 vec3 b(float l){vec2 d=px*exp2(l);vec3 c=textureLod(t,u,l).rgb*4.;c+=(textureLod(t,u+vec2(d.x,0.),l)+textureLod(t,u-vec2(d.x,0.),l)+textureLod(t,u+vec2(0.,d.y),l)+textureLod(t,u-vec2(0.,d.y),l)).rgb*2.;c+=(textureLod(t,u+d,l)+textureLod(t,u-d,l)+textureLod(t,u+vec2(d.x,-d.y),l)+textureLod(t,u+vec2(-d.x,d.y),l)).rgb;return c/16.;}
 float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+s)*43758.5453);}
 void main(){vec3 c=textureLod(t,u,0.).rgb;vec3 g=(b(2.)+b(3.)+b(4.)+b(5.)+b(6.))/5.;c=mix(c,g,.075);
  c=AgXToneMapping(c);float L=dot(c,vec3(.2126,.7152,.0722));c=max(mix(vec3(L),c,1.06),0.);c=pow(c,vec3(1.22))*1.10;
  vec2 v=(u-.5);c*=1.-.42*dot(v,v);c=clamp(c,0.,1.);c=mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c));c+=(h(gl_FragCoord.xy)-.5)*.018;gl_FragColor=vec4(c,1.);}`});
const ps=new T.Scene(),pc=new T.Camera();ps.add(new T.Mesh(new T.PlaneGeometry(2,2),post));

// ---------- camera ----------
const cam=new T.PerspectiveCamera(37.85,1.5,.03,30);
const yaw=54*Math.PI/180,VIEWS={
 photo:['照片視角',[-3.6306,-3.3647,1.25],[-2.55,-1.878,.992]],tea:['茶桌',[-2.98,-2.78,1.17],[-2.68,-1.93,.77]],book:['花與書',[-2.02,-2.62,1.10],[-2.36,-1.95,.82]],
 window:['窗邊',[-1.75,-1.95,1.38],[-2.25,.1,1.05]],lamp:['燈下',[-1.62,-1.72,1.36],[-.25,-.62,1.12]],shelf:['書櫃',[-2.1,-2.9,1.45],[-.2,-1.75,1.25]],back:['回望房間',[-.75,-.6,1.62],[-2.13,-2.38,1.49],54]};
const cur={t:new T.Vector3(),yaw:0,pit:0,d:1},goal={t:new T.Vector3(),yaw:0,pit:0,d:1};let fly=null,view='photo',fov=37.85;
const sph=(p,t)=>{const v=p.clone().sub(t),d=v.length();return{yaw:Math.atan2(v.x,v.z),pit:Math.asin(v.y/d),d}};
const place=(o,out)=>out.set(Math.sin(o.yaw)*Math.cos(o.pit),Math.sin(o.pit),Math.cos(o.yaw)*Math.cos(o.pit)).multiplyScalar(o.d).add(o.t);
function go(k,now){const[,p,t,fv=37.85]=VIEWS[k],P=V(...p),Q=V(...t);view=k;for(const b of document.querySelectorAll('.views button'))b.setAttribute('aria-pressed',b.dataset.k===k);
  const s=sph(P,Q);if(now){Object.assign(cur,s);cur.t.copy(Q);Object.assign(goal,s);goal.t.copy(Q);fly=null;fov=fv;size();return}
  const a=place(cur,new T.Vector3());fly={a,ta:cur.t.clone(),b:P,tb:Q,k:0,fa:fov,fb:fv}}
const inRoom=p=>{p.x=T.MathUtils.clamp(p.x,-4.35,-.2);p.y=T.MathUtils.clamp(p.y,.12,2.6);const y=T.MathUtils.clamp(-p.z,-3.95,.25);p.z=-y;
  if(p.x>-.62&&y<-1.3)p.x=-.62;if(p.x>-.85&&p.y<1.5&&y>-1.35)p.x=-.85;if(p.x<-4.02&&y<-2.27)p.x=-4.02;                             // bookcase, side table
  if(p.x>-4.05&&p.x<-2.0&&y>-2.42&&y<-1.5&&p.y<.80)p.y=.80;return p};
const ptr=new Map();let pinch=0,used=false,tipT;
const touched=()=>{if(!used){used=true;clearTimeout(tipT);setTimeout(()=>$('#tip').style.opacity=0,1200)}if(fly){Object.assign(goal,sph(cam.position,cur.t));goal.t.copy(cur.t);Object.assign(cur,sph(cam.position,cur.t));fly=null}for(const b of document.querySelectorAll('.views button'))b.setAttribute('aria-pressed','false')};
const zoom=f=>{goal.d=T.MathUtils.clamp(goal.d*f,.16,3.4)};
const pan=(dx,dy)=>{const k=goal.d*.0011,r=new T.Vector3(1,0,0).applyQuaternion(cam.quaternion),u=new T.Vector3(0,1,0).applyQuaternion(cam.quaternion);goal.t.addScaledVector(r,-dx*k).addScaledVector(u,dy*k);goal.t.x=T.MathUtils.clamp(goal.t.x,-4.3,-.1);goal.t.y=T.MathUtils.clamp(goal.t.y,.1,2.6);goal.t.z=T.MathUtils.clamp(goal.t.z,-.5,3.9)};
canvas.addEventListener('pointerdown',e=>{canvas.setPointerCapture(e.pointerId);ptr.set(e.pointerId,{x:e.clientX,y:e.clientY,b:e.button});pinch=0;touched()});
canvas.addEventListener('pointermove',e=>{const p=ptr.get(e.pointerId);if(!p)return;const dx=e.clientX-p.x,dy=e.clientY-p.y;p.x=e.clientX;p.y=e.clientY;
  if(ptr.size===2){const[a,b]=[...ptr.values()],d=Math.hypot(a.x-b.x,a.y-b.y);if(pinch)zoom(pinch/d);pinch=d;pan(dx/2,dy/2)}
  else if(p.b===2||e.shiftKey)pan(dx,dy);else{goal.yaw-=dx*.0045;goal.pit=T.MathUtils.clamp(goal.pit+dy*.0040,-.55,1.35)}});
for(const n of['pointerup','pointercancel'])canvas.addEventListener(n,e=>{ptr.delete(e.pointerId);pinch=0});
canvas.addEventListener('contextmenu',e=>e.preventDefault());
canvas.addEventListener('wheel',e=>{e.preventDefault();touched();zoom(Math.exp(T.MathUtils.clamp(e.deltaY*(e.deltaMode?16:1),-120,120)*.0014))},{passive:false});
canvas.addEventListener('keydown',e=>{const k={ArrowLeft:[.12,0],ArrowRight:[-.12,0],ArrowUp:[0,.08],ArrowDown:[0,-.08]}[e.key];if(k){touched();goal.yaw+=k[0];goal.pit=T.MathUtils.clamp(goal.pit+k[1],-.55,1.35)}else if(e.key==='+'||e.key==='=')zoom(.88);else if(e.key==='-')zoom(1.14);else return;e.preventDefault()});
const ray=new T.Raycaster();
canvas.addEventListener('dblclick',e=>{ray.setFromCamera(new T.Vector2(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2),cam);const h=ray.intersectObjects(hit,false)[0];if(!h)return;
  if(h.object===lampMesh){lamp(!lampOn);return}if(h.object===tulipMesh){ceil(!ceilOn);return}
  const v=cam.position.clone().sub(h.point),d=Math.max(.30,Math.min(1.1,v.length()*.5));fly={a:cam.position.clone(),ta:cur.t.clone(),b:inRoom(h.point.clone().addScaledVector(v.normalize(),d)),tb:h.point.clone(),k:0}});

// ---------- switches ----------
let lampOn=true,ceilOn=true,night=false,L={d:1,l:1,c:1};
const lamp=v=>{lampOn=v;$('#lamp').setAttribute('aria-pressed',v)},dark=v=>{night=v;$('#night').setAttribute('aria-pressed',v)};
const ceil=v=>{ceilOn=v;$('#ceil').setAttribute('aria-pressed',v)};$('#ceil').onclick=()=>ceil(!ceilOn);$('#lamp').onclick=()=>lamp(!lampOn);$('#night').onclick=()=>dark(!night);
function light(dt){const k=1-Math.exp(-dt*3.2),k2=1-Math.exp(-dt*12);L.d+=((night?0:1)-L.d)*k;L.l+=((lampOn?1:0)-L.l)*k2;L.c+=((ceilOn?1:0)-L.c)*k2;
  U.uDay.value.setRGB(.045+.955*L.d,.062+.938*L.d,.105+.895*L.d);U.uLamp.value=L.l*1.5;U.uCeil.value=L.c*CK;
  for(const m of winMats)m.color.copy(m.userData.base).multiply(U.uDay.value);
  shadeMat.color.setRGB(1.75*L.l+.20*U.uDay.value.r,1.18*L.l+.18*U.uDay.value.g,.56*L.l+.15*U.uDay.value.b);
  {const d=U.uDay.value;tulipMat.color.setRGB(2.5*L.c+.30*d.r,1.95*L.c+.29*d.g,1.25*L.c+.27*d.b)}
  steam.material.uniforms.l.value=.12+.88*L.d;post.uniforms.ex.value=EX*(1+.55*(1-L.d))}
let EX=+(q.get('ex')||1.55),CK=+(q.get('ck')||1);

// ---------- loop ----------
let dpr=Math.min(devicePixelRatio||1,2),slow=0;
function size(){const w=innerWidth,h=innerHeight;if(!w||!h)return;R.setPixelRatio(dpr);R.setSize(w,h,false);const W=Math.round(w*dpr),H=Math.round(h*dpr);rt.setSize(W,H);rrt.setSize(W>>1,H>>1);post.uniforms.px.value.set(1/W,1/H);
  cam.aspect=w/h;lens()}
function lens(){const base=fov*Math.PI/180,hf=2*Math.atan(Math.tan(base/2)*1.5);let v=base;if(cam.aspect<1.5)v=Math.min(2*Math.atan(Math.tan(hf/2)/cam.aspect),58*Math.PI/180);cam.fov=v*180/Math.PI;cam.updateProjectionMatrix()}
let last=0,time=0;
function frame(ms){const dt=Math.min(.1,(ms-last)/1000||.016);if(last&&!document.hidden&&!q.has('still')){slow=slow*.95+(ms-last)*.05;if(slow>42&&dpr>.75&&time>3){dpr=Math.max(.75,dpr*.8);slow=16;size()}}last=ms;time+=dt;
  if(fly){fly.k=Math.min(1,fly.k+dt/(still?.01:1.9));const e=fly.k*fly.k*fly.k*(fly.k*(fly.k*6-15)+10);cam.position.lerpVectors(fly.a,fly.b,e);cur.t.lerpVectors(fly.ta,fly.tb,e);if(cam.position.y<1&&e>0&&e<1)cam.position.y+=.0;if(fly.fb&&fly.fa!==fly.fb){fov=fly.fa+(fly.fb-fly.fa)*e;lens()}Object.assign(cur,sph(cam.position,cur.t));Object.assign(goal,cur,{t:goal.t.copy(cur.t)});if(fly.k===1)fly=null}
  else{const k=1-Math.exp(-dt*9);cur.yaw+=(goal.yaw-cur.yaw)*k;cur.pit+=(goal.pit-cur.pit)*k;cur.d+=(goal.d-cur.d)*k;cur.t.lerp(goal.t,k);inRoom(place(cur,cam.position))}
  cam.lookAt(cur.t);cam.updateMatrixWorld();
  if(!still){pend.rotation.x=.075*Math.sin(time*5.9);steam.material.uniforms.t.value=time;post.uniforms.s.value=time%7}
  else steam.material.uniforms.t.value=4.2;
  steam.rotation.y=Math.atan2(cam.position.x-steam.position.x,cam.position.z-steam.position.z);
  light(dt);reflect();R.setRenderTarget(rt);R.clear();R.render(scene,cam);R.setRenderTarget(null);R.render(ps,pc);R.info.reset()}

const box=$('.views');for(const[k,[n]]of Object.entries(VIEWS)){const b=document.createElement('button');b.textContent=n;b.dataset.k=k;b.onclick=()=>go(k);box.append(b)}
addEventListener('resize',size);size();
try{await build();if(q.has('night')){dark(true);L.d=0}if(q.has('off')){lamp(false);L.l=0}if(q.has('ceiloff')){ceil(false);L.c=0}go(q.get('v')||'photo',true);if(q.has('cam')){const c=q.get('cam').split(',').map(Number);VIEWS.x=['',c.slice(0,3),c.slice(3)];go('x',true)}
  $('#bar').style.width='100%';frame(performance.now());R.setAnimationLoop(frame);$('#ui').hidden=q.has('bare');$('#tip').hidden=q.has('bare');$('#load').classList.add('done');setTimeout(()=>$('#load').remove(),1500);tipT=setTimeout(()=>$('#tip').style.opacity=0,9000);window.READY=1;window.__got=got}
catch(e){console.error(e);$('#msg').textContent='場景載入失敗，請重新整理頁面再試一次。'}
