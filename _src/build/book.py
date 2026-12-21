"""Book PDF : doc/book-florentin-banneville.pdf  (format écran paysage 16:10)

  python3 build/book.py          (après build.py)

- Les TEXTES sont dans build/book.json : description de chaque projet, rôle, intro, méthode, profil, contact.
  Modifie-les librement puis relance. « valide »: false = texte provisoire de Claude (non affiché dans le PDF).
- Les AFFICHES, plaques et images viennent du site (build/contenu.json, img/).
"""
import os, json, html, re, shutil
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
E = lambda s: html.escape(str(s or ''))
B = json.load(open(P('build', 'book.json'), encoding='utf-8'))
ITEMS = json.load(open(P('build', 'contenu.json'), encoding='utf-8'))
BY = {it['slug']: it for it in ITEMS}
TPL = open(P('template3.html'), encoding='utf-8').read()
_i = TPL.find('const LDESC = {'); _j = TPL.find('};', _i)
LDESC = {k.replace("\\'", "'"): (a or b).replace("\\'", "'") for k, a, b in
         re.findall(r"'((?:[^'\\]|\\.)*)'\s*:\s*(?:'((?:[^'\\]|\\.)*)'|\"((?:[^\"\\]|\\.)*)\")", TPL[_i + 15:_j])}

TMP = P('build', '_book'); shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP)
_n = [0]
def jpg(src, h=None, w=None, bg=(10, 15, 23), crop=None, q=84):
    """Image du site → JPEG léger à la bonne taille (le PDF garde le JPEG tel quel)."""
    im = Image.open(P(src) if not os.path.isabs(src) else src)
    if crop: W, H = im.size; im = im.crop((int(crop[0] * W), int(crop[1] * H), int(crop[2] * W), int(crop[3] * H)))
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA'); base = Image.new('RGB', im.size, bg); base.paste(im, mask=im.split()[3]); im = base
    else: im = im.convert('RGB')
    if h: im.thumbnail((10_000, int(h * 1.6)), Image.LANCZOS)
    if w: im.thumbnail((int(w * 1.6), 10_000), Image.LANCZOS)
    _n[0] += 1; out = os.path.join(TMP, f'{_n[0]:04d}.jpg'); im.save(out, quality=q, optimize=True, progressive=True)
    return 'file://' + out
def stage(slug, k, h):
    """Affiche reconstruite avec les k premières plaques (anatomie)."""
    L = BY[slug]['L']; base = None
    for f, _ in L[:k]:
        im = Image.open(P('img', 'l', f)).convert('RGBA')
        if base is None: base = Image.new('RGBA', im.size, (28, 32, 40, 255))
        base.alpha_composite(im)
    _n[0] += 1; out = os.path.join(TMP, f'{_n[0]:04d}.png'); base.convert('RGB').save(out)
    return jpg(out, h=h)
F = lambda s, h: jpg(f'img/f/{s}.webp', h=h)
import numpy as np
from PIL import ImageDraw, ImageFilter
def _coeffs(dst, src):
    A = []; Bv = []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); Bv.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); Bv.append(v)
    return np.linalg.solve(np.array(A, float), np.array(Bv, float)).tolist()
def exploded(slug, CW=2200, CH=1300, H=980, bg=(10, 15, 23)):
    """Vue éclatée des plaques de verre (comme sur le site). Renvoie (image, positions x des plaques en %)."""
    L = BY[slug]['L']; n = len(L)
    can = Image.new('RGBA', (CW, CH), bg + (255,))
    w0, h0 = Image.open(P('img', 'l', L[0][0])).size
    pw = int(H * w0 / h0 * .62); step = (CW - pw - 120) / (n - 1) if n > 1 else 0; y0 = (CH - H) // 2; d = H * .08; xs = []
    for k, (fn, _) in enumerate(L):
        im = Image.open(P('img', 'l', fn)).convert('RGBA'); x0 = 60 + k * step
        dst = [(x0, y0 + d), (x0 + pw, y0), (x0 + pw, y0 + H), (x0, y0 + H - d)]
        t = im.transform((CW, CH), Image.PERSPECTIVE, _coeffs(dst, [(0, 0), (w0, 0), (w0, h0), (0, h0)]), Image.BICUBIC)
        sh = Image.new('L', (CW, CH), 0); ImageDraw.Draw(sh).polygon([(x + 34, y + 44) for x, y in dst], fill=130)
        can.paste((0, 0, 0, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(32)))
        g = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); ImageDraw.Draw(g).polygon(dst, fill=(215, 228, 245, 46)); can.alpha_composite(g)
        can.alpha_composite(t)
        g = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gd.line(dst + [dst[0]], fill=(255, 255, 255, 130), width=3); gd.line([dst[1], dst[2]], fill=(255, 255, 255, 230), width=6)
        can.alpha_composite(g); xs.append((x0 + pw * .5) / CW)
    _n[0] += 1; out = os.path.join(TMP, f'{_n[0]:04d}.jpg'); can.convert('RGB').save(out, quality=86, optimize=True, progressive=True)
    return 'file://' + out, xs
