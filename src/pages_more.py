# Run by build.py (exec, same namespace): club pages, per-VAR pages, gameweek pages, data download, embeddable Justice League.
# AL 9 Dec 2026: club pages (mock approved), per-VAR pages (names only, no photos), GW pages, CSV/JSON + credit line, embed widget.
import csv, io

def mini_card(c, side=''):
    """case card used on club / VAR / GW pages; every card goes to its case page"""
    col = {'for': 'var(--green)', 'ag': 'var(--red)'}.get(side, 'var(--gold)')
    rc = '<span class="rcx">COULD HAVE CHANGED THE RESULT</span>' if c['rc'] else ''
    new = '<span class="newx">NEW</span>' if c.get('new') else ''
    return (f'<a class="cc" href="{c["url"]}" style="border-left-color:{col}"><div class="ct">{new}CASE {c["id"]} · GW{c["gw"]} · {c["minute"]}{rc}</div>'
            f'<div class="cf">{E(c["home"]).upper()} {c["score"]} {E(c["away"]).upper()}</div>'
            f'<div class="cs">{E(c["short"])} <span>· VAR {E(c["var"])}</span></div><div class="cb"><span class="bd {c["badge_c"]}">{E(c["badge"])}</span></div></a>')

def ordinal(n): return str(n) + ('th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th'))

def page(title, desc, path, og, body, on='tracker'):
    out = S/path.strip('/'); out.mkdir(parents=True, exist_ok=True)
    (out/'index.html').write_text(head(title, desc, path, og) + top(on) + f'<main class="wrap">{body}</main>' + foot() + '<script src="/assets/app.js" defer></script></body></html>')
    MORE_URLS.append(path)

def share_btn(label): return f'<button class="lk r share" type="button">{E(label)}</button>'

# ---------- club pages (/var-error-tracker/<club>/)
CLUBS = sorted(D['clubs'])
NET = {n: sum(c['helped'] == n for c in C) - sum(c['hurt'] == n for c in C) for n in CLUBS}
def rank_of(n):
    better = sum(1 for k in CLUBS if NET[k] > NET[n]); tied = sum(1 for k in CLUBS if NET[k] == NET[n])
    return ('joint ' if tied > 1 else '') + ordinal(better + 1)
chips_all = lambda cur: ''.join(f'<a class="cchip{" on" if n == cur else ""}" href="{CLUBURL(n)}">{E(n).upper()}</a>' for n in CLUBS)
assert not any(slugify(n) in ('justice-league', 'var-dor', 'wrong-then-excused', 'var', 'gw') for n in CLUBS)
for n in CLUBS:
    fo = [c for c in C if c['helped'] == n]; ag = [c for c in C if c['hurt'] == n]; rcn = sum(c['rc'] for c in fo + ag); v = NET[n]
    vs = ('+' if v > 0 else '') + str(v).replace('-', '−'); vc = 'p' if v > 0 else 'n' if v < 0 else ''
    none = '<p class="none2">None so far.</p>'
    body = f'''<div class="crumb"><a href="{TR}justice-league/">← Justice League</a></div>
<section class="clubhead"><div><div class="kick">CLUB FILE · PREMIER LEAGUE 26/27</div><h1 class="cname">{E(n).upper()}</h1>
<p class="lede">Every VAR error that's gone for and against {E(n)} this season.</p></div>
<div class="cnet"><b class="{vc}">{vs}</b><span>JUSTICE LEAGUE · {rank_of(n).upper()} OF {len(CLUBS)}</span></div></section>
<div class="cboxes"><div><span>VAR ERRORS IN THEIR FAVOUR</span><b class="p">{len(fo)}</b></div><div><span>VAR ERRORS AGAINST THEM</span><b class="n">{len(ag)}</b></div>
<div><span>COULD HAVE CHANGED A RESULT</span><b class="g">{rcn}</b></div></div>
<div class="ccols"><div><h2 class="h2 n">Against {E(n)} · {len(ag)}</h2>{''.join(mini_card(c, 'ag') for c in ag) or none}</div>
<div><h2 class="h2 p">For {E(n)} · {len(fo)}</h2>{''.join(mini_card(c, 'for') for c in fo) or none}</div></div>
<div class="sharebar">{share_btn("Share " + n + "'s file")}<span class="sub2">Shares this page. The link shows a card with {E(n)}'s numbers.</span>
<a class="lk" href="{TR}?club={slugify(n)}">See them on the board</a></div>
<div class="kick" style="margin:26px 0 10px">SEE ANOTHER CLUB</div><div class="cchips">{chips_all(n)}</div>'''
    page(f"{n} · Every VAR error for and against them, 26/27 | WhistleBlwrs",
         f"{n} in the Justice League: {len(fo)} VAR errors in their favour, {len(ag)} against ({vs}), {rank_of(n)} of {len(CLUBS)}. Every case, with the footage, the law and the panel's vote.",
         CLUBURL(n), f'/assets/og/club-{slugify(n)}.jpg', body)

