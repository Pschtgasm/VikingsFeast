"""Kampfrationen (ab 2.0.1, KONZEPT_KAMPFRATIONEN.md): kleine Riegel und Happen, halb in Leder, Leinen oder ein Blatt
gewickelt und mit Schnur gebunden. Kein Teller, keine Schuessel. Nach den gemalten Bildern in Konzept/Gerichte/Rationen.
Wird von make_rations.py geladen. Ursprung Mitte unten, Y oben, vorne = +Z. Im Spiel auf 24 cm Breite skaliert (RationWidth)."""
import math, random
from meshlib import *
from foods_v2 import chanterelle, raspberry, cloudberry, magecap, vineberries, lingonberries, onion_half, turnip_chunk, leaf, dandelion

MATS = {
    'leather': ((0.40, 0.24, 0.13), (0, 0, 0)), 'leather_dark': ((0.26, 0.15, 0.08), (0, 0, 0)),
    'linen': ((0.80, 0.73, 0.58), (0, 0, 0)), 'linen_dark': ((0.62, 0.55, 0.42), (0, 0, 0)),
    'big_leaf': ((0.30, 0.46, 0.18), (0, 0, 0)), 'leaf_vein': ((0.44, 0.58, 0.26), (0, 0, 0)),
    'berry_mash2': ((0.62, 0.12, 0.20), (0, 0, 0)), 'honey_drip': ((0.86, 0.56, 0.12), (0.08, 0.04, 0)),
    'jerky': ((0.34, 0.12, 0.07), (0, 0, 0)), 'jerky_edge': ((0.22, 0.07, 0.04), (0, 0, 0)), 'mush_bit': ((0.86, 0.66, 0.22), (0, 0, 0)),
    'bog_sausage': ((0.26, 0.08, 0.07), (0, 0, 0)), 'bog_cut': ((0.38, 0.10, 0.10), (0, 0, 0)),
    'fat_bar': ((0.84, 0.74, 0.62), (0, 0, 0)), 'fat_meat': ((0.56, 0.24, 0.22), (0, 0, 0)), 'frost_bit': ((0.80, 0.90, 0.98), (0.10, 0.16, 0.22)),
    'crisp': ((0.84, 0.60, 0.26), (0, 0, 0)), 'crisp_dark': ((0.62, 0.38, 0.14), (0, 0, 0)),
    'mage_cube': ((0.46, 0.26, 0.66), (0.18, 0.08, 0.30)), 'mage_glow': ((0.78, 0.56, 1.0), (0.50, 0.30, 0.85)), 'jelly_bit': ((0.95, 0.80, 0.36), (0.12, 0.08, 0.0)),
    'ember_bar': ((0.26, 0.12, 0.08), (0, 0, 0)), 'ember_glow': ((1.0, 0.46, 0.10), (0.95, 0.32, 0.04)),
    'stitch': ((0.16, 0.09, 0.05), (0, 0, 0)), 'stripe_red': ((0.62, 0.16, 0.12), (0, 0, 0)), 'smoke_grey': ((0.55, 0.53, 0.50), (0.03, 0.03, 0.03)),
    'fir_frost': ((0.24, 0.40, 0.26), (0, 0, 0)),
    'oat_bar': ((0.78, 0.62, 0.38), (0, 0, 0)), 'oat_bit': ((0.90, 0.80, 0.58), (0, 0, 0)), 'moose_fat': ((0.92, 0.86, 0.74), (0, 0, 0)),
}


