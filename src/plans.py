"""体型別パラメトリック生成: 獣脚/四足/這行/蛇/飛行/魚/節足/頭足。寸法は局所半径に比例させ、どの大きさでも破綻しないようにする。"""
import math
from mechlib import *
import details as d
import arms
from details import aim, run, mark, decal, bez
V=lambda a,b,t: tuple(a[i]+(b[i]-a[i])*t for i in range(len(a)))
def lerp(a,b,t): return a+(b-a)*t
def interp(rows,u):
    if u<=rows[0][0]: return rows[0][1:]
    for a,b in zip(rows,rows[1:]):
        if u<=b[0]: t=(u-a[0])/(b[0]-a[0]); t=t*t*(3-2*t)*.5+t*.5; return tuple(lerp(p,q,t) for p,q in zip(a[1:],b[1:]))
    return rows[-1][1:]
def oct8(w,h,k=.45): return [(w,-h*k),(w,h*k),(w*k,h),(-w*k,h),(-w,h*k),(-w,-h*k),(-w*k,-h),(w*k,-h)]
def flat(poly,z,t,c=None):
    """水平板 poly=(x,y)"""
    poly=ccw(poly); c=c or t*.4
    return f"loft([({n(z-t/2)},{lst(inset(poly,c))}),({n(z)},{lst(poly)}),({n(z+t/2)},{lst(inset(poly,c))})])"

# ================= 胴体 =================
class Torso:
    def __init__(s,m,P0,P1,W,D,prof,bones,segs=6,u0=None,u1=None,plate=True,lo=-.18,waist=0):
        s.waist=waist; s.m,s.P0,s.P1,s.W,s.D,s.prof,s.bones=m,P0,P1,W,D,prof,bones; s.L=P1[0]-P0[0]
        u0=prof[0][0] if u0 is None else u0; u1=prof[-1][0] if u1 is None else u1; t=min(D,W)*.1; c=t*.6
        for b,a0,a1 in bones:
            if waist and b=="root": continue
            N=4; us=[lerp(a0-.02,a1+.02,i/N) for i in range(N+1)]; r=[]
            for u in us: w,tp,bt,zc=s.at(u); r.append((s.x(u),sec(w*.76,w*.42,zc+(tp-zc)*.82,zc+(tp-zc)*.4,zc-(zc-bt)*.35,zc-(zc-bt)*.86,w*.42)))
            m.add(b,"frame",hull(r))
            r=[]
            for u in us: w,tp,bt,zc=s.at(u); r.append((s.x(u),sec(w*.7,w*.5,zc-(zc-bt)*.5,zc-(zc-bt)*.62,zc-(zc-bt)*.86,bt,w*.36)))
            m.add(b,"rubber",hull(r))
        if plate:
            sp=[(lerp(u0,u1,i/segs),lerp(u0,u1,(i+1)/segs)+.04*(u1-u0)*(i<segs-1)) for i in range(segs)]
            if waist: g0,g1=bones[1][1],bones[1][2]; sp=[(lerp(u0,g0,i/3),lerp(u0,g0,(i+1)/3)+.03*(i<2)) for i in range(3)]+[(lerp(g1,u1,i/3),lerp(g1,u1,(i+1)/3)+.03*(i<2)) for i in range(3)]
            for i,(a,b) in enumerate(sp):
                um=(a+b)/2; bn=s.bone(um)
                k=1+.05*(i%2); q=lambda u:(lambda w,tp,bt,zc:dict(w=w*k,tw=w*.42*k,top=zc+(tp-zc)*(1+.04*(i%2)),st=zc+(tp-zc)*.48,lo=zc+lo*(zc-bt)*1.0,lw=w*1.06*k))(*s.at(u))
                m.add(bn,"armor",saddle(s.x(a),s.x(b),q(a),q(b),t,c,mid=q(um)))
                if i in(1,len(sp)-2) and s.D>.2: # 側面の放熱スリット
                    Q=q(um); z0=Q["st"]*.4+Q["lo"]*.6; m.add(bn,"rubber",slits((s.x(um),(Q["w"]+(Q["lw"]-Q["w"])*.6),z0),(s.x(b)-s.x(a))*.55,(Q["st"]-Q["lo"])*.42,5,t*.5),True)
                    zt=(Q["st"]+Q["top"])/2; yt=(Q["w"]+Q["tw"])/2; m.add(bn,"rubber",slits((s.x(um),yt,zt),(s.x(b)-s.x(a))*.5,math.hypot(Q["w"]-Q["tw"],Q["top"]-Q["st"])*.5,4,t*.5,math.degrees(math.atan2(Q["w"]-Q["tw"],Q["top"]-Q["st"]))),True)
    def U(s,t,lim=(0,1)):
        """装備位置の正規化。腰関節がある胴では関節部を避ける"""
        if not s.waist: return lerp(lim[0],lim[1],t)
        return -.1+t*.88 if t<.4 else .58+(t-.4)*.73
    def x(s,u): return s.P0[0]+s.L*u
    def at(s,u):
        w,tp,bt=interp(s.prof,u); zc=lerp(s.P0[1],s.P1[1],u); return s.W*w,zc+s.D*tp,zc-s.D*bt,zc
    def bone(s,u):
        for b,a0,a1 in s.bones:
            if u<a1: return b
        return s.bones[-1][0]
    def side(s,u,k=.15):
        """側面の点(x,y,z)"""
        w,tp,bt,zc=s.at(u); return (s.x(u),w*1.05,zc+(tp-zc)*k)
    def top(s,u,y=.0):
        w,tp,bt,zc=s.at(u); f=abs(y); return (s.x(u),w*y,zc+(tp-zc)*(1 if f<.42 else lerp(1,.48,(f-.42)/.58)))

def gearp(r,k=14,h=.12): 
    P=[]
    for i in range(k):
        for da,q in((-.3,1-h),(-.17,1),(.17,1),(.3,1-h)): a=(i+da)*2*math.pi/k; P.append((r*q*math.cos(a),r*q*math.sin(a)))
    return P
def waistj(m,T):
    """腰: 前後の隔壁・球関節・椎体円盤・交差シリンダー・可とう管"""
    g0,g1=T.bones[1][1],T.bones[1][2]; xa,xb=T.x(g0),T.x(g1); w,tp,bt,zc=T.at((g0+g1)/2); d_=(tp-bt)/2; zm=(tp+bt)/2+d_*.12; r=min(w,d_)*.62; G=xb-xa
    for b,x,s_ in(("hips",xa,1),("chest",xb,-1)):
        q=lambda k:sec(w*k,w*.44*k,zm+d_*.86*k,zm+d_*.4*k,zm-d_*.45*k,zm-d_*.9*k,w*.44*k)
        ab=sorted([(x-s_*G*.3,q(.93)),(x,q(.93)),(x+s_*G*.12,q(.72))],key=lambda c:c[0]); m.add(b,"frame",hull(ab)); m.add(b,"steel",f"pipe({n(r*1.22)},{n(r*.9)},{n(G*.22)},segs=24) | rot(0,90,0) | move({n(x+s_*G*.12)},0,{n(zm)})")
        for a in range(6): c,q_=math.cos(a*math.pi/3+.5),math.sin(a*math.pi/3+.5); m.add(b,"steel",f"cyl({n(r*.11)},{n(G*.16)},segs=6,axis=x) | move({n(x+s_*G*.12)},{n(c*r*1.42*min(1,w*.8/(r*1.42)))},{n(zm+q_*r*1.3)})")
    m.add("root","rubber",f"cyl({n(r*.74)},{n(G*1.1)},segs=20,axis=x) | move({n((xa+xb)/2)},0,{n(zm)})"); m.add("root","steel",f"sphere({n(r*.98)},segs=20,rings=12) | scale({n(min(1,G*.42/r))},1,1) | move({n((xa+xb)/2)},0,{n(zm)})")
    for i in range(3): x=lerp(xa,xb,.2+.3*i); m.add("root","armor2" if i==1 else "frame",f"cyl({n(r*(1.06 if i==1 else .96))},{n(G*.13)},segs=20,axis=x) | move({n(x)},0,{n(zm)})")
    for i in range(3): x=lerp(xa,xb,.12+.38*i); m.add("root","armor",fin([(x+G*.2,zm+r*.8),(x+G*.08,zm+d_*1.0),(x-G*.16,zm+d_*1.0),(x-G*.2,zm+r*.8)],w*.34,min(w*.08,G*.035)))
    for y,z0,z1,k in((.8,.5,-.12,.085),(.86,-.42,.2,.085)): m.piston("hips",(xa-G*.25,w*y,zm+d_*z0),"chest",(xb+G*.25,w*y,zm+d_*z1),d_*k)
    for i,(mt,z) in enumerate((("copper",-.62),("rubber",-.76),("copper",.66))): m.add("root",mt,cable([(xa-G*.1,w*.5,zm+d_*z*.9),(xa+G*.2,w*.74,zm+d_*z*1.12),(xb-G*.2,w*.74,zm+d_*z*1.12),(xb+G*.1,w*.5,zm+d_*z*.9)],d_*.05,12),True)
    m.add("root","glow",f"torus({n(r*.99)},{n(r*.045)},segs=26,rings=6) | rot(0,90,0) | move({n((xa+xb)/2)},0,{n(zm)})")
# ================= 部品 =================
def cannon(m,b,P,L,r,twin=True):
    x,y,z=P; ys=(y-r*1.7,y+r*1.7) if twin else (y,)
    m.add(b,"armor2",hull([(x-L*.3,oct8(r*3.2,r*1.6)),(x-L*.24,oct8(r*3.8,r*2.2)),(x+L*.1,oct8(r*3.6,r*2.1)),(x+L*.2,oct8(r*2.6,r*1.4))])+f" | move(0,{n(y)},{n(z+r*2.6)})")
    m.add(b,"frame",f"cyl({n(r*2.4)},{n(r*2.6)},segs=16) | move({n(x-L*.05)},{n(y)},{n(z+r*.6)})")
    for q in ys:
        Z=z+r*2.7; m.add(b,"steel",rod((x,q,Z),(x+L*.95,q,Z),r)); m.add(b,"frame",f"pipe({n(r*1.5)},{n(r*.9)},{n(L*.16)},segs=14) | rot(0,90,0) | move({n(x+L)},{n(q)},{n(Z)})")
        for t in (.35,.5,.65): m.add(b,"copper",f"cyl({n(r*1.35)},{n(L*.05)},segs=14,axis=x) | move({n(x+L*t)},{n(q)},{n(Z)})")
        m.add(b,"heat",f"cyl({n(r*.85)},{n(L*.02)},segs=12,axis=x) | move({n(x+L*1.0)},{n(q)},{n(Z)})")
    m.rig.setdefault("vents",[]).append(dict(b=b,p=[x+L*1.1,y,z+r*2.7],d=[1,0,0],k="gun",r=round(r*1.5,3)))
def pod(m,b,P,s):
    x,y,z=P; h=f"[{','.join(f'cyl({n(s*.13)},{n(s)},segs=10,axis=x,at={tup((s*.5,i*s*.34,j*s*.34))})' for i in(-1,0,1) for j in(-.5,.5))}]"
    m.add(b,"armor",f"{hull([(-s*.8,oct8(s*.42,s*.3)),(-s*.7,oct8(s*.6,s*.42)),(s*.55,oct8(s*.62,s*.44)),(s*.62,oct8(s*.56,s*.38))])} | cut(union({h})) | move({n(x)},{n(y)},{n(z)})",True)
    m.add(b,"fang",f"cone({n(s*.11)},.004,{n(s*.3)},segs=10) | rot(0,90,0) | move({n(x+s*.42)},{n(y+0)},{n(z+s*.17)})",True)
    for i in(-1,1):
        for j in(-.5,.5): m.add(b,"fang",f"cone({n(s*.1)},.004,{n(s*.28)},segs=8) | rot(0,90,0) | move({n(x+s*.42)},{n(y+i*s*.34)},{n(z+j*s*.34)})",True)
    m.add(b,"frame",f"box({n(s*.5)},{n(s*.3)},{n(s*.6)}) | move({n(x-s*.05)},{n(y*.86)},{n(z-s*.42)})",True)
def tank(m,b,P,r,L):
    x,y,z=P
    m.add(b,"glow",f"cyl({n(r*.9)},{n(L*.74)},segs=16,axis=x) | move({n(x)},{n(y)},{n(z)})",True)
    for s in(-1,1): m.add(b,"steel",f"revolve({lst([(0,0),(r*1.08,0),(r*1.08,L*.16),(r*.7,L*.26),(0,L*.26)])},segs=16) | rot(0,{90*s},0) | move({n(x+s*L*.3)},{n(y)},{n(z)})",True)
    for a in(0,120,240): m.add(b,"frame",f"box({n(L*.8)},{n(r*.16)},{n(r*.2)}) | move(0,0,{n(r)}) | rot({a},0,0) | move({n(x)},{n(y)},{n(z)})",True)
def sail(m,T,us,h,bones=None):
    for i,u in enumerate(us):
        t=i/(len(us)-1); H=h*(.35+.65*math.sin(math.pi*(.12+.8*t))); p=T.top(u); w=T.L*(us[1]-us[0]); b=T.bone(u)
        m.add(b,"armor2" if i%2 else "armor",fin([(p[0]+w*.42,p[2]-h*.05),(p[0]+w*.3,p[2]+H*.96),(p[0]-w*.05,p[2]+H*1.05),(p[0]-w*.52,p[2]+H*.93),(p[0]-w*.48,p[2]-h*.05)],h*.05,h*.015))
        m.add(b,"steel",rod((p[0]+w*.4,0,p[2]),(p[0]+w*.26,0,p[2]+H*1.12),h*.022,8)); m.add(b,"glow",fin([(p[0]+w*.1,p[2]+H*.25),(p[0]+w*.04,p[2]+H*.8),(p[0]-w*.08,p[2]+H*.8),(p[0]-w*.04,p[2]+H*.25)],h*.06,h*.004))
def plates2(m,T,us,h,pair=True):
    """剣竜型の背板"""
    for i,u in enumerate(us):
        t=i/(len(us)-1); H=h*(.45+.55*math.sin(math.pi*(.1+.8*t))); p=T.top(u); b=T.bone(u)
        e=lambda y,s:f"{fin([(H*.18,-H*.05),(H*.42,H*.4),(0,H),(-H*.42,H*.42),(-H*.18,-H*.05)],H*.13,H*.05)} | rot({n(-s*14)},0,0) | move({n(p[0])},{n(y)},{n(p[2])})"
        for s in ((-1,1) if pair else (0,)): m.add(b,"armor2",e(s*T.W*.24,s)); m.add(b,"glow",f"{fin([(H*.08,H*.15),(H*.16,H*.42),(0,H*.74),(-H*.16,H*.42),(-H*.08,H*.15)],H*.16,H*.008)} | rot({n(-s*14)},0,0) | move({n(p[0])},{n(s*T.W*.24)},{n(p[2])})")
def spikes(m,T,us,ys,h,mat="fang"):
    for u in us:
        for y in ys:
            p=T.top(u,y); m.add(T.bone(u),mat,aim(f"cone({n(h*.24)},{n(h*.02)},{n(h)},segs=7)",(p[0]-h*.1,p[1]*1.02,p[2]+h*.32),(-.45,y*1.1,1)),y!=0)

def hoses(m,T):
    """胴の側面から首元へ回る太い蛇腹管"""
    if m.rig.get("nohose"): return
    a=T.side(.72,.75); c=T.side(1.2,.25); r=min(T.W,T.D)*.085; m.hose(T.bone(.8),[(a[0],a[1]*.86,a[2]),(a[0]+r*2,a[1]+r*3.4,a[2]+r*4.4),(c[0]+r*2.2,c[1]+r*5,c[2]+r*2.6),(c[0],c[1]*.86,c[2])],r,True)
def kit(m,T,k,lim=(0,1)):
    """胴体の共通装備。kは語の並び"""
    D,W=T.D,T.W; a,b=lim; U=lambda t:T.U(t,lim); S=min(D,W*1.3)
    k=k.split(); used=0
    for i,w in enumerate([w for w in k if w=="fan"]): 
        u=U(.52-i*.32); p=T.side(u,.1); d.fan(m,T.bone(u),f"fan{i}",(p[0],p[2]),p[1]*1.03,S*.26,S*.13,9)
        decal(m,T.bone(u),"intake",(p[0]+S*.42,p[1],p[2]+S*.2),(0,1,.4),S*.42)
    for i,w in enumerate([w for w in k if w=="louv"]):
        if i and T.waist: continue
        u=U(.24+i*.52) if not T.waist else (.68 if "fan" not in k else .2); p=T.side(u,.12); w2=S*.22; d.louvre(m,T.bone(u),"flap"+"abc"[i],p[0]-w2,p[0]+w2,p[2]-S*.2,p[2]+S*.2,p[1]*1.05,4)
        decal(m,T.bone(u),"hot",(p[0],p[1],p[2]+S*.42),(0,1,.8),S*.4)
    if "ex" in k or "ex2" in k:
        big=1.12 if "scoop" in k else 1; u0,u1=(U(.1),U(.84)) if not T.waist else (-.24,T.bones[1][1]+.02); yy=.98 if max(q[2] for q in T.prof)>1.25 else .64; a_,b_=T.top(u0,yy),T.top(u1,yy); w=S*.44*big; h=S*.4*big; mid=T.top((u0+u1)/2,yy); y_=max(a_[1],b_[1],mid[1]*.96)*1.06; hz=max(0,mid[2]-(a_[2]+b_[2])/2-h*.12)
        d.nacelle(m,T.bone(U(.48) if not T.waist else 0),(a_[0],a_[2]+h*.2+hz),(b_[0],b_[2]+h*.22+hz),y_,w,h,fin_=1 if "ex2" in k else 0)
    if "rad" in k:
        u=U(.5); p=T.top(u); q=T.top(U(.62)); d.radiator(m,T.bone(u),p[0]-S*.24,p[0]+S*.24,p[2]+S*.05,W*.5,S*.15,7)
    if "pipe" in k and not T.waist:
        w,tp,bt,zc=T.at(U(.5)); Y=w*.94; Z=zc-(zc-bt)*.52; X0,X1=T.x(U(.24)),T.x(U(.76)); dx=X1-X0
        d.bundle(m,T.bone(U(.5)),[(X1,Y*.84,Z+S*.08),(X1-dx*.25,Y*1.08,Z-S*.05),(X0+dx*.25,Y*1.08,Z-S*.05),(X0,Y*.84,Z+S*.08)],S*.045,3,(-.03*S,-.07*S,-.11*S))
        p=T.side(U(.92),.3); run(m,T.bone(U(.92)),[(p[0]-S*.1,p[1]*.96,p[2]+S*.1),(p[0]+S*.16,p[1]*1.16,p[2]-S*.1),(p[0]+S*.12,p[1]*1.16,p[2]-S*.5),(p[0]-S*.2,p[1]*.9,p[2]-S*.75)],S*.045)
    if "tank" in k: u=U(.3); p=T.top(u); tank(m,T.bone(u),(p[0],S*.13,p[2]+S*.1),S*.11,S*.8)
    arms.torso(m,T,lim); import sensors; sensors.fit(m,T)
    for u,t,s in ((.38,"num",.62),(.66,"code",.7),(.08,"haz",.6),(.86,"emblem",.42)):
        p=T.side(U(u),.34); decal(m,T.bone(U(u)),t,(p[0],p[1],p[2]),(0,1,.35),S*s)
    p=T.top(U(.34),.5); decal(m,T.bone(U(.34)),"step",(p[0],p[1],p[2]),(0,.7,1),S*.5)

# ================= 首・頭 =================
def neck(m,P,Q,r0,r1,N,par,bend=0,mane=0):
    """P→Q((x,z))を2次曲線で結ぶ首。bend>0で上へ反る"""
    r0,r1=r0*.93,r1*.84
    dx,dz=Q[0]-P[0],Q[1]-P[1]; C=((P[0]+Q[0])/2-dz*bend*0+dx*bend*.0+ (0 if bend>=0 else 0),(P[1]+Q[1])/2); C=(C[0]+dz*bend,C[1]-dx*bend)
    pt=lambda t:((1-t)**2*P[0]+2*t*(1-t)*C[0]+t*t*Q[0],(1-t)**2*P[1]+2*t*(1-t)*C[1]+t*t*Q[1])
    for i in range(N):
        A,B=pt(i/N),pt((i+1)/N); w,w2=lerp(r0,r1,i/N),lerp(r0,r1,(i+1)/N); L=math.hypot(B[0]-A[0],B[1]-A[1]); bn=f"neck{i+1}"
        m.bone(bn,A,par if i==0 else f"neck{i}")
        m.add(bn,"frame",along(A,B,[(-w*.2,crect(-w*.6,w*.6,-w*.7,w*.6,w*.18)),(L+w2*.16,crect(-w2*.6,w2*.6,-w2*.7,w2*.6,w2*.18))]))
        for j in range(3): m.add(bn,"rubber",along(A,B,[(L*(.06+j*.32),crect(-w*.78,w*.78,-w*.92,w*.7,w*.26)),(L*(.24+j*.32),crect(-w*.78,w*.78,-w*.92,w*.7,w*.26))]))
        q=lambda w:dict(w=w*1.18,tw=w*.46,top=w*1.08,st=w*.46,lo=-w*.42,lw=w*1.02)
        m.add(bn,"armor",saddle(0,L*1.0,q(w),q(w2),w*.16,min(w*.08,L*.2),A,B))
        if N>2: run(m,bn,[(A[0]-.02,w*.95,A[1]-w*.55),((A[0]+B[0])/2,w*1.06,(A[1]+B[1])/2-w*.62),(B[0]+.02,w2*.95,B[1]-w2*.55)],w*.09,"copper" if i%2 else "steel",(.5,),6)
        if mane:
            for s in(-1,0,1):
                u=(B[0]-A[0])/L,(B[1]-A[1])/L; o=(A[0]+(B[0]-A[0])*.4-u[1]*w*.8,A[1]+(B[1]-A[1])*.4+u[0]*w*.8); h=w*mane
                m.add(bn,"armor2" if (i+s)%2 else "armor",f"{fin([(h*.3,h*.1),(-h*.3,h*.95),(-h*.95,h*.8),(-h*.3,-h*.15)],w*.14,w*.05)} | rot({n(-s*34)},0,0) | move({n(o[0])},{n(s*w*.5)},{n(o[1])})")
    return f"neck{N}"
