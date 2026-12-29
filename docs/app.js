import {compositor} from './composite.js';
import {flightClearance} from './relief.js';
import {clone as cloneSkeleton} from 'three/addons/utils/SkeletonUtils.js';
import {landscape} from './habitat.js';
import {story,itinerary,clipFor,action,props,muzzle,DURATION,FADE} from './field.js';
import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {Rig,sample,mixPose,clipLen,moveLabel,ACTS,shotTimes} from './anim.js';
import {atlas} from './decals.js';
import {get,open as openModel} from './model.js';
import {Director} from './scenario.js';
const $=i=>document.getElementById(i),CLIPS=Object.keys(ACTS);
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches,still=location.hash==='#still';
const R=new THREE.WebGLRenderer({canvas:$('c'),antialias:true});
R.debug.checkShaderErrors=false;R.setPixelRatio(Math.min(devicePixelRatio,2));R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;R.toneMapping=THREE.ACESFilmicToneMapping;R.toneMappingExposure=.95;
const cam=new THREE.PerspectiveCamera(32,1,.1,400),orb=new OrbitControls(cam,R.domElement);orb.enableDamping=true;orb.maxPolarAngle=1.55;orb.enablePan=false;orb.autoRotateSpeed=1.2;
const V3=(...a)=>new THREE.Vector3(...a);
let sea=null,groundSource;
function createWorld(){
const S=new THREE.Scene();S.fog=new THREE.Fog(0xdccfb4,28,95);

// ---- 空と環境光 (陸/海) ----
const su={h:{value:V3()},m:{value:V3()},t:{value:V3()},g:{value:V3()},s:{value:1}};
const skyMat=new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,fog:false,uniforms:su,vertexShader:'varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`varying vec3 d;uniform vec3 h,m,t,g;uniform float s;void main(){vec3 n=normalize(d);float y=max(n.y,0.);vec3 c=mix(h,m,smoothstep(0.,.30,y));c=mix(c,t,smoothstep(.2,.9,y));
 float q=max(dot(n,normalize(vec3(.55,.62,.55))),0.);c+=vec3(1.,.85,.6)*(pow(q,8.)*.18+pow(q,220.)*3.)*s;if(n.y<0.)c=mix(h,g,smoothstep(0.,-.25,n.y));gl_FragColor=vec4(c,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`});
S.add(new THREE.Mesh(new THREE.SphereGeometry(180,32,24),skyMat));
const sun=new THREE.DirectionalLight(0xffe2b8,3.6);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.0004;S.add(sun,sun.target);
const rim=new THREE.DirectionalLight(0x9fd0dd,1.1);rim.position.set(-10,6,-12);S.add(rim);
// ---- 乾いた湖床 ----
function rng(s){return()=>(s=(s*16807)%2147483647)/2147483647}
function groundTex(){const N=1024,c=document.createElement('canvas');c.width=c.height=N;const g=c.getContext('2d'),r=rng(7);g.fillStyle='#b79f74';g.fillRect(0,0,N,N);
 const G=11,pt=[];for(let j=0;j<G;j++)for(let i=0;i<G;i++)pt.push([(i+.15+.7*r())*N/G,(j+.15+.7*r())*N/G]);
 const im=g.getImageData(0,0,N,N),D=im.data;
 // 升目ごとに近傍9点を先に並べ、画素では平方距離だけを比べる(平方根は最後の2回)
 const X=new Float64Array(9),Y=new Float64Array(9),K=new Float64Array(9),lo=k=>Math.ceil(k*N/G);
 const E=new Float32Array(N*N),C=new Float32Array(N*N);
 for(let cj=0;cj<G;cj++)for(let ci=0;ci<G;ci++){let q=0;for(let j=-1;j<2;j++)for(let i=-1;i<2;i++){const m=((cj+j+G)%G)*G+(ci+i+G)%G;X[q]=pt[m][0]+(ci+i<0?-N:ci+i>=G?N:0);Y[q]=pt[m][1]+(cj+j<0?-N:cj+j>=G?N:0);K[q++]=.96+((m*37)%11)*.007}
  for(let y=lo(cj),y1=Math.min(N,lo(cj+1));y<y1;y++)for(let x=lo(ci),x1=Math.min(N,lo(ci+1));x<x1;x++){let a=1e9,b=1e9,id=0;for(let q=0;q<9;q++){const dx=X[q]-x,dy=Y[q]-y,d=dx*dx+dy*dy;if(d<a){b=a;a=d;id=q}else if(d<b)b=d}E[y*N+x]=Math.sqrt(b)-Math.sqrt(a);C[y*N+x]=K[id]}}
 for(let p=0,o=0;p<N*N;p++,o+=4){const e=E[p],k=e<2.5?.62:e<7?1.05:C[p],n=(r()-.5)*9;D[o]=D[o]*k+n;D[o+1]=D[o+1]*k+n;D[o+2]=D[o+2]*k+n}
 g.putImageData(im,0,0);const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t}
const TILE=11,gt=(groundSource??=groundTex()).clone();gt.repeat.set(220/TILE,220/TILE);
const ground=new THREE.Mesh(new THREE.PlaneGeometry(220,220),new THREE.MeshStandardMaterial({map:gt,roughness:.95,envMapIntensity:.5}));ground.rotation.x=-Math.PI/2;ground.receiveShadow=true;S.add(ground);
const rocks=[],mesas=[];{const r=rng(31),geo=[0,1,2].map(()=>{const g=new THREE.IcosahedronGeometry(1,1),p=g.attributes.position,m={};for(let i=0;i<p.count;i++){const key=[p.getX(i),p.getY(i),p.getZ(i)].map(v=>v.toFixed(2)).join();const f=m[key]??=.7+r()*.55;p.setXYZ(i,p.getX(i)*f,p.getY(i)*f*.7,p.getZ(i)*f)}g.computeVertexNormals();return g}),mt=new THREE.MeshStandardMaterial({color:0x8d7351,roughness:1,flatShading:true});
 for(let i=0;i<46;i++){const o=new THREE.Mesh(geo[i%3],mt),z=(r()<.5?-1:1)*(4.5+r()*22),s=.08+r()*r()*(Math.abs(z)>9?1.1:.32);o.scale.setScalar(s);o.position.set((r()-.5)*90,s*.2,z);o.rotation.y=r()*6;o.castShadow=Math.abs(z)<9;o.receiveShadow=true;o.userData.z=z;S.add(o);rocks.push(o)}
 // 遠景のメサ
 for(let L=0;L<2;L++)for(let i=0;i<15;i++){const a=(i+r()*.7)/15*6.283,d=L?118:88,h=(L?13:6)*(.5+r()),w=7+r()*13,cg=new THREE.CylinderGeometry(w*.72,w,h,9,3),cp=cg.attributes.position,cc=[],A=new THREE.Color(L?0xaeb5a8:0xa98f72),B=new THREE.Color(0xcbb893),K=new THREE.Color();
  for(let j=0;j<cp.count;j++){const y=cp.getY(j)/h+.5,an=Math.atan2(cp.getZ(j),cp.getX(j));K.copy(B).lerp(A,Math.min(1,y*1.5)).multiplyScalar(1-.07*(Math.sin(an*3+i)>0)-(y>.6&&y<.7?.05:0));cc.push(K.r,K.g,K.b)}cg.setAttribute('color',new THREE.Float32BufferAttribute(cc,3));
  const m=new THREE.Mesh(cg,new THREE.MeshBasicMaterial({vertexColors:true,fog:false}));m.position.set(Math.cos(a)*d,h/2-.5,Math.sin(a)*d);m.rotation.y=r()*6;S.add(m);mesas.push(m)}}

const ENV={land:{h:[.72,.62,.45],m:[.30,.50,.55],t:[.10,.24,.32],g:[.30,.24,.15],s:1,fog:0xdccfb4,sun:0xffe2b8,si:3.6,gc:0xffffff,ei:.7},sea:{h:[.03,.20,.25],m:[.05,.32,.38],t:[.30,.66,.68],g:[.02,.09,.11],s:.25,fog:0x2b7580,sun:0xc6fff2,si:3.2,gc:0x7796a8,ei:1.0}},envT={};
const pm=new THREE.PMREMGenerator(R);
function env(on){sea=on;const k=on?'sea':'land',e=ENV[k];for(const a of'hmtg')su[a].value.set(...e[a]);su.s.value=e.s;if(!envT[k]){const q=new THREE.Scene();q.add(new THREE.Mesh(new THREE.SphereGeometry(50,32,24),skyMat));envT[k]=pm.fromScene(q,.02).texture}
 S.environment=envT[k];S.environmentIntensity=e.ei;S.fog.color.set(e.fog);sun.color.set(e.sun);sun.intensity=e.si;ground.material.color.set(e.gc);rocks[0].material.color.set(on?0x4a7a70:0x8d7351);mesas.forEach(m=>m.visible=!on);document.body.classList.toggle('sea',on)}
const terrain=landscape(S,ground,mesas,rocks,su),objects=props(S);
function move(dx){gt.offset.x=((gt.offset.x+dx/TILE)%1+1)%1;terrain.step(dx);for(const r of rocks){r.position.x-=dx;if(r.position.x<-46)r.position.x+=92;if(r.position.x>46)r.position.x-=92;r.position.y=r.scale.y*.2+(terrain.land?.height(r.position.x,r.position.z)||0)}}
return {S,sun,terrain,objects,env,move};
}
let world=createWorld(),{S,sun,terrain,objects,env}=world;
// ---- 粒子: 0土煙 1火花 2・3未使用 4泡 5吸気 ----
const NP=560,pg=new THREE.BufferGeometry(),pp=new Float32Array(NP*3).fill(-99),pd=new Float32Array(NP*4),pv=Array.from({length:NP},()=>({l:0}));let pi=0;
pg.setAttribute('position',new THREE.BufferAttribute(pp,3));pg.setAttribute('d',new THREE.BufferAttribute(pd,4));
const pts=new THREE.Points(pg,new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{h:{value:800}},vertexShader:'attribute vec4 d;varying vec4 v;uniform float h;void main(){v=d;vec4 m=modelViewMatrix*vec4(position,1.);gl_PointSize=min(400.,d.x*h/-m.z);gl_Position=projectionMatrix*m;}',
 fragmentShader:'varying vec4 v;void main(){float r=length(gl_PointCoord-.5)*2.;if(r>1.||v.y<=0.)discard;float k=v.z,a;vec3 c;if(k<.5){c=vec3(.74,.63,.45);a=pow(1.-r,1.5)*.3;}else if(k<1.5){c=vec3(1.,.72,.3);a=1.;}else if(k<2.5){c=vec3(.95,.96,.94);a=pow(1.-r,1.4)*.42;}else if(k<3.5){c=vec3(.23,.21,.2);a=pow(1.-r,1.4)*.34;}else if(k<4.5){c=vec3(.8,1.,.97);a=smoothstep(.55,.9,r)*.8+.1;}else{c=vec3(.9,.95,.92);a=(1.-r)*.6;}gl_FragColor=vec4(c,a*min(1.,v.y*1.6));}'}));pts.frustumCulled=false;S.add(pts);
const rnd=()=>Math.random();
function emit(x,y,z,vx,vy,vz,s,k,life){pv[pi]={l:1,x,y,z,vx,vy,vz,s,k,d:1/life};pi=(pi+1)%NP}
function puff(x,y,z,n,sp,s,spark){for(;n--;){const a=rnd()*6.283,u=rnd();emit(x+(rnd()-.5)*s*.5,y,z+(rnd()-.5)*s*.5,Math.cos(a)*sp*u,spark?(rnd()-.2)*sp:sp*.35*rnd(),Math.sin(a)*sp*u,s*(.6+rnd()*.8),spark?1:0,spark?.35:.7)}}
function stepP(dt,vx){for(let i=0;i<NP;i++){const p=pv[i];if(p.l<=0){pd[i*4+1]=0;continue}p.l-=dt*p.d;p.x+=(p.vx-(p.k===1||p.k===5?0:vx*(p.k===2||p.k===3?.7:1)))*dt;p.y=Math.max(.02,p.y+p.vy*dt);p.z+=p.vz*dt;
  if(p.k===1)p.vy-=9*dt;else if(p.k!==5){const f=1-1.8*dt;p.vx*=f;p.vz*=f;p.vy=p.vy*f+(p.k===4?1.4:p.k>1?.5:0)*dt;p.s+=dt*(p.k===4?0:p.s*1.5)}
  pp[i*3]=p.x;pp[i*3+1]=p.y;pp[i*3+2]=p.z;pd[i*4]=p.s;pd[i*4+1]=Math.max(0,p.l);pd[i*4+2]=p.k}pg.attributes.position.needsUpdate=pg.attributes.d.needsUpdate=true}
// ---- モデル ----
function weather(m,rub){m.onBeforeCompile=s=>{ // 砂埃と塗装の擦れを物体座標のノイズで足す
 s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vO;varying float vW;').replace('#include <begin_vertex>','#include <begin_vertex>\nvO=position*length(modelMatrix[0].xyz);').replace('#include <project_vertex>','#include <project_vertex>\nvW=(modelMatrix*vec4(transformed,1.)).y;');
 s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
 varying vec3 vO;varying float vW;float gW;
 float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
 float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}`)
 .replace('#include <color_fragment>',`#include <color_fragment>
 gW=n3(vO*3.1+9.)*.6+n3(vO*11.+3.)*.4;diffuseColor.rgb*=.80+.32*gW;
 float du=smoothstep(.8,.0,vW)*(.2+.8*n3(vO*5.+20.));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.46,.36,.21),du*.34);
 float sc=smoothstep(.79,.83,n3(vO*vec3(5.,22.,22.)+40.)*.6+n3(vO*23.)*.4)*${rub.toFixed(2)};diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.30,.29,.28),sc*.6);`)
 .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor+(gW-.5)*.4,.08,1.);')};m.customProgramCacheKey=()=>'w'+rub;return m}

