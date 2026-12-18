# Static site build: data/cases.json -> site/ (index, case pages, method). GitHub Pages serves site/ as-is.
import json, pathlib, html
ROOT = pathlib.Path(__file__).resolve().parent.parent
S = ROOT/'docs'
D = json.loads((ROOT/'data/cases.json').read_text())
C, ST = D['cases'], D['status']
for _c in C: _c.pop('avar', None)  # AVARs hidden on the site for now (AL, 8 Dec); still logged in the master log
E = html.escape
import re as _re
def slugify(s): return _re.sub(r'[^a-z0-9]+', '-', s.lower().replace('ö','o').replace('é','e')).strip('-')
for _c in C: _c['url'] = f"/case/{_c['id']}-{slugify(_c['home'])}-{slugify(_c['away'])}-{slugify(_c['short'])}/"
URL = {c['id']: c['url'] for c in C}
try:  # case -> its KMI card on /kmi-panel/ (penalty/VAR row first if a case matches several)
    _K = json.loads((ROOT/'data/kmi.json').read_text())['rows']
    KMICARD = {}
    for _x in _K:
        if _x.get('case') and _x['case'] not in KMICARD: KMICARD[_x['case']] = _x
except FileNotFoundError: KMICARD = {}
TR = '/var-error-tracker/'
TABS = [('board', '', 'The board', 'VAR Error Tracker 26/27 · Every Premier League VAR error | WhistleBlwrs', "Every Premier League VAR error of 2026/27, logged as it happens. {n} so far, each with the footage, the law and the panel's vote."),
        ('league', 'justice-league/', 'Justice League', "Justice League 26/27 · Which clubs VAR has helped and hurt | WhistleBlwrs", "Every Premier League club ranked by the VAR errors in their favour and against them, 2026/27."),
        ('race', 'var-dor/', "Race to the VAR d'Or", "Race to the VAR d'Or 26/27 · Most VAR errors by VAR | WhistleBlwrs", "Which Premier League VAR has made the most VAR errors in 2026/27. Every case, named."),
        ('wte', 'wrong-then-excused/', 'Wrong. Then excused.', "Wrong. Then excused. · The VAR errors the panel left off | WhistleBlwrs", "Cases where the Premier League's own panel said the referee was wrong, then excused VAR.")]
SITE = 'https://whistleblwrs.com'
YT = 'https://www.youtube.com/@whistleblwrs'
BMC = 'https://buymeacoffee.com/whistleblwrs'
SOC = [('YouTube', YT), ('Instagram', 'https://www.instagram.com/whistleblwrs'), ('TikTok', 'https://www.tiktok.com/@whistleblwrs'), ('X', 'https://x.com/whistleblwrs_')]

vt = {}
for c in C:
    v = vt.setdefault(c['var'], [0, 0]); v[0] += 1; v[1] += c['rc']
