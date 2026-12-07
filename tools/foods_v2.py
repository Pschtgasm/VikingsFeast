"""Gerichte 2.0: 3D-Modelle nach den gemalten Icons (Konzept/Gerichte, Dez. 2026).
Wird von make_foods.py geladen; jede Funktion hier ersetzt die gleichnamige alte Funktion.
Ursprung Mitte unten, Y oben, vorne = +Z."""
import math, random
import numpy as np
from meshlib import *

MATS = {
    'bowl_wood': ((0.52, 0.32, 0.17), (0, 0, 0)), 'bowl_carve': ((0.28, 0.16, 0.08), (0, 0, 0)),
    'clay_pot': ((0.34, 0.20, 0.13), (0, 0, 0)), 'clay_carve': ((0.55, 0.36, 0.22), (0, 0, 0)),
    'thistle': ((0.48, 0.30, 0.72), (0.04, 0.02, 0.08)), 'thistle_base': ((0.36, 0.42, 0.20), (0, 0, 0)),
    'fish_skin': ((0.70, 0.52, 0.30), (0, 0, 0)), 'fish_flesh': ((0.90, 0.74, 0.52), (0, 0, 0)), 'fish_grill': ((0.20, 0.12, 0.07), (0, 0, 0)),
    'fish_gold': ((0.70, 0.46, 0.20), (0, 0, 0)), 'honey_glaze': ((0.86, 0.56, 0.14), (0.12, 0.06, 0)),
    'boar_roast': ((0.52, 0.26, 0.11), (0, 0, 0)), 'boar_dark': ((0.30, 0.14, 0.07), (0, 0, 0)),
    'chanterelle': ((0.92, 0.66, 0.20), (0, 0, 0)), 'raspberry': ((0.70, 0.10, 0.18), (0, 0, 0)), 'mash': ((0.50, 0.06, 0.12), (0, 0, 0)),
    'soup_gold2': ((0.88, 0.68, 0.30), (0, 0, 0)), 'herb_fleck': ((0.30, 0.42, 0.14), (0, 0, 0)), 'carrot2': ((0.88, 0.45, 0.12), (0, 0, 0)),
    'blood_soup': ((0.26, 0.03, 0.05), (0, 0, 0)), 'stew_dark': ((0.26, 0.15, 0.08), (0, 0, 0)), 'swamp_soup': ((0.40, 0.38, 0.13), (0, 0, 0)),
    'broth_pink': ((0.64, 0.16, 0.40), (0.08, 0.01, 0.04)), 'frost_rim': ((0.72, 0.80, 0.86), (0.04, 0.06, 0.08)), 'ice_crystal': ((0.62, 0.80, 0.92), (0.10, 0.18, 0.24)),
    'turnip_skin': ((0.46, 0.22, 0.38), (0, 0, 0)), 'turnip_white': ((0.88, 0.84, 0.74), (0, 0, 0)), 'steam_green': ((0.48, 0.58, 0.44), (0.03, 0.06, 0.03)),
    'fish_blue2': ((0.44, 0.52, 0.60), (0, 0, 0)), 'onion_roast2': ((0.72, 0.42, 0.16), (0, 0, 0)), 'onion_in': ((0.92, 0.80, 0.56), (0, 0, 0)),
    'porridge_gold': ((0.86, 0.70, 0.40), (0, 0, 0)), 'grain2': ((0.92, 0.80, 0.52), (0, 0, 0)), 'cloudberry2': ((0.96, 0.56, 0.14), (0.06, 0.02, 0)),
    'flatbread2': ((0.82, 0.58, 0.28), (0, 0, 0)), 'bread_spot': ((0.42, 0.24, 0.10), (0, 0, 0)), 'puffer2': ((0.74, 0.46, 0.20), (0, 0, 0)), 'puffer_spike': ((0.88, 0.76, 0.56), (0, 0, 0)),
    'lox_meat': ((0.56, 0.20, 0.16), (0, 0, 0)), 'lox_edge': ((0.30, 0.10, 0.07), (0, 0, 0)),
    'cream_purple': ((0.62, 0.42, 0.78), (0.10, 0.05, 0.15)), 'cream_violet': ((0.66, 0.54, 0.72), (0.04, 0.02, 0.06)), 'puffball': ((0.88, 0.84, 0.74), (0, 0, 0)),
    'jelly': ((0.96, 0.64, 0.12), (0.12, 0.07, 0)), 'angler2': ((0.20, 0.16, 0.14), (0, 0, 0)), 'ragout_gold': ((0.82, 0.54, 0.14), (0.04, 0.02, 0)),
    'hare_meat': ((0.56, 0.32, 0.20), (0, 0, 0)), 'tick2': ((0.64, 0.22, 0.16), (0, 0, 0)), 'tick_dark': ((0.18, 0.04, 0.04), (0, 0, 0)),
    'spice_dark': ((0.26, 0.15, 0.08), (0, 0, 0)), 'resin2': ((0.90, 0.52, 0.10), (0.20, 0.10, 0.0)), 'clay_dark': ((0.22, 0.14, 0.10), (0, 0, 0)),
    'roast_char': ((0.26, 0.11, 0.06), (0, 0, 0)), 'vineberry2': ((0.40, 0.16, 0.40), (0, 0, 0)), 'ember_crack': ((1.0, 0.45, 0.10), (0.70, 0.25, 0.04)), 'smokepuff': ((0.64, 0.62, 0.58), (0, 0, 0)),
    'ember_soup': ((0.80, 0.34, 0.10), (0.28, 0.08, 0.02)), 'asksvin_slice': ((0.52, 0.12, 0.10), (0, 0, 0)), 'proustite': ((0.90, 0.20, 0.15), (0.40, 0.06, 0.04)),
    'feather2': ((0.40, 0.58, 0.92), (0.06, 0.10, 0.18)), 'frost_broth': ((0.36, 0.70, 0.80), (0.10, 0.22, 0.28)), 'kale2': ((0.20, 0.40, 0.22), (0, 0, 0)),
    'lingon2': ((0.82, 0.10, 0.14), (0, 0, 0)), 'bun2': ((0.80, 0.52, 0.22), (0, 0, 0)), 'patty2': ((0.30, 0.15, 0.08), (0, 0, 0)), 'jam_red': ((0.60, 0.07, 0.12), (0, 0, 0)),
    'oat_cream': ((0.84, 0.80, 0.70), (0, 0, 0)), 'aurora_green': ((0.50, 0.85, 0.62), (0.10, 0.20, 0.12)), 'aurora_violet': ((0.72, 0.56, 0.90), (0.12, 0.08, 0.18)),
    'oat_flake': ((0.90, 0.84, 0.66), (0, 0, 0)),
    'blueberry': ((0.20, 0.24, 0.50), (0, 0, 0)), 'dandelion2': ((0.98, 0.78, 0.12), (0.10, 0.07, 0)), 'leaf2': ((0.30, 0.46, 0.16), (0, 0, 0)),
}