title = lambda s: BY[s]['t'].split(' — ')[0]
subt = lambda s: (BY[s]['t'].split(' — ') + [''])[1]
FMT = {0.5625: 'Story 9:16', 0.75: 'Post 3:4', 0.8: 'Post 4:5', 0.707: 'A4', 0.7465: 'Post 3:4', 0.8003: 'Post 4:5'}
fmt = lambda s: FMT.get(BY[s].get('r'), '')
def items_of(spec):
    if isinstance(spec, str) and spec.startswith('salle:'): return [it['slug'] for it in ITEMS if it.get('salle') == spec[6:]]
    return spec

NAVY, BG, INK, PAPER, MUTE = '#022A55', '#91A1B4', '#0B1B2E', '#F3F1EC', '#5E6B7C'
font = lambda f: 'file://' + P('fonts', f)
CSS = f"""
@font-face{{font-family:BS;font-weight:800;src:url({font('big-shoulders-display-800.woff2')})}}
@font-face{{font-family:BS;font-weight:900;src:url({font('big-shoulders-display-900.woff2')})}}
@font-face{{font-family:IT;font-weight:400;src:url({font('inter-tight-400.woff2')})}}
@font-face{{font-family:IT;font-weight:500;src:url({font('inter-tight-500.woff2')})}}
@font-face{{font-family:IT;font-weight:600;src:url({font('inter-tight-600.woff2')})}}
@page{{size:1600px 1000px;margin:0}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{font-family:IT,sans-serif;color:{INK};font-size:16px;line-height:1.55}}
.pg{{width:1600px;height:1000px;position:relative;overflow:hidden;page-break-after:always;background:{PAPER}}}
.dark{{background:#0A0F17;color:#EEF1F5}} .navy{{background:{NAVY};color:#fff}}
.fol{{position:absolute;left:80px;right:80px;top:44px;display:flex;justify-content:space-between;font:600 11px/1 IT;letter-spacing:.18em;text-transform:uppercase;opacity:.55}}
.num{{position:absolute;right:80px;bottom:40px;font:600 12px/1 IT;letter-spacing:.12em;opacity:.55}}
.k{{font:600 12px/1.3 IT;letter-spacing:.18em;text-transform:uppercase;color:{BG}}}
.disp{{font-family:BS;font-weight:900;text-transform:uppercase;line-height:.86;letter-spacing:-.005em}}
.lead{{font-size:21px;line-height:1.55;font-weight:400}}
.txt{{font-size:16px;line-height:1.65}}
.rule{{height:1px;background:currentColor;opacity:.16}}
.meta{{display:grid;grid-template-columns:120px 1fr;row-gap:10px;column-gap:16px;font-size:14.5px}}
.meta dt{{font:600 11px/1.9 IT;letter-spacing:.16em;text-transform:uppercase;opacity:.6}} .meta dd{{font-weight:500}}
.shadow{{box-shadow:0 30px 60px -20px rgba(0,0,0,.55),0 10px 22px -10px rgba(0,0,0,.35)}}
.cap{{font-size:12.5px;line-height:1.4;margin-top:12px}} .cap b{{display:block;font-weight:600;font-size:13.5px}} .cap span{{opacity:.6}}
.tag{{display:inline-block;font:600 10.5px/1 IT;letter-spacing:.12em;text-transform:uppercase;padding:7px 11px;border-radius:99px;border:1px solid currentColor;opacity:.85}}
.op .num,.op .fol span:last-child{{color:#fff;opacity:.75}}
.tag.off{{background:#fff;color:{NAVY};border-color:#fff;opacity:1}}
"""
pages = []; toc = []
def folio(section, dark=False): return f'<div class="fol"><span>Florentin Banneville — {E(B["titre_book"])}</span><span>{E(section)}</span></div>'
def num(): return f'<div class="num">{len(pages) + 1:02d}</div>'
def page(cls, section, inner, nofolio=False):
    pages.append(f'<section class="pg {cls}">{"" if nofolio else folio(section)}{inner}{"" if nofolio else num()}</section>')

