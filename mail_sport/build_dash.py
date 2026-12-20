import re, html, json, sys
E = html.escape
import os
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, os.environ.get('MAIL_SCRIPT', 'build_mail.py')), encoding='utf-8').read()
a = SRC.index('POOLS = ['); b = SRC.index('CC = ', a)
ns = {}; exec(SRC[a:b], ns); POOLS = ns['POOLS']
a = SRC.index('T14 = ['); b = SRC.index('trows = []', a)
exec(SRC[a:b], ns); T14 = ns['T14']

LOGO = set('TLS PAU MHR UBB RCT LOU SR AB SFP ASM R92 USP CO RCV MER FER RBR MCL RBU ALP HAA AUD WIL AMR CAD FRA ENG IRL SCO WAL ITA RSA NZL AUS ARG JPN FIJ'.split())
CODES = {'Toulouse':'TLS','Pau':'PAU','Montpellier':'MHR','Bordeaux-Bègles':'UBB','Toulon':'RCT','Lyon':'LOU','Bayonne':'AB','Stade Français':'SFP',
 'La Rochelle':'SR','Clermont':'ASM','Racing 92':'R92','Perpignan':'USP','Castres':'CO','Vannes':'RCV',
 'Glasgow Warriors':'GLA','Glasgow':'GLA','Leinster':'LEI','Leicester':'LEC','Sale':'SAL','Connacht':'CON','Saracens':'SAR','Exeter':'EXE','Lions':'LIO',
 'Munster':'MUN','Stormers':'STO','Gloucester':'GLO','Bristol':'BRI','Bulls':'BUL','Northampton':'NOR','Bath':'BAT','Cardiff':'CAR',
 'France':'FRA','Angleterre':'ENG','Irlande':'IRL','Écosse':'SCO','Pays de Galles':'WAL','Italie':'ITA','Afrique du Sud':'RSA','Nouvelle-Zélande':'NZL',
 'Australie':'AUS','Argentine':'ARG','Japon':'JPN','Fidji':'FIJ','Red Bull':'RBR','McLaren':'MCL','Mercedes':'MER','Ferrari':'FER'}

def tm(name, bold=False, tag='span'):
    c = CODES.get(name)
    n = f'<b>{E(name)}</b>' if bold else E(name)
    if not c: return n
    attr = 'data-logo' if c in LOGO else 'data-code'
    return f'<{tag} {attr}="{c}">{n}</{tag}>'

def table(heads, rows, cls='', aligns=None):
    n = len(heads); al = aligns or ['l'] * n
    o = f'<div class="sp-scroll"><table class="sp-table {cls}"><thead><tr>' + ''.join(f'<th class="{a}">{E(h)}</th>' for h, a in zip(heads, al)) + '</tr></thead><tbody>'
    for r in rows:
        if isinstance(r, str):
            o += f'<tr class="sp-day"><td colspan="{n}">{E(r)}</td></tr>'
        else:
            o += '<tr>' + ''.join(f'<td class="{a}">{c}</td>' for c, a in zip(r, al)) + '</tr>'
    return o + '</tbody></table></div>'

def prog(label, pct, right, col):
    return (f'<div class="sp-progw" style="--c:{col}"><div class="sp-proghead"><span>{E(label)}</span><b>{E(right)}</b></div>'
            f'<div class="sp-prog"><i style="width:{pct}%"></i></div></div>')

def card(title, emoji, color, inner, sub='', cid='', asof='', fold=None, collapse_after=''):
    s = f' <span class="sp-sub">{E(sub)}</span>' if sub else ''
    if asof: s += f' <span class="sp-asof">à jour le {E(asof)}</span>'
    i = f' id="{cid}"' if cid else ''
    if fold is None: fold = (emoji == '🏉')
    ca = f' data-collapse-after="{collapse_after}"' if collapse_after else ''
    head = f'<h3><span class="sp-emoji">{emoji}</span> {E(title)}{s}</h3>'
    if fold:
        body = f'<details open{ca}><summary>{head}</summary>{inner}</details>'
    else:
        body = head + inner
    return f'<article class="sp-card sp-c"{i} style="--c:{color}">{body}</article>'

def note(t): return f'<p class="sp-warn2">{t}</p>'
def rk(i, col): return f'<span class="sp-rk" style="background:{col}">{i}</span>'

