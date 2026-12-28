import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const $=i=>document.getElementById(i), $$=s=>[...document.querySelectorAll(s)];
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;

/* ---------- 系統と色 ---------- */
const SYS={skin:['皮膚','#d8a486'],muscle:['筋肉・腱','#8a3429'],bone:['骨','#e9dcc0'],cart:['軟骨・椎間板','#b7cfd0'],tooth:['歯','#f6f2e6'],heart:['心臓','#b23a35'],artery:['動脈','#d3281f'],vein:['静脈','#3f62ad'],brain:['脳','#dcab9a'],nerve:['脊髄・神経','#efca3f'],resp:['呼吸器','#dd9a94'],digest:['消化器','#cf8b72'],urin:['泌尿器','#9c4338'],genital:['生殖器','#cc9384'],endo:['内分泌','#df9c3b'],lymph:['脾臓・胸腺','#7c3148'],sense:['眼・耳','#e8e4da']};
const COL={'pulmonary artery':'#3f62ad','pulmonary vein':'#d3281f',liver:'#7d2f25',gallbladder:'#5f7f3c',stomach:'#d78f7c','pancreas, nsn':'#dcae6c','pancreatic duct':'#f0dc9a',esophagus:'#c47c69',duodenum:'#d99a6c',jejunum:'#e0a390',ileum:'#cf8878','colon, nsn':'#bd7664',appendix:'#c5604e',rectum:'#a9604f',tongue:'#cf6b69','gingiva of lower jaw':'#d9807c','gingiva of upper jaw':'#d9807c','labial part of mouth, nsn':'#c4655c',kidney:'#8c3a30',ureter:'#e0c07a','urinary bladder':'#dcb57e',urethra:'#e0c07a',bronchus:'#cfdcd4',trachea:'#cfdcd4','thyroid cartilage':'#bcd2d0','set of nasal cartilages':'#bcd2d0','lobe of thymus':'#dcb491',ear:'#d8a486','thyroid gland':'#b5503d','adrenal gland':'#e3a23c','great cardiac vein':'#3f62ad','middle cardiac vein':'#3f62ad','coronary sinus':'#3f62ad','set of anterior cardiac veins':'#3f62ad','set of posterior veins of ventricle':'#3f62ad','mitral valve':'#ecdcc0','tricuspid valve':'#ecdcc0','pulmonary valve':'#ecdcc0',
'lateral ventricle':'#5aa3c4','third ventricle':'#5aa3c4','fourth ventricle':'#5aa3c4','cerebral aqueduct':'#5aa3c4','interventricular foramen':'#5aa3c4','central canal of spinal cord':'#5aa3c4','choroid plexus of cerebral hemisphere':'#c2414b','white matter structure of cerebral hemisphere':'#efe6d6','corpus callosum':'#f0e2c0','optic nerve':'#efca3f','optic chiasm':'#efca3f','optic tract':'#efca3f',cerebellum:'#c98f7e',thalamus:'#b487a8',hypothalamus:'#d98d5b','caudate nucleus':'#8f9fce',putamen:'#7fb0a6','globus pallidus':'#a9c38a',hippocampus:'#e0b04a',amygdala:'#d8654e',pons:'#e0bd9c','medulla oblongata':'#d5a98c'};
for(const k of ['coronary artery','branch of coronary'])0;
const LOBE=[[/frontal gyrus|precentral|orbital gyri/,'#dda692'],[/postcentral|parietal|angular|supramarginal/,'#e3bd8e'],[/temporal gyrus|fusiform|parahippo/,'#c9a0a6'],[/occipital lobe/,'#c6ad9e'],[/insula|short gyrus|cingulate/,'#d28f86']];
const hash=s=>{let h=7;for(const c of s)h=(h*31+c.charCodeAt(0))>>>0;return h%1000/1000};
function colour(p){
  let c=COL[p.k]; if(!c&&p.sys==='brain')c=(LOBE.find(l=>l[0].test(p.k))||[])[1];
  if(!c&&p.sys==='heart'&&/coronary artery/.test(p.k))c='#e2574a';
  const o=new THREE.Color(c||SYS[p.sys][1]),j=hash(p.k)-.5;
  return o.offsetHSL(p.sys==='brain'?j*.02:j*.012,0,p.sys==='bone'?j*.03:j*.07);
}

/* ---------- 舞台 ---------- */
const cv=$('cv'),stage=$('stage');
const R=new THREE.WebGLRenderer({canvas:cv,antialias:true,powerPreference:'high-performance'});
/* 画面の形: tall=下にパネル、low=背の低い横長、どちらでもなければPC */
const mqLow=matchMedia('(max-height:519px)'),mqNar=matchMedia('(max-width:899px)');
const low=()=>mqLow.matches,tall=()=>mqNar.matches&&!mqLow.matches,touch=matchMedia('(pointer:coarse)').matches;
const small=Math.min(innerWidth,innerHeight)<600;
R.setPixelRatio(Math.min(devicePixelRatio,small?1.75:2));
R.toneMapping=THREE.ACESFilmicToneMapping;R.toneMappingExposure=1.05;
R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;R.shadowMap.autoUpdate=false;
const scene=new THREE.Scene();scene.background=new THREE.Color('#0f4249');
scene.environment=new THREE.PMREMGenerator(R).fromScene(new RoomEnvironment(),.04).texture;scene.environmentIntensity=.42;
const cam=new THREE.PerspectiveCamera(28,1,20,20000);
const key=new THREE.DirectionalLight('#fff1de',2.1);key.castShadow=true;key.shadow.mapSize.set(small?1024:2048,small?1024:2048);key.shadow.bias=-.0006;key.shadow.normalBias=1.6;
const back=new THREE.DirectionalLight('#e8f3ff',1.7),head=new THREE.DirectionalLight('#ffffff',.55);
scene.add(key,key.target,back,back.target,head,head.target);
const ctl=new OrbitControls(cam,cv);ctl.enableDamping=!calm;ctl.dampingFactor=.12;ctl.minDistance=60;ctl.maxDistance=14000;ctl.zoomToCursor=true;
let dirty=true,shadowDirty=true;const need=(s)=>{dirty=true;if(s)shadowDirty=true};
ctl.addEventListener('change',()=>need());

