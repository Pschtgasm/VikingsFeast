# -*- coding: utf-8 -*-
"""Runenkessel und Erweiterungen ab 2.0 (Valheim-Stil nach den Konzeptbildern in Konzept/Runenkessel).
Wird von make_models.py eingebunden. Teilenamen wie bisher: B_ immer sichtbar, D_ immer sichtbar (Haengeware),
S1_..S4_ nur auf dieser Kesselstufe, F_Top / F_Fermenting / F_Ready = Gaerzustaende des Gaerfasses.
Der Vanilla-Kessel (Topf), das Feuer und der Dampf kommen weiter aus dem Spiel; das Modell baut sich darum herum."""
import math, random
import numpy as np
from meshlib import *

# ------------------------------------------------------------------ kleine Bausteine
def _frame(d):
    d = np.array(d, float); d /= np.linalg.norm(d)
    ref = np.array([0, 1, 0.]) if abs(d[1]) < .9 else np.array([1, 0, 0.])
    u = np.cross(d, ref); u /= np.linalg.norm(u)
    v = np.cross(d, u)
    return d, u, v

def log(m, part, mat, a, b, r, seed=0, r2=None, seg=11, bumps=4):
    """Rundholz von a nach b mit leicht unregelmaessigem Querschnitt."""
    R = random.Random(seed); r2 = r * .82 if r2 is None else r2
    a = np.array(a, float); b = np.array(b, float); n = bumps + 2
    pts = [a + (b - a) * i / (n - 1) for i in range(n)]
    rad = [(r + (r2 - r) * i / (n - 1)) * R.uniform(.92, 1.08) for i in range(n)]
    m.add(part, mat, tube(pts, rad, seg=seg, smooth=2))

def strands(m, part, mat, a, b, r, turns=3.0, n=2, w=.016, t0=.08, t1=.62):
    """Geflochtene Schnitzbaender (Knotenmuster-Andeutung) um ein Holz."""
    a = np.array(a, float); b = np.array(b, float)
    d, u, v = _frame(b - a); L = np.linalg.norm(b - a)
    for k in range(n):
        ph = 2 * math.pi * k / n; pts = []
        for i in range(41):
            t = t0 + (t1 - t0) * i / 40; ang = ph + turns * 2 * math.pi * (t - t0) / (t1 - t0)
            pts.append(a + d * L * t + (u * math.cos(ang) + v * math.sin(ang)) * r)
        m.add(part, mat, tube(pts, w, seg=4))

def wraps(m, part, mat, center, axis, R, n=3, r=.02, gap=.045):
    c = np.array(center, float); d = np.array(axis, float); d /= np.linalg.norm(d)
    for i in range(n):
        m.add(part, mat, torus(R, r, 16, 5), pos=tuple(c + d * gap * (i - (n - 1) / 2)), rot=look_rot(d))

def chain(m, part, mat, a, b, link=.075, R=.032, r=.011):
    a = np.array(a, float); b = np.array(b, float); d = b - a; L = np.linalg.norm(d)
    n = max(2, int(L / (link * .8)))
    for i in range(n):
        p = a + d * (i + .5) / n
        rot = look_rot(d) @ rotm(0, 90 * (i % 2), 0) @ rotm(90, 0, 0)
        m.add(part, mat, torus(R, r, 10, 4), pos=tuple(p), rot=rot, scl=(1, 1, 1.55))

def jar(m, part, pos, h=.26, r=.1, mat='clay', lid=True):
    prof = [(0, 0), (r * .7, 0), (r, h * .3), (r * 1.02, h * .55), (r * .78, h * .85), (r * .55, h * .92), (r * .6, h), (r * .45, h), (0, h * .96)]
    m.add(part, mat, lathe(prof, 18), pos=pos)
    m.add(part, 'wood_dark', torus(r * .7, .012, 12, 4), pos=(pos[0], pos[1] + h * .55, pos[2]))
    if lid: m.add(part, 'cloth', dome(r * .62, r * .25, 9, 3), pos=(pos[0], pos[1] + h, pos[2]))

def mug(m, part, pos, foam=True):
    x, y, z = pos
    m.add(part, 'wood', lathe([(0, 0), (.085, 0), (.09, .2), (.075, .2), (.075, .02), (0, .02)], 10), pos=pos)
    for yy in (.04, .16): m.add(part, 'iron', torus(.09, .01, 12, 4), pos=(x, y + yy, z))
    m.add(part, 'wood', torus(.055, .016, 10, 4), pos=(x + .12, y + .1, z), rot=(90, 0, 0))
    if foam: m.add(part, 'foam', dome(.085, .05, 10, 3), pos=(x, y + .19, z))

def ladle(m, part, base, top):
    base = np.array(base, float); top = np.array(top, float)
    m.add(part, 'wood', tube([base, top], .02, seg=5))
    m.add(part, 'wood', dome(.07, .05, 9, 3), pos=tuple(base), rot=look_rot(base - top))

def runestone(m, part, pos, yaw=0, h=1.05, w=.34, d=.17, seed=3):
    """Stehender Runenstein mit eingemeisseltem Knotenring; liefert den Anker fuer das Leuchtzeichen."""
    x, y, z = pos
    V, F = sphere(1, 18, 14)          # Findling: flache Vorder- und Rueckseite, abgerundete Kanten, unregelmaessig
    V = np.stack([np.sign(V[:, 0]) * np.abs(V[:, 0]) ** .8, np.sign(V[:, 1]) * np.abs(V[:, 1]) ** .85, np.sign(V[:, 2]) * np.abs(V[:, 2]) ** .55], 1)
    V[:, 0] *= 1 - .16 * np.maximum(V[:, 1], 0) + .05 * np.sin(V[:, 1] * 5 + seed)
    m.add(part, 'stone', jitter((V, F), .022, seed), pos=(x, y + h * .5, z), scl=(w, h * .55, d), rot=(0, yaw, 0))
    m.add(part, 'stone_dark', jitter(sphere(1, 12, 7), .09, seed + 1), pos=(x, y + .03, z), scl=(w * 1.08, .1, d * 1.5), rot=(0, yaw, 0), flat=True)
    R = rotm(0, yaw, 0); f = np.array([x, y + h * .52, z]) + R @ np.array([0, 0, d * 1.0 + .02])
    m.add(part, 'stone_dark', torus(w * .62, .022, 20, 4), pos=tuple(f), rot=R @ rotm(90, 0, 0))
    return (tuple(f), (0, yaw, 0))

def cattails(m, part, base, R, n=4):
    for i in range(n):
        x = base[0] + R.uniform(-.12, .12); z = base[2] + R.uniform(-.12, .12); h = R.uniform(.45, .75)
        tip = (x + R.uniform(-.06, .06), base[1] + h, z + R.uniform(-.06, .06))
        m.add(part, 'leaf', tube([(x, base[1], z), tip], [.012, .006], seg=4))
        m.add(part, 'wood_dark', cyl(.024, .13, 6), pos=(tip[0], tip[1] - .2, tip[2]))
        lf = (x + R.uniform(-.2, .2), base[1] + h * .6, z + R.uniform(-.2, .2))
        m.add(part, 'leaf', tube([(x, base[1], z), ((x + lf[0]) / 2, base[1] + h * .4, (z + lf[2]) / 2), lf], [.018, .012, .003], seg=3, smooth=2))

