"""Gerichte 2.0, Teil 2: Saisongerichte und Geheimrezepte nach den gemalten Icons (Konzept/Gerichte, Dez. 2026).
Wird von make_dishes.py geladen und ersetzt dort cake/soup/roast und SECRETS.
Ursprung Mitte unten, Y oben, vorne = +Z. Nutzt die Helfer aus foods_v2."""
import math, random
import numpy as np
from meshlib import *
from foods_v2 import (zigzag, carved_bowl, clay_pot, carved_board, iron_pan, iron_plate, fill, dandelion, leaf, thistle,
                      raspberry, chanterelle, turnip_chunk, onion_half, ice_crystal, steam, magecap, cloudberry,
                      vineberries, lingonberries)

MATS = {
    # Grundmaterialien, die sonst nur make_foods mitbringt
    'iron': ((0.16, 0.16, 0.17), (0, 0, 0)), 'stem': ((0.86, 0.82, 0.70), (0, 0, 0)), 'eye': ((0.05, 0.05, 0.05), (0, 0, 0)),
    'magecap': ((0.55, 0.30, 0.75), (0.25, 0.10, 0.35)),
    # Saison
    'sponge2': ((0.86, 0.60, 0.26), (0, 0, 0)), 'sponge_top': ((0.74, 0.46, 0.16), (0, 0, 0)), 'jam_blue': ((0.20, 0.18, 0.42), (0, 0, 0)),
    'ghost_broth': ((0.30, 0.18, 0.22), (0, 0, 0)), 'ghost_glow': ((1.0, 0.62, 0.18), (0.80, 0.40, 0.06)), 'slime2': ((0.40, 0.62, 0.18), (0.08, 0.14, 0.02)),
    'mush_slice': ((0.84, 0.70, 0.42), (0, 0, 0)), 'turnip_leaf': ((0.32, 0.50, 0.20), (0, 0, 0)), 'steam_pale': ((0.70, 0.70, 0.72), (0.05, 0.05, 0.06)),
    'yule_glaze': ((0.36, 0.14, 0.07), (0.03, 0.01, 0)), 'yule_honey': ((0.58, 0.28, 0.08), (0.06, 0.02, 0)), 'venison_in': ((0.64, 0.28, 0.26), (0, 0, 0)), 'fir': ((0.14, 0.30, 0.16), (0, 0, 0)),
    # Geheimrezepte
    'shroom_cap': ((0.56, 0.46, 0.36), (0, 0, 0)), 'shroom_gill': ((0.86, 0.80, 0.66), (0, 0, 0)), 'shroom_stem': ((0.88, 0.84, 0.74), (0, 0, 0)),
    'mince': ((0.42, 0.18, 0.12), (0, 0, 0)), 'moss': ((0.36, 0.42, 0.16), (0, 0, 0)), 'plate_dark': ((0.30, 0.18, 0.10), (0, 0, 0)),
    'blood_sausage': ((0.22, 0.06, 0.06), (0, 0, 0)), 'blood_in': ((0.30, 0.06, 0.08), (0, 0, 0)), 'fat_fleck': ((0.86, 0.80, 0.70), (0, 0, 0)),
    'cord': ((0.72, 0.58, 0.34), (0, 0, 0)),
    'roulade_out': ((0.44, 0.22, 0.14), (0, 0, 0)), 'roulade_in': ((0.68, 0.36, 0.34), (0, 0, 0)), 'frost_fleck': ((0.84, 0.90, 0.96), (0.04, 0.06, 0.08)),
    'claw': ((0.86, 0.82, 0.72), (0, 0, 0)), 'claw_tip': ((0.30, 0.26, 0.22), (0, 0, 0)),
    'egg_white': ((0.94, 0.92, 0.86), (0, 0, 0)), 'egg_yolk': ((1.0, 0.56, 0.08), (0.10, 0.04, 0)),
    'loaf_dark': ((0.36, 0.20, 0.10), (0, 0, 0)), 'loaf_flour': ((0.62, 0.48, 0.34), (0, 0, 0)), 'loaf_glow': ((0.62, 0.40, 1.0), (0.40, 0.22, 0.80)),
    'sulphur': ((0.96, 0.84, 0.18), (0.20, 0.16, 0.0)), 'fern': ((0.46, 0.58, 0.18), (0, 0, 0)), 'smoke_yellow': ((0.52, 0.50, 0.34), (0.02, 0.02, 0.0)),
    'pancake2': ((0.90, 0.66, 0.32), (0, 0, 0)), 'pancake_edge': ((0.66, 0.40, 0.16), (0, 0, 0)), 'sugar': ((0.95, 0.95, 0.96), (0, 0, 0)),
}