LEADER = sorted(vt.items(), key=lambda x: (-x[1][0], -x[1][1], x[0]))[0][0]
CLUBURL = lambda n: f"{TR}{slugify(n)}/"           # club pages (AL 9 Dec)
VARURL = lambda n: f"{TR}var/{slugify(n)}/"         # per-VAR pages (AL 9 Dec)
GWURL = lambda g: f"{TR}gw/{g}/"                    # gameweek pages
LAST = json.loads((ROOT/'data/last_season.json').read_text())   # 25/26 log, one number only (AL 9 Dec)
LAST_N = LAST['cum'][ST['logged_to'] - 1]
OCOUNT = {k: sum(c['outcome'] == k for c in C) for k in ['agrees', 'excused', 'overturned', 'other', 'nooffence', 'notlisted', 'pending']}
def strip_stats():
    """their count vs ours + last season, same point"""
    dis = OCOUNT['overturned'] + OCOUNT['other'] + OCOUNT['nooffence']
    items = [(OCOUNT['agrees'], "of ours the PL's panel agrees with", TR + '?panel=agrees', 'kmi'),
             (OCOUNT['excused'], 'ref wrong, VAR excused', TR + 'wrong-then-excused/', 'red'), (dis, 'panel disagrees', TR + '?panel=disagrees', 'grey'),
             (OCOUNT['notlisted'], 'not even listed', TR + '?panel=notlisted', 'grey')]
    if OCOUNT['pending']: items.append((OCOUNT['pending'], 'panel pending', TR + '?panel=pending', 'gold'))
    s = ''.join(f'<a class="st {cl}" href="{h}"><b>{n}</b><span>{E(t)}</span></a>' for n, t, h, cl in items)
    s += '<span class="st fvp" id="fvp" hidden></span>'
    last = (f'<div class="lastsz"><span class="k">LAST SEASON, SAME POINT</span><b>{LAST_N}</b><span>VAR errors in our 25/26 log by GW{ST["logged_to"]}. '
            f'This season: <b class="now">{len(C)}</b>.</span><a class="lk gold" href="{YT}" target="_blank" rel="noopener">All {LAST["total"]} from 25/26 · VAR: The Movie, coming soon</a></div>')
    return f'<section class="stats"><div class="strip">{s}</div>{last}</section>'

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

NEWC = [c for c in C if c.get('new')]
def _just():
    EC = [c for c in C if c.get('early')]
    if EC:
        return (f'<a class="m just early" href="{EC[-1]["url"]}"><span class="jl">EARLY CALL:</span> '
                + ' · '.join(f"{c['home']} v {c['away']} {c['minute']}" for c in EC[-2:]) + ' →</a>')
    if not NEWC: return ''
    fx = []
    for c in NEWC:
        f = f"{c['hc']} {c['score']} {c['ac']}"
        if f not in fx: fx.append(f)
    return (f'<a class="m just" href="{NEWC[0]["url"]}"><span class="jl">JUST LOGGED:</span> '
            f'{" + ".join(c["id"] for c in NEWC)} · {" · ".join(fx)} →</a>')
JUST = _just()
def top(on):
    nav = [('Tracker', TR, 'tracker'), ('KMI panel', '/kmi-panel/', 'kmi'), ('How we log', '/how-we-log/', 'method'), ('Corrections', '/how-we-log/#corrections', 'corr')]
    links = ''.join(f'<a href="{h}"{" class=on" if k == on else ""}>{t}</a>' for t, h, k in nav)
    return f'''<div class="live"><div class="wrap"><span><span class="dot"></span><b>LIVE · {('REVIEWING GW'+str(ST['reviewing'])) if ST.get('reviewing') else 'ALL CAUGHT UP'}</b></span>
<span class="m">LOGGED TO GW{ST['logged_to']}</span><span class="m">GW{ST['next_gw']} KICKS OFF IN <b id="cd" data-t="{ST['next_kickoff']}">&nbsp;</b></span><span class="m">PANEL WATCH: {E(ST['panel_watch']).upper()}</span>{JUST}</div></div>
<div class="wrap"><div class="top"><a href="/var-error-tracker/"><img src="/assets/img/logo_white.png" alt="WhistleBlwrs"></a><nav class="nav">{links}</nav>
<details class="menu"><summary aria-label="Menu">&#9776;</summary><nav>{links}<a href="{BMC}" target="_blank" rel="noopener">Buy me a coffee</a></nav></details></div></div>'''

LONG = dict(id='O5_fWOUQRrk', kicker='THE RECORD · 10-WEEK REVIEW', title="All 24 VAR errors so far. Who's top?", runtime='20:23', thumb='/assets/img/review_10wr.jpg')
def ytid(u):
    return u.split('/shorts/')[-1] if '/shorts/' in u else u.split('youtu.be/')[-1].split('?')[0]
