# Builds data/cases.json from the master log + signed-off verdicts (draft until AL signs off).
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
links = json.loads((ROOT/'data/links.json').read_text())

CODE = {'Brighton':'BHA','Aston Villa':'AVL','Arsenal':'ARS','Ipswich':'IPS','Liverpool':'LIV','Sunderland':'SUN',
        'Man United':'MUN','Man City':'MCI','Everton':'EVE','Chelsea':'CHE','Newcastle':'NEW','Leeds':'LEE',
        'Tottenham':'TOT','Coventry':'COV','Hull':'HUL','Crystal Palace':'CRY','Fulham':'FUL','Brentford':'BRE','Nottingham Forest':'NFO'}

# id, gw, date, home, hs, as_, away, min, on_day, short, ref, var, avar, helped, hurt, rc, panel_text, outcome, trend
R = [
 ('001',1,'Sun 23 Aug','Brighton',4,0,'Aston Villa',"79'",'No pen','No ball played','Peter Bankes','Matt Donohue','Craig Taylor','Aston Villa','Brighton',0,'Ref wrong 1:4 · VAR backed 3:2','excused','pen'),
 ('002', 2, 'Mon 31 Aug', 'Aston Villa', 0, 1, 'Arsenal', "90+8'", 'No pen', 'Standing leg hit', 'Jarred Gillett', 'James Bell', 'Nick Hopton', 'Aston Villa', 'Arsenal', 0, 'VAR error 0:5', 'agrees', 'pen'),
 ('003', 3, 'Fri 4 Sep', 'Ipswich', 0, 2, 'Liverpool', "45'", 'No pen', 'Trip on the line', 'Darren England', 'Nick Hopton', '', 'Ipswich', 'Liverpool', 0, 'No offence', 'nooffence', 'pen'),
 ('004', 4, 'Sat 12 Sep', 'Sunderland', 0, 2, 'Arsenal', "54'", 'Pen given', 'Wrong pen given', 'John Brooks', 'Stuart Attwell', 'Edward Smart', 'Sunderland', 'Arsenal', 0, 'Ref wrong 0:5 · VAR backed 3:2', 'excused', 'hold'),
 ('005', 4, 'Sun 13 Sep', 'Man United', 0, 1, 'Man City', "60'", 'Goal stood', 'Offside missed', 'Michael Oliver', 'Matt Donohue', 'Blake Antrobus', 'Man City', 'Man United', 1, 'VAR error 0:5', 'agrees', 'goal'),
 ('006', 5, 'Sun 20 Sep', 'Man City', 5, 3, 'Sunderland', "54'", 'No pen', 'Handball missed', 'Rob Jones', 'Michael Salisbury', '', 'Man City', 'Sunderland', 0, 'No offence', 'nooffence', 'handball'),
 ('007',6,'Sat 10 Oct','Sunderland',0,2,'Brighton',"57'",'Red given (DOGSO)','Wrong red','Thomas Bramall','Neil Davies','','Sunderland','Brighton',0,'Backed VAR 3:2 · red rescinded on appeal','overturned','red'),
 ('008', 7, 'Sat 17 Oct', 'Everton', 0, 2, 'Chelsea', "42'", 'No red', 'Red missed', 'Paul Tierney', 'Nick Hopton', 'Lee Betts', 'Chelsea', 'Everton', 0, 'Judged only as a 2nd yellow 5:0', 'other', 'red'),
 ('009', 7, 'Sat 17 Oct', 'Newcastle', 0, 1, 'Aston Villa', "18'", 'No red', 'Red missed', 'Jarred Gillett', 'Stuart Attwell', '', 'Newcastle', 'Aston Villa', 0, 'Ref wrong 4:1 · VAR backed 3:2', 'excused', 'red'),
 ('010', 7, 'Sun 18 Oct', 'Leeds', 1, 1, 'Man United', "28'", 'No pen', 'Hold missed', 'Darren England', 'Peter Bankes', '', 'Leeds', 'Man United', 1, 'Not listed', 'notlisted', 'hold'),
 ('011',7,'Mon 19 Oct','Tottenham',3,1,'Coventry',"58'",'Goal stood','Elbow missed','Andy Madley','Paul Tierney','Steven Meredith','Coventry','Tottenham',0,'No offence','nooffence','goal'),
 ('012',8,'Sat 24 Oct','Aston Villa',2,1,'Man City',"30'",'No pen','Impeding missed','Peter Bankes','Paul Tierney','Nick Greenhalgh','Man City','Aston Villa',0,'Ref wrong 2:3 · VAR backed 3:2','excused','pen'),
 ('013',8,'Sat 24 Oct','Chelsea',0,2,'Tottenham',"71'",'Yellow only','Red missed','Chris Kavanagh','John Brooks','Richard West','Chelsea','Tottenham',0,'Ref wrong 3:2 · VAR backed 5:0','excused','red'),
 ('014', 9, 'Sun 1 Nov', 'Liverpool', 0, 1, 'Arsenal', "21'", 'No pen', 'Hold missed', 'Andy Madley', 'Stuart Attwell', '', 'Arsenal', 'Liverpool', 1, 'VAR error 2:3', 'agrees', 'hold'),
 ('015', 9, 'Sun 1 Nov', 'Liverpool', 0, 1, 'Arsenal', "3'", 'No red', 'Red missed', 'Andy Madley', 'Stuart Attwell', '', 'Liverpool', 'Arsenal', 0, 'Not listed (never reviewed)', 'notlisted', 'red'),
 ('016', 9, 'Sat 31 Oct', 'Hull', 2, 2, 'Ipswich', "17'", 'No pen', 'Hold missed', 'Thomas Kirk', 'Neil Davies', '', 'Hull', 'Ipswich', 1, 'VAR error 1:4', 'agrees', 'hold'),
 ('017', 10, 'Sat 7 Nov', 'Arsenal', 1, 0, 'Hull', "42'", 'Offside given', 'Foul came first', 'Farai Hallam', 'Michael Oliver', '', 'Hull', 'Arsenal', 0, 'VAR error 0:5', 'agrees', 'hold'),
 ('018a',10,'Sun 8 Nov','Sunderland',1,0,'Chelsea',"24'",'No pen','Foul was inside','Jarred Gillett','Nick Hopton','Wade Smith','Sunderland','Chelsea',1,'No offence 4:1 ("foul, but outside")','nooffence','pen'),
 ('018b',10,'Sun 8 Nov','Sunderland',1,0,'Chelsea',"33'",'Pen given','Wrong pen given','Jarred Gillett','Nick Hopton','Wade Smith','Sunderland','Chelsea',1,'No offence (pen correct 5:0)','nooffence','pen'),
 ('019',10,'Sun 8 Nov','Man United',4,4,'Aston Villa',"90+6'",'Goal stood','Foul missed','Chris Kavanagh','Craig Pawson','Josh Smith','Man United','Aston Villa',1,'No offence 5:0 ("not impactful")','nooffence','goal'),
 ('020', 10, 'Sun 8 Nov', 'Crystal Palace', 1, 3, 'Liverpool', "90+3'", 'Pen given', 'Wrong pen given', 'Tony Harrington', 'Michael Salisbury', '', 'Crystal Palace', 'Liverpool', 0, 'Ref wrong 0:5 · VAR backed 5:0', 'excused', 'pen'),
 ('021', 10, 'Fri 6 Nov', 'Everton', 3, 1, 'Coventry', "38'", 'No pen', 'Hair pull missed', 'Stuart Attwell', 'Tim Wood', 'Gary Beswick', 'Everton', 'Coventry', 0, 'VAR error 0:5', 'agrees', 'hold'),
 ('022',11,'Sun 22 Nov','Liverpool',4,0,'Man United',"8'",'Red given (DOGSO)','Wrong red','Sam Barrott','John Brooks','Paul Howard','Liverpool','Man United',0,'Backed ref 5:0 · VAR 5:0 (R11) · red rescinded by FA 24 Nov','overturned','red'),
 ('023',12,'Sun 29 Nov','Arsenal',2,2,'Man City',"90+6'",'No pen','Handball missed','John Brooks','Darren England','','Arsenal','Man City',1,'VAR error 0:5','agrees','handball'),
 ('024',14,'Sat 5 Dec','Chelsea',3,0,'Liverpool',"3'",'No pen','Trip missed','Simon Hooper','Craig Pawson','','Liverpool','Chelsea',0,'Ref wrong 1:4 · VAR error 2:3','agrees','pen'),
 ('025',14,'Sat 5 Dec','Chelsea',3,0,'Liverpool',"23'",'No pen','Handball missed','Simon Hooper','Craig Pawson','','Liverpool','Chelsea',0,'No offence 4:1 (ref + VAR backed 4:1)','nooffence','handball'),
 ('026',14,'Sun 6 Dec','Everton',2,2,'Fulham',"45'",'Play on (no foul)','Red missed','Sam Barrott','Alex Chilowicz','','Everton','Fulham',0,'Not a red 5:0 · missed foul + yellow 5:0','other','red'),
 ('027',15,'Sat 12 Dec','Man City',3,3,'Chelsea',"84'",'Goal stood','Foul missed','Sam Barrott','Paul Tierney','','Man City','Chelsea',1,'Pending (R15)','pending','goal'),
 ('028',12,'Sat 28 Nov','Man United',0,4,'Brentford',"61'",'Corner (no pen)','Foul missed','Rob Jones','Andrew Kitchen','','Man United','Brentford',0,'VAR error 0:5','agrees','pen'),
 ('029',15,'Sat 12 Dec','Liverpool',0,0,'Leeds',"39'",'No pen','Foul missed','Stuart Attwell','Paul Howard','','Leeds','Liverpool',1,'Pending (R15)','pending','pen'),
 ('030',15,'Sun 13 Dec','Sunderland',2,2,'Nottingham Forest',"52'",'Goal stood','Offside missed','Rob Jones','Tony Harrington','','Nottingham Forest','Sunderland',1,'Pending (R15)','pending','goal'),
 ('031',2,'Sun 30 Aug','Leeds',1,1,'Brentford',"66'",'No pen','Foul missed','Tony Harrington','Neil Davies','','Leeds','Brentford',1,'Ref wrong 4:1 · VAR backed 3:2','excused','pen'),
 ('032',6,'Sun 11 Oct','Crystal Palace',3,1,'Nottingham Forest',"45+3'",'Goal stood','Handball missed','Peter Bankes','Darren England','','Crystal Palace','Nottingham Forest',0,'Ref wrong 3:2 · VAR backed 5:0','excused','handball'),
 ('033',8,'Sat 24 Oct','Chelsea',0,2,'Tottenham',"84'",'No pen','Hold missed','Chris Kavanagh','John Brooks','Richard West','Chelsea','Tottenham',0,'Ref wrong 3:2 · VAR backed 3:2','excused','hold'),
 ('034',16,'Sat 19 Dec','Brentford',1,4,'Newcastle',"47'",'Goal stood','Push missed','Thomas Bramall','Michael Salisbury','Nick Greenhalgh','Newcastle','Brentford',0,'Pending (R16)','pending','goal'),
]

