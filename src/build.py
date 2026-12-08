# Static site build: data/cases.json -> site/ (index, case pages, method). GitHub Pages serves site/ as-is.
import json, pathlib, html
ROOT = pathlib.Path(__file__).resolve().parent.parent
S = ROOT/'docs'
D = json.loads((ROOT/'data/cases.json').read_text())
C, ST = D['cases'], D['status']
E = html.escape
SITE = 'https://whistleblwrs.com'
YT = 'https://www.youtube.com/@whistleblwrs'
BMC = 'https://buymeacoffee.com/whistleblwrs'
SOC = [('YouTube', YT), ('Instagram', 'https://www.instagram.com/whistleblwrs'), ('TikTok', 'https://www.tiktok.com/@whistleblwrs'), ('X', 'https://x.com/whistleblwrs_')]

vt = {}
for c in C:
    v = vt.setdefault(c['var'], [0, 0]); v[0] += 1; v[1] += c['rc']
LEADER = sorted(vt.items(), key=lambda x: (-x[1][0], -x[1][1], x[0]))[0][0]

def head(title, desc, path, og):
    return f'''<!doctype html><html lang="en-GB"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website"><meta property="og:site_name" content="WhistleBlwrs">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{SITE}{path}"><meta property="og:image" content="{SITE}{og}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:site" content="@whistleblwrs_">
<link rel="icon" href="/assets/img/favicon.png"><link rel="stylesheet" href="/assets/style.css">
<script data-goatcounter="https://whistleblwrs.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</head><body>'''

def top(on):
    nav = [('Tracker', '/', 'tracker'), ('How we log', '/method/', 'method'), ('Corrections', '/method/#corrections', 'corr')]
    links = ''.join(f'<a href="{h}"{" class=on" if k == on else ""}>{t}</a>' for t, h, k in nav)
    return f'''<div class="live"><div class="wrap"><span><span class="dot"></span><b>LIVE · REVIEWING GW{ST['reviewing']}</b></span>
<span class="m">LOGGED TO GW{ST['logged_to']}</span><span class="m">GW{ST['next_gw']} KICKS OFF IN <b id="cd" data-t="{ST['next_kickoff']}">&nbsp;</b></span><span class="m">PANEL WATCH: {E(ST['panel_watch']).upper()}</span></div></div>
<div class="wrap"><div class="top"><a href="/"><img src="/assets/img/logo_white.png" alt="WhistleBlwrs"></a><nav class="nav">{links}</nav>
<details class="menu"><summary aria-label="Menu">&#9776;</summary><nav>{links}<a href="{BMC}" target="_blank" rel="noopener">Buy me a coffee</a></nav></details></div></div>'''

LONG = dict(id='gTDVruH6I_8', kicker='THE RECORD · 10-WEEK REVIEW', title="All 24 VAR errors so far. Who's top?", runtime='20:28', thumb='/assets/img/review_10wr.jpg')
def ytid(u):
    return u.split('/shorts/')[-1] if '/shorts/' in u else u.split('youtu.be/')[-1].split('?')[0]
def foot():
    soc = ''.join(f'<a href="{u}" target="_blank" rel="noopener">{n}</a>' for n, u in SOC)
    return f'''<section class="long"><div class="wrap"><div class="lite" data-yt="{LONG['id']}" style="background-image:url({LONG['thumb']})"><span class="play">▶</span><span class="rt">{LONG['runtime']}</span></div>
<div class="ltxt"><div class="kick">{LONG['kicker']}</div><h2 class="h2">{E(LONG['title'])}</h2><p class="sub2">Every case on this board, in one video. Press play to watch it here.</p>
<a class="lk" href="https://youtu.be/{LONG['id']}" target="_blank" rel="noopener">Open on YouTube</a></div></div></section>
<footer><div class="wrap"><div>Independent analysis. Not affiliated with the Premier League or Pro Ref.<br>
Got one wrong? Tell us on socials. Every change goes in the <a href="/method/#corrections">corrections log</a>.</div>
<div class="coffee">No sponsors, no club money. If you value the count: <a class="lk gold" href="{BMC}" target="_blank" rel="noopener">&#9749; Buy me a coffee</a></div><div class="soc">{soc}<button class="whistle" type="button" aria-label="?"><svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="M4 14h13l9-4v8.5A7.5 7.5 0 1 1 12 21.5"/><circle cx="12" cy="21" r="2.2" fill="currentColor"/><path d="M17 10V7"/></svg></button></div></div></footer>
<div class="egg" role="dialog" aria-label="Race to the VAR d'Or leader"><img src="/assets/img/trophy.webp" alt="">
<div class="bv"><s>BALLON</s> VAR D'OR</div><div class="nm">CURRENTLY HOLDING IT</div><div class="who">{E(LEADER)}</div></div>'''

