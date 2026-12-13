#!/usr/bin/env python3
"""Builds the Felonz static site into ../site (GitHub Pages ready). Run: python3 build.py"""
import os, shutil, json

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'site')
BASE = os.environ.get('SITE_BASE', '/')  # '/' for a custom domain, '/repo/' for a GitHub project page

NAV = [('store', 'Store'), ('leaderboards', 'Leaderboards'), ('gangs', 'Gangs'), ('season', 'Season'),
       ('skills', 'Skills'), ('vote', 'Vote'), ('rules', 'Rules'), ('faq', 'FAQ')]
MORE = [('download', 'Download'), ('hall-of-fame', 'Hall of Fame'), ('crates', 'Crate odds'), ('staff', 'Staff'),
        ('punishments', 'Punishments'), ('appeal', 'Appeal'), ('status', 'Status')]
LEGAL = [('privacy', 'Privacy'), ('terms', 'Terms'), ('refunds', 'Refunds'), ('legal', 'Legal')]

HEAD = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="claude:search" content="{search}">
<meta name="description" content="{desc}">
<meta name="theme-color" content="#070508">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://felonz.com/og-default.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{R}media/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{R}media/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Barlow:wght@400;500;600;700&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{R}assets/site.css">
<script>document.documentElement.classList.add('js')</script>
</head>
<body class="{bodyclass}" data-root="{R}">
<div class="bg" aria-hidden="true"><video id="vid" muted loop playsinline autoplay preload="auto" poster="{R}media/background.jpg"><source src="{R}media/background.webm" type="video/webm"><source src="{R}media/background.mp4" type="video/mp4"></video></div>
<div class="shade" aria-hidden="true"></div><div class="dim" aria-hidden="true"></div>
<canvas id="snow" aria-hidden="true"></canvas><div class="grain" aria-hidden="true"></div>
<div id="curtain" aria-hidden="true"></div>
{intro}
<header class="top">
 <a class="logo" href="{R}">Felonz</a>
 <nav aria-label="Main">{nav}<a class="btn sm ghost" href="{R}discord/" data-mag><span>Discord</span></a></nav>
 <button class="burger" type="button" aria-label="Menu" aria-expanded="false" aria-controls="menu"><i></i><i></i></button>
</header>
<div id="menu">{menu}<div class="sm">{menusm}</div></div>
<main>
'''

FOOT = '''</main>
<footer class="foot">
 <div class="fw">
  <div><button class="ip" data-copy type="button">play.felonz.com</button><p style="margin-top:10px">Prison · 1.9+ PvP · Seasons. Java Edition 1.8 to 26.x.</p></div>
  <div><h4>Play</h4><nav><a href="{R}download/">Download</a><a href="{R}store/">Store</a><a href="{R}vote/">Vote</a><a href="{R}crates/">Crate odds</a><a href="{R}discord/">Discord</a></nav></div>
  <div><h4>Server</h4><nav><a href="{R}leaderboards/">Leaderboards</a><a href="{R}gangs/">Gangs</a><a href="{R}season/">Season</a><a href="{R}skills/">Skills</a><a href="{R}hall-of-fame/">Hall of Fame</a><a href="{R}status/">Status</a></nav></div>
  <div><h4>Help</h4><nav><a href="{R}rules/">Rules</a><a href="{R}faq/">FAQ</a><a href="{R}staff/">Staff</a><a href="{R}punishments/">Punishments</a><a href="{R}appeal/">Appeal</a></nav></div>
  <div class="leg"><span>© 2026 Felonz. Not affiliated with Mojang or Microsoft.</span><span><a href="{R}privacy/">Privacy</a> · <a href="{R}terms/">Terms</a> · <a href="{R}refunds/">Refunds</a> · <a href="{R}legal/">Legal</a></span></div>
 </div>
</footer>
<div class="cur" id="cur" aria-hidden="true"></div>
<div class="toast" id="toast" role="status"></div>
<script src="{R}assets/site.js"></script>
{script}
</body>
</html>
'''


def ph(kicker, title, lead=''):
    lead_html = f'<p class="lead fade" data-manual style="--d0:350ms">{lead}</p>' if lead else ''
    return f'''<section class="ph w"><span class="lab fade" data-manual>{kicker}</span><h1 class="split" data-manual>{title}</h1>{lead_html}<p id="stale" class="notice" hidden style="margin-top:20px"></p></section>'''


PAGES = {}


def page(slug, title, desc, body, script='', bodyclass='inner'):
    PAGES[slug] = dict(title=title, desc=desc, body=body, script=script, bodyclass=bodyclass)


# ------------------------------------------------------------------ HOME
page('', 'Felonz prison server', 'Felonz: Minecraft prison server with 1.9+ PvP and seasons. play.felonz.com', '''
<section class="hero w">
 <h1 class="word split" id="word" data-manual style="--d0:950ms">Felonz</h1>
 <div class="row">
  <p class="sub fade" data-manual style="--d0:1500ms">Prison<b>/</b>1.9+ PvP<b>/</b>Seasons</p>
  <div class="acts fade" data-manual style="--d0:1650ms">
   <button class="btn" data-copy data-mag type="button"><span class="ip">play.felonz.com</span></button>
   <a class="btn ghost" href="{R}download/" data-mag><span>Get the client</span></a>
  </div>
 </div>
 <div class="hud fade" data-manual style="--d0:1800ms" aria-live="polite">
  <span><i class="led" id="led"></i><b id="sstat">Connecting</b></span>
  <span id="splayers">Players —</span>
  <span id="sseason">Season 1</span>
  <span id="sevent">KOTH + Envoy daily</span>
 </div>
 <div class="scrollcue" aria-hidden="true"></div>
</section>
<section class="hs" id="hs" aria-label="Gameplay">
 <div class="pin">
  <div class="track" id="track">
   <div class="pan"><h2>Mine</h2><div class="meta"><span class="lab">A → Z</span><p>26 mines. Rank up, prestige, repeat. Build your pickaxe with your own enchants.</p></div></div>
   <div class="pan red"><h2>Fight</h2><div class="meta"><span class="lab">/warp pvp</span><p>Real 1.9+ PvP. Our own knockback, bow boosting, KOTH and Envoy every afternoon and evening.</p></div></div>
   <div class="pan"><h2>Gang</h2><div class="meta"><span class="lab">Prestige 1+</span><p>Start a crew, level it up and take the top of the gang leaderboard.</p><a href="{R}gangs/">Gang board →</a></div></div>
   <div class="pan red"><h2>Reset</h2><div class="meta"><span class="lab">~6 months</span><p>Every season the prison wipes and everyone starts equal. Ranks and cosmetics stay.</p><a href="{R}season/">What stays →</a></div></div>
  </div>
  <div class="prog"><i id="prog"></i></div>
 </div>
</section>
<section class="dark sec w">
 <span class="lab fade">/warp mobs · PvP off</span>
 <h2 class="big split" style="margin-top:18px">Mob arena</h2>
 <p class="lead fade">Every spawn is announced by a lightning strike. Kills pay tokens and skill XP, split by damage. <a class="u" href="{R}skills/">Skills and levelling</a></p>
 <div class="tiers" id="tiers"></div>
 <div class="nums">
  <div class="num fade"><b data-count="26">26</b><span>Mines from A to Z</span></div>
  <div class="num fade" style="--d0:100ms"><b data-count="1000">1,000</b><span>Levels per combat skill</span></div>
  <div class="num fade" style="--d0:200ms"><b data-count="0">0</b><span>Crate keys sold in the store</span></div>
  <div class="num fade" style="--d0:300ms"><b data-count="100" data-suffix="+">100+</b><span>Chat tags to unlock</span></div>
 </div>
</section>
<section class="final">
 <span class="lab fade">Server address</span>
 <h2 class="split" style="margin-top:20px">play.felonz.com</h2>
 <div class="acts fade">
  <button class="btn" data-copy data-mag type="button"><span>Copy IP</span></button>
  <a class="btn ghost" href="{R}discord/" data-mag><span>Join Discord</span></a>
 </div>
 <p class="fade">Java 1.8 – 26.x · Multiplayer → Add Server</p>