# ---------- 1. couverture ----------
cov = ['as-burdigala-matchday', 'job-s-not-finished', 'playoff-mode-activated-hermine-de-nantes-vs-ada-blois', 'conference-finals-spurs-vs-thunder', 'we-are-back-montee-en-regional-2']
fan = ''.join(f'<img class="shadow" src="{F(s, 560)}" style="position:absolute;height:{h}px;left:{x}px;top:{y}px;transform:rotate({r}deg);border-radius:6px">'
              for s, (x, y, h, r) in zip(cov, [(0, 190, 420, -9), (200, 130, 480, -4), (390, 80, 540, 1), (640, 130, 480, 6), (820, 200, 420, 10)]))
page('navy', '', f"""
<div style="position:absolute;left:0;top:0;width:1600px;height:1000px;background:radial-gradient(120% 90% at 80% 10%,#0B3D77 0%,{NAVY} 45%,#011630 100%)"></div>
<div style="position:absolute;left:560px;top:0;width:1000px;height:900px">{fan}</div>
<div style="position:absolute;left:80px;top:72px" class="k">{E(B['titre_book'])} · Portfolio</div>
<div style="position:absolute;left:80px;bottom:96px;width:620px">
  <h1 class="disp" style="font-size:112px;color:#fff">Florentin<br>Banneville</h1>
  <p class="lead" style="margin-top:26px;color:#D8E0EA;max-width:640px">{E(B['accroche'])}</p>
</div>
<div style="position:absolute;right:80px;bottom:60px;text-align:right;font:500 13px/1.7 IT;color:#C9D3DF">{E(B['contact']['site'])}<br>{E(B['contact']['email'])}</div>
""", nofolio=True)

# ---------- 2. sommaire + intro ----------
NOFF = sum(1 for it in ITEMS if it['st'] == 'Officielle')
toc_slot = len(pages)
pages.append('__TOC__')

# ---------- 3. profil ----------
pr = B['profil']
def _pd(x): return f'<p style="font-size:13.5px;margin-top:6px;color:#2A3A4E;line-height:1.5">{E(x[3])}</p>' if len(x) > 3 and x[3] else ''
parc = ''.join(f'<div style="display:grid;grid-template-columns:140px 1fr;gap:18px;padding:16px 0;border-top:1px solid rgba(11,27,46,.12)"><span class="k" style="color:{MUTE};letter-spacing:.08em">{E(x[0])}</span><div><b style="font-weight:600;font-size:16px">{E(x[1])}</b><div style="font-size:13.5px;color:{MUTE}">{E(x[2])}</div>{_pd(x)}</div></div>' for x in pr['parcours'])
form = ''.join(f'<div style="padding:14px 0;border-top:1px solid rgba(11,27,46,.12)"><span class="k" style="color:{MUTE};letter-spacing:.08em">{E(a)}</span><div style="font-weight:600;margin-top:6px">{E(b)}</div><div style="font-size:13.5px;color:{MUTE}">{E(c)}</div></div>' for a, b, c in pr['formation'])
tags = lambda xs: ''.join(f'<span class="tag" style="margin:0 6px 8px 0;color:{NAVY}">{E(x)}</span>' for x in xs)
page('', 'Profil', f"""
<div style="position:absolute;left:80px;top:120px;width:560px">
  <img src="{jpg('img/florentin.jpg', h=170)}" style="width:150px;height:150px;border-radius:50%;object-fit:cover">
  <span class="k" style="display:block;margin-top:34px;color:{NAVY}">Profil</span>
  <h2 class="disp" style="font-size:88px;margin-top:12px;color:{NAVY}">{E(pr['nom'])}</h2>
  <p style="font-size:19px;font-weight:500;margin-top:18px">{E(pr['titre'])}</p>
  <p class="txt" style="margin-top:18px;color:#2A3A4E">{E(pr['bio'])}</p>
  <p style="margin-top:22px"><span class="tag off" style="background:{NAVY};color:#fff;border-color:{NAVY}">{E(pr['statut'])}</span></p>
</div>
<div style="position:absolute;left:760px;top:120px;width:760px;display:grid;grid-template-columns:1fr 280px;gap:56px">
  <div><span class="k" style="color:{NAVY}">Parcours</span><div style="margin-top:14px">{parc}</div></div>
  <div><span class="k" style="color:{NAVY}">Formation</span><div style="margin-top:14px">{form}</div>
    <span class="k" style="display:block;margin:30px 0 12px;color:{NAVY}">Outils</span>{tags(pr['outils'])}
    <span class="k" style="display:block;margin:18px 0 12px;color:{NAVY}">IA</span>{tags(pr['ia'])}
    <span class="k" style="display:block;margin:18px 0 12px;color:{NAVY}">Langues</span>{tags(pr['langues'])}</div>
</div>""")