PRO=dict(hippo=[(-.08,.7,.8),(.12,.86,1.0),(.32,.76,.82),(.48,.84,.72),(.66,1.16,.86),(.9,1.2,.84),(1,.98,.56)],
 rhino=[(-.08,.8,.82),(.14,1,1),(.38,.86,.66),(.6,.66,.5),(.86,.74,.52),(1,.56,.22)],
 equine=[(-.08,.62,.74),(.1,.92,1.0),(.27,1.0,.84),(.48,.64,.56),(.76,.47,.33),(.92,.58,.24),(1,.44,-.02)],
 sperm=[(-.08,.98,.98),(.3,1.0,1.0),(.72,.98,.98),(.93,.86,.9),(1,.66,.74)],
 theropod=[(-.08,.62,.55),(.12,1,1),(.32,.93,.97),(.5,.65,.74),(.82,.55,.55),(1,.38,.22)],
 wolf=[(-.08,.65,.6),(.14,1,1),(.36,.85,.88),(.52,.5,.4),(.86,.38,.22),(1,.26,.05)],
 cat=[(-.08,.75,.7),(.2,1,1),(.48,.92,.86),(.68,.62,.45),(.94,.54,.28),(1,.42,.1)],
 bear=[(-.08,.8,.75),(.18,1,1),(.42,.95,.92),(.58,.58,.45),(.92,.48,.3),(1,.36,.1)],
 horse=[(-.08,.7,.7),(.12,1,1),(.35,.85,.78),(.65,.52,.36),(.92,.56,.16),(1,.42,-.02)],
 bull=[(-.08,.8,.8),(.14,1,1),(.4,.92,.8),(.7,.66,.4),(.94,.68,.2),(1,.5,.02)],
 croc=[(-.08,.8,.55),(.1,1,1),(.26,.88,.85),(.4,.52,.35),(.86,.4,.22),(.93,.48,.3),(1,.32,.08)],
 bird=[(-.1,.7,.7),(.2,1,1),(.42,.86,.86),(.56,.5,.45)],
 duck=[(-.08,.7,.65),(.16,1,1),(.38,.8,.7),(.6,.55,.25),(.88,.72,.1),(1,.55,-.05)],
 flat=[(-.08,.6,.5),(.2,1,1),(.5,.95,.85),(.82,.62,.45),(1,.36,.1)],
 rat=[(-.08,.75,.7),(.2,1,1),(.45,.8,.8),(.75,.42,.35),(1,.2,.05)],
 trunk=[(-.1,.75,.7),(.15,1,1),(.45,.95,.9),(.75,.6,.35),(.95,.42,-.05)])
def ape_head(m,P,par,L,W,H,bab):
    """霊長類の頭: 丸い頭蓋・張り出した眉・前を向く目・犬歯。bab=長い箱型の鼻面(ヒヒ)"""
    x,z=P; m.bone("head",P,par); X=lambda t:x+L*t; F=lambda rows:hull([(X(t),sec(W*w,W*w*.55,z+H*tp,z+H*(tp*.6+.02),z+H*(bt*.35),z+H*bt,W*w*.5)) for t,w,tp,bt in rows])
    m.add("head","armor",F([(-.32,.6,.62,-.2),(-.2,.9,.98,-.34),(.06,1.0,1.18,-.4),(.26,.92,1.02,-.36),(.33,.8,.78,-.3)])+f" | cut({prism([(X(.2),z+H*.18),(X(.5),z+H*.18),(X(.5),z+H*.56),(X(.2),z+H*.56)],-W*.74,W*.74)})"); m.add("head","frame",F([(-.28,.6,.7,-.3),(.24,.76,.72,-.34)]))
    m.add("head","armor2",hull([(X(.2),sec(W*1.02,W*.7,z+H*.86,z+H*.78,z+H*.6,z+H*.54,W*.9)),(X(.42),sec(W*.9,W*.6,z+H*.76,z+H*.72,z+H*.6,z+H*.56,W*.8)),(X(.47),sec(W*.7,W*.46,z+H*.7,z+H*.68,z+H*.61,z+H*.58,W*.6))])) # 眉
    for y in(-.36,.36): m.add("head","frame",f"cyl({n(H*.2)},{n(L*.1)},segs=18,axis=x) | move({n(X(.25))},{n(W*y)},{n(z+H*.37)})"); m.add("head","glow",f"cyl({n(H*.12)},{n(L*.12)},segs=18,axis=x) | move({n(X(.27))},{n(W*y)},{n(z+H*.37)})"); m.add("head","steel",f"pipe({n(H*.2)},{n(H*.155)},{n(L*.12)},segs=18) | rot(0,90,0) | move({n(X(.28))},{n(W*y)},{n(z+H*.37)})")
    e=.66 if bab else .62; bz=lambda t:lerp(.24,.16,t)
    m.add("head","armor" if bab else "armor2",hull([(X(.18),crect(-W*.5,W*.5,z-H*.26,z+H*.26,W*.12)),(X(.18+(e-.18)*.55),crect(-W*.5,W*.5,z-H*.27,z+H*bz(.5),W*.13)),(X(e-.05),crect(-W*.56,W*.56,z-H*.28,z+H*bz(1),W*.15)),(X(e),crect(-W*.4,W*.4,z-H*.2,z+H*(bz(1)-.06),W*.12))]))
    if bab: # 頬の隆起リブ
        for i in range(4): m.add("head","armor2" if i%2 else "glow",f"{hull([(X(.34),crect(W*.42,W*(.62-i*.02),z+H*(.18-i*.1),z+H*(.25-i*.1),W*.03)),(X(.59),crect(W*.42,W*(.62-i*.02),z+H*(.07-i*.075),z+H*(.13-i*.075),W*.03))])}",True)
        m.add("head","steel",hull([(X(.3),oct8(W*.12,H*.05)),(X(.62),oct8(W*.1,H*.05))])+f" | move(0,0,{n(z+H*.19)})")
    for y in(-.17,.17): m.add("head","frame",f"cyl({n(H*.085)},{n(L*.05)},segs=12,axis=x) | move({n(X(e+.005))},{n(W*y)},{n(z+H*(bz(1)-.14))})")
    m.add("head","armor2",cap(H*.3,W*.2,(X(-.04),z+H*.28),W*.92,16),True); m.add("head","glow",f"pipe({n(H*.2)},{n(H*.15)},{n(W*.05)},segs=16) | rot(90,0,0) | move({n(X(-.04))},{n(W*1.12)},{n(z+H*.28)})",True)
    if bab:
        for i in range(9): a=math.radians(-40+260*i/8); h=H*1.25; m.add("head","armor2" if i%2 else "armor",f"{fin([(h*.16,0),(-h*.2,h*.9),(-h*.55,h*.84),(-h*.3,0)],H*.36,H*.1)} | rot({n(math.degrees(a)-90)},0,0) | move({n(X(-.16))},{n(math.cos(a)*W*.7)},{n(z+H*.34+math.sin(a)*H*.5)})")
    else: m.add("head","armor2",fin([(X(.24),z+H*.98),(X(.02),z+H*1.62),(X(-.34),z+H*1.5),(X(-.36),z+H*.5)],W*.5,W*.16)); m.add("head","frame",hull([(X(.36),crect(-W*.6,W*.6,z+H*.12,z+H*.5,H*.04)),(X(.4),crect(-W*.56,W*.56,z+H*.16,z+H*.44,H*.04))]))
    jp=(X(-.02),z-H*.2); m.bone("jaw",jp,"head"); m.add("jaw","armor",hull([(X(-.06),crect(-W*.66,W*.66,z-H*.62,z-H*.3,W*.14)),(X(e*.55),crect(-W*.52,W*.52,z-H*.68,z-H*.34,W*.14)),(X(e-.05),crect(-W*.44,W*.44,z-H*.58,z-H*.32,W*.12))])); m.add("jaw","frame",hull([(X(0),crect(-W*.5,W*.5,z-H*.36,z-H*.26,W*.04)),(X(e-.1),crect(-W*.36,W*.36,z-H*.36,z-H*.27,W*.04))])); m.add("head","frame",ycyl(H*.16,W*1.5,jp,0,12)); m.add("head","armor2",cap(H*.2,W*.14,jp,W*.72,14),True)
    q=H*(.52 if bab else .34); m.scatter("head","fang",teeth([(X(e-.09),W*.33,z-H*.24-q*.3)],q*.2,q)[0:2] if 0 else (teeth([(X(e-.09),W*.33,z-H*.24-q*.3)],q*.2,q)),True); m.scatter("jaw","fang",teeth([(X(e-.15),W*.3,z-H*.3+q*.2)],q*.18,q*.7,True),True); m.scatter("head","fang",teeth([(X(e-.05),W*v,z-H*.28) for v in(-.18,-.06,.06,.18)],H*.05,H*.12)); m.scatter("jaw","fang",teeth([(X(e-.08),W*v,z-H*.28) for v in(-.15,-.05,.05,.15)],H*.05,H*.12,True))
    m.piston("head",(X(.12),W*.82,z-H*.05),"jaw",(X(.3),W*.56,z-H*.48),H*.05); m.rig["eye"]=[X(.4),0,z+H*.37]; m.rig["mouth"]=[X(e),0,z-H*.25]; decal(m,"head","code",(X(.0),W*.95,z+H*.8),(0,1,.6),L*.3)
    return "head"
def shark_head(m,P,par,L,W,H):
    """サメ: 尖った吻が突き出し、口は下面に三日月形、鋸歯の三角歯が2列"""
    x,z=P; m.bone("head",P,par); X=lambda t:x+L*t
    up=[(-.02,1.0,1.0,-.36),(.22,.95,.9,-.34),(.45,.8,.72,-.28),(.68,.58,.5,-.19),(.86,.35,.29,-.1),(.97,.14,.13,-.03),(1.03,.045,.055,.0)]; F=lambda k,rows:hull([(X(t),sec(W*w*k,W*w*.42*k,z+H*tp*k,z+H*(tp*.42)*k,z+H*bt*.4,z+H*bt,W*w*.72*k)) for t,w,tp,bt in rows])
    m.add("head","armor",F(1,up)); m.add("head","armorS",hull([(X(t),[(W*w*1.012,z+H*bt*.1),(W*w*.4,z+H*bt*.1),(-W*w*.4,z+H*bt*.1),(-W*w*1.012,z+H*bt*.1),(-W*w*.76,z+H*(bt-.015)),(W*w*.76,z+H*(bt-.015))][::-1]) for t,w,tp,bt in up[1:-1]]))
    # 目: 黒い円、背びれ状の眉線、鼻孔、ロレンチーニ瓶(センサー孔)
    E=(X(.47),W*.79,z+H*.2); m.add("head","lens",aim(f"cyl({n(H*.105)},{n(W*.12)},segs=20)",E,(.25,1,.12)),True); m.add("head","frame",aim(f"pipe({n(H*.15)},{n(H*.105)},{n(W*.12)},segs=20)",E,(.25,1,.12)),True); m.add("head","glow",aim(f"box({n(H*.02)},{n(H*.15)},{n(W*.135)})",E,(.25,1,.12)),True)
    m.add("head","armor2",plate([(X(.3),z+H*.4),(X(.46),z+H*.44),(X(.62),z+H*.27),(X(.58),z+H*.22),(X(.44),z+H*.35)],W*.7,W*.13,H*.02),True); m.add("head","frame",aim(f"cyl({n(H*.05)},{n(W*.1)},segs=12)",(X(.83),W*.33,z-H*.06),(.4,1,-.5)),True)
    for a,b,c in((.72,.47,.1),(.78,.39,.08),(.84,.31,.07),(.74,.44,.0),(.8,.36,-.0)): m.add("head","lens",aim(f"cyl({n(H*.022)},{n(W*.07)},segs=8)",(X(a),W*b*1.04,z+H*c),(.5,1,.2)),True)
    m.add("head","armor2",hull([(X(.0),oct8(W*.3,H*.05)),(X(.5),oct8(W*.2,H*.05)),(X(.86),oct8(W*.05,H*.02))])+f" | rot(0,21,0) | move({n(X(0)-X(0)*math.cos(math.radians(21))+0)},0,{n(z+H*1.0+X(0)*math.sin(math.radians(21)))})")
    # 口腔と上顎歯
    m.add("head","frame",hull([(X(.06),crect(-W*.6,W*.6,z-H*.46,z-H*.26,H*.05)),(X(.6),crect(-W*.3,W*.3,z-H*.3,z-H*.16,H*.05))])); arc=lambda k,t:(X(.12+.52*k*math.sin(t)),W*.72*k*math.cos(t)); 
    def tri(px,py,zz,h,a,up_,mt="fang"): return f"loft([(0,{lst([(-h*.36,-h*.07),(h*.36,-h*.07),(h*.36,h*.07),(-h*.36,h*.07)])}),({n(h)},{lst([(-h*.03,-h*.012),(h*.03,-h*.012),(h*.03,h*.012),(-h*.03,h*.012)])})])"+("" if up_ else " | rot(180,0,0)")+f" | rot(0,0,{n(a)}) | move({n(px)},{n(py)},{n(zz)})"
    for k,h,sh in((1.0,.24,0),(.86,.17,.5)):
        T_=[]
        for i in range(13): t=lerp(.1,math.pi-.1,(i+sh)/12.5); px,py=arc(k,t); T_.append(tri(px,py,z-H*lerp(.36,.2,max(0,math.sin(t))),H*h,90+math.degrees(math.atan2(.72*W*math.cos(t),.52*L*math.sin(t)+1e-6)) if 0 else math.degrees(t)-90+90,False))
        m.add("head","fang",f"union([{','.join(T_[::2])}])"); m.add("head","fang",f"union([{','.join(T_[1::2])}])")
    jp=(X(.06),z-H*.42); m.bone("jaw",jp,"head"); J=[(.0,.86,-.44,-.98),(.2,.8,-.42,-.9),(.4,.6,-.38,-.7),(.55,.36,-.33,-.5),(.61,.16,-.3,-.38)]
    m.add("jaw","armorS",hull([(X(t),sec(W*w,W*w*.9,z+H*a,z+H*(a-.03),z+H*(b*.6+a*.4),z+H*b,W*w*.5)) for t,w,a,b in J])); m.add("jaw","glow",hull([(X(.1),oct8(W*.4,H*.02)),(X(.46),oct8(W*.2,H*.02))])+f" | move(0,0,{n(z-H*.37)})")
    T_=[]
    for i in range(12): t=lerp(.14,math.pi-.14,i/11); px,py=arc(.86,t); T_.append(tri(px,py,z-H*lerp(.42,.33,math.sin(t)),H*.17,math.degrees(t),True))
    m.add("jaw","fang",f"union([{','.join(T_[::2])}])"); m.add("jaw","fang",f"union([{','.join(T_[1::2])}])"); m.piston("head",(X(.1),W*.92,z-H*.08),"jaw",(X(.26),W*.7,z-H*.62),H*.045); m.add("head","armor2",cap(H*.14,W*.1,jp,W*.86,14),True)
    m.rig["eye"]=[X(.95),0,z+H*.05]; m.rig["mouth"]=[X(.6),0,z-H*.3]; decal(m,"head","code",(X(.24),W*.9,z+H*.12),(0,1,.1),L*.2)
    return "head"