def vine(m, part, a, b, r, R, turns=1.6, leaves=7):
    a = np.array(a, float); b = np.array(b, float); d, u, v = _frame(b - a); L = np.linalg.norm(b - a); pts = []
    for i in range(25):
        t = i / 24; ang = turns * 2 * math.pi * t + .7
        pts.append(a + d * L * t + (u * math.cos(ang) + v * math.sin(ang)) * r)
    m.add(part, 'moss', tube(pts, .016, seg=4, smooth=0))
    for i in range(leaves):
        p = pts[R.randrange(2, 23)]
        m.add(part, 'leaf', sphere(1, 6, 4), pos=tuple(p), scl=(R.uniform(.05, .09), .025, R.uniform(.04, .07)), rot=(R.uniform(-40, 40), R.uniform(0, 180), R.uniform(-40, 40)), flat=True)

def glow_mush(m, P, base, R, n=4, mat='glow_green', ground=None):
    for i in range(n):
        b = (base[0] + R.uniform(-.12, .12), base[1], base[2] + R.uniform(-.12, .12)); r = R.uniform(.035, .06)
        if ground: b = (b[0], ground(b[0], b[2]), b[2])          # Hoehe der gewoelbten Unterlage
        m.add(P + 'Shrooms', 'mush_stem', cyl(r * .25, r * 1.4, 5), pos=b)
        m.add(P + 'Shrooms', mat, dome(r, r * .6, 8, 3), pos=(b[0], b[1] + r * 1.4, b[2]))

def lichen(m, part, pts, R, mat, Lmin=.08, Lmax=.25):
    for (x, y, z) in pts:
        L = R.uniform(Lmin, Lmax)
        m.add(part, mat, tube([(x, y, z), (x + R.uniform(-.02, .02), y - L * .5, z + R.uniform(-.02, .02)), (x, y - L, z)], [.02, .013, .004], seg=4, smooth=2))

def _drift(seed):
    """Schneewehe: weiche Kuppe mit unruhigem Rand statt flacher Scheibe."""
    R = random.Random(seed); ph = [R.uniform(0, 6.28) for _ in range(4)]
    V, F = dome(1.0, 1.0, 20, 6, lip=.35); V = V.copy()
    a = np.arctan2(V[:, 2], V[:, 0]); r = np.hypot(V[:, 0], V[:, 2])
    V[:, [0, 2]] *= (1 + r * (.10 * np.sin(2 * a + ph[0]) + .08 * np.sin(3 * a + ph[1]) + .05 * np.sin(7 * a + ph[2])))[:, None]
    V[:, 1] *= 1 + .22 * np.sin(V[:, 0] * 4 + ph[3]) * np.cos(V[:, 2] * 3 + ph[1])
    return V, F

def barrel_snow(rad, L, nu=22, nz=26):
    """Eine zusammenhaengende Schneedecke auf dem liegenden Fass (Achse +Z): unruhiger Rand, zur Kante hin duenner."""
    V, F = [], []
    for inner in (0, 1):
        for i in range(nz + 1):
            t = .03 + .94 * i / nz
            for j in range(nu + 1):
                u = -1 + 2 * j / nu
                lim = .72 + (.13 * math.sin(t * 9 + 1) + .09 * math.sin(t * 21 + 2)) if u < 0 else .78 + (.12 * math.sin(t * 8 + 4) + .10 * math.sin(t * 19))
                a = math.pi / 2 - u * lim
                th = (1 - abs(u) ** 5) * min(1, 6 * (t - .03) + .05, 6 * (.97 - t) + .05)
                r = rad(t) + (-.03 if inner else -.012 + th * (.052 + .012 * math.sin(t * 13 + u * 3) + .008 * math.cos(u * 9 + t * 5)))
                V.append((r * math.cos(a), r * math.sin(a), L * t))
    W = nu + 1; O = (nz + 1) * W
    for i in range(nz):
        for j in range(nu):
            a, b, c, d = i * W + j, i * W + j + 1, (i + 1) * W + j, (i + 1) * W + j + 1
            F += [(a, b, d), (a, d, c), (a + O, d + O, b + O), (a + O, c + O, d + O)]
    ring = [j for j in range(W)] + [i * W + nu for i in range(1, nz + 1)] + [nz * W + j for j in range(nu - 1, -1, -1)] + [i * W for i in range(nz - 1, 0, -1)]
    for p, q in zip(ring, ring[1:] + ring[:1]): F += [(p, p + O, q + O), (p, q + O, q)]
    return np.array(V, float), np.array(F)

def herb_bundle(m, col, x, y, z, L, R):
    """Kraeuterbuendel kopfueber: viele duenne Stiele, die sich oeffnen, mit Blaettern und Blueten in der Farbe des Krauts."""
    leafy = col == 'herb_green'
    for i in range(13):
        a = 2 * math.pi * i / 13 + R.uniform(-.2, .2); sp = R.uniform(.02, .085); l = L * R.uniform(.8, 1.08)
        top = np.array([x + .016 * math.cos(a), y, z + .016 * math.sin(a)]); mid = np.array([x + sp * .55 * math.cos(a), y - l * .5, z + sp * .55 * math.sin(a)])
        tip = np.array([x + sp * math.cos(a), y - l, z + sp * math.sin(a)])
        m.add('D_Stems', 'herb_stem', tube([top, mid, tip], [.006, .005, .003], seg=4, smooth=2, caps=False))
        for t in ((.35, .5, .65, .8, .95) if leafy else (.45, .62)):                      # Blaetter
            q = top + (tip - top) * t; b = a + R.uniform(-1.3, 1.3); d = np.array([math.cos(b), -1.1, math.sin(b)])
            m.add('D_herb_green', 'herb_green', sphere(1, 4, 2), pos=tuple(q + d * .02), scl=(.017, .04, .006), rot=look_rot(d) @ rotm(0, R.uniform(0, 180), 0))
        if not leafy:                                                                     # Bluetenrispe
            for j in range(5):
                q = tip + (top - tip) * j * .055 + np.array([R.uniform(-.01, .01), 0, R.uniform(-.01, .01)]); r = .009 + .0022 * j
                m.add('D_' + col, col, jitter(sphere(r * 1.3, 5, 3), .2, i * 7 + j), pos=tuple(q))

def meat_strip(m, part, x, y, z, L, R):
    """Haengender Fleischstreifen: ungleich breit, gewellt, unten spitzer."""
    n = 7; w0 = R.uniform(.034, .043); ph = R.uniform(0, 6)
    path = [(L * i / (n - 1), .012 * math.sin(i * 1.3 + ph), .010 * math.sin(i * .9 + ph)) for i in range(n)]
    size = [(.011 + .004 * math.sin(i * 1.7 + ph), w0 * (.62 if i == 0 else .5 if i == n - 1 else 1) * R.uniform(.88, 1.12)) for i in range(n)]
    m.add(part, 'meat', loft(path, size, seg=10, power=.8, smooth=3), pos=(x, y, z), rot=rotm(0, R.uniform(70, 110), 0) @ rotm(0, 0, -90))

def dried_fish(m, x, y, z):
    """Fisch am Schwanz aufgehaengt, Kopf nach unten."""
    rot = rotm(0, 25 * math.sin(x * 40), 0) @ rotm(0, 0, -90); pos = (x, y, z)
    m.add('D_Fish', 'fish', loft([(.05, 0, 0), (.1, 0, 0), (.18, 0, 0), (.27, 0, 0), (.34, 0, 0), (.4, 0, 0), (.425, -.003, 0)],
                                 [(.017, .009), (.026, .013), (.052, .024), (.062, .03), (.052, .029), (.028, .02), (.008, .009)], seg=12, smooth=2), pos=pos, rot=rot)
    for s in (-1, 1):
        m.add('D_Fish', 'fish', loft([(-.045, s * .055, 0), (.0, s * .03, 0), (.06, 0, 0)], [(.012, .003), (.02, .004), (.012, .006)], seg=6), pos=pos, rot=rot)   # Schwanzflosse
        m.add('D_Fish_Eyes', 'void', sphere(.008, 6, 4), pos=tuple(np.array(pos) + rot @ np.array([.385, .012, s * .021])))
        m.add('D_Fish', 'fish', loft([(.24, -.025, s * .03), (.2, -.045, s * .04)], [(.014, .003), (.006, .002)], seg=6), pos=pos, rot=rot)                       # Brustflossen
    m.add('D_Fish', 'fish', loft([(.17, .05, 0), (.22, .078, 0), (.29, .062, 0)], [(.008, .003), (.02, .004), (.006, .003)], seg=6, smooth=2), pos=pos, rot=rot)