# ---------- index (tracker)
chips = ''.join(f'<button class="chip" type="button" data-f="{k}" aria-pressed="false">{E(v)}</button>' for k, v in D['trends'].items())
excused = sum(c['outcome'] == 'excused' for c in C); agrees = sum(c['outcome'] == 'agrees' for c in C)
idx = head('VAR Error Tracker 26/27 · Every Premier League VAR error | WhistleBlwrs',
           f"Every Premier League VAR error of 2026/27, logged as it happens. {len(C)} so far, each with the footage, the law and the panel's vote.", '/', '/assets/og/home.jpg')
idx += top('tracker') + f'''<main class="wrap">
<section class="hero"><div><div class="kick"><span class="pl">PREMIER LEAGUE <em>26/27</em></span> VAR ERROR TRACKER</div>
<h1>Every VAR error.<br><span>Logged as it happens.</span></h1>
<p class="lede">{len(C)} so far. Each one with the footage, the law and what the Premier League's own panel said. You judge.</p>
<div class="btns"><a class="btn p" href="#board">See the board</a><a class="btn" href="/method/">How we log</a></div></div>
<div class="bigcount"><div class="n">{len(C)}</div><div class="l">VAR ERRORS · GW1–{ST['logged_to']}</div></div></section>
<div class="tabs" role="tablist"><button data-t="board" role="tab">The board</button><button data-t="league" role="tab">Justice League</button>
<button data-t="race" role="tab">Race to the VAR d'Or</button><button data-t="wte" role="tab" title="The panel said the ref was wrong. Then excused the VAR error.">Wrong. Then excused.</button></div>
<section class="tab" id="board"><div class="filters"><button class="chip" type="button" data-f="all" aria-pressed="true">All</button>{chips}
<select id="club" aria-label="Filter by club"><option value="all">All clubs</option></select>
<select id="var" aria-label="Filter by VAR"><option value="all">All VARs</option></select>
<select id="panel" aria-label="Filter by panel ruling"><option value="all">Any panel ruling</option></select>
<button class="chip" type="button" id="rc" aria-pressed="false">&#9888; Could change result</button><button class="chip ghost" type="button" id="reset">Reset</button>
<span class="flt-note" id="fnote"></span></div>
<div class="howto"><div class="card demo" aria-hidden="true"><span class="pin"></span><span class="no">023</span><span class="fx">ARS 2–2 MCI</span><span class="vr">VAR · England</span><span class="bd gold">Panel: pending</span></div>
<ol><li><b>Case number</b> in the order we logged them</li><li><b>The match</b> and final score</li><li><b>The VAR</b> on the day</li><li><b>What the Premier League's panel said</b> (colour key below the board)</li></ol>
<p>Hover over a card for a preview. Click it for the full case: footage, the law, the panel's vote and our verdict.</p></div>
<div class="scroller"><div class="cork" id="cork"><div class="lawtag">IFAB LAW 12</div><div class="cols" id="cols"></div>
<div class="boardfoot"><div class="k"><span><i class="sw" style="background:var(--kmi)"></i>Panel: VAR error</span><span><i class="sw" style="background:var(--red)"></i>Panel: ref wrong / overturned</span>
<span><i class="sw" style="background:#6a5d50"></i>Panel disagrees / not listed</span><span><i class="sw" style="background:var(--gold)"></i>Pending</span><span>&#9888; = could have changed a result</span><span>Gold glow = linked case</span></div>
<div class="n">{len(C)}</div></div></div></div>
<div class="pop" id="pop" role="tooltip" hidden></div></section>
<section class="tab" id="league"><div class="two"><div><h2 class="h2">Who VAR has <span>helped</span>. And hurt.</h2>
<p class="sub2">+1 for every VAR error in a club's favour, −1 for every one against.</p><div class="lg" id="lgx"></div></div>
<aside class="prev" id="lgprev"><p class="prevhint">Hover over a club to see its cases.<br>Click to see them on the board.</p></aside></div></section>
<section class="tab" id="race"><div class="two"><div><h2 class="h2">Race to the <span>VAR d'Or</span></h2>
<p class="sub2">VAR errors as the VAR on the day. Tie-break: errors that could have changed a result.</p><div class="race" id="racex"></div></div>
<aside class="prev" id="raceprev"><div class="prevdef" style="text-align:center"><img src="/assets/img/trophy.webp" alt="The VAR d'Or trophy" style="max-height:380px;filter:drop-shadow(0 10px 30px rgba(212,167,44,.25))"><p class="prevhint">Hover over a VAR to see their cases.</p></div></aside></div></section>
<section class="tab" id="wte"><p class="hint">The panel said the ref was wrong. Then excused the VAR error.</p><div class="wte-intro"><div class="big">Wrong. <span>Then excused.</span></div>
<p>In six cases this season, the Premier League's own panel ruled the referee got it wrong, then ruled VAR was right to do nothing.</p>
<p>Their official count of VAR errors is {agrees}. Add the {excused} they admit were wrong and it doubles to {agrees + excused}. They did the hard part, saw it was wrong, then left it off the list. So we're keeping the list for them.</p>
<p>"Not clear and obvious" isn't a standard. It's a loophole.</p></div>
<div class="counter"><div><b>{agrees}</b><span>THEIR VAR ERRORS</span></div><div class="x"><b>+{excused}</b><span>WRONG. THEN EXCUSED.</span></div><div><b>{agrees + excused}</b><span>THE REAL COUNT</span></div></div>
<div class="wl" id="wtex"></div></section>
</main>''' + foot() + '<script>window.DATA=' + json.dumps(D, ensure_ascii=False) + '</script><script src="/assets/app.js"></script></body></html>'
(S/'index.html').write_text(idx)

