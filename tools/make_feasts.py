"""3D-Modelle fuer Festmahl-Platten und Siegesmaehler als Gegenstand am Boden (ab 2.0), siehe feasts_v2.py.
Aufruf: python make_feasts.py  -> Models/VFP_<Id>.obj/.mtl + preview_feasts.png"""
import os
from PIL import Image
from meshlib import render
import make_dishes as D
import feasts_v2 as F
D.MATS.update(F.MATS)

if __name__ == '__main__':
    T = 300; tiles = []
    for f in F.ALL:
        mdl = f(D.M); n = mdl.export(D.OUT); print('%-28s %5d Dreiecke' % (mdl.name, n))
        tiles.append(render(mdl, 20, -32, size=T, center=(0, .06, 0), dist=5.2, zoom=5.0))
    im = Image.new('RGB', (T * 4, T * 3), (14, 20, 22))
    for i, t in enumerate(tiles): im.paste(t, ((i % 4) * T, (i // 4) * T))
    im.save(os.path.join(D.HERE, 'preview_feasts.png'))