def round_board(m, r=.17, h=.03, seed=11):
    """Runde, geschnitzte Holzplatte mit Knotenband (wie beim Elchburger)."""
    m.add('Board', 'bowl_wood', jitter(cyl(r, h, 22), .03, seed), flat=True)
    zigzag(m, 'Carving', 'bowl_carve', r, h * .5, n=11, amp=h * .23, w=.0035)
    return h


def drips(m, mat, r, y, n, seed, size=(.006, .024, .013), part='Drips'):
    """Flache Tropfen, die an einem runden Rand herunterlaufen."""
    R = random.Random(seed)
    for i in range(n):
        a = 2 * math.pi * i / n + R.uniform(-.2, .2)
        m.add(part, mat, sphere(1, 8, 5), pos=(r * math.cos(a), y, r * math.sin(a)), rot=(0, -math.degrees(a), 0),
              scl=(size[0], size[1] * R.uniform(.7, 1.2), size[2]))


# ---------------------------------------------------------------- Saisongerichte

def MidsummerCake(new):
    m = new('VFP_MidsummerCake'); R = random.Random(201)
    y = round_board(m, .18)
    for i, jam in enumerate(('jam_red', 'jam_blue', None)):      # drei Biskuitboeden mit Himbeer- und Blaubeerschicht
        m.add('Cake', 'sponge2', jitter(cyl(.125, .034, 20), .025, 210 + i), pos=(0, y, 0), flat=True)
        y += .034
        if jam:
            m.add('Jam', jam, jitter(cyl(.128, .011, 20), .04, 220 + i), pos=(0, y, 0), flat=True); y += .011
    m.add('Glaze', 'honey_glaze', jitter(cyl(.129, .008, 20), .03, 230), pos=(0, y - .004, 0), flat=True)
    drips(m, 'honey_glaze', .128, y - .02, 9, 231, (.006, .026, .014))
    top = y + .004
    for i in range(26):                                          # Beerenhaufen in der Mitte
        a = R.random() * 2 * math.pi; rr = math.sqrt(R.random()) * .068
        h = top + .008 + (.068 - rr) * .5
        if i % 3 == 2: m.add('Berries', 'blueberry', sphere(.012, 8, 5), pos=(rr * math.cos(a), h, rr * math.sin(a)))
        else: raspberry(m, (rr * math.cos(a), h, rr * math.sin(a)), 1.05)
    for i in range(8):                                           # Kranz aus Loewenzahn am Rand
        a = 2 * math.pi * i / 8 + .2
        dandelion(m, (.1 * math.cos(a), top, .1 * math.sin(a)), 1.0, R.uniform(0, 180))
        leaf(m, (.104 * math.cos(a + .35), top + .002, .104 * math.sin(a + .35)), -math.degrees(a) + 90, .8)
    return m