// アフターバーナー: 細い円錐と等間隔の衝撃波面
const w3=V3(),d3=V3(),tgt=V3(),qv=new THREE.Quaternion();
// 推力炎
const flameG=new THREE.CylinderGeometry(.18,1,1,20,24,true);flameG.translate(0,.5,0);
const flameM=new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,blending:THREE.AdditiveBlending,uniforms:{t:{value:0},a:{value:0},w:{value:0}},vertexShader:'varying float y;varying vec3 nn,vv;void main(){y=position.y;float k=1.-.16*pow(abs(sin(y*18.85)),2.)*(1.-y);vec3 q=vec3(position.x*k,y,position.z*k);vec4 e=modelViewMatrix*vec4(q,1.);vv=normalize(-e.xyz);nn=normalize(mat3(modelViewMatrix)*vec3(position.x,0.,position.z)/dot(modelViewMatrix[0].xyz,modelViewMatrix[0].xyz));gl_Position=projectionMatrix*e;}',
 fragmentShader:'varying float y;varying vec3 nn,vv;uniform float t,a,w;void main(){float c0=pow(abs(dot(normalize(nn),vv)),1.6);float d=pow(max(0.,cos(y*37.7-.6)),6.)*(1.-smoothstep(.0,.72,y));vec3 c=mix(vec3(.35,.55,1.),vec3(1.,.42,.12),smoothstep(.05,.55,y));c=mix(c,vec3(.25,.9,.95),w);c+=vec3(1.,.86,.66)*d*1.5;float f=.92+.08*sin(t*61.+y*20.);gl_FragColor=vec4(c,a*f*c0*(pow(1.-y,1.5)*.85+d*.7));}'});
// 投光器の光芒と航行灯
const coneG=new THREE.CylinderGeometry(1,.1,1,20,1,true);coneG.translate(0,.5,0);
const coneM=new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,blending:THREE.AdditiveBlending,uniforms:{a:{value:.2}},vertexShader:'varying float y;varying vec3 nn,vv;void main(){y=position.y;vec4 e=modelViewMatrix*vec4(position,1.);vv=normalize(-e.xyz);nn=normalize(normalMatrix*normal);gl_Position=projectionMatrix*e;}',fragmentShader:'varying float y;varying vec3 nn,vv;uniform float a;void main(){gl_FragColor=vec4(1.,.92,.74,a*pow(1.-y,1.8)*pow(abs(dot(normalize(nn),vv)),1.5));}'});
const haloT=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),q=g.createRadialGradient(32,32,0,32,32,32);q.addColorStop(0,'#fff');q.addColorStop(.18,'rgba(255,255,255,.75)');q.addColorStop(.5,'rgba(255,255,255,.14)');q.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=q;g.fillRect(0,0,64,64);return new THREE.CanvasTexture(c)})();
const halo=c=>new THREE.SpriteMaterial({map:haloT,color:c,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false}),haloM={r:halo(0xff3022),g:halo(0x2cff7a),w:halo(0xffffff),l:halo(0xffe2ae)};
let fontsIn=false;const fonts=document.fonts.load('400 80px "Dela Gothic One"','KJ-0123456789').then(()=>document.fonts.load('700 60px "Zen Kaku Gothic New"','高温注意吸気口接近禁止可動部挟まれ踏むな油圧冷却液整備区画')).catch(()=>{}).then(()=>{fontsIn=true});
const cache=new Map();let CAT,BY={};
function load(id){let c=cache.get(id);if(c){cache.delete(id);cache.set(id,c);return c}c=build(id);cache.set(id,c);c.then(()=>c.done=true,()=>{});c.catch(()=>cache.delete(id));
 if(cache.size>7&&!transition){const[k,o]=[...cache].find(([id])=>id!==cur.m?.id&&!guests.some(m=>m.id===id));cache.delete(k);o.then(m=>m.actor.traverse(x=>{x.skeleton?.dispose();if(x.geometry&&x.geometry!==flameG&&x.geometry!==coneG&&!x.isSprite&&x.geometry!==beamG)x.geometry.dispose();if(x.material&&x.material!==flameM&&x.material!==coneM&&!x.isSprite&&x.material!==beamM){x.material.map?.dispose();x.material.dispose()}}),()=>{})}return c}