def foot():
    soc = ''.join(f'<a href="{u}" target="_blank" rel="noopener">{n}</a>' for n, u in SOC)
    return f'''<section class="inbox"><div class="wrap"><div class="ibx"><div><div class="kick">FREE · EVERY WEEK · BY EMAIL</div><h2 class="h2">Every VAR error. <span>In your inbox.</span></h2>
<p class="sub2">The week's VAR errors, the Justice League, and what the panel said in plain English. One email a week, no spam.</p></div>
<div class="ibf"><iframe src="https://whistleblwrs.substack.com/embed" title="Subscribe to WhistleBlwrs | PL VAR Errors" width="100%" height="300" style="border:0;border-radius:12px;background:#fff" frameborder="0" scrolling="no" loading="lazy"></iframe></div>
<p class="ibn">Sent from <a href="https://whistleblwrs.substack.com" target="_blank" rel="noopener">whistleblwrs.substack.com</a>. Free. Unsubscribe any time.</p></div></div></section>
<section class="long"><div class="wrap"><div class="lite" data-yt="{LONG['id']}" style="background-image:url({LONG['thumb']})"><span class="play">▶</span><span class="rt">{LONG['runtime']}</span></div>
<div class="ltxt"><div class="kick">{LONG['kicker']}</div><h2 class="h2">{E(LONG['title'])}</h2><p class="sub2">Every case on this board, in one video. Press play to watch it here.</p>
<a class="lk" href="https://youtu.be/{LONG['id']}" target="_blank" rel="noopener">Open on YouTube</a></div></div></section>
<footer><div class="wrap"><div>Independent analysis. Not affiliated with the Premier League or Pro Ref.<br>
Got one wrong? Tell us on socials. Every change goes in the <a href="/how-we-log/#corrections">corrections log</a>.</div>
<div class="coffee">No sponsors, no club money. If you value the count: <a class="lk gold" href="{BMC}" target="_blank" rel="noopener">&#9749; Buy me a coffee</a></div><div class="soc">{soc}<button class="whistle" type="button" aria-label="?"><svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="M4 14h13l9-4v8.5A7.5 7.5 0 1 1 12 21.5"/><circle cx="12" cy="21" r="2.2" fill="currentColor"/><path d="M17 10V7"/></svg></button></div></div></footer>
<div class="egg" role="dialog" aria-label="Race to the VAR d'Or leader"><img src="/assets/img/trophy.webp" alt="">
<div class="bv"><s>BALLON</s> VAR D'OR</div><div class="nm">CURRENTLY HOLDING IT</div><div class="who">{E(LEADER)}</div></div>'''

