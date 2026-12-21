"""Meeresküche / Seefahrer-Proviant (ab 2.2.3), nach den gemalten Bildern in Konzept/Gerichte/Meer.
Wird von make_foods.py geladen. Ursprung Mitte unten, Y oben, vorne = +Z. Nur die Rebenbeeren leuchten leicht."""
import math, random
import numpy as np
from meshlib import *
from foods_v2 import onion_half, cloudberry

MATS = {
    'drift': ((0.62, 0.58, 0.52), (0, 0, 0)), 'drift_dark': ((0.36, 0.33, 0.30), (0, 0, 0)), 'drift_char': ((0.17, 0.15, 0.14), (0, 0, 0)),
    'copper': ((0.66, 0.36, 0.20), (0, 0, 0)), 'copper_rivet': ((0.42, 0.22, 0.12), (0, 0, 0)), 'rope': ((0.78, 0.66, 0.46), (0, 0, 0)),
    'salt_meat': ((0.52, 0.10, 0.10), (0, 0, 0)), 'salt_fat': ((0.80, 0.52, 0.46), (0, 0, 0)), 'salt': ((0.94, 0.93, 0.90), (0.02, 0.02, 0.02)),
    'sea_spice': ((0.30, 0.52, 0.42), (0, 0, 0)), 'honey_sea': ((0.88, 0.58, 0.16), (0.10, 0.05, 0)),
    'scale_teal': ((0.44, 0.66, 0.62), (0.02, 0.04, 0.04)), 'scale_rib': ((0.30, 0.48, 0.46), (0, 0, 0)), 'scale_pearl': ((0.80, 0.88, 0.86), (0.04, 0.05, 0.05)),
    'serpent_meat': ((0.86, 0.58, 0.44), (0, 0, 0)), 'serpent_grill': ((0.32, 0.16, 0.09), (0, 0, 0)), 'skewer': ((0.62, 0.42, 0.24), (0, 0, 0)),
    'biscuit': ((0.80, 0.56, 0.30), (0, 0, 0)), 'biscuit_side': ((0.66, 0.42, 0.20), (0, 0, 0)), 'biscuit_hole': ((0.36, 0.20, 0.10), (0, 0, 0)),
    'sailcloth': ((0.78, 0.70, 0.54), (0, 0, 0)), 'sail_stitch': ((0.30, 0.38, 0.42), (0, 0, 0)), 'berry_leaf': ((0.36, 0.42, 0.18), (0, 0, 0)),
    'bonemaw_crust': ((0.25, 0.18, 0.15), (0, 0, 0)), 'bonemaw_ridge': ((0.86, 0.80, 0.70), (0, 0, 0)), 'bonemaw_cut': ((0.60, 0.20, 0.20), (0, 0, 0)),
    'bonemaw_rim': ((0.36, 0.12, 0.10), (0, 0, 0)), 'vine_glow': ((0.78, 0.12, 0.14), (0.38, 0.04, 0.04)), 'vine_stem': ((0.30, 0.18, 0.12), (0, 0, 0)),
    'smoke_grey': ((0.62, 0.62, 0.62), (0.03, 0.03, 0.03)),
}


def rope_ring(m, r, y, w=.0055, seg=26, scl=(1, 1, 1), part='Rope'):
    """Gedrehtes Seil: zwei umeinander laufende Straenge."""
    for k in range(2):
        pts = [(r * math.cos(t) + w * .5 * math.cos(t * 9 + k * math.pi) * math.cos(t), y + w * .5 * math.sin(t * 9 + k * math.pi), r * math.sin(t) + w * .5 * math.cos(t * 9 + k * math.pi) * math.sin(t))
               for t in np.linspace(0, 2 * math.pi, seg * 3 + 1)]
        m.add(part, 'rope', tube([(p[0] * scl[0], p[1] * scl[1], p[2] * scl[2]) for p in pts], w * .62, seg=5, caps=False))


