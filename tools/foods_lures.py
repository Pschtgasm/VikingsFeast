"""3D-Modelle der 8 Koeder (ab 2.4.2), nach den gemalten Bildern in Konzept/Gerichte/Koeder.
Aufruf: python foods_lures.py -> Models/VFP_Lure_<Id>.obj/.mtl + preview_lures.png
Alle sind verschnuerte Buendel: bag() baut Huelle, Schnur und Knoten, danach kommt die Fuellung. Ursprung Mitte unten, vorne = +Z."""
import math, os, random
import numpy as np
from PIL import Image
from meshlib import *
import make_dishes as D
from foods_v2 import cloudberry, raspberry

Z = (0, 0, 0)
MATS = {
    'l_leaf': ((.30, .43, .13), Z), 'l_leaf_d': ((.20, .31, .09), Z), 'l_cord': ((.60, .45, .24), Z),
    'l_dand': ((.98, .74, .08), (.05, .03, 0)), 'l_honey': ((.95, .56, .08), (.14, .07, 0)),
    'l_moss': ((.33, .38, .08), Z), 'l_fern': ((.27, .42, .12), Z), 'l_root': ((.36, .22, .11), Z),
    'l_shroom': ((.90, .62, .16), Z), 'l_stem': ((.88, .74, .48), Z), 'l_blue': ((.12, .16, .36), Z), 'l_eye': ((.45, .82, .96), (.18, .45, .60)),
    'l_swamp': ((.28, .31, .13), Z), 'l_meat': ((.62, .12, .10), Z), 'l_fat': ((.90, .72, .60), Z), 'l_saus': ((.76, .36, .32), Z), 'l_pouch': ((.44, .07, .07), Z),
    'l_fur': ((.55, .56, .58), Z), 'l_fur_l': ((.80, .82, .85), Z), 'l_hide': ((.62, .45, .28), Z), 'l_ice': ((.60, .86, .98), (.10, .24, .32)),
    'l_linen': ((.68, .55, .25), Z), 'l_cake': ((.66, .38, .13), Z), 'l_cake_l': ((.82, .56, .24), Z), 'l_bone': ((.90, .84, .68), Z),
    'l_mist': ((.24, .29, .37), Z), 'l_silk': ((.80, .74, .72), Z), 'l_mage': ((.42, .22, .58), (.05, .01, .09)), 'l_glow': ((.98, .72, .30), (.60, .36, .10)),
    'l_char': ((.13, .11, .11), Z), 'l_ember': ((.98, .42, .08), (.80, .26, .03)), 'l_wire': ((.36, .33, .33), Z), 'l_sear': ((.40, .14, .07), Z), 'l_vine': ((.60, .04, .08), Z), 'l_puff': ((.74, .66, .56), Z),
    'l_birch': ((.78, .74, .68), Z), 'l_birch_d': ((.26, .22, .19), Z), 'l_wool': ((.44, .60, .72), Z), 'l_oat': ((.85, .64, .27), Z), 'l_ling': ((.78, .06, .08), Z), 'l_frost': ((.92, .96, 1.0), (.05, .06, .07)),
}
H = .200                 # Hoehe des Randes
PROF = [(0, 0), (.080, .002), (.122, .030), (.140, .070), (.134, .108), (.116, .136), (.124, .166), (.142, H)]


def rad(y):
    ys = [p[1] for p in PROF[1:]]; rs = [p[0] for p in PROF[1:]]
    return float(np.interp(y, ys, rs))


def at(a, y, off=0.0):
    r = rad(y) + off; return (r * math.sin(a), y, r * math.cos(a))       # a = 0 zeigt nach vorne


