# -*- coding: utf-8 -*-
"""Erzeugt die kachelbaren Oberflaechen (Ordner ../Textures) fuer die Stationsmodelle ab 2.5.1.
Je Oberflaeche ein PNG 128x128 (grobe Pixel wie bei Valheim): RGB = Farbmuster (wird im Spiel mit der Materialfarbe multipliziert, Mittelwert MEAN),
Alpha = Hoehe (daraus rechnet der Mod das Relief). V-Richtung (senkrecht) = Faserrichtung.
Aufruf: python make_textures.py"""
import os
import numpy as np
from PIL import Image

N = 256; MEAN = .70
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Textures')
Y, X = np.mgrid[0:N, 0:N] / N

def noise(seed, fx, fy, falloff=1.0):
    """Kachelbares Rauschen: gefiltertes Zufallsfeld, fx/fy = Zellen je Kachel."""
    r = np.random.RandomState(seed).randn(N, N)
    kx = np.fft.fftfreq(N) * N; ky = np.fft.fftfreq(N) * N
    KX, KY = np.meshgrid(kx, ky)
    f = np.exp(-((KX / fx) ** 2 + (KY / fy) ** 2) * falloff)
    n = np.fft.ifft2(np.fft.fft2(r) * f).real
    return (n - n.mean()) / n.std()

def cells(seed, n, sx=1.0, sy=1.0):
    """Kachelbares Zellmuster: Abstand zur naechsten und zweitnaechsten Zelle, Zellnummer."""
    R = np.random.RandomState(seed); P = R.rand(n, 2)
    d = np.empty((n, N, N))
    for i, (px, py) in enumerate(P):
        dx = np.abs(X - px); dx = np.minimum(dx, 1 - dx) * sx
        dy = np.abs(Y - py); dy = np.minimum(dy, 1 - dy) * sy
        d[i] = np.hypot(dx, dy)
    o = np.argsort(d, axis=0); s = np.sort(d, axis=0)
    return s[0], s[1], o[0]

def sig(x): return 1 / (1 + np.exp(-x))
def tint(v, warm):
    """Helle Stellen leicht waermer (warm>0) oder kuehler (warm<0) toenen."""
    c = np.stack([v, v, v], -1); k = (v - v.mean())[..., None] * np.array([warm, 0, -warm]) * .3
    return c + k

def save(name, v, h, warm=.0, contrast=.17, levels=14):
    half = lambda q: q.reshape(N // 2, 2, N // 2, 2).mean((1, 3))
    v, h = half(v), half(h)
    v = (v - v.mean()) / v.std() * contrast + MEAN
    v = np.clip(v, .18, 1.0)
    v = np.round(v * levels) / levels * .55 + v * .45          # leicht gestuft wie gemalte Texturen
    c = np.clip(tint(v, warm), 0, 1)
    h = (h - h.min()) / (h.max() - h.min())
    a = np.dstack([c, .1 + .9 * h])                              # Alpha nie 0, sonst verwerfen Bildprogramme die Farbe
    Image.fromarray((a * 255).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'vfp_%s.png' % name))

def wood(seed, planks=0):
    warp = noise(seed, 3, 2) * .9
    grain = np.sin(2 * np.pi * (X * 13) + warp * 2.6) * .5 + noise(seed + 1, 60, 3) * .75 + noise(seed + 2, 110, 7) * .4
    crack = sig((noise(seed + 3, 34, 2.2) - 1.55) * 7)            # lange dunkle Risse
    blot = noise(seed + 4, 5, 3) * .45
    v = grain * .6 + blot - crack * 3.4
    for (kx, ky, r) in ((.27, .33, .035), (.74, .8, .028)):       # Astloecher
        dx = np.abs(X - kx); dx = np.minimum(dx, 1 - dx); dy = np.abs(Y - ky); dy = np.minimum(dy, 1 - dy)
        q = np.hypot(dx, dy * .55) / r
        v = np.where(q < 3, v * np.clip((q - 1) / 2, 0, 1) + np.sin(q * 5) * .7 * (1 - np.clip((q - 1) / 2, 0, 1)), v)
        v -= 2.2 * np.exp(-q ** 2 * 1.4)
    return v, v - crack * 1.5

