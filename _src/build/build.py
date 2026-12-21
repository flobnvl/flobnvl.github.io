"""Fabrique index.html à partir de template3.html et build/contenu.json.

Utilisation (depuis le dossier collection/) :  python3 build/build.py
  - build/contenu.json : LA source de vérité des 46 affiches, dans l'ordre d'affichage
    (titre t, année y, outil tech, brief b, pour qui q, usage u, résultat res, contexte ctx,
     plaques L + ratio lr, origine des calques ls = 'canva' ou vide…). C'est ici qu'on corrige les textes.
  - template3.html : la page, avec __ITEMS__ et __START__ à remplacer.
  - Ne jamais modifier index.html à la main : il est regénéré à chaque build.
Reconstruit le 21/12/2026 à partir de la page publiée (l'ancien build_v3 dépendait de fichiers perdus).
"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
START = 16   # indice de l'affiche d'arrivée (Hermine de Nantes)

items = json.load(open(os.path.join(ROOT, 'build', 'contenu.json'), encoding='utf-8'))
tpl = open(os.path.join(ROOT, 'template3.html'), encoding='utf-8').read()
assert tpl.count('__ITEMS__') == 1 and tpl.count('__START__') == 1, 'gabarit : marqueurs manquants'

# contrôles : chaque affiche a ses images, chaque plaque existe
miss = []
for it in items:
    for p in (f"img/t/{it['slug']}.webp", f"img/f/{it['slug']}.webp"):
        if not os.path.exists(os.path.join(ROOT, p)): miss.append(p)
    for f, _ in it.get('L', []):
        if not os.path.exists(os.path.join(ROOT, 'img', 'l', f)): miss.append('img/l/' + f)
slugs = [it['slug'] for it in items]
assert len(slugs) == len(set(slugs)), 'slug en double'

out = tpl.replace('__ITEMS__', json.dumps(items, ensure_ascii=False)).replace('__START__', str(START))
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(out)
print('built', len(items), 'affiches · avec calques :', sum('L' in it for it in items))
if miss:
    print('ATTENTION fichiers manquants :', *miss, sep='\n  '); sys.exit(1)
