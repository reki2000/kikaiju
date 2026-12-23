"""sculta出力GLBを骨×材質で結合・量子化した軽量GLBへ変換 (KHR_mesh_quantization)"""
import json,struct,sys,numpy as np
def pack(src,dst,rig):
    b=open(src,"rb").read(); n=struct.unpack("<I",b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]; N=j["nodes"]
    CT={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8}; K={"VEC3":3,"SCALAR":1}
    def acc(i):
        a=j["accessors"][i]; v=j["bufferViews"][a["bufferView"]]; k=K[a["type"]]; return np.frombuffer(B,CT[a["componentType"]],a["count"]*k,v.get("byteOffset",0)+a.get("byteOffset",0)).reshape(-1,k)
    out=dict(asset=dict(version="2.0",generator="sculta + pack.py",extras=dict(rig=rig)),extensionsUsed=["KHR_mesh_quantization"],extensionsRequired=["KHR_mesh_quantization"],nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[]); mats={}; blob=bytearray(); tris=0
    def view(a,t=None,stride=None):
        while len(blob)%4: blob.append(0)
        v=dict(buffer=0,byteOffset=len(blob),byteLength=a.nbytes); 
        if t: v["target"]=t
        if stride: v["byteStride"]=stride
        blob.extend(a.tobytes()); out["bufferViews"].append(v); return len(out["bufferViews"])-1
    def walk(i):
        nonlocal tris
        x=N[i]; o=dict(name=x["name"]); idx=len(out["nodes"]); out["nodes"].append(o)
        if "translation" in x: o["translation"]=x["translation"]
        g={}; ch=[]
        for c in x.get("children",[]):
            y=N[c]
            if "mesh" not in y: ch.append(walk(c)); continue
            t=np.array(y.get("translation",[0,0,0])); s=np.array(y.get("scale",[1,1,1]),float); assert "matrix" not in y
            a_,b_,c_,w_=y.get("rotation",[0,0,0,1]); Rm=np.array([[1-2*(b_*b_+c_*c_),2*(a_*b_-c_*w_),2*(a_*c_+b_*w_)],[2*(a_*b_+c_*w_),1-2*(a_*a_+c_*c_),2*(b_*c_-a_*w_)],[2*(a_*c_-b_*w_),2*(b_*c_+a_*w_),1-2*(a_*a_+b_*b_)]])
            for p in j["meshes"][y["mesh"]]["primitives"]:
                P=acc(p["attributes"]["POSITION"])*s@Rm.T+t; Q=acc(p["attributes"]["NORMAL"])/s@Rm.T; Q=Q/np.maximum(1e-9,np.linalg.norm(Q,axis=1,keepdims=True)); I=acc(p["indices"]).reshape(-1,3).astype(np.int64)
                if np.prod(s)<0: I=I[:,::-1]
                g.setdefault(y["name"].split("__")[1],[]).append((P,Q,I,p["material"]))
        for m,L in g.items():
            if m not in mats: mats[m]=len(mats); M=dict(j["materials"][L[0][3]]); M["name"]=m; out["materials"].append(M)
            P=np.concatenate([q[0] for q in L]); Q=np.concatenate([q[1] for q in L]); of=np.cumsum([0]+[len(q[0]) for q in L[:-1]]); I=np.concatenate([q[2]+k for q,k in zip(L,of)]).ravel(); tris+=len(I)//3
            c=(P.max(0)+P.min(0))/2; h=float(max(1e-6,(P.max(0)-P.min(0)).max()/2)); R=np.zeros((len(P),4),np.int16); R[:,:3]=np.round((P-c)/h*32767); S=np.zeros((len(P),4),np.int8); S[:,:3]=np.round(Q*127)
            # 完全に同一な頂点を統合
            key=np.concatenate([R.view(np.uint8).reshape(len(P),-1),S.view(np.uint8)],1); _,f,inv=np.unique(np.ascontiguousarray(key).view([("",key.dtype)]*key.shape[1]).ravel(),return_index=True,return_inverse=True); R,S,I=R[f],S[f],inv.ravel()[I]
            I=I.astype(np.uint16 if len(R)<65535 else np.uint32); A=len(out["accessors"])
            out["accessors"]+= [dict(bufferView=view(R,34962,8),componentType=5122,normalized=True,count=len(R),type="VEC3",min=[int(v) for v in R[:,:3].min(0)],max=[int(v) for v in R[:,:3].max(0)]),dict(bufferView=view(S,34962,4),componentType=5120,normalized=True,count=len(S),type="VEC3"),dict(bufferView=view(I,34963),componentType=5123 if I.dtype==np.uint16 else 5125,count=len(I),type="SCALAR")]
            out["meshes"].append(dict(primitives=[dict(attributes=dict(POSITION=A,NORMAL=A+1),indices=A+2,material=mats[m])])); out["nodes"].append(dict(name=f"{x['name']}__{m}",mesh=len(out["meshes"])-1,translation=[float(v) for v in c],scale=[h]*3)); ch.append(len(out["nodes"])-1)
        if ch: o["children"]=ch
        return idx
    r=[walk(i) for i in j["scenes"][j.get("scene",0)]["nodes"]]; out["scenes"]=[dict(nodes=r)]; out["scene"]=0
    while len(blob)%4: blob.append(0)
    out["buffers"]=[dict(byteLength=len(blob))]; J=json.dumps(out,separators=(",",":"),ensure_ascii=False).encode(); J+=b" "*(-len(J)%4)
    open(dst,"wb").write(struct.pack("<III",0x46546C67,2,28+len(J)+len(blob))+struct.pack("<II",len(J),0x4E4F534A)+J+struct.pack("<II",len(blob),0x004E4942)+blob); return tris