# ---------- index (tracker)
chips = ''.join(f'<button class="chip" type="button" data-f="{k}" aria-pressed="false">{E(v)}</button>' for k, v in D['trends'].items())
excused = sum(c['outcome'] == 'excused' for c in C); agrees = sum(c['outcome'] == 'agrees' for c in C)
def tracker(tab, sub, title, desc):
  tablinks = ''.join(f'<a href="{TR}{s}" data-t="{k}" role="tab" aria-selected="{str(k == tab).lower()}"' + (' title="The panel said the ref was wrong. Then excused the VAR error."' if k == 'wte' else '') + f'>{E(nm)}</a>' for k, s, nm, _, _ in TABS)
  idx = head(title, desc.format(n=len(C)), TR + sub, '/assets/og/league.jpg' if tab == 'league' else '/assets/og/home.jpg').replace('<body>', f'<body data-tab="{tab}">')
  idx += top('tracker') + f'''<main class="wrap">
<section class="hero"><div><div class="kick"><span class="pl">PREMIER LEAGUE <em>26/27</em></span> VAR ERROR TRACKER</div>
<h1>Every VAR error.<br><span>Logged as it happens.</span></h1>
<p class="lede">{len(C)} so far. Each one with the footage, the law and what the Premier League's own panel said. You judge.</p>
<div class="btns"><a class="btn p" href="/var-error-tracker/#cork">See the board</a><a class="btn" href="/how-we-log/">How we log</a></div></div>
<div class="bigcount"><div class="n">{len(C)}</div><div class="l">VAR ERRORS · GW1–{max([ST['logged_to']] + [c['gw'] for c in C])}</div>{f'<a class="plus" href="{NEWC[0]["url"]}">+{len(NEWC)} SINCE GW{ST["new_since"]}</a>' if NEWC else ''}</div></section>
{strip_stats()}
<div class="tabs" role="tablist">{tablinks}</div>
<section class="tab" id="board"><div class="filters"><button class="chip" type="button" data-f="all" aria-pressed="true">All</button>{chips}
<select id="club" aria-label="Filter by club"><option value="all">All clubs</option></select>
<select id="var" aria-label="Filter by VAR"><option value="all">All VARs</option></select>
<select id="panel" aria-label="Filter by panel ruling"><option value="all">Any panel ruling</option></select>
<button class="chip" type="button" id="rc" aria-pressed="false">&#9888; Could change result</button><button class="chip ghost" type="button" id="reset">Reset</button>
<span class="flt-note" id="fnote"></span></div>
<div class="howto"><div class="card demo" aria-hidden="true"><span class="pin"></span><span class="no">{C[-1]['id']}</span><span class="fx">{C[-1]['hc']} {C[-1]['score']} {C[-1]['ac']}</span><span class="vr">VAR · {E(C[-1]['var'].split()[-1])}</span><span class="bd {C[-1]['badge_c']}">{E(C[-1]['badge'])}</span></div>
<ol><li><b>Case number</b> in the order we logged them</li><li><b>The match</b> and final score</li><li><b>The VAR</b> on the day</li><li><b>What the Premier League's panel said</b> (colour key below the board)</li></ol>
<p>Hover over a card for a preview. Click it for the full case: footage, the law, the panel's vote and our verdict.</p></div>
<div class="scroller"><div class="cork" id="cork"><div class="lawtag">IFAB LAW 12</div><div class="cols" id="cols"></div>
<div class="boardfoot"><div class="k"><span><i class="sw" style="background:var(--kmi)"></i>Panel: VAR error</span><span><i class="sw" style="background:var(--red)"></i>Panel: ref wrong / overturned</span>
<span><i class="sw" style="background:#6a5d50"></i>Panel disagrees / not listed</span><span><i class="sw" style="background:var(--gold)"></i>Pending</span><span>&#9888; = could have changed a result</span><span>Gold glow = linked case</span></div>
<div class="n">{len(C)}</div></div></div></div>
<div class="pop" id="pop" role="tooltip" hidden></div></section>
<section class="tab" id="league"><div class="two"><div><h2 class="h2">Who VAR has <span>helped</span>. And hurt.</h2>
<p class="sub2">+1 for every VAR error in a club's favour, −1 for every one against.</p><div class="lg" id="lgx"></div></div>
<aside class="prev" id="lgprev"><p class="prevhint">Hover over a club to see its cases.<br>Click a club to open its club file.</p></aside></div></section>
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
  out = S/TR.strip('/')/sub; out.mkdir(parents=True, exist_ok=True); (out/'index.html').write_text(idx)
for _t in TABS: tracker(_t[0], _t[1], _t[3], _t[4])
def redirect(to, canon=None):
    return f'<!doctype html><meta charset="utf-8"><title>Redirecting…</title><link rel="canonical" href="{SITE}{canon or to}"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={to}"><script>location.replace("{to}"+location.search+location.hash)</script><a href="{to}">Continue</a>'
# root: forwards to the tracker (old #tab links map to the new pages)
(S/'index.html').write_text('<!doctype html><meta charset="utf-8"><title>WhistleBlwrs · VAR Error Tracker</title><link rel="canonical" href="' + SITE + TR + '"><meta http-equiv="refresh" content="0; url=' + TR + '"><script>var m={"#league":"justice-league/","#race":"var-dor/","#wte":"wrong-then-excused/"};location.replace("' + TR + '"+(m[location.hash]||"")+location.search)</script><a href="' + TR + '">VAR Error Tracker</a>')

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
    l = f'<a href="{a["url"]}">← Case {a["id"]} · {E(a["home"])} {a["score"]} {E(a["away"])}</a>' if a else '<span></span>'
    r = f'<a href="{z["url"]}">Case {z["id"]} · {E(z["home"])} {z["score"]} {E(z["away"])} →</a>' if z else '<span></span>'
    return l + r
for k, c in enumerate(C):
    t = f"Case {c['id']} · {c['home']} {c['score']} {c['away']} · {c['short']} | VAR Error Tracker"
    d = f"GW{c['gw']} · {c['minute']} · On the day: {c['on_day']}. VAR: {c['var']}. Panel: {c['panel']}."
    facts = [('On the day', c['on_day']), ('What went wrong', c['short']), ('VAR', c['var']), ('Referee', c['ref'] or '—'),
             ('The panel said', c['plain']), ('Trend', c['trend_name']), ('Could have changed the result', 'Yes' if c['rc'] else 'No')]
    fh = ''.join(f'<div><span>{E(k)}</span><b>' + (f'<a class="ul" href="{VARURL(v)}">{E(v)}</a>' if k == 'VAR' else E(v)) + '</b></div>' for k, v in facts)
    clubl = lambda n: f'<a class="ul club" href="{CLUBURL(n)}">{E(n)}</a>'
    lk = ''
    if c['short_url']: lk += f'<button class="lk r jump" type="button" data-yt="{ytid(c["short_url"])}" data-start="0">▶ Watch the case</button>'
    if c['review_url']: lk += f'<button class="lk jump" type="button" data-yt="{ytid(c["review_url"])}" data-start="{c["review_url"].split("t=")[1]}">▶ In the {E(c.get("review_name") or "10-Week Review")} · {c["review_ts"]}</button>'
    if c['linked']: lk += f'<a class="lk gold" href="{URL[c["linked"]]}">Linked: case {c["linked"]} →</a>'
    if c['id'] in KMICARD: lk += f'<a class="lk kmi" href="/kmi-panel/#{KMICARD[c["id"]]["k"]}">See the panel\'s ruling · R{KMICARD[c["id"]]["round"]} →</a>'
    lk += f'<a class="lk" href="{TR}?trend={c["trend"]}">{E(c["trend_name"])}</a>'
    vid = c['short_url'] or c['review_url']
    if vid:
        if c['short_url']: pid, pst = ytid(c['short_url']), 0
        else: pid, pst = ytid(c['review_url']), int(c['review_url'].split('t=')[1])
        side = f'''<div class="vid lite" id="player" data-yt="{pid}" data-start="{pst}" style="background-image:url({ytthumb(vid)}),url(/assets/og/case-{c['id']}.jpg)"><span class="play">▶</span>