def SaltMeat(new):
    """M1: Treibholzfass mit Kupferbaendern und Seil, rote Pökelfleischstücke mit Salz, Meeresgewürz und Honig."""
    m = new('SaltMeat'); R = random.Random(1201)
    r, h = .125, .23
    rad = lambda y: float(np.interp(y / h, [0, .5, 1], [r * .90, r * 1.04, r * .92]))
    n = 14
    for i in range(n):          # Dauben einzeln, leicht versetzt
        a = 360 * i / n; ht = h * R.uniform(1.0, 1.06)
        m.add('Staves', 'drift' if i % 3 else 'drift_dark', jitter(box((2 * math.pi * r / n * .94, ht, .016)), .03, 1210 + i),
              pos=(rad(h * .5) * .985 * math.cos(math.radians(a)), ht / 2, rad(h * .5) * .985 * math.sin(math.radians(a))), rot=(0, -a + 90, 0), flat=True)
    m.add('Staves', 'drift_dark', cyl(r * .88, .012, 16), pos=(0, 0, 0))
    ro = rad(h * .5) * .985 + .008      # Aussenseite der Dauben
    for y in (h * .16, h * .78):    # Kupferbaender mit Nieten
        m.add('Bands', 'copper', cyl(ro + .006, .026, 30), pos=(0, y - .013, 0))
        for a in range(0, 360, 60):
            m.add('Rivets', 'copper_rivet', sphere(.0045, 5, 3), pos=((ro + .007) * math.cos(math.radians(a)), y, (ro + .007) * math.sin(math.radians(a))))
    rope_ring(m, ro + .006, h * .52, .0075)
    a = math.radians(70); c, s = math.cos(a), math.sin(a); rr = ro + .012   # Knoten rechts vorne
    m.add('Rope', 'rope', jitter(sphere(.014, 8, 6), .1, 1230), pos=(rr * c, h * .52, rr * s))
    for d in (-1, 1):
        m.add('Rope', 'rope', tube([(rr * c, h * .52, rr * s), ((rr + .012) * c + d * .010 * s, h * .52 - .030, (rr + .012) * s - d * .010 * c), ((rr + .006) * c + d * .016 * s, h * .52 - .060, (rr + .006) * s - d * .016 * c)], .005, seg=5))
    top = h * .93
    m.add('MeatBase', 'bonemaw_rim', jitter(cyl(r * .90, .012, 14), .04, 1240), pos=(0, top - .01, 0))
    for (x, z, yy, rx, ry) in ((-.045, -.030, .020, 18, 20), (.040, -.040, .028, -14, 70), (.000, .045, .032, 12, -30), (-.060, .040, .014, 26, 50), (.065, .035, .016, -20, 10), (.010, -.005, .045, 30, 110)):
        k = R.uniform(.9, 1.15)
        m.add('Meat', 'salt_meat', jitter(box((.060 * k, .040 * k, .048 * k)), .10, int(x * 900 + z * 400) + 1250), pos=(x, top + yy, z), rot=(rx, ry, R.uniform(-15, 15)), flat=True)
        m.add('Fat', 'salt_fat', box((.062 * k, .006, .050 * k)), pos=(x, top + yy + .012 * k, z), rot=(rx, ry, 0))
    for i in range(55):         # Salzkoerner und gruene Gewürzflocken obenauf
        a = R.random() * 6.28; rr = R.uniform(0, r * .85)
        m.add('Salt', 'salt' if i % 4 else 'sea_spice', box((.008, .006, .008)), pos=(rr * math.cos(a), top + .045 + R.uniform(-.012, .025), rr * math.sin(a)), rot=(R.uniform(0, 90), R.uniform(0, 90), 0))
    for (x, z) in ((.010, -.010), (-.040, .030)):
        m.add('Honey', 'honey_sea', box((.030, .003, .022)), pos=(x, top + .062, z), rot=(25, 40, 10))
    return m