# ---------- per-VAR pages (/var-error-tracker/var/<name>/), names only, no photos
RACE = sorted(vt.items(), key=lambda x: (-x[1][0], -x[1][1], x[0]))
def var_pos(name):
    e, r = vt[name]; better = sum(1 for k, (e2, r2) in vt.items() if (e2, r2) > (e, r)); tied = sum(1 for k, (e2, r2) in vt.items() if (e2, r2) == (e, r))
    return ('joint ' if tied > 1 else '') + ordinal(better + 1)
for name, (e, r) in RACE:
    cs = [c for c in C if c['var'] == name]
    others = ''.join(f'<a class="cchip{" on" if k == name else ""}" href="{VARURL(k)}">{E(k).upper()}</a>' for k, _ in RACE)
    body = f'''<div class="crumb"><a href="{TR}var-dor/">← Race to the VAR d'Or</a></div>
<section class="clubhead"><div><div class="kick">THE VAR ON THE DAY · PREMIER LEAGUE 26/27</div><h1 class="cname">{E(name).upper()}</h1>
<p class="lede">Every VAR error in our log with {E(name)} as the VAR on the day.</p></div>
<div class="cnet"><b>{e}</b><span>VAR ERROR{"S" if e != 1 else ""} · {var_pos(name).upper()} IN THE RACE</span></div></section>
<div class="cboxes"><div><span>VAR ERRORS</span><b>{e}</b></div><div><span>COULD HAVE CHANGED A RESULT</span><b class="g">{r}</b></div>
<div><span>PANEL AGREES IT WAS A VAR ERROR</span><b class="k">{sum(c["outcome"] == "agrees" for c in cs)}</b></div></div>
<div class="ccol1">{''.join(mini_card(c) for c in cs)}</div>
<div class="sharebar">{share_btn("Share this page")}<a class="lk" href="{TR}?var={slugify(name)}">See them on the board</a></div>
<p class="sub2" style="margin-top:18px">Tie-break in the race: VAR errors that could have changed a result. This page counts the VAR on the day only.</p>
<div class="kick" style="margin:22px 0 10px">EVERY VAR IN THE RACE</div><div class="cchips">{others}</div>'''
    page(f"{name} · VAR errors as the VAR, 26/27 | WhistleBlwrs", f"{name}: {e} VAR error{'s' if e != 1 else ''} as the VAR in 2026/27 ({r} could have changed a result). Every case, with the footage, the law and the panel's vote.",
         VARURL(name), '/assets/og/home.jpg', body)

# ---------- gameweek pages (/var-error-tracker/gw/<n>/)
GWMAX = max([ST['logged_to']] + [c['gw'] for c in C])  # a GW still under review gets a page once a case from it is logged
for g in range(1, GWMAX + 1):
    cs = [c for c in C if c['gw'] == g]
    pn = (f'<a href="{GWURL(g - 1)}">← GW{g - 1}</a>' if g > 1 else '<span></span>') + (f'<a href="{GWURL(g + 1)}">GW{g + 1} →</a>' if g < GWMAX else '<span></span>')
    gl = ''.join(f'<a class="cchip{" on" if k == g else ""}" href="{GWURL(k)}">GW{k}</a>' for k in range(1, GWMAX + 1))
    lst = ''.join(mini_card(c) for c in cs) or '<div class="file" style="max-width:420px"><div class="tag">GW%d</div><p style="margin:8px 0 0">Checked. None logged.</p></div>' % g
    body = f'''<div class="crumb"><a href="{TR}">← The board</a></div>
<section class="clubhead"><div><div class="kick">GAMEWEEK · PREMIER LEAGUE 26/27</div><h1 class="cname">GW{g}</h1>
<p class="lede">Every VAR error in Gameweek {g}.{' Still reviewing this gameweek: more may be added.' if g > ST['logged_to'] else ''}</p></div><div class="cnet"><b>{len(cs)}</b><span>VAR ERROR{"S" if len(cs) != 1 else ""} LOGGED</span></div></section>
<div class="ccol1">{lst}</div><nav class="pn">{pn}</nav><div class="cchips" style="margin-top:18px">{gl}</div>'''
    page(f"GW{g} · Every Premier League VAR error, 26/27 | WhistleBlwrs", f"Every Premier League VAR error in Gameweek {g} of 2026/27: {len(cs)} logged, with the footage, the law and the panel's vote.",
         GWURL(g), '/assets/og/home.jpg', body)