<span class="cap">Watch case {c['id']}</span></div>'''
    else:  # logged without a video (AL, 17 Dec): still + where the breakdown will be
        nv = c.get('novideo') or {}
        side = f'''<figure class="still"><img src="{nv.get('img', f"/assets/og/case-{c['id']}.jpg")}" alt="Case {c['id']}: {E(c['home'])} v {E(c['away'])}, {c['minute']}" loading="lazy">
<figcaption><span class="nvtag{' early' if c.get('early') else ''}">{'EARLY CALL · RECORD COMING' if c.get('early') else 'LOGGED · NO VIDEO'}</span>{('<span class="called">Called ' + E(c['called']) + '</span>') if c.get('early') and c.get('called') else ''}{E(nv.get('note', ''))}</figcaption></figure>'''
        if c.get('early') and nv.get('post'): side += f'<a class="lk r" style="margin-top:10px" href="{nv["post"]}" target="_blank" rel="noopener">See the Early Call →</a>'
    if c['official']: side += f'<div class="box off"><div class="bl">THE OFFICIAL LINE</div>{quotes(c["official"])}</div>'
    if c['pundit']: side += f'<div class="box pun"><div class="bl">WHAT THEY SAID</div>{quotes(c["pundit"])}</div>'
    argue = c['short_url'] or c['review_url'] or YT
    side += f'''<section class="vote" data-case="{c['id']}"><div class="bl">YOUR VERDICT</div>