def main():
    os.makedirs(OUT, exist_ok=True)
    v, h = wood(10); save('wood', v, h, .25, .19)
    # Stein: Flecken, Koerner, Risse
    a, b, idx = cells(21, 26); cr = sig((.014 - (b - a) + noise(23, 14, 14) * .006) * 260)
    base = noise(24, 6, 6) * .9 + noise(25, 26, 26) * .7 + noise(26, 100, 100) * .55
    v = base - cr * 1.9; save('stone', v, noise(25, 26, 26) * .8 + noise(24, 6, 6) + noise(26, 100, 100) * .25 - cr * 2.6, .12, .15)
    # Metall: gehaemmerte Dellen, Kratzer, Rostflecken
    a, b, idx = cells(31, 150); dent = np.clip(a / .06, 0, 1) ** 2
    scr = sig((noise(33, 9, 70) - 2.7) * 6)
    v = dent * 1.5 + noise(34, 5, 5) * .45 + noise(35, 90, 90) * .35 + scr * 1.6; save('metal', v, dent + noise(34, 8, 8) * .12, .35, .11)
    # Seil: gedrehte Litzen (u quer, v laengs)
    t = np.sin(2 * np.pi * (X * 14 + Y * 18)); v = t + noise(41, 70, 70) * .45; save('rope', v, t, .3, .2)
    # Pflanzen: Blattadern und Flecken
    v = noise(51, 40, 7) * .8 + noise(52, 10, 10) * .8 + noise(53, 90, 60) * .4; save('plant', v, v, .3, .19)
    # Knochen und Geweih: feine Laengsrisse, helle Kanten
    cr = sig((noise(61, 40, 3) - 1.5) * 6); v = noise(62, 7, 4) * .8 + noise(63, 70, 12) * .5 - cr * 2.2; save('bone', v, v - cr, .35, .13)
    # Eis: grosse Facetten, helle Bruchlinien
    a, b, idx = cells(71, 34, 1, .8); R = np.random.RandomState(72).randn(34)
    ln = sig((.010 - (b - a)) * 420); v = R[idx] * .75 + noise(73, 8, 8) * .6 + noise(74, 80, 80) * .25 + ln * 2.0
    save('ice', v, R[idx] * .5 + noise(73, 8, 8) * .4 + ln, -.25, .14)
    # Schuppen (Drachen): versetzte Reihen
    rows, cols = 12, 9; v = np.zeros((N, N)); hs = np.zeros((N, N)); rs = np.random.RandomState(81).randn(rows, cols)
    ry = Y * rows; top = np.floor(ry).astype(int)
    for k in (1, 0):                                               # obere Reihe liegt ueber der unteren
        row = top - k; off = (row % 2) * .5; u = X * cols + off; ci = np.floor(u).astype(int) % cols
        dx = (u % 1) - .5; dy = ry - row                           # dy 0..2 ab Reihenanfang
        q = np.hypot(dx * 1.75, np.maximum(dy - .55, 0) * 1.25); on = q < .92
        sh = 1.15 - q * .75 - .25 * np.abs(dx) + rs[row % rows, ci] * .12 - .8 * sig((q - .84) * 40)
        v = np.where(on, sh, v); hs = np.where(on, 1 - q * .7 + (.35 if k else 0), hs)
    v = v * 2 + noise(82, 60, 60) * .12; save('scales', v, hs, -.2, .17)
    # Schnee: weich mit Koernung
    v = noise(91, 7, 7) * .8 + noise(92, 100, 100) * .6; save('snow', v, noise(91, 7, 7) + noise(92, 60, 60) * .35, -.25, .075)
    # Ton: Drehrillen (quer), Brandflecken
    ri = np.sin(2 * np.pi * (Y * 22 + noise(101, 2, 2) * .12)); v = ri * .5 + noise(102, 5, 5) + noise(103, 90, 90) * .5; save('clay', v, ri + noise(102, 5, 5) * .4, .25, .14)
    # Stoff: Leinwandbindung
    wv = np.sin(2 * np.pi * X * 24) * np.sign(np.sin(2 * np.pi * Y * 12)) + np.sin(2 * np.pi * Y * 24) * .8
    v = wv * .5 + noise(111, 6, 6) * .9 + noise(112, 80, 80) * .4; save('cloth', v, wv, .2, .13)
    # Fleisch: Fasern laengs, Fettadern hell
    fat = sig((noise(121, 16, 3.5) - 1.25) * 6); v = noise(122, 50, 4) * .8 + noise(123, 8, 6) * .6 + fat * 3.2; save('meat', v, noise(122, 50, 4) + fat, -.15, .2)
    # Pilz: Flecken und Rillen
    v = noise(131, 12, 12) + noise(132, 60, 8) * .5 + noise(133, 90, 90) * .35; save('mushroom', v, v, .15, .13)
    food()

