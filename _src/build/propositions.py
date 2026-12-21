"""Propositions en attente de validation par Flo : appliquées seulement au prototype claude.ai,
jamais au site public. python3 build/propositions.py  →  _proposition/index.html
Quand une proposition est validée : la reporter dans template3.html / contenu.json et la retirer d'ici."""
import os, sys, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B

def rep(t, a, b, n=1):
    assert t.count(a) == n, (a[:60], t.count(a)); return t.replace(a, b)

tpl, items = B.tpl, copy.deepcopy(B.items)

# 1. Badge « Utilisée par le club » plus visible sur les affiches officielles
tpl = rep(tpl, "$('#p-chips').innerHTML = [it.st, it.tech,",
  "$('#p-chips').innerHTML = (it.st === 'Officielle' ? '<span class=\"pill offb\"><i></i>Utilisée par le club</span>' : '') + [it.st === 'Officielle' ? '' : it.st, it.tech,")
tpl = rep(tpl, "].map(x => `<span class=\"pill g\">${x}</span>`).join('');",
  "].filter(Boolean).map(x => `<span class=\"pill g\">${x}</span>`).join('');")
tpl = rep(tpl, '<button data-i="${i}"><img src="img/t/${ITEMS[i].slug}.webp" alt="" loading="lazy"><span>',
  '<button data-i="${i}">${ITEMS[i].st === \'Officielle\' ? \'<b class="offt">Club</b>\' : \'\'}<img src="img/t/${ITEMS[i].slug}.webp" alt="" loading="lazy"><span>')
tpl = rep(tpl, "#grid span{font-size:12px;", "#grid button{position:relative}\n.offt{position:absolute;top:8px;left:8px;z-index:2;background:#fff;color:#022A55;font:600 10.5px/1 var(--ui);letter-spacing:.06em;text-transform:uppercase;padding:5px 8px;border-radius:99px;box-shadow:0 4px 14px rgba(0,0,0,.35)}\n.pill.offb{background:#fff;color:#022A55;font-weight:600;border-color:#fff;display:inline-flex;align-items:center;gap:8px}.pill.offb i{width:8px;height:8px;border-radius:50%;background:#022A55;box-shadow:0 0 0 3px rgba(2,42,85,.18)}\n#grid span{font-size:12px;")

# 2. Titres Ballon d'Or différenciés : « Ballon d'Or · Mbappé »
for it in items:
    if it['slug'].startswith('ballon-d-or-'):
        a, _, who = it['t'].partition(' — ')
        it['t'] = f"{a} · {who.split()[-1]} — {who}"

# 3. « Régie » devient « Profil » dans le menu
tpl = rep(tpl, '<button data-go="#/regie">Régie</button>', '<button data-go="#/regie">Profil</button>')

os.makedirs(B.P('_proposition'), exist_ok=True)
open(B.P('_proposition', 'index.html'), 'w', encoding='utf-8').write(B.render(tpl, items))
print('proposition →', B.P('_proposition', 'index.html'), '·', [it['t'] for it in items if it['slug'].startswith('ballon-d-or-')])