def zigzag(m, part, mat, r, y, n=10, amp=.014, w=.0045, scl=(1, 1, 1)):
    """Geschnitztes Zickzack-Band rund um einen Koerper mit Radius r auf Hoehe y."""
    pts = []
    for i in range(n * 2 + 1):
        a = 2 * math.pi * i / (n * 2)
        pts.append((r * math.cos(a) * scl[0], y + (amp if i % 2 else -amp), r * math.sin(a) * scl[2]))
    m.add(part, mat, tube(pts, w, seg=4))

def carved_bowl(m, r=.17, h=.10, seed=1):
    """Dicke, handgeschnitzte Holzschale mit Zickzack-Band. Liefert die Hoehe der Fuellung."""
    prof = [(0, 0), (r * .58, 0), (r * .86, h * .22), (r * .99, h * .62), (r * 1.04, h * .95), (r * 1.0, h * 1.04),
            (r * .88, h * 1.04), (r * .84, h * .80), (r * .62, h * .30), (0, h * .26)]
    m.add('Bowl', 'bowl_wood', jitter(lathe(prof, 18), .018, seed), flat=True)
    zigzag(m, 'Carving', 'bowl_carve', r * 1.0, h * .58, n=9, amp=h * .14)
    m.add('Carving', 'bowl_carve', torus(r * 1.0, .004, 18, 3), pos=(0, h * .36, 0))
    return h * .90

def clay_pot(m, r=.15, h=.17, seed=2):
    """Bauchiger Tontopf mit zwei Henkeln und Zickzack-Muster."""
    prof = [(0, 0), (r * .62, 0), (r * .92, h * .22), (r * 1.0, h * .48), (r * .90, h * .78), (r * .82, h * .88),
            (r * .90, h * .96), (r * .88, h * 1.0), (r * .76, h * 1.0), (r * .74, h * .90), (0, h * .86)]
    m.add('Pot', 'clay_pot', jitter(lathe(prof, 18), .015, seed), flat=True)
    zigzag(m, 'Carving', 'clay_carve', r * 1.0, h * .46, n=7, amp=h * .09, w=.005)
    for s in (-1, 1):
        m.add('Pot', 'clay_pot', torus(.035, .013, 12, 5), pos=(s * r * .98, h * .74, 0), rot=(90, 0, 0), scl=(1, 1.15, 1))
    return h * .93

def carved_board(m, w=.42, d=.27, seed=4):
    """Ovales Schneidbrett mit geschnitztem Knotenband am Rand."""
    m.add('Board', 'bowl_wood', jitter(cyl(1, .032, 22), .03, seed), scl=(w / 2, 1, d / 2), flat=True)
    zigzag(m, 'Carving', 'bowl_carve', 1, .016, n=12, amp=.007, w=.0035, scl=(w / 2 + .002, 1, d / 2 + .002))
    m.add('Carving', 'bowl_carve', torus(1, .003, 24, 3), pos=(0, .033, 0), scl=(w / 2 * .82, 1, d / 2 * .78))
    return .033

def iron_pan(m, r=.15, handle=(1, 0, -.35)):
    m.add('Pan', 'iron', lathe([(0, 0), (r * .9, 0), (r, .042), (r * .95, .044), (r * .86, .01), (0, .01)], 22))
    d = np.array(handle, float); d /= np.linalg.norm(d)
    a = d * r * .98 + np.array([0, .035, 0]); b = a + d * .16 + np.array([0, .03, 0])
    m.add('Pan', 'iron', tube([tuple(a), tuple(a + d * .04 + np.array([0, .008, 0]))], .009, seg=6))
    m.add('Handle', 'bowl_wood', tube([tuple(a + d * .04 + np.array([0, .008, 0])), tuple(b)], [.014, .016], seg=7))
    m.add('Handle', 'iron', torus(.009, .0035, 8, 3), pos=tuple(b - d * .015), rot=(90, 0, 0))
    return .012

def fill(m, mat, y, r, seed=3, lumps=10, lump=.03):
    """Fuellung: flache Scheibe plus ein paar flache Wuelste, damit sie nicht wie Glas wirkt."""
    m.add('Fill', mat, cyl(r, .008, 20), pos=(0, y - .008, 0))
    R = random.Random(seed)
    for i in range(lumps):
        a = R.random() * 2 * math.pi; rr = math.sqrt(R.random()) * r * .8
        m.add('Fill', mat, sphere(lump, 7, 4), pos=(rr * math.cos(a), y - .003, rr * math.sin(a)), scl=(1.4, .22, 1), rot=(0, R.uniform(0, 180), 0))

def dandelion(m, pos, k=1.0, yaw=0):
    x, y, z = pos
    m.add('Flowers', 'dandelion2', jitter(sphere(.022 * k, 10, 4), .18, int(x * 300 + z * 700)), pos=(x, y + .006 * k, z), scl=(1, .38, 1), rot=(0, yaw, 0), flat=True)
    m.add('Flowers', 'honey_glaze', sphere(.008 * k, 6, 3), pos=(x, y + .012 * k, z), scl=(1, .5, 1))

def leaf(m, pos, yaw, k=1.0, tilt=0, mat='leaf2'):
    m.add('Leaves', mat, jitter(sphere(.03 * k, 8, 4), .12, int(pos[0] * 500 + pos[2] * 300)), pos=pos, rot=(tilt, yaw, 0), scl=(1.9, .22, .62), flat=True)

def thistle(m, pos, k=1.0):
    x, y, z = pos
    m.add('ThistleBase', 'thistle_base', sphere(.014 * k, 8, 5), pos=(x, y + .008 * k, z))
    for i in range(7):   # gruene Stacheln nach aussen
        a = 2 * math.pi * i / 7
        m.add('ThistleBase', 'thistle_base', cone(.005 * k, .03 * k, 4), pos=(x + .012 * k * math.cos(a), y + .006 * k, z + .012 * k * math.sin(a)), rot=(0, -math.degrees(a), -70))
    for i in range(10):  # lila Bluetenkopf
        a = 2 * math.pi * i / 10; t = 20 + (i % 3) * 12
        m.add('Thistle', 'thistle', cone(.0065 * k, .03 * k, 4), pos=(x, y + .02 * k, z), rot=(t * math.sin(a), 0, t * math.cos(a)))
    m.add('Thistle', 'thistle', cone(.007 * k, .034 * k, 4), pos=(x, y + .02 * k, z))

def raspberry(m, pos, k=1.0):
    m.add('Raspberries', 'raspberry', jitter(sphere(.016 * k, 8, 6), .2, int(pos[0] * 900 + pos[2] * 500)), pos=pos, scl=(1, 1.1, 1), flat=True)