# ---------- data download (no AVARs: hidden for now)
COLS = [('case', 'id'), ('gameweek', 'gw'), ('date', 'date'), ('home', 'home'), ('score', 'score'), ('away', 'away'), ('minute', 'minute'),
        ('on_the_day', 'on_day'), ('what_went_wrong', 'short'), ('referee', 'ref'), ('var', 'var'), ('helped', 'helped'), ('hurt', 'hurt'),
        ('could_have_changed_result', 'rc'), ('pl_panel', 'panel'), ('pl_panel_outcome', 'badge'), ('trend', 'trend_name'), ('case_page', 'url')]
(S/'data').mkdir(exist_ok=True)
buf = io.StringIO(); w = csv.writer(buf); w.writerow([k for k, _ in COLS])
rows = []
for c in C:
    r = {k: (SITE + c[f] if f == 'url' else ('Yes' if c[f] else 'No') if f == 'rc' else c.get(f, '')) for k, f in COLS}; rows.append(r); w.writerow(r.values())
(S/'data/var-errors-2026-27.csv').write_text('# Source: WhistleBlwrs VAR Error Tracker (whistleblwrs.com). Updated ' + ST['updated'] + '\n' + buf.getvalue())
(S/'data/var-errors-2026-27.json').write_text(json.dumps({'source': 'WhistleBlwrs VAR Error Tracker (whistleblwrs.com)', 'updated': ST['updated'], 'logged_to_gw': ST['logged_to'], 'var_errors': rows}, ensure_ascii=False, indent=1))

# ---------- embeddable Justice League (/embed/justice-league/), no nav, links open the club page in a new tab
lg = sorted(CLUBS, key=lambda n: (-NET[n], n)); mx = max(1, max(abs(NET[n]) for n in CLUBS))
rows_html = ''.join(f'<a class="lr" href="{SITE}{CLUBURL(n)}" target="_blank" rel="noopener"><span>{E(n)}</span><span class="neg">' + (f'<i style="width:{-NET[n] / mx * 100:.0f}%"></i>' if NET[n] < 0 else '') +
                    '</span><span class="pos">' + (f'<i style="width:{NET[n] / mx * 100:.0f}%"></i>' if NET[n] > 0 else '') + f'</span><span class="v {"p" if NET[n] > 0 else "n" if NET[n] < 0 else ""}">{("+" if NET[n] > 0 else "") + str(NET[n])}</span></a>' for n in lg)
emb = f'''<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Justice League 26/27 · WhistleBlwrs</title>
<meta name="robots" content="noindex"><link rel="canonical" href="{SITE}{TR}justice-league/"><link rel="stylesheet" href="/assets/style.css"></head><body class="embed">
<div class="eh"><img src="/assets/img/logo_white.png" alt="WhistleBlwrs"><div><b>JUSTICE LEAGUE 26/27</b><span>+1 for every VAR error in a club's favour, −1 against · GW1–{GWMAX}</span></div></div>
<div class="lg">{rows_html}</div><a class="ef" href="{SITE}{TR}justice-league/" target="_blank" rel="noopener">Every case at whistleblwrs.com →</a></body></html>'''
(S/'embed/justice-league').mkdir(parents=True, exist_ok=True); (S/'embed/justice-league/index.html').write_text(emb)
print('extras: clubs', len(CLUBS), '· VARs', len(RACE), '· GWs', GWMAX, '· data + embed')
