// 骨格アニメーション: ポーズはチャンネル名→数値の平たいオブジェクト。脚は接地位置からIKで解く。
// 座標系は glTF と同じ (x=前, y=上, z=右)。
import {adapt} from './relief.js';
import * as THREE from 'three';
const {sin,cos,PI,abs,max,min,atan2,acos,hypot}=Math, TAU=2*PI;
const sm=x=>{x=max(0,min(1,x));return x*x*(3-2*x)};
const fr=x=>x-Math.floor(x);
// キーフレーム補間 k(t, t0,v0, t1,v1, ...)
const k=(t,...a)=>{if(t<=a[0])return a[1];for(let i=2;i<a.length;i+=2)if(t<=a[i])return a[i-1]+(a[i+1]-a[i-1])*sm((t-a[i-2])/(a[i]-a[i-2]));return a[a.length-1]};
const hump=(t,a,b)=>t<=a||t>=b?0:sin(PI*(t-a)/(b-a));

const SPEC={
 rex:{ walk:{T:1.75,D:.62,S:2.5,H:.55,ph:[0,.5]}, run:{T:.86,D:.4,S:3.1,H:.95,ph:[0,.5]}, u:1 },
 wolf:{ walk:{T:1.15,D:.66,S:1.25,H:.3,ph:[0,.5,.25,.75]}, run:{T:.58,D:.3,S:1.7,H:.52,ph:[0,.1,.5,.62]}, u:.5 },
 trike:{ walk:{T:1.9,D:.68,S:1.3,H:.32,ph:[0,.5,.25,.75]}, run:{T:.8,D:.44,S:1.62,H:.46,ph:[0,.5,.55,.05]}, u:.62 }};

const M0={T:1,S:1,H:1,D:0,ph:null};let MOD=M0;
// 接地直後に脚へ荷重がかかり、頭・尾は胴より少し遅れて戻る。
function impact(p,l,u,period){
  const age=u*period;
  const press=k(age,0,0,.105,1,.26,.32,.43,0);
  const lag=k(age,0,0,.18,1,.45,0);
  p.pressure=(p.pressure||0)+press;
  p.loadPitch=(p.loadPitch||0)+(l.front?-1:1)*press;
  p.loadRoll=(p.loadRoll||0)+(l.b[0].endsWith('_r')?1:-1)*press;
  p.inertia=(p.inertia||0)+lag;
}
function gait(p,g0,t,legs,big){
  const g={T:g0.T*MOD.T,S:g0.S*MOD.S,H:g0.H*MOD.H,D:Math.min(.86,g0.D+MOD.D),ph:MOD.ph&&MOD.ph.length>=legs.length?MOD.ph:g0.ph};
  const c=t/g.T;
  legs.forEach((l,i)=>{
    const u=fr(c+g.ph[i]);impact(p,l,u,g.T); let x,y=0,f=0;
    if(u<g.D){const s=u/g.D; x=g.S*(.5-s); f=-max(0,(s-.72)/.28)*(big?.75:.4)}
    else{const s=(u-g.D)/(1-g.D); x=g.S*(-.5+s-sin(TAU*s)*.09); y=g.H*Math.pow(sin(PI*s),1.2)*(1-.25*s);
      f=k(s,0,big?-.75:-.4,.35,big?-1:-.7,.8,.16,1,0)}
    p['x'+i]=x;p['y'+i]=y;p['f'+i]=f;
  });
  p.speed=g.S/(g.D*g.T); return c;
}
// ---- クリップ: (t, 種, 脚) → ポーズ ----
const C={
 idle(t,id,L){const p={},u=SPEC[id].u,b=sin(t*1.5);
  p.ry=-.05*u+b*.035*u; p.chest=b*.012; p.neck=sin(t*1.5-.6)*.03; p.head=-sin(t*1.5-1)*.03; p.jaw=.03+max(0,sin(t*.45))*.05;
  p.headY=sin(t*.5)*.18+sin(t*1.13)*.05; p.neckY=sin(t*.5+.2)*.08; p.tailY=sin(t*.8)*.09; p.tw=.06; p.ts=1.4; p.arm=sin(t*1.5)*.06;p.ear=sin(t*2.1)>.94?.35:0;p.glow=.9+.15*b;return p},
 walk(t,id,L){const p={},g=SPEC[id].walk,u=SPEC[id].u,c=gait(p,g,t,L,id=='rex')*TAU;
  if(id=='rex'){p.ry=-.16+cos(2*c-.9)*.07;p.rz=-sin(c-.2)*.13;p.roll=sin(c-.2)*.045;p.yaw=sin(c)*.06;p.chest=.02+cos(2*c)*.02;p.chestY=-sin(c)*.09;p.neck=cos(2*c-.8)*.035;p.head=-cos(2*c-1.2)*.05;p.headY=sin(c)*.05;p.tailY=0;p.tw=.12;p.tph=c;p.arm=sin(2*c)*.08}
  else{p.ry=-.06*u*2+cos(2*c)*.025*u*2;p.rz=-sin(c)*.05*u*2;p.roll=sin(c)*.03;p.chestY=-sin(c)*.05;p.hipsY=sin(c)*.06;p.hipsR=sin(c)*.05;p.neck=(id=='wolf'?-.22:0)+cos(2*c-.5)*.04;p.head=(id=='wolf'?.2:0)-cos(2*c-.9)*.045;p.tw=.09;p.tph=c}
  p.jaw=.04;p.glow=1;return p},
 run(t,id,L){const p={},g=SPEC[id].run,u=SPEC[id].u,c=gait(p,g,t,L,id=='rex')*TAU;
  if(id=='rex'){p.ry=-.32+cos(2*c-2.2)*.14;p.rz=-sin(c)*.08;p.roll=sin(c)*.05;p.pitch=-.1;p.yaw=sin(c)*.07;p.chestY=-sin(c)*.12;p.chest=.0;p.neck=-.16+cos(2*c)*.05;p.head=.2-cos(2*c-.5)*.05;p.tail=.08;p.tw=.15;p.tph=c;p.arm=.4+sin(2*c)*.12;p.jaw=.22+cos(2*c)*.05}
  else if(id=='wolf'){const e=cos(c-.6);p.ry=-.12+sin(c+.9)*.13;p.pitch=sin(c-.3)*.09;p.hips=e*.26;p.chest=-e*.13;p.neck=-.38+e*.1;p.head=.42-e*.03;p.tail=-e*.14;p.tw=.05;p.tph=c;p.jaw=.16;p.ear=.75;
    for(const i of[0,1])p['x'+i]=(p['x'+i]||0)+.12;for(const i of[2,3])p['x'+i]+=.14}
  else{const e=cos(c);p.ry=-.12+cos(2*c)*.06;p.pitch=-.035+e*.03;p.hips=e*.05;p.chest=-e*.03;p.neck=-.1;p.head=-.12+e*.05;p.roll=sin(c)*.03;p.tail=.12;p.tw=.09;p.tph=c;p.jaw=.08}
  p.glow=1.3;return p},
 search(t,id,L){const p={},u=SPEC[id].u,q=fr(t/7)*7;
  const y=k(q,0,-.1,1.1,.85,2.1,.9,3.6,-.85,4.8,-.95,6,.1,7,-.1);
  p.neckY=y*.45;p.headY=y*.55;p.chestY=y*.12;p.headR=k(q,1.1,0,1.5,.22,2,.22,2.4,0,3.7,0,4.1,-.22,4.6,-.22,5,0);
  const low=k(q,0,0,2.4,0,3,1,4.6,1,5.2,0);p.neck=(id=='wolf'?-.3:-.12)-low*(id=='rex'?.3:.32);p.head=(id=='wolf'?.2:.02)-low*.04;p.chest=-low*.06;
  p.ry=(-.08-low*.16)*u*1.6+sin(t*2)*.012*u;p.tailY=-y*.16;p.tail=.06;p.tw=.05;p.ts=1.2;p.jaw=.02;p.ear=-.12-sin(t*5)*.06*(1-low);p.arm=.1;p.scan=1;p.glow=1.5;
  return p},
 threat(t,id,L){const p={},u=SPEC[id].u,a=k(t,0,0,.55,1,.8,1,2.9,1,3.6,0),r=k(t,.75,0,1.0,1,2.5,1,2.9,0),sh=sin(t*46)*r;
  if(id=='rex'){const d=k(t,0,0,.5,1,.95,-.7,2.6,-.6,3.6,0);p.ry=-.25*a;p.pitch=d*.14;p.chest=.1*max(0,d);p.neck=k(t,0,0,.5,.4,.95,-.25,2.6,-.18,3.6,0);p.head=k(t,0,0,.5,.18,.95,.18,2.6,.12,3.6,0)+sh*.012;p.headY=sin(t*5)*.16*r;p.neckY=sin(t*5-.4)*.08*r;p.jaw=r*.85+sh*.03+.05;p.tail=.18*a;p.tailY=sin(t*4)*.2*r;p.tw=.05;p.ts=6;p.arm=.55*a;
    p.x0=.5*a;p.y0=.3*hump(t,.2,.6)+.5*hump(t,2.75,3.3);p.x1=-.5*a;p.y1=.3*hump(t,.0,.4)+.3*hump(t,3.2,3.6)}
  else if(id=='wolf'){p.ry=-.34*a;p.chest=-.1*a;p.hips=-.04*a;p.neck=-.62*a;p.head=.6*a+sh*.012;p.headY=sin(t*3.2)*.12*a;p.jaw=(.16+.3*r)*a+sh*.02;p.ear=.85*a;p.tail=.26*a;p.tw=.02;p.ts=9;p.rx=-.18*a;
    p.x2=.2*a;p.x3=-.06*a;p.z2=-.1*a;p.z3=.1*a;p.z0=-.08*a;p.z1=.08*a;p.y2=.12*hump(t,.1,.5);p.y3=.12*hump(t,.0,.35);
    const bk=k(t,1.3,0,1.45,1,1.6,0)+k(t,1.9,0,2.05,1,2.2,0);p.jaw+=bk*.45;p.head+=bk*.12;p.rx+=bk*.16}
  else{const s=t<2.8?t:9,st=k(fr(s/.62),0,0,.35,1,.7,1,1,0)*(t>.5&&t<2.98?1:0);p.ry=-.12*a;p.chest=-.05*a;p.neck=-.1*a;p.head=k(t,0,0,.5,-.42,1.4,-.42,1.8,.24,2.6,.26,3.1,-.1,3.6,0)+sh*.008;p.headR=sin(t*3.4)*.12*a;p.headY=sin(t*1.7)*.14*a;p.jaw=k(t,1.6,.03,1.9,.42,2.6,.4,3,.03);
    p.x2=-.5*st+.12*a;p.y2=.26*st;p.f2=-.6*st;p.tail=.1*a;p.tailY=sin(t*6)*.26*a;p.tw=.03;p.roll=-.02*st;if(t>.8&&t<3&&st>.95)p.dust=2}
  p.glow=1+2.6*a+sh*.4;p.quake=r*.5*(id=='rex'?1:.35);return p},
 evade(t,id,L){const p={},u=SPEC[id].u,q=id=='trike'?1.0:id=='rex'?1.5:1.05;
  // 沈み込み→横跳び→着地→踏み直して戻る
  const m=k(t,.28,0,.72,1,1.35,1,2.05,0),cr=k(t,0,0,.26,1,.46,-.35,.72,.9,1.15,.55,1.5,.2,2.3,0),air=hump(t,.34,.74);
  p.rz=-m*q;p.rx=-k(t,.28,0,.72,.45,1.4,.45,2.05,0)*u*1.6;p.ry=-cr*.42*u*1.5+air*.42*u*1.5;p.roll=-k(t,0,0,.26,.1,.5,-.2,.8,.12,1.3,0);p.yaw=-k(t,.2,0,.7,.24,1.4,.2,2.1,0);
  p.chestY=k(t,.2,0,.7,.2,1.6,.12,2.2,0);p.headY=k(t,.2,0,.7,.35,1.6,.2,2.2,0);p.neck=-.15*max(0,cr);p.head=.12*max(0,cr);p.tailY=k(t,.2,0,.5,-.4,.9,.35,1.4,-.1,2.2,0);p.tail=.1*m;p.tw=.03;p.ts=5;p.jaw=.12*m;p.ear=.6*m;p.arm=.4*m;
  L.forEach((l,i)=>{const d=(i%2)*.05,a=k(t,.32+d,0,.7+d,1),b=k(t,1.4+(i%2)*.18+(i>1?.12:0),0,1.7+(i%2)*.18+(i>1?.12:0),1),w=a-b;
    p['z'+i]=-w*q;p['x'+i]=-w*.45*u*1.6;p['y'+i]=(hump(t,.32+d,.7+d)*.8+hump(t,1.4+(i%2)*.18+(i>1?.12:0),1.7+(i%2)*.18+(i>1?.12:0))*.35)*u;p['f'+i]=-hump(t,.32+d,.7+d)*.6});
  p.glow=1.6;if(t>.7&&t<.8)p.dust=3;return p},
 attack(t,id,L){const p={};
  if(id=='rex'){ // 踏み込み→噛みつき→振り回し→後退
   const m=k(t,.55,0,1.0,1,2.0,1,2.85,0);p.rx=k(t,0,0,.5,-.45,1.0,1.9,2.0,1.8,2.85,0);
   p.ry=k(t,0,0,.5,-.42,.8,-.1,1.05,-.42,2,-.3,2.9,0);p.pitch=k(t,0,0,.5,.12,1.05,-.2,2,-.12,2.8,0);p.chest=k(t,0,0,.5,.1,1.05,-.12,2,-.06,2.8,0);
   p.neck=k(t,0,0,.5,.4,1.02,-.3,1.3,-.26,2,-.05,2.8,0);p.head=k(t,0,0,.5,.08,1.0,.34,1.12,.12,2,.1,2.8,0);
   p.jaw=k(t,.2,.04,.75,1.0,.98,1.0,1.08,.04,2.8,.04);const s=sin((t-1.2)*17)*(t>1.2&&t<1.95?1:0)*k(t,1.2,1,1.95,.25);p.headY=s*.26;p.neckY=s*.16;p.headR=s*.3;p.chestY=s*.05;p.tailY=-s*.16;p.tail=.1*m;p.tw=.04;p.ts=5;p.arm=.5*m;
   const a=k(t,.5,0,.95,1),b=k(t,2.05,0,2.4,1),e=k(t,.72,0,1.05,.35),f=k(t,2.4,0,2.8,.35);p.x0=2.35*(a-b);p.y0=.8*hump(t,.5,.95)+.4*hump(t,2.05,2.4);p.f0=-.6*hump(t,.5,.95);p.x1=(e-f)*2.2;p.y1=.3*hump(t,.72,1.05)+.3*hump(t,2.4,2.8);p.f1=-.5*hump(t,.8,2.2);
   p.hit=t>1.05&&t<1.16;p.quake=k(t,.94,0,.97,1,1.3,0)}
  else if(id=='wolf'){ // 溜め→跳躍→前脚で斬り下ろし→跳び退く
   const j=hump(t,.55,1.12),bk=hump(t,1.7,2.15);p.rx=k(t,0,0,.5,-.45,1.1,2.1,1.65,2.0,2.18,0);p.ry=k(t,0,0,.5,-.52,.62,-.1,1.12,-.42,1.6,-.25,1.72,-.2,2.2,-.25,2.6,0)+j*1.15+bk*.5;
   p.pitch=k(t,.4,0,.62,.42,.85,.12,1.1,-.3,1.4,-.08,1.8,.1,2.2,0);p.hips=k(t,0,0,.5,.22,.7,-.2,1.12,.25,1.6,0);p.chest=k(t,0,0,.5,-.12,.75,.12,1.12,-.1,1.6,0);
   p.neck=k(t,0,0,.5,-.45,.8,.05,1.12,-.4,1.7,-.2,2.5,0);p.head=k(t,0,0,.5,.45,.9,.2,1.15,.1,1.7,.2,2.5,0);p.jaw=k(t,.4,.05,.75,.85,1.08,.9,1.2,.08,2.6,.04);p.ear=k(t,0,0,.3,.8,2,.8,2.6,0);p.tail=k(t,0,0,.5,-.2,.8,.35,1.3,-.1,2.4,0);p.tw=.03;p.ts=4;
   L.forEach((l,i)=>{const F=i>1,t0=F?.5:.66,t1=F?1.08+(i==3?.05:0):1.16,b0=F?1.68:1.76,b1=2.12+(i%2)*.06,a=k(t,t0,0,t1,1),b=k(t,b0,0,b1,1);
     p['x'+i]=2.1*(a-b)+(F?.55*hump(t,.5,1.1):-.5*hump(t,.62,1.05));p['y'+i]=(F?1.5:.95)*hump(t,t0,t1)+(F?.2:0)*0+.55*hump(t,b0,b1);p['f'+i]=(F?.7*hump(t,.5,.95)-.8*hump(t,.9,1.12):-1*hump(t,.62,1.1))});
   p.hit=t>1.08&&t<1.18;p.quake=k(t,1.08,0,1.11,.6,1.35,0)}
  else{ // 助走→激突→突き上げ→後退
   p.rx=k(t,0,0,.7,-.7,1.55,2.3,2.4,2.3,3.7,0);const run=t>.7&&t<1.55,ba=t>2.5&&t<3.72;
   p.ry=k(t,0,0,.6,-.2,1.5,-.18,1.9,-.16,2.5,0);p.pitch=k(t,0,0,.6,.03,1.45,-.09,1.62,-.06,1.95,.13,2.5,0);p.neck=k(t,0,0,.6,-.16,1.5,-.16,1.9,.12,2.6,0);p.head=k(t,0,0,.6,-.5,1.5,-.52,1.88,.5,2.2,.36,2.9,0);p.headR=k(t,1.6,0,1.9,.2,2.4,0);p.jaw=k(t,1.6,.03,1.9,.35,2.4,.03);p.chest=k(t,1.4,0,1.55,-.05,1.9,.07,2.5,0);p.tail=k(t,.5,0,1,.16,1.9,-.1,2.6,0);p.tw=.05;p.ts=6;
   L.forEach((l,i)=>{let x,y=0,f=0;const d=[0,.5,.55,.05][i];
     if(t<=.7){const s=k(t,.1+d*.2,0,.4+d*.2,1);x=-.7*s*.8;y=.16*hump(t,.1+d*.2,.4+d*.2)}
     else if(t<1.62){const n=2.5,g=(t-.7)/.92,c=g*n+d,u=fr(c),st=min(1,(Math.floor(c)-Math.floor(d)+sm(u*1.0))/n);const w=(Math.floor(c)+sm(min(1,u/.55))-d)/n;x=-.56+2.86*max(0,min(1,w));y=u<.55?.42*sin(PI*u/.55)*(w<1?1:.0):0;f=-.5*y}
     else if(t<2.5){x=-.56+2.86*max(0,min(1,(Math.floor(2.5+d)+sm(min(1,fr(2.5+d)/.55))-d)/2.5));x+=(2.3-x)*k(t,1.62,0,2.0,1);y=.14*hump(t,1.62,2.0)*(x<2.29||i%2?1:0)}
     else{const n=2,g=min(1,(t-2.5)/1.22),dd=d*.6,s=max(0,min(n,g*(n+.6)-dd)),w=Math.floor(s)+sm(fr(s)*1.0);x=2.3*(1-min(1,w/n));y=s>0&&s<n?.2*sin(PI*fr(s)):0}
     p['x'+i]=x;p['y'+i]=y;p['f'+i]=f});
   if(run&&fr(t*7)<.3)p.dust=2;p.hit=t>1.58&&t<1.7;p.quake=k(t,1.52,0,1.57,1,1.95,0)}
  p.glow=k(t,0,1,.4,3.4,2,3,2.8,1);return p}
};