/* ---------- 材質: 筋線維・腱・骨の質感を手続き的に描く ---------- */
const plane=new THREE.Plane(new THREE.Vector3(-1,0,0),0);let cutting=false;
const uHalf={value:1};
function material(p){
  const m=new THREE.MeshStandardMaterial({color:colour(p),roughness:p.sys==='bone'?.62:p.sys==='tooth'?.25:p.sys==='skin'?.6:p.sys==='muscle'?.5:.42,metalness:0});
  const U=m.userData.u={uS:{value:p.s},uO:{value:new THREE.Vector3(...p.o)},uAx:{value:new THREE.Vector3(...(p.ax||[0,1,0]))},uKind:{value:p.sys==='muscle'?1:p.sys==='bone'?2:p.sys==='skin'?3:p.sys==='brain'?4:0},uHot:{value:0},uHalf};
  m.onBeforeCompile=s=>{
    Object.assign(s.uniforms,U);
    s.vertexShader='attribute float aW;varying float vW;varying vec3 vL;uniform float uS;uniform vec3 uO;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvW=aW;vL=position*uS+uO;')
  // 皮膚は8 mm手前にあるものとして重なりを判定し、すぐ下の筋や血管が透けて出るのを防ぐ
  .replace('#include <project_vertex>','#include <project_vertex>\n#ifdef SKIN\nvec4 qz=projectionMatrix*vec4(mvPosition.xyz-normalize(mvPosition.xyz)*8.,1.);gl_Position.z=qz.z/qz.w*gl_Position.w;\n#endif');
    s.fragmentShader=`varying float vW;varying vec3 vL;uniform vec3 uAx;uniform float uKind,uHot,uHalf;
float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float ns(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
`+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
if(uKind>2.5&&uKind<3.5&&uHalf>.5&&vL.x>0.)discard;
float tex=0.,near=1.-smoothstep(900.,3800.,length(vViewPosition));
if(uKind>.5&&uKind<1.5){float al=dot(vL,uAx);vec3 pr=vL-uAx*al;
 tex=ns(pr*.55+uAx*al*.012)*.6+ns(pr*1.5+uAx*al*.03)*.4*near+.2*(1.-near);
 vec3 belly=diffuseColor.rgb*(.62+.75*tex);vec3 ten=vec3(.80,.72,.58)*(.8+.35*tex);diffuseColor.rgb=mix(belly,ten,smoothstep(.12,.8,vW+(tex-.5)*.35));}
else if(uKind>1.5&&uKind<2.5){tex=ns(vL*.09)*.6+ns(vL*.6)*.4;diffuseColor.rgb*=mix(vec3(.84,.79,.70),vec3(1.05),tex);}
else if(uKind>3.5){tex=ns(vL*.25);diffuseColor.rgb*=.88+.2*tex;}
else if(uKind<.5){tex=ns(vL*.12)*.6+ns(vL*.7)*.4;diffuseColor.rgb*=.84+.3*tex;}`)
.replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
if(uKind<2.5){vec3 q=vec3(dFdx(tex),dFdy(tex),0.);normal=normalize(normal-q*(uKind>.5&&uKind<1.5?.9:.5)*near);}`)
.replace('#include <opaque_fragment>',`float rim=pow(1.-clamp(abs(dot(normal,normalize(vViewPosition))),0.,1.),2.2);outgoingLight*=1.-.45*rim;
outgoingLight=mix(outgoingLight,vec3(1.,.74,.16)*(.35+.9*rim)+outgoingLight*.65,uHot);
#include <opaque_fragment>
#if NUM_CLIPPING_PLANES>0
if(!gl_FrontFacing)gl_FragColor=vec4(diffuseColor.rgb*.82+.05,opacity);
#endif`)};
  if(p.sys==='skin'){m.defines.SKIN='';m.side=THREE.DoubleSide}
  m.customProgramCacheKey=()=>'body2';
  return m;
}

