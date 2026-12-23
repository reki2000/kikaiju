"""武装6種と搭載位置。原点=取付面、x=前。bは骨、P=(x,y,z)、sは基準寸法、y≠0なら左右一対"""
import math
from mechlib import *
from details import aim, mark, decal, cable
N_=[0]
def o8(w,h,k=.5): return [(w,-h*k),(w,h*k),(w*k,h),(-w*k,h),(-w,h*k),(-w,-h*k),(-w*k,-h),(w*k,-h)]
def _p(m,b,P):
    y=abs(P[1])>.02 and not b.endswith("_l")
    return lambda mt,e:m.add(b,mt,f"{e} | move({n(P[0])},{n(P[1])},{n(P[2])})",y)
def _gun(m,b,P,o,k,r): mark(m,"vents",b,(P[0]+o[0],P[1]+o[1],P[2]+o[2]),(1,0,0),k="gun",g=k,r=round(r,3))
def base(A,s,h):
    A("frame",f"cone({n(s*.24)},{n(s*.17)},{n(h)},segs=12) | move(0,0,{n(h/2)})"); A("steel",f"pipe({n(s*.22)},{n(s*.16)},{n(s*.05)},segs=16) | move(0,0,{n(h*.9)})")
def can(m,b,P,s):
    """連装砲"""
    A=_p(m,b,P); h=s*.16; z=h+s*.17; base(A,s,h); q=s*.13
    A("frame2",f"{hull([(-s*.42,o8(s*.2,s*.1)),(-s*.3,o8(s*.29,s*.17)),(s*.1,o8(s*.27,s*.16)),(s*.36,o8(s*.17,s*.08))])} | move(0,0,{n(z)})"); A("armor",f"{hull([(-s*.3,o8(s*.12,s*.05)),(0,o8(s*.14,s*.06)),(s*.16,o8(s*.08,s*.03))])} | move(0,0,{n(z+s*.17)})")
    for y in(-q,q):
        A("frame2",f"cyl({n(s*.062)},{n(s*1.15)},segs=12,axis=x) | move({n(s*.75)},{n(y)},{n(z)})"); A("frame",f"cyl({n(s*.08)},{n(s*.34)},segs=12,axis=x) | move({n(s*.5)},{n(y)},{n(z)})"); A("frame",f"{hull([(s*1.18,crect(-s*.085,s*.085,-s*.055,s*.055,s*.02)),(s*1.42,crect(-s*.085,s*.085,-s*.055,s*.055,s*.02))])} | cut(union([{','.join(f'box({n(s*.03)},{n(s*.4)},{n(s*.06)}) | move({n(s*(1.25+i*.055))},0,0)' for i in range(3))}])) | move(0,{n(y)},{n(z)})")
        _gun(m,b,P,(s*1.45,y,z),"can",s*.09)
    decal(m,b,"haz",(P[0]-s*.1,P[1]+s*.28,P[2]+z),(0,1,0),s*.36)
def rail(m,b,P,s):
    """電磁加速砲"""
    A=_p(m,b,P); h=s*.14; z=h+s*.15; base(A,s,h)
    A("armor",f"{hull([(-s*.6,o8(s*.1,s*.08)),(-s*.45,o8(s*.17,s*.14)),(s*.2,o8(s*.17,s*.15)),(s*.42,o8(s*.12,s*.11))])} | move(0,0,{n(z)})")
    for q in(1,-1): A("frame",f"{hull([(s*.2,crect(-s*.07,s*.07,s*.035,s*.12,s*.02)),(s*1.5,crect(-s*.055,s*.055,s*.03,s*.085,s*.015)),(s*1.75,crect(-s*.03,s*.03,s*.03,s*.05,s*.008))])} | scale(1,1,{q}) | move(0,0,{n(z)})")
    A("glow",f"box({n(s*1.3)},{n(s*.03)},{n(s*.035)}) | move({n(s*.9)},0,{n(z)})")
    for i in range(4): A("steel",f"{hull([(s*(.5+i*.26),crect(-s*.09,s*.09,-s*.125+i*s*.008,s*.125-i*s*.008,s*.03)),(s*(.55+i*.26),crect(-s*.09,s*.09,-s*.125+i*s*.008,s*.125-i*s*.008,s*.03))])} | move(0,0,{n(z)})")
    for i in range(5): A("copper",f"box({n(s*.035)},{n(s*.3)},{n(s*.24)}) | move({n(-s*.38+i*s*.08)},0,{n(z+s*.03)})")
    _gun(m,b,P,(s*1.76,0,z),"rail",s*.1); decal(m,b,"code",(P[0]+s*.12,P[1]+s*.17,P[2]+z),(0,1,0),s*.3)
