"""Eitr-Gerichte fuer die fruehen Biome (ab 2.1.1), nach den gemalten Bildern in Konzept/Gerichte/Eitr.
Wird von make_foods.py geladen. Ursprung Mitte unten, Y oben, vorne = +Z. Nur das Essen leuchtet, die Gefaesse bleiben matt."""
import math, random
import numpy as np
from meshlib import *
from foods_v2 import fill, dandelion, leaf, thistle, turnip_chunk, ice_crystal, cloudberry, grains

MATS = {
    'birch': ((0.80, 0.70, 0.54), (0, 0, 0)), 'birch_bark': ((0.20, 0.14, 0.10), (0, 0, 0)), 'birch_rim': ((0.74, 0.54, 0.32), (0, 0, 0)),
    'dew_broth': ((0.62, 0.62, 0.16), (0.22, 0.22, 0.03)), 'dew_glow': ((1.0, 0.86, 0.34), (0.75, 0.55, 0.12)), 'dew_drop': ((0.88, 0.96, 0.66), (0.35, 0.40, 0.18)),
    'cap_red': ((0.66, 0.12, 0.08), (0, 0, 0)), 'cap_spot': ((0.92, 0.84, 0.70), (0, 0, 0)), 'mush_stem': ((0.86, 0.76, 0.58), (0, 0, 0)),
    'dark_wood': ((0.24, 0.15, 0.10), (0, 0, 0)), 'dark_rim': ((0.40, 0.25, 0.16), (0, 0, 0)), 'dark_cut': ((0.10, 0.06, 0.04), (0, 0, 0)),
    'seer_brew': ((0.05, 0.14, 0.42), (0.02, 0.10, 0.34)), 'seer_glow': ((0.30, 0.75, 1.0), (0.18, 0.60, 0.95)), 'seer_violet': ((0.46, 0.36, 0.95), (0.22, 0.14, 0.60)),
    'eyeball': ((0.80, 0.70, 0.58), (0, 0, 0)), 'eye_iris': ((0.92, 0.64, 0.10), (0.35, 0.20, 0.02)), 'eye_slit': ((0.03, 0.02, 0.02), (0, 0, 0)),
    'steam_blue': ((0.40, 0.66, 0.82), (0.08, 0.20, 0.28)), 'steam_violet': ((0.56, 0.36, 0.78), (0.18, 0.08, 0.30)),
    'wisp_soup': ((0.36, 0.62, 0.06), (0.16, 0.36, 0.02)), 'wisp_glow': ((0.66, 1.0, 0.16), (0.45, 0.85, 0.08)),
    'grey_stone': ((0.44, 0.48, 0.53), (0, 0, 0)), 'snow_rim': ((0.82, 0.89, 0.95), (0.04, 0.06, 0.09)), 'stone_rune': ((0.40, 0.80, 1.0), (0.20, 0.60, 0.90)),
    'moon_ice': ((0.74, 0.83, 0.96), (0.12, 0.17, 0.26)), 'moon_swirl': ((0.42, 0.18, 0.56), (0.05, 0.01, 0.08)), 'honey_moon': ((0.92, 0.60, 0.12), (0.14, 0.08, 0)),
    'rust_clay': ((0.46, 0.19, 0.11), (0, 0, 0)), 'rust_rim': ((0.56, 0.25, 0.15), (0, 0, 0)), 'zig_paint': ((0.82, 0.64, 0.48), (0, 0, 0)),
    'shaman_orange': ((1.0, 0.56, 0.10), (0.85, 0.36, 0.04)), 'shaman_violet': ((0.52, 0.12, 0.46), (0.26, 0.03, 0.22)),
}


def body(m, mat, rim, r, h, seed, foot=.50, seg=18, y0=0.):
    """Grobe, gehauene Schale mit dickem Rand. Liefert die Hoehe der Fuellung."""
    m.add('Bowl', mat, jitter(lathe([(0, 0), (r * foot, 0), (r * .80, h * .24), (r * .97, h * .62), (r * 1.02, h * .92), (r * .86, h * .92), (r * .80, h * .70), (0, h * .66)], seg), .02, seed), pos=(0, y0, 0), flat=True)
    m.add('Rim', rim, jitter(torus(r * .94, r * .085, seg, 5), .02, seed + 1), pos=(0, y0 + h * .95, 0), scl=(1, .8, 1), flat=True)
    return y0 + h * .86


