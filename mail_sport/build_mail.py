import base64, hashlib, html, json, sys
E = html.escape
MODE = sys.argv[1] if len(sys.argv) > 1 else 'preview'   # preview = data URI, mail = cid
LOGO = '/home/claude/mail/logos_s/'
used = []   # logo codes in attachment order

NAVY = '#14213d'; GREY = '#5b6472'; LINE = '#e2e6ec'; BG = '#f4f6f9'
FLAG = {'FRA':'\U0001F1EB\U0001F1F7','IRL':'\U0001F1EE\U0001F1EA','RSA':'\U0001F1FF\U0001F1E6','NZL':'\U0001F1F3\U0001F1FF','ARG':'\U0001F1E6\U0001F1F7','AUS':'\U0001F1E6\U0001F1FA','JPN':'\U0001F1EF\U0001F1F5',
        'ITA':'\U0001F1EE\U0001F1F9','FIJ':'\U0001F1EB\U0001F1EF'}
CLUB = {'ENG':'#cf142b','SCO':'#0a3a8c','WAL':'#1f7a3a',
 'GLA':'#1a2a5e','LEI':'#0b5fb8','LEC':'#0a5c36','SAL':'#0b2a5b','CON':'#2e7d32','SAR':'#222222','EXE':'#5b5b5b','LIO':'#b71c1c',
 'MUN':'#c8102e','STO':'#1c3f94','GLO':'#b5121b','BRI':'#0b2a5b','BUL':'#003a8f','NOR':'#1b5e20','BAT':'#0f3a7a','CAR':'#0b6fb8',
'LOU':'#c8102e','RCT':'#d52b1e','AB':'#1f5fa8','USP':'#b4121b','ASM':'#1d3f8f','MHR':'#14376b','SR':'#e0b000','CO':'#0b4ea2',
        'R92':'#4aa3d8','RCV':'#a8142b','SFP':'#d63a76','TLS':'#a51c30','UBB':'#7a1f3d','PAU':'#1f7a3a',
        'RBR':'#3666ba','MCL':'#f67e1e','MER':'#309182','FER':'#de2a2a'}
def img(code, size=22):
    if code not in used:
        used.append(code)
    if code in FLAG:
        return f'<span style="font-size:16px">{FLAG[code]}</span>'
    col = CLUB.get(code, '#5b6472')
    fg = '#14213d' if code == 'SR' else '#ffffff'
    return f'<b style="background:{col};color:{fg};font-size:10px;padding:2px 4px;border-radius:3px">{code}</b>'

def team(code, name):
    return f'{img(code)}&nbsp;&nbsp;<span style="vertical-align:middle">{E(name)}</span>'

def vs(c1, n1, c2, n2):
    return (f'<table width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
            f'<td width="47%" style="font-size:14px">{team(c1, n1)}</td>'
            f'<td width="14" align="center" style="color:{GREY}">–</td>'
            f'<td style="font-size:14px">{team(c2, n2)}</td></tr></table>')

def band(title, color, sub=''):
    s = (f'<table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-top:26px"><tr>'
         f'<td bgcolor="{color}" style="background:{color};padding:11px 16px;border-radius:8px 8px 0 0;color:#ffffff;font-size:18px;font-weight:bold">{E(title)}')
    if sub:
        s += f'<span style="font-size:13px;font-weight:normal;opacity:.9">&nbsp;&nbsp;·&nbsp;&nbsp;{E(sub)}</span>'
    return s + '</td></tr></table>'

def card(inner, accent, title=None, sub=None, icon=''):
    t = ''
    if title:
        t = f'<div style="font-size:16px;font-weight:bold;color:{NAVY};margin:0 0 8px 0">' + (f'<span style="font-size:20px;vertical-align:middle">{icon}</span>&nbsp;' if icon else '') + f'{E(title)}'
        if sub:
            t += f' <span style="font-size:12px;font-weight:normal;color:{GREY}">{E(sub)}</span>'
        t += '</div>'
    return (f'<table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-top:12px"><tr>'
            f'<td width="5" bgcolor="{accent}" style="background:{accent};border-radius:6px 0 0 6px">&nbsp;</td>'
            f'<td bgcolor="#ffffff" style="background:#ffffff;border:1px solid {LINE};border-left:0;border-radius:0 6px 6px 0;padding:14px 12px 14px 14px">{t}{inner}</td></tr></table>')

