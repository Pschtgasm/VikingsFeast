"""Kleine Mesh-Bibliothek: Primitive, OBJ/MTL-Export und Software-Renderer fuer Vorschaubilder."""
import gzip, math, os, re, struct
import numpy as np
from PIL import Image

# ---------------------------------------------------------------- Transformationen
def rotm(rx=0, ry=0, rz=0):
    a, b, c = [math.radians(v) for v in (rx, ry, rz)]
    Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Rz @ Ry @ Rx

def look_rot(d):
    """Rotation, die +Y auf Richtung d dreht."""
    d = np.array(d, float); d /= np.linalg.norm(d)
    y = np.array([0, 1, 0.])
    v = np.cross(y, d); c = float(y @ d)
    if np.linalg.norm(v) < 1e-9:
        return np.eye(3) if c > 0 else rotm(180, 0, 0)
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + vx + vx @ vx * (1 / (1 + c))

# ---------------------------------------------------------------- Primitive (V, F)
class Prim(tuple):
    """(V, F) mit Textur-Lage je Dreiecksecke in Metern (uv: F x 3 x 2, v = Faserrichtung); uv=None -> Kasten-Projektion."""
    uv = None

def _clean(V, F, uv=None):
    V = np.array(V, float); F = np.array(F, int)
    if uv is not None: uv = np.array(uv, float)
    if len(F):
        a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
        area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
        F = F[area > 1e-10]
        if uv is not None: uv = uv[area > 1e-10]
    p = Prim((V, F)); p.uv = uv
    return p

def lathe(profile, seg=12):
    """profile: Liste (r,y); None = Bruch (harte Kante, neue Vertexringe)."""
    V, F, prev, UV = [], [], None, []
    rmax = max([p[0] for p in profile if p is not None] + [1e-6]); arc = 0.0; last = None
    for p in profile:
        if p is None:
            prev = None; continue
        r, y = p; start = len(V)
        ds = 0.0 if last is None else math.hypot(r - last[0], y - last[1])
        for j in range(seg):
            a = 2 * math.pi * j / seg
            V.append((r * math.cos(a), y, r * math.sin(a)))
        if prev is not None:
            for j in range(seg):
                j2 = (j + 1) % seg
                a, b, c, d = prev + j, prev + j2, start + j, start + j2
                F += [(a, b, d), (a, d, c)]
                if abs(y - last[1]) < .35 * abs(r - last[0]):     # flacher Ring (Deckel, Boden): von oben projiziert
                    q = [(V[i][0], V[i][2]) for i in (a, b, c, d)]
                else:                                              # Mantel: abgewickelt
                    u0, u1 = 2 * math.pi * rmax * j / seg, 2 * math.pi * rmax * (j + 1) / seg
                    q = [(u0, arc), (u1, arc), (u0, arc + ds), (u1, arc + ds)]
                UV += [(q[0], q[1], q[3]), (q[0], q[3], q[2])]
        arc += ds; last = (r, y)
        prev = start
    return _clean(V, F, UV)

def cyl(r, h, seg=10, r2=None):
    r2 = r if r2 is None else r2
    return lathe([(0, 0), (r, 0), None, (r, 0), (r2, h), None, (r2, h), (0, h)], seg)

def cone(r, h, seg=10):
    return cyl(r, h, seg, 0.0)

def sphere(r=1.0, seg=10, rings=7):
    prof = [(r * math.sin(math.pi * i / rings), -r * math.cos(math.pi * i / rings)) for i in range(rings + 1)]
    return lathe(prof, seg)

def dome(R, H, seg=12, rings=5, lip=0.05):
    top = [(R * math.sin(t), H * math.cos(t)) for t in np.linspace(0, math.pi / 2, rings + 1)]
    return lathe(top + [(R * .93, -lip), (R * .3, -.005), (0, -.005)], seg)