def TurnipGhostSoup(new):
    m = new('VFP_TurnipGhostSoup'); R = random.Random(202)
    y = clay_pot(m, .16, .15, 241); fill(m, 'ghost_broth', y, .118, 242, 9, .03)
    # grosse, grinsende Ruebe in der Mitte, etwas eingesunken, Gesicht nach vorn (+Z)
    ty = y + .035
    m.add('Turnip', 'turnip_white', jitter(sphere(.068, 16, 10), .03, 243), pos=(0, ty, .005), scl=(1, .92, 1), flat=True)
    m.add('Turnip', 'turnip_skin', jitter(dome(.066, .05, 16, 4, .004), .03, 244), pos=(0, ty + .012, .005), flat=True)
    m.add('Turnip', 'turnip_skin', cone(.012, .03, 7), pos=(0, ty + .06, .005))
    for i in range(4):                                           # Ruebengruen
        a = 2 * math.pi * i / 4 + .5
        m.add('Greens', 'turnip_leaf', jitter(sphere(1, 8, 4), .1, 245 + i), pos=(.022 * math.cos(a), ty + .1, .005 + .022 * math.sin(a)),
              rot=(0, -math.degrees(a), 22), scl=(.01, .05, .026), flat=True)
    # Gesicht: zwei dreieckige Augen und ein Grinsen aus leuchtenden Stuecken, auf der Vorderseite
    fz = .005 + .066
    for s in (-1, 1):
        m.add('Face', 'ghost_glow', cone(.014, .02, 3), pos=(s * .024, ty + .016, fz - .006), rot=(90, 0, 180), scl=(1, 1, .5))
    m.add('Face', 'ghost_glow', cone(.008, .014, 3), pos=(0, ty + .0, fz - .002), rot=(90, 0, 180), scl=(1, 1, .5))
    for i in range(7):                                           # Grinsen als Bogen mit Zaehnen
        t = -1 + i / 3; x = t * .036; yy = ty - .022 + .012 * t * t
        z = math.sqrt(max(.066 ** 2 - x * x - (yy - ty) ** 2, 0)) + .005
        m.add('Face', 'ghost_glow', box((.009, .012 if i % 2 else .008, .006)), pos=(x, yy, z - .002), rot=(0, -math.degrees(math.atan2(x, z)), 0))
    for i in range(6):                                           # Pilzscheiben und Schleim in der Bruehe
        a = 2 * math.pi * i / 6 + .3; rr = .092
        m.add('Mushrooms', 'mush_slice', jitter(dome(.018, .008, 10, 2, .003), .1, 250 + i), pos=(rr * math.cos(a), y - .002, rr * math.sin(a)), rot=(0, R.uniform(0, 180), 0), flat=True)
    for i in range(4):
        a = 2 * math.pi * i / 4 + 1.0
        m.add('Slime', 'slime2', jitter(sphere(.014, 8, 5), .2, 256 + i), pos=(.075 * math.cos(a), y, .075 * math.sin(a)), scl=(1.4, .4, 1), flat=True)
    m.mat('steam_green', *MATS['steam_pale'])
    steam(m, (-.03, ty + .09, -.02), .13, 3); steam(m, (.035, ty + .07, -.035), .1, 7)
    return m


