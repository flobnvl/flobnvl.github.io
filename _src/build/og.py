"""Images d'aperçu de partage (1200×630) : og/<slug>.jpg pour chaque affiche. python3 build/og.py"""
import json, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = lambda *a: os.path.join(ROOT, *a)
items = json.load(open(P('build', 'contenu.json'), encoding='utf-8'))
os.makedirs(P('og'), exist_ok=True)
BIG = P('fonts', 'big-shoulders-display-900.woff2'); UI = P('fonts', 'inter-tight-500.woff2'); UIB = P('fonts', 'inter-tight-600.woff2')
W, H = 1200, 630
# fond : noir vers bleu marine
bg = Image.new('RGB', (W, H), (10, 11, 13)); g = Image.new('L', (W, H)); gd = ImageDraw.Draw(g)
for x in range(W): gd.line([(x, 0), (x, H)], fill=int(255 * (x / W) ** 1.6 * .55))
bg = Image.composite(Image.new('RGB', (W, H), (2, 42, 85)), bg, g)
def fit(draw, txt, font_path, size, maxw, minsize=40):
    while size > minsize:
        f = ImageFont.truetype(font_path, size)
        if draw.textlength(txt, font=f) <= maxw: return f
        size -= 4
    return ImageFont.truetype(font_path, minsize)
for it in items:
    im = bg.copy(); d = ImageDraw.Draw(im)
    po = Image.open(P('img', 'f', it['slug'] + '.webp')).convert('RGB')
    ph = 530; pw = round(po.width * ph / po.height)
    if pw > 520: pw = 520; ph = round(po.height * pw / po.width)
    po = po.resize((pw, ph), Image.LANCZOS)
    px, py = W - 64 - pw, (H - ph) // 2
    sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle([px + 10, py + 18, px + pw + 10, py + ph + 18], 18, fill=150)
    im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(22)))
    m = Image.new('L', (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, pw - 1, ph - 1], 14, fill=255)
    im.paste(po, (px, py), m)
    L, maxw = 72, px - 72 - 48
    d.text((L, 70), 'FLORENTIN BANNEVILLE — PORTFOLIO', font=ImageFont.truetype(UIB, 20), fill=(255, 255, 255, 200))
    a, _, b = it['t'].partition(' — ')
    lines = textwrap.wrap(a.upper(), 16) or [a.upper()]
    y = 150
    for ln in lines[:3]:
        f = fit(d, ln, BIG, 96, maxw); d.text((L, y), ln, font=f, fill=(245, 245, 247)); y += int(f.size * .98)
    sub = b or it.get('sub', '')
    if sub:
        f = fit(d, sub, UI, 34, maxw, 22); d.text((L, y + 14), sub, font=f, fill=(200, 208, 220)); y += 14 + f.size
    chip = f"{it.get('salle','')} · {it.get('y','')}" + (' · Affiche officielle' if it.get('st') == 'Officielle' else '')
    f = ImageFont.truetype(UI, 22); tw = d.textlength(chip, font=f)
    d.rounded_rectangle([L, H - 118, L + tw + 40, H - 72], 23, outline=(255, 255, 255), width=2, fill=None)
    d.text((L + 20, H - 108), chip, font=f, fill=(255, 255, 255))
    im.save(P('og', it['slug'] + '.jpg'), quality=82, optimize=True, progressive=True)
print('og :', len(items), 'images')