def table(headers, rows, accent, aligns=None):
    aligns = aligns or ['left'] * len(headers)
    o = '<table width="100%" cellpadding="6" cellspacing="0" border="0" style="border-collapse:collapse;font-size:14px"><tr>'
    for h, a in zip(headers, aligns):
        o += f'<td align="{a}" style="border-bottom:2px solid {accent};color:{GREY};font-size:12px;font-weight:bold">{E(h)}</td>'
    o += '</tr>'
    for r in rows:
        if isinstance(r, str):
            o += f'<tr><td colspan="{len(headers)}" bgcolor="{BG}" style="background:{BG};padding:5px 8px;font-size:12px;font-weight:bold;color:{GREY}">{E(r)}</td></tr>'
            continue
        o += '<tr>'
        for c, a in zip(r, aligns):
            o += f'<td align="{a}" style="border-bottom:1px solid {LINE}">{c}</td>'
        o += '</tr>'
    return o + '</table>'

def bar(pct, color, h=8):
    pct = max(0, min(100, pct))
    right = 100 - pct
    cells = f'<td width="{pct}%" bgcolor="{color}" style="background:{color};height:{h}px;font-size:1px;line-height:1px;border-radius:4px">&nbsp;</td>'
    if right:
        cells += f'<td width="{right}%" bgcolor="#e8ebf0" style="background:#e8ebf0;height:{h}px;font-size:1px;line-height:1px">&nbsp;</td>'
    return f'<table width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:separate"><tr>{cells}</tr></table>'

def progress(label, pct, color, right_label):
    return (f'<table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:4px 0 10px 0"><tr>'
            f'<td style="font-size:13px;color:{GREY};padding-bottom:4px">{E(label)}</td>'
            f'<td align="right" style="font-size:13px;color:{NAVY};font-weight:bold;padding-bottom:4px">{E(right_label)}</td></tr>'
            f'<tr><td colspan="2">{bar(pct, color, 9)}</td></tr></table>')

def pts_table(rows, accent, header):
    # rows: (rank, code|None, name, sub, pts, color)
    mx = max(r[4] for r in rows)
    o = (f'<table width="100%" cellpadding="6" cellspacing="0" border="0" style="border-collapse:collapse;font-size:14px"><tr>'
         f'<td style="border-bottom:2px solid {accent};color:{GREY};font-size:12px;font-weight:bold" width="26">#</td>'
         f'<td style="border-bottom:2px solid {accent};color:{GREY};font-size:12px;font-weight:bold">{E(header)}</td>'
         f'<td style="border-bottom:2px solid {accent};color:{GREY};font-size:12px;font-weight:bold" width="28%">&nbsp;</td>'
         f'<td align="right" style="border-bottom:2px solid {accent};color:{GREY};font-size:12px;font-weight:bold" width="48">Pts</td></tr>')
    for rk, code, name, sub, pts, col in rows:
        who = (img(code, 20) + '&nbsp;&nbsp;' if code else '') + f'<span style="vertical-align:middle"><b>{E(name)}</b></span>'
        if sub:
            who += f'<br><span style="font-size:12px;color:{GREY}">{E(sub)}</span>'
        o += (f'<tr><td style="border-bottom:1px solid {LINE};color:{GREY}">{rk}</td>'
              f'<td style="border-bottom:1px solid {LINE}">{who}</td>'
              f'<td style="border-bottom:1px solid {LINE}">{bar(round(pts / mx * 100), col, 6)}</td>'
              f'<td align="right" style="border-bottom:1px solid {LINE}"><b>{pts}</b></td></tr>')
    return o + '</table>'

def note(t, color='#8a5a00', bg='#fff6e5'):
    return (f'<table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-top:10px"><tr>'
            f'<td bgcolor="{bg}" style="background:{bg};border-left:3px solid {color};padding:8px 12px;font-size:12px;color:#3a3a3a;border-radius:0 4px 4px 0">{t}</td></tr></table>')

def pill(text, color):
    return (f'<span style="background:{color};color:#ffffff;font-size:11px;font-weight:bold;padding:2px 8px;border-radius:10px">{E(text)}</span>')


