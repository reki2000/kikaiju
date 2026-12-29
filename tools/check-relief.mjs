import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as T from 'three';
import {Rig,sample} from '../docs/anim.js';
import {open} from '../docs/model.js';
import {Relief,flightClearance} from '../docs/relief.js';

globalThis.self??=globalThis;
const land=new Relief();
const surface=new T.Mesh(land.geometry);
surface.rotation.x=-Math.PI/2;
const ray=new T.Raycaster();
ray.ray.direction.set(0,-1,0);
for(const dx of [0,43.999,.005,-8.31]){
 land.advance(dx);
 surface.position.x=-land.offset;
 surface.scale.z=land.strength=.81;
 surface.updateMatrixWorld();
 for(const [x,z] of [[-9.17,.62],[2.05,-1.26],[.31,4.98],[18.7,-12.4]]){
   ray.ray.origin.set(x,20,z);
   const y=ray.intersectObject(surface)[0].point.y;
   assert(Math.abs(land.height(x,z)-y)<.00001);
 }
}

let models=0,contacts=0,worst=0,airborne=0;
for(const M of JSON.parse(fs.readFileSync('docs/catalog.json')).m){
 const {id}=M;
 const raw=new Uint8Array(fs.readFileSync('docs/p/'+id+'.bin'));
 const {rig:I,bones,actor}=await open(raw,()=>new T.MeshBasicMaterial());
 if(I.cls==='fly'||I.cls==='hover'){
   airborne++;
   // 岩山を1周期以上飛行して、変形後の翼を含む表面の頂点を抜き取り検査する。
   const rig=new Rig(I,bones,actor),v=new T.Vector3();
   land.strength=1.65*.48;
   for(const clip of ['walk','run'])for(let i=0;i<90;i++){
     const p=sample(clip,i/15,I);
     land.advance(.55);
     p.ry=(p.ry||0)+flightClearance({M},land,p);
     rig.apply(p,i/15,{land,toe:.12});
     for(const mesh of actor.children){
       if(!mesh.isSkinnedMesh)continue;
       const pos=mesh.geometry.attributes.position;
       for(let j=i%97;j<pos.count;j+=97){
         mesh.getVertexPosition(j,v).applyMatrix4(mesh.matrixWorld);
         assert(v.y>land.height(v.x,v.z),id+' '+clip+' wing clearance '+(v.y-land.height(v.x,v.z)));
       }
     }
   }
   continue;
 }
 if(!I.legs.length)continue;
 const rig=new Rig(I,bones,actor);
 land.strength=Math.min(1.35,I.ref*.48);
 const initial=contacts;
 for(let i=0;i<120;i++){
   const p=sample('walk',i/30,I);
   land.advance(p.speed/30);
   rig.apply(p,i/30,{land,toe:.12});
   for(const [j,l] of rig.legs.entries()){
     if(p['y'+j]>.001)continue;
     // ムカデは独立した足首を持たず、第2節の先端で接地する。
     const points=l.b.length===2?[l.T.clone().sub(l.H).sub(l.a)]:l.pad;
     const foot=l.b.at(-1);
     const gap=Math.min(...points.map(q=>{
       const v=q.clone().applyMatrix4(foot.matrixWorld);
       return v.y-land.height(v.x,v.z);
     }));
     assert(Math.abs(gap)<.005,id+' leg '+j+' ground clearance '+gap);
     worst=Math.max(worst,Math.abs(gap));contacts++;
   }
 }
 assert(contacts>initial,id);
 models++;
}
assert(airborne>0);
console.log(airborne+' flying models passed');
console.log(models+' walking models, '+contacts+' contacts, max error '+(worst*1000).toFixed(2)+' mm');
