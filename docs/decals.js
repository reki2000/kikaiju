// 装甲面に沿わせる標識: 機体ごとに文字色を変えた1枚の図版を作り、DecalGeometryで投影する
import * as THREE from 'three';
import {DecalGeometry} from 'three/addons/geometries/DecalGeometry.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
const W=2048,H=1024,CELL={num:[0,0,600,420],code:[620,0,900,230],emblem:[1560,0,420,420],hot:[620,250,440,190],intake:[1080,250,440,190],pinch:[0,440,440,190],step:[460,460,560,120],haz:[1040,460,640,100],press:[460,600,480,120],cool:[960,600,560,120]};
const F='"Dela Gothic One","Zen Kaku Gothic New","Hiragino Sans","Noto Sans JP",sans-serif',G='700 %px "Zen Kaku Gothic New","Hiragino Sans","Noto Sans JP",sans-serif';
export function atlas(num,ink,id){const c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');g.textBaseline='middle';
 const t=(s,x,y,z,col,f,al='left',mw)=>{g.font=f?`400 ${z}px ${F}`:G.replace('%',z);g.fillStyle=col;g.textAlign=al;g.fillText(s,x,y,mw)},at=(k,f)=>{const[x,y,w,h]=CELL[k];g.save();g.translate(x,y);g.beginPath();g.rect(0,0,w,h);g.clip();f(w,h);g.restore()};
 const plate=(w,h,bg,fg)=>{g.fillStyle=bg;g.beginPath();g.roundRect(4,4,w-8,h-8,14);g.fill();g.strokeStyle=fg;g.lineWidth=7;g.beginPath();g.roundRect(14,14,w-28,h-28,8);g.stroke()};
 const tri=(x,y,s,fg,bg)=>{g.fillStyle=fg;g.beginPath();g.moveTo(x,y-s*.55);g.lineTo(x+s*.62,y+s*.5);g.lineTo(x-s*.62,y+s*.5);g.fill();g.fillStyle=bg;g.fillRect(x-s*.06,y-s*.2,s*.12,s*.38);g.fillRect(x-s*.06,y+s*.26,s*.12,s*.12)};
 at('num',(w,h)=>{t(num,w/2,h*.47,num.length>2?270:350,ink,1,'center',w-20);g.fillStyle=ink;g.fillRect(24,h-46,w-48,18)});
 at('code',(w,h)=>{t(`KJ-${num}`,10,70,118,ink,1);t(`${id.toUpperCase()}　整備区画 ${1+num%9}`,14,170,58,ink,0,'left',w-20);g.fillStyle=ink;g.fillRect(12,212,w-24,9)});
 at('hot',(w,h)=>{plate(w,h,'#e9b414','#17130a');tri(82,h/2,92,'#17130a','#e9b414');t('高温注意',150,72,64,'#17130a');t('HOT SURFACE',152,132,38,'#17130a')});
 at('intake',(w,h)=>{plate(w,h,'#c5281c','#fff4e6');t('吸気口',30,70,70,'#fff4e6');t('接近禁止 / INTAKE',30,136,40,'#fff4e6',0,'left',w-60)});
 at('pinch',(w,h)=>{plate(w,h,'#e9b414','#17130a');tri(82,h/2,92,'#17130a','#e9b414');t('可動部',150,70,66,'#17130a');t('挟まれ注意',150,134,48,'#17130a')});
 at('step',(w,h)=>{t('踏むな NO STEP',w/2,h/2,66,ink,0,'center',w-50);g.strokeStyle=ink;g.lineWidth=7;g.strokeRect(8,8,w-16,h-16)});
 at('haz',(w,h)=>{g.fillStyle='#e9b414';g.fillRect(0,0,w,h);g.fillStyle='#17130a';for(let x=-h;x<w+h;x+=76){g.beginPath();g.moveTo(x,h);g.lineTo(x+38,h);g.lineTo(x+38+h,0);g.lineTo(x+h,0);g.fill()}});
 at('press',(w,h)=>t('油圧 21 MPa ▶',10,h/2,66,ink,0,'left',w-20));at('cool',(w,h)=>{t('冷却液 COOLANT',10,h/2-8,64,ink,0,'left',w-20);g.fillStyle=ink;g.fillRect(10,h-22,w-20,8)});
 at('emblem',(w,h)=>{g.fillStyle=ink;g.beginPath();g.arc(210,210,196,0,7);g.arc(210,210,168,0,7,true);g.fill('evenodd');for(const d of[-78,0,78]){g.beginPath();g.moveTo(210+d+34,78+abs(d)*.35);g.quadraticCurveTo(210+d-30,210,210+d-44,342-abs(d)*.35);g.quadraticCurveTo(210+d+34,230,210+d+34,78+abs(d)*.35);g.fill()}});
 // 塗装の欠け
 g.globalCompositeOperation='destination-out';let r=+num*7919+11;const q=()=>(r=(r*16807)%2147483647)/2147483647;for(let i=0;i<1500;i++){g.globalAlpha=.5+.5*q();g.beginPath();g.ellipse(q()*W,q()*H,1+q()*q()*13,1+q()*4,q()*3,0,7);g.fill()}
 const x=new THREE.CanvasTexture(c);x.colorSpace=THREE.SRGBColorSpace;x.anisotropy=8;return x}