def SerpentSkewers(new):
    """M2: grosse blaugruene Seeschlangen-Schuppe als Teller, drei Spiesse mit Fleisch und Zwiebel, Seil an den Griffen."""
    m = new('SerpentSkewers')
    L, W = .42, .26
    m.add('Scale', 'scale_teal', jitter(dome(1, 1, 18, 5, .02), .02, 1301), scl=(L / 2, .035, W / 2), rot=(0, 25, 0), flat=True)
    m.add('Scale', 'scale_pearl', torus(1, .02, 30, 4), pos=(0, .004, 0), scl=(L / 2 * .99, 1, W / 2 * .99), rot=(0, 25, 0))
    Rm = rotm(0, 25, 0)
    P = lambda x, y, z: tuple(Rm @ np.array([x, y, z]))
    m.add('Ribs', 'scale_rib', tube([P(-L * .48, .030, 0), P(L * .48, .030, 0)], .004, seg=4))
    for t in np.linspace(-.38, .38, 9):     # Rippen der Schuppe
        x = t * L; w = W * .5 * math.sqrt(max(0, 1 - (x / (L * .5)) ** 2)) * .85
        for d in (-1, 1): m.add('Ribs', 'scale_rib', tube([P(x, .030, 0), P(x + .03, .024, d * w)], .0025, seg=3))
    y = .045
    for j, z in enumerate((-.055, 0, .055)):  # Spiesse schraeg ueber die Schuppe
        a = 25; Sk = rotm(0, a, 0)
        Q = lambda u, v, w: tuple(Sk @ np.array([u, v, w]) + np.array([0, 0, z]))
        m.add('Skewers', 'skewer', tube([Q(-.150, y, 0), Q(.150, y, 0)], .0045, seg=6))
        m.add('Skewers', 'skewer', jitter(box((.075, .016, .016)), .05, 1310 + j), pos=Q(-.165, y, 0), rot=(0, a, 0), flat=True)
        for k in range(3):     # Seil um den Griff
            m.add('Grip', 'rope', torus(.0115, .0035, 10, 4), pos=Q(-.140 - k * .010, y, 0), rot=(0, a, 90))
        for i, u in enumerate((-.095, -.062, -.029, .004, .037, .070, .103)):
            if i % 2 == 0:
                k = 1.0 + .08 * ((i + j) % 3 - 1)
                m.add('Meat', 'serpent_meat', jitter(box((.034 * k, .032 * k, .036 * k)), .12, 1320 + i + j * 10), pos=Q(u, y + .003, 0), rot=(0, a + 8 * (i - 3), 6), flat=True)
                for g in (-.010, .002, .014):   # Grillstreifen oben
                    m.add('Grill', 'serpent_grill', box((.006, .004, .034 * k)), pos=Q(u + g, y + .003 + .017 * k, 0), rot=(0, a + 30, 0))
                m.add('Honey', 'honey_sea', box((.030 * k, .003, .030 * k)), pos=Q(u, y + .003 + .016 * k, 0), rot=(0, a, 0))
            else:
                m.add('Onions', 'onion_roast2', jitter(cyl(.017, .022, 10), .08, 1340 + i + j * 10), pos=Q(u, y - .010, 0), rot=(90, a + 90, 0))
                m.add('Onions', 'onion_in', torus(.012, .0025, 10, 3), pos=Q(u, y + .002, .012), rot=(0, a, 0))
    return m


