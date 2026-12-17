# Run by build.py (exec, same namespace): /kmi-panel/ = every KMI panel ruling 26/27 vs our log (A, 17 Dec 2026, draft).
# Facts only from the PL's KMI PDFs (round, fixture, descriptor, time, votes, outcomes). No panel commentary text on our site; the PDF is linked.
K = json.loads((ROOT/'data/kmi.json').read_text())
KR, KPDF = K['rows'], {int(k): v for k, v in K['pdfs'].items()}
CB = {c['id']: c for c in C}
KMI_PATH = '/kmi-panel/'
def kv(v, agree=True):
    # votes are (said right, said wrong); show how many of the 5 back the label next to it
    if not v: return ''
    n = v[0] if agree else v[1]
    return f'({n} OF {v[0] + v[1]})'
def kmin(x):
    a, b = x['min'] or (0, 0)
    return f"{a}+{b}'" if b else f"{a}'"
def on_pill(x):
    v = kv(x['on_v'], x['on_ok'])
    return f'<span class="kp {"ok" if x["on_ok"] else "no"}">ON-FIELD CALL: {"RIGHT" if x["on_ok"] else "WRONG"} {v}</span>'
def var_pill(x):
    v = kv(x['var_v'], x['var_ok'] is not False)
    if x['var_ok'] is None: return '<span class="kp na">VAR: NOT A VAR MATTER</span>'
    if x['overturn'] == 'Y':
        return f'<span class="kp {"ok" if x["var_ok"] else "no"}">VAR STEPPED IN: {"RIGHT" if x["var_ok"] else "WRONG"} {v}</span>'
    if x['var_ok'] is False: return f'<span class="kp no">VAR SHOULD HAVE STEPPED IN {v}</span>'
    if not x['on_ok']: return f'<span class="kp ex">VAR STAYED OUT: EXCUSED {v}</span>'
    return f'<span class="kp ok">VAR STAYED OUT: RIGHT {v}</span>'
OURS = {'agrees': ('kmi', 'Panel agrees it was a VAR error'), 'excused': ('red', 'Panel: ref wrong, VAR excused. We say VAR error'),
        'nooffence': ('grey', 'Panel backed the call. We say VAR error'), 'overturned': ('grey', 'Panel backed it. FA overturned it'),
        'other': ('grey', 'Panel judged it differently. We say VAR error')}
# rulings we looked at and decided on (master log §6), or cases still being built
NOTES = {(12, 'Arsenal', 'Challenge by Gabriel'): ('gold', 'PANEL SAYS VAR ERROR · WE LOOKED, NOT LOGGED: NORMAL GRAPPLING, NOT CLEAR AND OBVIOUS')}
def tag(x):
    if x['case']:
        c = CB[x['case']]; cl, t = OURS.get(c['outcome'], ('grey', ''))
        if c['id'] == '026': t = 'Panel: yellow, not red. We say red'
        return f'<a class="ktag {cl}" href="{c["url"]}">IN OUR LOG · CASE {c["id"]} · {E(t)} →</a>', 'ours'
    for (rd, h, d), (cl, t) in NOTES.items():
        if x['round'] == rd and x['home'] == h and d in x['desc']: return f'<a class="ktag {cl}" href="/panel-says-yes/#{x["k"]}">{E(t)} →</a>', 'gap' if x['var_ok'] is False else 'note'
    if x['var_ok'] is False: return '<span class="ktag red">PANEL SAYS VAR ERROR · NOT IN OUR LOG</span>', 'gap'
    if not x['on_ok'] and x['overturn'] == 'N' and x['var_ok']: return '<span class="ktag gold">REF WRONG, VAR EXCUSED · NOT IN OUR LOG</span>', 'exc'
    return '', ''
def kcard(x):
    t, kind = tag(x)
    clubs = f'{slugify(x["home"])} {slugify(x["away"])}'
    flags = ' '.join(f for f, on in [('var-err', x['var_ok'] is False), ('ref-wrong', not x['on_ok']), ('ours', bool(x['case'])), ('exc', kind == 'exc')] if on)
    return (f'<div class="kc" id="{x["k"]}" data-r="{x["round"]}" data-c="{clubs}" data-f="{flags}">'
            f'<div class="kt">R{x["round"]} · {E(x["home"]).upper()} v {E(x["away"]).upper()} · {kmin(x)}</div>'
            f'<div class="kd">{E(x["desc"])}</div><div class="kps">{on_pill(x)}{var_pill(x)}</div>{t}</div>')