</section>
''', r'''<script>
{
const {$,$$,api,calm,start,watch}=F,root=document.documentElement;
const T=[['T1','Rioter','5,000','250 tokens','Common zombie rioter with a stone sword.'],['T2','Tower Sniper','12,000','250 tokens','Skeleton archer. Keep moving.'],['T3','Yard Brute','30,000','500 tokens','Tough husk with an iron axe. Resists knockback.'],['T4','Enforcer','80,000','1,000 tokens','Wither skeleton in diamond armor. Can drop a Vote Key.'],['T5','Riot King','200,000','Boss rewards','1,024 health, heavy armor, at most once a day.']];
$('#tiers').innerHTML=T.map((t,i)=>`<div class="tier${i===4?' boss':''}" style="--i:${i}"><span class="t">${t[0]}</span><div><h3>${t[1]}</h3><p>${t[4]}</p></div><div class="xp"><b>${t[2]}</b><small>Skill XP · ${t[3]}</small></div></div>`).join('');
const go=()=>{start();$('#word').classList.add('in');$$('.hero .fade').forEach(e=>e.classList.add('in'))};
const intro=$('#intro');let seen=false;try{seen=sessionStorage.getItem('fz-intro')==='1';sessionStorage.setItem('fz-intro','1')}catch{}
if(calm||seen||!intro){intro&&intro.remove();go()}else{
 let n=0;const c=$('#cnt');const ci=setInterval(()=>{n=Math.min(n+7,100);c.textContent=String(n).padStart(3,'0');if(n>=100)clearInterval(ci)},14);
 F.show();let done=false;const fin=()=>{if(done)return;done=true;intro.classList.add('go');go();setTimeout(()=>intro.remove(),1100)};
 setTimeout(fin,1350);intro.addEventListener('click',fin);addEventListener('keydown',fin,{once:true});
}
const word=$('#word'),hs=$('#hs'),track=$('#track'),pans=$$('.pan'),prog=$('#prog');let tk=false;
const scene=()=>{tk=false;const vh=innerHeight,y=scrollY,p=Math.min(y/vh,1);
 if(!calm){word.style.transform=`translateY(${-p*18}vh) scale(${1+p*.35})`;word.style.opacity=Math.max(1-p*1.3,0);root.style.setProperty('--z',1.05+p*.12)}
 root.style.setProperty('--dim',Math.min(p*.55,.55));
 const r=hs.getBoundingClientRect(),len=Math.max(hs.offsetHeight-vh,1),hp=Math.min(Math.max(-r.top/len,0),1);
 if(!calm){track.style.transform=`translateX(${-hp*Math.max(track.scrollWidth-innerWidth*.92,0)}px)`;prog.style.setProperty('--hp',hp)}
 const mid=innerWidth*.5;pans.forEach(pn=>{const b=pn.getBoundingClientRect();pn.classList.toggle('on',calm||(b.left<mid&&b.right>mid*.6))});};
addEventListener('scroll',()=>{if(!tk){tk=true;requestAnimationFrame(scene)}},{passive:true});
const ro=new ResizeObserver(()=>scene());ro.observe(root);scene();
const st=async()=>{try{const d=await api('/server',{fresh:true});const m=d.status==='maintenance'||d.maintenance?.active===true;
 $('#led').className='led '+(m?'warn':'on');$('#sstat').textContent=m?'Maintenance':'Online';
 $('#splayers').textContent=`Players ${Number(d.online)||0} / ${Number(d.maxPlayers)||0}`;
 if(d.event)$('#sevent').textContent=`${d.event.label}: ${d.event.text}`;
 const s=d.season;if(d.nextSeason&&Date.parse(d.nextSeason.startsAt)>Date.now()){const n=Math.ceil((Date.parse(d.nextSeason.startsAt)-Date.now())/864e5);$('#sseason').textContent=`${d.nextSeason.name} in ${n}d`}
 else if(s&&s.id===0)$('#sseason').textContent='Season 1 · date on Discord';else if(s)$('#sseason').textContent=`${s.name} · Day ${s.day??1}`;
}catch{$('#led').className='led';$('#sstat').textContent='Status offline'}};
st();setInterval(st,30000);
}
</script>''', bodyclass='home')

# ------------------------------------------------------------------ DOWNLOAD
page('download', 'Felonz Client', 'The free Felonz Client for Windows, macOS and Linux. One click joins play.felonz.com.',
ph('Windows · macOS · Linux', 'Felonz Client', 'One click installs the Felonz Client with our HUD, capes and performance mods, and joins play.felonz.com. Free.') + '''
<section class="body w">
 <div class="g2">
  <div class="panel fade"><span class="lab">Status</span><h2 class="h2" style="margin:14px 0 14px">January</h2><p>The Felonz Client is releasing in January. There is no public download yet.</p><p>You can already play with any Minecraft: Java Edition client: vanilla, Lunar, Badlion and Feather all work.</p><div class="acts" style="margin-top:22px"><button class="btn" data-copy data-mag type="button"><span class="ip">play.felonz.com</span></button></div></div>
  <div class="panel fade" style="--d0:120ms"><span class="lab">Beta</span><h2 class="h2" style="margin:14px 0 14px">Test it early</h2><p>Contact the owner on our Discord. Beta testers get the launcher before the release.</p><div class="acts" style="margin-top:22px"><a class="btn ghost" href="{R}discord/" data-mag><span>Contact us on Discord</span></a></div></div>
 </div>
 <div>
  <div class="sh"><h2 class="h2 split">A first look</h2><p class="fade">Three things it does the moment you open it.</p></div>
  <div class="g3 stag">
   <div class="panel"><h3>One click</h3><p>Sign in with Microsoft, click Play. It joins play.felonz.com for you.</p></div>
   <div class="panel"><h3>Title screen</h3><p>Play Felonz right from the title screen.</p></div>
   <div class="panel"><h3>Right Shift</h3><p>Opens the Felonz Client menu in game.</p></div>
  </div>
 </div>
</section>''')

# ------------------------------------------------------------------ STORE
page('store', 'Felonz store', 'Ranks, keys and more for Felonz. Ranks persist across all seasons. Payments by Tebex.',
ph('Support the server', 'Store', 'Ranks persist across all seasons. Buying is a head start: everything you can buy can also be earned by playing, just slower.') + '''
<section class="body w">
 <div class="g4 stag">
  <div class="panel"><h3>No keys sold</h3><p>Crate keys are not sold. Store keys open the same crates as earned keys, with the same rewards and odds.</p></div>
  <div class="panel"><h3>7-day lock</h3><p>Store keys can not be opened in the first 7 days of a season.</p></div>
  <div class="panel"><h3>Public odds</h3><p>Crate odds are shown in game and on the <a class="u" href="{R}crates/">crate odds</a> page.</p></div>
  <div class="panel"><h3>YouTube rank</h3><p>Never sold. Free for creators with 50+ subscribers who upload a Felonz video every month. <a class="u" href="{R}faq/#youtube">How</a></p></div>
 </div>
 <div>
  <div class="sh"><h2 class="h2 split">Ranks</h2><p class="fade">Each rank includes everything below it. Upgrading? At checkout Tebex deducts the highest rank you already bought in the store (ranks from crates give no credit).</p></div>
  <div class="g3 stag" id="ranks"></div>
 </div>
 <div>
  <div class="sh"><h2 class="h2 split">Catalogue</h2><p class="fade">Live from our Tebex store. Checkout opens on Tebex, our Merchant of Record.</p></div>
  <div id="cat"><p class="loading">Loading the store</p></div>
 </div>
 <div class="g2">
  <div class="panel fade"><h3>Felonz gift card</h3><p>Hold it in game and right-click to see the code, then redeem it with <code>/redeem &lt;code&gt;</code>. The value goes to your Felonz store balance. Check it with <code>/store balance</code>.</p></div>
  <div class="panel fade" style="--d0:100ms"><h3>Your purchases</h3><p>Type <code>/store history</code> in game to see purchases and delivery status. Tebex e-mails a receipt for every payment. Want to buy quietly? <code>/store anonymous</code>: no announcement, no fireworks.</p></div>
 </div>
 <div>
  <div class="sh"><h2 class="h2 split">Across seasons</h2><p class="fade">One season only: the Battle Pass Premium track.</p></div>
  <div class="g2"><div class="fade"><span class="lab">Stays forever</span><ul class="rows big keep" style="margin-top:14px"><li>All ranks</li><li>Chat colours, tags, name colours</li><li>Gradient Color Coins and gradients</li><li>Season tags and Hall of Fame</li></ul></div>
  <div class="fade" style="--d0:100ms"><span class="lab">Resets every season</span><ul class="rows big gone" style="margin-top:14px"><li>Money and tokens</li><li>Mine ranks and prestige</li><li>Inventory, backpacks, vaults</li><li>Pickaxes, enchants, Supreme gear</li><li>Gangs and plots</li><li>Unspent crate keys</li></ul></div></div>
 </div>
 <p class="mut fade">Payments are processed by Tebex (Merchant of Record). Purchases are delivered in game as soon as you are online. Prefer the classic store? <a class="u" href="https://felonz.tebex.store">felonz.tebex.store</a></p>
</section>''', r'''<script>
{
const {$,el,TEBEX_STORE,TEBEX_TOKEN,watch}=F;
const o=['/nick','/hat','/kit outlaw','3 homes','3 plots'],s=['/nick','/hat','/rename','/craft','/kit renegade','4 homes','4 plots'],
c=['/nick','/hat','/rename','/craft','/glow','/fly (plot world)','/ptime','/pweather','/feed','/kit reaper','5 homes','5 plots'],
strip=a=>a.filter(e=>!/^\/kit|(homes|plots)$/.test(e)),
l=[...strip(c),'/fix (no cooldown)','/condense','/back','/kit revenant','6 homes','6 plots'],
u=[...strip(l),'/fix all (no cooldown)','/speed (plot world)','coloured /nick','/kit immortal','8 homes','8 plots'],
d=[...strip(u),'/fly at spawn','/firework','gradient /nick','/kit ascendant','10 homes','10 plots'],m=x=>`Permanent sell multi +${x}x`;
const R=[['Outlaw',o],['Renegade',[...s,m('0.1')]],['Reaper',[...c,m('0.2')]],['Revenant',[...l,m('0.3')]],['Immortal',[...u,m('0.4')]],['Ascendant',[...d,m('0.5')]]];
let prev=[];
$('#ranks').replaceChildren(...R.map(([n,p],i)=>{const card=el('article',{class:'rank'+(i===5?' top':''),style:`--i:${i}`},el('span',{class:'pr',id:'rp-'+n.toLowerCase(),text:'Rank '+(i+1)}),el('h3',{text:n}),el('ul',{},...p.map(x=>el('li',{class:prev.includes(x)?'':'new',text:x}))));prev=p;return card}));
const money=(v,c)=>{try{return new Intl.NumberFormat(undefined,{style:'currency',currency:c||'EUR'}).format(v)}catch{return `${v} ${c||''}`}};
const plain=h=>(new DOMParser().parseFromString(h||'','text/html').body.textContent||'').trim();
(async()=>{const box=$('#cat');try{
 const r=await fetch(`https://headless.tebex.io/api/accounts/${TEBEX_TOKEN}/categories?includePackages=1`,{credentials:'omit'});if(!r.ok)throw 0;
 const cats=(await r.json()).data||[];
 const secs=cats.map(cat=>{const pk=(cat.packages||[]);if(!pk.length)return null;
  pk.forEach(p=>{const rp=document.getElementById('rp-'+String(p.name).toLowerCase());if(rp)rp.textContent=money(p.total_price,p.currency)});
  return el('div',{style:'margin-top:36px'},el('h3',{class:'h3',text:cat.name}),cat.description?el('p',{class:'mut',style:'margin-top:8px',text:plain(cat.description).slice(0,240)}):null,
   el('div',{class:'g3',style:'margin-top:18px'},...pk.map(p=>el('div',{class:'pkg'},el('h3',{text:p.name}),el('span',{class:'p',text:money(p.total_price,p.currency)}),
    el('a',{class:'btn sm',href:`${TEBEX_STORE}/package/${encodeURIComponent(p.id)}`,'data-mag':''},el('span',{text:'Buy on Tebex'}))))))}).filter(Boolean);
 box.replaceChildren(...(secs.length?secs:[el('p',{class:'mut',text:'Nothing is on sale right now.'})]));
}catch{box.replaceChildren(el('p',{class:'notice'},'The live catalogue could not load here. Everything is available on ',el('a',{class:'u',href:TEBEX_STORE,text:'felonz.tebex.store'}),'.'))}})();
}
</script>''')

# ------------------------------------------------------------------ LEADERBOARDS
page('leaderboards', 'Felonz leaderboards', 'Live Felonz leaderboards for this season, and player search.',
ph('This season', 'Leaderboards', 'Staff accounts are not ranked.') + '''
<section class="body w">
 <div><div class="tabs" id="tabs" role="tablist" aria-label="Leaderboards"></div><div id="board" role="tabpanel"><p class="loading">Loading</p></div></div>
 <div class="panel fade"><h3>Find a player</h3>
  <form class="f" id="search" style="margin-top:14px"><label for="q">Player name<input id="q" name="q" maxlength="16" autocomplete="off" spellcheck="false" placeholder="Steve"></label><button class="btn" type="submit"><span>Search</span></button></form>
  <ul class="rows" id="results" style="margin-top:20px;border:0"></ul>
 </div>