def bag(m, mat, cord, seed, rim=None, rough=.05, zig=.022, seg=18):
    """Huelle mit Falten und unregelmaessigem Rand, Schnur um die Taille, eine laengs ueber die Front, Knoten vorne."""
    V, F = lathe(PROF + [None, (.142, H), (.128, H - .004), (.104, .150), (0, .140)], seg); V = V.copy()
    for i, p in enumerate(V):
        r = math.hypot(p[0], p[2])
        if r < 1e-6: continue
        a = math.atan2(p[0], p[2]); t = max(0, p[1] - .10) / .10
        k = 1 + rough * math.sin(a * 7 + seed) * (.35 + .65 * t) + rough * .6 * math.sin(a * 4 + seed * 2.3)
        V[i, 0] *= k; V[i, 2] *= k
        if p[1] > .19: V[i, 1] += zig * math.sin(a * 5 + seed * 1.7) + zig * .5 * math.sin(a * 9 + seed)
    m.add('Bag', mat, (V, F), flat=True)
    if rim:                                                             # Rand in anderer Farbe
        pts = []
        for i in range(seg + 1):
            a = 2 * math.pi * i / seg; k = 1 + rough * math.sin(a * 7 + seed) + rough * .6 * math.sin(a * 4 + seed * 2.3)
            y = H + zig * math.sin(a * 5 + seed * 1.7) + zig * .5 * math.sin(a * 9 + seed)
            pts.append((.137 * k * math.sin(a), y, .137 * k * math.cos(a)))
        m.add('Rim', rim, tube(pts, .0062, seg=5, caps=False))
    yk = .112; w = .0066
    m.add('Cord', cord, tube([at(a, yk + .016 * abs(math.sin(a / 2)), .006) for a in np.linspace(0, 2 * math.pi, 25)], w, seg=6, caps=False))
    m.add('Cord', cord, tube([at(0.0, y, .007) for y in (.108, .085, .060, .035, .012)], w, seg=6))
    kn = np.array(at(0, yk - .002, .012)); m.add('Cord', cord, jitter(sphere(.0155, 8, 6), .12, seed), pos=tuple(kn))
    for s in (-1, 1):
        m.add('Cord', cord, tube([tuple(kn), at(s * .28, .085, .014), at(s * .42, .048, .010)], [w, w * .95, w * .7], seg=6, smooth=3))
        m.add('Cord', cord, torus(.017, .0046, 12, 5), pos=(kn[0] + s * .022, kn[1] + .010, kn[2] + .004), rot=(90, 0, s * 25), scl=(1.2, 1, .8))


def bed(m, mat, seed=1, y=.158, r=.112, h=.030):
    m.add('Bed', mat, jitter(dome(r, h, 14, 4, .004), .06, seed), pos=(0, y, 0), flat=True)


def drip(m, mat, a, n=3, seed=0):
    """Honig/Saft laeuft vorne ueber den Rand."""
    R = random.Random(seed)
    m.add('Drip', mat, jitter(sphere(.032, 9, 6), .12, seed), pos=(.108 * math.sin(a), H + .004, .108 * math.cos(a)), scl=(1.25, .45, 1.0))
    for i in range(n):
        b = a + (i - (n - 1) / 2) * .17; l = R.uniform(.045, .085)
        m.add('Drip', mat, tube([at(b, H - .002, .014), at(b, H - l * .5, .016), at(b, H - l, .018)], [.0085, .0060, .0092], seg=6, smooth=2))


def meat(m, pos, rot, k=1.0, mat='l_meat', seed=1):
    m.add('Meat', mat, jitter(box((.088 * k, .036 * k, .062 * k)), .07, seed), pos=pos, rot=rot, flat=True)
    Rm = rotm(*rot); p = np.array(pos)
    m.add('MeatFat', 'l_fat' if mat == 'l_meat' else 'l_ember', tube([p + Rm @ np.array(q) * k for q in ((-.040, .0195, -.016), (-.010, .0205, .004), (.018, .0205, -.006), (.040, .0195, .014))], [.0024, .0040, .0036, .0020], seg=4))


def berries(m, mat, spots, r=.0145, y=.196):
    for i, (x, z, dy) in enumerate(spots): m.add('Berries', mat, sphere(r, 8, 6), pos=(x, y + dy, z))