def snow(m, part, items):
    for it in items:              # (Ort, Groesse[, (Haengen quer, Haengen laengs) in Metern am Rand])
        pos, sc = it[0], it[1]; dx, dz = it[2] if len(it) > 2 else (0, 0)
        if pos[1] < .06: continue   # keine Schneeflecken auf dem Boden (wirkten im Spiel wie weisse Teller)
        V, F = _drift(int(abs(pos[0] * 97 + pos[2] * 31)))
        V = V * np.array([sc[0] * 1.15, sc[1] * 1.25, sc[2] * 1.1])
        V[:, 1] -= dx * (V[:, 0] / sc[0]) ** 2 + dz * (V[:, 2] / sc[2]) ** 2      # legt sich ueber runde Unterlagen
        m.add(part, 'frost', (V, F), pos=(pos[0], pos[1] - sc[1] * .3, pos[2]))

def stone_ring(m, part, n, radius, size, seed, y=.06, mat='stone', skip=None):
    R = random.Random(seed)
    for i in range(n):
        a = 2 * math.pi * i / n + R.uniform(-.06, .06)
        if skip and skip[0] <= a <= skip[1]: continue
        r = radius + R.uniform(-.04, .04); s = R.uniform(.8, 1.2)
        m.add(part, mat, jitter(sphere(1, 9, 7), .13, i + seed), pos=(r * math.cos(a), y * s, r * math.sin(a)),
              scl=(size * 1.2 * s, size * .75 * s, size * s), rot=(0, -math.degrees(a), 0), flat=True)

def sign_glyph(m, glyph, part, mat, anchor, s=.75, lift=.0):
    (p, rot) = anchor
    glyph(m, part, mat, ((p[0], p[1] + lift - .04 * s, p[2]), rot), z=.012, s=s)