/* ---------- 読み込み ---------- */
const parts=[],meshes=[],byKey=new Map(),root=new THREE.Group();scene.add(root);
const FILES=[['bone',1990099,'骨格'],['muscle',3501277,'筋肉'],['organ',1455466,'臓器と血管'],['brain',915955,'脳と神経'],['skin',746383,'皮膚']];
const got={},total=FILES.reduce((a,f)=>a+f[1],0);
const b64=s=>{const b=atob(s),n=b.length,a=new Uint8Array(n);for(let i=0;i<n;i++)a[i]=b.charCodeAt(i);return a};
async function decoder(){
  try{await MeshoptDecoder.ready;return MeshoptDecoder}catch(e){const m=await import('https://cdn.jsdelivr.net/npm/meshoptimizer@0.22.0/meshopt_decoder_reference.js');await m.MeshoptDecoder.ready;return m.MeshoptDecoder}
}
async function grab(f){
  const r=await fetch(`data/${f[0]}.json`);if(!r.ok)throw Error(f[0]+' '+r.status);
  const rd=r.body.getReader(),ch=[];for(;;){const{done,value}=await rd.read();if(done)break;ch.push(value);got[f[0]]=(got[f[0]]||0)+value.length;
    $('loadb').style.width=Math.min(100,Object.values(got).reduce((a,b)=>a+b,0)/total*100)+'%'}
  return JSON.parse(await new Blob(ch).text());
}
function build(p,D){
  const vb=new Uint8Array(p.nv*8);D.decodeVertexBuffer(vb,p.nv,8,b64(p.v));const q=new Uint16Array(vb.buffer);
  const ib=new Uint8Array(p.nf*12);D.decodeIndexBuffer(ib,p.nf*3,4,b64(p.i));let ix=new Uint32Array(ib.buffer);delete p.v;delete p.i;
  const N=new Float32Array(p.nv*3);
  for(let i=0;i<ix.length;i+=3){const a=ix[i]*4,b=ix[i+1]*4,c=ix[i+2]*4;
    const ux=q[b]-q[a],uy=q[b+1]-q[a+1],uz=q[b+2]-q[a+2],vx=q[c]-q[a],vy=q[c+1]-q[a+1],vz=q[c+2]-q[a+2];
    const x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx;for(const j of[a/4*3,b/4*3,c/4*3]){N[j]+=x;N[j+1]+=y;N[j+2]+=z}}
  const n8=new Int8Array(p.nv*4);for(let i=0;i<p.nv;i++){const l=Math.hypot(N[i*3],N[i*3+1],N[i*3+2])||1;for(let k=0;k<3;k++)n8[i*4+k]=Math.round(N[i*3+k]/l*127)}
  const g=new THREE.BufferGeometry(),I=new THREE.InterleavedBuffer(q,4);
  g.setAttribute('position',new THREE.InterleavedBufferAttribute(I,3,0));g.setAttribute('aW',new THREE.InterleavedBufferAttribute(I,1,3,true));
  g.setAttribute('normal',new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(n8,4),3,0,true));
  g.setIndex(new THREE.BufferAttribute(p.nv<65536?new Uint16Array(ix):ix,1));
  g.computeBoundingBox();g.computeBoundingSphere();
  const m=new THREE.Mesh(g,material(p));m.scale.setScalar(p.s);m.position.set(...p.o);m.frustumCulled=true;m.castShadow=m.receiveShadow=p.sys!=='skin';
  p.mesh=m;p.o=new THREE.Vector3(...p.o);p.box=g.boundingBox.clone();p.box.min.multiplyScalar(p.s).add(p.o);p.box.max.multiplyScalar(p.s).add(p.o);
  p.c=p.box.getCenter(new THREE.Vector3());p.off=new THREE.Vector3();p.drag=new THREE.Vector3();p.pull=0;p.pullT=0;p.a=0;p.t=1;p.removed=false;
  p.name=(p.side==='R'?'右 ':p.side==='L'?'左 ':'')+p.ja;p.find=(p.name+' '+p.en+' '+SYS[p.sys][0]+' '+(p.nerve||'')).toLowerCase();
  m.userData.p=p;root.add(m);parts.push(p);meshes.push(m);byKey.has(p.k)?byKey.get(p.k).push(p):byKey.set(p.k,[p]);
}

/* ---------- 状態 ---------- */
const S={on:{},op:{},peel:0,iso:null,ghost:false,sel:[],one:null,scope:'one',tool:'pick',tour:null,exp:0,expT:0,mode:'r'};
for(const k in SYS){S.on[k]=true;S.op[k]=1}
S.on.genital=true;
const RANK={skin:1,bone:5,cart:5,tooth:5,artery:7,vein:7,nerve:7,brain:7,sense:6};
const rank=p=>p.sys==='muscle'?1+p.layer:RANK[p.sys]||6;
const PEEL=['皮膚まで全部ある','皮膚を外した: 浅い筋肉','浅い筋肉を外した: 中層','中層を外した: 深い筋肉','筋肉を外した: 骨と臓器','骨を外した: 臓器と血管','臓器を外した: 血管・神経・脳'];
const ghostA=p=>p.sys==='skin'?.09:p.sys==='bone'||p.sys==='tooth'?.13:0;
function want(p){
  if(p.removed)return 0;
  if(S.tour)return S.tour.has(p)?1:ghostA(p);
  if(S.ghost&&S.sel.length)return S.sel.includes(p)?1:ghostA(p);
  if(S.iso)return S.iso.has(p)?1:0;
  if(!S.on[p.sys]||rank(p)<=S.peel)return 0;
  return S.op[p.sys]*(p.sys==='skin'&&S.expT>.02?0:1);
}
function refresh(){
  uHalf.value=(!S.tour&&!S.iso&&!(S.ghost&&S.sel.length)&&S.half)?1:0;
  for(const p of parts){p.t=want(p);p.hotT=S.sel.includes(p)?(S.ghost?.12:.6):0}
  moving=true;need(true);labels();
}
S.half=true;let moving=true;

/* 広げる方向: 体幹は体軸から、腕と脚はそれぞれの骨の軸から */
const V3=THREE.Vector3;
function plan(){
  const X=['skin','muscle','bone','organs','vessel','nerve'],col=p=>p.sys==='skin'?0:p.sys==='muscle'?1:['bone','cart','tooth'].includes(p.sys)?2:['artery','vein','heart'].includes(p.sys)?4:['brain','nerve','sense'].includes(p.sys)?5:3;
  const mid=k=>byKey.get(k)?.find(p=>p.side==='L')?.c;
  const hu=mid('humerus'),ra=mid('radius'),mc=mid('third metacarpal bone'),fe=mid('femur'),ti=mid('tibia'),ta=mid('talus');if(!ta)return;
  const lerpY=(a,b,y)=>{const t=(y-a.y)/(b.y-a.y);return new V3(a.x+(b.x-a.x)*t,y,a.z+(b.z-a.z)*t)};
  for(const p of parts){
    const c=p.c,sx=Math.sign(c.x)||1,ax=Math.abs(c.x),C=new V3(0,c.y,75),q=new V3(ax,c.y,c.z);let limb=0;
    if(ax>150&&c.y<1340&&p.reg!=='t'){limb=1;const a=c.y>ra.y?lerpY(hu,ra,c.y):lerpY(ra,mc,c.y);C.copy(a)}
    else if(c.y<830&&ax>25){limb=2;const a=c.y>ti.y?lerpY(fe,ti,c.y):lerpY(ti,ta,c.y);C.copy(a);if(c.y<70)C.z=ta.z+40}
    const d=q.clone().sub(C),k=p.sys==='muscle'?[0,3.6,2.6,1.7][p.layer]:['bone','cart','tooth'].includes(p.sys)?1.1:p.sys==='brain'?2.6:1.5;
    if(!limb&&p.sys!=='muscle'&&!['bone','cart','tooth'].includes(p.sys)&&c.y<1420)d.z+=95;
    if(p.sys==='brain'||(c.y>1440&&p.sys!=='muscle')){d.y=(c.y-1540)*1.1}
    if(d.length()<14)d.z+=d.z<0?-14:14;
    const e=d.multiplyScalar(k);if(limb===1)e.x+=420;if(limb===2)e.x+=230;
    e.x*=sx;e.y+=(c.y-850)*.75;p.er=e;p.es=new V3((col(p)-2.5)*760,0,0);
  }
}
const place=p=>{const m=p.mesh,e=(S.mode==='r'?p.er:p.es);m.position.copy(p.o).add(p.drag);if(e)m.position.addScaledVector(e,S.exp);
  if(p.pull>0){const d=p.pd||(p.pd=new V3(p.c.x*1.1||20,0,p.c.z-60).normalize());m.position.addScaledVector(d,p.pull*260)}};