def YuleRoast(new):
    m = new('VFP_YuleRoast'); R = random.Random(203)
    y = carved_board(m, .44, .3, 261)
    # Braten laengs (X), glasiert, rechts angeschnitten
    m.add('Roast', 'yule_glaze', jitter(sphere(1, 18, 10), .05, 262), pos=(-.03, y + .052, -.02), scl=(.12, .06, .075), flat=True)
    for i in range(5):                                           # Glasur-Wuelste
        m.add('Glaze', 'yule_honey', jitter(torus(1, .05, 16, 3), .04, 263 + i), pos=(-.11 + i * .04, y + .052, -.02), rot=(0, 0, 90), scl=(.058, .061 - abs(i - 2) * .006, .074 - abs(i - 2) * .008))
    m.add('Glaze', 'yule_honey', jitter(sphere(1, 16, 8), .04, 269), pos=(-.03, y + .07, -.02), scl=(.11, .045, .06), flat=True)
    m.add('Cut', 'venison_in', jitter(cyl(1, .006, 16), .03, 268), pos=(.088, y + .052, -.02), rot=(0, 0, 90), scl=(.056, 1, .068))
    for i in range(3):                                           # angelehnte Scheiben
        m.add('Slices', 'venison_in', jitter(cyl(1, .012, 14), .05, 270 + i), pos=(.115 + i * .028, y + .036 - i * .006, .02 + i * .012), rot=(0, -15, 70 - i * 8), scl=(.05, 1, .06), flat=True)
        m.add('Slices', 'yule_glaze', jitter(torus(1, .1, 14, 3), .05, 274 + i), pos=(.115 + i * .028, y + .036 - i * .006, .02 + i * .012), rot=(0, -15, 70 - i * 8), scl=(.05, .12, .06))
    for i in range(3):                                           # Karotten links
        a = math.radians(-30 + i * 12)
        bx, bz = -.16 + i * .012, .045 + i * .025
        tip = (bx + .11 * math.cos(a), y + .02, bz + .11 * math.sin(a) * -.3)
        m.add('Carrots', 'carrot2', tube([(bx, y + .024, bz), tip], [.022, .003], seg=7), flat=True)
        m.add('Carrots', 'leaf2', tube([(bx, y + .018, bz), (bx - .03, y + .035, bz - .01)], .003, seg=3))
    for (x, z) in ((-.02, .085), (.01, .095), (.04, .09), (-.17, -.06), (.17, -.06), (.15, -.09)):
        raspberry(m, (x, y + .015, z))
    # Tannenzweig mit roten Beeren
    sx, sz = .07, .08
    m.add('Fir', 'bowl_carve', tube([(sx - .05, y + .008, sz + .02), (sx + .06, y + .01, sz - .02)], .003, seg=4))
    for i in range(14):
        t = i / 13; px = sx - .05 + .11 * t; pz = sz + .02 - .04 * t
        for s in (-1, 1):
            m.add('Fir', 'fir', cone(.0035, .028, 4), pos=(px, y + .01, pz), rot=(0, -20 + s * 60, 90))
    for (x, z) in ((sx + .02, sz + .01), (sx + .03, sz - .005), (sx + .008, sz + .004)):
        m.add('Berries', 'lingon2', sphere(.007, 6, 4), pos=(x, y + .02, z))
    return m


# ---------------------------------------------------------------- Geheimrezepte

