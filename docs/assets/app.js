// Live strip countdown (every page)
(()=>{const el=document.getElementById('cd');if(!el)return;const t=new Date(el.dataset.t).getTime();
 const tick=()=>{let s=Math.floor((t-Date.now())/1000);if(s<=0){el.textContent='UNDER WAY';return}
  const d=Math.floor(s/86400),h=Math.floor(s%86400/3600),m=Math.floor(s%3600/60);el.textContent=(d?d+'D ':'')+h+'H '+m+'M'};tick();setInterval(tick,30000)})();
// Tracker page
(()=>{
if(!window.DATA)return;
const D=window.DATA, C=D.cases, $=s=>document.querySelector(s);
const sur=n=>{if(!n)return'';const p=n.split(' ');return p[p.length-1]};
const latest=C[C.length-1].id;
// ---------- tabs
const tabs=[...document.querySelectorAll('.tabs button')];
function openTab(id){tabs.forEach(b=>b.setAttribute('aria-selected',b.dataset.t===id));
 document.querySelectorAll('.tab').forEach(t=>t.classList.toggle('on',t.id===id))}
tabs.forEach(b=>b.addEventListener('click',()=>{openTab(b.dataset.t);history.replaceState(null,'',location.search+'#'+b.dataset.t)}));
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
  b.addEventListener('click',()=>{if(matchMedia('(max-width:820px)').matches){location.href='/case/'+c.id+'/';return}show(c,b)});
  st.appendChild(b);cards[c.id]=b});
 if(!st.children.length)st.innerHTML='<div class="none">Checked.<br>None.</div>';
 col.appendChild(st);cols.appendChild(col)}
function show(c,b){document.querySelectorAll('.card.sel,.card.link').forEach(x=>x.classList.remove('sel','link'));b.classList.add('sel');
 if(c.linked&&cards[c.linked])cards[c.linked].classList.add('link');
 $('#detail').innerHTML='<span class="dn">'+c.id+'</span><div><div class="dt">'+c.home+' '+c.score+' '+c.away+' · GW'+c.gw+' · '+c.minute+'</div>'+
 '<div class="dm">On the day: '+c.on_day+' · What went wrong: '+c.short+' · VAR '+c.var+'</div><div class="dm"><b>Panel:</b> '+c.plain+
 (c.linked?' · <b style="color:#f0cf6e">Linked: case '+c.linked+'</b>':'')+'</div></div><a class="go" href="/case/'+c.id+'/">Open case file →</a>'}
// ---------- filters (all shareable in the URL)
const F={trend:'all',club:'all',var:'all',panel:'all',rc:false};
const chips=[...document.querySelectorAll('.chip[data-f]')];
const fill=(sel,vals)=>vals.forEach(([v,l])=>{const o=document.createElement('option');o.value=v;o.textContent=l;sel.appendChild(o)});
const slug=s=>s.toLowerCase().replace(/[^a-z0-9]+/g,'-');
const clubs=[...new Set(C.flatMap(c=>[c.home,c.away]))].sort(),vars=[...new Set(C.map(c=>c.var))].sort((a,b)=>sur(a).localeCompare(sur(b)));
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
  history.replaceState(null,'',(q.toString()?'?'+q:location.pathname)+(location.hash||''))}}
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
// ---------- Justice League
const net={};C.forEach(c=>{net[c.helped]=(net[c.helped]||0)+1;net[c.hurt]=(net[c.hurt]||0)-1});
const lg=Object.entries(net).sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0])),mx=Math.max(...lg.map(x=>Math.abs(x[1])));
$('#lgx').innerHTML=lg.map(([k,v])=>'<a class="lr" href="/?club='+slug(k)+'#board"><span>'+k+'</span><span class="neg">'+(v<0?'<i style="width:'+(-v/mx*100)+'%"></i>':'')+
 '</span><span class="pos">'+(v>0?'<i style="width:'+(v/mx*100)+'%"></i>':'')+'</span><span class="v '+(v>0?'p':v<0?'n':'')+'">'+(v>0?'+':'')+v+'</span></a>').join('');
// ---------- VAR d'Or race
const vt={};C.forEach(c=>{vt[c.var]=vt[c.var]||{e:0,r:0};vt[c.var].e++;if(c.rc)vt[c.var].r++});
const race=Object.entries(vt).sort((a,b)=>b[1].e-a[1].e||b[1].r-a[1].r||a[0].localeCompare(b[0]));
$('#racex').innerHTML=race.slice(0,8).map(([k,v],i)=>'<a class="rr'+(i===0?' lead':'')+'" href="/?var='+slug(k)+'#board"><span class="pos">'+(i+1)+'</span><span>'+k+'</span><span class="r">'+v.r+' could change result</span><span class="e">'+v.e+'</span></a>').join('');
// ---------- Wrong. Then excused.
$('#wtex').innerHTML=C.filter(c=>c.outcome==='excused').map(c=>'<a class="wc" href="/case/'+c.id+'/"><div class="t"><b>'+c.id+'</b>'+c.home+' '+c.score+' '+c.away+'</div>'+
 '<div class="s">'+c.plain+'</div><div class="q">'+c.short+' · GW'+c.gw+' · VAR '+c.var+'</div></a>').join('');
// ---------- start
const T=['board','league','race','wte'];const go=()=>{const h=location.hash.slice(1);openTab(T.includes(h)?h:'board')};go();addEventListener('hashchange',go);
})();
// Share button (case pages)
(()=>{const b=document.querySelector('.share');if(!b)return;b.addEventListener('click',async()=>{const u=location.href.split('?')[0];
 try{if(navigator.share){await navigator.share({title:document.title,url:u});return}await navigator.clipboard.writeText(u);b.textContent='Link copied ✓'}catch(e){}})})();
// Trophy easter egg (every page)
(()=>{const w=document.querySelector('.whistle'),e=document.querySelector('.egg');if(!w||!e)return;
 w.addEventListener('click',()=>e.classList.add('on'));e.addEventListener('click',()=>e.classList.remove('on'))})();