RUGBY='🏉'; F1ICO='🏎️'; MOTO='🏍️'
def zone_badge(rk, col):
    return f'<span style="display:inline-block;min-width:22px;text-align:center;background:{col};color:#ffffff;font-size:12px;font-weight:bold;padding:2px 0;border-radius:11px">{rk}</span>'

def standings(headers, rows, accent):
    # rows: list of (cells list, zone_color)
    o = f'<table width="100%" cellpadding="5" cellspacing="0" border="0" style="border-collapse:collapse;font-size:13px"><tr>'
    for i, h in enumerate(headers):
        al = 'left' if i < 2 else 'right'
        o += f'<td align="{al}" style="border-bottom:2px solid {accent};color:{GREY};font-size:11px;font-weight:bold">{E(h)}</td>'
    o += '</tr>'
    for cells, col in rows:
        o += '<tr>'
        for i, c in enumerate(cells):
            al = 'left' if i < 2 else 'right'
            o += f'<td align="{al}" style="border-bottom:1px solid {LINE}">{c}</td>'
        o += '</tr>'
    return o + '</table>'

def legend(items):
    return '<div style="font-size:11px;color:%s;margin-top:8px;line-height:1.8">' % GREY + ' &nbsp; '.join(
        f'<span style="display:inline-block;width:10px;height:10px;background:{c};border-radius:5px"></span>&nbsp;{E(t)}' for c, t in items) + '</div>'

CODES = {'Toulouse':'TLS','Pau':'PAU','Montpellier':'MHR','Bordeaux-Bègles':'UBB','Toulon':'RCT','Lyon':'LOU','Bayonne':'AB',
         'Clermont':'ASM','La Rochelle':'SR','Stade Français':'SFP','Racing 92':'R92','Castres':'CO','Perpignan':'USP','Vannes':'RCV'}
def tl(name, bold=False):
    c = CODES.get(name)
    n = f'<b>{E(name)}</b>' if bold else E(name)
    if c:
        return f'{img(c, 20)}&nbsp;&nbsp;<span style="vertical-align:middle">{n}</span>'
    return f'<span style="display:inline-block;width:20px"></span>&nbsp;&nbsp;<span style="vertical-align:middle">{n}</span>'


# ======== compact overrides ========
def band(title, color, sub=''):
    t = f'<b>{E(title)}</b>' + (f' <span style="font-size:13px">· {E(sub)}</span>' if sub else '')
    return f'<table width="100%" cellspacing="0" cellpadding="0" style="margin-top:24px"><tr><td bgcolor="{color}" style="padding:11px 16px;color:#fff;font-size:18px">{t}</td></tr></table>'

def card(inner, accent, title=None, sub=None, icon=''):
    t = ''
    if title:
        t = f'<div style="font-size:16px;color:{NAVY};margin-bottom:8px"><b>' + (f'{icon}&nbsp;' if icon else '') + f'{E(title)}</b>' + (f' <span style="font-size:12px;color:{GREY}">{E(sub)}</span>' if sub else '') + '</div>'
    return (f'<table width="100%" cellspacing="0" cellpadding="0" style="margin-top:12px"><tr><td width="5" bgcolor="{accent}" style="font-size:1px">&nbsp;</td>'
            f'<td bgcolor="#fff" style="border:1px solid {LINE};border-left:0;padding:14px 12px">{t}{inner}</td></tr></table>')

def note(t, color='#8a5a00', bg='#fff6e5'):
    return f'<table width="100%" cellspacing="0" cellpadding="8" style="margin-top:10px"><tr><td bgcolor="{bg}" style="border-left:3px solid {color};font-size:12px;color:#3a3a3a">{t}</td></tr></table>'

def bar(pct, color, h=8):
    pct = max(1, min(100, pct)); r = 100 - pct
    c = f'<td width="{pct}%" bgcolor="{color}" height="{h}" style="font-size:1px;line-height:1px">&nbsp;</td>'
    if r:
        c += f'<td bgcolor="#e8ebf0" style="font-size:1px;line-height:1px">&nbsp;</td>'
    return f'<table width="100%" cellspacing="0" cellpadding="0"><tr>{c}</tr></table>'

def progress(label, pct, color, right_label):
    return (f'<table width="100%" cellspacing="0" cellpadding="0" style="margin-bottom:10px"><tr><td style="font-size:13px;color:{GREY};padding-bottom:4px">{E(label)}</td>'
            f'<td align="right" style="font-size:13px;color:{NAVY};padding-bottom:4px"><b>{E(right_label)}</b></td></tr><tr><td colspan="2">{bar(pct, color, 9)}</td></tr></table>')