def GraveShroom(new):
    m = new('VFP_Secret_GraveShroom'); R = random.Random(204)
    m.add('Plate', 'plate_dark', jitter(lathe([(0, 0), (.15, 0), (.18, .025), (.175, .03), (.14, .012), (0, .012)], 22), .02, 281), flat=True)
    zigzag(m, 'Carving', 'bowl_carve', .178, .018, n=11, amp=.005, w=.003)
    # Pilz liegt schraeg: Lamellen nach vorn oben, Hut mit Fuellung nach hinten oben
    P = ((0, .1, -.02), (-36, 0, 0))
    m.add('Stem', 'shroom_stem', jitter(cyl(.03, .1, 12, .036), .05, 282), pos=(0, -.12, 0), parent=P, flat=True)
    m.add('Gills', 'shroom_gill', cyl(.118, .008, 24), pos=(0, -.022, 0), parent=P)
    for i in range(28):
        a = 2 * math.pi * i / 28
        m.add('Gills', 'shroom_cap', box((.085, .004, .0025)), pos=(.072 * math.cos(a), -.025, .072 * math.sin(a)), rot=(0, -math.degrees(a), 0), parent=P)
    m.add('Cap', 'shroom_cap', jitter(lathe([(0, .066), (.06, .062), (.1, .042), (.124, .008), (.122, -.022), (.115, -.022), (.11, .0), (.08, .02), (0, .025)], 20), .03, 283), parent=P, flat=True)
    # Fuellung oben im Hut: Hackfleisch-Brocken und Blaubeeren
    for i in range(22):
        a = R.random() * 2 * math.pi; rr = math.sqrt(R.random()) * .085
        m.add('Filling', 'mince', jitter(box((.022, .016, .02)), .15, 290 + i), pos=(rr * math.cos(a) * .9, .066 + R.uniform(0, .01), rr * math.sin(a) * .9), rot=(R.uniform(-20, 20), R.uniform(0, 90), 0), parent=P, flat=True)
    for i in range(6):
        a = R.random() * 2 * math.pi; rr = math.sqrt(R.random()) * .075
        m.add('Filling', 'blueberry', sphere(.012, 8, 5), pos=(rr * math.cos(a), .08, rr * math.sin(a)), parent=P)
    for i in range(5):
        a = R.random() * 2 * math.pi; rr = R.random() * .07
        m.add('Filling', 'leaf2', sphere(.007, 5, 3), pos=(rr * math.cos(a), .084, rr * math.sin(a)), scl=(1.4, .3, .8), parent=P)
    # kleine Pfifferlinge, Loewenzahnblaetter, Moos vorn auf dem Teller
    for (x, z, k) in ((-.11, .07, .8), (-.08, .1, .9), (-.05, .12, .65), (.1, .08, .75)):
        chanterelle(m, (x, .012, z), k, R.uniform(0, 180), R.uniform(-10, 10))
    leaf(m, (-.02, .016, .11), 30, 1.2); leaf(m, (.09, .018, .03), 120, 1.1)
    for i in range(6):
        m.add('Moss', 'moss', jitter(sphere(.016, 7, 4), .3, 300 + i), pos=(.04 + R.uniform(-.04, .05), .014, .11 + R.uniform(-.02, .03)), scl=(1.2, .5, 1), flat=True)
    return m


def BogBloodSausage(new):
    m = new('VFP_Secret_BogBloodSausage'); R = random.Random(205)
    y = round_board(m, .18, .03, 311)
    # zusammengerollte Blutwurst (flache Spirale), hinten
    pts = [];  cx, cz = -.01, -.035
    for t in np.linspace(0, 1.6 * math.pi, 22):
        r = .1 - t * .011
        pts.append((cx + r * math.cos(t + 2.6), y + .028 + t * .004, cz + r * math.sin(t + 2.6) * .75))
    m.add('Sausage', 'blood_sausage', tube(pts, .026, seg=10, smooth=2), flat=True)
    m.add('Sausage', 'blood_sausage', sphere(.026, 10, 6), pos=pts[0])
    end = np.array(pts[-1]); m.add('Sausage', 'blood_sausage', sphere(.026, 10, 6), pos=tuple(end))
    m.add('Twine', 'cord', torus(.02, .0035, 10, 3), pos=tuple(pts[0]), rot=(0, 30, 90))
    m.add('Twine', 'cord', tube([pts[0], (pts[0][0] - .02, pts[0][1] + .01, pts[0][2] + .03)], .003, seg=3))
    # zwei Scheiben vorn, schraeg liegend, mit Fettpunkten
    for i, (x, z, tilt) in enumerate(((.05, .095, -14), (.11, .07, -22))):
        m.add('Slices', 'blood_sausage', cyl(.035, .016, 14), pos=(x, y + .008, z), rot=(tilt, 20, 0))
        m.add('Slices', 'blood_in', cyl(.031, .017, 14), pos=(x, y + .008, z), rot=(tilt, 20, 0))
        Rm = rotm(tilt, 20, 0); n = Rm @ np.array([0, 1, 0])
        for j in range(6):
            a = R.random() * 2 * math.pi; rr = R.random() * .018
            p = np.array([x, y + .008, z]) + Rm @ np.array([rr * math.cos(a) * 1.2, .017, rr * math.sin(a) * 1.2])
            m.add('Slices', 'fat_fleck', sphere(.0025, 4, 3), pos=tuple(p))
    for (x, z) in ((-.12, .07), (-.09, .1), (-.13, .03)):
        turnip_chunk(m, (x, y + .013, z), 1.0, R.uniform(0, 90))
    thistle(m, (-.05, y, .12), 1.1); thistle(m, (.14, y, -.02), 1.0)
    return m