# ---------- 4. méthode ----------
toc.append(('Méthode', len(pages) + 1))
steps = ''.join(f"""<div style="border-top:2px solid {NAVY};padding-top:22px">
  <div class="disp" style="font-size:64px;color:{NAVY}">{i:02d}</div>
  <h3 style="font-size:21px;font-weight:600;margin-top:14px">{E(a)}</h3><p class="txt" style="margin-top:10px;color:#2A3A4E;font-size:15px">{E(b)}</p></div>"""
                for i, (a, b) in enumerate(B['methode']['etapes'], 1))
page('', 'Méthode', f"""
<div style="position:absolute;left:80px;top:130px;width:900px"><span class="k" style="color:{NAVY}">Méthode</span>
<h2 class="disp" style="font-size:110px;margin-top:14px;color:{NAVY}">Du brief<br>au match</h2></div>
<div style="position:absolute;right:80px;top:120px;display:flex;gap:14px;align-items:flex-end">{''.join(f'<figure><img class="shadow" src="{stage("job-s-not-finished", k, 330)}" style="height:330px;border-radius:3px;display:block"><figcaption style="font-size:11.5px;margin-top:8px;color:{MUTE}">{k:02d} · {E(BY["job-s-not-finished"]["L"][k - 1][1])}</figcaption></figure>' for k in range(1, 5))}</div>
<div style="position:absolute;left:80px;top:420px;width:520px;font-size:14px;color:{MUTE}">À droite : <b style="color:{INK}">Job's Not Finished</b>, construite couche par couche.</div>
<div style="position:absolute;left:80px;right:80px;bottom:110px;display:grid;grid-template-columns:repeat({len(B['methode']['etapes'])},1fr);gap:40px">{steps}</div>""")

# ---------- projets ----------
def opener(p, n):
    s = p['hero']; it = BY[s]; col = p.get('couleur', NAVY)
    toc.append((p['titre'], len(pages) + 1))
    meta = ''.join(f'<dt>{a}</dt><dd>{E(b)}</dd>' for a, b in [('Client', p['client']), ('Année', p['annee']), ('Rôle', p['role']), ('Outils', p['outils']), ('Diffusion', p['diffusion'])] if b)
    nb = len(items_of(p['affiches'])); off = sum(1 for x in items_of(p['affiches']) if BY[x]['st'] == 'Officielle')
    badge = f'<span class="tag off">{"Affiche officielle" if nb == 1 else f"{off} affiches officielles"} · utilisée{"s" if off > 1 else ""} par le club</span>' if off else '<span class="tag" style="color:#fff">Création personnelle</span>' if 'personnelle' in p['client'].lower() else ''
    page('op', p['titre'], f"""
<div style="position:absolute;right:0;top:0;width:820px;height:1000px;background:linear-gradient(160deg,{col} 0%,#06090F 100%)"></div>
<div style="position:absolute;right:0;top:0;width:820px;height:1000px;display:flex;align-items:center;justify-content:center">
  <img class="shadow" src="{F(s, 760)}" style="max-height:{760 if it['r'] > .6 else 800}px;max-width:640px;border-radius:6px"></div>
<div style="position:absolute;right:80px;bottom:76px;font:600 12px/1.4 IT;color:#fff;opacity:.7;text-align:right">{E(title(s))}<br><span style="font-weight:400">{E(fmt(s))}</span></div>
<div style="position:absolute;left:80px;top:110px;width:620px">
  <span class="k" style="color:{col};position:relative">Projet {n:02d}</span>
  <h2 class="disp" style="font-size:{104 if len(p['titre']) < 14 else 84}px;margin-top:14px;color:{INK};position:relative">{E(p['titre'])}</h2>
  <p style="font-size:21px;font-weight:500;margin-top:14px;color:{col}">{E(p['sous_titre'])}</p>
  <p class="txt" style="margin-top:26px;color:#253447;font-size:16.5px">{E(p['description'])}</p>
  <div class="rule" style="margin:30px 0 22px"></div>
  <dl class="meta">{meta}</dl>
  <div style="margin-top:22px;color:{col}">{badge.replace('style="color:#fff"', f'style="color:{col}"')}</div>
</div>""")