</section>''', r'''<script>
{
const {$,el,api,fail,loading,date,playerUrl,gangUrl,okName}=F;
const tabs=$('#tabs'),board=$('#board');let boards=[],seq=0;
const show=async b=>{for(const t of tabs.children)t.setAttribute('aria-selected',String(t.dataset.id===b.id));loading(board);const my=++seq;
 try{const d=await api(`/leaderboards/${encodeURIComponent(b.id)}?limit=25`);if(my!==seq)return;
  const rows=d.entries.filter(e=>e.gang||e.rawValue===undefined||Number(e.rawValue)>0).map(e=>el('tr',{},el('td',{class:'pos','data-l':'#',text:String(e.position)}),
   el('td',{'data-l':b.kind==='gang'?'Gang':'Player'},e.gang?el('a',{href:gangUrl(e.gang.name),text:`[${e.gang.tag}] ${e.gang.name}`}):el('a',{href:playerUrl(e.name??''),text:e.name??'?'})),
   el('td',{class:'n','data-l':'Value',text:String(e.value)})));
  board.replaceChildren(rows.length?el('div',{class:'tw'},el('table',{class:'t stack'},el('thead',{},el('tr',{},el('th',{text:'#'}),el('th',{text:b.kind==='gang'?'Gang':'Player'}),el('th',{class:'n',text:'Value'}))),el('tbody',{},...rows))):el('p',{class:'mut',text:'No entries yet.'}),
   el('p',{class:'mut',style:'margin-top:14px;font-size:14px',text:d.updatedAt?`Updated ${date(d.updatedAt)}`:''}));
 }catch(e){if(my===seq)fail(board,e)}};
api('/leaderboards').then(d=>{boards=d.boards.filter(b=>b.seasonal!==false);
 tabs.replaceChildren(...boards.map(b=>{const t=el('button',{type:'button',role:'tab','data-id':b.id,'aria-selected':'false',text:b.title});t.addEventListener('click',()=>show(b));return t}));
 boards.length?show(boards[0]):board.replaceChildren(el('p',{class:'mut',text:'Leaderboards open when the season starts.'}))}).catch(e=>fail(board,e));
$('#search').addEventListener('submit',async e=>{e.preventDefault();const n=$('#q').value.trim(),out=$('#results');
 if(!/^[A-Za-z0-9_]{3,16}$/.test(n)){out.replaceChildren(el('li',{class:'mut',text:'Minecraft names are 3 to 16 letters, numbers or underscores.'}));return}
 try{const {players}=await api(`/players?search=${encodeURIComponent(n)}`,{cache:false});
  out.replaceChildren(...(players.length?players.map(p=>el('li',{},el('a',{class:'u',href:playerUrl(p.name),text:p.name}))):[el('li',{class:'mut',text:'No players found.'})]))}catch(err){fail(out,err)}});
}
</script>''')

# ------------------------------------------------------------------ GANGS
page('gangs', 'Felonz gangs', 'The top Felonz gangs this season.',
ph('From prestige 1', 'Gangs', 'Start a gang with your friends, level it up and climb the board.') + '''
<section class="body w"><div id="gangs"><p class="loading">Loading</p></div></section>''', r'''<script>
{
const {$,el,api,fail,gangUrl}=F,box=$('#gangs');
api('/gangs?limit=50').then(({gangs})=>{box.replaceChildren(gangs.length?el('div',{class:'tw'},el('table',{class:'t stack'},
 el('thead',{},el('tr',{},...['#','Gang','Level','Points','Members'].map((h,i)=>el('th',{class:i>1?'n':null,text:h})))),
 el('tbody',{},...gangs.map(g=>el('tr',{},el('td',{class:'pos','data-l':'#',text:String(g.position)}),el('td',{'data-l':'Gang'},el('a',{href:gangUrl(g.name),text:`[${g.tag}] ${g.name}`})),
  el('td',{class:'n','data-l':'Level',text:String(g.level)}),el('td',{class:'n','data-l':'Points',text:Number(g.points).toLocaleString()}),el('td',{class:'n','data-l':'Members',text:`${g.members}/${g.maxMembers}`})))))):el('p',{class:'mut',text:'No gangs yet. Reach prestige 1 and start the first one.'}))}).catch(e=>fail(box,e));
}
</script>''')

# ------------------------------------------------------------------ GANG + PLAYER profiles
page('gang', 'Gang · Felonz', 'A Felonz gang profile.', ph('Gang', 'Gang') + '''<section class="body w"><div id="gang"><p class="loading">Loading</p></div></section>''', r'''<script>
{
const {$,el,api,fail,playerUrl,okName,R}=F,box=$('#gang'),n=new URLSearchParams(location.search).get('name')??'';
if(!okName(n))box.replaceChildren(el('p',{class:'notice err',text:'No gang selected.'}),el('p',{style:'margin-top:14px'},el('a',{class:'u',href:R+'gangs/',text:'All gangs'})));
else api(`/gangs/${encodeURIComponent(n)}`).then(g=>{document.title=`${g.name} · Felonz`;const h=$('.ph h1');h.textContent=`[${g.tag}] ${g.name}`;
 const ord={owner:0,officer:1,member:2},ms=[...g.members].sort((a,b)=>(ord[a.role]??9)-(ord[b.role]??9)||a.name.localeCompare(b.name));
 box.replaceChildren(el('div',{class:'g4'},...[['Position',g.position?`#${g.position}`:'-'],['Level',String(g.level)],['Points',Number(g.points).toLocaleString()],['Members',`${g.members.length}/${g.maxMembers}`]].map(([k,v])=>el('div',{class:'panel'},el('span',{class:'lab',text:k}),el('div',{class:'h2',style:'margin-top:10px',text:v})))),
  el('div',{class:'tw',style:'margin-top:40px'},el('table',{class:'t'},el('thead',{},el('tr',{},el('th',{text:'Member'}),el('th',{class:'n',text:'Role'}))),el('tbody',{},...ms.map(m=>el('tr',{},el('td',{},el('a',{href:playerUrl(m.name),text:m.name})),el('td',{class:'n',text:m.role})))))))}).catch(e=>fail(box,e));
}
</script>''')

page('player', 'Player · Felonz', 'A Felonz player profile.', ph('Player', 'Player') + '''<section class="body w"><div id="profile"><p class="loading">Loading</p></div></section>''', r'''<script>
{
const {$,el,api,fail,gangUrl,okName,date,R}=F,box=$('#profile'),n=new URLSearchParams(location.search).get('name')??'';
if(!okName(n))box.replaceChildren(el('p',{class:'notice err',text:'No player selected.'}),el('p',{style:'margin-top:14px'},el('a',{class:'u',href:R+'leaderboards/',text:'Search players'})));
else api(`/players/${encodeURIComponent(n)}`).then(p=>{document.title=`${p.name} · Felonz`;$('.ph h1').textContent=p.name;
 const rows=[['Status',el('span',{class:'pill '+(p.online?'ok':''),text:p.online?'Online':'Offline'})],['Mine',p.rank?p.rank.name:'-'],['Prestige',String(p.prestige)],
  ['Rank',p.staff?p.staff.name:p.donorRank?p.donorRank.name:'Inmate'],['Gang',p.gang?el('a',{class:'u',href:gangUrl(p.gang.name),text:`[${p.gang.tag}] ${p.gang.name} (${p.gang.role})`}):'-'],['Last seen',p.online?'now':date(p.lastSeen)]];
 box.replaceChildren(p.banned?el('p',{class:'notice err',style:'margin-bottom:24px',text:'This player is currently banned.'}):'',
  el('div',{class:'g3'},...rows.map(([k,v])=>el('div',{class:'panel'},el('span',{class:'lab',text:k}),el('div',{class:'h3',style:'margin-top:12px'},v)))))}).catch(e=>fail(box,e));
}
</script>''')

# ------------------------------------------------------------------ SEASON
page('season', 'Felonz season', 'The current Felonz season, what resets and what stays forever.',
ph('About six months each', 'Season') + '''
<section class="body w">
 <div class="fade"><span class="lab" id="sname">Season</span><div class="bignum grad" id="smain" style="margin-top:16px">—</div><p class="mut" id="ssub" style="margin-top:16px;font-size:18px"></p></div>
 <div>
  <div class="sh"><h2 class="h2 split">End of season</h2><p class="fade">The best players and gangs enter the <a class="u" href="{R}hall-of-fame/">Hall of Fame</a>. One season only: the Battle Pass Premium track.</p></div>
  <div class="g2"><div class="fade"><span class="lab">Stays forever</span><ul class="rows big keep" style="margin-top:14px"><li>All ranks (VIP, store or crates)</li><li>Chat colours, tags, name colours, cosmetics</li><li>Gradient Color Coins and unlocked gradients</li><li>Season tags and Hall of Fame</li></ul></div>
  <div class="fade" style="--d0:100ms"><span class="lab">Resets</span><ul class="rows big gone" style="margin-top:14px"><li>Money and tokens</li><li>Mine ranks (A-Z) and prestige</li><li>Inventory, ender chest, backpacks, vaults</li><li>Pickaxes, enchants, Supreme gear</li><li>Gangs and gang levels</li><li>Plots</li><li>Unspent crate keys</li></ul></div></div>
 </div>
 <div><h2 class="h2 split">Past seasons</h2><ul class="rows" id="past" style="margin-top:24px"><li class="loading">Loading</li></ul></div>