const {abs}=Math;
export function decals(rig,bones,skins,mat){const by={},m=new THREE.Matrix4(),up=new THREE.Vector3(0,1,0),out=[];
 for(const d of rig.decals||[]){const C=CELL[d.t],n=new THREE.Vector3(d.d[0],d.d[2],-d.d[1]).normalize();let u=new THREE.Vector3().crossVectors(abs(n.y)>.95?new THREE.Vector3(d.p[1]<0?1:-1,0,0):up,n).normalize();const w=new THREE.Vector3().crossVectors(n,u);
  m.makeBasis(u,w,n);const e=new THREE.Euler().setFromRotationMatrix(m.multiply(new THREE.Matrix4().makeRotationZ((d.roll||0)*Math.PI/180*(d.p[1]<0?1:-1))));
  const P=new THREE.Vector3(d.p[0],d.p[2],-d.p[1]),S=new THREE.Vector3(d.w,d.w*C[3]/C[2],d.w*.9);
  for(const s of skins){if(s.userData.bone!==d.b||s.userData.mat==='armorF')continue;const g=new DecalGeometry(s,P,e,S);const a=g.attributes.position,q=g.attributes.normal,U=g.attributes.uv;if(!a.count)continue;const o=[],on=[],ou=[];
   for(let i=0;i<a.count;i+=3){if(q.getX(i)*n.x+q.getY(i)*n.y+q.getZ(i)*n.z<.35)continue;for(let j=i;j<i+3;j++){o.push(a.getX(j)+q.getX(j)*.004,a.getY(j)+q.getY(j)*.004,a.getZ(j)+q.getZ(j)*.004);on.push(q.getX(j),q.getY(j),q.getZ(j));ou.push((C[0]+U.getX(j)*C[2])/W,1-(C[1]+(1-U.getY(j))*C[3])/H)}}
   if(!o.length)continue;const k=new THREE.BufferGeometry();k.setAttribute('position',new THREE.Float32BufferAttribute(o,3));k.setAttribute('normal',new THREE.Float32BufferAttribute(on,3));k.setAttribute('uv',new THREE.Float32BufferAttribute(ou,2));(by[d.b]??=[]).push(k)}}
 for(const b in by){const g=mergeGeometries(by[b]);g.applyMatrix4(new THREE.Matrix4().copy(bones[b].matrixWorld).invert());const x=new THREE.Mesh(g,mat);x.receiveShadow=true;x.frustumCulled=false;bones[b].add(x);out.push(x)}
 return out}
