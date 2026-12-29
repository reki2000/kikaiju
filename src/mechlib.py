"""機械獣ジェネレータ: 種ごとの骨格と部品定義から Sculta-Pipe スクリプトとリグJSONを出力する。
座標: x=前, y=左, z=上 (m)。名前が _l で終わる骨は _r へ自動で鏡像複製する。"""
import ast, json, math, subprocess, os
SCULTA = os.environ.get("SCULTA", "sculta")

def n(v): 
    s = f"{v:.4f}".rstrip("0").rstrip("."); return "0" if s in ("-0", "") else s
def tup(p): return "(" + ",".join(n(c) for c in p) + ")"
def lst(ps): return "[" + ",".join(tup(p) for p in ps) + "]"
def area(p): return sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p)))/2
def ccw(p): return p if area(p) > 0 else p[::-1]

def inset(poly, d):
    """多角形をdだけ内側へオフセット(マイター)"""
    poly = ccw(poly); out = []
    for i in range(len(poly)):
        a, b, c = poly[i-1], poly[i], poly[(i+1) % len(poly)]
        def nm(p, q):
            dx, dy = q[0]-p[0], q[1]-p[1]; l = math.hypot(dx, dy); return (-dy/l, dx/l)
        n1, n2 = nm(a, b), nm(b, c); k = 1+n1[0]*n2[0]+n1[1]*n2[1]; k = max(k, .35)
        out.append((b[0]+d*(n1[0]+n2[0])/k, b[1]+d*(n1[1]+n2[1])/k))
    return out

# ---- 断面 (y, p) p=上/前方向 ----
def sec(w, tw, zt, z1, z2, zb, bw):
    return [(w,z2),(w,z1),(tw,zt),(-tw,zt),(-w,z1),(-w,z2),(-bw,zb),(bw,zb)]
def crect(y0, y1, p0, p1, c):
    c = min(c, (y1-y0)*.45, (p1-p0)*.45)
    return [(y0+c,p0),(y1-c,p0),(y1,p0+c),(y1,p1-c),(y1-c,p1),(y0+c,p1),(y0,p1-c),(y0,p0+c)]
def archsec(w, tw, top, st, lo, t, lw=None):
    lw = w if lw is None else lw
    o = [(lw,lo),(w,st),(tw,top),(-tw,top),(-w,st),(-lw,lo)]
    i = [(-lw+t,lo),(-w+t,st-t*.4),(-tw+t*.35,top-t),(tw-t*.35,top-t),(w-t,st-t*.4),(lw-t,lo)]
    return o+i