</section>''', r'''<script>
{
const {$,el,api,fail,date,dur}=F,set=(id,t)=>$(id).textContent=t;let iv;
api('/season').then(({current:c,next:n,past})=>{
 if(n&&Date.parse(n.startsAt)>Date.now()){set('#sname',n.beta?`${n.name}: public beta`:n.name);const t=Date.parse(n.startsAt);const f=()=>{const r=t-Date.now();set('#smain',r>0?dur(r):'Starting now');set('#ssub',`until ${n.name} starts (${date(n.startsAt)})`)};f();iv=setInterval(f,1000)}
 else if(c&&c.id===0){set('#sname','Season 1');set('#smain','Coming soon');set('#ssub','The server is being built, the start date is announced on Discord.')}
 else if(c){set('#sname',c.beta?`${c.name}: beta, faster progression, wiped at the full release`:c.name);const t=Date.parse(c.startedAt),e=c.plannedEndAt?Date.parse(c.plannedEndAt):NaN;
  const f=()=>{const now=Date.now();if(t>now){set('#smain',dur(t-now));set('#ssub',`until ${c.name} starts (${date(c.startedAt)})`)}else{set('#smain',`Day ${c.day??1}`);set('#ssub',!isNaN(e)&&e>now?`${dur(e-now)} until the planned end (${date(c.plannedEndAt)})`:isNaN(e)?`Running since ${date(c.startedAt)}, no end date announced yet.`:'The season is ending, a new one is coming.')}};f();iv=setInterval(f,1000)}
 $('#past').replaceChildren(...(past.length?past.map(p=>el('li',{text:`${p.name}: ${date(p.startedAt)} to ${date(p.endedAt)}`})):[el('li',{class:'mut',text:'No past seasons yet.'})]));
}).catch(e=>{set('#smain','Season 1');set('#ssub','Live season data could not be loaded.');fail($('#past'),e)});
}
</script>''')

# ------------------------------------------------------------------ SKILLS
page('skills', 'Felonz skills and mob arena', 'Swords, Axes and Archery go to level 1,000. Mob arena tiers, levelling times and PvP bonuses.',
ph('/warp mobs', 'Skills', 'Swords, Axes and Archery go up to level 1,000. Higher levels give a small PvP edge that grows with every level. No luck involved: the same level always gives the same bonus.') + '''
<section class="body w">
 <div>
  <div class="sh"><h2 class="h2 split">The mob arena</h2><p class="fade">Custom prison mobs spawn all the time, each announced by a lightning strike. PvP is off there. Kills pay tokens and skill XP shared by damage; you get tokens if you did at least 10% of the damage. Top damage gets the drop (now and then 50 more tokens, sometimes a Vote Key) and a 25% chance at an enchanted golden apple.</p></div>
  <div class="tiers" id="tiers"></div>
  <p class="mut fade" style="margin-top:16px;font-size:15px">The Riot King pays no tokens for the kill: the top 3 damage dealers share 10 boss rewards. A season can pay more or fewer tokens than listed, and a high prestige adds a bonus to your share.</p>
 </div>
 <div class="g3 stag">
  <div class="panel"><span class="lab">Sword</span><h3 style="margin-top:10px">→ Swords</h3><p>Every hit levels the skill of the weapon you hit with.</p></div>
  <div class="panel"><span class="lab">Axe</span><h3 style="margin-top:10px">→ Axes</h3><p>Pick one weapon to level one skill fast, or switch to spread your XP.</p></div>
  <div class="panel"><span class="lab">Bow / crossbow</span><h3 style="margin-top:10px">→ Archery</h3><p>Arrows level Archery.</p></div>
 </div>
 <div class="g2" style="align-items:start">
  <div><h2 class="h2 split">How fast</h2><p class="mut fade" style="margin:18px 0 26px">About 3.8 million skill XP per hour of steady fighting. Level 100 in an evening, 500 in a few weeks, 1,000 by season's end at about 1.5 hours a day. Estimates: your speed depends on how fast you kill.</p>
   <div class="lvb" id="lv"></div></div>
  <div class="fade"><div class="tw"><table class="t"><thead><tr><th>Level</th><th class="n">Hours</th><th class="n">Days at 1.5 h</th><th class="n">Days at 0.5 h</th></tr></thead><tbody id="lvt"></tbody></table></div></div>
 </div>
 <div>
  <div class="sh"><h2 class="h2 split">PvP bonus</h2><p class="fade">Swords and Axes give more damage against players, up to +5% at level 500. Your hits wear enemy armor faster, up to +350% at 1,000, and every Sharpness level adds 21% more (Sharpness 15: +315%). Archery makes Punch stronger, up to +20%. Arrow damage and bow boosting stay the same. Against mobs, damage is the same for everyone.</p></div>
  <div class="tw fade"><table class="t"><thead><tr><th>Level</th><th class="n">Sword / axe damage</th><th class="n">Enemy armor wear</th><th class="n">Punch knockback</th></tr></thead><tbody id="pvp"></tbody></table></div>
 </div>
 <div class="g2">
  <div class="panel fade"><h3>Skill XP without fighting</h3><p>Vote crates, daily login rewards, the battle pass and vouchers often give skill XP (you pick the skill). For Swords, Axes and Archery it counts 25×. Voting and claiming every day adds about 52,000 XP a day: roughly level 90 over a season without fighting. See <a class="u" href="{R}vote/">Vote</a>.</p></div>
  <div class="panel fade" style="--d0:100ms"><h3>Commands</h3><ul class="rows" style="border:0"><li><code>/warp mobs</code> Teleport to the arena</li><li><code>/mobs</code> All mobs: tier, XP, drops</li><li><code>/skills</code> How skills level, your progress</li><li><code>/mcstats</code> Your levels and XP</li></ul></div>
 </div>
</section>''', r'''<script>
{
const {$}=F;
const T=[['T1','Rioter','5,000','250','Common zombie rioter with a stone sword.'],['T2','Tower Sniper','12,000','250','Skeleton archer. Keep moving.'],['T3','Yard Brute','30,000','500','Tough husk with an iron axe; resists knockback.'],['T4','Enforcer','80,000','1,000','Wither skeleton in diamond armor. Can drop a Vote Key.'],['T5','Riot King','200,000','Boss rewards','Boss with 1,024 health and heavy armor, one at a time and at most once a day. Can drop a Vote Key.']];
$('#tiers').innerHTML=T.map((t,i)=>`<div class="tier${i===4?' boss':''}" style="--i:${i}"><span class="t">${t[0]}</span><div><h3>${t[1]}</h3><p>${t[4]}</p></div><div class="xp"><b>${t[2]}</b><small>Skill XP · ${t[3]}${i<4?' tokens':''}</small></div></div>`).join('');
const L=[[100,3,2,6],[300,25,16,49],[500,67,45,135],[800,171,114,343],[1000,267,178,534]];
$('#lv').innerHTML=L.map(([l,h])=>`<div><span>Lvl ${l.toLocaleString('en')}</span><i style="--p:${Math.max(h/267*100,1.5)}%"></i><em>${h} h</em></div>`).join('');
$('#lvt').innerHTML=L.map(r=>`<tr><td>${r[0].toLocaleString('en')}</td><td class="n">${r[1]}</td><td class="n">${r[2]}</td><td class="n">${r[3]}</td></tr>`).join('');
$('#pvp').innerHTML=[[100,'+1%','+35%','+2%'],[250,'+2.5%','+87.5%','+5%'],[500,'+5%','+175%','+10%'],[750,'+5%','+262.5%','+15%'],[1000,'+5%','+350%','+20%']].map(r=>`<tr><td>${r[0].toLocaleString('en')}</td><td class="n">${r[1]}</td><td class="n">${r[2]}</td><td class="n">${r[3]}</td></tr>`).join('');
}
</script>''')

# ------------------------------------------------------------------ VOTE
page('vote', 'Vote for Felonz', 'Vote for Felonz: every vote gives a Vote Key and fills the vote party.',
ph('Once per site per day', 'Vote', 'Every vote gives you a Vote Key in game and helps the vote party, a reward for everyone online.') + '''
<section class="body w">
 <div><div class="g3" id="sites"><p class="loading">Loading</p></div></div>
 <div class="panel fade" id="party" hidden><span class="lab">Vote party</span><div class="h2" id="ptext" style="margin:14px 0 18px">—</div><div style="height:16px;background:#ffffff12;overflow:hidden"><div id="pbar" style="height:100%;width:0;background:linear-gradient(90deg,var(--red),var(--pink));transition:width 1.4s var(--out)"></div></div><p class="mut" style="margin-top:12px">Everyone online gets a reward when it fills up.</p></div>
 <div id="month" hidden><div class="sh"><h2 class="h2 split">Top voters</h2><p class="fade" id="msub"></p></div><ol class="rows big" id="mtop" style="padding:0;list-style:none"></ol></div>
 <p class="notice fade">Use your exact Minecraft name when voting. Rewards are delivered when you are online. Votes from banned accounts or second accounts do not count. Type <code>/vote top</code> in game.</p>