async function build(id){const M=BY[id];
 const down=get(`./p/${id}.bin`,n=>{if(cur.id===id)progress(n/M.z*.85)});down.catch(()=>{});await null;const sign=atlas(M.no,M.ink,id);R.initTexture(sign);const raw=await down;if(cur.id===id)progress(.88,'組み立て中');
 const mats={};let dm=null;const{rig,actor,bones,all}=await openModel(raw,(m,p,rig)=>{let q;
  if(m==='decal'){q=dm=new THREE.MeshStandardMaterial({map:sign,transparent:true,roughness:.6,metalness:.1,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2})}
  else if(m==='glow'||m==='heat'||m==='lamp')q=new THREE.MeshStandardMaterial({color:0x0c0a09,emissive:new THREE.Color(...p.e).multiplyScalar(p.es),roughness:.4});
  else{q=new THREE.MeshStandardMaterial({color:new THREE.Color(...p.c),emissive:new THREE.Color(...p.e).multiplyScalar(p.es),roughness:p.r,metalness:p.k,side:p.d?THREE.DoubleSide:THREE.FrontSide});if(p.a){q.transparent=true;q.opacity=p.c[3];q.depthWrite=false}if(m!=='film'&&m!=='lens')weather(q,m==='armor'||m==='armor2'?.8:0)}
  return mats[m]=q});
 if(rig.cls==='hover')rig.span??=M.w;rig.herb=M.c==='herb';const skin=all.filter(x=>x.userData.mat.startsWith('armor')||x.userData.mat==='decal');
 // 標識の書体が遅れて届いたら図版だけ描き直す
 if(dm&&!fontsIn)fonts.then(()=>{const o=dm.map;dm.map=atlas(M.no,M.ink,id);dm.needsUpdate=true;o.dispose()});
 // 索敵ビーム
 const L=Math.max(5,M.l*.9),g=new THREE.BufferGeometry(),q=[];for(let i=0;i<24;i++){const a=(i/24-.5)*.5,b=((i+1)/24-.5)*.5;q.push(0,0,0,Math.cos(a)*L,Math.sin(a)*L-L*.16,0,Math.cos(b)*L,Math.sin(b)*L-L*.16,0)}
 g.setAttribute('position',new THREE.Float32BufferAttribute(q,3));const beam=new THREE.Mesh(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,blending:THREE.AdditiveBlending,uniforms:{c:{value:mats.glow.emissive.clone()},a:{value:0},t:{value:0},L:{value:L}},vertexShader:'varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec3 p;uniform vec3 c;uniform float a,t,L;void main(){float r=length(p.xy)/L;float w=smoothstep(.93,1.,sin(r*26.-t*12.)*.5+.5);gl_FragColor=vec4(c,a*(1.-r)*(.22+.5*w));}'}));
 const hp=rig.bones.head[1];beam.position.set(rig.eye[0]-hp[0],rig.eye[2]-hp[2],0);beam.visible=false;bones.head.add(beam);
 const vents=(rig.vents||[]).map(v=>{const o=new THREE.Object3D(),bp=rig.bones[v.b][1];o.position.set(v.p[0]-bp[0],v.p[2]-bp[2],-(v.p[1]-bp[1]));o.quaternion.setFromUnitVectors(V3(0,1,0),V3(v.d[0],v.d[2],-v.d[1]).normalize());bones[v.b].add(o);let f=null;if(v.k==='lamp'){f=new THREE.Mesh(coneG,coneM);f.frustumCulled=false;const L=Math.max(3,M.l*.55);f.scale.set(L*.2,L,L*.2);o.add(f);const h=new THREE.Sprite(haloM.l);h.scale.setScalar(v.r*5);o.add(h)}else if(v.k==='ex'||v.k==='gun'){f=new THREE.Mesh(flameG,flameM);f.visible=false;f.frustumCulled=false;o.add(f)}return{o,f,k:v.k,g:v.g,r:v.r,s:rnd()*9,n:-1}});
 for(const v of rig.nav||[]){const h=new THREE.Sprite(haloM[v.c]),bp=rig.bones[v.b][1];h.position.set(v.p[0]-bp[0],v.p[2]-bp[2],-(v.p[1]-bp[1]));h.scale.setScalar(v.r*2.6);bones[v.b].add(h)}
 return{id,M,actor,rig:new Rig(rig,bones,actor),info:rig,glow:mats.glow,hot:mats.heat,lamp:mats.lamp,skin,all,beam,vents,feet:[],x:{fans:(rig.fans||[]).map(n=>bones[n]),flaps:(rig.flaps||[]).map(([n,s])=>[bones[n],s]),radar:(rig.radar||[]).map(n=>bones[n]),scanR:0,spin:(rig.spin||[]).map(n=>bones[n]),fan:0,flap:0,gat:0}}}
const bare=o=>o.skin.forEach(m=>m.visible=!$('bare').checked);
// ---- 弾: 曳光弾・誘導弾・光線 ----
const shots=[],add=c=>new THREE.MeshBasicMaterial({color:c,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,toneMapped:false});
const tracerG=new THREE.CylinderGeometry(.5,.15,1,8),misG=new THREE.CylinderGeometry(.12,.5,1,10),misM=new THREE.MeshStandardMaterial({color:0xdad6ca,roughness:.4,metalness:.4}),beamG=new THREE.CylinderGeometry(1,1,1,12,1,true);beamG.translate(0,.5,0);const UP=V3(0,1,0);
function fire(v,m){v.o.getWorldPosition(w3);v.o.getWorldQuaternion(qv);d3.set(0,1,0).applyQuaternion(qv);const g=v.g;let o;
 if(g==='mis'){o=new THREE.Mesh(misG,misM);o.scale.set(v.r*.7,v.r*4,v.r*.7);o.userData={v:d3.clone().multiplyScalar(5),sp:sea?9:16,l:1.7,k:'mis',r:v.r,c:rnd()*6.28}}
 else{const c=g==='rail'?0x9fe8ff:0xffc266;o=new THREE.Mesh(tracerG,o?.material||tracerM[g==='rail'?1:0]);const L=g==='rail'?v.r*34:g==='gat'?v.r*9:v.r*11;o.scale.set(v.r*(g==='gat'?.35:.7),L,v.r*(g==='gat'?.35:.7));o.userData={v:d3.clone().multiplyScalar(g==='rail'?150:75),l:g==='rail'?.4:.8,k:'t',r:v.r}}
 if(g==='gat')o.userData.v.y+=(rnd()-.5)*2,o.userData.v.z+=(rnd()-.5)*2;o.position.copy(w3);o.quaternion.copy(qv);S.add(o);shots.push(o);v.fl=g==='gat'?.05:.1;if(g==='mis'){const f=new THREE.Mesh(flameG,flameM);f.rotation.x=Math.PI;f.position.y=-.5;f.scale.set(.75,2.2,.75);o.add(f)}}
