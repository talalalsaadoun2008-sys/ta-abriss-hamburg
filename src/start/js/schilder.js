// Schilder mit Finger und Preis am Startbild, Karten mit Preisen auch ohne 3D (kleines Modul, laeuft ohne three.js)
import {zeiger} from './zeig.js';
export const ALLE=['garage','gartenhaus','haus','garten','pflaster','scheune'],ruhig=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;
// Schilder zum Druecken: haengen ueber dem Teil, das weg soll (Orte in Metern auf dem Grundstueck)
const SCHILD={garage:[-6,1.6,2.9],gartenhaus:[4.7,-3.9,3.4],haus:[0,.6,9.6],garten:[0,-3.6,3.2],pflaster:[0,-3.8,.6],scheune:[-1.5,1.7,7.6]},LAGE={garage:[-15.1,9,90],gartenhaus:[15.1,9,-90],haus:[-15.1,28,90],garten:[15.1,28,-90],pflaster:[-15.1,47,90],scheune:[15.1,47,-90]};
const KAM={breit:{P:[0,-40,28],u:[0,.28433,.95873],f:[0,.95873,-.28433],tl:-.92,tr:.92,tb:-.445,tt:.44,bild:[2000,962]},hoch:{P:[0,-34,70],u:[0,.75658,.6539],f:[0,.6539,-.75658],tl:-.335,tr:.335,tb:-.6,tt:.66,bild:[960,1805]}};
const aufPlatz=(k,p)=>{const [x,y,r]=LAGE[k],a=r*Math.PI/180;return[x+p[0]*Math.cos(a)-p[1]*Math.sin(a),y+p[0]*Math.sin(a)+p[1]*Math.cos(a),p[2]]};
export const lagen=(f,W)=>{const o={};for(const k in SCHILD){const q=f(aufPlatz(k,SCHILD[k]));if(q[0]>-20&&q[0]<W+20)o[k]=[q[0],q[1],'o']}return o};
export const unterText=root=>{const h=root.querySelector('.held');return h?h.offsetTop+h.offsetHeight+8:0};
// Schilder am Standbild (object-fit: cover, Mitte), solange kein 3D laeuft. Masse wie im CSS (Hochformat = hohes Bild)
export function ruhebild(root){
  const z=zeiger(root,ruhig),lang=matchMedia('(max-width:760px),(max-aspect-ratio:1/1) and (min-width:761px) and (max-width:1200px)');let erste=true;
  const stell=()=>{if(root.dataset.lebt)return;const W=root.clientWidth,H=root.clientHeight,K=KAM[lang.matches?'hoch':'breit'],[iw,ih]=K.bild,s=Math.max(W/iw,H/ih);
    z.setz(lagen(p=>{const d=p.map((v,i)=>v-K.P[i]),t=d[1]*K.f[1]+d[2]*K.f[2],tx=d[0]/t,ty=(d[1]*K.u[1]+d[2]*K.u[2])/t;return[(W-iw*s)/2+(tx-K.tl)/(K.tr-K.tl)*iw*s,(H-ih*s)/2+(K.tt-ty)/(K.tt-K.tb)*ih*s]},W),W,H,[],()=>unterText(root));
    if(erste||ruhig()){if(erste)z.zu('garage');erste=false;z.h.x=z.h.zx;z.h.y=z.h.zy;z.hand.style.transform=`translate(${z.h.x}px,${z.h.y}px)`}};
  const noch=()=>{z.neu();stell()};stell();addEventListener('resize',stell);[250,900,2500].forEach(m=>setTimeout(noch,m));if(document.fonts&&document.fonts.ready)document.fonts.ready.then(noch);return z}
// Geraet ohne 3D: Bild bleibt stehen, Karten mit Preisen und die beiden Nahbilder gehen trotzdem
export function ohne3d(root){const $$=q=>[...root.querySelectorAll(q)];root.classList.add('ohne3d');const zs=ruhebild(root);const st=s=>root.dataset.status=s;let k0=null,im=null;const karte=k=>$$('.karte').forEach(c=>{const a=c.dataset.fuer==k;c.classList.toggle('an',a);c.inert=!a}),wahl=k=>$$('.wahl[data-ziel]').forEach(b=>b.classList.toggle('an',b.dataset.ziel==k));
  const weg=w=>{$$('[data-weg]').forEach(b=>{const a=+b.dataset.weg==w;b.classList.toggle('an',a);b.setAttribute('aria-pressed',a)});root.dataset.leer=w;const q=k0&&document.querySelector(`[data-ziel2="${k0}"] ${w?'.nach':'img'}`);if(q){if(!im){im=document.createElement('img');im.className='ersatz';im.alt='';root.insertBefore(im,root.querySelector('.held'))}im.src=q.src;im.hidden=false}};
  const auf=k=>{k0=k;karte(k);wahl(k);root.dataset.offen=k;weg(0);zs.weg();st('einheit')},zu=()=>{k0=null;karte(null);wahl(null);root.dataset.offen='';if(im)im.hidden=true;st('haus')};
  zs.klick(auf);$$('.weiter').forEach(b=>b.addEventListener('click',()=>auf(ALLE[(ALLE.indexOf(k0)+1)%6])));$$('.wahl[data-ziel]').forEach(b=>b.addEventListener('click',()=>auf(b.dataset.ziel)));$$('[data-oeffne]').forEach(b=>b.addEventListener('click',()=>auf(b.dataset.oeffne)));$$('[data-zurueck]').forEach(b=>b.addEventListener('click',zu));$$('[data-weg]').forEach(b=>b.addEventListener('click',()=>weg(+b.dataset.weg)));root.addEventListener('keydown',e=>{if(e.key=='Escape')zu()});st('haus');return{oeffne:auf,zurueck:zu,ohne3d:true}}
