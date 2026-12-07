"""Festmahl-Platten und Siegesmaehler als Gegenstand am Boden (2.0), nach den gemalten Icons.
Aufgestellt bleibt das Valheim-Servierbrett; diese Modelle ersetzen nur das fallengelassene Item.
Bei den Siegesmaehlern bleibt hinten Platz: dort setzt der Mod die echte Boss-Trophaee drauf.
Aufruf: python make_feasts.py  -> Models/VFP_<Id>.obj/.mtl
Ursprung Mitte unten, Y oben, vorne = +Z."""
import math, random
import numpy as np
from meshlib import *
from foods_v2 import (zigzag, clay_pot, iron_pan, iron_plate, fill, dandelion, leaf, thistle, raspberry, chanterelle,
                      turnip_chunk, onion_half, ice_crystal, steam, magecap, cloudberry, jelly, vineberries, smokepuff,
                      lingonberries, fish_body)
from foods_v2b import round_board, drips

FOOD_SCALE = 1.32   # Speisen im Verhaeltnis zum Brett (Icons: dicht belegt)

MATS = {
    'frost_board': ((0.56, 0.50, 0.46), (0, 0, 0)), 'honey_jar': ((0.50, 0.30, 0.14), (0, 0, 0)), 'jar_cloth': ((0.78, 0.68, 0.48), (0, 0, 0)),
    'root': ((0.36, 0.24, 0.14), (0, 0, 0)), 'wheat': ((0.90, 0.72, 0.36), (0, 0, 0)), 'bone2': ((0.88, 0.84, 0.72), (0, 0, 0)),
    'bird_skin': ((0.66, 0.34, 0.14), (0, 0, 0)), 'bread_round': ((0.82, 0.58, 0.30), (0, 0, 0)),
}


def board(m, r=.3, frost=False, seed=600):
    y = round_board(m, r * 1.05, .045, seed)
    if frost:
        R = random.Random(seed)
        m.add('Frost', 'frost_rim', jitter(torus(r * .97, .012, 28, 4), .05, seed + 1), pos=(0, y, 0), flat=True)
        for i in range(60):
            a = R.random() * 2 * math.pi; rr = math.sqrt(R.random()) * r * .95
            m.add('Frost', 'frost_fleck', sphere(.006, 4, 3), pos=(rr * math.cos(a), y + .001, rr * math.sin(a)), scl=(1.5, .3, 1))
    scale_food(m, y)
    return y


def scale_food(m, y):
    """Alles, was danach kommt (die Speisen), wird um FOOD_SCALE vergroessert, Bezugspunkt Mitte der Brettoberseite."""
    orig = m.add
    def add(part, mat, prim, pos=(0, 0, 0), rot=None, scl=(1, 1, 1), flat=False, parent=None):
        if parent is None: parent = ((0, y * (1 - FOOD_SCALE), 0), (0, 0, 0), FOOD_SCALE)
        return orig(part, mat, prim, pos, rot, scl, flat, parent)
    m.add = add


def scatter(n, cx, cz, rad, seed):
    R = random.Random(seed)
    for i in range(n):
        a = R.random() * 2 * math.pi; rr = math.sqrt(R.random()) * rad
        yield cx + rr * math.cos(a), cz + rr * math.sin(a)


def roast(m, pos, L=.2, glaze='yule_glaze', cut='venison_in', top=None, seed=0, yaw=0):
    """Grosser Braten laengs X mit Anschnitt rechts und zwei Scheiben davor."""
    x, y, z = pos
    m.add('Roast', glaze, jitter(sphere(1, 18, 10), .05, seed), pos=(x, y + L * .3, z), rot=(0, yaw, 0), scl=(L * .6, L * .3, L * .38), flat=True)
    if top: m.add('Roast', top, jitter(sphere(1, 16, 8), .04, seed + 1), pos=(x, y + L * .4, z), rot=(0, yaw, 0), scl=(L * .55, L * .22, L * .3), flat=True)
    m.add('Cut', cut, jitter(cyl(1, .006, 16), .03, seed + 2), pos=(x + L * .5, y + L * .3, z), rot=(0, 0, 90), scl=(L * .27, 1, L * .34))
    for i in range(2):
        m.add('Slices', cut, jitter(cyl(1, .014, 14), .05, seed + 3 + i), pos=(x + L * .62 + i * .035, y + L * .18 - i * .01, z + .04 + i * .02),
              rot=(0, -15, 68 - i * 10), scl=(L * .25, 1, L * .3), flat=True)