def chanterelle(m, pos, k=1.0, yaw=0, tilt=0):
    """Pfifferling: Trichterhut auf kurzem Stiel."""
    x, y, z = pos
    m.add('Mushrooms', 'chanterelle', lathe([(0, 0), (.007 * k, 0), (.009 * k, .02 * k), (.026 * k, .034 * k), (.028 * k, .038 * k), (.012 * k, .033 * k), (0, .03 * k)], 10),
          pos=(x, y, z), rot=(tilt, yaw, 0))

def spoon(m, a, b, mat='bowl_wood'):
    a, b = np.array(a, float), np.array(b, float)
    m.add('Spoon', mat, tube([tuple(a), tuple(b)], [.006, .009], seg=6))
    d = (a - b) / np.linalg.norm(a - b)
    m.add('Spoon', mat, sphere(.022, 8, 5), pos=tuple(a + d * .016), scl=(1, .45, 1.3))

def fish_body(m, pos, yaw, L=.26, skin='fish_skin', belly='fish_flesh', grill=True, k=1.0):
    """Ganzer Fisch auf der Seite (Achse entlang yaw), mit Schwanzflosse, Auge und Grillstreifen."""
    x, y, z = pos; Rm = rotm(0, yaw, 0)
    def P(px, py, pz): return tuple(np.array([x, y, z]) + Rm @ np.array([px, py, pz]))
    m.add('Fish', skin, sphere(1, 16, 9), pos=P(0, 0, 0), rot=(0, yaw, 0), scl=(L * .5, L * .16, L * .13))
    m.add('Fish', belly, sphere(1, 12, 6), pos=P(.01, -L * .05, 0), rot=(0, yaw, 0), scl=(L * .42, L * .09, L * .115))
    m.add('Fish', skin, cyl(L * .03, L * .1, 6), pos=P(-L * .5, 0, 0), rot=(0, yaw, 90))
    m.add('Fish', skin, sphere(1, 10, 6), pos=P(-L * .62, 0, 0), rot=(0, yaw, 0), scl=(L * .09, L * .15, L * .018))   # Schwanzflosse
    m.add('Fish', skin, cone(L * .05, L * .12, 4), pos=P(0, L * .15, 0), rot=(0, yaw, 0), scl=(2.2, 1, .2))     # Rueckenflosse
    m.add('Eye', 'eye', sphere(L * .022, 6, 4), pos=P(L * .36, L * .04, L * .1))
    m.add('Fish', 'fish_grill', box((L * .008, L * .18, L * .02)), pos=P(L * .3, 0, L * .075), rot=(0, yaw, 0))          # Kiemenlinie
    if grill:
        for i in range(5):
            m.add('Grill', 'fish_grill', box((L * .02, L * .26, L * .012)), pos=P(-L * .22 + i * L * .11, L * .02, L * .1), rot=(0, yaw, 18))

# ---------------------------------------------------------------- Paket 1: Wiesen und Schwarzwald
def BoarHerbRoast(new):
    m = new('BoarHerbRoast'); R = random.Random(101)
    y = carved_bowl(m, .18, .13, 11); fill(m, 'boar_dark', y, .15, 12, 6)
    for i in range(6):   # Bratenscheiben unter dem Kopf
        a = 2 * math.pi * i / 6 + .3
        m.add('Slices', 'boar_roast', jitter(box((.07, .016, .045)), .1, i), pos=(.09 * math.cos(a), y + .004, .09 * math.sin(a)), rot=(R.uniform(-15, 15), -math.degrees(a), R.uniform(-10, 10)), flat=True)
    hy = y + .05
    m.add('Head', 'boar_roast', jitter(sphere(.085, 14, 9), .05, 3), pos=(-.02, hy, -.01), scl=(1.15, .82, .95), flat=True)
    m.add('Head', 'boar_roast', lathe([(0, 0), (.045, 0), (.042, .05), (.036, .085), (0, .085)], 12), pos=(.06, hy - .012, -.01), rot=(0, 0, -95))
    m.add('Head', 'boar_dark', cyl(.034, .006, 12), pos=(.147, hy - .02, -.01), rot=(0, 0, -95))
    for z in (-.012, .012): m.add('Head', 'eye', sphere(.006, 6, 4), pos=(.152, hy - .02, -.01 + z))
    for s in (-1, 1):
        z = -.01 + s * .045
        m.add('Head', 'boar_roast', cone(.024, .045, 5), pos=(-.05, hy + .055, -.01 + s * .055), rot=(s * 55, 0, 35), scl=(1, 1, .45))
        m.add('Head', 'eye', box((.022, .004, .004)), pos=(.035, hy + .035, z * .9), rot=(0, 0, -12))        # geschlossene Augen
        m.add('Tusks', 'tusk', cone(.008, .045, 6), pos=(.11, hy - .03, -.01 + s * .03), rot=(s * 15, 0, -40))
    for i in range(7):   # Honigglasur
        m.add('Glaze', 'honey_glaze', sphere(.012, 6, 4), pos=(R.uniform(-.06, .08), hy + .055 + R.uniform(-.02, .01), -.01 + R.uniform(-.05, .05)), scl=(1.6, .35, 1))
    for (a, k) in ((2.4, 1.1), (3.4, .9), (4.3, 1.0), (.7, .9), (5.5, 1.0)):
        dandelion(m, (.12 * math.cos(a), y + .008, .12 * math.sin(a)), k)
        leaf(m, (.115 * math.cos(a + .3), y + .004, .115 * math.sin(a + .3)), -math.degrees(a) + 90, 1.0, 8)
    return m

def BerryMash(new):
    m = new('BerryMash'); R = random.Random(102)
    y = carved_bowl(m, .17, .13, 21); fill(m, 'mash', y, .145, 22, 14, .028)
    for i in range(22):
        a = R.random() * 2 * math.pi; rr = math.sqrt(R.random()) * .12
        raspberry(m, (rr * math.cos(a), y + .008, rr * math.sin(a)), R.uniform(.9, 1.15))
    pts = [(-.08 + .16 * t, y + .02 + .004 * math.sin(t * 9), .03 * math.sin(t * 7)) for t in np.linspace(0, 1, 9)]
    m.add('Honey', 'honey_glaze', tube(pts, .005, seg=4, smooth=2))
    for (x, z) in ((-.02, -.04), (.04, .02)): dandelion(m, (x, y + .022, z), 1.1)
    spoon(m, (.07, y + .01, -.03), (.17, y + .11, -.07))
    return m

