import math, sails
"""100種の定義。(id, カテゴリ, 機体名, 型, パレット, 生成関数)"""
import math
from mechlib import *
from plans import *
import plans as p, details as d
PAL=dict(bw=((.05,.055,.07),(.88,.89,.88),(.3,.85,1),"#e8ecec"), # 主装甲, 副装甲, 発光, 標識インク
 ivory=((.82,.80,.74),(.55,.16,.10),(1,.45,.12),"#2a1a16"), steel=((.62,.68,.72),(.13,.17,.22),(.3,.8,1),"#18222c"), black=((.07,.075,.09),(.55,.42,.16),(1,.72,.2),"#e6d9b0"), blue=((.10,.26,.55),(.85,.86,.86),(.3,.9,1),"#f4f1e6"),
 teal=((.06,.36,.36),(.88,.76,.45),(.4,1,.75),"#f4edd8"), olive=((.30,.34,.16),(.12,.13,.12),(1,.6,.15),"#efe6c4"), sand=((.70,.56,.36),(.28,.20,.14),(.3,.85,1),"#2a1d12"), orange=((.80,.34,.06),(.12,.13,.15),(.3,.9,1),"#1c1512"),
 crimson=((.48,.05,.07),(.16,.16,.18),(1,.75,.3),"#f0e4d0"), green=((.10,.38,.16),(.80,.74,.30),(.75,1,.3),"#f2ecd2"), violet=((.26,.14,.42),(.74,.70,.80),(.85,.4,1),"#efe8f6"), white=((.86,.87,.87),(.10,.32,.44),(.25,.85,1),"#142a36"),
 gold=((.72,.52,.16),(.30,.07,.07),(1,.35,.2),"#24140c"), gray=((.34,.36,.38),(.72,.24,.06),(1,.5,.15),"#f0ece2"), rust=((.42,.20,.11),(.60,.58,.50),(.4,1,.6),"#f0e4d0"), navy=((.07,.12,.24),(.62,.66,.70),(1,.35,.3),"#e8e6dc"), pink=((.74,.36,.40),(.88,.84,.80),(.4,1,.95),"#30161a"))
def T(m,xs,r0,r1,par,spike=None):
    import build; return build.tail(m,xs,r0,r1,par,spike=spike)
def Q(*a,**k): return lambda m:quad(m,T,*a,**k)
def B2(*a,**k): return lambda m:biped(m,T,*a,**k)
def C(*a,**k): return lambda m:crawl(m,T,*a,**k)
def S(*a,**k): return lambda m:snake(m,T,*a,**k)
def F(*a,**k): return lambda m:flyer(m,T,*a,**k)
def W(*a,**k): return lambda m:fish(m,T,*a,**k)
def I(*a,**k): return lambda m:bug(m,T,*a,**k)
CATN=[("dino2","二足恐竜"),("dino4","四足恐竜"),("carn","猛獣"),("herb","大型草食獣"),("small","霊長・小型獣"),("wing","鳥・翼竜"),("rept","爬虫・両生"),("sea","海・古生代"),("bug","昆虫・節足")]
# ---- 追加造形 ----
def x_spino(m,B): sails.row(m,B,[-.1,.06,.22,.38,.54,.70,.86],2.5)
def x_dimetro(m,B): sails.row(m,B,[-.12,.05,.22,.39,.56,.73,.90,1.07],2.3)
def x_stego(m,B): sails.row(m,B,[-.2,.0,.2,.4,.6,.8,1.0],1.45,pair=.26,tilt=14,kite=1,shape=lambda t:.45+.55*math.sin(math.pi*(.1+.8*t)))
def x_amarga(m,B): # 首から背へ続く左右2列の帆
    sails.row(m,B,[-.12,.12,.36,.60,.84,1.06],1.25,pair=.24,tilt=9,shape=lambda t:.55+.45*t)
    for i in range(1,7): sails.neckfin(m,i,6)
def x_ankylo(m,B): spikes(m,B,[-.15,.1,.35,.6,.85],(.35,),.36); spikes(m,B,[-.1,.2,.5,.8],(1.0,),.8)
def x_porc(m,B):
    for i in range(6):
        for y in(0,.4,.75):
            q=B.top(-.2+i*.2,y); h=1.5-.12*i; m.add(B.bone(-.2+i*.2),"steel" if i%2 else "fang",aim(f"cone({n(.035)},.004,{n(h)},segs=6)",(q[0]-h*.32,q[1]*1.05,q[2]+h*.26),(-.8,y*.55,.62)),y!=0)
def x_arma(m,B):
    for i in range(6): u=-.2+i*.24; w,tp,bt,zc=B.at(u); s=B.L*.1; m.add(B.bone(u),"armor2" if i%2 else "armorS",saddle(B.x(u)-s,B.x(u)+s,*(2*[dict(w=w*1.16,tw=w*.52,top=tp+.07,st=zc+(tp-zc)*.5,lo=zc-(zc-bt)*.5,lw=w*1.14)]),.05,.03))
def x_gorilla(m,B):
    q=B.top(.98,.8); m.add("chest","armor2",f"{hull([(-.35,oct8(.2,.2)),(-.25,oct8(.3,.32)),(.2,oct8(.32,.34)),(.36,oct8(.2,.22))])} | move({n(q[0])},{n(q[1]*1.25)},{n(q[2])})",True)
def x_bison(m,B): 
    for i in range(5): q=B.top(.55+i*.16); m.add("chest","armor2" if i%2 else "armor",fin([(q[0]+.2,q[2]-.1),(q[0]-.05,q[2]+.4),(q[0]-.4,q[2]+.36),(q[0]-.25,q[2]-.1)],.5,.1))
def x_camouflage(m,B): pass
def x_lure(m,X,f,z): 
    a=X(.96); t=f(.96)[1]; pts=[(a,0,z+t),(a+.2,0,z+t+1.1),(a+1.6,0,z+t+1.3),(a+1.9,0,z+t+.45)]; m.add("chest","steel",cable(pts,.05,14)); m.add("chest","glow",f"sphere(.2,segs=14,rings=8,at={tup(pts[-1])})"); m.add("chest","copper",f"torus(.2,.035,segs=16,rings=6) | move({n(pts[-1][0])},0,{n(pts[-1][2])})")