# ---------- case pages
STAMP = {'agrees': 'PANEL: VAR ERROR', 'excused': 'WRONG. THEN EXCUSED.', 'overturned': 'OVERTURNED', 'other': 'NEVER ASSESSED',
         'nooffence': 'PANEL DISAGREES', 'notlisted': 'NOT LISTED', 'pending': 'PANEL PENDING'}
def quotes(lst):
    return ''.join(f'<div class="q"><blockquote>{E(q["quote"])}</blockquote><cite><b>{E(q["who"])}</b> · {E(q["role"])}{" (reported)" if q.get("reported") else ""}</cite></div>' for q in lst)
def ytthumb(u):
    vid = u.split('/shorts/')[-1] if '/shorts/' in u else u.split('youtu.be/')[-1].split('?')[0]
    return f'https://i.ytimg.com/vi/{vid}/hqdefault.jpg'
def prevnext(k):
    a = C[k-1] if k > 0 else None; z = C[k+1] if k+1 < len(C) else None
    l = f'<a href="/case/{a["id"]}/">← Case {a["id"]} · {E(a["home"])} {a["score"]} {E(a["away"])}</a>' if a else '<span></span>'
    r = f'<a href="/case/{z["id"]}/">Case {z["id"]} · {E(z["home"])} {z["score"]} {E(z["away"])} →</a>' if z else '<span></span>'
    return l + r
for k, c in enumerate(C):
    t = f"Case {c['id']} · {c['home']} {c['score']} {c['away']} · {c['short']} | VAR Error Tracker"
    d = f"GW{c['gw']} · {c['minute']} · On the day: {c['on_day']}. VAR: {c['var']}. Panel: {c['panel']}."
    facts = [('On the day', c['on_day']), ('What went wrong', c['short']), ('VAR', c['var']), ('Referee', c['ref'] or '—'),
             ('AVAR', c['avar'] or '—'), ('The panel said', c['plain']), ('Trend', c['trend_name']), ('Could have changed the result', 'Yes' if c['rc'] else 'No')]
    fh = ''.join(f'<div><span>{E(k)}</span><b>{E(v)}</b></div>' for k, v in facts)
    lk = ''
    if c['short_url']: lk += f'<button class="lk r jump" type="button" data-yt="{ytid(c["short_url"])}" data-start="0">▶ Watch the case</button>'
    if c['review_url']: lk += f'<button class="lk jump" type="button" data-yt="{LONG["id"]}" data-start="{c["review_url"].split("t=")[1]}">▶ In the 10-Week Review · {c["review_ts"]}</button>'
    if c['linked']: lk += f'<a class="lk gold" href="/case/{c["linked"]}/">Linked: case {c["linked"]} →</a>'
    lk += f'<a class="lk" href="/?trend={c["trend"]}#board">{E(c["trend_name"])}</a>'
    vid = c['short_url'] or c['review_url']
    if c['short_url']: pid, pst = ytid(c['short_url']), 0
    else: pid, pst = LONG['id'], int(c['review_url'].split('t=')[1])
    side = f'''<div class="vid lite" id="player" data-yt="{pid}" data-start="{pst}" style="background-image:url({ytthumb(vid)}),url(/assets/og/case-{c['id']}.jpg)"><span class="play">▶</span>
<span class="cap">Watch case {c['id']}</span></div>'''
    if c['official']: side += f'<div class="box off"><div class="bl">THE OFFICIAL LINE</div>{quotes(c["official"])}</div>'
    if c['pundit']: side += f'<div class="box pun"><div class="bl">WHAT THEY SAID</div>{quotes(c["pundit"])}</div>'
    side += f'<button class="lk share" type="button">Share this case</button>'
    side += f'<div class="follow"><b>Every case, as it happens.</b><a class="lk r" href="{YT}" target="_blank" rel="noopener">Follow on YouTube</a></div>'
    date = (c['date'] + ' · ') if c['date'] else ''
    p = head(t, d, f"/case/{c['id']}/", f"/assets/og/case-{c['id']}.jpg") + top('tracker') + f'''<main class="wrap">
<div class="crumb"><a href="/#board">← The board</a> · GW{c['gw']}</div>
<div class="casegrid"><article class="file"><div class="stamp {c['badge_c']}">{STAMP[c['outcome']]}</div>
<div class="tag">CASE FILE · GW{c['gw']}</div><div class="cn">{c['id']}</div>
<div class="fxl">{E(c['home'])} {c['score']} {E(c['away'])}</div><div class="meta">{date}{c['minute']}</div>
<div class="facts">{fh}</div>
<div class="verdict"><div class="vl">THE RECORD</div><p>{E(c['verdict'])}</p></div>
<div class="links" style="margin-top:16px">{lk}</div></article>
<aside class="side">{side}</aside></div>
<nav class="pn">{prevnext(k)}</nav></main>''' + foot() + '<script src="/assets/app.js" defer></script></body></html>'
    out = S/'case'/c['id']; out.mkdir(parents=True, exist_ok=True); (out/'index.html').write_text(p)