def _tbl(headers, rows, accent, aligns, fs, hfs):
    n = len(headers)
    o = f'<table width="100%" cellspacing="0" cellpadding="6" style="border-collapse:collapse;font-size:{fs}px"><tr style="border-bottom:2px solid {accent};color:{GREY};font-size:{hfs}px">'
    for h, a in zip(headers, aligns):
        o += (f'<td align={a}>' if a != 'left' else '<td>') + f'<b>{E(h)}</b></td>'
    o += '</tr>'
    for r in rows:
        if isinstance(r, str):
            o += f'<tr><td colspan="{n}" bgcolor="{BG}" style="font-size:12px;color:{GREY}"><b>{E(r)}</b></td></tr>'
            continue
        o += f'<tr style="border-bottom:1px solid {LINE}">' + ''.join((f'<td align={a}>' if a != 'left' else '<td>') + f'{c}</td>' for c, a in zip(r, aligns)) + '</tr>'
    return o + '</table>'

def table(headers, rows, accent, aligns=None):
    return _tbl(headers, rows, accent, aligns or ['left'] * len(headers), 14, 12)

def standings(headers, rows, accent):
    al = ['left', 'left'] + ['right'] * (len(headers) - 2)
    return _tbl(headers, [c for c, _ in rows], accent, al, 13, 11)

def pts_table(rows, accent, header):
    mx = max(r[4] for r in rows)
    body = []
    for rk, code, name, sub, pts, col in rows:
        who = (img(code, 20) + '&nbsp;' if code else '') + f'<b>{E(name)}</b>' + (f'<br><span style="font-size:12px;color:{GREY}">{E(sub)}</span>' if sub else '')
        body.append([rk, who, bar(round(pts / mx * 100), col, 6), f'<b>{pts}</b>'])
    o = _tbl(['#', header, '', 'Pts'], body, accent, ['left', 'left', 'left', 'right'], 14, 12)
    return o.replace('<td align="left"><b></b></td>', '<td width="28%"></td>')

def zone_badge(rk, col):
    return f'<b style="background:{col};color:#fff;font-size:12px">&nbsp;{rk}&nbsp;</b>'

CODES.update({'Glasgow':'GLA','Glasgow Warriors':'GLA','Leinster':'LEI','Leicester':'LEC','Sale':'SAL','Connacht':'CON','Saracens':'SAR','Exeter':'EXE','Lions':'LIO','Munster':'MUN','Stormers':'STO','Gloucester':'GLO','Bristol':'BRI','Bulls':'BUL','Northampton':'NOR','Bath':'BAT','Cardiff':'CAR'})
def tr_(name, bold=False):
    c = CODES.get(name)
    n = f'<b>{E(name)}</b>' if bold else E(name)
    return n + '&nbsp;' + (img(c, 20) if c else '')

def tl(name, bold=False):
    c = CODES.get(name)
    n = f'<b>{E(name)}</b>' if bold else E(name)
    return (img(c, 20) if c else '&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;') + '&nbsp;' + n

def team(code, name):
    return img(code, 20) + '&nbsp;' + E(name)

C_T14 = '#1b5fa8'; C_PRO = '#0e7c66'; C_NEXT = '#6b3fa0'; C_ANX = '#5b6472'
C_F1 = '#d1202f'; C_MGP = '#e07b00'; C_NC = '#1d7a46'
TEAMCOL = {"MER": "#309182", "FER": "#de2a2a", "RBR": "#3666ba", "MCL": "#f67e1e"}

P = []
# En-tête
P.append(f'<table width="100%" cellspacing="0" cellpadding="0"><tr><td bgcolor="{NAVY}" style="padding:20px 22px"><div style="font-size:26px;color:#fff"><b>Sport · Résultats et programme</b></div><div style="font-size:13px;color:#cfd6e4;margin-top:6px">Week-end du 19 au 20 décembre 2026 · programme du 21 au 27 décembre · heures de Paris</div></td></tr></table>')
P.append(note('<b>MAIL DE TEST 10 (sans images : pastilles de texte)</b> (aperçu). Bordeaux-Bègles–Pau se joue dimanche 20 à 21h05 : le classement Top 14 sera mis à jour dans la version du lundi. Vérifie ça avant d\'agir : voir les remarques en orange.'))

