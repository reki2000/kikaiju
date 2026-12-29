import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as T from 'three';
import {Rig,sample} from '../docs/anim.js';
import {open} from '../docs/model.js';
import {Relief} from '../docs/relief.js';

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

let models=0,contacts=0,worst=0;
for(const {id} of JSON.parse(fs.readFileSync('docs/catalog.json')).m){
 const raw=new Uint8Array(fs.readFileSync('docs/p/'+id+'.bin'));
 const {rig:I,bones,actor}=await open(raw,()=>new T.MeshBasicMaterial());
 if(!I.legs.length||I.cls==='hover')continue;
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
console.log(models+' walking models, '+contacts+' contacts, max error '+(worst*1000).toFixed(2)+' mm');