// ---- 体型クラス ----
const REF={biped:['rex',3.5],digit:['wolf',2.1],heavy:['trike',2.45]};
const MOVE=['rx','ry','rz','speed'];
const lab={fly:['巡航','高速飛行'],hover:['巡航','高速飛行'],swim:['遊泳','高速遊泳'],float:['遊泳','高速遊泳'],snake:['蛇行','高速蛇行']};
export const moveLabel=R=>lab[R.water?'swim':R.cls]||['歩行','走行'];
function len0(c,R){if(c==='shoot')return 3.4; // 0=ループ
 const k=REF[R.cls],f=k?max(.8,min(1.35,Math.sqrt(R.ref/k[1]))):1;
 if(c==='attack')return(k?{rex:3,wolf:2.7,trike:3.8}[style(R)]:2.8)*f;return c==='threat'?3.6*f:c==='evade'?2.3*f:0}
const style=R=>R.cls==='biped'?'rex':R.herb||R.cls==='heavy'?'trike':'wolf';
const EV=t=>({m:k(t,.28,0,.72,1,1.35,1,2.05,0),cr:k(t,0,0,.26,1,.46,-.35,.72,.9,1.15,.55,1.5,.2,2.3,0),air:hump(t,.34,.74)});
const N={
 // 這行・多脚
 crawl(clip,t,R){const p={},s=R.step,h=R.ref,L=R.legs,n=L.length,ph=R.ph,multi=R.cls==='multi',slow=Math.sqrt(max(.5,h));
  const go=(T,D,S,H)=>{T*=MOD.T;S*=MOD.S;H*=MOD.H;D=Math.min(.86,D+MOD.D);const c=t/T;L.forEach((l,i)=>{const u=fr(c+ph[i%ph.length]);impact(p,l,u,T);if(u<D){p['x'+i]=S*(.5-u/D)}else{const q=(u-D)/(1-D);p['x'+i]=S*(-.5+q-sin(TAU*q)*.09);p['y'+i]=H*sin(PI*q)}});p.speed=S/(D*T);return c*TAU};
  if(clip==='idle'){p.ry=sin(t*1.5)*.02*h;p.headY=sin(t*.6)*.2;p.neck=sin(t*1.3)*.04;p.jaw=max(0,sin(t*.5))*.1;p.tailY=sin(t*.7)*.12;p.tw=.05;p.ts=1.3;p.cl=.1+.1*sin(t*1.9);p.ca=sin(t*1.2)*.06;p.w=.03*sin(t*2)}
  if(clip==='walk'||clip==='run'){const r=clip==='run',c=go((r?.5:1.05)*slow,r?.5:.66,s*(r?.62:.5),s*(r?.26:.2)*(multi?1:.8));p.ry=(r?.06:.03)*h*sin(2*c);const u=multi?.35:1;p.chestY=-sin(c)*.13*u;p.hipsY=sin(c)*.14*u;p.headY=sin(c)*.1*u;p.tw=multi?.06:.2;p.tph=c;p.tailY=0;p.jaw=r?.2:.05;p.neck=r?.05:0;p.ca=sin(c)*.08;p.cl=r?.3:.1;p.roll=sin(c)*.02}
  if(clip==='search'){const y=k(fr(t/7)*7,0,-.1,1.1,.8,2.1,.85,3.6,-.8,4.8,-.9,6,.1,7,-.1);p.headY=y*.7;p.neckY=y*.5;p.yaw=multi?y*.12:0;p.chestY=multi?0:y*.12;p.ry=.08*h;p.scan=1;p.tw=.05;p.ts=1.4;p.ca=.12+sin(t*2)*.06;p.cl=.25}
  if(clip==='threat'){const a=k(t,0,0,.5,1,2.9,1,3.6,0),r=k(t,.7,0,1,1,2.5,1,2.9,0),q=sin(t*40)*r;p.pitch=a*(multi?.22:.12);p.ry=a*h*(multi?.22:.18);p.neck=a*.3;p.head=-a*.08+q*.01;p.jaw=r*.8+q*.03;p.tail=a*.3;p.tailY=sin(t*5)*.25*a;p.tw=.04;p.ts=7;p.cl=a*(.55+.45*sin(t*9)*r);p.ca=a*.75;p.co=a*.5;p.w=a*.5+sin(t*50)*.12*r;p.quake=r*.3;p.md=a*.6
   if(multi&&n>=6&&!R.claws)for(const i of[0,1]){p['y'+i]=a*s*.75;p['x'+i]=a*s*.3+sin(t*7+i*2)*.1*s*r}}
  if(clip==='evade'){const{m,cr,air}=EV(t),q=s*1.1;p.rz=-m*q;p.ry=(-cr*.22+air*.5)*h;p.roll=-k(t,0,0,.26,.1,.5,-.25,.8,.12,1.3,0);p.yaw=-k(t,.2,0,.7,.2,1.4,.16,2.1,0);p.tailY=k(t,.2,0,.5,-.4,.9,.35,2.2,0);p.tw=.04;p.ts=6;p.cl=.4*m;p.ca=.4*m;p.w=.4*air;
   L.forEach((l,i)=>{const j=i%4,a=k(t,.32,0,.7,1),b0=1.35+j*.1,b=k(t,b0,0,b0+.3,1);p['z'+i]=-(a-b)*q;p['y'+i]=(hump(t,.32,.7)*.55+hump(t,b0,b0+.3)*.25)*min(s,h*1.4)})}
  if(clip==='attack'){const d=s*1.1,w=k(t,0,0,.55,1,.85,0),st=k(t,.6,0,.92,1,1.7,1,2.6,0),r=k(t,1.0,0,1.2,1,1.6,1,2,0);p.rx=(-.4*w+st)*d;p.ry=(-.16*w+.12*hump(t,.6,1))*h;p.pitch=.1*w-.08*st;p.neck=.25*w-.12*st;p.jaw=k(t,.3,.05,.75,1,.95,1,1.06,.03,1.5,.5,1.7,.03);p.headY=sin(t*16)*.22*r;p.headR=sin(t*16)*.2*r;p.md=k(t,.3,0,.75,1,.95,1,1.05,-.1,2,0);
   p.ca=.9*w+.25*st;p.cl=k(t,.2,.1,.7,1,.98,1,1.06,0,1.35,.7,1.5,0,2.6,.1);p.co=.5*w-.35*st;p.tail=.2*w;p.sting=k(t,.2,0,.7,-.6,1.0,1,1.3,1,1.8,0);p.tailY=-sin(t*16)*.12*r;p.tw=.03;p.ts=5;p.w=.4*w;
   L.forEach((l,i)=>{const j=(i%4)*.05,a=k(t,.55+j,0,.85+j,1),b=k(t,1.75+j*2,0,2.15+j*2,1);p['x'+i]=d*(a-b);p['y'+i]=(.35*hump(t,.55+j,.85+j)+.22*hump(t,1.75+j*2,2.15+j*2))*min(s,h*1.4)});p.hit=t>1.02&&t<1.14;p.quake=k(t,.95,0,1,.6,1.3,0)}
  return p},
 // 羽ばたき・滑空
 fly(clip,t,R){const p={},g=Math.sqrt(R.span/3),f=(1/g)*TAU,z=R.mid,ins=R.cls==='hover',S=R.span*.32,wt=R.water?.45:1;const flap=(a,q=1,o=0)=>{if(ins){p.ry=p.ry||0;p.w=sin(t*58)*.55+o;p.w2=0}else{const c=t*f*q*wt*.82,stroke=c+.23*sin(c);
    p.w=sin(stroke)*a+o;p.w2=sin(stroke-.78)*a*.71;
    p.ry=(p.ry||0)-sin(c-.65)*a*S*.21}};
  p.tw=ins?.05:.03;p.ts=2;p.leg=sin(t*2)*.05;
  L6(p,R,t);
  if(clip==='idle'){flap(.5,.95,.05);p.ry+=sin(t*1.1)*.08*S;p.pitch=ins?.05:.16;p.neck=-.1;p.headY=sin(t*.6)*.3;p.jaw=max(0,sin(t*.5))*.1;p.rx=sin(t*.7)*.1*S}
  if(clip==='walk'){flap(.42,.85,.06);p.speed=S*3.2;p.roll=sin(t*.6)*.1;p.rz=-sin(t*.6)*.4*S;p.headY=sin(t*.6)*.1;p.leg=-.7;p.pitch=.02}
  if(clip==='run'){const gl=sm((sin(t*1.1)+.2)*2);flap(.62*(1-gl)+.04,1.7,-.05*gl);p.ws=.45*gl;p.speed=S*8;p.pitch=-.16-.08*gl;p.neck=.12;p.roll=sin(t*1.1)*.22;p.rz=-sin(t*1.1)*.6*S;p.leg=-1;p.jaw=.1}
  if(clip==='search'){const y=k(fr(t/7)*7,0,-.1,1.1,.8,2.1,.9,3.6,-.85,4.8,-.9,6,.1,7,-.1);flap(.3,.9,.1);p.headY=y*.7;p.neckY=y*.4;p.yaw=y*.18;p.roll=-y*.1;p.rz=-y*.5*S;p.neck=-.2;p.head=-.1;p.scan=1;p.speed=S*.8}
  if(clip==='threat'){const a=k(t,0,0,.5,1,2.9,1,3.6,0),r=k(t,.7,0,1,1,2.5,1,2.9,0);flap(.5+.12*r,1.15,.4*a);p.pitch=.55*a;p.ry+=.3*S*a;p.neck=-.35*a;p.head=-.15*a+sin(t*40)*.012*r;p.jaw=.9*r+.05;p.leg=.8*a;p.tail=-.2*a;p.headY=sin(t*4)*.15*r;p.quake=.3*r;p.md=a*.7;p.cl=a;p.ca=a*.5;p.sting=-.4*a}
  if(clip==='evade'){const c=k(t,.2,0,1.15,1);flap(.25,1,-.1*hump(t,.15,1.2));p.roll=-c*TAU;if(t>1.2)p.roll=0;p.rz=-k(t,.2,0,1,1.5,1.4,1.5,2.2,0)*S;p.ry+=(.5*hump(t,.1,1.2)-.1)*S;p.ws=.4*hump(t,.1,1.3);p.leg=-.8;p.speed=S*3*hump(t,0,2.3)}
  if(clip==='attack'){const w=k(t,0,0,.6,1,.95,0),d=k(t,.65,0,1.1,1,1.6,1,2.7,0);flap(.5-.35*d,1.3,.55*w-.12*d);p.ws=.55*d*(t<1.5?1:0);p.rx=(-.8*w+1.5*d)*S;p.ry+=(.75*w-min(1,d)*min(1.1,z/S*.42))*S;p.pitch=.35*w-.34*hump(t,.7,1.15)+.5*k(t,1.05,0,1.25,1,1.6,1,2,0);p.neck=-.2*w+.1*d;p.jaw=k(t,.4,.05,.8,.9,1.12,.9,1.2,.05);p.leg=k(t,.6,0,1.05,1.3,1.5,1.2,2.2,0);p.md=k(t,.4,0,.9,1,1.1,1,1.18,0);p.sting=k(t,.7,0,1.05,1.2,1.4,1.2,1.9,0);p.hit=t>1.12&&t<1.25;p.quake=k(t,1.1,0,1.14,.5,1.4,0);p.cl=k(t,.5,0,1,1,1.12,0)}
  return p},
 swim(clip,t,R){const p={},L=R.ref,q=min(1.4,max(.75,Math.sqrt(4/L))),S=L*.2;const sw=(a,f)=>{p.sw=a;p.sf=t*TAU*f*q;p.w=sin(t*TAU*f*q*.5)*.18;p.yaw=(p.yaw||0);if(!R.vert)p.yaw+=sin(p.sf+.6)*a*.22;else p.pitch=(p.pitch||0)+sin(p.sf+.6)*a*.18};
  if(clip==='idle'){sw(.3,.42);p.ry=sin(t*.9)*.08*S;p.jaw=.05+max(0,sin(t*.6))*.1;p.roll=sin(t*.5)*.05}
  if(clip==='walk'){sw(.5,.75);p.speed=S*2.6;p.ry=sin(t*.7)*.12*S;p.roll=sin(t*.6)*.08}
  if(clip==='run'){sw(.62,1.55);p.speed=S*8;p.pitch=(p.pitch||0)-.03;p.roll=sin(t*1.2)*.16;p.rz=-sin(t*1.2)*.4*S;p.w-=.3;p.jaw=.12}
  if(clip==='search'){const y=k(fr(t/7)*7,0,-.1,1.1,.6,2.1,.65,3.6,-.6,4.8,-.65,6,.1,7,-.1);p.yaw=y*.5;sw(.3,.5);p.headY=y*.35;p.neckY=y*.6;p.pitch=(p.pitch||0)-.08;p.scan=1;p.roll=-y*.12;p.speed=S*.6}
  if(clip==='threat'){const a=k(t,0,0,.5,1,2.9,1,3.6,0),r=k(t,.7,0,1,1,2.5,1,2.9,0);sw(.3+.2*a,.9);p.pitch=(p.pitch||0)+.2*a;p.neck=.22*a;p.jaw=r+.05;p.head=sin(t*40)*.012*r;p.headY=sin(t*5)*.14*r;p.w=.5*a+sin(t*8)*.12;p.tail=-.1*a;p.quake=.3*r}
  if(clip==='evade'){sw(.5+.5*hump(t,.1,1),1.4);p.rz=-k(t,.15,0,.75,1.7,1.4,1.7,2.2,0)*S;p.roll=-k(t,.1,0,.95,1)*TAU;if(t>.95)p.roll=0;p.ry=.4*S*hump(t,.1,1.1);p.speed=S*3*hump(t,0,2.3)}
  if(clip==='attack'){const w=k(t,0,0,.65,1,.95,0),d=k(t,.65,0,1.08,1,1.7,1,2.7,0),r=k(t,1.15,0,1.25,1,1.7,1,1.95,0);sw(.35+.45*hump(t,.5,1.3),1.7);p.rx=(-1.0*w+2.2*d)*S;p.pitch=(p.pitch||0)+.12*w-.06*d;p.neck=.25*w-.1*d;p.jaw=k(t,.3,.05,.8,1.1,1.06,1.1,1.16,.03);p.headY=sin(t*16)*.2*r;p.yaw=(p.yaw||0)+sin(t*16)*.06*r;p.roll=sin(t*16)*.1*r;p.w=-.4*d;p.hit=t>1.12&&t<1.24;p.quake=k(t,1.1,0,1.14,.6,1.4,0)}
  return p},
 float(clip,t,R){const p={},S=.9,pu=f=>{const u=fr(t*f);return u<.3?sm(u/.3):1-sm((u-.3)/.7)};
  p.w=sin(t*3)*.3;p.tA=.16;p.tf=t*1.8;
  if(clip==='idle'){p.ry=sin(t*.9)*.15;p.ts2=.1;p.pitch=sin(t*.6)*.04;p.headY=sin(t*.4)*.06}
  if(clip==='walk'||clip==='run'){const r=clip==='run',u=pu(r?1.1:.55);p.speed=-(r?5:1.8)*(.45+u);p.ts2=.42*(1-u)-.22*u;p.tA=r?.07:.1;p.ry=.1*sin(t*.8);p.pitch=(r?-.03:.02);p.rx=-u*.3}
  if(clip==='search'){const y=k(fr(t/7)*7,0,-.1,1.1,.7,2.1,.75,3.6,-.7,4.8,-.75,6,.1,7,-.1);p.yaw=y*.6;p.pitch=-.12;p.ry=.2;p.ts2=.12;p.scan=1}
  if(clip==='threat'){const a=k(t,0,0,.6,1,2.9,1,3.6,0);p.ts2=.55*a;p.tA=.16+.05*a;p.tf=t*(1.8);p.pitch=.28*a;p.ry=.5*a;p.quake=.25*a}
  if(clip==='evade'){const m=k(t,.15,0,.6,1,1.4,1,2.2,0);p.rz=-m*1.7;p.rx=-m*1.4;p.yaw=.35*m;p.ts2=-.2*hump(t,.1,.8)+.3*hump(t,.7,2);p.roll=-k(t,.1,0,.9,1)*TAU;if(t>.9)p.roll=0;p.ry=.5*hump(t,.1,1)}
  if(clip==='attack'){const w=k(t,0,0,.65,1,.95,0),d=k(t,.65,0,1.05,1,1.7,1,2.7,0);p.rx=-1.0*w+2.2*d;p.ts2=.6*w-.2*d;p.tA=.1+.12*hump(t,1.1,2);p.tf=t*4;p.pitch=.15*w;p.hit=t>1.08&&t<1.2;p.quake=k(t,1.06,0,1.1,.5,1.4,0)}
  return p},
 snake(clip,t,R){const p={},r=R.ref/2;const sl=(a,f)=>{p.snk=a;p.sf=t*TAU*f;p.yaw=(p.yaw||0)+sin(p.sf+.9)*a*.55};
  p.neck=sin(t*1.2)*.05;p.tng=1;
  if(clip==='idle'){sl(.42,.0);p.sf=1+sin(t*.5)*.25;p.yaw=.0;p.neckY=sin(t*.7)*.3;p.headY=-sin(t*.7-.5)*.25}
  if(clip==='walk'){sl(.42,.5);p.speed=r*7;p.neckY=-sin(p.sf+.4)*.22;p.headY=-sin(p.sf-.4)*.1}
  if(clip==='run'){sl(.5,1.1);p.speed=r*18;p.neckY=-sin(p.sf+.4)*.26;p.neck=-.15;p.head=.12;p.jaw=.15}
  if(clip==='search'){sl(.42,0);p.sf=1;p.yaw=0;const y=k(fr(t/7)*7,0,-.1,1.1,.8,2.1,.85,3.6,-.8,4.8,-.9,6,.1,7,-.1);p.neckY=y*1.1;p.headY=y*.4;p.neck=.12;p.head=-.15;p.scan=1}
  if(clip==='threat'){const a=k(t,0,0,.6,1,2.9,1,3.6,0),q=k(t,.7,0,1,1,2.6,1,3,0);sl(.42,0);p.sf=1;p.yaw=0;p.neck=.5*a;p.head=-.42*a+sin(t*40)*.012*q;p.jaw=q*1.0;p.neckY=sin(t*2.2)*.3*a;p.headY=-sin(t*2.2)*.2*a;p.tip=a;p.quake=.2*q}
  if(clip==='evade'){const m=k(t,.15,0,.55,1,1.3,1,2.2,0);sl(.42+.3*hump(t,.1,1),0);p.sf=1+t*2.7;p.yaw=.3*m;p.rz=-m*r*4;p.rx=-m*r*3;p.neck=.35*m;p.head=-.3*m;p.neckY=.4*hump(t,.1,.9)}
  if(clip==='attack'){const w=k(t,0,0,.7,1,.95,0),d=k(t,.75,0,.98,1,1.5,1,2.5,0),q=k(t,1.1,0,1.2,1,1.5,1,1.8,0);sl(.42+.15*w-.2*d,0);p.sf=1;p.yaw=0;p.rx=(-1.5*w+4*d)*r;p.neck=.55*w-.55*d;p.head=-.35*w+.45*d;p.jaw=k(t,.3,0,.75,1.2,1.0,1.2,1.08,.05);p.headY=sin(t*16)*.2*q;p.neckY=sin(t*16-.4)*.1*q;p.hit=t>1.04&&t<1.16;p.quake=k(t,1,0,1.04,.4,1.3,0)}
  return p}
};
function L6(p,R,t){R.legs.forEach((l,i)=>{p['x'+i]=sin(t*2+i)*.05*R.step;p['y'+i]=sin(t*1.7+i*2)*.04*R.step})}
// 射撃: 踏ん張り→連射の反動。弾の発生は app.js 側
const SHOTS0=[.55,.95,1.35,1.75,2.15,2.55];
function shoot(t,R){const p={...sample0('idle',t*.3+1,R)},a=k(t,0,0,.4,1,2.8,1,3.4,0),h=R.ref||1;let q=0;for(const s of SHOTS0)if(t>s)q+=Math.exp(-(t-s)*11)*min(1,(t-s)*40);
 const big=R.cls==='fly'||R.cls==='swim'||R.cls==='float'||R.cls==='hover',L=big?Math.min(3,(R.span||h)*.3):h*(R.cls==='snake'?1:.42);
 p.ry=(p.ry||0)*(1-a)-(big?0:a*.2*L)-q*.05*L;p.rx=(p.rx||0)*(1-a)-q*.2*L;p.pitch=(p.pitch||0)*(1-a)+q*.045+(R.cls==='hover'||R.cls==='fly'?0:a*-.015);p.headY=(p.headY||0)*(1-a);p.neckY=(p.neckY||0)*(1-a);p.neck=(p.neck||0)-a*(R.cls==='snake'?.05:.16);p.head=(p.head||0)+a*.14-q*.05;p.tail=(p.tail||0)+a*.08+q*.12;p.jaw=.04;p.ear=a*.5;p.arm=a*.3;p.quake=q*.35;p.cl=a*.3;return p}