def wall(r, h, foot=.50, y0=0.):
    """Aussenradius der Schale als Funktion der Hoehe (fuer Verzierungen, die anliegen sollen)."""
    return lambda y: float(np.interp((y - y0) / h, [0, .24, .62, .92], [r * foot, r * .80, r * .97, r * 1.02]))


def pot_wall(r, h):
    return lambda y: float(np.interp(y / h, [0, .18, .42, .66, .78, .92], [r * .55, r * .90, r * 1.04, r * .96, r * .84, r * .98]))


def notches(m, mat, r, y, angles, size=(.0315, .0255, .006)):
    """Kerben quer ueber den Rand: knapp groesser als der Randwulst (Mitte r, y), damit nur ein Streifen zu sehen ist."""
    for a in angles:
        t = math.radians(a)
        m.add('Notches', mat, box(size), pos=(r * math.cos(t), y, r * math.sin(t)), rot=(0, -a, 0))


def marks(m, mat, rad, strokes, w=.0035):
    """Eingeritzte Zeichen: Punktfolgen (Winkel in Grad, Hoehe), dicht auf der Wand rad(y); lange Striche werden unterteilt."""
    for s in strokes:
        P = []
        for (a0, y0), (a1, y1) in zip(s, s[1:]): P += [(a0 + (a1 - a0) * t, y0 + (y1 - y0) * t) for t in (0, .5)]
        P.append(s[-1])
        m.add('Marks', mat, tube([((rad(y) + .0015) * math.cos(math.radians(a)), y, (rad(y) + .0015) * math.sin(math.radians(a))) for a, y in P], w, seg=4))


def band(m, mat, rad, y, n, amp, w):
    """Aufgemaltes Zickzack-Band."""
    marks(m, mat, rad, [[(360 * i / (2 * n), y + (amp if i % 2 else -amp)) for i in range(2 * n + 1)]], w)


def spiral(m, mat, y, r0, r1, turns, w, a0=0., n=22, part='Glow'):
    """Leuchtender Strudel auf der Oberflaeche."""
    pts = []
    for i in range(n):
        t = i / (n - 1); a = a0 + turns * 2 * math.pi * t; r = r0 + (r1 - r0) * t
        pts.append((r * math.cos(a), y, r * math.sin(a)))
    m.add(part, mat, tube(pts, [w * (.5 + .9 * math.sin(math.pi * min(1, .12 + i / n))) for i in range(n)], seg=5))


def wisp(m, mat, x, z, y, h, seed, w=.006):
    pts = [(x + .020 * math.sin(t * 6 + seed), y + h * t, z + .012 * math.cos(t * 5 + seed)) for t in np.linspace(0, 1, 9)]
    m.add('Steam', mat, tube(pts, [w * k for k in (.5, .8, 1, 1, .95, .8, .6, .35, .12)], seg=5))


def red_mushroom(m, pos, k=1.0, yaw=0, tilt=20):
    x, y, z = pos; M = rotm(tilt, yaw, 0); top = M @ np.array([0, .026 * k, 0])
    m.add('Stems', 'mush_stem', cyl(.010 * k, .032 * k, 7, .008 * k), pos=pos, rot=(tilt, yaw, 0))
    p = (x + top[0], y + top[1], z + top[2])
    m.add('Caps', 'cap_red', jitter(dome(.031 * k, .023 * k, 12, 4, .004), .05, int(x * 900)), pos=p, rot=(tilt, yaw, 0), flat=True)
    for a, f in ((20, .5), (140, .55), (260, .5), (80, .12)):
        o = M @ np.array([.031 * k * f * math.cos(math.radians(a)), .023 * k * math.sqrt(max(0, 1 - f * f)), .031 * k * f * math.sin(math.radians(a))])
        m.add('Caps', 'cap_spot', sphere(.0036 * k, 5, 3), pos=(p[0] + o[0], p[1] + o[1], p[2] + o[2]))