def wrap(m, mat, w=.20, d=.13, seed=1, flaps=True, edge=None, stitch=False, stripes=False):
    """Tuch oder Leder flach am Boden, zwei Seiten hochgeschlagen. Gibt die Oberkante zurueck."""
    m.add('Wrap', mat, jitter(box((w, .008, d)), .06, seed), pos=(0, .004, 0), flat=True)
    if flaps:   # linke und rechte Kante schraeg hochgeschlagen, wie halb ausgepackt
        for s in (-1, 1):
            m.add('Wrap', mat, jitter(box((.036, .006, d * .86)), .07, seed + 3 + s), pos=(s * (w / 2 - .002), .011, 0), rot=(0, 0, -s * 30), flat=True)
    if edge:    # dunkle Naht entlang der Vorderkante
        m.add('WrapEdge', edge, box((w * .96, .004, .006)), pos=(0, .009, d / 2 - .006))
    if stitch:  # Lederriemchen entlang der Kanten, wie auf den Bildern
        for i in range(9):
            x = -w * .42 + i * w * .105
            for z in (-d / 2 + .008, d / 2 - .008):
                m.add('Stitch', 'stitch', box((.009, .003, .003)), pos=(x, .0095, z))
    if stripes:  # rote Webstreifen im Leinen
        for z in (-d / 2 + .014, -d / 2 + .022, d / 2 - .014, d / 2 - .022):
            m.add('Stripes', 'stripe_red', box((w * .9, .002, .0035)), pos=(0, .0089, z))
    return .008


def leaf_wrap(m, seed=1):
    """Grosses Blatt als Unterlage, mit Mittelrippe."""
    m.add('Wrap', 'big_leaf', jitter(sphere(.11, 14, 5), .06, seed), pos=(0, .003, 0), scl=(1.0, .05, .62), flat=True)
    m.add('Wrap', 'leaf_vein', tube([(-.10, .009, 0), (0, .011, .004), (.10, .009, 0)], .0025, seg=4))
    for i in range(4):
        x = -.06 + i * .04
        m.add('Wrap', 'leaf_vein', tube([(x, .009, 0), (x + .02, .009, .04)], .0015, seg=3))
        m.add('Wrap', 'leaf_vein', tube([(x, .009, 0), (x + .02, .009, -.04)], .0015, seg=3))
    return .009


def cord(m, x, y0, h, d, mat='cord'):
    """Schnur quer ueber einen Riegel bei x (Hoehe h ueber y0, Tiefe d), mit kleiner Schleife oben."""
    path = [(x, y0, -d / 2 - .004), (x, y0 + h + .003, -d / 2 + .004), (x, y0 + h + .004, 0), (x, y0 + h + .003, d / 2 - .004), (x, y0, d / 2 + .004)]
    m.add('Cord', mat, tube(path, .0028, seg=5, smooth=3))
    m.add('Cord', mat, torus(.008, .0022, 10, 5), pos=(x + .006, y0 + h + .006, .008), rot=(70, 20, 0))


def bar(m, mat, L, W, H, y, seed, pos=(0, 0), yaw=0, part='Bar'):
    m.add(part, mat, jitter(box((L, H, W)), .05, seed), pos=(pos[0], y + H / 2, pos[1]), rot=(0, yaw, 0), flat=True)
    return y + H


def bits(m, mat, n, area, y, seed, r=.006, part='Bits', at=(0, 0)):
    R = random.Random(seed); L, W = area
    for i in range(n):
        m.add(part, mat, jitter(sphere(r * R.uniform(.7, 1.2), 6, 4), .2, seed + i), pos=(at[0] + R.uniform(-L / 2, L / 2), y, at[1] + R.uniform(-W / 2, W / 2)), scl=(1, .7, 1), flat=True)


# ---------------------------------------------------------------- die 8 Rationen

def BerryBite(new):
    m = new('VFP_Ration_BerryBite'); R = random.Random(801)
    y = leaf_wrap(m, 802)
    for i, (x, z) in enumerate([(-.045, .012), (.0, -.014), (.045, .012)]):   # drei gepresste Beerenkugeln
        m.add('Bites', 'berry_mash2', jitter(sphere(.03, 12, 8), .1, 810 + i), pos=(x, y + .024, z), scl=(1, .8, 1), flat=True)
        m.add('Glaze', 'honey_drip', jitter(dome(.026, .012, 12, 3, .002), .1, 820 + i), pos=(x, y + .036, z), flat=True)
        raspberry(m, (x + .006, y + .05, z - .004), .8)
    dandelion(m, (-.07, y, .04), .9, 30)
    # Blattstiel mit Schnur zugebunden (rechts hinten, wie auf dem Bild)
    m.add('Cord', 'cord', tube([(.085, .01, .02), (.11, .016, .03), (.13, .012, .045)], .003, seg=4, smooth=2))
    m.add('Cord', 'cord', torus(.009, .0025, 10, 5), pos=(.105, .016, .028), rot=(80, 30, 0))
    m.add('Cord', 'cord', torus(.008, .0022, 10, 5), pos=(.118, .018, .036), rot=(60, -20, 0))
    return m