const HEAT={shoot:.75,idle:.15,walk:.35,run:.85,search:.3,threat:1,evade:.8,attack:1};
function sample0(clip,t,R){
 if(clip==='shoot'){const p=shoot(t,R);p.heat=HEAT.shoot;return p}
 const k0=REF[R.cls];let p;
 if(k0){const id=k0[0],K=R.ref/k0[1],f=Math.sqrt(K),d=max(.8,min(1.35,f)),st=style(R),one=clip==='attack'||clip==='threat'||clip==='evade';
  const who=one||clip==='search'||clip==='idle'?st:id;let g=SPEC[id];
  const save=[g.walk.ph,g.run.ph];if(R.ph){g.walk.ph=R.ph;g.run.ph=R.ph}
  p=C[clip](t/(one?d:clip==='search'?1:f),who,R.legs);g.walk.ph=save[0];g.run.ph=save[1];
  const kk=who===id?K:R.ref/REF[who==='rex'?'biped':who==='wolf'?'digit':'heavy'][1];for(const n in p)if(/^[xyz]\d/.test(n)||n==='rx'||n==='ry'||n==='rz')p[n]*=kk;
  if(p.speed)p.speed*=K/f;if(R.ph&&R.ph.length&&clip!=='idle'&&(clip==='run'||clip==='walk')){const c=t/f/g[clip].T*TAU;p.ry+=(clip==='run'?.34:.18)*R.ref*.5*max(0,sin(c-(R.cls==='biped'?3.6:3.4)))}
  if(R.trunk){p.tk=sin(t*1.3)*.12+(clip==='threat'?-(p.jaw||0)*1.1:0)+(clip==='attack'?-.5*hump(t/d,1.6,2.5):0)}
 }else p=N[{multi:'crawl',hover:'fly'}[R.cls]||R.cls](clip,t,R);
 p.heat=HEAT[clip];return p}
export function mixPose(a,b,w){const o={};a={...a};for(const n of['yaw','roll','pitch']){const d=(+(a[n]||0))-(+(b[n]||0));a[n]=(+(b[n]||0))+Math.atan2(sin(d),cos(d))}
 for(const n of new Set([...Object.keys(a),...Object.keys(b)])){const x=+(a[n]||0),y=+(b[n]||0);o[n]=x+(y-x)*w}return o}