def food():
    # Bratenkruste: dunkle Roestflecken, helle Glanzstellen, feine Poren
    ch = sig((noise(141, 9, 7) - .75) * 4); gl = sig((noise(142, 14, 9) - 1.35) * 5)
    v = noise(143, 40, 22) * .55 + noise(144, 100, 100) * .35 - ch * 2.0 + gl * 1.5; save('crust', v, noise(143, 40, 22) * .5 + gl - ch * .6, .35, .19)
    # Brot und Teig: Poren, gebraeunte Flecken, Mehlstaub
    a, b, i = cells(151, 170); po = sig((.016 - a) * 260); fl = sig((noise(152, 16, 16) - 1.2) * 4)
    v = noise(153, 7, 7) * .8 + noise(154, 90, 90) * .35 - po * 1.9 + fl * 1.0; save('bread', v, -po * 2 + noise(153, 12, 12) * .4, .35, .14)
    # Beeren: matter Reif, kleine Kerne
    a, b, i = cells(161, 90); se = sig((.012 - a) * 320); v = noise(162, 9, 9) * .9 + noise(163, 60, 60) * .4 + se * 1.7; save('berry', v, noise(163, 60, 60) * .3 - se, -.1, .15)
    # Gemuese und Blaetter: feine Laengsstreifen, wenig Kontrast
    v = noise(171, 34, 4) * .9 + noise(172, 9, 9) * .7 + noise(173, 100, 60) * .3; save('veg', v, noise(171, 34, 4), .2, .14)
    # Suppe, Honig, Sosse: weiche Schlieren und Fettaugen
    w = noise(181, 5, 5); a, b, i = cells(182, 60); au = np.exp(-((a - .028) / .008) ** 2) * (np.random.RandomState(183).rand(60)[i] > .5)
    v = np.sin(w * 2.6 + noise(184, 9, 9) * .8) + au * 1.5 + noise(185, 90, 90) * .15; save('broth', v, np.sin(w * 2.6) * .4 + au * .5, .35, .12)
    # Brei und Koerner: dichte kleine Klumpen
    a, b, i = cells(191, 260); r = np.random.RandomState(192).randn(260)[i]
    v = np.clip((b - a) / .03, 0, 1) * 1.6 + r * .45 + noise(193, 80, 80) * .3; save('porridge', v, np.clip((b - a) / .035, 0, 1), .3, .16)
    # Fell: kurze Haarbueschel
    v = noise(201, 90, 11) + noise(202, 28, 8) * .8 + noise(203, 6, 5) * .5; save('fur', v, noise(201, 90, 11) + noise(202, 28, 8), .15, .2)
    # Leder: kleine Narben
    a, b, i = cells(211, 320); v = np.clip((b - a) / .02, 0, 1) * 1.2 + noise(212, 7, 7) * .9 + noise(213, 90, 90) * .3; save('leather', v, np.clip((b - a) / .02, 0, 1), .3, .14)

if __name__ == '__main__':
    main()
    fs = sorted(f for f in os.listdir(OUT) if f.endswith('.png')); im = Image.new('RGB', (260 * 7, 260 * 3))
    for i, f in enumerate(fs): im.paste(Image.open(os.path.join(OUT, f)).convert('RGB').resize((256, 256), 0), (260 * (i % 7), 260 * (i // 7)))
    im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'preview_textures.png')); print(fs)