def anatomy(s, col, section):
    it = BY[s]; L = it.get('L', [])
    if not L: return
    n = len(L); img, xs = exploded(s); EW = 1100
    leg = ''.join(f"""<div style="position:absolute;left:{x * EW - 105:.0f}px;width:210px;text-align:center">
      <div class="disp" style="font-size:34px;color:{BG}">{k + 1:02d}</div><b style="display:block;font-weight:600;font-size:14px;margin-top:4px">{E(lab)}</b>
      <p style="font-size:12px;line-height:1.45;opacity:.68;margin-top:4px">{E(LDESC.get(lab, ''))}</p></div>""" for k, ((f, lab), x) in enumerate(zip(L, xs)))
    src = 'des calques du design Canva' if it.get('ls') == 'canva' else 'des calques du fichier Photoshop'
    page('dark', section, f"""
<div style="position:absolute;left:80px;top:110px;width:1440px;display:flex;justify-content:space-between;align-items:flex-end">
  <div><span class="k">Anatomie d'une affiche</span><h3 class="disp" style="font-size:72px;margin-top:12px">{E(title(s))}</h3></div>
  <p style="width:470px;font-size:14.5px;opacity:.75">L'affiche décomposée en {n} plaques, à partir {src} : chaque plaque porte une couche, de la plus profonde à la plus proche.</p></div>
<img src="{img}" style="position:absolute;left:50px;top:250px;width:{EW}px">
<div style="position:absolute;left:50px;top:{250 + 650 * 0 + 600}px;width:{EW}px;height:150px">{leg}</div>
<div style="position:absolute;left:1210px;top:290px;width:310px;text-align:center">
  <span class="k">Résultat</span>
  <img class="shadow" src="{F(s, 520)}" style="display:block;margin:16px auto 0;max-height:{520 if it['r'] > .6 else 560}px;max-width:300px;border-radius:4px"></div>""")

def gallery(slugs, section, head, text, dark=True, col=NAVY, feature=False):
    n = len(slugs)
    cap = lambda s_: f'<figcaption class="cap"><b>{E(title(s_))}</b><span>{E(subt(s_) or BY[s_]["salle"])} · {E(BY[s_]["y"])}{" · officielle" if BY[s_]["st"] == "Officielle" else ""}</span></figcaption>'
    if feature and n == 5:
        a, rest = slugs[0], slugs[1:]; H1 = 670; h2 = 300
        big = f'<figure><img class="shadow" src="{F(a, H1)}" style="height:{H1}px;border-radius:4px;display:block">{cap(a)}</figure>'
        small = ''.join(f'<figure><img class="shadow" src="{F(x, h2)}" style="height:{h2}px;width:{h2 * BY[x]["r"]:.0f}px;object-fit:cover;border-radius:4px;display:block">{cap(x)}</figure>' for x in rest)
        body = f'<div style="position:absolute;left:80px;right:80px;top:240px;height:720px;display:flex;gap:64px;align-items:flex-start;justify-content:center">{big}<div style="display:grid;grid-template-columns:repeat(2,auto);gap:22px 40px">{small}</div></div>'
    else:
        h = 600 if n <= 2 else 560 if n <= 3 else 500 if n <= 4 else 460
        gap = 48 if n <= 4 else 30
        ws = [h * BY[x]['r'] for x in slugs]
        while sum(ws) + gap * (n - 1) > 1440: h -= 10; ws = [h * BY[x]['r'] for x in slugs]
        figs = ''.join(f'<figure style="width:{w:.0f}px"><img class="shadow" src="{F(x, h)}" style="height:{h}px;width:{w:.0f}px;border-radius:4px;display:block">{cap(x)}</figure>' for x, w in zip(slugs, ws))
        body = f'<div style="position:absolute;left:80px;right:80px;top:250px;height:680px;display:flex;justify-content:center;gap:{gap}px;align-items:center">{figs}</div>'
    page('dark' if dark else '', section, f"""
<div style="position:absolute;left:80px;top:110px;width:1440px;display:flex;justify-content:space-between;align-items:flex-end">
  <div><span class="k">{E(section)}</span><h3 class="disp" style="font-size:72px;margin-top:12px">{E(head)}</h3></div>
  <p style="width:470px;font-size:14.5px;opacity:.75">{E(text)}</p></div>{body}""")

def mosaic(slugs, section, head, text):
    cols = 7 if len(slugs) > 8 else len(slugs); h = 300 if len(slugs) > 7 else 380
    cells = ''.join(f'<figure><img src="{F(s, h)}" style="height:{h}px;width:{h * BY[s]["r"]:.0f}px;object-fit:cover;border-radius:3px;display:block" class="shadow"><figcaption style="font-size:11.5px;margin-top:8px;opacity:.8"><b style="font-weight:600">{i:02d}</b> · {E(title(s))}</figcaption></figure>' for i, s in enumerate(slugs, 1))
    page('dark', section, f"""
<div style="position:absolute;left:80px;top:110px;width:1440px;display:flex;justify-content:space-between;align-items:flex-end">
  <div><span class="k">{E(section)}</span><h3 class="disp" style="font-size:72px;margin-top:12px">{E(head)}</h3></div>
  <p style="width:470px;font-size:14.5px;opacity:.75">{E(text)}</p></div>
<div style="position:absolute;left:80px;right:80px;top:290px;display:grid;grid-template-columns:repeat({cols},auto);justify-content:space-between;row-gap:34px">{cells}</div>""")

