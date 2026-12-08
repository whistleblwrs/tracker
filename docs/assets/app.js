// Live strip countdown (every page), ticks every second
(()=>{const el=document.getElementById('cd');if(!el)return;const t=new Date(el.dataset.t).getTime(),z=n=>String(n).padStart(2,'0');
 const tick=()=>{let s=Math.floor((t-Date.now())/1000);if(s<=0){el.textContent='UNDER WAY';return}
  const d=Math.floor(s/86400),h=Math.floor(s%86400/3600),m=Math.floor(s%3600/60),x=s%60;el.textContent=(d?d+'D ':'')+z(h)+'H '+z(m)+'M '+z(x)+'S'};tick();setInterval(tick,1000)})();
// Click-to-play YouTube players (privacy-friendly embed, loads only on play)
(()=>{const load=(el,id,st)=>{el.innerHTML='<iframe src="https://www.youtube-nocookie.com/embed/'+id+'?autoplay=1&rel=0'+(st>0?'&start='+st:'')+'" title="YouTube video" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>';el.classList.add('on')};
 document.querySelectorAll('.lite').forEach(el=>el.addEventListener('click',()=>{if(!el.classList.contains('on'))load(el,el.dataset.yt,+el.dataset.start||0)}));
 document.querySelectorAll('.jump').forEach(b=>b.addEventListener('click',()=>{const pl=document.getElementById('player');if(!pl)return;load(pl,b.dataset.yt,+b.dataset.start||0);pl.scrollIntoView({behavior:'smooth',block:'center'})}))})();