def FrostWolfRoulade(new):
    m = new('VFP_Secret_FrostWolfRoulade'); R = random.Random(206)
    y = carved_board(m, .44, .3, 321)
    # Roulade laengs X, mit Schnur, rechts der Anschnitt
    m.add('Roulade', 'roulade_out', jitter(cyl(.058, .21, 18), .03, 322), pos=(-.13, y + .056, -.02), rot=(0, 0, -90), flat=True)
    for i in range(4):
        m.add('Twine', 'cord', torus(.059, .004, 18, 3), pos=(-.1 + i * .05, y + .056, -.02), rot=(0, 0, 90))
    def spiral(cx, cy, cz, rot, R0):
        Rm = rotm(*rot); pts = []
        for t in np.linspace(0, 3.2 * math.pi, 36):
            r = R0 * t / (3.2 * math.pi)
            pts.append(tuple(np.array([cx, cy, cz]) + Rm @ np.array([r * math.cos(t), 0, r * math.sin(t)])))
        m.add('Spiral', 'onion_in', tube(pts, .0035, seg=4))
    m.add('Cut', 'roulade_in', cyl(.055, .004, 18), pos=(.08, y + .056, -.02), rot=(0, 0, 90))
    spiral(.0845, y + .056, -.02, (0, 0, 90), .048)
    # eine Scheibe vorn, halb aufgestellt
    m.add('Slice', 'roulade_out', cyl(.052, .016, 18), pos=(-.04, y + .045, .09), rot=(62, 10, 0))
    m.add('Slice', 'roulade_in', cyl(.048, .017, 18), pos=(-.04, y + .045, .09), rot=(62, 10, 0))
    Rm = rotm(62, 10, 0); c = np.array([-.04, y + .045, .09]) + Rm @ np.array([0, .0175, 0])
    spiral(c[0], c[1], c[2], (62, 10, 0), .042)
    onion_half(m, (-.17, y, .05), 40, .85); onion_half(m, (-.18, y, -.09), -20, .8)
    # Wolfsklaue
    pts = [(.06 + .07 * math.cos(t), y + .012 + .03 * math.sin(t) * .3, .1 - .04 * math.sin(t)) for t in np.linspace(0, 1.4, 8)]
    m.add('Claw', 'claw', tube(pts, list(np.linspace(.011, .002, 8)), seg=6))
    m.add('Claw', 'claw_tip', sphere(.012, 7, 5), pos=pts[0], scl=(1, .8, 1))
    # Frost: Eiskristalle und weisse Flocken
    for (x, z) in ((.14, -.08), (.16, .03), (-.06, -.1), (.02, .11)):
        ice_crystal(m, (x, y, z), .8, (R.uniform(-25, 25), R.uniform(-25, 25)))
    for i in range(30):
        m.add('Frost', 'frost_fleck', sphere(.004, 4, 3), pos=(R.uniform(-.2, .2), y + R.uniform(.0, .002), R.uniform(-.12, .12)), scl=(1.4, .4, 1))
    for i in range(14):                                          # Raureif auf der Roulade
        a = R.uniform(.3, 2.8); x = R.uniform(-.12, .07)
        m.add('Frost', 'frost_fleck', sphere(.005, 4, 3), pos=(x, y + .056 + .058 * math.sin(a), -.02 + .058 * math.cos(a)), scl=(1.3, .5, 1))
    return m


