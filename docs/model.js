// ビューア専用の軽量モデル p/*.bin を読む (tools/compact.mjs が m/*.glb から作る)
import * as THREE from 'three';
import {MeshoptDecoder as wasm} from 'three/addons/libs/meshopt_decoder.module.js';
// WebAssemblyが禁止された環境では、同じ形式のJS版デコーダを使う
const dec=wasm.ready.then(()=>wasm).catch(()=>import('https://cdn.jsdelivr.net/npm/meshoptimizer@0.22.0/meshopt_decoder_reference.js').then(m=>m.MeshoptDecoder));
async function gunzip(u8){if(u8[0]!==0x1f||u8[1]!==0x8b)return u8; // 配信側がすでに展開済み
 if(self.DecompressionStream)return new Uint8Array(await new Response(new Blob([u8]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
 return(await import('three/addons/libs/fflate.module.js')).gunzipSync(u8)}
export async function get(url,on){const r=await(self.early?.[url]||fetch(url));if(self.early)delete self.early[url];if(!r.ok)throw Error(r.status);const rd=r.body.getReader(),a=[];let n=0;for(;;){const{done,value}=await rd.read();if(done)break;a.push(value);n+=value.length;on?.(n)}const o=new Uint8Array(n);let k=0;for(const v of a){o.set(v,k);k+=v.length}return o}
const sw=n=>n.endsWith('_l')?n.slice(0,-2)+'_r':n.endsWith('_r')?n.slice(0,-2)+'_l':n;
export async function open(u8,material){const[D,b]=await Promise.all([dec,gunzip(u8)]),jl=new DataView(b.buffer,b.byteOffset).getUint32(0,true),h=JSON.parse(new TextDecoder().decode(b.subarray(4,4+jl))),B=b.subarray(4+jl),rig=h.rig,step=h.step;
 // 骨
 const actor=new THREE.Group(),bones={};for(const n in rig.bones){const o=bones[n]=new THREE.Object3D();o.name=n}
 for(const n in rig.bones){const[p,w]=rig.bones[n],q=p?rig.bones[p][1]:[0,0,0];bones[n].position.set(w[0]-q[0],w[2]-q[2],-(w[1]-q[1]));(p?bones[p]:actor).add(bones[n])}
 actor.updateMatrixWorld(true);const sk=new THREE.Skeleton(h.names.map(n=>bones[n]||actor)),flip=h.names.map(n=>Math.max(0,h.names.indexOf(sw(n))));
 // 同じ材質の対称部・非対称部を1つにまとめ、対称部は鏡像を作って足す
 const by={};for(const g of h.g)(by[g.m]??=[]).push(g);const all=[],S=step*32767;
 for(const m in by){let nv=0,ni=0;for(const g of by[m]){nv+=g.nv*(g.s+1);ni+=g.ni*(g.s+1)}
  const pos=new Int16Array(nv*4),nor=new Int8Array(nv*4),si=new Uint8Array(nv*4),wt=new Uint8Array(nv*4),ix=nv<65536?new Uint16Array(ni):new Uint32Array(ni),uv=by[m][0].uv?new Uint16Array(nv*2):null;let v=0,i=0;
  for(const g of by[m]){const P=new Int16Array(g.nv*4),N=new Int8Array(g.nv*4),I=new Uint32Array(g.ni),s=([o,l])=>B.subarray(o,o+l);
   D.decodeVertexBuffer(new Uint8Array(P.buffer),g.nv,8,s(g.p));D.decodeVertexBuffer(new Uint8Array(N.buffer),g.nv,4,s(g.n));D.decodeIndexBuffer(new Uint8Array(I.buffer),g.ni,4,s(g.i));if(uv){const U=new Uint8Array(uv.buffer,v*4,g.nv*4);D.decodeVertexBuffer(U,g.nv,4,s(g.uv))}
   for(let k=0;k<=g.s;k++){const z=k?-1:1;for(let j=0;j<g.nv;j++){const a=j*4,d=(v+j)*4;pos[d]=P[a];pos[d+1]=P[a+1];pos[d+2]=P[a+2]*z;si[d]=k?flip[P[a+3]]:P[a+3];wt[d]=255;
     let x=N[a]/124,y=N[a+1]/124,w=1-Math.abs(x)-Math.abs(y);if(w<0){const x0=x;x=(1-Math.abs(y))*(x0>=0?1:-1);y=(1-Math.abs(x0))*(y>=0?1:-1)}const l=127/Math.hypot(x,y,w);nor[d]=x*l;nor[d+1]=y*l;nor[d+2]=w*l*z}
    if(k)for(let j=0;j<g.ni;j+=3){ix[i++]=I[j]+v;ix[i++]=I[j+2]+v;ix[i++]=I[j+1]+v}else for(let j=0;j<g.ni;j++)ix[i++]=I[j]+v;v+=g.nv}}
  const G=new THREE.BufferGeometry();G.setAttribute('position',new THREE.BufferAttribute(pos,4,true));G.setAttribute('normal',new THREE.BufferAttribute(nor,4,true));G.setAttribute('skinIndex',new THREE.BufferAttribute(si,4));G.setAttribute('skinWeight',new THREE.BufferAttribute(wt,4,true));if(uv)G.setAttribute('uv',new THREE.BufferAttribute(uv,2,true));G.setIndex(new THREE.BufferAttribute(ix,1));
  const x=new THREE.SkinnedMesh(G,material(m,h.mats[m],rig));x.scale.setScalar(S);x.userData.mat=m;x.castShadow=!['glow','heat','lamp','film','decal'].includes(m);x.receiveShadow=true;x.frustumCulled=false;x.boundingSphere=new THREE.Sphere(new THREE.Vector3(),1);actor.add(x);x.updateMatrixWorld(true);x.bind(sk,x.matrixWorld);all.push(x)}
 return{rig,actor,bones,all}}