C_T14='#1b5fa8'; CC='#0b3d91'; C_PRO='#0e7c66'; C_NEXT='#6b3fa0'; C_F1='#d1202f'; C_MGP='#e07b00'; C_NC='#1d7a46'
G1='#1a7f4b'; G2='#1b5fa8'; G3='#9aa3b0'; G4='#e07b00'; G5='#c62828'
RUGBY='🏉'; F1I='🏎️'; MOTO='🏍️'

S = []
def section(title, cls, inner, until=None, pill=''):
    u = f' data-until="{until}"' if until else ''
    p = f' <span class="sp-pill">{E(pill)}</span>' if pill else ''
    S.append(f'<section class="sp-part {cls}"{u}><h2>{E(title)}{p}</h2>{inner}</section>')


# ---- 1 En cours
j12 = [('Samedi 19 décembre','Lyon','28-15','Toulon'),('Samedi 19 décembre','Bayonne','68-27','Perpignan'),('Samedi 19 décembre','Clermont','20-16','Montpellier'),
 ('Samedi 19 décembre','La Rochelle','12-25','Castres'),('Samedi 19 décembre','Racing 92','44-34','Vannes'),('Samedi 19 décembre','Stade Français','32-28','Toulouse'),
 ('Dimanche 20 décembre','Bordeaux-Bègles','à jouer 21h05','Pau')]
rows=[]; last=None
for d,h,sc,a in j12:
    if d!=last: rows.append(d); last=d
    rows.append([tm(h),f'<b style="color:{C_T14}">{sc}</b>',tm(a)])
c1 = card('Top 14 · résultats journée 12', RUGBY, C_T14, prog('Saison régulière', 46, 'Journée 12 sur 26', C_T14) + table(['Domicile','Score','Extérieur'], rows, '', ['l','c','l']), cid='top14-res', asof='20 déc.')
rows=[]
for i,(n,pts,j,g,nn,pp,d) in enumerate(T14,1):
    col = G1 if i<=2 else G2 if i<=6 else G4 if i==13 else G5 if i==14 else G3
    rows.append([rk(i,col), tm(n,True), f'<b>{pts}</b>', j, f'{g}-{nn}-{pp}', d])
leg = ''.join(f'<span><i style="background:{c}"></i>{E(t)}</span>' for c,t in [(G1,'demi-finales directes'),(G2,'barrages'),(G4,'barrage de maintien'),(G5,'relégation')])
c2 = card('Top 14 · classement complet', RUGBY, C_T14, table(['#','Équipe','Pts','J','G-N-P','Diff'], rows, '', ['l','l','r','r','r','r']) + f'<div class="sp-legend">{leg}</div>'
   + note('Classement après la journée 12, sauf Bordeaux-Bègles–Pau (dim. 21h05) : Pau et Bordeaux-Bègles ont 11 matchs. Source : itsrugby.fr. Vérifie ça avant d\'agir sur top14.lnr.fr.'), sub='14 équipes', cid='top14-rank', asof='19 déc.')

nowrows = [
 ['<b style="color:#c62828">Dim. 20 déc.</b><br><span class="sp-muted">21h05</span>', f'{RUGBY} Top 14, journée 12', f'{tm("Bordeaux-Bègles")} – {tm("Pau")}<br><span class="sp-muted">Canal+</span>'],
 ['<b>Dim. 27 déc.</b>', f'{RUGBY} Top 14, journée 13', '7 matchs, de 14h00 à 21h05'],
 ['<b>8-10 janv.</b>', f'{RUGBY} Champions Cup, journée 3', 'Leinster–Pau, Connacht–Toulouse, Bordeaux-Bègles–Munster…'],
 ['<b>5-6 fév.</b>', f'{RUGBY} 6 Nations 2027', f'{tm("Irlande")} – {tm("Angleterre")}, puis {tm("France")} – {tm("Pays de Galles")}']]
lastres = [[f'<span class="r-home">{tm(h)}</span>', f'<b style="color:{C_T14}">{sc}</b>', tm(a)] for d,h,sc,a in j12[:6]]
top3 = ''.join(f'<div class="sp-chip">{rk(i, G1 if i<=2 else G2)} {tm(n, True)} <span class="sp-muted">{pts} pts</span></div>' for i,(n,pts,*_) in enumerate(T14[:3],1))
wk = card('Agenda et derniers résultats', '📌', '#14213d',
  '<h4>À suivre</h4>' + table(['Quand','Compétition','Match'], nowrows) +
  '<h4>Derniers résultats · Top 14, journée 12 (samedi 19 déc.)</h4>' + table(['Domicile','Score','Extérieur'], lastres, '', ['r','c','l']) +
  f'<h4>Tête du Top 14</h4><div class="sp-chips">{top3}</div>', sub='20-27 décembre', asof='20 déc.')
