import * as T from 'three';

// 44 m周期の地形を移動する。メッシュと接地判定で頂点・対角線を共有する。
export const period=44;
const cols=220, rows=180, step=period/cols, half=rows*step/2;
const wrap=(x,n)=>((x%n)+n)%n;
const clamp=(x,limit)=>Math.max(-limit,Math.min(limit,x));
export class Relief {
 constructor(){
   const heights=this.heights=new Float32Array(cols*(rows+1));
   for(let j=0;j<=rows;j++)for(let i=0;i<cols;i++){
     const a=i*2*Math.PI/cols,z=j*step-half;
     // 谷底は歩ける勾配にし、両側は地層に沿った大きな岩稜にする。
     const u=a+.09*Math.sin(.48*z+2*a);
     const basin=1.26*Math.sin(u)+.48*Math.cos(2*u-.25*z)+.23*Math.sin(4*u+.36*z);
     const flank=Math.max(0,Math.abs(z)-3);
     const wall=flank*(.245+.115*Math.sin(2*a+.13*z)+.085*Math.cos(5*a-z*.19)
       +.033*Math.sin(11*a+.48*z)+.012*Math.cos(21*a-z));
     const fade=Math.min(1,(half-Math.abs(z))/7);
     const strata=.14*Math.sin(6*u-.73*z)+.062*Math.cos(13*u+.8*z)+.024*Math.sin(25*a+1.6*z);
     heights[j*cols+i]=(basin+wall+strata)*fade*fade*(3-2*fade);
   }
   const geo=this.geometry=new T.PlaneGeometry(period*5,220,cols*5,rows+2);
   const {position,uv}=geo.attributes;
   for(let j=0;j<=rows+2;j++)for(let i=0;i<=cols*5;i++){
     const n=j*(cols*5+1)+i,z=j===0?-110:j===rows+2?110:(j-1)*step-half;
     position.setY(n,-z);
     position.setZ(n,j&&j<=rows+1?heights[(j-1)*cols+i%cols]:0);
     uv.setXY(n,i*step/220,.5-z/220);
   }
   geo.computeVertexNormals();
   this.offset=0;this.strength=1;
 }
 advance(dx){this.offset=wrap(this.offset+dx,period)}
 height(x,z){
   if(Math.abs(z)>=half)return 0;
   const u=wrap(x+period/2+this.offset,period)/step,v=(z+half)/step;
   const i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j;
   const n=j*cols+i%cols,m=j*cols+(i+1)%cols,h=this.heights;
   return this.strength*(a+b<=1?
     h[n]*(1-a-b)+h[m]*a+h[n+cols]*b:
     h[m+cols]*(a+b-1)+h[m]*(1-b)+h[n+cols]*(1-a));
 }
}

// 各足の底面を小区画ごとに最も低い頂点で代表する。
function soles(rig){
 const bins=new Map();
 for(const l of rig.legs){
   l.pad=[];l.slope=new T.Quaternion();
   if(!l.sp||l.b.length>2)bins.set(l.b.at(-1),l);
 }
 const size=rig.rig.ref*.035;
 for(const mesh of rig.actor.children){
   if(!mesh.isSkinnedMesh)continue;
   const {position,skinIndex}=mesh.geometry.attributes,s=mesh.scale.x;
   for(let i=0;i<position.count;i++){
     const l=bins.get(mesh.skeleton.bones[skinIndex.getX(i)]);
     if(!l)continue;
     const o=l.T||l.J[3],y=position.getY(i)*s;
     if(y>o.y+size)continue;
     const x=position.getX(i)*s-o.x,z=position.getZ(i)*s-o.z;
     const key=Math.round(x/size)*1000+Math.round(z/size);
     l.cells??=new Map();
     const old=l.cells.get(key);
     if(!old||y-o.y<old.y)l.cells.set(key,new T.Vector3(x,y-o.y,z));
   }
 }
 for(const l of rig.legs){l.pad=[...(l.cells?.values()||[])];delete l.cells}
}

