"""Weihnachtsgerichte (ab 2.3.1), nach den gemalten Bildern in Konzept/Gerichte/Weihnachten.
Wird von make_foods.py geladen. Ursprung Mitte unten, Y oben, vorne = +Z."""
import math, random
import numpy as np
from meshlib import *
from foods_v2 import onion_half, cloudberry, raspberry, carved_board

MATS = {
    'birch': ((0.92, 0.86, 0.76), (0, 0, 0)), 'birch_in': ((0.66, 0.48, 0.30), (0, 0, 0)), 'birch_dark': ((0.26, 0.20, 0.16), (0, 0, 0)),
    'yule_cord': ((0.66, 0.10, 0.11), (0, 0, 0)), 'fir': ((0.20, 0.36, 0.17), (0, 0, 0)), 'fir_stem': ((0.36, 0.23, 0.13), (0, 0, 0)),
    'beechnut': ((0.40, 0.20, 0.10), (0, 0, 0)), 'caramel': ((0.88, 0.50, 0.12), (0.10, 0.05, 0)),
    'ginger': ((0.52, 0.26, 0.09), (0, 0, 0)), 'ginger_ram': ((0.62, 0.32, 0.11), (0.02, 0.01, 0)), 'ginger_edge': ((0.70, 0.36, 0.11), (0.04, 0.02, 0)), 'icing': ((0.95, 0.91, 0.82), (0.03, 0.03, 0.03)),
    'hen_skin': ((0.74, 0.37, 0.12), (0.03, 0.01, 0)), 'hen_dark': ((0.48, 0.20, 0.07), (0, 0, 0)), 'hen_bone': ((0.88, 0.74, 0.52), (0, 0, 0)),
    'hen_cavity': ((0.24, 0.10, 0.05), (0, 0, 0)), 'bread_cube': ((0.84, 0.62, 0.34), (0, 0, 0)), 'steam_warm': ((0.70, 0.66, 0.60), (0.03, 0.03, 0.03)),
}


def fir_twig(m, a, b, n=16, ln=.026):
    """Tannenzweig von a nach b, Nadeln rundum schraeg nach vorne."""
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a)
    u = np.cross(d, (0, 1, 0)); u /= np.linalg.norm(u); v = np.cross(u, d)
    m.add('FirStem', 'fir_stem', tube([a, b], [.0032, .0018], seg=5))
    for i in range(n):
        t = .12 + .88 * i / (n - 1); p = a + (b - a) * t; l = ln * (1.05 - .55 * t)
        for k in range(4):
            w = math.radians(90 * k + 45 * (i % 2)); q = d * .75 + u * math.cos(w) + v * math.sin(w) * .55
            m.add('Fir', 'fir', tube([p, p + q / np.linalg.norm(q) * l], [.0030, .0010], seg=3))


def steam(m, base, h, seed):
    x, y, z = base
    pts = [(x + .016 * math.sin(t * 7 + seed), y + h * t, z + .010 * math.cos(t * 5 + seed)) for t in np.linspace(0, 1, 8)]
    m.add('Steam', 'steam_warm', tube(pts, [.003, .0045, .005, .005, .0045, .0035, .002, .001], seg=5, smooth=2))


def cord(m, p, r, n, w=.0062, rot=None):
    """Mehrere Wicklungen roter Wollkordel um Achse rot (Matrix, +Y = Achse)."""
    for i in range(n):
        off = rot @ np.array([0, (i - (n - 1) / 2) * w * 1.8, 0])
        m.add('Cord', 'yule_cord', torus(r, w, 22, 6), pos=tuple(np.array(p) + off), rot=rot)


def nut(m, pos, rot, k=1.0, seed=0):
    """Dreikantige Bucheckern mit Karamellkruste."""
    Rm = rotm(*rot); P = lambda x, y, z: tuple(np.array(pos) + Rm @ np.array([x, y, z]) * k)
    m.add('Nuts', 'beechnut', lathe([(0, -.018 * k), (.017 * k, -.010 * k), (.019 * k, .002 * k), (0, .027 * k)], 3), pos=pos, rot=Rm, flat=True)
    m.add('Caramel', 'caramel', jitter(sphere(.0165 * k, 7, 5), .25, seed), pos=P(0, -.010, 0), rot=Rm, scl=(1, .62, 1), flat=True)
    m.add('Caramel', 'caramel', jitter(sphere(.008 * k, 6, 4), .3, seed + 7), pos=P(.004, .010, .006), rot=Rm, flat=True)