def x_bill(m,X,f,z): x=X(1)+1.05; m.add("head","fang",f"{hull([(0,oct8(.13,.1)),(.3,oct8(.09,.07)),(2.3,oct8(.012,.012))])} | move({n(x)},0,{n(z-.02)})")
def x_mammoth(m,B):
    """移動要塞: 垂れ装甲の重ね葺き・背甲の砲塔・艦橋・手すり"""
    import arms; W_,D=B.W,B.D
    for row,(k,ln) in enumerate(((.42,.62),(.02,.66),(-.36,.6))): # 毛皮のように重なる短冊装甲
        for i in range(9):
            u=-.18+i*.155+(.075 if row%2 else 0); w,tp,bt,zc=B.at(u); z=zc+(tp-zc)*k if k>0 else zc+(zc-bt)*k; h=D*ln; q=B.L*.074; y=w*(1.17-.01*row)+.07*(2-row)
            m.add(B.bone(u),("armor","armor2","armorS")[(i+row*2)%3],f"{plate([(-q,0),(q,0),(q*.95,-h*.72),(q*.1,-h),(-q*.95,-h*.7)],0,.11,.035)} | rot({n(-7-row*4)},0,0) | move({n(B.x(u))},{n(y)},{n(z)})",True)
            if row==1 and i%2: m.add(B.bone(u),"steel",f"cyl(.035,.06,segs=6,axis=y,at={lst([(B.x(u),y+.13,z-.12)])})",True)
    p=B.top(.36); X,Z=p[0],p[2]
    m.add("root","frame",f"{hull([(X-1.25,crect(-.62,.62,Z-.25,Z+.12,.08)),(X+1.2,crect(-.62,.62,Z-.25,Z+.2,.08))])}"); m.add("root","armor2",f"{hull([(X-1.2,crect(-.7,.7,Z+.1,Z+.2,.04)),(X+1.15,crect(-.7,.7,Z+.16,Z+.26,.04))])}")
    # 艦橋
    bx=X-.62; m.add("root","armor",f"{hull([(bx-.5,crect(-.3,.3,Z+.18,Z+.7,.08)),(bx-.36,crect(-.42,.42,Z+.18,Z+.92,.1)),(bx+.28,crect(-.4,.4,Z+.18,Z+.9,.1)),(bx+.5,crect(-.3,.3,Z+.18,Z+.62,.08))])} | cut(box(1.2,2,.1,at=({n(bx+.34)},0,{n(Z+.7)})))"); m.add("root","glow",f"{hull([(bx-.2,crect(-.37,.37,Z+.62,Z+.78,.03)),(bx+.36,crect(-.33,.33,Z+.62,Z+.76,.03))])}")
    m.add("root","steel",f"union([{','.join(f'cyl(.02,{n(h)},segs=8) | move({n(bx+a)},{n(b)},{n(Z+.9+h/2)})' for a,b,h in((-.2,.2,1.1),(-.28,-.18,.8),(.02,-.22,.5)))}])"); m.add("root","armor2",f"box(.05,.62,.2) | move({n(bx+.0)},0,{n(Z+1.3)})"); m.add("root","steel",f"cyl(.028,.5,segs=8) | move({n(bx)},0,{n(Z+1.05)})"); m.add("root","glow",f"sphere(.05,segs=10,rings=6,at=[({n(bx-.2)},.2,{n(Z+2.02)}),({n(bx-.28)},-.18,{n(Z+1.72)})])")
    # 主砲と対空砲
    q=B.top(.84); m.add("chest","armorS",f"cyl(.62,.16,segs=16) | move({n(q[0])},0,{n(q[2])})"); arms.put(m,"can","chest",(q[0],0,q[2]+.02),1.75); arms.put(m,"gat","chest",(B.x(.86),W_*1.18,B.at(.86)[3]+D*.5),.62); arms.put(m,"mis","hips",(B.x(.02),W_*.62,B.top(.02,.6)[2]+.02),.72)
    import sensors as sn
    for dx,ux in((.3,.75),(-.42,-.75)): sn.spy(m,"root",(bx+dx,.38,Z+.62-(.0 if dx<0 else .24)),(ux,1,.12),.17)
    sn.spy(m,"chest",(B.x(1.16),W_*.86,B.at(1.16)[3]+D*.45),(.8,1,.35),.24); sn.mast(m,"root",(bx-.02,0,Z+.9),1.0); sn.lamp(m,"chest",(B.x(1.3),W_*.42,B.at(1.2)[3]-D*.35),(1,.1,-.08),.12); sn.lamp(m,"root",(bx+.5,.22,Z+1.0),(1,.05,-.1),.09); sn.ball(m,"root",(B.x(.45),W_*.4,B.at(.45)[2]-.02),.14)
    # 手すり・梯子
    for s in(1,): m.add("root","steel",cable([(X-1.2,.72,Z+.2),(X-1.2,.76,Z+.52),(X+1.1,.76,Z+.6),(X+1.15,.72,Z+.24)],.018,16),True)
    for i in range(7): z=Z-.1-i*.2; m.add("root","steel",f"box(.34,.03,.03) | move({n(X-1.02)},{n(W_*1.02+.14+i*.03)},{n(z)})",True)
    decal(m,"root","num",(X-.55,.42,Z+.45),(0,1,0),.42); decal(m,"root","haz",(X+.4,.7,Z+.2),(0,1,0),1.0)
def x_mamhead(m):
    """節で補強した大牙と把持爪つきの鼻"""
    def band(pts,r):
        for t in(.16,.36,.56): p=bez(pts,t); m.add("head","steel",aim(f"cyl({n(r*(1.25-t*.7))},{n(r*.55)},segs=16)",p,d.tan(pts,t)),True); m.add("head","glow",aim(f"cyl({n(r*(1.29-t*.7))},{n(r*.12)},segs=16)",p,d.tan(pts,t)),True)
    P=m.bones["head"][1]; L_,W_,H_=1.6,.66,.95; band([(P[0]+L_*a,b*W_,P[2]+c*H_) for a,b,c in((.62,.6,-.2),(1.2,1.4,-1.5),(2.2,1.5,-.9),(2.1,.3,.7))],.22*H_)
    e=m.rig["trunk"][-1]; q=m.bones[e][1]; z=q[2]-.42
    for a in(0,120,240): c,s_=math.cos(math.radians(a)),math.sin(math.radians(a)); m.add(e,"fang",horn([(q[0]+c*.08,s_*.08,z),(q[0]+c*.3,s_*.3,z-.12),(q[0]+c*.12,s_*.12,z-.42)],.06,.12,6,8))
    for i,b in enumerate(m.rig["trunk"][:-1]): a,c=m.bones[b][1],m.bones[m.rig["trunk"][i+1]][1]; r=.36*(1-i*.11); m.add(b,"copper" if i%2 else "steel",cable([(a[0],r*.9,a[2]),((a[0]+c[0])/2+.05,r*1.15,(a[2]+c[2])/2),(c[0],r*.8,c[2])],.03,6),True)
    for i in range(3): m.add("head","armor2" if i%2 else "armorS",fin([(P[0]+.62-i*.24,P[2]+1.0-i*.02),(P[0]+.3-i*.26,P[2]+1.62-i*.12),(P[0]+.02-i*.26,P[2]+1.5-i*.14),(P[0]+.2-i*.22,P[2]+.95)],.4,.12))