CLUBS = ['Arsenal','Aston Villa','Bournemouth','Brentford','Brighton','Chelsea','Coventry','Crystal Palace','Everton','Fulham','Hull','Ipswich','Leeds','Liverpool','Man City','Man United','Newcastle','Nottingham Forest','Sunderland','Tottenham']
TRENDS = {'goal':'Goal or no goal?','red':'Red or not?','hold':'Hold or no hold?','pen':'Pen or no pen?','handball':'Handball or not?'}
OUTCOME = {  # badge on every card
 'agrees':('Panel: VAR error','kmi'), 'excused':('Ref wrong · VAR excused','red'),
 'overturned':('Panel backed it · FA overturned','red'), 'other':('Panel: 2nd yellow only','grey'),
 'nooffence':('Panel: no offence','grey'), 'notlisted':('Panel: not listed','grey'), 'pending':('Panel: pending','gold')}
STAMP_OVR = {'026': 'YELLOW, NOT RED'}   # panel: foul + yellow missed, below red (R14)
BADGE_OVR = {'026': 'Panel: yellow, not red'}
LINKED = {'007':'022','022':'007','014':'015','015':'014','016':'017','017':'016','018a':'018b','018b':'018a','024':'025','025':'024','013':'033','033':'013'}

# Verdicts: AL's sign-off doc (draft until signed off). Only the cases used in the stills are filled here; build pulls the rest from the doc export.
VERDICT = json.loads((ROOT/'data/verdicts.json').read_text()) if (ROOT/'data/verdicts.json').exists() else {}
PLAIN = {
 '001':"4 of 5 said it should've been a penalty. 3 of 5 said VAR was right to stay out.",
 '002':"All 5 said VAR should have stepped in.",
 '003':"4 of 5 said the contact wasn't enough for a foul.",
 '004':"All 5 said the penalty was wrong. 3 of 5 said VAR was right to stay out.",
 '005':"All 5 said VAR got it wrong.",
 '006':"3 of 5 said it wasn't handball. 2 saw a deliberate arm movement.",
 '007':"3 of 5 backed VAR sending the ref to the screen for the red. Brighton appealed and the red was rescinded.",
 '008':"All 5 called it fair, judging it only as a possible second yellow. Serious foul play was never assessed.",
 '009':"4 of 5 said it should've been a red. 3 of 5 said VAR was right to stay out.",
 '010':"The panel didn't list it.",
 '011':"The panel said no offence.",
 '012':"3 of 5 said it should've been a penalty. 3 of 5 said VAR was right to stay out.",
 '013':"3 of 5 said it should've been a red. All 5 said VAR was right to stay out.",
 '014':"4 of 5 said it was a penalty. 3 of 5 said VAR should have stepped in.",
 '015':"Never reviewed, and the panel didn't list it.",
 '016':"4 of 5 said VAR should have stepped in.",
 '017':"All 5 said VAR got it wrong.",
 '018a':"4 of 5 said it was a foul, but outside the box.",
 '018b':"All 5 said the penalty was correct.",
 '019':"All 5 said the goal was correct (\"not impactful\").",
 '020':"All 5 said the penalty was wrong. All 5 said VAR was right to stay out.",
 '021':"All 5 said VAR should have stepped in.",
 '022':"All 5 backed the red, and all 5 backed VAR. The FA rescinded the red on 24 Nov.",
 '023':"All 5 said it was a penalty. All 5 said VAR should have stepped in.",
 '024':"4 of 5 said it was a penalty. 3 of 5 said VAR should have stepped in.",
 '025':"4 of 5 said there's no conclusive evidence the ball hit his arm, so no penalty.",
 '026':"All 5 said it wasn't a red. All 5 also said the ref should've given a free kick and a yellow.",
 '027':"Waiting on the panel (Key Match Incidents, Round 15).",
 '029':"Waiting on the panel (Key Match Incidents, Round 15).",
 '030':"Waiting on the panel (Key Match Incidents, Round 15).",
 '031':"4 of 5 said it was a penalty. 3 of 5 said VAR was right not to step in.",
 '032':"3 of 5 said the goal should have been ruled out for handball. All 5 said VAR was right not to step in.",
 '033':"3 of 5 said it was a penalty. 3 of 5 said VAR was right not to step in.",
 '034':"Waiting on the panel (Key Match Incidents, Round 16).",
 '028':"All 5 said it was a penalty. All 5 said VAR should have stepped in. All 5 also said Yoro should have had a second yellow.",
}
# Logged without a Short (missed in our sweep): still image + where the full breakdown will be (AL, 17 Dec)
NOVIDEO = {'034': {'img': '/assets/img/case-034.jpg', 'note': 'Logged live from GW16. The full breakdown comes in The Record.'},
           '031': {'img': '/assets/img/case-031.jpg', 'note': 'Logged after the panel ruling. The panel says the ref got it wrong but excuses VAR. I don\'t. The full breakdown is in the Halfway Review.'},
           '032': {'img': '/assets/img/case-032.jpg', 'note': 'Logged after the panel ruling. The panel says the ref got it wrong but excuses VAR. I don\'t. The full breakdown is in the Halfway Review.'},
           '033': {'img': '/assets/img/case-033.jpg', 'note': 'Logged after the panel ruling. The panel says the ref got it wrong but excuses VAR. I don\'t. The full breakdown is in the Halfway Review.'},
           '030': {'img': '/assets/img/case-030.jpg', 'note': 'Logged from GW15. The full breakdown comes in The Record.'},
           '029': {'img': '/assets/img/case-029.jpg', 'note': 'Logged from GW15. The full breakdown comes in The Record.'},
           '028': {'img': '/assets/img/case-028.jpg', 'note': 'No video for this one. We missed it in our GW12 sweep. The full breakdown is in the Halfway Review.'}}
