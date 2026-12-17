# KMI panel page data (A, 17 Dec 2026): every ruling from the PL's KMI PDFs -> data/kmi.json, each matched to our case if we logged it.
# Facts only (round, teams, descriptor, time, votes, outcomes). The panel's commentary text is NOT published on our site; we link the PDF.
import json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = json.loads((ROOT/'data/kmi_raw.json').read_text())
C = json.loads((ROOT/'data/cases.json').read_text())['cases']
TEAM = {'Brighton & Hove Albion': 'Brighton', 'Coventry City': 'Coventry', 'Hull City': 'Hull', 'Ipswich Town': 'Ipswich', 'Leeds United': 'Leeds',
        'Manchester City': 'Man City', 'Manchester United': 'Man United', 'Newcastle United': 'Newcastle', 'Tottenham Hotspur': 'Tottenham'}
PDF = json.loads((ROOT/'data/kmi_pdfs.json').read_text())   # round -> official PDF URL
def mins(t):
    t = t.replace('.', ':').replace(' ', '')
    m = re.match(r'(\d+):(\d+)(?:\+(\d+):(\d+))?', t)
    if not m: return None
    a = int(m.group(1)); 
    if m.group(3) is not None: return (a, int(m.group(3)) + 1)
    return (a + 1, 0)
def cmin(s):
    m = re.match(r"(\d+)(?:\+(\d+))?", s); return (int(m.group(1)), int(m.group(2) or 0))
def vote(s):
    m = re.match(r'\s*(\d)\s*:\s*(\d)', s or ''); return (int(m.group(1)), int(m.group(2))) if m else None
rows = []
for i, r in enumerate(RAW):
    rnd, h, a, desc, tm, lead, onf, ov, ovr, varo, vv = r[:11]
    h, a = TEAM.get(h, h), TEAM.get(a, a)
    onok = onf.lower().startswith('correct'); varok = None if varo.strip().upper() == 'N/A' else varo.lower().startswith('correct')
    rows.append({'k': f"r{int(rnd)}-{i}", 'round': int(rnd), 'home': h, 'away': a, 'desc': re.sub(r'\s+', ' ', desc).replace('Penalty Awarded', 'Penalty awarded').replace('Goal Awarded', 'Goal awarded'),
                 'time': tm, 'min': mins(tm), 'lead': lead, 'on_ok': onok, 'on_txt': onf, 'on_v': vote(ov), 'overturn': ovr.strip().upper(),
                 'var_ok': varok, 'var_txt': varo, 'var_v': vote(vv), 'case': None})
# match our cases: same round (= GW), same fixture, closest minute within 3
for c in C:
    if c['outcome'] in ('notlisted', 'pending'): continue
    cand = [x for x in rows if x['round'] == c['gw'] and x['home'] == c['home'] and x['away'] == c['away'] and x['min']]
    cm = cmin(c['minute'])
    want = {'agrees': lambda x: x['var_ok'] is False, 'excused': lambda x: (not x['on_ok']) and x['var_ok'] is not False,
            'nooffence': lambda x: x['on_ok']}.get(c['outcome'], lambda x: True)
    best = sorted(cand, key=lambda x: (abs((x['min'][0] + x['min'][1]) - (cm[0] + cm[1])), not want(x)))
    if best and abs((best[0]['min'][0] + best[0]['min'][1]) - (cm[0] + cm[1])) <= 3:
        best[0]['case'] = c['id']; best[0]['case_outcome'] = c['outcome']
    else:
        print('NO MATCH', c['id'], c['gw'], c['home'], c['away'], c['minute'], [(x['time'], x['desc'][:40]) for x in cand])
for x in rows:
    x['panel_var_error'] = x['var_ok'] is False
(ROOT/'data/kmi.json').write_text(json.dumps({'pdfs': PDF, 'rounds': sorted({x['round'] for x in rows}), 'rows': rows}, indent=1, ensure_ascii=False))
print(len(rows), 'rows;', sum(1 for x in rows if x['case']), 'matched;', sum(x['panel_var_error'] for x in rows), 'panel VAR errors;',
      [ (x['round'], x['home'], x['away'], x['desc'][:45], x['case']) for x in rows if x['panel_var_error']])