def RoastedBeechnuts(new):
    """W1: liegende Tuete aus Birkenrinde, rote Kordel, Tannenzweig, karamellisierte Bucheckern und Himbeeren."""
    m = new('RoastedBeechnuts'); R = random.Random(1601)
    L, r = .33, .098
    d = np.array([-.88, .275, .38]); d /= np.linalg.norm(d); Rm = look_rot(d)
    tip = np.array([.185, .012, -.060])
    P = lambda x, y, z: tuple(tip + Rm @ np.array([x, y, z]))
    rad = lambda y: r * (.04 + .96 * y / L)
    m.add('Bag', 'birch', jitter(lathe([(0, 0), (rad(.02), .02), (rad(L * .5), L * .5), (r, L), None, (r, L), (r * .94, L + .002), None, (r * .94, L + .002), (r * .60, L * .62), (0, L * .60)], 20), .012, 3), pos=tuple(tip), rot=Rm, flat=True)
    m.add('BagRim', 'birch_in', torus(r * .965, .0052, 22, 5), pos=P(0, L, 0), rot=Rm)
    seam = [P(rad(y) * 1.02 * math.cos(1.2 + y * 3), y, rad(y) * 1.02 * math.sin(1.2 + y * 3)) for y in np.linspace(.03, L, 8)]
    m.add('Seam', 'birch_in', tube(seam, .0032, seg=4))
    for i in range(70):     # dunkle Rindenflecken quer zur Tuete
        y = R.uniform(.05, L * .97); a = R.uniform(0, 6.28); w = R.uniform(.10, .30) * (.10 / max(rad(y), .03)) * .5
        pts = [P((rad(y) + .0012) * math.cos(a + s * w), y, (rad(y) + .0012) * math.sin(a + s * w)) for s in (-1, 0, 1)]
        m.add('Flecks', 'birch_dark', tube(pts, [.0010, .0028, .0010], seg=4))
    yc = L * .52
    cord(m, P(0, yc, 0), rad(yc) + .004, 3, .0058, Rm)
    # Knoten und Enden vorne
    kn = np.array(P(.62 * (rad(yc) + .008), yc, .78 * (rad(yc) + .008)))
    front = np.array([.05, .012, .068]); kn = np.array(P(0, yc, 0)) + np.array([.018, .012, 1]) / 1.0 * (rad(yc) + .006)
    m.add('Cord', 'yule_cord', jitter(sphere(.0145, 8, 6), .12, 5), pos=tuple(kn))
    for dx in (-.022, .020):
        m.add('Cord', 'yule_cord', tube([tuple(kn), (kn[0] + dx * .6, kn[1] - .028, kn[2] + .012), (kn[0] + dx, max(kn[1] - .062, .008), kn[2] + .016)], .0052, seg=5, smooth=2))
    top = np.array(P(0, yc, 0)) + np.array([0, 1, .55]) / 1.14 * (rad(yc) + .014)
    fir_twig(m, tuple(top + np.array([.050, -.020, .012])), tuple(top + np.array([-.070, .040, .012])), 15, .028)
    # Inhalt: Nuesse und Himbeeren quellen aus der Oeffnung
    m.add('NutBase', 'beechnut', jitter(dome(r * .90, .022, 14, 4, .004), .06, 8), pos=P(0, L * .90, 0), rot=Rm, flat=True)
    spots = [(0, 0)] + [(.042, i * 60 + 10) for i in range(6)] + [(.072, i * 36) for i in range(10)]
    for i, (rr, a) in enumerate(spots):
        x, z = rr * math.cos(math.radians(a)), rr * math.sin(math.radians(a)); h = L * .985 + .016 * (1 - rr / .08)
        if i in (3, 6, 9, 14): raspberry(m, P(x, h, z), 1.15)
        else: nut(m, P(x, h, z), (R.uniform(-60, 60), R.uniform(0, 360), R.uniform(-60, 60)), 1.0, 20 + i)
    for i, (x, z, a) in enumerate(((-.140, .125, 20), (-.090, .140, 150), (-.150, .172, 260))):
        nut(m, (x, .019, z), (78, a, 10), 1.12, 60 + i)
    mouth = P(0, L, 0); steam(m, (mouth[0], mouth[1] + .070, mouth[2]), .11, 2)
    return m