def sperm(m):
    """潜水要塞: 司令塔・垂直発射管・艦首魚雷管・側面灯"""
    import arms
    pr=[(0,.2,.22,.2),(.3,.68,.68,.62),(.7,1.08,1.1,1.02),(1,1.12,1.15,.98)]; X,f,z=fish(m,T,7.4,pr,6,(3.5,1.12,1.15,"sperm",""),None,(.8,1.7,1.1),("h",1.9),k="ex pipe louv",teeth_=.42,eye=.16)
    # 司令塔
    x=X(.72); t=z+f(.72)[1]*.96; m.add("root","armor",f"loft([({n(t-.1)},{lst([(x+1.05,0),(x+.6,.3),(x-.7,.3),(x-1.15,0),(x-.7,-.3),(x+.6,-.3)])}),({n(t+.95)},{lst([(x+.72,0),(x+.38,.2),(x-.62,.2),(x-1.0,0),(x-.62,-.2),(x+.38,-.2)])}),({n(t+1.05)},{lst([(x+.6,0),(x+.32,.14),(x-.56,.14),(x-.88,0),(x-.56,-.14),(x+.32,-.14)])})]) | cut(box(1.4,2,.1,at=({n(x+.75)},0,{n(t+.72)})))"); m.add("root","glow",f"loft([({n(t+.66)},{lst([(x+.72,0),(x+.38,.19),(x-.0,.19),(x-.0,-.19),(x+.38,-.19)])}),({n(t+.78)},{lst([(x+.68,0),(x+.36,.18),(x-.0,.18),(x-.0,-.18),(x+.36,-.18)])})])")
    m.add("root","armor2",f"{flat([(x+.34,.1),(x+.1,1.25),(x-.24,1.25),(x-.3,.1)],t+.5,.1)}",True)
    for a,h in((-.1,.9),(-.36,1.25),(-.6,.65)): m.add("root","steel",f"cyl(.035,{n(h)},segs=10) | move({n(x+a)},0,{n(t+1+h/2)})")
    m.add("root","frame",f"box(.2,.1,.14) | move({n(x-.05)},0,{n(t+1.92)})"); m.add("root","glow",f"sphere(.06,segs=10,rings=6,at={tup((x-.36,0,t+2.3))})")
    import sensors as sn
    sn.spy(m,"root",(x+.28,.21,t+.3),(.55,1,.18),.17); sn.spy(m,"root",(x-.72,.24,t+.3),(-.5,1,.18),.17); sn.mast(m,"root",(x+.1,0,t+1.0),.75); sn.spy(m,"head",(X(1)+2.75,.98,z+.72),(.35,1,.4),.3)
    for a in(.55,1.7): sn.lamp(m,"head",(X(1)+a,1.13,z-.05),(1,.45,-.12),.09)
    # 垂直発射管 (背に2列8門)
    for i in range(4):
        u=.92-i*.055 if i<2 else .56-(i-2)*.055; xx=X(u); zz=z+f(u)[1]*1.03; b="root"
        m.add(b,"armor2",f"box(.32,.86,.07) | move({n(xx)},0,{n(zz)})"); m.add(b,"frame",f"cyl(.13,.1,segs=16,at={lst([(xx,-.22,zz+.02),(xx,.22,zz+.02)])})"); m.add(b,"steel",f"pipe(.16,.13,.1,segs=16,at={lst([(xx,-.22,zz+.025),(xx,.22,zz+.025)])})"); m.add(b,"fang",f"cone(.09,.01,.16,segs=12,at={lst([(xx,-.22,zz+.1),(xx,.22,zz+.1)])})"); m.rig["vents"].append(dict(b=b,p=[xx,.22 if i%2 else -.22,zz+.16],d=[.25,0,1],k="gun",g="mis",r=.13))
    # 頭部: 帯装甲・魚雷管・傷状の刻み・噴気孔
    hx=lambda q:X(1)-.07+3.5*q; H_=1.15
    for i in range(5): q=.1+i*.17; w=1.12*(1 if i<4 else .96); m.add("head","armor2" if i%2 else "armorS",saddle(hx(q),hx(q+.11),*(2*[dict(w=w*1.035,tw=w*.6,top=z+H_*1.035*(1 if i<4 else .97),st=z+H_*.66,lo=z-.1,lw=w*1.03)]),.07,.03))
    for y,zz in((-.42,.62),(.42,.62),(-.5,.18),(.5,.18)): m.add("head","frame",f"pipe(.17,.12,.5,segs=18) | rot(0,90,0) | move({n(hx(.93))},{n(y)},{n(z+zz)})"); m.add("head","fang",f"sphere(.11,segs=14,rings=8) | scale(1.4,1,1) | move({n(hx(.93)+.12)},{n(y)},{n(z+zz)})"); m.rig["vents"].append(dict(b="head",p=[hx(1.02),y,z+zz],d=[1,0,0],k="gun",g="mis",r=.13))
    for i in range(6): q=.16+i*.12; m.add("head","glow",plate([(hx(q),z+.3),(hx(q)+.14,z+.3),(hx(q)+.14,z+.38),(hx(q),z+.38)],1.16,.04,.01),True)
    d.nozzle(m,"head",(hx(.86),.0,z+H_*.98),(.35,0,1),.15,10); m.add("head","fang",fin([(hx(1.0),z+.9),(hx(1.07),z+.5),(hx(1.04),z-.2),(hx(.9),z-.24),(hx(.9),z+1.0)],.3,.12))
    arms.put(m,"torp","root",(X(.55),f(.55)[0]+.2,z-.55),1.0); arms.put(m,"can","root",(X(.62)-.75,0,z+f(.5)[1]*1.0),.95); arms.put(m,"gat","chest",(X(.96),1.3,z+.35),.6)
    for i in range(5): u=.9-i*.1; w,tp,bt=f(u); m.add("root","steel" if i%2 else "armor2",hull([(X(u)-.1,[(w*.5,z-bt*.8),(w*.4,z-bt*1.16),(-w*.4,z-bt*1.16),(-w*.5,z-bt*.8)][::-1]),(X(u)+.42,[(w*.45,z-bt*.8),(w*.34,z-bt*1.1),(-w*.34,z-bt*1.1),(-w*.45,z-bt*.8)][::-1])]))
    decal(m,"head","haz",(hx(.5),1.15,z+.0),(0,1,0),1.1); decal(m,"root","code",(x-.2,.3,t+.35),(0,1,0),.8); m.rig["h"]=z+3.4
def x_dunk(m,X,f,z):
    m.add("head","fang",fin([(X(1)+1.0,z-.1),(X(1)+1.5,z-.1),(X(1)+1.42,z-.75),(X(1)+1.2,z-.3)],.12,.04,y=.22)+"",True); m.add("jaw","fang",fin([(X(1)+.95,z-.5),(X(1)+1.32,z-.5),(X(1)+1.3,z+.02),(X(1)+1.1,z-.28)],.12,.04,y=.2),True)
def x_sperm(m,X,f,z): pass
def manta(m):
    X,f,z=fish(m,T,2.6,[(0,.1,.08,.08),(.3,.4,.24,.2),(.7,.62,.34,.3),(1,.5,.26,.24)],5,(.7,.46,.24,"flat","",),None,None,("tip",.2,"blade"),k="ex pipe",teeth_=0,alt=1.8,eye=.5); wingset(m,"root",(X(.62),.5,z),3.4,1.9,"mem","wing",sweep=.45); m.add("head","armor2",horn([(X(1)+.4,.36,z),(X(1)+.9,.5,z-.05),(X(1)+1.25,.36,z-.15)],.12,.35,8,8),True); m.rig.update(cls="fly",span=3.4,rate=1.0,h=z*1.1+.7,water=1)
def plesio(m):
    X,f,z=fish(m,T,4.2,[(0,.12,.12,.12),(.25,.45,.4,.4),(.6,.82,.7,.75),(.9,.62,.5,.55),(1,.36,.32,.34)],5,None,None,(.8,2.1,.95),("tip",.4,"blade"),flip2=(.4,1.7,.8),k="fan ex pipe louv",alt=1.6); m.rig["tail"]; P=(X(.98),z+.05); Qn=(P[0]+3.6,P[1]+1.7); e=neck(m,P,Qn,.34,.19,7,"chest",.22); m.rig["neck"]=[f"neck{i}" for i in range(1,8)]; head(m,Qn,e,1.0,.22,.2,"croc","",1.2,.3); m.rig.update(h=Qn[1]+.5,cx=.9)
