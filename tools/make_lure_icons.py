"""Icons der 8 Koeder in 3 Stufen (ab 2.4.2) aus den gemalten Bildern in Konzept/Gerichte/Koeder.
Sterne oben rechts = Sterne der Gegner, die der Koeder anlockt: Stufe 1 keiner, Stufe 2 einer, Stufe 3 zwei.
Aufruf: python make_lure_icons.py -> Icons/Lure_<Id>.png, Lure_<Id>_2.png, Lure_<Id>_3.png"""
import math, os
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'Konzept', 'Gerichte', 'Koeder'); OUT = os.path.join(HERE, '..', 'Icons')
FILES = ['K1_GameLure', 'K2_ForestLure', 'K3_BloodLure', 'K4_WolfLure', 'K5_FulingCake', 'K6_CrawlerLure', 'K7_EmberLure', 'K8_FrostLure']


def star(size):
    """Goldener Stern mit dunklem Rand, 4-fach gerechnet und verkleinert."""
    s = size * 4; im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = s / 2
    def pts(r, k=.46): return [(c + (r if i % 2 == 0 else r * k) * math.sin(math.pi * i / 5), c - (r if i % 2 == 0 else r * k) * math.cos(math.pi * i / 5)) for i in range(10)]
    d.polygon(pts(s * .50, .52), fill=(38, 24, 10, 255))
    p = pts(s * .38); d.polygon(p, fill=(246, 186, 52, 255))
    for i in range(10):     # Facetten: abwechselnd hell und dunkel
        d.polygon([(c, c), p[i], p[(i + 1) % 10]], fill=(255, 222, 112, 255) if i % 2 else (226, 146, 28, 255))
    return im.resize((size, size), Image.LANCZOS)


if __name__ == '__main__':
    st = star(150)
    for f in FILES:
        im = Image.open(os.path.join(SRC, f + '.png')).convert('RGBA')
        a = im.getchannel('A').point(lambda v: 0 if v < 12 else v); im.putalpha(a)
        im = im.crop(a.getbbox()); k = 480 / max(im.size)
        im = im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS)
        base = Image.new('RGBA', (512, 512), (0, 0, 0, 0)); base.alpha_composite(im, ((512 - im.size[0]) // 2, (512 - im.size[1]) // 2))
        name = 'Lure_' + f.split('_')[1]
        for tier in (1, 2, 3):
            o = base.copy()
            for i in range(tier - 1): o.alpha_composite(st, (512 - 150 - i * 118, 0))
            if tier > 1: o = o.resize((256, 256), Image.LANCZOS)     # spart 5 MB in der DLL, im Spiel ist das Icon rund 64 px gross
            o.save(os.path.join(OUT, name + ('' if tier == 1 else '_%d' % tier) + '.png'), optimize=True)
    print('24 Icons')