const up=new T.Vector3(0,1,0),normal=new T.Vector3(),point=new T.Vector3();
const rotation=new T.Quaternion(),yawQ=new T.Quaternion(),pitchQ=new T.Quaternion();
const side=new T.Vector3(0,0,1);
export function adapt(rig,pose,land,toe){
 const {legs,actor}=rig,H=rig.rig.ref;
 if(!legs.length||rig.rig.cls==='hover')return pose;
 if(!legs[0].pad)soles(rig);
 const p={...pose},s=actor.scale.x,c=Math.cos(actor.rotation.y),r=Math.sin(actor.rotation.y);
 const height=(x,z)=>land.height(actor.position.x+s*(x*c+z*r),actor.position.z+s*(z*c-x*r))/s;
 let load=0,level=0,dx=0,dz=0,balance=0,mid=0,front=0,rear=0,nf=0;
 for(const [i,l] of legs.entries()){
   const o=l.T||l.J[3],x=o.x+(p['x'+i]||0),z=o.z+(p['z'+i]||0);
   const lift=Math.max(0,p['y'+i]||0),h=height(x,z),d=Math.max(.09,H*.12);
   const gx=(height(x+d,z)-height(x-d,z))/(2*d);
   const gz=(height(x,z+d)-height(x,z-d))/(2*d);
   const swing=Math.min(1,lift/(H*.075)),weight=1-.96*swing*swing*(3-2*swing);
   const yaw=(p['q'+i]||0)+(l.b[0].name.endsWith('_l')?toe:-toe);
   l.slope.setFromUnitVectors(up,normal.set(-gx,1,-gz).normalize());
   // 支持期は足裏を斜面に揃え、遊脚期には元の爪先の蹴りを残す。
   const tilt=p['f'+i]=(p['f'+i]||0)*swing;
   rotation.copy(l.slope).multiply(yawQ.setFromAxisAngle(up,yaw)).multiply(pitchQ.setFromAxisAngle(side,tilt));
   let floor=l.pad.length?-Infinity:h;
   for(const pad of l.pad){
     point.copy(pad).applyQuaternion(rotation);
     floor=Math.max(floor,height(x+point.x,z+point.z)-point.y-o.y);
   }
   const ahead=height(x+Math.sign(p.speed||0)*d*2,z);
   p['y'+i]=lift+floor+swing*(.03*H+Math.max(0,ahead-h)*.65);
   load+=weight;level+=h*weight;dx+=gx*weight;dz+=gz*weight;
   balance+=o.z*weight;mid+=o.z;
   if(rig.rig.legs[i].front){front+=h;nf++}else rear+=h;
 }
 const shift=balance/load-mid/legs.length;
 const slope=clamp(Math.atan(dx/load),.32);
 p.ground=level/load;
 p.ry=(p.ry||0)+p.ground-.04*H*Math.abs(slope);
 p.rz=(p.rz||0)+clamp(shift*.62,H*.13);
 p.roll=(p.roll||0)+clamp(-dz/load*.55+shift/H*.22,.19);
 p.pitch=(p.pitch||0)+slope*(legs.length===2?-.38:.52);
 if(nf&&nf<legs.length){
   const incline=clamp((front/nf-rear/(legs.length-nf))/H,.35);
   p.pitch+=incline*.36;
   p.chest=(p.chest||0)+incline*.15;
 }
 p.tailY=(p.tailY||0)+clamp(shift/H*.6,.18);
 return p;
}

// 翼端から翼端まで進路を先読みし、谷の上りに入る前に高度を取る。
export function flightClearance(m,land,p){
 const {w,l}=m.M,x=p.rx||0,z=p.rz||0;
 const ahead=Math.max(l,(p.speed||0)*.75);
 let high=0;
 for(let i=-2;i<=5;i++){
   const offset=i<0?i*l*.25:i*ahead*.2;
   for(let j=-4;j<=4;j++){
     const h=land.height(x+offset,z+w*j/8);
     high=Math.max(high,h-.16*Math.max(0,offset-l*.5));
   }
 }
 return high+w*.17;
}
