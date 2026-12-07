"""Erzeugt die 4 Modelle der Mod als OBJ/MTL (Ordner ../Models) und Vorschaubilder.
Aufruf:  python make_models.py          (benoetigt numpy + pillow)
Teilenamen: 'B_'  = immer sichtbar, 'S2_'/'S3_'/'S4_' = nur auf dieser Runenkessel-Stufe sichtbar,
            'S1_' = Basisstufe. Eigene Blender-Modelle koennen dieselben Objektnamen verwenden."""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from meshlib import *
import stations_v2 as v2

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'Models')

PALETTE = {  # Valheim-Stil: gedaempfte, dunklere Farben, wenig Leuchten; Zeichen (rune_*) leuchten etwas staerker
    'stone': ((0.36, 0.35, 0.33), (0.00, 0.00, 0.00)),
    'stone_dark': ((0.22, 0.21, 0.20), (0.00, 0.00, 0.00)),
    'wood': ((0.30, 0.20, 0.12), (0.00, 0.00, 0.00)),
    'wood_dark': ((0.17, 0.12, 0.08), (0.00, 0.00, 0.00)),
    'wood_pale': ((0.45, 0.38, 0.28), (0.00, 0.00, 0.00)),
    'wood_warm': ((0.44, 0.29, 0.16), (0.00, 0.00, 0.00)),
    'iron': ((0.12, 0.12, 0.13), (0.00, 0.00, 0.00)),
    'copper': ((0.50, 0.30, 0.16), (0.00, 0.00, 0.00)),
    'rope': ((0.45, 0.38, 0.25), (0.00, 0.00, 0.00)),
    'leaf': ((0.20, 0.30, 0.12), (0.00, 0.00, 0.00)),
    'moss': ((0.24, 0.32, 0.14), (0.00, 0.00, 0.00)),
    'antler': ((0.62, 0.56, 0.42), (0.00, 0.00, 0.00)),
    'bone': ((0.70, 0.65, 0.50), (0.00, 0.00, 0.00)),
    'glow_gold': ((0.75, 0.48, 0.16), (0.34, 0.20, 0.05)),
    'glow_green': ((0.42, 0.58, 0.20), (0.16, 0.30, 0.05)),
    'glow_pink': ((0.52, 0.55, 0.80), (0.16, 0.20, 0.34)),
    'glow_blue': ((0.55, 0.72, 0.85), (0.12, 0.24, 0.34)),
    'crystal_green': ((0.40, 0.55, 0.25), (0.06, 0.14, 0.03)),
    'crystal_blue': ((0.40, 0.50, 0.66), (0.03, 0.06, 0.14)),
    'cap_purple': ((0.30, 0.28, 0.44), (0.03, 0.03, 0.08)),
    'mush_stem': ((0.70, 0.68, 0.62), (0.00, 0.00, 0.00)),
    'ice': ((0.34, 0.43, 0.52), (0.03, 0.06, 0.09)),
    'ice_deep': ((0.26, 0.36, 0.48), (0.03, 0.08, 0.15)),
    'frost': ((0.44, 0.48, 0.53), (0.00, 0.00, 0.00)),
    'glass': ((0.38, 0.48, 0.54), (0.02, 0.05, 0.08)),
    'glass_green': ((0.30, 0.40, 0.19), (0.03, 0.07, 0.01)),
    'glass_purple': ((0.34, 0.32, 0.46), (0.03, 0.03, 0.08)),
    'herb_red': ((0.48, 0.22, 0.14), (0.00, 0.00, 0.00)),
    'herb_orange': ((0.55, 0.36, 0.16), (0.00, 0.00, 0.00)),
    'herb_yellow': ((0.55, 0.48, 0.22), (0.00, 0.00, 0.00)),
    'herb_green': ((0.30, 0.38, 0.16), (0.00, 0.00, 0.00)),
    'meat': ((0.50, 0.22, 0.18), (0.00, 0.00, 0.00)),
    'fish': ((0.55, 0.55, 0.50), (0.00, 0.00, 0.00)),
    'clay': ((0.46, 0.28, 0.17), (0.00, 0.00, 0.00)),
    'cloth': ((0.55, 0.50, 0.40), (0.00, 0.00, 0.00)),
    'wax': ((0.55, 0.10, 0.08), (0.00, 0.00, 0.00)),
    'copper_dark': ((0.30, 0.17, 0.09), (0.00, 0.00, 0.00)),
    'crystal_purple': ((0.55, 0.35, 0.80), (0.30, 0.14, 0.45)),
    'cap_glow': ((0.50, 0.30, 0.70), (0.22, 0.10, 0.34)),
    'ember': ((0.95, 0.42, 0.10), (0.70, 0.26, 0.04)),
    'water_green': ((0.30, 0.42, 0.16), (0.10, 0.20, 0.03)),
    'herb_purple': ((0.40, 0.26, 0.48), (0.00, 0.00, 0.00)),
    'herb_stem': ((0.42, 0.36, 0.20), (0.00, 0.00, 0.00)),
    'mush_dry': ((0.52, 0.36, 0.22), (0.00, 0.00, 0.00)),
    'void': ((0.04, 0.04, 0.05), (0.00, 0.00, 0.00)),
    'mead': ((0.88, 0.56, 0.14), (0.40, 0.22, 0.04)),
    'foam': ((0.86, 0.82, 0.70), (0.00, 0.00, 0.00)),
    'rune_gold': ((0.95, 0.70, 0.25), (0.60, 0.38, 0.08)),
    'rune_green': ((0.55, 0.85, 0.25), (0.30, 0.60, 0.08)),
    'rune_pink': ((0.70, 0.65, 0.95), (0.38, 0.34, 0.62)),
    'rune_blue': ((0.60, 0.85, 1.00), (0.25, 0.50, 0.70)),
}

