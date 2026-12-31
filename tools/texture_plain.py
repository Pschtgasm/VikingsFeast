"""Gibt Modellen, die nicht ueber meshlib.Model entstehen (Metflasche, Rezeptrolle, Brennholz), Textur-Lage und Normalen
und packt sie als .vfm. Nach make_flask.py / make_scroll.py ausfuehren; mehrfach ausfuehrbar."""
import os
import numpy as np
from meshlib import Model, box_uv
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Models')
def convert(name, k=1.0):
    m = Model(name); V = []; parts = []
    for l in open(os.path.join(OUT, name + '.mtl')):
        t = l.split()
        if t[:1] == ['newmtl']: mat = t[1]
        elif t[:1] == ['Kd']: kd = tuple(map(float, t[1:4]))
        elif t[:1] == ['Ke']: m.mat(mat, kd, tuple(map(float, t[1:4])))
    m.tex = {a: (b, d * k) for a, (b, d) in m.tex.items()} or {'_': ('wood', 1)}
    for l in open(os.path.join(OUT, name + '.obj')):
        t = l.split()
        if t[:1] == ['v']: V.append([float(x) for x in t[1:4]])
        elif t[:1] == ['o']: parts.append([t[1], '', []])
        elif t[:1] == ['usemtl']: parts[-1][1] = t[1]
        elif t[:1] == ['f']: parts[-1][2].append([int(x.split('/')[0]) - 1 for x in t[1:4]])
    V = np.array(V)
    for n, mat, F in parts:
        F = np.array(F); F = F[np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1) > 1e-9]   # ohne Flaeche: weg
        ids, inv = np.unique(F, return_inverse=True); v = V[ids]; F = inv.reshape(-1, 3)
        if n in m.parts: n = n + '_' + mat          # z. B. F_Logs mit zwei Materialien
        m.parts[n] = {'mat': mat, 'V': [v], 'F': [F], 'n': len(v), 'UV': [box_uv(v, F)], 'flat': [False] * len(F)}
    return m
if __name__ == '__main__':
    for n, k in (('VFP_MeadFlask', .3), ('VFP_Scroll', .7), ('VFP_FireLogs', .3)): print(n, convert(n, k).export(OUT))