// Tracker page
(()=>{
if(!window.DATA)return;
const D=window.DATA, C=D.cases, $=s=>document.querySelector(s);
const sur=n=>{if(!n)return'';const p=n.split(' ');return p[p.length-1]};
const latest=C[C.length-1].id;
// ---------- tabs
const tabs=[...document.querySelectorAll('.tabs a')];
const TITLES={};
function openTab(id){tabs.forEach(b=>b.setAttribute('aria-selected',b.dataset.t===id));
 document.querySelectorAll('.tab').forEach(t=>t.classList.toggle('on',t.id===id))}
tabs.forEach(b=>b.addEventListener('click',e=>{if(e.metaKey||e.ctrlKey)return;e.preventDefault();openTab(b.dataset.t);history.pushState({t:b.dataset.t},'',b.getAttribute('href')+location.search)}));
addEventListener('popstate',()=>{const a=tabs.find(x=>location.pathname===x.getAttribute('href'));openTab(a?a.dataset.t:'board')});
// ---------- board
const cols=$('#cols'), cards={};
const maxGW=D.status.logged_to;cols.style.setProperty('--gws',maxGW);
for(let g=1;g<=maxGW;g++){const col=document.createElement('div');col.className='col';
 col.innerHTML='<div class="gwl">GW'+g+'</div>';const st=document.createElement('div');st.className='stack';
 C.filter(c=>c.gw===g).forEach(c=>{const b=document.createElement('button');b.type='button';b.className='card';
  b.style.transform='rotate('+((((parseInt(c.id)*37)%7)-3)*0.45)+'deg)';
  b.innerHTML='<span class="pin"></span>'+(c.id===latest?'<span class="new">NEW</span>':'')+
   '<span class="no">'+c.id+'</span><span class="fx">'+c.hc+' '+c.score+' '+c.ac+'</span>'+
   '<span class="vr">VAR · '+sur(c.var)+'</span>'+(c.rc?'<span class="rc">⚠ Could change result</span>':'')+'<span class="bd '+c.badge_c+'">'+c.badge+'</span>';
  b.setAttribute('aria-label','Case '+c.id+', '+c.home+' '+c.score+' '+c.away+', '+c.short+', VAR '+c.var);
  b.addEventListener('click',()=>{location.href=c.url});
  b.addEventListener('mouseenter',()=>pop(c,b));b.addEventListener('focus',()=>pop(c,b));
  b.addEventListener('mouseleave',hidePop);b.addEventListener('blur',hidePop);
  st.appendChild(b);cards[c.id]=b});
 if(!st.children.length)st.innerHTML='<div class="none">Checked.<br>None.</div>';
 col.appendChild(st);cols.appendChild(col)}
const ytid=u=>u?(u.includes('/shorts/')?u.split('/shorts/')[1]:u.split('youtu.be/')[1].split('?')[0]):null;
const thumb=c=>c.short_url?'https://i.ytimg.com/vi/'+ytid(c.short_url)+'/hqdefault.jpg':'/assets/og/case-'+c.id+'.jpg';
const P=$('#pop');let ht=null;
function pop(c,b){if(matchMedia('(hover:none)').matches)return;clearTimeout(ht);
 document.querySelectorAll('.card.sel,.card.link').forEach(x=>x.classList.remove('sel','link'));b.classList.add('sel');
 if(c.linked&&cards[c.linked])cards[c.linked].classList.add('link');
 P.innerHTML='<div class="pth" style="background-image:url('+thumb(c)+'),url(/assets/og/case-'+c.id+'.jpg)"><span class="pplay">▶</span></div>'+
 '<div class="pbody"><div class="pno">'+c.id+' <span>GW'+c.gw+' · '+c.minute+'</span></div><div class="pfx">'+c.home+' '+c.score+' '+c.away+'</div>'+
 '<div class="pw">'+c.short+' · VAR '+c.var+'</div><div class="ppan"><b>Panel:</b> '+c.plain+'</div>'+
 (c.linked?'<div class="plink">Linked: case '+c.linked+'</div>':'')+'<a class="go" href="'+c.url+'">Open case file →</a></div>';
 P.hidden=false;const r=b.getBoundingClientRect(),pw=P.offsetWidth,ph=P.offsetHeight;
 let x=r.right+12+scrollX;if(r.right+12+pw>innerWidth-8)x=r.left-12-pw+scrollX;
 let y=r.top+scrollY-10;y=Math.max(scrollY+8,Math.min(y,scrollY+innerHeight-ph-8));
 P.style.left=x+'px';P.style.top=y+'px'}
function hidePop(){ht=setTimeout(()=>{P.hidden=true;document.querySelectorAll('.card.sel,.card.link').forEach(x=>x.classList.remove('sel','link'))},180)}
P.addEventListener('mouseenter',()=>clearTimeout(ht));P.addEventListener('mouseleave',hidePop);
document.body.appendChild(P);
// ---------- filters (all shareable in the URL)
const F={trend:'all',club:'all',var:'all',panel:'all',rc:false};
const chips=[...document.querySelectorAll('.chip[data-f]')];
const fill=(sel,vals)=>vals.forEach(([v,l])=>{const o=document.createElement('option');o.value=v;o.textContent=l;sel.appendChild(o)});
const slug=s=>s.toLowerCase().replace(/[^a-z0-9]+/g,'-');
const clubs=(D.clubs||[...new Set(C.flatMap(c=>[c.home,c.away]))]).slice().sort(),vars=[...new Set(C.map(c=>c.var))].sort((a,b)=>sur(a).localeCompare(sur(b)));
fill($('#club'),clubs.map(n=>[slug(n),n]));fill($('#var'),vars.map(n=>[slug(n),n]));
const PAN={agrees:'Panel: VAR error',excused:'Wrong. Then excused.',disagrees:'Panel disagrees',notlisted:'Not listed',pending:'Pending'};
fill($('#panel'),Object.entries(PAN));
const pgroup=o=>['nooffence','other','overturned'].includes(o)?'disagrees':o;
const nameOf=(list,s)=>list.find(n=>slug(n)===s);
function apply(push){let n=0;const club=nameOf(clubs,F.club),vr=nameOf(vars,F.var);
 C.forEach(c=>{const hit=(F.trend==='all'||c.trend===F.trend)&&(!club||c.home===club||c.away===club)&&(!vr||c.var===vr)&&(F.panel==='all'||pgroup(c.outcome)===F.panel)&&(!F.rc||c.rc);
  cards[c.id].classList.toggle('dim',!hit);if(hit)n++});
 let t=n+' of '+C.length+' VAR errors';
 if(club){const h=C.filter(c=>c.helped===club).length,u=C.filter(c=>c.hurt===club).length;t+=' · '+club+': helped '+h+', hurt '+u+' ('+(h-u>0?'+':'')+(h-u)+')'}
 $('#fnote').textContent=t;
 chips.forEach(x=>x.setAttribute('aria-pressed',x.dataset.f===F.trend));$('#rc').setAttribute('aria-pressed',F.rc);
 $('#club').value=F.club;$('#var').value=F.var;$('#panel').value=F.panel;
 if(push){const q=new URLSearchParams();['trend','club','var','panel'].forEach(k=>{if(F[k]!=='all')q.set(k,F[k])});if(F.rc)q.set('rc','1');
  history.replaceState(history.state,'',location.pathname+(q.toString()?'?'+q:'')+(location.hash||''))}}
chips.forEach(ch=>ch.addEventListener('click',()=>{F.trend=ch.dataset.f;apply(true)}));
['club','var','panel'].forEach(k=>$('#'+k).addEventListener('change',e=>{F[k]=e.target.value;apply(true)}));
$('#rc').addEventListener('click',()=>{F.rc=!F.rc;apply(true)});
$('#reset').addEventListener('click',()=>{Object.assign(F,{trend:'all',club:'all',var:'all',panel:'all',rc:false});apply(true)});
const Q=new URLSearchParams(location.search);
if(D.trends[Q.get('trend')])F.trend=Q.get('trend');
if(clubs.some(n=>slug(n)===Q.get('club')))F.club=Q.get('club');
if(vars.some(n=>slug(n)===Q.get('var')))F.var=Q.get('var');
if(PAN[Q.get('panel')])F.panel=Q.get('panel');
if(Q.get('rc')==='1')F.rc=true;
apply(false);
// ---------- hover previews (league + race)
const mini=(c,cls)=>'<a class="mini '+cls+'" href="'+c.url+'"><b>'+c.id+'</b> '+c.hc+' '+c.score+' '+c.ac+'<span>'+c.short+'</span></a>';
const mobile=()=>matchMedia('(hover:none)').matches;
function hoverRows(rows,target,render){let t=null;
 rows.forEach(r=>{r.addEventListener('mouseenter',()=>{if(mobile())return;clearTimeout(t);t=setTimeout(()=>{rows.forEach(x=>x.classList.toggle('hov',x===r));target.innerHTML=render(r.dataset.k)},450)});
  r.addEventListener('mouseleave',()=>clearTimeout(t));
  r.addEventListener('click',e=>{if(!mobile())return;const nx=r.nextElementSibling;
   if(nx&&nx.classList.contains('inl')){if(r.classList.contains('open'))return;}
   e.preventDefault();document.querySelectorAll('.inl').forEach(x=>x.remove());rows.forEach(x=>x.classList.remove('open'));
   r.classList.add('open');const d=document.createElement('div');d.className='inl';d.innerHTML=render(r.dataset.k);r.after(d)})})}
// ---------- Justice League
const net={};clubs.forEach(k=>net[k]=0);C.forEach(c=>{net[c.helped]=(net[c.helped]||0)+1;net[c.hurt]=(net[c.hurt]||0)-1});
const lg=Object.entries(net).sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0])),mx=Math.max(...lg.map(x=>Math.abs(x[1])));
$('#lgx').innerHTML=lg.map(([k,v])=>'<a class="lr" data-k="'+k+'" href="/var-error-tracker/?club='+slug(k)+'"><span>'+k+'</span><span class="neg">'+(v<0?'<i style="width:'+(-v/mx*100)+'%"></i>':'')+
 '</span><span class="pos">'+(v>0?'<i style="width:'+(v/mx*100)+'%"></i>':'')+'</span><span class="v '+(v>0?'p':v<0?'n':'')+'">'+(v>0?'+':'')+v+'</span></a>').join('');