# ---- 形状 (式の文字列を返す) ----
def along(A, B, secs, ref="up", y=0):
    """A→B((x,z))を軸に断面をロフト。secs=[(距離, 断面)]"""
    dx, dz = B[0]-A[0], B[1]-A[1]; th = math.atan2(dx, dz)
    s = (1 if -math.sin(th) >= 0 else -1) if ref == "up" else (1 if math.cos(th) >= -1e-9 else -1)
    rows = []
    for d, pts in secs:
        q = [(s*p, v) for v, p in pts]
        rows.append((d, q))
    if area(rows[len(rows)//2][1]) < 0: rows = [(d, q[::-1]) for d, q in rows]
    return "loft([" + ",".join(f"({n(d)},{lst(q)})" for d, q in rows) + f"]) | rot(0,{n(math.degrees(th))},0) | move({n(A[0])},{n(y)},{n(A[1])})"
def hull(secs): return along((0,0), (1,0), secs)
def saddle(x0, x1, a, b, t=.07, c=.05, A=(0,0), B=(1,0), mid=None):
    """背をまたぐ装甲。a,b = dict(w,tw,top,st,lo[,lw])"""
    def g(q, k): return archsec(q["w"]-k, q["tw"]-k*.6, q["top"]-k, q["st"]-k*.5, q["lo"], t*.8 if k else t, (q.get("lw") or q["w"])-k)
    r = [(x0,g(a,c)),(x0+c,g(a,0))]
    if mid: r.append(((x0+x1)/2, g(mid,0)))
    return along(A, B, r+[(x1-c,g(b,0)),(x1,g(b,c))])
def plate(poly, y0, t, c=.04, at=(0,0), rx=0, rz=0, ry=0):
    """左側面(+y)へ張り出す面取り板。poly=(x,z)"""
    poly = ccw(poly)
    r = f"loft([(0,{lst(poly)}),({n(max(t-c,t*.4))},{lst(poly)}),({n(t)},{lst(inset(poly,c))})]) | rot(90,0,0) | scale(1,-1,1)"
    if rx or ry or rz: r += f" | rot({n(rx)},{n(ry)},{n(rz)})"
    return r + f" | move({n(at[0])},{n(y0)},{n(at[1])})"
def fin(poly, t, c, y=0, rx=0, at=(0,0)):
    """両刃の板 (xz面)"""
    poly = ccw(poly)
    return f"loft([({n(-t/2)},{lst(inset(poly,c))}),(0,{lst(poly)}),({n(t/2)},{lst(inset(poly,c))})]) | rot(90,0,0)" + (f" | rot({n(rx)},0,0)" if rx else "") + f" | move({n(at[0])},{n(y)},{n(at[1])})"
def prism(poly, y0, y1):
    return f"extrude2d({lst(ccw(poly))},{n(min(-y0,-y1))},{n(max(-y0,-y1))}) | rot(90,0,0)"
def rod(A, B, r, segs=12):
    """3点座標A→Bの円柱"""
    return f"tube([{tup(A)},{tup(B)}],r={n(r)})"
def cable(pts, r=.03, segs=12): return f"tube(bezier({lst(pts)},segs={segs}),r={n(r)})"
def horn(pts, r, end=.06, sides=8, segs=10): return f"sweep(regpoly2d({sides},{n(r)}),bezier({lst(pts)},segs={segs}),scale_end={n(end)})"
def ycyl(r, h, P, y, segs=20): return f"cyl({n(r)},{n(h)},segs={segs},axis=y,at={tup((P[0],y,P[1]))})"
def cap(r, h, P, y, segs=20):
    """関節カバー: 中央が凹んだ円盤"""
    pr = [(0,0),(r,0),(r,h*.55),(r*.86,h),(r*.56,h),(r*.48,h*.55),(0,h*.55)]
    return f"revolve({lst(pr)},segs={segs}) | rot(-90,0,0) | move({n(P[0])},{n(y)},{n(P[1])})"
def bolts(P, R, k, r, y, h=.03, ph=0):
    return f"cyl({n(r)},{n(h)},segs=6,axis=y,at={lst([(P[0]+R*math.cos(ph+i*2*math.pi/k),y,P[1]+R*math.sin(ph+i*2*math.pi/k)) for i in range(k)])})"
def teeth(pts, r, h, up=False, segs=5):
    return f"cone({n(r)},0.004,{n(h)},segs={segs})" + ("" if up else " | rot(180,0,0)"), pts

def fillet(poly, q=.24):
    """多角形の角を落として倍の点数にする(装甲の丸み)。点の対応順は保つ"""
    N=len(poly); o=[]; l=[math.dist(poly[i],poly[(i+1)%N]) for i in range(N)]
    for i in range(N):
        a,b,c=poly[i-1],poly[i],poly[(i+1)%N]; d=q*min(l[i-1],l[i])
        for w,k in((a,l[i-1]),(c,l[i])): t=d/max(k,1e-9); o.append((b[0]+(w[0]-b[0])*t,b[1]+(w[1]-b[1])*t))
    return o
def rounded(e):
    """式中のloft断面をすべて丸める"""
    out="";i=0
    while True:
        j=e.find("loft([",i)
        if j<0: return out+e[i:]
        k=j+5; d=0; q=k
        while True:
            d+=(e[q] in "[(")-(e[q] in "])"); q+=1
            if d==0: break
        rows=ast.literal_eval(e[k:q]); 
        if len(rows)>1 and len(rows[0][1])<=16: rows=[(z,fillet(list(P))) for z,P in rows]
        out+=e[i:j]+"loft(["+",".join(f"({n(z)},{lst(P)})" for z,P in rows)+"]"; i=q
def slits(P, w, h, N, dep, rx=0, slant=.0, ry=0):
    """放熱スリット: 装甲面に並ぶ細い溝(暗色の細板)。P=面上の点, rx=面の傾き(度)"""
    e=",".join(f"box({n(w/N*.42)},{n(dep)},{n(h)}) | rot(0,{n(slant)},0) | move({n((i-(N-1)/2)*w/N)},0,0)" for i in range(N))
    return f"union([{e}]) | rot(0,{n(ry)},0) | rot({n(rx)},0,0) | move({n(P[0])},{n(P[1])},{n(P[2])})"

class Mech:
    def __init__(s, name, mats): s.name=name; s.mats=mats; s.bones={}; s.parts=[]; s.rig=dict(name=name,pistons=[]); s.k=0
    def bone(s, name, P, parent=None, y=0):
        s.bones[name]=(parent,(P[0],y,P[1]))
        if name.endswith("_l"):
            pr = parent[:-2]+"_r" if parent and parent.endswith("_l") else parent
            s.bones[name[:-2]+"_r"]=(pr,(P[0],-y,P[1]))
    def add(s, bone, mat, expr, sym=False):
        if sym: expr += " | mirror(y)"
        s.k+=1; s.parts.append((bone,mat,s.k,expr))
        if bone.endswith("_l"): s.parts.append((bone[:-2]+"_r",mat,s.k,expr+" | scale(1,-1,1)"))
    def scatter(s, bone, mat, te, sym=False):
        e, pts = te; s.add(bone, mat, e if False else f"union([{','.join(e+f' | move({n(p[0])},{n(p[1])},{n(p[2])})' for p in pts)}])", sym)
    def joint(s, bone, P, y, r, w, glow=True, capmat="armor2", big=False):
        """関節: 暗色の軸受ハウジング+一回り小さい単色キャップ(六角穴)"""
        s.add(bone,"frame",ycyl(r*.84,w*2,P,y,20)); s.add(bone,"frame",cap(r*.9,w*.34,P,y+w*.9,20))
        (s.knob(bone,P,y+w*1.12,r*.5,w*.36) if not big else (s.add(bone,"frame",ycyl(r*.52,r*.24,P,y+r*1.3,20)),s.knob(bone,P,y+r*1.38,r*.38,r*.24)))
    def knob(s,bone,P,y,r,h):
        reinforced=s.name in "rex trike bear bull rhino mammoth bison elephant ankylo gorilla".split()
        if reinforced:
            for k in range(4):
                a=k*math.pi/2+.785
                s.add(bone,"steel",ycyl(r*.105,h*.4,(P[0]+r*.71*math.cos(a),P[1]+r*.71*math.sin(a)),y+h,6))
        pr=[(0,0),(r,0),(r,h*.7),(r*.96 if reinforced else r*.86,h),(0,h)]
        s.add(bone,"cap",f"revolve({lst(pr)},segs=20) | cut(cyl({n(r*.5)},{n(h*.9)},segs=6) | move(0,0,{n(h)})) | rot(-90,0,0) | move({n(P[0])},{n(y)},{n(P[1])})")
    def hose(s,bone,pts,r,sym=False,N=None):
        """太い蛇腹管: 芯+等間隔の輪"""
        B=lambda t:tuple((1-t)**3*pts[0][i]+3*(1-t)**2*t*pts[1][i]+3*(1-t)*t*t*pts[2][i]+t**3*pts[3][i] for i in range(3))
        L=sum(math.dist(B(i/20),B((i+1)/20)) for i in range(20)); N=N or max(5,min(16,int(L/(r*1.05)))); s.add(bone,"rubber",cable(pts,r*.78,12),sym); R=[]
        for i in range(N):
            t=(i+.5)/N; p=B(t); a,b=B(t-.01),B(t+.01); v=[b[j]-a[j] for j in range(3)]; l=math.hypot(*v); ph=math.degrees(math.atan2(v[1],v[0])); th=math.degrees(math.acos(max(-1,min(1,v[2]/l))))
            R.append(f"cyl({n(r)},{n(L/N*.55)},segs=10) | rot(0,{n(th)},0) | rot(0,0,{n(ph)}) | move({n(p[0])},{n(p[1])},{n(p[2])})")
        for q in R: s.add(bone,"rubber",q,sym)
    def limb(s, bone, A, B, y, r0, r1):
        """骨組: 先細りの芯材+両側の補強レール"""
        L=math.hypot(B[0]-A[0],B[1]-A[1])
        s.add(bone,"frame",along(A,B,[(0,crect(-r0*.7,r0*.7,-r0,r0,r0*.3)),(L*.5,crect(-r1*.6,r1*.6,-r1*.8,r1*.8,r1*.25)),(L,crect(-r1*.7,r1*.7,-r1,r1,r1*.3))],"front",y))
    def shell(s, bone, mat, A, B, y, rows, c=.05):
        """脚の外装。rows=[(距離, 後, 前, 内, 外)]"""
        rr=[]; 
        for i,(d,b,f,yi,yo) in enumerate(rows):
            ch=min(f-b,yo-yi)*.28
            full=crect(-yi,yo,-b,f,ch) if False else crect(yi,yo,b,f,ch)
            sm=crect(yi+c,yo-c,b+c,f-c,ch)
            if i==0: rr+=[(d,sm),(d+c,full)]
            elif i==len(rows)-1: rr+=[(d-c,full),(d,sm)]
            else: rr.append((d,full))
        s.add(bone,mat,along(A,B,rr,"front",y))
    def piston(s, a, pa, b, pb, r):
        """2つの骨を結ぶ伸縮シリンダー。形状は縮小処理の後、build時に作る"""
        s.pis=getattr(s,"pis",[]); s.pis.append([a,tuple(pa),b,tuple(pb),r])
        if a.endswith("_l") or b.endswith("_l") or pa[1]!=0:
            f=lambda q:q[:-2]+"_r" if q.endswith("_l") else q
            s.pis.append([f(a),(pa[0],-pa[1],pa[2]),f(b),(pb[0],-pb[1],pb[2]),r])
    def _pistons(s):
        for i,(a,pa,b,pb,r) in enumerate(getattr(s,"pis",[])):
            na,nb=f"pst{i}a",f"pst{i}b"; s.bones[na]=(a,pa); s.bones[nb]=(b,pb)
            m=lambda t: tuple(pa[j]+(pb[j]-pa[j])*t for j in range(3))
            for bone,mat,e in ((na,"frame",rod(pa,m(.56),r)),(na,"steel",rod(m(.5),m(.59),r*1.22)),(nb,"steel",rod(m(.3),pb,r*.55)),(nb,"frame",f"sphere({n(r*1.1)},segs=8,rings=6,at={tup(pb)})"),(na,"frame",f"sphere({n(r*1.25)},segs=8,rings=6,at={tup(pa)})")):
                s.k+=1; s.parts.append((bone,mat,s.k,e))
            s.rig["pistons"].append([na,nb])
    def shrink(s, root, q):
        """root以下の骨・部品・標識・放出口を、rootの関節位置を中心にq倍する"""
        O=s.bones[root][1]; sub={root}; g=True
        while g: g=[b for b,(p,_) in s.bones.items() if p in sub and b not in sub]; sub|=set(g)
        f=lambda P:tuple(O[j]+(P[j]-O[j])*q for j in range(3)); mv=f" | move({n(-O[0])},{n(-O[1])},{n(-O[2])}) | scale({n(q)},{n(q)},{n(q)}) | move({n(O[0])},{n(O[1])},{n(O[2])})"
        for b in sub: s.bones[b]=(s.bones[b][0],f(s.bones[b][1]))
        s.parts=[(b,m,k,e+mv if b in sub else e) for b,m,k,e in s.parts]
        for r in getattr(s,"pis",[]):
            ia,ib=r[0] in sub,r[2] in sub
            if ia: r[1]=f(r[1])
            if ib: r[3]=f(r[3])
            if ia and ib: r[4]*=q
        for d in s.rig.get("decals",[])+s.rig.get("vents",[]):
            if d["b"] in sub:
                d["p"]=list(f(d["p"]))
                for k in("w","r"):
                    if k in d: d[k]=round(d[k]*q,4)
        if "head" in sub:
            for k in("eye","mouth"):
                if k in s.rig: s.rig[k]=list(f(s.rig[k]))
    def slide(s, root, dx):
        """root以下を前後へ平行移動する(胴の短縮用)"""
        sub={root}; g=True
        while g: g=[b for b,(p,_) in s.bones.items() if p in sub and b not in sub]; sub|=set(g)
        f=lambda P:(P[0]+dx,P[1],P[2])
        for b in sub: s.bones[b]=(s.bones[b][0],f(s.bones[b][1]))
        s.parts=[(b,m,k,e+f" | move({n(dx)},0,0)" if b in sub else e) for b,m,k,e in s.parts]
        for r in getattr(s,"pis",[]):
            if r[0] in sub: r[1]=f(r[1])
            if r[2] in sub: r[3]=f(r[3])
        for d in s.rig.get("decals",[])+s.rig.get("vents",[])+s.rig.get("nav",[]):
            if d["b"] in sub: d["p"]=list(f(d["p"]))
    def tilt(s, root, deg):
        """root以下を関節位置まわりに前傾させる(正=うつむく)"""
        O=s.bones[root][1]; sub={root}; g=True; a=math.radians(deg); c,q=math.cos(a),math.sin(a)
        while g: g=[b for b,(p,_) in s.bones.items() if p in sub and b not in sub]; sub|=set(g)
        R=lambda v:(v[0]*c+v[2]*q,v[1],-v[0]*q+v[2]*c); f=lambda P:tuple(O[j]+R([P[i]-O[i] for i in range(3)])[j] for j in range(3)); mv=f" | move({n(-O[0])},{n(-O[1])},{n(-O[2])}) | rot(0,{n(deg)},0) | move({n(O[0])},{n(O[1])},{n(O[2])})"
        for b in sub: s.bones[b]=(s.bones[b][0],f(s.bones[b][1]))
        s.parts=[(b,m,k,e+mv if b in sub else e) for b,m,k,e in s.parts]
        for r in getattr(s,"pis",[]):
            if r[0] in sub: r[1]=f(r[1])
            if r[2] in sub: r[3]=f(r[3])
        for d in s.rig.get("decals",[])+s.rig.get("vents",[]):
            if d["b"] in sub: d["p"]=list(f(d["p"])); d["d"]=list(R(d["d"])); 
        for k in("eye","mouth"):
            if k in s.rig: s.rig[k]=list(f(s.rig[k]))
    def path(s,b):
        r=[b]
        while s.bones[r[0]][0]: r.insert(0,s.bones[r[0]][0])
        return "/".join(r)
    def build(s, out):
        # 尾の節に沿う放熱板。水中機は縦の整流板、長い尾は低い分割装甲。
        tail=s.rig.get("tail",[])
        for i,(a,b) in enumerate(zip(tail,tail[1:])):
            if i%2 or i>=6 or a not in s.bones or b not in s.bones: continue
            x,y,z=s.bones[a][1]; X,Y,Z=s.bones[b][1]
            if abs(y)>.01 or x-X<.08: continue
            d=min(x-X,s.rig.get("ref",2)*.32)
            h=d*max(.42,min(1.18,5/len(tail)))*(1-i/len(tail))
            if s.rig.get("cls")=="swim": h*=1.45
            outline=[(x,z),(x-d*.28,z+h*.82),(x-d*.97,Z+h),(x-d*.72,Z)]
            if abs(Z-z)>d*.45: continue
            s.add(a,"armor2",fin(outline,d*.16,d*.025))
            s.add(a,"steel",rod((x-d*.28,0,z+h*.8),(x-d*.95,0,Z+h),d*.034,6))
        s._pistons()
        L=[f"# {s.name} — generated by src/build.py (Sculta-Pipe, Z-up, +X forward, metres)","units(\"m\")"]
        for m,v in s.mats.items():
            pass
        by={}
        for b,m,k,e in s.parts:
            nm=f"{b}__{m}__{k}"; e=rounded(e) if m in("armor","armor2","armorS","frame2") and "union([" not in e else e; L.append(f"{nm} = {e} | {s.mats[m]}"); by.setdefault(b,[]).append(nm)
        for b,(p,P) in s.bones.items():
            names=by.get(b)
            assert names, f"empty bone {b}"
            L.append(f"group(\"{s.path(b)}\", [{','.join(chr(34)+q+chr(34) for q in names)}], pivot={tup(P)})")
        f=f"{out}/{s.name}.sculta"; open(f,"w").write("\n".join(L)+"\n")
        r=subprocess.run([SCULTA,"eval","--strict","--scene","--smooth","28","--out",f"{out}/{s.name}.glb",f],capture_output=True,text=True)
        t=r.stdout.splitlines(); bad=[l for l in t if "WT=OPEN" in l or ("NM=" in l and "NM=0" not in l)]
        print(s.name,"exit",r.returncode,"parts",len(s.parts),"bones",len(s.bones),t[0] if t else "",r.stderr[:1500],*bad[:5],sep=" | ")
        if r.returncode: raise SystemExit(1)
        s.rig["bones"]={b:[p,list(P)] for b,(p,P) in s.bones.items()}
        json.dump(s.rig,open(f"{out}/{s.name}.rig.json","w"))

def mat(nm,c,me,ro,em=None): 
    return f"mat(\"{nm}\",color={tup(c)},metallic={me},roughness={ro}" + (f",emissive={tup(em)}" if em else "") + ")"
def palette(a, a2, glow):
    lum=lambda c:.3*c[0]+.6*c[1]+.1*c[2]; dk=lum(a)<.14 # 装甲が黒系なら骨格を明るい鋼色に
    capc=(.36,.42,.38) if dk else (.60,.62,.61) if lum(a)<.5 else (.16,.18,.22); capc=tuple(.86*c+.14*c*g*1.6 for c,g in zip(capc,glow))
    fr=(.20,.205,.215) if dk else (.085,.09,.10)
    P=palette0(a,a2,glow); P["cap"]=mat("cap",capc,.05,.5); P["frame"]=mat("frame",fr,.55,.46); P["frame2"]=mat("frame2",tuple(c*1.5+.02 for c in fr),.5,.44); P["armor"]=mat("armor",a,.12,.4); P["steel"]=mat("steel",(.46,.47,.49),.9,.34); return P
def palette0(a, a2, glow):
    return dict(armor=mat("armor",a,.25,.42),armor2=mat("armor2",a2,.3,.45),armorS=mat("armorS",(.74,.75,.76),.95,.3),armorF=mat("armorF",(.86,.84,.78),.55,.27),lens=mat("lens",(.045,.06,.075),.6,.18),lamp=mat("lamp",(1,.93,.78),0,.4,(1,.9,.7)),nozzle=mat("nozzle",(.30,.27,.27),.92,.34),copper=mat("copper",(.72,.40,.22),.95,.32),heat=mat("heat",(1,.3,.06),0,.6,(1,.3,.06)),film=mat("film",glow,.1,.25,tuple(c*.35 for c in glow)).replace(",metallic",",alpha=.5,double_sided=true,metallic"),frame=mat("frame",(.25,.265,.285),.7,.48),
      steel=mat("steel",(.74,.75,.76),.95,.28),rubber=mat("rubber",(.07,.07,.08),0,.8),glow=mat("glow",glow,0,.4,glow),fang=mat("fang",(.86,.84,.78),.55,.25))