// ================= 16動作×10変化 =================
// [表示名, 変化名10]。0番は体型固有の基本動作
const V_=(s)=>s.split(' ');
export const ACTS={
 idle:['待機',V_('基本 伸び 身震い 足元を嗅ぐ 脇腹を気にする 座る 伏せる 足踏み 見回す 大あくび')],
 walk:['歩行',V_('基本 忍び足 行進 速歩 側対歩 重い足取り 足を引く 誇示歩き 千鳥足 巡回')],
 run:['走行',V_('基本 速駆け 跳ね走り 蛇行 低姿勢 噴射滑走 急旋回 駈歩 頭突き突進 全力')],
 back:['後退',V_('基本 忍び足 行進 小走り 側対歩 重い後退 よろけ退き 誇示しつつ 千鳥足 警戒しつつ')],
 turn:['旋回',V_('左90度 右90度 左180度 右180度 一回転 跳んで反転 左右振り 噴射旋回 低姿勢で回頭 小刻み')],
 jump:['跳躍',V_('垂直 前方 後方 左 右 ひねり 宙返り 二段 滞空噴射 横回転')],
 search:['索敵',V_('基本 足跡追跡 高所走査 聞き耳 全周走査 小刻み走査 後方確認 忍び寄り 上空警戒 急停止')],
 threat:['威嚇',V_('基本 天を仰ぐ咆哮 低いうなり 立ち上がり 地団駄 尾打ち 横歩き牽制 首振り 突進の構え 排熱誇示')],
 evade:['回避',V_('横跳び 後方跳び 逆横跳び 横転 伏せ かわし三連 身を翻す 真上へ跳ぶ 噴射離脱 伏せて後退')],
 attack:['攻撃',V_('基本 二段噛み 尾の薙ぎ払い 長距離突進 踏みつけ 回転撃 跳躍落下 陽動から一撃 左右連撃 噛んで振り回す')],
 shoot:['射撃',V_('連射 歩き撃ち 横移動撃ち 左右掃射 対空 伏射 跳躍射撃 後退射撃 全周射撃 狙撃')],
 hit:['被弾',V_('正面 左から 右から 後ろから 上から 足元 連続 大きく仰け反る 弾き飛ばし 感電')],
 down:['撃破',V_('前のめり 左へ倒れる 右へ倒れる 膝から崩れる 尻もち きりもみ 痙攣の末 静かに停止 爆発 最後の一声')],
 sleep:['休眠',V_('伏せて停止 座って停止 立ったまま 左へ傾く 右へ傾く 深く沈む 浅い休眠 首を垂れる 丸くなる 点検待ち')],
 boot:['起動',V_('標準 急速 頭から 足から 身震い 咆哮 伸び 自己診断 噴射点火 故障気味')],
 feed:['捕食',V_('ついばむ かぶりつく 引きちぎる 押さえて噛む 警戒しつつ がつがつ 掘り返す 持ち上げて振る すくい上げ 飲み下す')]};
const AIR=R=>R.cls==='fly'||R.cls==='hover'||R.cls==='swim'||R.cls==='float';
const LEN={turn:3.6,jump:2.8,hit:1.9,down:5,sleep:9,boot:4.2,feed:6,threat:3.8,evade:2.5,attack:3.2,shoot:3.4};
const LOOP={idle:7,walk:0,run:0,back:0,search:7,feed:6};
export function clipLen(c,R,v=0){if(c==='idle'||c==='walk'||c==='run'||c==='search'||c==='back'||c==='feed')return 0;if(!v&&(c==='threat'||c==='evade'||c==='attack'||c==='shoot'))return len0(c,R);return LEN[c]*(AIR(R)?1:max(.85,min(1.3,Math.sqrt((R.ref||2)/2.4))))}
export const shotTimes=v=>v===9?[1.7]:v===5?[.6,.85,1.1,1.35,1.6,1.85,2.1,2.35,2.6]:v===6?[.95,1.1,1.25,1.4]:SHOTS0;
const PH={trot:[0,.5,.5,0],pace:[0,.5,0,.5],bound:[0,.03,.5,.53],pronk:[0,.02,.05,.07],canter:[0,.34,.34,.68]};
const mul=o=>({...M0,...o});
const WALK=[{},{T:1.75,S:.9,H:.75,D:.08},{T:.88,S:.8,H:2.1},{T:.66,S:1.05,H:1.15,D:-.12,ph:'trot'},{T:.95,S:1.05,ph:'pace'},{T:1.6,S:1.12,H:.8,D:.05},{T:1.2,S:.75},{T:1.3,S:1,H:1.8},{T:1.25,S:.9},{T:1.1}];
const RUN=[{},{T:1.1,S:.8,D:.08,ph:'trot'},{T:1.15,S:.95,H:1.7,D:-.04,ph:'pronk'},{T:.95},{T:.86,S:1.1,H:.7},{},{T:.95,S:1.05},{T:1.2,S:.95,H:1.1,D:.06,ph:'canter'},{T:.84,S:1.1},{T:.78,S:1.18,H:1.12,D:-.05,ph:'bound'}];
function env(R){const air=AIR(R),sn=R.cls==='snake',sp=R.cls==='crawl'||R.cls==='multi',h=R.ref||2;
 return{air,sn,sp,bi:R.cls==='biped',n:R.legs.length,U:R.cls==='fly'||R.cls==='hover'?R.span*.32||1.2:R.cls==='swim'?h*.2:R.cls==='float'?1.1:sn?h*1.8:sp?min(R.step,h*1.5):h*(R.cls==='biped'?.42:.47),H:sn?0:R.low?h*.06:sp?h*.55:h}}
const move=(t,R)=>{const c=clipLen; };
function comp(R,t,base){ // 合成器: 基本姿勢へ所作を重ねる
 const E=env(R),{U,H,air,sn,sp,bi,n}=E,p={...base};const a=(k,v)=>{p[k]=(p[k]||0)+v};
 const F=n>=4?(sp&&n===4?[2,3]:n===4?[2,3]:[0,1]):[],B=n===4?[0,1]:n===2?[0,1]:n>4?[n-2,n-1]:[];
 const rest=R.legs.map(l=>{const b=l.sp?l.tip:R.bones[l.b[3]][1];return[b[0],-b[1]]}),r0=R.bones.root[1][0];
 const by=p.yaw||0,o={my:0,p,E,F,B,a,
  env:(a0,b,c,d)=>k(t,a0,0,b,1,c,1,d,0),
  move(m){ // {a,b,x,z,yaw,h,s} h>0=跳ぶ, s=歩数
   let w=k(t,m.a,0,m.b,1);const LP=i=>n===2?(i%2)*.5:n===4?[0,.5,.5,0][i]:((i%2)+(i>>1))%2*.5,NS=sp?max((m.s||1)*2,Math.ceil(abs(m.yaw||0)/.42)):m.s||1;
   if(!m.h&&n>=4&&NS>=2&&!air&&!sn){w=0;const d=m.b-m.a;for(let i=0;i<n;i++)for(let j=0;j<NS;j++){const u0=m.a+d*(j+LP(i)*.9)/(NS+.5);w+=k(t,u0,0,u0+d*.62/(NS+.5),1)/NS/n}} // 胴体は脚の平均の進みに合わせる
   const dx=(m.x||0)*U,dz=(m.z||0)*U,yw=m.yaw||0;a('rx',dx*w);a('rz',dz*w);a('yaw',yw*w);o.my+=yw*w;if(m.h)a('ry',m.h*U*hump(t,m.a,m.b));if(air||sn||!n)return;
   R.legs.forEach((l,i)=>{const N=NS,d=(m.b-m.a),ph=LP(i);let q=0,y=0,g=0;
    if(m.h){const u0=m.a+d*(.04+ph*.08),u1=m.b-d*(.08-ph*.08);q=k(t,u0,0,u1,1);y=m.h*U*.92*hump(t,u0,u1)+.1*U*hump(t,u0,u1)}
    else for(let j=0;j<N;j++){const u0=m.a+d*(j+ph*.9)/(N+.5),u1=u0+d*.62/(N+.5);q+=k(t,u0,0,u1,1)/N;y+=.32*U*hump(t,u0,u1);g+=hump(t,u0,u1)}
    a('q'+i,yw*q);a('x'+i,dx*q);a('z'+i,dz*q);a('y'+i,y);if(!l.sp)a('f'+i,-.5*(m.h?hump(t,m.a,m.b):g))})},
  crouch(e){a('ry',-(air?.5*U:H*.24)*e)},
  spread(e){R.legs.forEach((l,i)=>{const q=rest[i][1]<0?-1:1;a('z'+i,q*.18*U*e);if(!sp)a('x'+i,(F.includes(i)?.3:n===4?-.05:.1)*U*e)})},
  rear(e,w=0){if(air||sn){a('pitch',.55*e);a('neck',(sn?.45:-.3)*e);return}if(bi){a('pitch',.3*e);a('neck',.1*e);a('head',-.1*e);a('arm',.8*e);a('ry',.04*H*e);return}
   a('pitch',(sp?.32:.62)*e);a('ry',(sp?.45:.52)*U*e);a('neck',-.3*e);a('head',-.12*e);F.forEach((i,j)=>{a('y'+i,(sp?1.0:1.7)*U*e+sin(t*7+j*2.4)*.16*U*w*e);a('x'+i,(.2+sin(t*7+j*2.4+1)*.2*w)*U*e);a('f'+i,-.7*e)});a('hips',-.12*e);a('ca',.7*e);a('cl',.6*e)},
  bow(e){if(air||sn){a('pitch',-.3*e);return}a('pitch',-(bi?.3:.24)*e);a('ry',-(bi?.14:.13)*H*e);a('neck',(bi?-.1:.28)*e);a('head',.12*e);if(!bi)F.forEach(i=>a('x'+i,.45*U*e));a('tail',.2*e)},
  sit(e){if(air||sn)return;a('pitch',(bi?.12:.3)*e);a('ry',-(bi?.36:.22)*H*e);a('hips',.12*e);a('neck',-(bi?.05:.28)*e);a('head',.06*e);if(!bi&&!sp)B.forEach(i=>a('x'+i,.32*U*e))},
  lie(e){if(air){a('ry',-min(R.mid*.62,R.mid-.7*U)*e);return}if(sn){a('neck',-.75*e);a('head',.5*e);return}a('ry',-(sp?.95:bi?.46:.44)*H*(sp?1:1)*e);o.spread(e*1.1)},
  look(y,z=0){a('neckY',y*.45);a('headY',y*.55);a('neck',z*.5);a('head',z*.5)},
  roar(e,hz=42){a('jaw',e*.95);a('head',sin(t*hz)*.014*e);p.quake=(p.quake||0)+e*.45;a('md',e*.8);a('cl',e*.6);p.glowX=max(p.glowX||0,e)},
  shake(e,f=34){a('roll',sin(t*f)*.055*e);a('headR',sin(t*f-.8)*.12*e);a('tailY',sin(t*f-1.6)*.2*e);a('neckY',sin(t*f-.5)*.06*e);a('w',sin(t*f)*.1*e)},
  lash(e,f=5){a('tailY',sin(t*f)*.55*e);a('hipsY',sin(t*f+.6)*.12*e);a('sting',sin(t*f)*.4*e)},
  paw(i,e,h=.7,x=.35){if(air||i>=n)return;a('y'+i,h*U*e);a('x'+i,x*U*e);a('f'+i,-.7*e)},
  stomp(i,t0,d=.5){const u=(t-t0)/d;if(u<0||u>1.5)return;const e=k(u,0,0,.5,1,.75,1,1,0);o.paw(i,e,.95,.15);a('ry',(air?0:.05*H)*e-.06*H*hump(u,.95,1.4));a('pitch',F.includes(i)?.07*e:0);if(u>1&&u<1.35)p.quake=(p.quake||0)+1.1},
  strike(t0,q=1,side=0){const w=k(t,t0-.45,0,t0-.15,1,t0,0),s_=k(t,t0-.12,0,t0,1,t0+.12,1,t0+.4,0);a('neck',(.38*w-.26*s_)*q);a('head',(.05*w+.16*s_)*q);a('pitch',(.08*w-.12*s_)*q);a('rx',(-.12*w+.3*s_)*U*q);a('jaw',k(t,t0-.4,0,t0-.14,1,t0-.03,1,t0+.04,0)*.95);a('neckY',side*(-.35*w+.4*s_));a('headY',side*.2*s_);a('headR',side*.2*s_);a('ca',.7*w);a('cl',k(t,t0-.4,0,t0-.14,.9,t0-.02,.9,t0+.04,0));a('co',.5*w-.3*s_);a('sting',-.5*w+1.0*s_);a('w',air?.5*w:0);a('leg',.9*s_);if(t>t0+.0&&t<t0+.1)p.hit=1},
  swipe(i,t0,sd){const e=hump(t,t0-.35,t0+.3);if(air||sn||bi||i>=n){a('arm',1.1*k(t,t0-.3,0,t0-.08,1,t0+.08,-.6,t0+.35,0));a('roll',sd*.12*e);a('w',.4*e);a('leg',1.0*e);a('neckY',sd*.3*e)}else{o.paw(i,e,1.5,.5+.5*k(t,t0-.12,0,t0+.06,1));a('z'+i,-sd*.45*U*k(t,t0-.2,0,t0+.08,1,t0+.3,0));a('roll',sd*.09*e);a('chestY',-sd*.22*k(t,t0-.3,-.6,t0+.05,1,t0+.35,0));a('pitch',.08*e)}a('ca',.6*e);a('cl',.7*e);if(t>t0&&t<t0+.09)p.hit=1}};
 o.done=()=>{const ex=(p.yaw||0)-by-o.my,xq=ex*sm((abs(ex)-.12)/.25);if(!air&&!sn)R.legs.forEach((l,i)=>{if(abs(xq)>1e-3)a('q'+i,xq);const A=p['q'+i]||0;if(!A)return;const rx=rest[i][0]-r0,rz=rest[i][1];a('x'+i,rx*cos(A)+rz*sin(A)-rx);a('z'+i,-rx*sin(A)+rz*cos(A)-rz)});return p};
 return o}
