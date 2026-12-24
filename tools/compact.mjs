// 配布用GLB(m/*.glb)から、ビューア専用の軽量形式(p/*.bin)を作る
//   node tools/compact.mjs <webフォルダ> [id...]
// 標識の貼り付けと材質ごとの統合を事前に済ませ、左右対称の部品は片側だけ保存する。
// 形式: gzip( u32 JSON長 | JSON | meshoptで符号化した各ストリーム )
import fs from 'node:fs';import path from 'node:path';import zlib from 'node:zlib';import {pathToFileURL} from 'node:url';
import * as THREE from 'three';import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';import {MeshoptEncoder as E} from 'meshoptimizer';import {fuse,makeDecals} from './fuse.mjs';
globalThis.self??=globalThis;await E.ready;
const W=path.resolve(process.argv[2]),only=process.argv.slice(3),decals=makeDecals(await import(pathToFileURL(W+'/decals.js')));
const cat=JSON.parse(fs.readFileSync(W+'/catalog.json'));fs.mkdirSync(W+'/p',{recursive:true});
const other=n=>n.endsWith('_l')?n.slice(0,-2)+'_r':n.endsWith('_r')?n.slice(0,-2)+'_l':n;
let tot=0,totz=0,share=[0,0];
for(const M of cat.m){if(only.length&&!only.includes(M.id))continue;
 const buf=fs.readFileSync(`${W}/m/${M.id}.glb`),J=JSON.parse(buf.subarray(20,20+buf.readUInt32LE(12))),gl=await new GLTFLoader().parseAsync(buf.buffer.slice(buf.byteOffset,buf.byteOffset+buf.length),''),rig=gl.asset.extras.rig;
 const actor=new THREE.Group(),bones={},all=[],skin=[],mk={};actor.add(gl.scene);actor.updateMatrixWorld(true);
 gl.scene.traverse(o=>{if(!o.isMesh){if(rig.bones[o.name])bones[o.name]=o;return}const[b,m]=o.name.split('__');o.userData.bone=b;o.userData.mat=m;o.material=mk[m]??=new THREE.MeshBasicMaterial({name:m});all.push(o);if(m.startsWith('armor'))skin.push(o)});
 for(const n in rig.bones){const w=new THREE.Vector3().setFromMatrixPosition(bones[n].matrixWorld),p=rig.bones[n][1];if(Math.hypot(w.x-p[0],w.y-p[2],w.z+p[1])>2e-3)throw Error(`${M.id} ${n}: 骨の位置が定義と違う`)}
 const dm=new THREE.MeshBasicMaterial({name:'decal'});fuse(actor,all,skin,decals(rig,bones,[...skin],dm),dm);
 const names=all[0].skeleton.bones.map(b=>b.name),bi=Object.fromEntries(names.map((n,i)=>[n,i]));for(const n of names)if(bi[other(n)]===undefined){bi[other(n)]=names.push(other(n))-1}
 let ext=0;for(const x of all){const p=x.geometry.attributes.position.array;for(const v of p)ext=Math.max(ext,Math.abs(v))}const step=Math.max(4e-4,ext/32000),head={v:1,step,rig,names,mats:{},g:[]},blob=[];let off=0;
 const put=(u8)=>{blob.push(Buffer.from(u8));const o=[off,u8.length];off+=u8.length;return o};
 for(const x of all){const g=x.geometry,P=g.attributes.position.array,N=g.attributes.normal.array,B=g.attributes.skinIndex.array,U=g.attributes.uv?.array,I=g.index.array,nv=P.length/3,name=x.material.name;
  // 連結部品に分け、鏡像の相手がある部品は左側だけ残す
  const key=new Map(),rep=new Uint32Array(nv),q=new Int32Array(nv*3);for(let i=0;i<nv*3;i++)q[i]=Math.round(P[i]/step);
  for(let v=0;v<nv;v++){const k=B[v*4]+','+q[v*3]+','+q[v*3+1]+','+q[v*3+2];if(!key.has(k))key.set(k,v);rep[v]=key.get(k)}
  const up=Uint32Array.from({length:nv},(_,i)=>i),find=a=>{while(up[a]!==a)a=up[a]=up[up[a]];return a};
  for(let v=0;v<nv;v++)up[find(v)]=find(rep[v]);for(let t=0;t<I.length;t+=3){up[find(I[t])]=find(I[t+1]);up[find(I[t+1])]=find(I[t+2])}
  const isl=new Map();for(let t=0;t<I.length;t+=3){const r=find(I[t]);let o=isl.get(r);if(!o)isl.set(r,o={t:[],c:[0,0,0],n:0,b:B[I[t]*4],a:[0,0,0]});o.t.push(t);for(let j=0;j<3;j++){const v=I[t+j];for(let d=0;d<3;d++){o.c[d]+=P[v*3+d];o.a[d]+=P[v*3+d]**2}o.n++}}
  const L=[...isl.values()],bk=new Map();for(const o of L){o.c=o.c.map(v=>v/o.n);o.a=o.a.map(v=>v/o.n);const k=o.b+'|'+o.n;(bk.get(k)||bk.set(k,[]).get(k)).push(o)}
  const S=[],Q=[];for(const o of L){if(o.u)continue;let m=null;if(!U)for(const c of bk.get(bi[other(names[o.b])]+'|'+o.n)||[]){if(c===o||c.u)continue;if(Math.abs(c.c[0]-o.c[0])<1e-3&&Math.abs(c.c[1]-o.c[1])<1e-3&&Math.abs(c.c[2]+o.c[2])<1e-3&&o.a.every((v,i)=>Math.abs(v-c.a[i])<4e-3)){m=c;break}}
   o.u=1;if(m){m.u=1;S.push(...(o.c[2]<=0?o:m).t)}else Q.push(...o.t)}
  share[0]+=S.length*2;share[1]+=S.length*2+Q.length;
  [[S,1],[Q,0]].forEach(([T,mir])=>{if(!T.length)return;let ix=new Uint32Array(T.length*3);T.forEach((t,i)=>{for(let j=0;j<3;j++)ix[i*3+j]=I[t+j]});
   // 量子化後に同じになる頂点を統合
   const nm=new Map(),src=[],oc=[];for(let i=0;i<ix.length;i++){const v=ix[i];let a=N[v*4]/127,b=N[v*4+1]/127,c=N[v*4+2]/127;const s=Math.abs(a)+Math.abs(b)+Math.abs(c)||1;a/=s;b/=s;c/=s;if(c<0){const a0=a;a=(1-Math.abs(b))*(a0>=0?1:-1);b=(1-Math.abs(a0))*(b>=0?1:-1)}const e0=Math.round(a*31)*4,e1=Math.round(b*31)*4;const k=[B[v*4],q[v*3],q[v*3+1],q[v*3+2],e0,e1,U?U[v*2]:0,U?U[v*2+1]:0].join();let w=nm.get(k);if(w===undefined){w=src.length;nm.set(k,w);src.push(v);oc.push(e0,e1)}ix[i]=w}
   const D=[];for(let i=0;i<ix.length;i+=3){const[a,b,c]=[ix[i],ix[i+1],ix[i+2]];if(a!==b&&b!==c&&a!==c)D.push(a,b,c)}ix=new Uint32Array(D);
   const[rm,uq]=E.reorderMesh(ix,true,true),pos=new Int16Array(uq*4),nor=new Int8Array(uq*4),uv=U&&new Uint16Array(uq*2);
   rm.forEach((d,s)=>{if(d===0xffffffff)return;const v=src[s];pos.set([q[v*3],q[v*3+1],q[v*3+2],B[v*4]],d*4);nor.set([oc[s*2],oc[s*2+1]],d*4);if(uv){uv[d*2]=Math.round(U[v*2]*65535);uv[d*2+1]=Math.round(U[v*2+1]*65535)}});
   head.g.push({m:name,s:mir,nv:uq,ni:ix.length,p:put(E.encodeVertexBuffer(new Uint8Array(pos.buffer),uq,8)),n:put(E.encodeVertexBuffer(new Uint8Array(nor.buffer),uq,4)),i:put(E.encodeIndexBuffer(new Uint8Array(ix.buffer),ix.length,4)),...(uv?{uv:put(E.encodeVertexBuffer(new Uint8Array(uv.buffer),uq,4))}:{})})})}
 for(const m of J.materials){const p=m.pbrMetallicRoughness||{};head.mats[m.name]={c:p.baseColorFactor||[1,1,1,1],r:p.roughnessFactor??1,k:p.metallicFactor??1,e:m.emissiveFactor||[0,0,0],es:m.extensions?.KHR_materials_emissive_strength?.emissiveStrength??1,a:m.alphaMode==='BLEND'?1:0,d:m.doubleSided?1:0}}
 const js=Buffer.from(JSON.stringify(head)),h=Buffer.alloc(4);h.writeUInt32LE(js.length);const z=zlib.gzipSync(Buffer.concat([h,js,...blob]),{level:9});fs.writeFileSync(`${W}/p/${M.id}.bin`,z);
 M.z=z.length;M.ink=rig.ink;tot+=zlib.gzipSync(buf).length;totz+=z.length;if(only.length)console.log(M.id,'glb.gz',zlib.gzipSync(buf).length,'kj',z.length,'json',zlib.gzipSync(js).length,'geo',off,Object.keys(J.materials[0]),[...new Set(J.materials.flatMap(m=>Object.keys(m.extensions||{})))])}
fs.writeFileSync(W+'/catalog.json',JSON.stringify(cat));console.log('gzip済みGLB',(tot/1e6).toFixed(1),'MB →',(totz/1e6).toFixed(1),'MB',(totz/tot).toFixed(3),'対称率',(share[0]/share[1]).toFixed(2));