pv = sum(x['var_ok'] is False for x in KR); agreed = sum(c['outcome'] == 'agrees' for c in C)
exc_ours = sum(c['outcome'] == 'excused' for c in C); exc_not = sum(1 for x in KR if not x['case'] and not x['on_ok'] and x['overturn'] == 'N' and x['var_ok'])
ROUNDS = K['rounds']; MISSING = [r for r in range(1, max(ROUNDS) + 1) if r not in ROUNDS]
rsec = ''
for r in sorted(ROUNDS, reverse=True):
    xs = [x for x in KR if x['round'] == r]
    src = f'<a class="lk" href="{KPDF[r]}" target="_blank" rel="noopener">The panel\'s PDF →</a>' if r in KPDF else ''
    rsec += (f'<section class="kr" data-r="{r}"><div class="krh"><h2>ROUND {r}</h2><span>{len(xs)} rulings · '
             f'{sum(x["var_ok"] is False for x in xs)} VAR error{"s" if sum(x["var_ok"] is False for x in xs) != 1 else ""} by the panel\'s count</span>{src}</div>'
             f'<div class="kgrid">{"".join(kcard(x) for x in xs)}</div></section>')
miss = (f'<p class="sub2">Rounds {", ".join(map(str, MISSING))} still to add. Coming shortly.</p>' if MISSING else '')
rchips = '<button class="cchip on" data-kr="all">ALL ROUNDS</button>' + ''.join(f'<button class="cchip" data-kr="{r}">R{r}</button>' for r in sorted(ROUNDS))
cl_opts = '<option value="">Every club</option>' + ''.join(f'<option value="{slugify(n)}">{E(n)}</option>' for n in CLUBS)
body = f'''<div class="crumb"><a href="{TR}">← The tracker</a></div>
<section class="clubhead"><div><div class="kick">PREMIER LEAGUE KEY MATCH INCIDENTS PANEL · 2026/27</div><h1 class="cname">KMI PANEL VS OUR LOG</h1>
<p class="lede">Every ruling the Premier League's own panel has published this season, round by round and club by club, in plain English. Next to each one: whether it's in our VAR error log, and where we agree.</p></div>
<div class="cnet"><b>{pv}</b><span>VAR ERRORS BY THE PANEL'S COUNT</span></div></section>
<div class="cboxes k4"><div><span>VAR ERRORS IN OUR LOG</span><b class="g">{len(C)}</b></div><div><span>THE PANEL AGREES ON</span><b class="k">{agreed}</b></div>
<div><span>REF WRONG, VAR EXCUSED (IN OUR LOG)</span><b class="n">{exc_ours}</b></div>
<div><span>PANEL VAR ERRORS NOT IN OUR LOG</span><b>{sum(1 for x in KR if x['var_ok'] is False and not x['case'])}</b></div></div>
<div class="kfil"><div class="cchips">{rchips}</div>
<div class="kfrow"><select id="kclub" aria-label="Club">{cl_opts}</select>
<button class="cchip" data-kf="var-err">PANEL: VAR ERROR</button><button class="cchip" data-kf="ref-wrong">REF WRONG</button>
<button class="cchip" data-kf="ours">IN OUR LOG</button><button class="cchip" data-kf="exc">EXCUSED, NOT IN OUR LOG</button></div>
<p class="sub2" id="kcount"></p></div>
{miss}{rsec}
<section class="file" style="margin-top:26px"><div class="tag">HOW TO READ IT</div>
<p><b>On-field call</b>: did the panel think the referee got it right? <b>VAR</b>: did VAR step in, and was that right? The number in brackets is how many of the panel's five back that call.</p>
<p><b>Excused</b> means the panel said the referee was wrong but VAR was right not to step in ("not a clear and obvious error"). We log those as VAR errors when the footage shows a clear and obvious error.</p>
<p>The panel is 5 people: 1 Premier League, 1 Pro Ref, 3 independent (ex-players/managers). Source: Premier League Key Match Incidents panel, published each round. We show the facts and the votes; for the panel's own wording, open their PDF. Independent analysis, not affiliated with the Premier League or Pro Ref.</p>
<p><a class="lk" href="/how-we-log/">How we log VAR errors →</a> <a class="lk" href="{TR}wrong-then-excused/">Wrong. Then excused. →</a> <a class="lk" href="/panel-says-yes/">The panel says yes. I say no. →</a></p></section>
<script>(function(){{var r='all',c='',f=new Set();var cards=[].slice.call(document.querySelectorAll('.kc')),secs=[].slice.call(document.querySelectorAll('.kr'));
function go(){{var n=0;cards.forEach(function(k){{var ok=(r==='all'||k.dataset.r===r)&&(!c||(' '+k.dataset.c+' ').indexOf(' '+c+' ')>-1);f.forEach(function(x){{if((' '+k.dataset.f+' ').indexOf(' '+x+' ')<0)ok=false}});k.hidden=!ok;if(ok)n++}});
secs.forEach(function(s){{s.hidden=!s.querySelector('.kc:not([hidden])')}});document.getElementById('kcount').textContent=n+' ruling'+(n===1?'':'s')+' shown'}}
document.querySelectorAll('[data-kr]').forEach(function(b){{b.onclick=function(){{r=b.dataset.kr;document.querySelectorAll('[data-kr]').forEach(function(x){{x.classList.toggle('on',x===b)}});go()}}}});
document.querySelectorAll('[data-kf]').forEach(function(b){{b.onclick=function(){{var k=b.dataset.kf;if(f.has(k))f.delete(k);else f.add(k);b.classList.toggle('on');go()}}}});
document.getElementById('kclub').onchange=function(e){{c=e.target.value;go()}};go()}})();</script>'''
page("KMI Panel vs Our Log 2026/27 · Every Key Match Incidents Ruling, Round by Round | WhistleBlwrs",
     f"Every Premier League KMI panel ruling of 2026/27 in plain English, by round and club, with the votes, and how each compares with our VAR error log ({pv} VAR errors by the panel's count, {len(C)} in ours).",
     KMI_PATH, '/assets/og/home.jpg', body, on='kmi')