BURD_T = [('img/club/burd-logo.webp', 'Logo principal', "Un écusson en forme de bouclier, comme des armoiries. L'aigle ailé domine le blason, la devise « Ex Cinere Resurgo » raconte l'histoire du club, et 2026 marque sa naissance."),
          ('img/club/burd-typo.webp', 'Logo typographique', "La version « mot » du logo, pour les endroits où le blason est trop détaillé : bandeaux, sponsors, titres."),
          ('img/club/burd-symbole.webp', 'Symbole', "L'aigle seul, détaché du blason : signature discrète, motif sur les affiches, broderie, avatar."),
          ('img/club/burd-baseline.webp', 'Baseline', "« Ex Cinere Resurgo », des cendres je renais : un club qui repart de zéro et se relève.")]

for n, p in enumerate(B['projets'], 1):
    col = p.get('couleur', NAVY); sec = p['titre']
    opener(p, n)
    if p['cle'] == 'burdigala':
        tiles = ''.join(f"""<div style="display:grid;grid-template-columns:150px 1fr;gap:22px;align-items:center;padding:18px 0;border-top:1px solid rgba(11,27,46,.12)">
          <div style="height:110px;background:#F8E9CF;border-radius:8px;display:flex;align-items:center;justify-content:center;padding:12px"><img src="{jpg(a, h=110, bg=(248, 233, 207))}" style="max-height:86px;max-width:126px"></div>
          <div><b style="font-weight:600;font-size:15px">{E(b)}</b><p style="font-size:13.5px;color:#3A4757;margin-top:4px;line-height:1.5">{E(c)}</p></div></div>""" for a, b, c in BURD_T)
        sw = ''.join(f'<div><div style="height:74px;border-radius:8px;background:{h}"></div><b style="display:block;font-size:13px;margin-top:8px">{n_}</b><span style="font-size:12px;color:{MUTE}">{h}</span></div>' for h, n_ in [('#ED539E', 'Rose'), ('#6B0B21', 'Bordeaux'), ('#F8E9CF', 'Crème')])
        page('', sec, f"""
<div style="position:absolute;left:80px;top:110px"><span class="k" style="color:{col}">La charte graphique</span><h3 class="disp" style="font-size:72px;margin-top:12px;color:{col}">Renaître de ses cendres</h3></div>
<img class="shadow" src="{jpg('img/club/burd-charte.webp', h=690)}" style="position:absolute;left:80px;top:250px;height:690px;border-radius:6px">
<div style="position:absolute;left:700px;right:80px;top:250px">{tiles}
  <div style="display:grid;grid-template-columns:repeat(3,1fr) 1.6fr;gap:22px;padding-top:20px;border-top:1px solid rgba(11,27,46,.12);align-items:start">{sw}
  <div><b style="font-size:13px">Polices</b><p style="font-size:12.5px;color:#3A4757;line-height:1.5;margin-top:4px">Old English Text MT pour les titres d'honneur, Livvic pour l'information.</p></div></div>
</div>""")
        kits = [('dom', 'Domicile'), ('ext', 'Extérieur'), ('gk', 'Gardien')]
        D = (10, 15, 23)
        kcells = ''.join(f"""<figure style="width:440px;text-align:center">
          <img src="{jpg(f'img/club/burd-{k}-recto.webp', h=440, bg=D)}" style="height:440px;display:block;margin:0 auto">
          <div style="display:flex;justify-content:center;gap:26px;margin-top:6px">
            <div><img src="{jpg(f'img/club/burd-{k}-dessin.webp', h=170, bg=D)}" style="height:150px;display:block"><span style="font-size:11px;opacity:.6">Construction</span></div>
            <div><img src="{jpg(f'img/club/burd-{k}-verso.webp', h=170, bg=D)}" style="height:150px;display:block"><span style="font-size:11px;opacity:.6">Dos</span></div></div>
          <figcaption class="cap" style="margin-top:14px"><b style="font-size:17px">{n_}</b></figcaption></figure>""" for k, n_ in kits)
        page('dark', sec, f"""
<div style="position:absolute;left:80px;top:110px;width:1440px;display:flex;justify-content:space-between;align-items:flex-end">
  <div><span class="k">Les maillots</span><h3 class="disp" style="font-size:72px;margin-top:12px">Trois tenues</h3></div>
  <p style="width:520px;font-size:14.5px;opacity:.75">Domicile, extérieur, gardien : le même blason, le même sponsor fictif, trois couleurs. Chaque maillot part d'une construction à plat dans Photoshop, puis passe en rendu réaliste, face et dos.</p></div>
<div style="position:absolute;left:80px;right:80px;top:260px;display:flex;justify-content:space-between">{kcells}</div>""")
        ph = [('img/club/burd-dom-cuisine.webp', 'Domicile · cuisine bordelaise'), ('img/club/burd-ext-macro.webp', "Extérieur · l'écusson de près"), ('img/club/burd-gk-main.webp', 'Gardien · en main'),
              ('img/club/burd-dom-silhouette.webp', 'Domicile · silhouette'), ('img/club/mood-stade.webp', 'Le blason au stade'), ('img/club/burd-maillot-dos.webp', 'Le dos, flocage')]
        pc = ''.join(f'<figure><img src="{jpg(a, h=330)}" style="height:330px;width:264px;object-fit:cover;border-radius:4px;display:block"><figcaption style="font-size:12px;margin-top:8px;opacity:.75">{E(b)}</figcaption></figure>' for a, b in ph)
        page('dark', sec, f"""
<div style="position:absolute;left:80px;top:110px;width:420px"><span class="k">Mises en situation</span><h3 class="disp" style="font-size:72px;margin-top:12px">Faire exister le club</h3>
<p style="font-size:15px;opacity:.75;margin-top:22px;line-height:1.6">Pour qu'un club inventé paraisse réel, il faut le voir vivre : maillots portés, accrochés, photographiés dans Bordeaux et au stade. Ces images servent de contenus pour les réseaux du club.</p></div>
<div style="position:absolute;left:560px;right:80px;top:150px;display:grid;grid-template-columns:repeat(3,264px);justify-content:space-between;row-gap:36px">{pc}</div>""")
        gallery(items_of(p['affiches']), sec, 'Saison 1', "Matchday, composition, score, joueur du mois, recrue : une série de visuels de match dans une même charte, publiés au fil de la saison.")
        anatomy(p['anatomie'], col, sec)
    elif p['cle'] == 'bcr':
        sl = items_of(p['affiches'])
        mosaic(sl, sec, f'{len(sl)} affiches, une saison', "Annonces, game days, derbys, playoffs : toutes les affiches de la saison, diffusées par le club sur ses réseaux.")
        feat = ['job-s-not-finished', 'roeze-vs-cholet', 'gameday-derby-bcr-vs-jalt']
        gallery(feat, sec, 'Une idée par match', "Une une de journal pour la première qualification en playoffs de l'histoire du club, le fauve de Cholet pour le choc, un derby en lumière.", dark=False)
        anatomy(p['anatomie'], col, sec)
    elif p['cle'] == 'spurs':
        pis = ''.join(f'<figure style="text-align:left"><img class="shadow" src="{jpg(a, h=520)}" style="height:520px;border-radius:4px;display:block;{"outline:3px solid #fff;outline-offset:10px" if i == 2 else "opacity:.92"}"><figcaption class="cap"><b>{E(b)}</b><span>{"La version publiée" if i == 2 else "Piste écartée"}</span></figcaption></figure>' for i, (a, b) in enumerate(p['pistes']))
        page('dark', sec, f"""
<div style="position:absolute;left:80px;top:110px;width:1440px;display:flex;justify-content:space-between;align-items:flex-end">
  <div><span class="k">Recherche</span><h3 class="disp" style="font-size:72px;margin-top:12px">Trois pistes, un choix</h3></div>
  <p style="width:470px;font-size:14.5px;opacity:.75">Tout en couleur, tout en noir et blanc, puis le mélange des deux : la piste retenue garde la tension du noir et blanc et réserve la lumière au titre.</p></div>
<div style="position:absolute;left:80px;right:80px;bottom:120px;display:flex;justify-content:center;gap:60px">{pis}</div>""")
        anatomy(p['anatomie'], col, sec)
        gallery(['dpoy-victor-wembanyama', 'conference-finals-spurs-vs-thunder'], sec, 'Saison Spurs', "Le trophée de Défenseur de l'année de Victor Wembanyama, puis la finale de conférence : deux affiches, une même franchise.")
    else:
        sl = items_of(p['affiches'])
        if len(sl) > 1: gallery(sl, sec, 'Deux affiches officielles', "Une journée de détection, puis une demi-finale de coupe : deux visuels utilisés par le club dans sa communication.", dark=False)
        anatomy(p['anatomie'], col, sec)