def YellowMushroomSoup(new):
    m = new('YellowMushroomSoup'); R = random.Random(103)
    y = carved_bowl(m, .17, .13, 31); fill(m, 'soup_gold2', y, .145, 32, 12, .03)
    for i in range(7):
        a = 2 * math.pi * i / 7 + R.uniform(-.3, .3); rr = R.uniform(.03, .11)
        chanterelle(m, (rr * math.cos(a), y - .012, rr * math.sin(a)), R.uniform(.7, .9), R.uniform(0, 360), R.uniform(-25, 25))
    for i in range(8):
        a = R.random() * 2 * math.pi; rr = math.sqrt(R.random()) * .12
        m.add('Carrots', 'carrot2', box((.016, .012, .016)), pos=(rr * math.cos(a), y + .002, rr * math.sin(a)), rot=(R.uniform(0, 30), R.uniform(0, 90), 0))
    for (x, z) in ((-.07, .05), (.05, .08), (.08, -.05), (-.04, -.08)):
        m.add('Berries', 'blueberry', sphere(.013, 8, 5), pos=(x, y + .006, z))
    for i in range(14):
        a = R.random() * 2 * math.pi; rr = math.sqrt(R.random()) * .13
        m.add('Herbs', 'herb_fleck', box((.008, .002, .005)), pos=(rr * math.cos(a), y + .001, rr * math.sin(a)), rot=(0, R.uniform(0, 180), 0))
    return m

def HerbFish(new):
    m = new('HerbFish'); R = random.Random(104)
    y = carved_board(m, .44, .26, 41)
    fish_body(m, (0, y + .035, 0), -8, L=.32, skin='fish_gold', belly='fish_flesh')
    for i in range(6):
        m.add('Glaze', 'honey_glaze', sphere(.01, 6, 4), pos=(R.uniform(-.1, .1), y + .07, R.uniform(-.01, .03)), scl=(1.6, .3, 1))
    for (x, z, yaw) in ((-.12, -.08, 30), (.02, -.09, -10), (.14, .07, 60), (-.05, .09, 150)):
        leaf(m, (x, y + .005, z), yaw, 1.3, 6)
    for (x, z) in ((.1, -.07), (.15, .02), (-.13, .07)):
        dandelion(m, (x, y + .012, z), 1.1)
    return m

def ForestFishPan(new):
    m = new('ForestFishPan'); R = random.Random(105)
    y = iron_pan(m, .16)
    for (x, z, yaw) in ((-.05, -.03, 20), (.05, .02, -30), (-.02, .07, 80)):   # gebratene Filets, Haut oben
        m.add('Fillets', 'fish_flesh', jitter(sphere(1, 10, 6), .08, int(x * 100)), pos=(x, y + .014, z), rot=(0, yaw, 0), scl=(.058, .018, .03), flat=True)
        m.add('Fillets', 'fish_skin', jitter(sphere(1, 10, 5), .06, int(x * 100) + 1), pos=(x, y + .022, z), rot=(0, yaw, 0), scl=(.054, .012, .027), flat=True)
        for i in range(3):
            m.add('Grill', 'fish_grill', box((.006, .007, .044)), pos=(x + (i - 1) * .025 * math.cos(math.radians(yaw)), y + .028, z - (i - 1) * .025 * math.sin(math.radians(yaw))), rot=(0, yaw, 0))
    for i in range(7):
        a = R.random() * 2 * math.pi; rr = R.uniform(.05, .125)
        chanterelle(m, (rr * math.cos(a), y, rr * math.sin(a)), R.uniform(.75, .95), R.uniform(0, 360), R.uniform(-30, 30))
    for (x, z) in ((-.09, .06), (.08, -.07), (.1, .07)):
        thistle(m, (x, y + .01, z), 1.2)
    return m


def turnip_chunk(m, pos, k=1.0, yaw=0):
    x, y, z = pos
    m.add('Turnips', 'turnip_white', jitter(box((.03 * k, .024 * k, .03 * k)), .08, int(x * 400 + z * 900)), pos=(x, y, z), rot=(0, yaw, 0), flat=True)
    m.add('Turnips', 'turnip_skin', jitter(box((.031 * k, .012 * k, .031 * k)), .08, int(x * 400 + z * 900) + 1), pos=(x, y + .016 * k, z), rot=(0, yaw, 8), flat=True)

def onion_half(m, pos, yaw=0, k=1.0):
    x, y, z = pos; Rm = rotm(0, yaw, 0)
    def P(px, py, pz): return tuple(np.array([x, y, z]) + Rm @ np.array([px, py, pz]))
    m.add('Onions', 'onion_roast2', sphere(.04 * k, 12, 8), pos=P(0, .038 * k, -.006 * k), rot=(0, yaw, 0), scl=(1, 1.05, .82))
    m.add('Onions', 'onion_roast2', cone(.009 * k, .02 * k, 6), pos=P(0, .076 * k, -.01 * k))
    m.add('OnionCut', 'onion_in', cyl(.037 * k, .004, 14), pos=P(0, .038 * k, .026 * k), rot=(90, yaw, 0))
    for rr in (.011, .02, .029):
        m.add('OnionCut', 'onion_roast2', torus(rr * k, .0022, 14, 3), pos=P(0, .038 * k, .029 * k), rot=(90, yaw, 0))

def ice_crystal(m, pos, k=1.0, tilt=(0, 0)):
    x, y, z = pos
    m.add('Ice', 'ice_crystal', cone(.012 * k, .04 * k, 5), pos=(x, y, z), rot=(tilt[0], 0, tilt[1]))
    m.add('Ice', 'ice_crystal', cone(.012 * k, .016 * k, 5), pos=(x, y + .001, z), rot=(180 + tilt[0], 0, tilt[1]))

def steam(m, base, h=.12, seed=0):
    R = random.Random(seed); x, y, z = base
    pts = [(x + .015 * math.sin(t * 7 + seed), y + h * t, z + .012 * math.cos(t * 5 + seed)) for t in np.linspace(0, 1, 8)]
    m.add('Steam', 'steam_green', tube(pts, [.004, .005, .0055, .0055, .005, .004, .0025, .001], seg=5, smooth=2))

# ---------------------------------------------------------------- Paket 2: Sumpf und Berge
def DraugrStew(new):
    m = new('DraugrStew'); R = random.Random(106)
    y = clay_pot(m, .15, .17, 61); r = .108
    fill(m, 'stew_dark', y, r, 62, 8, .025)
    for i in range(6):
        a = 2 * math.pi * i / 6 + R.uniform(-.3, .3); rr = R.uniform(.02, .07)
        m.add('Sausage', 'boar_roast', cyl(.014, .04, 8), pos=(rr * math.cos(a), y + .004, rr * math.sin(a)), rot=(90, R.uniform(0, 180), 0))
        m.add('Sausage', 'sausage_cut', cyl(.013, .002, 8), pos=(rr * math.cos(a), y + .02, rr * math.sin(a)), rot=(0, 0, 0))
    for (x, z) in ((.05, .05), (-.06, .02), (.02, -.06)): turnip_chunk(m, (x, y, z), 1.0, R.uniform(0, 90))
    for (x, z) in ((-.04, -.05), (.06, -.02), (-.02, .07)): thistle(m, (x, y + .004, z), 1.1)
    steam(m, (.02, y + .02, -.02), .12, 1)
    return m