const tracerM=[add(0xffb84d),add(0x9fe8ff)],beamM=add(0xffffff);
function stepShots(dt,m){for(let i=shots.length-1;i>=0;i--){const o=shots[i],u=o.userData;u.l-=dt;if(u.k==='mis'){const s=u.v.length()+u.sp*dt*2.4;u.v.normalize();u.v.y+=((o.position.y>2.5?-.35:.25)+Math.sin(u.l*9+u.c)*.25)*dt*2;u.v.z+=Math.cos(u.l*8+u.c)*.5*dt*2;u.v.x+=dt*2.2;u.v.normalize().multiplyScalar(Math.min(s,u.sp*2));o.quaternion.setFromUnitVectors(UP,d3.copy(u.v).normalize());if(dt>0&&sea&&rnd()<.4)emit(o.position.x,o.position.y,o.position.z,0,.3,0,u.r*.5,4,.7)}
  o.position.addScaledVector(u.v,dt);if(u.l<=0||o.position.y<.05){if(o.position.y<.1)puff(o.position.x,.1,o.position.z,4,2,.4);S.remove(o);shots.splice(i,1)}}
 const on=cur.clip==='shoot';for(const v of m.vents)if(v.k==='gun'){v.fl=Math.max(0,(v.fl||0)-dt);if(!on){v.n=-1;if(v.bm)v.bm.visible=false;continue}const t=cur.t;
  if(v.g==='beam'){if(!v.bm){v.bm=new THREE.Mesh(beamG,beamM);v.bm.frustumCulled=false;v.o.add(v.bm)}const b0=cur.v===9?1.7:.6,b1=cur.v===9?2.1:cur.v===6?1.5:2.6,w=t>b0&&t<b1;v.bm.visible=w;if(w){v.bm.material=v.bm.userData.m??=add(m.glow.emissive.clone().lerp(new THREE.Color(1,1,1),.35));const q=v.r*(.42+.12*Math.sin(t*70))*Math.min(1,(t-b0)*9,(b1-t)*9);v.bm.scale.set(q,60,q)}continue}
  let n=-1;if(v.g==='gat')n=cur.v===9?-1:t>.5&&t<2.7?Math.floor((t-.5)*16):-1;else shotTimes(cur.v).forEach((s,i)=>{if(t>s+(v.s%.18)&&(v.g==='can'||(v.g==='rail'?i%3===0:(i+Math.floor(v.s))%2===0)))n=i});if(n>v.n&&dt>0){v.n=n;fire(v,m)}}}
// ---- 状態 ----
let loading=false;const cur={id:null,m:null,clip:'idle',v:0,t:0,pose:{},from:null,fade:1,mode:'hand',d:0,shake:0,heat:.15};
function play(c,v=0){cur.from=cur.pose;cur.fade=0;cur.clip=c;cur.v=v;cur.t=0;cur.d=0;ui()}
// 同じ動作をもう一度押すと次の変化へ進む
function choose(c){if(cine.on)cine.next='wide';setMode('hand');play(c,cur.clip===c?(cur.v+1)%10:0)}
// 自動: 台本どおり、または無作為に、動作をどんどん切り替える
const dir=new Director(),CUT=new Set(['attack','evade','jump','down','shoot','turn','threat','boot']);


let order=[],guests=[],kind='',generation=0;
function habitat(){
 const k=$('land').value==='auto'?story(cur.m.M)[0]:$('land').value;
 const I=cur.m.info;
 env(k==='sea');terrain.show(k,I.cls==='fly'||I.cls==='hover'?1.65:I.legs.length?I.ref:0);
}
$('land').onchange=()=>{if(cur.m){habitat();fit()}};
$('hike').onclick=()=>{
 if(!cur.m)return;
 $('land').value='ridge';habitat();setMode('hand');play('walk');fit();
};
$('toe').oninput=()=>$('angle').textContent=$('toe').value+'°';
$('fixed').onchange=()=>{if($('fixed').checked)cineOn(false)};
// 骨格と歩行位相だけを分け、形状・材質は共有する。
function herdMember(lead){
 const actor=cloneSkeleton(lead.actor),bones={},skin=[],skeletons=new Set();
 actor.traverse(o=>{
   if(o.name)bones[o.name]=o;
   if(o.isSkinnedMesh){
     if(!skeletons.size)skeletons.add(o.skeleton);else o.skeleton=skeletons.values().next().value;
     if(lead.skin.some(x=>x.geometry===o.geometry))skin.push(o);
   }else if(o.isMesh||o.isSprite)o.visible=false;
 });
 return {actor,info:lead.info,M:lead.M,rig:new Rig(lead.info,bones,actor),
   x:{},skin,skeletons,vents:[],beam:{visible:false}};
}
// 次の機体と共演者の準備が終わるまで、現在のシーンを動かし続ける。
let transition=null,pending=null,spare=null,waterTime=0;
const composite=compositor(R);
async function advance(){
 const token=generation,id=following(),ids=[id,...story(BY[id]).slice(3)];
 pending=token;
 try{
   await Promise.all(ids.map(key=>load(key).then(prep)));
   if(token!==generation||cur.mode!=='tour'||cur.id!==cur.m.id)return;
   if(!calm)startFade(ids);
   await pick(id,true);
 }catch(error){
   console.error(error);
   if(token===generation){cur.id=id;failed()}
 }finally{if(pending===token)pending=null}
}
function startFade(ids){
 const layer=document.createElement('div');layer.className='dissolve';
 const line=$('caption').cloneNode(true);line.removeAttribute('id');line.className='oldLine';
 const title=document.querySelector('header').cloneNode(true);
 title.querySelectorAll('[id]').forEach(o=>o.removeAttribute('id'));
 layer.append(title,line);$('stage').append(layer);
 // 同じ機種が連続で登場するときだけ、古い側の骨格を複製する。
 function retain(m){
   if(!ids.includes(m.id))return m;
   const copy=herdMember(m);
   Object.assign(copy,{id:m.id,dip:m.dip,pace:m.pace});
   copy.x.toe=m.x.toe;
   S.remove(m.actor);S.add(copy.actor);
   m.actor.position.set(0,0,0);m.actor.rotation.y=0;m.actor.scale.setScalar(1);
   m.actor.updateMatrixWorld(true);
   return copy;
 }
 transition={layer,world,lead:retain(cur.m),group:guests.map(retain),kind,
   camera:cam.clone(),target:orb.target.clone(),drone:cine.on,wet:sea,t:cur.t,elapsed:0};
 guests=[];cur.m=null;
 world=spare??createWorld();spare=null;
 ({S,sun,terrain,objects,env}=world);
 S.add(pts);
}
function finishFade(){
 if(!transition)return;
 const old=transition;transition=null;
 old.layer.remove();
 $('caption').style.opacity=document.querySelector('header').style.opacity='';
 for(const m of [old.lead,...old.group]){
   old.world.S.remove(m.actor);
   m.skeletons?.forEach(sk=>sk.dispose());
   m.actor.scale.setScalar(1);m.actor.position.set(0,0,0);m.actor.rotation.y=0;
   m.actor.updateMatrixWorld(true);
 }
 old.world.objects.clear();spare=old.world;
}
function renderFrame(dt){
 if(!calm)waterTime+=dt;
 const old=transition;
 let blend=1;
 if(old){
   old.elapsed+=dt;
   const u=Math.min(1,old.elapsed/FADE);
   blend=u*u*(3-2*u);
   if(u===1)finishFade();
   else{
     old.layer.style.opacity=Math.max(0,1-blend*2);
     $('caption').style.opacity=document.querySelector('header').style.opacity=Math.max(0,blend*2-1);
     const {world:w,lead:m,camera:c,target}=old;
     old.t+=dt;
     const p=action(old.kind,old.t,m);
     w.move((p.speed||0)*dt);
     if(w.terrain.land&&['fly','hover'].includes(m.info.cls))
       p.ry=(p.ry||0)+flightClearance(m,w.terrain.land,p);
     m.x.fan=(m.x.fan||0)+dt*15;m.x.scanR=(m.x.scanR||0)+dt*2;
     m.rig.apply(p,old.t,m.x);
     groupStep(old.t,w,m,old.group,old.kind);
     if(old.drone&&cine.on){
       c.position.sub(target).applyAxisAngle(UP,.11*dt).add(target);
       c.lookAt(target);
     }
     c.aspect=cam.aspect;c.updateProjectionMatrix();
     R.render(w.S,c);composite.previous();
   }
 }
 R.render(S,cam);
 composite.draw(blend,old?.wet??false,sea,waterTime);
}
function clearScene(){
 generation++;objects.clear();kind='';
 for(const m of guests){
   S.remove(m.actor);m.skeletons?.forEach(sk=>sk.dispose());m.actor.position.set(0,0,0);m.actor.rotation.y=0;m.actor.scale.setScalar(1);
   m.actor.updateMatrixWorld(true);
 }
 guests=[];$('caption').hidden=true;
}
function following(){return order[(order.indexOf(cur.m.id)+1)%order.length]}
function begin(){
 clearScene();const token=generation,lead=cur.m;
 const [,k,line,...ids]=story(lead.M);kind=k;
 play(clipFor(k),['attack','evade','drink','graze'].includes(k)?1:0);cur.fade=1;
 $('act').textContent='';$('caption').hidden=false;$('caption').textContent=line;
 objects.place(k,lead);cine.s=null;cine.next='wide';
 Promise.all(ids.map(load)).then(group=>{
   if(token!==generation||cur.m!==lead)return;
   const large=k==='herd'&&!ids.length;
   guests=large?Array.from({length:18},()=>herdMember(lead)):group;
   guests.forEach((m,i)=>{
     const herd=k==='herd',scale=large?.78+.21*((i*17)%19)/19:Math.min(1,lead.M.l/m.M.l*(herd?.83:1));
     const gap=lead.M.x1+m.M.x1*scale+(k==='greet'?-lead.info.ref*.09:lead.info.ref*.53);
     m.actor.scale.setScalar(scale);m.actor.rotation.y=herd?0:Math.PI;
     if(herd)m.pace=(sample('walk',0,lead.info).speed||1)/(scale*(sample('walk',0,m.info).speed||1));
     if(large){
       const row=Math.floor(i/3),col=i%3-1;
       m.actor.position.set((col*1.16+Math.sin(row*3.7)*.37)*lead.M.l,0,
         -(row+1)*lead.M.w*1.32+Math.sin(i*4)*lead.M.w*.17);
     }else if(herd)m.actor.position.set((i?-.36:.38)*lead.M.l,0,(i?1:-1)*(lead.M.w+m.M.w*scale)*.75);
     else m.actor.position.set(gap,0,0);
     m.beam.visible=false;m.vents.forEach(v=>{if(v.f&&v.k!=='lamp')v.f.visible=false;if(v.bm)v.bm.visible=false});
     S.add(m.actor);bare(m);m.actor.updateMatrixWorld(true);
   });
   if(guests.length){fit();cine.s=null;cine.next='wide';cur.t=0}
 }).catch(console.error);
}
function groupStep(t,w=world,lead=cur.m,group=guests,kindName=kind){
 const kind=kindName;
 w.objects.step(t);
 group.forEach((m,i)=>{
   const k=kind==='attack'?'evade':kind==='evade'?'attack':kind;
   const time=k==='herd'?t*m.pace+.27+i*.43:k==='greet'?t+.65:t;
   m.x.land=w.terrain.land;m.x.toe=lead.x.toe;m.rig.apply(action(k,time,m),time,m.x);
 });
}
function setMode(m){finishFade();clearScene();document.body.classList.toggle('tour',m==='tour');if(cur.m&&cur.mode==='tour'){cine.s=null;cine.next='wide';fit()}
cur.mode=m;
 if(!still&&cur.id)try{history.replaceState(null,'',m==='tour'?location.pathname+location.search:'#'+cur.id)}catch{}
 for(const b of $('mode').children)b.setAttribute('aria-pressed',b.dataset.m===m);if(m==='hand')$('act').textContent=''}
