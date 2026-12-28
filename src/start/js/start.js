// Startseite „Straße von oben“: Leisten, Menü, Schilder am Startbild, Vergleichsbilder, Film, Wagen. Das 3D-Bild (strasse.js)
// kommt erst dazu, wenn die Seite steht: am Computer bei der ersten Mausbewegung, sonst nach kurzer Ruhe oder beim Antippen.
import {ruhebild,ohne3d,ruhig,ALLE} from './schilder.js';
const ORT=document.currentScript.src.replace(/[^/]*$/,''),wurzel=document.documentElement;
const $=(q,w=document)=>w.querySelector(q),$$=(q,w=document)=>[...w.querySelectorAll(q)],handy=matchMedia('(max-width:760px)');
wurzel.classList.add('js');

// ---- Nummer immer im Blick: am Computer oben, am Handy unten (oben dort nur das Menü, beim Hochwischen)
(()=>{const buehne=$('.buehne'),oben=$('.fest'),unten=$('.unten-leiste'),kontakt=$('#kontakt');let startbild=true,letzt=scrollY,hoch=false;
  const setz=()=>{const da=!startbild&&(!handy.matches||hoch);oben.classList.toggle('da',da);oben.inert=!da};
  new IntersectionObserver(e=>{startbild=e[e.length-1].isIntersecting;setz()},{rootMargin:'-12% 0px 0px 0px'}).observe(buehne);
  new IntersectionObserver(e=>unten.classList.toggle('weg',e[e.length-1].isIntersecting),{rootMargin:'0px 0px -35% 0px'}).observe(kontakt);
  addEventListener('scroll',()=>{const y=scrollY;if(Math.abs(y-letzt)<9)return;hoch=y<letzt;letzt=y;setz()},{passive:true});
})();

// ---- Menü über die ganze Fläche
(()=>{const menu=$('#menu'),knoepfe=$$('[data-menu]');if(!menu)return;let von=null;
  const rest=()=>[...document.body.children].filter(e=>e!==menu&&e.tagName!='SCRIPT');let vorher=[];
  function auf(b){von=b;menu.classList.add('open');wurzel.classList.add('menu-open');knoepfe.forEach(k=>k.setAttribute('aria-expanded','true'));vorher=rest().map(e=>[e,e.inert]);vorher.forEach(([e])=>e.inert=true);menu.scrollTop=0;$('.menu-zu',menu).focus({preventScroll:true})}
  function zu(){if(!menu.classList.contains('open'))return;menu.classList.remove('open');wurzel.classList.remove('menu-open');knoepfe.forEach(k=>k.setAttribute('aria-expanded','false'));vorher.forEach(([e,i])=>e.inert=i);if(von&&von.offsetParent)von.focus({preventScroll:true})}
  knoepfe.forEach(b=>b.addEventListener('click',()=>auf(b)));$('.menu-zu',menu).addEventListener('click',zu);
  menu.addEventListener('click',e=>{if(e.target.closest('a'))zu()});addEventListener('keydown',e=>{if(e.key=='Escape')zu()});
})();

// ---- Vorher und nachher, Film
$$('.wisch input').forEach(i=>i.addEventListener('input',()=>i.parentNode.style.setProperty('--p',i.value+'%')));
(()=>{const film=$('.film');if(!film)return;const v=$('video',film);$('.abspielen',film).addEventListener('click',()=>{film.classList.add('spielt');v.controls=true;v.play().catch(()=>{})})})();

// ---- Abschnitte kommen sanft herein (nur mit Skript versteckt, Text steht immer im HTML)
(()=>{const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('an');io.unobserve(e.target)}}),{threshold:.12});
  $$('main h2,.zeile>p,.plaetze li,.zahlen li,.leist article,.paare figure,.mulde li,.st-haupt blockquote,.note,.rat li').forEach(e=>{if(e.getBoundingClientRect().top>innerHeight){e.classList.add('rein');io.observe(e)}});
  $$('.plaetze li,.leist article,.paare figure,.rat li').forEach(e=>e.style.setProperty('--d',([...e.parentNode.children].indexOf(e)%3)*.08+'s'))})();