def BloodThistleStew(new):
    m = new('BloodThistleStew'); R = random.Random(107)
    y = carved_bowl(m, .17, .13, 71); fill(m, 'blood_soup', y, .145, 72, 12, .03)
    for i in range(9):
        a = R.random() * 2 * math.pi; rr = math.sqrt(R.random()) * .11
        m.add('Chunks', 'boar_dark', jitter(box((.03, .022, .028)), .12, i), pos=(rr * math.cos(a), y + .002, rr * math.sin(a)), rot=(R.uniform(0, 30), R.uniform(0, 90), 0), flat=True)
    for i in range(5):
        a0 = R.random() * 2 * math.pi; rr = R.uniform(.03, .1)
        pts = [(rr * math.cos(a0 + t * 1.6), y + .003 + .003 * math.sin(t * 9), rr * math.sin(a0 + t * 1.6) + .02 * math.sin(t * 6)) for t in np.linspace(0, 1, 7)]
        m.add('Seaweed', 'seaweed', tube(pts, .0045, seg=4, smooth=2))
    for (x, z) in ((.05, -.06), (-.07, .03)): thistle(m, (x, y + .004, z), 1.1)
    return m

def SwampFishStew(new):
    m = new('SwampFishStew'); R = random.Random(108)
    y = clay_pot(m, .15, .17, 81); r = .108
    fill(m, 'swamp_soup', y, r, 82, 8, .025)
    for (x, z, yaw) in ((-.03, .03, 30), (.04, -.01, -20), (.0, -.05, 70)):
        m.add('Fillets', 'fish_flesh', jitter(sphere(1, 10, 6), .08, int(x * 100) + 5), pos=(x, y + .006, z), rot=(0, yaw, 0), scl=(.045, .016, .024), flat=True)
        m.add('Fillets', 'fish_blue2', jitter(sphere(1, 10, 5), .06, int(x * 100) + 6), pos=(x, y + .013, z), rot=(0, yaw, 0), scl=(.042, .01, .022), flat=True)
    for (x, z) in ((.06, .05), (-.07, -.02), (.03, -.08)): turnip_chunk(m, (x, y, z), .9, R.uniform(0, 90))
    for (x, z) in ((-.05, -.06), (.07, -.05), (-.01, .07)): thistle(m, (x, y + .004, z), 1.0)
    m.add('Tail', 'fish_blue2', cone(.03, .05, 4), pos=(.06, y + .04, -.05), rot=(0, 30, 180), scl=(1, 1, .18))
    m.add('Tail', 'fish_blue2', cyl(.008, .03, 6), pos=(.06, y + .005, -.05))
    return m

def WolfThistleStew(new):
    m = new('WolfThistleStew'); R = random.Random(109)
    y = carved_bowl(m, .17, .13, 91); fill(m, 'broth_pink', y, .145, 92, 8, .03)
    m.add('Frost', 'frost_rim', jitter(torus(.168, .0075, 22, 4), .05, 9), pos=(0, .134, 0), flat=True)
    for (x, z, rr) in ((-.04, .02, .03), (.05, .05, .026), (.03, -.05, .03), (-.07, -.05, .022), (.08, -.01, .02)):
        m.add('Onions', 'onion_red', torus(rr, .005, 14, 4), pos=(x, y + .002, z))
        m.add('Onions', 'onion_red', torus(rr * .6, .004, 12, 4), pos=(x, y + .003, z))
    for (x, z) in ((.0, .07), (-.08, .0), (.07, -.07), (.02, -.01)):
        ice_crystal(m, (x, y, z), 1.0, (R.uniform(-30, 30), R.uniform(-30, 30)))
    return m

def FrostFishRoast(new):
    m = new('FrostFishRoast'); R = random.Random(110)
    y = carved_board(m, .44, .27, 101)
    fish_body(m, (-.01, y + .035, -.02), 12, L=.32, skin='fish_blue2', belly='fish_flesh')
    onion_half(m, (.06, y, .07), -10, .9); onion_half(m, (.13, y, .04), 20, .8)
    for (x, z) in ((-.12, .08), (-.06, .1), (.16, -.07)): ice_crystal(m, (x, y, z), .9, (R.uniform(-30, 30), R.uniform(-30, 30)))
    for i in range(18):
        m.add('Frost', 'frost_rim', sphere(.004, 4, 3), pos=(R.uniform(-.18, .18), y + .002, R.uniform(-.1, .11)))
    return m


def magecap(m, pos, k=1.0, tilt=0, yaw=0):
    x, y, z = pos
    m.add('MageStems', 'stem', cyl(.006 * k, .03 * k, 6), pos=(x, y, z), rot=(tilt, yaw, 0))
    m.add('MageCaps', 'magecap', dome(.02 * k, .016 * k, 10, 3, .004), pos=(x + math.sin(math.radians(tilt)) * .0, y + .03 * k, z), rot=(tilt, yaw, 0))

def cloudberry(m, pos, k=1.0):
    x, y, z = pos
    for i in range(6):
        a = 2 * math.pi * i / 6
        m.add('Cloudberries', 'cloudberry2', sphere(.007 * k, 6, 4), pos=(x + .007 * k * math.cos(a), y + .006 * k, z + .007 * k * math.sin(a)))
    m.add('Cloudberries', 'cloudberry2', sphere(.008 * k, 6, 4), pos=(x, y + .013 * k, z))

def grains(m, y, r, n, seed, mat='grain2'):
    R = random.Random(seed)
    for i in range(n):
        a = R.random() * 2 * math.pi; rr = math.sqrt(R.random()) * r
        m.add('Grain', mat, sphere(.0065, 5, 3), pos=(rr * math.cos(a), y + .002, rr * math.sin(a)), scl=(1.5, .8, 1), rot=(0, R.uniform(0, 180), 0))

def jelly(m, pos, k=1.0):
    m.add('Jelly', 'jelly', jitter(sphere(.025 * k, 10, 6), .15, int(pos[0] * 700)), pos=pos, scl=(1.3, .45, 1), flat=True)

# ---------------------------------------------------------------- Paket 3: Ebene und Nebelland
def GoldenBarleyPorridge(new):
    m = new('GoldenBarleyPorridge')
    y = carved_bowl(m, .17, .13, 111); fill(m, 'porridge_gold', y, .145, 112, 14, .03)
    grains(m, y, .135, 70, 113)
    for (x, z) in ((0, 0), (.035, .02), (-.03, .025), (.01, -.035), (-.035, -.02), (.04, -.025)): cloudberry(m, (x, y + .004, z), 1.2)
    pts = [(.085 * math.cos(t) * (1 - t / 14), y + .006, .085 * math.sin(t) * (1 - t / 14)) for t in np.linspace(0, 5.5, 14)]
    m.add('Honey', 'honey_glaze', tube(pts, .0045, seg=4, smooth=1))
    return m