OFFICIAL = {
 '034': [{'who':'VAR (Michael Salisbury)','role':'PL Match Centre · 19 Dec','quote':"I don't see it as a clear, impactful push."}],
 '026': [{'who':'Howard Webb','role':"Pro Ref chief · Mic'd Up · speaking on Case 009",'quote':'…or there\'d been a closing of the scissor, I think we\'d probably come out with a different outcome.'}],
 '022': [{'who':'Howard Webb','role':"Pro Ref chief · Mic'd Up",'quote':'certainly not clearly wrong.'},
         {'who':'FA commission','role':'Wrongful dismissal claim · 24 Nov','quote':'obvious error'}],
 '005': [{'who':'Howard Webb','role':"Pro Ref chief · Mic'd Up",'quote':'the VAR gets super-focused on Haaland.'}],
 '009': [{'who':'Howard Webb','role':"Pro Ref chief · Mic'd Up",'quote':'a good example really of how the referee’s call is working.'}],
 '023': [{'who':'Howard Webb','role':"Pro Ref chief · Mic'd Up · 15 Dec",'quote':'it definitely does hit the right arm.'},
         {'who':'Pro Ref','role':'Reply to Man City · reported by BBC, 3 Dec','quote':'VAR should have recommended a review, but the decision was subjective.','reported':True}],
}
PUNDIT = {'026':[{'who':'Danny Murphy','role':'Match of the Day','quote':"Intention isn't relevant… he's got lucky."}],'007':[{'who':'Alan Shearer','role':'Match of the Day','quote':"Isidor, I'm fairly certain, is not getting on the end of that ball."}]}