def gat(m,b,P,s,under=0):
    """回転機関砲"""
    A=_p(m,b,P); q=-1 if under else 1; h=s*.12; z=(h+s*.16)*q; A("frame",f"box({n(s*.3)},{n(s*.12)},{n(h*1.6)}) | move(0,0,{n(z*.4)})")
    A("frame2",f"{hull([(-s*.55,o8(s*.09,s*.09)),(-s*.42,o8(s*.17,s*.16)),(s*.18,o8(s*.17,s*.16)),(s*.3,o8(s*.13,s*.13))])} | move(0,0,{n(z)})"); A("steel",f"pipe({n(s*.15)},{n(s*.115)},{n(s*.08)},segs=18) | rot(0,90,0) | move({n(s*.34)},0,{n(z)})")
    A("armor",f"{hull([(-s*.36,o8(s*.12,s*.11)),(s*.02,o8(s*.12,s*.11))])} | move(0,{n(s*.24)},{n(z)})"); N_[0]+=1; f=f"gat{N_[0]}"; p=abs(P[1])>.02 and not b.endswith("_l"); c=f+"_l" if p or b.endswith("_l") else f
    y=P[1]; m.bone(c,(P[0]+s*.3,P[2]+z),b,y); m.rig.setdefault("spin",[]).extend([f+"_l",f+"_r"] if c!=f else [f])
    mv=f" | move({n(P[0])},{n(y)},{n(P[2]+z)})"; m.add(c,"frame2",f"union([{','.join(f'cyl({n(s*.03)},{n(s*.85)},segs=8,axis=x) | move({n(s*.76)},{n(s*.082*math.cos(i*math.pi/3))},{n(s*.082*math.sin(i*math.pi/3))})' for i in range(6))}]){mv}")
    for x,w in((.62,.05),(1.12,.07)): m.add(c,"frame",f"cyl({n(s*.128)},{n(s*w)},segs=18,axis=x) | move({n(s*x)},0,0){mv}")
    _gun(m,b,P,(s*1.22,0,z),"gat",s*.09)
def mis(m,b,P,s):
    """角型誘導弾発射機 (6連)"""
    A=_p(m,b,P); h=s*.12; z=h+s*.22; base(A,s,h); cell=[(i*s*.2,j*s*.19) for i in(-1,0,1) for j in(-.5,.5)]
    A("armor",f"{hull([(-s*.5,crect(-s*.24,s*.24,-s*.14,s*.14,s*.06)),(-s*.38,crect(-s*.33,s*.33,-s*.21,s*.21,s*.06)),(s*.4,crect(-s*.33,s*.33,-s*.21,s*.21,s*.06)),(s*.48,crect(-s*.3,s*.3,-s*.18,s*.18,s*.05))])} | cut(union([{','.join(f'cyl({n(s*.078)},{n(s*.6)},segs=6,axis=x) | move({n(s*.4)},{n(y)},{n(q)})' for y,q in cell)}])) | rot(0,-9,0) | move(0,0,{n(z)})")
    A("fang",f"union([{','.join(f'cone({n(s*.058)},{n(s*.008)},{n(s*.2)},segs=10) | rot(0,90,0) | move({n(s*.36)},{n(y)},{n(q)})' for y,q in cell)}]) | rot(0,-9,0) | move(0,0,{n(z)})"); A("frame",f"{hull([(-s*.34,crect(-s*.3,s*.3,-s*.18,s*.18,s*.05)),(s*.16,crect(-s*.3,s*.3,-s*.18,s*.18,s*.05))])} | rot(0,-9,0) | move(0,0,{n(z)})")
    A("frame2",f"{hull([(-s*.34,[(s*.2,s*.2),(s*.16,s*.25),(-s*.16,s*.25),(-s*.2,s*.2)]),(s*.3,[(s*.27,s*.2),(s*.23,s*.25),(-s*.23,s*.25),(-s*.27,s*.2)])])} | rot(0,-9,0) | move(0,0,{n(z)})"); _gun(m,b,P,(s*.52,0,z+s*.06),"mis",s*.2); decal(m,b,"num",(P[0]-s*.02,P[1]+s*.33,P[2]+z),(0,1,0),s*.36)