def head(m,P,par,L,W,H,kind="wolf",ex="",teeth_=1,eye=.42,jaw=True):
    """頭部。P=(x,z)付根、L全長、W半幅、H上高。ex=付属物の語"""
    if kind in("ape","baboon"): return ape_head(m,P,par,L,W,H,kind=="baboon")
    if kind=="shark": return shark_head(m,P,par,L,W,H)
    ex=ex.split(); q_={"hippo":(.7,.98,1.24),"rhino":(.92,1.02,1.04),"cat":(.66,1.16,1.26),"bear":(.74,1.12,1.2),"horse":(.94,1.05,1.12),"bull":(.92,1.04,1.08)}.get(kind)
    if q_: L,W,H=L*q_[0],W*q_[1],H*q_[2]
    X=lambda t:P[0]+L*t; Zc=P[1]; pr=PRO[kind]; bot=-.28*H; m.bone("head",P,par)
    def f(t): return interp(pr,t)
    def sk(k,ts): return hull([(X(t),(lambda w,tp:sec(w*W*k,w*W*.56*k,Zc+H*tp*k,Zc+H*(tp*.62)*k,Zc+bot*.6,Zc+bot*(1 if k==1 else .9),w*W*.62*k))(*f(t))) for t in ts])
    ts=[p[0] for p in pr]; w,tp=f(eye); ez=Zc+H*tp*.55; el=L*.085
    e=[(X(eye)-el,ez+H*.16),(X(eye)+el*.8,ez+H*.02),(X(eye)+el,ez-H*.1),(X(eye)-el*.6,ez-H*.04)]
    vent=[(X(.12)-el*.6,Zc+H*.35),(X(.12)+el*.6,Zc+H*.35),(X(.12)+el*.5,Zc-H*.02),(X(.12)-el*.5,Zc-H*.02)]
    em=EYE.get(m.name,""); vc=f" | cut({prism(vent,-W*3,W*3)})"
    if em=="visor": # 額を横切る細い視察溝。中を光点が走る
        z0,z1=ez-H*.12,ez+H*.13; x0=X(eye-.13); wedge=lambda g:prism([(x0+g*L*.05,z0+g*H*.07),(X(1.2),z0+g*H*.07-H*.04),(X(1.2),z1-g*H*.07-H*.1),(x0+L*.05+g*L*.03,z1-g*H*.07)],-W*3,W*3)
        m.add("head","armor",sk(1,ts)+f" | cut({wedge(0)})"+vc); m.add("head","frame",sk(.82,ts)); m.add("head","glow",sk(.87,ts)+f" | intersect({wedge(1)})")
        m.add("head","armor2",plate([(x0-L*.1,z1+H*.02),(x0,z1+H*.2),(x0+L*.2,z1+H*.05),(x0+L*.3,z1-H*.07),(x0+L*.1,z1-H*.01)],f(eye-.05)[0]*W*.88,W*.18,H*.03),True)
    elif em=="mono": # 額中央の大型レンズ
        tt=eye+.12; wq,tq=f(tt); r=min(W*.5,H*.42); C=(X(tt)-r*.5,0,Zc+H*tq*.8+r*.18); u=(1,0,.42)
        at=lambda k:(C[0]+u[0]*r*k,0,C[2]+u[2]*r*k)
        m.add("head","armor",sk(1,ts)+vc); m.add("head","frame",sk(.82,ts)); m.add("head","armor2",aim(f"revolve({lst([(r*.8,-r*.9),(r*1.3,-r*.9),(r*1.22,r*.3),(r*1.02,r*.55),(r*.8,r*.5),(r*.8,-r*.9)])},segs=10)",at(.35),u)); m.add("head","frame",aim(f"cyl({n(r*.84)},{n(r)},segs=24)",at(.1),u)); m.add("head","steel",aim(f"pipe({n(r*.84)},{n(r*.7)},{n(r*.1)},segs=24)",at(.72),u)); m.add("head","glow",aim(f"sphere({n(r*.5)},segs=20,rings=10) | scale(1,1,.45)",at(.62),u))
        m.add("head","glow",aim(f"pipe({n(r*.68)},{n(r*.62)},{n(r*.06)},segs=24)",at(.62),u))
        for q in(-1,1): m.add("head","armor",f"{plate([(X(eye)-el*1.6,ez+H*.12),(X(eye)-el*.4,ez+H*.32),(X(eye)+el*1.4,ez+H*.02),(X(eye)+el*.6,ez-H*.12)],0,W*.12,H*.03)} | move(0,{n(w*W*.9)},0)"+(" | scale(1,-1,1)" if q<0 else ""))
    else:
        m.add("head","armor",sk(1,ts)+f" | cut({prism(e,-W*3,W*3)})"+vc); m.add("head","frame",sk(.82,ts)); m.add("head","glow",plate(inset(e,H*.02),w*W*.8,W*.14,H*.012),True)
        m.add("head","armor2",plate([(X(eye)-el*2.2,ez+H*.24),(X(eye)-el*.6,ez+H*.42),(X(eye)+el*1.1,ez+H*.16),(X(eye)+el*1.5,ez-H*.04),(X(eye)+el*.7,ez+H*.06),(X(eye)-el,ez+H*.2)],w*W*.86,W*.24,H*.03),True)
    # 吸気スリットの向きと奥行きは顎の形と額の幅に合わせる
    rake={"cat":-.07,"theropod":.06,"bird":-.045,"wolf":-.06,"bull":.035}.get(kind,0)
    count=max(2,min(6,round(2+W/H+L/H*.55)))
    for i in range(count):
        u=.072+i*.109/count
        depth=H*(.18+.11*(1-i/count if rake<0 else i/count))
        y=f(u)[0]*W*.81
        m.add("head","heat" if i%2==0 else "steel",
              plate([(X(u),Zc+depth),(X(u+.05/count),Zc+depth),
                     (X(u+.05/count+rake),Zc),(X(u+rake),Zc)],y,W*.14,H*.003),True)

    run(m,"head",[(X(.0),W*.72,Zc+H*.1),(X(.18),W*1.18,Zc+H*.02),(X(.34),f(.34)[0]*W*1.12,Zc-H*.08),(X(.56),f(.56)[0]*W*.98,Zc-H*.12)],H*.055)
    for i,q in enumerate((.0,.055,.11)): m.add("head","lens" if i else "glow",aim(f"cyl({n(H*(.075-.012*i))},{n(W*.1)},segs=12)",(X(eye+.12+q),f(eye+.12+q)[0]*W*1.0,Zc+H*.02),(.25,1,.1)),True); m.add("head","frame",aim(f"pipe({n(H*(.1-.012*i))},{n(H*(.075-.012*i))},{n(W*.12)},segs=12)",(X(eye+.12+q),f(eye+.12+q)[0]*W*1.0,Zc+H*.02),(.25,1,.1)),True)
    m.rig["eye"]=[X(eye)+el,0,ez]; m.rig["mouth"]=[X(1),0,Zc+bot]
    if kind not in("bird",): mark(m,"vents","head",(X(.94),f(.94)[0]*W*.7,Zc+H*f(.94)[1]*.6),(.7,.6,.1),k="st",r=round(W*.14,3))
    decal(m,"head","code",(X(.66),f(.66)[0]*W,Zc+H*f(.66)[1]*.3),(0,1,.2),L*.24)
    beak=kind=="bird"
    if kind in("wolf","cat","bear","bull","rat") and "trunk" not in ex and "snoutlong" not in ex and "parrot" not in ex: # 鼻先
        a,b=f(.93); m.add("head","frame",hull([(X(.9),oct8(a*W*.62,H*.1)),(X(.97),oct8(a*W*.66,H*.15)),(X(1.045),oct8(a*W*.44,H*.09))])+f" | move(0,0,{n(Zc+H*(b*.62+.02))})")
        m.add("head","armor2",hull([(X(.46),oct8(W*.2,H*.06)),(X(.6),oct8(W*.24,H*.09)),(X(.9),oct8(a*W*.5,H*.07))])+f" | rot(0,0,0) | move(0,0,{n(Zc+H*(f(.75)[1]*.98))})")
    if "hook" in ex: # 猛禽の鉤嘴
        m.add("head","fang",hull([(X(.5),oct8(W*.5,H*.36)),(X(.72),oct8(W*.36,H*.3)),(X(.92),oct8(W*.2,H*.2)),(X(1.02),oct8(W*.06,H*.07))])+f" | move(0,0,{n(Zc+H*.08)})"); m.add("head","fang",horn([(X(.86),0,Zc+H*.12),(X(1.04),0,Zc+H*.08),(X(1.04),0,Zc-H*.42)],W*.17,.1,6,6))
    elif beak:
        k=1.9 if "long" in ex else 1.15; m.add("head","fang",hull([(X(.5),oct8(W*.46,H*.32)),(X(.62),oct8(W*.36,H*.26)),(X(k),oct8(W*.04,H*.04))])+f" | move(0,0,{n(Zc+H*.06)})")
    if jaw:
        jp=(X(.1),Zc+bot*1.1); m.bone("jaw",jp,"head"); j1=.94 if not beak else (1.75 if "long" in ex else 1.0); jt="fang" if beak else "armor"
        jw=(lambda t:f(min(t,1))[0]*W*(.84 if kind!='sperm' else lerp(.55,.2,min(1,t)))) if not beak else (lambda t:lerp(.8,.05,min(1,t/j1))*W)
        m.add("jaw","frame",hull([(X(.06),sec(jw(.1)*.8,jw(.1)*.6,Zc+bot*.95,Zc+bot*1.1,Zc+bot*1.7,Zc+bot*2,jw(.1)*.5)),(X(j1*.97),sec(jw(j1)*.7,jw(j1)*.5,Zc+bot*1.0,Zc+bot*1.1,Zc+bot*1.4,Zc+bot*1.6,jw(j1)*.4))]))
        m.add("jaw",jt,hull([(X(.05),sec(jw(.1),jw(.1)*.8,Zc+bot*1.3,Zc+bot*1.45,Zc+bot*2,Zc+bot*2.5,jw(.1)*.6)),(X(.45*j1),sec(jw(.45)*1.0,jw(.45)*.8,Zc+bot*1.2,Zc+bot*1.35,Zc+bot*2,Zc+bot*2.5,jw(.45)*.6)),(X(j1),sec(jw(j1)*.9,jw(j1)*.6,Zc+bot*1.15,Zc+bot*1.25,Zc+bot*1.6,Zc+bot*1.9,jw(j1)*.5))]))
        m.add("head","frame",ycyl(H*.2,W*2.05*f(.1)[0],jp,0,12)); m.add("head","armor2",cap(H*.24,W*.2,jp,W*f(.1)[0]*.95,14),True); m.add("jaw","glow",hull([(X(.2),oct8(jw(.2)*.4,H*.02)),(X(.6*j1),oct8(jw(.6)*.35,H*.02))])+f" | move(0,0,{n(Zc+bot*1.08)})")
        m.piston("head",(X(.24),f(.24)[0]*W*.98,Zc-H*.1),"jaw",(X(.4),jw(.4)*1.02,Zc+bot*1.7),H*.05)
        if teeth_ and not beak:
            K=7; a,b=.5,.93; th=H*.2*teeth_
            m.scatter("head","fang",teeth([(X(lerp(a,b,i/(K-1))),(f(lerp(a,b,i/(K-1)))[0]*W*.72 if kind!="sperm" else jw(lerp(a,b,i/(K-1)))*.74),Zc+bot-th*.35) for i in range(K)],th*.24,th),True); m.scatter("jaw","fang",teeth([(X(lerp(a,.88,i/(K-1))),jw(lerp(a,.88,i/(K-1)))*.74,Zc+bot*1.12+th*.3) for i in range(K)],th*.2,th*.8,True),True)
    if kind=="hippo":
        for t,y,q in((.94,.55,.2),): m.add("head","armor2",f"sphere({n(H*q)},segs=14,rings=8) | scale(1.3,1,.7) | move({n(X(t-.06))},{n(W*y)},{n(Zc+H*.84)})",True); m.add("head","frame",aim(f"cyl({n(H*.1)},{n(H*.12)},segs=14)",(X(t+.02),W*y,Zc+H*.9),(.9,.2,.6)),True); m.add("head","heat",aim(f"cyl({n(H*.06)},{n(H*.14)},segs=12)",(X(t+.02),W*y,Zc+H*.9),(.9,.2,.6)),True)
        m.add("head","armor2",f"sphere({n(H*.26)},segs=14,rings=8) | scale(1.2,.9,.9) | move({n(X(.24))},{n(W*.62)},{n(Zc+H*.94)})",True); m.add("head","frame",aim(f"cyl({n(H*.17)},{n(H*.2)},segs=18)",(X(.3),W*.76,Zc+H*1.0),(.5,1,.2)),True); m.add("head","glow",aim(f"cyl({n(H*.11)},{n(H*.24)},segs=18)",(X(.3),W*.76,Zc+H*1.0),(.5,1,.2)),True)
        for y in(-.4,.4): m.add("head","armor2",hull([(X(.5),oct8(W*.12,H*.05)),(X(.88),oct8(W*.16,H*.06))])+f" | move(0,{n(W*y)},{n(Zc+H*.84)})")
        for s_ in(1,): m.add("head","armor",f"{fin([(H*.14,0),(H*.1,H*.34),(-H*.1,H*.36),(-H*.16,0)],H*.12,H*.04)} | rot(-34,0,0) | move({n(X(.02))},{n(W*.66)},{n(Zc+H*.86)})",True)
    if kind=="equine": # 張った頬・鼻梁の装甲・鼻孔・前髪
        for sgn in (1,): m.add("head","armor2",cap(H*.46,W*.2,(X(.2),Zc-H*.02),W*.9,18),True); m.add("head","steel",ycyl(H*.13,W*.16,(X(.2),Zc-H*.02),W*1.12,8),True)
        m.add("head","armor2",hull([(X(.2),oct8(W*.2,H*.05)),(X(.34),oct8(W*.34,H*.1)),(X(.7),oct8(W*.24,H*.09)),(X(.88),oct8(W*.12,H*.05))])+f" | rot(0,0,0) | move(0,0,{n(Zc+H*.36)})")
        m.add("head","frame",aim(f"cyl({n(H*.11)},{n(W*.3)},segs=14)",(X(.94),W*.42,Zc+H*.08),(.45,1,.15)),True); m.add("head","heat",aim(f"cyl({n(H*.065)},{n(W*.34)},segs=12)",(X(.94),W*.42,Zc+H*.08),(.45,1,.15)),True)
        for i in range(3): m.add("head","armor" if i%2 else "armor2",fin([(X(.3-i*.13),Zc+H*.8),(X(.16-i*.15),Zc+H*(1.5-i*.05)),(X(-.06-i*.15),Zc+H*(1.45-i*.05)),(X(.1-i*.14),Zc+H*.75)],H*.22,H*.07))
        m.add("head","steel",cable([(X(.1),W*.98,Zc+H*.34),(X(.4),W*.82,Zc+H*.2),(X(.62),W*.6,Zc+H*.1),(X(.84),W*.58,Zc-H*.02)],H*.035,10),True)
    A=lambda pts,r,mt="fang",end=.06,sy=True:m.add("head",mt,horn([(X(a),b*W,Zc+c*H) for a,b,c in pts],r*H,end,8,10),sy)
    for q in ex:
        if q=="ears": 
            m.bone("ear_l",(X(.1),Zc+H*.8),"head",W*.55); h=H*.95
            m.add("ear_l","armor",f"{fin([(h*.22,-h*.1),(h*.05,h*.9),(-h*.12,h),(-h*.34,0)],H*.16,H*.05)} | rot(-16,0,0) | move({n(X(.1))},{n(W*.55)},{n(Zc+H*.8)})"); m.add("ear_l","glow",f"{fin([(h*.12,h*.05),(h*.02,h*.7),(-h*.05,h*.7),(-h*.12,h*.05)],H*.2,H*.01)} | rot(-16,0,0) | move({n(X(.1))},{n(W*.55)},{n(Zc+H*.8)})"); m.rig["ears"]=["ear_l","ear_r"]
        if q=="longears": 
            m.bone("ear_l",(X(.08),Zc+H*.8),"head",W*.4); h=H*2.6
            m.add("ear_l","armor",f"{fin([(h*.07,-h*.03),(h*.1,h*.5),(-h*.02,h),(-h*.14,h*.55),(-h*.08,0)],H*.16,H*.05)} | rot(-12,-24,0) | move({n(X(.08))},{n(W*.4)},{n(Zc+H*.8)})"); m.add("ear_l","glow",f"{fin([(h*.03,h*.08),(h*.05,h*.5),(-h*.01,h*.8),(-h*.07,h*.5),(-h*.03,h*.08)],H*.2,H*.01)} | rot(-12,-24,0) | move({n(X(.08))},{n(W*.4)},{n(Zc+H*.8)})"); m.rig["ears"]=["ear_l","ear_r"]
        if q=="roundears": m.add("head","armor2",cap(H*.42,H*.16,(X(.04),Zc+H*.95),W*.75,14)+" | rot(0,0,0)",True); m.add("head","glow",f"pipe({n(H*.3)},{n(H*.24)},{n(H*.04)},segs=16) | rot(90,0,0) | move({n(X(.04))},{n(W*.75+H*.16)},{n(Zc+H*.95)})",True)
        if q=="flapears": 
            for i in range(4): m.add("head","armor2" if i%2 else "armor",f"{plate([(0,H*(.9-i*.42)),(-L*.62,H*(1.0-i*.5)),(-L*.7,H*(.62-i*.5)),(0,H*(.5-i*.42))],0,H*.1,H*.03)} | rot(0,0,-38) | move({n(X(.1))},{n(W*1.0)},{n(Zc)})",True)
        if q=="saber": A([(.82,.42,-.2),(.88,.44,-.9),(.74,.4,-1.7)],.17,"fang",.08)
        if q=="tusks": A([(.62,.62,-.2),(1.1,.85,-.8),(1.55,.8,-.4),(1.75,.55,.45)],.2)
        if q=="mammoth": A([(.62,.6,-.2),(1.2,1.4,-1.5),(2.2,1.5,-.9),(2.1,.3,.7)],.22,"fang",.08)
        if q=="boar": A([(.74,.6,-.35),(.95,1.0,-.3),(.88,1.05,.5)],.13)
        if q=="trunk":
            N=6; pts=[(X(.88+.24*math.sin(i/N*2.2)*1.2),Zc-H*(.05+i*.52)) for i in range(N+1)]; m.rig["trunk"]=[]
            for i in range(N):
                a,b=pts[i],pts[i+1]; r=H*lerp(.4,.17,i/N); bn=f"trunk{i+1}"; m.bone(bn,a,"head" if i==0 else f"trunk{i}"); m.rig["trunk"].append(bn); l=math.hypot(b[0]-a[0],b[1]-a[1])
                m.add(bn,"rubber",along(a,b,[(-r*.2,oct8(r*.8,r*.8)),(l,oct8(r*.7,r*.7))])); m.add(bn,"armor2" if i%2 else "armor",along(a,b,[(l*.1,oct8(r*.95,r*.95)),(l*.2,oct8(r*1.08,r*1.08)),(l*.8,oct8(r*.95,r*.95)),(l*.88,oct8(r*.8,r*.8))]))
        if q=="nosehorn": A([(.86,0,.2),(.95,0,.95),(.9,0,1.9)],.34,"fang",.05,False); A([(.62,0,.5),(.66,0,.9),(.62,0,1.3)],.24,"fang",.05,False)
        if q=="spike": A([(.84,0,.3),(.9,0,1.1),(.84,0,2.2)],.3,"fang",.05,False)
        if q=="bullhorns": A([(.1,.7,.8),(.06,2.0,.9),(.3,2.6,1.3),(.42,2.3,2.2)],.24)
        if q=="ramhorns": A([(.14,.5,.95),(-.3,1.0,2.0),(-.62,1.5,-.4),(.2,1.8,-1.0),(.4,2.0,.3)],.34,"fang",.12)
        if q=="goathorns": A([(.16,.35,.95),(.12,.5,2.2),(-.5,.7,3.0),(-1.0,.8,2.4)],.24)
        if q=="gazelle": A([(.16,.35,.95),(.3,.5,2.0),(-.3,.9,2.8),(.1,.8,4.0)],.17)
        if q=="browhorns": A([(.3,.6,.9),(.36,1.0,1.5),(.2,1.2,1.9)],.22)
        if q=="longhorns": A([(.3,.55,.9),(.55,.8,2.0),(1.1,.9,2.4),(1.5,.8,2.2)],.24)
        if q=="antlers":
            A([(.12,.4,.95),(-.2,1.4,2.0),(-.3,2.4,3.0),(.1,2.6,4.3)],.16,"fang",.2)
            for a,b in (((.0,.85,1.5),(.5,.9,2.3)),((-.12,1.6,2.35),(.4,1.8,3.2)),((-.16,2.1,3.0),(-.6,2.6,3.9))): A([a,V(a,b,.6),b],.1)
        if q=="palm":
            m.add("head","fang",rod((X(.12),W*.4,Zc+H*.9),(X(.05),W*1.8,Zc+H*1.5),H*.12),True); s=H*1.0
            m.add("head","fang",f"{flat([(-s*.6,0),(s*.5,0),(s*.9,s*.7),(s*.45,s*.8),(s*.6,s*1.5),(s*.1,s*1.25),(0,s*2.1),(-s*.3,s*1.4),(-s*.9,s*1.7),(-s*.8,s*.7)],0,H*.14)} | rot(32,0,0) | move({n(X(.05))},{n(W*1.7)},{n(Zc+H*1.45)})",True)
        if q=="ossicone": A([(.16,.4,.9),(.14,.45,1.5),(.12,.5,1.9)],.13,"armor2",.9); m.add("head","glow",f"sphere({n(H*.17)},segs=10,rings=6,at={tup((X(.12),W*.5,Zc+H*1.95))})",True)
        if q=="crestfin": 
            for i in range(3): m.add("head","armor2",fin([(X(.4-i*.16),Zc+H*.85),(X(.18-i*.18),Zc+H*(1.7-i*.1)),(X(-.02-i*.18),Zc+H*(1.75-i*.1)),(X(.1-i*.16),Zc+H*.7)],H*.14,H*.04))
        if q=="ptero": m.add("head","armor2",fin([(X(.45),Zc+H*.85),(X(-.2),Zc+H*1.7),(X(-1.0),Zc+H*2.5),(X(-.35),Zc+H*1.1),(X(-.05),Zc+H*.4)],H*.2,H*.07)); m.add("head","glow",fin([(X(.2),Zc+H*1.0),(X(-.2),Zc+H*1.45),(X(-.72),Zc+H*2.05),(X(-.28),Zc+H*1.2)],H*.23,H*.01))
        if q=="tube": m.add("head","armor2",horn([(X(.6),0,Zc+H*.5),(X(.2),0,Zc+H*1.5),(X(-.5),0,Zc+H*1.9),(X(-1.0),0,Zc+H*1.5)],H*.34,.55,10,12)); mark(m,"vents","head",(X(-1.04),0,Zc+H*1.46),(-1,0,-.4),k="ex",r=round(H*.17,3)); m.add("head","copper",f"cyl({n(H*.24)},{n(H*.1)},segs=14,axis=x) | move({n(X(-.96))},0,{n(Zc+H*1.52)})")
        if q=="twincrest": m.add("head","armor2",f"{fin([(L*.3,0),(L*.15,H*.9),(-L*.2,H*1.0),(-L*.32,H*.2)],H*.1,H*.035)} | rot(-20,0,0) | move({n(X(.42))},{n(W*.35)},{n(Zc+H*.7)})",True)
        if q=="dome": m.add("head","armor2",hull([(X(-.06),oct8(W*.6,H*.3,.6)),(X(.06),oct8(W*.95,H*.62,.6)),(X(.24),oct8(W*.95,H*.66,.6)),(X(.42),oct8(W*.6,H*.3,.6))])+f" | move(0,0,{n(Zc+H*1.05)})"); m.add("head","fang",f"union([{','.join(f'cone({n(H*.08)},.004,{n(H*.3)},segs=6) | rot({n(-60*math.cos(a))},-70,0) | move({n(X(-.02))},{n(W*.95*math.cos(a))},{n(Zc+H*(.6+.3*math.sin(a)))})' for a in (.2,.9,1.6,2.3,2.95))}])")
        if q=="oviraptor": m.add("head","armor2",fin([(X(.62),Zc+H*.4),(X(.5),Zc+H*1.7),(X(.2),Zc+H*2.0),(X(.05),Zc+H*.9)],H*.26,H*.09))
        if q in("frill","bigfrill","spikefrill"):
            R=H*(1.7 if q=="frill" else 2.1); K=7
            fr=lambda e:f"{e} | scale(1,1,-1) | rot(0,-62,0) | move({n(X(.05))},0,{n(Zc+H*.25)})"; pol=lambda a,r:(r*math.cos(a),r*math.sin(a)); a0,a1=-1.95,1.95
            m.add("head","frame",fr("loft([(-.0"+f",{lst([pol(lerp(a0,a1,i/16),R*.8) for i in range(17)])}),({n(R*.05)},{lst([pol(lerp(a0,a1,i/16),R*.84) for i in range(17)])})])"))
            for i in range(K):
                u0,u1=lerp(a0,a1,(i+.05)/K),lerp(a0,a1,(i+.95)/K); u=(u0+u1)/2; po=ccw([pol(u0,R*.3),pol(u0,R*.92),pol(u,R*1.03),pol(u1,R*.92),pol(u1,R*.3)])
                m.add("head","armor2" if i%2 else "armor",fr(f"loft([({n(R*.05)},{lst(po)}),({n(R*.09)},{lst(po)}),({n(R*.12)},{lst(inset(po,R*.03))})])"))
                m.add("head","glow" if i%2 else "armorS",fr(f"extrude2d({lst(ccw([pol(u-.08,R*.5),pol(u,R*.88),pol(u+.08,R*.5)]))},{n(R*.1)},{n(R*.14)})"))
                h=R*(.9 if q=="spikefrill" and 0<i<K-1 else .2); m.add("head","armorF",fr(f"cone({n(h*.13+R*.03)},{n(R*.01)},{n(h)},segs=6) | rot(0,90,0) | rot(0,0,{n(math.degrees(u))}) | move({n(math.cos(u)*(R+h*.42))},{n(math.sin(u)*(R+h*.42))},{n(R*.05)})"))
        if q=="parrot": m.add("head","fang",hull([(X(.88),oct8(W*.44,H*.3)),(X(1.04),oct8(W*.26,H*.26)),(X(1.14),oct8(W*.05,H*.07))])+f" | move(0,0,{n(Zc-H*.05)})")
        if q=="mane":
            # 頬から肩に沿う段違いの装甲。下段ほど低く、根元を重ねる。
            for i,(z,reach,slope) in enumerate(((.88,.72,.32),(.55,1.03,.05),(.21,.94,-.26),(-.12,.68,-.55))):
                y=W*(.66+.105*i)
                outline=[(X(.27),Zc+H*z),(X(-reach*.6),Zc+H*(z+slope+.19)),
                         (X(-reach),Zc+H*(z+slope)),(X(-.12),Zc+H*(z-.41)),(X(.16),Zc+H*(z-.32))]
                m.add("head","armor2" if i%2 else "armor",plate(outline,y,W*.27,H*.035),True)
                m.add("head","steel",rod((X(.07),y+W*.27,Zc+H*(z-.14)),(X(-reach*.7),y+W*.27,Zc+H*(z+slope)),H*.025,6),True)
        if q=="whisk": 
            for i in range(3): m.add("head","steel",rod((X(.86),W*.3,Zc+H*(.05-i*.08)),(X(.8),W*(1.7-i*.1),Zc+H*(.3-i*.28)),H*.018,6),True)
        if q=="incisor": m.add("head","fang",f"box({n(L*.05)},{n(W*.24)},{n(H*.5)}) | move({n(X(.95))},0,{n(Zc-H*.45)})")
        if q=="hood":
            for i in range(5): h=H*(2.3-abs(i-1.6)*.42); m.add("head","armor2" if i%2 else "armor",f"{plate([(-H*.1,0),(H*.36,0),(H*.24,h),(-H*.16,h*.9)],0,H*.1,H*.03)} | rot(82,0,0) | move({n(X(-.12)-i*H*.36)},{n(W*.3)},{n(Zc-H*i*.42)})",True)
        if q=="collar":
            for i in range(9):
                a=math.radians(-30+240*i/8); h=H*2.4; m.add("head","armor2" if i%2 else "armor",f"{fin([(H*.06,0),(-h*.24,h),(-h*.34,h*.98),(-H*.1,0)],H*.7,H*.12)} | rot({n(math.degrees(a)-90)},0,0) | move({n(X(-.02))},{n(math.cos(a)*W*.6)},{n(Zc+math.sin(a)*H*.5)})")
        if q=="turreteye": m.add("head","frame",aim(f"cone({n(H*.5)},{n(H*.24)},{n(H*.5)},segs=14)",(X(.42),W*1.0,Zc+H*.6),(.2,1,.3)),True); m.add("head","glow",aim(f"cyl({n(H*.18)},{n(H*.1)},segs=12)",(X(.42)+H*.06,W*1.0+H*.24,Zc+H*.67),(.2,1,.3)),True)
        if q=="bigeye": m.add("head","frame",aim(f"cyl({n(H*.42)},{n(W*.3)},segs=18)",(X(eye),W*.86,Zc+H*.42),(.5,1,.1)),True); m.add("head","glow",aim(f"cyl({n(H*.32)},{n(W*.36)},segs=18)",(X(eye),W*.87,Zc+H*.42),(.5,1,.1)),True)
        if q=="tufts": m.add("head","armor2",f"{fin([(H*.2,0),(-H*.1,H*1.1),(-H*.4,H*.9),(-H*.3,0)],H*.16,H*.05)} | rot(-34,0,0) | move({n(X(.2))},{n(W*.6)},{n(Zc+H*.8)})",True)
        if q=="snoutlong": m.add("head","armor2",horn([(X(.9),0,Zc-H*.02),(X(1.5),0,Zc-H*.2),(X(2.1),0,Zc-H*.9)],H*.26,.4,8,10))
    return "head"