def plate(pts, t):
    """Flacher Koerper aus einem Umriss (x,z), Dicke t, oben leicht abgerundet; Faecher um die Mitte."""
    n = len(pts); V, F = [], []
    for (k, y) in ((.97, 0), (1.0, t * .30), (1.0, t * .72), (.93, t)):
        V += [(p[0] * k, y, p[1] * k) for p in pts]
    for lv in range(3):
        for i in range(n):
            j = (i + 1) % n; a, b, c, d = lv * n + i, lv * n + j, (lv + 1) * n + i, (lv + 1) * n + j
            F += [(a, d, b), (a, c, d)]
    b0 = len(V); V += [(0, 0, 0), (0, t, 0)]
    for i in range(n):
        j = (i + 1) % n; F += [(b0, i, j), (b0 + 1, 3 * n + j, 3 * n + i)]
    return np.array(V, float), np.array(F, int)


def star(r, k=.56, n=6): return [((r if i % 2 == 0 else r * k) * math.sin(math.pi * i / n), -(r if i % 2 == 0 else r * k) * math.cos(math.pi * i / n)) for i in range(2 * n)]
def heart(s, n=28): return [(s * math.sin(t) ** 3, -s / 16 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
def ellipse(a, b, n=20): return [(a * math.cos(t), b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def HoneyGingerbread(new):
    """W2: rundes Brett mit Flechtband, Lebkuchen als Herzen, Sterne und Julbock mit weissem Guss, Moltebeeren, Tannenzweig."""
    m = new('HoneyGingerbread'); T = .024
    m.add('Board', 'bowl_wood', jitter(cyl(.205, .032, 30), .02, 4), flat=True)
    y0 = .032
    for ph in (0, math.pi):     # Flechtband auf dem Rand
        pts = [((.183 + .010 * math.sin(a * 14 + ph)) * math.cos(a), y0 + .0015 + .0016 * math.cos(a * 14 + ph), (.183 + .010 * math.sin(a * 14 + ph)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 99)]
        m.add('Knot', 'bun2', tube(pts, .0036, seg=3, caps=False))
    for rr in (.168, .198): m.add('KnotLine', 'bowl_carve', torus(rr, .0022, 40, 3), pos=(0, y0, 0))

    def cookie(shapes, pos, rot):
        par = (pos, rot)
        for pts, off in shapes:
            m.add('Cookies', 'ginger', plate(pts, T), pos=(off[0], 0, off[1]), parent=par, flat=True)
            ring = [(p[0] * .965 + off[0], T * .80, p[1] * .965 + off[1]) for p in pts]; ring.append(ring[0])
            if len(shapes) == 1: m.add('Glaze', 'ginger_edge', tube(ring, .0042, seg=5, caps=False), parent=par)
        def ice(pts, w=.0026, close=False):
            q = [(p[0], T + .0012, p[1]) for p in pts]
            if close: q.append(q[0])
            m.add('Icing', 'icing', tube(q, w, seg=3), parent=par)
        def dot(x, z, k=.0034): m.add('Icing', 'icing', sphere(k, 6, 4), pos=(x, T + .001, z), scl=(1, .6, 1), parent=par)
        return ice, dot

    def star_cookie(r, pos, rot):
        ice, dot = cookie([(star(r), (0, 0))], pos, rot)
        for i in range(6):
            a = math.pi * i / 3; s, c = math.sin(a), -math.cos(a); e = r * .74
            ice([(0, 0), (s * e, c * e)])
            for sgn in (-1, 1):
                b = a + sgn * .55; f = r * .42; ice([(s * f, c * f), (s * f + math.sin(b) * r * .22, c * f - math.cos(b) * r * .22)], .0022)
            dot(r * .46 * math.sin(a + math.pi / 6), -r * .46 * math.cos(a + math.pi / 6))

    def heart_cookie(s, pos, rot):
        ice, dot = cookie([(heart(s), (0, 0))], pos, rot)
        ice([(p[0] * .76, p[1] * .76) for p in heart(s)], .0026, True)
        ice([(0, s * .52), (0, -s * .22)], .0022)
        for z in (.26, .02): 
            for g in (-1, 1): ice([(0, s * z), (g * s * .24, s * (z - .24))], .0022)
        for g in (-1, 1): dot(g * s * .42, -s * .38); dot(g * s * .38, s * .06)

    heart_cookie(.066, (-.070, y0 + .020, -.085), (18, 22, 4))
    star_cookie(.078, (.062, y0 + .026, -.092), (20, 8, -3))
    star_cookie(.074, (-.112, y0 + .010, .010), (8, 14, 6))
    heart_cookie(.064, (.116, y0 + .012, .004), (10, -16, -7))
    star_cookie(.060, (.000, y0, -.020), (0, 20, 0))      # unten im Stapel
    # Julbock obenauf (Kopf nach links)
    par = ((-.002, y0 + .030, .018), (24, 0, 0))
    B = lambda pts, x, z: m.add('Ram', 'ginger_ram', plate(pts, T), pos=(x, 0, z), parent=par, flat=True)
    box2 = lambda a, b: [(-a, -b), (a * .4, -b), (a, -b), (a, b * .3), (a, b), (-a * .4, b), (-a, b), (-a, -b * .3)]
    B(ellipse(.054, .030), .006, 0); B(ellipse(.026, .032), -.034, -.018); B(ellipse(.036, .031), -.036, -.048); B(ellipse(.017, .012), -.066, -.034)
    for x in (-.034, -.012, .026, .046): B(box2(.0085, .026), x, .040)
    B(ellipse(.012, .010), .060, -.014)
    ty = T + .0012
    I = lambda pts, w=.0026: m.add('Icing', 'icing', tube([(p[0], ty, p[1]) for p in pts], w, seg=4, smooth=2), parent=par)
    I([(-.032 + (.003 + .0034 * t) * math.cos(t + 1.2), -.048 + (.003 + .0034 * t) * math.sin(t + 1.2)) for t in np.linspace(0, 7.4, 16)], .0036)   # Horn
    I([(-.034, -.014), (-.030, .012), (-.034, .056)]); I([(-.018, .020), (.010, .024), (.036, .018), (.046, .056)])
    I([(-.020, -.016), (.010, -.022), (.040, -.014), (.050, .004)]); I([(.020 + .009 * math.cos(t) * (1 - t / 9), .002 + .009 * math.sin(t) * (1 - t / 9)) for t in np.linspace(0, 6.5, 10)])
    for (x, z) in ((-.008, .000), (.000, -.010), (-.002, .012), (.038, .004), (-.066, -.036), (-.012, .050), (.026, .050)):
        m.add('Icing', 'icing', sphere(.0032, 6, 4), pos=(x, T + .001, z), scl=(1, .6, 1), parent=par)
    for (x, z, k) in ((.040, .108, 1.75), (.072, .092, 1.75), (.062, .126, 1.70)): cloudberry(m, (x, y0 + .004, z), k)
    fir_twig(m, (.086, y0 + .012, .092), (.180, y0 + .016, .046), 15, .026)
    return m


def YuleChicken(new):
    """W3: ganzes gebratenes Huhn mit Moltebeeren-Zwiebel-Fuellung, Keulen mit roter Kordel, ovale Platte mit Flechtband."""
    m = new('YuleChicken'); R = random.Random(1801)
    A, C = .235, .165; y0 = .030
    m.add('Board', 'bowl_wood', jitter(cyl(1, .030, 30), .02, 6), scl=(A, 1, C), flat=True)
    for ph in (0, math.pi):
        pts = [((.91 + .045 * math.sin(a * 16 + ph)) * A * math.cos(a), y0 + .0015 + .0016 * math.cos(a * 16 + ph), (.91 + .045 * math.sin(a * 16 + ph)) * C * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 113)]
        m.add('Knot', 'bun2', tube(pts, .0036, seg=3, caps=False))
    m.add('KnotLine', 'bowl_carve', torus(1, .010, 40, 3), pos=(0, y0, 0), scl=(A * .84, .25, C * .84))
    yaw = 18; Rm = rotm(0, yaw, 0)
    P = lambda x, y, z: tuple(Rm @ np.array([x, 0, z]) + np.array([.015, y0 + y, -.022]))
    # Rumpf: vorne (links) die Oeffnung, hinten (rechts) die Keulen
    m.add('Hen', 'hen_skin', jitter(sphere(1, 20, 13), .025, 11), pos=P(0, .072, 0), rot=(0, yaw, 6), scl=(.126, .076, .098))
    m.add('Hen', 'hen_skin', jitter(sphere(1, 16, 10), .03, 12), pos=P(-.030, .088, 0), rot=(0, yaw, 0), scl=(.086, .062, .078))   # Brust
    for s in (-1, 1):       # Keulen: dick am Rumpf, Knochen nach oben hinten gebunden
        a, b = np.array(P(.030, .062, s * .076)), np.array(P(.128, .128, s * .020)); mid = a + (b - a) * .45
        m.add('Hen', 'hen_skin', tube([a - (b - a) * .18, a, mid, a + (b - a) * .80, b], [.020, .040, .037, .021, .013], seg=12, smooth=3))
        e = b + (b - a) * .26
        m.add('Bones', 'hen_bone', tube([b, e], [.0085, .0085], seg=8)); m.add('Bones', 'hen_bone', sphere(.0125, 8, 6), pos=tuple(e))
        w0, w1, w2 = P(-.050, .078, s * .078), P(.000, .052, s * .102), P(.044, .040, s * .094)   # Fluegel
        m.add('Hen', 'hen_skin', tube([w0, w1, w2], [.021, .021, .010], seg=9, smooth=3))
    ax = np.array(P(1, 0, 0)) - np.array(P(0, 0, 0)); ax = ax * .83 + np.array([0, .56, 0]); K = look_rot(ax)
    kn = np.array(P(.124, .128, 0))
    for i in range(3):
        o = K @ np.array([0, (i - 1) * .0105, 0]); m.add('Cord', 'yule_cord', torus(1, .16, 20, 6), pos=tuple(kn + o), rot=K, scl=(.034, .036, .034))
    f = kn + np.array([.008, .004, .036]); m.add('Cord', 'yule_cord', jitter(sphere(.012, 8, 6), .1, 3), pos=tuple(f))
    for dx in (-.004, .022): m.add('Cord', 'yule_cord', tube([tuple(f), (f[0] + dx, f[1] - .028, f[2] + .012), (f[0] + dx * 1.3, f[1] - .056, f[2] + .010)], .0048, seg=5, smooth=2))
    # Oeffnung mit Fuellung vorne links
    n = np.array([-.80, .10, .60]); n /= np.linalg.norm(n); Q = look_rot(n); c = np.array(P(-.082, .066, .038))
    m.add('Cavity', 'hen_cavity', cyl(1, .006, 18), pos=tuple(c + n * .012), rot=Q, scl=(.050, 1, .046))
    m.add('CavityRim', 'hen_skin', jitter(torus(1, .13, 18, 6), .10, 9), pos=tuple(c + n * .012), rot=Q, scl=(.050, .060, .046))
    for i in range(17):
        a = i * 2.4; rr = .036 * math.sqrt((i + .5) / 17); p = c + n * (.026 + .010 * (1 - rr / .036)) + Q @ np.array([rr * math.cos(a), 0, rr * math.sin(a)])
        if i % 3 == 0: m.add('Cloudberries', 'cloudberry2', jitter(sphere(.0125, 7, 5), .2, i), pos=tuple(p), flat=True)
        else: m.add('Stuffing', 'bread_cube' if i % 3 == 1 else 'onion_roast2', jitter(box((.016, .015, .016)), .1, 30 + i), pos=tuple(p), rot=(R.uniform(0, 90), R.uniform(0, 90), 0), flat=True)
    for i in range(9):      # herausgefallene Fuellung
        x, z = -.150 + R.uniform(-.018, .036), .062 + R.uniform(-.016, .034)
        if i % 3 == 0: cloudberry(m, (x, y0 + .003, z), 1.2)
        else: m.add('Stuffing', 'bread_cube', jitter(box((.017, .015, .017)), .1, 50 + i), pos=(x, y0 + .009, z), rot=(0, R.uniform(0, 90), R.uniform(-15, 15)), flat=True)
    for (x, z, yw, k) in ((-.172, -.030, -50, .72), (.050, .112, 8, .78), (.112, .096, 24, .72), (.188, .010, 60, .66)): onion_half(m, (x, y0, z), yw, k)
    for (x, z) in ((-.030, .124), (.008, .132), (.150, .068), (.176, .044), (-.190, .006), (.084, .126)): cloudberry(m, (x, y0 + .003, z), 1.5)
    fir_twig(m, (-.100, y0 + .014, -.070), (-.196, y0 + .034, -.092), 14, .026)
    fir_twig(m, (.118, y0 + .012, .062), (.204, y0 + .030, .078), 13, .024)
    for i in range(16):     # Kraeuter auf der Haut
        x, z = R.uniform(-.075, .040), R.uniform(-.035, .045); h = .088 + .060 * math.sqrt(max(0, 1 - ((x + .030) / .080) ** 2 - (z / .070) ** 2))
        if h > .118: m.add('Herbs', 'fir', box((.010, .0022, .0035)), pos=P(x, h + .001, z), rot=(0, R.uniform(0, 180), 0))
    s = P(-.030, .152, 0); steam(m, s, .10, 1)
    return m


DISHES = {f.__name__: f for f in (RoastedBeechnuts, HoneyGingerbread, YuleChicken)}