def PufferBarleyPan(new):
    m = new('PufferBarleyPan'); R = random.Random(114)
    y = iron_pan(m, .16)
    for (x, z, rr) in ((-.04, .03, .06), (.05, .04, .055), (.0, -.05, .06)):
        m.add('Flatbread', 'flatbread2', jitter(cyl(rr, .012, 12), .08, int(x * 100) + 3), pos=(x, y, z), rot=(R.uniform(-6, 6), 0, R.uniform(-6, 6)), flat=True)
        for i in range(3): m.add('Flatbread', 'bread_spot', cyl(.008, .002, 6), pos=(x + R.uniform(-.03, .03), y + .013, z + R.uniform(-.03, .03)))
    py = y + .06
    m.add('Puffer', 'puffer2', jitter(sphere(.055, 14, 9), .05, 7), pos=(0, py, .005), flat=True)
    for i in range(34):
        u, v = R.random(), R.random(); th = 2 * math.pi * u; ph = math.acos(1 - 1.5 * v)
        d = np.array([math.sin(ph) * math.cos(th), math.cos(ph), math.sin(ph) * math.sin(th)])
        p0 = np.array([0, py, .005]) + d * .05; p1 = p0 + d * .022
        m.add('Spikes', 'puffer_spike', tube([tuple(p0), tuple(p1)], [.005, .0005], seg=4))
    for s in (-1, 1):
        m.add('Puffer', 'eye', sphere(.008, 6, 4), pos=(.04, py + .015, .005 + s * .03))
        m.add('Puffer', 'puffer2', sphere(1, 8, 5), pos=(.0, py - .01, .005 + s * .055), scl=(.02, .012, .006))
    m.add('Puffer', 'puffer2', sphere(1, 8, 5), pos=(-.065, py, .005), scl=(.012, .025, .02))
    m.add('Puffer', 'eye', cyl(.009, .004, 8), pos=(.056, py - .008, .005), rot=(0, 0, -90))
    for (x, z) in ((.1, -.03), (-.1, -.04), (.08, .09), (-.08, .09), (.11, .04)): cloudberry(m, (x, y + .012, z), 1.3)
    return m

def HeartyFlatbread(new):
    m = new('HeartyFlatbread'); R = random.Random(115)
    m.add('Board', 'bowl_wood', jitter(cyl(.2, .03, 22), .03, 116), flat=True)
    zigzag(m, 'Carving', 'bowl_carve', .2, .015, n=12, amp=.007, w=.0035)
    y = .03
    m.add('Flatbread', 'flatbread2', jitter(cyl(.165, .018, 20), .05, 117), pos=(0, y, 0), flat=True)
    m.add('Flatbread', 'flatbread2', jitter(torus(.16, .012, 20, 5), .08, 118), pos=(0, y + .016, 0), flat=True)
    for i in range(16):
        a = R.random() * 2 * math.pi; rr = math.sqrt(R.random()) * .15
        m.add('Spots', 'bread_spot', cyl(R.uniform(.005, .011), .002, 6), pos=(rr * math.cos(a), y + .019, rr * math.sin(a)))
    for (x, z, yaw) in ((-.04, -.02, 20), (.04, .04, -15), (.05, -.06, 40)):
        m.add('Meat', 'lox_meat', jitter(box((.11, .012, .05)), .08, int(x * 100) + 9), pos=(x, y + .025, z), rot=(0, yaw, 0), flat=True)
        m.add('Meat', 'lox_edge', box((.112, .006, .008)), pos=(x - .021 * math.sin(math.radians(yaw)), y + .028, z - .021 * math.cos(math.radians(yaw))), rot=(0, yaw, 0))
    for (x, z, rr) in ((-.07, .06, .028), (.08, -.0, .03), (-.0, .09, .024), (.09, .08, .022)):
        m.add('Onions', 'onion_roast2', torus(rr, .0065, 14, 4), pos=(x, y + .036, z), rot=(R.uniform(-15, 15), 0, R.uniform(-15, 15)))
    return m

def MagicMushroomCream(new):
    m = new('MagicMushroomCream'); R = random.Random(119)
    y = carved_bowl(m, .17, .13, 121); fill(m, 'cream_purple', y, .145, 122, 14, .03)
    for (x, z, k) in ((-.06, -.04, 1.2), (.06, .05, 1.0), (-.03, .07, .9), (.08, -.05, 1.1), (-.09, .02, .8)):
        magecap(m, (x, y - .012, z), k, R.uniform(-20, 20), R.uniform(0, 180))
    for (x, z) in ((.0, -.07), (.05, -.01), (-.07, .07), (.1, .05)):
        m.add('Puffballs', 'puffball', jitter(sphere(.018, 8, 6), .1, int(x * 1000)), pos=(x, y + .008, z), flat=True)
    jelly(m, (0, y + .006, .02), 1.2)
    return m

def AnglerMistSoup(new):
    m = new('AnglerMistSoup'); R = random.Random(123)
    y = carved_bowl(m, .17, .13, 131); fill(m, 'cream_violet', y, .145, 132, 12, .03)
    hx, hy, hz = .0, y + .03, .0
    m.add('Angler', 'angler2', jitter(sphere(.06, 12, 8), .08, 3), pos=(hx, hy, hz), scl=(1.2, .7, .95), flat=True)
    m.add('Angler', 'angler2', jitter(sphere(.05, 10, 6), .1, 4), pos=(hx + .045, hy - .02, hz), scl=(.9, .35, .9), rot=(0, 0, -25), flat=True)   # Unterkiefer
    for i in range(9):
        a = -1.1 + i * .275
        m.add('Teeth', 'teeth', cone(.005, .024, 4), pos=(hx + .085 * math.cos(a) * .9, hy - .005, hz + .05 * math.sin(a)), rot=(0, 0, 180))
        m.add('Teeth', 'teeth', cone(.004, .018, 4), pos=(hx + .08 * math.cos(a) * .9, hy - .03, hz + .045 * math.sin(a)), rot=(0, 0, 10))
    for s in (-1, 1): m.add('Angler', 'lure', sphere(.008, 6, 4), pos=(hx + .03, hy + .035, hz + s * .035))
    m.add('Angler', 'angler2', tube([(hx - .01, hy + .04, hz), (hx + .02, hy + .1, hz), (hx + .07, hy + .11, hz)], [.004, .003, .002], seg=4, smooth=2))
    m.add('Lure', 'lure', sphere(.013, 8, 6), pos=(hx + .075, hy + .1, hz))
    m.add('Angler', 'angler2', cone(.03, .05, 4), pos=(hx - .09, hy, hz), rot=(0, 0, 90), scl=(1, 1, .2))
    for (x, z) in ((-.08, .06), (.07, .08), (-.07, -.07)): magecap(m, (x, y - .012, z), .9, R.uniform(-20, 20))
    jelly(m, (.06, y + .004, -.07), .9)
    return m

