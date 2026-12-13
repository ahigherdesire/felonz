/* Felonz shared site script */
(()=>{
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const calm=matchMedia('(prefers-reduced-motion: reduce)').matches;
const fine=matchMedia('(hover:hover) and (pointer:fine)').matches;
const root=document.documentElement,body=document.body,R=body.dataset.root||'./';
const API='https://api.felonz.com/public/v1',STATUS='https://api.felonz.com/status.json';
const DISCORD='https://discord.gg/felonz',TEBEX_STORE='https://felonz.tebex.store',TEBEX_TOKEN='15e06-17ab7d3412a367b75953e2696352fcd3868238cf';

/* tiny DOM builder: el('a',{href,text,class},...children) */
const el=(t,a={},...c)=>{const e=document.createElement(t);for(const[k,v]of Object.entries(a)){if(v==null)continue;if(k==='text')e.textContent=v;else e.setAttribute(k,v)}for(const x of c)if(x!=null&&x!==false)e.append(typeof x==='string'?document.createTextNode(x):x);return e};
const date=s=>{const d=new Date(s);return isNaN(d)?'-':d.toLocaleDateString(undefined,{day:'numeric',month:'short',year:'numeric'})};
const dt=s=>{const d=new Date(s);return isNaN(d)?'-':d.toLocaleString(undefined,{dateStyle:'medium',timeStyle:'short'})};
const dur=ms=>{const s=Math.max(0,Math.floor(ms/1e3)),d=Math.floor(s/86400),h=Math.floor(s%86400/3600),m=Math.floor(s%3600/60),x=s%60;return d?`${d}d ${String(h).padStart(2,'0')}h ${String(m).padStart(2,'0')}m`:`${String(h).padStart(2,'0')}:${String(m).padStart(2,'0')}:${String(x).padStart(2,'0')}`};
const okName=n=>/^[A-Za-z0-9_]{1,16}$/.test(n);
const playerUrl=n=>`${R}player/?name=${encodeURIComponent(n)}`;
const gangUrl=n=>`${R}gang/?name=${encodeURIComponent(n)}`;

/* API with a 24h local copy for when the game server is down */
const KEY='felonz.api.v1:';
const cacheGet=p=>{try{const v=JSON.parse(localStorage.getItem(KEY+p));return v&&typeof v.at==='number'?v:null}catch{return null}};
const cacheSet=(p,d)=>{try{localStorage.setItem(KEY+p,JSON.stringify({at:Date.now(),data:d}))}catch{}};
async function api(path,{fresh=false,timeout=8000,cache=true}={}){
 const c=new AbortController(),t=setTimeout(()=>c.abort(),timeout);
 try{
  const r=await fetch(API+path,{headers:{Accept:'application/json'},credentials:'omit',signal:c.signal});
  if(!r.ok){let m=`HTTP ${r.status}`;try{m=(await r.json())?.error?.message||m}catch{}const e=new Error(m);e.status=r.status;throw e}
  const d=await r.json();if(cache)cacheSet(path,d);return d;
 }catch(e){
  if(!fresh&&cache&&!(e.status>=400&&e.status<500)){const v=cacheGet(path);if(v&&Date.now()-v.at<864e5){stale(v.at);return v.data}}
  throw e;
 }finally{clearTimeout(t)}
}
const stale=at=>{const n=$('#stale');if(n){n.textContent=`The server isn't answering right now. Showing data from ${dt(at)}.`;n.hidden=false}};
const fail=(box,e)=>{box.replaceChildren(el('p',{class:'notice err',text:e?.status===404?'Not found.':'The Felonz server could not be reached. Try again in a minute, or check Discord for updates.'}))};
const loading=box=>box.replaceChildren(el('p',{class:'loading',text:'Loading'}));

/* toast + copy IP */
const toast=t=>{const e=$('#toast');if(!e)return;e.textContent=t;e.classList.add('show');clearTimeout(toast.k);toast.k=setTimeout(()=>e.classList.remove('show'),2000)};
document.addEventListener('click',async e=>{const b=e.target.closest('[data-copy]');if(!b)return;
 try{await navigator.clipboard.writeText('play.felonz.com');toast('IP copied. See you inside.')}catch{toast('play.felonz.com')}});

/* split headings into letters */
$$('.split').forEach(h=>{let i=0;const txt=h.textContent.trim();h.setAttribute('aria-label',txt);
 h.innerHTML=txt.split(/\s+/).map(w=>`<span class="wd" aria-hidden="true">${[...w].map(c=>`<span class="ch" style="--i:${i++}">${c.replace(/[&<>]/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[m]))}</span>`).join('')}</span>`).join(' ')});
$$('.stag').forEach(s=>[...s.children].forEach((c,i)=>c.style.setProperty('--i',i)));

/* reveal on view */
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);e.target.dispatchEvent(new Event('reveal'))}}),{threshold:.15,rootMargin:'0px 0px -5% 0px'});
const watch=(scope=document)=>scope.querySelectorAll('.split:not(.in):not([data-manual]),.fade:not(.in):not([data-manual]),.stag:not(.in),.lvb:not(.in),.tiers:not(.in),[data-count]:not(.in)').forEach(n=>io.observe(n));