# ================= 脚 =================
def limbp(m,b,A,B,pts,y0,t,c,mat="armor2"):
    L=math.hypot(B[0]-A[0],B[1]-A[1]); u=((B[0]-A[0])/L,(B[1]-A[1])/L); f=(-u[1],u[0]); f=f if f[0]>0 else (-f[0],-f[1])
    m.add(b,mat,plate([(A[0]+u[0]*q+f[0]*p,A[1]+u[1]*q+f[1]*p) for q,p in pts],y0,t,c)); return u
def toes(m,b,P,y,h,kind,s):
    if kind=="hoof":
        m.add(b,"frame",f"{hull([(-s*.5,oct8(s*.4,s*.3)),(s*.4,oct8(s*.4,s*.3))])} | move({n(P[0])},{n(y)},{n(h)})")
        for q in(-.24,.24): m.add(b,"armor2",f"{along((P[0]+s*.12,0),(P[0]+s*.12,1),[(0,crect(-s*.24,s*.24,-s*.62,s*.75,s*.12)),(h*.5,crect(-s*.23,s*.23,-s*.55,s*.6,s*.1)),(h*1.25,crect(-s*.18,s*.18,-s*.42,s*.4,s*.08))],'front',y+s*q)}")
        m.add(b,"steel",f"box({n(s*1.2)},{n(s*.9)},{n(h*.14)},at={tup((P[0]+s*.15,y,h*.05))})")
    elif kind=="pad":
        m.add(b,"frame",f"cone({n(s*1.0)},{n(s*.78)},{n(h*1.1)},segs=14) | move({n(P[0])},{n(y)},{n(h*.55)})"); m.add(b,"rubber",f"cyl({n(s*1.04)},{n(h*.2)},segs=14) | move({n(P[0])},{n(y)},{n(h*.1)})")
        for a in(-42,0,42): m.add(b,"fang",f"{hull([(s*.55,oct8(s*.24,h*.34)),(s*1.1,oct8(s*.24,h*.3)),(s*1.35,oct8(s*.12,h*.1))])} | move(0,0,{n(h*.36)}) | rot(0,0,{a}) | move({n(P[0])},{n(y)},0)")
        m.add(b,"armor",along((P[0],0),(P[0],1),[(h*.6,crect(-s*.85,s*.85,-s*.85,s*.9,s*.35)),(h*.85,crect(-s*.98,s*.98,-s*.95,s*1.0,s*.38)),(h*1.5,crect(-s*.7,s*.7,-s*.7,s*.75,s*.28))],"front",y))
    elif kind in("paw","claw"): # 甲の低い厚底の足。太い趾ブロックと短い爪
        big=kind=="paw"; K=3 if not big else 4; s*=1.0 if big else 1.12; w0=s*(1.62 if big else 1.3); mv=f" | move({n(P[0])},{n(y)},0)"
        m.add(b,"rubber",f"{hull([(-s*1.35,crect(-w0*.62,w0*.62,0,h*.26,h*.08)),(-s*1.1,crect(-w0*.74,w0*.74,0,h*.3,h*.08)),(s*1.6,crect(-w0*.96,w0*.96,0,h*.26,h*.08))])}{mv}")
        m.add(b,"frame",f"{hull([(-s*.75,crect(-w0*.5,w0*.5,h*.4,h*1.5,s*.2)),(s*.7,crect(-w0*.62,w0*.62,h*.4,h*1.3,s*.2))])}{mv}")
        m.add(b,"armor",f"{hull([(-s*1.4,crect(-w0*.5,w0*.5,h*.24,h*.8,s*.18)),(-s*1.05,crect(-w0*.72,w0*.72,h*.2,h*1.2,s*.26)),(-s*.5,crect(-w0*.74,w0*.74,h*.2,h*1.05,s*.26))])}{mv}")
        m.add(b,"armor",f"{hull([(s*.0,crect(-w0*.74,w0*.74,h*.5,h*1.55,s*.28)),(s*.5,crect(-w0*.88,w0*.88,h*.3,h*1.62,s*.34)),(s*1.25,crect(-w0*.92,w0*.92,h*.24,h*1.2,s*.3)),(s*1.45,crect(-w0*.84,w0*.84,h*.28,h*.98,s*.24))])}{mv}")
        m.add(b,"rubber",f"union([{','.join(f'box({n(s*.07)},{n(w0*1.1)},{n(h*.1)}) | move({n(s*(.62+.2*i))},0,{n(h*(1.6-.12*i))})' for i in range(3))}]) | rot(0,0,0){mv}")
        for i in range(K):
            q=(i-(K-1)/2)/((K-1)/2); w=w0*.92/K; mid=1-.12*abs(q); r=f" | rot(0,0,{n(q*7)}) | move({n(P[0])},{n(y+q*(w0*.9-w))},0)"
            m.add(b,"armor",f"{hull([(s*1.3,crect(-w*.8,w*.8,h*.2,h*.95,w*.3)),(s*1.5,crect(-w*.93,w*.93,h*.1,h*1.12*mid,w*.36)),(s*2.15*mid,crect(-w*.9,w*.9,h*.06,h*.86*mid,w*.34)),(s*2.42*mid,crect(-w*.66,w*.66,h*.1,h*.5,w*.24))])}{r}")
            m.add(b,"fang",f"{hull([(s*2.2*mid,crect(-w*.5,w*.5,h*.1,h*.56,w*.16)),(s*2.6*mid,crect(-w*.42,w*.42,h*.04,h*.36,w*.14)),(s*2.86*mid,crect(-w*.16,w*.16,0,h*.1,w*.05))])}{r}")
    elif kind=="stomp": # 大型: 履板つきの踏破脚
        R=s*1.42; O=lambda k:[(R*k*math.cos(math.pi/8+a*math.pi/4),R*k*math.sin(math.pi/8+a*math.pi/4)) for a in range(8)]; mv=f"move({n(P[0]+s*.12)},{n(y)},0)"
        m.add(b,"rubber",f"loft([(0,{lst(O(1.0))}),({n(h*.22)},{lst(O(1.04))})]) | cut(union([{','.join(f'box({n(R*3)},{n(R*.09)},{n(h*.16)}) | move(0,{n(R*k)},0)' for k in(-.6,-.2,.2,.6))}])) | {mv}"); m.add(b,"frame",f"loft([({n(h*.2)},{lst(O(.95))}),({n(h*1.15)},{lst(O(.68))})]) | {mv}")
        m.add(b,"armor2",f"loft([({n(h*.26)},{lst(O(1.1))}),({n(h*.42)},{lst(O(1.16))}),({n(h*.72)},{lst(O(1.04))}),({n(h*.78)},{lst(O(.9))})]) | {mv}"); m.add(b,"armor",f"loft([({n(h*.8)},{lst(O(.86))}),({n(h*.94)},{lst(O(.98))}),({n(h*1.45)},{lst(O(.76))}),({n(h*1.55)},{lst(O(.6))})]) | {mv}")
        for a in(-52,-18,18,52): # 前面の大爪ブロック
            r=f" | rot(0,0,{a}) | {mv}"; m.add(b,"armor",f"{hull([(R*.72,crect(-R*.2,R*.2,h*.2,h*.98,R*.07)),(R*.95,crect(-R*.25,R*.25,h*.1,h*1.02,R*.08)),(R*1.22,crect(-R*.22,R*.22,h*.06,h*.72,R*.07))])}{r}"); m.add(b,"fang",f"{hull([(R*1.14,crect(-R*.19,R*.19,0,h*.6,R*.05)),(R*1.36,crect(-R*.17,R*.17,0,h*.42,R*.05)),(R*1.52,crect(-R*.09,R*.09,0,h*.12,R*.02))])}{r}"); m.add(b,"steel",f"cyl({n(R*.07)},{n(h*.14)},segs=6) | move({n(R*.92)},0,{n(h*1.04)}){r}")
        for a in(100,180,260): c,q=math.cos(math.radians(a)),math.sin(math.radians(a)); m.add(b,"steel",rod((P[0]+s*.12+c*R*1.02,y+q*R*1.02,h*.5),(P[0]+s*.1+c*R*.6,y+q*R*.6,h*1.7),R*.075,8)); m.add(b,"armorS",f"{hull([(R*.95,crect(-R*.24,R*.24,h*.12,h*.7,R*.07)),(R*1.26,crect(-R*.18,R*.18,h*.04,h*.42,R*.05))])} | rot(0,0,{a}) | {mv}")
    elif kind=="rap": # 大型獣脚類: 節くれ立った三趾
        for i,q in enumerate((-1,0,1)):
            w=s*.62; k=1.12 if q==0 else .95; r=f" | rot(0,0,{q*17}) | move({n(P[0])},{n(y+q*s*.85)},0)"
            m.add(b,"frame",f"{hull([(-s*.4,crect(-w*.7,w*.7,h*.3,h*1.05,w*.2)),(s*3.4*k,crect(-w*.55,w*.55,h*.1,h*.5,w*.2))])}{r}")
            for a,c_,z_,ww in((.0,1.15,1.55,1.05),(1.25,2.2,1.2,.98),(2.3,3.05,.95,.88)): m.add(b,"armor" if a!=1.25 else "armor2",f"{hull([(s*a*k,crect(-w*ww*.8,w*ww*.8,h*.14,h*z_*.72,w*.26)),(s*(a+.22)*k,crect(-w*ww,w*ww,h*.08,h*z_,w*.36)),(s*(c_-.2)*k,crect(-w*ww*.96,w*ww*.96,h*.06,h*z_*.86,w*.34)),(s*c_*k,crect(-w*ww*.72,w*ww*.72,h*.12,h*z_*.55,w*.24))])}{r}"); m.add(b,"steel",f"cyl({n(w*.2)},{n(w*ww*2.12)},segs=6,axis=y) | move({n(s*(a+c_)/2*k)},0,{n(h*z_*.5)}){r}")
            m.add(b,"fang",f"{horn([(s*2.95*k,0,h*.5),(s*3.9*k,0,h*.95),(s*4.5*k,0,h*.02)],w*.52,.05,8,10)}{r}")
        m.add(b,"armor2",f"{hull([(-s*.9,crect(-s*.7,s*.7,h*.6,h*1.4,s*.25)),(-s*.4,crect(-s*1.15,s*1.15,h*.5,h*1.85,s*.35)),(s*.5,crect(-s*1.2,s*1.2,h*.6,h*1.7,s*.35)),(s*.8,crect(-s*.8,s*.8,h*.7,h*1.3,s*.25))])} | move({n(P[0])},{n(y)},0)"); m.add(b,"fang",horn([(P[0]-s*.5,y,h*.8),(P[0]-s*1.7,y,h*.9),(P[0]-s*2.0,y,h*.03)],s*.34,.06,8,8)); m.add(b,"rubber",f"box({n(s*2.6)},{n(s*2.1)},{n(h*.2)},at={tup((P[0]+s*.8,y,h*.12))})")
    else:
        K=3; l=s*4.2
        for i in range(K):
            q=i-(K-1)/2; a=q*(7 if K==4 else 15); w=s*(.34 if K==4 else .52); r=f" | rot(0,0,{n(a)}) | move({n(P[0])},{n(y+q*s*(.72 if K==4 else .9))},0)"
            m.add(b,"armor",f"{hull([(-s*.5,crect(-w*.9,w*.9,h*.35,h*1.1,w*.3)),(s*.05,crect(-w,w,h*.12,h*1.35,w*.35)),(l*.55,crect(-w,w,h*.08,h*.95,w*.3)),(l*.68,crect(-w*.7,w*.7,h*.12,h*.7,w*.2))])}{r}")
            m.add(b,"fang",f"{hull([(l*.6,crect(-w*.6,w*.6,h*.12,h*.66,w*.2)),(l*.82,crect(-w*.45,w*.45,h*.05,h*.42,w*.14)),(l*1.08,crect(-w*.1,w*.1,0,h*.08,w*.03))])}{r}")
        m.add(b,"rubber",f"box({n(l*.6)},{n(s*1.9)},{n(h*.26)},at={tup((P[0]+l*.12,y,h*.15))})")
def bulge(poly,y0,t,q=.80):
    """外へふくらむ厚板 (xz輪郭)。中央へ向けて段階的に絞る"""
    poly=ccw(poly); cx=sum(p[0] for p in poly)/len(poly); cz=sum(p[1] for p in poly)/len(poly); K=lambda k:[(cx+(x-cx)*k,cz+(z-cz)*k) for x,z in poly]
    return f"loft([(0,{lst(K(.95))}),({n(t*.3)},{lst(K(1))}),({n(t*.72)},{lst(K(.93))}),({n(t)},{lst(K(q))})]) | rot(90,0,0) | scale(1,-1,1) | move(0,{n(y0)},0)"
def mount(m,pfx,thigh,par,P,y,r,mat="armor"):
    """旋回座(胴側)と、腿の動きに半分だけ追従する肩覆い"""
    X,Z=P; mv=lambda yy:f" | rot(90,0,0) | move({n(X)},{n(yy)},{n(Z)})"; f=1 if "fore" in pfx or "arm" in pfx else -1
    m.add(par,"frame",f"cone({n(r*1.02)},{n(r*1.34)},{n(r*1.5)},segs=20){mv(y-r*1.25)}"); m.add(par,"steel",bolts(P,r*1.2,8,r*.07,y-r*.52,r*.1))
    b=f"cow{pfx}_l"; m.bone(b,P,par,y); m.add(b,"frame",f"cyl({n(r*1.12)},{n(r*1.3)},segs=22,axis=y,at={tup((X,y+r*.1,Z))})")
    pt=lambda L:[(X+f*r*a,Z+r*c) for a,c in L]
    m.add(b,mat,bulge(pt([(-1.35,.1),(-1.2,1.0),(-.45,1.55),(.55,1.5),(1.25,.85),(1.38,.0),(.8,-.5),(-.8,-.45)]),y+r*.5,r*.78))
    m.add(b,"armor2",f"{hull([(-r*1.1,crect(-r*.9,r*.6,-r*.12,r*.14,r*.1)),(-r*.6,crect(-r*1.0,r*.75,-r*.12,r*.3,r*.16)),(r*.7,crect(-r*1.0,r*.75,-r*.12,r*.28,r*.16)),(r*1.15,crect(-r*.85,r*.6,-r*.12,r*.1,r*.1))])} | rot(0,{n(f*4)},0) | move({n(X+f*r*.03)},{n(y)},{n(Z+r*1.36)})")
    m.add(b,"rubber",slits((X-f*r*.62,y+r*1.24,Z+r*.82),r*.62,r*.5,4,r*.12,0,f*14)); m.add(b,"steel",f"cyl({n(r*.07)},{n(r*.1)},segs=6,axis=y,at={lst([(X+f*r*q,y+r*1.2,Z+r*v) for q,v in((.55,1.05),(.95,.45))])})")
    m.rig.setdefault("cow",{}).update({thigh:b,thigh[:-2]+"_r":b[:-2]+"_r"})
def leg3(m,pfx,par,y,J,R,foot,detail=1,front=False):
    P0,P1,P2,P3=J; b=[f"{pfx}{i}_l" for i in range(1,5)]
    for i in range(4): m.bone(b[i],J[i],par if i==0 else b[i-1],y)
    r0,r1,r2,r3=R; ln=lambda a,c:math.hypot(c[0]-a[0],c[1]-a[1]); L1,L2,L3=ln(P0,P1),ln(P1,P2),ln(P2,P3)
    m.limb(b[0],P0,P1,y,r0*.62,r1*.7); m.limb(b[1],P1,P2,y,r1*.72,r2*.75); m.limb(b[2],P2,P3,y,r2*.75,r3*.8)
    mount(m,pfx,b[0],par,P0,y,r0); e=1 if front else -1; t_=(P0[0]+(P1[0]-P0[0])*.5,P0[1]+(P1[1]-P0[1])*.5); m.piston(par,(P0[0]+e*r0*1.5,y-r0*.5,P0[1]+r0*.35),b[0],(t_[0]+e*r0*.72,y-r0*.3,t_[1]),r0*.15)
    m.joint(b[0],P0,y,r0,r0*.8,big=True); m.joint(b[1],P1,y,r1*1.05,r1*.98); m.joint(b[2],P2,y,r2*.95,r2*.95)
    m.shell(b[0],"armor",P0,P1,y,[(L1*.03,-r0*1.12,r0*1.02,-r0*.26,r0*.88),(L1*.42,-r0*1.1,r0*1.08,-r0*.3,r0*.96),(L1*.9,-r0*.66,r0*.7,-r0*.24,r0*.78)],r0*.14)
    an=math.degrees(math.atan2(P1[0]-P0[0],P0[1]-P1[1])); c_=(P0[0]+(P1[0]-P0[0])*.66,P0[1]+(P1[1]-P0[1])*.66); m.add(b[0],"rubber",slits((c_[0],y+r0*.86,c_[1]),r0*.8,L1*.2,4,r0*.12,0,0,-an))
    m.shell(b[1],"armor",P1,P2,y,[(L2*.1,-r1*.88,r1*.98,-r1*.5,r1*.94),(L2*.45,-r1*.96,r1*.8,-r1*.5,r1*.94),(L2*.88,-r2*.74,r2*.74,-r2*.6,r2*.84)],r1*.16)
    if not front: m.add(b[1],"armor",along(P1,P2,[(-r1*.7,crect(-r1*.32,r1*.38,r1*.6,r1*.95,r1*.1)),(-r1*.3,crect(-r1*.65,r1*.7,r1*.56,r1*1.4,r1*.2)),(L2*.32,crect(-r1*.55,r1*.6,r1*.75,r1*1.3,r1*.18)),(L2*.45,crect(-r1*.25,r1*.3,r1*.75,r1,r1*.08))],"front",y))
    else: 
        q=r1; m.add(b[1],"armor2",fin([(P1[0]-q*.35,P1[1]+q*.5),(P1[0]-q*2,P1[1]+q*1.2),(P1[0]-q,P1[1]-q*1.3),(P1[0]-q*.0,P1[1]-q*1.5)],q*.4,q*.12,y=y))
    m.shell(b[2],"frame2",P2,P3,y,[(L3*.14,-r2*.6,r2*.66,-r2*.6,r2*.7),(L3*.9,-r2*.56,r2*.66,-r2*.6,r2*.72)],r2*.16)
    if foot!="hoof": m.shell(b[2],"armor",P2,P3,y,[(L3*.3,r2*.3,r2*.98,-r2*.55,r2*.66),(L3*.55,r2*.3,r2*1.1,-r2*.66,r2*.78),(L3*.86,r2*.3,r2*.9,-r2*.5,r2*.6)],r2*.14)
    zz=[(P2[0]-r2*.5,y+r2*.2,P2[1]-L3*.05),(P2[0]-r2*2.0,y+r2*.4,P2[1]-L3*.2),(P3[0]-r2*2.1,y+r2*.4,P3[1]+L3*.3),(P3[0]-r2*.4,y+r2*.2,P3[1]+L3*.12)]; m.hose(b[2],zz,r2*.24)
    toes(m,b[3],P3,y,P3[1],foot,r3)
    mid=lambda A,B,t,o:(A[0]+(B[0]-A[0])*t+o,A[1]+(B[1]-A[1])*t)
    bk=-1 if not front else 1; q0=mid(P0,P1,.62,bk*r0*.78); q1=mid(P1,P2,.42,bk*r1*.95)
    m.piston(b[0],(q0[0],y+r0*.62,q0[1]),b[1],(q1[0],y+r1*.8,q1[1]),r1*.2)
    if detail: m.piston(b[0],(q0[0],y-r0*.1,q0[1]),b[1],(q1[0],y-r1*.2,q1[1]),r1*.19)
    q2=mid(P2,P3,.16,r2*.9); q3=mid(P2,P3,.86,r2*.95); m.piston(b[2],(q2[0],y+r2*.35,q2[1]),b[3],(q3[0],y+r2*.35,q3[1]),r2*.16); m.piston(b[2],(q2[0],y-r2*.35,q2[1]),b[3],(q3[0],y-r2*.35,q3[1]),r2*.16)
    a=mid(P0,P1,.0,-r0*.8);c=mid(P0,P1,.7,-r0*.5); run(m,b[0],[(a[0],y+r0*1.0,a[1]),(a[0]-r0*.3,y+r0*1.3,(a[1]*.6+c[1]*.4)),(c[0]-r0*.3,y+r0*1.25,c[1]+r0*.2),(c[0]+r0*.5,y+r0*.95,c[1])],r0*.09)
    if detail and not front:
        a=mid(P1,P2,.3,0); d.exhaust(m,b[1],[(a[0],y+r1*1.0,a[1]-r1*.3),(a[0]-r1*.9,y+r1*1.25,a[1]-r1*.7),(a[0]-r1*1.8,y+r1*1.2,a[1]-r1*.6),(a[0]-r1*2.6,y+r1*1.1,a[1]+r1*.2)],r1*.15)
    decal(m,f"cow{pfx}_l","num",(P0[0]+(.3 if front else -.3)*r0,y+r0*1.28,P0[1]+r0*.95),(0,1,0),r0*.7); p=mid(P1,P2,.5,0); decal(m,b[1],"code",(p[0],y+r1*.96,p[1]),(0,1,0),r1*1.3)
    p=mid(P2,P3,.5,0); decal(m,b[2],"haz",(p[0],y+r2*.86,p[1]),(0,1,0),r2*1.2,-80)
    return [x[:-2] for x in b]