</section>''', r'''<script>
{
const {$,el,api,watch}=F;
const safe=u=>{try{const x=new URL(String(u));return x.protocol==='https:'&&!x.username&&!x.password?x.href:null}catch{return null}};
const sites=l=>{const s=(l||[]).map(x=>({name:String(x.name??'').slice(0,64),url:safe(x.url)})).filter(x=>x.url);
 $('#sites').replaceChildren(...(s.length?s.map((x,i)=>el('a',{class:'panel',href:x.url,rel:'noopener noreferrer nofollow',target:'_blank','data-mag':''},el('span',{class:'lab',text:`Site ${i+1}`}),el('h3',{style:'margin-top:10px',text:x.name}),el('p',{class:'mut',text:'Vote →'}))):[el('p',{class:'notice',text:'Vote sites will be listed here at launch.'})]))};
api('/vote').then(d=>{sites(d.links);const p=d.party;
 if(p&&Number.isFinite(p.progress)&&Number.isFinite(p.goal)&&p.goal>0){$('#ptext').textContent=`${p.progress} / ${p.goal} votes`;$('#party').hidden=false;setTimeout(()=>$('#pbar').style.width=Math.max(0,Math.min(100,Math.round(p.progress/p.goal*100)))+'%',300)}
 const m=d.monthly;if(m&&Array.isArray(m.top)){const mo=new Date(`${m.month}-15T12:00:00Z`).toLocaleDateString(undefined,{month:'long',year:'numeric'});
  $('#msub').textContent=`${mo} · ${m.daysLeft} day${m.daysLeft===1?'':'s'} left${m.prizes?' · the top 3 voters win store coupons':''}`;
  $('#mtop').replaceChildren(...(m.top.length?m.top.map((t,i)=>el('li',{},el('span',{class:'mut',text:`#${i+1}`}),` ${t.name} · ${t.votes} votes`)):[el('li',{class:'mut',text:'No votes yet this month. Be the first!'})]));$('#month').hidden=false;watch()}
}).catch(()=>sites([]));
}
</script>''')

# ------------------------------------------------------------------ RULES
RULES = [('No cheating', 'No hacked clients, macros, auto-clickers or other unfair modifications.'),
         ('No exploiting', 'Report bugs and dupes to staff instead of using them. Using, selling or trading duped items gets you banned.'),
         ('No spam', 'No flooding, caps spam or repeated messages in chat.'),
         ('No advertising', 'Do not advertise other servers, websites or services, no IPs, server addresses or invite links (the chat filter blocks them, also written with spaces or "dot").'),
         ('One player, one account', 'No ban evasion and no alt accounts to gain an advantage.'),
         ('No VPNs or proxies', 'VPNs and proxies are not allowed. Connect from your own internet connection.'),
         ('No personal attacks', "Do not insult, threaten, bully or harass other players or staff, and never share someone's private information. Normal swearing is fine, attacking a person is not."),
         ('No hate speech or slurs', 'No racist, homophobic or other hateful slurs, in any language or spelling. This also counts for names, gang names, signs and items.')]
page('rules', 'Felonz rules', 'The Felonz server rules. Staff refer to them by number.',
ph('Staff refer to them by number', 'Rules', 'By playing on Felonz you agree to these rules.') + '''
<section class="body w"><div class="stag">''' + ''.join(f'<div class="rule" id="rule-{i+1}"><b>{i+1}</b><div><h2>{t}</h2><p>{d}</p></div></div>' for i, (t, d) in enumerate(RULES)) + '''</div>
<p class="notice fade">Ignorance of the rules is not an excuse. Questions? Ask in our <a class="u" href="{R}discord/">Discord</a>. Think a punishment was a mistake? <a class="u" href="{R}appeal/">Appeal it</a>.</p></section>''')

# ------------------------------------------------------------------ FAQ
FAQ = [
 ('join', 'How do I join?', 'Two ways: the free Felonz Client (releasing in January): sign in with Microsoft, click Play, it joins for you. Or any Minecraft: Java Edition client from 1.8 to 26.x: Multiplayer → Add Server → <code>play.felonz.com</code> (1.21.4 or newer is recommended). Java Edition only at the moment.'),
 ('launcher', 'Do I need the launcher?', 'No. Any Java Edition client can join play.felonz.com: vanilla, Lunar, Badlion, Feather and others. The launcher just sets everything up in one click and adds the Felonz Client with our HUD, capes and performance mods.'),
 ('bedrock', 'Can I play on Bedrock, console or phone?', 'Not at the moment. Felonz is Java Edition only (PC, Mac and Linux).'),
 ('season', 'What is a season?', 'A season lasts about six months. At the end the prison progress resets and everyone starts again. Ranks bought or won persist across seasons, the <a href="{R}season/">Season</a> page lists exactly what resets and what stays.'),
 ('vip', 'How do I get the free VIP rank?', 'First type <code>/link</code> in game and finish the steps in Discord. Then invite 5 friends to our Discord who also link their Minecraft account and play 15 active minutes. Check your progress with <code>/invites</code>, then type <code>/claim vip</code> in game.'),
 ('p2w', 'Is the store pay-to-win?', 'Buying gives a head start and supports the server. Store keys open the same crates as the keys you earn by playing, with the same rewards and odds, Gear Keys included. To keep every season start fair, crate keys are not sold and store keys can not be opened in the first 7 days of a season. Everything in the store can also be earned by playing, just slower. All crate odds are shown in game and on the <a href="{R}crates/">crate odds</a> page.'),
 ('battlepass', 'What is the battle pass?', 'Every season has a battle pass with a free track for everyone and a premium track (bought once per season) with more and better rewards. You level it up with daily challenges that rotate every day.'),
 ('skills', 'How do I level Swords, Axes and Archery?', 'Fight the custom mobs in the mob arena (<code>/warp mobs</code>). Each hit levels the skill of the weapon you use, up to level 1,000. Vote crates, daily rewards and the battle pass give extra skill XP. The <a href="{R}skills/">Skills</a> page has all mobs and levelling times.'),
 ('purchase', 'I bought something but did not get it.', 'Purchases are delivered as soon as you are online (usually within a minute), <code>/store history</code> in game shows the status. If nothing arrives after 10 minutes while you are online, open a "Purchase" ticket in our Discord with your transaction id. If we cannot deliver it within 24 hours, we refund it through Tebex.'),
 ('vpn', 'Can I use a VPN?', 'No. VPNs and proxies are not allowed. Please connect from your own internet connection. If you get blocked by mistake, open a ticket in our Discord.'),
 ('notes', 'How do money and token notes work?', 'Type <code>/withdraw money &lt;amount&gt;</code> (or <code>/moneynote &lt;amount&gt;</code>) to turn Money into a note item, <code>/withdraw tokens</code> or <code>/tokennote</code> for Tokens. Amounts like 5000, 2.5m or 1b work, and you can make several at once: <code>/withdraw money 1m 5</code>. You can give a note to a friend, trade it or keep it in a vault; whoever right-clicks it (or holds it and types <code>/deposit</code>) gets the amount. Every note shows who made it, when, and its own id, and it can only be paid out once. Notes cannot be sold on the auction house or in chest shops, and a note from an earlier season can no longer be deposited.'),
 ('tags', 'What are tags?', 'Tags are the little labels in front of your name in chat and the tab list, like [Combo God] or [Touch Grass]. There are more than 100, from funny and weird to legendary. Open <code>/tags</code> in game to see every tag, the ones you own and the ones still locked. Filter them, mark favourites and pick the one you show. Secret and 1-of-1 tags only appear there once you own them.'),
 ('voucher', 'What does a Random Tag Voucher do?', 'Right-click it to unlock a random tag you do not own yet, it can never give you a tag you already have. If only one is left, you get that one. If you already own them all, the voucher stays in your inventory until new tags are added. You find vouchers in crates and at events.'),
 ('oneofone', 'What is a 1-of-1 tag?', 'A one-of-a-kind tag made by the staff. Exactly one voucher for it ever exists, with a serial number; whoever redeems it owns the only copy, and nobody else can ever get it.'),
 ('chat', 'Why was my chat message blocked?', 'Messages, signs, books and names that contain an IP address, a server address or an invite link are blocked, also when written with spaces or (dot). Our own links (felonz.com, our Discord) are fine. Trying again and again leads to an automatic mute.'),
 ('appeal', 'How do I appeal a punishment?', 'Banned: open a "Ban appeal" ticket in our Discord with the ban ID from your ban screen. Muted: type <code>/appeal [your message]</code> in game. Be honest: appeals are read by staff who did not issue the punishment. The <a href="{R}appeal/">Appeal</a> page has every step.'),
 ('youtube', 'How do I get the YouTube rank?', 'You need at least 50 subscribers and at least 1 Felonz video every month. Apply with a ticket in our Discord (felonz.com/discord, or type <code>/youtube</code> in game). The rank is free and never sold: staff give it for 35 days at a time and renew it with each month\'s video. It has all the perks of the Immortal rank except kits and rank capes, and a red-to-white name.'),
 ('nitro', 'How do I get the Nitro rank?', 'Boost our Discord and link your Minecraft account: type <code>/link</code> in game, then /link in Discord. While you boost you get the Nitro rank with /fly in the plot world, /fix, /nick and /rename. When the boost ends the rank ends too, and your nickname goes back to your name unless your bought rank has /nick. A Nitro subscription alone, without boosting our Discord, gives nothing.'),
 ('data', 'Do you sell my data?', 'Never. Not to anyone, in any way. If you ask us to delete your data we pseudonymise it; the <a href="{R}privacy/">Privacy</a> page lists the few things the law lets us keep (for example an active ban) and when they are removed.'),
]
page('faq', 'Felonz FAQ', 'Answers to common questions about Felonz: joining, seasons, the store, skills, tags, appeals and more.',
ph('Quick answers', 'FAQ') + '''
<section class="body w"><div class="prose">''' + ''.join(f'<details class="q" id="{i}"><summary>{q}</summary><div class="a"><p>{a}</p></div></details>' for i, q, a in FAQ) + '''</div>
<p class="notice fade">More questions? Ask in <a class="u" href="{R}discord/">Discord</a>.</p></section>''', r'''<script>
{const h=location.hash.slice(1);const d=h&&document.getElementById(h);if(d&&d.tagName==='DETAILS'){d.open=true;setTimeout(()=>d.scrollIntoView({block:'start'}),400)}}
</script>''')

# ------------------------------------------------------------------ STAFF
page('staff', 'Felonz staff', 'The Felonz staff team.',
ph('The team', 'Staff', 'Staff will never ask for your password or payment details.') + '''<section class="body w"><div id="staff" class="g3"><p class="loading">Loading</p></div><p class="mut fade">Staff applications: 16 or older.</p></section>''', r'''<script>
{
const {$,el,api,fail,playerUrl}=F,box=$('#staff');
api('/staff').then(({staff})=>{const g=new Map();for(const s of staff)g.set(s.rank.name,[...(g.get(s.rank.name)??[]),s.name]);
 box.replaceChildren(...(staff.length?[...g].map(([r,ns])=>el('div',{class:'panel'},el('span',{class:'lab',text:`${ns.length} ${ns.length===1?'member':'members'}`}),el('h3',{style:'margin-top:10px',text:r}),el('ul',{class:'rows',style:'border:0'},...ns.map(n=>el('li',{},el('a',{class:'u',href:playerUrl(n),text:n})))))):[el('p',{class:'mut',text:'The staff list will appear here.'})]))}).catch(e=>fail(box,e));
}
</script>''')

# ------------------------------------------------------------------ PUNISHMENTS
page('punishments', 'Felonz punishments', 'Public list of Felonz bans and mutes.',
ph('Public record', 'Punishments', 'Bans and mutes are public. Think yours is a mistake? <a class="u" href="{R}appeal/">How to appeal</a>.') + '''
<section class="body w"><div>
 <form class="f" id="filter"><label for="type">Type<select id="type"><option value="">All</option><option value="ban">Bans</option><option value="mute">Mutes</option></select></label><label for="player">Player<input id="player" maxlength="16" autocomplete="off" spellcheck="false"></label><button class="btn" type="submit"><span>Show</span></button></form>
 <div id="list" style="margin-top:30px"><p class="loading">Loading</p></div>
 <div style="margin-top:24px"><button class="btn ghost" id="more" type="button" hidden><span>More</span></button></div>