def bowl(m, pos, r=.07, mat='oat_cream', seed=0):
    x, y, z = pos
    m.add('Bowl', 'bowl_wood', jitter(lathe([(0, 0), (r * .6, 0), (r, r * .55), (r * 1.04, r * .7), (r * .9, r * .7), (r * .55, r * .2), (0, r * .2)], 16), .03, seed), pos=(x, y, z), flat=True)
    m.add('Fill', mat, cyl(r * .92, .006, 16), pos=(x, y + r * .58, z))
    return y + r * .62


def pot(m, pos, r=.07, mat='stew_dark', seed=0):
    x, y, z = pos
    prof = [(0, 0), (r * .62, 0), (r * .92, r * .3), (r, r * .65), (r * .88, r * 1.05), (r * .92, r * 1.15), (r * .76, r * 1.15), (r * .74, r * 1.0), (0, r * .95)]
    m.add('Pot', 'clay_pot', jitter(lathe(prof, 16), .02, seed), pos=(x, y, z), flat=True)
    zigzag_pts = [(x + r * math.cos(2 * math.pi * i / 16), y + r * .6 + (.008 if i % 2 else -.008), z + r * math.sin(2 * math.pi * i / 16)) for i in range(17)]
    m.add('Carving', 'clay_carve', tube(zigzag_pts, .004, seg=4))
    m.add('Fill', mat, cyl(r * .76, .006, 16), pos=(x, y + r * 1.08, z))
    return y + r * 1.12


def sausage_ring(m, pos, R0=.06, seed=0):
    x, y, z = pos
    pts = [(x + R0 * math.cos(t), y + .022, z + R0 * .7 * math.sin(t)) for t in np.linspace(.3, 5.6, 18)]
    m.add('Sausage', 'blood_sausage', tube(pts, .022, seg=8, smooth=2), flat=True)
    for p in (pts[0], pts[-1]): m.add('Sausage', 'blood_sausage', sphere(.022, 8, 5), pos=p)


def flatbread(m, pos, r=.07, seed=0):
    x, y, z = pos; R = random.Random(seed)
    m.add('Bread', 'flatbread2', jitter(cyl(r, .014, 16), .06, seed), pos=(x, y, z), flat=True)
    for i in range(5):
        m.add('Bread', 'bread_spot', sphere(.008, 5, 3), pos=(x + R.uniform(-r * .7, r * .7), y + .015, z + R.uniform(-r * .7, r * .7)), scl=(1.4, .3, 1))
    for i in range(3):
        m.add('Meat', 'lox_meat', jitter(box((.05, .006, .018)), .1, seed + i), pos=(x + R.uniform(-.02, .02), y + .018, z - .025 + i * .025), rot=(0, R.uniform(-30, 30), 0), flat=True)
    for i in range(2):
        m.add('Onions', 'onion_roast2', torus(.016, .004, 12, 3), pos=(x + R.uniform(-.03, .03), y + .024, z + R.uniform(-.03, .03)))