hoverRows([...document.querySelectorAll('#lgx .lr')],$('#lgprev'),k=>{const f=C.filter(c=>c.helped===k),a=C.filter(c=>c.hurt===k),n=f.length-a.length;
 return '<div class="ph"><b>'+k+'</b> <span class="'+(n>0?'p':n<0?'n':'')+'">'+(n>0?'+':'')+n+'</span></div>'+
 '<div class="pcol"><div class="pl p">In their favour · '+f.length+'</div>'+(f.map(c=>mini(c,'for')).join('')||'<p class="prevhint">None</p>')+'</div>'+
 '<div class="pcol"><div class="pl n">Against them · '+a.length+'</div>'+(a.map(c=>mini(c,'against')).join('')||'<p class="prevhint">None</p>')+'</div>'+
 '<a class="go" href="/var-error-tracker/?club='+slug(k)+'">See on the board →</a>'});
// ---------- VAR d'Or race
const vt={};C.forEach(c=>{vt[c.var]=vt[c.var]||{e:0,r:0};vt[c.var].e++;if(c.rc)vt[c.var].r++});
const race=Object.entries(vt).sort((a,b)=>b[1].e-a[1].e||b[1].r-a[1].r||a[0].localeCompare(b[0]));
$('#racex').innerHTML=race.slice(0,8).map(([k,v],i)=>'<a class="rr'+(i===0?' lead':'')+'" data-k="'+k+'" href="/var-error-tracker/?var='+slug(k)+'"><span class="pos">'+(i+1)+'</span><span>'+k+'</span><span class="r">'+v.r+' could change result</span><span class="e">'+v.e+'</span></a>').join('');
hoverRows([...document.querySelectorAll('#racex .rr')],$('#raceprev'),k=>{const cs=C.filter(c=>c.var===k);
 return '<div class="ph"><b>'+k+'</b> <span>'+cs.length+' VAR error'+(cs.length>1?'s':'')+'</span></div><div class="pcol">'+cs.map(c=>mini(c,'b-'+c.badge_c)).join('')+'</div>'+
 '<a class="go" href="/var-error-tracker/?var='+slug(k)+'">See on the board →</a>'});