# ---------- method
m = head('How we log VAR errors | VAR Error Tracker', 'What counts as a VAR error, and the three sources every case is checked against.', '/method/', '/assets/og/home.jpg')
m += top('method') + f'''<main class="wrap"><div class="prose"><div class="kick"><span class="pl">PREMIER LEAGUE <em>26/27</em></span> HOW WE LOG</div>
<h1 style="font-size:clamp(36px,5vw,60px)">What counts as<br><span>a VAR error</span></h1>
<p>A VAR error isn't a call you didn't like. It's one of two things: a clear mistake VAR should have fixed and didn't, or a decision VAR stepped in on and got wrong.</p>
<h2>How we check every case</h2><ul class="src">
<li><b>1 · The law.</b> IFAB Laws of the Game 2026/27.</li>
<li><b>2 · The panel.</b> The Premier League's Key Match Incidents panel. We show their vote on every case.</li>
<li><b>3 · The footage.</b> Every case links to the clip, so you can see it for yourself.</li></ul>
<h2>Who's on the panel</h2><p>Five people vote on every incident.</p>
<div class="panel5"><span class="pl">PREMIER LEAGUE</span><span class="pr">PRO REF</span><span class="in">INDEPENDENT</span><span class="in">INDEPENDENT</span><span class="in">INDEPENDENT</span></div>
<p>Votes read correct : incorrect. 0:5 means all five called it wrong.</p>
<h2 id="corrections">Corrections</h2><p>Think we got one wrong? Tell us on socials. Every change goes here with the date.</p>
<ul class="src"><li><b>8 Dec</b> Case 022: panel vote added (backed the ref 5:0, VAR 5:0, Round 11).</li>
<li><b>3 Dec</b> Case 016: marked as could have changed a result (penalty decision, Ipswich drew).</li>
<li><b>24 Nov</b> Case 022: red card rescinded by the FA.</li>
<li><b>21 Nov</b> Cases 005 and 007: minutes corrected from match reports.</li></ul>
</div></main>''' + foot() + '<script src="/assets/app.js" defer></script></body></html>'
(S/'method').mkdir(exist_ok=True); (S/'method'/'index.html').write_text(m)
print('built', len(C), 'case pages; leader', LEADER)

# ---------- sitemap, robots, 404, domain
urls = ['/', '/method/'] + [f"/case/{c['id']}/" for c in C]
(S/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{SITE}{p}</loc></url>' for p in urls) + '</urlset>\n')
(S/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
(S/'CNAME').write_text('whistleblwrs.com\n'); (S/'.nojekyll').write_text('')
nf = head('Not found | VAR Error Tracker', 'Page not found.', '/404.html', '/assets/og/home.jpg') + top('') + f'''<main class="wrap"><div class="prose" style="padding:60px 0">
<div class="kick">ERROR 404</div><h1>No case <span>here.</span></h1><p>This page doesn't exist. The board does.</p>
<div class="btns"><a class="btn p" href="/">Back to the board</a></div></div></main>''' + foot() + '<script src="/assets/app.js" defer></script></body></html>'
(S/'404.html').write_text(nf)
print('extras written')