# 1 En cours
P.append(band('1 · En cours', C_T14, 'Top 14'))
P.append(card(progress('Saison régulière', 46, C_T14, 'Journée 12 sur 26'), C_T14))
rows = []
last = None
for day, h, hn, sc, a, an in [
    ('Samedi 19 décembre', 'LOU', 'Lyon', '28-15', 'RCT', 'Toulon'),
    ('Samedi 19 décembre', 'AB', 'Bayonne', '68-27', 'USP', 'Perpignan'),
    ('Samedi 19 décembre', 'ASM', 'Clermont', '20-16', 'MHR', 'Montpellier'),
    ('Samedi 19 décembre', 'SR', 'La Rochelle', '12-25', 'CO', 'Castres'),
    ('Samedi 19 décembre', 'R92', 'Racing 92', '44-34', 'RCV', 'Vannes'),
    ('Samedi 19 décembre', 'SFP', 'Stade Français', '32-28', 'TLS', 'Toulouse'),
    ('Dimanche 20 décembre', 'UBB', 'Bordeaux-Bègles', 'à jouer<br>21h05', 'PAU', 'Pau')]:
    if day != last:
        rows.append(day); last = day
    rows.append([team(h, hn), f'<b style="color:{C_T14}">{sc}</b>', team(a, an)])
P.append(card(table(['Domicile', 'Score', 'Extérieur'], rows, C_T14, ['left', 'center', 'left']), C_T14, 'Top 14 · résultats journée 12', None, RUGBY))
G1='#1a7f4b'; G2='#1b5fa8'; G3='#9aa3b0'; G4='#e07b00'; G5='#c62828'
T14 = [('Toulouse',38,12,8,0,4,'+68'),('Pau',37,11,8,0,3,'+128'),('Lyon',36,12,8,0,4,'+44'),('Montpellier',33,12,7,0,5,'+91'),
       ('Bordeaux-Bègles',32,11,7,0,4,'+82'),('Toulon',31,12,6,0,6,'+17'),('Bayonne',29,12,6,0,6,'+17'),('Clermont',28,12,6,0,6,'-2'),
       ('La Rochelle',26,12,6,0,6,'-34'),('Stade Français',25,12,5,1,6,'-52'),('Racing 92',23,12,5,0,7,'-66'),('Castres',19,12,4,0,8,'-98'),
       ('Perpignan',16,12,3,0,9,'-129'),('Vannes',16,12,3,1,8,'-66')]
trows = []
for i, (n, pts, j, g, nn, pp, d) in enumerate(T14, 1):
    col = G1 if i <= 2 else G2 if i <= 6 else G4 if i == 13 else G5 if i == 14 else G3
    trows.append(([zone_badge(i, col), tl(n, True), f'<b>{pts}</b>', j, f'{g}-{nn}-{pp}', d], col))
P.append(card(standings(['#', 'Équipe', 'Pts', 'J', 'G-N-P', 'Diff'], trows, C_T14)
    + legend([(G1, 'demi-finales directes'), (G2, 'barrages'), (G4, 'barrage de maintien'), (G5, 'relégation')])
    + note('G-N-P : victoires, nuls, défaites. Classement après la journée 12, sauf Bordeaux-Bègles–Pau (dim. 21h05) : Pau et Bordeaux-Bègles ont 11 matchs. Source : itsrugby.fr, à vérifier sur top14.lnr.fr. Vérifie ça avant d\'agir : zones de qualification et de relégation.'),
    C_T14, 'Top 14 · classement complet', '14 équipes', RUGBY))