def pouch(m, pos, k=1.0):
    m.add('Pouch', 'l_pouch', jitter(lathe([(0, 0), (.024 * k, .004), (.032 * k, .022 * k), (.024 * k, .042 * k), (.010 * k, .052 * k), (.020 * k, .068 * k), (0, .062 * k)], 9), .06, 4), pos=pos, flat=True)
    m.add('PouchCord', 'l_cord', torus(.0125 * k, .0036, 10, 5), pos=(pos[0], pos[1] + .052 * k, pos[2]))


def shroom(m, pos, r, cap, h=.030, rot=(0, 0, 0), dots=0, seed=1):
    m.add('ShroomStem', 'l_stem', cyl(r * .34, h, 7, r * .28), pos=pos, rot=rot)
    top = np.array(pos) + rotm(*rot) @ np.array([0, h, 0]); m.add('ShroomCap', cap, dome(r, r * .62, 11, 4, r * .12), pos=tuple(top), rot=rot)
    R = random.Random(seed)
    for i in range(dots):
        a, t = R.uniform(0, 6.28), R.uniform(.25, .85) * math.pi / 2
        q = np.array([r * math.sin(t) * math.cos(a), r * .62 * math.cos(t) + .001, r * math.sin(t) * math.sin(a)])
        m.add('Glow', 'l_glow', sphere(r * .10, 5, 4), pos=tuple(top + rotm(*rot) @ q))


def leaf(m, mat, a, y0, y1, w, off=.004, vein=None):
    """Blatt, das aussen auf der Huelle liegt."""
    V, F = [], []; n = 7
    for i in range(n):
        t = i / (n - 1); y = y0 + (y1 - y0) * t; b = w * math.sin(math.pi * min(.97, t * .92 + .06)) / 2 / max(rad(y), .05)
        V += [at(a - b, y, off), at(a, y, off + .006), at(a + b, y, off)]
    for i in range(n - 1):
        k = i * 3
        for (p, q, r_) in ((k, k + 1, k + 4), (k, k + 4, k + 3), (k + 1, k + 2, k + 5), (k + 1, k + 5, k + 4)): F.append((p, q, r_))
    V, F = np.array(V, float), np.array(F, int)
    n0 = len(V); V2 = np.vstack([V, V * np.array([.97, 1, .97])]); F2 = np.vstack([F, F[:, ::-1] + n0])     # beidseitig
    if np.cross(V[F[0][1]] - V[F[0][0]], V[F[0][2]] - V[F[0][0]]) @ V[F[0][0]] < 0: F2 = F2[:, ::-1]
    part = m.parts.get('Leaf_' + mat)
    p = m.parts.setdefault('Leaf_' + mat, {'mat': mat, 'V': [], 'F': [], 'n': 0})
    p['V'].append(V2); p['F'].append(F2 + p['n']); p['n'] += len(V2)
    if vein: m.add('Vein', vein, tube([at(a, y, off + .007) for y in np.linspace(y0 + .01, y1, 5)], .0018, seg=4))


def fern(m, a, y0, y1, n=7, side=.034):
    m.add('FernStem', 'l_fern', tube([at(a, y, .010) for y in np.linspace(y0, y1, 5)], .0022, seg=4))
    for i in range(n):
        t = i / (n - 1); y = y0 + (y1 - y0) * t; w = side * (1.05 - .8 * t)
        for s in (-1, 1):
            m.add('Fern', 'l_fern', tube([at(a, y, .010), at(a + s * w * .6 / .13, y + .008, .016), at(a + s * w / .13, y + .016, .010)], [.0052, .0062, .0012], seg=4), flat=True)