S.insert(0, f'<section class="sp-part sp-s0"><h2>Cette semaine</h2><div class="sp-grid">{wk}</div></section>')


cc=[card('Champions Cup 2026-2027', RUGBY, CC, prog('Phase de poules', 50, 'Journée 2 sur 4', CC), cid='cc-prog', asof='19 déc.', fold=False)]
DATES={'Journée 1':'16-18 oct.','Journée 2':'11-13 déc.'}
for pname, teams, res in POOLS:
    rows=[[rk(i, G1 if i<=4 else G3), tm(n,True), f'<b>{pts}</b>', j, f'{g}-{nn}-{pp}', d] for i,(n,j,g,nn,pp,d,pts) in enumerate(teams,1)]
    inner = table(['#','Équipe','Pts','J','G-N-P','Diff'], rows, '', ['l','l','r','r','r','r'])
    rr=[]
    for jn, ms in res:
        rr.append(f'{jn} · {DATES[jn]}')
        for m in ms:
            h,sa,sb,a2 = re.match(r'(.+?) (\d+)–(\d+) (.+)', m).groups()
            rr.append([f'<span class="r-home">{tm(h,int(sa)>int(sb))}</span>', f'<b style="color:{CC}">{sa}–{sb}</b>', tm(a2,int(sb)>int(sa))])
    inner += '<h4>Résultats</h4>' + table(['Domicile','Score','Extérieur'], rr, '', ['r','c','l'])
    cc.append(card(f'Champions Cup · {pname}', RUGBY, CC, inner, cid='cc-'+pname[-1], asof='19 déc.', collapse_after='2027-01-17'))
cc_note = note('Champions Cup : classements d\'après itsrugby.fr. Les points diffèrent selon les sources (poule 1 : Leinster 6 ou 7, Sale 4 ou 6). Vérifie ça avant d\'agir sur epcrugby.com. Les 4 premiers de chaque poule se qualifient pour les huitièmes (début avril 2027, d\'après Wikipédia).')

WR=[(1,'France',90.58),(2,'Irlande',90.43),(3,'Nouvelle-Zélande',90.17),(4,'Afrique du Sud',89.17),(5,'Angleterre',87.48),(6,'Écosse',83.91),(7,'Argentine',83.00),(8,'Australie',82.51),(9,'Pays de Galles',79.65),(10,'Fidji',77.24)]
mx=WR[0][2]
wrrows=[[str(r), tm(n,True), f'<div class="sp-prog sp-thin" style="--c:#0a7e8c"><i style="width:{round((p-70)/(mx-70)*100)}%"></i></div>', f'<b>{p:.2f}</b>'] for r,n,p in WR]
wrcard = card('Classement mondial World Rugby · hommes', RUGBY, '#0a7e8c', table(['#','Nation','','Points'], wrrows, '', ['l','l','l','r']) + note('Top 10 après la finale du Nations Championship (mise à jour officielle du 30 novembre, d\'après RugbyPass et World Rugby). Italie 11e, Japon 13e. La barre part de 70 points. Vérifie ça avant d\'agir sur world.rugby.'), sub='top 10', asof='30 nov.', cid='world-rugby')

section('3 · En cours', 'sp-s1', f'<div class="sp-grid">{c1}{c2}</div><div class="sp-grid">{"".join(cc)}</div>{cc_note}<div class="sp-grid">{wrcard}</div>')

# ---- 2 Programme
progl=[('14:00','Pau','Clermont','Canal+'),('16:00','Castres','Bordeaux-Bègles','Canal+ Live'),('16:00','Montpellier','Bayonne','Canal+ Live'),
 ('16:00','Perpignan','Lyon','Canal+ Sport'),('16:00','Vannes','La Rochelle','Canal+ Live'),('18:05','Racing 92','Stade Français','Canal+ Sport'),('21:05','Toulouse','Toulon','Canal+')]
