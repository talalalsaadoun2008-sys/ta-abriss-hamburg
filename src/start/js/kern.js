// Kleiner 3D-Kern: Geometrie der Einzelteile, Bilder laden, Zeitablauf
import {WebGLRenderer,Scene,PerspectiveCamera,BufferGeometry,BufferAttribute,RawShaderMaterial,Mesh,Vector3,Vector2,GLSL3,Matrix4} from 'three';
export {WebGLRenderer,Scene,PerspectiveCamera,BufferGeometry,BufferAttribute,RawShaderMaterial,Mesh,Vector3,Vector2,GLSL3,Matrix4};
export const klemm=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,t)=>a+(b-a)*t,sanft=(a,b,x)=>{x=klemm((x-a)/(b-a));return x*x*(3-2*x)},inout=t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2,aus=t=>1-Math.pow(1-t,3);
const bin=(s,T)=>{const b=atob(s),n=b.length,u=new Uint8Array(n);for(let i=0;i<n;i++)u[i]=b.charCodeAt(i);return new T(u.buffer)};
export function geo(d,o={}){
  const P=d.P||400,g=new BufferGeometry(),p=bin(d.pos,Int16Array),n=d.n,f=new Float32Array(n*3);for(let i=0;i<n*3;i++)f[i]=p[i]/P;
  g.setAttribute('position',new BufferAttribute(f,3));
  if(d.uv1)g.setAttribute('uv1',new BufferAttribute(bin(d.uv1,Uint16Array),2,true));
  const q=bin(d.uv0,Int16Array),u=new Float32Array(n*2);for(let i=0;i<n*2;i++)u[i]=q[i]/256;g.setAttribute('uv0',new BufferAttribute(u,2));
  g.setAttribute('col',new BufferAttribute(bin(d.col,Uint8Array),4,false));
  g.setIndex(new BufferAttribute(bin(d.idx,d.idx32?Uint32Array:Uint16Array),1));
  const c=new Float32Array(n*4),r=new Float32Array(n*2);
  if(d.teile){const T=d.teile,h=o.reihe?T.map(t=>o.reihe(t)):T.map((t,i)=>i),R=h.map((v,i)=>[v,i]).sort((a,b)=>a[0]-b[0]),pl=[];R.forEach((v,i)=>pl[v[1]]=i/Math.max(1,R.length-1));
    T.forEach((t,i)=>{const [,s,k,cx,cy,z0,z1]=t,z=((i*7919)%97)/97;for(let j=s;j<s+k;j++){c.set([cx,cy,z0,pl[i]],j*4);r.set([z,z1-z0],j*2)}})}
  g.setAttribute('aC',new BufferAttribute(c,4));g.setAttribute('aR',new BufferAttribute(r,2));
  g.computeBoundingSphere();return g}
const bild1=src=>new Promise((ok,no)=>{const i=new Image();i.decoding='async';i.onload=()=>ok(i);i.onerror=no;i.src=src});
export const ladeBild=async src=>{try{const r=await fetch(src);if(!r.ok)throw 0;const u=URL.createObjectURL(await r.blob()),i=await bild1(u);setTimeout(()=>URL.revokeObjectURL(u),9e3);return i}catch(e){return bild1(src)}};
export class Uhr{constructor(){this.l=[]}
  los(dauer,f,fertig){const e={t:0,d:dauer,f,fertig,s:null};this.l.push(e);return e}
  weg(e){this.l=this.l.filter(x=>x!==e)}
  tick(dt){for(const e of[...this.l]){e.t=Math.min(e.d,e.t+dt);e.f(e.d?e.t/e.d:1);if(e.t>=e.d){this.weg(e);e.fertig&&e.fertig()}}return this.l.length>0}}
export const ruhig=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;