cases = []
for (i,gw,date,h,hs,as_,a,mn,od,short,ref,var,avar,hp,ht,rc,pt,oc,tr) in R:
    L = links.get(i, {})
    cases.append(dict(id=i, gw=gw, date=date, home=h, away=a, hc=CODE[h], ac=CODE[a], score=f'{hs}–{as_}', minute=mn,
        on_day=od, short=short, ref=ref, var=var, avar=avar, helped=hp, hurt=ht, rc=bool(rc), panel=pt, outcome=oc,
        badge=BADGE_OVR.get(i, OUTCOME[oc][0]), stamp=STAMP_OVR.get(i), badge_c=OUTCOME[oc][1], trend=tr, trend_name=TRENDS[tr], linked=LINKED.get(i),
        verdict=VERDICT.get(i,''), plain=PLAIN[i], official=OFFICIAL.get(i,[]), pundit=PUNDIT.get(i,[]),
        new=False, novideo=NOVIDEO.get(i), short_url=L.get('short'), review_url=L.get('review'), review_ts=L.get('review_ts'), review_name=L.get('review_name', '10-Week Review')))

for c in cases:  # Early Call (A, 17 Dec): on until The Record (short) or a review link is added
    nv = c['novideo'] or {}
    c['early'] = nv.get('kind') == 'early' and not c['short_url'] and not c['review_url']
    c['called'] = nv.get('called', '')

status = dict(logged_to=15, reviewing=16, under_review=None, panel_watch='R14 in · 024 confirmed · 025 + 026 panel disagrees · 027, 029 + 030 in R15 · 034 in R16', updated='19 Dec 2026',
              new=['034'], new_since=15,  # NEW batch: replace (don't append) when the next GW's cases go in
              next_gw=17, next_kickoff='2026-12-26T12:30:00Z')
for c in cases: c['new'] = c['id'] in status.get('new', [])
(ROOT/'data/cases.json').write_text(json.dumps(dict(status=status, trends=TRENDS, clubs=CLUBS, cases=cases), ensure_ascii=False, indent=1))
print(len(cases), 'cases;', sum(1 for c in cases if c['verdict']), 'with verdicts')