def RangerJerky(new):
    m = new('VFP_Ration_RangerJerky'); R = random.Random(811)
    y = wrap(m, 'leather', .20, .13, 812, stitch=True)
    # kompakter Block: zwei dicke Stuecke unten, eins oben, gleich lang geschnitten
    for i, (z, yy) in enumerate([(-.016, 0), (.016, 0), (0, .022)]):
        m.add('Jerky', 'jerky', jitter(box((.12, .022, .03)), .07, 813 + i), pos=(-.01, y + .011 + yy, z), rot=(0, R.uniform(-3, 3), 0), flat=True)
        m.add('Jerky', 'jerky_edge', jitter(box((.118, .004, .028)), .1, 830 + i), pos=(-.01, y + .022 + yy, z), flat=True)
    cord(m, -.01, y, .044, .07)
    m.add('Cord', 'cord', torus(.009, .0024, 10, 5), pos=(-.022, y + .05, .012), rot=(70, -40, 0))   # Schleife
    for x, z in ((.07, .035), (.084, .02)): m.add('Berries', 'blueberry', sphere(.011, 10, 6), pos=(x, y + .011, z))
    chanterelle(m, (.08, y, -.02), 1.0, 20, 15)
    return m


def BogSausageBite(new):
    m = new('VFP_Ration_BogSausageBite'); R = random.Random(821)
    y = wrap(m, 'linen', .20, .14, 822, stripes=True)
    r, L = .022, .03
    # drei kurze, dicke Wurststuecke (so lang wie dick), Schnittflaeche nach vorn
    for i, (x, z) in enumerate([(-.026, -.016), (.022, -.018), (-.002, .02)]):
        m.add('Sausage', 'bog_sausage', jitter(cyl(r, L, 14), .03, 823 + i), pos=(x, y + r, z - L / 2), rot=(90, 0, 0), flat=True)
        m.add('Cut', 'bog_cut', cyl(r * .93, .003, 14), pos=(x, y + r, z + L / 2 - .001), rot=(90, 0, 0))
        R2 = random.Random(840 + i)
        for j in range(6):
            a = R2.uniform(0, 2 * math.pi); rr = R2.uniform(0, r * .75)
            m.add('Fat', 'fat_fleck', sphere(.0028, 5, 3), pos=(x + rr * math.cos(a), y + r + rr * math.sin(a), z + L / 2 + .002), scl=(1, 1, .4))
    m.add('Cord', 'cord', torus(.05, .003, 24, 5), pos=(0, y + .024, 0), scl=(1, 1, .82))    # Schnur um die Gruppe
    m.add('Cord', 'cord', torus(.009, .0025, 10, 5), pos=(-.006, y + .048, -.004), rot=(70, 30, 0))
    m.add('Cord', 'cord', torus(.009, .0025, 10, 5), pos=(.008, y + .048, -.002), rot=(70, -30, 0))
    turnip_chunk(m, (.066, y + .012, .04), .8, 25)
    leaf(m, (.075, y + .03, .028), 40, .5, 20)
    return m


def WolfFatBar(new):
    m = new('VFP_Ration_WolfFatBar'); R = random.Random(831)
    y = wrap(m, 'leather', .21, .13, 832, stitch=True)
    top = bar(m, 'fat_bar', .15, .055, .032, y, 833)
    bits(m, 'fat_meat', 10, (.13, .045), top, 834, .007)       # Fleischstuecke im Fett
    bits(m, 'frost_bit', 7, (.13, .045), top + .002, 835, .004)
    cord(m, -.035, y, .032, .07); cord(m, .04, y, .032, .07)
    onion_half(m, (.085, y, .05), 30, .8)
    return m


