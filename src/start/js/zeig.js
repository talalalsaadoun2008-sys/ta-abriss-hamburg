// Damit jeder merkt, dass man druecken kann: Schilder mit Finger und Preis am Bild, eine Hand macht es vor. Fuer Haus und Strasse gleich
const PFAD='M18 30.500V9.300a3.500 3.500 0 0 1 7 0V22a3.100 3.100 0 0 1 6.200.8v1.400a3 3 0 0 1 5.900.9v1.500a2.800 2.800 0 0 1 5.400 1V35c0 6.300-4.600 10.500-11 10.500h-3.400c-4.300 0-7.700-1.600-10-4.800L10.100 32.300a3.300 3.300 0 0 1 5-4.300z';
const svg=(k)=>`<svg viewBox="0 0 48 48" aria-hidden="true"><path d="${PFAD}"${k||''}/></svg>`;
export const kurz=p=>/Festpreis/.test(p||'')?'Festpreis':(p||'').replace(/^([\d.]+) bis .*$/,'ab $1 €').replace(' pro ','/');
const warte=ms=>new Promise(r=>setTimeout(r,ms));
export function zeiger(root,ruhig){
  if(root._zeiger)return root._zeiger;
  const box=document.createElement('div');box.className='punkte';const P={},hand=document.createElement('span');hand.className='hand';hand.setAttribute('aria-hidden','true');hand.innerHTML=svg();
  root.querySelectorAll('.wahl[data-ziel]').forEach((b,i)=>{const k=b.dataset.ziel,el=document.createElement('button'),n=document.createElement('span'),s=document.createElement('small'),ic=document.createElement('i');el.type='button';el.className='punkt';el.dataset.punkt=k;el.style.setProperty('--n',i);el.setAttribute('aria-label',(b.dataset.titel||b.textContent).trim()+' ansehen, '+(b.dataset.preis||''));ic.innerHTML=svg();n.textContent=b.textContent.trim();s.textContent=kurz(b.dataset.preis);n.append(s);el.append(ic,n);box.append(el);P[k]={el,x:0,y:0,w:0,h:0,da:false}});
  box.append(hand);root.insertBefore(box,root.querySelector('.schilder'));
  let W=0,H=0,gemessen=false,lauf=0,frei=false,nr=0,ob=0;const h={x:0,y:0,zx:0,zy:0,an:false,k:null};
  function messen(gruppe){for(const k in P)P[k].el.style.width='';let m=0;for(const k in P){const q=P[k];q.w=q.el.offsetWidth;q.h=q.el.offsetHeight;if(gruppe.includes(k))m=Math.max(m,q.w)}for(const k of gruppe)if(P[k]){P[k].w=Math.ceil(m);P[k].el.style.width=P[k].w+'px'}gemessen=true}
  // lagen: {ziel:[x,y,'l'|'m'|'r'|'o']} in Pixeln, 'o' = Schild haengt ueber dem Punkt und zeigt mit der Spitze darauf. Fehlt ein Ziel, ist es nicht im Bild
  function setz(lagen,w,hh,gruppe,oben){nr++;if(w!=W||hh!=H||!gemessen||nr==20||nr==60||nr==150||nr==400){W=w;H=hh;messen(gruppe||[]);ob=oben?oben():0}const L=[];
    for(const k in P){const q=P[k],l=lagen[k];if(!l){if(q.da){q.da=false;q.el.classList.remove('da')}continue}const u=l[2]=='o';L.push({q,u,ax:l[0],x:Math.max(8,Math.min(W-q.w-8,l[2]=='r'?l[0]-q.w:l[2]=='l'?l[0]:l[0]-q.w/2)),y:Math.max(ob,u?l[1]-10-q.h:l[1]-q.h/2)})}
    // liegen zwei Schilder uebereinander, ruecken beide ein Stueck auseinander
    for(let n=0;n<8;n++){let ruhe=true;for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const a=L[i],b=L[j];if(!a.u||!b.u)continue;const dx=Math.min(a.x+a.q.w,b.x+b.q.w)-Math.max(a.x,b.x)+7,dy=Math.min(a.y+a.q.h,b.y+b.q.h)-Math.max(a.y,b.y)+7;if(dx<=0||dy<=0)continue;ruhe=false;if(dy<=dx){const s=a.y<b.y?-1:1;a.y+=s*dy/2;b.y-=s*dy/2}else{const s=a.x<b.x?-1:1;a.x+=s*dx/2;b.x-=s*dx/2}for(const c of[a,b]){c.x=Math.max(8,Math.min(W-c.q.w-8,c.x));c.y=Math.max(ob,c.y)}}if(ruhe)break}
    for(const {q,u,ax,x,y} of L){if(Math.abs(x-q.x)>.05||Math.abs(y-q.y)>.05||!q.da){q.x=x;q.y=y;q.el.style.transform=`translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`;if(u)q.el.style.setProperty('--s',Math.max(24,Math.min(q.w-24,ax-x)).toFixed(1)+'px')}if(!q.da){q.da=true;q.el.classList.add('da');q.el.classList.toggle('spitz',u)}}
    if(h.k&&P[h.k]){const q=P[h.k];h.zx=q.x+q.w-24;h.zy=q.y+q.h-13}}
  const stell=()=>{hand.style.transform=`translate(${h.x.toFixed(1)}px,${h.y.toFixed(1)}px)`};
  function takt(dt){if(!h.an)return false;const a=h.zx-h.x,b=h.zy-h.y;if(Math.abs(a)+Math.abs(b)<.2)return false;const f=Math.min(1,dt*4.6);h.x+=a*f;h.y+=b*f;stell();return true}
  function zu(k){h.k=k;const q=P[k];h.zx=q.x+q.w-24;h.zy=q.y+q.h-13;if(!h.an){h.an=true;h.x=h.zx+(W<760?70:130);h.y=h.zy+(W<760?90:120);stell();hand.classList.add('da')}}
  function weg(){h.an=false;hand.classList.remove('da','tipp')}
  function an(k){for(const n in P)P[n].el.classList.toggle('an',n==k)}
  async function vormachen(reihe,zeig,wach){if(frei)return;const r=reihe.filter(k=>P[k]&&P[k].da);if(!r.length)return;const mein=++lauf;if(ruhig()){zu(r[0]);h.x=h.zx;h.y=h.zy;stell();return}
    for(let n=0;n<r.length*2;n++){const k=r[n%r.length];zu(k);wach&&wach();await warte(n?1050:1300);if(mein!=lauf)return;hand.classList.remove('tipp');void hand.offsetWidth;hand.classList.add('tipp');P[k].el.classList.add('gedrueckt');await warte(190);P[k].el.classList.remove('gedrueckt');if(mein!=lauf)return;zeig(k);await warte(1750);if(mein!=lauf)return}
    weg();zeig(null)}
  function halt(){frei=true;lauf++;weg()}
  const klick=f=>{for(const k in P)P[k].el.addEventListener('click',()=>f(k))},ueber=f=>{for(const k in P){const e=P[k].el;e.addEventListener('pointerenter',v=>{if(v.pointerType!='touch')f(k)});e.addEventListener('pointerleave',()=>f(null));e.addEventListener('focus',()=>{if(e.matches(':focus-visible'))f(k)});e.addEventListener('blur',()=>f(null))}};
  if(document.fonts&&document.fonts.ready)document.fonts.ready.then(()=>{gemessen=false});
  return root._zeiger={P,setz,takt,zu,weg,an,vormachen,halt,klick,ueber,hand,h,neu(){gemessen=false}}}
// Lage im Standbild (background-size: cover), wenn kein 3D laeuft: K = Kamera mit Bildmassen, p = Punkt in Metern
export function imStandbild(root,K,p){const W=root.clientWidth,H=root.clientHeight,s=getComputedStyle(root).backgroundPosition.split(' ').map(v=>parseFloat(v)/100),[iw,ih]=K.bild,sc=Math.max(W/iw,H/ih),g=K.gier*Math.PI/180,x=p[0]-K.P[0],y=p[1]-K.P[1],z=p[2]-K.P[2],t=x*Math.sin(g)+y*Math.cos(g),tx=(x*Math.cos(g)-y*Math.sin(g))/t,ty=z/t,X=(tx-K.L)/(K.R-K.L)*K.voll[0],Y=(K.T-ty)/(K.T-K.B)*K.voll[1],[l,o,r,u]=K.rand;return[(W-iw*sc)*s[0]+(X-l)/(K.voll[0]-l-r)*iw*sc,(H-ih*sc)*s[1]+(Y-o)/(K.voll[1]-o-u)*ih*sc]}