const still=(R,t,q=.35)=>{const b=sample0('idle',t,R);if(AIR(R)||R.cls==='snake'){b.headY=(b.headY||0)*q;b.neckY=(b.neckY||0)*q;return b}for(const n in b)if(n!=='tw'&&n!=='ts')b[n]*=q;return b};
// ---- 変化の定義 ----
const VAR={
 idle:[null,(o,t)=>{const e=o.env(.8,1.8,2.9,3.7),f=o.env(3.9,4.6,5.4,6.2);o.bow(e*1.3);o.a('jaw',e*.5);o.a('tail',.25*e);o.rear(f*.22);o.a('w',.5*e)},
  (o,t)=>{const e=o.env(1.2,1.5,2.4,2.8)+o.env(4.6,4.8,5.3,5.6)*.7;o.shake(e*1.2);o.crouch(.2*e);o.p.purge=e},
  (o,t)=>{const e=o.env(.5,1.4,5.4,6.4);o.bow(e);o.a('neck',-.55*e);o.a('head',-.1*e+sin(t*9)*.03*e);o.look(sin(t*1.7)*.5*e);o.a('jaw',.06*e)},
  (o,t)=>{const e=o.env(.6,1.5,3,3.6),f=o.env(3.7,4.5,5.8,6.5);o.look(1.5*e-1.5*f,-.15*(e+f));o.a('chestY',.16*(e-f));o.a('yaw',.07*(e-f));o.a('head',sin(t*13)*.05*(e+f));o.a('tailY',.3*(f-e))},
  (o,t)=>{const e=o.env(.3,1.3,5.8,6.8);o.sit(e);o.look(sin(t*.9)*.5*e);o.a('tailY',sin(t*1.6)*.25*e);if(o.E.air)o.a('pitch',.2*e)},
  (o,t)=>{const e=o.env(.3,1.5,5.6,6.8);o.lie(e*.95);o.look(sin(t*.7)*.4*e,-.12*e);o.a('tailY',sin(t*1.1)*.18*e)},
  (o,t)=>{for(let j=0;j<7;j++)o.stomp(j%max(1,o.E.n),.4+j*.88,.7);o.a('rz',sin(t*1.8)*.08*o.E.U);o.a('roll',sin(t*1.8)*.025)},
  (o,t)=>{const y=k(t,0,0,.5,-1.1,1.6,-1.1,2,.2,2.6,.2,3.1,1.2,4.4,1.2,4.9,-.3,5.8,-.3,6.5,0);o.look(y,.12*sin(t));o.a('chestY',y*.1);o.a('headR',y*.12)},
  (o,t)=>{const e=o.env(1,2.1,3.6,4.4);o.a('neck',.25*e);o.a('head',.22*e);o.a('jaw',1.15*e);o.a('pitch',.06*e);o.a('ear',.6*e);o.shake(o.env(4.4,4.6,5.1,5.5)*.8)}],
 walk:[null,(o,t)=>{o.a('ry',-.14*o.E.H);o.a('neck',-.35);o.a('head',.26);o.a('tail',-.1);o.look(sin(t*.9)*.3)},
  (o,t)=>{o.a('neck',.14);o.a('tail',.16);o.p.headY=0},(o,t)=>{o.a('neck',.05);o.a('tail',.1);o.a('ear',.2)},
  (o,t,c)=>{o.a('roll',sin(c)*.075);o.a('rz',-sin(c)*.07*o.E.U)},
  (o,t,c)=>{o.a('ry',-.05*o.E.H-abs(sin(c))*.05*o.E.H);o.a('neck',-.2);o.a('head',.05);if(abs(sin(c))<.16)o.p.quake=.7},
  (o,t,c)=>{const d=max(0,sin(c));o.a('ry',-.09*o.E.H*d);o.a('roll',-.06*d);o.a('pitch',-.03*d);if(o.E.n){o.p.y0=(o.p.y0||0)*.25;o.p.x0=(o.p.x0||0)*.6}o.a('neck',-.12);o.a('jaw',.08)},
  (o,t,c)=>{o.a('neck',.25);o.a('head',-.1);o.a('tail',.32);o.a('hipsY',sin(c)*.16);o.a('chestY',-sin(c)*.12);o.a('yaw',sin(c)*.05);o.a('ear',-.1)},
  (o,t)=>{o.a('rz',sin(t*1.5)*.3*o.E.U);o.a('roll',sin(t*1.9+1)*.1);o.a('yaw',sin(t*1.3)*.16);o.a('ry',-.05*o.E.H*(1+sin(t*2.3)));o.look(sin(t*1.7)*.5,sin(t*2.1)*.15)},
  (o,t)=>{const y=sin(t*.8);o.look(y*1.0);o.a('yaw',sin(t*.4)*.18);o.a('roll',-sin(t*.4)*.03);o.p.scan=.8}],
 run:[null,(o,t)=>{o.a('neck',.1);o.a('tail',.12)},(o,t)=>{o.a('ry',.1*o.E.H);o.a('neck',.16);o.a('ear',-.4)},
  (o,t)=>{const q=sin(t*2.1);o.a('rz',q*.85*o.E.U);o.a('yaw',-cos(t*2.1)*.26);o.a('roll',-cos(t*2.1)*.14);o.a('tailY',cos(t*2.1-.6)*.3)},
  (o,t)=>{o.a('ry',-.15*o.E.H);o.a('neck',-.22);o.a('head',.16);o.a('tail',-.05);o.p.heat=1},
  (o,t)=>{ // 噴射滑走: 接地せず滑る
   const p=o.p,U=o.E.U;for(let i=0;i<o.E.n;i++){p['x'+i]=(o.F.includes(i)?.45:-.55)*U+sin(t*9+i)*.03*U;p['y'+i]=(o.F.includes(i)?.55:.4)*U+sin(t*3)*.08*U;p['f'+i]=-.9}
   p.ry=(o.E.air?0:.24*U)+sin(t*3)*.08*U;p.pitch=-.07+sin(t*2.2)*.03;p.roll=sin(t*1.7)*.13;p.rz=-sin(t*1.7)*.4*U;p.chest=p.hips=p.chestY=p.hipsY=0;p.speed=(p.speed||3)*2.1;p.heat=1.25;p.boost=1;p.tail=.1;p.w=.05;p.ws=.4},
  (o,t)=>{const q=sm((sin(t*.9)+.35)*1.4)-sm((-sin(t*.9)+.35)*1.4);o.a('roll',-q*.24);o.a('yaw',q*.38);o.a('rz',-q*.45*o.E.U);o.a('chestY',q*.16);o.a('neckY',q*.25);o.a('tailY',-q*.35);if(abs(q)>.8)o.p.dust=1},
  (o,t)=>{o.a('neck',.08)},(o,t)=>{o.a('neck',-.42);o.a('head',-.12);o.a('pitch',-.05);o.a('jaw',.1);o.a('md',.8);o.a('ca',-.1);o.p.heat=1.1;o.p.quake=.25},
  (o,t)=>{o.a('pitch',-.03);o.a('neck',-.08);o.a('tail',.08);o.p.heat=1.3;o.p.boost=.8}],
 turn:[[1,0],[-1,0],[2,0],[-2,0],[4,0],[2,1],[0,2],[4,3],[-2,4],[1,5]].map(([q,m])=>(o,t)=>{const A=q*PI/2,s=q>=0?1:-1;
   if(m===0){const n=max(1,abs(q));if(abs(q)===4)o.move({a:.3,b:3.3,yaw:A,s:6});else{o.move({a:.3,b:.6+n*.55,yaw:A,s:n+1});o.move({a:1.9+n*.2,b:3.3,yaw:-A,s:n+1})}const w=hump(t,.2,1.4)-(abs(q)===4?0:hump(t,1.9,3.2));o.look(s*.6*w);o.a('tailY',-s*.4*w);o.a('chestY',s*.12*w)}
   if(m===1){o.crouch(o.env(0,.3,.35,.5));o.move({a:.4,b:.95,yaw:A,h:.7});o.crouch(o.env(.9,1,1.1,1.4)*.7);o.move({a:2.1,b:2.65,yaw:A,h:.7});o.a('tailY',-.5*hump(t,.4,1.1)-.5*hump(t,2.1,2.8))}
   if(m===2){o.move({a:.2,b:.8,yaw:.9,s:1});o.move({a:1.0,b:2.0,yaw:-1.8,s:2});o.move({a:2.3,b:3.1,yaw:.9,s:1});o.look(sin(t*2.6)*.5)}
   if(m===3){o.move({a:.5,b:2.6,yaw:A,h:.55});o.a('roll',-.2*hump(t,.4,2.7));o.p.heat=1.2;o.p.boost=hump(t,.3,2.7)}
   if(m===4){const e=o.env(.1,.5,3,3.5);o.crouch(e);o.move({a:.5,b:1.7,yaw:A,s:3});o.move({a:2,b:3.2,yaw:-A,s:3});o.a('neck',-.2*e);o.a('head',.2*e)}
   if(m===5){for(let j=0;j<4;j++)o.move({a:.2+j*.35,b:.48+j*.35,yaw:A/4,s:1});for(let j=0;j<4;j++)o.move({a:1.9+j*.35,b:2.18+j*.35,yaw:-A/4,s:1})}}),
 jump:[[0,0,1.7],[1.8,0,1.1],[-1.5,0,.9],[0,-1.5,1],[0,1.5,1],[0,0,1.6,1],[0,0,2.5,2],[0,0,.9,3],[0,0,1.9,4],[0,0,2.1,5]].map(([x,z,h,m])=>(o,t)=>{const e=o.env(.1,.5,.55,.72);o.crouch(e*1.25);o.a('tail',-.2*e);o.a('neck',-.15*e);
   if(m===3){o.move({a:.6,b:1.05,x:.5,h:.6});o.move({a:1.15,b:1.8,x:-.5,h:1.7});o.crouch(o.env(1.78,1.9,1.95,2.3))}
   else if(m===4){const q=k(t,.55,0,1,1,2.1,1,2.45,0);o.a('ry',h*o.E.U*q+(q>.95?sin(t*7)*.05*o.E.U:0));for(let i=0;i<o.E.n;i++){o.a('y'+i,h*o.E.U*q);o.a('x'+i,(o.F.includes(i)?.15:-.25)*o.E.U*q);o.a('f'+i,-.7*q)}o.p.heat=1.3;o.p.boost=q;o.a('w',.4*q)}
   else{const b=.62+.5*Math.sqrt(h);o.move({a:.6,b,x,z,h});o.crouch(o.env(b-.03,b+.1,b+.15,b+.55));if(x||z)o.move({a:b+.45,b:b+1.05,x:-x,z:-z,s:2});const w=k(t,.64,0,b-.06,1),lg=(ang,ax)=>{};
     if(m===1)o.a('yaw',w*TAU);if(m===2||m===5){o.p[m===2?'pitch':'roll']=(o.p[m===2?'pitch':'roll']||0)+(t<b?w*TAU*(m===2?1:-1):0);o.p.tuck=hump(t,.62,b)}if(t>b-.02&&t<b+.12){o.p.quake=1.2}}
   o.a('arm',.5*hump(t,.5,1.8));o.a('ear',.5*hump(t,.5,1.6))}),
 search:[null,(o,t)=>{const e=1;o.bow(.7);o.a('neck',-.5);o.look(sin(t*1.8)*.6);o.a('head',sin(t*8)*.03);o.p.scan=1},
  (o,t)=>{o.rear(o.E.bi||o.E.air?.35:.1);o.a('neck',.28);o.look(k(t,0,-1.3,3.2,1.3,3.5,1.3,6.7,-1.3));o.a('head',-.12);o.p.scan=1},
  (o,t)=>{const y=k(t,0,0,.25,.7,1.7,.7,1.9,-.5,3.3,-.5,3.5,.2,4.6,.2,4.8,1,6.4,1,6.8,0);o.look(y);o.a('headR',k(t,.2,0,.4,.35,1.7,.35,1.9,-.35,3.3,-.35,3.5,0,4.8,.3,6.4,.3,6.8,0));o.a('ear',-.3+.3*sin(t*11));o.paw(o.F[0]??9,o.env(.3,.5,3.2,3.5),.5,.1)},
  (o,t)=>{o.move({a:.2,b:6.8,yaw:TAU,s:9});o.look(sin(t*2)*.35);o.p.scan=1},
  (o,t)=>{const q=Math.floor(t/.55),u=fr(t/.55),y=[0,.5,-.3,.9,.2,-.8,-.4,.7,-.9,.4,1,-.2,.1][q%13],y0=[0,.5,-.3,.9,.2,-.8,-.4,.7,-.9,.4,1,-.2,.1][(q+12)%13];o.look(y0+(y-y0)*sm(u*4),((q*7)%5-2)*.05);o.p.scan=1},
  (o,t)=>{const e=o.env(.5,1.1,2.7,3.2),f=o.env(3.6,4.2,5.9,6.5);o.look(2.0*(e-f),-.05);o.a('chestY',.24*(e-f));o.a('yaw',.2*(e-f));o.a('tailY',.4*(f-e));o.p.scan=e+f},
  (o,t)=>{o.a('ry',-.15*o.E.H);o.a('neck',-.4);o.a('head',.3);o.look(sin(t*.9)*.3);o.p.scan=.8},
  (o,t)=>{const y=k(t,0,-.8,2.2,.8,2.6,.8,4.4,-.4,4.9,-.4,6.7,-.8);o.look(y);o.a('neck',.42);o.a('head',.38);o.a('pitch',.1);o.p.scan=1},
  (o,t)=>{const q=[.3,2.4,4.6];q.forEach((s,j)=>{const e=hump(t,s,s+.3);o.a('pitch',.05*e);o.a('rx',.15*o.E.U*e)});const y=k(t,.4,0,.6,1.0,2.3,1,2.5,-1,4.5,-1,4.7,.1,6.6,0);o.look(y,.1);o.p.scan=1;o.a('tail',.15)}],
 threat:[null,(o,t)=>{const e=o.env(.4,.9,2.8,3.4),w=hump(t,0,.6);o.crouch(w*.7);o.a('neck',(.55)*e);o.a('head',.4*e);o.a('pitch',.1*e);o.roar(e);o.a('tail',.2*e);o.a('w',.6*e);o.a('arm',.6*e)},
  (o,t)=>{const e=o.env(.1,.7,3,3.7);o.crouch(e*.9);o.a('neck',-.4*e);o.a('head',.32*e);o.a('jaw',.22*e+sin(t*50)*.02*e);o.a('rz',sin(t*1.9)*.2*o.E.U*e);o.a('roll',sin(t*1.9)*.04*e);o.lash(e*.5,3);o.a('ear',.9*e);o.p.quake=.12*e},
  (o,t)=>{const e=o.env(.2,.9,2.6,3.1);o.crouch(hump(t,0,.4));o.rear(e,1);o.roar(o.env(.9,1.1,2.4,2.7)*.9);if(t>3.02&&t<3.2)o.p.quake=1.6},
  (o,t)=>{const L=o.F.length?o.F:o.B;for(let j=0;j<5;j++)o.stomp(L.length?L[j%2]:0,.15+j*.62,.5);o.a('neck',-.1);o.roar(o.env(2.9,3.05,3.4,3.7)*.7)},
  (o,t)=>{const e=o.env(.1,.5,3.1,3.7);o.lash(e*1.5,6.5);o.crouch(.35*e);o.look(-sin(t*6.5)*.25*e);o.a('jaw',.35*e);if(fr(t*2.07)<.1)o.p.quake=.5*e},
  (o,t)=>{o.move({a:.1,b:1.2,z:-1.1,s:2});o.move({a:1.3,b:3.3,z:1.1,s:3});const e=o.env(0,.4,3.2,3.7);o.look((t<1.25?.6:-.5)*e);o.a('neck',-.18*e);o.a('jaw',(.25+.5*o.env(1.1,1.25,1.7,1.9))*e);o.a('tail',.2*e)},
  (o,t)=>{const e=o.env(.1,.4,3.2,3.7);o.a('neck',(.2+.3*sin(t*6))*e);o.a('head',.2*sin(t*6-.7)*e);o.a('headR',.25*sin(t*3)*e);o.look(sin(t*3)*.4*e);o.a('jaw',max(0,sin(t*6))*.5*e);o.a('ca',.6*sin(t*6)*e)},
  (o,t)=>{const L=o.F.length?o.F:o.B;if(L.length)for(let j=0;j<3;j++){const s=.1+j*.4,e=hump(t,s,s+.38);o.a('x'+L[0],-.55*o.E.U*k(t,s,-.3,s+.3,1,s+.38,0)*e);o.a('y'+L[0],.16*o.E.U*e)}o.move({a:1.35,b:1.95,x:1.6,s:1});o.move({a:2.5,b:3.5,x:-1.6,s:2});const e=o.env(0,.4,2,2.6);o.a('neck',-.35*e);o.a('head',-.1*e);o.roar(o.env(1.8,1.95,2.4,2.7)*.9)},
  (o,t)=>{const e=o.env(.3,.7,3.0,3.6);o.shake(e*.6,46);o.sit(.25*e);o.a('neck',.2*e);o.p.purge=e*1.6;o.p.heat=1.3;o.a('w',.5*e);o.a('jaw',.5*e)}],
 evade:[null,(o,t)=>{o.crouch(o.env(0,.2,.25,.36));o.move({a:.3,b:.78,x:-1.9,h:.6});o.crouch(o.env(.76,.88,1.2,1.5)*.9);o.move({a:1.5,b:2.3,x:1.9,s:2});o.a('neck',.2*hump(t,.2,1.2))},
  (o,t)=>{o.crouch(o.env(0,.2,.25,.36));o.move({a:.3,b:.75,z:1.7,h:.5,yaw:-.3});o.crouch(o.env(.73,.85,1.1,1.4));o.move({a:1.4,b:2.25,z:-1.7,yaw:.3,s:2});o.a('roll',.22*hump(t,.25,.85))},
  (o,t)=>{o.crouch(o.env(0,.2,.25,.36));o.move({a:.3,b:1.05,z:-1.8,h:1.2});const w=k(t,.34,0,1.0,1);o.a('roll',t<1.02?-w*TAU:0);o.p.tuck=hump(t,.32,1.04);o.crouch(o.env(1.0,1.12,1.3,1.6));o.move({a:1.55,b:2.35,z:1.8,s:2});o.p.boost=hump(t,.3,1)},
  (o,t)=>{const e=k(t,.05,0,.25,1,1.5,1,2.1,0);o.lie(e*.95);o.a('neck',(o.E.sn?0:-.35)*e);o.a('head',.3*e);o.a('tail',-.1*e);o.a('ear',e)},
  (o,t)=>{o.move({a:.12,b:.45,z:-.9,h:.35});o.move({a:.55,b:.9,z:1.7,h:.4});o.move({a:1.0,b:1.35,z:-1.5,h:.4});o.move({a:1.6,b:2.2,z:.7,s:1});o.a('roll',-.16*hump(t,.1,.5)+.18*hump(t,.55,.95)-.16*hump(t,1,1.4));o.crouch(.35*o.env(0,.1,1.4,1.8))},
  (o,t)=>{o.crouch(o.env(0,.15,.2,.35)*.8);o.move({a:.25,b:.95,x:-1.1,z:-1.1,yaw:TAU,h:.55});o.crouch(o.env(.93,1.05,1.25,1.5));o.move({a:1.45,b:2.25,x:1.1,z:1.1,s:2});o.a('tailY',.6*hump(t,.2,1.1))},
  (o,t)=>{o.crouch(o.env(0,.2,.24,.36)*1.2);o.move({a:.3,b:1.35,h:2.4});o.crouch(o.env(1.33,1.45,1.6,2));o.p.boost=hump(t,.3,1.1);o.p.tuck=.4*hump(t,.4,1.2)},
  (o,t)=>{o.move({a:.2,b:.85,x:-1.6,z:-1.4,h:.25});const e=o.env(.1,.25,.8,1.1);o.a('pitch',.12*e);o.a('roll',-.2*e);o.p.boost=e;o.p.heat=1.3;o.move({a:1.4,b:2.3,x:1.6,z:1.4,s:2})},
  (o,t)=>{const e=o.env(.05,.3,1.5,2.2);o.crouch(e*1.25);o.a('neck',-.3*e);o.a('head',.32*e);o.move({a:.3,b:1.3,x:-1.3,s:3});o.move({a:1.5,b:2.3,x:1.3,s:2});o.a('jaw',.2*e)}],
 attack:[null,(o,t)=>{o.move({a:.2,b:.75,x:.9,s:1});o.strike(.85,1,.6);o.move({a:1.05,b:1.5,x:.8,s:1});o.strike(1.6,1.25,-.6);o.move({a:2.1,b:3,x:-1.7,s:2})},
  (o,t)=>{o.crouch(.5*o.env(.1,.5,1.3,1.8));o.a('tailY',k(t,.1,0,.6,-.8,1.05,1.3,1.4,.7,2,0));o.move({a:.55,b:1.1,yaw:2.7,h:.12});o.move({a:1.9,b:2.9,yaw:TAU-2.7,s:3});o.a('sting',.9*hump(t,.7,1.4));o.a('tail',.15);if(t>.9&&t<1.06){o.p.hitT=1;o.p.quake=1}},
  (o,t)=>{o.crouch(o.env(0,.35,.4,.55));o.move({a:.5,b:1.3,x:4.2,s:2});const e=o.env(.4,.6,1.35,1.7);o.a('neck',-.35*e);o.a('head',-.15*e+.5*hump(t,1.25,1.8));o.a('pitch',-.05*e);o.p.heat=1.3;o.p.boost=e;o.a('ca',.4*e);if(t>1.28&&t<1.42){o.p.hit=1;o.p.quake=1.4}o.move({a:1.9,b:3.1,x:-4.2,s:4})},
  (o,t)=>{const e=k(t,.1,0,.75,1,1.0,1,1.18,0);if(o.E.bi)o.stomp(0,.55,.75);else o.rear(e);o.a('jaw',.5*e);o.crouch(o.env(1.16,1.26,1.35,1.8)*.8);o.a('neck',-.25*hump(t,1.1,1.6));if(o.E.air)o.a('ry',-.9*o.E.U*k(t,.95,0,1.2,1,1.5,1,2.3,0));if(t>1.16&&t<1.32){o.p.hitT=1;o.p.quake=1.8}},
  (o,t)=>{o.crouch(o.env(0,.4,.45,.6)*.8);o.a('yaw',-.4*o.env(0,.4,.45,.6));o.move({a:.55,b:1.45,yaw:-2*TAU/2,x:1.3,h:.5});o.a('ca',.7*hump(t,.4,1.6));o.a('co',.9*hump(t,.4,1.6));o.a('arm',.9*hump(t,.4,1.6));o.a('tailY',-.5*hump(t,.5,1.6));o.p.boost=hump(t,.4,1.5);if(t>.95&&t<1.1)o.p.hitT=1;o.crouch(o.env(1.4,1.5,1.7,2)*.7);o.move({a:1.95,b:2.9,x:-1.3,s:2})},
  (o,t)=>{o.crouch(o.env(0,.4,.45,.6)*1.2);o.move({a:.55,b:1.35,x:2.6,h:2.3});o.a('pitch',.3*hump(t,.55,.95)-.32*hump(t,.95,1.4));o.a('jaw',.8*hump(t,.8,1.4));o.a('leg',1.2*hump(t,.8,1.6));o.crouch(o.env(1.33,1.42,1.6,1.95)*1.1);o.p.boost=hump(t,.5,1);if(t>1.33&&t<1.48){o.p.hitT=1;o.p.quake=2}o.move({a:2.05,b:3.05,x:-2.6,s:3})},
  (o,t)=>{o.move({a:.15,b:.5,z:-1.1,h:.35});o.look(-.5*hump(t,.1,.8));o.move({a:.65,b:1.05,z:1.4,x:1.4,h:.45});o.strike(1.25,1.3,.7);o.move({a:1.8,b:2.8,z:-.3,x:-1.4,s:2})},
  (o,t)=>{o.move({a:.1,b:.55,x:.9,s:1});const[f,g]=o.F.length?o.F:[99,99];o.swipe(f,.8,-1);o.swipe(g,1.25,1);o.swipe(f,1.7,-1);o.a('jaw',.35*o.env(.4,.6,1.8,2.1));o.move({a:2.1,b:2.9,x:-.9,s:2})},
  (o,t)=>{o.move({a:.25,b:.8,x:1.4,s:1});o.strike(.9,1.1);const e=o.env(.95,1.05,2.2,2.4),q=sin(t*11);o.a('neckY',q*.4*e);o.a('headY',q*.3*e);o.a('headR',q*.4*e);o.a('chestY',q*.12*e);o.a('yaw',q*.08*e);o.a('neck',(-.2+.3*sin(t*5.5))*e);o.a('tailY',-q*.35*e);o.crouch(.3*e);if(fr(t*1.75)<.08&&e>.5)o.p.hit=1;o.move({a:2.35,b:3.1,x:-1.4,s:2})}],
 shoot:[null,(o,t)=>{},(o,t)=>{o.move({a:.3,b:1.4,z:-1.3,s:3});o.move({a:1.5,b:3.1,z:1.3,s:3})},
  (o,t)=>{const y=k(t,.3,0,.6,.55,2.6,-.55,3.2,0);o.a('yaw',y);o.look(-y*.3);o.spread(o.env(.1,.4,3,3.4)*.6);R_yawFeet(o,y*.0)},
  (o,t)=>{const e=o.env(.2,.6,2.7,3.3);if(o.E.bi||o.E.air||o.E.sn)o.a('pitch',.45*e);else{o.a('pitch',.3*e);o.a('ry',-.06*o.E.H*e);o.B.forEach(i=>o.a('x'+i,.15*o.E.U*e))}o.look(sin(t*2)*.2*e,.25*e)},
  (o,t)=>{const e=o.env(.1,.5,2.9,3.4);o.lie(e*.72);o.a('neck',-.22*e);o.a('head',.24*e)},
  (o,t)=>{o.crouch(o.env(.1,.45,.5,.65));o.move({a:.6,b:1.7,h:2.0});o.p.boost=hump(t,.55,1.6);o.crouch(o.env(1.68,1.8,1.95,2.4))},
  (o,t)=>{o.move({a:.3,b:2.5,x:-2.6,s:5});o.move({a:2.6,b:3.35,x:2.6,s:2})},
  (o,t)=>{o.move({a:.4,b:2.8,yaw:TAU,s:6});o.crouch(.25*o.env(.1,.4,2.9,3.3))},
  (o,t)=>{const e=o.env(.1,.7,2.5,3.2),q=t>1.7?Math.exp(-(t-1.7)*4)*min(1,(t-1.7)*30):0;o.crouch(.6*e);o.spread(e*.7);o.a('rx',-q*.45*o.E.U);o.a('pitch',q*.16);o.a('neck',-.15*e+q*.2);o.p.quake=q*2;o.p.glowX=k(t,.5,0,1.65,1,1.75,0)}],
 hit:[[-1,0,.12,0],[0,1,0,.2],[0,-1,0,-.2],[1,0,-.14,0],[0,0,-.05,0,1],[0,0,.1,.06,2],[-.4,.3,.06,.08,3],[-1.6,0,.34,0,4],[-1.3,.9,.2,.35,5],[0,0,0,0,6]].map(([x,z,pi_,ro,m])=>(o,t)=>{const j=(s,f=5)=>t>s?Math.exp(-(t-s)*f)*min(1,(t-s)*28):0;const q=j(.12);
   if(m===3){[.1,.45,.8].forEach((s,i)=>{const e=j(s,7),d=i%2?-1:1;o.a('rx',-.4*o.E.U*e);o.a('roll',.14*d*e);o.a('yaw',.12*d*e);o.look(.6*d*e);if(t>s&&t<s+.07)o.p.hitB=1});o.crouch(.4*o.env(.1,.3,1,1.6));return}
   if(m===6){const e=o.env(.1,.2,1.3,1.7);o.shake(e*1.5,58);o.crouch(.45*e);o.a('jaw',.6*e);o.a('neck',.3*e);o.p.dim=e*(fr(t*13)<.5?.9:0);o.p.purge=e;if(fr(t*7)<.2&&e>.4)o.p.hitB=1;return}
   o.a('pitch',pi_*q);o.a('roll',ro*q);o.a('neck',(x<0?.35:-.3)*q);o.look(-z*.9*q);o.a('jaw',.6*q);o.a('tailY',z*.5*q);if(t>.1&&t<.18){o.p.hitB=1;o.p.quake=1.5}
   if(m===4||m===5){o.move({a:.12,b:.62,x,z,h:m===5?.8:.35});o.crouch(o.env(.6,.72,.9,1.2)*1.1);o.move({a:1.05,b:1.8,x:-x,z:-z,s:2})}else{o.a('rx',x*.4*o.E.U*q);o.a('rz',z*.4*o.E.U*q);if(m===1)o.crouch(q*1.2);if(m===2&&o.E.n){o.crouch(q*.7);o.a('x0',-.4*o.E.U*q);o.a('y0',.3*o.E.U*q)}}}),
 down:[[-.16,0],[-.04,-.42],[-.04,.42],[-.05,0,1],[.22,0,2],[-.05,.35,3],[-.08,-.3,4],[0,0,5],[-.06,.25,6],[-.1,.12,7]].map(([pi_,ro,m])=>(o,t)=>{const s=m===4?1.7:m===5?1.8:m===7?1.7:.5,e=k(t,s*.4,0,s+.5,1),b=t>s+.5?Math.exp(-(t-s-.5)*5)*sin((t-s-.5)*16)*.05:0;const u=o.p;
   for(const n of['headY','neckY'])u[n]=(u[n]||0)*(1-e);if(m===3)o.a('yaw',k(t,.2,0,1.3,TAU));if(m===1)o.crouch(hump(t,0,1)*.6);if(m===4)o.shake(o.env(.1,.3,1.4,1.7)*1.6,40);if(m===6&&t>.45&&t<.62){u.hitB=2;u.quake=3}if(m===7){const q=o.env(.1,.5,1.3,1.6);o.a('neck',.5*q);o.a('head',.3*q);o.roar(q)}
   if(o.E.air){u.w=(u.w||0)*(1-e)-.25*e;u.w2=(u.w2||0)*(1-e);u.sw=(u.sw||0)*(1-e);u.tA=(u.tA||0)*(1-.8*e)}if(o.E.sn){u.snk=.42+.2*e;}
   o.lie(e*(1+b*4));o.a('pitch',(pi_*(o.E.sp?.4:1)+b)*e);o.a('roll',ro*e*(o.E.air?2.2:.75));if(ro&&!o.E.air)o.a('ry',-.02*o.E.H*e);o.a('neck',-(o.E.sn?.1:o.E.sp?.08:.42)*e);o.a('head',-.12*e);o.a('headR',ro*.7*e);o.a('jaw',.4*e);o.a('tail',-.18*e);o.a('ear',.9*e);o.a('ca',-.4*e);u.dim=k(t,s,0,s+.3,.6,s+.5,.2,s+1.0,1);u.purge=hump(t,s,s+2.6);if(t>s+.45&&t<s+.6)u.quake=(u.quake||0)+2;u.heat=.1;u.smoke=e}),
 sleep:[[.95,0,0],[0,.95,0],[0,0,.25],[.75,0,.3,.13],[.75,0,.3,-.13],[1.08,0,.2],[.45,0,.1],[.15,0,.75],[.98,0,.2,.08,.9],[.25,.2,.1]].map(([l,s,h,ro=0,cu=0])=>(o,t)=>{const e=k(t,.2,0,2.2,1,7.4,1,8.9,0),b=sin(t*1.1)*.02;for(const n of['headY','neckY','jaw'])o.p[n]=(o.p[n]||0)*(1-e);if(o.E.air&&o.p.w2!=null){o.p.w*=1-.55*e;o.p.w2*=1-.5*e}o.lie(l*e+b*e);o.sit(s*e);o.a('neck',-(.38+h*.5)*e*(o.E.sn?.6:1));o.a('head',-(.1+h*.3)*e);o.a('roll',ro*e);o.look(cu*1.6*e);o.a('tailY',cu*.9*e);o.a('yaw',cu*.1*e);o.a('ear',.5*e);o.p.dim=k(t,1.6,0,2.4,.94,7.2,.94,8,0);o.p.heat=.05}),
 boot:[0,1,2,3,4,5,6,7,8,9].map(m=>(o,t)=>{const T=m===1?1.1:2.6,e=1-k(t,m===3?.3:.7,0,T,1);if(o.E.air&&o.p.w2!=null){o.p.w*=1-.5*e}o.lie(e*.95);o.a('neck',-.42*(m===2?1-k(t,.3,0,1,1):e));o.a('head',-.15*e);const f=[0,.3,.42,.5,.75,.85,1.1];let d=1;f.forEach((s,i)=>{if(t>s)d=i%2?.15:.9});o.p.dim=m===9?(t<3?(sin(t*23)+sin(t*37)>0?.95:.1):0):t>1.2?0:d;
   if(m===4)o.shake(o.env(2.4,2.6,3.2,3.6)*1.3);if(m===5){const q=o.env(2.3,2.7,3.4,3.9);o.a('neck',.45*q);o.a('head',.3*q);o.roar(q)}if(m===6)o.bow(o.env(2.4,2.9,3.4,4)*1.2);
   if(m===7){const q=o.env(1.4,1.7,3.7,4.1);o.look(sin(t*5)*.9*q);o.a('jaw',max(0,sin(t*8))*.5*q);o.a('w',.4*sin(t*6)*q);o.a('ca',.6*sin(t*6)*q);o.a('cl',max(0,sin(t*9))*q);o.a('ear',sin(t*9)*.4*q);for(let j=0;j<o.E.n;j++)o.stomp(j,2.7+j*.16,.25)}
   if(m===8){const q=o.env(2.2,2.5,3.5,4);o.p.boost=q;o.p.heat=1.3;o.shake(q*.35,50);o.crouch(.3*q)}else o.p.heat=.1+.5*(1-e);if(m===9)o.shake((t<3?.5:0)*(1-e*.5),29);o.p.purge=hump(t,.6,1.8)}),
 feed:[0,1,2,3,4,5,6,7,8,9].map(m=>(o,t)=>{const e=m===4?o.env(.2,.7,2.6,3)+o.env(4,4.4,5.6,6):o.env(.1,.8,5.2,5.9),D=o.E.sn?-.75:-.62;o.bow(e*(o.E.sp?.5:1.1));o.a('neck',D*e);o.a('head',-.12*e);
   const f=[3.2,2,1.4,2.4,3,5,2.2,1.1,1.6,1][m],q=sin(t*f*3.1);if(m===0){o.a('neck',.22*max(0,q)*e);o.a('jaw',max(0,q)*.4*e)}else if(m===1||m===5){o.a('jaw',(.5+.5*q)*.8*e);o.a('head',.08*q*e)}else if(m===2){o.a('jaw',.12*e);o.a('rx',-.25*o.E.U*max(0,q)*e);o.look(sin(t*7)*.35*e);o.a('neck',.2*max(0,q)*e)}else if(m===3){o.paw(o.F[0]??99,e,.12,.55);o.a('jaw',(.5+.5*q)*.6*e);o.a('neck',.18*max(0,q)*e)}
   else if(m===4){o.look(sin(t*2.2)*1.0*(1-min(1,e)));o.a('jaw',(.5+.5*q)*.5*e)}else if(m===6){const i=o.F[0]??99,u=t*6;o.paw(i,e*max(0,sin(u)),.35,.2);o.a('x'+i,(-.4*max(0,cos(u)))*o.E.U*e);o.a('rz',sin(t*3)*.05*o.E.U);if(sin(u)>.95)o.p.dust=1}else if(m===7||m===8||m===9){const g=max(0,sin(t*1.05*(m===8?2:1.2)-1));o.a('neck',(.95)*g*e);o.a('head',(m===9?.45:.15)*g*e);o.a('jaw',m===9?.7*g*e:.18*e);if(m===7)o.look(sin(t*17)*.45*g*e)}
   o.a('tk',e*.5*q);o.a('ca',-.3*e);o.a('cl',(.5+.5*q)*e);o.p.heat=.25;o.a('tail',.12*e)})
};
function R_yawFeet(){}
const airWalk=[null,{sp:.55,a:.7,r:.05},{sp:1,a:1.25,r:0,b:.35},{sp:1.6,a:1.2,r:.05},{sp:1,a:1,r:.22},{sp:.7,a:.8,r:.03,b:.6},{sp:.8,a:.8,r:.12,l:.12},{sp:.8,a:1.1,r:.1,u:.2},{sp:.9,a:1,r:.25,b:.7,w:1.4},{sp:.9,a:.9,r:.1,s:1}],
 airRun=[null,{sp:.8,a:1.1,r:.06},{sp:.9,a:1.2,r:.05,b:1.1},{sp:1,a:1,r:.5,w:1.2},{sp:1.2,a:.8,r:.06,y:-.55},{sp:2.1,a:.25,r:.18,bo:1},{sp:1.1,a:.9,r:.75},{sp:.85,a:1.1,r:.1,b:.5},{sp:1.3,a:.9,r:.05,u:-.2},{sp:1.6,a:1.2,r:0,sc:1}];