# ================================================================== RUNENKESSEL 2.0
def build_cauldron_v2(newmodel, glyph, mushroom, crystal, dragon_neck, skull, PALETTE):
    m = newmodel('VFP_RuneCauldron', list(PALETTE.keys()))
    R = random.Random(7)
    PX, LZ, BY = 1.1, .44, 1.95          # Gestellbreite, Beinabstand vorn/hinten, Balkenhoehe
    # ---- Feuerstelle: Steinring um Topf und Feuer (vorne offen zum Holz nachlegen)
    stone_ring(m, 'B_Stones', 13, .78, .16, 11, skip=(1.25, 1.9))
    stone_ring(m, 'B_Stones', 9, .98, .13, 23, mat='stone_dark', skip=(1.2, 1.95))
    # ---- A-Gestell aus Rundhoelzern mit Schnitzbaendern und Seilwicklungen
    for s in (-1, 1):
        apex = (s * (PX - .06), BY + .02, 0)
        for z in (-LZ, LZ):
            foot = (s * (PX + .1), 0, z)
            log(m, 'B_Frame', 'wood', foot, apex, .1, seed=int(5 + s + z * 10), r2=.085)
            if z > 0: strands(m, 'B_Carving', 'wood_dark', foot, apex, .1, turns=4, t0=.12, t1=.68)
        log(m, 'B_Frame', 'wood_dark', (s * (PX + .07), .62, -LZ * .8), (s * (PX + .07), .62, LZ * .8), .055, seed=40 + s, bumps=2)
        for z in (-LZ * .76, LZ * .76): wraps(m, 'B_Rope', 'rope', (s * (PX + .07), .62, z), (0, 0, 1), .08, n=2, r=.016)
        wraps(m, 'B_Rope', 'rope', apex, (1, 0, 0), .16, n=3, r=.024, gap=.05)
    log(m, 'B_Beam', 'wood_dark', (-PX - .3, BY, 0), (PX + .3, BY + .01, 0), .11, seed=9, r2=.1, bumps=5)
    for x in (-.28, .28):
        m.add('B_Beam', 'iron', torus(.12, .018, 16, 5), pos=(x, BY, 0), rot=(0, 0, 90))
    # ---- Kette mit Haken und zwei Aesten zum Topfrand
    chain(m, 'B_Chain', 'iron', (0, BY - .1, 0), (0, 1.32, 0))
    m.add('B_Chain', 'iron', torus(.06, .016, 12, 5), pos=(0, 1.27, 0), rot=(90, 0, 0))
    for s in (-1, 1):
        chain(m, 'B_Chain', 'iron', (0, 1.24, 0), (s * .36, .98, 0), link=.065, R=.028, r=.009)
    # ---- Laternen am Balken
    for s in (-1, 1):
        x = s * .66
        m.add('B_Lantern', 'iron', tube([(x, BY - .08, 0), (x, BY - .28, 0)], .012, seg=4))
        m.add('B_Lantern', 'iron', cone(.13, .1, 4), pos=(x, BY - .3, 0), rot=(0, 45, 0))
        m.add('B_Lantern', 'iron', box((.17, .03, .17)), pos=(x, BY - .56, 0))
        for cx, cz in ((-.075, -.075), (.075, -.075), (-.075, .075), (.075, .075)):
            m.add('B_Lantern', 'iron', box((.016, .24, .016)), pos=(x + cx, BY - .43, cz))
    # ---- Runenstein, Kruege, Kelle, Bank mit Tuch
    anchor = runestone(m, 'B_Runestone', (PX + .38, 0, .88), yaw=-32, h=1.5, w=.46, d=.22)
    jar(m, 'B_Props', (-.92, 0, .86), .3, .12)
    jar(m, 'B_Props', (-.68, 0, 1.02), .2, .085, lid=False)
    jar(m, 'B_Props', (.86, 0, .92), .27, .11)
    ladle(m, 'B_Props', (PX + .2, .06, .52), (PX + .02, .95, .4))
    for z in (-.18, .18): m.add('B_Props', 'wood', box((.08, .34, .08)), pos=(-PX - .52, .17, z))
    m.add('B_Props', 'wood_dark', box((.5, .06, .6)), pos=(-PX - .52, .36, 0))
    m.add('B_Props', 'cloth', box((.36, .03, .5)), pos=(-PX - .5, .4, .02), rot=(0, 8, 0))
    m.add('B_Props', 'cloth', box((.03, .22, .44)), pos=(-PX - .32, .29, .02), rot=(0, 8, -8))

    def stage(n, rune, glow):
        P = 'S%d_' % n
        for s in (-1, 1):
            m.add(P + 'LanternGlow', glow, box((.13, .2, .13)), pos=(s * .66, BY - .43, 0))
        sign_glyph(m, glyph, P + 'Rune', rune, anchor, s=1.2)
        return P

    # ---- Stufe 1 Wiesen: Hirschgeweih auf dem Balken, etwas Efeu
    P = stage(1, 'glow_gold', 'glow_gold')
    base = np.array([0, BY + .08, 0])
    m.add(P + 'Antlers', 'antler', box((.2, .12, .12)), pos=tuple(base), rot=(0, 0, 0))
    for s in (-1, 1):
        main = [(0, 0, 0), (s * .16, .16, .02), (s * .4, .32, .04), (s * .62, .5, .06), (s * .74, .7, .05)]
        pts = [base + np.array(p) for p in main]
        m.add(P + 'Antlers', 'antler', tube(pts, [.05, .045, .036, .026, .012], seg=6, smooth=3))
        for i, (dx, dy) in ((1, (s * .02, .28)), (2, (s * .04, .3)), (3, (s * .12, .24))):
            p0 = pts[i]; p1 = p0 + np.array([dx, dy, .03])
            m.add(P + 'Antlers', 'antler', tube([p0, (p0 + p1) / 2 + np.array([s * .02, 0, 0]), p1], [.024, .018, .007], seg=5, smooth=2))
    for i in range(12):
        s = R.choice((-1, 1)); t = R.uniform(.1, .85); z = R.choice((-LZ, LZ)) * (1 - t)
        p = (s * (PX + .1 - .16 * t), t * BY, z)
        m.add(P + 'Ivy', 'leaf', sphere(1, 6, 4), pos=p, scl=(R.uniform(.07, .12), R.uniform(.04, .06), R.uniform(.06, .1)), rot=(R.uniform(0, 90), R.uniform(0, 180), R.uniform(0, 90)), flat=True)
    for (x, z) in ((-.5, .95), (.45, 1.0), (1.35, .2)):
        for k in range(3):
            m.add(P + 'Grass', 'leaf', cone(.02, R.uniform(.12, .22), 4), pos=(x + R.uniform(-.06, .06), 0, z + R.uniform(-.06, .06)), rot=(R.uniform(-20, 20), 0, R.uniform(-20, 20)))

    # ---- Stufe 2 Sumpf: Hornschaedel, Moos, Ranken, Rohrkolben, gruene Leuchtpilze
    P = stage(2, 'glow_green', 'glow_green')
    skull(m, P, (0, BY + .2, .04), k=1.0)
    lichen(m, P + 'Moss', [(x, BY - .08, R.uniform(-.06, .08)) for x in np.linspace(-PX - .1, PX + .1, 16)], R, 'moss', .1, .36)
    for s in (-1, 1):
        vine(m, P + 'Vines', (s * (PX + .1), 0, LZ), (s * (PX - .06), BY, 0), .12, R, turns=2.2)
    cattails(m, P + 'Cattails', (-PX - .25, 0, .65), R, 5)
    cattails(m, P + 'Cattails', (PX + .95, 0, .35), R, 4)
    glow_mush(m, P, (.55, 0, 1.05), R, 4); glow_mush(m, P, (PX + .7, 0, .95), R, 3)
    for i in range(6):
        m.add(P + 'Moss', 'moss', sphere(1, 6, 4), pos=(PX + .55 + R.uniform(-.12, .12), R.uniform(.5, 1.05), .62 + R.uniform(-.05, .1)), scl=(.12, .07, .06), rot=(0, -28, 0), flat=True)

    # ---- Stufe 3 Nebellande: grosse lila Pilze auf den Pfosten, Flechten, Kristalle
    P = stage(3, 'glow_pink', 'glow_pink')
    big = [((-PX + .02, BY + .1, 0), .36, .22, (0, 0, 14)), ((PX - .02, BY + .1, 0), .32, .2, (0, 0, -12)),
           ((-PX - .05, BY - .45, .3), .16, .1, (20, 0, 30)), ((PX + .05, BY - .55, .25), .14, .09, (20, 0, -30)),
           ((-.4, BY + .08, .02), .12, .08, (0, 0, 6))]
    ground = [((-1.05, 0, .7), .2, .13, (0, 0, 8)), ((-.8, 0, 1.0), .12, .08, (0, 0, -10)), ((1.0, 0, .45), .16, .1, (0, 0, -6)),
              ((PX + .85, 0, .2), .14, .09, (0, 0, 10)), ((.2, 0, -1.05), .18, .11, (0, 0, 4))]
    for i, (b, r, h, tl) in enumerate(big + ground):
        mushroom(m, P + 'Caps', P + 'Stems', P + 'Spots', b, r, h, tl, seed=i, capmat='cap_glow', spotmat='glow_pink')
    lichen(m, P + 'Lichen', [(x, BY - .08, R.uniform(-.06, .08)) for x in np.linspace(-PX, PX, 12)], R, 'cap_purple', .08, .28)
    for (x, z) in ((-.6, 1.05), (.6, 1.05), (PX + .3, .9), (-PX - .3, .5)):
        for j in range(3):
            crystal(m, P + 'Crystals', 'crystal_purple', (x + R.uniform(-.08, .08), 0, z + R.uniform(-.08, .08)), (R.uniform(-.4, .4), 1, R.uniform(-.4, .4)), R.uniform(.025, .045), R.uniform(.12, .26), 5)

    # ---- Stufe 4 Frost: Drachenkoepfe auf den Pfosten, Eiszapfen, Schnee, Schneeflocke am Balken
    P = stage(4, 'glow_blue', 'glow_blue')
    for s in (-1, 1):
        dragon_neck(m, P, (s * (PX - .06), BY + .05, 0), s, k=.95)
    for x in np.linspace(-PX - .15, PX + .15, 14):
        crystal(m, P + 'Icicles', 'ice', (x + R.uniform(-.03, .03), BY - .1, R.uniform(-.05, .05)), (0, -1, 0), .025, R.uniform(.08, .3), 5)
    snow(m, P + 'Snow', [((x, BY + .1, 0), (.25, .05, .085), (0, .05)) for x in (-.9, -.45, .45, .9)] +
         [((.78 * math.cos(a), .16, .78 * math.sin(a)), (.13, .04, .11), (.04, .04)) for a in np.linspace(0, 6.28, 9, endpoint=False) if not (1.25 <= a <= 1.9)] +
         [((PX + .38, 1.55, .88), (.2, .05, .12), (.05, .05)), ((-PX - .52, .41, 0), (.26, .04, .3))])
    glyph(m, P + 'Flake', 'rune_blue', ((0, BY, .115), (0, 0, 0)), z=.0, s=.32)
    for (x, z) in ((-1.15, .75), (PX + .3, .95)):
        for j in range(3):
            crystal(m, P + 'Crystals', 'ice_deep' if j % 2 else 'ice', (x + R.uniform(-.1, .1), 0, z + R.uniform(-.1, .1)), (R.uniform(-.4, .4), 1, R.uniform(-.4, .4)), R.uniform(.04, .07), R.uniform(.2, .45))
    return m