function next(){const s=dir.next(cur.mode,BY[cur.id].c,cur.clip,CLIPS);play(s.c,s.v);cur.d=s.d||0;$('act').textContent=(dir.n?`${dir.name} ${dir.i}/${dir.n}`:dir.name)+`　${ACTS[s.c][0]}・${ACTS[s.c][1][s.v]}`;
 if(cine.on&&cine.s&&CUT.has(s.c)&&(cine.s.k||cine.t>cine.s.d*.55))cine.t=1e9} // 大きな動きの頭で画面を切り替える
$('mode').onclick=e=>{const b=e.target.closest('button');if(!b)return;setMode(b.dataset.m);if(cur.mode==='tour'&&cur.m){begin();prefetch()}else if(cur.mode!=='hand'&&cur.m){dir.reset();next()}};
function frameOf(){const M=cur.m.M,I=cur.m.info,air=I.mid!=null&&!I.legs.length||I.cls==='hover';const H=air?Math.max(M.h-I.mid,I.span?I.span*.42:1.2)*2:M.h;if(guests.length){
 const herd=kind==='herd',other=guests[0],right=other.actor.position.x-other.M.x0*other.actor.scale.x;
 if(guests.length>8)return {cx:(M.x0+M.x1)/2,cy:M.h*.55,H:M.w*6,W:M.l*3.9};
 if(!herd)return {cx:(M.x0+right)/2,cy:M.h*.48,H:H*1.35,W:right-M.x0};
 return {cx:(M.x0+M.x1)/2,cy:M.h*.45,H:H*1.6,W:M.l*1.8+M.w};
 }
 return{cx:(M.x0+M.x1)/2,cy:air?I.mid:M.h*.46,H:H*1.12,W:(M.l*.84+M.w*.5)*1.08}}
function fit(first){const f=frameOf(),a=cam.aspect,dir=first?V3(.66,.2,.84).normalize():cam.position.clone().sub(orb.target).normalize(),vf=Math.tan(cam.fov*Math.PI/360),d=Math.max(f.H*.6/vf,f.W*.5/(vf*a))+f.W*.14;
 orb.target.set(f.cx,f.cy,guests.length>8?-cur.m.M.w*3.6:0);cam.position.copy(orb.target).addScaledVector(dir,d);orb.minDistance=d*.25;orb.maxDistance=Math.min(d*1.8,110);S.fog.near=sea?d*.7:d+8;S.fog.far=sea?d*1.6+34:d*1.5+75;
 const s=Math.max(f.W*.62,cur.m.M.h*.8,4);Object.assign(sun.shadow.camera,{left:-s,right:s,top:s,bottom:-s,near:.5,far:s*7});sun.shadow.camera.updateProjectionMatrix();sun.shadow.normalBias=.004*s;sun.target.position.set(f.cx,f.cy*.6,0);sun.position.set(f.cx+s*1.6,f.cy*.6+s*2.1,s*1.6);
 // 旋回時の尾・翼端と、後続の列まで進路に含める。
 const width=Math.max(...[cur.m,...guests].map(m=>
   Math.abs(m.actor.position.z)+m.actor.scale.x*(Math.hypot(m.M.w,m.M.l)*.55+m.info.ref*.65)));
 terrain.corridor(Math.max(5,width));
}
function size(){const w=$('stage').clientWidth,h=$('stage').clientHeight;R.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();pts.material.uniforms.h.value=h*R.getPixelRatio()/(2*Math.tan(cam.fov*Math.PI/360));if(loading&&cur.m)R.render(S,cam)}
// 読み込み中: 前の機体を止めて灰色に沈め、次の機体の絵・名前・進み具合を前面に出す
let bt=0;
function progress(k,t){k=Math.min(1,k);$('bar').style.transform=`scaleX(${k})`;$('load').setAttribute('aria-valuenow',Math.round(k*100));$('pct').textContent=Math.round(k*100)+'%';if(t)$('ltxt').textContent=t}
function busy(M){clearTimeout(bt);if(!M){loading=false;$('stage').classList.remove('busy');$('load').hidden=true;$('stage').removeAttribute('aria-busy');return}
 $('load').classList.remove('bad');$('retry').hidden=true;$('lname').textContent=`${M.n} ${M.y}`;$('lpic').style.backgroundPosition=`${M.i%10/9*100}% ${Math.floor(M.i/10)/9*100}%`;$('ltxt').textContent='読み込み中';progress(0);
 const show=()=>{loading=true;$('stage').classList.add('busy');$('load').hidden=false;$('stage').setAttribute('aria-busy','true')};if(cache.get(M.id)?.done)return;if(cur.m&&!loading)bt=setTimeout(show,90);else show()}
function failed(){finishFade();transition=null;clearTimeout(bt);loading=true;$('stage').classList.add('busy');$('load').hidden=false;$('load').classList.add('bad');$('ltxt').textContent='読み込めなかった';$('pct').textContent='';$('retry').hidden=false}
$('retry').onclick=()=>pick(cur.id,true);
// 手が空いたら前後の機体を先に取り込んでおく
const prep=async m=>{if(m.ready)return;await R.compileAsync(m.actor,cam,S);m.ready=true};
let pf=0;function prefetch(){clearTimeout(pf);const c=navigator.connection;if(still||c?.saveData||/2g/.test(c?.effectiveType||''))return;pf=setTimeout(async()=>{const i=CAT.m.findIndex(m=>m.id===cur.id),n=CAT.m.length,at=cur.id;
 const ids=cur.mode==='tour'?[following(),...story(BY[following()]).slice(3)]:[CAT.m[(i+1)%n].id,CAT.m[(i+n-1)%n].id];
 for(const id of ids){if(loading||cur.id!==at)return;await load(id).then(prep).catch(()=>{})}
 if(!calm&&cur.mode==='tour'&&at===cur.id&&!transition){
   spare??=createWorld();
   const next=BY[following()];
   spare.terrain.prepare($('land').value==='auto'?story(next)[0]:$('land').value);
 }
 },1100)}
async function pick(id,auto=false){if(!auto&&cur.mode==='tour')setMode('scene');const M=BY[id];cur.id=id;$('name').textContent=`${M.n} ${M.y}`;$('desc').textContent=`No.${M.no}　${M.t}　全長${M.l.toFixed(1)}m　高さ${M.h.toFixed(1)}m`;ui();mark();busy(M);
 if(!still&&cur.mode!=='tour')try{history.replaceState(null,'','#'+id)}catch{}
 try{const m=await load(id);if(cur.id!==id)return;env(M.c==='sea');if(!m.ready){progress(.95);await prep(m);if(cur.id!==id)return}clearScene();if(cur.m)S.remove(cur.m.actor);for(const o of shots.splice(0))S.remove(o);cur.m=m;S.add(m.actor);bare(m);habitat();$('hike').disabled=!m.info.legs.length||m.info.cls==='hover';$('toe').disabled=!m.info.legs.some(l=>!l.sp||l.b.length>2);cur.pose={};cur.from=null;cur.fade=1;cur.t=0;busy(null);ui();fit(!$('fixed').checked||!cam.position.lengthSq());cine.used=[];cine.next='wide';cine.s=null;if(cur.mode==='tour')begin();else if(cur.mode!=='hand'){dir.reset();next()}}catch(e){console.error(e);if(cur.id===id)failed()}
 prefetch()}
