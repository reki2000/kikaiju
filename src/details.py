"""配管・冷却・吸排気・標識の追加部品。左側(+y)だけ定義し、右側は自動で鏡像にする。"""
import math
from mechlib import *
R2=lambda p,s: (p[0],-p[1],p[2]) if s<0 else p
def aim(expr,P,d):
    """z軸の部品を方向dへ向けて点Pへ置く"""
    l=math.sqrt(sum(c*c for c in d)); th=math.degrees(math.acos(d[2]/l)); ph=math.degrees(math.atan2(d[1],d[0]))
    return f"{expr} | rot(0,{n(th)},0) | rot(0,0,{n(ph)}) | move({n(P[0])},{n(P[1])},{n(P[2])})"
def bez(p,t):
    q=[tuple(c) for c in p]
    while len(q)>1: q=[tuple(a[k]+(b[k]-a[k])*t for k in range(3)) for a,b in zip(q,q[1:])]
    return q[0]
def tan(p,t):
    a,b=bez(p,max(0,t-.02)),bez(p,min(1,t+.02)); return tuple(b[k]-a[k] for k in range(3))
def mark(m,key,b,p,d,**k):
    """放出口/吸込口/標識などをリグへ登録(左右)"""
    side=b.endswith("_l")
    m.rig.setdefault(key,[]).append(dict(b=b,p=list(p),d=list(d),**k))
    if side or abs(p[1])>.02: m.rig[key].append(dict(b=b[:-2]+"_r" if side else b,p=list(R2(p,-1)),d=list(R2(d,-1)),**k))
def decal(m,b,t,p,d,w,roll=0): mark(m,"decals",b,p,d,t=t,w=w,roll=roll)
def run(m,b,pts,r,mat="copper",clamps=(.08,.5,.92),segs=14):
    """曲げ配管+継手"""
    c=not b.endswith("_l") and abs(pts[0][1])>.02
    m.add(b,mat,cable(pts,r,segs),c)
    for t in clamps: m.add(b,"steel",aim(f"cyl({n(r*1.42)},{n(r*1.3)},segs=12)",bez(pts,t),tan(pts,t)),c)
def bundle(m,b,pts,r,k,step,mats=("copper","steel","rubber")):
    for i in range(k): run(m,b,[tuple(p[j]+step[j]*i for j in range(3)) for p in pts],r,mats[i%len(mats)])