def box(size):
    sx, sy, sz = size; h = np.array([sx, sy, sz]) / 2
    V, F = [], []
    for ax in range(3):
        for s in (1, -1):
            n = np.zeros(3); n[ax] = s
            u = np.zeros(3); u[(ax + 1) % 3] = 1
            v = np.zeros(3); v[(ax + 2) % 3] = 1
            quad = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            if s < 0: quad = quad[::-1]
            i0 = len(V)
            for (a, b) in quad:
                V.append((n * h[ax] + u * a * h[(ax + 1) % 3] + v * b * h[(ax + 2) % 3]))
            F += [(i0, i0 + 1, i0 + 2), (i0, i0 + 2, i0 + 3)]
    return _clean(V, F)

def torus(R, r, segU=20, segV=8):
    V, F, UV = [], [], []
    for i in range(segU):
        a = 2 * math.pi * i / segU
        for j in range(segV):
            b = 2 * math.pi * j / segV
            V.append(((R + r * math.cos(b)) * math.cos(a), r * math.sin(b), (R + r * math.cos(b)) * math.sin(a)))
    for i in range(segU):
        for j in range(segV):
            a = i * segV + j; b = ((i + 1) % segU) * segV + j
            c = i * segV + (j + 1) % segV; d = ((i + 1) % segU) * segV + (j + 1) % segV
            F += [(a, b, d), (a, d, c)]
            u0, u1 = 2 * math.pi * r * j / segV, 2 * math.pi * r * (j + 1) / segV; v0, v1 = 2 * math.pi * R * i / segU, 2 * math.pi * R * (i + 1) / segU
            UV += [((u0, v0), (u0, v1), (u1, v1)), ((u0, v0), (u1, v1), (u1, v0))]
    return _clean(V, F, UV)

def _catmull(pts, sub):
    P = [pts[0]] + list(pts) + [pts[-1]]; out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = [np.array(P[k], float) for k in (i - 1, i, i + 1, i + 2)]
        for s in range(sub):
            t = s / sub
            out.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(np.array(pts[-1], float))
    return np.array(out)

def tube(path, radii, seg=6, smooth=0, caps=True, uvoff=0.0):
    path = np.array(path, float)
    n0 = len(path)
    if np.isscalar(radii): radii = [radii] * n0
    if smooth:
        newp = _catmull(path, smooth)
        tt = np.linspace(0, 1, n0); t2 = np.linspace(0, 1, len(newp))
        radii = np.interp(t2, tt, radii); path = newp
    radii = np.array(radii, float); n = len(path)
    T = np.zeros_like(path)
    for i in range(n):
        a = path[max(i - 1, 0)]; b = path[min(i + 1, n - 1)]
        t = b - a; T[i] = t / np.linalg.norm(t)
    ref = np.array([0, 1, 0.]) if abs(T[0] @ np.array([0, 1, 0.])) < .9 else np.array([1, 0, 0.])
    N = np.cross(T[0], ref); N /= np.linalg.norm(N)
    V, F, UV = [], [], []
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]) + uvoff; rm = float(radii.max())
    for i in range(n):
        if i > 0:
            N = N - (N @ T[i]) * T[i]; N /= np.linalg.norm(N)
        B = np.cross(T[i], N)
        for j in range(seg):
            a = 2 * math.pi * j / seg
            V.append(path[i] + radii[i] * (math.cos(a) * N + math.sin(a) * B))
    for i in range(n - 1):
        for j in range(seg):
            j2 = (j + 1) % seg
            a, b, c, d = i * seg + j, i * seg + j2, (i + 1) * seg + j, (i + 1) * seg + j2
            F += [(a, b, d), (a, d, c)]
            u0, u1 = 2 * math.pi * rm * j / seg, 2 * math.pi * rm * (j + 1) / seg
            UV += [((u0, arc[i]), (u1, arc[i]), (u1, arc[i + 1])), ((u0, arc[i]), (u1, arc[i + 1]), (u0, arc[i + 1]))]
    if caps:
        for end in (0, n - 1):
            c0 = len(V); V.append(path[end]); base = len(V)
            ring = [V[end * seg + j] for j in range(seg)]
            V.extend(ring)
            for j in range(seg):
                j2 = (j + 1) % seg
                F.append((c0, base + j, base + j2) if end == n - 1 else (c0, base + j2, base + j))
                e0, e1 = [(radii[end] * math.cos(q), radii[end] * math.sin(q)) for q in (2 * math.pi * j / seg, 2 * math.pi * (j + 1) / seg)]
                UV.append(((0, 0), e0, e1) if end == n - 1 else ((0, 0), e1, e0))
    return _clean(V, F, UV)

