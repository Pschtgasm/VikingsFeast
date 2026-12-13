"""3D-Modelle und vorlaeufige Icons der Kampfrationen (ab 2.0.1), siehe rations_v2.py.
Aufruf: python make_rations.py           -> Models/VFP_Ration_<Id>.obj/.mtl + preview_rations.png
        python make_rations.py --icons   -> zusaetzlich Icons/Ration_<Id>.png (512x512, transparent; Platzhalter,
                                            bis die gemalten Icons nach Konzept/Gerichte/Prompts_Rationen.md da sind)"""
import os, sys
import numpy as np
from PIL import Image
from meshlib import render
import make_dishes as D
import rations_v2 as RV
D.MATS.update(RV.MATS)

BG = ((14, 20, 22), (14, 20, 22))


def icon(mdl, path):
    """Rendert vor einfarbigem Hintergrund und stellt ihn transparent (Farbabstand), dazu ein weicher Rand."""
    im = render(mdl, 25, -38, size=512, center=(0, .03, 0), dist=5.2, zoom=7.2, bg=BG).convert('RGBA')
    a = np.asarray(im).astype(np.int16)
    diff = np.abs(a[..., :3] - np.array(BG[0])).sum(axis=2)
    alpha = np.clip((diff - 6) * 18, 0, 255).astype(np.uint8)
    a = a.astype(np.uint8); a[..., 3] = alpha
    img = Image.fromarray(a, 'RGBA')
    box = img.getbbox()                      # auf den Inhalt zuschneiden und auf 470 px einpassen
    if box:
        img = img.crop(box); k = 470 / max(img.size)
        img = img.resize((max(1, round(img.size[0] * k)), max(1, round(img.size[1] * k))), Image.LANCZOS)
    out = Image.new('RGBA', (512, 512), (0, 0, 0, 0))
    out.paste(img, ((512 - img.size[0]) // 2, (512 - img.size[1]) // 2), img)
    out.save(path)


if __name__ == '__main__':
    T = 300; tiles = []
    icons = '--icons' in sys.argv
    for f in RV.ALL:
        mdl = f(D.M); n = mdl.export(D.OUT); print('%-30s %5d Dreiecke' % (mdl.name, n))
        tiles.append(render(mdl, 25, -38, size=T, center=(0, .03, 0), dist=5.2, zoom=7.2))
        if icons: icon(mdl, os.path.join(D.HERE, '..', 'Icons', mdl.name.replace('VFP_', '') + '.png'))
    im = Image.new('RGB', (T * 4, T * 2), (14, 20, 22))
    for i, t in enumerate(tiles): im.paste(t, ((i % 4) * T, (i // 4) * T))
    im.save(os.path.join(D.HERE, 'preview_rations.png'))