export function sample(clip,t,R,v=0){
 v=v%10;const E=env(R);
 if(clip==='back'){const p=sample('walk',1e3-t*.8,R,v);p.speed=-(p.speed||0)*.8;p.scan=0;p.heat=.3;if(!R.legs.length){p.pitch=(p.pitch||0)+.15}return p}
 if(clip==='walk'||clip==='run'){const tab=(clip==='walk'?WALK:RUN)[v],kk={...tab};
  if(kk.ph)kk.ph=R.legs.length===4&&!R.ph?PH[kk.ph]:R.legs.length===2&&(kk.ph==='pronk')?[0,.05]:R.legs.length===2&&kk.ph==='canter'?[0,.3]:null;
  MOD=mul(kk);
  const mass=min(1,R.ref/3),ground=R.legs.length&&R.cls!=='hover';
  if(ground){
    MOD.T*=1+mass*(clip==='walk'?.24:.14);
    MOD.D+=mass*.045;
  }
  let p=sample0(clip,t,R);MOD=M0;
  if(ground&&p.pressure!=null){
    const k=(.55+.45*mass)*min(1,4/R.legs.length);
    p.ry=(p.ry||0)*.78-R.ref*k*(.018+.038*p.pressure);
    p.pitch=(p.pitch||0)+.024*k*p.loadPitch;
    p.roll=(p.roll||0)+.018*k*p.loadRoll;
    p.neck=(p.neck||0)-.033*k*p.inertia;
    p.tail=(p.tail||0)+.03*k*p.inertia;
    p.quake=min(.24,k*p.pressure*.12);
  }
  if(!v)return p;const o=comp(R,t,p);
  if(E.air||E.sn){const q=(clip==='walk'?airWalk:airRun)[v];p=o.p;p.speed=(p.speed||0)*q.sp;p.w=(p.w||0)*q.a;p.w2=(p.w2||0)*q.a;p.sw=(p.sw||0)*(.6+.4*q.a);p.snk=(p.snk||0)*(.7+.3*q.a);const W=(q.w||.8)*t;if(!E.sn){p.roll=sin(W)*q.r;p.rz=-sin(W)*(.3+q.r*1.4)*E.U;p.yaw=(p.yaw||0)*.5+cos(W)*q.r*.35;p.ry=(p.ry||0)+sin(W*1.7)*(q.b||0)*E.U+(q.y||0)*E.U;p.pitch=(p.pitch||0)+cos(W*1.7)*(q.b||0)*.3+(q.u||0)*.6}else{p.rz=-sin(W)*(.2+q.r*2)*E.U;p.neck=(p.neck||0)+(q.u||0)*1.5}
   if(q.l&&!E.sn)p.roll=(p.roll||0)+.12+.06*sin(t*5);if(q.s){p.scan=.8;p.headY=sin(t*.8)*.7}if(q.bo){p.boost=1;p.heat=1.25;p.ws=.5}if(q.sc&&!E.sn){const u=fr(t/3.2);if(u<.35)p.roll=sm(u/.35)*TAU}return p}
  const c=t/(1)*0+ (p.tph||t*4);const z0=p.rz||0,y0=p.yaw||0;VAR[clip][v](o,t,c);for(let i=0;i<E.n;i++){o.a('z'+i,((p.rz||0)-z0)*.9);o.a('q'+i,((p.yaw||0)-y0)*.9)}return o.done()}
 const f=clipLen(clip,R,v),L=LEN[clip],tt=f?t*(L/f):LOOP[clip]?fr(t/LOOP[clip])*LOOP[clip]:t;
 if(!v&&!['turn','jump','hit','down','sleep','boot','feed'].includes(clip))return sample0(clip,t,R);
 let base;if(clip==='shoot'){base=shoot(tt,R);if(v===1){const w=sample('walk',t,R,0);for(const n in w)if(/^[xyzf]\d/.test(n)||n==='ry'||n==='roll'||n==='speed'||n==='rz')base[n]=(base[n]||0)+w[n]}if(v===9||v===6){base=still(R,tt,.2)}base.heat=.75}
 else if(clip==='search'&&v===7){base=sample('walk',t,R,1);base.neck=0;base.head=0;base.ry*=.4}else{base=still(R,clip==='idle'||clip==='search'?t:tt,clip==='idle'?.6:.3);base.heat=HEAT[clip]??.4}
 base.scan=0;base.jaw=0;const o=comp(R,tt,base);VAR[clip][v](o,tt,0);return o.done()}