# ================================================================== GAERFASS 2.0 (liegendes Fass auf geschnitztem Bock)
def build_barrel_v2(newmodel, glyph, mushroom, crystal, dragon, PALETTE):
    m = newmodel('VFP_FermentBarrel', list(PALETTE.keys()))
    L, CY = 1.34, .62                      # Fasslaenge (entlang Z), Achsenhoehe
    def rad(t): return .38 + .07 * math.sin(math.pi * t)
    prof = [(0, 0), (rad(0), 0), None] + [(rad(i / 14), L * i / 14) for i in range(15)] + [None, (rad(1), L), (0, L)]
    m.add('B_Barrel', 'wood_warm', lathe(prof, 32), pos=(0, CY, -L / 2), rot=(90, 0, 0))
    for i in range(16):   # Daubenfugen
        a = 2 * math.pi * (i + .5) / 16
        pts = [(rad(t) * 1.004 * math.cos(a), CY + rad(t) * 1.004 * math.sin(a), -L / 2 + L * t) for t in np.linspace(.02, .98, 9)]
        m.add('B_Staves', 'wood', tube(pts, .006, seg=3))
    for t in (.07, .27, .73, .93):
        m.add('B_Hoops', 'iron', torus(rad(t) + .008, .022, 28, 5), pos=(0, CY, -L / 2 + L * t), rot=(90, 0, 0))
    # Deckel vorne mit Knotenring (Leuchtzeichen je Stufe), hinterer Boden
    for z, mat in ((L / 2 + .005, 'wood'), (-L / 2 - .005, 'wood')):
        m.add('B_Lid', mat, cyl(rad(0) - .02, .02, 32), pos=(0, CY, z), rot=(90, 0, 0))
    m.add('B_Lid', 'wood_warm', torus(.24, .018, 22, 4), pos=(0, CY + .02, L / 2 + .02), rot=(90, 0, 0))
    strands(m, 'B_Lid', 'wood', (0, CY + .02, L / 2 + .02), (0, CY + .02, L / 2 + .03), .27, turns=6, n=2, w=.012, t0=0, t1=1)
    # Holzzapfen statt Messinghahn
    sy = CY - .24
    m.add('B_Tap', 'wood_dark', cyl(.045, .16, 8), pos=(0, sy, L / 2), rot=(90, 0, 0))
    m.add('B_Tap', 'wood', cyl(.03, .1, 8), pos=(0, sy - .06, L / 2 + .14))
    m.add('B_Tap', 'wood', box((.12, .03, .03)), pos=(0, sy + .06, L / 2 + .14))
    # Spundloch oben
    m.add('B_Bung', 'wood_dark', torus(.055, .014, 12, 4), pos=(0, CY + rad(.5) - .004, 0))
    # Geschnitzter Bock: zwei Kufen, zwei Querboecke mit Tierkoepfen
    for x in (-.36, .36):
        log(m, 'B_Cradle', 'wood_dark', (x, .07, -L / 2 - .05), (x, .07, L / 2 + .05), .065, seed=int(x * 50), bumps=3)
    for z in (-.42, .42):
        m.add('B_Cradle', 'wood', box((.96, .14, .16)), pos=(0, .16, z))
        for s in (-1, 1):
            m.add('B_Cradle', 'wood', box((.16, .42, .16)), pos=(s * .43, .32, z), rot=(0, 0, -s * 8))
            m.add('B_Cradle', 'wood', box((.18, .14, .2)), pos=(s * .47, .58, z + .02))           # Kopf
            m.add('B_Cradle', 'wood', box((.12, .08, .14)), pos=(s * .52, .52, z + .12), rot=(18, 0, 0))   # Schnauze
            m.add('B_Cradle', 'wood_dark', cone(.03, .1, 4), pos=(s * .44, .66, z - .04), rot=(-20, 0, s * 20))   # Ohr
            m.add('B_Carving', 'wood_dark', box((.6, .03, .02)), pos=(0, .2, z + s * .081))
        m.add('B_Cradle', 'wood_dark', box((.7, .1, .14)), pos=(0, .28, z), rot=(0, 0, 0))
    # Honigtoepfe und Krug
    jar(m, 'B_Props', (-.72, 0, .5), .26, .12)
    jar(m, 'B_Props', (-.62, 0, .78), .18, .085, lid=False)
    for (x, y, z) in ((-.62, .115, .858), (-.72, .175, .605)):
        m.add('B_Props', 'honey_drop', sphere(.026, 9, 6), pos=(x, y, z), scl=(1, 1.6, .5))      # liegt am Krug an
    mug(m, 'B_Props', (.68, 0, .72))
    # ---- Gaerzustaende
    top = CY + rad(.5)
    m.add('F_Top', 'wood', cyl(.05, .07, 10), pos=(0, top - .01, 0))                                   # Spund steckt
    m.add('F_Top', 'rope', torus(rad(.5) + .012, .014, 28, 4), pos=(0, CY, .12), rot=(90, 0, 0))       # Seil ums Fass
    R0 = random.Random(77)
    m.add('F_Fermenting', 'wood', cyl(.022, .22, 8), pos=(0, top + .06, 0))                            # Gaerspund
    m.add('F_Fermenting', 'glass', sphere(.06, 10, 7), pos=(0, top + .3, 0), scl=(1, 1.2, 1))
    m.add('F_Fermenting', 'mead', sphere(.035, 8, 6), pos=(0, top + .28, 0))
    for (dx, dy, dz, r) in ((.05, .43, .02, .022), (-.07, .5, -.03, .014), (.02, .6, .06, .017), (-.03, .72, -.01, .011), (.09, .66, -.05, .009)):
        m.add('F_Fermenting', 'foam', sphere(r, 6, 4), pos=(dx, top + dy, dz))
    for t in (.07, .27, .73, .93):                                                                     # Schaum an den Reifen
        for k in range(5):
            a = R0.uniform(.4, 2.7); rr = rad(t) + .03
            m.add('F_Fermenting', 'foam', sphere(R0.uniform(.02, .035), 6, 4), pos=(rr * math.cos(a), CY + rr * math.sin(a), -L / 2 + L * t + R0.uniform(-.03, .03)))
    for t in (.17, .5, .83):                                                                           # warmes Leuchten aus den Fugen
        m.add('F_Fermenting', 'mead', torus(rad(t) + .002, .007, 28, 3), pos=(0, CY, -L / 2 + L * t), rot=(90, 0, 0))
    m.add('F_Ready', 'wax', cyl(.07, .025, 10), pos=(0, top + .005, 0))                                # Wachssiegel
    kz, ky = -.18, top + .17
    def krad(t): return .13 + .03 * math.sin(math.pi * t)
    kprof = [(0, 0), (krad(0), 0), None] + [(krad(i / 8), .42 * i / 8) for i in range(9)] + [None, (krad(1), .42), (0, .42)]
    m.add('F_Ready', 'wood', lathe(kprof, 12), pos=(-.21, ky, kz), rot=(0, 0, -90))                    # fertiges Metfaesschen
    for t in (.15, .85): m.add('F_Ready', 'iron', torus(krad(t) + .004, .012, 16, 4), pos=(-.21 + .42 * t, ky, kz), rot=(0, 0, 90))
    for t in (.4, .6): m.add('F_Ready', 'mead', torus(krad(t) + .005, .014, 16, 4), pos=(-.21 + .42 * t, ky, kz), rot=(0, 0, 90))
    for x in (-.12, .12): m.add('F_Ready', 'wood_dark', box((.04, .1, .2)), pos=(x, top + .02, kz))
    m.add('F_Ready', 'mead', sphere(.025, 6, 5), pos=(0, sy - .14, L / 2 + .14), scl=(1, 1.5, 1))      # Tropfen am Zapfen
    # ---- Stufen-Deko
    lid_anchor = ((0, CY + .02, L / 2 + .035), (0, 0, 0))
    for n in (2, 3, 4):
        P = 'S%d_' % n; R = random.Random(100 + n)
        sign_glyph(m, glyph, P + 'Rune', {2: 'glow_green', 3: 'glow_pink', 4: 'glow_blue'}[n], lid_anchor, s=.42)
        if n == 2:
            for i in range(10):
                a = R.uniform(.5, 2.6); t = R.uniform(.05, .95); rr = rad(t) + .01
                m.add(P + 'Moss', 'moss', sphere(1, 6, 4), pos=(rr * math.cos(a), CY + rr * math.sin(a), -L / 2 + L * t), scl=(.14, .05, .12), rot=(0, R.uniform(0, 180), math.degrees(a) - 90), flat=True)
            lichen(m, P + 'Moss', [(rad(t) * math.cos(a) * 1.02, CY + rad(t) * math.sin(a) * 1.02, -L / 2 + L * t) for (a, t) in ((.35, .2), (.3, .5), (.4, .8), (2.8, .3), (2.75, .7), (.3, .97), (2.8, .97))], R, 'moss', .12, .3)
            vine(m, P + 'Vines', (-.4, .1, -.2), (.25, CY + .5, .1), .08, R, turns=1.2)
            cattails(m, P + 'Cattails', (-.75, 0, -.35), R, 4); cattails(m, P + 'Cattails', (.75, 0, -.2), R, 3)
            glow_mush(m, P, (.55, 0, .25), R, 3, 'glow_gold'); glow_mush(m, P, (-.16, 0, -.2), R, 3, 'glow_gold', lambda x, z: CY + math.sqrt(rad((z + L / 2) / L) ** 2 - x * x) + .015)
        elif n == 3:
            items = [((-.1, top - .02, -.2), .22, .14, (0, 0, 8)), ((.15, top - .03, .05), .14, .09, (0, 0, -10)), ((-.25, CY + .3, -.4), .12, .08, (0, 0, 40)),
                     ((-.75, 0, .2), .2, .13, (0, 0, 8)), ((.75, 0, -.3), .18, .11, (0, 0, -6)), ((.65, 0, .3), .1, .07, (0, 0, 10))]
            for i, (b, r, h, tl) in enumerate(items):
                mushroom(m, P + 'Caps', P + 'Stems', P + 'Spots', b, r, h, tl, seed=30 + i, capmat='cap_glow', spotmat='glow_pink')
            for (x, z) in ((-.6, -.6), (.7, .75), (.1, .85)):
                for j in range(3):
                    crystal(m, P + 'Crystals', 'crystal_purple', (x + R.uniform(-.07, .07), 0, z + R.uniform(-.07, .07)), (R.uniform(-.4, .4), 1, R.uniform(-.4, .4)), R.uniform(.025, .04), R.uniform(.1, .22), 5)
        else:
            for z in (-.42, .42):
                for s in (-1, 1):
                    dragon(m, P + 'Dragons', P + 'DragonEyes', (s * .5, .64, z + .05), 0 if s > 0 else 180, k=.42)
            for t in (.07, .27, .73, .93):
                for a in (-.35, -.1, .15, math.pi - .15, math.pi + .1, math.pi + .35):
                    rr = rad(t) + .025
                    crystal(m, P + 'Icicles', 'ice', (rr * math.cos(a), CY + rr * math.sin(a), -L / 2 + L * t), (0, -1, 0), .016, R.uniform(.05, .16), 4)
            m.add(P + 'Snow', 'frost', barrel_snow(rad, L), pos=(0, CY, -L / 2))
            snow(m, P + 'Snow', [((s * .47, .67, z), (.12, .04, .12)) for s in (-1, 1) for z in (-.42, .42)] +
                 [((x, .03, z), (.2, .04, .16)) for (x, z) in ((-.6, -.55), (.6, -.6), (-.85, .2), (.85, .25))])
    return m