const move=d=>{const i=CAT.m.findIndex(m=>m.id===cur.id);pick(CAT.m[(i+d+CAT.m.length)%CAT.m.length].id)};
$('prev').onclick=()=>move(-1);$('next').onclick=()=>move(1);
$('clips').innerHTML=CLIPS.map(i=>`<button id="a-${i}">${ACTS[i][0]}</button>`).join('');
$('clips').onclick=e=>{const b=e.target.closest('button');if(b){choose(b.id.slice(2));b.scrollIntoView({inline:'nearest',block:'nearest'})}};
$('vars').onclick=e=>{const b=e.target.closest('button');if(b){setMode('hand');play(cur.clip,+b.dataset.v)}};
$('bare').onchange=()=>{if(cur.m)bare(cur.m);guests.forEach(bare)};$('cine').onchange=e=>cineOn(e.target.checked);
let shown='';function ui(){for(const i of CLIPS)$('a-'+i).setAttribute('aria-pressed',i===cur.clip);if(cur.m){const l=moveLabel(cur.m.info);$('a-walk').textContent=l[0];$('a-run').textContent=l[1]}
 const V=$('vars');if(shown!==cur.clip){shown=cur.clip;V.innerHTML=ACTS[cur.clip][1].map((n,i)=>`<button data-v="${i}">${n}</button>`).join('');V.scrollLeft=0}[...V.children].forEach((b,i)=>{const on=i===cur.v;b.setAttribute('aria-pressed',on);if(on&&V.scrollWidth>V.clientWidth)V.scrollTo({left:b.offsetLeft-V.clientWidth/2+b.offsetWidth/2,behavior:calm?'auto':'smooth'})})}
// ---- 一覧 ----
let cat='all';const kata=s=>s.normalize('NFKC').toLowerCase().normalize('NFD').replace(/[\u3099\u309a]/g,'').replace(/[ぁ-ゖ]/g,c=>String.fromCharCode(c.charCodeAt(0)+96));
const show=on=>{$('pick').hidden=!on;if(on){mark();document.querySelector('#list [aria-pressed=true]')?.scrollIntoView({block:'center'})}else $('open').focus({preventScroll:true})};
function draw(){const q=kata($('q').value.trim()),L=$('list');L.replaceChildren();let n=0;for(const[c,nm]of CAT.cats){if(cat!=='all'&&cat!==c)continue;const ms=CAT.m.filter(m=>m.c===c&&(!q||kata(`${m.n}${m.y}${m.t}${m.no}${m.id}${nm}`).includes(q)));if(!ms.length)continue;n+=ms.length;
  const h=document.createElement('h2'),g=document.createElement('div');h.textContent=`${nm}　${ms.length}`;g.className='grid';for(const m of ms){const b=document.createElement('button'),i=document.createElement('i'),a=document.createElement('b'),s=document.createElement('span');b.dataset.id=m.id;i.style.backgroundPosition=`${m.i%10/9*100}% ${Math.floor(m.i/10)/9*100}%`;a.textContent=m.n;s.textContent=m.t.replace(/型$/,'');b.append(i,a,s);g.append(b)}L.append(h,g)}
 if(!n){const p=document.createElement('p');p.textContent='該当する機体がない。動物名の一部や別の読みで試す。';L.append(p)}mark()}