def burger(m, pos, k=1.0, seed=0):
    x, y, z = pos
    m.add('Bun', 'bun2', jitter(cyl(.045 * k, .016 * k, 14), .04, seed), pos=(x, y, z), flat=True)
    m.add('Patty', 'patty2', jitter(cyl(.047 * k, .018 * k, 14), .06, seed + 1), pos=(x, y + .016 * k, z), flat=True)
    m.add('Jam', 'jam_red', jitter(cyl(.046 * k, .005 * k, 14), .08, seed + 2), pos=(x, y + .034 * k, z), flat=True)
    m.add('BunTop', 'bun2', jitter(dome(.047 * k, .036 * k, 14, 4, .006), .04, seed + 3), pos=(x, y + .039 * k, z), flat=True)
    R = random.Random(seed)
    for i in range(6):
        a = R.random() * 2 * math.pi
        m.add('Seeds', 'grain2', sphere(.004 * k, 4, 3), pos=(x + .025 * k * math.cos(a), y + .07 * k, z + .025 * k * math.sin(a)), scl=(1.4, .5, 1))


def carrot(m, a, b, r=.018):
    m.add('Carrots', 'carrot2', tube([a, b], [r, .003], seg=7), flat=True)
    m.add('Carrots', 'leaf2', tube([a, (a[0] - .03, a[1] + .02, a[2] - .01)], .003, seg=3))


def drumstick(m, pos, yaw, L=.14, skin='bird_skin', seed=0):
    x, y, z = pos; Rm = rotm(0, yaw, 0)
    def P(px, py, pz): return tuple(np.array([x, y, z]) + Rm @ np.array([px, py, pz]))
    m.add('Leg', skin, jitter(sphere(1, 14, 8), .05, seed), pos=P(0, L * .25, 0), rot=(0, yaw, 0), scl=(L * .42, L * .25, L * .28), flat=True)
    m.add('Bone', 'bone2', tube([P(L * .35, L * .25, 0), P(L * .7, L * .3, 0)], .012, seg=6))
    m.add('Bone', 'bone2', sphere(.018, 8, 5), pos=P(L * .72, L * .3, .0))


# ---------------------------------------------------------------- Festmahl-Platten

def FeastBog(new):
    m = new('VFP_FeastBog'); R = random.Random(611)
    y = board(m, .3, seed=612)
    pot(m, (-.1, y, -.08), .085, 'stew_dark', 613)
    py = pot(m, (.1, y, -.1), .08, 'swamp_soup', 614)
    m.add('Fish', 'fish_skin', sphere(1, 10, 6), pos=(.1, py + .004, -.1), scl=(.04, .01, .016), rot=(0, 30, 0))
    sausage_ring(m, (.05, y, .1), .07, 615)
    for (x, z) in ((-.2, .06), (-.17, .12), (-.21, -.01), (-.12, .15)): turnip_chunk(m, (x, y + .014, z), 1.5, R.uniform(0, 90))
    for (x, z) in ((.2, .06), (.15, .18), (-.04, .2)): thistle(m, (x, y, z), 1.5)
    m.mat('steam_green', *V2B_STEAM)
    steam(m, (-.1, y + .11, -.08), .14, 1); steam(m, (.1, y + .1, -.1), .12, 5)
    return m


