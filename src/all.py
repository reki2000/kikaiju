import sys,os,json,re,time,traceback
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import build; sys.modules["build"]=build
from mechlib import *; from species import *; from pack import pack
O=sys.argv[1]; WEB=sys.argv[2]; only=set(sys.argv[3:]); build.OUT=O; os.makedirs(O,exist_ok=True); os.makedirs(WEB,exist_ok=True)
def bb(i):
    r=json.load(open(f"{O}/{i}.rig.json"));return r
HS=dict(horse=.9,ammo=1,elephant=.84,mammoth=.84,brachio=.9,diplo=.92,amarga=.92,giraffe=.86,hippo=.84,bear=.76,boar=.74,hyena=.76,bison=.78,croc=.8,dimetro=.78,spino=.78,allo=.78,carno=.78,ankylo=.82,manta=1,plesio=.9,gorilla=.95,baboon=.98,bee=.86,moth=.9,dragonfly=.84,stego=.9)
TILT=dict(horse=40,deer=34,gazelle=34,moose=30,giraffe=26,bull=26,bison=32,ram=30,rhino=22,boar=16,iguano=14,para=12,roo=16,rabbit=14,theri=16,ostrich=8,brachio=14,gorilla=6,baboon=14)
def headfix(m,i,cat):
    """頭身の調整。魚体は胴と頭が連続するため対象外"""
    if m.rig["cls"] in("swim","float") and i!="plesio" or i in("anomalo","manta"): return
    q=HS.get(i,1 if cat=="bug" else .79)
    if q<1: m.shrink("head",q)
    a=TILT.get(i,0)
    if a: m.tilt("head",a)
def one(e):
    i,cat,nm,ty,pal,fn=e; a,b,g,ink=PAL[pal]; m=Mech(i,palette(a,b,g)); fn(m); headfix(m,i,cat); m.build(O); return ink
L=[("rex","dino2","赤銅 シャクドウ","ティラノサウルス型",None,build.rex),("trike","dino4","黄銅 オウドウ","トリケラトプス型",None,build.trike),("wolf","carn","白銀 シロガネ","オオカミ型",None,build.wolf)]
ORI=dict(rex=("#f2ead8","biped",3.5),trike=("#1d1a12","heavy",2.45),wolf=("#1a2a44","digit",2.1)); err=[]; cp=f"{WEB}/../catalog.json"; old={c["id"]:c for c in json.load(open(cp))["m"]} if os.path.exists(cp) else {}
order=[]
for c,_ in CATN: order+=[e for e in L+E if e[1]==c]
for e in order:
    if only and e[0] not in only: continue
    try:
        if e[4] is None: e[5](); ink=ORI[e[0]][0]
        else: ink=one(e)
        r=bb(e[0]); r["ink"]=ink
        if e[1]=="dino4": r["wk"]=.8
        if e[4] is None: r["cls"],r["ref"]=ORI[e[0]][1:]
        t=pack(f"{O}/{e[0]}.glb",f"{WEB}/{e[0]}.glb",r)
        import numpy as np, struct
        d=open(f"{WEB}/{e[0]}.glb","rb").read(); n_=struct.unpack("<I",d[12:16])[0]; j=json.loads(d[20:20+n_]); lo=[9e9]*3; hi=[-9e9]*3
        def w(k,o):
            N=j["nodes"][k]; o=[o[q]+N.get("translation",[0]*3)[q] for q in range(3)]
            if "mesh" in N:
                A=j["accessors"][j["meshes"][N["mesh"]]["primitives"][0]["attributes"]["POSITION"]]; h=N["scale"][0]/32767
                for q in range(3): lo[q]=min(lo[q],o[q]+A["min"][q]*h); hi[q]=max(hi[q],o[q]+A["max"][q]*h)
            for c in N.get("children",[]): w(c,o)
        for k in j["scenes"][0]["nodes"]: w(k,[0]*3)
        old[e[0]]=dict(id=e[0],c=e[1],n=e[2].split()[0],y=e[2].split()[1],t=e[3],l=round(hi[0]-lo[0],1),w=round(hi[2]-lo[2],1),h=round(hi[1],1),x0=round(lo[0],2),x1=round(hi[0],2),miny=round(lo[1],2),tri=t,kb=len(d)//1024)
    except SystemExit: err.append(e[0])
    except Exception as x: err.append(e[0]); print("ERR",e[0],repr(x)); traceback.print_exc(limit=-3)
json.dump(dict(cats=CATN,m=[old[e[0]] for e in order if e[0] in old]),open(cp,"w"),ensure_ascii=False,separators=(",",":"))
print("species",len(order),"ok",len(old),"err",err); K=[c["kb"] for c in old.values()]; print("total MB",sum(K)/1024,"max",max(K)); print([(c["id"],c["miny"]) for c in old.values() if abs(c["miny"])>.06 and c["miny"]<0])
