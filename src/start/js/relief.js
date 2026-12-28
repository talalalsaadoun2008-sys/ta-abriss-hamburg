// Vorgerechnetes Filmbild als Relief: jedes Bild traegt seine Tiefe, die Kamera darf sich ein Stueck darin bewegen
import {BufferGeometry,BufferAttribute,GLSL3} from './kern.js';
import {CustomBlending,OneFactor,OneMinusSrcAlphaFactor,AddEquation,Texture,NoColorSpace,LinearFilter,LinearMipmapLinearFilter,NearestFilter,ClampToEdgeWrapping} from 'three';
export function vormisch(m){m.blending=CustomBlending;m.blendSrc=OneFactor;m.blendDst=OneMinusSrcAlphaFactor;m.blendEquation=AddEquation;m.blendSrcAlpha=OneFactor;m.blendDstAlpha=OneMinusSrcAlphaFactor;m.transparent=true;return m}
export function flaeche(img,o={}){const t=new Texture(img);t.colorSpace=NoColorSpace;t.wrapS=t.wrapT=ClampToEdgeWrapping;t.flipY=true;t.premultiplyAlpha=!!o.alpha;if(o.zahl){t.generateMipmaps=false;t.minFilter=t.magFilter=NearestFilter}else{t.generateMipmaps=o.stufen!==false;t.minFilter=o.stufen===false?LinearFilter:LinearMipmapLinearFilter;t.magFilter=LinearFilter;t.anisotropy=4}t.needsUpdate=true;return t}
export const LEER=(()=>{const c=document.createElement('canvas');c.width=c.height=2;const x=c.getContext('2d');x.fillStyle='#000';x.fillRect(0,0,2,2);return c});
// ---- Bausteine fuer die Shader
export const RAUSCH=`float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
vec3 orange(vec3 c){float l=dot(c,vec3(.30,.55,.15));return vec3(1.,.40,.07)*(.20+1.02*pow(l,.62))+vec3(.0,.02,.0);}`;
export const RELIEF=`precision highp float;precision highp sampler2D;in vec2 uv;uniform sampler2D uT;uniform vec2 uTg,uZ;uniform vec3 uP,uR,uU,uF;uniform vec4 uK;uniform float uTeil;uniform mat4 viewMatrix,projectionMatrix;out vec3 vUw,vW;out float vE,vB;
float lies(ivec2 p){vec4 t=floor(texelFetch(uT,clamp(p,ivec2(0),ivec2(uTg)-1),0)*255.+.5);float v;if(uTeil<0.)v=t.r*16.+t.g/17.;else{float a=floor(t.g/16.),b=t.g-a*16.;v=uTeil<.5?t.r*16.+a:t.b*16.+b;}return mix(uZ.y,uZ.x,v/4095.);}
void main(){ivec2 p=ivec2(floor(uv*(uTg-1.)+.5));float i=lies(p),n=1e9,m=0.;for(int k=0;k<4;k++){float q=lies(p+(k==0?ivec2(1,0):k==1?ivec2(-1,0):k==2?ivec2(0,1):ivec2(0,-1)));n=min(n,q);m=max(m,q);}
 vE=smoothstep(.035,.12,(m-n)/m);vB=uTeil<0.?floor(texelFetch(uT,p,0).b*255.+.5)/255.:0.;vec2 t=vec2(mix(uK.x,uK.y,uv.x),mix(uK.z,uK.w,uv.y));vW=uP+(uF+uR*t.x+uU*t.y)/i;gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);vUw=vec3(uv,1.)*gl_Position.w;}`;
// Bildort im Bildraum gerade weiterfuehren (nicht perspektivisch), sonst entstehen an Tiefenspruengen feine Linien
export const BILDORT='in vec3 vUw;\n#define vU (vUw.xy/vUw.z)\n';
export function gitter(nx,ny){const p=new Float32Array(nx*ny*2),I=new Uint32Array((nx-1)*(ny-1)*6);let k=0;for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){p[k++]=i/(nx-1);p[k++]=j/(ny-1)}k=0;for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){const a=j*nx+i,b=a+1,c=a+nx,d=c+1;I[k++]=a;I[k++]=b;I[k++]=d;I[k++]=a;I[k++]=d;I[k++]=c}const g=new BufferGeometry;g.setAttribute('uv',new BufferAttribute(p,2));g.setAttribute('position',new BufferAttribute(new Float32Array(3),3));g.setIndex(new BufferAttribute(I,1));return g}