function mark(){document.querySelectorAll('#list button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.id===cur.id));document.querySelectorAll('#cats button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.c===cat))}
$('list').onclick=e=>{const b=e.target.closest('button');if(b){pick(b.dataset.id);if(innerWidth<980)show(false)}};
$('cats').onclick=e=>{const b=e.target.closest('button');if(!b)return;cat=b.dataset.c;draw();$('list').scrollTop=0;b.scrollIntoView({inline:'center',block:'nearest'})};
$('q').oninput=()=>{if($('q').value)cat='all';draw()};$('open').onclick=()=>show(true);$('close').onclick=()=>show(false);
$('any').onclick=()=>{let m;do m=CAT.m[Math.floor(rnd()*CAT.m.length)];while(m.id===cur.id);pick(m.id);if(innerWidth<980)show(false)};
$('readLore').onclick=()=>$('lore').showModal();
addEventListener('keydown',e=>{if($('lore').open)return;if(e.key==='Escape'&&!$('pick').hidden)show(false);if(e.target.tagName==='INPUT')return;if(e.key==='ArrowRight')move(1);if(e.key==='ArrowLeft')move(-1)});
// ---- 更新 ----

function step(dt){const m=cur.m;if(!m)return;cur.t+=dt;const I=m.info,d=clipLen(cur.clip,I,cur.v);
 if(cur.mode==='tour'){
   if(cur.t>=DURATION&&pending===null&&cur.id===m.id)advance();
 }else if(cur.mode!=='hand'){if(cur.t>(cur.clip==='sleep'?Math.min(d,5):d||cur.d||3))next()}else if(d&&cur.t>d&&cur.clip!=='down')play('idle');
 let p=cur.mode==='tour'?action(kind,cur.t,m):sample(cur.clip,cur.t,I,cur.v);if(cur.fade<1){cur.fade=Math.min(1,cur.fade+dt/.32);const f=cur.fade;p=mixPose(cur.from||p,p,f*f*(3-2*f))}cur.pose=p;
 cur.heat+=(p.heat-cur.heat)*Math.min(1,dt*2.2);const H=cur.heat,dm=1-Math.min(1,p.dim||0),purge=p.purge!=null?p.purge:cur.clip==='idle'?Math.max(0,Math.sin(cur.t*1.05-1.2)-.8)*5:0,op=Math.min(1,Math.max(0,(H-.28)*1.9)+purge);
 m.x.fan+=dt*(5+34*H);m.x.scanR+=dt*(cur.clip==='search'?4.2:1.7);{const q=(cur.t*1.1)%1;haloM.r.opacity=haloM.g.opacity=q<.16||q>.28&&q<.36?1:.12;haloM.w.opacity=(cur.t*.9)%1<.09?1:.06;const lb=dm<.5?0:cur.clip==='search'?.5:cur.clip==='threat'?.42:sea?.34:.13;coneM.uniforms.a.value+=(lb-coneM.uniforms.a.value)*Math.min(1,dt*5);haloM.l.opacity=(.35+lb)*dm;if(m.lamp)m.lamp.emissiveIntensity=(2.2+lb*4)*(.02+.98*dm);if(dm<.2){haloM.r.opacity=haloM.g.opacity=haloM.w.opacity=.03}}m.x.gat+=dt*(cur.clip==='shoot'&&cur.t>.25&&cur.t<2.8?32:.0);m.x.flap+=(op*1.15-m.x.flap)*Math.min(1,dt*9);
 const vx=p.speed||0,sc=Math.max(.35,Math.min(1.6,I.ref/3)),wet=sea;world.move(vx*dt);
 if(terrain.land&&(I.cls==='fly'||I.cls==='hover')){
   p={...p,ry:(p.ry||0)+flightClearance(m,terrain.land,p)};
   cur.pose=p;
 }
 m.x.land=terrain.land;m.x.toe=+$('toe').value*Math.PI/180;m.rig.apply(p,cur.t,m.x);if(cur.mode==='tour')groupStep(cur.t);
 m.glow.emissiveIntensity=(1.5*(1+1.6*Math.max(0,H-.3))+2.4*(p.glowX||0))*(.03+.97*dm);if(m.hot)m.hot.emissiveIntensity=(.5+3.4*H+purge+3*(p.boost||0))*(.05+.95*dm);m.beam.visible=(p.scan||0)>.05&&dm>.5;m.beam.material.uniforms.a.value=(p.scan||0)*1.2;m.beam.material.uniforms.t.value=cur.t;
 if(dt>0){I.legs.forEach((l,i)=>{const y=p['y'+i]||0,was=m.feet[i]||0,b=m.rig.b[l.b[l.b.length-1]],th=.05*sc;if(was>th&&y<=th&&I.cls!=='hover'&&!(p.tuck>.02)){const n=I.legs.length;b.getWorldPosition(w3);puff(w3.x,.06+(terrain.land?.height(w3.x,w3.z)||0),w3.z,n>8?1:cur.clip==='walk'?3:7,1.3*sc+.3,.5*sc+.1)}m.feet[i]=y});
  if(p.hitB||p.hitT){m.rig.b.root.getWorldPosition(w3);const q=M_(m),n=p.hitB>1?40:9;if(p.hitT)puff(w3.x+q*.3,.1,w3.z,5,2.6*Math.max(.6,sc),.7*sc);else{puff(w3.x+(rnd()-.3)*q*.4,w3.y+(rnd()-.3)*q*.15,w3.z+q*.12,n,6*Math.max(.6,sc),.06+.03*sc,1);}}
  if(p.smoke>.6&&rnd()<dt*2.2){m.rig.b.root.getWorldPosition(w3);puff(w3.x+(rnd()-.5)*M_(m)*.35,w3.y+.2,w3.z+(rnd()-.5),5,2.5,.05+.02*sc,1)}
  if(p.hit){const h=I.bones.head[1];w3.set(I.mouth[0]-h[0],I.mouth[2]-h[2],-(I.mouth[1]-h[1]));m.rig.b.head.localToWorld(w3);puff(w3.x,w3.y,w3.z,5,5*Math.max(.6,sc),.05+.03*sc,1)}}
 stepShots(dt,m);const blast=Math.max(0,(p.boost||0)*1.25,p.dim?0:Math.max(0,H-.62)*(p.boost!=null?1.1:1.5));flameM.uniforms.t.value=cur.t;flameM.uniforms.a.value=.95;flameM.uniforms.w.value=wet?1:0;
 for(const v of m.vents){if(v.k==='lamp')continue;if(v.f){const on=v.k==='gun'?v.fl>0:blast>.05;v.f.visible=on;if(on){const f=.75+.25*Math.sin(cur.t*47+v.s)+.15*Math.sin(cur.t*83+v.s*3);v.f.scale.set(v.r*.92,v.r*(v.k==='gun'?9:4+9*blast)*(.94+.06*f),v.r*.92)}}
  if(dt<=0||v.k!=='in')continue;const rate=5*H;if(rnd()>rate*dt*(m.vents.length>12?.6:1))continue;v.o.getWorldPosition(w3);d3.set(0,1,0).applyQuaternion(v.o.getWorldQuaternion(qv));
  if(v.k==='in'){if(wet)continue;const D=v.r*4.5+.3;emit(w3.x+d3.x*D+(rnd()-.5)*v.r*2,w3.y+d3.y*D+(rnd()-.5)*v.r*2,w3.z+d3.z*D+(rnd()-.5)*v.r*2,-d3.x*D*2.6,-d3.y*D*2.6,-d3.z*D*2.6,v.r*.32,5,.36)}
  else{const sp=(v.k==='ex'?2+6*H:1.1+op)*Math.sqrt(sc);emit(w3.x,w3.y,w3.z,d3.x*sp,d3.y*sp+.2,d3.z*sp,v.r*(wet?.7:v.k==='ex'?1.5:2),wet?4:2,wet?1.8:1.0+.4*rnd())}}
 stepP(dt,vx);cur.shake=calm?0:(p.quake||0)*.07*sc}
const M_=m=>Math.min(m.M.l,9);
// ---- カメラ演出: 見せ場を中心にゆっくり動き、数秒ごとに視点を切り替える ----
// az=水平角(0で正面,πで背後) el=仰俯角 k=画面に収める大きさ(m) fov=画角。値の組は[始,終]
const cine={on:false,s:null,t:0,used:[],next:'wide',c:new THREE.Vector3(),last:''},cp=new THREE.Vector3();
const bonePos=(m,n,o)=>(m.rig.b[n]?(m.rig.b[n].getWorldPosition(o),true):false);
const headLen=I=>Math.hypot(...I.mouth.map((v,i)=>v-I.bones.head[1][i]))||I.ref*.3;
const LEGN=(I,front)=>{const L=I.legs.filter(l=>l.b[0].endsWith('_r'));return L.length?(front?L.find(l=>l.front)||L[L.length>2?1:0]:L[0]).b:null};
const center=(m,f,o)=>guests.length?o.set(f.cx,f.cy,0):o.set(f.cx+(cur.pose.rx||0)*.85,f.cy+Math.max(0,cur.pose.ry||0)*.45,(cur.pose.rz||0)*.6);
const ventOf=(m,ks)=>m.vents.filter(v=>ks.includes(v.k)&&v.o&&v.o.getWorldPosition(cp).z>-.05).sort((a,b)=>b.r-a.r)[0];
const SHOT={
 drone:(m,I,f)=>{
   const n=guests.length>8?0:order.indexOf(m.id)%3;
   return {p:o=>center(m,frameOf(),o),az:[[.65,1.62],[2.28,1.22],[1.75,.68]][n],
    el:[[.73,.19],[.24,.84],[.56,.21]][n],full:guests.length&&cam.aspect<1?1.22:1.1,d:cur.mode==='tour'?DURATION:5};
 }, // いずれも (m,I,f)=>{p:注視点を書き込む関数, az,el,k,fov,d:秒}。撮れない機体ではnull
 wide:(m,I,f)=>({p:o=>center(m,f,o),az:[.72,1.12],el:[.16,.22],full:.84,d:6.5}),
 hero:(m,I,f)=>({p:o=>{center(m,f,o);o.x+=f.W*.12;o.y+=f.H*.06},az:[.62,.36],y:.12,full:.72,fov:46,d:6}), // アオリ
 side:(m,I,f)=>({p:(o,u)=>{center(m,f,o);o.x+=f.W*(-.3+.62*u)},az:[1.5,1.42],el:[.06,.1],full:.5,d:7}), // 尾から頭へ移動撮影
 rear:(m,I,f)=>({p:o=>{center(m,f,o);o.x-=f.W*.08},az:[2.5,2.92],el:[.26,.18],full:.86,d:6}),
 rearlow:(m,I,f)=>({p:o=>{center(m,f,o);o.x-=f.W*.14},az:[2.75,2.4],y:.14,full:.74,fov:44,d:5.5}),
 front:(m,I,f)=>({p:o=>{center(m,f,o);o.x+=f.W*.2},az:[.05,.3],el:[.05,.1],full:.72,d:5.5}),
 top:(m,I,f)=>({p:o=>center(m,f,o),az:[1.9,1.35],el:[.92,.72],full:1.0,d:6}),
 face:(m,I,f)=>({p:o=>{bonePos(m,'head',o);o.x+=headLen(I)*.42},az:[.95,.5],el:[.05,.16],k:headLen(I)*2.3,fov:26,d:5.5}),
 facelow:(m,I,f)=>({p:o=>{bonePos(m,'head',o);o.x+=headLen(I)*.4},az:[.3,.62],el:[-.28,-.16],k:headLen(I)*2.7,fov:30,d:5}),
 foot:(m,I,f)=>{const b=LEGN(I,true);if(!b||I.cls==='hover')return null;return{p:o=>{bonePos(m,b[b.length-1],o);bonePos(m,b[0],cp);o.x=o.x*.35+cp.x*.65;o.y=cp.y*.42;o.z=o.z*.5+cp.z*.5},az:[.9,1.25],y:.1,k:Math.max(.5,I.bones[b[0]][1][2]*1.35),fov:36,d:5.5}},
 sail:(m,I,f)=>{const L=I.sail;if(!L)return null;const a=L[Math.floor(L.length*.35)][0],n=a.endsWith('_l')?a.slice(0,-1)+'r':a,s=Math.min(f.W*.22,f.H*.55);return{p:(o,u)=>{bonePos(m,n,o);o.x+=s*(.5-u);o.y+=s*.32},az:[1.15,1.75],el:[.3,.16],k:s,fov:28,d:6}},
 joint:(m,I,f)=>{const n=(LEGN(I,false)||(I.wings||[]).map(w=>w[0]+'_r'))[0];if(!n)return null;return{p:o=>bonePos(m,n,o),az:[1.9,1.4],el:[.12,.2],k:Math.max(.5,Math.min(f.W*.32,f.H*.7)),fov:28,d:5}},
 gun:(m,I,f)=>{const v=ventOf(m,['gun']);if(!v)return null;const s=Math.min(f.W*.3,f.H*.6);return{p:o=>{v.o.getWorldPosition(o);o.x-=s*.3},az:[.75,1.2],el:[.2,.1],k:s,fov:30,d:5}},
 engine:(m,I,f)=>{const v=ventOf(m,['ex','noz','st']);if(!v)return null;v.o.getWorldPosition(cp);if(cp.x>f.cx)return null;const s=Math.min(f.W*.34,f.H*.7);return{p:o=>{v.o.getWorldPosition(o);o.x+=s*.2},az:[2.65,2.2],el:[.22,.14],k:s,fov:30,d:5}}
};
const FAV={walk:['foot','side','hero','rearlow'],run:['side','rearlow','foot','hero'],shoot:['gun','front','rear','hero'],search:['face','top','hero'],threat:['facelow','hero','front'],attack:['wide','hero','front'],evade:['wide','top'],turn:['top','wide'],jump:['rearlow','wide'],hit:['wide','joint'],down:['wide','hero'],sleep:['face','top'],boot:['face','joint','wide'],feed:['face','side'],back:['front','wide'],idle:['joint','face','engine']};
const ONE=new Set(['attack','evade','jump','down','hit','boot','turn']);
function pickShot(){const m=cur.m,I=m.info,f=frameOf(),all=Object.keys(SHOT);let n=cur.mode==='tour'||cine.next==='wide'?'drone':cine.next;cine.next=null;
 for(let i=0;i<30;i++){if(!n){const fav=[...(FAV[cur.clip]||[]),...(I.sail?['sail']:[])].filter(x=>!cine.used.includes(x)),pool=fav.length&&rnd()<.65?fav:all.filter(x=>!cine.used.includes(x));n=pool[Math.floor(rnd()*pool.length)]||'wide';if(ONE.has(cur.clip)&&SHOT[n](m,I,f)?.k)n=null}
  const s=n&&SHOT[n](m,I,f);if(s){cine.s=s;cine.name=n;cine.used.push(n);if(cine.used.length>6)cine.used.shift();cine.t=0;s.flip=guests.length<9&&n!=='wide'&&!s.k&&rnd()<.4?-1:1;s.p(cine.c,0);return}n=null}
 cine.s=SHOT.wide(m,I,f);cine.s.flip=1;cine.name='wide';cine.t=0;cine.s.p(cine.c,0)}
function cineOn(v){cine.on=v;$('cine').checked=v;if(v){$('fixed').checked=false;cine.next=cine.s?null:'wide';cine.s=null}else{if(cam.fov!==32){const q=Math.tan(cam.fov*Math.PI/360)/Math.tan(32*Math.PI/360);cam.position.sub(orb.target).multiplyScalar(q).add(orb.target);cam.fov=32;cam.updateProjectionMatrix()}}}
orb.addEventListener('start',()=>{if(cine.on)cineOn(false)}); // 触ったら手動操作へ
function cineStep(dt){const m=cur.m,I=m.info;if(!cine.s||cine.next||(cur.mode!=='tour'&&cine.t>cine.s.d))pickShot();const s=cine.s,f=frameOf();cine.t+=dt;const u=Math.min(1,cine.t/s.d),e=u*u*(3-2*u)*.5+u*.5,mix=a=>a[0]+(a[1]-a[0])*e;
 s.p(tgt,e);
 const flock=guests.length>8;
 const approach=cine.name==='drone'&&!calm&&(flock||!guests.length);
 const zoom=approach?e*e*(3-2*e):0;
 if(flock)tgt.z=-m.M.w*3.6*(1-zoom);
 if(terrain.land&&I.cls!=='fly'&&I.cls!=='hover'&&bonePos(m,'root',cp))tgt.y+=cp.y-m.rig.pos0.root.y;
 if(approach&&bonePos(m,'head',cp)){
   const feeding=kind==='drink'||kind==='graze';
   if(feeding)cp.lerp(muzzle(m),.45);
   tgt.lerp(cp,zoom*(flock?.26:feeding?.94:.79));
 }
 cine.c.lerp(tgt,1-Math.exp(-dt*(s.k?5:4)));
 const fov=s.fov||32;if(cam.fov!==fov){cam.fov=fov;cam.updateProjectionMatrix()}
 const az=mix(s.az)*s.flip,a=cam.aspect,vf=Math.tan(fov*Math.PI/360),wd=Math.max(f.H*.8,I.span?I.span*1.5:0),ww=Math.abs(Math.sin(az))*f.W+Math.abs(Math.cos(az))*wd;
 const d=s.k?s.k*.5/(vf*Math.min(1,a*1.15))+s.k*.35:(Math.max(f.H*.6/vf,ww*.5/(vf*a))+ww*.14+Math.abs(Math.cos(az))*f.W*.3)*s.full,D=d*(1.04-.08*e)*(1-zoom)+(flock?f.W*.52:Math.max(f.W*.43,headLen(I)*3.4))*zoom/Math.min(1,a);
 let el;if(s.y!=null)el=Math.asin(Math.max(-.6,Math.min(.6,(Math.max(.28,s.y*f.H*(sea?-1:1)+(sea?.6:0))-cine.c.y)/D)));else el=mix(s.el)*(1-zoom)+.16*zoom+(flock?.29*(1-e):0);
 cam.position.set(cine.c.x+Math.cos(az)*Math.cos(el)*D,Math.max(.25,cine.c.y+Math.sin(el)*D),cine.c.z+Math.sin(az)*Math.cos(el)*D);
 // 視線上の稜線を越える高さまで上昇し、谷の向こうの相手も画面に残す。
 if(terrain.land){
   const land=terrain.land;
   for(const unit of [m,...guests]){
     unit.rig.b.root.getWorldPosition(cp);
     const y=land.height(cp.x,cp.z)+unit.M.h*.16;
     for(let i=1;i<=36;i++){
       const t=i/36,x=cp.x+(cam.position.x-cp.x)*t,z=cp.z+(cam.position.z-cp.z)*t;
       const floor=land.height(x,z)+Math.min(.3,unit.M.h*.1);
       cam.position.y=Math.max(cam.position.y,y+(floor-y)/t);
     }
   }
 }
 orb.target.copy(cine.c);cam.lookAt(cine.c)}
// 描画が追いつかない端末では、解像度と影を段階的に下げる
const Q=[[2,2048],[1.5,2048],[1.25,1024],[1,1024],[.8,512]];let ql=0,qs=0,qn=0;while(ql<Q.length-1&&Q[ql][0]>devicePixelRatio&&Q[ql+1][0]>=devicePixelRatio)ql++;
function quality(ms){if(ms>250||document.hidden){qs=qn=0;return}qs+=ms;if(++qn<45)return;const a=qs/qn;qs=qn=0;if(a>27&&ql<Q.length-1){ql++;R.setPixelRatio(Math.min(devicePixelRatio,Q[ql][0]));if(sun.shadow.mapSize.x!==Q[ql][1]){sun.shadow.mapSize.set(Q[ql][1],Q[ql][1]);sun.shadow.map?.dispose();sun.shadow.map=null}size()}}
let last=0;function frame(n){if(loading||$('lore').open){last=n;return}if(cur.m)quality(n-last);const rt=Math.min(transition?.12:cur.mode==="tour"?.5:.05,(n-last)/1000),dt=rt*+$('speed').value;last=n;step(dt);
 if(cur.m&&cine.on)cineStep(cur.mode==='tour'?dt:rt);else if(cur.m&&!$('fixed').checked){const f=frameOf();tgt.set(f.cx+(cur.pose.rx||0)*.85,f.cy+Math.max(0,cur.pose.ry||0)*.45,(cur.pose.rz||0)*(cur.clip==='evade'?.4:.6));w3.copy(tgt).sub(orb.target).multiplyScalar(.1);orb.target.add(w3);cam.position.add(w3)}
 if(!cine.on)orb.update();cam.position.y=Math.max(cam.position.y,.25+(terrain.land?.height(cam.position.x,cam.position.z)||0));const s=$('fixed').checked?0:cur.shake,o=Math.sin(n*.09)*s;cam.position.y+=o;renderFrame(dt);cam.position.y-=o}
const ro=new ResizeObserver(()=>{size();if(cur.m)fit()});ro.observe($('stage'));size();if(!calm){cur.clip='walk';if(!still){cineOn(true);setMode(location.hash?'scene':'tour')}}ui();
(self.early?.cat||fetch('./catalog.json')).then(r=>r.json()).then(async c=>{CAT=c;order=itinerary(c.m);c.m.forEach((m,i)=>{m.i=i;m.no=String(i+1).padStart(3,'0');BY[m.id]=m});
 for(const[k,n]of[['all','すべて'],...c.cats]){const b=document.createElement('button');b.dataset.c=k;b.textContent=`${n} ${k==='all'?c.m.length:c.m.filter(m=>m.c===k).length}`;$('cats').append(b)}draw();
 const h=location.hash.slice(1);await pick(BY[h]?h:'rex',true)}).catch(e=>{console.error(e);$('load').hidden=false;$('ltxt').textContent='一覧を読み込めなかった。ページを開き直す。'});
if(still)window.mech={dir,next,setMode,cine,cineStep,SHOT,cur,pick,step,cam,orb,R,get S(){return S},get transition(){return transition},fit,size,frameOf,render:(dt=0)=>renderFrame(dt),load};else R.setAnimationLoop(frame);