# ---------- galeries ----------
for g in B['galeries']:
    toc.append((g['titre'], len(pages) + 1))
    gallery(g['affiches'], g['titre'], g['titre'], g['texte'], feature=True)

# ---------- index de toutes les affiches ----------
toc.append(('Index des affiches', len(pages) + 1))
cells = ''.join(f'<figure><img src="{F(it["slug"], 170)}" style="width:100%;aspect-ratio:3/4;object-fit:cover;border-radius:3px;display:block"><figcaption style="font-size:10px;line-height:1.3;margin-top:6px"><b style="font-weight:600">{i:02d}</b> {E(title(it["slug"]))}<br><span style="opacity:.55">{E(it["y"])}{" · officielle" if it["st"] == "Officielle" else ""}</span></figcaption></figure>' for i, it in enumerate(ITEMS, 1))
page('', 'Index', f"""
<div style="position:absolute;left:80px;top:100px;width:1440px;display:flex;justify-content:space-between;align-items:flex-end">
  <div><span class="k" style="color:{NAVY}">Index</span><h3 class="disp" style="font-size:60px;margin-top:10px;color:{NAVY}">Les {len(ITEMS)} affiches</h3></div>
  <p style="width:470px;font-size:14px;color:#3A4757">Toute la collection, dans l'ordre du site. {NOFF} affiches officielles, utilisées par des clubs. Chaque affiche a sa fiche détaillée sur {E(B['contact']['site'])}.</p></div>
<div style="position:absolute;left:180px;right:180px;top:215px;display:grid;grid-template-columns:repeat(12,1fr);gap:18px 16px">{cells}</div>""")