def loft(path, sizes, seg=12, power=1.0, smooth=0, caps=True):
    """Schlauch entlang +X mit eigener Hoehe/Breite je Stelle: path (x,y,z), sizes (halbe Hoehe, halbe Breite). power<1 = kantiger."""
    path = np.array(path, float); sizes = np.array(sizes, float); n0 = len(path)
    if smooth:
        newp = _catmull(path, smooth); t = np.linspace(0, 1, n0); t2 = np.linspace(0, 1, len(newp))
        sizes = np.stack([np.interp(t2, t, sizes[:, k]) for k in (0, 1)], 1); path = newp
    unit, F = tube(np.stack([np.arange(len(path)), np.zeros(len(path)), np.zeros(len(path))], 1), 1.0, seg=seg, caps=caps); n = len(path)
    V = unit.copy()
    for k, v in enumerate(unit):
        i = int(round(v[0])); y, z = v[1], v[2]
        y, z = [math.copysign(abs(q) ** power, q) for q in (y, z)]
        V[k] = path[i] + np.array([0, y * sizes[i, 0], z * sizes[i, 1]])
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]); rm = float(sizes.max()); UV = []
    for t in F:
        q = [(math.atan2(unit[i][2], unit[i][1]), i) for i in t]; a0 = q[0][0]
        UV.append([(((a - a0 + math.pi) % (2 * math.pi) - math.pi + a0) * rm, arc[int(round(unit[i][0]))]) for a, i in q])
    return _clean(V, F, UV)

def helix(cx, cz, R, y0, y1, turns, steps=72, a0=0.0):
    pts = []
    for i in range(steps + 1):
        t = i / steps; a = a0 + turns * 2 * math.pi * t
        pts.append((cx + R * math.cos(a), y0 + (y1 - y0) * t, cz + R * math.sin(a)))
    return pts

def jitter(prim, amp, seed=0):
    """Verschiebt Vertices radial; Position-abhaengig, damit gemeinsame Punkte zusammenbleiben."""
    V, F = prim; V = V.copy()
    for i, p in enumerate(V):
        h = math.sin(p[0] * 12.9898 + p[1] * 78.233 + p[2] * 37.719 + seed * 4.1) * 43758.5453
        h = h - math.floor(h)
        n = np.linalg.norm(p)
        if n > 1e-9: V[i] = p * (1 + amp * (h * 2 - 1))
    out = Prim((V, F)); out.uv = None      # verformte Steine: Kasten-Projektion ohne Nahtstelle
    return out

def box_uv(V, F):
    """Kasten-Projektion je Dreieck; die laengste Achse des Teils ist die Faserrichtung (v)."""
    ext = V.max(0) - V.min(0); long = int(np.argmax(ext)); others = [i for i in range(3) if i != long]
    n = np.abs(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])); ax = n.argmax(1); P = V[F]
    uv = np.zeros((len(F), 3, 2))
    for a in range(3):
        m = ax == a
        if a == long: uv[m] = P[m][:, :, others]
        else: uv[m] = np.stack([P[m][:, :, [i for i in others if i != a][0]], P[m][:, :, long]], -1)
    return uv