rows=[[f'<b style="color:{C_PRO}">{h}</b><br><span class="sp-muted">{ch}</span>', tm(a), tm(b)] for h,a,b,ch in progl]
c = card('Top 14 · journée 13', RUGBY, C_PRO, table(['Heure','Domicile','Extérieur'], rows) + note('Les 7 matchs se jouent le dimanche 27 décembre. Horaires d\'après Ouest-France et Rugby Scope ; allrugby.com affiche une heure de plus. Vérifie ça avant d\'agir.'), sub='dimanche 27 décembre', asof='20 déc.')
section('1 · Programme de la semaine', 'sp-s2', f'<div class="sp-grid">{c}</div><p class="sp-muted">Pas d\'événement cette semaine : F1, MotoGP, 6 Nations, XV de France.</p>')

# ---- 3 À venir
ev=[['5 fév.','Tournoi des 6 Nations 2027 : coup d\'envoi', f'{tm("Irlande")} – {tm("Angleterre")}'],
    ['6 fév.','XV de France, 17h40, Stade de France', f'{tm("France")} – {tm("Pays de Galles")}'],
    ['8-10 janv.','Champions Cup, journée 3','Leinster–Pau, Connacht–Toulouse, Montpellier–Northampton, Exeter–La Rochelle, Racing 92–Bristol, Bordeaux-Bègles–Munster, Stade Français–Cardiff, Sale–Clermont'],
    ['15-17 janv.','Champions Cup, journée 4','']]
c = card('Prochains rendez-vous', '📅', C_NEXT, table(['Date','Événement','Détail'], ev) + note('Heures et chaînes à confirmer. Vérifie ça avant d\'agir.'), asof='20 déc.')
section('2 · À venir', 'sp-s3', f'<div class="sp-grid">{c}</div>')

# ---- Terminées
f1p=[['1',tm('Max Verstappen') ,tm('Red Bull')],['2','Oscar Piastri',tm('McLaren')],['3','Kimi Antonelli',tm('Mercedes')],['4','George Russell',tm('Mercedes')],['5','Lando Norris',tm('McLaren')]]
def pts(rows, col, head):
    mx = max(r[3] for r in rows)
    body=[[str(r[0]), f'<b>{E(r[1])}</b>' + (f'<br><span class="sp-muted">{E(r[2])}</span>' if r[2] else ''), f'<div class="sp-prog sp-thin" style="--c:{r[4]}"><i style="width:{round(r[3]/mx*100)}%"></i></div>', f'<b>{r[3]}</b>'] for r in rows]
    return table(['#',head,'','Pts'], body, '', ['l','l','l','r'])
TC={'MER':'#309182','RBR':'#3666ba','MCL':'#f67e1e','FER':'#de2a2a'}
f1d=[(1,'Kimi Antonelli','champion du monde',442,TC['MER']),(2,'Max Verstappen','',341,TC['RBR']),(3,'George Russell','',292,TC['MER']),(4,'Lando Norris','',286,TC['MCL']),(5,'Lewis Hamilton','',283,TC['FER'])]
cards=[card('Formule 1 · GP d\'Abu Dhabi', F1I, C_F1, prog('Saison 2026', 100, 'Terminée · 6 déc.', C_F1) + table(['#','Pilote','Écurie'], f1p), sub='6 déc.', asof='7 déc.'),
 card('Formule 1 · championnat pilotes', F1I, C_F1, pts(f1d, C_F1, 'Pilotes') + note('Constructeurs : Mercedes champion (734), Ferrari 2e (545). 3e place Red Bull ou McLaren : sources contradictoires, vérifie ça avant d\'agir.'), asof='7 déc.'),
 card('MotoGP · GP de Valence', MOTO, C_MGP, prog('Saison 2026', 100, 'Terminée · 29 nov.', C_MGP) + table(['#','Pilote','Équipe'], [['1','Raúl Fernández','Trackhouse Aprilia'],['2','Marc Márquez','Ducati Lenovo'],['3','Pedro Acosta','Red Bull KTM'],['4','Marco Bezzecchi','Aprilia Racing']]), sub='29 nov.', asof='30 nov.'),
 card('MotoGP · championnat pilotes', MOTO, C_MGP, pts([(1,'Marc Márquez','champion du monde',459,C_MGP),(2,'Marco Bezzecchi','',419,C_MGP),(3,'Jorge Martín','',416,C_MGP),(4,'Pedro Acosta','',334,C_MGP),(5,'Ai Ogura','',325,C_MGP)], C_MGP, 'Pilotes') + note('Aprilia remporte le titre constructeurs. Retraite de Márquez annoncée à Valence : une seule source, vérifie ça avant d\'agir.'), asof='30 nov.')]