<h3>{'Agree with our early call?' if c.get('early') else 'Was this a VAR error?'}</h3>
<div class="vbtns"><button type="button" class="vb yes" data-v="yes">VAR error</button><button type="button" class="vb no" data-v="no">Not an error</button></div>
<div class="vcard" hidden></div>
<div class="vres" hidden><div class="three"><div><span>FANS</span><b class="fans">–</b><i class="fansn"></i></div>
<div><span>THE PANEL</span><b class="pan">{E(c['plain'].split('.')[0])}</b></div><div><span>THE RECORD</span><b class="rec">VAR error</b></div></div>
<div class="vafter"><a class="lk r" href="{YT}?sub_confirmation=1" target="_blank" rel="noopener">Subscribe for every case</a>
<a class="lk" href="{argue}" target="_blank" rel="noopener">Argue it out on YouTube</a></div></div>
<p class="vnote">One vote per person. Bot-checked. <a href="/how-we-log/#fan-votes">How fan votes work</a></p></section>'''
    side += f'<button class="lk share" type="button">Share this case</button>'
    side += f'<div class="follow"><b>Every case, as it happens.</b><a class="lk r" href="{YT}" target="_blank" rel="noopener">Follow on YouTube</a></div>'
    date = (c['date'] + ' · ') if c['date'] else ''
    p = head(t, d, c['url'], f"/assets/og/case-{c['id']}.jpg") + top('tracker') + f'''<main class="wrap">
<div class="crumb"><a href="/var-error-tracker/">← The board</a> · <a href="{GWURL(c['gw'])}">GW{c['gw']}</a></div>
<div class="casegrid"><article class="file"><div class="stamp {c['badge_c']}">{c.get('stamp') or STAMP[c['outcome']]}</div>
<div class="tag">CASE FILE · GW{c['gw']}</div><div class="cn">{c['id']}</div>
<div class="fxl">{clubl(c['home'])} {c['score']} {clubl(c['away'])}<span class="cliptip" hidden>Tap a club to see every VAR error for and against them</span></div><div class="meta">{date}{c['minute']}</div>
<div class="facts">{fh}</div>
<div class="verdict"><div class="vl">THE RECORD</div><p>{E(c['verdict'])}</p></div>
<div class="links" style="margin-top:16px">{lk}</div></article>
<aside class="side">{side}</aside></div>
<nav class="pn">{prevnext(k)}</nav></main>''' + foot() + '<script src="/assets/app.js" defer></script></body></html>'
    out = S/c['url'].strip('/'); out.mkdir(parents=True, exist_ok=True); (out/'index.html').write_text(p)
    old = S/'case'/c['id']; old.mkdir(parents=True, exist_ok=True); (old/'index.html').write_text(redirect(c['url']))

# ---------- method

def sayform():
    clubs=sorted(D['clubs']); o=lambda xs:''.join(f'<option>{E(x)}</option>' for x in xs)
    gws=''.join(f'<option value="{g}">GW{g}</option>' for g in range(ST.get('reviewing') or ST['logged_to'],0,-1))
    cases=''.join(f'<option value="{c["id"]}">{c["id"]} · {E(c["home"])} v {E(c["away"])} · {E(c["short"])}</option>' for c in C)
    what=o(['Penalty','Handball','Offside','Red card','Goal','Other'])
    return f'''<div class="bl">HAVE YOUR SAY</div><p>Think we got one wrong, or missed one? Tell us. Every message is read before anything changes on the site. Messages come to WhistleBlwrs by email and are never published.</p>