def beam(m,b,P,s):
    """光学砲: 冷却環と大口径レンズ"""
    A=_p(m,b,P); h=s*.14; z=h+s*.17; base(A,s,h)
    A("armor",f"{hull([(-s*.55,o8(s*.07,s*.07)),(-s*.36,o8(s*.18,s*.16)),(s*.2,o8(s*.17,s*.15)),(s*.3,o8(s*.13,s*.12))])} | move(0,0,{n(z)})")
    for i in range(4): A("steel" if i%2 else "copper",f"cyl({n(s*(.16-i*.008))},{n(s*.045)},segs=20,axis=x) | move({n(s*(.36+i*.09))},0,{n(z)})")
    A("frame",f"revolve({lst([(s*.09,0),(s*.12,0),(s*.17,s*.3),(s*.17,s*.4),(s*.13,s*.4),(s*.09,s*.1),(s*.09,0)])},segs=20) | rot(0,90,0) | move({n(s*.66)},0,{n(z)})"); A("glow",f"sphere({n(s*.125)},segs=18,rings=8) | scale(.45,1,1) | move({n(s*.93)},0,{n(z)})"); A("frame",f"cyl({n(s*.1)},{n(s*.5)},segs=14,axis=x) | move({n(s*.5)},0,{n(z)})")
    _gun(m,b,P,(s*1.0,0,z),"beam",s*.1); decal(m,b,"hot",(P[0]-s*.1,P[1]+s*.17,P[2]+z),(0,1,0),s*.3)
def torp(m,b,P,s):
    """三連装魚雷管"""
    A=_p(m,b,P); T=[(0,.13),(-.12,-.08),(.12,-.08)]
    A("frame2",f"{hull([(-s*.75,o8(s*.08,s*.08)),(-s*.5,o8(s*.27,s*.25)),(s*.4,o8(s*.29,s*.27)),(s*.55,o8(s*.24,s*.22))])} | cut(union([{','.join(f'cyl({n(s*.095)},{n(s*.8)},segs=16,axis=x) | move({n(s*.4)},{n(y*s)},{n(q*s)})' for y,q in T)}]))"); A("fang",f"union([{','.join(f'sphere({n(s*.08)},segs=14,rings=8) | scale(1.5,1,1) | move({n(s*.4)},{n(y*s)},{n(q*s)})' for y,q in T)}])"); A("glow",f"pipe({n(s*.3)},{n(s*.27)},{n(s*.05)},segs=20) | rot(0,90,0) | move({n(s*.1)},0,0)")
    A("frame",f"box({n(s*.5)},{n(s*.2)},{n(s*.5)}) | move(0,{n(-s*.14 if P[1]>.02 else 0)},{n(0 if P[1]>.02 else -s*.2)})"); _gun(m,b,P,(s*.6,0,0),"mis",s*.12); decal(m,b,"haz",(P[0]-s*.2,P[1]+s*.28,P[2]),(0,1,0),s*.4)
def blade(m,b,P,s):
    """側面の高周波ブレード"""
    A=_p(m,b,P); A("frame",f"cyl({n(s*.13)},{n(s*.2)},segs=14,axis=y)"); A("frame2",f"{fin([(s*.35,s*.09),(-s*.5,s*.14),(-s*.65,0),(-s*.5,-s*.14),(s*.35,-s*.09)],s*.16,s*.05)} | move(0,{n(s*.12)},0)")
    A("fang",f"{fin([(s*.3,s*.07),(s*1.25,s*.1),(s*1.75,s*.26),(s*1.3,-s*.05),(s*.3,-s*.09)],s*.06,s*.025)} | move(0,{n(s*.12)},0)"); A("glow",f"{fin([(s*.36,s*.02),(s*1.3,s*.055),(s*1.3,s*.035),(s*.36,-s*.01)],s*.075,s*.003)} | move(0,{n(s*.12)},0)")
def rack(m,b,P,s):
    """翼下の誘導弾"""
    A=_p(m,b,P); A("frame",f"box({n(s*.5)},{n(s*.07)},{n(s*.22)}) | move(0,0,{n(-s*.08)})"); z=-s*.26
    A("fang",f"{hull([(-s*.62,o8(s*.08,s*.08)),(s*.45,o8(s*.09,s*.09)),(s*.6,o8(s*.07,s*.07)),(s*.82,o8(s*.012,s*.012))])} | move(0,0,{n(z)})"); A("frame2",f"cyl({n(s*.095)},{n(s*.08)},segs=14,axis=x) | move({n(s*.3)},0,{n(z)})")
    for a in(45,135): A("steel",f"{hull([(-s*.62,crect(-s*.2,s*.2,-s*.008,s*.008,s*.002)),(-s*.36,crect(-s*.09,s*.09,-s*.008,s*.008,s*.002))])} | rot({a},0,0) | move(0,0,{n(z)})")
    _gun(m,b,P,(s*.85,0,z),"mis",s*.09)