# Champions Cup
P.append(card(progress('Phase de poules', 50, '#0b3d91', 'Journée 2 sur 4'), '#0b3d91'))
POOLS = [
 ('Poule 1', [('Glasgow Warriors',2,2,0,0,'+51',10),('Leinster',2,1,0,1,'+22',6),('Pau',2,1,0,1,'-7',5),('Leicester',2,1,0,1,'-10',4),('Sale',2,1,0,1,'-17',4),('Clermont',2,0,0,2,'-39',0)],
  [('Journée 1',['Sale 27–47 Glasgow','Clermont 23–48 Leinster','Pau 41–17 Leicester']),('Journée 2',['Glasgow 43–12 Pau','Leicester 28–14 Clermont','Leinster 31–34 Sale'])]),
 ('Poule 2', [('Toulouse',2,2,0,0,'+24',9),('La Rochelle',2,2,0,0,'+20',9),('Connacht',2,2,0,0,'+18',8),('Saracens',2,0,0,2,'-12',1),('Exeter',2,0,0,2,'-12',1),('Lions',2,0,0,2,'-38',0)],
  [('Journée 1',['La Rochelle 31–14 Lions','Connacht 45–36 Saracens','Toulouse 43–40 Exeter']),('Journée 2',['Lions 7–28 Toulouse','Saracens 26–29 La Rochelle','Exeter 19–28 Connacht'])]),
 ('Poule 3', [('Munster',2,2,0,0,'+9',8),('Bordeaux-Bègles',2,1,1,0,'+14',7),('Stormers',2,1,0,1,'+23',5),('Racing 92',2,1,0,1,'+20',5),('Gloucester',2,0,1,1,'-28',2),('Bristol',2,0,0,2,'-38',1)],
  [('Journée 1',['Gloucester 36–36 Bordeaux-Bègles','Stormers 49–12 Bristol','Munster 33–25 Racing 92']),('Journée 2',['Bristol 14–15 Munster','Bordeaux-Bègles 31–17 Stormers','Racing 92 52–24 Gloucester'])]),
 ('Poule 4', [('Bulls',2,2,0,0,'+39',9),('Northampton',2,2,0,0,'+23',8),('Montpellier',2,1,0,1,'+15',5),('Bath',2,1,0,1,'-13',4),('Cardiff',2,0,0,2,'-21',1),('Stade Français',2,0,0,2,'-43',1)],
  [('Journée 1',['Bulls 56–20 Stade Français','Bath 14–32 Montpellier','Northampton 28–12 Cardiff']),('Journée 2',['Stade Français 31–38 Northampton','Montpellier 26–29 Bulls','Cardiff 35–40 Bath'])]),
]
CC = '#0b3d91'
for pname, teams, res in POOLS:
    rows = []
    for i, (n, j, g, nn, pp, d, pts) in enumerate(teams, 1):
        col = G1 if i <= 4 else G3
        rows.append(([zone_badge(i, col), tl(n, True), f'<b>{pts}</b>', j, f'{g}-{nn}-{pp}', d], col))
    inner = standings(['#', 'Équipe', 'Pts', 'J', 'G-N-P', 'Diff'], rows, CC)
    import re
    DATES = {'Journée 1': '16-18 oct.', 'Journée 2': '11-13 déc.'}
    rrows = []
    for jn, ms in res:
        rrows.append(f'{jn} · {DATES[jn]}')
        for m in ms:
            h, sa, sb, a = re.match(r'(.+?) (\d+)–(\d+) (.+)', m).groups()
            hw, aw = int(sa) > int(sb), int(sb) > int(sa)
            hn = tr_(h, hw)
            an = tl(a, aw)
            rrows.append([hn, f'<b style="color:{CC}">{sa}–{sb}</b>', an])
    inner += f'<div style="font-size:13px;font-weight:bold;color:{NAVY};margin:14px 0 4px 0">Résultats</div>'
    inner += table(['Domicile', 'Score', 'Extérieur'], rrows, CC, ['right', 'center', 'left'])
    P.append(card(inner, CC, f'Champions Cup · {pname}', None, RUGBY))
P.append(note('Champions Cup : classements d\'après itsrugby.fr. Les points diffèrent selon les sources (ex. poule 1 : Leinster 6 ou 7, Sale 4 ou 6). Vérifie ça avant d\'agir sur epcrugby.com. Les 4 premiers de chaque poule se qualifient pour les huitièmes (début avril 2027, d\'après Wikipédia).'))

