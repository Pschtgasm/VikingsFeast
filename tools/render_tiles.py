"""Kacheln der echten 3D-Modelle fuer die README-Bilder (ab 2.6.0) -> tools/tiles/*.png, danach make_showcase.py look.
Aufruf im Ordner tools: python render_tiles.py [k n]   (k-ter von n Teilen, zum parallelen Rendern)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUTT = os.path.join(HERE, 'tiles'); os.makedirs(OUTT, exist_ok=True)
import make_foods as X
from make_models import newmodel, glyph, mushroom, crystal, dragon, dragon_neck, skull, PALETTE, v2, preview_pot
from meshlib import render
BG = ((26, 31, 42), (26, 31, 42))
DISHES = ['MooseBurger', 'YellowMushroomSoup', 'HeartyFlatbread', 'WolfHerbRoast', 'SerpentSkewers', 'MagicMushroomCream', 'BoarHerbRoast', 'HoneyGingerbread']

def soften(c):
    """wie ModelLoader.Soften"""
    l = .30 * c[0] + .59 * c[1] + .11 * c[2]
    return c if l <= .42 else tuple(x * (.42 + (l - .42) * .35) / l for x in c)

def station(w, n):
    a = (newmodel, glyph, mushroom, crystal); inc = lambda p: p.startswith(('B_', 'D_', 'X_', 'F_Top', 'S%d_' % n))
    if w == 'cauldron': m = v2.build_cauldron_v2(*a, dragon_neck, skull, PALETTE); preview_pot(m); kw = dict(center=(.2, 1.25, 0), dist=5.6, zoom=.80, yaw=24, pitch=12)
    if w == 'barrel': m = v2.build_barrel_v2(*a, dragon, PALETTE); kw = dict(center=(.05, .6, 0), dist=5.4, zoom=1.45, yaw=35, pitch=16)
    if w == 'rack': m = v2.build_rack_v2(*a, dragon_neck, skull, PALETTE); kw = dict(center=(.25, 1.15, 0), dist=5.4, zoom=.95, yaw=20, pitch=10)
    if w == 'distillery': m = v2.build_distillery_v2(*a, dragon_neck, skull, PALETTE); kw = dict(center=(.15, 1.0, 0), dist=5.4, zoom=1.1, yaw=28, pitch=14)
    return render(m, size=720, ss=2, include=inc, bg=BG, **kw)

def dish(name):
    m = next(m for m in (f() for f in X.ALL) if m.name.endswith('_' + name))
    m.mats = {k: ((soften(v[0]),) + tuple(v[1:]) if k in m.tex else v) for k, v in m.mats.items()}
    return render(m, 25, -32, size=560, center=(0, .08, 0), dist=5.2, zoom=7.0 if name == 'WolfHerbRoast' else 9.0, bg=BG)

JOBS = [('cauldron_%d' % n, lambda n=n: station('cauldron', n)) for n in (1, 2, 3, 4)]
JOBS += [('barrel_2', lambda: station('barrel', 2)), ('rack_3', lambda: station('rack', 3)), ('distillery_4', lambda: station('distillery', 4))]
JOBS += [('dish_' + d, lambda d=d: dish(d)) for d in DISHES]
if __name__ == '__main__':
    k, n = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, 1)
    for i, (name, job) in enumerate(JOBS):
        if i % n == k: job().save(os.path.join(OUTT, name + '.png')); print(name)