def cephalo(kind):
    def g(m):
        z=2.6; m.bone("root",(0,z)); 
        if kind=="squid":
            S_=[(-.02,.5,.95,.95),(.35,.98,1,1),(.75,1.0,1,1),(1.0,.8,.85,.85)]; B=Torso(m,(-3.2,z),(.2,z),.62,.6,S_,[("root",-.02,1.0)],7,lo=.2); kit(m,B,"fan ex pipe"); m.add("root","armor",hull([(-4.6,oct8(.05,.05)),(-4.0,oct8(.3,.3)),(-3.2,oct8(.36,.56))])+f" | move(0,0,{n(z)})")
            m.bone("finp_l",(-3.4,z),"root",.25); m.add("finp_l","armor2",f"{flat([(1.0,0),(.1,1.1),(-.8,.5),(-1.2,0)],0,.1)} | move(-3.4,.22,{n(z)})"); m.rig["fins"]=["finp"]
        elif kind=="octo":
            B=Torso(m,(-1.9,z+.5),(.1,z),.85,.95,[(-.05,.55,.6,.5),(.3,1,1.1,.8),(.7,.98,.95,.7),(1,.8,.7,.6)],[("root",-.05,1.0)],6); kit(m,B,"fan ex2 pipe")
        else:
            # 対数螺旋の殻
            pts=[]; A=1.75; c=(-1.15,z+.95)
            for i in range(76): a=-math.pi*.42-i*.24; r=A*math.exp(-.03*i); pts.append((c[0]+r*math.cos(a),0,c[1]+r*math.sin(a)))
            for k in range(24):
                i=k*3; q=pts[i:i+5]
                if len(q)<5: break
                R=.56*math.exp(-.03*i); m.add("root","armor2" if k%2 else "armor",f"sweep(regpoly2d(10,{n(R)}),{lst(q)},scale_end={n(math.exp(-.03*4))})"); o=q[1]; v=(o[0]-c[0],0,o[2]-c[1]); L_=math.hypot(v[0],v[2])
                if k<8: m.add("root","fang",aim(f"cone({n(R*.3)},.01,{n(R*.9)},segs=6)",(o[0]+v[0]/L_*R*1.25,0,o[2]+v[2]/L_*R*1.25),v)); m.add("root","glow",aim(f"torus({n(R*.96)},{n(R*.07)},segs=20,rings=6)",o,tuple(q[2][j]-o[j] for j in range(3))))
                if k<7: decal(m,"root",("num","haz","hot","code")[k%4],(o[0],R,o[2]),(0,1,0),R*1.1)
            d.fan(m,"root","fan0",(c[0],c[1]),.3,.4,.16); B=Torso(m,(-1.0,z-.55),(.2,z-.35),.5,.5,[(-.1,.7,.7,.7),(.5,1,1,1),(1,.9,.9,.9)],[("root",-.1,1.0)],2)
        if kind=="ammo":
            import arms,sensors; arms.put(m,"torp","root",(-.55,.72,z-.75),.62); sensors.lamp(m,"root",(.18,.46,z-.62),(1,.2,-.1),.09); sensors.spy(m,"root",(-.05,.5,z-.3),(.4,1,.4),.14); sensors.nav(m,"root",(c[0],.62,c[1]+1.6),.12)
        zz={"squid":z,"octo":z-.1,"ammo":z-.35}[kind]; m.bone("neck1",(.0,zz),"root"); m.add("neck1","rubber",f"sphere(.4,segs=12,rings=8,at={tup((.05,0,zz))})"); m.bone("head",(.15,zz),"neck1"); m.rig["neck"]=["neck1"]
        w=.55 if kind!="octo" else .72; m.add("head","armor",hull([(.05,oct8(w*.85,w*.8)),(.3,oct8(w,w*.95)),(.75,oct8(w*.92,w*.88)),(.95,oct8(w*.7,w*.7))])+f" | move(0,0,{n(zz)})"); m.add("head","frame",aim(f"cyl({n(w*.42)},.2,segs=18)",(.5,w*.92,zz+w*.2),(.3,1,.15)),True); m.add("head","glow",f"sphere({n(w*.34)},segs=14,rings=8) | scale(1,.6,1) | move(.52,{n(w*1.02)},{n(zz+w*.22)})",True); m.add("head","fang",f"cone({n(w*.3)},.02,.5,segs=8) | rot(0,90,0) | move(1.15,0,{n(zz)})")
        decal(m,"head","code",(.45,w*.7,zz+w*.75),(0,1,1),.4); N,Lt,r,sp=dict(squid=(8,2.6,.13,.32),octo=(8,4.0,.21,1.0),ammo=(8,1.5,.1,.5))[kind]; tentacles(m,"head",(.9,0,zz),w*.55,N,Lt,r,7,1,sp)
        if kind=="squid": tentacles(m,"head",(.95,0,zz),w*.3,2,4.4,.09,9,1,.12,(0,360),"tx","armor")
        m.rig.update(cls="float",legs=[],arms=[],h=z+(2.4 if kind=="ammo" else 1.5),mid=z,cx=-.2,ref=4,eye=[.9,0,zz],mouth=[1.4,0,zz],tail=[])
    return g
def anomalo(m):
    X,f,z=fish(m,T,3.4,[(0,.14,.1,.1),(.4,.5,.26,.2),(.75,.66,.34,.26),(1,.5,.3,.24)],6,None,None,None,("tip",.3,"fan"),k="ex pipe",alt=1.8)
    for i in range(7):
        u=.9-i*.13; b="root" if u>.5 else f"tail{min(6,int((.5-u)/.0834)+1)}"; w=f(u)[0]; s=1.25*(1-.09*i); nm=f"lob{i}"; m.bone(nm+"_l",(X(u),z-.05),b,w*.85); m.add(nm+"_l","armor2" if i%2 else "armor",f"{flat([(.2,0),(.05,s*.7),(-.25,s),(-.42,s*.8),(-.3,0)],0,.08)} | move({n(X(u))},{n(w*.85)},{n(z-.05)})"); m.add(nm+"_l","glow",f"{flat([(.02,s*.2),(-.12,s*.75),(-.2,s*.7),(-.08,s*.2)],0,.1,.01)} | move({n(X(u))},{n(w*.85)},{n(z-.05)})"); m.rig.setdefault("fins",[]).append(nm)
    m.rig["fins"]=[q for q in m.rig["fins"]]; x=X(1); m.bone("head",(x-.05,z),"chest"); m.add("head","armor",hull([(x-.1,oct8(.46,.26)),(x+.3,oct8(.5,.3)),(x+.75,oct8(.3,.18))])+f" | move(0,0,{n(z+.04)})")
    m.add("head","frame",rod((x+.3,.4,z+.12),(x+.35,.82,z+.3),.09),True); m.add("head","glow",f"sphere(.2,segs=14,rings=8,at={tup((x+.36,.92,z+.34))})",True); tentacles(m,"head",(x+.6,0,z-.08),.22,2,1.9,.15,8,1,-.1,(0,360),"tn"); m.rig["curl"]=1; m.rig.update(neck=["chest"],eye=[x+.8,0,z],mouth=[x+1.1,0,z-.1])
