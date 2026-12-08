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
for c in D['cases']:
    (OUT/f'og_{c["id"]}.html').write_text(CSS + og_case(c))
(OUT/'og_home.html').write_text(CSS + og_home())
# og files live under site so the server can reach them
(S/'_og').mkdir(exist_ok=True)
for f in OUT.glob('og_*.html'): (S/'_og'/f.name).write_text(f.read_text())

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
            name = 'home' if f.stem == 'og_home' else 'case-' + f.stem[3:]
            pg.screenshot(path=str(S/'assets/og'/f'{name}.jpg'), type='jpeg', quality=86)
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