def crease_normals(V, F, flat, soft=55.0, hard=28.0):
    """Normale je Ecke: Mittel der Nachbarflaechen am selben Ort, die weniger als den Knickwinkel abweichen."""
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); un = fn / np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]
    _, ids = np.unique(np.round(V * 1e4).astype(np.int64), axis=0, return_inverse=True); ids = ids.reshape(-1)
    at = {}
    for i, t in enumerate(ids[F]):
        for q in t: at.setdefault(q, []).append(i)
    cs, ch = math.cos(math.radians(soft)), math.cos(math.radians(hard)); out = np.zeros((len(F), 3, 3)); at = {k: np.array(v) for k, v in at.items()}
    for i, t in enumerate(ids[F]):
        lim = ch if flat[i] else cs
        for c in range(3):
            nb = at[t[c]]; ok = nb[un[nb] @ un[i] >= lim]
            s = fn[ok].sum(0); l = np.linalg.norm(s); out[i, c] = s / l if l > 1e-12 else un[i]
    return out

# ---------------------------------------------------------------- Modell
class Model:
    def __init__(self, name):
        self.name = name; self.parts = {}; self.mats = {}
        self.tex = {}          # Material -> (Textur, Kacheln je Meter); leer = einfarbiges Modell wie bisher

    _n = 0; auto = True      # auto: Texturen nach FOOD_TEX zuordnen
    def mat(self, name, kd, ke=(0, 0, 0)):
        self.mats[name] = (kd, ke)
        if self.auto and name not in self.tex:
            t = food_tex(name, ke)
            if t: self.tex[name] = t

    def add(self, part, mat, prim, pos=(0, 0, 0), rot=None, scl=(1, 1, 1), flat=False, parent=None):
        uv = getattr(prim, 'uv', None); V, F = prim; V = np.array(V, float) * np.array(scl, float)
        if self.tex:
            sc = np.abs(np.array(scl, float))
            if uv is None or sc.max() / max(sc.min(), 1e-6) > 1.6 or sc.max() < .5: uv = box_uv(V, np.array(F, int))
            uv = uv + np.array([(self._n * .37) % 1, (self._n * .61) % 1]); self._n += 1      # jedes Teil zeigt eine andere Stelle
        if rot is not None:
            R = rot if isinstance(rot, np.ndarray) else rotm(*rot)
            V = V @ R.T
        V = V + np.array(pos, float)
        if parent is not None:
            ppos, prot = parent[0], parent[1]; k = parent[2] if len(parent) > 2 else 1.0
            V = V * k
            V = V @ (prot if isinstance(prot, np.ndarray) else rotm(*prot)).T + np.array(ppos, float)
        F = np.array(F, int)
        vol = np.einsum('ij,ij->i', V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])).sum() / 6
        if vol < 0:
            F = F[:, ::-1]
            if self.tex: uv = uv[:, ::-1]
        if flat:
            V = V[F.reshape(-1)]; F = np.arange(len(V)).reshape(-1, 3)
        if part in self.parts and self.parts[part]['mat'] != mat:
            part = part + '_' + mat          # ein Objekt = ein Material
        p = self.parts.setdefault(part, {'mat': mat, 'V': [], 'F': [], 'n': 0, 'UV': [], 'flat': []})
        p['V'].append(V); p['F'].append(F + p['n']); p['n'] += len(V)
        if self.tex: p['UV'].append(uv); p['flat'] += [flat] * len(F)

    def arrays(self, part):
        p = self.parts[part]
        return np.vstack(p['V']), np.vstack(p['F']), p['mat']

    def corners(self, part):
        """Texturierte Modelle: Ecken mit Lage, Textur-Lage und Normale (weich bis zum Knickwinkel, dahinter harte Kante)."""
        V, F, mat = self.arrays(part); p = self.parts[part]
        if not p.get('UV'):                                  # direkt in parts angelegtes Teil
            p['UV'] = [box_uv(V, F)]; p['flat'] = [True] * len(F)
        uv = np.concatenate(p['UV']); name, dens = self.tex.get(mat, (None, 1.0))
        return V, F, uv * dens, crease_normals(V, F, np.array(p['flat'])), mat

    def export(self, folder):
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, self.name + '.mtl'), 'w') as f:
            for n, (kd, ke) in self.mats.items():
                f.write('newmtl %s\nKd %.3f %.3f %.3f\nKe %.3f %.3f %.3f\n' % ((n,) + tuple(kd) + tuple(ke)) + ('map_Kd %s\n' % self.tex[n][0] if n in self.tex else '') + '\n')
        off = 0; tris = 0
        with open(os.path.join(folder, self.name + '.obj'), 'w') as f:
            f.write('# %s - generated by tools/make_models.py\nmtllib %s.mtl\n' % (self.name, self.name))
            for part in self.parts:
                V, F, mat = self.arrays(part)
                f.write('o %s\nusemtl %s\n' % (part, mat))
                if self.tex:      # jede Ecke = v + vt + vn mit derselben Nummer (so liest es ModelLoader.cs)
                    V, F, uv, nr, mat = self.corners(part)
                    A = np.hstack([V[F.reshape(-1)], uv.reshape(-1, 2), nr.reshape(-1, 3)])
                    key = np.round(A * np.array([1e4] * 3 + [1e3] * 2 + [50] * 3)).astype(np.int64)
                    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); A = A[first]
                    f.write(''.join('v %.4f %.4f %.4f\n' % tuple(r[:3]) for r in A) + ''.join('vt %.3f %.3f\n' % tuple(r[3:5]) for r in A) + ''.join('vn %.2f %.2f %.2f\n' % tuple(r[5:]) for r in A))
                    f.write(''.join('f %d/%d/%d %d/%d/%d %d/%d/%d\n' % tuple(np.repeat(t + 1 + off, 3)) for t in inv.reshape(-1, 3)))
                    off += len(A); tris += len(F); continue
                for v in V: f.write('v %.4f %.4f %.4f\n' % tuple(v))
                for t in F: f.write('f %d %d %d\n' % (t[0] + 1 + off, t[1] + 1 + off, t[2] + 1 + off))
                off += len(V); tris += len(F)
        pack_obj(os.path.join(folder, self.name + '.obj'))
        return tris

