"""Bildtafeln fuer die Thunderstore-/GitHub-README (ab 2.0): dunkler Rahmen, goldener Titel, neue Icons und Stationsmodelle.
Aufruf: python make_showcase.py  -> docs/images/*_v2.png
Quellen: Icons/*.png, tools/tiles/*.png (aus render_tiles.py; make_showcase.py look = Bilder mit 3D-Modellen)."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
ICONS = os.path.join(ROOT, 'Icons'); OUT = os.path.join(ROOT, 'docs', 'images')
os.makedirs(OUT, exist_ok=True)
FONTS = 'C:/Windows/Fonts/'
def font(name, size):
    try: return ImageFont.truetype(FONTS + name, size)
    except OSError: return ImageFont.load_default()
TITLE = font('georgiab.ttf', 46); NAME = font('georgiab.ttf', 19); SMALL = font('segoeui.ttf', 16); HEAD = font('georgiab.ttf', 22)
GOLD = (236, 214, 160); BORDER = (150, 112, 60); GREY = (196, 196, 200)
BIOME = {'Meadows': (240, 196, 90), 'Black Forest': (150, 200, 110), 'Swamp': (150, 220, 90), 'Mountains': (190, 215, 245),
         'Plains': (245, 200, 110), 'Mistlands': (215, 150, 245), 'Ashlands': (255, 140, 80), 'Deep North': (140, 200, 255),
         'Ocean': (90, 190, 210)}

def canvas(w, h, title):
    y = np.linspace(0, 1, h)[:, None]
    top, bot = np.array([16, 20, 30]), np.array([8, 10, 14])
    arr = (top * (1 - y) + bot * y)[:, None, :].repeat(w, 1).astype(np.uint8)
    im = Image.fromarray(arr.reshape(h, w, 3)); d = ImageDraw.Draw(im)
    d.rectangle((6, 6, w - 7, h - 7), outline=BORDER, width=3); d.rectangle((14, 14, w - 15, h - 15), outline=(70, 56, 36), width=1)
    tw = d.textlength(title, font=TITLE); d.text(((w - tw) / 2, 30), title, font=TITLE, fill=GOLD)
    return im, d

def icon(name, size):
    im = Image.open(os.path.join(ICONS, name + '.png')).convert('RGBA')
    return im.resize((size, size), Image.LANCZOS)

def center_text(d, cx, y, text, fnt, fill, maxw=None):
    """Text zentriert; zu lange Zeilen werden an Leerzeichen umbrochen. Liefert die Hoehe."""
    lines = [text]
    if maxw and d.textlength(text, font=fnt) > maxw:
        words = text.split(); lines = ['']
        for w_ in words:
            t = (lines[-1] + ' ' + w_).strip()
            if d.textlength(t, font=fnt) <= maxw or not lines[-1]: lines[-1] = t
            else: lines.append(w_)
    h = fnt.size + 4
    for i, ln in enumerate(lines):
        d.text((cx - d.textlength(ln, font=fnt) / 2, y + i * h), ln, font=fnt, fill=fill)
    return h * len(lines)

def row_of_cards(fname, title, items, isz=220, cw=280, sub_fill=None):
    """items: (icon, name, sub, farbe)"""
    w = max(1600, cw * len(items) + 80); h = 140 + isz + 110
    im, d = canvas(w, h, title)
    x0 = (w - cw * len(items)) / 2
    for i, (ic, name, sub, col) in enumerate(items):
        cx = x0 + cw * i + cw / 2
        im.paste(icon(ic, isz), (int(cx - isz / 2), 115), icon(ic, isz))
        y = 115 + isz + 10
        y += center_text(d, cx, y, name, NAME, col, cw - 20)
        center_text(d, cx, y + 2, sub, SMALL, GREY, cw - 20)
    im.save(os.path.join(OUT, fname)); print(fname, im.size)

# ---------------------------------------------------------------- 24 Gerichte nach Biom
DISHES = [
    ('Meadows', [('BoarHerbRoast', 'Boar herb roast'), ('BerryMash', 'Forest berry mash'), ('HerbFish', 'Grilled herb fish'), ('ElfdewBowl', 'Elf dew bowl')]),
    ('Black Forest', [('YellowMushroomSoup', 'Yellow mushroom soup'), ('ForestFishPan', 'Forest mushroom fish pan'), ('SeeressBrew', 'Seeress brew')]),
    ('Swamp', [('DraugrStew', 'Draugr meat stew'), ('BloodThistleStew', 'Blood seaweed stew'), ('SwampFishStew', 'Swamp fish stew'), ('WispSoup', "Will-o'-the-wisp soup")]),
    ('Mountains', [('WolfHerbRoast', 'Wolf herb roast'), ('WolfThistleStew', 'Dragon broth'), ('FrostFishRoast', 'Frost fish roast'), ('MoonfrostIce', 'Moonfrost berry ice')]),
    ('Plains', [('GoldenBarleyPorridge', 'Golden barley porridge'), ('PufferBarleyPan', 'Pufferfish barley pan'), ('HeartyFlatbread', 'Hearty flatbread'), ('ShamanPorridge', 'Shaman porridge')]),
    ('Mistlands', [('MagicMushroomCream', 'Magic mushroom cream'), ('AnglerMistSoup', 'Anglerfish mist soup'), ('RoyalMistRagout', 'Royal mist ragout'), ('TickSud', 'Tick broth')]),
    ('Ashlands', [('AsksvinFireRoast', 'Volcanic vulture roast'), ('EmberHerbSoup', 'Ember herb soup'), ('AsksvinEmberFeast', 'Asksvin ember feast')]),
    ('Deep North', [('EternalFrostEssence', 'Essence of eternal frost'), ('MooseBurger', 'Moose burger'), ('NorthernOatPorridge', 'Northern lights oat porridge')]),
    ('Ocean', [('SaltMeat', "Sailor's salt meat"), ('SerpentSkewers', 'Serpent skewers'), ('ShipsBiscuit', "Ship's biscuit"), ('BonemawRoast', 'Bonemaw roast')]),
]
def food_grid():
    cw, isz, rh = 192, 132, 196
    w = cw * len(DISHES) + 64; h = 120 + 44 + rh * 4 + 20
    im, d = canvas(w, h, 'A Feast for Every Biome')
    for c, (biome, dishes) in enumerate(DISHES):
        cx = 32 + cw * c + cw / 2
        center_text(d, cx, 108, biome, HEAD, BIOME[biome])
        d.line((cx - 60, 138, cx + 60, 138), fill=tuple(int(v * .6) for v in BIOME[biome]), width=2)
        for r, (ic, name) in enumerate(dishes):
            y = 150 + r * rh
            im.paste(icon(ic, isz), (int(cx - isz / 2), y), icon(ic, isz))
            center_text(d, cx, y + isz + 2, name, SMALL, GREY, cw - 16)
    im.save(os.path.join(OUT, 'food_showcase_v4.png')); print('food_showcase_v4.png', im.size)

# ---------------------------------------------------------------- Stationen (aus den Modell-Vorschauen geschnitten)
def fit(tile, maxw, maxh):
    k = min(maxw / tile.width, maxh / tile.height)
    return tile.resize((int(tile.width * k), int(tile.height * k)), Image.LANCZOS)

def framed(im, d, tile, x, y, cw, ch, col):
    """Kachel mit abgerundetem Rahmen; der Vorschau-Hintergrund fuellt den Rahmen ganz aus."""
    bg = tile.getpixel((4, 4))
    d.rounded_rectangle((x, y, x + cw, y + ch), 14, fill=bg)
    t = fit(tile, cw - 16, ch - 16)
    im.paste(t, (int(x + (cw - t.width) / 2), int(y + (ch - t.height) / 2)))
    d.rounded_rectangle((x, y, x + cw, y + ch), 14, outline=col, width=2)

TILES = os.path.join(HERE, 'tiles'); CARD = (26, 31, 42)   # Kacheln aus render_tiles.py, CARD = deren Hintergrund

def tile3d(name, gain=1.45):
    """3D-Kachel: auf das Modell zuschneiden und aufhellen (Hintergrund bleibt CARD)."""
    a = np.asarray(Image.open(os.path.join(TILES, name + '.png')).convert('RGB')).astype(int)
    mask = np.abs(a - np.array(CARD)).sum(2) > 6; ys, xs = np.where(mask)
    out = np.where(mask[..., None], np.clip(a * gain, 0, 255), a).astype(np.uint8)
    return Image.fromarray(out[ys.min():ys.max() + 1, xs.min():xs.max() + 1])

def card3d(im, d, name, x, y, cw, ch, col):
    d.rounded_rectangle((x, y, x + cw, y + ch), 14, fill=CARD)
    t = fit(tile3d(name), cw - 28, ch - 28)
    im.paste(t, (int(x + (cw - t.width) / 2), int(y + (ch - t.height) / 2)))
    d.rounded_rectangle((x, y, x + cw, y + ch), 14, outline=col, width=2)

def stations():
    cols = [((255, 190, 80), 'Standard', 'Stage 1'), ((150, 220, 90), 'Swamp', 'Stage 2'), ((215, 150, 245), 'Mistlands', 'Stage 3'), ((140, 200, 255), 'Deep North', 'Stage 4')]
    cw, ch = 370, 330
    im, d = canvas(1600, 120 + ch + 90, 'The Runic Cauldron')
    for i, (col, name, sub) in enumerate(cols):
        x = 30 + i * 388; y = 110
        card3d(im, d, 'cauldron_%d' % (i + 1), x, y, cw, ch, col)
        center_text(d, x + cw / 2, y + ch + 14, name, HEAD, col); center_text(d, x + cw / 2, y + ch + 46, sub, SMALL, GREY)
    im.save(os.path.join(OUT, 'runic_cauldron_v3.png')); print('runic_cauldron_v3.png', im.size)
    picks = [('barrel_2', 'Fermentation Barrel', 'Station level 2 \u00b7 ferments mead', (150, 220, 90)),
             ('rack_3', 'Runic Drying Rack', 'Station level 3', (215, 150, 245)),
             ('distillery_4', 'Ice Distillery', 'Station level 4', (140, 200, 255))]
    cw, ch = 480, 360
    im, d = canvas(1600, 120 + ch + 90, 'Cauldron Upgrades')
    for i, (t, name, sub, col) in enumerate(picks):
        x = 40 + i * 515; y = 110
        card3d(im, d, t, x, y, cw, ch, col)
        center_text(d, x + cw / 2, y + ch + 14, name, HEAD, col); center_text(d, x + cw / 2, y + ch + 46, sub, SMALL, GREY)
    im.save(os.path.join(OUT, 'cauldron_upgrades_v3.png')); print('cauldron_upgrades_v3.png', im.size)

def surfaces():
    items = [('MooseBurger', 'Moose burger'), ('YellowMushroomSoup', 'Yellow mushroom soup'), ('WolfHerbRoast', 'Wolf herb roast'), ('HeartyFlatbread', 'Hearty flatbread'),
             ('MagicMushroomCream', 'Magic mushroom cream'), ('SerpentSkewers', 'Serpent skewers'), ('BoarHerbRoast', 'Boar herb roast'), ('HoneyGingerbread', 'Honey gingerbread')]
    cw, ch, rh = 370, 280, 336
    im, d = canvas(1600, 116 + rh * 2 + 10, 'The 3D Models in the Game')
    for i, (t, name) in enumerate(items):
        r, c = divmod(i, 4); x = 30 + c * 388; y = 108 + r * rh
        card3d(im, d, 'dish_' + t, x, y, cw, ch, BORDER); center_text(d, x + cw / 2, y + ch + 12, name, HEAD, GOLD)
    im.save(os.path.join(OUT, 'dish_models_v1.png')); print('dish_models_v1.png', im.size)

def eitr_dishes():
    row_of_cards('eitr_dishes_v2.png', 'Eitr Dishes for the Early Biomes', [
        ('ElfdewBowl', 'Elf dew bowl', 'Meadows · 25 eitr', BIOME['Meadows']),
        ('SeeressBrew', 'Seeress brew', 'Black Forest · 40 eitr', BIOME['Black Forest']),
        ('WispSoup', "Will-o'-the-wisp soup", 'Swamp · 50 eitr', BIOME['Swamp']),
        ('MoonfrostIce', 'Moonfrost berry ice', 'Mountains · 60 eitr', BIOME['Mountains']),
        ('ShamanPorridge', 'Shaman porridge', 'Plains · 70 eitr', BIOME['Plains'])], isz=240, cw=300)

def battle_rations():
    row_of_cards('battle_rations_v2.png', 'Battle Rations', [
        ('Ration_BerryBite', 'Berry bite', 'Stamina regen +15%', BIOME['Meadows']),
        ('Ration_RangerJerky', "Ranger's jerky", 'Attacks -10% stamina', BIOME['Black Forest']),
        ('Ration_BogSausageBite', 'Bog sausage bite', 'Health regen +20%', BIOME['Swamp']),
        ('Ration_WolfFatBar', 'Wolf fat bar', '25% less frost damage', BIOME['Mountains']),
        ('Ration_CloudberryBar', 'Cloudberry bar', 'Move 5% faster', BIOME['Plains']),
        ('Ration_MagecapCube', 'Magecap cube', 'Eitr regen +15%', BIOME['Mistlands']),
        ('Ration_EmberBerryBar', 'Ember berry bar', '25% less fire damage', BIOME['Ashlands']),
        ('Ration_MoosePowerBar', 'Moose power bar', 'Weapon damage +5%', BIOME['Deep North'])], isz=176, cw=190)

def lures():
    row_of_cards('lures_v2.png', 'Lures', [
        ('Lure_GameLure', 'Game lure', 'Deer, boars, necks', BIOME['Meadows']),
        ('Lure_ForestLure', 'Forest lure', 'Greydwarfs, trolls, bears', BIOME['Black Forest']),
        ('Lure_BloodLure', 'Blood lure', 'Draugr', BIOME['Swamp']),
        ('Lure_WolfLure', 'Wolf lure', 'Wolves, fenrings', BIOME['Mountains']),
        ('Lure_FulingCake', 'Fuling cake', 'Fulings', BIOME['Plains']),
        ('Lure_CrawlerLure', 'Crawler lure', 'Seekers, ticks', BIOME['Mistlands']),
        ('Lure_EmberLure', 'Ember lure', 'Asksvins, charred', BIOME['Ashlands']),
        ('Lure_FrostLure', 'Frost lure', 'Moose, northern fulings', BIOME['Deep North'])], isz=176, cw=190)

def sea_dishes():
    sea = BIOME['Ocean']
    row_of_cards('sea_dishes_v2.png', 'Sea Cuisine', [
        ('SaltMeat', "Sailor's salt meat", 'Row 15% faster', sea),
        ('SerpentSkewers', 'Serpent skewers', '+15% vs. sea serpents', sea),
        ('ShipsBiscuit', "Ship's biscuit", 'Ship takes 25% less damage', sea),
        ('BonemawRoast', 'Bonemaw roast', 'Swim faster, less stamina', sea)], isz=240, cw=310)

def yule_dishes():
    row_of_cards('yule_dishes_v2.png', 'Christmas Dishes', [
        ('RoastedBeechnuts', 'Candied beechnuts', 'You do not get cold', (240, 196, 90)),
        ('HoneyGingerbread', 'Honey gingerbread', 'Stamina regen +10%, shared', (245, 170, 90)),
        ('YuleChicken', 'Stuffed Yule chicken', 'Health regen +10%', (230, 110, 100))], isz=250, cw=400)

def seasonal():
    yule = (230, 110, 100)
    row_of_cards('seasonal_feasts_v3.png', 'Seasonal Dishes & Feast Platters', [
        ('MidsummerCake', 'Midsummer berry cake', 'Midsummer', (240, 196, 90)),
        ('TurnipGhostSoup', 'Grinning turnip broth', 'Halloween', (255, 160, 70)),
        ('YuleRoast', 'Yule roast', 'Yule', yule),
        ('RoastedBeechnuts', 'Candied beechnuts', 'Yule', yule),
        ('HoneyGingerbread', 'Honey gingerbread', 'Yule', yule),
        ('YuleChicken', 'Stuffed Yule chicken', 'Yule', yule),
        ('FeastBog', 'Bog feast', 'Feast platter', BIOME['Swamp']),
        ('FeastHarvest', 'Golden harvest table', 'Feast platter', BIOME['Plains']),
        ('FeastNorthernLights', 'Northern lights banquet', 'Feast platter', BIOME['Deep North'])], isz=176, cw=190)

# ---------------------------------------------------------------- README ab 2.5: grosse Biom-Tafeln mit Werten, Getraenke, Tafel, Uebersicht
def dish_values():
    """Leben/Ausdauer/Eitr je Gericht aus den Tabellen der README_GitHub.md (Schluessel: Name klein geschrieben)."""
    vals = {}; head = []
    for ln in open(os.path.join(ROOT, 'README_GitHub.md'), encoding='utf-8'):
        if not ln.startswith('|'): head = []; continue
        c = [x.strip() for x in ln.strip().strip('|').split('|')]
        if not head: head = c; continue
        if head[0] != 'Dish' or len(c) != len(head): continue
        g = lambda k: next((c[i] for i, h in enumerate(head) if k in h), '\u2013')
        if g('Health').isdigit(): vals[c[0].lower()] = (g('Health'), g('Stamina'), g('Eitr'))
    return vals

def value_line(d, cx, y, v):
    """Kleine farbige Punkte mit Werten: rot Leben, gelb Ausdauer, violett Eitr."""
    parts = [(t, c) for t, c in zip(v, ((235, 90, 80), (245, 205, 80), (190, 130, 250))) if t.isdigit()]
    f = font('segoeuib.ttf', 19); w = sum(18 + d.textlength(t, font=f) for t, _ in parts) + 16 * (len(parts) - 1); x = cx - w / 2
    for t, c in parts:
        d.ellipse((x, y + 8, x + 12, y + 20), fill=c); d.text((x + 18, y), t, font=f, fill=(235, 235, 235)); x += 34 + d.textlength(t, font=f)

def food_rows(fname, title, biomes):
    vals = dish_values(); table = dict(DISHES); w, left, cw, isz, rh = 1200, 200, 242, 150, 232
    im, d = canvas(w, 150 + rh * len(biomes) + 10, title)
    f = font('segoeui.ttf', 18); items = [('Health', (235, 90, 80)), ('Stamina', (245, 205, 80)), ('Eitr', (190, 130, 250))]
    x = w / 2 - sum(48 + d.textlength(t, font=f) for t, _ in items) / 2 + 12
    for t, c in items:
        d.ellipse((x, 105, x + 12, 117), fill=c); d.text((x + 18, 98), t, font=f, fill=GREY); x += 48 + d.textlength(t, font=f)
    for r, b in enumerate(biomes):
        y = 140 + r * rh; col = BIOME[b]
        d.rounded_rectangle((28, y, w - 28, y + rh - 12), 14, fill=(20, 24, 33), outline=tuple(int(v * .45) for v in col), width=2)
        lines = b.split(); lh = 32; yy = y + (rh - 12) / 2 - lh * len(lines) / 2
        for i, ln in enumerate(lines): center_text(d, 28 + (left - 28) / 2 + 6, yy + i * lh, ln, font('georgiab.ttf', 25), col)
        for i, (ic, name) in enumerate(table[b]):
            cx = left + cw * i + cw / 2
            im.paste(icon(ic, isz), (int(cx - isz / 2), y + 6), icon(ic, isz))
            center_text(d, cx, y + isz + 6, name, SMALL, (225, 225, 228))
            value_line(d, cx, y + isz + 28, vals[name.lower()])
    im.save(os.path.join(OUT, fname)); print(fname, im.size)

def drinks():
    cw, isz = 216, 180
    im, d = canvas(1600, 730, 'Drinks')
    meads = [('Mead_Fisher', "Fisher's brew", 'Fish bite more readily'), ('Mead_Cook', "Master cook's brew", 'Food lasts 10% longer'), ('Mead_Hunter', "Hunter's brew", 'Bows draw 10% faster'),
             ('Mead_Bog', 'Bog bitter', 'No wet effect'), ('Mead_Helmsman', "Helmsman's grog", 'Side wind sails 20% better'), ('Mead_Gardener', "Gardener's mead", '20% chance of extra harvest'), ('Mead_Galdr', 'Galdr mead', 'Spells cost 10% less eitr')]
    kegs = [('Keg_Shieldbrothers', "Shield brothers' mead", '-5% damage taken in a group'), ('Keg_Battlecry', 'Battle cry mead', '+5% damage in a group'),
            ('Keg_Skald', "Skald's brew", 'Skills rise 10% faster'), ('Keg_Rower', "Rower's keg", 'Sail faster with more crew')]
    for items, y, step, head in ((meads, 100, cw, 'Single meads'), (kegs, 412, 330, 'Mead kegs for groups')):
        center_text(d, 800, y, head, HEAD, GREY)
        x0 = 800 - step * len(items) / 2
        for i, (ic, n, sub) in enumerate(items):
            cx = x0 + step * i + step / 2
            im.paste(icon(ic, isz), (int(cx - isz / 2), y + 32), icon(ic, isz))
            h = center_text(d, cx, y + isz + 38, n, NAME, (245, 200, 110), step - 12)
            center_text(d, cx, y + isz + 40 + h, sub, SMALL, GREY, step - 12)
    im.save(os.path.join(OUT, 'drinks_v2.png')); print('drinks_v2.png', im.size)

def set_table():
    im, d = canvas(1600, 480, 'The Set Table')
    panels = [(['BoarHerbRoast', 'BerryMash', 'GoldenBarleyPorridge'], '+1 comfort', '3 different dishes under a roof', (150, 220, 90)),
              (['BoarHerbRoast', 'BerryMash', 'GoldenBarleyPorridge', 'MooseBurger', 'YuleChicken', 'HoneyGingerbread'], '+2 comfort', '6 different dishes under a roof', (245, 200, 110)),
              (['PufferBarleyPan', 'MagicMushroomCream', 'MidsummerCake'], '10% longer', 'when you eat from a table with 3 different dishes', (140, 200, 255))]
    for i, (ics, big, sub, col) in enumerate(panels):
        x = 34 + i * 516; cw = 500; y = 108
        d.rounded_rectangle((x, y, x + cw, y + 335), 14, fill=(20, 24, 33), outline=tuple(int(v * .5) for v in col), width=2)
        s = 158 if len(ics) == 3 else 118
        for k, ic in enumerate(ics):
            row, c = divmod(k, 3); gap = s + 2 if len(ics) == 3 else s + 30
            px = x + cw / 2 + (c - 1) * gap - s / 2; py = y + 45 if len(ics) == 3 else y + 8 + row * (s - 4)
            im.paste(icon(ic, s), (int(px), int(py)), icon(ic, s))
        center_text(d, x + cw / 2, y + 250, big, font('georgiab.ttf', 32), col); center_text(d, x + cw / 2, y + 296, sub, font('segoeui.ttf', 18), GREY)
    im.save(os.path.join(OUT, 'set_table_v2.png')); print('set_table_v2.png', im.size)

def overview():
    items = [('MooseBurger', '33 dishes', 'for every biome'), ('YuleChicken', '6 seasonal dishes', 'Midsummer, Halloween, Yule'), ('Secret_YmirPancakeTower', '7 secret recipes', 'found on scrolls'), ('FeastHarvest', '3 feast platters', 'for groups'),
             ('Victory_Moder', '8 victory feasts', 'one per boss'), ('Ration_EmberBerryBar', '8 battle rations', 'no food slot needed'), ('Lure_WolfLure', '8 lures', 'call or distract creatures'), ('Mead_Galdr', '11 drinks', '7 meads, 4 kegs'),
             ('Feed_NornBlessing', '6 animal feeds', 'tame, breed, strengthen'), ('BuildRuneCauldron', 'Runic Cauldron', '4 looks, built-in fire'), ('BuildFermentBarrel', '3 upgrades', 'own 3D models'), ('HoneyGingerbread', 'Set table', 'more comfort')]
    w, cw, isz, rh = 1200, 285, 180, 262
    im, d = canvas(w, 110 + rh * 3 + 12, "What's in the Mod")
    for i, (ic, n, sub) in enumerate(items):
        r, c = divmod(i, 4); cx = 30 + cw * c + cw / 2; y = 104 + r * rh
        if ic.startswith('Build'):   # neue Modelle aus den Vorschauen statt der alten Bau-Icons
            card3d(im, d, 'cauldron_1' if ic == 'BuildRuneCauldron' else 'barrel_2', cx - 118, y + 6, 236, isz - 12, BORDER)
        else:
            im.paste(icon(ic, isz), (int(cx - isz / 2), y), icon(ic, isz))
        center_text(d, cx, y + isz + 6, n, font('georgiab.ttf', 24), GOLD); center_text(d, cx, y + isz + 38, sub, font('segoeui.ttf', 18), GREY)
    im.save(os.path.join(OUT, 'overview_v3.png')); print('overview_v3.png', im.size)

def readme_images():
    overview()
    food_rows('dishes_early_v2.png', 'Meadows to Plains', ['Meadows', 'Black Forest', 'Swamp', 'Mountains', 'Plains'])
    food_rows('dishes_late_v2.png', 'Mistlands to Deep North & Sea', ['Mistlands', 'Ashlands', 'Deep North', 'Ocean'])
    drinks(); set_table()

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'look':   # ab 2.6.0: Bilder mit den echten 3D-Modellen
        stations(); surfaces(); overview(); sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == 'sea':
        sea_dishes(); food_grid(); sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == 'yule':
        yule_dishes(); seasonal(); sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == 'lures':
        lures(); sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == 'readme':
        readme_images(); sys.exit()
    stations()
    food_grid()
    row_of_cards('victory_feasts_v2.png', 'Victory Feasts', [
        ('Victory_Eikthyr', "Stag king's roast", 'Eikthyr', BIOME['Meadows']),
        ('Victory_Elder', "Elder's root feast", 'The Elder', BIOME['Black Forest']),
        ('Victory_Bonemass', 'Bog banquet', 'Bonemass', BIOME['Swamp']),
        ('Victory_Moder', 'Dragon feast', 'Moder', BIOME['Mountains']),
        ('Victory_Yagluth', "Fire king's table", 'Yagluth', BIOME['Plains']),
        ('Victory_Queen', "Queen's banquet", 'The Queen', BIOME['Mistlands']),
        ('Victory_Fader', 'Ember victory meal', 'Fader', BIOME['Ashlands']),
        ('Victory_Fimbul', 'Fimbul banquet', 'Kall Fimbulbringer', BIOME['Deep North'])], isz=176, cw=190)
    row_of_cards('secret_recipes_v2.png', 'Secret Recipes', [
        ('Secret_GraveShroom', 'Stuffed grave shroom', 'Black Forest', BIOME['Black Forest']),
        ('Secret_BogBloodSausage', 'Bog witch blood sausage', 'Swamp', BIOME['Swamp']),
        ('Secret_FrostWolfRoulade', 'Frost wolf roulade', 'Mountains', BIOME['Mountains']),
        ('Secret_FulingFriedEgg', 'Fuling fried egg', 'Plains', BIOME['Plains']),
        ('Secret_DvergrMushroomLoaf', 'Dvergr mushroom loaf', 'Mistlands', BIOME['Mistlands']),
        ('Secret_SulphurSkewer', 'Sulphur skewer', 'Ashlands', BIOME['Ashlands']),
        ('Secret_YmirPancakeTower', "Ymir's pancake tower", 'Deep North', BIOME['Deep North'])], isz=190, cw=216)
    row_of_cards('animal_feed_v2.png', 'Animal Feed', [
        ('Feed_TamingHerb', 'Taming herb', 'Tame twice as fast', (184, 255, 77)),
        ('Feed_FreyaLure', "Freya's lure", 'Breed faster', (255, 122, 184)),
        ('Feed_NornBlessing', "Norns' blessing", 'Chance for an extra star', (90, 190, 100)),
        ('Feed_FenrirBite', "Fenrir's bite", '+25% damage', (140, 203, 255)),
        ('Feed_ArmorGrain', 'Armor grain', '25% less damage', (255, 204, 77)),
        ('Feed_EmberShell', 'Ember shell', 'Half fire damage', (255, 122, 51))], isz=200, cw=250)
    seasonal()
    yule_dishes()
    battle_rations()
    lures()
    eitr_dishes()
    sea_dishes()
    readme_images()
