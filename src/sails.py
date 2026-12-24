"""可動背びれ: 1枚ごとに独立した骨。根元に駆動モーター・歯車・油圧筒、骨組みの間に装置、全体に配管と電線を張る。"""
import math
from mechlib import *
from details import aim, bez
import plans
lerp=lambda a,b,t:a+(b-a)*t
def mast(m,b,nm,P,w,H,h,kind,k,tilt=0,big=1,kite=0):
    """b=取り付け先, nm=背びれの骨, P=(x,y,z)根元, w=奥行き, H=高さ, h=列全体の代表高さ(部品の太さの基準)"""
    h=min(h,w*2.9); px,py,pz=P; pair=nm.endswith("_l"); hz=h*.075; Z=pz+hz; m.bone(nm,(px,Z),b,py); m.rig.setdefault("sail",[]).append([nm,round(k,3)])
    tl=(f" | rot({n(-tilt)},0,0)" if tilt else "")+f" | move({n(px)},{n(py)},{n(Z)})"; A=lambda mt,e,bn=nm:m.add(bn,mt,e+tl)
    a=math.radians(tilt); W=lambda x,y,z:(px+x,py+y*math.cos(a)+z*math.sin(a),Z-y*math.sin(a)+z*math.cos(a)) # 局所→全体
    xf=lambda f:w*(.36-.12*f); xr=lambda f:w*(-.50+.06*f); t=h*.034; S=(1,-1); tf=1.55 if kite else 1
    # 骨組み: 前後の支柱+横桟+筋交い
    A("frame2",f"cone({n(h*.03)},{n(h*.014)},{n(H*1.06)},segs=10) | rot(0,{n(-math.degrees(math.atan2(w*.12,H)))},0) | move({n((xf(0)+xf(1))/2)},0,{n(H*.5)})")
    A("frame2",rod((xr(.05),0,H*.05),(xr(.93),0,H*.93),h*.015,8))
    for f in((.07,.36,.40,.69,.73) if kite else (.07,.31,.34,.585,.62)): A("steel",rod((xr(f),0,H*f),(xf(f),0,H*f),h*.011,6))
    A("steel",rod((xr(.08),0,H*.08),(xf(.35),0,H*.35),h*.008,6)); A("steel",rod((xf(.08),0,H*.08),(xr(.35),0,H*.35),h*.008,6))
    cell=lambda f0,f1,d=.05:[(xr(f0)+w*d,H*f0),(xf(f0)-w*d,H*f0),(xf(f1)-w*d,H*f1),(xr(f1)+w*d,H*f1)]
    if pair==1 and kite:
        A("armor2",fin([(xr(.40)-w*.10,H*.42),(xf(.40)+w*.10,H*.42),(xf(.6)+w*.24,H*.60),(xf(.8)+w*.06,H*.88),(0,H*1.18),(xr(.8)-w*.04,H*.88),(xr(.6)-w*.24,H*.60)],t*1.5,t*.55)); A("armor",fin([(xr(.1)+w*.08,H*.33),(xr(.1)+w*.0,H*.40),(xf(.1)-w*.0,H*.40),(xf(.1)-w*.08,H*.33)],t*1.2,t*.3))
    else: A("armor2" if kind%2 else "armor",fin(cell(.33,.59,.0),t*1.1,t*.3))
    if not kite: A("armor" if kind%2 else "armor2",fin([(xr(.63)+w*.0,H*.63),(xf(.63)-w*.0,H*.63),(xf(.9)-w*.0,H*.92),(xf(1)-w*.06,H*1.0),(w*.02,H*1.06),(xr(.95)+w*.03,H*.95)],t*.9,t*.28))
    cx=(xf(.86)+xr(.86))/2; A("glow",f"box({n(w*.42)},{n(t*1.25*tf)},{n(H*.022)}) | rot(0,-6,0) | move({n(cx)},0,{n(H*.82)})"); A("rubber",f"union([{','.join(f'box({n(w*.36)},{n(t*1.12*tf)},{n(H*.012)}) | move({n(cx)},0,{n(H*(.865+.03*i))})' for i in range(3))}])")
    if kind%2==0: A("steel",rod((xf(1)-w*.02,0,H*1.02),(xf(1)-w*.06,0,H*1.2),h*.007,6)); A("lamp",f"sphere({n(h*.018)},segs=10,rings=6,at={tup((xf(1)-w*.06,0,H*1.2))})")
    # 下段: 冷却ファン or 放熱羽板+変圧器
    bz=H*(.215 if kite else .195); bx=(xf(.2)+xr(.2))/2; rf=min(w*.36,H*.135)
    if kind%2==0:
        A("frame",f"pipe({n(rf*1.12)},{n(rf*.94)},{n(t*2.4)},segs=24) | rot(90,0,0) | move({n(bx)},0,{n(bz)})"); A("heat",f"pipe({n(rf*1.02)},{n(rf*.95)},{n(t*2.6)},segs=24) | rot(90,0,0) | move({n(bx)},0,{n(bz)})")
        fb=nm[:-2]+"f_l" if pair else nm+"f"; c=W(bx,0,bz); m.bone(fb,(c[0],c[2]),nm,c[1]); m.rig.setdefault("gears",[]).extend([fb,fb[:-2]+"_r"] if pair else [fb])
        A("steel",f"union([{','.join(f'box({n(rf*.3)},{n(t*.5)},{n(rf*.86)}) | rot(0,0,24) | move(0,0,{n(rf*.5)}) | rot(0,{60*i},0)' for i in range(6))}]) | move({n(bx)},0,{n(bz)})",fb); A("cap",f"cyl({n(rf*.26)},{n(t*2.2)},segs=14,axis=y) | move({n(bx)},0,{n(bz)})",fb)
        for s in S: A("frame",f"union([box({n(rf*2.1)},{n(t*.3)},{n(rf*.09)}),box({n(rf*.09)},{n(t*.3)},{n(rf*2.1)})]) | rot(0,45,0) | move({n(bx)},{n(s*t*1.45)},{n(bz)})")
    else:
        A("heat",f"box({n(w*.5)},{n(t*.3)},{n(H*.2)}) | move({n(bx)},0,{n(bz)})")
        for i in range(6): A("copper" if i%2 else "steel",f"box({n(w*.56)},{n(t*2.2)},{n(H*.012)}) | rot(24,0,0) | move({n(bx)},0,{n(bz-H*.09+H*.036*i)})")
        for s in S: A("frame",f"box({n(w*.05)},{n(t*2.6)},{n(H*.24)}) | move({n(bx+s*w*.3)},0,{n(bz)})")
    # 中段: 装置を両面に
    mz=H*(.545 if kite else .46); mx=(xf(.54)+xr(.54))/2; mw=(xf(.54)-xr(.54))*.8; mh=H*(.2 if kite else .17)
    for s in S:
        y=s*t*.5*tf
        if kind==0: # 蓄電器列
            K=3; r=min(mw/K*.38,h*.04)
            for i in range(K):
                x=mx+(i-(K-1)/2)*mw/K; A("frame2",f"cyl({n(r)},{n(mh*.86)},segs=14) | move({n(x)},{n(y+s*r*.7)},{n(mz)})"); A("glow",f"cyl({n(r*1.05)},{n(mh*.07)},segs=14) | move({n(x)},{n(y+s*r*.7)},{n(mz+mh*.24)})"); A("steel",f"cyl({n(r*.6)},{n(mh*1.0)},segs=10) | move({n(x)},{n(y+s*r*.7)},{n(mz)})")
            A("steel",f"box({n(mw)},{n(r*.5)},{n(mh*.07)}) | move({n(mx)},{n(y+s*r*1.5)},{n(mz-mh*.16)})")
        elif kind==1: # 電探パネル
            A("frame",f"box({n(mw)},{n(t*.9)},{n(mh)}) | move({n(mx)},{n(y)},{n(mz)})"); C,Rw=3,4; A("lens",f"box({n(mw*.88)},{n(t*.3)},{n(mh*.86)}) | move({n(mx)},{n(y+s*t*.42)},{n(mz)})")
            A("steel","union(["+",".join(f"box({n(mw*.88/C*.74)},{n(t*.34)},{n(mh*.86/Rw*.7)}) | move({n(mx+(i-(C-1)/2)*mw*.88/C)},{n(y+s*t*.58)},{n(mz+(j-(Rw-1)/2)*mh*.86/Rw)})" for i in range(C) for j in range(Rw))+"])")
        elif kind==2: # 熱交換コイル
            K=5; pts=[]
            for i in range(K+1): z=mz-mh*.45+mh*.9*i/K; q=[mx-mw*.42,mx+mw*.42]; q=q if i%2 else q[::-1]; pts+=[(q[0],y+s*h*.016,z),(q[1],y+s*h*.016,z)]
            A("copper",f"tube({lst(pts)},r={n(h*.0105)})"); 
            for x in(-.3,.3): A("frame",f"box({n(mw*.07)},{n(h*.05)},{n(mh*1.02)}) | move({n(mx+mw*x)},{n(y+s*h*.008)},{n(mz)})")
        else: # 弁箱と計器
            A("frame2",f"box({n(mw*.5)},{n(h*.05)},{n(mh*.8)}) | move({n(mx-mw*.2)},{n(y)},{n(mz)})"); A("glow",f"box({n(mw*.3)},{n(h*.054)},{n(mh*.09)}) | move({n(mx-mw*.2)},{n(y)},{n(mz+mh*.24)})")
            for i in range(3): A("cap" if i else "copper",f"cyl({n(h*.02)},{n(h*.03)},segs=12,axis=y) | move({n(mx+mw*.28)},{n(y+s*h*.012)},{n(mz+(i-1)*mh*.3)})"); A("steel",rod((mx+mw*.05,y+s*h*.016,mz+(i-1)*mh*.3),(mx+mw*.28,y+s*h*.016,mz+(i-1)*mh*.3),h*.007,6))
        # 冷却管(前縁)・戻り管(後縁)・電線の束
        o=s*h*.034; pipe=[(xf(0)-w*.02,o,-hz*.2),(xf(.3)+w*.05,o*1.1,H*.3),(xf(.6)+w*.05,o*1.1,H*.62),(mx+mw*.3,s*t*.9*tf,mz+mh*.44)]; A("copper",cable(pipe,h*.0125,14))
        back=[(xr(0)+w*.1,o,-hz*.2),(xr(.3)-w*.07,o*1.2,H*.25),(xr(.5)-w*.05,o,H*.5),(mx-mw*.36,s*t*.9*tf,mz+mh*.3)]; A("rubber",cable(back,h*.016,14))
        for q in(.3,.62): c=bez(pipe,q); A("steel",f"cyl({n(h*.0185)},{n(h*.02)},segs=10) | move({n(c[0])},{n(c[1])},{n(c[2])})")
        for i,mt in enumerate(("rubber","cap","rubber","copper")[:2 if pair else 4]): z1=(mz-mh*.45,mz-mh*.2,H*.80,H*.76)[i]; x1=mx+mw*(-.3+.2*i); sag=w*(.1+.07*i)*(1 if i%2 else -1); A(mt,cable([(w*(.1-.07*i),s*h*.045,-hz*.1),(w*.05+sag,s*h*(.075+.012*i),H*.16),(x1-sag*.6,s*h*(.07+.01*i),z1-H*.13),(x1,s*t*.45*tf,z1)],h*.0062,14))
    # 根元: 軸受け・モーター・減速歯車・端子箱
    G=lambda mt,e:m.add(b,mt,e+f" | move({n(px)},{n(py)},{n(Z)})"); r=h*.052*big; L=h*.25*(.62 if pair else 1)
    A("frame",f"cyl({n(r*.8)},{n(h*.09)},segs=16,axis=y)"); A("frame2",f"{hull([(-r*1.3,crect(-h*.03,h*.03,-r*.5,r*1.2,r*.2)),(r*2.0,crect(-h*.03,h*.03,-r*.5,r*1.5,r*.2))])}")
    G("frame",f"{hull([(-w*.42,crect(-L*.62,L*.62,-hz*1.6,-hz*.55,hz*.2)),(w*.40,crect(-L*.62,L*.62,-hz*1.6,-hz*.55,hz*.2))])}")
    for s in S:
        G("frame2",f"{fin([(-r*1.8,-hz),(r*1.8,-hz),(r*.95,r*.75),(-r*.95,r*.75)],h*.022,h*.005)} | move(0,{n(s*h*.062)},0)")
        G("frame",f"cyl({n(r)},{n(L*.42)},segs=20,axis=y) | move(0,{n(s*(h*.075+L*.21))},0)"); G("copper",f"union([{','.join(f'cyl({n(r*1.16)},{n(L*.03)},segs=20,axis=y) | move(0,{n(s*(h*.09+L*.07*i))},0)' for i in range(5))}])"); G("cap",f"cyl({n(r*.66)},{n(L*.08)},segs=16,axis=y) | move(0,{n(s*(h*.075+L*.45))},0)")
        # 端子箱と3相の引き込み線
        jb=(-w*.30,s*(h*.10+L*.12),-hz*.25); G("armor2",f"box({n(w*.15)},{n(L*.24)},{n(hz*.8)}) | move({n(jb[0])},{n(jb[1])},{n(jb[2])})"); G("glow",f"box({n(w*.05)},{n(L*.05)},{n(hz*.86)}) | move({n(jb[0]+w*.03)},{n(jb[1])},{n(jb[2])})")
        for i,mt in enumerate(("rubber","copper","cap")): yy=jb[1]+(i-1)*L*.075; G(mt,cable([(jb[0],yy,jb[2]+hz*.3),(jb[0]-w*.05,yy,jb[2]+hz*1.4),(min(-r*1.2,jb[0]*.8),yy,r*1.8),(-r*.2,yy,r*.92)],h*.0068,8))
    # 歯車: 背びれ側の扇形歯車とモーター側の小歯車(回転する)
    gy=h*.036; g=lambda R,N,T_,x,z:f"loft([({n(-T_/2)},{lst(plans.gearp(R,N,.14))}),({n(T_/2)},{lst(plans.gearp(R,N,.14))})]) | rot(90,0,0) | move({n(x)},{n(gy)},{n(z)})"
    A("steel",g(r*1.55,18,h*.014,0,0)); q=(r*2.35,-r*.35); pn=nm[:-2]+"g_l" if pair else nm+"g"; m.bone(pn,(px+q[0],Z+q[1]),b,py); m.rig.setdefault("gears",[]).extend([pn,pn[:-2]+"_r"] if pair else [pn]); m.add(pn,"copper",g(r*.86,10,h*.018,*q)+f" | move({n(px)},{n(py)},{n(Z)})")
    # 起倒用の油圧筒
    e=W(xr(.36)+w*.08,h*.02,H*.33); e0=(px-w*.47,py+(h*.055),pz+hz*.35); m.piston(b,e0,nm,e,h*.017)
    return dict(b=b,nm=nm,top=lambda f,x:W(x(f),0,H*f),xf=xf,xr=xr,jb=(px-w*.30,py+h*.10+L*.12,Z-hz*.2),w=w)