nc=[('Vendredi 27 novembre','Irlande','38-14','Australie'),('Vendredi 27 novembre','Italie','23-21','Fidji'),('Samedi 28 novembre','Angleterre','8-26','Nouvelle-Zélande'),
    ('Samedi 28 novembre','Pays de Galles','40-10','Japon'),('Dimanche 29 novembre','France','40-34','Afrique du Sud'),('Dimanche 29 novembre','Écosse','26-34','Argentine')]
rows=[]; last=None
for d,h,sc,a in nc:
    if d!=last: rows.append(d); last=d
    rows.append([f'<span class="r-home">{tm(h)}</span>', f'<b style="color:{C_NC}">{sc}</b>', tm(a)])
cards.append(card('Nations Championship · Finals Weekend', RUGBY, C_NC, table(['Domicile','Score','Extérieur'], rows, '', ['r','c','l']) + note('La France remporte le Nations Championship (finale 40-34). Les 5 autres scores viennent d\'une seule source (Sky Sports). Vérifie ça avant d\'agir.'), sub='Twickenham, 27-29 nov.', asof='30 nov.'))

def ncrows(rows):
    out=[]
    for i,(n,j,w,l,bp,d,p,col) in enumerate(rows,1):
        out.append([rk(i,col), tm(n,True), j, w, l, bp, d, f'<b>{p}</b>'])
    return out
NCH=['#','Équipe','J','V','D','Bonus','Diff','Pts']; NCA=['l','l','r','r','r','r','r','r']
nord=[('France',6,5,1,6,'+108',26,G1),('Angleterre',6,5,1,5,'+159',25,G2),('Irlande',6,5,1,4,'+60',24,G2),('Écosse',6,4,2,4,'+54',20,G3),('Pays de Galles',6,3,3,5,'-31',17,G3),('Italie',6,0,6,2,'-163',2,G3)]
sud=[('Afrique du Sud',6,4,2,6,'+135',22,G1),('Nouvelle-Zélande',6,4,2,6,'+41',22,G2),('Australie',6,2,4,6,'+6',14,G3),('Argentine',6,2,4,3,'-55',11,G3),('Japon',6,1,5,1,'-158',5,G3),('Fidji',6,1,5,0,'-156',4,G3)]
ncnote = note('Classements des poules après la journée 6 (ESPN, page sans date, consultée le 30 nov.). Les deux premiers de chaque conférence ont joué la finale (France–Afrique du Sud 40-34). Vérifie ça avant d\'agir : source unique.')
cards.append(card('Nations Championship · Conférence Nord', RUGBY, C_NC, table(NCH, ncrows(nord), '', NCA), sub='après la journée 6', asof='30 nov.'))
cards.append(card('Nations Championship · Conférence Sud', RUGBY, C_NC, table(NCH, ncrows(sud), '', NCA) + ncnote, sub='après la journée 6', asof='30 nov.'))

section('Terminées en 2026', 'sp-s4', f'<div class="sp-grid">{"".join(cards)}</div>', until='2026-12-31', pill='retirées à partir du 1er janvier 2027')

S[:] = [S[0], S[2], S[3], S[1], S[4]]
BODY = ('<div class="sp"><header><h1 class="sp-title">Tableau de bord sport</h1>'
 '<p class="sp-lead">Mis à jour le <b>20 décembre 2026</b> · week-end du 19 au 20 décembre · programme du 21 au 27 décembre · heures de Paris</p>'
 '<details class="sp-warn" id="a-verifier"><summary>À vérifier avant de s\'y fier</summary><ul>'
 '<li>Données compilées par Claude depuis des pages web (itsrugby.fr, LNR, Ouest-France, formula1.com, Sky Sports…), pas depuis un flux officiel. Vérifie ça avant d\'agir.</li>'
 '<li>Bordeaux-Bègles–Pau se joue le 20 décembre à 21h05 : le classement Top 14 est à jour avant ce match.</li>'
 '<li>Les points de la Champions Cup diffèrent selon les sources.</li>'
 '<li>Cette page est régénérée à chaque envoi du mail « Sport – Résultat et programme » du lundi.</li></ul></details></header>'
 + ''.join(S) + '</div>')