def ShipsBiscuit(new):
    """M3: Stapel aus fuenf runden Gerstenzwiebacken mit Loechern, Hanfseil kreuzweise, Segeltuch, Moltebeeren und Honig."""
    m = new('ShipsBiscuit'); R = random.Random(1401)
    m.add('Cloth', 'sailcloth', jitter(box((.29, .008, .28)), .04, 1402), pos=(0, .004, 0), rot=(0, 8, 0), flat=True)
    m.add('Stitch', 'sail_stitch', torus(1, .0022, 4, 3), pos=(0, .009, 0), scl=(.122, 1, .116), rot=(0, 53, 0))
    r, t = .105, .040; y = .009
    for i in range(5):
        k = R.uniform(.97, 1.03); yy = y + t * i
        m.add('Biscuit', 'biscuit_side', jitter(cyl(r * k, t * .92, 18, r * k * .97), .03, 1410 + i), pos=(R.uniform(-.004, .004), yy, R.uniform(-.004, .004)), flat=True)
        m.add('BiscuitTop', 'biscuit', jitter(dome(r * k * .98, .007, 16, 2, .002), .03, 1420 + i), pos=(0, yy + t * .90, 0), flat=True)
        for j in range(14):    # Loecher am Rand der Zwiebacke (sichtbar)
            a = math.radians(360 * j / 14 + i * 13)
            m.add('Holes', 'biscuit_hole', sphere(.0042, 5, 3), pos=(r * k * .985 * math.cos(a), yy + t * .45, r * k * .985 * math.sin(a)), scl=(1, .7, 1))
    ytop = y + t * 5 + .004
    for (x, z) in ((-.050, -.030), (.000, .040), (.050, -.025), (-.030, .060), (.040, .055), (.000, -.060)):
        m.add('Holes', 'biscuit_hole', sphere(.0042, 5, 3), pos=(x, ytop - .001, z), scl=(1, .5, 1))
    for a in (90, 0):          # Seil kreuzweise ueber den Stapel
        Sk = rotm(0, a, 0)
        pts = [(-r - .004, y + .010, 0), (-r - .005, ytop * .5, 0), (-r - .003, ytop - .004, 0), (-r * .6, ytop + .003, 0), (0, ytop + .006, 0),
               (r * .6, ytop + .003, 0), (r + .003, ytop - .004, 0), (r + .005, ytop * .5, 0), (r + .004, y + .010, 0)]
        m.add('Rope', 'rope', tube([tuple(Sk @ np.array(p)) for p in pts], .0080, seg=6, smooth=2))
    m.add('Rope', 'rope', jitter(sphere(.017, 8, 6), .12, 1430), pos=(0, ytop + .015, 0), scl=(1, .8, 1))
    for d in ((1, .3), (-.4, 1)):
        m.add('Rope', 'rope', tube([(0, ytop + .018, 0), (.030 * d[0], ytop + .030, .030 * d[1]), (.050 * d[0], ytop + .022, .050 * d[1])], .0055, seg=5, smooth=1))
    for (x, z, k) in ((-.045, -.035, 1.45), (-.020, -.060, 1.30), (-.070, -.010, 1.20)): cloudberry(m, (x, ytop, z), k)
    for (x, z, w) in ((-.060, -.065, 30), (-.085, -.040, -40)):
        m.add('Leaves', 'berry_leaf', jitter(dome(.022, .004, 7, 2, .002), .1, int(w * 10) + 2000), pos=(x, ytop + .002, z), scl=(1, 1, .55), rot=(0, w, 0), flat=True)
    m.add('Honey', 'honey_sea', sphere(.010, 8, 5), pos=(-.020, ytop + .006, -.010), scl=(1, .55, 1))
    return m