def row(m,T,us,h,pair=0,shape=lambda t:.35+.65*math.sin(math.pi*(.12+.8*t)),depth=1,tag="sl",tilt=0,kite=0):
    """背に沿って背びれを並べ、頂部の張線と根元の電源幹線でつなぐ"""
    M=[]; w=T.L*(us[1]-us[0])*depth; N=len(us)
    for i,u in enumerate(us):
        t=i/(N-1); p=T.top(u); y=T.W*pair; M.append(mast(m,T.bone(u),f"{tag}{i}"+("_l" if pair else ""),(p[0],y,p[2]-h*.01),w,h*shape(t),h,(i*(1 if N%2 else 3)+(i//4))%4,t,tilt,1,kite))
    for a,c in zip(M,M[1:]):
        for f in(.92,.56): m.piston(a["nm"],a["top"](f,a["xf"]),c["nm"],c["top"](f,c["xr"]),min(h,w*2.9)*.008)
        r=h*.02; A,C=a["jb"],c["jb"]; h_=min(h,w*2.9); r=h_*.018; dz=h_*.04
        for sy in((1,) if not pair else (1,)): m.hose(a["b"],[(A[0],A[1],A[2]),(lerp(A[0],C[0],.3),A[1]+h_*.05,A[2]-dz),(lerp(A[0],C[0],.7),C[1]+h_*.05,C[2]-dz),(C[0],C[1],C[2])],r,True,N=9)
    return M
def neckfin(m,i,N):
    """首の棘: 根元の小型モーター、棘の間の張線、棘に沿う電線(アマルガ型)"""
    bn=f"neck{i}"; A=m.bones[bn][1]; nx=f"neck{i+1}" if i<N else "head"; B=m.bones[nx][1]; A,B=(A[0],A[2]),(B[0],B[2]) if len(B)>2 else B
    L=math.dist(A,B); u=((B[0]-A[0])/L,(B[1]-A[1])/L); w=lerp(.42*.93,.2*.84,(i-.5)/N); h=w*3.2; o=(A[0]+u[0]*L*.4-u[1]*w*.8,A[1]+u[1]*L*.4+u[0]*w*.8)
    tl=lambda s:f" | rot({n(-s*34)},0,0) | move({n(o[0])},{n(s*w*.5)},{n(o[1])})"
    for s in(-1,1):
        A_=lambda mt,e:m.add(bn,mt,e+tl(s))
        A_("frame",f"cyl({n(w*.2)},{n(w*.62)},segs=16,axis=y) | move(0,0,{n(h*.06)})"); A_("cap",f"cyl({n(w*.14)},{n(w*.76)},segs=14,axis=y) | move(0,0,{n(h*.06)})"); A_("copper",f"union([cyl({n(w*.225)},{n(w*.05)},segs=16,axis=y) | move(0,{n(-w*.17)},{n(h*.06)}),cyl({n(w*.225)},{n(w*.05)},segs=16,axis=y) | move(0,{n(w*.17)},{n(h*.06)})])")
        for y in(-1,1): A_("rubber",cable([(h*.10,y*w*.16,h*.02),(h*.16,y*w*.2,h*.34),(-h*.12,y*w*.18,h*.5),(-h*.42,y*w*.09,h*.70)],w*.035,12)); A_("copper",cable([(-h*.14,y*w*.16,h*.0),(-h*.34,y*w*.22,h*.28),(-h*.42,y*w*.18,h*.42),(-h*.58,y*w*.09,h*.66)],w*.03,12))
        A_("glow",f"box({n(h*.05)},{n(w*.2)},{n(h*.16)}) | rot(0,-36,0) | move({n(-h*.36)},0,{n(h*.56)})")
        if i<N: # 次の棘の先へ張る線
            q=math.radians(-s*34); tip=lambda O,k,x,z:(O[0]+x*k,s*w*.5*k-z*k*math.sin(q),O[1]+z*k*math.cos(q))
            C=m.bones[f"neck{i+2}" if i+1<N else "head"][1]; C=(C[0],C[2]) if len(C)>2 else C; l2=math.dist(B,C); v=((C[0]-B[0])/l2,(C[1]-B[1])/l2); k=lerp(.42*.93,.2*.84,(i+.5)/N)/w; o2=(B[0]+v[0]*l2*.4-v[1]*w*k*.8,B[1]+v[1]*l2*.4+v[0]*w*k*.8)
            m.pis=getattr(m,"pis",[]); m.pis.append([bn,tip(o,1,-h*.6,h*.85),nx,tip(o2,k,-h*.6,h*.85),w*.03])