</div></section>''', r'''<script>
{
const {$,el,api,fail,date}=F,list=$('#list'),more=$('#more');let page=1,rows=[];
const q=()=>{const p=new URLSearchParams({page:String(page)}),t=$('#type').value,n=$('#player').value.trim();if(t)p.set('type',t);if(/^[A-Za-z0-9_]{1,16}$/.test(n))p.set('player',n);return `/punishments?${p}`};
const load=async reset=>{if(reset){page=1;rows=[]}try{const d=await api(q());
 rows.push(...d.entries.map(e=>el('tr',{},el('td',{'data-l':'Type'},el('span',{class:'pill '+(e.type==='ban'?'bad':'warn'),text:e.type})),el('td',{'data-l':'Player',text:e.player}),el('td',{'data-l':'Reason',text:e.reason}),el('td',{'data-l':'Staff',text:e.staff}),el('td',{'data-l':'Date',text:date(e.createdAt)}),
  el('td',{'data-l':'Status',text:e.revoked?'revoked':e.permanent?'permanent':e.active?`until ${date(e.expiresAt)}`:'expired'}))));
 list.replaceChildren(rows.length?el('div',{class:'tw'},el('table',{class:'t stack'},el('thead',{},el('tr',{},...['Type','Player','Reason','Staff','Date','Status'].map(h=>el('th',{text:h})))),el('tbody',{},...rows))):el('p',{class:'mut',text:'Nothing found.'}));more.hidden=!d.hasMore}catch(e){fail(list,e)}};
$('#filter').addEventListener('submit',e=>{e.preventDefault();load(true)});more.addEventListener('click',()=>{page++;load(false)});load(true);
}
</script>''')

# ------------------------------------------------------------------ APPEAL
page('appeal', 'Appeal a ban or mute', 'How to appeal a Felonz ban or mute.',
ph('Second look', 'Appeal', 'Think a punishment was a mistake? Ask the staff to look at it again. Be honest and polite: one appeal per punishment is enough.') + '''
<section class="body w">
 <div class="g3 stag">
  <div class="panel"><span class="lab">Banned</span><h3 style="margin-top:10px">Discord ticket</h3><p>Join our <a class="u" href="{R}discord/">Discord</a> and open the #tickets channel. Click Ban appeal and fill in your ban ID (it is on your ban screen, for example #1234), your Minecraft name and why we should lift the ban.</p><p>Staff answer in your ticket. When your appeal is accepted, the ban is lifted and you can join again right away.</p></div>
  <div class="panel"><span class="lab">Muted</span><h3 style="margin-top:10px"><code style="font:inherit;color:inherit">/appeal</code></h3><p>Type <code>/appeal [your message]</code> in game. Your appeal goes straight to the staff, and when it is accepted the mute is removed. You can send one appeal every 10 minutes.</p><p>The mute message shows the reason and your mute ID.</p></div>
  <div class="panel"><span class="lab">Kicked or VPN-blocked</span><h3 style="margin-top:10px">Help ticket</h3><p>Open a Help ticket in our <a class="u" href="{R}discord/">Discord</a>. On a school or work network that looks like a VPN, staff can let you in.</p></div>
 </div>
 <p class="notice fade">Playing on another account while you are banned breaks <a class="u" href="{R}rules/#rule-5">rule 5</a> (one player, one account). Public bans and mutes are listed on the <a class="u" href="{R}punishments/">Punishments</a> page.</p>