/* header, menu, page curtain */
const hdr=$('header.top');
addEventListener('scroll',()=>hdr&&hdr.classList.toggle('solid',scrollY>40),{passive:true});
const burger=$('.burger');
if(burger){burger.addEventListener('click',()=>{const o=body.classList.toggle('menu-open');burger.setAttribute('aria-expanded',o);$('#menu').inert=!o});$('#menu').inert=true;
 addEventListener('keydown',e=>{if(e.key==='Escape'&&body.classList.contains('menu-open'))burger.click()})}
$$('#menu a').forEach((a,i)=>a.style.setProperty('--i',i));
const cur=$('#curtain');
const show=()=>{body.classList.add('shown');cur&&cur.classList.remove('in')};
addEventListener('pageshow',e=>{if(e.persisted)show()});
document.addEventListener('click',e=>{
 const a=e.target.closest('a');if(!a||calm||!cur)return;
 if(e.defaultPrevented||e.button||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey||a.target||a.hasAttribute('download'))return;
 const u=new URL(a.href,location.href);if(u.origin!==location.origin||(u.pathname===location.pathname&&u.hash))return;
 e.preventDefault();body.classList.remove('menu-open');cur.classList.add('in');setTimeout(()=>location.href=u.href,520);
});

/* custom cursor + magnetic buttons */
if(fine&&!calm){const cu=$('#cur');if(cu){cu.classList.add('ok');let mx=-100,my=-100,cx=-100,cy=-100;
 addEventListener('mousemove',e=>{mx=e.clientX;my=e.clientY;cu.classList.add('on')});
 document.addEventListener('mouseleave',()=>cu.classList.remove('on'));
 const loop=()=>{cx+=(mx-cx)*.2;cy+=(my-cy)*.2;cu.style.transform=`translate(${cx}px,${cy}px)`;requestAnimationFrame(loop)};loop();
 document.addEventListener('mouseover',e=>cu.classList.toggle('big',!!e.target.closest('a,button,summary,.tier,.rank,.rule,input,select')));}
 document.addEventListener('mousemove',e=>{const m=e.target.closest('[data-mag]');$$('[data-mag]').forEach(x=>{if(x!==m)x.style.transform=''});if(!m)return;const b=m.getBoundingClientRect();m.style.transform=`translate(${(e.clientX-b.left-b.width/2)*.25}px,${(e.clientY-b.top-b.height/2)*.35}px)`});
}

/* video + snow */
const v=$('#vid');if(v){if(calm){v.removeAttribute('autoplay');v.pause()}else v.play?.().catch(()=>{})}
const cv=$('#snow');
if(cv&&!calm){const g=cv.getContext('2d');let fl=[],raf=0;
 const size=()=>{const d=Math.min(devicePixelRatio||1,2);cv.width=innerWidth*d;cv.height=innerHeight*d;g.setTransform(d,0,0,d,0,0);fl=Array.from({length:Math.round(innerWidth/10)},()=>({x:Math.random()*innerWidth,y:Math.random()*innerHeight,r:Math.random()*2+.6,s:Math.random()*.7+.3,w:Math.random()*6.3}))};
 const draw=()=>{g.clearRect(0,0,innerWidth,innerHeight);g.fillStyle='rgba(255,244,230,.7)';for(const f of fl){f.y+=f.s;f.w+=.01;f.x+=Math.sin(f.w)*.4;if(f.y>innerHeight){f.y=-4;f.x=Math.random()*innerWidth}g.fillRect(f.x,f.y,f.r,f.r)}raf=requestAnimationFrame(draw)};
 const ros=new ResizeObserver(size);ros.observe(cv);size();draw();
 document.addEventListener('visibilitychange',()=>{cancelAnimationFrame(raf);if(!document.hidden)raf=requestAnimationFrame(draw)});
}

/* count up */
document.addEventListener('reveal',()=>{},true);
const countUp=b=>{const n=+b.dataset.count,s=b.dataset.suffix||'';if(calm||!n){b.textContent=n.toLocaleString('en')+s;return}
 const t0=performance.now();const f=t=>{const p=Math.min((t-t0)/1600,1);b.textContent=Math.round(n*(1-(1-p)**4)).toLocaleString('en')+s;if(p<1)requestAnimationFrame(f)};requestAnimationFrame(f)};
$$('[data-count]').forEach(b=>b.addEventListener('reveal',()=>countUp(b)));

/* boot: home page plays its own intro, other pages lift the curtain */
const start=()=>{show();setTimeout(()=>{$$('.ph .split,.ph .fade').forEach(n=>n.classList.add('in'));watch()},calm?0:250)};
window.F={$,$$,el,api,fail,loading,date,dt,dur,okName,playerUrl,gangUrl,toast,watch,calm,R,STATUS,DISCORD,TEBEX_STORE,TEBEX_TOKEN,start,show};
if(!body.classList.contains('home'))requestAnimationFrame(start);
})();