def stag_h(q): return None
LEG6=lambda o,k,f:[(.88,o*.55,k,.9,f*.9),(.5,o*.62,k*1.05,.05,f),(.12,o*.6,k,-1.0,f*1.02)]
def bird_(L,W_,D,span,ch,hd,**k): return F(L,W_,D,span,ch,"feather",hd=hd,**k)
E=[
("raptor","dino2","疾爪 シッソウ","ヴェロキラプトル型","teal",B2(1.7,1.35,.34,.36,.18,foot="talon",nk=(.55,.62,.2,.15,3),bend=.2,mane=.9,hd=(1.05,.2,.24,"theropod","crestfin"),tl=(2.9,.25,.2,.06,7),arm=.75,k="ex scoop pipe rad")),
("spino","dino2","帆王 ハンオウ","スピノサウルス型","rust",B2(3.1,3.4,.8,.85,.15,foot="rap",nk=(1.3,.9,.45,.33,3),bend=.2,hd=(2.5,.38,.5,"croc","crestfin"),tl=(5.4,-.4,.52,.13,7),arm=1.5,k="fan ex2 pipe",extra=x_spino)),
("allo","dino2","紅刃 コウジン","アロサウルス型","crimson",B2(2.9,2.3,.7,.8,.15,foot="rap",nk=(.95,.95,.42,.33,2),hd=(1.9,.42,.6,"theropod","browhorns"),tl=(4.8,.2,.46,.13,7),arm=1.05,spike=.3,k="louv ex2 scoop pipe rad")),
("carno","dino2","角赫 カクアカ","カルノタウルス型","orange",B2(3.0,2.3,.68,.78,.15,foot="rap",nk=(.9,1.0,.42,.36,2),hd=(1.55,.46,.68,"theropod","bullhorns"),tl=(4.9,.1,.46,.12,7),arm=.42,k="fan ex pipe")),
("dilo","dino2","双冠 ソウカン","ディロフォサウルス型","violet",B2(2.4,1.9,.48,.55,.15,foot="talon",nk=(.8,.95,.3,.22,3),bend=.2,hd=(1.5,.29,.36,"theropod","twincrest collar"),tl=(4.0,.2,.32,.09,7),arm=.85,k="louv ex tank pipe")),
("theri","dino2","大鎌 オオガマ","テリジノサウルス型","olive",B2(3.0,2.2,.95,1.05,.9,foot="rap",nk=(1.1,2.4,.42,.24,5),bend=.15,mane=.6,hd=(1.05,.26,.32,"horse",""),tl=(2.8,-.3,.48,.16,5),arm=2.1,k="fan ex2 scoop rad pipe")),
("ovi","dino2","鶏冠 ケイカン","オヴィラプトル型","pink",B2(1.8,1.3,.4,.45,.2,foot="talon",nk=(.45,.95,.2,.15,3),bend=.2,mane=.8,hd=(.62,.19,.3,"bull","oviraptor parrot"),teeth_=0,tl=(2.0,.3,.22,.09,5),tipk="fan",arm=.8,wing=.9,k="ex tank pipe")),
("pachy","dino2","石頭 イシアタマ","パキケファロサウルス型","gray",B2(2.1,1.7,.5,.55,.25,foot="rap",nk=(.5,.8,.27,.23,2),hd=(1.05,.32,.36,"horse","dome"),teeth_=.6,tl=(3.2,-.1,.32,.09,6),arm=.65,k="louv ex2 scoop pipe")),
("galli","dino2","駿脚 シュンキャク","ガリミムス型","sand",B2(2.5,1.7,.42,.5,.3,foot="talon",nk=(.75,1.6,.2,.13,5),bend=.15,hd=(.95,.18,.24,"duck","bigeye"),teeth_=0,tl=(3.2,.2,.26,.07,6),arm=.95,k="fan ex2 pipe")),
("styraco","dino4","棘冠 キョッカン","スティラコサウルス型","crimson",Q(2.9,2.1,1.9,.88,.85,"barrel",1,"stomp",.4,(.5,-.05,.44,.4,2),hd=(1.7,.42,.5,"bull","spikefrill parrot spike"),teeth_=0,tl=(1.9,-.6,.36,.13,5),k="fan louv ex2 scoop pipe")),
("proto","dino4","砂嘴 サシ","プロトケラトプス型","sand",Q(1.7,1.2,1.05,.48,.46,"barrel",.9,"pad",.23,(.28,.05,.25,.23,1),hd=(1.05,.27,.32,"bull","bigfrill parrot"),teeth_=0,tl=(1.4,-.35,.22,.07,5),k="fan ex tank pipe")),
("stego","dino4","剣山 ケンザン","ステゴサウルス型","green",Q(3.6,2.7,1.7,.85,.95,"arch",.9,"stomp",.4,(.95,-.3,.32,.22,2),hd=(1.05,.22,.27,"horse","parrot"),teeth_=0,tl=(3.6,-.5,.42,.13,7),tipk="thago",k="fan ex pipe",extra=x_stego)),
("ankylo","dino4","鎚尾 ツイビ","アンキロサウルス型","rust",Q(3.4,1.6,1.4,1.2,.72,"barrel",1,"stomp",.36,(.45,-.1,.4,.38,1),hd=(1.2,.46,.42,"bull","browhorns parrot"),teeth_=0,tl=(3.3,-.35,.34,.13,7),tipk="club",k="fan ex2 pipe",extra=x_ankylo)),
("brachio","dino4","天塔 テントウ","ブラキオサウルス型","blue",Q(4.4,3.9,4.7,1.25,1.25,"barrel",1,"stomp",.52,(3.0,5.0,.66,.3,7),bend=.12,hd=(1.6,.4,.5,"horse","dome"),teeth_=.5,tl=(5.4,-1.6,.56,.13,8),k="fan louv ex2 pipe rad")),
("diplo","dino4","長鞭 チョウベン","ディプロドクス型","teal",Q(4.8,3.3,3.0,1.05,1.05,"barrel",1,"stomp",.45,(6.2,1.7,.55,.2,8),bend=.08,hd=(1.3,.27,.33,"horse",""),teeth_=.5,tl=(9.0,-1.6,.52,.06,12),k="fan fan ex2 pipe rad",spike=.3)),
("amarga","dino4","双帆 ソウハン","アマルガサウルス型","gold",Q(3.6,2.6,2.5,.85,.88,"barrel",1,"stomp",.38,(3.2,1.7,.42,.2,6),bend=.1,mane=3.2,hd=(1.1,.24,.3,"horse",""),teeth_=.5,tl=(5.6,-1.2,.42,.07,9),k="louv ex2 pipe",spike=.7,extra=x_amarga)),
("para","dino4","号笛 ゴウテキ","パラサウロロフス型","orange",Q(2.9,2.9,2.2,.72,.85,"arch",.75,"pad",.36,(1.2,1.0,.36,.25,3),bend=.1,hd=(1.6,.28,.4,"duck","tube"),teeth_=0,tl=(4.6,-.6,.42,.1,7),k="louv ex2 pipe rad")),
("iguano","dino4","親矛 オヤホコ","イグアノドン型","olive",Q(2.8,2.8,2.2,.74,.85,"arch",.75,"pad",.38,(1.0,1.0,.36,.27,3),hd=(1.5,.3,.4,"horse","parrot"),teeth_=.4,tl=(4.2,-.5,.42,.11,7),k="fan ex pipe rad")),
("dimetro","dino4","扇炉 センロ","ディメトロドン型","crimson",C(3.0,1.15,.6,.55,"barrel",.24,.95,(.3,.1,.36,.33,1),(1.5,.36,.42,"theropod",""),1.3,.42,(3.0,-.75,.36,.08,6),k="fan ex pipe",extra=x_dimetro)),
("lion","carn","獅炎 シエン","ライオン型","gold",Q(2.6,2.1,2.15,.48,.52,"cat",0,"paw",.27,(.6,.55,.32,.28,2),hd=(1.25,.36,.42,"cat","mane"),tl=(2.4,-.5,.14,.07,7),tipk="tuft",k="louv ex2 scoop pipe")),
("tiger","carn","虎鉄 コテツ","トラ型","orange",Q(2.7,2.0,2.05,.48,.52,"cat",0,"paw",.28,(.62,.4,.33,.28,2),hd=(1.25,.36,.42,"cat","ears whisk"),tl=(2.6,-.5,.15,.09,7),k="fan ex2 pipe")),
("cheetah","carn","迅雷 ジンライ","チーター型","sand",Q(2.7,2.1,2.1,.38,.46,"lean",0,"claw",.21,(.6,.5,.24,.2,2),hd=(.9,.26,.31,"cat","ears"),tl=(2.7,-.3,.13,.08,7),k="ex2 scoop pipe rad")),
("saber","carn","牙王 ガオウ","サーベルタイガー型","ivory",Q(2.5,1.95,2.15,.52,.56,"cat",0,"paw",.31,(.6,.45,.36,.31,2),mane=.8,hd=(1.35,.37,.43,"cat","ears saber"),tl=(.8,-.1,.15,.1,2),k="louv ex2 scoop pipe")),
("panther","carn","黒縞 コクコウ","クロヒョウ型","black",Q(2.6,1.85,1.8,.42,.46,"lean",0,"paw",.24,(.65,.25,.28,.24,2),hd=(1.05,.31,.35,"cat","ears"),tl=(2.6,-.4,.14,.07,7),k="fan ex pipe")),
("fox","carn","狐火 キツネビ","キツネ型","orange",Q(1.7,1.4,1.4,.28,.33,"lean",0,"claw",.16,(.45,.48,.19,.15,2),mane=.8,hd=(.85,.21,.25,"wolf","ears"),tl=(1.8,.25,.13,.16,5),tipk="bush",k="ex tank pipe rad")),
("hyena","carn","嗤骨 シコツ","ハイエナ型","rust",Q(2.1,1.65,2.0,.42,.47,"hump",0,"claw",.24,(.75,.55,.31,.25,2),mane=1.1,hd=(1.15,.3,.35,"bear","roundears"),tl=(1.0,-.35,.13,.08,3),tipk="tuft",k="fan ex scoop pipe")),
("bear","carn","剛腕 ゴウワン","クマ型","steel",Q(2.6,1.95,2.0,.78,.78,"hump",.45,"paw",.4,(.6,.2,.46,.38,1),hd=(1.35,.4,.45,"bear","roundears"),tl=(.4,-.1,.15,.1,1),k="fan ex2 pipe")),
("wolverine","carn","穿牙 センガ","クズリ型","black",Q(1.7,.95,.9,.42,.4,"barrel",.35,"paw",.21,(.4,.12,.26,.22,1),hd=(.9,.25,.28,"bear","roundears"),tl=(1.0,.1,.12,.1,3),tipk="bush",k="louv ex2 tank pipe")),
("horse","herb","天駆 アマカケ","ウマ型","white",Q(2.6,2.6,2.55,.48,.58,"cat",.1,"hoof",.27,(.8,1.35,.34,.23,4),bend=.12,mane=1.1,hd=(1.32,.22,.31,"equine","ears"),teeth_=0,tl=(1.6,-.9,.13,.1,4),tipk="bush",k="louv ex2 scoop pipe")),
("deer","herb","枝角 シカク","シカ型","rust",Q(2.1,2.2,2.15,.38,.46,"lean",0,"hoof",.2,(.55,1.25,.24,.16,4),bend=.1,hd=(1.0,.19,.26,"equine","ears antlers"),teeth_=.4,tl=(.35,.1,.1,.09,1),tipk="tuft",k="fan ex tank pipe")),
("moose","herb","巨掌 キョショウ","ヘラジカ型","olive",Q(2.7,2.9,3.1,.6,.72,"hump",.15,"hoof",.32,(.85,.75,.42,.3,2),hd=(1.6,.29,.38,"bull","ears palm"),teeth_=.4,tl=(.35,-.1,.12,.1,1),k="louv ex2 scoop pipe rad")),
("gazelle","herb","風琴 フウキン","ガゼル型","sand",Q(1.7,1.8,1.75,.3,.36,"lean",0,"hoof",.15,(.42,1.0,.17,.12,4),bend=.1,hd=(.78,.16,.21,"equine","ears gazelle"),teeth_=.3,tl=(.5,-.15,.07,.05,2),tipk="tuft",k="ex2 rad pipe")),
("bull","herb","轟角 ゴウカク","ウシ型","black",Q(2.9,2.1,2.2,.74,.8,"hump",.6,"hoof",.37,(.7,.1,.5,.4,1),hd=(1.35,.36,.44,"bull","ears bullhorns"),teeth_=.3,tl=(1.6,-1.0,.13,.06,4),tipk="tuft",k="fan ex2 scoop pipe rad")),
("bison","herb","雷丘 ライキュウ","バイソン型","rust",Q(2.8,1.95,2.2,.78,.85,"hump",.6,"hoof",.36,(.55,-.3,.54,.44,1),mane=1.0,hd=(1.3,.42,.5,"bull","bullhorns"),teeth_=.3,tl=(1.0,-.5,.12,.07,3),tipk="tuft",k="louv ex2 pipe",extra=x_bison)),
("ram","herb","衝角 ショウカク","ヒツジ型","ivory",Q(1.9,1.6,1.6,.5,.54,"barrel",.3,"hoof",.24,(.4,.6,.3,.24,2),mane=.7,hd=(.95,.24,.3,"bull","ramhorns"),teeth_=.3,tl=(.35,-.1,.12,.1,1),k="fan ex tank pipe")),
("giraffe","herb","高櫓 タカヤグラ","キリン型","gold",Q(2.4,3.3,3.9,.58,.72,"hump",.15,"hoof",.3,(1.5,3.6,.4,.2,7),bend=.05,mane=.6,hd=(1.15,.22,.3,"horse","ears ossicone"),teeth_=.3,tl=(1.2,-1.2,.13,.06,4),tipk="tuft",k="fan louv ex2 pipe")),
("elephant","herb","巨鼻 キョビ","ゾウ型","steel",Q(3.4,3.1,3.2,1.2,1.2,"barrel",1,"stomp",.52,(.45,.35,.66,.6,1),hd=(1.5,.62,.8,"trunk","flapears tusks trunk"),teeth_=0,tl=(1.4,-1.2,.15,.07,4),tipk="tuft",k="fan louv ex2 pipe")),
("mammoth","herb","氷牙 ヒョウガ","マンモス型","blue",lambda m:(Q(3.4,3.0,3.6,1.25,1.3,"hump",1,"stomp",.55,(.5,.4,.75,.66,1),mane=.7,hd=(1.6,.66,.95,"trunk","dome mammoth trunk"),teeth_=0,tl=(1.0,-.9,.17,.1,3),tipk="tuft",k="fan ex2 scoop pipe",extra=x_mammoth)(m),x_mamhead(m))),
("rhino","herb","鋼角 ハガネヅノ","サイ型","gray",Q(3.1,1.95,1.95,.92,.9,"barrel",.95,"stomp",.4,(.6,-.1,.56,.48,1),hd=(1.75,.42,.52,"rhino","ears nosehorn"),teeth_=.2,tl=(.9,-.6,.13,.07,3),tipk="tuft",k="fan louv ex2 pipe")),
("hippo","herb","大顎 オオアゴ","カバ型","violet",Q(3.1,1.6,1.55,1.08,.95,"barrel",1,"stomp",.38,(.45,.05,.66,.58,1),hd=(1.75,.56,.5,"hippo","boar"),teeth_=1.5,tl=(.6,-.4,.12,.07,2),k="fan ex2 tank pipe")),
("boar","herb","猪突 チョトツ","イノシシ型","crimson",Q(2.1,1.35,1.45,.56,.62,"hump",.35,"hoof",.25,(.45,-.1,.4,.34,1),mane=1.2,hd=(1.35,.31,.42,"rat","ears boar"),teeth_=.5,tl=(.7,-.2,.08,.05,3),tipk="tuft",k="louv ex2 scoop pipe rad")),
("anteater","herb","蟻穿 ギセン","オオアリクイ型","navy",Q(1.9,1.4,1.5,.44,.48,"hump",.4,"claw",.26,(.5,.15,.28,.2,2),hd=(1.0,.19,.22,"rat","roundears snoutlong"),teeth_=0,tl=(2.2,.2,.18,.2,5),tipk="bush",k="fan ex tank pipe")),
("gorilla","small","岩拳 ガンケン","ゴリラ型","gray",Q(1.7,1.35,2.15,.74,.72,"hump",.55,"paw",.38,(.3,.42,.42,.36,1),hd=(.72,.36,.4,"ape",""),tl=(0,0,.1,.1,1),k="fan ex2 pipe",extra=x_gorilla)),
("baboon","small","猿叫 エンキョウ","ヒヒ型","pink",Q(1.5,1.35,1.5,.38,.42,"hump",.1,"claw",.2,(.35,.4,.25,.2,2),mane=1.2,hd=(.86,.25,.3,"baboon",""),teeth_=1.5,tl=(1.8,.3,.1,.05,6),k="louv ex pipe rad")),
("rabbit","small","月跳 ゲッチョウ","ウサギ型","white",Q(1.2,1.0,.9,.38,.42,"arch",.0,"claw",.24,(.22,.35,.22,.2,1),hd=(.72,.23,.27,"cat","longears incisor"),teeth_=0,tl=(.25,.1,.13,.1,1),tipk="bush",ph=[0,.04,.48,.56],k="ex2 tank pipe")),
("mouse","small","齧歯 ゲッシ","ネズミ型","steel",Q(1.2,.62,.58,.34,.34,"arch",.0,"claw",.14,(.22,.08,.2,.17,1),hd=(.72,.18,.21,"rat","roundears incisor whisk"),teeth_=0,tl=(2.0,-.2,.07,.03,8),k="fan ex tank pipe")),
("porc","small","針塔 シントウ","ヤマアラシ型","navy",Q(1.5,.85,.8,.46,.44,"arch",.4,"claw",.18,(.3,.0,.24,.2,1),hd=(.75,.21,.25,"rat","incisor"),teeth_=0,tl=(.6,-.1,.14,.07,2),k="ex pipe",extra=x_porc)),
("arma","small","転甲 テンコウ","アルマジロ型","gold",Q(1.6,.78,.75,.5,.5,"arch",.5,"claw",.17,(.25,-.08,.23,.18,1),hd=(.8,.18,.21,"rat","longears"),teeth_=0,tl=(1.4,-.3,.16,.05,6),k="ex pipe",extra=x_arma)),
("roo","small","跳拳 チョウケン","カンガルー型","rust",B2(1.75,1.0,.42,.5,1.0,nk=(.25,.55,.21,.17,2),hd=(.8,.18,.24,"horse","longears"),teeth_=.3,tl=(3.0,-1.2,.3,.1,7),tipk=None,arm=1.0,ph=[0,0],k="fan ex tank pipe")),
("eagle","wing","蒼翼 ソウヨク","ワシ型","navy",bird_(1.8,.4,.42,3.4,1.25,(.8,.21,.25,"bird","hook"),mane=.5)),
("falcon","wing","隼光 ジュンコウ","ハヤブサ型","steel",bird_(1.5,.32,.34,2.9,.8,(.6,.17,.2,"bird","hook"),nk=(.32,.2,.17,.14,1),tl=(.9,0,.13,.08,2),sweep=.95,k="ex2 scoop pipe",leg=.55)),
("owl","wing","夜眼 ヤガン","フクロウ型","violet",bird_(1.3,.44,.48,2.7,1.35,(.62,.32,.34,"bird","hook tufts bigeye"),nk=(.2,.28,.26,.24,1),tl=(.6,0,.17,.1,2),k="fan ex pipe",leg=.65)),
("crow","wing","黒羽 クロハ","カラス型","black",bird_(1.4,.32,.34,2.5,1.0,(.62,.17,.2,"bird",""),nk=(.35,.3,.17,.14,2),mane=.6,k="ex rad pipe",leg=.6)),
("ostrich","wing","砂走 スナバシリ","ダチョウ型","pink",B2(2.4,1.35,.55,.62,.15,foot="talon",nk=(.55,2.1,.19,.12,6),bend=.14,hd=(.6,.16,.2,"bird","bigeye"),teeth_=0,tl=(.9,.2,.24,.14,2),tipk="fan",arm=0,wing=1.5,k="fan ex2 pipe")),
("terror","wing","恐嘴 キョウシ","恐鳥（ディアトリマ）型","crimson",B2(2.2,1.4,.58,.66,.35,foot="rap",nk=(.55,1.1,.34,.28,3),bend=.15,mane=.7,hd=(1.35,.32,.48,"bird","hook crestfin"),teeth_=0,tl=(1.0,.2,.28,.16,2),tipk="fan",arm=0,wing=1.2,k="louv ex2 scoop pipe")),
("rooster","wing","鳴神 ナルカミ","ニワトリ型","ivory",B2(1.3,.95,.42,.48,.35,foot="talon",nk=(.28,.75,.2,.14,3),bend=.15,mane=1.0,hd=(.5,.15,.18,"bird","crestfin"),teeth_=0,tl=(.5,.4,.2,.13,2),tipk="bush",arm=0,wing=1.0,k="ex2 tank pipe")),
("ptera","wing","嘴槍 シソウ","プテラノドン型","teal",F(1.5,.34,.36,4.2,1.5,"mem",(.45,.4,.2,.16,2),(.75,.19,.24,"bird","long ptero"),(.5,-.05,.13,.06,2),None,.6,sweep=.4,k="ex2 scoop pipe")),
("quetz","wing","巨凧 オオダコ","ケツァルコアトルス型","orange",F(1.9,.42,.44,5.6,1.9,"mem",(1.7,1.4,.24,.17,5),(1.1,.24,.32,"bird","long crestfin"),(.4,-.05,.15,.08,2),None,.9,sweep=.3,bend=.1,k="fan ex2 pipe")),
("archaeo","wing","始羽 ハジメバネ","始祖鳥型","blue",bird_(1.2,.26,.3,2.1,.95,(.65,.15,.19,"theropod",""),nk=(.35,.35,.15,.12,3),tl=(1.9,-.1,.13,.05,6),teeth_=1,mane=.8,k="ex pipe rad",leg=.65,twin=.55)),
("bat","wing","音影 オンエイ","コウモリ型","black",F(1.1,.34,.36,3.0,1.5,"mem",(.25,.25,.2,.18,1),(.62,.24,.27,"cat","longears"),(.35,-.05,.12,.06,1),None,.5,sweep=.15,teeth_=1.4,k="fan ex pipe")),
("croc","rept","河顎 カガク","ワニ型","olive",C(3.4,.8,.72,.5,"barrel",.25,.95,(.4,0,.42,.4,1),(2.6,.46,.36,"croc",""),1.4,.2,(4.4,-.5,.46,.09,8),"blade",.4,k="fan louv ex2 pipe")),
("komodo","rept","毒砂 ドクサ","コモドドラゴン型","sand",C(2.8,.85,.5,.42,"cat",.23,.95,(.9,.15,.28,.24,2),(1.25,.27,.27,"flat",""),.8,.4,(4.0,-.55,.32,.06,8),None,k="fan ex tank pipe rad")),
("chame","rept","虹塔 ニジトウ","カメレオン型","green",C(1.7,1.25,.36,.5,"arch",.15,.8,(.2,.15,.24,.22,1),(1.0,.25,.33,"bear","dome turreteye"),.4,.42,(2.6,-.2,.2,.05,9),None,.12,k="louv ex pipe rad")),
("frilliz","rept","傘刃 カサバ","エリマキトカゲ型","orange",C(1.7,.8,.32,.32,"cat",.16,.8,(.35,.35,.19,.16,2),(.85,.2,.22,"flat","collar"),1,.4,(3.4,-.4,.2,.04,8),k="ex2 tank pipe",bend=.1)),
("tortoise","rept","城甲 ジョウコウ","ゾウガメ型","green",C(2.7,1.05,.8,.55,"barrel",.32,.85,(.75,.35,.3,.26,2),(.95,.27,.3,"bull","parrot"),0,.42,(.8,-.5,.2,.06,3),shell=1.9)),
("cobra","rept","王鎌 オウレン","コブラ型","violet",S(8.0,.34,2.0,(1.1,.34,.3,"flat","hood"),16)),
("python","rept","締環 テイカン","ニシキヘビ型","gold",S(11.0,.52,.55,(1.9,.5,.44,"flat",""),18)),
("frog","rept","蛙砲 アホウ","カエル型","teal",C(1.5,.75,.62,.5,"arch",.2,.85,(.12,.05,.5,.48,1),(1.1,.6,.42,"flat","turreteye"),0,.42,(0,0,.1,.1,1),k="fan ex2 pipe",hop=.35,ph=[0,0,.45,.45])),
("shark","sea","蒼刃 ソウジン","サメ型","steel",W(5.4,[(0,.13,.14,.14),(.3,.42,.44,.4),(.66,.72,.78,.7),(1,.57,.57,.54)],6,(1.75,.56,.56,"shark",""),(.6,1.5,1.3),(.78,2.1,.95),("shark",1.8),k="fan ex pipe",teeth_=1.5)),
("orca","sea","双色 ソウショク","シャチ型","bw",W(5.2,[(0,.16,.16,.16),(.3,.55,.52,.5),(.7,.88,.84,.8),(1,.7,.7,.64)],6,(1.5,.7,.66,"bear",""),(.6,1.7,.9),(.8,1.4,.9),("h",1.25),k="louv ex pipe",teeth_=1.1)),
("sperm","sea","潜槌 センツイ","マッコウクジラ型","navy",sperm),
("dolphin","sea","音銛 オンセン","イルカ型","blue",W(2.9,[(0,.09,.09,.09),(.3,.27,.28,.26),(.7,.42,.42,.4),(1,.33,.34,.3)],5,(1.25,.32,.34,"croc",""),(.6,.6,.55),(.8,.8,.42),("h",.65),k="fan ex pipe",teeth_=.6)),
("marlin","sea","槍舵 ソウダ","カジキ型","blue",W(3.6,[(0,.06,.08,.08),(.3,.22,.32,.3),(.7,.36,.52,.48),(1,.3,.42,.38)],6,(1.1,.3,.4,"rat",""),(.72,1.5,1.7),(.85,.9,.35),("v",1.15),k="ex pipe louv",teeth_=0,extra=x_bill)),
("angler","sea","提灯 チョウチン","アンコウ型","rust",W(2.6,[(0,.14,.2,.2),(.3,.55,.6,.6),(.7,1.0,1.0,1.0),(1,1.0,1.0,.95)],4,(1.4,1.0,.9,"bear",""),(.5,.7,.7),(.7,.8,.55),("v",.75),k="fan ex2 pipe",teeth_=2.2,extra=x_lure)),
("manta","sea","帆影 ホカゲ","マンタ型","navy",manta),
("plesio","sea","龍頸 リュウケイ","プレシオサウルス型","teal",plesio),
("mosa","sea","海顎 カイガク","モササウルス型","green",W(6.2,[(0,.14,.18,.16),(.3,.45,.46,.44),(.7,.76,.72,.7),(1,.5,.5,.46)],7,(2.5,.5,.5,"croc",""),(.55,.45,1.5),(.85,1.6,.8),("shark",1.1),flip2=(.42,1.1,.6),k="fan louv ex pipe",teeth_=1.6,eye=.26)),
("ichthyo","sea","速鰭 ハヤビレ","イクチオサウルス型","violet",W(3.8,[(0,.1,.11,.11),(.3,.36,.38,.36),(.7,.6,.6,.58),(1,.44,.44,.4)],6,(1.8,.43,.42,"croc","bigeye"),(.6,.8,.7),(.82,1.1,.6),("v",1.1),flip2=(.44,.7,.4),k="louv ex pipe",teeth_=.8,eye=.28)),
("dunk","sea","甲刃 コウジン","ダンクルオステウス型","gray",W(4.2,[(0,.14,.17,.17),(.3,.45,.5,.48),(.7,.85,.88,.85),(1,.88,.86,.82)],6,(1.45,.86,.82,"bear",""),(.42,.6,1.0),(.75,1.1,.7),("shark",1.1),k="fan ex2 pipe",teeth_=0,extra=x_dunk)),
("squid","sea","墨槍 ボクソウ","ダイオウイカ型","crimson",cephalo("squid")),
("octo","sea","八腕 ヤツウデ","タコ型","orange",cephalo("octo")),
("ammo","sea","螺環 ラカン","アンモナイト型","ivory",cephalo("ammo")),
("anomalo","sea","奇蝦 キカ","アノマロカリス型","pink",anomalo),
("trilo","sea","三稜 サンリョウ","三葉虫型","gold",I((1.6,.95,.4),(2.6,.92,.42,6),(.8,1.05,.42),[(.95,.45,.2,.3,.85),(.7,.45,.2,.1,.9),(.45,.45,.2,-.1,.9),(.2,.45,.2,-.3,.85),(-.02,.42,.2,-.55,.8)],.11,.62,k="fan ex pipe",ant=1.4,eyes=1.1,style="black")),
("beetle","bug","兜一 カブトイチ","カブトムシ型","rust",I((1.3,.92,.62),(2.4,1.02,.78,3),(.7,.42,.36),LEG6(1.4,.55,1.7),.19,1.05,k="ex scoop pipe",horn_=[([(.6,0,.6),(1.4,0,.7),(2.6,0,2.2),(3.4,0,4.6)],.46),([(-.6,0,1.6),(.2,0,2.6),(1.0,0,3.2)],.36)],ant=.4,ely=1,style="heavy spur",can=1)),
("stag","bug","鍬断 クワダチ","クワガタ型","black",I((1.2,.9,.52),(2.3,.95,.62,3),(.85,.72,.42),LEG6(1.4,.5,1.7),.18,.95,k="louv ex pipe",mand=2.1,ant=.6,ely=1,style="heavy spur",can=2)),
("mantis","bug","翠鎌 スイレン","カマキリ型","green",I((1.8,.26,.28),(2.6,.42,.42,5),(.5,.42,.34),[(.45,.7,.75,.7,1.35),(.25,.75,.8,-.1,1.5),(.05,.7,.75,-1.1,1.4)],.12,1.55,k="ex pipe",mant=1.9,ant=1.0,eyes=1.4,wings=[(2.1,1.0,.3)],pro=(1.7,58),style="spur")),
("ant","bug","群鋼 グンコウ","アリ型","crimson",I((1.4,.38,.36),(1.8,.62,.6,3),(1.0,.52,.46),LEG6(1.5,.75,1.75),.13,1.15,k="ex pipe",mand=.7,ant=1.1,style="black",can=1)),
("bee","bug","蜂槍 ホウソウ","スズメバチ型","orange",I((1.2,.46,.46),(2.2,.55,.55,5),(.65,.5,.46),LEG6(.7,.1,.95),.1,2.6,k="fan ex pipe",mand=.4,ant=.7,wings=[(2.4,.9,.8),(1.7,.7,.4)],cls="hover",sting=1)),
("dragonfly","bug","蜻光 セイコウ","トンボ型","teal",I((1.2,.36,.44),(4.2,.2,.2,8),(.6,.46,.42),LEG6(.4,-.05,.55),.07,2.7,k="ex2 pipe",wings=[(3.0,.85,.85),(2.8,1.0,.35)],eyes=1.9,cls="hover")),
("hopper","bug","跳蝗 チョウコウ","バッタ型","green",I((1.3,.4,.5),(2.6,.42,.42,5),(.65,.36,.48),[(.85,.55,.4,.5,1.0),(.5,.6,.4,.0,1.1),(.15,.75,1.7,-1.5,1.1)],.15,1.05,k="louv ex pipe",ant=1.0,mand=.3,ely=1,style="jump spur",can=1)),
("moth","bug","鱗炎 リンエン","ガ型","pink",I((1.0,.42,.44),(1.6,.42,.42,4),(.5,.36,.34),LEG6(.4,-.05,.55),.07,2.8,k="ex pipe",wings=[(3.2,2.4,.8),(2.0,2.0,.3)],ant=.9,eyes=1.4,cls="hover")),
("spider","bug","絡糸 ラクシ","クモ型","navy",I((1.3,.6,.42),(2.0,.85,.8,3),(.6,.46,.36),[(.9,1.0,1.1,1.3,2.1),(.65,1.15,1.2,.6,2.5),(.4,1.15,1.2,-.4,2.5),(.15,1.0,1.1,-1.4,2.2)],.15,1.2,k="fan ex pipe",mand=.45,eyes=.8,style="black spur",can=1)),
("scorpion","bug","毒塔 ドクトウ","サソリ型","crimson",I((2.6,.62,.42),(4.6,.3,.3,7),(.6,.46,.32),[(.85,.8,.5,.6,1.5),(.62,.9,.55,.2,1.7),(.38,.9,.55,-.3,1.7),(.14,.8,.5,-.9,1.6)],.13,.85,claws=(.95,.8,1.1),tailarc=1,k="fan louv ex2 pipe",mand=.3,style="heavy",can=2)),
("centi","bug","百輪 ヒャクリン","ムカデ型","orange",S(8.5,.4,.45,(1.0,.4,.32,"flat",""),13,"thago",11)),
("crab","bug","甲鋏 コウキョウ","カニ型","orange",I((1.7,1.35,.55),(.6,1.0,.4,1),(.4,.7,.3),[(.85,1.0,.75,.45,1.9),(.6,1.1,.85,.1,2.1),(.35,1.1,.85,-.3,2.1),(.1,1.0,.75,-.8,1.9)],.17,1.05,claws=(1.35,.95,1.3),k="fan ex2 pipe",eyes=1.2,style="heavy blade",can=2)),
("lobster","bug","紅鋏 ベニバサミ","ロブスター型","crimson",I((1.9,.5,.5),(3.0,.48,.4,6),(.7,.34,.32),[(.75,.65,.45,.4,1.2),(.52,.7,.5,.1,1.3),(.3,.7,.5,-.3,1.3),(.1,.65,.45,-.7,1.2)],.11,.85,claws=(1.3,.65,1.4),k="fan ex pipe",ant=2.4,style="blade",can=2)),
]