def FeastHarvest(new):
    m = new('VFP_FeastHarvest'); R = random.Random(621)
    y = board(m, .3, seed=622)
    for i, (x, z) in enumerate(((-.12, -.06), (-.15, .08), (-.02, .14))): flatbread(m, (x, y + .002 + i * .004, z), .08, 623 + i * 7)
    # kleine Pfanne mit Kugelfisch hinten rechts
    sub_y = y
    m.add('Pan', 'iron', lathe([(0, 0), (.09, 0), (.1, .03), (.095, .032), (.086, .008), (0, .008)], 20), pos=(.1, sub_y, -.09))
    m.add('Handle', 'bowl_wood', tube([(.18, sub_y + .03, -.16), (.25, sub_y + .05, -.22)], .012, seg=6))
    m.add('Puffer', 'puffer2', jitter(sphere(.055, 12, 8), .05, 624), pos=(.1, sub_y + .05, -.09), flat=True)
    for i in range(18):
        a = R.random() * 2 * math.pi; b = R.uniform(.3, 1.3)
        n = np.array([math.cos(a) * math.sin(b), math.cos(b), math.sin(a) * math.sin(b)])
        p = np.array([.1, sub_y + .05, -.09]) + n * .052
        m.add('Spikes', 'puffer_spike', cone(.005, .02, 4), pos=tuple(p), rot=(math.degrees(math.atan2(n[2], n[1])), 0, -math.degrees(math.atan2(n[0], n[1]))))
    for (x, z) in scatter(9, .14, .1, .07, 625): cloudberry(m, (x, y, z), 1.8)
    for i in range(6):   # Weizenaehren vorn
        a = (-.1 + i * .015, y + .008, .22); b = (.1 + i * .01, y + .012, .17 + i * .006)
        m.add('Wheat', 'wheat', tube([a, b], .003, seg=3))
        m.add('Wheat', 'wheat', jitter(sphere(.01, 6, 4), .1, i), pos=b, scl=(2.4, 1, 1), rot=(0, 20, 0))
    return m


def FeastNorthernLights(new):
    m = new('VFP_FeastNorthernLights'); R = random.Random(631)
    y = board(m, .3, True, 632)
    for i, (x, z) in enumerate(((-.15, -.09), (-.04, -.15), (-.16, .06))): burger(m, (x, y, z), 1.25, 633 + i * 5)
    by = bowl(m, (.11, y, -.07), .1, 'oat_cream', 634)
    for i in range(5):
        a = 2 * math.pi * i / 5
        m.add('Aurora', 'aurora_green' if i % 2 else 'aurora_violet', jitter(sphere(.03, 8, 4), .2, 635 + i), pos=(.11 + .045 * math.cos(a), by + .002, -.07 + .045 * math.sin(a)), scl=(1.4, .15, 1), flat=True)
    for (x, z) in scatter(3, .07, .13, .04, 636): lingonberries(m, (x, y, z), 9, 1.6, int(x * 1000))
    return m


# ---------------------------------------------------------------- Siegesmaehler (hinten bleibt Platz fuer die Trophaee)

def Victory_Eikthyr(new):
    m = new('VFP_Victory_Eikthyr'); R = random.Random(641)
    y = board(m, .3, seed=642)
    roast(m, (-.06, y, .06), .24, 'yule_glaze', 'venison_in', 'yule_honey', 643)
    for i, (x, z) in enumerate(((.17, -.03), (.21, .07))):
        m.add('Jar', 'honey_jar', jitter(lathe([(0, 0), (.035, 0), (.045, .03), (.042, .06), (.03, .07), (0, .07)], 14), .03, 644 + i), pos=(x, y, z), flat=True)
        m.add('Jar', 'jar_cloth', jitter(dome(.035, .015, 12, 2, .006), .1, 646 + i), pos=(x, y + .068, z), flat=True)
        m.add('Jar', 'honey_glaze', sphere(1, 6, 4), pos=(x + .03, y + .055, z + .025), scl=(.008, .02, .008))
    for (x, z) in ((-.2, .14), (-.15, .18), (-.22, .07), (.1, .2), (.16, .17)): raspberry(m, (x, y + .016, z), 1.7)
    return m