# ---------------------------------------------------------------- Oberflaechen fuer Gerichte usw. (Stationen: TEX in make_models.py)
# Reihenfolge zaehlt: erster Treffer im Materialnamen. (Textur, Kacheln je Modell-Meter; Gerichte sind ca. 0,3 m breit)
FOOD_TEX = [
    (r'^(l_)?(eye|eye_.*|eyeball|void|wire|glass|liquid.*|seal.*)$|glow|rune|carve$|steam|smoke_grey|wisp_glow|lure$|ember$|ember_crack|dew_drop|vein|frost_fleck|potion|slit|ghost_glow', None),
    (r'tusk|claw', ('bone', 7.0)),
    (r'angler|frog|tick', ('leather', 8.0)),
    (r'leaf|vine_stem|onion_(cut|in|red)|^onion$|turnip', ('veg', 7.0)),
    (r'spice|seed', ('porridge', 9.0)),
    (r'smokepuff|puffball|mush_slice', ('mushroom', 7.0)),
    (r'_slice|_fat$|lox_edge', ('meat', 8.0)),
    (r'roast_char|crust', ('crust', 6.0)),
    (r'^cream_', ('broth', 5.0)),
    (r'bowl_|^wood|_wood|birch|stick|skewer|haft|drift|board|plate_dark|barrel|bark|^cork$|root$', ('wood', 5.0)),
    (r'cord|rope|string|^thread|stitch', ('rope', 14.0)),
    (r'sack|linen|cloth|sail|paper|label|ribbon|pouch|wool|silk|l_mist', ('cloth', 7.0)),
    (r'leather|hide|l_char', ('leather', 7.0)),
    (r'fur|feather', ('fur', 7.0)),
    (r'iron|copper|^edge|wire', ('metal', 7.0)),
    (r'clay|^rust|jar$|bowl|plate|zig_paint', ('clay', 6.0)),
    (r'stone|proustite|charcoal|char$', ('stone', 6.0)),
    (r'^ice|_ice|crystal|frost_bit|jelly', ('ice', 6.0)),
    (r'sugar|salt$|snow|frost|icing|cream$|foam|flour|egg_white', ('snow', 6.0)),
    (r'broth|soup|brew|sud|slime|jam|honey|glaze|caramel|sauce|egg_yolk|yolk|resin|mead|moon_swirl', ('broth', 5.0)),
    (r'fish_flesh|fish_grill|belly', ('meat', 9.0)),
    (r'fish|scale|puffer|serpent_grill', ('scales', 8.0)),
    (r'bone|tusk|teeth|antler|beechnut|shell', ('bone', 7.0)),
    (r'roast_cut|meat|venison|_in$|cut$|mince|jerky|l_fat|^fat|bacon|roulade|sausage_cut|asksvin_slice|dark_cut|ham', ('meat', 8.0)),
    (r'boar|roast|crust|crisp|patty|sausage|saus|skin|cavity|dark_rim|sear|bonemaw|grill|asksvin|hen|kebab|wolf|spice', ('crust', 6.0)),
    (r'bread|biscuit|bun|cake|sponge|crumb|loaf|ginger|bar$|dough|cube|cookie', ('bread', 6.0)),
    (r'porridge|oat|mash|ragout|stew|barley|grain|wheat|seed|feed|flake|puff|sulphur|sulfur', ('porridge', 7.0)),
    (r'shroom|mush|magecap|chanterelle|cap_|l_mage', ('mushroom', 7.0)),
    (r'berry|rasp|blue|cloud|lingon|l_ling|vine|rowan', ('berry', 9.0)),
    (r'.', ('veg', 7.0)),
]
def food_tex(name, ke):
    if sum(ke) > .35 and not re.search(r'soup|broth|brew', name): return None                       # stark leuchtende Teile bleiben glatt
    for pat, t in FOOD_TEX:
        if re.search(pat, name.lower()): return t
    return None