CSS = '''
.sp { width: 680px; max-width: 100%; margin: 0 auto; box-sizing: border-box; }
.sp-c summary { cursor: pointer; list-style: none; display: flex; align-items: baseline; gap: 6px; }
.sp-c summary::-webkit-details-marker { display: none; }
.sp-c summary::before { content: '▾'; color: var(--color-fg-muted); font-size: 12px; }
.sp-c details:not([open]) > summary::before { content: '▸'; }
.sp-c summary h3 { margin: 0 0 var(--cds-gap-sm); }
.sp-c details:not([open]) > summary h3 { margin-bottom: 0; }
.sp-s0 > h2 { border-left-color: #14213d; }
.sp-asof { font-size: 11px; font-weight: 400; color: var(--color-fg-muted); border: 1px solid var(--color-border-line); border-radius: 10px; padding: 1px 8px; margin-left: 6px; white-space: nowrap; }
.sp-chips { display: flex; flex-wrap: wrap; gap: 8px 18px; }
.sp-chip { font-size: var(--cds-font-size-caption); display: flex; align-items: center; gap: 6px; }
[data-expired] { display: none !important; }
.sp-part > h2 { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; padding: 8px 12px; background: var(--color-panel); border-left: 5px solid var(--color-fg); border-radius: var(--cds-radius); }
.sp-s1 > h2 { border-left-color: #1b5fa8; } .sp-s2 > h2 { border-left-color: #0e7c66; } .sp-s3 > h2 { border-left-color: #6b3fa0; } .sp-s4 > h2 { border-left-color: #5b6472; }
.sp-pill { font-size: var(--cds-font-size-caption); font-weight: 400; color: var(--color-fg-muted); }
.sp-grid { grid-template-columns: minmax(0, 1fr); margin-bottom: var(--cds-gap-md); align-items: start; }
.sp-table td.c { white-space: nowrap; }
.sp-c { border-left: 5px solid var(--c); }
.sp-emoji { font-size: 1.15em; }
.sp-table th.r, .sp-table td.r { text-align: right; } .sp-table th.c, .sp-table td.c { text-align: center; } .sp-table td.l { text-align: left; }
.sp-table td.r > .r-home { display: inline-block; }
.sp-day td { background: var(--color-bg-subtle, rgba(128,128,128,.12)); color: var(--color-fg-muted); font-weight: var(--cds-font-weight-medium); }
.sp-table [data-code]::before { content: attr(data-code); display: inline-block; min-width: 2.8em; margin-right: 6px; padding: 1px 4px; border: 1px solid var(--color-border-line); border-radius: 4px; font-size: 10px; line-height: 1.4; text-align: center; letter-spacing: 0.04em; color: var(--color-fg-muted); }
.sp-rk { display: inline-block; min-width: 1.6em; text-align: center; color: #fff; border-radius: 4px; font-size: 11px; padding: 1px 3px; }
.sp-legend { display: flex; flex-wrap: wrap; gap: 4px 14px; font-size: var(--cds-font-size-caption); color: var(--color-fg-muted); margin-top: var(--cds-gap-sm); }
.sp-legend i { display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 5px; }
.sp-progw { margin-bottom: var(--cds-gap-sm); } .sp-proghead { display: flex; justify-content: space-between; font-size: var(--cds-font-size-caption); color: var(--color-fg-muted); margin-bottom: 4px; }
.sp-prog { height: 8px; background: var(--color-border-line); border-radius: 4px; overflow: hidden; } .sp-prog i { display: block; height: 100%; background: var(--c); border-radius: 4px; }
.sp-thin { height: 6px; min-width: 70px; }
.sp-warn2 { border-left: 3px solid var(--color-warn); padding: 6px 10px; margin: var(--cds-gap-sm) 0 0; font-size: var(--cds-font-size-caption); line-height: 1.45; background: var(--color-bg); }
'''
HEAD = open(os.path.join(HERE, 'dash_head.html'), encoding='utf-8').read()
out = HEAD + BODY + """
<script>
  (() => {
    const today = new Date().toLocaleDateString('sv-SE', { timeZone: 'Europe/Paris' });
    document.querySelectorAll('[data-collapse-after]').forEach((el) => { if (today > el.dataset.collapseAfter) el.removeAttribute('open'); });
    document.querySelectorAll('[data-until]').forEach((el) => { if (today > el.dataset.until) el.setAttribute('data-expired', ''); });
  })();
</script>
"""
open(os.path.join(HERE, 'dash_static.html'), 'w', encoding='utf-8').write(out)
print(len(out), BODY.count('sp-card'), 'cards')