def legs_rig(m,names,front,y): m.rig.setdefault("legs",[]).extend(dict(b=[f"{q}_{s}" for q in names],front=front) for s in "lr")

def seg3(m,b,A,B,r0,r1,mat="armor",core=True):
    """任意方向の肢節"""
    v=tuple(B[i]-A[i] for i in range(3)); L=math.sqrt(sum(c*c for c in v)); o=lambda r,q=.5:oct8(r,r*.86,q)
    L0=lambda rows:"loft(["+",".join(f"({n(z)},{lst(p)})" for z,p in rows)+"])"
    if core: m.add(b,"frame",aim(L0([(0,o(r0*.55)),(L,o(r1*.6))]),A,v)); m.add(b,"frame",f"sphere({n(r0*.92)},segs=10,rings=6,at={tup(A)})")
    m.add(b,mat,aim(L0([(L*.1,o(r0*.72)),(L*.18,o(r0)),(L*.6,o(lerp(r0,r1,.55))),(L*.88,o(r1*.95)),(L*.94,o(r1*.7))]),A,v))
    m.add(b,"steel",aim(f"cyl({n(lerp(r0,r1,.3)*1.12)},{n(L*.05)},segs=12)",V(A,B,.34),v))
def legsp(m,pfx,par,H,K,F,r,foot=False,mat="armor"):
    """外へ張り出す脚 H付根 K膝 F接地点 (3D)"""
    b=[f"{pfx}1_l",f"{pfx}2_l"]; 
    m.bone(b[0],(H[0],H[2]),par,H[1]); m.bone(b[1],(K[0],K[2]),b[0],K[1]); seg3(m,b[0],H,K,r,r*.72,mat)
    T=(F[0],F[1],F[2]+(r*.8 if foot else 0)); seg3(m,b[1],K,T,r*.72,r*(.5 if foot else .26),"armor2" if mat=="armor" else "armor"); u=V(H,K,.5); w=V(K,T,.4)
    m.piston(b[0],(u[0],u[1],u[2]-r*1.05),b[1],(w[0],w[1]-r*.7,w[2]-r*.2),r*.2)
    m.add(b[0],"armor2",f"sphere({n(r*.62)},segs=10,rings=6,at={tup((K[0],K[1],K[2]+r*.35))})"); m.add(b[1],"glow",f"torus({n(r*.6)},{n(r*.09)},segs=14,rings=6) | move({n(K[0])},{n(K[1])},{n(K[2]+r*.62)})")
    names=[f"{pfx}1",f"{pfx}2"]
    if foot:
        m.bone(f"{pfx}3_l",(T[0],T[2]),b[1],T[1]); f3=f"{pfx}3_l"; names.append(f"{pfx}3"); m.add(f3,"frame",f"sphere({n(r*.55)},segs=10,rings=6,at={tup(T)})")
        for a in(-35,-8,19,46): m.add(f3,"armor",f"{hull([(-r*.2,oct8(r*.3,r*.3)),(r*1.2,oct8(r*.24,r*.24))])} | move(0,0,{n(r*.32)}) | rot(0,0,{a}) | move({n(T[0])},{n(T[1])},0)"); m.add(f3,"fang",f"{hull([(r*1.1,oct8(r*.17,r*.18)),(r*1.9,oct8(r*.03,r*.04))])} | move(0,0,{n(r*.2)}) | rot(0,0,{a}) | move({n(T[0])},{n(T[1])},0)")
    else: m.add(b[1],"fang",aim(f"cone({n(r*.27)},{n(r*.02)},{n(r*.9)},segs=8)",V(K,F,1-.45*r/max(.01,math.dist(K,F))),tuple(F[i]-K[i] for i in range(3))))
    m.rig.setdefault("legs",[]).extend(dict(b=[f"{q}_{s}" for q in names],sp=1,tip=[T[0],T[1]*(1 if s=="l" else -1),T[2]]) for s in "lr")

def girder(m,b,A,B,r0,r1,mat="armor",mat2="armor2",spur=0,holes=3):
    """肉抜きした側板2枚+芯材+平行リンク棒+背側の装甲。板は鉛直面内に立つ(局所-x=上)"""
    v=tuple(B[i]-A[i] for i in range(3)); L=math.sqrt(sum(c*c for c in v)); put=lambda mt,e:m.add(b,mt,aim(e,A,v))
    P_=[(-r0*.55,-r0*.1),(r0*.6,0),(r0*.95,L*.16),(r1*.85,L*.86),(r1*.5,L),(-r1*.6,L),(-r1*.95,L*.86),(-r0*1.1,L*.2)]
    hs=[]
    for i in range(holes): t=lerp(.26,.78,(i+.5)/holes); q=lerp(r0,r1,t)*.5; w=L*.42/holes*.5; hs.append(prism([(-q,L*t-w),(q,L*t-w*.6),(q,L*t+w),(-q,L*t+w*.6)],-r0*2,r0*2))
    cutr=f" | cut(union([{','.join(hs)}]))" if holes else ""
    for y in(-1,1): put(mat,f"{prism(P_,y*r0*.36,y*r0*.6)}{cutr}")
    put("frame",f"loft([(0,{lst(oct8(r0*.4,r0*.32))}),({n(L)},{lst(oct8(r1*.42,r1*.36))})])"); put("steel",rod((r0*.98,0,L*.06),(r1*1.05,0,L*.94),min(r0,r1)*.17,8)); put("copper",rod((r0*.62,0,L*.1),(r1*.66,0,L*.9),min(r0,r1)*.12,8))
    put(mat2,f"loft([({n(L*.14)},{lst([(-r0*1.0,-r0*.45),(-r0*1.0,r0*.45),(-r0*1.25,r0*.3),(-r0*1.25,-r0*.3)])}),({n(L*.24)},{lst([(-r0*.75,-r0*.78),(-r0*.75,r0*.78),(-r0*1.5,r0*.4),(-r0*1.5,-r0*.4)])}),({n(L*.74)},{lst([(-r1*.72,-r1*.8),(-r1*.72,r1*.8),(-r1*1.4,r1*.42),(-r1*1.4,-r1*.42)])}),({n(L*.84)},{lst([(-r1*.9,-r1*.4),(-r1*.9,r1*.4),(-r1*1.15,r1*.24),(-r1*1.15,-r1*.24)])})])")
    for i in range(spur): t=lerp(.34,.8,i/max(1,spur-1)); q=lerp(r0,r1,t); put("fang",f"cone({n(q*.3)},{n(q*.02)},{n(q*1.5)},segs=6) | rot(0,-55,0) | move({n(-q*1.85)},0,{n(L*t+q*.4)})")
def disc(m,b,P,ax,r,w,capm="armor2"):
    """車軸つき関節。暗色ハウジング+両端の単色キャップ"""
    m.add(b,"frame",aim(f"cyl({n(r*.86)},{n(w*2)},segs=18)",P,ax))
    for s in(-1,1): d_=tuple(c*s for c in ax); q=tuple(P[i]+d_[i]*w*.92 for i in range(3)); h=w*.5; k=r*.62; m.add(b,"cap",aim(f"revolve({lst([(0,0),(k,0),(k,h*.7),(k*.84,h),(0,h)])},segs=18) | cut(cyl({n(k*.48)},{n(h)},segs=6) | move(0,0,{n(h)}))",q,d_))
def legb(m,pfx,par,H,K,F,r,style="",foot=True):
    """節足の脚: 胴側の旋回座→梁組みの腿→梁組みの脛→二股の爪"""
    b=[f"{pfx}1_l",f"{pfx}2_l"]; m.bone(b[0],(H[0],H[2]),par,H[1]); m.bone(b[1],(K[0],K[2]),b[0],K[1]); T=(F[0],F[1],F[2]+(r*.95 if foot else 0))
    hd=lambda A,B:(lambda x,y:(-y/max(1e-6,math.hypot(x,y)),x/max(1e-6,math.hypot(x,y)),0))(B[0]-A[0],B[1]-A[1]); ax=hd(H,K); o=(K[0]-H[0],K[1]-H[1],0); l=math.hypot(*o[:2]); o=(o[0]/l,o[1]/l,0)
    base=tuple(H[i]-o[i]*r*1.5 for i in range(3)); m.add(par,"frame",aim(f"cone({n(r*2.1)},{n(r*1.5)},{n(r*1.7)},segs=18)",tuple(H[i]-o[i]*r*.95 for i in range(3)),o)); m.add(par,"frame2",aim(f"pipe({n(r*2.15)},{n(r*1.6)},{n(r*.5)},segs=18)",tuple(H[i]-o[i]*r*.95 for i in range(3)),o)); m.add(par,"steel",aim(f"union([{','.join(f'cyl({n(r*.17)},{n(r*.7)},segs=6) | move({n(r*1.86*math.cos(a*math.pi/3))},{n(r*1.86*math.sin(a*math.pi/3))},0)' for a in range(6))}])",tuple(H[i]-o[i]*r*.85 for i in range(3)),o))
    heavy="heavy" in style; k1=1.25 if heavy else 1.05; disc(m,b[0],H,ax,r*(1.75 if "big" in style else 1.3),r*(1.25 if "big" in style else .95)); girder(m,b[0],H,K,r*1.05*k1,r*.74,"frame2","armor",3 if "spur" in style else 0)
    disc(m,b[1],K,ax,r*1.08,r*.86,"armor"); Lk=math.dist(K,T); up=(0,0,1); bent="big" not in style and foot; M=tuple(lerp(K[i],T[i],.5)+(o[i] if i<2 else .35)*Lk*.13 for i in range(3)) if bent else T
    if bent: disc(m,b[1],M,ax,r*.66,r*.6); girder(m,b[1],M,T,r*.6,r*.38,"frame2","frame",0,2)
    girder(m,b[1],K,M,r*.76,r*(.42 if "blade" not in style and not bent else .62),"frame2","armor" if heavy or "jump" in style else "frame",4 if "spur" in style else 0,3 if "blade" not in style else 0)
    u=V(H,K,.42); w=V(K,T,.3); m.piston(b[0],(u[0],u[1],u[2]-r*1.3),b[1],(w[0]-o[0]*r*.9,w[1]-o[1]*r*.9,w[2]),r*.24); m.piston(par,(H[0]-o[0]*r*.6,H[1]-o[1]*r*.6,H[2]+r*1.9),b[0],(V(H,K,.4)[0],V(H,K,.4)[1],V(H,K,.4)[2]+r*1.25),r*.22)
    a=V(H,K,.06); c=V(H,K,.9); g=V(K,T,.3); m.add(b[0],"rubber",cable([(a[0]+ax[0]*r*.9,a[1]+ax[1]*r*.9,a[2]),(u[0]+ax[0]*r*1.25,u[1]+ax[1]*r*1.25,u[2]-r*.3),(c[0]+ax[0]*r*1.0,c[1]+ax[1]*r*1.0,c[2])],r*.13,8))
    names=[f"{pfx}1",f"{pfx}2"]
    if foot:
        f3=f"{pfx}3_l"; m.bone(f3,(T[0],T[2]),b[1],T[1]); names.append(f"{pfx}3"); yw=math.degrees(math.atan2(o[1],o[0])); m.add(f3,"frame",f"sphere({n(r*.62)},segs=12,rings=8,at={tup(T)})"); m.add(f3,"steel",aim(f"cyl({n(r*.34)},{n(r*1.5)},segs=10)",T,ax)); m.add(f3,"armor" if "big" in style else "frame2",f"{hull([(-r*.7,crect(-r*.5,r*.5,r*.35,r*1.3,r*.2)),(r*.5,crect(-r*.62,r*.62,r*.3,r*1.45,r*.22)),(r*1.0,crect(-r*.4,r*.4,r*.3,r*1.0,r*.14))])} | rot(0,0,{n(yw)}) | move({n(T[0])},{n(T[1])},0)")
        for q,l_ in((-26,2.5),(26,2.5),(180,1.7)): m.add(f3,"steel",f"{horn([(r*.5,0,r*.62),(r*l_*.55,0,r*.95),(r*l_*.86,0,r*.02)],r*.32,.08,6,8)} | rot(0,0,{n(yw+q)}) | move({n(T[0])},{n(T[1])},0)")
    else: 
        for q in(-.16,.16): m.add(b[1],"fang",aim(f"cone({n(r*.3)},{n(r*.03)},{n(r*1.9)},segs=8) | rot(0,{n(-q*90)},0)",tuple(T[i]+(T[i]-K[i])/max(.01,math.dist(T,K))*-r*.35 for i in range(3)),tuple(T[i]-K[i] for i in range(3))))
    m.rig.setdefault("legs",[]).extend(dict(b=[f"{q}_{s}" for q in names],sp=1,tip=[T[0],T[1]*(1 if s=="l" else -1),T[2]]) for s in "lr")
def canopy(m,b,x0,x1,z,W,H,bars=3):
    """操縦席: 透明風防+枠+座席"""
    R=[(0,.5,.3),(.2,.86,.8),(.5,1,1),(.8,.8,.74),(1,.42,.2)]; S=lambda k:hull([(lerp(x0,x1,t),[(W*w*k,z),(W*w*.8*k,z+H*h*.62*k),(W*w*.36*k,z+H*h*k),(-W*w*.36*k,z+H*h*k),(-W*w*.8*k,z+H*h*.62*k),(-W*w*k,z)]) for t,w,h in R])
    m.add(b,"film",S(1)); m.add(b,"frame",hull([(lerp(x0,x1,.04),crect(-W*.6,W*.6,z-H*.12,z+H*.06,H*.04)),(lerp(x0,x1,.96),crect(-W*.5,W*.5,z-H*.12,z+H*.06,H*.04))]))
    for i in range(bars): t=lerp(.22,.8,i/max(1,bars-1)); w,h=interp([(a,c,e) for a,c,e in R],t); x=lerp(x0,x1,t); m.add(b,"steel",f"tube({lst([(x,W*w*1.01,z),(x,W*w*.82,z+H*h*.63),(x,W*w*.37,z+H*h*1.01),(x,-W*w*.37,z+H*h*1.01),(x,-W*w*.82,z+H*h*.63),(x,-W*w*1.01,z)])},r={n(H*.035)})")
    xc=lerp(x0,x1,.42); m.add(b,"armor2",f"box({n((x1-x0)*.12)},{n(W*.6)},{n(H*.6)}) | rot(0,-14,0) | move({n(xc-(x1-x0)*.1)},0,{n(z+H*.34)})"); m.add(b,"armor2",f"box({n((x1-x0)*.3)},{n(W*.6)},{n(H*.12)}) | move({n(xc)},0,{n(z+H*.12)})"); m.add(b,"glow",f"box({n((x1-x0)*.04)},{n(W*.7)},{n(H*.18)}) | move({n(lerp(x0,x1,.74))},0,{n(z+H*.2)})")
def tailc(m,P,Q,r0,r1,N,par,build_tail,spike=None,sag=0,pipes=1):
    J=[(lerp(P[0],Q[0],(i/N)**.94),lerp(P[1],Q[1],i/N)+sag*math.sin(math.pi*i/N)) for i in range(N+1)]; e=build_tail(m,J,r0,r1,par,spike=spike)
    if pipes: d.tailpipes(m,J,r0,r1,min(N-1,4),r0*.09)
    m.rig["tail"]=[f"tail{i}" for i in range(1,N+1)]; decal(m,"tail1","code",((J[0][0]+J[1][0])/2,r0*.95,(J[0][1]+J[1][1])/2+r0*.1),(0,1,0),r0*1.3); decal(m,f"tail{min(3,N)}","haz",((J[min(3,N)][0]+J[min(3,N)-1][0])/2,r0*.7,J[min(3,N)][1]+r0*.05),(0,1,0),r0*.9)
    return e,J
def tip(m,e,Q,r,kind):
    x,z=Q
    if kind=="blade": m.add(e,"fang",fin([(x+r,z+r*.5),(x-r*.4,z+r*2),(x-r*7,z+r*1.2),(x-r*.6,z-r*.6)],r*.7,r*.2))
    if kind=="club":
        m.add(e,"steel",f"icosphere({n(r*2.2)},1) | scale(1.2,1.25,.8) | move({n(x-r*1.6)},0,{n(z)})")
        for a in(0,60,120,180,240,300): c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); m.add(e,"fang",aim(f"cone({n(r*.6)},{n(r*.05)},{n(r*1.8)},segs=6)",(x-r*1.6+c*r*2.9,s*r*3,z),(c,s,.12)))
    if kind=="thago":
        for dx in(0,2.2): m.add(e,"fang",horn([(x-r*dx+r,r*.5,z),(x-r*dx-r,r*3.4,z+r*2),(x-r*dx-r*3.4,r*4.6,z+r*3.4)],r*.62,.06,8,8),True)
    if kind=="tuft":
        for s in(-1,0,1): m.add(e,"armor2" if s==0 else "armor",f"{fin([(r,r*.4),(-r*.6,r*1.5),(-r*6,r*.4),(-r*.8,-r)],r*.5,r*.18)} | rot({s*40},0,{s*9}) | move({n(x)},{n(s*r*.3)},{n(z)})")
    if kind=="bush":
        for i in range(4):
            for s in(-1,0,1): m.add(e,"armor2" if (i+s)%2 else "armor",f"{fin([(r*1.5,0),(-r*1.2,r*2.6),(-r*5,r*1.5),(-r*1.2,-r*.4)],r*.7,r*.22)} | rot({s*42+(180 if i%2 else 0)},0,0) | move({n(x+r*(4.5-i*2.4))},0,{n(z)})")
    if kind=="fan":
        for i in range(7): a=-54+18*i; m.add(e,"armor2" if i%2 else "armor",f"{flat([(0,-r*.35),(0,r*.35),(-r*6,r*1.0),(-r*7,0),(-r*6,-r*1.0)],0,r*.3)} | rot(0,8,{a}) | move({n(x+r*.5)},0,{n(z)})")
EYE={**{i:"mono" for i in "pachy ankylo boar rhino bear mouse arma crow bat tortoise python sperm proto elephant beetle crab bee roo quetz brachio".split()},**{i:"visor" for i in "raptor carno theri galli diplo iguano cheetah panther hyena wolverine bull giraffe porc falcon terror ptera croc komodo cobra shark marlin mosa stag ant scorpion lobster stego saber mantis plesio centi".split()}}
Q_=dict(
 cat=[(-.3,.5,.55,.5),(-.08,.9,.85,.72),(.3,.86,.8,.62),(.7,1.05,.98,1.0),(1.05,.95,.98,1.0),(1.26,.55,.7,.6)],
 lean=[(-.3,.45,.5,.45),(-.08,.85,.85,.7),(.35,.72,.7,.42),(.72,1.0,.95,1.0),(1.05,.92,.98,1.0),(1.26,.5,.7,.55)],
 barrel=[(-.32,.45,.55,.5),(-.08,.88,.9,.85),(.35,1.08,1.05,1.1),(.75,1.02,1.0,1.08),(1.05,.88,.88,.9),(1.28,.52,.6,.55)],
 hump=[(-.32,.4,.4,.45),(-.08,.8,.7,.8),(.35,.92,.9,1.0),(.8,1.08,1.45,1.12),(1.05,1.0,1.3,1.0),(1.28,.55,.7,.6)],
 arch=[(-.32,.42,.4,.5),(-.08,.92,.95,.85),(.3,1.05,1.3,1.05),(.7,.98,1.1,1.0),(1.05,.8,.75,.8),(1.28,.45,.45,.5)])
FOOT={"digit":0,"mid":.5,"col":1}