def Victory_Elder(new):
    m = new('VFP_Victory_Elder'); R = random.Random(651)
    y = board(m, .3, seed=652)
    for i in range(7):   # Karotten, Spitze nach vorn rechts
        bx, bz = -.17 + i * .045, -.02 + (i % 2) * .05
        carrot(m, (bx, y + .025, bz), (bx + .09, y + .02, bz + .12), .022)
    for (x, z, k) in ((-.2, .1, 1.6), (.19, .02, 1.8), (.15, .16, 1.4), (-.12, .2, 1.3), (.22, -.06, 1.2)): chanterelle(m, (x, y, z), k, R.uniform(0, 180), R.uniform(-10, 10))
    for (x, z) in scatter(14, .0, .19, .1, 653): m.add('Berries', 'blueberry', sphere(.016, 8, 5), pos=(x, y + .015, z))
    for i in range(6):   # Wurzeln am Rand
        a0 = 2 * math.pi * i / 6 + .3
        pts = [(.3 * math.cos(a0 + t), y + .012 + .02 * math.sin(t * 6), .3 * math.sin(a0 + t)) for t in np.linspace(0, .6, 6)]
        m.add('Roots', 'root', tube(pts, .011, seg=5, smooth=2), parent=((0, 0, 0), (0, 0, 0), 1))
        m.add('Moss', 'moss', jitter(sphere(.032, 7, 4), .3, 654 + i), pos=pts[2], scl=(1.3, .5, 1), flat=True, parent=((0, 0, 0), (0, 0, 0), 1))
    return m


def Victory_Bonemass(new):
    m = new('VFP_Victory_Bonemass'); R = random.Random(661)
    y = board(m, .3, seed=662)
    pot(m, (-.13, y, .03), .09, 'stew_dark', 663)
    sausage_ring(m, (.0, y, .17), .07, 664)
    for (x, z) in ((.15, .0), (.2, .08), (.12, .1)):
        m.add('Turnips', 'turnip_skin', jitter(sphere(.032, 10, 7), .05, int(x * 900)), pos=(x, y + .03, z), flat=True)
        m.add('Turnips', 'turnip_white', jitter(sphere(.03, 10, 7), .05, int(x * 900) + 1), pos=(x, y + .022, z + .004), scl=(1, .6, 1), flat=True)
        for s in (-1, 1): m.add('Greens', 'turnip_leaf', jitter(sphere(1, 7, 4), .1, int(x * 777) + s), pos=(x + s * .01, y + .08, z - .01), rot=(0, 0, s * 20), scl=(.01, .04, .022), flat=True)
    m.mat('steam_green', ((0.48, 0.58, 0.44)), ((0.03, 0.06, 0.03)))
    steam(m, (-.13, y + .11, .03), .14, 2)
    return m


def Victory_Moder(new):
    m = new('VFP_Victory_Moder'); R = random.Random(671)
    y = board(m, .3, True, 672)
    roast(m, (-.05, y, .05), .23, 'roast_char', 'venison_in', 'boar_roast', 673)
    m.add('Bone', 'bone2', tube([(-.2, y + .07, .05), (-.27, y + .09, .03)], .016, seg=6))
    m.add('Bone', 'bone2', sphere(.024, 8, 5), pos=(-.28, y + .09, .03))
    onion_half(m, (.18, y, -.02), 30, 1.3); onion_half(m, (-.2, y, .17), -40, 1.2)
    for (x, z) in ((.2, .12), (.1, .2), (-.1, .2), (.24, .03)): ice_crystal(m, (x, y, z), 1.6, (R.uniform(-25, 25), R.uniform(-25, 25)))
    return m


def Victory_Yagluth(new):
    m = new('VFP_Victory_Yagluth'); R = random.Random(681)
    y = board(m, .3, seed=682)
    roast(m, (-.1, y, .05), .22, 'roast_char', 'lox_meat', 'boar_roast', 683)
    for i in range(8):   # gluehende Risse
        x0 = -.21 + i * .03
        m.add('Embers', 'ember_crack', tube([(x0, y + .1, .05 + R.uniform(-.03, .03)), (x0 + .02, y + .102, .05 + R.uniform(-.03, .03))], .005, seg=3))
    for i, (x, z) in enumerate(((.16, -.02), (.21, .07), (.13, .08))):
        m.add('Bread', 'bread_round', jitter(dome(.05, .045, 14, 4, .008), .05, 684 + i), pos=(x, y, z), flat=True)
        for s in (-1, 1): m.add('Bread', 'bread_spot', box((.05, .004, .004)), pos=(x, y + .043, z + s * .012), rot=(0, 30, 0))
    for (x, z) in scatter(6, .02, .19, .06, 685): cloudberry(m, (x, y, z), 1.8)
    return m


