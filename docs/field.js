import * as T from 'three';
import {sample,clipLen,mixPose} from './anim.js';

export const DURATION=6,FADE=.72;

// 冒頭で行動の異なる機体を巡り、残りは図鑑順で一巡する。
const stories={
 rex:['ridge','attack','赤銅の狙いは、相手の腰にある燃料袋だ。','raptor'],
 horse:['plain','drink','昨日の疾走で霧にして失った冷却水を補う。'],
 bison:['plain','herd','新しい骨格の材料を求め、群れは赤土の谷へ向かう。'],
 deer:['forest','graze','若草は腹の発酵槽で、ゆっくり燃料に変わる。'],
 wolf:['forest','greet','鼻先を寄せ、最後に見た水場の位置を交換する。','fox'],
 eagle:['ridge','walk','岩峰の間を滑空し、谷を見渡す。'],
 dolphin:['sea','herd','潮に乗って泳ぎ、長旅に必要な電力を節約する。','orca','ichthyo'],
 lion:['plain','greet','草地の境で向かい合い、小さく首を傾ける。','tiger'],
 trike:['plain','herd','同じ三本角の仲間が集まり、平原を渡る。'],
 raptor:['ridge','evade','迫る顎を引きつけ、身をひるがえす。','allo'],
 gazelle:['plain','graze','草の丈夫な繊維は、関節を砂から守る部品になる。'],
 hippo:['forest','drink','最初のひと口で、頬のフィルターの泥を洗う。']
};
export function itinerary(list){
 return [...Object.keys(stories),...list.map(m=>m.id).filter(id=>!stories[id])];
}
const notes={
 "spino": "水辺で魚影を探す。背中の帆は遠くからでもよく目立つ。",
 "carno": "短い前脚を畳み、頭の角を進行方向へ向ける。",
 "dilo": "二枚の冠を持つ小柄な狩人。茂みの際を好む。",
 "theri": "大きく湾曲した爪は、高い枝を手繰り寄せるのにも役立つ。",
 "ovi": "短いくちばしで硬い木の実を割る。",
 "pachy": "分厚い頭頂部は、仲間と頭を突き合わせる時の盾になる。",
 "proto": "低い茂みに身を寄せる、小型の角竜だ。",
 "stego": "背に並ぶ板は、尾に近づくほど小さくなる。",
 "ankylo": "背中を覆う装甲と、尾の先の重い一撃が身を守る。",
 "brachio": "前脚が長く、首を高い梢まで伸ばせる。",
 "amarga": "首に並ぶ細長い突起が、仲間を見分ける目印だ。",
 "para": "後ろに伸びた冠で、遠くの仲間に合図を送る。",
 "iguano": "太い後ろ脚で体を支え、低い枝の葉を探す。",
 "dimetro": "背の大きな帆で、朝の光を受け止める。",
 "tiger": "茂みの陰で、獲物が通るのを待つこともある。",
 "saber": "口を閉じても、長い牙の先がのぞく。",
 "panther": "暗い装甲は、木陰にまぎれるのに向いている。",
 "hyena": "高い肩から腰へ、背中がなだらかに下がっている。",
 "bear": "太い前脚は、岩を動かして餌を探すのにも役立つ。",
 "wolverine": "小柄でも肩幅は広い。狭い岩の隙間も通り抜ける。",
 "moose": "広い角を枝に引っかけないよう、林の縁を選ぶ。",
 "bull": "大きな肩の下で、前脚が頭と角の重みを受ける。",
 "giraffe": "長い首を支える関節が、少しずつ角度を変える。",
 "mammoth": "長い牙で地面を掘り、埋もれた根を探す。",
 "rhino": "鼻先の角を守るように、首の周りは厚い装甲に覆われる。",
 "boar": "丈夫な鼻先で土を返し、地中の餌を探す。",
 "anteater": "細い口先は、虫の巣の奥まで届く。",
 "gorilla": "長い腕にも重みを預けて、大きな上体を支える。",
 "baboon": "長い尾を浮かせ、地面の起伏に合わせて姿勢を保つ。",
 "mouse": "低い姿勢で、地表近くの小さな隙間を探す。",
 "porc": "背中の鋭い突起が、後ろから近づく相手を遠ざける。",
 "arma": "何枚にも分かれた装甲が、胴の曲がりに追従する。",
 "roo": "大きな後ろ脚と太い尾で、上体の傾きを調整する。",
 "owl": "正面を向いた目で、獲物までの距離を測る。",
 "crow": "黒い翼を傾け、地上の変化を探る。",
 "terror": "高い位置から、重いくちばしを振り下ろせる。",
 "rooster": "頭のとさかが、背の高い草の間でも目印になる。",
 "ptera": "翼の骨組みの間に、薄い膜が張られている。",
 "quetz": "長いくちばしと大きな翼を持つ、空の大型機だ。",
 "archaeo": "羽のある尾が、飛行中の姿勢を安定させる。",
 "bat": "細い骨組みが連動し、翼の膜を広げる。",
 "komodo": "横に張った脚が、長い胴を下から支える。",
 "chame": "枝の間で体を支えるのは、器用に曲がる尾だ。",
 "frilliz": "襟の装甲は、相手に体を大きく見せる役目を持つ。",
 "tortoise": "重い甲羅を四本の短い脚で支える。",
 "cobra": "地面に残した胴を支えにして、頭を持ち上げる。",
 "python": "長い胴の曲がりが順に伝わり、前へ進む力になる。",
 "frog": "畳んだ後ろ脚に力をためて、一気に跳び出せる。",
 "orca": "水面へ向かう時は、水平な尾びれで水を押す。",
 "sperm": "深く潜るために、大きな頭と太い胴を持つ。",
 "marlin": "槍のような口先から尾まで、細い流線形が続く。",
 "angler": "暗い海で頼りになるのは、頭上の小さな明かりだ。",
 "manta": "胸びれを広げて進みながら、海中の藻を濾し取る。",
 "plesio": "四枚のひれで姿勢を保ち、長い首で獲物を追う。",
 "mosa": "大きな顎を先頭に、太い尾で水をかく。",
 "ichthyo": "細い口先で、小魚の群れの中から一匹を狙う。",
 "dunk": "硬い頭部装甲の下に、刃のような顎を隠している。",
 "squid": "長さの違う腕が集まり、獲物を包み込む。",
 "octo": "八本の腕の内側に、吸盤が二つずつ並ぶ。",
 "ammo": "殻の下から短い腕を伸ばし、周囲を探る。",
 "anomalo": "頭の前に伸びる一対の付属肢で獲物を抱え込む。",
 "trilo": "重なる節が、海底の起伏に合わせてしなる。",
 "beetle": "頭の角を相手の下へ差し込み、持ち上げる力を持つ。",
 "mantis": "折り畳んだ前脚は、獲物が近づくまで動かさない。",
 "ant": "触角を前へ向け、仲間の残した道をたどる。",
 "bee": "小さな翼を素早く動かして、花の近くにとどまる。",
 "dragonfly": "前後二対の翼が、空中での小回りを助ける。",
 "hopper": "後ろ脚の長い節が、跳躍のためのばねになる。",
 "moth": "大きく広がる翼の下に、細い脚が隠れている。",
 "spider": "八本の脚に重みを分け、足場を確かめる。",
 "scorpion": "二本のはさみと尾の先で、前後を守る。",
 "centi": "数多くの脚が、波のように順番に動く。",
 "lobster": "長い触角が、はさみの届かない先まで探る。"
};
const encounters={
 allo:['ridge','attack','細い尾で釣り合いを取り、相手へ踏み込む。','carno'],
 galli:['plain','herd','草原に出た一団が、長い脚で距離を稼ぐ。','ovi','dilo'],
 styraco:['plain','greet','角の先が触れる距離で、相手の出方を待つ。','trike'],
 diplo:['plain','herd','長い尾がぶつからないよう、間を空けて進む。','brachio','amarga'],
 cheetah:['plain','run','草むらを抜けて加速する。尾が左右の揺れを抑える。'],
 fox:['forest','evade','茂みの際で身をひねり、追手の顎を逃れる。','wolf'],
 elephant:['plain','herd','大きな仲間と歩調を合わせ、水場を目指す。','mammoth','rhino'],
 ram:['ridge','greet','角を寄せ、互いの力を確かめ合う。','bull'],
 rabbit:['forest','run','茂みを抜け、短い歩幅で一気に駆ける。'],
 falcon:['ridge','run','風を受ける翼を調整し、岩峰の間を加速する。'],
 ostrich:['plain','run','翼を使って釣り合いを取りながら、地上を駆ける。'],
 croc:['forest','attack','低い姿勢から、目の前の相手へ顎を突き出す。','komodo'],
 shark:['sea','herd','流れに乗り、大きさの違う魚たちが海中を横切る。','marlin','ichthyo'],
 stag:['forest','greet','大きな顎の間に、相手の角が迫る。','beetle'],
 crab:['ridge','greet','はさみを向け合い、互いに距離を測っている。','lobster']
};
export function story(m){
 if(stories[m.id])return stories[m.id];
 if(encounters[m.id])return encounters[m.id];
 const habitat=m.c==='sea'?'sea':['forest','ridge','plain','land'][m.i%4];
 return [habitat,m.i%3===0?'search':'walk',notes[m.id]];
}
export const clipFor=k=>({graze:'feed',drink:'feed',herd:'walk',greet:'idle'})[k]||k;
const clamp=t=>Math.max(0,Math.min(1,t));
export function action(k,t,m){
 const I=m.info;
 if(k==='attack'||k==='evade'){
   const u=clamp((t-(k==='attack'?.65:1.22))/3.7);
   const p=sample(k,u*clipLen(k,I,1),I,1);
   if(k==='evade')p.rz=(p.rz||0)-I.ref*.75*Math.sin(u*Math.PI);
   const wait=k==='attack'?.65:1.22;
   const resting=Math.max(clamp((wait-t)/.4),clamp((u-.86)/.14));
   return mixPose(p,sample('idle',t,I),resting);
 }
 if(k==='greet'){
   const p=sample('idle',t,I);
   p.head=-.18+.19*Math.sin(t*2);p.headR=.23*Math.sin(t*1.4);p.neckY=.08*Math.cos(t*2);
   return p;
 }
 if(k==='drink'||k==='graze'){
   t*=5/(DURATION+FADE);
   const u=clamp(Math.min(t,5-t)*1.25),a=u*u*(3-2*u);
   const p=sample('feed',t*1.2,I,1);
   p.neck=0;p.dip=-(m.dip??.7)*a+.035*a*Math.sin(t*5);p.head=(m.id==='horse'?.95:.7)*a;
   if(k==='drink'){
     // 手前の前脚を先に踏み出し、反対側の後脚を引いて首の重みを受ける。
     const H=I.ref;
     I.legs.forEach((leg,i)=>{
       const right=leg.b[0].endsWith('_r'),lead=right===leg.front;
       const phase=clamp((Math.min(t,5-t)-(lead?0:.24))/.55);
       const plant=phase*phase*(3-2*phase);
       p['x'+i]=H*plant*(leg.front?(right?.38:-.025):(right?.055:-.22));
       p['z'+i]=H*plant*(right?1:-1)*(leg.front?.115:.05);
       p['q'+i]=plant*(right?-.13:.065);
       p['y'+i]=H*.075*Math.sin(Math.PI*phase);
     });
     p.rz=.056*H*a;p.roll=(.055+.012*Math.sin(t*4))*a;
     p.ry=(p.ry||0)-H*.045*a;
   }
   p.jaw=a*(k==='drink'?.09:.28)*(.5+.5*Math.sin(t*8));
   return p;
 }
 return sample(clipFor(k),t,I);
}
export function muzzle(m){
 const [x,,z]=m.info.bones.head[1],p=m.info.mouth;
 return m.rig.b.head.localToWorld(new T.Vector3(p[0]-x,p[2]-z,0));
}
export function props(scene){
 const pool=new T.Mesh(new T.CircleGeometry(1,60),new T.MeshStandardMaterial({color:0x3c7e86,roughness:.18,metalness:.25}));
 const edge=pool.geometry.attributes.position;
 for(let i=1;i<edge.count;i++){
   const a=(i-1)*Math.PI/30,r=1+.085*Math.sin(5*a)+.044*Math.cos(9*a);
   edge.setXY(i,Math.cos(a)*r,Math.sin(a)*r);
 }
 pool.rotation.x=-Math.PI/2;pool.receiveShadow=true;
 const bank=new T.Group(),pebbles=new T.InstancedMesh(new T.DodecahedronGeometry(),new T.MeshStandardMaterial({roughness:1}),152);
 const reeds=new T.InstancedMesh(new T.ConeGeometry(1,1,4),new T.MeshStandardMaterial(),260);
 const o=new T.Object3D();
 for(const mesh of [pebbles,reeds]){
   const reed=mesh===reeds;
   for(let i=0;i<mesh.count;i++){
     const a=reed?Math.sin(Math.floor(i/13)*13)*1.86+.14*Math.sin(i):i*2.4;
     const r=1+.085*Math.sin(5*a)+.044*Math.cos(9*a)+.044*Math.sin(i*4.84);
     const h=(reed?.34:.088)*(1+.66*Math.sin(11*i));
     o.position.set(3.3*r*Math.cos(a),reed?h*.41:.045,-2.4*r*Math.sin(a));
     o.rotation.set(Math.sin(i)*.39,i,Math.cos(i*3)*.47);
     o.scale.set(reed?.019:h*1.6,h,reed?.021:h*1.25);
     o.updateMatrix();mesh.setMatrixAt(i,o.matrix);
     mesh.setColorAt(i,new T.Color(reed?0x91943d:0x8a7860).multiplyScalar(.68+.52*Math.abs(Math.sin(i))));
   }
   bank.add(mesh);
 }
 scene.add(bank);
 const ring=new T.Mesh(new T.RingGeometry(.96,1,48),new T.MeshBasicMaterial({color:0xc3ffff,transparent:true,side:T.DoubleSide}));
 ring.rotation.x=-Math.PI/2;
 const leaves=new T.Group(),blade=new T.ConeGeometry(.06,1,4);
 for(let j=0;j<50;j++){
   const b=new T.Mesh(blade,new T.MeshStandardMaterial({color:[0x809831,0xb1c941,0x486922][j%3]}));
   b.position.set(Math.cos(j*2.4)*j/65,.35,Math.sin(j*2.4)*j/65);
   b.rotation.z=Math.cos(j)*.77;b.rotation.x=Math.sin(j)*.55;leaves.add(b);
 }
 scene.add(leaves,pool,ring);
 const clear=()=>{bank.visible=leaves.visible=ring.visible=pool.visible=false};
 clear();
 return {clear,place(k,m){
   clear();if(!['drink','graze'].includes(k))return;
   // 機種ごとの顎の高さから、接地したまま届く首の角度を探す。
   let best=Infinity,dip,pt;
   for(let i=0;i<=32;i++){
     m.dip=i*.05;m.rig.apply(action(k,2,m),2,m.x);
     const pos=muzzle(m),err=Math.abs(pos.y-(k==='drink'?.04:.25));
     if(err<best){best=err;dip=m.dip;pt=pos}
     if(err<.13)break
   }
   m.dip=dip;
   if(k==='drink'){
     pool.visible=true;pool.scale.set(3.3,2.4,1);pool.position.set(pt.x+2.18,.067,pt.z);
     bank.visible=true;bank.position.set(pool.position.x,0,pt.z);
     ring.position.set(pt.x,.076,pt.z);
   }else{leaves.visible=true;leaves.position.set(pt.x,0,pt.z)}
 },step(t){
   if(pool.visible){
     const f=t%1;ring.visible=t>1.1&&t<DURATION;ring.scale.setScalar(.12+f*.83);ring.material.opacity=.7*(1-f);
   }
   if(leaves.visible)leaves.scale.y=.85-.08*t+.04*Math.sin(t*8);
 }};
}