# ---------- /panel-says-yes/ : panel called a VAR error, we looked and didn't log it (master log §6)
NL = json.load(open(ROOT/'data/not_logged.json'))
def nlcard(n):
    vid = f'<p><a class="lk r" href="{E(n["video"])}" target="_blank" rel="noopener">Watch why →</a></p>' if n.get('video') else ''
    return (f'<section class="file" id="{n["k"]}" style="margin-top:22px"><div class="tag">GW{n["gw"]} · {E(n["date"]).upper()} · {n["minute"]}</div>'
            f'<h2 style="margin:6px 0 4px">{E(n["home"])} {E(n["score"])} {E(n["away"])}</h2><p><b>{E(n["incident"])}</b></p>'
            f'<p><b>The panel says:</b> {E(n["panel"])}</p><p><b>I say:</b> {E(n["why"])}</p>{vid}'
            f'<p><a class="lk kmi" href="{KMI_PATH}#{n["k"]}">See the panel\'s ruling · R{n["k"].split("-")[0][1:]} →</a></p></section>')
nl_body = f'''<div class="crumb"><a href="{KMI_PATH}">← KMI panel vs our log</a></div>
<section class="clubhead"><div><div class="kick">PREMIER LEAGUE KEY MATCH INCIDENTS PANEL · 2026/27</div><h1 class="cname">THE PANEL SAYS YES. I SAY NO.</h1>
<p class="lede" style="margin-top:18px">The other side of <a href="{TR}wrong-then-excused/">Wrong. Then excused.</a> These are the calls where the Premier League's own panel said VAR got it wrong, and I looked and didn't log it. Same standard both ways: if it's not a clear and obvious error, it doesn't go in.</p></div>
<div class="cnet"><b>{len(NL)}</b><span>PANEL VAR ERRORS I DIDN'T LOG</span></div></section>
{''.join(nlcard(n) for n in NL)}
<p style="margin-top:22px"><a class="lk" href="/how-we-log/">How we log VAR errors →</a> <a class="lk" href="{TR}wrong-then-excused/">Wrong. Then excused. →</a></p>'''
page("The Panel Says Yes. I Say No. · KMI Panel VAR Errors Not Logged 2026/27 | WhistleBlwrs",
     "The Premier League KMI panel's VAR errors of 2026/27 that we looked at and didn't log, and why. The same standard both ways.",
     '/panel-says-yes/', '/assets/og/home.jpg', nl_body, on='kmi')