# 2 Programme
P.append(band('2 · Programme de la semaine', C_PRO, '21 au 27 décembre'))
prog = []
for h, h1, n1, h2, n2, ch in [
    ('14:00', 'PAU', 'Pau', 'ASM', 'Clermont', 'Canal+'),
    ('16:00', 'CO', 'Castres', 'UBB', 'Bordeaux-Bègles', 'Canal+ Live'),
    ('16:00', 'MHR', 'Montpellier', 'AB', 'Bayonne', 'Canal+ Live'),
    ('16:00', 'USP', 'Perpignan', 'LOU', 'Lyon', 'Canal+ Sport'),
    ('16:00', 'RCV', 'Vannes', 'SR', 'La Rochelle', 'Canal+ Live'),
    ('18:05', 'R92', 'Racing 92', 'SFP', 'Stade Français', 'Canal+ Sport'),
    ('21:05', 'TLS', 'Toulouse', 'RCT', 'Toulon', 'Canal+')]:
    prog.append([f'<b style="color:{C_PRO}">{h}</b><br><span style="color:{GREY};font-size:11px">{ch}</span>', team(h1, n1), team(h2, n2)])
P.append(card(table(['Heure', 'Domicile', 'Extérieur'], prog, C_PRO, ['left', 'left', 'left']) +
              note('Les 7 matchs se jouent le dimanche. Horaires d\'après Ouest-France et Rugby Scope ; allrugby.com affiche une heure de plus. Vérifie ça avant d\'agir.'),
              C_PRO, 'Top 14 · journée 13', 'dimanche 27 décembre', RUGBY))
P.append(f'<div style="font-size:13px;color:{GREY};margin-top:10px">Pas d\'événement cette semaine : F1, MotoGP, 6 Nations, XV de France.</div>')

# 3 À venir
P.append(band('3 · À venir', C_NEXT))
P.append(card(
    f'<div style="font-size:14px;line-height:1.6">'
    f'{pill("5 fév.", C_NEXT)}&nbsp; <b>Tournoi des 6 Nations 2027</b> : coup d\'envoi, {team("IRL", "Irlande")} – {team("ENG", "Angleterre")}<br>'
    f'{pill("6 fév.", C_NEXT)}&nbsp; <b>XV de France</b> : {team("FRA", "France")} – {team("WAL", "Pays de Galles")}, Stade de France, 17h40<br>'
    f'{pill("8-10 janv.", C_NEXT)}&nbsp; <b>Champions Cup, journée 3</b> : Leinster–Pau, Connacht–Toulouse, Montpellier–Northampton, Exeter–La Rochelle, Racing 92–Bristol, Bordeaux-Bègles–Munster, Stade Français–Cardiff, Sale–Clermont. Journée 4 : 15-17 janv.</div>'
    + note('Heures et chaînes à confirmer. Vérifie ça avant d\'agir.'), C_NEXT))

# Annexe
P.append(band('Annexe · compétitions terminées en 2026', C_ANX, 'retirées à partir du 1er janvier 2027'))

# F1
P.append(card(progress('Saison 2026', 100, C_F1, 'Terminée · dernier GP : Abu Dhabi, 6 déc.') +
    table(['#', 'GP d\'Abu Dhabi · 6 déc.', ''], [
        ['1', 'Max Verstappen', team('RBR', 'Red Bull')],
        ['2', 'Oscar Piastri', team('MCL', 'McLaren')],
        ['3', 'Kimi Antonelli', team('MER', 'Mercedes')],
        ['4', 'George Russell', team('MER', 'Mercedes')],
        ['5', 'Lando Norris', team('MCL', 'McLaren')]], C_F1) , C_F1, 'Formule 1', 'GP d\'Abu Dhabi', F1ICO))
P.append(card(pts_table([
    (1, 'MER', 'Kimi Antonelli', 'champion du monde', 442, TEAMCOL['MER']),
    (2, 'RBR', 'Max Verstappen', '', 341, TEAMCOL['RBR']),
    (3, 'MER', 'George Russell', '', 292, TEAMCOL['MER']),
    (4, 'MCL', 'Lando Norris', '', 286, TEAMCOL['MCL']),
    (5, 'FER', 'Lewis Hamilton', '', 283, TEAMCOL['FER'])], C_F1, 'Pilotes') +
    note('Constructeurs : Mercedes champion (734), Ferrari 2e (545). 3e place Red Bull ou McLaren : sources contradictoires, vérifie ça avant d\'agir. Norris : pénalité appliquée après la course.'),
    C_F1, 'Formule 1 · championnat pilotes', None, F1ICO))

