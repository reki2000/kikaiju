"""艦艇風のセンサーと灯火: 固定式アレイ・回転レーダー・光学旋回球・投光器・航行灯"""
import math
from mechlib import *
from details import aim, mark
NO_MAST="spino stego dimetro tortoise porc arma amarga mammoth sperm".split()
def spy(m,b,P,u,s):
    """八角形の固定式アレイ"""
    c=abs(P[1])>.02 and not b.endswith("_l"); O=lambda k:[(s*k*math.cos(math.pi/8+i*math.pi/4),s*k*math.sin(math.pi/8+i*math.pi/4)) for i in range(8)]
    A=lambda mt,e:m.add(b,mt,aim(e,P,u),c)
    A("armor2",f"loft([({n(-s*.5)},{lst(O(.95))}),({n(s*.06)},{lst(O(1.24))}),({n(s*.16)},{lst(O(1.14))})])")
    g=",".join([f"box({n(s*3)},{n(s*.035)},{n(s*.1)}) | move(0,{n(k*s*.29)},{n(s*.23)})" for k in(-2,-1,0,1,2)]+[f"box({n(s*.035)},{n(s*3)},{n(s*.1)}) | move({n(k*s*.29)},0,{n(s*.23)})" for k in(-2,-1,0,1,2)])
    A("lens",f"loft([({n(s*.1)},{lst(O(1.0))}),({n(s*.22)},{lst(O(.97))})]) | cut(union([{g}]))"); A("glow",f"loft([({n(s*.1)},{lst(O(.96))}),({n(s*.185)},{lst(O(.95))})])")
    for i in range(4): a=math.pi/4+i*math.pi/2; A("steel",f"cyl({n(s*.07)},{n(s*.1)},segs=6) | move({n(s*1.13*math.cos(a))},{n(s*1.13*math.sin(a))},{n(s*.17)})")
def mast(m,b,P,s):
    """回転レーダーつき複合マスト"""
    x,_,z=P; A=lambda mt,e:m.add(b,mt,f"{e} | move({n(x)},0,{n(z)})"); H=s
    A("frame",f"loft([(0,{lst([(-s*.2,-s*.15),(s*.16,-s*.15),(s*.16,s*.15),(-s*.2,s*.15)])}),({n(H*.75)},{lst([(-s*.1,-s*.06),(s*.05,-s*.06),(s*.05,s*.06),(-s*.1,s*.06)])})])")
    A("armor",f"loft([({n(H*.3)},{lst([(-s*.21,-s*.14),(s*.13,-s*.14),(s*.13,s*.14),(-s*.21,s*.14)])}),({n(H*.5)},{lst([(-s*.17,-s*.12),(s*.12,-s*.12),(s*.12,s*.12),(-s*.17,s*.12)])})])"); A("glow",f"box({n(s*.3)},{n(s*.27)},{n(s*.03)}) | move({n(-s*.03)},0,{n(H*.4)})")
    A("steel",f"box({n(s*.05)},{n(s*.62)},{n(s*.04)}) | move({n(-s*.03)},0,{n(H*.6)})")
    for y in(-.29,.29): A("steel",f"cyl({n(s*.014)},{n(s*.5)},segs=6) | move({n(-s*.03)},{n(s*y)},{n(H*.84)})")
    i=len(m.rig.setdefault("radar",[])); f=f"rad{i}"; m.bone(f,(x-s*.02,z+H*.8),b); m.rig["radar"].append(f); mv=f" | move({n(x-s*.02)},0,{n(z+H*.8)})"
    m.add(f,"steel",f"cyl({n(s*.045)},{n(s*.12)},segs=10){mv}"); m.add(f,"armor2",f"{hull([(-s*.05,crect(-s*.36,s*.36,s*.05,s*.2,s*.03)),(s*.05,crect(-s*.42,s*.42,s*.03,s*.24,s*.03))])}{mv}"); m.add(f,"lens",f"box({n(s*.02)},{n(s*.74)},{n(s*.15)}) | move({n(s*.06)},0,{n(s*.135)}){mv}")
    m.rig.setdefault("nav",[]).append(dict(b=b,p=[x-s*.03,0,z+H*1.12],c="w",r=round(s*.16,3)))