def FulingFriedEgg(new):
    m = new('VFP_Secret_FulingFriedEgg'); R = random.Random(207)
    y = iron_pan(m, .15, (1, 0, -.6))
    for i, (x, z) in enumerate(((.02, .045), (.065, -.02), (-.02, -.03))):   # drei Spiegeleier
        m.add('EggWhite', 'egg_white', jitter(cyl(.045, .008, 16), .12, 330 + i), pos=(x, y, z), scl=(1, 1, .9), flat=True)
        m.add('Yolk', 'egg_yolk', dome(.019, .014, 12, 4, .002), pos=(x + .004, y + .008, z - .002))
    for i in range(3):                                           # Lox-Streifen links hinten
        m.add('Lox', 'lox_meat', jitter(box((.02, .005, .085)), .1, 340 + i), pos=(-.085 + i * .02, y + .012 + i * .005, .01 - i * .01), rot=(0, 25, 12), flat=True)
        m.add('Lox', 'lox_edge', box((.021, .002, .086)), pos=(-.085 + i * .02, y + .017 + i * .005, .01 - i * .01), rot=(0, 25, 12))
    m.add('Bread', 'flatbread2', jitter(cyl(.04, .016, 14), .08, 345), pos=(.02, y + .004, -.085), rot=(8, 0, 0), flat=True)
    for i in range(4):
        m.add('Bread', 'bread_spot', sphere(.006, 5, 3), pos=(.02 + R.uniform(-.025, .025), y + .022, -.085 + R.uniform(-.02, .02)), scl=(1.4, .3, 1))
    for (x, z) in ((.1, .05), (.08, .08), (.11, .02)):
        cloudberry(m, (x, y + .004, z), 1.1)
    return m


def DvergrMushroomLoaf(new):
    m = new('VFP_Secret_DvergrMushroomLoaf'); R = random.Random(208)
    y = round_board(m, .18, .03, 351)
    Rr, H = .135, .105
    m.add('Loaf', 'loaf_dark', jitter(dome(Rr, H, 20, 6, .01), .03, 352), pos=(0, y, 0), flat=True)
    def surf(x, z, lift=.002):
        q = min((x * x + z * z) / (Rr * Rr), .98)
        return (x, y + H * math.sqrt(1 - q) + lift, z)
    for i in range(18):                                          # Mehlflecken
        a = R.random() * 2 * math.pi; rr = math.sqrt(R.random()) * .11
        p = surf(rr * math.cos(a), rr * math.sin(a), .001)
        m.add('Flour', 'loaf_flour', sphere(.012, 6, 3), pos=p, scl=(1.3, .25, 1), rot=(0, R.uniform(0, 180), 0))
    for (a0, a1) in (((-.09, -.05), (.07, .06)), ((-.06, .07), (.07, -.06))):  # leuchtende Einschnitte (Kreuz)
        pts = [surf(a0[0] + (a1[0] - a0[0]) * t, a0[1] + (a1[1] - a0[1]) * t, .003) for t in np.linspace(0, 1, 9)]
        m.add('Glow', 'loaf_glow', tube(pts, .006, seg=4))
    for (x, z, k, t) in ((-.05, -.04, 1.0, -15), (.03, -.07, 1.2, 10), (.06, .02, .9, 20), (-.08, .03, .8, -25), (.0, .06, .7, 5)):
        p = surf(x, z, -.004); magecap(m, p, k, t, R.uniform(0, 180))
    for i in range(5):                                           # Harz-Tropfen
        a = 2 * math.pi * i / 5 + .4; p = surf(.1 * math.cos(a), .1 * math.sin(a), .0)
        m.add('Sap', 'resin2', sphere(1, 7, 5), pos=p, rot=(0, -math.degrees(a), 0), scl=(.008, .02, .014))
    return m


