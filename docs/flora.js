import * as T from 'three';

// 地表の色むらを複数の縮尺で重ねる。縁の値を共有して繰り返しをつなぐ。
export function soil(rand,rock){
 const c=document.createElement('canvas'),n=512;
 c.width=c.height=n;
 const g=c.getContext('2d'),data=g.createImageData(n,n);
 const field=new Float32Array(n*n);
 for(let size=4;size<=256;size*=2){
   const grid=Float32Array.from({length:size*size},()=>rand()-.5);
   const at=(i,j)=>grid[(j%size)*size+i%size];
   for(let y=0;y<n;y++)for(let x=0;x<n;x++){
     const u=x*size/n,v=y*size/n,i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j;
     const h=(at(i,j)*(1-a)+at(i+1,j)*a)*(1-b)+(at(i,j+1)*(1-a)+at(i+1,j+1)*a)*b;
     field[y*n+x]+=h*Math.pow(4/size,.37);
   }
 }
 for(let i=0;i<n*n;i++){
   const h=field[i],v=152+95*h+48*(rand()-.5);
   const seam=rock?Math.max(0,1-Math.abs(h+.12)*45)*65:0;
   data.data.set([v+34*h-seam,v-seam,v-18*h-seam,255],i*4);
 }
 g.putImageData(data,0,0);
 for(let i=0;i<14000;i++){
   const x=rand()*n,y=rand()*n;
   g.fillStyle=rand()<.5?'#35291655':'#fff0ae4d';
   g.beginPath();g.ellipse(x,y,rand()*(rock?2:3),rand()*.83,rand()*3,0,Math.PI*2);g.fill();
 }
 const tex=new T.CanvasTexture(c);tex.wrapS=tex.wrapT=T.RepeatWrapping;
 tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=4;tex.repeat.set(20,20);return tex;
}

// 枝を再帰的に伸ばし、枝先ごとに日向と日陰の葉を描く。
function crown(rand,pine){
 const c=document.createElement('canvas');c.width=512;c.height=768;
 const g=c.getContext('2d');
 function limb(x,y,X,Y,w){
   g.lineCap='round';g.beginPath();g.moveTo(x,y);g.lineTo(X,Y);
   g.lineWidth=w;g.strokeStyle='#493c30';g.stroke();
   g.lineWidth=w*.32;g.strokeStyle='#887258';g.stroke();
 }
 function leaves(x,y,w){
   for(let i=0;i<260;i++){
     const a=rand()*6.283,r=Math.sqrt(rand()),v=Math.sin(a)*r;
     g.fillStyle=(pine?['#142d20','#214934','#406344','#6c844c']:['#243719','#395524','#6a832f','#a0a849'])[Math.max(0,Math.min(3,Math.floor(1.7-v*1.56+rand()-.5)))];
     g.beginPath();g.ellipse(x+w*r*Math.cos(a),y+w*.71*v,3+rand()*6,1+rand()*3,a,0,6.283);g.fill();
   }
 }
 function branch(x,y,a,len,w,depth){
   const X=x+Math.sin(a)*len,Y=y-Math.cos(a)*len;
   limb(x,y,X,Y,w);
   if(!depth){leaves(X,Y,27+rand()*25);return}
   for(const sign of [-1,1])branch(X,Y,a*.65+sign*(.22+rand()*.7),len*.69,w*.57,depth-1);
 }
 if(pine){
   limb(256,768,256,30,13);
   for(let j=0;j<65;j++){
     const y=612-j*8.9,w=(.12+y/660)*(.55+rand()*.45)*164;
     const sign=j%2?1:-1;
     limb(256,y,256+w*sign,y+22,4);
     for(let i=0;i<5;i++)leaves(256+w*sign*i/4,y+5*i,14+w*.15);
   }
 }else{
   limb(256,768,255,320,23);
   for(let j=0;j<10;j++)branch(256,500-21*j,(j%2?1:-1)*(.3+rand()*.56),76+rand()*29,10,3);
 }
 const map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace;map.anisotropy=4;
 return map;
}

function tuft(rand,fern){
 const pos=[],colors=[];
 for(let i=0;i<(fern?13:9);i++){
   const a=i*2.4,x=Math.cos(a),z=Math.sin(a),h=.48+rand()*.52;
   const base=fern?0:rand()*.4,w=fern?.064:.022,reach=fern?.78:.17;
   const vertex=(d,y,s,b)=>{pos.push(x*d-z*s,y,z*d+x*s);colors.push(.95*b,b,.72*b)};
   const root=s=>vertex(base,0,s*w,.28),mid=s=>vertex(base+.33*reach,h*.58,s*w,.83);
   root(-1);root(1);mid(1);root(-1);mid(1);mid(-1);
   mid(-1);mid(1);vertex(base+reach,h*(fern?.65:1),0,1.42);
 }
 const g=new T.BufferGeometry();
 g.setAttribute('position',new T.Float32BufferAttribute(pos,3));
 g.setAttribute('color',new T.Float32BufferAttribute(colors,3));
 g.computeVertexNormals();return g;
}

export function plant(strip,forest,rand,batch,tile){
 for(const pine of [true,false]){
   const count=forest?(pine?105:67):(pine?8:15);
   const trees=Array.from({length:count},()=>[(rand()-.5)*tile,(rand()<.5?-1:1)*((forest?10:24)+rand()*26),5+rand()*(forest?13:7)]);
   const plane=new T.PlaneGeometry(1,1);
   const m=batch(strip,plane,count*3,(o,i)=>{
     const [x,z,h]=trees[Math.floor(i/3)];
     o.position.set(x,h*.49,z);o.rotation.y=i*Math.PI/3+x;
     o.scale.set(h*(pine?.57:.87),h,1);
     return new T.Color(0xffffff).multiplyScalar(.72+rand()*.46);
   },true);
   m.material.dispose();
   m.material=new T.MeshBasicMaterial({map:crown(rand,pine),side:T.DoubleSide,alphaTest:.36});
   m.material.onBeforeCompile=m.userData.screen;
 }
 for(const fern of [false,true]){
   const m=batch(strip,tuft(rand,fern),fern?720:9200,(o,i)=>{
     const x=(rand()-.5)*tile,z=(rand()-.5)*(fern?37:27);
     const patch=.64+.25*Math.sin(x*1.4+z)+.22*Math.cos(z*2-x*.54);
     const h=(fern?.68:.45)*patch*(.38+rand())*Math.min(1,.12+Math.abs(z)/4);
     o.position.set(x,Math.abs(z)<2.9&&Math.abs(x-5)<4?-2:0,z);
     o.rotation.y=i;o.scale.set(h*1.7,h,h*1.7);
     return new T.Color(forest?(fern?0x5a9136:0x739244):(fern?0x728634:0xb1b548)).multiplyScalar(.72+rand()*.6);
   });
   m.material.side=T.DoubleSide;m.material.vertexColors=true;
 }
}
