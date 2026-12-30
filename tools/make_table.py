"""Eigene Online-Tabelle (GitHub Pages, ohne Anmeldung): docs/index.html aus den Tabellen der README_GitHub.md und Icons/.
Aufruf im Ordner tools: python make_table.py   -> https://pschtgasm.github.io/VikingsFeast/"""
import base64, io, json, os, re
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
MD = open(os.path.join(ROOT, 'README_GitHub.md'), encoding='utf-8').read().replace('\r\n', '\n')
VERSION = json.load(open(os.path.join(ROOT, 'manifest.json'), encoding='utf-8-sig'))['version_number']

# Icon je Name aus den Kartenlisten in make_showcase.py
ICON = {}
for ic, _, name in re.findall(r"\('([A-Za-z_]+)', (['\"])(.+?)\2", open(os.path.join(HERE, 'make_showcase.py'), encoding='utf-8').read()):
    if os.path.exists(os.path.join(ROOT, 'Icons', ic + '.png')): ICON.setdefault(name.lower(), ic)

def tables(head):
    """Alle Tabellen unter einer Ueberschrift bis zur naechsten gleichen oder hoeheren Ebene."""
    m = re.search('^' + re.escape(head) + '.*$', MD, re.M); lvl = len(head.split()[0])
    rest = MD[m.end():]; e = re.search(r'^#{1,%d} ' % lvl, rest, re.M); body = rest[:e.start()] if e else rest
    out = []
    for t in re.findall(r'(?:^\|.*\n)+', body + '\n', re.M):
        rows = [[c.strip().replace('**', '') for c in l.strip().strip('|').split('|')] for l in t.strip().split('\n')]
        out.append((rows[0], rows[2:]))
    return out
num = lambda v: int(v) if re.fullmatch(r'\d+', v) else (None if v == '–' else v)
clean = lambda t: re.sub(r'^\W+\s', '', t).strip()
V = ['Health', 'Stamina', 'Eitr']
SECS = []
def add(id_, title, cols, rows, note=''): SECS.append(dict(id=id_, title=title, cols=cols, rows=rows, note=note))

effects = {r[0].replace(' 🎉', ''): r[1] for r in tables('### ✨ Dishes')[0][1]}
rows = []
for head, biome in (('### 🌿 Meadows', 'Meadows'), ('### 🐸 Swamp', 'Swamp'), ('### 🏔️ Mountains', 'Mountains'), ('### 🌾 Plains', 'Plains'),
                    ('### 🍄 Mistlands', 'Mistlands'), ('### 🌋 Ashlands', 'Ashlands'), ('### ❄️ Deep North', 'Deep North')):
    for r in tables(head)[0][1]:
        b = 'Black Forest' if r[0] in ('Yellow Mushroom Soup', 'Forest Mushroom Fish Pan', 'Seeress Brew') else biome
        ing = r[5].replace('Dough: ', '').replace(' → bake in the oven', '')
        eff = effects.get(r[0], '') + (' (10 min)' if r[0] in effects else '')
        rows.append([r[0], b, *map(num, r[1:5]), ing, eff if r[0] != 'Hearty Flatbread' else 'Bake the dough in the oven'])
for r in tables('### 🌊 Sea cuisine')[0][1]: rows.append([r[0], 'Ocean', num(r[1]), num(r[2]), None, num(r[4]), r[5], r[6] + ' (' + r[3] + ')'])
order = ['Meadows', 'Black Forest', 'Swamp', 'Mountains', 'Plains', 'Mistlands', 'Ashlands', 'Deep North', 'Ocean']
rows.sort(key=lambda r: order.index(r[1])); assert len(rows) == 33
add('dishes', 'Dishes', ['Dish', 'Biome', *V, 'Level', 'Ingredients', 'Effect'], rows, 'Every recipe makes two portions.')
add('seasonal', 'Seasonal', ['Dish', *V, 'Level', 'Ingredients', 'Effect'],
    [[r[0], *map(num, r[1:5]), r[5], effects[r[0]] + ' (10 min)'] for r in tables('### 🎉 Seasonal')[0][1]], 'For Midsummer, Halloween and Yule. Cookable all year by default.')