def BonemawRoast(new):
    """M4: dunkler Knochenschlund-Braten mit rissiger Kruste, Knochengraten und Anschnitt, auf verkohltem Treibholz,
    leicht gluehende Rebenbeeren, Meeresgewürz und Rauch."""
    m = new('BonemawRoast'); R = random.Random(1501)
    m.add('Board', 'drift_char', jitter(box((.38, .032, .22)), .05, 1502), pos=(0, .016, 0), rot=(0, -12, 0), flat=True)
    for i in range(6):        # Maserung / Risse im Brett
        x = -.18 + i * .07
        m.add('BoardGrain', 'drift_dark', tube([tuple(rotm(0, -12, 0) @ np.array([x + R.uniform(-.01, .01), .033, -.095])), tuple(rotm(0, -12, 0) @ np.array([x + R.uniform(-.03, .03), .033, .095]))], .0025, seg=3))
    y = .032; Rm = rotm(0, -12, 0)
    P = lambda x, yy, z: tuple(Rm @ np.array([x, yy, z]) + np.array([0, y, 0]))
    # Bratenstueck liegend: links flach angeschnitten (rosa Schnitt), nach rechts schmaler
    L, RH, RZ = .27, .062, .078
    prof = [(0, 0), (.92, 0), (1.0, .10), (1.0, .40), (.92, .62), (.72, .82), (.40, .95), (0, 1.0)]
    m.add('Roast', 'bonemaw_crust', jitter(lathe(prof, 16), .035, 1510), scl=(RH, L, RZ), rot=(0, -12, -90), pos=P(-.140, .052, -.010), flat=True)
    m.add('Cut', 'bonemaw_cut', jitter(cyl(.92, .004, 16), .02, 1511), scl=(RH, 1, RZ), rot=(0, -12, 90), pos=P(-.141, .052, -.010), flat=True)
    m.add('Cut', 'bonemaw_rim', torus(.90, .06, 16, 3), scl=(RH, RH, RZ), rot=(0, -12, 90), pos=P(-.143, .052, -.010))
    for i in range(5):        # Fasern im Anschnitt
        v = -.040 + i * .020
        m.add('Cut', 'bonemaw_rim', box((.002, .003, .050 * math.sqrt(max(0, 1 - (v / .056) ** 2)))), pos=P(-.1445, .052 + v * .9, -.010), rot=(0, -12, 0))
    for i in range(4):        # helle Knochengraten auf dem Ruecken
        x = -.095 + i * .055
        m.add('Ridges', 'bonemaw_ridge', jitter(cone(.022, .046, 6), .1, 1520 + i), pos=P(x, .105 - max(0, x + .02) * .35, -.010), rot=(-15, -12, 28), scl=(1.4, 1, .55), flat=True)
    for i in range(26):       # Meeresgewürz obenauf
        u = R.uniform(-.13, .09); v = R.uniform(-.04, .02); f = float(np.interp((u + .140) / L, [0, .40, .62, .82, .95], [1, 1, .92, .72, .40]))
        m.add('Spice', 'sea_spice', box((.007, .004, .007)), pos=P(u, .052 + RH * f * math.sqrt(max(0, 1 - ((v + .010) / (RZ * f)) ** 2)) + .001, v), rot=(R.uniform(0, 90), R.uniform(0, 90), 0))
    base = P(.120, .0, .075)
    m.add('Vines', 'vine_stem', tube([base, (base[0] + .035, base[1] + .045, base[2] - .030), (base[0] + .060, base[1] + .055, base[2] - .055)], .0030, seg=4, smooth=1))
    for i in range(9):        # Rebenbeeren-Traube, leicht gluehend
        a = i * 2.4; rr = .012 + .007 * (i % 3)
        m.add('Vineberries', 'vine_glow', sphere(.0140, 9, 6), pos=(base[0] + rr * math.cos(a) + .010, base[1] + .014 + (i % 2) * .010, base[2] + rr * math.sin(a)))
    pts = [(-.030 + .018 * math.sin(t * 6), y + .135 + .14 * t, -.030 + .010 * math.cos(t * 5)) for t in np.linspace(0, 1, 9)]
    m.add('Smoke', 'smoke_grey', tube(pts, [.004, .006, .007, .007, .0065, .006, .005, .003, .0012], seg=5, smooth=1))
    return m


DISHES = {f.__name__: f for f in (SaltMeat, SerpentSkewers, ShipsBiscuit, BonemawRoast)}