def GameLure(new):
    m = new('GameLure'); bag(m, 'l_leaf', 'l_cord', 1, rim='l_leaf_d')
    for i in range(7): leaf(m, 'l_leaf_d' if i % 2 else 'l_leaf', i * 2 * math.pi / 7 + .4, .012, .205, .115, vein='l_leaf_d' if i % 2 == 0 else 'l_leaf')
    bed(m, 'l_leaf_d')
    for (x, y, z) in ((0, .204, .040), (.040, .204, .012), (-.040, .202, .030), (.008, .206, -.030), (-.034, .204, -.042), (.052, .200, .054), (-.012, .200, .078)): raspberry(m, (x, y, z), 1.5)
    for (x, y, z, r) in ((-.066, .218, -.002, .036), (.052, .222, -.050, .036), (.084, .204, .010, .022)):
        for lv, (k, h) in enumerate(((1, 0), (.72, .008), (.42, .015))):
            for j in range(14 - lv * 3):
                a = j * 2 * math.pi / (14 - lv * 3) + lv * .3
                m.add('Dandelion', 'l_dand', tube([(x, y + h, z), (x + r * k * math.sin(a), y + h + .004, z + r * k * math.cos(a))], [.0045, .0038], seg=4))
        m.add('Dandelion', 'l_dand', sphere(r * .30, 7, 5), pos=(x, y + .015, z))
    drip(m, 'l_honey', .75, 3, 4); return m


def ForestLure(new):
    m = new('ForestLure'); bag(m, 'l_moss', 'l_root', 2, rim='l_fern', rough=.07)
    for i in range(9): fern(m, i * 2 * math.pi / 9 + .33, .020 + .01 * (i % 3), .215, 7)
    bed(m, 'l_moss', 2)
    m.add('Eye', 'l_eye', sphere(.034, 10, 7), pos=(0, .206, .012), flat=True)
    for (x, z, r, ry) in ((-.062, .006, .034, 20), (.014, -.062, .036, -10), (.068, .010, .028, -20), (.006, .072, .029, 10)): shroom(m, (x, .176, z), r, 'l_shroom', .032, (ry * .5, 0, -ry))
    berries(m, 'l_blue', ((-.036, -.044, .002), (.046, -.030, .002), (-.042, .050, 0), (.044, .050, 0), (-.022, -.074, -.004), (.066, -.052, -.006), (-.080, -.040, -.006), (-.068, .040, -.004)), .0150); return m


def BloodLure(new):
    m = new('BloodLure'); bag(m, 'l_swamp', 'l_cord', 3, rim='l_swamp', rough=.075, zig=.026); bed(m, 'l_meat', 3)
    meat(m, (-.036, .206, -.012), (12, 30, 14), 1.05, seed=2); meat(m, (-.024, .200, .052), (22, -12, -6), .82, seed=5)
    for (a, b) in (((.018, .040), (.082, .058)), ((.028, .008), (.092, .016)), ((-.004, .082), (.052, .092))):
        p = [(a[0], .196, a[1]), ((a[0] + b[0]) / 2, .216, (a[1] + b[1]) / 2), (b[0], .196, b[1])]; m.add('Sausage', 'l_saus', tube(p, [.0085, .0180, .0085], seg=8, smooth=4))
    pouch(m, (.022, .194, -.056), 1.15); return m


def WolfLure(new):
    m = new('WolfLure'); bag(m, 'l_fur', 'l_hide', 4, rim='l_hide', rough=.06, zig=.018); R = random.Random(4)
    for ring in range(6):                                              # Fellbueschel in Reihen nach unten
        y = .036 + ring * .032
        for i in range(17):
            a = 2 * math.pi * (i + .5 * (ring % 2)) / 17 + R.uniform(-.06, .06); l = R.uniform(.030, .044)
            if abs(math.atan2(math.sin(a), math.cos(a))) < .16 and y < .12: continue
            m.add('FurL' if (i + ring) % 3 == 0 else 'Fur', 'l_fur_l' if (i + ring) % 3 == 0 else 'l_fur', tube([at(a, y, -.004), at(a, max(y - l * .5, .008), .013), at(a, max(y - l, .003), .014)], [.0135, .0095, .0008], seg=4), flat=True)
    bed(m, 'l_hide', 4); meat(m, (-.038, .206, .004), (14, 25, 12), 1.1, seed=3); meat(m, (.042, .204, .034), (16, -28, -10), 1.0, seed=6)
    berries(m, 'l_blue', ((-.050, .066, 0), (-.026, .080, 0), (.080, -.024, 0), (.060, -.052, .002), (-.054, -.056, 0), (-.012, .056, .008)), .0140)
    m.add('Ice', 'l_ice', jitter(lathe([(0, 0), (.024, .010), (.022, .034), (0, .060)], 6), .12, 3), pos=(.012, .196, -.046), rot=(8, 0, -12), flat=True)
    for i in range(10): m.add('Frost', 'l_frost', sphere(.0058, 5, 4), pos=at(R.uniform(0, 6.28), R.uniform(.03, .19), .014))
    return m