# 胴の前後長(腰-肩)の補正。既定0.8
LEN=dict(lion=0.77,tiger=0.77,cheetah=0.83,saber=0.79,panther=0.78,hippo=0.79,rhino=0.79,elephant=0.85,mammoth=0.99,bear=0.77,horse=0.77,bull=0.79,bison=0.81,brachio=0.91,diplo=0.91,amarga=0.89,stego=0.89,ankylo=0.89,gorilla=1.01,baboon=0.91,wolverine=0.91,mouse=0.95,arma=1.00,porc=0.97,rabbit=0.97,giraffe=0.91,anteater=0.91)
def quad(m,T,L,H,Hs=None,W=.45,D=.5,shape="cat",col=0,foot="claw",lr=.24,nk=(.8,.7,.28,.22,2),bend=0,mane=0,hd=(1.2,.29,.36,"wolf","ears"),teeth_=1,eye=.42,tl=(1.7,-.3,.2,.12,5),tipk=None,spike=None,k="fan ex scoop rad pipe",cls=None,ph=None,extra=None):
    """四足。nk=(前方長,上昇,太さ0,太さ1,節数) tl=(長さ,高低差,太さ0,太さ1,節数)"""
    wj=m.name!="mammoth"; L*=LEN.get(m.name,.85); lr*=1.24 if wj else 1.1
    Hs=Hs or H*.96; x0,x1=-L/2,L/2; lz=lambda u:lerp(H+D*.08,Hs+D*.2,u); g0,g1=.25,.25+max(.23,min(.31,D*.52/L)); m.bone("root",(lerp(x0,x1,(g0+g1)/2),lz((g0+g1)/2)))
    if wj: m.bone("hips",(lerp(x0,x1,g0+.03),lz(g0)),"root"); m.bone("chest",(lerp(x0,x1,g1-.03),lz(g1)),"root")
    else: m.bone("hips",(-L*.22,H+D*.1),"root"); m.bone("chest",(L*.14,Hs+D*.1),"root")
    B=Torso(m,(x0,H+D*.08),(x1,Hs+D*.2),W,D,Q_[shape],[("hips",-.3,g0),("root",g0,g1),("chest",g1,1.26)] if wj else [("hips",-.3,.3),("root",.3,.62),("chest",.62,1.26)],7,waist=wj)
    if wj: waistj(m,B)
    # 胸前装甲
    r=[]
    for u,k2 in((.7,.8),(1.1,.82),(1.34,.5)): w,tp,bt,zc=B.at(u); r.append((B.x(u),sec(w*k2,w*k2*.6,zc-(zc-bt)*.1,zc-(zc-bt)*.4,zc-(zc-bt)*.8,zc-(zc-bt)*1.12,w*k2*.4)))
    m.add("chest","armor",hull(r)); w,tp,bt,zc=B.at(1.26); m.add("chest","glow",f"{hull([(B.x(1.3),oct8(w*.26,D*.16)),(B.x(1.3)+D*.1,oct8(w*.2,D*.12))])} | move(0,0,{n(zc-(zc-bt)*.5)})")
    kit(m,B,k); hoses(m,B)
    y=W*.86+lr*.12; g=lambda a,b:lerp(a,b,col); R=[lr,lr*g(.68,.66),lr*g(.5,.54),lr*g(.4,.46)]
    J=[(x0+H*g(dx,cx),H*g(z,cz)) for dx,cx,z,cz in((0,0,1,1),(.222,.184,.667,.633),(-.12,-.049,.39,.347),(-.031,.02,.08,.122))]
    h=leg3(m,"hind","hips",y,J,R,foot); legs_rig(m,h,False,y)
    J=[(x1+Hs*g(dx,cx),Hs*g(z,cz)) for dx,cx,z,cz in((0,0,1,1),(-.129,-.15,.676,.67),(-.024,-.024,.324,.36),(.005,.005,.086,.14))]
    h=leg3(m,"fore","chest",y*1.02,J,[q*.96 for q in R],foot,1,True); legs_rig(m,h,True,y)
    w,tp,bt,zc=B.at(1.22); P=(B.x(1.16),zc+D*.12); ln,up,r0,r1,N=nk; Qn=(P[0]+ln,P[1]+up); e=neck(m,P,Qn,r0,r1,N,"chest",bend,mane)
    m.rig["neck"]=[f"neck{i}" for i in range(1,N+1)]
    m.piston("chest",(P[0]-D*.05,r0*1.0,P[1]-r0*.7),"neck2" if N>1 else "neck1",(lerp(P[0],Qn[0],min(.75,1.5/N)),r0*.95,lerp(P[1],Qn[1],min(.75,1.5/N))-r0*.55),r0*.13)
    head(m,Qn,e,hd[0],hd[1],hd[2],hd[3],hd[4],teeth_,eye)
    Pt=(B.x(-.24),B.at(-.24)[3]+D*.12)
    if tl[0]:
        N=tl[4]; Qt=(Pt[0]-tl[0],Pt[1]+tl[1]); e,Jt=tailc(m,Pt,Qt,tl[2],tl[3],N,"hips",T,spike); m.piston("hips",(Pt[0]+D*.3,tl[2]*1.05,Pt[1]),"tail2" if N>1 else "tail1",(lerp(Jt[1][0],Jt[min(2,N)][0],.4),tl[2]*.85,Jt[1][1]),tl[2]*.12)
        if tipk: tip(m,e,Qt,tl[3],tipk)
    if not wj: m.piston("root",(B.x(.34),W*.82,B.at(.34)[3]-D*.45),"hips",(B.x(.08),W*.8,B.at(.1)[3]-D*.4),D*.055)
    if not wj: m.piston("root",(B.x(.58),W*.82,B.at(.58)[3]-D*.5),"chest",(B.x(.8),W*.8,B.at(.8)[3]-D*.5),D*.055)
    if extra: extra(m,B)
    m.rig.update(cls=cls or("heavy" if col>.6 else "digit"),arms=[],h=max(Qn[1]+hd[2],H+D)*1.0,cx=(Qn[0]+hd[0]+Pt[0]-tl[0])/2*.8,ref=H); 
    if ph: m.rig["ph"]=ph
    if wj: m.rig["waist"]=1
    return B

def biped(m,T,H,L,W,D,up=.1,lr=None,foot="big",nk=(1.0,1.1,.5,.4,2),bend=0,mane=0,hd=(2.0,.5,.7,"theropod",""),teeth_=1,eye=.42,tl=(5,.2,.5,.14,7),tipk="blade",spike=None,arm=.8,k="fan ex2 scoop rad pipe",wing=0,ph=None,extra=None,plume=0):
    lr=(lr or H*.125)*1.2; m.bone("root",(0,H+D*.05)); m.bone("chest",(L*.32,H+D*.1+up*.3),"root")
    B=Torso(m,(0,H+D*.12),(L,H+D*.12+up),W,D,[(-.32,.5,.6,.5),(-.1,.88,.95,.8),(.25,.96,1.0,.85),(.62,1.06,1.1,1.05),(.88,.9,1.05,.95),(1.04,.6,.85,.55)],[("root",-.32,.32),("chest",.32,1.04)],6)
    r=[]
    for u,q in((.55,.8),(.9,.84),(1.08,.5)): w,tp,bt,zc=B.at(u); r.append((B.x(u),sec(w*q,w*q*.6,zc-(zc-bt)*.1,zc-(zc-bt)*.4,zc-(zc-bt)*.8,zc-(zc-bt)*1.12,w*q*.4)))
    m.add("chest","armor",hull(r)); kit(m,B,k,(-.15,.95))
    y=W*.92; R=[lr,lr*.7,lr*.52,lr*.37]; J=[(H*a,H*b) for a,b in((0,1),(.243,.671),(-.1,.349),(.029,.086))]; h=leg3(m,"leg","root",y,J,R,foot); legs_rig(m,h,False,y)
    P=(B.x(.95),B.at(.95)[3]+D*.3); ln,u2,r0,r1,N=nk; Qn=(P[0]+ln,P[1]+u2); e=neck(m,P,Qn,r0,r1,N,"chest",bend,mane); m.rig["neck"]=[f"neck{i}" for i in range(1,N+1)]
    m.piston("chest",(P[0]-D*.05,r0*1.0,P[1]-r0*.75),"neck2" if N>1 else "neck1",(lerp(P[0],Qn[0],min(.75,1.5/N)),r0*.92,lerp(P[1],Qn[1],min(.75,1.5/N))-r0*.55),r0*.12)
    head(m,Qn,e,hd[0],hd[1],hd[2],hd[3],hd[4],teeth_,eye)
    Pt=(B.x(-.26),B.at(-.26)[3]+D*.1); Qt=(Pt[0]-tl[0],Pt[1]+tl[1])
    if tl[0]:
        e,Jt=tailc(m,Pt,Qt,tl[2],tl[3],tl[4],"root",T,spike)
        if tl[4]>1: m.piston("root",(Pt[0]+D*.4,tl[2]*1.0,Pt[1]+D*.2),"tail2",(lerp(Jt[1][0],Jt[2][0],.4),tl[2]*.85,Jt[1][1]+tl[2]*.2),tl[2]*.12)
        if tipk: tip(m,e,Qt,tl[3],tipk)
    if arm:
        a=arm; S=(B.x(.86),W*.86,B.at(.86)[3]-D*.45); E=(S[0]-a*.3,S[1]+a*.12,S[2]-a*.62); F=(E[0]+a*.75,E[1]+a*.02,E[2]-a*.3)
        m.bone("arm1_l",(S[0],S[2]),"chest",S[1]); m.bone("arm2_l",(E[0],E[2]),"arm1_l",E[1]); r_=a*.27; m.add("chest","frame",f"cone({n(r_*1.3)},{n(r_*1.0)},{n(r_*1.6)},segs=16) | rot(-90,0,0) | move({n(S[0])},{n(S[1]-r_*.7)},{n(S[2])})"); m.add("arm1_l","frame",ycyl(r_*.95,r_*1.4,(S[0],S[2]),S[1]+r_*.2,18)); m.add("arm1_l","armor",bulge([(S[0]+r_*q,S[2]+r_*v) for q,v in((-1.2,.1),(-1.0,1.0),(-.2,1.45),(.8,1.2),(1.3,.3),(1.0,-.6),(-.7,-.7))],S[1]+r_*.5,r_*.7)); m.knob("arm1_l",(S[0],S[2]),S[1]+r_*1.2,r_*.48,r_*.3); seg3(m,"arm1_l",S,E,a*.25,a*.17); seg3(m,"arm2_l",E,F,a*.18,a*.12,"frame2")
        for q in(-1,0,1): m.add("arm2_l","fang",horn([(F[0]-a*.05,F[1]+q*a*.08,F[2]),(F[0]+a*.3*max(1,arm*.4),F[1]+q*a*.13,F[2]+a*.02),(F[0]+a*.42*max(1,arm*.6),F[1]+q*a*.14,F[2]-a*.32*max(1,arm*.8))],a*.07,.08,6,8))
        m.rig["arms"]=["arm1_l","arm1_r"]
    if wing:
        a=wing; S=(B.x(.72),W*1.02,B.at(.72)[3]+D*.35); m.bone("arm1_l",(S[0],S[2]),"chest",S[1]); m.rig["arms"]=["arm1_l","arm1_r"]; m.add("arm1_l","frame",f"sphere({n(a*.13)},segs=10,rings=6,at={tup(S)})")
        for i in range(6): m.add("arm1_l","armor2" if i%2 else "armor",f"{plate([(a*.1,a*.08),(-a*.75-i*a*.06,-a*.05),(-a*.95-i*a*.06,-a*.14),(-a*.7,-a*.2),(a*.06,-a*.06)],0,a*.05,a*.015)} | rot(0,{n(10-i*13)},0) | move({n(S[0])},{n(S[1]+i*a*.018)},{n(S[2]-i*a*.05)})")
    if extra: extra(m,B)
    m.rig.setdefault("arms",[]); m.rig.update(cls="biped",h=max(Qn[1]+hd[2],H+D),cx=(Qn[0]+hd[0]+Pt[0]-tl[0])/2*.8,ref=H)
    if ph: m.rig["ph"]=ph
    return B

def crawl(m,T,L,H,W,D,shape="barrel",lr=.2,sp=.9,nk=(.5,.1,.34,.3,1),hd=(1.6,.4,.34,"croc",""),teeth_=1,eye=.24,tl=(3.5,-.3,.4,.08,7),tipk=None,spike=None,k="fan ex rad pipe",shell=0,ph=None,hop=0,extra=None,bend=0):
    """這行: 胴の高さH、脚が横へ張り出す"""
    wj=not shell and not hop and m.name!="dimetro"; L*=.86 if wj else 1; g0=.27; g1=g0+max(.2,min(.28,D*.5/L)); m.bone("root",(L*((g0+g1)/2-.5) if wj else 0,H)); m.bone("hips",(L*(g0-.47) if wj else -L*.25,H),"root"); m.bone("chest",(L*(g1-.53) if wj else L*.2,H),"root")
    B=Torso(m,(-L/2,H),(L/2,H),W,D,Q_[shape],[("hips",-.32,g0),("root",g0,g1),("chest",g1,1.28)] if wj else [("hips",-.32,.25),("root",.25,.7),("chest",.7,1.28)],7,waist=wj)
    if wj: waistj(m,B); m.rig["waist"]=1
    if shell: # 甲羅
        S=shell; r=[]
        for u,q in((-.36,.35),(-.25,.72),(0,.98),(.35,1.08),(.75,1.0),(1.02,.78),(1.14,.42)): r.append((B.x(u),sec(W*1.42*q,W*.75*q,H+D*S*q,H+D*S*.62*q,H+D*.16,H+D*.02,W*1.2*q)))
        m.add("root","armor",hull(r)); 
        for i in range(5):
            u=lerp(-.16,.96,i/4); q=interp([(-.36,.35),(-.25,.72),(0,.98),(.35,1.08),(.75,1.0),(1.02,.78),(1.14,.42)],u)[0]; s=L*.125
            hexa=lambda s:[(s*math.cos(a*math.pi/3),s*1.15*math.sin(a*math.pi/3)) for a in range(6)]
            e=f"loft([(0,{lst(hexa(s))}),({n(s*.25)},{lst(hexa(s))}),({n(s*.4)},{lst(hexa(s*.72))})])"
            m.add("root","armor2",f"{e} | move({n(B.x(u))},0,{n(H+D*S*q-s*.06)})"); m.add("root","glow",f"cyl({n(s*.42)},{n(s*.12)},segs=6) | move({n(B.x(u))},0,{n(H+D*S*q+s*.33)})")
            m.add("root","armor2" if i%2==0 else "armorS",f"{e} | rot(-46,0,0) | move({n(B.x(u))},{n(W*1.08*q)},{n(H+D*S*.8*q-s*.04)})",True)
        import sensors; sensors.lamp(m,"chest",(B.x(1.22),W*.7,H),(1,.12,-.06),D*.12); sensors.spy(m,"root",(B.x(.88),W*1.12,H+D*S*.5),(.6,1,.6),D*.26); sensors.mast(m,"root",(B.x(-.14),0,H+D*S*.85),D*1.0)
        arms.put(m,"can","root",(B.x(.62),0,H+D*S*1.06),D*1.0); arms.put(m,"mis","root",(B.x(.1),0,H+D*S*1.03),D*.75)
        decal(m,"root","num",(B.x(.3),W*1.5,H+D*S*.5),(0,1,.3),L*.2); decal(m,"root","haz",(B.x(.62),W*1.48,H+D*S*.42),(0,1,.3),L*.2); d.exhaust(m,"root",[(B.x(-.1),W*.5,H+D*S*.8),(B.x(-.1),W*.55,H+D*S*1.35),(B.x(-.3),W*.55,H+D*S*1.25),(B.x(-.45),W*.55,H+D*S*1.4)],D*.09)
    else: kit(m,B,k)
    f=sp; z=H-D*.1
    for nm,par,u,dx,q in(("hind","hips",0,-.35,1),("fore","chest",1,.3,.94)):
        x=B.x(u); y=W*.86; a=lr*q; legb(m,nm,par,(x,y,z),(x+dx*f*.25*(1 if nm=="fore" else .2)+(f*.35 if nm=="hind" else -f*.1),y+f*.72*q,z+f*(.22+hop)),(x+dx*f*.55,y+f*1.0*q,0),a*1.05,"heavy big")
    w,tp,bt,zc=B.at(1.2); P=(B.x(1.16),zc+D*.05); ln,up,r0,r1,N=nk; Qn=(P[0]+ln,P[1]+up); e=neck(m,P,Qn,r0,r1,N,"chest",bend); m.rig["neck"]=[f"neck{i}" for i in range(1,N+1)]
    head(m,Qn,e,hd[0],hd[1],hd[2],hd[3],hd[4],teeth_,eye); Pt=(B.x(-.26),B.at(-.26)[3]+D*.02)
    if tl[0]:
        Qt=(Pt[0]-tl[0],max(tl[3]*1.1,Pt[1]+tl[1])); e,_=tailc(m,Pt,Qt,tl[2],tl[3],tl[4],"hips",T,spike); 
        if tipk: tip(m,e,Qt,tl[3],tipk)
    if extra: extra(m,B)
    m.rig.update(cls="crawl",arms=[],h=max(H+D*max(1,shell or 1),Qn[1]+hd[2])*1.15,cx=(Qn[0]+hd[0]+Pt[0]-tl[0])/2*.85,ref=H,step=sp); m.rig["ph"]=ph or [0,.5,.5,0]
    return B