# ================================================================== TROCKENGESTELL 2.0
def build_rack_v2(newmodel, glyph, mushroom, crystal, dragon_neck, skull, PALETTE):
    m = newmodel('VFP_RuneDryingRack', list(PALETTE.keys()))
    R = random.Random(5)
    W, H = 1.0, 2.0
    for s in (-1, 1):
        apex = (s * W, H, 0)
        for z in (-.34, .34):
            foot = (s * (W + .06), 0, z)
            log(m, 'B_Frame', 'wood', foot, apex, .085, seed=int(3 + s + z * 10), r2=.07)
            if z > 0: strands(m, 'B_Carving', 'wood_dark', foot, apex, .085, turns=4, t0=.15, t1=.7)
        wraps(m, 'B_Rope', 'rope', apex, (1, 0, 0), .14, n=3, r=.02)
        for y in (1.3, .75):
            wraps(m, 'B_Rope', 'rope', (s * (W + .03), y, 0), (1, 0, 0), .11, n=2, r=.016)
        m.add('B_Frame', 'stone', jitter(sphere(1, 12, 7), .06, 3 + s), pos=(s * (W + .08), .06, 0), scl=(.28, .1, .5), flat=True)
    log(m, 'B_Beam', 'wood_dark', (-W - .22, H, 0), (W + .22, H, 0), .075, seed=11, bumps=4)
    log(m, 'B_Beam', 'wood', (-W + .02, 1.3, 0), (W - .02, 1.3, 0), .05, seed=12, bumps=3)
    log(m, 'B_Beam', 'wood', (-W + .05, .75, 0), (W - .05, .75, 0), .045, seed=13, bumps=3)
    # Kraeuterbuendel am oberen Balken
    cols = ['herb_green', 'herb_purple', 'herb_yellow', 'herb_green', 'herb_purple', 'herb_red', 'herb_green', 'herb_yellow']
    for i, c in enumerate(cols):
        x = -.78 + i * .223; L = R.uniform(.34, .48)
        m.add('D_String', 'rope', tube([(x, H - .05, 0), (x, H - .14, 0)], .008, seg=4))
        m.add('D_String', 'rope', torus(.035, .01, 10, 4), pos=(x, H - .17, 0))
        herb_bundle(m, c, x, H - .13, 0, L, R)
    # Mittlere Stange: Pilzketten, Fleischstreifen, Fische
    for x in (-.75, -.6):
        m.add('D_String', 'rope', tube([(x, 1.28, 0), (x, .85, 0)], .007, seg=4))
        for k in range(4):
            m.add('D_Mush', 'mush_dry', dome(.055, .035, 8, 3), pos=(x, 1.2 - k * .1, 0))
    for i, x in enumerate((-.36, -.24, -.12, 0.0, .12)):
        L = R.uniform(.32, .42)
        m.add('D_String', 'rope', tube([(x, 1.29, 0), (x, 1.22, 0)], .007, seg=4))
        meat_strip(m, 'D_Meat', x, 1.235, 0, L, R)
    for x in (.36, .52, .68):
        m.add('D_String', 'rope', tube([(x, 1.29, 0), (x, 1.18, 0)], .007, seg=4))
        dried_fish(m, x, 1.17, 0)
    # Korb, Brett mit Fleisch, Schale mit Pilzen, Runenstein, Laterne
    m.add('B_Props', 'rope', lathe([(0, 0), (.16, 0), (.2, .2), (.18, .2), (.14, .02), (0, .02)], 12), pos=(-.3, 0, .55))
    m.add('B_Props', 'rope', torus(.11, .012, 12, 4), pos=(-.3, .3, .55), rot=(90, 0, 0))
    m.add('B_Props', 'herb_purple', dome(.17, .08, 10, 3), pos=(-.3, .18, .55))
    m.add('B_Props', 'wood', box((.42, .05, .22)), pos=(.15, .03, .62), rot=(0, -8, 0))
    for k in range(4): m.add('B_Props', 'meat', loft([(-.09, 0, 0), (-.04, .004, 0), (.04, 0, 0), (.09, -.004, 0)], [(.01, .025), (.017, .036), (.016, .034), (.008, .02)], seg=9, power=.8, smooth=2), pos=(.0 + k * .09, .07, .62), rot=(0, 82, 0))
    m.add('B_Props', 'wood', lathe([(0, 0), (.12, 0), (.16, .08), (.14, .08), (0, .02)], 12), pos=(.55, 0, .55))
    for k in range(5): m.add('B_Props', 'mush_dry', dome(.04, .03, 7, 3), pos=(.55 + R.uniform(-.06, .06), .07, .55 + R.uniform(-.06, .06)))
    anchor = runestone(m, 'B_Runestone', (W + .5, 0, .25), yaw=-25, h=1.0, w=.3, d=.15, seed=8)
    m.add('B_Lamp', 'iron', tube([(-W + .05, 1.55, .08), (-W + .2, 1.55, .08), (-W + .2, 1.45, .08)], .01, seg=4))
    m.add('B_Lamp', 'iron', cone(.09, .06, 4), pos=(-W + .2, 1.4, .08), rot=(0, 45, 0))
    m.add('B_Lamp', 'iron', box((.11, .02, .11)), pos=(-W + .2, 1.2, .08))
    for cx, cz in ((-.045, -.045), (.045, -.045), (-.045, .045), (.045, .045)):
        m.add('B_Lamp', 'iron', box((.01, .2, .01)), pos=(-W + .2 + cx, 1.3, .08 + cz))
    for n in (2, 3, 4):
        P = 'S%d_' % n; R = random.Random(200 + n)
        rune = {2: 'glow_green', 3: 'glow_pink', 4: 'glow_blue'}[n]
        sign_glyph(m, glyph, P + 'Runes', rune, anchor, s=.75)
        m.add(P + 'LampGlow', 'glow_gold' if n != 3 else 'glow_pink', box((.08, .15, .08)), pos=(-W + .2, 1.3, .08))
        if n == 2:
            skull(m, P, (0, H + .15, .03), k=.8)
            lichen(m, P + 'Moss', [(x, H - .06, R.uniform(-.05, .07)) for x in np.linspace(-W - .1, W + .1, 14)], R, 'moss', .08, .3)
            for s in (-1, 1): vine(m, P + 'Vines', (s * (W + .06), 0, .34), (s * W, H, 0), .1, R, turns=2.0)
            cattails(m, P + 'Cattails', (-W - .3, 0, .4), R, 4); cattails(m, P + 'Cattails', (W + .85, 0, .1), R, 3)
            for i in range(5):
                m.add(P + 'Moss', 'moss', sphere(1, 6, 4), pos=(W + .5 + R.uniform(-.1, .1), R.uniform(.45, .9), .32), scl=(.1, .06, .05), rot=(0, -25, 0), flat=True)
        elif n == 3:
            items = [((-W, H + .05, 0), .26, .16, (0, 0, 12)), ((W, H + .05, 0), .22, .14, (0, 0, -12)), ((-.5, H + .05, .02), .1, .07, (0, 0, 6)),
                     ((-.7, 0, .5), .16, .1, (0, 0, 8)), ((.85, 0, .55), .12, .08, (0, 0, -10)), ((W + .75, 0, .05), .13, .08, (0, 0, 6))]
            for i, (b, r, h, tl) in enumerate(items):
                mushroom(m, P + 'Caps', P + 'Stems', P + 'Spots', b, r, h, tl, seed=40 + i, capmat='cap_glow', spotmat='glow_pink')
            lichen(m, P + 'Lichen', [(x, H - .06, R.uniform(-.05, .07)) for x in np.linspace(-W, W, 10)], R, 'cap_purple', .06, .22)
            for (x, z) in ((-.95, .6), (W + .3, .6), (.2, .85)):
                for j in range(3):
                    crystal(m, P + 'Crystals', 'crystal_purple', (x + R.uniform(-.07, .07), 0, z + R.uniform(-.07, .07)), (R.uniform(-.4, .4), 1, R.uniform(-.4, .4)), R.uniform(.025, .04), R.uniform(.1, .24), 5)
        else:
            for s in (-1, 1): dragon_neck(m, P, (s * W, H + .03, 0), s, k=.8)
            for x in np.linspace(-W - .1, W + .1, 14):
                crystal(m, P + 'Icicles', 'ice', (x, H - .07, R.uniform(-.04, .04)), (0, -1, 0), .02, R.uniform(.06, .22), 4)
            for x in np.linspace(-W + .1, W - .1, 8):
                crystal(m, P + 'Icicles', 'ice', (x, 1.26, R.uniform(-.03, .03)), (0, -1, 0), .015, R.uniform(.04, .12), 4)
            snow(m, P + 'Snow', [((x, H + .07, 0), (.24, .045, .065), (0, .035)) for x in (-.7, -.25, .25, .7)] +
                 [((W + .5, 1.035, .25), (.13, .04, .08), (.035, .035))])
    return m