def eye(m, pos, k=1.0, yaw=0):
    """Grauzwergauge: Augapfel, Iris und Schlitzpupille, schraeg nach vorn oben gedreht."""
    c = np.array(pos); R = .030 * k; d = rotm(0, yaw, 0) @ np.array([0, .75, .66])
    m.add('Eyes', 'eyeball', sphere(R, 12, 8), pos=pos)
    m.add('Eyes', 'eye_iris', sphere(R * .62, 10, 7), pos=tuple(c + d * R * .50))
    m.add('Eyes', 'eye_slit', box((.0045 * k, .027 * k, .003)), pos=tuple(c + d * R * 1.12), rot=(-49, yaw, 0))


# ---------------------------------------------------------------- die 5 Gerichte
def ElfdewBowl(new):
    """E1: Birkenschale, goldgruener Sud, rote Pilze, Loewenzahn, Honigstrudel, Tautropfen."""
    m = new('ElfdewBowl'); R = random.Random(901)
    h = .145; W = wall(.17, h); y = body(m, 'birch', 'birch_rim', .17, h, 902); fill(m, 'dew_broth', y, .145, 903, 6, .02)
    for i in range(20):      # schwarze Rindenflecken, anliegend
        a = 360 * i / 20 + R.uniform(-7, 7); yy = h * R.uniform(.28, .84); da = R.uniform(4, 10)
        marks(m, 'birch_bark', W, [[(a - da, yy), (a + da * .2, yy + R.uniform(-.006, .006)), (a + da, yy + R.uniform(-.004, .004))]], R.uniform(.0030, .0060))
    spiral(m, 'dew_glow', y + .001, .008, .072, 1.15, .0055, .6)
    for (x, z, k, yaw) in ((-.085, -.030, 1.0, 200), (.030, -.085, 1.25, 20), (.050, .070, 1.0, 70)): red_mushroom(m, (x, y - .006, z), k, yaw, 16)
    for (x, z) in ((.095, -.005), (-.035, .080)): dandelion(m, (x, y + .004, z), 1.35)
    for (x, z, w) in ((-.050, -.085, 40), (.005, .112, -20), (.105, .045, 70)): leaf(m, (x, y + .003, z), w, .8, 6)
    for a in (-75, -50, 150, 175): # Tautropfen auf dem Rand
        m.add('Dew', 'dew_drop', sphere(.0085, 8, 6), pos=(.160 * math.cos(math.radians(a)), h * 1.03, .160 * math.sin(math.radians(a))))
    for i in range(7):
        a = R.random() * 6.28; rr = R.uniform(.05, .13)
        m.add('Dew', 'dew_glow', sphere(.0042, 6, 4), pos=(rr * math.cos(a), y + .001, rr * math.sin(a)), scl=(1, .6, 1))
    return m


def SeeressBrew(new):
    """E2: dunkle Fussschale mit Kerben, blau leuchtender Sud, drei Grauzwergaugen, Disteln, Blaubeeren."""
    m = new('SeeressBrew')
    m.add('Foot', 'dark_wood', jitter(cyl(.050, .050, 10, .040), .04, 911), flat=True)
    h, y0 = .145, .035; W = wall(.17, h, .30, y0); y = body(m, 'dark_wood', 'dark_rim', .17, h, 912, .30, y0=y0)
    fill(m, 'seer_brew', y, .145, 913, 4, .02)
    notches(m, 'dark_cut', .160, y0 + h * .95, range(10, 370, 36))
    for c in (90, 30, 150, 270):     # Y-Runen
        v = y0 + h * .50
        marks(m, 'dark_cut', W, [[(c, v - .038), (c, v - .004)], [(c, v - .004), (c - 14, v + .030)], [(c, v - .004), (c + 14, v + .030)], [(c - 14, v - .020), (c - 14, v + .004)], [(c + 14, v - .020), (c + 14, v + .004)]], .0038)
    spiral(m, 'seer_glow', y + .001, .020, .120, 1.4, .0038, .4); spiral(m, 'seer_violet', y + .001, .015, .110, 1.1, .0034, 3.4)
    for (x, z, k, yaw) in ((-.055, .010, 1.05, -10), (.045, -.062, 1.0, 15), (.028, .072, 1.0, 5)): eye(m, (x, y + .004, z), k, yaw)
    for (x, z) in ((-.025, -.095), (.105, .010), (-.070, .080)): thistle(m, (x, y, z), 1.25)
    for (x, z) in ((-.105, -.035), (.005, -.020), (.022, .012), (.085, .062), (.070, .095)): m.add('Berries', 'blueberry', sphere(.0135, 9, 6), pos=(x, y + .004, z))
    wisp(m, 'steam_blue', .015, -.05, y + .03, .13, 1); wisp(m, 'steam_blue', .055, -.04, y + .03, .11, 3, .005)
    return m