# ---------- contact ----------
c = B['contact']
rows = ''.join(f'<div style="display:grid;grid-template-columns:200px 1fr;padding:22px 0;border-top:1px solid rgba(255,255,255,.18)"><span class="k">{a}</span><span style="font-size:26px;font-weight:500">{E(b)}</span></div>' for a, b in [('E-mail', c['email']), ('Téléphone', c['telephone']), ('LinkedIn', c['linkedin']), ('Instagram', c['instagram']), ('Portfolio', c['site'])])
page('navy', 'Contact', f"""
<div style="position:absolute;left:0;top:0;width:1600px;height:1000px;background:radial-gradient(120% 90% at 85% 15%,#0B3D77 0%,{NAVY} 50%,#011630 100%)"></div>
<div style="position:absolute;left:80px;top:150px;width:640px"><span class="k">Contact</span>
<h2 class="disp" style="font-size:150px;margin-top:16px">On en<br>parle ?</h2>
<p class="lead" style="margin-top:28px;color:#D8E0EA">{E(pr['statut'])}. Ouvert aux projets avec des clubs.</p></div>
<div style="position:absolute;left:820px;right:80px;top:300px">{rows}</div>""")

# ---------- sommaire (rempli à la fin) ----------
toc_html = ''.join(f'<div style="display:flex;justify-content:space-between;align-items:baseline;padding:13px 0;border-top:1px solid rgba(11,27,46,.12)"><span style="font-size:19px;font-weight:500">{E(a)}</span><span class="disp" style="font-size:22px;color:{NAVY}">{b:02d}</span></div>' for a, b in toc)
stats = ''.join(f'<div><div class="disp" style="font-size:64px;color:{NAVY}">{a}</div><div class="k" style="color:{MUTE};margin-top:8px">{b}</div></div>' for a, b in [(len(ITEMS), 'affiches'), (NOFF, 'pour des clubs'), ('2022', 'première affiche'), ('3', 'sports')])
pages[toc_slot] = f"""<section class="pg">{folio('Sommaire')}
<div style="position:absolute;left:80px;top:120px;width:640px"><span class="k" style="color:{NAVY}">{E(B['titre_book'])}</span>
<h2 class="disp" style="font-size:110px;margin-top:14px;color:{NAVY}">Sommaire</h2>
<p class="lead" style="margin-top:30px;color:#253447;font-size:19px">{E(B['intro']['texte'])}</p>
<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:20px;margin-top:44px">{stats}</div></div>
<div style="position:absolute;left:880px;right:80px;top:150px">{toc_html}</div>
<div class="num">{toc_slot + 1:02d}</div></section>"""

doc = f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(pages)}</body></html>'
open(os.path.join(TMP, 'book.html'), 'w', encoding='utf-8').write(doc)
os.makedirs(P('doc'), exist_ok=True); out = P('doc', 'book-florentin-banneville.pdf')
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width': 1600, 'height': 1000})
    pg.goto('file://' + os.path.join(TMP, 'book.html')); pg.wait_for_timeout(1500)
    pg.pdf(path=out, width='1600px', height='1000px', print_background=True)
    b.close()
if os.environ.get('BOOK_KEEP') is None: shutil.rmtree(TMP, ignore_errors=True)
todo = [p['titre'] for p in B['projets'] if not p.get('valide')] + (['intro'] if not B['intro'].get('valide') else []) + (['méthode'] if not B['methode'].get('valide') else [])
print(f'book : {len(pages)} pages, {os.path.getsize(out) / 1e6:.1f} Mo → {out}')
if todo: print('Textes encore provisoires (à relire dans build/book.json) :', ', '.join(todo))