<label>What's it about?<select name="kind" id="kind"><option value="missed">You missed a VAR error</option><option value="wrong">You got a case wrong</option><option value="other">Something else</option></select></label>
<div class="grp" data-k="missed"><div class="row3"><label>Gameweek<select name="gw" required><option value="">Pick</option>{gws}</select></label>
<label>Home team<select name="home" required><option value="">Pick</option>{o(clubs)}</select></label>
<label>Away team<select name="away" required><option value="">Pick</option>{o(clubs)}</select></label></div>
<div class="row2"><label>Minute<input name="minute" required maxlength="5" inputmode="numeric" placeholder="63 or 90+4" pattern="[0-9]{{1,3}}(\\+[0-9]{{1,2}})?"></label>
<label>What happened<select name="what" required><option value="">Pick</option>{what}</select></label></div>
<label>Why it's a VAR error<textarea name="why" rows="3" required minlength="10" placeholder="What did VAR miss or get wrong?"></textarea></label>
<label>Clip link (optional)<input name="clip" type="url" placeholder="YouTube, X or TikTok link"></label></div>
<div class="grp" data-k="wrong" hidden><label>Which case<select name="case" required><option value="">Pick a case</option>{cases}</select></label>
<label>Why<textarea name="why2" rows="3" required minlength="10" placeholder="What should we look at again, and why?"></textarea></label></div>
<div class="grp" data-k="other" hidden><label>Your message<textarea name="msg" rows="4" required minlength="5"></textarea></label></div>
<label>Your handle (optional)<input name="who" placeholder="@yourname"></label>
<input class="hp" name="botcheck" tabindex="-1" autocomplete="off" aria-hidden="true">
<div class="sbar"><button class="lk r" type="submit" disabled>Send</button><span class="need"></span></div><p class="sent" hidden>Got it, thanks. Every message is read.</p>'''

m = head('How we log VAR errors | VAR Error Tracker', 'What counts as a VAR error, and the three sources every case is checked against.', '/how-we-log/', '/assets/og/home.jpg')
m += top('method') + f'''<main class="wrap"><div class="prose"><div class="kick"><span class="pl">PREMIER LEAGUE <em>26/27</em></span> HOW WE LOG</div>
<h1 style="font-size:clamp(36px,5vw,60px)">What counts as<br><span>a VAR error</span></h1>
<p>A VAR error isn't a call you didn't like. It's one of two things: a clear mistake VAR should have fixed and didn't, or a decision VAR stepped in on and got wrong.</p>
<h2>How we check every case</h2><ul class="src">
<li><b>1 · The law.</b> IFAB Laws of the Game 2026/27.</li>
<li><b>2 · The panel.</b> The Premier League's Key Match Incidents panel. We show their vote on every case.</li>
<li><b>3 · The footage.</b> Every case links to the clip, so you can see it for yourself.</li></ul>
<h2 id="no-video">Logged, no video</h2><p>Now and then we miss one in our weekly sweep and only catch it later. When that happens it still goes in the log, with the same checks, but without its own video. It's marked <b>LOGGED · NO VIDEO</b> and gets its full breakdown in our next review.</p>
<h2>Who's on the panel</h2><p>Five people vote on every incident.</p>
<div class="panel5"><span class="pl">PREMIER LEAGUE</span><span class="pr">PRO REF</span><span class="in">INDEPENDENT</span><span class="in">INDEPENDENT</span><span class="in">INDEPENDENT</span></div>
<p>Votes read correct : incorrect. 0:5 means all five called it wrong.</p>
<h2 id="fan-votes">How fan votes work</h2><p>Every case page asks you one question: was this a VAR error? You can vote once per case. Each vote is bot-checked, and sudden bursts of votes are ignored. We store only the case, the vote and the time, plus a scrambled code to stop repeat votes. No names, no emails, no cookies. Fan results show once a case has 25 votes. It's the fans' verdict, shown next to the panel's, never an official number.</p>
<h2 id="data">Use our data</h2><p>Writing about VAR? Running a fan site? Use the log. Every case, the VAR on the day, who it helped and hurt, and the panel's vote, in one file.</p>
<div class="links"><a class="lk r" href="/data/var-errors-2026-27.csv" download>Download the CSV ({len(C)} VAR errors)</a><a class="lk" href="/data/var-errors-2026-27.json" download>JSON</a></div>
<p class="credit">Credit: <b>"Source: WhistleBlwrs VAR Error Tracker (whistleblwrs.com)"</b>, with a link back. Updated every time a case goes up.</p>
<h2 id="embed">Put the table on your site</h2><p>The Justice League, live. It updates on your page every time a case goes up. Copy this:</p>
<pre class="code" id="embedcode">&lt;iframe src="{SITE}/embed/justice-league/" title="Justice League 26/27 · WhistleBlwrs" width="100%" height="760" style="border:0;max-width:520px" loading="lazy"&gt;&lt;/iframe&gt;</pre>
<button class="lk copy" type="button" data-copy="embedcode">Copy the code</button> <a class="lk" href="/embed/justice-league/" target="_blank" rel="noopener">Preview</a>
<h2 id="corrections">Corrections</h2><p>Every change goes here with the date.</p>
<form class="say" id="say" novalidate>''' + sayform() + f'''</form>
<ul class="src"><li><b>17 Dec</b> Case 028 added (Man United v Brentford, GW12, Yoro on Schade). We missed it in our GW12 sweep. The panel called it a VAR error 5:0 on 9 Dec.</li>
<li><b>8 Dec</b> Case 022: panel vote added (backed the ref 5:0, VAR 5:0, Round 11).</li>
<li><b>3 Dec</b> Case 016: marked as could have changed a result (penalty decision, Ipswich drew).</li>
<li><b>24 Nov</b> Case 022: red card rescinded by the FA.</li>
<li><b>21 Nov</b> Cases 005 and 007: minutes corrected from match reports.</li></ul>
</div></main>''' + foot() + '<script src="/assets/app.js" defer></script></body></html>'
(S/'how-we-log').mkdir(exist_ok=True); (S/'how-we-log'/'index.html').write_text(m)
(S/'method').mkdir(exist_ok=True); (S/'method'/'index.html').write_text(redirect('/how-we-log/'))
print('built', len(C), 'case pages; leader', LEADER)

# ---------- club pages, VAR pages, gameweek pages, data download, embed (AL 9 Dec)
MORE_URLS = []
exec(open(ROOT/'src/pages_more.py').read())
exec(open(ROOT/'src/pages_kmi.py').read())

# ---------- sitemap, robots, 404, domain
urls = [TR + t[1] for t in TABS] + ['/how-we-log/'] + [c['url'] for c in C] + MORE_URLS
(S/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{SITE}{p}</loc></url>' for p in urls) + '</urlset>\n')
(S/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
(S/'CNAME').write_text('whistleblwrs.com\n'); (S/'.nojekyll').write_text('')
nf = head('Not found | VAR Error Tracker', 'Page not found.', '/404.html', '/assets/og/home.jpg') + top('') + f'''<main class="wrap"><div class="prose" style="padding:60px 0">
<div class="kick">ERROR 404</div><h1>No case <span>here.</span></h1><p>This page doesn't exist. The board does.</p>
<div class="btns"><a class="btn p" href="/var-error-tracker/">Back to the board</a></div></div></main>''' + foot() + '<script src="/assets/app.js" defer></script></body></html>'
(S/'404.html').write_text(nf)
print('extras written')