function step(dt){
  let go=false;const k=calm?1:1-Math.exp(-dt*9);
  if(Math.abs(S.exp-S.expT)>.0008){S.exp+=(S.expT-S.exp)*k;go=true}else S.exp=S.expT;
  for(const p of parts){
    if(p.a!==p.t){p.a+=(p.t-p.a)*k;if(Math.abs(p.a-p.t)<.012)p.a=p.t;go=true}
    if(p.pull!==p.pullT){p.pull+=(p.pullT-p.pull)*k;if(Math.abs(p.pull-p.pullT)<.01)p.pull=p.pullT;go=true}
    const u=p.mesh.material.userData.u.uHot,h=p.hotT||0;if(u.value!==h){u.value+=(h-u.value)*k;if(Math.abs(u.value-h)<.02)u.value=h;go=true}
    const m=p.mesh,M=m.material,vis=p.a>.01;m.visible=vis;if(!vis)continue;
    const tr=p.a<.995;if(M.transparent!==tr){M.transparent=tr;M.needsUpdate=true}M.opacity=p.a;M.depthWrite=p.a>.45;m.castShadow=p.a>.6&&p.sys!=='skin';m.renderOrder=p.sys==='skin'?3:tr?2:0;
    place(p);
  }
  shadowDirty=true;return go;
}

/* ---------- カメラ ---------- */
// 動きの終わった位置での外形
const boxOf=ps=>{const b=new THREE.Box3();for(const p of ps){const d=p.drag.clone(),e=S.mode==='r'?p.er:p.es;if(e)d.addScaledVector(e,S.expT);b.union(p.box.clone().translate(d))}return b};
let fly=null,lastFit=null;
ctl.addEventListener('start',()=>{lastFit=null});
function look(box,az,el,now){
  const c=box.getCenter(new V3()),s=box.getSize(new V3());let d=cam.position.clone().sub(ctl.target);
  let a=az==null?Math.atan2(d.x,d.z):az*Math.PI/180,e=el==null?(az==null?Math.asin(THREE.MathUtils.clamp(d.y/d.length(),-1,1)):.03):el*Math.PI/180;
  const f=Math.tan(cam.fov*Math.PI/360),w=Math.abs(Math.cos(a))*s.x+Math.abs(Math.sin(a))*s.z,W=stage.clientWidth,H=stage.clientHeight;
  lastFit={box:box.clone(),az,el};
  const it=tall()?(sheet===2?10:44):low()?(innerWidth<720?8:50):0,ib=tall()?$('tools').offsetHeight+16:low()?10:0,free=Math.max(.3,1-(it+ib)/H);
  const dist=Math.max(s.y/2/f/free,w/2/f/cam.aspect/(W>700?.86:tall()&&W<480&&sheet<2?.7:.8),22/f)*1.1+Math.min(s.x,s.z)*.5;
  const dir=new V3(Math.sin(a)*Math.cos(e),Math.sin(e),Math.cos(a)*Math.cos(e));c.y-=(ib-it)/H*dist*f;
  const P=c.clone().addScaledVector(dir,dist);
  if(now||calm){cam.position.copy(P);ctl.target.copy(c);fly=null}else fly={t:0,p0:cam.position.clone(),c0:ctl.target.clone(),P,c};need();
}
const shown=()=>parts.filter(p=>p.t>.3);
const fit=(az,el)=>{const s=S.tour?[...S.tour]:shown();if(s.length)look(boxOf(s),az,el)};
const fitExploded=()=>{const s=shown();if(s.length)look(boxOf(s))};
function size(){const w=stage.clientWidth,h=stage.clientHeight;R.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();need();labels();
  if(window.__app){if(lastFit)look(lastFit.box,lastFit.az,lastFit.el,true);draw()}} // 向きやパネルの高さが変わったら収め直す
const ro=new ResizeObserver(size);ro.observe(stage);

/* ---------- 名札 ---------- */
let labs=[];
function labels(){
  const set=S.tour?S.tourLab:[];$('labs').textContent='';$('lines').textContent='';
  labs=set.map(p=>{const e=document.createElement('div');e.className='lab';e.textContent=p.ja;$('labs').append(e);const l=document.createElementNS('http://www.w3.org/2000/svg','line');l.setAttribute('stroke','#f6efe0');$('lines').append(l);return{p,e,l,w:e.offsetWidth}});need();
}
const tv=new V3();
function drawLabels(){
  const W=stage.clientWidth,T=tall(),L=low(),H=stage.clientHeight-(T?$('tools').offsetHeight+10:0),top=T||L?(T&&sheet===2?8:50):96;
  const lx0=y=>T?8:L?(y<190?146:8):y<384?112:8,rx0=y=>(T&&sheet<2&&W<480&&y<275)||(L&&innerWidth<720&&y<240)?60:8;
  for(const o of labs){tv.copy(o.p.c).add(o.p.mesh.position).sub(o.p.o).project(cam);o.x=(tv.x+1)/2*W;o.y=(1-tv.y)/2*H}
  const mx=labs.reduce((a,o)=>a+o.x,0)/(labs.length||1);
  const side=[labs.filter(o=>o.x<mx||labs.length<2&&o.x>W/2),0];side[1]=labs.filter(o=>!side[0].includes(o));
  side.forEach((s,i)=>{s.sort((a,b)=>a.y-b.y);let y=top+(i||T||L?0:210);if(s.length*28+y>H-10)y=Math.max(top,H-10-s.length*28);
    for(const o of s){const ly=Math.min(Math.max(y,o.y-12),H-30);y=ly+28;const off=Math.min(W*.2,150);const lx=i?Math.min(W-o.w-rx0(ly),Math.max(o.x+off,W*.6)):Math.max(lx0(ly),Math.min(o.x-off-o.w,W*.4-o.w));
      o.e.style.transform=`translate(${lx}px,${ly}px)`;o.l.setAttribute('x1',i?lx:lx+o.w);o.l.setAttribute('y1',ly+12);o.l.setAttribute('x2',o.x);o.l.setAttribute('y2',o.y)}});
}