</section>''')

# ------------------------------------------------------------------ HALL OF FAME
page('hall-of-fame', 'Felonz Hall of Fame', 'The best Felonz players and gangs of every season.',
ph('Archived forever', 'Hall of Fame', 'Staff accounts are not ranked.') + '''<section class="body w"><div id="hof" class="g2"><p class="loading">Loading</p></div></section>''', r'''<script>
{
const {$,el,api,fail,date,playerUrl,gangUrl}=F,box=$('#hof');
api('/hall-of-fame').then(({seasons})=>{box.replaceChildren(...(seasons.length?seasons.map(s=>el('div',{class:'panel'},el('span',{class:'lab',text:`${date(s.season.startedAt)} to ${date(s.season.endedAt)}`}),el('h2',{class:'h2',style:'margin:12px 0 18px',text:s.season.name}),
 s.topPlayers.length?el('ol',{class:'rows',style:'list-style:none;padding:0'},...s.topPlayers.map((p,i)=>el('li',{},el('span',{class:'mut',text:`#${i+1}`}),' ',el('a',{class:'u',href:playerUrl(p.name),text:p.name}),` · ${p.value}`))):el('p',{text:'No results were saved for this season.'}),
 s.topGang?el('p',{style:'margin-top:16px'},'Top gang: ',el('a',{class:'u',href:gangUrl(s.topGang.name),text:`[${s.topGang.tag}] ${s.topGang.name}`}),` (${Number(s.topGang.points).toLocaleString()} points)`):null)):[el('p',{class:'h3',text:'The first season has not ended yet. Will you be the first name here?'})]))}).catch(e=>fail(box,e));
}
</script>''')

# ------------------------------------------------------------------ CRATES
page('crates', 'Felonz crate odds', 'Every Felonz crate reward and its exact chance.',
ph('Same numbers the game uses', 'Crate odds', 'Store keys open the store variant of a crate: the same rewards and odds, and the keys it gives are store keys too. Store keys can be opened from day 7 of a season.') + '''<section class="body w"><p id="note" class="notice" hidden></p><div id="crates"><p class="loading">Loading</p></div></section>''', r'''<script>
{
const {$,el,api,fail}=F,box=$('#crates');
api('/crates').then(({crates,note})=>{if(note){$('#note').textContent=note;$('#note').hidden=false}
 box.replaceChildren(...(crates.length?crates.map(c=>el('div',{style:'margin-bottom:56px'},el('h2',{class:'h2',text:c.name}),c.storeVariant?el('p',{class:'pill ok',style:'margin-top:12px',text:'Store variant, opens from day 7 of a season'}):null,
  el('div',{class:'tw',style:'margin-top:20px'},el('table',{class:'t'},el('thead',{},el('tr',{},el('th',{text:'Reward'}),el('th',{text:'Rarity'}),el('th',{class:'n',text:'Chance'}))),el('tbody',{},...c.rewards.map(r=>el('tr',{},el('td',{text:r.name}),el('td',{text:r.rarity}),el('td',{class:'n',text:r.chance})))))))):[el('p',{class:'mut',text:'Crate odds will appear here.'})]))}).catch(e=>fail(box,e));
}
</script>''')

# ------------------------------------------------------------------ STATUS
page('status', 'Felonz status', 'Live status and 90-day uptime of the Felonz servers.',
ph('Checked every minute', 'Status', 'If this page cannot load the status, our servers may be down. Planned maintenance and outages are announced in Discord.') + '''
<section class="body w"><div><div id="overall" class="h2">Checking…</div><p class="mut" id="updated" style="margin-top:12px;font-size:14px"></p></div><div id="comps"></div></section>''', r'''<script>
{
const {$,el,date,STATUS,R}=F;const L={up:'Operational',down:'Down',maintenance:'Maintenance'},O={operational:'All systems operational',degraded:'Some systems are down',maintenance:'Maintenance in progress'};
const bars=(h,now)=>{const m=new Map(h.map(x=>[x.date,x])),out=[];for(let i=89;i>=0;i--){const d=new Date(now-i*864e5).toISOString().slice(0,10),x=m.get(d),r=x&&x.checks?x.up/x.checks:null;
 out.push(el('span',{class:r===null?'none':r>=.99?'':r>=.9?'mid':'bad',title:`${d}: ${r===null?'no data':(r*100).toFixed(1)+'% up'}`}))}return el('div',{class:'up90',role:'img','aria-label':'Daily uptime for the last 90 days'},...out)};
let last=null;
const draw=(d,old)=>{$('#comps').replaceChildren(...d.components.map(c=>el('div',{class:'panel',style:'margin-top:14px'},el('div',{style:'display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;align-items:center'},el('h3',{style:'margin:0',text:c.name}),el('span',{class:'pill '+(old?'':c.status==='up'?'ok':'warn'),text:old?'Unknown':L[c.status]})),
 bars(c.history||[],Date.parse(d.generatedAt)),el('p',{class:'mut',style:'font-size:14px',text:[c.uptime90d==null?null:`${c.uptime90d}% uptime (90 days)`,old||c.latencyMs==null?null:`${c.latencyMs} ms`,old||c.players===undefined?null:`${c.players} players`,old?`last known: ${L[c.status].toLowerCase()}`:`${L[c.status].toLowerCase()} since ${date(c.since)}`].filter(Boolean).join(' · ')}))));
 $('#updated').textContent=`Last check: ${new Date(d.generatedAt).toLocaleString()}`};
const run=async()=>{const ov=$('#overall');try{const r=await fetch(STATUS,{credentials:'omit',cache:'no-store'});if(!r.ok)throw 0;const d=await r.json();
 const old=Date.now()-Date.parse(d.generatedAt)>18e5;ov.replaceChildren(old?el('span',{text:'Status data is out of date'}):el('span',{class:d.overall==='operational'?'':'grad',style:d.overall==='operational'?'color:var(--ok)':'',text:O[d.overall]||d.overall}));draw(d,old);last=d}
 catch{ov.replaceChildren(el('span',{style:'color:var(--red)',text:'Status data unavailable'}));$('#updated').replaceChildren('Our servers may be down. ',el('a',{class:'u',href:R+'discord/',text:'See Discord for updates'}),'.');if(last)draw(last,true)}};
run();setInterval(run,6e4);
}
</script>''')

# ------------------------------------------------------------------ LEGAL DOCS
DRAFT = '<p class="notice" style="margin-bottom:40px"><b>Draft, not legal advice.</b> This text was prepared for the owner to review and is not final. Items in [brackets] are still open.</p>'

page('privacy', 'Felonz privacy policy', 'How Felonz handles your data. We never sell your data.',
ph('We never sell your data', 'Privacy') + '<section class="body w"><div class="doc">' + DRAFT + '''
<h2>Our promise</h2><p><b>We will never sell your data in any way.</b></p><p>In short, what the Felonz Client and Felonz services use:</p>
<ul><li><b>Sign-in.</b> You sign in in Microsoft's own window. Your Microsoft and Minecraft login tokens stay in your computer's secure storage (the OS keychain); Felonz never receives your password or those tokens. Felonz services check who you are with Mojang.</li>
<li><b>Your Felonz account.</b> Your Minecraft name and UUID and your last login, for cosmetics, friends and reports. Sessions expire after 30 days.</li>
<li><b>Cosmetics and friends.</b> The cosmetics you own and wear, your friends, friend requests and blocks, and reports you send. Friends see when you are online or playing, turn that off in the launcher's Settings → Game.</li>
<li><b>Anonymous usage statistics</b> (on by default, off in the launcher's Settings → Privacy): a random install id, launcher version, OS, CPU type and Minecraft version, no account, no IP address.</li>
<li><b>Crash reports</b> are off unless you turn them on in the launcher's Settings → Privacy. Your name, account id, chat, e-mail addresses and tokens are removed first.</li>
<li><b>Downloads.</b> Minecraft and Java come from Mojang/Microsoft, mods from Modrinth and our files from our download server, each of them sees your IP address.</li></ul>
<p>Playing on Felonz also means following our <a href="{R}terms/">Terms of service</a> and the <a href="{R}rules/">server rules</a>. The details are below.</p>
<h2>Who we are</h2><p>Felonz is operated by [operator name, address, e-mail]. Privacy requests: [e-mail] or a Discord ticket (Help → "Privacy").</p>
<h2>What we process and why</h2><div class="tw"><table class="t stack"><thead><tr><th>Data</th><th>Why</th><th>Legal basis</th></tr></thead><tbody>
<tr><td>Minecraft UUID and name, playtime, progress, inventories, statistics</td><td>Running the game, leaderboards, profiles</td><td>Contract</td></tr>
<tr><td>Chat, private messages, commands</td><td>Moderation, reports and abuse investigation</td><td>Legitimate interests (player safety)</td></tr>
<tr><td>IP address (in our database only as a keyed hash)</td><td>Security, DDoS protection, ban evasion and alt detection; checked in memory against VPN/proxy/datacenter lists because VPNs are not allowed</td><td>Legitimate interests</td></tr>
<tr><td>Anti-cheat and anti-dupe signals</td><td>Fair play</td><td>Legitimate interests</td></tr>
<tr><td>Punishments</td><td>Moderation; bans and mutes are public on <a href="{R}punishments/">Punishments</a></td><td>Legitimate interests</td></tr>
<tr><td>Discord id, linked account, invites, tickets, suggestions, applications</td><td>Account linking, free VIP, support</td><td>Contract / legitimate interests</td></tr>
<tr><td>Purchases (package, transaction id, Minecraft name, amount paid)</td><td>Delivery, chargeback handling; the public "Recent purchases" board (name, package, amount; opt out with <code>/store anonymous</code>)</td><td>Contract, legal obligations; the board: legitimate interests</td></tr>
</tbody></table></div>
<p>This website sets no cookies and uses no analytics or trackers. To keep pages working when the game server is offline, your browser keeps a copy of the public data this site last showed you (server status, leaderboards, and player and gang profiles you opened) in its local storage for up to 24 hours. Player name searches and store price checks are never saved. You can clear it any time in your browser settings.</p>
<p>When the Store page has the live store switched on, it loads the package list directly from Tebex (headless.tebex.io) when the page opens, so Tebex receives your IP address and browser details even if you buy nothing. Our hosting provider and our public API see the IP address of each request for security. We never receive card or bank details. Tebex processes payments as Merchant of Record. <b>We never sell your data</b>, to anyone, in any way, and we do not use it for advertising.</p>
<h2>Felonz Client</h2><p>Only if you use our launcher or client (any other Minecraft client works without them):</p>
<div class="tw"><table class="t stack"><thead><tr><th>Data</th><th>Why</th><th>Legal basis</th></tr></thead><tbody>
<tr><td>Sign-in: through Microsoft's own sign-in window and Mojang's session server. We never see your password or your Microsoft or Minecraft tokens, they stay on your computer (in your system's secure storage); our server checks who you are with Mojang the way a Minecraft server does</td><td>Playing, launcher services</td><td>Contract</td></tr>
<tr><td>Launcher account: Minecraft UUID and name, last login, a sign-in session (we store only a hash of its token)</td><td>Cosmetics, friends, reports</td><td>Contract</td></tr>
<tr><td>Friends, friend requests and blocks</td><td>The Friends page</td><td>Contract</td></tr>
<tr><td>Online status and the Felonz server you are on, in memory only (a few minutes), shown only to your friends. Turn it off in Settings → Game → "Show friends when I am online or playing"</td><td>The Friends page</td><td>Contract</td></tr>
<tr><td>Reports you send in the launcher (you, the reported player, the reason)</td><td>Player safety</td><td>Legitimate interests</td></tr>
<tr><td>Anonymous usage statistics: a hash of a random install id, the launcher version, operating system, CPU type and Minecraft version, once per day you play, no IP address and no account. On by default; turn it off in Settings → Privacy → "Share anonymous usage statistics"</td><td>Knowing which systems and versions to support</td><td>Legitimate interests</td></tr>
<tr><td>Crash reports: only if you switch them on (off by default): the end of the game log with chat lines, your account name and UUID, user names in file paths, e-mail addresses and tokens removed, plus your operating system and versions</td><td>Fixing crashes</td><td>Consent (switch it off any time)</td></tr>
<tr><td>Felonz Client feature rules: the client downloads the list of server feature rules (zoom, minimap…) from our server at start and every 30 minutes; it does not tell us which server you join</td><td>Fair play on servers that restrict features</td><td>Legitimate interests</td></tr>
</tbody></table></div>
<p>The launcher downloads Minecraft and Java from Mojang/Microsoft, mods from Modrinth and our own files from our download server (Cloudflare); each of them sees your IP address when it serves a file.</p>
<h2>How long we keep it</h2><p>Logs (chat, private messages, commands, audit, economy, monitoring) are kept as long as possible: about 30 days in the live database, then in a compressed, encrypted archive. There is no automatic deletion. Seasons are archived (leaderboards, Hall of Fame). Ranks, cosmetics, punishments and Discord links are permanent.</p>
<p>Launcher services delete automatically: crash reports after 30 days, daily usage statistics after 90 days, handled reports after 180 days, install ids that have not launched for 180 days, and sign-in sessions after 30 days. Open reports are kept until staff handle them.</p>
<h2>Deleting your data</h2><p>On request we pseudonymise you: your UUID and name are replaced by a random pseudonym everywhere (irreversible). We keep only what we have a legal reason for:</p>
<ul><li>In-game balances stay under the pseudonym, so nobody can link them to you.</li>
<li>Your game progress and settings (ranks, quests, achievements, statistics, cosmetics, homes, vaults, your web-panel account) are deleted.</li>
<li>Records other players or our accounting rely on, trades, auction-house and shop sales, coinflips, banknotes, gift cards and store credit, plots, gangs and private mines you own, anti-cheat and anti-dupe records, leaderboard history, stay under the pseudonym, without your name. Your active auction listings and open bets are cancelled.</li>
<li>An active ban does not stop the deletion, but a small ban record stays: your UUID, the reason and the end date, so the ban still applies, and so do the hashed IP addresses of your account while the ban lasts. When the ban ends, both are removed automatically.</li>
<li>Your chat and private messages become "[removed]", except messages that are evidence in an open report or an active punishment; those stay (without your name) until it is closed, then they are removed too.</li>
<li>Purchase and chargeback records stay as tax and accounting law and Tebex require.</li>
<li>Backups are deleted on their normal schedule (at most about 400 days); if one is ever restored, we apply your deletion again.</li></ul>
<p>We never sell your data. We answer deletion requests within one month.</p>
<h2>Who sees it</h2><p>Staff see only what their role needs (and their access is logged); IP hashes and monitoring are owner-only. Public: your name, statistics, leaderboard positions, gang, bans and mutes, and your recent store purchases on the "Recent purchases" board at spawn (your Minecraft name, what you bought and the amount, never your e-mail or transaction id; "Anonymous" when you turn on <code>/store anonymous</code>, also for earlier purchases; refunded purchases are removed).</p>
<h2>Service providers</h2><p>Hosting [provider], DDoS protection [provider], Cloudflare (website, download server and launcher services), off-site backups, Tebex (payments and the store catalogue), Discord, and for launcher users Microsoft/Mojang (sign-in, game files) and Modrinth (mods). Some are outside the EU (e.g. Discord, Tebex, Cloudflare, Microsoft); transfers use adequacy decisions or standard contractual clauses.</p>
<h2>Your rights</h2><p>Access, correction, deletion (pseudonymisation), restriction, objection, portability, and a complaint to a data-protection authority (in Estonia: the Data Protection Inspectorate). We answer within one month.</p>
<h2>Children</h2><p>See <a href="{R}legal/">Legal notice and age rules</a>.</p>
</div></section>''')

page('terms', 'Felonz terms of service', 'The Felonz terms of service.',
ph('The deal', 'Terms') + '<section class="body w"><div class="doc">' + DRAFT + '''<ul>
<li><b>Agreement.</b> By playing, joining our Discord or buying in the store you accept these terms and the <a href="{R}rules/">rules</a>.</li>
<li><b>Who may play.</b> You must be at least [13] years old. Under 18? You need a parent's or guardian's permission to buy.</li>
<li><b>Accounts.</b> One player, one account: no alts for advantages, no sharing or selling accounts.</li>
<li><b>Moderation.</b> Breaking the rules can lead to warnings, mutes, kicks or bans, without warning for serious cases (cheating, duping, hate speech). Appeals: Discord ticket "Ban appeal" with your ban ID.</li>
<li><b>Virtual items</b> (ranks, keys, currencies, items) are a licence to use them in the game. They have no real-money value and may not be traded for real money outside the game. Game content can be changed or rebalanced.</li>
<li><b>Seasons.</b> About every six months progress resets. Ranks, cosmetics, Gradient Color Coins and unlocked gradients stay; the Battle Pass Premium track lasts one season, details on the <a href="{R}season/">Season page</a>.</li>
<li><b>Store.</b> Payments are processed by Tebex (Merchant of Record) under its terms. Paid perks stay balanced: everything strong can also be earned by playing. Store keys open the same crates as earned keys and can not be bought or opened in the first 7 days of a season; Gear Keys and Supreme items are not sold on their own, and <a href="{R}crates/">crate odds</a> are public.</li>
<li><b>Chargebacks</b> remove the purchased rank and perks automatically. [Further consequences to be decided.]</li>
<li><b>Refunds:</b> see the <a href="{R}refunds/">refund policy</a>.</li>
<li><b>Availability.</b> We do our best but cannot guarantee uptime; maintenance, outages and season resets are no reason for refunds.</li>
<li><b>Liability.</b> As far as the law allows, we are not liable for indirect damages or lost virtual items. Your mandatory consumer rights stay.</li>
<li><b>Law.</b> [Governing law and court]. Consumers keep the protection of the country they live in.</li>
<li><b>Not Mojang.</b> Felonz is not affiliated with Mojang or Microsoft. The Minecraft EULA and Usage Guidelines apply.</li>
</ul></div></section>''')

page('refunds', 'Felonz refunds', 'Felonz refunds and chargebacks policy.',
ph('Refunds and chargebacks', 'Refunds') + '<section class="body w"><div class="doc">' + DRAFT + '''<ul>
<li><b>Digital content, delivered right away.</b> At checkout you agree that delivery starts immediately, which ends the EU 14-day right of withdrawal for digital content.</li>
<li><b>Not delivered?</b> Purchases normally arrive within a minute while you are online, <code>/store history</code> in game shows the status. Nothing after 10 minutes while you are online? Open a Discord ticket "Purchase" with your transaction id. If we cannot deliver it within 24 hours, we refund it through Tebex.</li>
<li><b>Other refunds</b> (wrong package, accidental purchase) are handled case by case through Tebex if nothing was used.</li>
<li><b>Chargebacks:</b> please talk to us first. A chargeback removes the rank and perks automatically; used keys and items cannot be taken back. [Further consequences to be decided.]</li>
<li><b>Punishments:</b> purchases are not refunded when an account is punished for breaking the rules.</li>
</ul></div></section>''')

page('legal', 'Felonz legal notice', 'Felonz legal notice, operator, age rules and cookies.',
ph('Legal notice and age rules', 'Legal') + '<section class="body w"><div class="doc">' + DRAFT + '''
<h2>Operator</h2><p>Felonz is operated by [name or company, address, e-mail, registry code]. Contact: [e-mail] or a ticket in our Discord.</p><p>Felonz is not an official Minecraft product and is not approved by or associated with Mojang or Microsoft.</p>
<h2>Age rules</h2><ul><li><b>Playing:</b> minimum age [13] (also Discord's minimum).</li><li><b>Buying:</b> under 18 only with the permission of a parent or guardian. Parents who see a purchase they did not allow: contact us first, we will help.</li><li><b>Data protection:</b> we process data mainly to run the game and keep players safe, not on the basis of consent, and we never use children's data for marketing. Parents can ask for access or deletion through a Discord ticket.</li><li><b>Staff applications:</b> 16 or older.</li></ul>
<h2>Cookies</h2><p>This website sets no cookies and uses no trackers, so there is no cookie banner. It keeps a short-lived copy of public data in your browser's local storage so pages work when the game server is offline (see the <a href="{R}privacy/">privacy policy</a>). The Store page loads its catalogue from Tebex, and the Tebex checkout has its own cookie notice.</p>
</div></section>''')

# ------------------------------------------------------------------ DISCORD redirect + 404
page('discord', 'Felonz Discord', 'Join the Felonz Discord.', ph('Taking you there', 'Discord', 'Opening the Felonz Discord. If nothing happens, <a class="u" href="https://discord.gg/felonz">click here</a>.') + '<section class="body w"><div class="acts"><a class="btn" href="https://discord.gg/felonz" data-mag><span>Open Discord</span></a></div></section>',
 '<script>setTimeout(()=>location.replace("https://discord.gg/felonz"),900)</script>')
page('404', 'Not found · Felonz', 'This page does not exist.', ph('404', 'Lost', 'This page does not exist. Maybe it escaped.') + '<section class="body w"><div class="acts"><a class="btn" href="{R}" data-mag><span>Back home</span></a></div></section>')


SEARCH = 'A page of the Felonz Minecraft prison server website: {t}. Dark cinematic design over a snowy night background video, with huge condensed type, red accents and animated reveals.'
INTRO = '<div id="intro" aria-hidden="true"><div><div class="iw">' + ''.join(f'<span style="animation-delay:{.05+i*.06:.2f}s">{c}</span>' for i, c in enumerate('FELONZ')) + '</div><div class="bar"></div><div class="cnt" id="cnt">000</div></div></div>'


def build():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, 'assets'))
    shutil.copy(os.path.join(HERE, 'site.css'), os.path.join(OUT, 'assets', 'site.css'))
    shutil.copy(os.path.join(HERE, 'site.js'), os.path.join(OUT, 'assets', 'site.js'))
    shutil.copytree(os.path.join(HERE, '..', 'media'), os.path.join(OUT, 'media'))
    for slug, p in PAGES.items():
        if slug in ('', '404'):
            R, path = './', os.path.join(OUT, 'index.html' if slug == '' else '404.html')
        else:
            R, path = '../', os.path.join(OUT, slug, 'index.html')
        if slug == '404':
            R = BASE  # 404 is served at any depth, so it needs the absolute site root
        nav = ''.join('<a href="%s%s/"%s>%s</a>' % (R, s, ' aria-current="page"' if s == slug else '', n) for s, n in NAV)
        menu = ''.join(f'<a href="{R}{s}/">{n}</a>' for s, n in [('', 'Home')] + NAV + [('discord', 'Discord')]).replace(f'href="{R}/"', f'href="{R}"')
        menusm = ''.join(f'<a href="{R}{s}/">{n}</a>' for s, n in MORE + LEGAL)
        html = HEAD.format(title=p['title'], desc=p['desc'], search=SEARCH.format(t=p['title']), R=R, bodyclass=p['bodyclass'],
                           intro=INTRO if slug == '' else '', nav=nav, menu=menu, menusm=menusm)
        html += p['body'] + FOOT.format(R=R, script=p['script'])
        html = html.replace('{R}', R)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, 'w').write(html)
    open(os.path.join(OUT, '.nojekyll'), 'w').write('')
    print('built', len(PAGES), 'pages ->', os.path.abspath(OUT))


if __name__ == '__main__':
    build()