# MotoGP
P.append(card(progress('Saison 2026', 100, C_MGP, 'Terminée · dernier GP : Valence, 29 nov.') +
    table(['#', 'GP de Valence', 'Équipe'], [
        ['1', 'Raúl Fernández', 'Trackhouse Aprilia'], ['2', 'Marc Márquez', 'Ducati Lenovo'],
        ['3', 'Pedro Acosta', 'Red Bull KTM'], ['4', 'Marco Bezzecchi', 'Aprilia Racing']], C_MGP), C_MGP, 'MotoGP', 'GP de Valence', MOTO))
P.append(card(pts_table([
    (1, None, 'Marc Márquez', 'champion du monde', 459, C_MGP),
    (2, None, 'Marco Bezzecchi', '', 419, C_MGP),
    (3, None, 'Jorge Martín', '', 416, C_MGP),
    (4, None, 'Pedro Acosta', '', 334, C_MGP),
    (5, None, 'Ai Ogura', '', 325, C_MGP)], C_MGP, 'Pilotes') +
    note('Aprilia remporte le titre constructeurs. Márquez a annoncé sa retraite à Valence : vérifie ça avant d\'agir (une seule source pour le classement final). Sprint du 28 nov. : Bezzecchi, Martín, Bastianini.'),
    C_MGP, 'MotoGP · championnat pilotes', None, MOTO))

# Nations Championship
nc = []
last = None
for day, h1, n1, sc, h2, n2 in [
    ('Dimanche 29 novembre', 'FRA', 'France', '40-34', 'RSA', 'Afrique du Sud'),
    ('Samedi 28 novembre', 'ENG', 'Angleterre', '8-26', 'NZL', 'Nouvelle-Zélande'),
    ('Dimanche 29 novembre', 'SCO', 'Écosse', '26-34', 'ARG', 'Argentine'),
    ('Vendredi 27 novembre', 'IRL', 'Irlande', '38-14', 'AUS', 'Australie'),
    ('Samedi 28 novembre', 'WAL', 'Pays de Galles', '40-10', 'JPN', 'Japon'),
    ('Vendredi 27 novembre', 'ITA', 'Italie', '23-21', 'FIJ', 'Fidji')]:
    nc.append([team(h1, n1), f'<b style="color:{C_NC}">{sc}</b>', team(h2, n2), day])
nc.sort(key=lambda r: ['Vendredi 27 novembre','Samedi 28 novembre','Dimanche 29 novembre'].index(r[3]))
rows2 = []; last = None
for r in nc:
    if r[3] != last:
        rows2.append(r[3]); last = r[3]
    rows2.append(r[:3])
nc = rows2
P.append(card(table(['Domicile', 'Score', 'Extérieur'], nc, C_NC, ['left', 'center', 'left']) +
    note('La France remporte le Nations Championship (finale 40-34). Les 5 autres scores viennent d\'une seule source (Sky Sports). Vérifie ça avant d\'agir.'),
    C_NC, 'Nations Championship · Finals Weekend', 'Twickenham, 27-29 nov.', RUGBY))

P.append(f'<div style="font-size:11px;color:{GREY};margin-top:22px;line-height:1.5">Sources : top14.lnr.fr, rugbypass.com, ouest-france.fr, rugbyscope.fr, formula1.com, gpfans.com, silverstone.co.uk, crash.net, dicodusport.fr, skysports.com. Données compilées par Claude depuis des pages web, pas depuis un flux officiel.</div>')

inner = ''.join(P)
body = (f'<table width="100%" cellspacing="0" cellpadding="0" bgcolor="{BG}"><tr><td align="center" style="padding:12px 6px">'
        f'<table width="600" cellspacing="0" cellpadding="0" style="max-width:600px;width:100%;font-family:Arial,Helvetica,sans-serif;color:#1c2330"><tr><td>{inner}</td></tr></table></td></tr></table>')
if MODE == 'preview':
    doc = '<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Aperçu mail sport</title></head><body style="margin:0">' + body + '</body></html>'
    open('/home/claude/mail/mail2_preview.html', 'w', encoding='utf-8').write(doc)
else:
    open('/home/claude/mail/mail2.html', 'w', encoding='utf-8').write(body)
    json.dump(used, open('/home/claude/mail/mail2_logos.json', 'w'))
print(MODE, len(body), len(used), 'logos', hashlib.sha256(body.encode()).hexdigest())
