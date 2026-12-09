# Renders link-preview images (site/assets/og) and review stills (out/) with Playwright against a local server.
import json, pathlib, subprocess, sys, time, html
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent
S, OUT = ROOT/'docs', ROOT/'out'
(S/'assets/og').mkdir(parents=True, exist_ok=True); OUT.mkdir(exist_ok=True)
D = json.loads((ROOT/'data/cases.json').read_text()); E = html.escape

# favicon from the trophy
im = Image.open(S/'assets/img/trophy.webp'); sq = Image.new('RGBA', (max(im.size),)*2, (0, 0, 0, 0))
sq.paste(im, ((sq.width-im.width)//2, 0), im); sq.resize((64, 64), Image.LANCZOS).save(S/'assets/img/favicon.png')

BADGE = {'kmi': '#2f6fdb', 'red': '#c8102e', 'grey': '#6a5d50', 'gold': '#d4a72c'}
def og_case(c):
    return f'''<div class="og"><div class="cardx"><span class="pin"></span><div class="t">CASE FILE · GW{c['gw']} · {c['minute']}</div>
<div class="no">{c['id']}</div><div class="fx">{E(c['home'])} {c['score']} {E(c['away'])}</div><div class="w">{E(c['short'])}</div>
<div class="v">VAR · {E(c['var'])}</div><div class="bd" style="background:{BADGE[c['badge_c']]};color:{'#1d1510' if c['badge_c']=='gold' else '#fff'}">{E(c['badge'])}</div></div>
<div class="r"><div class="pl">PREMIER LEAGUE <em>26/27</em></div><div class="h">VAR ERROR<br><span>TRACKER</span></div>
<div class="s">The footage. The law.<br>The panel's vote.</div><img src="/assets/img/logo_white.png"></div></div>'''
def og_home():
    return f'''<div class="og"><img class="tr" src="/assets/img/trophy.webp"><div class="r" style="left:470px">
<div class="pl">PREMIER LEAGUE <em>26/27</em></div><div class="h">EVERY VAR<br><span>ERROR.</span></div>
<div class="s">{len(D['cases'])} logged so far. You judge.</div><img src="/assets/img/logo_white.png"></div></div>'''
CSS = '''<meta charset="utf-8"><link rel="stylesheet" href="/assets/style.css"><style>body{margin:0;width:1200px;height:630px;overflow:hidden}
.og{position:relative;width:1200px;height:630px;background:radial-gradient(circle at 30% 45%,#3a2c20,#121010 62%);overflow:hidden}
.cardx{position:absolute;left:70px;top:70px;width:500px;height:490px;background:#f2ead8;border:3px solid #d4a72c;border-radius:22px;padding:34px 34px 0;transform:rotate(-2.2deg);box-shadow:0 14px 30px rgba(0,0,0,.55);color:#1d1510;overflow:hidden}
.cardx .pin{position:absolute;top:14px;left:50%;width:20px;height:20px;margin-left:-10px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#ff6a6a,#9b0b1c)}
.cardx .t{font:400 24px/1 Bebas;letter-spacing:2px;color:#7a6650;margin-top:8px}.cardx .no{font:400 120px/1 Anton;color:#8f0d1f;margin-top:6px}
.cardx .fx{font:400 46px/1 Bebas;letter-spacing:1px}.cardx .w{font:600 26px/1.2 InterL;margin-top:8px}.cardx .v{font:600 20px/1 InterL;color:#5c4c3c;margin-top:12px}
.cardx .bd{position:absolute;left:0;right:0;bottom:0;padding:16px 34px 13px;font:400 32px/1 Bebas;letter-spacing:1px}
.r{position:absolute;left:640px;top:96px;right:60px}.r .pl{display:inline-block;background:#3d195b;color:#fff;font:400 26px/1 Bebas;letter-spacing:2px;padding:8px 14px 6px;border-radius:999px}.r .pl em{font-style:normal;color:#00ff85}
.r .h{font:400 92px/.95 Anton;color:#efe8da;margin-top:20px}.r .h span{color:#c8102e}.r .s{font:400 34px/1.15 Bebas;letter-spacing:1px;color:#a99c88;margin-top:18px}
.r img{height:52px;margin-top:26px;display:block}.tr{position:absolute;left:90px;top:40px;height:550px;filter:drop-shadow(0 10px 40px rgba(212,167,44,.4))}</style>'''
# ---- club + league share cards (AL 9 Dec): og for club pages + Justice League, and post-ready 1080x1350 cards in out/share/
import re as _re
slug = lambda s: _re.sub(r'[^a-z0-9]+', '-', s.lower().replace('ö','o').replace('é','e')).strip('-')
CL = sorted(D['clubs']); NET = {n: sum(c['helped'] == n for c in D['cases']) - sum(c['hurt'] == n for c in D['cases']) for n in CL}
def rk(n):
    b_ = sum(1 for k in CL if NET[k] > NET[n]) + 1; t_ = sum(1 for k in CL if NET[k] == NET[n]) > 1
    return ('JOINT ' if t_ else '') + str(b_) + ('TH' if 10 <= b_ % 100 <= 20 else {1:'ST',2:'ND',3:'RD'}.get(b_ % 10, 'TH'))
def sv(v): return ('+' if v > 0 else '') + str(v).replace('-', '−')
def vcol(v): return '#47d27f' if v > 0 else '#ff5a6e' if v < 0 else '#efe8da'
CSS2 = '''<style>.cl{position:absolute;left:70px;top:70px;right:520px}.cl .k{font:400 26px/1 Bebas;letter-spacing:2px;color:#a99c88}
.cl .n{font:400 96px/.92 Anton;color:#efe8da;margin-top:12px;word-break:break-word}.cl .net{font:400 150px/.9 Anton;margin-top:16px}
.cl .rk{font:400 28px/1 Bebas;letter-spacing:1.5px;color:#a99c88;margin-top:8px}
.bx{display:flex;gap:14px;margin-top:22px}.bx div{background:#1c1816;border:1px solid #2e2723;border-radius:12px;padding:12px 16px}.bx b{display:block;font:400 48px/1 Anton}
.bx span{font:400 20px/1 Bebas;letter-spacing:1px;color:#a99c88}
.lgc{position:absolute;left:60px;top:150px;right:60px}.row{display:grid;grid-template-columns:230px 1fr 1fr 60px;gap:10px;align-items:center;font:400 27px/1.3 Bebas;letter-spacing:1px;color:#efe8da}
.row .ng,.row .ps{height:18px;display:flex}.row .ng{justify-content:flex-end}.row .ng i{background:#c8102e;border-radius:4px 0 0 4px}.row .ps i{background:#1f9d55;border-radius:0 4px 4px 0}
.row .v{text-align:right}.ttl{position:absolute;left:60px;top:46px;font:400 64px/1 Anton;color:#efe8da}.ttl span{color:#c8102e}.sub{position:absolute;left:62px;top:116px;font:400 24px/1 Bebas;letter-spacing:1px;color:#a99c88}
.ft{position:absolute;left:60px;right:60px;bottom:40px;display:flex;justify-content:space-between;align-items:center;font:400 32px/1 Bebas;letter-spacing:1.5px;color:#d4a72c}.ft img{height:46px}</style>'''
def og_club(n, tall=False):
    fo = sum(c['helped'] == n for c in D['cases']); ag = sum(c['hurt'] == n for c in D['cases']); v = NET[n]
    w, h = (1080, 1350) if tall else (1200, 630)
    brand = ('<div class="r" style="left:auto;right:60px;top:auto;bottom:50px;text-align:right"><img src="/assets/img/logo_white.png" style="margin-left:auto">'
             '<div class="s" style="color:#d4a72c">WHISTLEBLWRS.COM</div></div>') if tall else (
             '<div class="r" style="left:760px;top:120px"><div class="pl">PREMIER LEAGUE <em>26/27</em></div><div class="h" style="font-size:66px">VAR ERROR<br><span>TRACKER</span></div>'
             '<div class="s">Every case. The footage,<br>the law, the panel\'s vote.</div><img src="/assets/img/logo_white.png"></div>')
    top_ = 'top:90px' if tall else ''
    if tall:
        lst = lambda cs, col: ''.join(f'<div class="li" style="border-left-color:{col}"><b>{c["id"]}</b> {c["hc"]} {c["score"]} {c["ac"]}<span>{c["short"]}</span></div>' for c in cs)
        cs_ag = [c for c in D['cases'] if c['hurt'] == n]; cs_fo = [c for c in D['cases'] if c['helped'] == n]
        extra = ('<style>.li{font:400 34px/1.15 Bebas;letter-spacing:1px;color:#efe8da;border-left:6px solid;padding:6px 0 6px 14px;margin:8px 0}.li b{color:#d4a72c}'
                 '.li span{display:block;font:600 22px/1.2 InterL;color:#a99c88;letter-spacing:0}.lh{font:400 38px/1 Anton;margin:30px 0 4px}'
                 '.bx b{font-size:76px}.bx span{font-size:28px}.cl .rk{font-size:38px}.cl .k{font-size:32px}</style>'
                 + (f'<div class="lh" style="color:#ff5a6e">AGAINST · {len(cs_ag)}</div>' + lst(cs_ag[:5], '#c8102e') if cs_ag else '')
                 + (f'<div class="lh" style="color:#47d27f">FOR · {len(cs_fo)}</div>' + lst(cs_fo[:5], '#1f9d55') if cs_fo else ''))
    else: extra = ''
    return (f'<div class="og" style="width:{w}px;height:{h}px"><div class="cl" style="{top_};right:{80 if tall else 470}px"><div class="k">CLUB FILE · JUSTICE LEAGUE 26/27</div>'
            f'<div class="n" style="font-size:{150 if tall else 96}px">{n.upper()}</div><div class="net" style="color:{vcol(v)};font-size:{200 if tall else 150}px">{sv(v)}</div>'
            f'<div class="rk">{rk(n)} OF {len(CL)}</div><div class="bx"><div><b style="color:#47d27f">{fo}</b><span>IN THEIR FAVOUR</span></div>'
            f'<div><b style="color:#ff5a6e">{ag}</b><span>AGAINST THEM</span></div></div>{extra}</div>{brand}</div>')
def og_league(tall=False):
    lg = sorted(CL, key=lambda n: (-NET[n], n)); mx = max(1, max(abs(NET[n]) for n in CL)); w, h = (1080, 1350) if tall else (1200, 630)
    lgs = lg if tall else lg[:5] + lg[-5:]
    rows = ''.join(f'<div class="row"><span>{n.upper()}</span><span class="ng">' + (f'<i style="width:{-NET[n]/mx*100:.0f}%"></i>' if NET[n] < 0 else '') +
                   '</span><span class="ps">' + (f'<i style="width:{NET[n]/mx*100:.0f}%"></i>' if NET[n] > 0 else '') + f'</span><span class="v" style="color:{vcol(NET[n])}">{sv(NET[n])}</span></div>' +
                   ('<div class="row" style="color:#a99c88"><span>· · ·</span></div>' if (not tall and n == lg[4]) else '') for n in lgs)
    fs = ('<style>.row{font-size:40px;line-height:1.12;grid-template-columns:400px 1fr 1fr 80px}.row .ng,.row .ps{height:24px}.lgc{top:210px}.ttl{font-size:76px;top:60px;white-space:nowrap}.sub{top:150px;font-size:26px}.ft{font-size:44px}.ft img{height:70px}</style>'
          if tall else '<style>.row{font-size:22px;line-height:1.15}.lgc{top:150px}</style>')
    return (f'{fs}<div class="og" style="width:{w}px;height:{h}px"><div class="ttl">WHO VAR HAS <span>HELPED</span>. AND HURT.</div>'
            f'<div class="sub">JUSTICE LEAGUE 26/27 · {len(D["cases"])} VAR ERRORS · GW1–{D["status"]["logged_to"]} · +1 IN A CLUB\'S FAVOUR, −1 AGAINST</div>'
            f'<div class="lgc">{rows}</div><div class="ft"><span>EVERY CASE · WHISTLEBLWRS.COM</span><img src="/assets/img/logo_white.png"></div></div>')
for n in CL: (OUT/f'og_club-{slug(n)}.html').write_text(CSS + CSS2 + og_club(n))
(OUT/'og_league.html').write_text(CSS + CSS2 + og_league())
SH = OUT/'share'; SH.mkdir(exist_ok=True)
last = D['cases'][-1]; SHARE = {'tall_league': og_league(True)}
for n in {last['helped'], last['hurt']}: SHARE['tall_club-' + slug(n)] = og_club(n, True)
for k, v in SHARE.items(): (OUT/f'sh_{k}.html').write_text(CSS.replace('width:1200px;height:630px', 'width:1080px;height:1350px') + CSS2 + v)
for c in D['cases']:
    (OUT/f'og_{c["id"]}.html').write_text(CSS + og_case(c))
(OUT/'og_home.html').write_text(CSS + og_home())
# og files live under site so the server can reach them
(S/'_og').mkdir(exist_ok=True)
for f in list(OUT.glob('og_*.html')) + list(OUT.glob('sh_*.html')): (S/'_og'/f.name).write_text(f.read_text())

srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8765', '-d', str(S)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
from playwright.sync_api import sync_playwright
U = 'http://localhost:8765'
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 1200, 'height': 630})
        for f in sorted((S/'_og').glob('og_*.html')):
            pg.goto(f'{U}/_og/{f.name}'); pg.wait_for_timeout(250)
            st_ = f.stem[3:]; name = st_ if (st_ in ('home', 'league') or st_.startswith('club-')) else 'case-' + st_
            pg.screenshot(path=str(S/'assets/og'/f'{name}.jpg'), type='jpeg', quality=86)
        tp = b.new_page(viewport={'width': 1080, 'height': 1350})
        for f in sorted((S/'_og').glob('sh_*.html')):
            tp.goto(f'{U}/_og/{f.name}'); tp.wait_for_timeout(250); tp.screenshot(path=str(OUT/'share'/f'{f.stem[3:]}.png'))
        print('share cards:', ', '.join(sorted(x.stem for x in (OUT/'share').glob('*.png'))))
        if '--og-only' not in sys.argv:
            d = b.new_page(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
            shots = [('v2_01_board', '/#board', True), ('v2_02_filter_arsenal', '/?club=arsenal#board', False), ('v2_03_wrong_then_excused', '/#wte', True),
                     ('v2_04_case_022', '/case/022/', True), ('v2_05_404', '/404.html', False)]
            for n, path, full in shots:
                d.goto(U + path); d.wait_for_timeout(700)
                if n == 'v2_01_board': d.click('.card >> nth=22'); d.wait_for_timeout(200)
                if n == 'v2_02_filter_arsenal': d.evaluate("document.querySelector('.tabs').scrollIntoView()"); d.wait_for_timeout(200)
                d.screenshot(path=str(OUT/f'{n}.png'), full_page=full)
            m = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True)
            m.goto(U + '/#board'); m.wait_for_timeout(700); m.evaluate("scrollTo(0,document.querySelector('.howto').offsetTop-60)"); m.wait_for_timeout(200); m.screenshot(path=str(OUT/'v2_06_phone_board.png'))
            m.evaluate("scrollTo(0,0)"); m.click('.menu summary'); m.wait_for_timeout(200); m.screenshot(path=str(OUT/'v2_07_phone_menu.png'))
            m.goto(U + '/case/022/'); m.wait_for_timeout(700); m.screenshot(path=str(OUT/'v2_08_phone_case.png'), full_page=True)
        b.close()
finally:
    srv.terminate()
import shutil; shutil.rmtree(S/'_og')
print('done')