def RoyalMistRagout(new):
    m = new('RoyalMistRagout'); R = random.Random(124)
    y = carved_bowl(m, .17, .13, 141); fill(m, 'ragout_gold', y, .145, 142, 14, .03)
    for i in range(9):
        a = R.random() * 2 * math.pi; rr = math.sqrt(R.random()) * .11
        m.add('Meat', 'hare_meat', jitter(box((.038, .026, .032)), .12, i + 40), pos=(rr * math.cos(a), y + .006, rr * math.sin(a)), rot=(R.uniform(0, 30), R.uniform(0, 90), 0), flat=True)
    m.add('Bone', 'bone', cyl(.007, .07, 6), pos=(-.03, y + .015, -.03), rot=(0, 30, 70))
    m.add('Bone', 'bone', sphere(.011, 6, 4), pos=(-.06, y + .028, -.045))
    for (x, z, k) in ((.05, -.05, 1.1), (-.06, .05, 1.0), (.08, .05, .9), (-.08, -.06, .9), (.0, .08, .8)):
        magecap(m, (x, y - .008, z), k, R.uniform(-20, 20))
    return m

def TickSud(new):
    m = new('TickSud'); R = random.Random(125)
    y = clay_pot(m, .15, .17, 151) + .01; r = .112
    fill(m, 'blood_soup', y, r, 152, 8, .025)
    for (x, z, yaw) in ((-.04, -.02, 30), (.045, .02, -40), (-.0, .06, 100), (.03, -.06, 160)):
        Rm = rotm(0, yaw, 0) * 1.45
        def P(px, py, pz): return tuple(np.array([x, y, z]) + Rm @ np.array([px, py, pz]))
        m.add('Ticks', 'tick2', sphere(1, 10, 7), pos=P(0, .008, 0), rot=(0, yaw, 0), scl=(.035, .018, .028))
        m.add('Ticks', 'tick_dark', sphere(.012, 6, 4), pos=P(.026, .008, 0))
        m.add('Ticks', 'tick_dark', box((.012, .003, .002)), pos=P(-.002, .02, 0), rot=(0, yaw, 0))
        for i in range(4):
            for s in (-1, 1):
                a0 = P(.012 - i * .008, .006, s * .015); a1 = P(.02 - i * .014, .003, s * .03)
                m.add('Legs', 'tick_dark', tube([a0, a1], .0018, seg=3))
    for i in range(16):
        a = R.random() * 2 * math.pi; rr = math.sqrt(R.random()) * .1
        m.add('Spice', 'spice_dark', box((.004, .002, .004)), pos=(rr * math.cos(a), y + .001, rr * math.sin(a)), rot=(0, R.uniform(0, 90), 0))
    m.add('Resin', 'resin2', sphere(.012, 8, 6), pos=(.112, .165, .02), scl=(1, 1.4, 1))
    m.add('Resin', 'resin2', sphere(.007, 6, 4), pos=(.118, .145, .024))
    return m


def iron_plate(m, r=.17):
    m.add('Plate', 'iron', jitter(lathe([(0, 0), (r * .8, 0), (r, .02), (r * 1.02, .03), (r * .96, .03), (r * .78, .008), (0, .008)], 20), .02, 7), flat=True)
    return .01

def vineberries(m, pos, k=1.0, seed=0):
    R = random.Random(seed); x, y, z = pos
    for i in range(7):
        m.add('Berries', 'vineberry2', sphere(.011 * k, 7, 5), pos=(x + R.uniform(-.02, .02) * k, y + .009 * k + (i % 2) * .008 * k, z + R.uniform(-.02, .02) * k))
    m.add('Berries', 'leaf2', tube([(x, y + .02 * k, z), (x + .01, y + .03 * k, z - .01)], .002, seg=3))

def smokepuff(m, pos, k=1.0):
    x, y, z = pos
    m.add('Smokepuff', 'stem', cyl(.007 * k, .02 * k, 6), pos=(x, y, z))
    m.add('Smokepuff', 'smokepuff', jitter(sphere(.02 * k, 8, 6), .08, int(x * 900)), pos=(x, y + .025 * k, z), scl=(1, .8, 1), flat=True)

def lingonberries(m, pos, n=6, k=1.0, seed=0):
    R = random.Random(seed); x, y, z = pos
    for i in range(n):
        m.add('Lingon', 'lingon2', sphere(.009 * k, 7, 5), pos=(x + R.uniform(-.025, .025) * k, y + .007 * k, z + R.uniform(-.025, .025) * k))

# ---------------------------------------------------------------- Paket 4: Aschland und Hoher Norden
def AsksvinFireRoast(new):
    m = new('AsksvinFireRoast'); R = random.Random(126)
    y = iron_plate(m, .18)
    pts = [(-.11, y + .03, -.02), (-.05, y + .04, -.03), (.02, y + .045, -.03)]
    m.add('Leg', 'roast_char', tube(pts, [.032, .045, .042], seg=10, smooth=2))
    m.add('Leg', 'roast_char', jitter(sphere(.05, 10, 7), .1, 3), pos=(.04, y + .04, -.03), scl=(1.2, .8, 1), flat=True)
    m.add('Bone', 'bone', tube([(-.12, y + .03, -.02), (-.17, y + .05, -.01)], .011, seg=6))
    for s2 in (-1, 1): m.add('Bone', 'bone', sphere(.013, 6, 4), pos=(-.175, y + .055, -.01 + s2 * .009))
    for i in range(9):      # gluehende Risse in der Kruste
        x0 = -.09 + i * .019; t = (x0 + .11) / .15; top = y + .03 + .016 * min(1, t) + (.045 if x0 < .0 else .055) - .004
        z0 = -.03 + R.uniform(-.018, .018)
        m.add('Embers', 'ember_crack', tube([(x0, top, z0), (x0 + .012, top + .002, z0 + R.uniform(-.015, .015))], .0035, seg=3))
    for i in range(3):
        m.add('Slices', 'boar_roast', jitter(box((.06, .022, .045)), .1, i + 60), pos=(.07 + i * .012, y + .02 + i * .01, .06 - i * .015), rot=(0, 20, -30 + i * 8), flat=True)
    vineberries(m, (-.08, y, .08), 1.1, 1); vineberries(m, (-.03, y, .1), 1.0, 2)
    for (x, z) in ((.1, -.08), (.13, -.03), (.12, .09)): smokepuff(m, (x, y, z), 1.1)
    return m

def EmberHerbSoup(new):
    m = new('EmberHerbSoup'); R = random.Random(127)
    y = clay_pot(m, .15, .17, 161) + .01; r = .112
    fill(m, 'ember_soup', y, r, 162, 8, .025)
    for (x, z) in ((-.04, .04), (.05, -.02), (.0, -.06)): vineberries(m, (x, y - .006, z), .8, int(x * 100))
    for (x, z) in ((.05, .05), (-.06, -.03)): smokepuff(m, (x, y - .012, z), .9)
    for (x, z) in ((-.02, .0), (.07, .02)): magecap(m, (x, y - .016, z), .7)
    steam(m, (.0, y + .02, .0), .1, 5)
    return m