def WispSoup(new):
    """E3: bauchiger dunkler Topf, giftgruene Suppe mit Blasen, Rueben, Distel, Schleimtropfen und zwei Irrlichter."""
    m = new('WispSoup'); r, h = .155, .185; W = pot_wall(r, h)
    m.add('Pot', 'dark_wood', jitter(lathe([(0, 0), (r * .55, 0), (r * .90, h * .18), (r * 1.04, h * .42), (r * .96, h * .66), (r * .84, h * .78), (r * .98, h * .92), (r * .82, h * .92), (0, h * .86)], 18), .02, 921), flat=True)
    m.add('Pot', 'dark_rim', jitter(torus(r * .92, r * .095, 18, 5), .025, 922), pos=(0, h * .94, 0), scl=(1, .85, 1), flat=True)
    y = h * .95; fill(m, 'wisp_soup', y, r * .85, 923, 6, .022)
    notches(m, 'dark_cut', r * .92, h * .94, (-150, 40), (.034, .0295, .007))
    for c in (90, 20, 160, 270):     # gekreuzte Runen auf dem Bauch
        v = h * .40
        marks(m, 'clay_carve', W, [[(c - 11, v - .032), (c + 11, v + .032)], [(c + 11, v - .032), (c - 11, v + .032)], [(c + 24, v - .022), (c + 24, v + .026), (c + 33, v + .010)]], .0032)
    m.add('Glow', 'wisp_glow', torus(r * .80, .0035, 22, 4), pos=(0, y, 0))
    for (x, z, s) in ((-.085, .040, .020), (.005, -.085, .017), (.080, -.050, .013), (-.030, .085, .013), (-.015, .010, .011), (.055, .080, .010), (-.100, -.020, .010)):
        m.add('Bubbles', 'wisp_glow', dome(s, s * .8, 10, 4, .002), pos=(x, y - .001, z))
    for (x, z, k, yaw) in ((-.050, -.045, 1.3, 20), (-.010, .050, 1.2, 60), (.055, .045, 1.0, 10), (.090, .010, .8, 40)): turnip_chunk(m, (x, y + .006, z), k, yaw)
    thistle(m, (.045, y + .002, -.015), 1.4)
    a = math.radians(118); c, s = math.cos(a), math.sin(a)     # Schleim laeuft vorne links ueber den Rand
    m.add('Slime', 'wisp_glow', tube([(.115 * c, y + .004, .115 * s), (.145 * c, h * 1.04, .145 * s), (.166 * c, h * .95, .166 * s), (.166 * c, h * .78, .166 * s), (.170 * c, h * .64, .170 * s)], [.015, .016, .014, .009, .008], seg=7, smooth=2))
    m.add('Slime', 'wisp_glow', sphere(.011, 8, 6), pos=(.170 * c, h * .62, .170 * s), scl=(1, 1.3, 1))
    for (x, yy, z, k) in ((.020, .275, -.030, .0095), (.055, .245, -.010, .0075)): m.add('Wisps', 'wisp_glow', sphere(k, 8, 6), pos=(x, yy, z))
    return m