// ---- Der Wagen fährt mit
(()=>{const li=$$('.ablauf li'),wagen=$('.wagen'),str=$('.strasse');let n=-1,hand=false;
  function halt(i){if(i===n)return;n=i;li.forEach((l,k)=>l.classList.toggle('an',k<=i));wagen.style.setProperty('--f',i);if(handy.matches)wagen.style.setProperty('--s',((li[i].offsetTop-li[0].offsetTop)/Math.max(1,i))+'px')}
  function roll(){if(hand)return;if(handy.matches){const m=innerHeight*.6;let g=0;li.forEach((l,i)=>{if(l.getBoundingClientRect().top<m)g=i});halt(g);return}const b=str.getBoundingClientRect();if(b.top>innerHeight||b.bottom<0)return n<0&&halt(0);halt(Math.max(0,Math.min(4,Math.floor((innerHeight*.86-b.top)/(innerHeight*.66)*5))))}
  addEventListener('scroll',roll,{passive:true});roll();
  li.forEach((l,i)=>l.addEventListener('pointerenter',e=>{if(e.pointerType!='touch'){hand=true;halt(i)}}));
})();

// ---- Sechs Grundstücke unter „Preise“: am Handy leeren sie sich von selbst
if(matchMedia('(hover:none)').matches){const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)setTimeout(()=>e.target.classList.add('leer'),900)}),{threshold:.9});$$('.plaetze a').forEach(a=>io.observe(a))}

// ---- Startbild: Schilder sofort, Hand macht es vor, 3D kommt dazu
(()=>{const b=$('.buehne'),z=ruhebild(b),basis=ORT+'strasse/';let dd=null,laedt=false,sicht=true,reif=false,t0=0,frei=false;
  const lauf=t=>{if(b.dataset.lebt||frei)return;z.takt(Math.min(.05,(t-t0)/1000));t0=t;requestAnimationFrame(lauf)};
  requestAnimationFrame(t=>{t0=t;lauf(t)});
  setTimeout(()=>z.vormachen(['garage','gartenhaus','haus','scheune','garten','pflaster'],k=>{if(dd&&dd.heb)dd.heb(k);else z.an(k)}),900);
  function fertig(x){dd=x;const w=b.dataset.wunsch;b.dataset.wunsch='';b.dataset.laedt='';if(w)x.oeffne(w,true)}
  function kann(){if((navigator.connection||{}).saveData)return false;try{const g=document.createElement('canvas').getContext('webgl2');if(!g)return false;const e=g.getExtension('WEBGL_lose_context');e&&e.loseContext();return true}catch(e){return false}}
  function start(){if(laedt)return;laedt=true;if(!kann()){fertig(ohne3d(b));return}
    const s=document.createElement('script'),flach=e=>{console.error(e);fertig(ohne3d(b))};s.src=ORT+'strasse.js';s.onerror=()=>flach('strasse.js nicht geladen');
    s.onload=()=>window.TA_STRASSE(b,Object.assign({basis,zg:z,tour:false},window.TA_STRASSE_OPT)).then(x=>{fertig(x);window.TA=x},flach);document.head.append(s)}
  const los=()=>{reif=true;if(sicht)start()};
  new IntersectionObserver(e=>{sicht=e[0].isIntersecting;if(sicht&&reif)start()},{threshold:.35}).observe(b);
  // Tippt jemand, bevor alles da ist: merken, gleich laden und danach hinfliegen
  b.addEventListener('click',e=>{const q=e.target.closest('.punkt,.zeig');if(!q||dd)return;const k=q.dataset.punkt||q.dataset.oeffne;frei=true;z.halt();b.dataset.wunsch=b.dataset.laedt=k;start();if(!b.classList.contains('ohne3d'))['voll.webp','leer.webp','t.webp','m.webp','d.json'].forEach(n=>fetch(basis+k+'_'+n).catch(()=>{}))});
  if(matchMedia('(hover:hover)').matches)addEventListener('pointermove',los,{once:true,passive:true});
  addEventListener('keydown',los,{once:true});
  const ruhe=()=>setTimeout(()=>(window.requestIdleCallback||setTimeout)(los,{timeout:1500}),3000);if(document.readyState=='complete')ruhe();else addEventListener('load',ruhe);
  // Ein Klick auf ein Grundstück weiter unten springt nach oben und fliegt hin
  $$('[data-ziel2]').forEach(a=>a.addEventListener('click',e=>{if(e.metaKey||e.ctrlKey||e.shiftKey||!ALLE.includes(a.dataset.ziel2))return;e.preventDefault();b.scrollIntoView({behavior:ruhig()?'auto':'smooth'});b.dataset.wunsch=a.dataset.ziel2;start();if(dd)setTimeout(()=>{b.dataset.wunsch='';dd.oeffne(a.dataset.ziel2,true)},700)}));
})();