def pack_obj(path):
    """OBJ -> kompakte Datei .vfm (gzip), die der Mod einliest: Teile mit int16-Ecken, Textur-Lage, Normalen, Dreiecken."""
    V, T, N, parts, cur = [], [], [], [], None
    for l in open(path):
        t = l.split()
        if not t: continue
        if t[0] == 'v': V.append([float(x) for x in t[1:4]])
        elif t[0] == 'vt': T.append([float(x) for x in t[1:3]])
        elif t[0] == 'vn': N.append([float(x) for x in t[1:4]])
        elif t[0] == 'o': cur = [t[1], '', []]; parts.append(cur)
        elif t[0] == 'usemtl': cur[1] = t[1]
        elif t[0] == 'f': cur[2].append([int(x.split('/')[0]) - 1 for x in t[1:4]])
    V = np.array(V); tex = len(T) == len(V) == len(N); T = np.array(T); N = np.array(N)
    scale = max(np.abs(V).max() / 32000, 1e-5)
    parts = [p for p in parts if p[2]]
    b = bytearray(b'VFM1' + struct.pack('<fBi', scale, tex, len(parts)))
    def text(s): e = s.encode(); assert len(e) < 128; b.append(len(e)); b.extend(e)
    for name, mat, F in parts:
        F = np.array(F); ids, inv = np.unique(F.reshape(-1), return_inverse=True); assert len(ids) < 65536, name
        text(name); text(mat); b.extend(struct.pack('<ii', len(ids), len(F)))
        b.extend(np.round(V[ids] / scale).astype('<i2').tobytes())
        if tex:
            uv = T[ids]; uv = uv - np.floor(uv.min(0)); assert uv.max() < 63, (name, uv.max())
            b.extend(np.round(uv * 1024).astype('<u2').tobytes()); b.extend(np.round(N[ids] * 127).astype('i1').tobytes())
        b.extend(inv.reshape(-1).astype('<u2').tobytes())
    with open(path[:-4] + '.vfm', 'wb') as f: f.write(gzip.compress(bytes(b), 9, mtime=0))