def snake(m,T,L,r,raise_=1.6,hd=None,N=14,tipk=None,legs=0,k="",spike=None):
    x0=L*.18; m.bone("root",(x0,r*1.05)); B=Torso(m,(x0-r*2.4,r*1.05),(x0+r*1.2,r*1.05),r*1.15,r,[(-.2,.95,.95,.9),(.5,1.1,1.1,1),(1.2,1,1,.9)],[("root",-.2,1.2)],2); arms.torso(m,B,(0,.7))
    Pt=(x0-r*2.8,r*1.0); J=[(lerp(Pt[0],x0-L,i/N),lerp(r*1.0,r*.3,(i/N)**2)) for i in range(N+1)]; e=T(m,J,r*1.0,r*.22,"root",spike=spike); d.tailpipes(m,J,r,r*.22,9,r*.09); m.rig["tail"]=[f"tail{i}" for i in range(1,N+1)]
    for i in(1,4,7,10): p=J[min(i,N-1)]; q=lerp(1,.22,i/N)*r; decal(m,f"tail{i+1}",("num","haz","code","hot")[i//3%4],(p[0]-L/N*.4,q,p[1]+q*.15),(0,1,.1),r*1.1)
    for i in range(0 if not legs else N,N-2): p=J[i]; q=lerp(1,.22,i/N)*r; disc(m,f"tail{i+1}",(p[0],0,p[1]),(0,1,0),q*.62,q*.84)
    for i in (2,6): p=J[i]; q=lerp(1,.22,i/N)*r; d.exhaust(m,f"tail{i+1}",[(p[0]-r*.1,q*.6,p[1]+q*.7),(p[0]-r*.2,q*.8,p[1]+q*1.5),(p[0]-r*.7,q*.8,p[1]+q*1.4),(p[0]-r*1.2,q*.8,p[1]+q*1.7)],r*.1)
    P=(x0+r*1.2,r*1.1); Q=(P[0]+r*(1.9 if legs else 2.2 if raise_>1 else 3),P[1]+r*raise_*2); e2=neck(m,P,Q,r*1.0,r*.72,5,"root",.35 if raise_>1 else .1); m.rig["neck"]=[f"neck{i}" for i in range(1,6)]
    hd=hd or(r*3.2,r*1.05,r*.95,"flat",""); head(m,Q,e2,*hd,0 if legs else 1,.42)
    if tipk: tip(m,e,J[-1],r*.22,tipk)
    if legs:
        hx=Q[0]+hd[0]*.62; m.add("head","fang",horn([(hx,hd[1]*.8,Q[1]-hd[2]*.2),(hx+r*1.0,hd[1]*2.3,Q[1]-hd[2]*.3),(hx+r*2.4,hd[1]*1.9,Q[1]-hd[2]*.35),(hx+r*2.9,hd[1]*.3,Q[1]-hd[2]*.4)],r*.26,.1,8,12),True); m.add("head","rubber",cable([(hx-r*.3,hd[1]*.6,Q[1]+hd[2]*.6),(hx+r*1.2,hd[1]*2,Q[1]+r*2.6),(hx+r*4.5,hd[1]*3.4,Q[1]+r*2.2)],r*.09,14),True)
        for i in range(4): m.add("root","armor2" if i%2 else "armorS",fin([(x0+r*(.9-i*.9),r*1.9),(x0+r*(.5-i*.9),r*2.7),(x0+r*(-.3-i*.9),r*2.6),(x0+r*(.0-i*.9),r*1.9)],r*.5,r*.12))
        for i,u in enumerate((1.2,-.4,-2.0)): x=x0+r*u; legb(m,f"cr{i}","root",(x,r*.95,r*1.0),(x+r*.1,r*2.9,r*2.7),(x+r*(.5-.4*i),r*4.5,0),r*.24,"black",False)
        for i in range(legs):
            b=f"tail{i+1}"; p=J[i]; q=lerp(1,.4,i/N)*r; x=p[0]-L/N*.5; legb(m,f"cl{i}",b,(x,q*.9,p[1]),(x+r*.1,q+r*1.9,p[1]+r*1.7),(x-r*.5,q+r*3.5,0),r*.24,"black",False)
        m.rig["ph"]=[((i//2)*.17+(i%2)*.5)%1 for i in range(legs*2+6)]
    import sensors; sensors.lamp(m,"head",(Q[0]+hd[0]*.18,hd[1]*.98,Q[1]+hd[2]*.32),(1,.3,-.08),hd[2]*.17)
    m.rig.setdefault("legs",[]); m.rig.update(low=1 if legs else 0,cls="snake" if not legs else "multi",arms=[],h=Q[1]+r*1.6,cx=(Q[0]+r*3+x0-L)/2*.9,ref=r*2,step=r*3)

def wingset(m,par,S,span,ch,kind="feather",name="wing",N=6,sweep=.25,rise=0):
    """翼: 付根S、片翼長span、翼弦ch。骨2本"""
    x,y,z=S; a,b=f"{name}1_l",f"{name}2_l"; E=(x+ch*.18,y+span*.42,z+rise*span*.42); F=(x-ch*sweep,y+span,z+rise*span)
    m.bone(a,(x,z),par,y); m.bone(b,(E[0],E[2]),a,E[1]); r=ch*.085
    hinge=lambda bn,P,q,w:disc(m,bn,P,(1,0,0),q,w)
    if kind=="insect":
        m.add(par,"frame",f"sphere({n(r*2.6)},segs=14,rings=8) | scale(1.5,1,.8) | move({n(x)},{n(y-r*1.2)},{n(z-r*.5)})"); hinge(a,S,r*1.7,r*2.0); m.add(a,"armor",f"{hull([(-r*1.7,oct8(r*.9,r*.5)),(0,oct8(r*1.7,r*.9)),(r*1.7,oct8(r*.9,r*.5))])} | move({n(x)},{n(y+r*.5)},{n(z+r*1.3)})"); tl=lambda e:f"{e} | move({n(x)},{n(y)},{n(z)})"
        m.add(a,"film",tl(flat([(0,0),(ch*.3,span*.12),(ch*.34,span*.45)],0,r*.12,r*.04)) if False else tl(flat([(ch*.05,0),(ch*.34,span*.14),(ch*.3,span*.44),(-ch*.55,span*.44),(-ch*.42,span*.14),(-ch*.05,0)],0,r*.16,r*.05)))
        m.add(b,"film",tl(flat([(ch*.3,span*.44),(ch*.16,span*.82),(-ch*.08,span),(-ch*.44,span*.84),(-ch*.55,span*.44)],0,r*.16,r*.05)))
        for q,mt in((.3,"steel"),(-.05,"copper"),(-.35,"steel")): m.add(a,mt,rod((x,y,z),(x+ch*q,y+span*.44,z),r*.22,8)); m.add(b,mt,rod((x+ch*q,y+span*.44,z),(x-ch*.08+ch*q*.5,y+span*.93,z),r*.18,8))
        m.rig.setdefault("wings",[]).append([f"{name}1",f"{name}2"]); return
    seg3(m,a,S,E,r*1.6,r*1.2); seg3(m,b,E,F,r*.86,r*.36,"frame2"); m.piston(par,(x-ch*.12,y*.8,z-r*2.6),a,(lerp(x,E[0],.5),lerp(y,E[1],.5),z-r*1.3),r*.5); m.piston(par,(x+ch*.14,y*.8,z-r*2.4),a,(lerp(x,E[0],.42)+r,lerp(y,E[1],.42),z-r*1.2),r*.42)
    # 肩: 前後方向の太い軸受+胴側の受け座+ふくらんだ肩覆い、肘にも軸
    m.add(par,"frame",f"{hull([(-r*3.6,oct8(r*1.5,r*1.5)),(-r*2.4,oct8(r*2.5,r*2.3)),(r*2.4,oct8(r*2.5,r*2.3)),(r*3.6,oct8(r*1.5,r*1.5))])} | move({n(x)},{n(y-r*1.6)},{n(z-r*.6)})"); hinge(a,S,r*2.3,r*3.0); hinge(b,E,r*1.6,r*2.0)
    m.add(a,"armor",f"{hull([(-r*2.5,oct8(r*1.5,r*.6)),(-r*1.7,oct8(r*2.6,r*1.1)),(r*1.5,oct8(r*2.6,r*1.2)),(r*2.6,oct8(r*1.5,r*.6))])} | rot({n(-10)},0,0) | move({n(x)},{n(y+r*1.3)},{n(z+r*1.9)})"); m.add(a,"rubber",slits((x-r*.2,y+r*1.5,z+r*3.0),r*2.6,r*2.0,4,r*.3,-80))
    if kind=="feather":
        for i in range(N):
            t=(i+.6)/N; p=V(S,E,t); w=span*.42/N*.62; l=ch*lerp(.92,1.0,t); m.add(a,"armor",f"{flat([(0,-w),(0,w),(-l*.8,w*1.05),(-l,0),(-l*.85,-w*1.05)],0,r*.42)} | move({n(p[0])},{n(p[1])},{n(p[2]-r*.3-(i%2)*r*.3)})")
            m.add(a,"frame2",f"{flat([(ch*.02,-w),(ch*.02,w),(-l*.34,w*.9),(-l*.4,-w*.9)],0,r*.5)} | move({n(p[0])},{n(p[1])},{n(p[2]+r*.35)})")
        for i in range(N+2):
            t=(i+.4)/(N+1.4); p=V(E,F,t); w=span*.58/(N+2)*.62; l=ch*lerp(1.0,.95,t); an=-t*58
            m.add(b,"armor2" if t>.7 else "armor",f"{flat([(0,-w),(0,w),(-l*.82,w*.9),(-l,0),(-l*.86,-w*.9)],0,r*.36)} | rot(0,0,{n(an)}) | move({n(p[0])},{n(p[1])},{n(p[2]-r*.2-(i%2)*r*.3)})")
            if i%2==0: m.add(b,"glow",f"{flat([(-l*.3,-w*.12),(-l*.3,w*.12),(-l*.8,0)],0,r*.4)} | rot(0,0,{n(an)}) | move({n(p[0])},{n(p[1])},{n(p[2]+r*.05-(i%2)*r*.3)})")
    else: # 皮膜
        q=lambda t,k:(lerp(x,E[0],t)-k,lerp(y,E[1],t)); K=3
        m.add(a,"armor2",flat([(x,y*.9),(E[0],E[1]),(E[0]-ch*.98,E[1]),(x-ch*.78,y+span*.2),(x-ch*.95,y*.9)],z-r*.4,r*.3)); m.add(a,"glow",flat([(x-ch*.3,y+span*.12),(E[0]-ch*.3,E[1]-span*.05),(E[0]-ch*.36,E[1]-span*.05),(x-ch*.4,y+span*.12)],z-r*.4,r*.4,r*.05))
        pts=[(E[0]-ch*.98,E[1])]+[(lerp(E[0]-ch*.98,F[0],(j+1)/K)-ch*.12*(1-(j+1)/K),lerp(E[1],F[1],(j+1)/K)) for j in range(K)]
        for j in range(K):
            m.add(b,"armor" if j%2 else "armor2",f"{flat([(E[0],E[1]),pts[j+1],((pts[j][0]+pts[j+1][0])/2+ch*.12,(pts[j][1]+pts[j+1][1])/2-span*.02),pts[j]],z-r*.4,r*.26,r*.06)}"); m.add(b,"steel",rod((E[0],E[1],z-r*.2),(pts[j][0],pts[j][1],z-r*.2),r*.3,8))
    decal(m,a,"num",(E[0]-ch*.35,lerp(y,E[1],.55),z+r*.3),(0,0,1),ch*.34); decal(m,b,"haz",(E[0]-ch*.3,lerp(E[1],F[1],.25),z+r*.2),(0,0,1),ch*.3)
    import sensors; sensors.nav(m,b,(F[0],F[1]*.98,F[2]+r*.3),ch*.09)
    m.rig.setdefault("wings",[]).append([f"{name}1",f"{name}2"])
def flyer(m,T,L,W,D,span,ch,kind="feather",nk=(.5,.4,.2,.16,2),hd=(.9,.2,.26,"bird","hook"),tl=(.9,-.05,.16,.1,2),tipk="fan",leg=.7,alt=1.6,k="ex pipe scoop",sweep=.25,twin=0,rate=1,bend=0,teeth_=0,eye=.42,extra=None,mane=0,rise=.06):
    z=span*.45+alt; m.bone("root",(0,z)); m.bone("chest",(L*.1,z),"root"); B=Torso(m,(-L/2,z-D*.1),(L/2,z+D*.1),W,D,[(-.2,.4,.45,.4),(.05,.8,.8,.75),(.5,1.0,1.0,1.1),(.85,.95,1.0,1.1),(1.12,.55,.7,.6)],[("root",-.2,.45),("chest",.45,1.12)],5); kit(m,B,k)
    wingset(m,"chest",(B.x(.72),W*.86,z+D*.55),span,ch,kind,"wing",sweep=sweep,rise=rise)
    if twin: wingset(m,"root",(B.x(.1),W*.8,z+D*.45),span*twin,ch*.8,kind,"wingb",sweep=sweep,rise=rise)
    for q in(.3,.62): arms.put(m,"rack","wing1_l",(B.x(.72)+ch*.02,W*.86+span*.42*(q+.12),z+D*.55-ch*.1),min(ch*.55,D*1.5))
    P=(B.x(1.04),z+D*.3); Qn=(P[0]+nk[0],P[1]+nk[1]); e=neck(m,P,Qn,*nk[2:],"chest",bend,mane); m.rig["neck"]=[f"neck{i}" for i in range(1,nk[4]+1)]; head(m,Qn,e,*hd,teeth_,eye)
    Pt=(B.x(-.16),z); Qt=(Pt[0]-tl[0],Pt[1]+tl[1]); e,_=tailc(m,Pt,Qt,*tl[2:],"root",T,pipes=0)
    if tipk: tip(m,e,Qt,tl[3],tipk)
    if leg: # 折り畳んだ脚と鉤爪
        a=leg; H=(B.x(.25),W*.6,z-D*.7); K=(H[0]+a*.25,H[1]+a*.08,H[2]-a*.4); F=(K[0]-a*.35,K[1],K[2]-a*.45); m.bone("tal1_l",(H[0],H[2]),"root",H[1]); m.bone("tal2_l",(K[0],K[2]),"tal1_l",K[1]); seg3(m,"tal1_l",H,K,a*.17,a*.12); seg3(m,"tal2_l",K,F,a*.12,a*.08,"armor2")
        for q in(-1,0,1): m.add("tal2_l","fang",horn([(F[0],F[1]+q*a*.05,F[2]),(F[0]+a*.3,F[1]+q*a*.14,F[2]+a*.02),(F[0]+a*.42,F[1]+q*a*.17,F[2]-a*.28)],a*.065,.08,6,8))
        m.add("tal2_l","fang",horn([(F[0],F[1],F[2]),(F[0]-a*.16,F[1],F[2]),(F[0]-a*.2,F[1],F[2]-a*.2)],a*.06,.08,6,6)); m.rig["talons"]=["tal1_l","tal1_r"]
    if extra: extra(m,B)
    m.rig.update(cls="fly",arms=[],legs=[],h=z*1.08+D,mid=z,cx=(Qn[0]+hd[0]+Pt[0]-tl[0])/2*.7,ref=span,span=span,rate=rate); return B

def fish(m,T,L,prof,N=5,hd=None,dorsal=(.45,1,1),pec=(.62,1,.5),fluke=("v",1),pitch=0,alt=1.2,k="ex pipe",teeth_=1,extra=None,flip2=None,eye=.4,tpitch=0):
    """魚体。prof=[(u,半幅,上,下)] u:0=尾柄 1=頭後端 (Lは胴長)"""
    mx=max(p[3] for p in prof); z=mx+alt; X=lambda u:L*(u-.55); f=lambda u:interp(prof,u); m.bone("root",(X(.62),z)); us=[1.0]+[lerp(.5,0,i/N) for i in range(N+1)]
    m.bone("chest",(X(.8),z),"root")
    for i in range(N+1):
        u1,u0=us[i],us[i+1]; b="root" if i==0 else f"tail{i}"
        if i: m.bone(b,(X(u1),z),"root" if i==1 else f"tail{i-1}")
        ks=[lerp(u0,u1,j/(4 if i==0 else 2)) for j in range((4 if i==0 else 2)+1)]; S=lambda u,q:(lambda w,t,bt:sec(w*q,w*.45*q,z+t*q,z+t*.45*q,z-bt*.4*q,z-bt*q,w*.45*q))(*f(u))
        m.add(b,"frame",hull([(X(u)+(.03*L/N if u==ks[-1] and i else 0),S(u,.86)) for u in ks]))
        nn=3 if i==0 else 1
        for j in range(nn):
            a,c=lerp(u0,u1,(j+.03)/nn),lerp(u0,u1,(j+.97)/nn); wa,ta,ba=f(a); wc,tc,bc=f(c); q=lambda w,t,bt:dict(w=w*1.03,tw=w*.45,top=z+t*1.03,st=z+t*.46,lo=z-bt*.12,lw=w*1.05); tt=min(wa,wc,ta,tc)*.16; cc=min(tt*.6,(X(c)-X(a))*.2)
            m.add(b,"armor2" if (i+j)%3==1 else "armor",saddle(X(a),X(c),q(wa,ta,ba),q(wc,tc,bc),tt,cc))
            low=lambda w,bt,s:[(w*.95*s,z-bt*.34),(w*.6*s,z-bt*.3),(-w*.6*s,z-bt*.3),(-w*.95*s,z-bt*.34),(-w*.8*s,z-bt*.72),(-w*.42*s,z-bt*1.03*s),(w*.42*s,z-bt*1.03*s),(w*.8*s,z-bt*.72)]
            m.add(b,"armorS",hull([(X(a),low(wa,ba,.94)),(X(a)+cc,low(wa,ba,1.02)),(X(c)-cc,low(wc,bc,1.02)),(X(c),low(wc,bc,.94))]))
            wm,tm,bm=f((a+c)/2); m.add(b,"glow",hull([(X(a)+cc,[(wm*.98,z-bm*.2),(wm*.98,z-bm*.27),(-wm*.98,z-bm*.27),(-wm*.98,z-bm*.2)][::-1]),(X(c)-cc,[(wm*.98,z-bm*.2),(wm*.98,z-bm*.27),(-wm*.98,z-bm*.27),(-wm*.98,z-bm*.2)][::-1])]))
    m.rig["tail"]=[f"tail{i}" for i in range(1,N+1)]; w,t,bt=f(.75); S_=min(w,t)
    m.add("chest","frame",f"sphere({n(S_*.5)},segs=10,rings=6,at={tup((X(.8),0,z))})")
    # 鰓=排熱スリット、側面ファン、背の排気
    for i in range(4): x=X(.93)-i*S_*.17; m.add("root","heat",plate([(x,z+t*.35),(x+S_*.07,z+t*.35),(x+S_*.01,z-bt*.25),(x-S_*.06,z-bt*.25)],f(.93-i*.03)[0]*1.0,S_*.05,S_*.01),True); m.add("root","steel",plate([(x+S_*.08,z+t*.4),(x+S_*.13,z+t*.4),(x+S_*.07,z-bt*.3),(x+S_*.02,z-bt*.3)],f(.93-i*.03)[0]*1.0,S_*.12,S_*.02),True)
    if "fan" in k: d.fan(m,"root","fan0",(X(.6),z+t*.12),f(.6)[0]*1.04,S_*.32,S_*.15)
    if "ex" in k or "ex2" in k:
        a_,b_=X(.5),X(.93); w_=S_*.4; yy=max(f(.5)[0],f(.9)[0])*.74; zz=z+max(f(.52)[1],f(.9)[1],f(.7)[1]*.94)*.86; d.nacelle(m,"root",(a_,zz),(b_,zz),yy,w_,w_*.92,fin_=0)
    import sensors; sensors.fit(m,sensors.FT(X,f,z,S_,S_))
    pk=dict(shark="torp",orca="torp",dolphin="gat",marlin="rail",angler="torp",manta="torp",plesio="mis",mosa="can",ichthyo="beam",dunk="torp",anomalo="beam").get(m.name)
    if pk: arms.put(m,pk,"root",(X(.56),f(.56)[0]*.95+S_*.16,z-f(.56)[2]*.5),S_*(.8 if pk=="torp" else .55))
    tk=dict(shark="rail",orca="mis",dolphin="",marlin="",angler="",plesio="rail",mosa="mis",dunk="can").get(m.name)
    if tk: arms.put(m,tk,"root",(X(.82),0,z+f(.82)[1]*.98),S_*.62)
    if "louv" in k: d.louvre(m,"root","flapa",X(.6)-S_*.3,X(.6)+S_*.3,z-S_*.05,z+S_*.4,f(.6)[0]*1.06,4)
    run(m,"root",[(X(.96),f(.96)[0]*.98,z-bt*.3),(X(.84),f(.84)[0]*1.14,z-bt*.36),(X(.66),f(.66)[0]*1.12,z-bt*.4),(X(.52),f(.52)[0]*.98,z-bt*.32)],S_*.06); run(m,"root",[(X(.96),f(.96)[0]*.9,z-bt*.44),(X(.84),f(.84)[0]*1.06,z-bt*.52),(X(.66),f(.66)[0]*1.04,z-bt*.55),(X(.52),f(.52)[0]*.9,z-bt*.46)],S_*.045,"steel")
    decal(m,"root","num",(X(.78),f(.78)[0],z+t*.3),(0,1,.3),S_*.7); decal(m,"root","code",(X(.6),f(.6)[0],z+t*.62),(0,1,.8),S_*.8); decal(m,"tail1","haz",(X(.45),f(.45)[0],z+t*.2),(0,1,.2),S_*.6); decal(m,"tail2","cool",(X(.36),f(.36)[0],z+f(.36)[1]*.2),(0,1,.2),S_*.5)
    def blade(b,x,h,w,zb,s=1,rx=0,y=0): return fin([(x+w*.55,zb),(x-w*.15,zb+s*h*.8),(x-w*.5,zb+s*h),(x-w*.62,zb+s*h*.72),(x-w*.4,zb)] if s>0 else [(x+w*.55,zb),(x-w*.4,zb),(x-w*.62,zb+s*h*.72),(x-w*.5,zb+s*h),(x-w*.15,zb+s*h*.8)],w*.14,w*.045)
    if dorsal: u,h,w=dorsal; b="root" if u>.5 else "tail1"; zb=z+f(u)[1]*.94; m.add(b,"armor2",blade(b,X(u),h,w,zb)); m.add(b,"glow",fin([(X(u)+w*.15,zb+h*.12),(X(u)-w*.14,zb+h*.62),(X(u)-w*.24,zb+h*.62),(X(u)-w*.05,zb+h*.12)],w*.17,w*.006))
    for nm,pp,par in(("finp",pec,"root"),("finq",flip2,"tail1")):
        if not pp: continue
        u,s,c=pp; w,t,bt=f(u); y=w*.82; zz=z-bt*.42; bn=nm+"_l"; m.bone(bn,(X(u),zz),par,y); q_=c*.2; m.add(par,"frame",f"{hull([(-c*.42,oct8(q_*.8,q_*.8)),(-c*.28,oct8(q_*1.5,q_*1.35)),(c*.28,oct8(q_*1.5,q_*1.35)),(c*.42,oct8(q_*.8,q_*.8))])} | move({n(X(u))},{n(y-q_*.5)},{n(zz)})"); disc(m,bn,(X(u),y+q_*.5,zz),(1,0,0),q_*1.25,c*.27); m.add(bn,"armor",f"{hull([(-c*.27,oct8(q_*.9,q_*.4)),(-c*.17,oct8(q_*1.5,q_*.75)),(c*.17,oct8(q_*1.5,q_*.75)),(c*.27,oct8(q_*.9,q_*.4))])} | rot(-14,0,0) | move({n(X(u))},{n(y+q_*1.3)},{n(zz+q_*.75)})")
        m.add(bn,"armor",f"{flat([(c*.4,0),(c*.1,s*.55),(-c*.5,s),(-c*.8,s*.96),(-c*.5,s*.4),(-c*.5,0)],0,c*.17)} | rot(-14,0,0) | move({n(X(u))},{n(y)},{n(zz)})"); m.add(bn,"frame2",f"{flat([(c*.2,s*.06),(0,s*.5),(-c*.4,s*.8),(-c*.3,s*.35),(-c*.3,s*.06)],0,c*.24)} | rot(-14,0,0) | move({n(X(u))},{n(y)},{n(zz)})"); m.piston(par,(X(u)+c*.1,y*.85,zz+c*.45),bn,(X(u)-c*.05,y+s*.34,zz+c*.02-s*.08),c*.05); m.rig.setdefault("fins",[]).append(nm)
    e=f"tail{N}"; x=X(0); q=fluke[1]; r=max(f(0)[1],q*.05)
    if fluke[0] in("v","shark"):
        a=1 if fluke[0]=="v" else 1.25; m.add(e,"armor2",blade(e,x-q*.05,q*a,q*.62,z,1)); m.add(e,"armor",blade(e,x-q*.05,q*(.9 if a==1 else .62),q*.55,z,-1)); m.add(e,"steel",fin([(x+q*.3,z+r*.7),(x-q*.34,z+r*.3),(x-q*.34,z-r*.3),(x+q*.3,z-r*.7)],q*.16,min(q*.04,r*.16)))
    elif fluke[0]=="h": m.add(e,"armor2",f"{flat([(q*.3,0),(-q*.1,q*.62),(-q*.55,q),(-q*.62,q*.8),(-q*.34,q*.1),(-q*.34,0)],0,q*.13)} | move({n(x)},{n(-.0)},{n(z)})",True); m.add(e,"steel",f"{flat([(q*.34,-q*.12),(q*.34,q*.12),(-q*.4,q*.07),(-q*.4,-q*.07)],0,q*.18)} | move({n(x)},0,{n(z)})")
    elif fluke[0]=="tip": tip(m,e,(x,z),r*.8,fluke[2])
    if hd: head(m,(X(1.0)-hd[0]*.02,z+hd[2]*.0),"chest",*hd,teeth_,eye)
    m.rig["neck"]=["chest"]
    if extra: extra(m,X,f,z)
    m.rig.update(cls="swim",arms=[],legs=[],h=z+max(p[2] for p in prof)+(dorsal[1]*.4 if dorsal else 0),mid=z,cx=(X(1)+(hd[0] if hd else 0)+X(0)-q)/2,ref=L,vert=1 if fluke[0]=="h" or tpitch else 0); return X,f,z

def bug(m,T,th,ab,hd,legs,lr,H,claws=None,horn_=None,ant=0,wings=None,tailarc=0,mant=0,k="",mand=0,cls="multi",shellk=0,extra=None,eyes=1,alt=0,abN=None,sting=None,style="",pro=None,ely=0,can=0):
    """節足。th=(長,半幅,高) 胸, ab=(長,半幅,高,節数) 腹, hd=(長,半幅,高), legs=[(x比,膝外,膝高,足x,足外)]"""
    z=H; L,W,D=th; m.bone("root",(0,z)); B=Torso(m,(-L/2,z),(L/2,z),W,D,[(-.05,.8,.8,.7),(.4,1.04,1.08,1),(.8,.98,1,.9),(1.05,.6,.66,.6)],[("root",-.05,1.05)],3 if L<W*3 else 5)
    if k: kit(m,B,k)
    if False: pass
    elif not k: decal(m,"root","num",(B.side(.5,.4)),(0,1,.5),D*.8)
    la,wa,da,N=ab; P=(B.x(-.02),z+D*.05)
    if tailarc: # サソリ型の反り上がる尾
        J=[P]; a=math.pi*1.0; 
        for i in range(N): t=i/(N-1); a2=lerp(math.pi*.96,-.15*math.pi*tailarc,t**1.1) if tailarc>0 else math.pi; J.append((J[-1][0]+math.cos(a2)*la/N,J[-1][1]+math.sin(a2)*la/N))
        for i in range(N):
            A,Bb=J[i],J[i+1]; r=lerp(wa,wa*.45,i/N); b=f"tail{i+1}"; m.bone(b,A,"root" if i==0 else f"tail{i}"); seg3(m,b,(A[0],0,A[1]),(Bb[0],0,Bb[1]),r,r*.9,"armor2" if i%2 else "armor"); m.add(b,"copper",cable([(A[0],r*.9,A[1]),((A[0]+Bb[0])/2,r*1.2,(A[1]+Bb[1])/2),(Bb[0],r*.85,Bb[1])],r*.12,6),True)
        e=f"tail{N}"; S=J[-1]; r=wa*.6; m.add(e,"armor",f"sphere({n(r)},segs=12,rings=8,at={tup((S[0],0,S[1]))})"); m.add(e,"glow",f"torus({n(r*.8)},{n(r*.12)},segs=16,rings=6) | move({n(S[0])},0,{n(S[1])})"); m.add(e,"fang",horn([(S[0]+r*.3,0,S[1]+r*.2),(S[0]+r*1.8,0,S[1]+r*.5),(S[0]+r*2.4,0,S[1]-r*1.3)],r*.42,.05,8,10)); top_=max(p[1] for p in J)
    else:
        J=[(P[0]-la*i/N,P[1]) for i in range(N+1)]; sh=[math.sin(math.pi*lerp(.22,1-.06,i/N))**.6 for i in range(N+1)]; top_=z+D
        for i in range(N):
            b=f"tail{i+1}"; m.bone(b,J[i],"root" if i==0 else f"tail{i}"); a,c=sh[i],sh[i+1]; xa,xb=J[i][0],J[i+1][0]; S=lambda q,s:sec(wa*q*s,wa*.5*q*s,z+da*q*s,z+da*.5*q*s,z-da*.35*q*s,z-da*.8*q*s,wa*.45*q*s)
            m.add(b,"frame",hull([(xb-.02,S(c,.86)),(xa+.02,S(a,.86))])); q=lambda s:dict(w=wa*s*1.03,tw=wa*.5*s,top=z+da*s*1.03,st=z+da*.5*s,lo=z-da*.22*s,lw=wa*s*1.02); tt=min(wa,da)*.1
            m.add(b,"armor2" if i%2 else "armor",saddle(xb+(xa-xb)*.03,xa,q(c),q(a),tt*max(.5,min(a,c)),tt*.5)); 
            if i%2==0: m.add(b,"heat",hull([(xb+(xa-xb)*.3,S(lerp(c,a,.3),.95)),(xb+(xa-xb)*.5,S(lerp(c,a,.5),.95))]))
        if la>D: x=J[1][0] if N>1 else (J[0][0]+J[1][0])/2; b="tail1" if N<2 else "tail2"; d.exhaust(m,b,[(x,wa*.35,z+da*.8),(x-da*.05,wa*.45,z+da*1.4),(x-da*.5,wa*.45,z+da*1.35),(x-da*.9,wa*.45,z+da*1.5)],da*.09)
        decal(m,"tail1","code",(lerp(J[0][0],J[1][0],.5),wa*lerp(sh[0],sh[1],.5),z+da*.3),(0,1,.5),da*.8); 
        if N>2: decal(m,"tail2","haz",(lerp(J[1][0],J[2][0],.5),wa*lerp(sh[1],sh[2],.5),z+da*.3),(0,1,.5),da*.7)
        if sting: S=J[-1]; m.add(f"tail{N}","fang",horn([(S[0]+da*.1,0,z),(S[0]-da*.5,0,z),(S[0]-da*1.1,0,z-da*.4)],da*.2,.04,8,8))
    m.rig["tail"]=[f"tail{i}" for i in range(1,N+1)]
    if m.name=="mantis": arms.put(m,"gat","tail2",(J[1][0]-.1,0,z+da*.95),.5)
    if ely: # 左右に開く鞘翅。下に放熱面と推進器を隠す
        x0=B.x(.12); x1=P[0]-la*.98; l_=x0-x1; zt=z+da*.2; m.bone("ely_l",(x0,z+da*.72),"root",wa*.2); m.rig["ely"]=["ely_l","ely_r"]
        prf=[(0,.62,.9),(.1,.86,1.02),(.35,1.04,1.1),(.65,.98,1.0),(.88,.64,.68),(1,.24,.3)]; Sx=lambda k,t,w,h:(x0-l_*t,[(wa*.012,z+da*h*k*1.06),(wa*w*.5*k,z+da*h*k),(wa*w*.93*k,z+da*h*.52*k),(wa*w*1.06*k,z-da*.12),(wa*w*.98*k,z-da*.14),(wa*w*.8*k,z+da*h*.38*k),(wa*w*.42*k,z+da*(h-.14)*k),(wa*.012,z+da*(h-.12)*k)])
        m.add("ely_l","armor",hull([Sx(1.08,*q) for q in prf][::-1])); m.add("ely_l","armor2",hull([(x0-l_*t,[(wa*.03,z+da*h*1.17),(wa*w*.2,z+da*h*1.15),(wa*w*.24,z+da*h*1.02),(wa*.03,z+da*h*1.04)]) for t,w,h in prf[1:5]][::-1]))
        for q in(.24,.42,.6): t,w,h=.0,*interp(prf,q); m.add("ely_l","steel",f"cyl({n(da*.05)},{n(da*.1)},segs=6) | move({n(x0-l_*q)},{n(wa*w*.62)},{n(z+da*h*.98)})")
        decal(m,"ely_l","num",(x0-l_*.4,wa*.8,z+da*.75),(0,1,.8),da*.75); decal(m,"ely_l","haz",(x0-l_*.68,wa*.75,z+da*.62),(0,1,.8),da*.6)
        for q in(-.34,.34): d.nozzle(m,"root",(x1+l_*.16,wa*q,z+da*.12),(-1,0,.05),da*.26,10) if q>0 else None
    # 頭
    lh,wh,dh=hd; Ph=(B.x(1.0),z+D*.02); m.bone("neck1",(B.x(.95),z),"root"); pz=(B.x(1.0),z)
    if pro:
        a_=math.radians(pro[1]); A_=(B.x(.95),z+D*.1); Ph=(A_[0]+math.cos(a_)*pro[0],A_[1]+math.sin(a_)*pro[0]); pz=(lerp(A_[0],Ph[0],.8),lerp(A_[1],Ph[1],.8)); w_=W*1.1; l_=pro[0]
        m.add("neck1","frame",along(A_,Ph,[(-.05,oct8(w_*.6,w_*.6)),(l_,oct8(w_*.5,w_*.5))])); m.add("neck1","armor",along(A_,Ph,[(l_*.06,oct8(w_*.7,w_*.6)),(l_*.14,oct8(w_*1.0,w_*.95)),(l_*.3,oct8(w_*.72,w_*.7)),(l_*.62,oct8(w_*.76,w_*.74)),(l_*.84,oct8(w_*1.25,w_*1.0)),(l_*.94,oct8(w_*.8,w_*.7))])); m.add("neck1","armor2",along(A_,Ph,[(l_*.2,oct8(w_*.3,w_*1.0)),(l_*.8,oct8(w_*.34,w_*1.12))]))
        for q in(.4,.5,.6): m.add("neck1","glow",along(A_,Ph,[(l_*q,oct8(w_*.8,w_*.78)),(l_*(q+.03),oct8(w_*.8,w_*.78))]))
        run(m,"neck1",[(A_[0]+w_*.9,w_*.5,A_[1]),(lerp(A_[0],Ph[0],.4)+w_*1.2,w_*.9,lerp(A_[1],Ph[1],.4)),(lerp(A_[0],Ph[0],.7)+w_*1.1,w_*.8,lerp(A_[1],Ph[1],.7)),(Ph[0]+w_*.4,w_*.5,Ph[1]-w_)],w_*.12)
    m.add("neck1","rubber",f"sphere({n(min(D,dh)*.6)},segs=12,rings=8,at={tup((Ph[0],0,Ph[1]))})"); m.bone("head",Ph,"neck1"); m.rig["neck"]=["neck1"]
    hz=lambda t,s:(Ph[0]+lh*t,sec(wh*s,wh*.5*s,Ph[1]+dh*s,Ph[1]+dh*.5*s,Ph[1]-dh*.4*s,Ph[1]-dh*.7*s,wh*.5*s)); m.add("head","armor",hull([hz(0,.62),hz(.12,.92),hz(.5,1),hz(.85,.72),hz(1,.45)])); m.add("head","frame",hull([hz(.05,.6),hz(.95,.62),hz(1.08,.34)]))
    if eyes:
        s=dh*.42*eyes; p=(Ph[0]+lh*.55,wh*.86,Ph[1]+dh*.35); m.add("head","frame",aim(f"cyl({n(s*1.15)},{n(s*.5)},segs=16)",p,(.5,1,.4)),True); m.add("head","glow",f"sphere({n(s)},segs=14,rings=8) | scale(1,.7,1) | move({n(p[0])},{n(p[1])},{n(p[2])})",True)
    if can: canopy(m,"head" if can==1 else "root",*((Ph[0]+lh*.02,Ph[0]+lh*.7,Ph[1]+dh*.72,wh*.62,dh*.72) if can==1 else (B.x(.5),B.x(1.02),z+D*.86,W*.46,D*.7)))
    if eyes:
        # 複眼の保護枠
        facets=5 if wings else 3
        for j in range(facets):
            a=.4+j*2.3/(facets-1)
            m.add("head","steel",rod((p[0]+s*math.cos(a),p[1],p[2]+s*math.sin(a)),(p[0]+s*.72*math.cos(a),p[1]+s*.52,p[2]+s*.72*math.sin(a)),s*.065,6),True)
    m.rig["eye"]=[Ph[0]+lh,0,Ph[1]+dh*.3]; m.rig["mouth"]=[Ph[0]+lh*1.2,0,Ph[1]]; decal(m,"head","hot",(Ph[0]+lh*.35,wh*.8,Ph[1]+dh*.7),(0,1,1),dh*.6); mark(m,"vents","head",(Ph[0]+lh*.9,wh*.4,Ph[1]+dh*.2),(.7,.7,.2),k="st",r=round(dh*.12,3))
    if mand:
        q=mand; m.bone("mand_l",(Ph[0]+lh*.85,Ph[1]-dh*.05),"head",wh*.42); m.rig["mand"]=["mand_l","mand_r"]; Y=wh*.42; X0=Ph[0]+lh*.85; Zm=Ph[1]-dh*.05
        m.add("mand_l","fang",horn([(X0,Y,Zm),(X0+q*.3,Y+q*.5,Zm+q*.04),(X0+q*.85,Y+q*.45,Zm+q*.06),(X0+q,Y-wh*.1,Zm+q*.04)],min(q*.1,dh*.3),.12,8,12))
        for t in(.45,.68): p=bez([(X0,Y,Zm),(X0+q*.3,Y+q*.5,Zm+q*.04),(X0+q*.85,Y+q*.45,Zm+q*.06),(X0+q,Y-wh*.1,Zm+q*.04)],t); m.add("mand_l","fang",aim(f"cone({n(q*.04)},.003,{n(q*.17)},segs=6)",(p[0],p[1]-q*.08,p[2]),(.2,-1,0)))
    if horn_:
        for pts,r in horn_:
            v=[(Ph[0]+lh*a,wh*b,Ph[1]+dh*c) for a,b,c in pts]; m.add("head","armor2",horn(v,dh*r,.28,8,12)); E=v[-1]; T0=v[-2]; u=tuple(E[i]-T0[i] for i in range(3))
            for s in(-1,1): m.add("head","fang",aim(f"cone({n(dh*r*.42)},{n(dh*.02)},{n(dh*.9)},segs=7)",(E[0]+u[0]*.06,E[1]+s*dh*.24,E[2]+u[2]*.06),(u[0],s*math.hypot(u[0],u[2])*.6,u[2])))
            m.add("head","glow",aim(f"torus({n(dh*r*.9)},{n(dh*r*.14)},segs=14,rings=6)",bez(v,.35),d.tan(v,.35)))
    if ant:
        for i,q in enumerate((1,.62)): m.add("head","steel" if i else "rubber",cable([(Ph[0]+lh*.8,wh*.3,Ph[1]+dh*.6),(Ph[0]+lh*.9+ant*.3*q,wh*.6+ant*.2,Ph[1]+dh*.6+ant*.6*q),(Ph[0]+lh+ant*q,wh*.7+ant*.5*q,Ph[1]+dh*.5+ant*.45*q)],dh*.06*q+.004,12),True)
    for i,(fx,ko,kz,dx,fo) in enumerate(legs):
        x=B.x(fx); y=W*.82; hv=cls=="hover"; q=lr*(1.3 if hv else 1.42)*(1.35 if "jump" in style and i==len(legs)-1 else 1); legb(m,f"lg{i}","root",(x,y,z-D*.1),(x+dx*.35,y+ko*(1 if hv else 1.3),z+kz*(1 if hv or "jump" in style and i==len(legs)-1 else .68)),(x+dx*.6,y+fo*.55,z-fo*.95) if hv else (x+dx,y+fo*1.12,0),q*.92,style,not hv)
    if cls!="hover": # 駆動箱: 露出した歯車列とクランク棒
        for i,fx in enumerate((.3,.62)):
            g=f"gr{i}_l"; R_=min(D*.52,L*.17); X_=B.x(fx); Z_=z-D*.42; Y_=W*1.02; m.bone(g,(X_,Z_),"root",Y_); m.rig.setdefault("gears",[]).extend([g,f"gr{i}_r"]); m.add(g,"steel",f"extrude2d({lst(gearp(R_,16,.14))},{n(-R_*.13)},{n(R_*.13)}) | cut(union([{','.join(f'cyl({n(R_*.2)},{n(R_)},segs=12) | move({n(R_*.52*math.cos(a*math.pi/2.5))},{n(R_*.52*math.sin(a*math.pi/2.5))},0)' for a in range(5))}])) | rot(90,0,0) | move({n(X_)},{n(Y_)},{n(Z_)})"); m.add(g,"armor2",ycyl(R_*.26,R_*.5,(X_,Z_),Y_,12)); m.add(g,"frame",ycyl(R_*.1,R_*.6,(X_+R_*.55,Z_),Y_+R_*.05,8))
        m.add("root","frame",hull([(B.x(.08),crect(-W*.96,W*.96,z-D*.8,z-D*.12,D*.12)),(B.x(.9),crect(-W*.9,W*.9,z-D*.78,z-D*.12,D*.12))])); m.add("root","copper",cable([(B.x(.1),W*1.0,z-D*.66),(B.x(.35),W*1.14,z-D*.84),(B.x(.65),W*1.14,z-D*.84),(B.x(.92),W*.96,z-D*.62)],D*.06,12),True)
    nl=len(legs)*2; m.rig["ph"]=[(.5*((i//2)%2)+(i%2)*.5+.06*(i//2))%1 for i in range(nl)]
    if claws: # 鋏
        s,out,fwd=claws; S=(B.x(.95),W*.7,z-D*.05); E=(S[0]+fwd*.35,S[1]+out,z+D*.35); F=(S[0]+fwd,S[1]+out*.72,z+D*.1); m.bone("claw1_l",(S[0],S[2]),"root",S[1]); m.bone("claw2_l",(E[0],E[2]),"claw1_l",E[1]); m.bone("claw3_l",(F[0]+s*.35,F[2]+s*.1),"claw2_l",F[1])
        girder(m,"claw1_l",S,E,lr*1.9,lr*1.5); girder(m,"claw2_l",E,F,lr*1.6,lr*1.6,"armor2","armor"); disc(m,"claw1_l",S,(0,0,1),lr*2.0,lr*1.3); disc(m,"claw2_l",E,(0,0,1),lr*1.7,lr*1.3,"armor"); m.add("claw2_l","armor",f"{hull([(-s*.1,oct8(s*.12,s*.14)),(s*.08,oct8(s*.26,s*.34)),(s*.45,oct8(s*.27,s*.36)),(s*.62,oct8(s*.18,s*.2))])} | move({n(F[0])},{n(F[1])},{n(F[2])})"); m.add("claw2_l","fang",horn([(F[0]+s*.5,F[1],F[2]-s*.16),(F[0]+s*.95,F[1],F[2]-s*.32),(F[0]+s*1.3,F[1],F[2]+s*.0)],s*.17,.1,8,8)); m.add("claw3_l","fang",horn([(F[0]+s*.36,F[1],F[2]+s*.18),(F[0]+s*.85,F[1],F[2]+s*.5),(F[0]+s*1.28,F[1],F[2]+s*.08)],s*.16,.1,8,8)); m.add("claw3_l","armor2",f"sphere({n(s*.17)},segs=10,rings=6,at={tup((F[0]+s*.36,F[1],F[2]+s*.18))})")
        d.exhaust(m,"claw2_l",[(F[0]+s*.35,F[1]+s*.22,F[2]+s*.1),(F[0]+s*.25,F[1]+s*.42,F[2]+s*.2),(F[0]+s*.05,F[1]+s*.42,F[2]+s*.22),(F[0]-s*.18,F[1]+s*.4,F[2]+s*.32)],s*.05); decal(m,"claw2_l","num",(F[0]+s*.27,F[1]+s*.27,F[2]),(0,1,0),s*.36); m.piston("claw2_l",(F[0]+s*.1,F[1],F[2]+s*.34),"claw3_l",(F[0]+s*.62,F[1],F[2]+s*.42),s*.045); m.rig["claws"]=[["claw1_l","claw2_l","claw3_l"],["claw1_r","claw2_r","claw3_r"]]
    if mant: # 鎌
        s=mant; S=(pz[0]+W*.4,W*1.1,pz[1]); cp="neck1" if pro else "root"; E=(S[0]+s*.4,S[1]+s*.16,S[2]+s*.62); F=(E[0]+s*.5,E[1],E[2]-s*.36); m.bone("claw1_l",(S[0],S[2]),cp,S[1]); m.bone("claw2_l",(E[0],E[2]),"claw1_l",E[1]); m.bone("claw3_l",(F[0],F[2]),"claw2_l",F[1]); girder(m,"claw1_l",S,E,s*.12,s*.1); girder(m,"claw2_l",E,F,s*.14,s*.1,"armor2","armor"); disc(m,"claw1_l",S,(0,1,0),s*.14,s*.1); disc(m,"claw2_l",E,(0,1,0),s*.13,s*.1,"armor"); disc(m,"claw3_l",F,(0,1,0),s*.115,s*.09)
        m.add("claw3_l","fang",fin([(F[0]-s*.06,F[2]+s*.06),(F[0]+s*.08,F[2]+s*.02),(F[0]+s*.2,F[2]-s*.34),(F[0]-s*.1,F[2]-s*.98),(F[0]+s*.02,F[2]-s*.4)],s*.07,s*.025,y=F[1])); m.add("claw3_l","glow",fin([(F[0]+s*.04,F[2]-s*.06),(F[0]+s*.14,F[2]-s*.34),(F[0]+s*.09,F[2]-s*.36)],s*.09,s*.004,y=F[1])); m.add("claw3_l","frame",f"sphere({n(s*.085)},segs=10,rings=6,at={tup(F)})")
        for i in range(4): p=V(E,F,.25+i*.18); m.add("claw2_l","fang",aim(f"cone({n(s*.02)},.003,{n(s*.13)},segs=6)",(p[0]-s*.1,p[1],p[2]-s*.07),(-.7,0,-.6)))
        m.rig["claws"]=[["claw1_l","claw2_l","claw3_l"],["claw1_r","claw2_r","claw3_r"]]; m.rig["mantis"]=1
    if wings:
        for i,(sp,ch,xx) in enumerate(wings): wingset(m,"root",(B.x(xx),W*.45,z+D*.85+i*D*.02),sp,ch,"insect",f"wing{'ab'[i]}")
    if extra: extra(m,B,z)
    m.rig.setdefault("legs",[]); m.rig.update(cls=cls,arms=[],h=max(top_,z+dh)*1.1,mid=z,cx=(Ph[0]+lh+(J[-1][0] if not tailarc else min(p[0] for p in J)))/2,ref=H,step=max([l[4] for l in legs] or [H]),rate=6 if wings else 1); return B

def tentacles(m,par,C,R,N,L,r,segs=6,dirx=1,spread=.35,ring=(0,360),pre="tn",mat="armor"):
    m.rig.setdefault("tent",[])
    for i in range(N):
        a=math.radians(lerp(ring[0],ring[1],(i+.5)/N)); y,z=math.cos(a),math.sin(a); P=(C[0],C[1]+y*R,C[2]+z*R); ch=[]
        for s in range(segs):
            t=1/segs*L; w=spread*(1.2-s/segs*1.6); v=(dirx,y*w,z*w); l=math.sqrt(sum(c*c for c in v)); Q=tuple(P[j]+v[j]/l*t for j in range(3)); b=f"{pre}{i}s{s}"; m.bones[b]=(par if s==0 else ch[-1],P); q=lerp(r,r*.25,s/segs); q2=lerp(r,r*.25,(s+1)/segs); seg3(m,b,P,Q,q,q2,mat if (s+i)%2 else "armor2"); ch.append(b); P=Q
            if m.name in ("ammo","octo","squid"):
                axis=(w*dirx,-y,-z)
                for u in ((.32,.72) if m.name=="octo" else (.55,)):
                    center=tuple(Q[j]-(1-u)*t*v[j]/l+axis[j]*q*.8/l for j in range(3))
                    m.add(b,"steel",aim(f"pipe({n(q*.47)},{n(q*.28)},{n(q*.46)},segs=9)",center,axis))
        m.add(ch[-1],"fang",aim(f"cone({n(r*.24)},{n(r*.02)},{n(r*1.4)},segs=7)",tuple(P[j]+v[j]/l*r*.6 for j in range(3)),v)); m.rig["tent"].append(ch)
