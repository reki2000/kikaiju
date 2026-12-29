import {plant,soil} from './flora.js';
import {Relief,period} from './relief.js';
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
     mesh.material.onBeforeCompile=mesh.userData.screen=shader=>{
       shader.vertexShader=shader.vertexShader.replace('#include <project_vertex>',`
         #include <project_vertex>
         vec3 base=(modelMatrix*instanceMatrix[3]).xyz;
         if(dot(base.xz,cameraPosition.xz)>0.32*length(base.xz)*length(cameraPosition.xz))
           gl_Position=vec4(2.,2.,2.,1.);
       `);
     };
   }
   mesh.receiveShadow=true;group.add(mesh);return mesh;
 }
 const tint=(c,f)=>new T.Color(c).multiplyScalar(f);
 const turf=soil(rand,false),shale=soil(rand,true);
 const rubble=shale.clone();rubble.repeat.set(1.5,1);
 function create(k){
   const g=new T.Group(), strip=new T.Group(),near=new T.Group();
   g.add(near);near.add(strip);g.userData.near=near;
   const forest=k==='forest',stone=k==='ridge';
   const summit=new T.IcosahedronGeometry(1,3),vertices=summit.attributes.position;
   for(let i=0;i<vertices.count;i++){
     const x=vertices.getX(i),y=vertices.getY(i),z=vertices.getZ(i);
     const ribs=1+.087*Math.sin(x*15+y*3)*Math.cos(13*z)+.04*Math.cos(x*29-y*5);
     vertices.setXYZ(i,x*ribs,y*ribs,z*ribs);
   }
   summit.computeVertexNormals();
   const peaks=batch(g,summit,62,(o,i)=>{
     const a=i*2.4,r=48+rand()*32,h=(stone?29:9)*(.35+rand());
     o.position.set(r*Math.cos(a),-h*.23,r*Math.sin(a));
     o.scale.set(8+rand()*17,h,9+rand()*12);o.rotation.y=a;o.rotation.z=rand()*.42;
     return tint(stone?0xc5b8a7:0x91b08a,.65+rand()*.6);
   },true);
   peaks.name='distant-peaks';
   peaks.material.map=stone?shale:turf;
   if(!stone)plant(strip,forest,rand,batch,tile);
   else {
     const rock=new T.DodecahedronGeometry(1,1),p=rock.attributes.position;
     for(let i=0;i<p.count;i++){
       const x=p.getX(i),y=p.getY(i),z=p.getZ(i);
       const s=1+.21*Math.sin(7*x+4*z)*Math.cos(4*y);
       p.setXYZ(i,x*s+y*.21,y*s*.7,z*s);
     }
     rock.computeVertexNormals();
     // 岩の中心を谷の表面より下に置き、地形の周期と移動量を共有する。
     const stones=Array.from({length:145},()=>({
       x:(rand()-.5)*period,side:rand()<.5?-1:1,z:rand()*21,h:.24+rand()**3*3.7
     }));
     const bank=batch(strip,rock,stones.length,(o,i)=>tint(0xb5a694,.7+rand()*.55));
     bank.material.map=rubble;bank.name='ridge-rocks';
     g.userData.place=width=>{
       stones.forEach(({x,side,z,h},i)=>{
         z=side*(width+z+2*h);
         const y=land?land.height(x-land.offset,z):0;
         dummy.position.set(x,y-h*.14,z);dummy.rotation.set(.32,i,-.23);
         dummy.scale.set(h*1.4,h,h*.83);dummy.updateMatrix();
         bank.setMatrixAt(i,dummy.matrix);
       });
       bank.instanceMatrix.needsUpdate=true;bank.computeBoundingSphere();
     };
   }
   for(const offset of stone?[-2,-1,1,2]:[-1,1]){
     const copy=strip.clone();copy.position.x=offset*(stone?period:tile);near.add(copy);
   }
   scene.add(g);layers[k]=g;
 }
 const flat=ground.geometry;
 let active,relief,land;
 return {
   get land(){return land},
   corridor(width){
     if(active?.userData.place){
       active.userData.place(width);
       // 複製タイルも同じインスタンス座標を使う。
       const tiles=active.userData.near.children,base=tiles[0].children[0];
       for(const tile of tiles.slice(1)){
         const copy=tile.children[0];
         copy.instanceMatrix=base.instanceMatrix;copy.boundingSphere=base.boundingSphere;
       }
     }
     for(const r of rocks)r.position.z=Math.sign(r.userData.z)*(width+Math.abs(r.userData.z)-3+r.scale.x*1.5);
   },
   prepare(k){
     if(['plain','forest','ridge'].includes(k)&&!layers[k]){
       create(k);layers[k].visible=false;
     }
   },
   show(k,ref){
     land=k==='ridge'&&ref?(relief??=new Relief()):null;
     if(land)land.strength=Math.min(1.35,ref*.48);
     ground.geometry=land?.geometry||flat;
     ground.scale.z=land?.strength||1;
     ground.position.x=-(land?.offset||0);
     if(active)active.visible=false;
     this.prepare(k);
     active=layers[k];if(active)active.visible=true;
     if(active?.userData.place)active.userData.near.position.x=ground.position.x;
     mesas.forEach(m=>m.visible=k==='land');
     rocks.forEach(m=>m.visible=k!=='plain');
     ground.material.map=k==='ridge'?shale:active?turf:original;
     ground.material.bumpMap=active?ground.material.map:null;
     ground.material.bumpScale=k==='ridge'?.17:.055;ground.material.needsUpdate=true;
     if(active){
       ground.material.color.set({plain:0xc8bd79,forest:0x84935a,ridge:0xc2ac93}[k]);
       sky.h.value.set(.62,.76,.81);sky.m.value.set(.22,.48,.72);
       scene.fog.color.set(k==='forest'?0xaac6ba:0xbdd4dc);
     }
   },
   step(dx){
     if(land){
       land.advance(dx);ground.position.x=-land.offset;turf.offset.set(0,0);
     }else turf.offset.copy(original.offset);
     if(active?.userData.place){
       active.userData.near.position.x=ground.position.x;
     }else if(active)for(const strip of active.userData.near.children)strip.position.x=((strip.position.x-dx+126)%252+252)%252-126;
   }
 };
}