def FulingCake(new):
    m = new('FulingCake'); bag(m, 'l_linen', 'l_cord', 5, rim='l_linen', rough=.06, zig=.030); R = random.Random(5)
    m.add('Cake', 'l_cake', jitter(dome(.124, .078, 16, 6, .012), .06, 5), pos=(0, .178, 0), flat=True)
    def top(x, z): return .178 + .078 * math.sqrt(max(0, 1 - (x * x + z * z) / .0154))
    for i in range(16):
        a, r = R.uniform(0, 6.28), R.uniform(.02, .098); x, z = r * math.cos(a), r * math.sin(a); m.add('Flakes', 'l_cake_l', sphere(.0115, 6, 4), pos=(x, top(x, z) + .002, z), scl=(1.3, .5, .8), rot=(R.uniform(-20, 20), R.uniform(0, 180), 0))
    m.add('Glaze', 'l_honey', jitter(dome(.066, .020, 12, 3, .002), .14, 7), pos=(0, .242, .004))
    for (x, z) in ((.006, -.044), (-.056, .012), (.058, .000), (.012, .050)): cloudberry(m, (x, top(x, z) + .012, z), 1.5)
    k = np.array(at(0, .110, .030)); m.add('Bone', 'l_bone', cyl(.0072, .046, 7), pos=(k[0] - .023, k[1], k[2]), rot=(0, 0, -90))
    for s in (-1, 1):
        for d in (-1, 1): m.add('Bone', 'l_bone', sphere(.0105, 7, 5), pos=(k[0] + s * .026, k[1] + d * .0075, k[2]))
    return m


def CrawlerLure(new):
    m = new('CrawlerLure'); bag(m, 'l_mist', 'l_silk', 6, rim='l_mist', rough=.06, zig=.028)
    for i in range(7): leaf(m, 'l_mist', i * 2 * math.pi / 7 + .4, .010, .215, .120, .006, vein='l_silk' if i % 2 == 0 else None)
    bed(m, 'l_mist', 6)
    for i, (x, z, r) in enumerate(((-.034, -.030, .050), (-.064, .036, .034), (-.004, .062, .034), (.036, .020, .040))): shroom(m, (x, .172, z), r, 'l_mage', .038 if i == 0 else .026, (0, 0, 0), 12, i)
    pouch(m, (.052, .190, -.044), 1.05); drip(m, 'l_honey', .70, 3, 8); return m


def EmberLure(new):
    m = new('EmberLure'); bag(m, 'l_char', 'l_wire', 7, rim='l_ember', rough=.075, zig=.030); R = random.Random(7)
    for i in range(12):                                                # Glutrisse
        a, y = R.uniform(.4, 5.9), R.uniform(.02, .15); pts = [at(a, y, .004)]
        for j in range(3): a += R.uniform(-.09, .09); y += R.uniform(.006, .014); pts.append(at(a, y, .004))
        m.add('Embers', 'l_ember', tube(pts, [.0012, .0032, .0028, .0010], seg=4))
    bed(m, 'l_char', 7); meat(m, (-.022, .208, .034), (18, 14, 6), 1.05, 'l_sear', 4); meat(m, (.034, .206, .050), (20, -24, -6), .90, 'l_sear', 9)
    berries(m, 'l_vine', ((-.074, -.012, .004), (-.050, -.034, .008), (-.060, -.006, .020), (-.030, -.056, .006), (-.078, .020, 0), (-.036, -.022, .022), (-.010, -.070, .006), (-.012, -.044, .018)), .0165)
    m.add('VineStem', 'l_root', tube([(-.060, .222, -.020), (-.024, .240, -.050), (.004, .256, -.078)], [.0026, .0030, .0034], seg=5, smooth=2))
    m.add('Puff', 'l_puff', jitter(sphere(.038, 10, 7), .05, 7), pos=(.058, .214, -.026), scl=(1, .85, 1)); return m


