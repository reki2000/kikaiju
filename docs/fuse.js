// 関節ごとに分かれた部品を、材質ごとに1つのスキンメッシュへまとめて描画命令を減らす
import * as THREE from 'three';
const P=new THREE.Vector3(),N=new THREE.Vector3(),NM=new THREE.Matrix3();
export function fuse(actor,all,skin,dc,dm){
 actor.updateMatrixWorld(true);const groups=new Map(),bones=[],idx=new Map();
 for(const o of [...all,...dc]){const k=o.material;(groups.get(k)||groups.set(k,[]).get(k)).push(o);if(!idx.has(o.parent)){idx.set(o.parent,bones.length);bones.push(o.parent)}}
 const inv=new THREE.Matrix4().copy(actor.matrixWorld).invert(),sk=new THREE.Skeleton(bones),out=[],isSkin=new Set(skin);
 for(const[m,L]of groups){let nv=0,ni=0;for(const o of L){nv+=o.geometry.attributes.position.count;ni+=o.geometry.index?o.geometry.index.count:o.geometry.attributes.position.count}
  const pos=new Float32Array(nv*3),nor=new Int8Array(nv*4),si=new Uint16Array(nv*4),sw=new Uint8Array(nv*4),uv=m===dm?new Float32Array(nv*2):null,ix=nv<65536?new Uint16Array(ni):new Uint32Array(ni);let v=0,i=0;
  for(const o of L){const g=o.geometry,a=g.attributes.position,b=g.attributes.normal,M=new THREE.Matrix4().multiplyMatrices(inv,o.matrixWorld),bi=idx.get(o.parent);NM.getNormalMatrix(M);
   if(g.index)for(let j=0;j<g.index.count;j++)ix[i++]=g.index.getX(j)+v;else for(let j=0;j<a.count;j++)ix[i++]=j+v;
   for(let j=0;j<a.count;j++,v++){P.fromBufferAttribute(a,j).applyMatrix4(M);pos[v*3]=P.x;pos[v*3+1]=P.y;pos[v*3+2]=P.z;N.fromBufferAttribute(b,j).applyMatrix3(NM).normalize();nor[v*4]=N.x*127;nor[v*4+1]=N.y*127;nor[v*4+2]=N.z*127;si[v*4]=bi;sw[v*4]=255;if(uv){uv[v*2]=g.attributes.uv.getX(j);uv[v*2+1]=g.attributes.uv.getY(j)}}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setAttribute('normal',new THREE.BufferAttribute(nor,4,true));g.setAttribute('skinIndex',new THREE.BufferAttribute(si,4));g.setAttribute('skinWeight',new THREE.BufferAttribute(sw,4,true));if(uv)g.setAttribute('uv',new THREE.BufferAttribute(uv,2));g.setIndex(new THREE.BufferAttribute(ix,1));
  const x=new THREE.SkinnedMesh(g,m);x.castShadow=L[0].castShadow;x.receiveShadow=L[0].receiveShadow;x.frustumCulled=false;x.userData.skin=isSkin.has(L[0]);actor.add(x);x.updateMatrixWorld(true);x.bind(sk,x.matrixWorld);out.push(x)}
 for(const o of [...all,...dc]){o.parent.remove(o);o.geometry.dispose()}
 all.splice(0,all.length,...out);skin.splice(0,skin.length,...out.filter(x=>x.userData.skin))}
