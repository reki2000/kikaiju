// npm install 後、node tools/check-field.mjs で配布用の全機体を検査する。
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as T from 'three';
import {open} from '../docs/model.js';
import {Rig} from '../docs/anim.js';
import {story,itinerary,action,props,DURATION,FADE} from '../docs/field.js';

globalThis.self??=globalThis;
const list=JSON.parse(fs.readFileSync('docs/catalog.json')).m;
const order=itinerary(list);
assert.equal(order.length,list.length);
assert.equal(new Set(order).size,list.length);
const objects=props(new T.Scene());
for(const [i,M] of list.entries()){
 M.i=i;
 const data=new Uint8Array(fs.readFileSync('docs/p/'+M.id+'.bin'));
 assert.equal(data.length,M.z);
 const {rig:info,bones,actor}=await open(data,()=>new T.MeshBasicMaterial());
 const m={id:M.id,M,info,actor,rig:new Rig(info,bones,actor),x:{toe:.12}};
 const [,k,line,...ids]=story(M);
 assert(line&&ids.every(id=>order.includes(id)&&id!==M.id));
 objects.place(k,m);
 for(const start of [0,DURATION]){
   const poses=[.2,.55,.85].map(f=>{
     const t=start+FADE*f;
     m.rig.apply(action(k,t,m),t,m.x);
     return Object.values(bones).flatMap(b=>b.matrixWorld.elements);
   });
   assert(poses[0].some((v,i)=>Math.abs(v-poses[1][i])>1e-5||Math.abs(v-poses[2][i])>1e-5),
     M.id+' stopped during fade at '+start);
 }
 for(const t of [0,.75,1.5,2,3.4,4.9,DURATION,DURATION+FADE]){
   const p=action(k,t,m);
   m.rig.apply(p,t,m.x);
   for(const bone of Object.values(bones))assert(bone.matrixWorld.elements.every(Number.isFinite),M.id+' '+bone.name);
   if(t===2&&(k==='drink'||k==='graze')){
     const [x,,z]=info.bones.head[1],q=info.mouth;
     const pos=bones.head.localToWorld(new T.Vector3(q[0]-x,q[2]-z,0));
     assert(pos.y>=0&&pos.y<(k==='drink'?.25:.5),M.id+' '+pos.y);
   }
   if(t===2&&k==='drink'){
     const feet=info.legs.map((l,i)=>({front:l.front,x:p['x'+i]}));
     for(const front of [true,false]){
       const [left,right]=feet.filter(f=>!!f.front===front);
       assert(Math.abs(left.x-right.x)>.15*info.ref,M.id+' stance');
     }
   }
   if(t===2&&M.id==='rex'){
     assert(bones.arm1_l.quaternion.angleTo(bones.arm1_r.quaternion)>.1);
     const foot=bones[info.legs[0].b.at(-1)],initial=foot.getWorldQuaternion(new T.Quaternion());
     m.rig.apply(p,t,{toe:-.2});
     assert(initial.angleTo(foot.getWorldQuaternion(new T.Quaternion()))>.28);
   }
 }
}
console.log(order.length+' models passed');