// ---- リグ ----
const YY=new THREE.Vector3(0,1,0),Z=new THREE.Vector3(0,0,1),X=new THREE.Vector3(1,0,0),v=new THREE.Vector3(),v2=new THREE.Vector3(),q=new THREE.Quaternion(),q2=new THREE.Quaternion(),e=new THREE.Euler();
const v3=new THREE.Vector3(),u2=new THREE.Vector3(),p2=new THREE.Vector3(),q3=new THREE.Quaternion(),q4=new THREE.Quaternion(),m1=new THREE.Matrix4(),e1=new THREE.Vector3(),e2=new THREE.Vector3(),e3=new THREE.Vector3(),hw=new THREE.Vector3(),ax=new THREE.Vector3();
const basis=(d,pole,out)=>{e1.copy(d).normalize();e3.crossVectors(e1,pole).normalize();e2.crossVectors(e3,e1);return out.setFromRotationMatrix(m1.makeBasis(e1,e2,e3))};
const rig0=R=>{const h=R.bones.head[1];return R._m??=new THREE.Vector3(R.mouth[0]-h[0],R.mouth[2]-h[2],-(R.mouth[1]-h[1]))};
export class Rig{
 constructor(rig,bones,actor){
  this.rig=rig;this.b=bones;this.actor=actor;const P=n=>{const[x,y,z]=rig.bones[n][1];return new THREE.Vector3(x,z,-y)};
  this.legs=rig.legs.map(l=>{const J=l.b.map(P);if(l.sp){const T=new THREE.Vector3(l.tip[0],l.tip[2],-l.tip[1]),H=J[0],K=J[1],a=K.clone().sub(H),b=T.clone().sub(K),u=T.clone().sub(H).normalize(),pole=a.clone().addScaledVector(u,-a.dot(u)).normalize();
    return{sp:1,b:l.b.map(n=>bones[n]),H,T,a,la:a.length(),lb:b.length(),u,pole,q1:basis(a,pole,new THREE.Quaternion()).invert(),q2:basis(b,pole,new THREE.Quaternion()).invert()}}
   const seg=(a,b)=>({l:hypot(b.x-a.x,b.y-a.y),a:atan2(b.y-a.y,b.x-a.x)}),s1=seg(J[0],J[1]),s2=seg(J[1],J[2]),c=(J[1].x-J[0].x)*(J[2].y-J[0].y)-(J[1].y-J[0].y)*(J[2].x-J[0].x);
   return{b:l.b.map(n=>bones[n]),J,s1,s2,bend:c>0?1:-1,front:l.front,toe:J[2].clone().sub(J[3])}});
  this.pist=rig.pistons.map(([a,b])=>({a:bones[a],b:bones[b],r:P(b).sub(P(a)).normalize()}));
  this.pos0={};for(const n in rig.bones)this.pos0[n]=bones[n].position.clone();
  this.tent=(rig.tent||[]).map(c=>{const a=P(c[0]),b=P(c[c.length-1]),d=b.clone().sub(a);d.x=0;if(d.lengthSq()<1e-4)d.set(0,-1,0);d.normalize();return{c:c.map(n=>bones[n]),ax:new THREE.Vector3(1,0,0).cross(d).normalize()}});
 }
 rot(n,pitch=0,yaw=0,roll=0){const b=this.b[n];if(b)b.quaternion.setFromEuler(e.set(roll,yaw,pitch,'YZX'))}
 rel(o,out){out.identity();while(o&&o!==this.actor){out.premultiply(o.quaternion);o=o.parent}return out}
 air(l,p,i){const c=p.tuck,[h,kn,an,ft]=l.b;h.quaternion.setFromAxisAngle(Z,(l.front?.5:.35)*c);kn.quaternion.setFromAxisAngle(Z,(l.front?.75:-.8)*c);an.quaternion.setFromAxisAngle(Z,(l.front?-.5:.6)*c);ft.quaternion.setFromAxisAngle(Z,-.5*c)}
 apply(p,t,x={}){
  const uneven=x.land&&this.rig.cls!=='hover';
  if(uneven)p=adapt(this,p,x.land,x.toe||0);
  const g=(n,d=0)=>p[n]||d,b=this.b,R=this.rig,sea=R.cls==='swim',sn=R.cls==='snake';
  const footYaw=i=>g('q'+i)+(R.legs[i].b[0].endsWith('_l')?1:-1)*(x.toe||0);
  b.root.position.copy(this.pos0.root).add(v.set(g('rx'),g('ry'),g('rz')));const sp0=sn&&abs(g('pitch'))<1.1?g('pitch'):0;this.rot('root',g('pitch')-sp0,g('yaw'),g('roll')*(sn&&abs(g('roll'))<1.1?.35:1));if(sn)b.root.position.y=max(b.root.position.y,this.pos0.root.y); // ヘビは胴を地面に付けたまま首で傾ける
  
  const cw=R.cls==='crawl',wq=cw?.45:R.wk||(R.waist?1.45:1),wy=cw?.32:R.wk||(R.waist?2.1:1);this.rot('chest',g('chest')*wq,g('chestY')*wy,-g('hipsR')*(R.waist&&!cw?.8:0));if(b.hips)this.rot('hips',g('hips')*wq,g('hipsY')*wy,g('hipsR')*wy);
  const Nn=(R.neck||[]).length,nk=Nn?1.1/Nn:0;for(let i=0;i<Nn;i++){const n=R.neck[i];if(n!=='chest')this.rot(n,(i===0?g('dip'):0)+(g('neck')+sp0)*nk*(sn?2.2*(1-i/Nn*1.4):1),g('neckY')*nk*.9);else this.rot(n,g('neck')*.4,g('neckY')*.5+g('headY')*.4)}
  this.rot('head',g('head'),g('headY'),g('headR'));this.rot('jaw',-g('jaw')*.62);
  const T=(R.tail||[]).length,ph=g('tph')||t*g('ts',1),lim=7/Math.max(7,T);
  for(let i=0;i<T;i++){const n=R.tail[i],w=i/T;
   if(sea){const a=sin(g('sf')-w*3.4)*g('sw')*(.35+w*.9)*4.4/T*.5;R.vert?this.rot(n,a,0):this.rot(n,-g('tail')*.2,a)}
   else if(sn){const a=sin(g('sf')-i*.72)*g('snk')*(i?1:.7);this.rot(n,i>T-5?-g('tip')*.36:0,a)}
   else this.rot(n,-g('tail')*(1.1-w)*.5*lim+sin(ph*2-i*.7)*g('tw')*.1+(R.claws||R.cls==='hover'?-g('sting')*(.12+.12*w)*(R.cls==='hover'?-1.6:1):0),(g('tailY')*(.35+w*.6)+sin(ph-i*.65)*g('tw')*(.5+w))*lim)}
  (R.arms||[]).forEach((n,i)=>{
    const side=i?-1:1, elbow=n.replace('arm1','arm2');
    if(!b[elbow]||elbow===n){this.rot(n,g('arm')+side*sin(t*3)*.09);return}
    const stride=max(-1,min(1,g('x'+i)/R.ref*3)),reach=g('arm');
    const bias=side*(.18+.11*sin(t*1.7)+.35*reach)-.52*stride;
    this.rot(n,reach+bias-.16,side*.12,side*(-.16-.08*sin(t*2+i)));
    this.rot(elbow,.28-.65*bias-.21*reach,side*(.09+.07*sin(t*2+i)));
  });(R.ears||[]).forEach(n=>this.rot(n,g('ear')));
  (R.trunk||[]).forEach((n,i)=>this.rot(n,-g('tk')*(.35+i*.12)+sin(t*1.1-i*.5)*.05,sin(t*.8-i*.4)*.06));
  for(const[a,c]of R.wings||[])for(const s of['l','r']){const q=s==='l'?1:-1,A=b[a+'_'+s],B=b[c+'_'+s];A.quaternion.setFromEuler(e.set(q*(R.cls==='fly'||R.cls==='hover'?g('w'):g('w')*1.4),q*g('ws')*1.1,0,'YXZ'));B.quaternion.setFromEuler(e.set(q*g('w2'),q*g('ws')*.9,0,'YXZ'))}
  (R.fins||[]).forEach((n,i)=>{for(const s of['l','r']){const q=s==='l'?1:-1;b[n+'_'+s].quaternion.setFromEuler(e.set(q*(R.fins.length>3?sin(t*(4+g('speed'))-i*.8)*.38:g('w')*1.1),q*(R.fins.length>3?0:sin(t*1.3+i)*.1),0,'YXZ'))}});
  for(const n of R.talons||[]){this.rot(n,g('leg')*.9)}
  (R.claws||[]).forEach((c,i)=>{const q=i?-1:1;if(R.mantis){this.rot(c[0],g('ca')*.55-g('co')*.2,q*g('co')*.3);this.rot(c[1],g('cl')*.9);this.rot(c[2],g('cl')*.9-.15)}else{this.rot(c[0],g('ca')*.42,q*g('co')*.45);this.rot(c[1],g('ca')*.2,-q*g('co')*.2);this.rot(c[2],g('cl')*.5)}});
  (R.mand||[]).forEach((n,i)=>this.rot(n,0,(i?-1:1)*(g('md')*.42+sin(t*2)*.03)));
  this.tent.forEach((c,i)=>c.c.forEach((o,j)=>{const w=j/c.c.length;o.quaternion.setFromAxisAngle(c.ax,(R.curl?.16+sin(t*2-j*.5)*.08+g('jaw')*-.2:g('ts2')*(j<3?.55:-.2)+sin(g('tf')-j*.75+i*1.3)*g('tA')*(.5+w*1.4)))}));
  for(const n of x.fans||[])n.rotation.x=x.fan;if(R.ely){const q=Math.min(1,max(0,(x.flap||0)-.25)*1.1+max(0,g('w'))*.8);R.ely.forEach((n,i)=>{const k=i?-1:1;b[n].quaternion.setFromEuler(e.set(k*.45*q,-k*.75*q,-.42*q,'YXZ'))})}
  // 背びれ: 走ると後ろへ寝かせ、熱がこもると立てて開く。1枚ずつ少し遅れて動く
  for(const[n,k]of R.sail||[]){const q=min(1,abs(g('speed'))/(5*(R.ref||2)*.5+3)),f=min(1,x.flap||0),w=sin((x.scanR||0)*.8-k*5),lie=min(1,max(0,-g('ry')/(R.ref||2))*2),z=.05+.24*q*(1-f)+.16*lie+.045*w-.07*f+(p.boost?.05*sin((x.scanR||0)*9-k*4):0);
   for(const s of n.endsWith('_l')?['l','r']:[0]){const o=s?n.slice(0,-1)+s:n;b[o].quaternion.setFromEuler(e.set(s?(s==='l'?-1:1)*(.30*f+.03*w):0,0,z,'YXZ'))}}
  for(const n of R.gears||[])b[n].rotation.z=-g('tph')*1.5-t*.15;for(const n of x.radar||[])n.rotation.y=x.scanR;for(const n of x.spin||[])n.rotation.x=x.gat;for(const[o,s]of x.flaps||[])o.rotation.x=s*x.flap;
  this.actor.updateMatrixWorld(true);
  // 頭と口先が地面に潜らないよう、首を起こす(宙返り中は胴体ごと持ち上げる)
  {const h0=rig0(R),nk=(R.neck||[]).filter(n=>n!=='chest'),flip=abs(g('pitch'))>1.1||abs(g('roll'))>1.1||p.tuck>.02,mg=(sn?.34:.1)*(R.ref||1);
   for(let it=0;it<6;it++){b.head.getWorldPosition(hw);this.actor.worldToLocal(hw);v.copy(h0);b.head.localToWorld(v);this.actor.worldToLocal(v);let clearance=min(hw.y,v.y+mg*.5);
    if(uneven){
      this.actor.localToWorld(hw);this.actor.localToWorld(v);
      clearance=min(hw.y-x.land.height(hw.x,hw.z),v.y-x.land.height(v.x,v.z)+mg*.5*this.actor.scale.y)/this.actor.scale.y;
    }
    const need=mg-clearance;if(need<=.002)break;
    if(flip||!nk.length){b.root.position.y+=need}else{const o=b[nk[0]];o.getWorldPosition(v2);this.actor.worldToLocal(v2);const L=max(.3,hypot(hw.x-v2.x,hw.z-v2.z)),A=min(.4,need/L*1.1),m=nk.length>2?3:1;for(let j=0;j<m;j++)b[nk[j]].quaternion.premultiply(q.setFromAxisAngle(Z,A/m*(m>1?1.25:1)));b.head.quaternion.premultiply(q.setFromAxisAngle(Z,-A*.6))}
    this.actor.updateMatrixWorld(true)}}
  // 接地優先: 足の目標が脚の届く範囲を外れたら、胴体を寄せて届かせる
  if(R.cls!=='hover'&&!(p.tuck>.02)&&this.legs.length)for(let it=0;it<18;it++){let X1=0,Y1=0,Z1=0,W1=0,big=0;
   this.legs.forEach((l,i)=>{let lo,hi;if(l.sp){ax.set(l.T.x+g('x'+i),l.T.y+g('y'+i),l.T.z+g('z'+i));lo=abs(l.la-l.lb)+.03;hi=l.la+l.lb-.01}
    else{const J=l.J,fy=footYaw(i),fp=g('f'+i),lean=max(-.6,min(.6,(g('x'+i)-g('rx'))/(J[0].y)*.55)),a=(l.front?.35:.6)*fp+lean*(l.front?.7:-.25);ax.copy(l.toe).applyAxisAngle(Z,a);if(fy)ax.applyAxisAngle(YY,fy);if(uneven)ax.applyQuaternion(l.slope);ax.x+=J[3].x+g('x'+i);ax.y+=J[3].y+g('y'+i);ax.z+=J[3].z+g('z'+i);lo=abs(l.s1.l-l.s2.l)+.03;hi=l.s1.l+l.s2.l-.01}
    l.b[0].getWorldPosition(hw);this.actor.worldToLocal(hw);ax.sub(hw);const d=ax.length(),e_=d>hi?d-hi:d<lo?d-lo:0;if(e_){const w=abs(e_);X1+=ax.x/d*e_*w;Y1+=ax.y/d*e_*w;Z1+=ax.z/d*e_*w;W1+=w;big=max(big,w)}});
   if(big<.004)break;b.root.position.x+=X1/W1;b.root.position.y=max(b.root.position.y+Y1/W1,this.pos0.root.y*.3+g('ground'));b.root.position.z+=Z1/W1;this.actor.updateMatrixWorld(true)}
  this.legs.forEach((l,i)=>{
   if(l.sp){const[A,B,Fo]=l.b;if(p.tuck>.02){for(const o of l.b)o.quaternion.identity();return}ax.set(l.T.x+g('x'+i),l.T.y+g('y'+i),l.T.z+g('z'+i));
     if(R.cls==='hover'){ax.sub(l.H).applyQuaternion(this.rel(A.parent,q3));A.getWorldPosition(hw);this.actor.worldToLocal(hw);ax.add(hw)}else{A.getWorldPosition(hw);this.actor.worldToLocal(hw)}
     v.copy(ax).sub(hw);const d=max(abs(l.la-l.lb)+.02,min(l.la+l.lb-.003,v.length()));v.normalize();
     {const fy=footYaw(i)||g('yaw');ax.copy(ax);u2.copy(l.u);p2.copy(l.pole);if(fy){u2.applyAxisAngle(YY,fy);p2.applyAxisAngle(YY,fy)}q3.setFromUnitVectors(u2,v);v2.copy(p2).applyQuaternion(q3)}const c=(l.la*l.la+d*d-l.lb*l.lb)/(2*l.la*d),h=l.la*Math.sqrt(max(0,1-c*c));
     v3.copy(v).multiplyScalar(l.la*c).addScaledVector(v2,h);ax.copy(v).multiplyScalar(d).sub(v3);
     basis(v3,v2,q3).multiply(l.q1);basis(ax,v2,q4).multiply(l.q2);this.rel(A.parent,q).invert();A.quaternion.copy(q).multiply(q3);B.quaternion.copy(q3).invert().multiply(q4);if(Fo){Fo.quaternion.copy(q4).invert();if(uneven)Fo.quaternion.multiply(l.slope);const fy=footYaw(i);if(fy)Fo.quaternion.multiply(q.setFromAxisAngle(YY,fy))}
     if(!Fo&&0)return;return}
   const[h,kn,an,ft]=l.b,J=l.J,par=h.parent;
   if(p.tuck>.02){this.air(l,p,i);return}
   const tx=J[3].x+g('x'+i),ty=J[3].y+g('y'+i),tz=J[3].z+g('z'+i),fp=g('f'+i);
   const fy=footYaw(i);const lean=max(-.6,min(.6,(g('x'+i)-g('rx'))/(J[0].y)*.55)),a=(l.front?.35:.6)*fp+lean*(l.front?.7:-.25);
   v.copy(l.toe).applyAxisAngle(Z,a);if(fy)v.applyAxisAngle(YY,fy);if(uneven)v.applyQuaternion(l.slope);v.x+=tx;v.y+=ty;v.z+=tz;            // 足首の目標(actor空間)
   v.applyMatrix4(this.actor.matrixWorld);par.worldToLocal(v);v.sub(h.position); // 付根の親空間へ
   const r=hypot(v.y,v.z),be=atan2(-v.z,-v.y),L1=l.s1.l,L2=l.s2.l;
   const d=max(abs(L1-L2)+.02,min(L1+L2-.004,hypot(v.x,r))),ph=atan2(-r,v.x);
   const A=acos(max(-1,min(1,(L1*L1+d*d-L2*L2)/(2*L1*d)))),th=ph-l.bend*A;
   const kx=L1*cos(th),ky=L1*sin(th),sh=atan2(d*sin(ph)-ky,d*cos(ph)-kx),d1=th-l.s1.a;
   h.quaternion.setFromAxisAngle(X,be).multiply(q.setFromAxisAngle(Z,d1));kn.quaternion.setFromAxisAngle(Z,sh-l.s2.a-d1);
   this.rel(kn,q2).invert();an.quaternion.copy(q2);if(uneven)an.quaternion.multiply(l.slope);if(fy)an.quaternion.multiply(q.setFromAxisAngle(YY,fy));an.quaternion.multiply(q.setFromAxisAngle(Z,a));
   ft.quaternion.setFromAxisAngle(Z,fp-a);if(R.cow){const c=b[R.cow[R.legs[i].b[0]]];if(c)c.quaternion.setFromAxisAngle(Z,d1*.45)}
  });
  this.actor.updateMatrixWorld(true);
  for(const s of this.pist){s.b.getWorldPosition(v2);s.a.parent.worldToLocal(v2);v.copy(v2).sub(s.a.position).normalize();s.a.quaternion.setFromUnitVectors(s.r,v);
   s.a.getWorldPosition(v2);s.b.parent.worldToLocal(v2);v.copy(s.b.position).sub(v2).normalize();s.b.quaternion.setFromUnitVectors(s.r,v)}
 }
}