/* ---------- 選択・取り外し ---------- */
const scopeOf=p=>S.scope==='pair'?byKey.get(p.k):S.scope==='sys'?parts.filter(q=>q.sys===p.sys):[p];
function select(p,opt={}){
  S.one=p;S.sel=p?scopeOf(p):[];if(!p)S.ghost=false;if(opt.ghost!=null)S.ghost=opt.ghost;card();refresh();
}
function card(){
  const p=S.one;$('card').hidden=!p;$('c-ghost').setAttribute('aria-pressed',S.ghost);if(!p)return;
  $('c-ja').textContent=S.scope==='sys'?SYS[p.sys][0]+'(全部)':S.scope==='pair'&&p.side?'左右の '+p.ja:p.name;
  $('c-en').textContent=p.en+(p.sch?'  |  模式図':'');$('c-d').textContent=p.d+'。';
  const dl=$('c-dl');dl.textContent='';const row=(a,b)=>{const t=document.createElement('dt'),d=document.createElement('dd');t.textContent=a;d.textContent=b;dl.append(t,d);return d};
  const d=row('系統',SYS[p.sys][0]+(p.layer?'('+['','浅層','中層','深層'][p.layer]+')':''));const sw=document.createElement('i');sw.className='sw';sw.style.background=SYS[p.sys][1];d.prepend(sw);
  if(p.nerve)row('支配神経',p.nerve);
  $$('#scope button').forEach(b=>{b.setAttribute('aria-pressed',b.dataset.s===S.scope);if(b.dataset.s==='pair')b.disabled=!p.side});
}
const hist=[],future=[];
function setRemoved(ps,v){for(const p of ps){p.removed=v;p.pullT=v?1:0}}
function removeParts(ps){ps=ps.filter(p=>!p.removed);if(!ps.length)return;hist.push({t:'off',ps});future.length=0;setRemoved(ps,true);S.one=null;S.sel=[];S.ghost=false;card();after()}
function after(){$('undo').disabled=!hist.length;$('redo').disabled=!future.length;removedList();refresh()}
function undo(){const h=hist.pop();if(!h)return;future.push(h);if(h.t==='off')setRemoved(h.ps,false);else{h.to=h.p.map(p=>p.drag.clone());h.p.forEach((p,i)=>p.drag.copy(h.from[i]))}after()}
function redo(){const h=future.pop();if(!h)return;hist.push(h);if(h.t==='off')setRemoved(h.ps,true);else h.p.forEach((p,i)=>p.drag.copy(h.to[i]));after()}
function removedList(){
  const r=parts.filter(p=>p.removed),groups=hist.filter(h=>h.t==='off'&&h.ps.some(p=>p.removed));$('rn').textContent=r.length?r.length+'個':'';$('rnone').hidden=!!r.length;const ul=$('rlist');ul.textContent='';
  for(const h of groups.slice(-80).reverse()){const li=document.createElement('li'),b=document.createElement('button');b.textContent=h.ps.length>2?`${SYS[h.ps[0].sys][0]} ${h.ps.length}個`:h.ps.map(p=>p.name).join('、');const s=document.createElement('small');s.textContent='戻す';b.append(s);
    b.onclick=()=>{setRemoved(h.ps,false);hist.splice(hist.indexOf(h),1);future.length=0;after()};li.append(b);ul.append(li)}
}
function assemble(){
  setRemoved(parts,false);parts.forEach(p=>p.drag.set(0,0,0));hist.length=future.length=0;S.expT=0;$('exp').value=0;S.peel=0;$('peel').value=0;S.iso=null;S.ghost=false;S.one=null;S.sel=[];endTour();
  for(const k in SYS){S.on[k]=true;S.op[k]=1}setHalf(true);setCut(null);peelText();sysUI();pressPreset(0);card();after();fit(0);
}

/* ---------- 指し示し ---------- */
const ray=new THREE.Raycaster(),mp=new THREE.Vector2();
function hit(x,y){
  const r=cv.getBoundingClientRect();mp.set((x-r.left)/r.width*2-1,1-(y-r.top)/r.height*2);ray.setFromCamera(mp,cam);
  const c=meshes.filter(m=>m.visible&&m.userData.p.t>.35);
  let best=null,bd=1e9;
  for(const h of ray.intersectObjects(c,false)){const p=h.object.userData.p;
    if(p.sys==='skin'&&uHalf.value&&h.point.x>h.object.position.x-p.o.x)continue;
    if(cutting&&plane.distanceToPoint(h.point)<0)continue;const d=h.distance-(p.sys==='skin'?8:0);if(d<bd){bd=d;best={p,point:h.point}}}
  return best;
}
let down=null,drag=null,hov=0;const fingers=new Set();
for(const t of['pointerup','pointercancel'])addEventListener(t,e=>fingers.delete(e.pointerId),true);
cv.addEventListener('pointerdown',e=>{fingers.add(e.pointerId);if(fingers.size>1){if(down)down.far=true;return}fly=null;$('tip').hidden=true;down={x:e.clientX,y:e.clientY,id:e.pointerId,far:false};
  if(S.tool==='move'&&e.isPrimary&&e.button===0){const h=hit(e.clientX,e.clientY);if(h){ctl.enabled=false;const ps=scopeOf(h.p);if(S.one!==h.p)select(h.p);
    drag={ps,from:ps.map(p=>p.drag.clone()),pl:new THREE.Plane().setFromNormalAndCoplanarPoint(cam.getWorldDirection(new V3()),h.point),p0:h.point.clone()};cv.setPointerCapture(e.pointerId)}}},true);
