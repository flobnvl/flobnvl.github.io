"""Book PDF à joindre aux candidatures : doc/book-florentin-banneville.pdf
Généré à partir du site (mêmes projets, mêmes affiches). Ne reprend que des faits (titres, années, clubs, statut),
pas les briefs tant qu'ils ne sont pas validés.  python3 build/book.py   (après build.py)"""
import os, json, html
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = lambda *a: os.path.join(ROOT, *a)
E = lambda s: html.escape(str(s or ''))
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page()
    pg.goto('file://' + P('index.html') + '#/regie'); pg.wait_for_timeout(1200)
    data = pg.evaluate("""() => ({items: ITEMS.map(i => ({slug:i.slug, t:i.t, y:i.y, st:i.st, tech:i.tech, salle:i.salle, r:i.r})),
        proj: PROJECTS.map(g => ({name:g.name, sub:g.sub, items:g.items})),
        bio: [...document.querySelectorAll('#regie p')].map(p => p.innerText).filter(t => /^(Designer graphique|Étudiant)/.test(t)).slice(0, 2)})""")
    items, proj = data['items'], data['proj']
    inproj = {i for g in proj for i in g['items']}
    for i, it in enumerate(items):
        if i not in inproj: proj.append({'name': it['t'].split(' — ')[0], 'sub': it['salle'], 'items': [i], 'solo': True})
    nproj = sum(1 for g in proj if not g.get('solo'))
    nof = sum(1 for it in items if it['st'] == 'Officielle')
    css = f"""
@font-face{{font-family:BS;font-weight:900;src:url(file://{P('fonts','big-shoulders-display-900.woff2')})}}
@font-face{{font-family:IT;font-weight:400;src:url(file://{P('fonts','inter-tight-400.woff2')})}}
@font-face{{font-family:IT;font-weight:600;src:url(file://{P('fonts','inter-tight-600.woff2')})}}
@page{{size:297mm 210mm;margin:0}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:IT,sans-serif;color:#f5f5f7;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.pg{{width:297mm;height:210mm;padding:16mm 18mm;position:relative;overflow:hidden;page-break-after:always;
  background:linear-gradient(110deg,#0a0b0d 35%,#0b2140 100%)}}
.k{{font-size:9pt;letter-spacing:.14em;text-transform:uppercase;color:#91A1B4}}
h1,h2{{font-family:BS,Impact,sans-serif;font-weight:900;text-transform:uppercase;line-height:.92}}
h1{{font-size:66pt}} h2{{font-size:40pt;margin:3mm 0 2mm}}
.sub{{font-size:13pt;color:#c9d1dc}}
.foot{{position:absolute;left:18mm;right:18mm;bottom:9mm;display:flex;justify-content:space-between;font-size:8pt;color:#91A1B4}}
.row{{display:flex;gap:6mm;align-items:center;justify-content:center;position:absolute;left:18mm;right:18mm;bottom:18mm;top:58mm}}
.row figure{{display:flex;flex-direction:column;align-items:center;gap:2mm;max-height:100%;justify-content:center}}
.row img{{max-height:118mm;max-width:100%;border-radius:2.5mm;box-shadow:0 3mm 8mm rgba(0,0,0,.5)}}
.row figcaption{{font-size:8pt;color:#c9d1dc;text-align:center}}
.grid{{position:absolute;left:18mm;right:18mm;top:52mm;bottom:16mm;display:grid;grid-template-columns:repeat(7,1fr);gap:4mm;align-items:center;justify-items:center}}
.grid img{{max-width:100%;max-height:62mm;border-radius:2mm}}
.chip{{display:inline-block;border:1px solid rgba(255,255,255,.5);border-radius:99px;padding:1mm 3.5mm;font-size:8.5pt;margin-right:2mm;margin-top:3mm}}
.stats{{display:flex;gap:6mm;margin-top:10mm}} .stats div{{border:1px solid rgba(255,255,255,.18);border-radius:4mm;padding:4mm 6mm;min-width:38mm}}
.stats b{{font-family:BS;font-size:30pt;display:block}} .stats span{{font-size:9pt;color:#c9d1dc}}
p.bio{{font-size:11.5pt;line-height:1.5;max-width:170mm;margin-top:5mm;color:#e4e8ee}}
.contact td{{padding:2.2mm 8mm 2.2mm 0;font-size:12pt}} .contact td:first-child{{color:#91A1B4;font-size:9pt;text-transform:uppercase;letter-spacing:.12em}}
"""
    from PIL import Image
    TMP = P('build', '_book_img'); os.makedirs(TMP, exist_ok=True)
    def jpg(kind, s, h):   # JPEG léger : le PDF garde le JPEG tel quel (sinon 60 Mo)
        out = os.path.join(TMP, f'{kind}-{s}.jpg')
        if not os.path.exists(out):
            im = Image.open(P('img', kind, s + '.webp')).convert('RGB'); im.thumbnail((h * 2, h)); im.save(out, quality=80, optimize=True)
        return 'file://' + out
    F = lambda s: jpg('f', s, 1100)
    T = lambda s: jpg('t', s, 600)
    total = len(proj) + 3
    foot = lambda n: f'<div class="foot"><span>Florentin Banneville — Portfolio</span><span>flobnvl.github.io · {n} / {total}</span></div>'
    pages = []
    cover = [items[i] for g in proj for i in g['items'][:1]][:5]
    pages.append(f"""<section class="pg"><span class="k">Book · {len(items)} affiches · {nproj} projets</span>
<h1 style="margin-top:8mm">Florentin<br>Banneville</h1><p class="sub" style="margin-top:5mm">Designer graphique et chargé de communication, spécialisé sport</p>
<div class="row" style="top:auto;height:92mm;left:120mm">{''.join(f'<figure><img src="{T(it["slug"])}"></figure>' for it in cover[:4])}</div>{foot(1)}</section>""")
    bio = ''.join(f'<p class="bio">{E(t)}</p>' for t in data['bio'])
    pages.append(f"""<section class="pg"><span class="k">Profil</span><h2>Sur le terrain et derrière l'écran</h2>{bio}
<div class="stats"><div><b>{len(items)}</b><span>affiches</span></div><div><b>{nof}</b><span>utilisées par des clubs</span></div><div><b>{nproj}</b><span>projets</span></div><div><b>2022</b><span>première affiche</span></div></div>{foot(2)}</section>""")
    for n, g in enumerate(proj, 3):
        its = [items[i] for i in g['items']]; off = sum(1 for it in its if it['st'] == 'Officielle')
        years = sorted({it['y'] for it in its}); tech = sorted({it['tech'] for it in its})
        chips = f'<span class="chip">{len(its)} affiche{"s" if len(its) > 1 else ""}</span><span class="chip">{" · ".join(years)}</span><span class="chip">{" · ".join(tech)}</span>' + (f'<span class="chip">{"Affiche officielle" if off == 1 and len(its) == 1 else f"{off} utilisée{"s" if off > 1 else ""} par le club"}</span>' if off else '<span class="chip">Création personnelle</span>')
        if len(its) > 6:
            body = '<div class="grid">' + ''.join(f'<img src="{T(it["slug"])}">' for it in its) + '</div>'
        else:
            body = '<div class="row">' + ''.join(f'<figure><img src="{F(it["slug"])}"><figcaption>{E(it["t"].split(" — ")[-1] if len(its) > 1 else it["t"])}</figcaption></figure>' for it in its) + '</div>'
        pages.append(f'<section class="pg"><span class="k">{'Hors projet' if g.get('solo') else f'Projet {n - 2:02d} / {nproj:02d}'}</span><h2>{E(g["name"])}</h2><p class="sub">{E(g["sub"])}</p><div>{chips}</div>{body}{foot(n)}</section>')
    pages.append(f"""<section class="pg"><span class="k">Contact</span><h2 style="font-size:56pt;margin-top:6mm">On en parle ?</h2>
<table class="contact" style="margin-top:10mm"><tr><td>Portfolio</td><td>flobnvl.github.io</td></tr><tr><td>E-mail</td><td>florentin.banneville@gmail.com</td></tr>
<tr><td>LinkedIn</td><td>linkedin.com/in/florentin-banneville</td></tr><tr><td>Instagram</td><td>@fl0w_design_</td></tr></table>
<p class="sub" style="margin-top:10mm">En alternance chez House Of Codesign · ouvert aux projets avec des clubs.</p>{foot(total)}</section>""")
    open(P('build', '_book.html'), 'w', encoding='utf-8').write(f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><style>{css}</style></head><body>{"".join(pages)}</body></html>')
    pg.goto('file://' + P('build', '_book.html')); pg.wait_for_timeout(1500)
    os.makedirs(P('doc'), exist_ok=True)
    pg.pdf(path=P('doc', 'book-florentin-banneville.pdf'), width='297mm', height='210mm', print_background=True)
    b.close()
os.remove(P('build', '_book.html'))
import shutil; shutil.rmtree(P('build', '_book_img'), ignore_errors=True)
print('book :', total, 'pages →', P('doc', 'book-florentin-banneville.pdf'))