# ================================================================== EISDESTILLERIE 2.0
def build_distillery_v2(newmodel, glyph, mushroom, crystal, dragon_neck, skull, PALETTE):
    m = newmodel('VFP_IceDistillery', list(PALETTE.keys()))
    R = random.Random(9)
    fx, cx = -.55, .42                    # Brennblase, Kuehler
    # ---- Steinofen mit Feueroeffnung vorne
    for layer, (y, rr, sz) in enumerate(((.1, .44, .15), (.3, .42, .14))):
        for i in range(11):
            a = 2 * math.pi * i / 11 + layer * .28
            if 1.15 <= a <= 2.0 and layer == 0: continue
            s = R.uniform(.85, 1.15)
            m.add('B_Base', 'stone', jitter(sphere(1, 9, 7), .12, i + layer * 20), pos=(fx + rr * math.cos(a), y, rr * math.sin(a)), scl=(sz * 1.2 * s, sz * .8, sz * s), rot=(0, -math.degrees(a), 0), flat=True)
    m.add('B_Base', 'stone_dark', cyl(.42, .06, 14), pos=(fx, .4, 0))
    m.add('B_Base', 'stone', jitter(sphere(1, 7, 5), .1, 5), pos=(fx, .3, .42), scl=(.2, .07, .1), flat=True)
    m.add('B_Embers', 'ember', sphere(.14, 8, 5), pos=(fx, .06, .12), scl=(1.2, .45, 1))
    for k in range(3): m.add('B_Embers', 'wood_dark', cyl(.035, .3, 6), pos=(fx - .12 + k * .12, .07, .0), rot=(90, k * 20, 0))
    # ---- Kupferblase mit Haube und Hals
    prof = [(0, 0), (.3, 0), (.37, .12), (.39, .3), (.36, .46), (.26, .58), (.12, .66), (.1, .72), None, (.1, .72), (.13, .74), (.13, .8), (0, .82)]
    m.add('B_Flask', 'copper', lathe(prof, 28), pos=(fx, .43, 0))
    for y in (.52, .7, .87):
        m.add('B_Flask', 'iron', torus(.38 if y < .8 else .34, .016, 22, 4), pos=(fx, y, 0))
    for s in (-1, 1): m.add('B_Flask', 'iron', torus(.06, .016, 10, 4), pos=(fx + s * .39, .7, 0), rot=(0, 0, 90))
    strands(m, 'B_Flask', 'copper_dark', (fx, .55, 0), (fx, .85, 0), .385, turns=2, n=2, w=.012, t0=0, t1=1)
    # ---- Holzrahmen fuer den Kuehler
    for s in (-1, 1):
        log(m, 'B_Frame', 'wood', (cx + s * .34, 0, -.05), (cx + s * .32, 1.62, -.05), .06, seed=20 + s, bumps=3)
        strands(m, 'B_Carving', 'wood_dark', (cx + s * .34, 0, -.05), (cx + s * .32, 1.62, -.05), .06, turns=3, t0=.1, t1=.6)
        wraps(m, 'B_Rope', 'rope', (cx + s * .33, 1.5, -.05), (1, 0, 0), .085, n=2, r=.014)
    log(m, 'B_Frame', 'wood_dark', (cx - .48, 1.58, -.05), (cx + .48, 1.58, -.05), .055, seed=24, bumps=3)
    log(m, 'B_Frame', 'wood_dark', (cx - .36, .08, -.05), (cx + .36, .08, -.05), .05, seed=25, bumps=2)
    # ---- Rohr von der Blase ueber den Rahmen, Kuehlschlange, Auslauf in den Krug
    m.add('B_Pipes', 'copper', tube([(fx, 1.24, 0), (fx, 1.4, 0), (fx + .12, 1.52, 0), (cx - .2, 1.5, 0), (cx - .1, 1.42, 0), (cx - .05, 1.32, .05)], .036, seg=7, smooth=4))
    m.add('B_Pipes', 'iron', torus(.045, .014, 10, 4), pos=(fx, 1.38, 0))
    m.add('B_Coil', 'copper', tube(helix(cx, 0, .27, 1.3, .38, 3.5, 84, a0=1.2), .026, seg=6))
    m.add('B_Pipes', 'copper', tube([(cx + .27 * math.cos(1.2 + 3.5 * 6.283), .38, .27 * math.sin(1.2 + 3.5 * 6.283)), (cx + .2, .32, .38), (cx + .2, .3, .5)], .024, seg=6, smooth=3))
    jar(m, 'B_Props', (cx + .2, 0, .58), .26, .11, lid=False)
    for (x, z, h) in ((-.1, .62, .16), (.02, .7, .12)):
        m.add('B_Props', 'glass', lathe([(0, 0), (.04, 0), (.045, h * .6), (.016, h * .8), (.016, h), (0, h)], 8), pos=(x, 0, z))
        m.add('B_Props', 'cloth', cyl(.018, .025, 6), pos=(x, h, z))
    anchor = runestone(m, 'B_Runestone', (cx + .82, 0, .1), yaw=-22, h=.95, w=.28, d=.15, seed=12)
    m.add('B_Lantern', 'iron', tube([(cx - .32, 1.58, -.05), (cx - .32, 1.4, .05)], .008, seg=4))
    THEME = {2: ('glow_green', 'water_green'), 3: ('glow_pink', 'crystal_purple'), 4: ('glow_blue', 'ice')}
    for n in (2, 3, 4):
        P = 'S%d_' % n; R = random.Random(300 + n); rune, core = THEME[n]
        sign_glyph(m, glyph, P + 'Rune', rune, anchor, s=.7)
        if n == 2:   # Holzbottich mit trueb-gruenem Wasser
            m.add(P + 'Core', 'wood', lathe([(0, .12), (.22, .12), (.24, 1.2), (.21, 1.2), (.2, .16), (0, .16)], 14), pos=(cx, 0, -.05))
            for y in (.3, .7, 1.1): m.add(P + 'Core', 'iron', torus(.235, .012, 18, 4), pos=(cx, y, -.05))
            m.add(P + 'Liquid', 'water_green', cyl(.205, .02, 14), pos=(cx, 1.16, -.05))
            skull(m, P, (cx, 1.75, -.02), k=.65)
            lichen(m, P + 'Moss', [(x, 1.53, -.05 + R.uniform(-.04, .06)) for x in np.linspace(cx - .45, cx + .45, 9)], R, 'moss', .08, .26)
            vine(m, P + 'Vines', (cx - .34, 0, -.05), (cx - .32, 1.6, -.05), .08, R, turns=1.8)
            cattails(m, P + 'Cattails', (fx - .45, 0, .35), R, 4); cattails(m, P + 'Cattails', (cx + 1.1, 0, -.1), R, 3)
            for i in range(6): m.add(P + 'Moss', 'moss', sphere(1, 6, 4), pos=(fx + R.uniform(-.4, .4), .42, R.uniform(-.35, .35)), scl=(.1, .04, .08), flat=True)
        elif n == 3:   # leuchtender lila Kristall
            m.add(P + 'Core', 'crystal_purple', lathe([(0, .12), (.15, .2), (.19, .55), (.17, .95), (.1, 1.18), (0, 1.25)], 6), pos=(cx, 0, -.05), flat=True)
            for j in range(4):
                crystal(m, P + 'Core', 'crystal_purple', (cx + R.uniform(-.1, .1), .15, -.05 + R.uniform(-.1, .1)), (R.uniform(-.5, .5), 1, R.uniform(-.5, .5)), .06, R.uniform(.3, .5), 6)
            mushroom(m, P + 'Caps', P + 'Stems', P + 'Spots', (cx, 1.6, -.05), .3, .18, (0, 0, 4), seed=60, capmat='cap_glow', spotmat='glow_pink')
            mushroom(m, P + 'Caps', P + 'Stems', P + 'Spots', (cx - .32, 1.4, .02), .12, .08, (0, 0, 30), seed=61, capmat='cap_glow', spotmat='glow_pink')
            lichen(m, P + 'Lichen', [(x, 1.53, -.05) for x in np.linspace(cx - .4, cx + .4, 7)], R, 'cap_purple', .06, .2)
            for (x, z) in ((fx - .4, .45), (cx + 1.0, .5), (fx + .1, .6)):
                for j in range(3):
                    crystal(m, P + 'Crystals', 'crystal_purple', (x + R.uniform(-.07, .07), 0, z + R.uniform(-.07, .07)), (R.uniform(-.4, .4), 1, R.uniform(-.4, .4)), R.uniform(.025, .04), R.uniform(.1, .22), 5)
        else:          # Eisblock
            for (sz, y, ry, rz, sd) in (((.46, .42, .44), .33, 8, 2, 4), ((.42, .38, .4), .72, -14, -4, 5), ((.36, .34, .36), 1.07, 22, 5, 6), ((.2, .18, .2), 1.32, -30, 12, 7)):
                m.add(P + 'Core', 'ice', jitter(box(sz), .035, sd), pos=(cx, y, -.05), rot=(0, ry, rz), flat=True)
            m.add(P + 'Core', 'ice_deep', jitter(box((.32, 1.05, .32)), .03, 8), pos=(cx, .66, -.05), rot=(0, 5, 0), flat=True)
            for (y, rz, w, dx) in ((.25, 25, .3, -.04), (.47, -35, .26, .05), (.58, 60, .18, -.08), (.86, -20, .28, .02), (1.0, 40, .2, .07), (1.18, -55, .16, -.03)):
                m.add(P + 'Cracks', 'ice_deep', box((w, .012, .01)), pos=(cx + dx, y, -.05 + .225), rot=(0, 0, rz))
                m.add(P + 'Cracks', 'ice_deep', box((.01, .012, w * .8)), pos=(cx + .235, y + .04, -.05 + dx), rot=(rz * .7, 0, 0))
            dragon_neck(m, P, (cx + .32, 1.6, -.05), 1, k=.7)
            for x in np.linspace(cx - .45, cx + .45, 8):
                crystal(m, P + 'Icicles', 'ice', (x, 1.52, -.05 + R.uniform(-.03, .03)), (0, -1, 0), .02, R.uniform(.06, .2), 4)
            for a in np.linspace(0, 6.28, 9, endpoint=False):
                crystal(m, P + 'Icicles', 'ice', (fx + .4 * math.cos(a), .42, .4 * math.sin(a)), (0, -1, 0), .015, R.uniform(.05, .12), 4)
            snow(m, P + 'Snow', [((fx, 1.265, 0), (.11, .035, .11), (.02, .02)), ((cx - .2, 1.635, -.05), (.22, .04, .05), (0, .03)), ((cx + .12, 1.635, -.05), (.16, .035, .05), (0, .03)), ((cx + .82, .985, .1), (.12, .04, .08), (.035, .035))] +
                 [((x, .03, z), (.2, .04, .16)) for (x, z) in ((fx - .5, .4), (cx + .5, .55), (-.05, .4))])
    return m