def nozzle(m,b,P,u,r,petals=14):
    """可変ノズル: 取付環→外側フラップ→内側フラップ→燃焼環と中心錐"""
    c=not b.endswith("_l") and abs(P[1])>.02; l=math.sqrt(sum(q*q for q in u)); u=tuple(q/l for q in u); at=lambda t:tuple(P[k]+u[k]*r*t for k in range(3)); A=lambda mt,e,t=0:m.add(b,mt,aim(e,at(t),u),c)
    slot=lambda w,z,h,o=0:"union(["+",".join(f"box({n(r*4)},{n(r*w)},{n(r*h)}) | rot(0,0,{n(o+180*i/(petals//2))}) | move(0,0,{n(r*z)})" for i in range(petals//2))+"])"
    A("steel",f"revolve({lst([(r*.96,-r*.3),(r*1.16,-r*.3),(r*1.16,-r*.08),(r*1.1,r*.04),(r*.96,r*.04),(r*.96,-r*.3)])},segs=28)")
    A("nozzle",f"revolve({lst([(r*.98,0),(r*1.1,0),(r*1.08,r*.55),(r*.9,r*1.42),(r*.86,r*1.42),(r*.98,r*.55),(r*.98,0)])},segs={petals*2}) | cut({slot(.045,1.05,1.3)})")
    A("frame",f"revolve({lst([(r*.9,-r*.1),(r*.95,-r*.1),(r*.93,r*.5),(r*.77,r*1.24),(r*.73,r*1.24),(r*.87,r*.5),(r*.9,-r*.1)])},segs={petals}) ")
    A("frame",f"cyl({n(r*.95)},{n(r*.12)},segs=20)",-.02); A("heat",f"pipe({n(r*.8)},{n(r*.62)},{n(r*.08)},segs=24)",.1); A("heat",f"pipe({n(r*.42)},{n(r*.33)},{n(r*.08)},segs=20)",.14); A("nozzle",f"cone({n(r*.3)},{n(r*.03)},{n(r*.6)},segs=14)",.32)
    A("steel",f"union([{','.join(f'box({n(r*.62)},{n(r*.035)},{n(r*.1)}) | move({n(r*.56)},0,0) | rot(0,0,{n(i*45)})' for i in range(8))}])",.2)
    mark(m,"vents",b,at(1.3),u,k="ex",r=round(r*.78,3))
def exhaust(m,b,pts,r,tip=0):
    """埋込式の小型推力口: 流線形の覆いと可変ノズル"""
    P=pts[0]; E=pts[-1]; R=r*1.35; y=(P[1]+E[1])/2; c=not b.endswith("_l"); X,Z=P[0]-R*1.6,P[2]+R*.55; k=(E[2]-P[2])/max(.01,P[0]-E[0]); s=max(-.1,min(.22,k*.4))
    m.add(b,"armor",along((X,Z),(X+R*6,Z-s*R*6),[(0,oct_(R*1.12,R*1.12)),(R*.35,oct_(R*1.28,R*1.24)),(R*2.6,oct_(R*1.22,R*1.05)),(R*5.6,oct_(R*.4,R*.22))],y=y),c)
    m.add(b,"armor2",along((X,Z),(X+R*6,Z-s*R*6),[(R*.7,oct_(R*.55,R*1.34)),(R*2.6,oct_(R*.5,R*1.14)),(R*4.4,oct_(R*.2,R*.6))],y=y),c)
    nozzle(m,b,(X+R*.05,y,Z),(-1,0,s),R,10)
def oct_(w,h,k=.5): return [(w,-h*k),(w,h*k),(w*k,h),(-w*k,h),(-w,h*k),(-w,-h*k),(-w*k,-h),(w*k,-h)]
def nacelle(m,b,A,B,y,w,h,name="eng",fin_=0):
    """胴に沿うエンジン。A後端,B前端=(x,z)。前から: 後退角つき吸気リップ・境界層板・圧縮機・抽気スリット・可変ノズル"""
    dx,dz=B[0]-A[0],B[1]-A[1]; L=math.hypot(dx,dz); ex,ez=dx/L,dz/L; r=h*.47; pt=lambda t,o=0:(A[0]+ex*L*t-ez*o,A[1]+ez*L*t+ex*o)
    cr=lambda kw,kh,ch=.24,dp=0:[(v,p+dp*h) for v,p in crect(-w*.5*kw,w*.5*kw,-h*.5*kh,h*.5*kh,min(w,h)*ch)]
    th=38; q=h*5+w*3; tpz=pt(1,h*.5); t_=math.radians(th)
    rake=f"box({n(q)},{n(q)},{n(q)}) | rot(0,{th},0) | move({n(tpz[0]+math.cos(t_)*q/2)},0,{n(tpz[1]-math.sin(t_)*q/2)})"
    sweep=f"box({n(q)},{n(q)},{n(q)}) | rot(0,0,24) | move({n(tpz[0]+math.cos(math.radians(24))*q/2+w*.24)},{n(math.sin(math.radians(24))*q/2+w*.24)},{n(A[1])})"
    G=lambda rows,ref="up":along(A,B,rows,ref)
    m.add(b,"armor",f"{G([(0,oct_(r*1.1,r*1.1)),(L*.05,oct_(r*1.2,r*1.18)),(L*.34,cr(1.04,1.04,.3)),(L*.72,cr(1.06,1.08,.2)),(L,cr(1.0,1.02,.12))])} | cut({G([(L*.6,cr(.8,.8,.14)),(L*1.05,cr(.86,.88,.1))])}) | cut({rake}) | cut({sweep}) | move(0,{n(y)},0)",True)
    m.add(b,"frame",f"{G([(L*.5,cr(.86,.86,.14)),(L*.63,cr(.86,.86,.14))])} | move(0,{n(y)},0)",True)
    # 境界層分離板と支柱
    a,c_=pt(.6,-h*.42),pt(.6,h*.46); d_,e_=pt(1.05,h*.46),pt(.9,-h*.42)
    m.add(b,"steel",f"{prism([a,e_,d_,c_],-w*.035,w*.035)} | move(0,{n(y-w*.56)},0)",True)
    m.add(b,"frame",f"{G([(L*.12,[(v*w*.3,p) for v,p in ((1,-h*.95),(1,-h*.2),(-1,-h*.2),(-1,-h*.95))]),(L*.78,[(v*w*.3,p) for v,p in ((1,-h*.95),(1,-h*.2),(-1,-h*.2),(-1,-h*.95))])])} | move(0,{n(y-w*.12)},0)",True)
    # 背面パネル・抽気スリット・側面の発光線
    m.add(b,"armor2",f"{G([(L*.12,[(w*.16,h*.4),(w*.12,h*.60),(-w*.12,h*.60),(-w*.16,h*.4)]),(L*.6,[(w*.3,h*.4),(w*.26,h*.585),(-w*.26,h*.585),(-w*.3,h*.4)]),(L*.66,[(w*.2,h*.4),(w*.17,h*.55),(-w*.17,h*.55),(-w*.2,h*.4)])])} | move(0,{n(y)},0)",True)
    for i in range(4):
        P=pt(.72+i*.045,h*.545); m.add(b,"heat" if i%2 else "frame",f"box({n(L*.018)},{n(w*.52)},{n(h*.05)}) | rot(0,{n(-math.degrees(math.atan2(ez,ex))+18)},0) | move({n(P[0])},{n(y)},{n(P[1])})",True)
    P,Q=pt(.2,-h*.06),pt(.56,-h*.06); m.add(b,"glow",f"{prism([(P[0],P[1]-h*.025),(Q[0],Q[1]-h*.025),(Q[0]+h*.1,Q[1]+h*.03),(P[0]+h*.1,P[1]+h*.03)],w*.45,w*.545)} | move(0,{n(y)},0)",True)
    # 圧縮機
    C=pt(.655); f=f"{name}_l"; R=min(w,h)*.42; m.bone(f,C,b,y); m.rig.setdefault("fans",[]).extend([f,f"{name}_r"])
    def rect(hw,t,a): c,s=math.cos(a),math.sin(a); return [(x*c-z*s,x*s+z*c) for x,z in ((-hw,-t),(hw,-t),(hw,t),(-hw,t))]
    bl=hull([(R*.26,rect(R*.06,R*.02,.9)),(R*.97,rect(R*.17,R*.016,.62))])+" | rot(0,-90,0)"
    m.add(f,"steel",f"union([{','.join(f'{bl} | rot({n(i*360/11)},0,0)' for i in range(11))}]) | move({n(C[0])},{n(y)},{n(C[1])})"); m.add(f,"armor2",f"cone({n(R*.27)},{n(R*.03)},{n(R*.7)},segs=14) | rot(0,90,0) | move({n(C[0]+R*.25)},{n(y)},{n(C[1])})")
    nozzle(m,b,(A[0],y,A[1]),(-ex,0,-ez+.04),r)
    if fin_:
        P,Q=pt(.04,h*.4),pt(.34,h*.4); H=h*1.25*fin_; T0=pt(-.06,h*.4+H); T1=pt(.06,h*.4+H)
        e=lambda k:fin([(Q[0]-P[0],Q[1]-P[1]),(T1[0]-P[0],T1[1]-P[1]),(T0[0]-P[0],T0[1]-P[1]),(0,0)] if k else [(0,0)]*4,h*.13,h*.04)
        m.add(b,"armor2",f"{e(1)} | rot(-24,0,0) | move({n(P[0])},{n(y+w*.2)},{n(P[1])})",True)
    M=pt(.46); mark(m,"decals",b,(M[0],y+w*.5,M[1]+h*.24),(0,1,.1),t="intake",w=min(L*.2,h*.95),roll=0); M=pt(.27); mark(m,"decals",b,(M[0],y+w*.5,M[1]+h*.24),(0,1,.1),t="hot",w=min(L*.17,h*.8),roll=0)
    import sensors; N0=pt(.9,h*.3); sensors.nav(m,b,(N0[0],y+w*.5,N0[1]),h*.2)
    F=pt(.98); mark(m,"vents",b,(F[0],y,F[1]),(ex,0,ez),k="in",r=round(min(w,h)*.42,3))
def fan(m,b,name,P,y,r,dep,blades=9):
    """側面の菱形吸気口: 斜めの整流板を奥まらせる"""
    X,Z=P; q=lambda k,o=0:[(X+a*r*k+o,Z+c*r*k) for a,c in ((-1.35,-.62),(.75,-.62),(1.35,.62),(-.75,.62))]
    m.add(b,"armor2",f"{plate(q(1.18),y-dep*.5,dep,dep*.45)} | cut({prism(q(.9),y-dep*2,y+dep*3)})",True); m.add(b,"frame",f"{prism(q(1.0),y-dep*.6,y-dep*.3)}",True); m.add(b,"heat",f"{prism([(X-r*.9,Z-r*.5),(X+r*.62,Z-r*.5),(X+r*.66,Z-r*.42),(X-r*.86,Z-r*.42)],y-dep*.3,y-dep*.1)}",True)
    for i in range(5):
        x=X-r*.78+i*r*.36; m.add(b,"steel",f"{prism([(x-r*.26,Z-r*.54),(x-r*.18,Z-r*.54),(x+r*.34,Z+r*.54),(x+r*.26,Z+r*.54)],-r*.16,r*.16)} | rot(0,0,0) | move(0,{n(y+dep*.1)},0)",True)
    mark(m,"vents",b,(X,y+dep*.7,Z),(.5,1,0),k="in",r=round(r*.6,3))
def louvre(m,b,name,x0,x1,z0,z1,y,N=4):
    """開閉する放熱ルーバー: 高温の芯+枠+羽板(別骨)"""
    cx,cz=(x0+x1)/2,(z0+z1)/2; w,h=x1-x0,z1-z0; t=h*.1
    m.add(b,"frame",f"box({n(w+2*t)},{n(t*1.6)},{n(h+2*t)}) | cut(box({n(w)},{n(t*4)},{n(h)})) | move({n(cx)},{n(y)},{n(cz)})",True)
    m.add(b,"heat",f"box({n(w*1.02)},{n(t*.4)},{n(h*1.02)}) | move({n(cx)},{n(y-t*.7)},{n(cz)})",True)
    for i in range(4): m.add(b,"steel",ycyl(t*.3,t*.5,((x0-t*.5,x1+t*.5)[i%2],(z0-t*.5,z1+t*.5)[i//2]),y+t*.9,6),True)
    s=h/N
    for i in range(N):
        zt=z1-i*s; f=f"{name}{i}_l"; m.bone(f,((x0+x1)/2,zt),b,y+t*.4)
        m.add(f,"armor2" if i%2 else "steel",f"box({n(w*.97)},{n(t*.34)},{n(s*1.06)}) | move({n(cx)},{n(y+t*.55)},{n(zt-s*.5)})")
        m.rig.setdefault("flaps",[]).extend([[f,1],[f[:-2]+"_r",-1]])
    mark(m,"vents",b,(cx,y+t*2,cz),(0,1,.35),k="st",r=round(w*.4,3))
def scoop(m,b,x0,x1,y,z,w,h):
    """前向き吸気口: 中空の外殻+斜めの整流板"""
    L=x1-x0
    q=lambda k,dz=0:[(a+0,c+z+dz) for a,c in crect(-w*k/2,w*k/2,-h*k/2,h*k/2,min(w,h)*.2*k)]
    m.add(b,"armor",f"{hull([(x0,q(.45,-h*.18)),(x0+L*.5,q(.92)),(x1-L*.08,q(1)),(x1,q(.93))])} | cut({hull([(x0+L*.42,q(.6)),(x1+.05,q(.8))])}) | move(0,{n(y)},0)",True)
    m.add(b,"frame",hull([(x0+L*.44,q(.62)),(x0+L*.6,q(.62))])+f" | move(0,{n(y)},0)",True)
    m.add(b,"steel",f"box({n(L*.2)},{n(w*.78)},{n(h*.035)}) | rot(0,24,0)"+f" | move({n(x1-L*.16)},{n(y)},{n(z)})",True)
    for s in (-.2,.2): m.add(b,"steel",f"box({n(L*.2)},{n(w*.76)},{n(h*.035)}) | rot(0,24,0) | move({n(x1-L*.16)},{n(y)},{n(z+s*h)})",True)
    m.add(b,"glow",f"box({n(L*.02)},{n(w*.5)},{n(h*.05)}) | move({n(x0+L*.62)},{n(y)},{n(z)})",True)
    m.add(b,"steel",f"cyl({n(h*.04)},{n(w*1.03)},segs=6,axis=y,at={lst([(x0+L*k,y,z+h*.2) for k in (.6,.75)])})",True)
    mark(m,"vents",b,(x1,y,z),(1,0,0),k="in",r=round(w*.5,3))
def radiator(m,b,x0,x1,z,w,h,N,slope=0):
    """背の放熱フィン列"""
    for i in range(N):
        t=(i+.5)/N; x=x0+(x1-x0)*t; m.add(b,"copper" if i%2 else "steel",f"box({n(abs(x1-x0)/N*.32)},{n(w*(1-.12*abs(t-.5)))},{n(h)}) | move({n(x)},0,{n(z+slope*t)})")
    m.add(b,"heat",f"tube({lst([(x0,0,z-h*.2),(x1,0,z-h*.2+slope)])},r={n(h*.16)})")
def tailpipes(m,J,r0,r1,k,r):
    """尾の節ごとの冷却管と継手"""
    N=len(J)-1
    for i in range(k):
        A,B=J[i],J[i+1]; a,b=r0+(r1-r0)*i/N,r0+(r1-r0)*(i+1)/N; q=1-.12*i
        for dz,mt in ((-.42,"copper"),(-.62,"steel")):
            P=[(A[0]-.04,a*.86,A[1]+a*dz),((A[0]+B[0])/2,(a+b)*.47,(A[1]+B[1])/2+(a+b)/2*dz-.02),(B[0]+.06,b*.86,B[1]+b*dz)]
            run(m,f"tail{i+1}",P,r*q,mt,(.1,.9),6)

def rex(m):
    import sensors as sn; sn.spy(m,"chest",(2.38,.52,4.62),(.7,1,.4),.13); sn.spy(m,"root",(-.72,.6,4.0),(-.7,1,.3),.13); sn.mast(m,"root",(-.72,0,4.42),.62); sn.lamp(m,"chest",(2.6,.4,3.72),(1,.1,-.08),.075); sn.ball(m,"chest",(2.05,.3,3.0),.09)
    import arms; arms.put(m,"can","chest",(1.75,1.02,4.36),.5); arms.gat(m,"chest",(1.45,0,2.92),.75,under=1)
    nacelle(m,"chest",(-.75,4.42),(2.2,4.8),.66,.46,.42,fin_=1)
    fan(m,"chest","fan0",(1.64,4.1),.95,.25,.13)
    louvre(m,"chest","flapa",.8,1.24,3.84,4.18,.89)
    radiator(m,"root",-.02,.28,4.72,.42,.26,6)
    bundle(m,"chest",[(2.35,.5,3.5),(1.9,.76,3.12),(.9,.7,3.1),(.1,.5,3.12)],.042,3,(-.04,-.05,-.1))
    run(m,"chest",[(2.3,.62,4.2),(2.5,.7,3.85),(2.3,.72,3.5),(1.95,.66,3.42)],.05)
    J=[(-.9,3.75),(-1.75,3.72),(-2.6,3.7),(-3.4,3.72),(-4.15,3.77),(-4.85,3.84),(-5.5,3.92),(-6.1,4.0)]; tailpipes(m,J,.52,.15,5,.042)
    for a,pa,b,pb,r in (("chest",(2.25,.52,3.78),"neck2",(3.02,.44,4.62),.055),("neck1",(2.62,.5,4.2),"head",(3.5,.4,5.04),.042),
      ("root",(-.5,.5,3.95),"tail2",(-2.05,.44,3.84),.06),("tail2",(-2.2,.42,3.84),"tail4",(-3.75,.34,3.84),.045),
      ("leg1_l",(.02,1.16,2.8),"leg2_l",(.12,1.12,1.86),.07),("leg3_l",(.02,.7,1.02),"leg4_l",(.26,.72,.42),.035),("leg3_l",(.02,.94,1.02),"leg4_l",(.26,.92,.42),.035),
      ("chest",(1.9,.55,3.3),"arm1_l",(2.12,.62,3.12),.03),("head",(3.78,.46,5.12),"jaw",(3.98,.38,4.62),.035)): m.piston(a,pa,b,pb,r)
    for y in (.72,.94): exhaust(m,"leg2_l",[(.42,y,1.72),(.0,y,1.56),(-.3,y,1.62),(-.56,y,1.78)],.045)
    run(m,"leg1_l",[(-.32,1.2,3.3),(-.46,1.3,2.95),(-.1,1.32,2.62),(.42,1.24,2.5)],.045); run(m,"leg1_l",[(-.24,1.12,3.3),(-.36,1.2,2.85),(-.02,1.24,2.5),(.42,1.18,2.38)],.035,"steel")
    run(m,"leg3_l",[(-.36,1.06,1.12),(-.2,1.12,.9),(-.1,1.1,.6),(.05,1.02,.4)],.028,"rubber",(.1,.9))
    run(m,"head",[(3.5,.5,5.4),(3.9,.62,5.24),(4.2,.5,5.04),(4.7,.34,5.02)],.032); run(m,"head",[(3.42,.46,5.2),(3.8,.56,5.08),(4.2,.46,4.96),(4.6,.33,4.95)],.026,"steel")
    for i in range(3): m.add("head","heat",plate([(3.46+i*.09,5.46),(3.5+i*.09,5.46),(3.53+i*.09,5.26),(3.49+i*.09,5.26)],.4,.1,.008),True)
    mark(m,"vents","head",(5.42,.16,5.22),(.8,.6,.1),k="st",r=.08)
    decal(m,"root","num",(-.68,.62,4.12),(0,1,.35),.52); decal(m,"root","haz",(.0,.62,4.42),(0,1,1.4),.55); decal(m,"root","step",(-.62,.36,4.5),(0,.5,1),.42)
    decal(m,"chest","intake",(1.7,.8,4.6),(0,1,.9),.4); decal(m,"chest","hot",(1.02,.8,4.38),(0,1,.7),.36); decal(m,"chest","emblem",(2.2,.66,4.45),(.2,1,.2),.3); decal(m,"chest","code",(2.2,.48,3.55),(.2,1,-.1),.5)
    decal(m,"leg1_l","num",(.2,1.32,3.42),(0,1,0),.5); decal(m,"leg1_l","pinch",(.44,1.32,2.98),(0,1,0),.32,-28); decal(m,"leg2_l","press",(.2,1.12,1.8),(0,1,0),.42,43); decal(m,"leg3_l","haz",(-.12,1.02,.7),(0,1,0),.3,-62)
    decal(m,"tail1","code",(-1.35,.5,3.78),(0,1,0),.6); decal(m,"tail2","cool",(-2.2,.46,3.76),(0,1,0),.5); decal(m,"tail4","haz",(-3.75,.34,3.78),(0,1,0),.5); decal(m,"tail5","num",(-4.5,.27,3.84),(0,1,0),.3)
    decal(m,"head","code",(4.75,.32,5.5),(0,1,.6),.42); decal(m,"head","emblem",(3.62,.6,5.72),(0,1,.4),.0001+.16); decal(m,"jaw","pinch",(4.5,.32,4.5),(0,1,-.2),.3); decal(m,"neck1","step",(2.5,.5,4.55),(0,1,.3),.36,-45)
    m.shrink("neck2",.9); m.shrink("head",.87)

def waist3(m,xa,xb,w,tp,bt):
    """手作り機体に共通の腰関節を入れる"""
    import plans
    class T_: bones=[0,("root",0,1)]; x=staticmethod(lambda u:xa+(xb-xa)*u); at=staticmethod(lambda u:(w,tp,bt,(tp+bt)/2))
    b=m.bones["root"]; m.bones["root"]=(None,((xa+xb)/2,0,b[1][2])); plans.waistj(m,T_); m.rig["waist"]=1
def wolf(m):
    import sensors as sn; sn.spy(m,"chest",(1.16,.45,2.5),(.7,1,.35),.085); sn.spy(m,"hips",(-1.5,.33,2.52),(-.7,1,.4),.08); sn.mast(m,"hips",(-1.42,0,2.74),.42); sn.lamp(m,"chest",(1.42,.24,2.24),(1,.12,-.06),.05); sn.ball(m,"chest",(.45,.15,1.8),.055)
    import arms; arms.put(m,"beam","chest",(.92,.62,2.62),.46); arms.put(m,"blade","chest",(.42,.62,2.0),.5)
    nacelle(m,"hips",(-1.72,2.58),(-.68,2.72),.36,.22,.21,fin_=1)
    fan(m,"chest","fan1",(.36,2.34),.55,.12,.07,7)
    louvre(m,"hips","flapa",-1.18,-.82,2.5,2.66,.42,3)
    run(m,"chest",[(.62,.46,2.0),(.85,.58,1.88),(1.15,.48,1.9),(1.36,.3,2.1)],.028); run(m,"chest",[(.62,.42,1.93),(.88,.54,1.78),(1.18,.44,1.8),(1.4,.26,2.0)],.022,"steel")
    J=[(-1.68,2.38),(-2.02,2.36),(-2.38,2.28),(-2.74,2.18),(-3.1,2.1),(-3.45,2.05)]; tailpipes(m,J,.2,.13,4,.02)
    for a,pa,b,pb,r in (("chest",(1.12,.3,2.28),"neck2",(1.6,.26,2.66),.03),("neck1",(1.36,.27,2.46),"head",(1.88,.2,2.95),.024),
      ("hips",(-1.42,.24,2.32),"tail2",(-2.12,.19,2.34),.028),
      ("hind1_l",(-1.3,.6,1.76),"hind2_l",(-1.32,.58,1.22),.032),("hind3_l",(-1.5,.36,.76),"hind4_l",(-1.34,.36,.26),.018),("hind3_l",(-1.5,.48,.76),"hind4_l",(-1.34,.48,.26),.018),
      ("fore2_l",(.7,.38,1.2),"fore3_l",(.8,.38,.46),.024),("fore2_l",(.7,.54,1.2),"fore3_l",(.8,.54,.46),.024),("fore1_l",(.7,.58,1.74),"fore2_l",(.62,.58,1.2),.026)): m.piston(a,pa,b,pb,r)
    exhaust(m,"hind2_l",[(-1.1,.6,1.24),(-1.3,.64,1.2),(-1.5,.64,1.22),(-1.72,.62,1.34)],.026)
    run(m,"hind1_l",[(-1.56,.66,2.1),(-1.66,.7,1.9),(-1.4,.72,1.72),(-1.05,.66,1.62)],.022); run(m,"fore1_l",[(.72,.68,2.2),(.6,.72,1.95),(.68,.72,1.7),(.8,.66,1.52)],.022)
    run(m,"fore2_l",[(.82,.6,1.36),(.9,.64,1.1),(.98,.6,.9),(.98,.56,.76)],.016,"rubber",(.1,.9))
    run(m,"head",[(1.76,.24,3.0),(1.98,.33,2.96),(2.2,.27,2.93),(2.5,.15,2.94)],.016); run(m,"head",[(1.74,.22,2.93),(1.98,.31,2.89),(2.2,.25,2.88),(2.45,.15,2.89)],.013,"steel")
    mark(m,"vents","head",(2.9,.07,2.95),(.7,.6,.1),k="st",r=.04)
    pass
    decal(m,"chest","num",(1.0,.52,2.46),(0,1,.2),.3); decal(m,"chest","intake",(.95,.8,2.7),(0,1,0),.24); decal(m,"chest","hot",(.55,.46,2.68),(0,1,.8),.22); decal(m,"chest","emblem",(1.38,.2,2.05),(.5,1,0),.2)
    decal(m,"hips","haz",(-1.0,.36,2.72),(0,1,1.2),.34); decal(m,"hips","cool",(-1.5,.36,2.48),(0,1,.2),.26)
    decal(m,"hind1_l","num",(-1.24,.7,2.22),(0,1,0),.26); decal(m,"hind1_l","pinch",(-1.12,.7,1.96),(0,1,0),.2,-24); decal(m,"hind2_l","press",(-1.2,.58,1.18),(0,1,0),.24,38); decal(m,"hind3_l","haz",(-1.52,.52,.5),(0,1,0),.16,-72)
    decal(m,"fore1_l","code",(1.0,.72,2.16),(0,1,0),.32); decal(m,"fore1_l","emblem",(.98,.72,1.92),(0,1,0),.18); decal(m,"fore3_l","haz",(.92,.56,.42),(0,1,0),.15,-82)
    decal(m,"head","code",(2.56,.13,2.98),(0,1,.2),.24); decal(m,"head","hot",(1.96,.28,3.22),(0,1,.8),.13); decal(m,"tail1","num",(-1.86,.2,2.38),(0,1,0),.15); decal(m,"tail2","step",(-2.2,.19,2.33),(0,1,0),.24)
    m.slide("hips",.32); waist3(m,-.36,.24,.42,2.68,1.88)
    m.shrink("neck2",.92); m.shrink("head",.86)

def trike(m):
    import sensors as sn; sn.spy(m,"chest",(1.9,.68,2.82),(.7,1,.4),.16); sn.spy(m,"hips",(-2.05,.62,2.9),(-.7,1,.4),.16); sn.mast(m,"hips",(-1.35,0,3.36),.72); sn.lamp(m,"chest",(2.16,.44,1.86),(1,.12,-.06),.09); sn.ball(m,"chest",(.4,.4,1.24),.1)
    import arms; arms.put(m,"mis","chest",(.2,0,3.7),.9); arms.put(m,"can","chest",(1.5,1.0,2.72),.52)
    nacelle(m,"hips",(-2.15,3.16),(-.86,3.44),.7,.44,.38,fin_=1)
    fan(m,"chest","fan0",(.02,2.55),1.24,.31,.17,11)
    louvre(m,"chest","flapb",.98,1.4,2.62,2.86,1.0,3)
    run(m,"chest",[(.42,1.14,2.95),(.62,1.34,2.7),(.62,1.34,2.3),(.42,1.12,1.95)],.05)
    run(m,"chest",[(1.9,.6,2.7),(2.2,.8,2.5),(2.1,.82,2.2),(1.75,.72,1.9)],.05); run(m,"chest",[(1.85,.55,2.55),(2.12,.7,2.35),(2.05,.74,2.1),(1.7,.66,1.8)],.04,"steel")
    J=[(-2.2,2.62),(-2.7,2.5),(-3.15,2.36),(-3.55,2.22),(-3.92,2.1),(-4.25,2.0)]; tailpipes(m,J,.42,.16,4,.036)
    for a,pa,b,pb,r in (("chest",(1.6,.66,2.68),"head",(2.72,.5,2.62),.06),("chest",(1.72,.56,1.85),"head",(2.74,.46,2.2),.055),
      ("hips",(-1.75,.52,2.75),"tail2",(-2.85,.36,2.5),.055),("tail2",(-2.95,.33,2.42),"tail4",(-3.72,.24,2.18),.036),
      
      ("hind1_l",(-1.66,1.16,1.84),"hind2_l",(-1.64,1.12,1.22),.055),("hind1_l",(-1.62,.94,1.8),"hind2_l",(-1.62,.94,1.2),.05),("fore1_l",(1.16,1.1,1.74),"fore2_l",(1.12,1.08,1.18),.05),
      ("fore2_l",(1.38,.76,1.16),"fore3_l",(1.62,.76,.5),.035),("fore2_l",(1.38,1.04,1.16),"fore3_l",(1.62,1.04,.5),.035),("head",(2.86,.46,2.3),"jaw",(3.06,.36,1.86),.036)): m.piston(a,pa,b,pb,r)
    exhaust(m,"hind2_l",[(-1.35,1.26,1.34),(-1.6,1.34,1.22),(-1.85,1.32,1.2),(-2.08,1.28,1.32)],.05)
    run(m,"hind1_l",[(-1.95,1.24,2.35),(-2.12,1.36,2.05),(-1.8,1.38,1.86),(-1.4,1.3,1.72)],.042); run(m,"fore1_l",[(1.1,1.2,2.3),(.92,1.32,2.0),(1.02,1.32,1.68),(1.26,1.24,1.48)],.042)
    run(m,"head",[(2.7,.5,2.6),(3.0,.68,2.62),(3.3,.52,2.5),(3.7,.3,2.34)],.032); run(m,"head",[(2.7,.5,2.5),(3.0,.68,2.52),(3.3,.5,2.4),(3.66,.3,2.24)],.026,"steel")
    mark(m,"vents","head",(3.8,.26,2.34),(.5,.8,.1),k="st",r=.07)
    decal(m,"chest","intake",(.02,.88,3.34),(0,1,1),.46); decal(m,"chest","code",(.62,1.05,2.6),(0,1,0),.5,-90)
    decal(m,"hips","num",(-1.22,.98,2.72),(0,1,0),.46); decal(m,"hips","hot",(-1.9,.66,2.78),(0,1,0),.32); decal(m,"hips","step",(-1.3,.6,3.3),(0,1,1.2),.4)
    decal(m,"chest","code",(1.7,.76,2.5),(0,1,0),.48); decal(m,"chest","emblem",(1.14,.94,2.42),(0,1,0),.34)
    decal(m,"hind1_l","num",(-1.52,1.38,2.52),(0,1,0),.4); decal(m,"hind1_l","pinch",(-1.36,1.38,2.16),(0,1,0),.34,-20); decal(m,"hind2_l","press",(-1.42,1.22,1.2),(0,1,0),.36,50); decal(m,"hind3_l","haz",(-1.62,1.18,.58),(0,1,0),.34,-82)
    decal(m,"fore1_l","emblem",(1.42,1.34,2.12),(0,1,0),.36); decal(m,"fore1_l","step",(1.42,1.34,1.84),(0,1,0),.36); decal(m,"fore3_l","haz",(1.44,1.14,.56),(0,1,0),.34,-82)
    decal(m,"head","code",(3.55,.36,2.62),(0,1,.3),.46,-12); decal(m,"head","hot",(3.2,.48,2.32),(0,1,0),.26); decal(m,"tail1","cool",(-2.46,.4,2.58),(0,1,.1),.36,-13); decal(m,"tail2","num",(-2.93,.34,2.44),(0,1,0),.24,-17); decal(m,"jaw","pinch",(3.3,.3,1.74),(0,1,-.2),.28)
    m.slide("hips",.14); waist3(m,-.72,-.32,1.0,3.52,1.62)
    m.shrink("head",.8)