add('platters', 'Feast platters', ['Feast', *V, 'Healing', 'Ingredients'], [[r[0], *map(num, r[1:5]), r[5]] for r in tables('### 🍖 Feast platters')[0][1]], '10 servings, placed with the Serving Tray.')
add('secret', 'Secret recipes', ['Dish', 'Biome', *V, 'Effect', 'Scroll found in'], [[r[1], clean(r[0]), *map(num, r[2:5]), r[5] + ' (10 min)', r[6]] for r in tables('## 📜')[0][1]], 'Learned from recipe scrolls. Haldor sells them once the boss of the biome is defeated.')
add('victory', 'Victory feasts', ['Feast', 'Boss', *V, 'Level', 'Ingredients', 'Bonus'], [[r[1], r[0], *map(num, r[4:7]), num(r[2]), r[3], r[7]] for r in tables('## 🏆')[0][1]], '10 servings, the bonus lasts 30 minutes. Unlocked once the boss is defeated.')
add('rations', 'Battle rations', ['Ration', 'Biome', *V, 'Level', 'Ingredients', 'Bonus'], [[r[0], r[1], *map(num, r[4:7]), num(r[2]), r[3], r[7]] for r in tables('## 🆕 New in 2.1')[0][1]], 'No food slot needed. The bonus lasts 5 minutes, one ration at a time. 3 per recipe.')
add('lures', 'Lures', ['Lure', 'Biome', 'Level', 'Ingredients', 'Attracts', 'Tier II needs', 'Tier III needs', 'Boss for tier III'], [[r[0], r[1], num(r[2]), *r[3:]] for r in tables('## 🆕 New in 2.5')[0][1]], '3 per recipe. Every upgrade costs 3 lures of the tier below plus the trophy.')
m, k = tables('## 🍺')[:2]
add('drinks', 'Drinks', ['Drink', 'Type', 'Ingredients', 'Effect'], [[r[0], 'Mead', r[1], r[2] + ' (10 min)'] for r in m[1]] + [[r[0], 'Keg for groups', r[1], r[2] + ' (20 min)'] for r in k[1]], 'At most 2 drinks are active at the same time.')
add('feed', 'Animal feed', ['Feed', 'Biome', 'Level', 'Ingredients', 'Effect', 'Glow'], [[r[1], clean(r[0]), num(r[2]), *r[3:]] for r in tables('## 🐗')[0][1]], 'For boar, wolf, lox, asksvin and hen. Lasts 30 minutes, at most 2 per animal.')

# Zutaten-Blatt aus allen Rezepten
SAME = {'Vineberry clusters': 'Vineberry cluster', 'Vineberries': 'Vineberry cluster', 'Smoke puffs': 'Smoke puff'}
ing = []
for s in SECS:
    if 'Ingredients' in s['cols']:
        i = s['cols'].index('Ingredients')
        for r in s['rows']:
            for part in r[i].split(', '):
                n, a = re.fullmatch(r'(.+) (\d+)', part).groups(); ing.append([SAME.get(n, n), int(a), r[0], s['title']])
for r in SECS[6]['rows']: ing += [[r[5], 1, r[0] + ' II', 'Lures'], [r[6], 1, r[0] + ' III', 'Lures']]
ing.sort(key=lambda r: (r[0].lower(), r[3], r[2]))
add('ingredients', 'Ingredients', ['Ingredient', 'Amount', 'Used in', 'Group'], ing, 'What every single ingredient is used for.')

icons = {}
for s in SECS[:-1]:
    for r in s['rows']:
        ic = ICON.get(r[0].lower())
        if not ic: print('kein Icon:', r[0]); continue
        im = Image.open(os.path.join(ROOT, 'Icons', ic + '.png')).convert('RGBA').resize((104, 104), Image.LANCZOS)
        b = io.BytesIO(); im.save(b, 'WEBP', quality=82); icons[r[0]] = base64.b64encode(b.getvalue()).decode()

html = open(os.path.join(HERE, 'table_template.html'), encoding='utf-8').read()
data = json.dumps(dict(secs=SECS, icons=icons), ensure_ascii=False).replace('</', '<\\/')
html = html.replace('__VERSION__', VERSION).replace('__DATA__', data)
open(os.path.join(ROOT, 'docs', 'index.html'), 'w', encoding='utf-8', newline='\n').write(html)
print('docs/index.html', len(html) // 1024, 'KB', {s['title']: len(s['rows']) for s in SECS}, 'Icons', len(icons))