# ---------------------------------------------------------------- Vorschau-Renderer
_TEX = {}
def _texture(name):
    if name not in _TEX:
        _TEX[name] = np.asarray(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Textures', 'vfp_%s.png' % name))).astype(float) / 255
    return _TEX[name]

def render(model, yaw=30, pitch=20, size=520, ss=2, include=lambda n: True, dist=5.2, center=(0, .9, 0), zoom=1.0, bg=((14, 20, 22), (30, 42, 40))):
    W = size * ss
    img = np.zeros((W, W, 3)); zb = np.full((W, W), -1e9)
    yy = np.linspace(0, 1, W)[:, None]
    for c in range(3): img[:, :, c] = bg[0][c] * (1 - yy) + bg[1][c] * yy
    Ry, Rx = rotm(0, yaw, 0), rotm(-pitch, 0, 0)
    L = np.array([-.45, .75, .5]); L /= np.linalg.norm(L)
    cen = np.array(center)
    scale = W * .46 * zoom / 1.8
    for part in model.parts:
        if not include(part): continue
        tx = None
        if model.tex:
            V, F, uvs, nrm, mat = model.corners(part); name = model.tex.get(mat, (None,))[0]
            if name:
                tx = _texture(name); nrm = nrm @ Ry.T @ Rx.T; Lv = L @ Ry.T @ Rx.T
        else: V, F, mat = model.arrays(part)
        kd, ke = model.mats[mat]
        P = (V - cen) @ Ry.T @ Rx.T
        depth = dist - P[:, 2]
        sx = W / 2 + scale * P[:, 0] * dist / depth
        sy = W / 2 - scale * (P[:, 1]) * dist / depth
        for ti, t in enumerate(F):
            a, b, c = P[t[0]], P[t[1]], P[t[2]]
            n = np.cross(b - a, c - a); ln = np.linalg.norm(n)
            if ln < 1e-12: continue
            n /= ln
            if n[2] < 0: continue  # Backface-Culling = Winding-Test
            xs = sx[t]; ys = sy[t]
            x0, x1 = int(max(xs.min(), 0)), int(min(xs.max() + 1, W - 1))
            y0, y1 = int(max(ys.min(), 0)), int(min(ys.max() + 1, W - 1))
            if x1 <= x0 or y1 <= y0: continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
            d = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
            if abs(d) < 1e-9: continue
            w0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / d
            w1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / d
            w2 = 1 - w0 - w1
            m = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
            if not m.any(): continue
            z = w0 * P[t[0], 2] + w1 * P[t[1], 2] + w2 * P[t[2], 2]
            sub = zb[y0:y1 + 1, x0:x1 + 1]
            upd = m & (z > sub)
            if not upd.any(): continue
            lam = max(float(n @ (L @ Ry.T @ Rx.T)), 0)
            col = np.array(kd) * (.32 + .75 * lam) + np.array(ke) * .85
            if tx is not None:
                W3 = np.stack([w0[upd], w1[upd], w2[upd]], 1); q = W3 @ uvs[ti]; k = tx.shape[0]
                tc = tx[(np.floor(-q[:, 1] * k).astype(int)) % k, np.floor(q[:, 0] * k).astype(int) % k]
                nn = W3 @ nrm[ti]; nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-9)[:, None]
                col = np.array(kd) * tc[:, :3] / .70 * (.32 + .75 * np.maximum(nn @ Lv, 0) * (.55 + .75 * tc[:, 3]))[:, None] + np.array(ke) * .85
            sub[upd] = z[upd]
            img[y0:y1 + 1, x0:x1 + 1][upd] = np.clip(col, 0, 1) * 255
    im = Image.fromarray(img.astype(np.uint8))
    return im.resize((size, size), Image.LANCZOS) if ss > 1 else im