// ---------- Wrong. Then excused.
$('#wtex').innerHTML=C.filter(c=>c.outcome==='excused').map(c=>'<a class="wc" href="'+c.url+'"><div class="t"><b>'+c.id+'</b>'+c.home+' '+c.score+' '+c.away+'</div>'+
 '<div class="s">'+c.plain+'</div><div class="q">'+c.short+' · GW'+c.gw+' · VAR '+c.var+'</div></a>').join('');
// ---------- start
openTab(document.body.dataset.tab||'board');
})();
// Share button (case pages)
(()=>{const b=document.querySelector('.share');if(!b)return;b.addEventListener('click',async()=>{const u=location.href.split('?')[0];
 try{if(navigator.share){await navigator.share({title:document.title,url:u});return}await navigator.clipboard.writeText(u);b.textContent='Link copied ✓'}catch(e){}})})();
// Trophy easter egg (every page)
(()=>{const w=document.querySelector('.whistle'),e=document.querySelector('.egg');if(!w||!e)return;
 w.addEventListener('click',()=>e.classList.add('on'));e.addEventListener('click',()=>e.classList.remove('on'))})();
// External links open in a new tab
document.querySelectorAll('a[href^="http"]').forEach(a=>{if(new URL(a.href).host!==location.host){a.target='_blank';a.rel='noopener'}});
