"""Fabrique le site à partir de template3.html et build/contenu.json.

Utilisation (depuis le dossier collection/) :  python3 build/build.py
  - build/contenu.json : LA source de vérité des affiches, dans l'ordre d'affichage
    (titre t, année y, outil tech, brief b, pour qui q, usage u, résultat res, contexte ctx,
     plaques L + ratio lr, origine des calques ls = 'canva' ou vide…). C'est ici qu'on corrige les textes.
  - template3.html : la page, avec __ITEMS__, __START__, __NA__ et __JSONLD__ à remplacer.
  - Fabrique aussi : p/<slug>.html (une page de partage par affiche, avec son image d'aperçu og/<slug>.jpg),
    sitemap.xml et robots.txt. Les images og/ se refont avec build/og.py (seulement si une affiche change).
  - Ne jamais modifier index.html ni p/ à la main : ils sont regénérés à chaque build.
Reconstruit le 21/12/2026 à partir de la page publiée.
"""
import json, os, sys, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://flobnvl.github.io'   # à changer le jour du domaine florentinbanneville.fr
START = 16   # indice de l'affiche d'arrivée (Hermine de Nantes)
P = lambda *a: os.path.join(ROOT, *a)

items = json.load(open(P('build', 'contenu.json'), encoding='utf-8'))
tpl = open(P('template3.html'), encoding='utf-8').read()
for m in ('__ITEMS__', '__START__', '__JSONLD__'):
    assert tpl.count(m) == 1, f'gabarit : marqueur {m} manquant'

miss = []
for it in items:
    for p in (f"img/t/{it['slug']}.webp", f"img/f/{it['slug']}.webp"):
        if not os.path.exists(P(p)): miss.append(p)
    for f, _ in it.get('L', []):
        if not os.path.exists(P('img', 'l', f)): miss.append('img/l/' + f)
slugs = [it['slug'] for it in items]
assert len(slugs) == len(set(slugs)), 'slug en double'

JSONLD = {
  "@context": "https://schema.org", "@type": "Person", "name": "Florentin Banneville",
  "jobTitle": "Designer graphique et chargé de communication, spécialisé sport", "url": SITE + "/",
  "image": SITE + "/img/florentin.jpg",
  "worksFor": {"@type": "Organization", "name": "House Of Codesign"},
  "sameAs": ["https://www.linkedin.com/in/florentin-banneville", "https://www.instagram.com/fl0w_design_/"],
  "knowsAbout": ["Design graphique", "Affiches sportives", "Communication de clubs", "Basket", "Football"]
}
def render(tpl, items):
    return (tpl.replace('__ITEMS__', json.dumps(items, ensure_ascii=False)).replace('__START__', str(START))
               .replace('__NA__', str(len(items))).replace('__JSONLD__', json.dumps(JSONLD, ensure_ascii=False)))
def main():
    miss_local = miss
    open(P('index.html'), 'w', encoding='utf-8').write(render(tpl, items))

    # pages de partage : un lien qui montre la bonne affiche sur LinkedIn / WhatsApp, puis ouvre la fiche
    os.makedirs(P('p'), exist_ok=True)
    E = lambda s: html.escape(s or '', quote=True)
    for it in items:
        s, t = it['slug'], it['t']
        title = f"{t} — Florentin Banneville"
        desc = (it.get('b') or it.get('ctx') or '').strip()
        og = f"og/{s}.jpg" if os.path.exists(P('og', f'{s}.jpg')) else 'og.jpg'
        if og == 'og.jpg': miss.append(f'og/{s}.jpg')
        page = f'''<!DOCTYPE html>
    <html lang="fr"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>{E(title)}</title>
    <meta name="description" content="{E(desc)}">
    <link rel="canonical" href="{SITE}/p/{s}.html">
    <meta property="og:type" content="article"><meta property="og:locale" content="fr_FR">
    <meta property="og:site_name" content="Florentin Banneville — Portfolio">
    <meta property="og:url" content="{SITE}/p/{s}.html">
    <meta property="og:title" content="{E(title)}">
    <meta property="og:description" content="{E(desc)}">
    <meta property="og:image" content="{SITE}/{og}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
    <meta name="twitter:card" content="summary_large_image">
    <link rel="icon" type="image/png" sizes="32x32" href="../favicon-32.png">
    <meta http-equiv="refresh" content="0; url=../#/projet/{s}">
    <script>location.replace('../#/projet/{s}');</script>
    <style>body{{background:#0a0b0d;color:#f5f5f7;font:16px/1.5 system-ui,sans-serif;max-width:640px;margin:10vh auto;padding:0 24px}}a{{color:#fff}}img{{max-width:240px;border-radius:12px;display:block;margin:24px 0}}</style>
    </head><body>
    <h1>{E(t)}</h1>
    <p>{E(it.get('salle',''))} · {E(it.get('y',''))} · {E(it.get('st',''))}</p>
    <img src="../img/t/{s}.webp" alt="{E(t)}">
    <p>{E(desc)}</p>
    <p><a href="../#/projet/{s}">Voir le projet dans le portfolio de Florentin Banneville →</a></p>
    </body></html>
    '''
        open(P('p', f'{s}.html'), 'w', encoding='utf-8').write(page)

    open(P('sitemap.xml'), 'w', encoding='utf-8').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + f'  <url><loc>{SITE}/</loc></url>\n'
        + ''.join(f'  <url><loc>{SITE}/p/{s}.html</loc></url>\n' for s in slugs) + '</urlset>\n')
    open(P('robots.txt'), 'w', encoding='utf-8').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')

    print('built', len(items), 'affiches · avec calques :', sum('L' in it for it in items), '· pages de partage :', len(items))
    if miss_local:
        print('ATTENTION fichiers manquants :', *miss_local, sep='\n  '); sys.exit(1)

if __name__ == '__main__':
    main()