cv.addEventListener('pointermove',e=>{
  if(down&&Math.hypot(e.clientX-down.x,e.clientY-down.y)>(e.pointerType==='mouse'?6:11))down.far=true;
  if(drag&&down&&down.far){const r=cv.getBoundingClientRect();mp.set((e.clientX-r.left)/r.width*2-1,1-(e.clientY-r.top)/r.height*2);ray.setFromCamera(mp,cam);const q=ray.ray.intersectPlane(drag.pl,new V3());if(q){q.sub(drag.p0);drag.ps.forEach((p,i)=>p.drag.copy(drag.from[i]).add(q));moving=true;need(true)}return}
  if(e.pointerType==='mouse'&&!e.buttons){clearTimeout(hov);const x=e.clientX,y=e.clientY;hov=setTimeout(()=>{const h=hit(x,y),t=$('tip');t.hidden=!h;cv.style.cursor=h?(S.tool==='move'?'grab':'pointer'):'';if(h){t.textContent=(S.tool==='cut'?'外す: ':'')+h.p.name;const r=stage.getBoundingClientRect();t.style.transform=`translate(${Math.min(x-r.left+14,r.width-t.offsetWidth-6)}px,${Math.max(4,y-r.top-34)}px)`}},35)}});
const up=e=>{if(drag){if(down&&down.far){hist.push({t:'mv',p:drag.ps,from:drag.from});future.length=0;after()}drag=null;ctl.enabled=true;down=null;return}
  if(!down||down.far||e.type==='pointercancel'){down=null;return}down=null;if(e.button)return;const h=hit(e.clientX,e.clientY);
  if(S.tool==='cut'){if(h){$('tip').hidden=true;removeParts(scopeOf(h.p))}}else if(h)select(h.p);else select(null)};
cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',up);cv.addEventListener('pointerleave',()=>{clearTimeout(hov);$('tip').hidden=true});
cv.addEventListener('wheel',()=>{fly=null},{passive:true});
cv.addEventListener('dblclick',e=>{if(S.tool==='pick'){const h=hit(e.clientX,e.clientY);if(h)removeParts(scopeOf(h.p))}});

/* ---------- 画面の部品 ---------- */
const tool=t=>{S.tool=t;for(const k of['pick','cut','move'])$('t-'+k).setAttribute('aria-pressed',k===t)};
for(const k of['pick','cut','move'])$('t-'+k).onclick=()=>tool(k);
$('undo').onclick=undo;$('redo').onclick=redo;$('reset').onclick=assemble;$('close').onclick=()=>select(null);
$$('#views button').forEach(b=>b.onclick=()=>b.dataset.v==='fit'?fit():fit(+b.dataset.v));
$$('#scope button').forEach(b=>b.onclick=()=>{S.scope=b.dataset.s;select(S.one)});
$('c-off').onclick=()=>removeParts(S.sel);
$('c-only').onclick=()=>{S.iso=new Set(S.sel);S.ghost=false;pressPreset(-1);card();refresh();fit()};
$('c-ghost').onclick=()=>{S.ghost=!S.ghost;card();refresh()};
$('c-zoom').onclick=()=>look(boxOf(S.sel));
const tabs=['show','split','how','find'];
function tab(t){for(const k of tabs){$('tb-'+k).setAttribute('aria-selected',k===t);$('p-'+k).hidden=k!==t}if(t!=='how'&&S.tour){endTour();refresh();fit(0)}if(t==='find'&&matchMedia('(hover:hover)').matches)$('q').focus()}
tabs.forEach(k=>$('tb-'+k).onclick=()=>{const was=$('tb-'+k).getAttribute('aria-selected')==='true';tab(k);if(sheet===0)setSheet(1);else if(was&&tall())setSheet(0)});

/* 下のパネル: つまみを引くか押すと、閉じる・中・大の3段階で高さが変わる */
let sheet=1;const HS=()=>[$('grip').offsetHeight+$('tabs').offsetHeight,Math.round(innerHeight*.4),Math.round(innerHeight*.72)];
const root_=document.documentElement.style;
function setSheet(n){sheet=n;root_.setProperty('--sheet',HS()[n]+'px');document.documentElement.dataset.sheet=n;$('grip').setAttribute('aria-expanded',n>0)}
const resheet=()=>{if(tall())setSheet(sheet);else root_.removeProperty('--sheet')};
addEventListener('resize',resheet);
{let g=null;const gr=$('grip');
gr.addEventListener('pointerdown',e=>{g={y:e.clientY,h:$('side').offsetHeight,m:false};gr.setPointerCapture(e.pointerId)});
gr.addEventListener('pointermove',e=>{if(!g)return;const d=g.y-e.clientY;if(Math.abs(d)>5)g.m=true;if(g.m){g.now=Math.min(HS()[2],Math.max(HS()[0],g.h+d));root_.setProperty('--sheet',g.now+'px')}});
gr.addEventListener('pointerup',()=>{if(g&&g.m){const a=HS();setSheet(a.map((v,i)=>[Math.abs(v-g.now),i]).sort((p,q)=>p[0]-q[0])[0][1]);g.done=true}const was=g&&g.m;g=null;gr.dataset.drag=was?'1':''});
gr.addEventListener('pointercancel',()=>{g=null;resheet()});
gr.addEventListener('click',()=>{if(gr.dataset.drag){gr.dataset.drag='';return}setSheet(sheet===1?2:sheet===2?0:1)})}
const roCard=new ResizeObserver(()=>root_.setProperty('--card',tall()&&!$('card').hidden?$('card').offsetHeight+'px':'0px'));roCard.observe($('card'));
$('q').addEventListener('focus',()=>{if(tall())setSheet(2)});