def MoonfrostIce(new):
    """E4: bereifte Steinschale mit Eiszapfen, drei Eiskugeln mit Beerenstrudel und Honig, Blaubeeren, Eiskristalle."""
    m = new('MoonfrostIce'); R = random.Random(931)
    h = .145; W = wall(.17, h); y = body(m, 'grey_stone', 'snow_rim', .17, h, 932); fill(m, 'moon_ice', y, .145, 933, 8, .03)
    for i in range(13):      # Eiszapfen am Rand
        a = math.radians(360 * i / 13 + R.uniform(-9, 9)); L = R.uniform(.022, .055)
        m.add('Icicles', 'snow_rim', cone(.009, L, 5), pos=(.171 * math.cos(a), h * .93, .171 * math.sin(a)), rot=(180, 0, 0))
    for c in (62, 92, 122, 250, 290):
        v = h * .40
        marks(m, 'stone_rune', W, [[(c - 8, v + .018), (c - 1, v - .008), (c + 2, v + .012), (c + 9, v - .016)]], .0028)
    for n, (x, yy, z, s) in enumerate(((-.062, .028, .030, .062), (.062, .028, .034, .064), (.004, .070, -.045, .068))):
        m.add('Scoops', 'moon_ice', jitter(sphere(s, 14, 9), .05, 940 + n), pos=(x, y + yy, z), flat=True)
        for j in range(3):   # Beerenstrudel als Baender auf der Kugel
            t = math.radians(-35 + j * 32); rr = s * 1.005 * math.cos(t); a0 = R.uniform(-.3, .5)
            m.add('Swirls', 'moon_swirl', tube([(x + rr * math.cos(a0 + i * .34), y + yy + s * math.sin(t) + .005 * math.sin(i * 1.7), z + rr * math.sin(a0 + i * .34)) for i in range(8)], [.002, .004, .005, .004, .005, .004, .003, .001], seg=4))
        m.add('Honey', 'honey_moon', jitter(dome(s * .60, s * .22, 10, 3, .003), .10, 950 + n), pos=(x, y + yy + s * .83, z), flat=True)
        for j in range(4):   # Honig laeuft herunter
            a = math.radians(25 + j * 80 + n * 20); L = R.uniform(.45, .85)
            m.add('Honey', 'honey_moon', tube([(x + s * 1.02 * math.sin(p) * math.cos(a), y + yy + s * 1.02 * math.cos(p), z + s * 1.02 * math.sin(p) * math.sin(a)) for p in np.linspace(.35, .6 + L * .7, 5)], [.007, .007, .006, .005, .006], seg=5))
    for (x, yy, z) in ((-.030, .012, .112), (.008, .014, .115), (.070, .062, -.040), (-.092, .012, .088)): m.add('Berries', 'blueberry', sphere(.0165, 9, 6), pos=(x, y + yy, z))
    for (x, z, k, t) in ((.115, -.065, 1.7, (-12, -14)), (.095, -.090, 1.3, (-20, -6)), (-.120, -.020, 1.3, (0, 20)), (-.100, -.075, 1.5, (-14, 14)), (.045, .120, 1.2, (18, -6)), (.130, .020, 1.1, (4, -22))):
        ice_crystal(m, (x, y + .004, z), k, t)
    return m


def ShamanPorridge(new):
    """E5: rostrote Tonschale mit Zickzack, Gerstengruetze, gluehender Beerenstrudel, Moltebeeren, Disteln, violetter Dampf."""
    m = new('ShamanPorridge')
    m.add('Foot', 'rust_clay', cyl(.085, .012, 16, .080))
    h = .150; W = wall(.17, h, .48); y = body(m, 'rust_clay', 'rust_rim', .17, h, 961, .48); fill(m, 'porridge_gold', y, .145, 962, 12, .028)
    band(m, 'zig_paint', W, h * .52, 12, .012, .0032)
    notches(m, 'dark_cut', .160, h * .95, (-70, 35, 170), (.0315, .0255, .005))
    grains(m, y, .135, 46, 963, 'grain2')
    for i in range(2):
        spiral(m, 'shaman_orange', y + .009, .006, .078, .95, .0085, i * math.pi); spiral(m, 'shaman_violet', y + .008, .012, .092, .95, .0080, i * math.pi + .75)
    m.add('Glow', 'shaman_orange', sphere(.016, 10, 5), pos=(0, y + .008, 0), scl=(1, .5, 1))
    for (x, z) in ((.065, -.085), (.105, -.030), (.060, .085), (-.030, .105), (-.095, .035)): cloudberry(m, (x, y + .008, z), 1.35)
    for (x, z) in ((-.065, -.070), (.100, .035)): thistle(m, (x, y + .008, z), 1.45)
    wisp(m, 'steam_violet', .010, -.015, y + .012, .15, 2, .008)
    return m


DISHES = {f.__name__: f for f in (ElfdewBowl, SeeressBrew, WispSoup, MoonfrostIce, ShamanPorridge)}