def ball(m,b,P,s):
    """光学旋回球"""
    c=abs(P[1])>.02 and not b.endswith("_l"); A=lambda mt,e:m.add(b,mt,f"{e} | move({n(P[0])},{n(P[1])},{n(P[2])})",c)
    A("frame",f"cyl({n(s*.8)},{n(s*.7)},segs=16) | move(0,0,{n(s*.75)})"); A("armor2",f"sphere({n(s)},segs=18,rings=10) | cut(box({n(s)},{n(s*1.1)},{n(s*.8)}) | move({n(s*1.25)},0,0))"); A("lens",f"cyl({n(s*.3)},{n(s*.3)},segs=16,axis=x) | move({n(s*.68)},{n(s*.24)},0)"); A("glow",f"cyl({n(s*.15)},{n(s*.3)},segs=12,axis=x) | move({n(s*.7)},{n(-s*.28)},0)")
def lamp(m,b,P,u,s):
    """投光器"""
    c=abs(P[1])>.02 and not b.endswith("_l"); A=lambda mt,e:m.add(b,mt,aim(e,P,u),c)
    A("frame",f"revolve({lst([(0,-s*1.2),(s*.6,-s*1.1),(s*1.12,-s*.1),(s*1.12,s*.25),(s*.92,s*.25),(s*.88,0),(0,0)])},segs=18)"); A("lamp",f"cyl({n(s*.88)},{n(s*.12)},segs=18) | move(0,0,{n(s*.06)})"); A("steel",f"union([box({n(s*2)},{n(s*.07)},{n(s*.07)}) | move(0,0,{n(s*.22)}),box({n(s*.07)},{n(s*2)},{n(s*.07)}) | move(0,0,{n(s*.22)})])")
    mark(m,"vents",b,tuple(P[i]+u[i]*s*.3 for i in range(3)),u,k="lamp",r=round(s*.85,3))
def nav(m,b,P,r):
    for y,c in((abs(P[1]),"r"),(-abs(P[1]),"g")): q=b[:-2]+"_r" if b.endswith("_l") and y<0 else b; m.rig.setdefault("nav",[]).append(dict(b=q,p=[P[0],y,P[2]],c=c,r=round(r,3)))
def fit(m,T,lamps=1):
    if m.name in("mammoth",): return
    S=min(T.D,T.W*1.3); a,e=T.prof[0][0],T.prof[-1][0]; L=e-a
    for u,fx in((e-L*.09,.8),(a+L*.13,-.8)):
        w,tp,bt,zc=T.at(u); spy(m,T.bone(u),(T.x(u),w*.98,zc+(tp-zc)*.34),(fx,1,.42),S*.15)
    if m.name not in NO_MAST and S>.3: u=a+L*.2; p=T.top(u); mast(m,T.bone(u),(p[0],0,p[2]-S*.03),S*.75)
    if lamps: u=e; w,tp,bt,zc=T.at(u); lamp(m,T.bone(u),(T.x(u)+S*.1,w*.92,zc-(zc-bt)*.12),(1,.12,-.06),S*.085)
    u=a+L*.62; w,tp,bt,zc=T.at(u); 
    if m.rig.get("legs") is None or 1: ball(m,T.bone(u),(T.x(u),w*.42,bt-S*.02),S*.09)
class FT:
    """魚体の断面関数をTorso互換にする"""
    def __init__(s,X,f,z,D,W): s.X,s.f,s.z,s.D,s.W,s.prof=X,f,z,D,W,[(.52,),(.99,)]
    def x(s,u): return s.X(u)
    def at(s,u): w,t,b=s.f(u); return w,s.z+t,s.z-b,s.z
    def bone(s,u): return "root"
    def top(s,u,y=0): w,t,b=s.f(u); return (s.X(u),0,s.z+t)