F=dict(can=can,rail=rail,gat=gat,mis=mis,beam=beam,torp=torp,blade=blade,rack=rack)
def put(m,kind,b,P,s,**k): F[kind](m,b,P,s,**k)
# ---- 種ごとの搭載 "位置:武装" top=背 sho=肩 bel=腹 flk=脇 ----
L={k:v.split() for k,v in dict(raptor="sho:blade bel:gat",spino="sho:can bel:gat",allo="sho:rail bel:gat",carno="top:can sho:gat",dilo="top:beam sho:blade",theri="top:mis bel:gat",ovi="top:gat",pachy="top:rail bel:gat",galli="top:beam bel:gat",
 styraco="top:mis sho:can",proto="top:can",stego="sho:mis bel:gat",ankylo="sho:gat bel:can",brachio="top:rail sho:mis bel:gat",diplo="top:beam sho:can bel:gat",amarga="top:can sho:mis",para="top:gat sho:beam",iguano="top:can sho:blade",dimetro="flk:can",
 lion="top:beam sho:blade",tiger="top:can sho:gat",cheetah="top:gat sho:blade",saber="top:mis sho:blade",panther="top:rail bel:gat",fox="top:beam bel:gat",hyena="top:can bel:gat",bear="top:mis sho:can",wolverine="top:gat sho:blade",
 horse="top:rail bel:gat",deer="top:mis bel:gat",moose="top:can bel:gat",gazelle="top:beam bel:gat",bull="top:can sho:gat",bison="top:mis sho:gat",ram="top:gat sho:can",giraffe="top:mis bel:gat",elephant="top:can sho:gat bel:mis",rhino="top:rail sho:gat",hippo="top:mis sho:can",boar="top:can sho:blade",anteater="top:beam bel:gat",
 gorilla="top:rail bel:gat",baboon="top:mis bel:gat",rabbit="top:mis",mouse="top:gat",porc="sho:gat",arma="sho:can",roo="top:gat sho:blade",eagle="bel:gat",falcon="bel:can",owl="bel:beam",crow="bel:gat",ostrich="top:mis bel:gat",terror="top:can bel:gat",rooster="top:gat",ptera="bel:beam",quetz="bel:can",archaeo="bel:gat",bat="bel:beam",
 croc="top:can flk:mis",komodo="top:gat flk:blade",chame="top:beam",frilliz="top:gat",tortoise="shell:can",cobra="top:beam",python="top:can",frog="top:mis",trilo="top:gat",beetle="top:can",stag="top:rail",mantis="abd:gat",ant="top:gat",bee="und:gat",dragonfly="und:beam",hopper="und:mis",moth="und:mis",spider="top:beam",scorpion="top:mis",centi="top:gat",crab="top:can",lobster="top:rail",squid="top:torp",octo="top:torp",ammo="flk:torp").items()}
def torso(m,T,lim=(0,1),air=0):
    """胴体Torsoへの搭載"""
    S=min(T.D,T.W*1.3); U=lambda t:T.U(t,lim)
    for q in L.get(m.name,[]):
        w,k=q.split(":")
        if w=="top": u=U(.6) if not T.waist else .78; p=T.top(u); put(m,k,T.bone(u),(p[0],0,p[2]-S*.03),S*(1.12 if k!="torp" else 1.0) if k!="torp" else S*.9)
        if w=="sho": u=U(.93) if not T.waist else .7; a,tp,bt,zc=T.at(u); put(m,k,T.bone(u),(T.x(u),a*1.0+S*.2,zc+(tp-zc)*(.5 if k!="blade" else .28)),S*(.62 if k!="blade" else .72)); 
        if w=="flk": u=U(.5); a,tp,bt,zc=T.at(u); put(m,k,T.bone(u),(T.x(u),a*1.0+S*.2,zc-(tp-zc)*.05),S*.55)
        if w=="bel": u=U(.62); a,tp,bt,zc=T.at(u); (gat(m,T.bone(u),(T.x(u),0,bt+S*.03),S*.72,under=1) if k=="gat" else put(m,k,T.bone(u),(T.x(u),0,bt-S*.4),S*.62))
        if w=="und": u=U(.6); a,tp,bt,zc=T.at(u); put(m,k,T.bone(u),(T.x(u),a*.75,bt-S*.35),S*.6)
