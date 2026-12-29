import {Relief} from './relief.js';
import * as T from 'three';

export function landscape(scene,ground,mesas,rocks,sky){
 const layers={}, tile=84, original=ground.material.map;
 let seed=41;
 const rand=()=> (seed=seed*16807%2147483647)/2147483647;
 const dummy=new T.Object3D();
 function batch(group,geo,count,place,screen=false){
   const mesh=new T.InstancedMesh(geo,new T.MeshStandardMaterial({flatShading:true,roughness:1}),count);
   for(let i=0;i<count;i++){
     dummy.rotation.set(0,0,0);
     const color=place(dummy,i);
     dummy.updateMatrix();mesh.setMatrixAt(i,dummy.matrix);mesh.setColorAt(i,color);
   }
   // 撮影側の樹木と遠景が被写体を遮らないよう、株の中心で判定する。
   if(screen){
     mesh.material.onBeforeCompile=shader=>{
       shader.vertexShader=shader.vertexShader.replace('#include <project_vertex>',`
         #include <project_vertex>
         vec3 base=(modelMatrix*instanceMatrix[3]).xyz;
         if(dot(base.xz,cameraPosition.xz)>0.32*length(base.xz)*length(cameraPosition.xz))
           gl_Position=vec4(2.,2.,2.,1.);
       `);
     };
   }
   mesh.receiveShadow=true;group.add(mesh);
 }
 const tint=(c,f)=>new T.Color(c).multiplyScalar(f);
 const c=document.createElement('canvas');c.width=c.height=512;
 const ctx=c.getContext('2d');ctx.fillStyle='#ddd';ctx.fillRect(0,0,512,512);
 for(let i=0;i<50000;i++){
   ctx.fillStyle=rand()<.5?'#423c241c':'#ffffe629';
   ctx.fillRect(rand()*512,rand()*512,1+rand()*4,1+rand()*5);
 }
 const turf=new T.CanvasTexture(c);turf.colorSpace=T.SRGBColorSpace;turf.wrapS=turf.wrapT=T.RepeatWrapping;turf.repeat.copy(original.repeat);
 function create(k){
   const g=new T.Group(), strip=new T.Group();g.add(strip);
   const forest=k==='forest',stone=k==='ridge';
   batch(g,new T.IcosahedronGeometry(1,1),62,(o,i)=>{
     const a=i*2.4,r=48+rand()*32,h=(stone?29:9)*(.35+rand());
     o.position.set(r*Math.cos(a),-h*.23,r*Math.sin(a));
     o.scale.set(8+rand()*17,h,9+rand()*12);o.rotation.y=a;o.rotation.z=rand()*.42;
     return tint(stone?0x797678:0x54755e,.65+rand()*.6);
   },true);
   if(forest){
     const trees=Array.from({length:245},()=>[(rand()-.5)*tile,(rand()>.5?1:-1)*(13+rand()*32),4+rand()*11]);
     batch(strip,new T.CylinderGeometry(.09,.27,1,6),trees.length,(o,i)=>{
       const [x,z,h]=trees[i];o.position.set(x,h*.3,z);o.scale.set(1,h*.6,1);return tint(0x50382a,1);
     },true);
     batch(strip,new T.ConeGeometry(1,1,8),trees.length*3,(o,i)=>{
       const [x,z,h]=trees[Math.floor(i/3)],j=i%3,w=h*(.21-j*.042);
       o.position.set(x,h*(.41+j*.19),z);o.scale.set(w,h*.48,w);o.rotation.y=i;
       return tint(0x235542,.52+j*.32+rand()*.4);
     },true);
   }
   batch(strip,stone?new T.DodecahedronGeometry():new T.ConeGeometry(1,1,3),stone?180:5400,(o,i)=>{
     const z=(rand()-.5)*56,h=(stone?.55:.33)*(.2+rand())*Math.min(1,.13+Math.abs(z)/4);
     o.position.set((rand()-.5)*tile,h*(stone?.06:.4),z);
     if(stone&&Math.abs(z)<12)o.position.y=-2;
     else if(Math.abs(z)<2.9&&Math.abs(o.position.x-5)<4)o.position.y=-1;
     o.rotation.z=rand()-.5;o.rotation.y=i;
     o.scale.set(h*(stone?1:.21),h,h*.32);
     return tint(stone?0x968578:forest?0x789b42:0xa0ad45,.5+rand());
   });
   for(const sign of [-1,1]){const copy=strip.clone();copy.position.x=sign*tile;g.add(copy)}
   scene.add(g);layers[k]=g;
 }
 const flat=ground.geometry;
 let active,relief,land;
 return {
   get land(){return land},
   show(k,ref){
     land=k==='ridge'&&ref?(relief??=new Relief()):null;
     if(land)land.strength=Math.min(1.35,ref*.48);
     ground.geometry=land?.geometry||flat;
     ground.scale.z=land?.strength||1;
     ground.position.x=-(land?.offset||0);
     if(active)active.visible=false;
     if(['plain','forest','ridge'].includes(k)&&!layers[k])create(k);
     active=layers[k];if(active)active.visible=true;
     mesas.forEach(m=>m.visible=k==='land');
     rocks.forEach(m=>m.visible=k!=='plain');
     ground.material.map=active?turf:original;
     if(active){
       ground.material.color.set({plain:0x97a957,forest:0x52693d,ridge:0x998878}[k]);
       sky.h.value.set(.62,.76,.81);sky.m.value.set(.22,.48,.72);
       scene.fog.color.set(k==='forest'?0xaac6ba:0xbdd4dc);
     }
   },
   step(dx){
     if(land){
       land.advance(dx);ground.position.x=-land.offset;turf.offset.set(0,0);
     }else turf.offset.copy(original.offset);
     if(active)for(const strip of active.children)strip.position.x=((strip.position.x-dx+126)%252+252)%252-126;
   }
 };
}
