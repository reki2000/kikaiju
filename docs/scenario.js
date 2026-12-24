// 自動で動かすときの台本。[動作, 変化(配列なら抽選), 秒(繰り返し動作だけ)]
// who: hunt=肉食・猛獣 / prey=草食・大型 / small / wing / rept / sea / bug / 省略=全機
export const SCENES=[
 {n:'起動と巡回',s:[['boot',[0,2,3,7]],['idle',[1,2],3.4],['walk',[0,2],3.6],['search',[2,4],3.4],['turn',[0,1]],['walk',[9,3],3.4],['idle',[8],3],['run',[0],3]]},
 {n:'狩り',who:'hunt rept wing',s:[['search',[1],3.4],['walk',[1],3],['idle',[6],2.6],['run',[1,9],2.8],['jump',[1]],['attack',[1,9]],['feed',[2,3],3.6],['threat',[1]]]},
 {n:'待ち伏せ',who:'hunt rept bug sea',s:[['idle',[6],3],['search',[7],3.2],['walk',[1],2.8],['attack',[6,7]],['evade',[2]],['attack',[8]],['feed',[4],3.2],['idle',[9],3.2]]},
 {n:'縄張り争い',s:[['walk',[7],3],['threat',[3,6]],['back',[7],2.4],['threat',[4,5]],['attack',[0,4]],['hit',[1,2]],['evade',[0]],['attack',[8,5]],['threat',[1]]]},
 {n:'砲撃戦',s:[['search',[4],2.8],['shoot',[0]],['evade',[8,5]],['shoot',[2]],['run',[3],2.6],['shoot',[6,3]],['hit',[0]],['back',[3],2.2],['shoot',[9]],['threat',[9]]]},
 {n:'追撃戦',s:[['run',[0,1],2.8],['shoot',[1]],['run',[6],2.4],['jump',[8,1]],['run',[9],2.6],['attack',[3]],['turn',[5,7]],['shoot',[8]],['idle',[0],2.6]]},
 {n:'群れの見張り',who:'prey small',s:[['feed',[0,4],3.6],['search',[3],2.8],['feed',[1],2.8],['search',[9],2.6],['threat',[4,8]],['back',[9],2.4],['turn',[3]],['run',[0,7],3.2],['idle',[8],3]]},
 {n:'突進の応酬',who:'prey',s:[['threat',[8]],['run',[8],2.6],['attack',[3]],['hit',[3]],['turn',[2,3]],['attack',[4]],['threat',[3]],['walk',[5],3.2]]},
 {n:'空からの襲撃',who:'wing',s:[['walk',[9],3],['search',[8,2],2.8],['turn',[6,4]],['run',[5,9],2.6],['attack',[6]],['jump',[8]],['shoot',[4]],['evade',[8]],['idle',[1],2.8]]},
 {n:'深海の遭遇',who:'sea',s:[['walk',[0],3.4],['search',[4,0],3],['turn',[4]],['evade',[3]],['run',[3],2.8],['attack',[5,2]],['shoot',[0]],['back',[5],2.4],['idle',[3],3]]},
 {n:'群体の働き',who:'bug',s:[['walk',[3],3],['feed',[6],3.2],['search',[5],2.6],['turn',[9]],['feed',[7],3],['threat',[0]],['attack',[1]],['run',[6],2.6],['idle',[2],2.8]]},
 {n:'撃破と再起動',s:[['shoot',[7]],['hit',[6,9]],['walk',[6],2.8],['hit',[7]],['down',[3,0,6,4]],['boot',[9,8]],['idle',[2],2.6],['threat',[9]]]},
 {n:'機動試験',s:[['jump',[0]],['jump',[5,6]],['evade',[5]],['turn',[4]],['run',[3],2.6],['jump',[7,9]],['evade',[3]],['run',[5],2.6],['idle',[1],3]]},
 {n:'整備と休眠',s:[['idle',[4],3.2],['idle',[7],3.4],['sleep',[1,9]],['boot',[7,6]],['search',[6],2.8],['idle',[1],3],['walk',[4],3]]},
];
const WHO={dino2:'hunt',dino4:'prey',carn:'hunt',herb:'prey',small:'small',wing:'wing',rept:'rept',sea:'sea',bug:'bug'};
const LOOPS={idle:3,walk:3.2,run:2.8,back:2.4,search:3,feed:3.2},pickOf=a=>a[Math.floor(Math.random()*a.length)];
export const LOOPED=c=>c in LOOPS;
// 台本役: 次に演じる動作を順に返す
export class Director{
 constructor(){this.q=[];this.used=[];this.name='';this.i=0;this.n=0}
 reset(){this.q=[];this.used=[]}
 next(mode,cat,clip,clips){
  if(clip==='sleep'||clip==='down'){if(mode==='random'||this.q[0]?.[0]!=='boot')return{c:'boot',v:Math.floor(Math.random()*10)}}
  if(mode==='random'){this.name='ランダム';this.n=0;const p=clips.filter(c=>c!==clip&&c!=='boot'&&c!=='sleep'&&!(c==='down'&&Math.random()<.7)&&!this.used.includes(c)),c=pickOf(p);this.used.push(c);if(this.used.length>5)this.used.shift();return{c,v:Math.floor(Math.random()*10),d:LOOPS[c]&&LOOPS[c]*(.8+Math.random()*.6)}}
  if(!this.q.length){const w=WHO[cat],own=SCENES.filter(s=>s.who?.split(' ').includes(w)&&!this.used.includes(s.n)),all=SCENES.filter(s=>(!s.who||s.who.split(' ').includes(w))&&!this.used.includes(s.n)),s=pickOf(own.length&&Math.random()<.5?own:all);
   this.name=s.n;this.q=s.s.slice();this.n=s.s.length;this.i=0;this.used.push(s.n);if(this.used.length>5)this.used.shift()}
  const[c,v,d]=this.q.shift();this.i++;return{c,v:pickOf(v),d:d||LOOPS[c]}}
}