def Victory_Queen(new):
    m = new('VFP_Victory_Queen'); R = random.Random(691)
    y = board(m, .3, seed=692)
    drumstick(m, (-.05, y, .08), -20, .18, 'hare_meat', 693); drumstick(m, (.06, y, .14), 10, .16, 'hare_meat', 694)
    for i in range(3):
        m.add('Slices', 'hare_meat', jitter(box((.06, .014, .045)), .1, 695 + i), pos=(.02 + i * .03, y + .01 + i * .006, .02), rot=(0, 30, -10), flat=True)
    for (x, z, k) in ((-.2, -.02, 2.0), (-.23, .08, 1.6), (-.16, .12, 1.4)): magecap(m, (x, y, z), k, R.uniform(-15, 15), R.uniform(0, 180))
    by = bowl(m, (.18, y, .02), .07, 'jelly', 696)
    jelly(m, (.18, by + .006, .02), 1.4)
    return m


def Victory_Fader(new):
    m = new('VFP_Victory_Fader'); R = random.Random(701)
    k = 1.0
    m.add('Plate', 'iron', jitter(lathe([(0, 0), (.25 * k, 0), (.3 * k, .03), (.305 * k, .045), (.28 * k, .045), (.24 * k, .012), (0, .012)], 24), .02, 702), flat=True)
    y = .014; scale_food(m, y)
    for i in range(4):
        m.add('Slices', 'roast_char', jitter(sphere(1, 12, 6), .05, 703 + i), pos=(-.15 + i * .055, y + .016 + i * .006, .08), rot=(0, 25, -14), scl=(.045, .016, .085), flat=True)
        m.add('Slices', 'asksvin_slice', jitter(sphere(1, 12, 6), .06, 707 + i), pos=(-.15 + i * .055, y + .021 + i * .006, .08), rot=(0, 25, -14), scl=(.04, .014, .078), flat=True)
    drumstick(m, (.12, y, .02), 20, .2, 'bird_skin', 711)
    for i in range(6):
        x0 = .06 + i * .02
        m.add('Embers', 'ember_crack', tube([(x0, y + .1, .02 + R.uniform(-.02, .02)), (x0 + .015, y + .1, .02 + R.uniform(-.02, .02))], .004, seg=3))
    for (x, z) in ((.2, .15), (-.2, .17), (.05, .2)): vineberries(m, (x, y, z), 1.8, int(x * 100))
    return m


def Victory_Fimbul(new):
    m = new('VFP_Victory_Fimbul'); R = random.Random(721)
    y = board(m, .3, True, 722)
    roast(m, (-.12, y, .06), .22, 'yule_glaze', 'venison_in', None, 723)
    m.add('Bone', 'bone2', tube([(-.25, y + .07, .06), (-.29, y + .1, .04)], .016, seg=6))
    by = bowl(m, (.17, y, .0), .08, 'oat_cream', 724)
    for i in range(10):
        m.add('Oats', 'oat_flake', sphere(.006, 5, 3), pos=(.17 + R.uniform(-.05, .05), by + .002, R.uniform(-.05, .05)), scl=(1.4, .4, 1))
    for (x, z) in scatter(3, .08, .17, .05, 725): lingonberries(m, (x, y, z), 10, 1.7, int(z * 1000))
    return m


V2B_STEAM = ((0.48, 0.58, 0.44), (0.03, 0.06, 0.03))
ALL = [FeastBog, FeastHarvest, FeastNorthernLights, Victory_Eikthyr, Victory_Elder, Victory_Bonemass, Victory_Moder,
       Victory_Yagluth, Victory_Queen, Victory_Fader, Victory_Fimbul]