def AsksvinEmberFeast(new):
    m = new('AsksvinEmberFeast'); R = random.Random(128)
    y = iron_plate(m, .18)
    for i in range(3):      # liegende, ueberlappende Scheiben, Kruste am Rand
        x = -.07 + i * .065
        m.add('Slices', 'roast_char', jitter(sphere(1, 12, 6), .05, i + 75), pos=(x, y + .014 + i * .008, .0), rot=(0, 25, -14), scl=(.05, .016, .115), flat=True)
        m.add('Slices', 'asksvin_slice', jitter(sphere(1, 12, 6), .06, i + 70), pos=(x, y + .019 + i * .008, .0), rot=(0, 25, -14), scl=(.044, .014, .105), flat=True)
    for i in range(30):
        m.add('Powder', 'proustite', sphere(.003, 4, 3), pos=(R.uniform(-.12, .12), y + .036, R.uniform(-.07, .07)))
    for (a, b) in (((-.12, y + .045, .05), (.04, y + .05, -.06)), ((-.02, y + .05, .09), (.12, y + .06, -.01))):
        a, b = np.array(a), np.array(b); mid = (a + b) / 2; d = b - a; L = np.linalg.norm(d); yaw = -math.degrees(math.atan2(d[2], d[0]))
        n = np.array([-d[2], 0, d[0]]) / L
        m.add('Feathers', 'feather2', sphere(1, 12, 4), pos=tuple(mid + np.array([0, .006, 0])), rot=(0, yaw, 6), scl=(L * .45, .007, .024))
        for k in range(7):      # Federaeste fuer Struktur
            t = .2 + k * .1; c = a + d * t + np.array([0, .011, 0])
            for sg in (1, -1):
                m.add('Feathers', 'feather2', tube([tuple(c), tuple(c + n * sg * .02 * (1 - abs(t - .5)) + d / L * .012)], .0018, seg=3))
        m.add('Feathers', 'bone', tube([tuple(a + np.array([0, .004, 0])), tuple(b + np.array([0, .012, 0]))], .0025, seg=4))
    return m

def EternalFrostEssence(new):
    m = new('EternalFrostEssence'); R = random.Random(129)
    y = carved_bowl(m, .17, .13, 171); fill(m, 'frost_broth', y, .145, 172, 8, .03)
    m.add('Frost', 'frost_rim', jitter(torus(.168, .0075, 22, 4), .05, 19), pos=(0, .134, 0), flat=True)
    for i in range(7):
        a = R.random() * 2 * math.pi; rr = math.sqrt(R.random()) * .1
        m.add('Kale', 'kale2', jitter(sphere(.03, 8, 5), .25, i + 80), pos=(rr * math.cos(a), y + .004, rr * math.sin(a)), scl=(1.3, .25, 1), rot=(R.uniform(-15, 15), R.uniform(0, 180), 0), flat=True)
    for i in range(9):
        a = R.random() * 2 * math.pi; rr = math.sqrt(R.random()) * .12
        m.add('Lingon', 'lingon2', sphere(.01, 7, 5), pos=(rr * math.cos(a), y + .008, rr * math.sin(a)))
    for i in range(6):
        a = 2 * math.pi * i / 6 + .4
        ice_crystal(m, (.165 * math.cos(a), .13, .165 * math.sin(a)), .8, (R.uniform(-20, 20), R.uniform(-20, 20)))
    return m

def MooseBurger(new):
    m = new('MooseBurger'); R = random.Random(130)
    m.add('Board', 'bowl_wood', jitter(cyl(.17, .03, 22), .03, 131), flat=True)
    zigzag(m, 'Carving', 'bowl_carve', .17, .015, n=11, amp=.007, w=.0035)
    y = .03
    m.add('Bun', 'bun2', jitter(cyl(.1, .035, 16), .04, 132), pos=(0, y, 0), flat=True)
    m.add('Jam', 'jam_red', jitter(cyl(.103, .008, 16), .08, 133), pos=(0, y + .035, 0), flat=True)
    m.add('Patty', 'patty2', jitter(cyl(.105, .04, 16), .07, 134), pos=(0, y + .043, 0), flat=True)
    for i in range(6):
        a = 2 * math.pi * i / 6
        m.add('Jam', 'jam_red', sphere(1, 8, 5), pos=(.104 * math.cos(a), y + .026, .104 * math.sin(a)), rot=(0, -math.degrees(a), 0), scl=(.006, .024, .013))
    for i in range(5):      # Zwiebelringe ragen seitlich heraus
        a = 2 * math.pi * i / 5 + .3
        m.add('Onions', 'onion_roast2', torus(.038, .009, 14, 4), pos=(.072 * math.cos(a), y + .088, .072 * math.sin(a)), rot=(R.uniform(-10, 10), 0, R.uniform(-10, 10)))
    m.add('Jam', 'jam_red', jitter(cyl(.098, .007, 16), .1, 135), pos=(0, y + .09, 0), flat=True)
    m.add('BunTop', 'bun2', jitter(dome(.105, .075, 16, 5, .01), .04, 136), pos=(0, y + .1, 0), flat=True)
    for i in range(14):
        a = R.random() * 2 * math.pi; ph = R.uniform(.1, 1.0)
        m.add('Oats', 'oat_flake', sphere(.006, 5, 3), pos=(.1 * math.sin(ph) * math.cos(a), y + .1 + .075 * math.cos(ph), .1 * math.sin(ph) * math.sin(a)), scl=(1.6, .5, 1))
    return m

def NorthernOatPorridge(new):
    m = new('NorthernOatPorridge'); R = random.Random(137)
    y = carved_bowl(m, .17, .13, 181); fill(m, 'oat_cream', y, .145, 182, 14, .03)
    for i in range(7):
        a = R.random() * 2 * math.pi; rr = math.sqrt(R.random()) * .1
        m.add('Shimmer', 'aurora_green' if i % 2 else 'aurora_violet', sphere(.03, 8, 4), pos=(rr * math.cos(a), y - .002, rr * math.sin(a)), scl=(1.5, .1, .8), rot=(0, R.uniform(0, 180), 0))
    grains(m, y, .13, 40, 183, 'oat_flake')
    lingonberries(m, (-.01, y, .01), 9, 1.1, 1)
    leaf(m, (.02, y + .016, -.01), 30, .8, 10); leaf(m, (-.03, y + .016, .0), 160, .7, 10)
    spoon(m, (.07, y + .01, -.03), (.17, y + .11, -.07))
    return m

DISHES = {f.__name__: f for f in (BoarHerbRoast, BerryMash, YellowMushroomSoup, HerbFish, ForestFishPan,
                                  DraugrStew, BloodThistleStew, SwampFishStew, WolfThistleStew, FrostFishRoast,
                                  GoldenBarleyPorridge, PufferBarleyPan, HeartyFlatbread, MagicMushroomCream, AnglerMistSoup, RoyalMistRagout, TickSud,
                                  AsksvinFireRoast, EmberHerbSoup, AsksvinEmberFeast, EternalFrostEssence, MooseBurger, NorthernOatPorridge)}