def SulphurSkewer(new):
    m = new('VFP_Secret_SulphurSkewer'); R = random.Random(209)
    y = iron_plate(m, .18)
    for s, dz in enumerate((-.03, .045)):
        a = np.array([-.17, y + .035, dz + .03]); b = np.array([.16, y + .035, dz - .03])
        d = (b - a) / np.linalg.norm(b - a)
        m.add('Skewer', 'iron', tube([tuple(a), tuple(b)], .004, seg=5))
        m.add('Skewer', 'iron', torus(.014, .004, 10, 4), pos=tuple(b + d * .014), rot=(90, -math.degrees(math.atan2(d[2], d[0])), 0))
        for i in range(7):
            p = a + d * (.06 + i * .036)
            if i % 2 == 0:
                m.add('Meat', 'asksvin_slice', jitter(box((.034, .032, .034)), .14, 360 + s * 10 + i), pos=tuple(p), rot=(R.uniform(-15, 15), R.uniform(0, 90), R.uniform(-10, 10)), flat=True)
                m.add('Meat', 'roast_char', jitter(box((.036, .012, .036)), .12, 380 + s * 10 + i), pos=tuple(p + np.array([0, .013, 0])), rot=(0, R.uniform(0, 90), 0), flat=True)
            else:
                m.add('Berries', 'vineberry2', sphere(.014, 8, 5), pos=tuple(p))
    for i in range(40):                                          # Schwefelkruemel
        m.add('Sulphur', 'sulphur', sphere(.0035, 4, 3), pos=(R.uniform(-.14, .13), y + R.uniform(.004, .06), R.uniform(-.08, .1)))
    for (x, z, k) in ((.08, .1, 1.0), (.12, .06, .8)):           # Farnspitzen (eingerollt)
        pts = [(x + .03 * k * (1 - t) * math.cos(t * 9), y + .012, z + .03 * k * (1 - t) * math.sin(t * 9)) for t in np.linspace(0, .9, 20)]
        m.add('Fern', 'fern', tube(pts, .005 * k, seg=5))
        m.add('Fern', 'fern', tube([pts[0], (pts[0][0] - .06 * k, y + .01, pts[0][2] + .02)], .004 * k, seg=4))
    m.mat('steam_green', *MATS['smoke_yellow'])
    steam(m, (-.02, y + .05, -.01), .12, 2); steam(m, (.04, y + .05, .04), .09, 9)
    return m


def YmirPancakeTower(new):
    m = new('VFP_Secret_YmirPancakeTower'); R = random.Random(210)
    y = round_board(m, .16, .03, 391)
    for i in range(6):                                           # dicke Haferpfannkuchen, leicht versetzt
        o = (R.uniform(-.006, .006), R.uniform(-.006, .006))
        m.add('Pancakes', 'pancake_edge', jitter(cyl(.098, .03, 18), .05, 400 + i), pos=(o[0], y, o[1]), flat=True)
        m.add('Pancakes', 'pancake2', jitter(cyl(.092, .004, 18), .05, 410 + i), pos=(o[0], y + .029, o[1]), flat=True)
        y += .032
    m.add('Jam', 'jam_red', jitter(cyl(.08, .008, 16), .12, 420), pos=(0, y - .002, 0), flat=True)
    drips(m, 'jam_red', .095, y - .028, 6, 421, (.0035, .034, .012))
    drips(m, 'jam_red', .097, y - .085, 3, 422, (.0035, .026, .011))
    lingonberries(m, (0, y + .004, 0), 14, 1.3, 423); lingonberries(m, (.0, y + .016, .0), 6, .8, 424)
    for i in range(40):                                          # Frostzucker
        a = R.random() * 2 * math.pi; rr = math.sqrt(R.random()) * .095
        m.add('Sugar', 'sugar', sphere(.003, 4, 3), pos=(rr * math.cos(a), y + .003, rr * math.sin(a)), scl=(1.3, .4, 1))
    return m


SEASONAL = [MidsummerCake, TurnipGhostSoup, YuleRoast]
SECRETS = [GraveShroom, BogBloodSausage, FrostWolfRoulade, FulingFriedEgg, DvergrMushroomLoaf, SulphurSkewer, YmirPancakeTower]