def FrostLure(new):
    m = new('FrostLure'); bag(m, 'l_birch', 'l_wool', 8, rim='l_frost', rough=.05, zig=.024); R = random.Random(8)
    for i in range(34):                                                # dunkle Rindenstriche
        a, y, w = R.uniform(0, 6.28), R.uniform(.02, .19), R.uniform(.06, .20); m.add('Bark', 'l_birch_d', tube([at(a - w / 2, y, .003), at(a, y, .005), at(a + w / 2, y, .003)], [.0008, .0026, .0008], seg=4))
    bed(m, 'l_oat', 8)
    for i in range(7):                                                 # Haferrispen
        a = math.radians(150 + i * 26); x, z = .030 * math.sin(a) - .030, .030 * math.cos(a) - .018; ex, ez = x + .070 * math.sin(a), z + .070 * math.cos(a); y1 = .246 - .010 * (i % 3)
        m.add('OatStem', 'l_oat', tube([(x, .180, z), ((x + ex) / 2, y1, (z + ez) / 2), (ex, y1 - .022, ez)], .0020, seg=4, smooth=3))
        for j in range(6):
            t = .30 + .13 * j; p = np.array([x + (ex - x) * t, .200 + (y1 - .200) * math.sin(math.pi * min(t, .8) / 1.6) + .004, z + (ez - z) * t]); s = 1 if j % 2 else -1
            m.add('Oats', 'l_oat', lathe([(0, 0), (.0072, .009), (.0058, .018), (0, .028)], 6), pos=tuple(p + np.array([s * .007 * math.cos(a), 0, -s * .007 * math.sin(a)])), rot=look_rot((math.sin(a) + s * .5 * math.cos(a), -.35, math.cos(a) - s * .5 * math.sin(a))), flat=True)
    berries(m, 'l_ling', ((.030, .016, .010), (.058, .002, .008), (.046, -.030, .008), (.076, -.022, .002), (.010, .044, .006), (.040, .050, .006), (-.018, .068, .002), (.014, .076, .002), (.072, .034, .002), (.028, -.056, .004), (-.044, .058, 0), (.030, .030, .024)), .0165)
    for (x, z, r) in ((.062, -.058, 30), (.000, .020, -40)): m.add('Leaves', 'l_fern', sphere(.020, 7, 5), pos=(x, .224, z), rot=(20, r, 35), scl=(1.2, .18, .6))
    drip(m, 'l_honey', .72, 3, 11)
    for i in range(16): m.add('Frost', 'l_frost', jitter(sphere(R.uniform(.007, .013), 6, 4), .2, i), pos=at(R.uniform(0, 6.28), R.choice((.03, .06, .19, .196)), .003), scl=(1, .6, 1), flat=True)
    return m


ALL = [GameLure, ForestLure, BloodLure, WolfLure, FulingCake, CrawlerLure, EmberLure, FrostLure]

if __name__ == '__main__':
    D.MATS.update(MATS)

    def new(name):
        m = Model('VFP_Lure_' + name)
        for k, v in {**D.MATS, **MATS}.items(): m.mat(k, *v)      # vor dem Bauen, damit die Texturen zugeordnet werden
        return m
    T = 400; im = Image.new('RGB', (T * 4, T * 2), (60, 54, 46))
    for i, f in enumerate(ALL):
        mdl = f(D.M if False else new)
        used = {p['mat'] for p in mdl.parts.values()}; mdl.mats = {k: v for k, v in mdl.mats.items() if k in used}
        print('%-26s %5d Dreiecke' % (mdl.name, mdl.export(D.OUT)))
        im.paste(render(mdl, 18, -38, size=T, center=(0, .125, 0), dist=5.2, zoom=9.5, bg=((70, 62, 52), (70, 62, 52))), ((i % 4) * T, (i // 4) * T))
    im.save(os.path.join(D.HERE, 'preview_lures.png'))