const inY=(a,b)=>p=>p.c.y>a&&p.c.y<b,is=(...s)=>p=>s.includes(p.sys);
const PRE=[['全身',null,0],['骨格',is('bone','cart','tooth'),0],['内臓',is('digest','resp','urin','heart','endo','lymph','genital'),0],
['頭と首',p=>p.c.y>1385&&p.sys!=='skin',-35],['頭蓋骨',p=>p.sys==='tooth'||p.sys==='bone'&&p.c.y>1430&&!/vertebra|atlas|axis/.test(p.k),-30],['脳',is('brain'),75],
['胸の中',p=>['resp','heart'].includes(p.sys)&&p.c.y<1440||/aorta|vena cava|pulmonary|brachioceph|esophagus|diaphragm|thymus/.test(p.k),0],['心臓',p=>p.sys==='heart'||/ascending aorta|arch of aorta/.test(p.k)&&!/descending/.test(p.k),0],['お腹の中',p=>['digest','urin','lymph'].includes(p.sys)&&p.c.y<1200||/adrenal|celiac|hepatic art|gastric art|mesenteric|renal|splenic/.test(p.k),0],
['背骨',p=>['bone','cart'].includes(p.sys)&&/vertebra|atlas|axis$|sacrum/.test(p.k)||p.sys==='nerve'&&/spinal|cauda/.test(p.k),90],['右の手',p=>p.c.x<-190&&p.c.y<865&&p.sys!=='skin',0],['右の足',p=>p.c.x<-20&&p.c.y<110&&p.sys!=='skin',-60],
['血管',is('artery','vein','heart'),0],['神経',is('brain','nerve','sense'),0],['筋肉',is('muscle'),0]];
const pressPreset=i=>$$('#presets button').forEach((b,j)=>b.setAttribute('aria-pressed',i===j));
PRE.forEach((a,i)=>{const b=document.createElement('button');b.textContent=a[0];b.id='pre'+i;b.setAttribute('aria-pressed',i===0);b.onclick=()=>{endTour();S.one=null;S.sel=[];S.ghost=false;S.iso=a[1]?new Set(parts.filter(a[1])):null;card();pressPreset(i);refresh();fit(a[2])};$('presets').append(b)});
function sysUI(){
  const box=$('sys');box.textContent='';for(const k in SYS){const d=document.createElement('div');d.className='sysr';const l=document.createElement('label'),c=document.createElement('input'),s=document.createElement('i'),n=document.createElement('small'),r=document.createElement('input');
    c.type='checkbox';c.id='on-'+k;c.checked=S.on[k];s.className='sw';s.style.background=SYS[k][1];n.textContent=parts.filter(p=>p.sys===k).length;l.append(c,s,SYS[k][0],n);
    r.type='range';r.min=5;r.max=100;r.value=S.op[k]*100;r.id='op-'+k;r.setAttribute('aria-label',SYS[k][0]+'の濃さ');
    c.onchange=()=>{S.on[k]=c.checked;S.iso=null;pressPreset(0);refresh()};r.oninput=()=>{S.op[k]=r.value/100;S.on[k]=c.checked=true;S.iso=null;pressPreset(0);refresh()};d.append(l,r);box.append(d)}
}
const setHalf=v=>{S.half=v;$('half').setAttribute('aria-pressed',v)};
$('half').onclick=()=>{setHalf(!S.half);refresh()};
$('allon').onclick=()=>{for(const k in SYS){S.on[k]=true;S.op[k]=1}S.iso=null;S.ghost=false;sysUI();pressPreset(0);card();refresh()};
$('exp').oninput=e=>{S.expT=(e.target.value/100)**1.25;plan();moving=true;refresh();fitExploded()};
const mode=m=>{S.mode=m;$('ex-r').setAttribute('aria-pressed',m==='r');$('ex-s').setAttribute('aria-pressed',m==='s');if(S.expT<.3){S.expT=m==='s'?1:.5;$('exp').value=S.expT**.8*100}moving=true;refresh();m==='s'?fit(0):fitExploded()};
$('ex-r').onclick=()=>mode('r');$('ex-s').onclick=()=>mode('s');
const peelText=()=>$('peelt').textContent=PEEL[S.peel];peelText();
$('peel').oninput=e=>{S.peel=+e.target.value;S.iso=null;pressPreset(0);peelText();refresh()};
let cutA=null,flip=false;
function setCut(a){cutA=a;cutting=!!a;$$('#sec button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.a===a));$('secp').disabled=$('secf').disabled=!a;R.clippingPlanes=a?[plane]:[];for(const m of meshes){m.material.side=a||m.userData.p.sys==='skin'?THREE.DoubleSide:THREE.FrontSide;m.material.shadowSide=THREE.FrontSide;m.material.needsUpdate=true}if(a)cutPos();need(true)}
function cutPos(){const b=boxOf(shown());if(b.isEmpty())return;const t=$('secp').value/1000,v=b.min[cutA]+(b.max[cutA]-b.min[cutA])*t+.37,s=(cutA==='x'?1:-1)*(flip?-1:1);plane.normal.set(0,0,0);plane.normal[cutA]=s;plane.constant=-s*v;need(true)}
$$('#sec button').forEach(b=>b.onclick=()=>{const a=b.dataset.a===cutA?null:b.dataset.a;if(a){setHalf(false);refresh()}setCut(a);if(a)fit(a==='x'?-60:a==='z'?25:20,a==='y'?48:null)});
$('secp').oninput=cutPos;$('secf').onclick=()=>{flip=!flip;cutPos()};

/* 探す */
function search(){
  const q=$('q').value.trim().toLowerCase().split(/\s+/).filter(Boolean),ul=$('res');ul.textContent='';
  if(!q.length){$('qn').textContent=`全${parts.length}パーツ。日本語でも英語でも、支配神経でも探せます。`;return}
  const r=parts.filter(p=>q.every(w=>p.find.includes(w)));$('qn').textContent=r.length?r.length+'件'+(r.length>120?'(先頭の120件)':''):'見つかりません。別の呼び名や英語名も試してください。';
  for(const p of r.slice(0,120)){const li=document.createElement('li'),b=document.createElement('button'),i=document.createElement('i'),s=document.createElement('small');i.className='sw';i.style.background=SYS[p.sys][1];s.textContent=SYS[p.sys][0];b.append(i,p.name,s);
    b.onclick=()=>{if(p.removed){setRemoved([p],false);after()}S.scope='one';S.iso=null;pressPreset(-1);select(p,{ghost:true});const bx=boxOf([p]);bx.expandByScalar(60);const c=p.c;look(bx,['muscle','nerve'].includes(p.sys)&&c.z<62&&c.y<1420?180:c.x>120?25:c.x<-120?-25:0)};li.append(b);ul.append(li)}
}
$('q').oninput=search;

/* しくみ */
let T=null,ti=0;
TOURS.forEach((t,i)=>{const b=document.createElement('button'),h=document.createElement('b'),s=document.createElement('span');b.id='tour'+i;h.textContent=t.t;s.textContent=t.s;b.append(h,s);b.onclick=()=>{T=t;ti=0;showStep()};$('topic').append(b)});
function showStep(){
  const [t,d,ks,az,el]=T.steps[ti];$('topic').hidden=true;$('step').hidden=false;$('s-t').textContent=t;$('s-d').textContent=d;$('prev').disabled=!ti;$('next').textContent=ti<T.steps.length-1?'次へ':'一覧へ';
  $('bar').textContent='';T.steps.forEach((_,i)=>{const e=document.createElement('i');if(i<=ti)e.className='on';$('bar').append(e)});
  const ps=[],lab=[];for(const k of ks){const[a,s]=k.split('@'),q=(byKey.get(a)||[]).filter(p=>!s||p.side===s);if(!q.length)console.warn('no part',k);ps.push(...q);const b=q.find(p=>p.side!=='R')||q[0];if(b)lab.push(b)}
  S.tour=new Set(ps);S.tourLab=lab;S.one=null;S.sel=[];S.ghost=false;S.expT=0;$('exp').value=0;if(cutA)setCut(null);card();refresh();const b=boxOf(ps);b.expandByScalar(12);look(b,az,el);$('p-how').scrollTop=0;
}
function endTour(){if(!S.tour)return;S.tour=null;T=null;if(!S.iso)pressPreset(0);$('topic').hidden=false;$('step').hidden=true;labels()}
$('back').onclick=()=>{endTour();refresh();fit(0)};$('prev').onclick=()=>{ti--;showStep()};$('next').onclick=()=>{if(ti<T.steps.length-1){ti++;showStep()}else $('back').click()};

addEventListener('keydown',e=>{if(e.target.matches('input[type=search]'))return;const z=(e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='z';if(z){e.preventDefault();e.shiftKey?redo():undo()}else if((e.key==='Delete'||e.key==='Backspace')&&S.sel.length)removeParts(S.sel);else if(e.key==='Escape')select(null);else if(T&&e.key==='ArrowRight'&&!e.target.matches('input'))$('next').click();else if(T&&ti&&e.key==='ArrowLeft'&&!e.target.matches('input'))$('prev').click()});

/* ---------- 描画 ---------- */
let last=0;
function frame(t){
  const dt=Math.min(.05,(t-last)/1000);last=t;
  if(fly){fly.t=Math.min(1,fly.t+dt/.75);const k=1-(1-fly.t)**3;cam.position.lerpVectors(fly.p0,fly.P,k);ctl.target.lerpVectors(fly.c0,fly.c,k);if(fly.t>=1)fly=null;dirty=true}
  ctl.update();
  if(moving){moving=step(dt);dirty=true}
  if(dirty)draw();
}
function draw(){
  dirty=false;head.position.copy(cam.position);head.target.position.copy(ctl.target);
  if(shadowDirty&&parts.length){shadowDirty=false;const b=boxOf(parts.filter(p=>p.a>.3&&p.sys!=='skin'));if(!b.isEmpty()){const c=b.getCenter(new V3()),r=b.getSize(new V3()).length()/2+20;key.position.copy(c).add(new V3(-.55,.75,1).normalize().multiplyScalar(r*2));key.target.position.copy(c);back.position.copy(c).add(new V3(.7,.8,-1).multiplyScalar(r));back.target.position.copy(c);const s=key.shadow.camera;s.left=s.bottom=-r;s.right=s.top=r;s.near=r*.5;s.far=r*3.6;s.updateProjectionMatrix();R.shadowMap.needsUpdate=true}}
  const d=cam.position.distanceTo(ctl.target);cam.near=Math.max(4,d*.02);cam.far=d+9000;cam.updateProjectionMatrix();
  R.render(scene,cam);if(labs.length)drawLabels();
}
window.__app={settle(){for(let i=0;i<80;i++)step(.05);if(fly){cam.position.copy(fly.P);ctl.target.copy(fly.c);fly=null}ctl.update();draw();draw()},S,parts,byKey,cam,ctl,step,draw,hit,look,frame};
resheet();size();cam.position.set(-900,1000,4300);ctl.target.set(0,830,0);
if(!window.__still)R.setAnimationLoop(frame);

(async()=>{
  try{
    const D=await decoder(),jobs=FILES.map(f=>grab(f));jobs.forEach(j=>j.catch(()=>{}));let first=true;
    for(let i=0;i<FILES.length;i++){$('loadt').textContent=FILES[i][2]+'を読み込んでいます';const a=await jobs[i];let t=performance.now();
      for(const p of a){build(p,D);p.mesh.visible=false;if(performance.now()-t>30){await new Promise(r=>setTimeout(r));t=performance.now()}}
      if(first){first=false;$('load').style.inset='auto 0 14px 0';look(boxOf(parts),-18,2,true)}refresh()}
    plan();sysUI();search();$('load').hidden=true;$('count').textContent=`${parts.length}パーツ。${touch?'タップで名前と働き、ダブルタップで外す':'クリックで名前と働き、ダブルクリックで外す'}`;refresh();look(boxOf(parts),-18,2,true);window.__ready=true;
  }catch(e){console.error(e);$('loadt').textContent='読み込めませんでした。通信を確かめて、ページを開き直してください。'}
})();