def CloudberryBar(new):
    m = new('VFP_Ration_CloudberryBar'); R = random.Random(841)
    y = wrap(m, 'linen', .21, .14, 842, stripes=True)
    for i, x in enumerate((-.04, .04)):   # zwei knusprige Hafer-Gersten-Riegel nebeneinander
        top = bar(m, 'crisp', .07, .05, .024, y, 843 + i, pos=(x, 0), yaw=8 - i * 14)
        m.add('Crust', 'crisp_dark', jitter(box((.068, .004, .048)), .1, 846 + i), pos=(x, top - .001, 0), rot=(0, 8 - i * 14, 0), flat=True)
        bits(m, 'oat_bit', 8, (.06, .04), top, 850 + i * 9, .004, at=(x, 0))
        for j in range(3): cloudberry(m, (x - .02 + j * .02, top, R.uniform(-.012, .012)), 1.2)
        m.add('Glaze', 'honey_drip', tube([(x - .03, top + .004, -.01), (x, top + .006, .008), (x + .03, top + .004, -.004)], .0025, seg=4, smooth=3))
    return m


def MagecapCube(new):
    m = new('VFP_Ration_MagecapCube'); R = random.Random(851)
    y = leaf_wrap(m, 852)
    for i, (x, z, a) in enumerate([(-.04, .015, 12), (.012, -.018, -8), (.055, .02, 25)]):   # drei leuchtende Wuerfel
        s = .034
        m.add('Cubes', 'mage_cube', jitter(box((s, s, s)), .06, 853 + i), pos=(x, y + s / 2, z), rot=(0, a, 0), flat=True)
        bits(m, 'mage_glow', 4, (s * .8, s * .8), y + s * .55, 860 + i * 5, .0035, at=(x, z))
        m.add('Glaze', 'honey_drip', jitter(dome(s * .45, .005, 10, 3, .002), .1, 880 + i), pos=(x, y + s, z), flat=True)
        magecap(m, (x, y + s + .003, z), .55, R.uniform(-10, 10), a)
    return m


def EmberBerryBar(new):
    m = new('VFP_Ration_EmberBerryBar'); R = random.Random(861)
    y = wrap(m, 'leather', .21, .13, 862, stitch=True)
    top = bar(m, 'ember_bar', .15, .055, .03, y, 863)
    for i in range(5):   # gluehende Risse quer ueber den Riegel
        x = -.06 + i * .03
        m.add('Glow', 'ember_glow', tube([(x, top + .001, -.024), (x + R.uniform(-.008, .008), top + .002, 0), (x + .004, top + .001, .024)], .0022, seg=4, smooth=2))
    vineberries(m, (-.035, top, 0), .7, 864); vineberries(m, (.035, top, .004), .7, 865)
    cord(m, .0, y, .03, .07)
    m.add('Smoke', 'smoke_grey', tube([(-.05, top + .005, -.01), (-.06, top + .03, -.005), (-.045, top + .055, -.012), (-.058, top + .08, -.006)],
                                      [.004, .005, .004, .0015], seg=5, smooth=2))
    return m


def MoosePowerBar(new):
    m = new('VFP_Ration_MoosePowerBar'); R = random.Random(871)
    y = wrap(m, 'leather', .21, .13, 872, stitch=True)
    top = bar(m, 'oat_bar', .16, .06, .034, y, 873)
    bits(m, 'oat_bit', 16, (.15, .055), top, 874, .0045)            # Haferflocken
    bits(m, 'moose_fat', 5, (.14, .05), top + .001, 875, .005)
    lingonberries(m, (-.03, top, 0), 5, .9, 876); lingonberries(m, (.04, top, .005), 5, .9, 877)
    cord(m, -.05, y, .034, .075); cord(m, .055, y, .034, .075)
    # Tannenzweig mit Raureif als Deko (rechts vorne)
    m.add('Fir', 'fir_frost', tube([(.05, y + .004, .058), (.095, y + .005, .04)], .002, seg=3))
    for i in range(9):
        t = i / 8; px, pz = .05 + .045 * t, .058 - .018 * t
        for sgn in (-1, 1):
            m.add('Fir', 'fir_frost' if i % 3 else 'frost_bit', cone(.0018, .014, 4), pos=(px, y + .005, pz), rot=(0, 20, sgn * 75))
    return m


ALL = [BerryBite, RangerJerky, BogSausageBite, WolfFatBar, CloudberryBar, MagecapCube, EmberBerryBar, MoosePowerBar]