def newmodel(name, used):
    m = Model(name)
    for k in used: m.mat(k, *PALETTE[k])
    return m

# ---- Leuchtzeichen je Runenkessel-Stufe (keine echten Runen):
#      S1 Eberkopf, S2 toter Baum, S3 Seeker, S4 Schneeflocke.  Linienzeichnung im 0..100-Raster (y nach unten).
def _bez(p0, p1, p2, p3, n=10):
    return [tuple((1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t*t*c + t**3*d for a, b, c, d in zip(p0, p1, p2, p3)) for t in [i / n for i in range(n + 1)]]

def _arc(cx, cy, rx, ry, a0, a1, n=14):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def _sigil_lines(n):
    L = []; D = []
    if n == 1:   # Eberkopf mit Hauern
        L += [[(30, 30), (22, 16), (36, 24)], [(70, 30), (78, 16), (64, 24)],
              _bez((30, 28), (24, 50), (32, 70), (40, 80)) + [(60, 80)] + _bez((60, 80), (68, 70), (76, 50), (70, 28)), [(30, 28), (70, 28)],
              _arc(50, 72, 10, 7, 0, 360), _bez((42, 76), (28, 82), (16, 66), (24, 48)), _bez((58, 76), (72, 82), (84, 66), (76, 48)),
              [(24, 48), (28, 58)], [(76, 48), (72, 58)]]
        D += [(40, 44, 3), (60, 44, 3), (46, 72, 1.8), (54, 72, 1.8)]
    elif n == 2:  # toter Baum
        L += [[(14, 90), (86, 90)], _bez((46, 90), (48, 70), (44, 56), (48, 40)), _bez((54, 90), (54, 70), (58, 56), (54, 40)),
              _bez((48, 40), (40, 28), (28, 26), (20, 14)), _bez((54, 40), (62, 28), (74, 26), (80, 14)), _bez((51, 40), (50, 28), (54, 20), (50, 8)),
              [(34, 26), (30, 36)], [(68, 26), (74, 36)], _bez((44, 90), (36, 86), (30, 88), (24, 84)), _bez((56, 90), (64, 86), (70, 88), (76, 84))]
    elif n == 3:  # Seeker
        L += [_arc(50, 62, 16, 24, 0, 360), [(50, 40), (50, 86)], _bez((44, 40), (38, 26), (26, 18), (16, 22)), _bez((56, 40), (62, 26), (74, 18), (84, 22)),
              [(36, 56), (22, 50)], [(36, 66), (20, 68)], [(38, 76), (26, 86)], [(64, 56), (78, 50)], [(64, 66), (80, 68)], [(62, 76), (74, 86)]]
        D += [(16, 22, 2.5), (84, 22, 2.5)]
    else:         # Schneeflocke mit Zacken
        for k in range(6):
            a = math.radians(60 * k - 90)
            P = lambda r, o=0: (50 + r * math.cos(a + o), 50 + r * math.sin(a + o))
            L += [[(50, 50), P(40)], [P(22), P(30, .32)], [P(22), P(30, -.32)], [P(32), P(39, .22)], [P(32), P(39, -.22)]]
    return L, D

def glyph(m, part, mat, parent, z=.0, s=1.0):
    """Leuchtzeichen der jeweiligen Stufe (aus dem Teilenamen 'S<n>_...') aus flachen Strichen."""
    n = int(part[1]) if part[:1] == 'S' and part[1:2].isdigit() else 1
    if mat.startswith('glow_'): mat = 'rune_' + mat[5:]   # eigenes, helleres Material fuer die Zeichen
    k = s; sc = .0055; w = .026; d = .03
    P = lambda q: ((q[0] - 50) * sc, (50 - q[1]) * sc + .04)
    lines, dots = _sigil_lines(n)
    for pl in lines:
        for p, q in zip(pl, pl[1:]):
            (x0, y0), (x1, y1) = P(p), P(q); ln = math.hypot(x1 - x0, y1 - y0)
            if ln < 1e-5: continue
            m.add(part, mat, box((ln + w * .6, w, d)), pos=((x0 + x1) / 2, (y0 + y1) / 2, z),
                  rot=(0, 0, math.degrees(math.atan2(y1 - y0, x1 - x0))), parent=parent + (k,))
    for x, y, r in dots:
        cx, cy = P((x, y))
        m.add(part, mat, cyl(max(r * sc, .022), d, 8), pos=(cx, cy, z + d / 2), rot=(90, 0, 0), parent=parent + (k,))

def mushroom(m, capp, stemp, spotp, base, R, H, tilt=(0, 0, 0), seed=0, capmat='cap_purple', spotmat='glow_pink'):
    rnd = random.Random(seed)
    stem_h = H * 1.7
    rm = rotm(*tilt)
    top = np.array(base) + rm @ np.array([0, stem_h, 0])
    mid = np.array(base) + rm @ np.array([0, stem_h * .5, 0]) + np.array([.02, 0, 0])
    m.add(stemp, 'mush_stem', tube([base, mid, top], [R * .22, R * .16, R * .13], seg=7, smooth=3))
    m.add(capp, capmat, dome(R, H, 12, 5), pos=tuple(top), rot=tilt)
    for i in range(6):
        t = rnd.uniform(.35, 1.1); ph = rnd.uniform(0, 6.28)
        p = np.array([R * math.sin(t) * math.cos(ph) * 1.0, H * math.cos(t), R * math.sin(t) * math.sin(ph)]) * 1.02
        m.add(spotp, spotmat, sphere(R * .09, 6, 4), pos=tuple(top + rm @ p))

def crystal(m, part, mat, base, direction, r, h, seg=6):
    prof = [(0, 0), (r, 0), None, (r, 0), (r, h * .68), None, (r, h * .68), (0, h)]
    m.add(part, mat, lathe(prof, seg), pos=base, rot=look_rot(direction), flat=True)

def rocks(m, part, mat, n, radius, y, size, seed, arc=(0, 2 * math.pi)):
    R = random.Random(seed)
    for i in range(n):
        a = arc[0] + (arc[1] - arc[0]) * i / n + R.uniform(-.08, .08)
        r = radius + R.uniform(-.05, .05); s = R.uniform(.88, 1.15)
        m.add(part, mat, jitter(sphere(1, 7, 5), .16, i + seed), pos=(r * math.cos(a), y, r * math.sin(a)),
              scl=(size * 1.1 * s, size * .7 * s, size * .95 * s), rot=(0, -math.degrees(a), 0), flat=True)

def dragon(m, ice, eye, pos, yaw, k=1.0):
    p = (pos, (0, yaw, 0), k)
    m.add(ice, 'ice', box((.36, .2, .24)), pos=(.18, 0, 0), parent=p)
    m.add(ice, 'ice', box((.3, .12, .16)), pos=(.46, -.03, 0), rot=(0, 0, -6), parent=p)
    m.add(ice, 'ice', box((.34, .05, .17)), pos=(.4, -.14, 0), rot=(0, 0, -9), parent=p)
    for s in (-1, 1):
        m.add(ice, 'ice', tube([(.05, .1, s * .08), (-.12, .22, s * .13), (-.3, .26, s * .18)], [.04, .03, .008], seg=5, smooth=3), parent=p)
        m.add(ice, 'frost', cone(.025, .07, 5), pos=(.58, -.1, s * .05), rot=(180, 0, 0), parent=p)
        m.add(eye, 'glow_blue', sphere(.035, 6, 4), pos=(.24, .07, s * .125), parent=p)
        m.add(ice, 'ice', cone(.03, .09, 5), pos=(.5, .06, s * .06), parent=p)
    for i in range(3):
        m.add(ice, 'ice_deep', cone(.04, .12, 5), pos=(-.02 - i * .1, .1, 0), rot=(0, 0, 70), parent=p)

# =================================================================== gemeinsame Deko fuer die Erweiterungen
THEME = {2: dict(rune='glow_green', crystal='crystal_green', glass='glass_green', core='crystal_green'),
         3: dict(rune='glow_pink', crystal='crystal_blue', glass='glass_purple', core='cap_purple'),
         4: dict(rune='glow_blue', crystal='ice_deep', glass='glass', core='ice')}

def allmats(name): return newmodel(name, list(PALETTE.keys()))

def skull(m, P, pos, yaw=0, k=1.0):
    p = (pos, (0, yaw, 0), k)
    m.add(P + 'Skull', 'bone', sphere(.21, 9, 7), scl=(1.0, .9, 1.15), parent=p)
    m.add(P + 'Skull', 'bone', box((.2, .12, .22)), pos=(0, -.14, .2), parent=p)
    m.add(P + 'Skull', 'bone', box((.17, .05, .18)), pos=(0, -.22, .17), parent=p)
    for s in (-1, 1):
        m.add(P + 'SkullEyes', 'glow_green', sphere(.045, 6, 4), pos=(s * .08, .01, .22), parent=p)
        m.add(P + 'Skull', 'antler', tube([(s * .1, .1, 0), (s * .3, .23, 0), (s * .5, .5, 0), (s * .48, .73, 0)], [.055, .045, .03, .008], seg=6, smooth=4), parent=p)

def ribs(m, P, a, b, apex, zs):
    for z in zs:
        dx = b[0] - a[0]
        path = [(a[0], a[1], z), (a[0] + dx * .15, apex * .85, z), (a[0] + dx * .5, apex, z), (b[0] - dx * .15, apex * .85, z), (b[0], b[1], z)]
        m.add(P + 'Bones', 'bone', tube(path, [.05, .045, .04, .04, .02], seg=6, smooth=5))

def femur(m, P, a, b):
    m.add(P + 'Bones', 'bone', tube([a, b], .045, seg=6))
    for e, o in ((a, .035), (b, .035)):
        for z in (-1, 1):
            m.add(P + 'Bones', 'bone', sphere(.07, 6, 4), pos=(e[0], e[1], e[2] + z * o))

def moss_drips(m, P, pts, R, Lmin=.1, Lmax=.3):
    for (x, y, z) in pts:
        L = R.uniform(Lmin, Lmax)
        m.add(P + 'Moss', 'moss', sphere(1, 6, 4), pos=(x, y - L * .5, z), scl=(.045, L * .55, .045), flat=True)

def moss_patches(m, P, pts, R):
    for (x, y, z) in pts:
        m.add(P + 'Moss', 'moss', sphere(1, 6, 4), pos=(x, y, z), scl=(R.uniform(.09, .15), .05, R.uniform(.08, .12)), rot=(0, R.uniform(0, 180), 0), flat=True)

def crystals_at(m, P, mat, spots, R, n=3, hmin=.15, hmax=.32, rmin=.03, rmax=.05):
    for (x, y, z) in spots:
        for i in range(n):
            crystal(m, P + 'Crystals', mat, (x + R.uniform(-.1, .1), y, z + R.uniform(-.1, .1)), (R.uniform(-.4, .4), 1, R.uniform(-.4, .4)),
                    R.uniform(rmin, rmax), R.uniform(hmin, hmax), 5)

def mush_at(m, P, items, seed0=0):
    for i, (b, r, h, tl) in enumerate(items):
        mushroom(m, P + 'Caps', P + 'Stems', P + 'Spots', b, r, h, tl, seed=seed0 + i)

def icicles(m, P, pts, R, Lmin=.1, Lmax=.28):
    for (x, y, z) in pts:
        crystal(m, P + 'Icicles', 'ice', (x, y, z), (0, -1, 0), .028, R.uniform(Lmin, Lmax), 5)

def frost_caps(m, P, items):
    for (pos, sc) in items:
        m.add(P + 'Frost', 'frost', sphere(1, 8, 5), pos=pos, scl=sc, flat=True)

def dragon_neck(m, P, base, s, k=1.0):
    rel = np.array([(0, 0, 0), (s * .12, .3, 0), (-s * .03, .62, 0), (-s * .33, .74, 0)]) * k
    pts = np.array(base) + rel
    m.add(P + 'Dragons', 'ice', tube(pts, np.array([.13, .11, .095, .085]) * k, seg=7, smooth=4))
    for i in range(3):
        t = (i + 1) / 4
        p = pts[0] * (1 - t) + pts[2] * t + np.array([s * .08 * k, .02, 0])
        m.add(P + 'Dragons', 'ice_deep', cone(.035 * k, .11 * k, 5), pos=tuple(p), rot=(0, 0, -s * 40))
    dragon(m, P + 'Dragons', P + 'DragonEyes', tuple(pts[-1]), 0 if s < 0 else 180, k=k)

def lamp(m, P, pos, glow):
    x, y, z = pos
    m.add('B_Lamp', 'iron', box((.13, .03, .13)), pos=(x, y + .015, z))
    m.add('B_Lamp', 'iron', cone(.1, .06, 4), pos=(x, y + .27, z), rot=(0, 45, 0))
    for cx, cz in ((-.055, -.055), (.055, -.055), (-.055, .055), (.055, .055)):
        m.add('B_Lamp', 'iron', box((.012, .22, .012)), pos=(x + cx, y + .14, z + cz))
    m.add(P + 'LampGlow', glow, box((.09, .16, .09)), pos=(x, y + .13, z))

# =================================================================== Ausgabe
def sheet(path, tiles, size=520):
    n = len(tiles); font = ImageFont.load_default(size=26)
    im = Image.new('RGB', (size * n, size + 40), (10, 14, 16)); d = ImageDraw.Draw(im)
    for i, (title, tile) in enumerate(tiles):
        im.paste(tile, (i * size, 40)); d.text((i * size + 14, 6), title, fill=(230, 210, 150), font=font)
    im.save(path)


# =================================================================== METFAESSCHEN (Gruppengetraenke, auf dem Servierbrett)
def build_keg():
    m = allmats('VFP_Keg')
    L, cy = .62, .36
    def rad(t): return .2 + .05 * math.sin(math.pi * t)
    prof = [(0, 0), (rad(0), 0), None] + [(rad(i / 10), L * i / 10) for i in range(11)] + [None, (rad(1), L), (0, L)]
    m.add('K_Barrel', 'wood', lathe(prof, 14), pos=(-L / 2, cy, 0), rot=(0, 0, -90))
    for t in (.1, .9):
        m.add('K_Hoops', 'iron', torus(rad(t) + .005, .018, 20, 5), pos=(-L / 2 + L * t, cy, 0), rot=(0, 0, 90))
    for t in (.26, .74):   # farbige Baender in der Getraenkefarbe (im Spiel eingefaerbt)
        m.add('K_Bands', 'mead', torus(rad(t) + .006, .02, 20, 5), pos=(-L / 2 + L * t, cy, 0), rot=(0, 0, 90))
    for x in (-L / 2 - .005, L / 2 + .005):
        m.add('K_Ends', 'wood_dark', cyl(.2, .012, 14), pos=(x, cy, 0), rot=(0, 0, 90))
    m.add('K_Tap', 'copper', cyl(.022, .12, 8), pos=(L / 2 + .06, cy - .05, 0), rot=(0, 0, 90))
    m.add('K_Tap', 'copper', box((.02, .06, .02)), pos=(L / 2 + .11, cy - .08, 0))
    m.add('K_Bung', 'wood_dark', cyl(.035, .03, 8), pos=(0, cy + rad(.5) - .005, 0))
    for x in (-.2, .2):   # Boecke
        for z in (-.13, .13):
            m.add('K_Stand', 'wood_dark', box((.05, .26, .05)), pos=(x, .13, z), rot=(z * 120, 0, 0))
        m.add('K_Stand', 'wood', box((.06, .05, .34)), pos=(x, .2, 0))
    for i, (x, z, a) in enumerate(((.38, .2, 25), (-.36, .22, -30))):   # Trinkhoerner
        pts = [(x, .05, z), (x + .06 * math.cos(math.radians(a)), .08, z + .06 * math.sin(math.radians(a))), (x + .14 * math.cos(math.radians(a)), .16, z + .12 * math.sin(math.radians(a)))]
        m.add('K_Horns', 'antler', tube(pts, [.012, .03, .05], seg=8, smooth=3))
        m.add('K_Horns', 'mead', sphere(.04, 8, 4), pos=pts[-1], scl=(1, .25, 1))
    return m

if __name__ == '__main__':
    previews = '--no-preview' not in sys.argv
    models = [v2.build_cauldron_v2(newmodel, glyph, mushroom, crystal, dragon_neck, skull, PALETTE),
              v2.build_barrel_v2(newmodel, glyph, mushroom, crystal, dragon, PALETTE),
              v2.build_rack_v2(newmodel, glyph, mushroom, crystal, dragon_neck, skull, PALETTE),
              v2.build_distillery_v2(newmodel, glyph, mushroom, crystal, dragon_neck, skull, PALETTE)]
    for m in models + [build_keg()]:
        n = m.export(OUT); print('%-22s %3d Teile %6d Dreiecke' % (m.name, len(m.parts), n))
    if previews:
        c, b, r, d = models
        # Nur fuer die Vorschau (nach dem Export): Platzhalter fuer Vanilla-Topf und Feuer, die im Spiel dazukommen
        c.add('X_Pot', 'iron', lathe([(0, .35), (.32, .38), (.46, .55), (.48, .75), (.44, .92), (.47, .95), (.4, .95), (.38, .9), (0, .88)], 16))
        c.add('X_Pot', 'mead', cyl(.39, .02, 14), pos=(0, .86, 0))
        for k in range(3):
            a = 2 * math.pi * k / 3
            c.add('X_Pot', 'iron', tube([(.36 * math.cos(a), .45, .36 * math.sin(a)), (.5 * math.cos(a), 0, .5 * math.sin(a))], .025, seg=5))
            c.add('X_Pot', 'wood_dark', cyl(.05, .55, 6), pos=(-.27 * math.cos(a), .06, -.27 * math.sin(a)), rot=(90, math.degrees(a) + 90, 0))
        c.add('X_Pot', 'ember', sphere(.16, 8, 5), pos=(0, .05, 0), scl=(1.3, .5, 1.3))
        def stage(n): return lambda p: p.startswith(('B_', 'X_', 'S%d_' % n))
        tiles = [('Stufe %d' % n, render(c, 28, 17, include=stage(n), center=(.2, 1.1, 0), dist=5.6, zoom=.66)) for n in (1, 2, 3, 4)]
        sheet(os.path.join(HERE, 'preview_cauldron.png'), tiles)
        T = 380
        rows = []
        for mdl, ctr, zm, yaw, extra in ((b, (0, .6, 0), 1.05, 35, ('F_Top',)), (r, (.25, 1.0, 0), .75, 25, ()), (d, (.1, .85, 0), .85, 28, ())):
            rows.append([render(mdl, yaw, 16, size=T, include=(lambda n, e: (lambda p: p.startswith(('B_', 'D_', 'S%d_' % n) + e)))(n, extra), center=ctr, dist=5.4, zoom=zm) for n in (2, 3, 4)])
        rows.append([render(b, 35, 16, size=T, include=(lambda st: (lambda p: p.startswith(('B_', 'S2_', st))))(st), center=(0, .7, 0), dist=5.4, zoom=1.0)
                     for st in ('F_Top', 'F_Fermenting', 'F_Ready')])
        im = Image.new('RGB', (T * 3, T * 4 + 40), (10, 14, 16)); dr = ImageDraw.Draw(im); f = ImageFont.load_default(size=24)
        for ci, t in enumerate(('Stufe 2 Sumpf', 'Stufe 3 Nebelland', 'Stufe 4 Hoher Norden')): dr.text((ci * T + 12, 8), t, fill=(230, 210, 150), font=f)
        for ri, row in enumerate(rows):
            for ci, t in enumerate(row): im.paste(t, (ci * T, 40 + ri * T))
        for ci, t in enumerate(('Gaerfass: befuellt', 'gaert', 'fertig')): dr.text((ci * T + 12, 40 + 3 * T + 8), t, fill=(230, 210, 150), font=f)
        im.save(os.path.join(HERE, 'preview_extensions.png'))
