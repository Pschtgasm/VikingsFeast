# Changelog

## 2.6.0 (Real surfaces, includes test versions 2.5.1 to 2.5.4)
- **Real surfaces for every model**, with relief instead of flat colours: stations, dishes, feasts, rations, lures, feed sacks, meads and scrolls. Wood grain, stone, metal, clay and ice, crust, bread, soup, berries, scales, cloth, fur and more.
- Reshaped at the stations: dragons with scales, herb bundles, meat strips, dried fish, runestone and snow. Round parts are smoother.
- Lighter wood, one closed snow cover on the Fermentation Barrel. The honey on its jars no longer glows at night, and honey and mushrooms no longer float.
- Recipes, values and config are unchanged.

## 2.5.0 (Lures and the set table, includes test versions 2.4.1 to 2.4.5)
- New: **lures**, one for each biome, crafted at the Runic Cauldron (own group **Lures**, 3 per recipe). Use a lure to throw it about 8 m. Matching creatures within 20 m drop everything, even in combat, walk to it and eat for 8 seconds. Up to 3 creatures per lure; a hit ends the distraction. Afterwards they are full for 60 seconds.
  - Game lure (level 1): deer, boars, necks. Raspberries 4, Dandelion 3, Honey 1.
  - Forest lure (level 1): greydwarfs, trolls, bears. Yellow mushroom 3, Blueberries 3, Greydwarf eye 1.
  - Blood lure (level 2): draugr. Entrails 2, Bloodbag 1, Raw meat 1.
  - Wolf lure (level 2): wolves, fenrings. Wolf meat 2, Blueberries 2, Freeze gland 1.
  - Fuling cake (level 2): fulings. Barley flour 2, Cloudberries 3, Honey 1.
  - Crawler lure (level 3): seekers, seeker broods, ticks. Sap 1, Magecap 2, Bloodbag 1.
  - Ember lure (level 3): asksvins, charred. Volture meat 1, Vineberry clusters 2, Smoke puff 1.
  - Frost lure (level 4): moose, frozen greydwarfs, northern fulings. Oats 2, Lingonberries 3, Honey 1.
- Lures can be upgraded: tier I attracts creatures without a star, tier II up to one star, tier III any number of stars. An upgrade costs 3 lures of the tier below and a trophy of the biome; tier III also needs the boss of the biome defeated.
- Something always bites: if fewer than 2 matching creatures are nearby, more appear (usually 25 to 35 m away, closer if there is no good spot) until there are 2 to 3, with the stars of the tier. Only in the matching biome, never in dungeons.
- Bosses and mini-bosses never react to lures and never appear, even if they are added in the config. Tamed animals and raid creatures are not affected either.
- There are 30 seconds between two throws. A lure that nobody eats disappears after 30 seconds.
- New config section `10 - Lures` (`Enabled`, `Radius`, `EatSeconds`, `MaxCreatures`, `FullSeconds`, `ThrowCooldown`, `WorksInCombat`, `SpawnIfNoneNearby`, `SpawnMin`, `SpawnMax`, `Tier3NeedsBoss`, `Yield`, `LuresPerUpgrade`) and one section per lure (`Lure - <ID>`: ingredients, creatures, trophies).
- Hand-painted icons with stars for the tiers and matching 3D models. Translated into all languages of the mod.
- New: **set table**. All 33 dishes, 6 seasonal dishes and 7 secret recipes can be placed one by one with the Serving Tray (own tab **Viking Feast**). Eat from the table with E, or remove the dish with the tray to get it back.
- Different dishes on the table raise the comfort under a roof: 3 different dishes within 10 m give +1, 6 give +2 (maximum). The same dish counts only once.
- Table companion: eating from a table with at least 3 different dishes makes that dish last 10% longer. The effects of the sea dishes last longer with it.
- Honey gingerbread eaten from the table also shares its effect with players nearby.
- New config section `9 - Set Table`: `Enabled`, `ComfortEnabled`, `DishesForComfort1`, `DishesForComfort2`, `ComfortRadius`, `TableDurationBonus`.
- README rebuilt: overview of everything in the mod, large dish images with their values, new images for lures, set table and drinks, and a new searchable online recipe table with pictures that works without an account: https://pschtgasm.github.io/VikingsFeast/

## 2.4.0 (Christmas dishes, includes test version 2.3.1)
- New: **three Christmas dishes** next to the Yule roast, cooked at the Runic Cauldron (2 portions per recipe). Like the other seasonal dishes they can be cooked all year by default, or only during Valheim's Yule event with `AlwaysAvailable = false`. Each has a small effect for 10 minutes:
  - Candied beechnuts (level 1): 14 health, 44 stamina, 20 min. Beech seeds 8, Honey 4, Raspberries 3. You do not get cold (no help against freezing).
  - Honey gingerbread (level 2): 48 health, 48 stamina, 25 min. Barley flour 5, Honey 4, Cloudberries 3. Stamina regenerates 10% faster, also for players within 10 m when you eat it.
  - Stuffed Yule chicken (level 3): 80 health, 26 stamina, 30 min. Chicken meat 2, Onion 4, Cloudberries 3. Health regenerates 10% faster.
  - Hand-painted icons and matching 3D models. Each dish has its own config section (`Dish - <ID>`); `FoodBuffs = false` turns the effects off. Translated into all languages of the mod.
- README: new Christmas dishes image, the seasonal overview now shows all six seasonal dishes.

## 2.3.0 (Sea cuisine, includes test versions 2.2.3 to 2.2.5)
- New: **sea cuisine**, four seafarer's dishes without fish, cooked at the Runic Cauldron (2 portions per recipe). Each has a small extra effect that lasts exactly as long as the dish itself and ends as soon as the dish leaves its food slot (for example when vomiting from Pukeberries):
  - Sailor's salt meat (level 2): 60 health, 20 stamina, 35 min. Raw meat 3, Ocean spice 1, Honey 2. Your ship rows 15% faster while you steer it (paddling; the Rower's keg still boosts the sail).
  - Serpent skewers (level 2): 76 health, 25 stamina, 25 min. Serpent meat 2, Onion 3, Honey 2. 15% more damage against sea serpents and bonemaw serpents.
  - Ship's biscuit (level 2): 45 health, 45 stamina, 40 min. Barley flour 4, Honey 2, Cloudberries 2. Your ship takes 25% less damage while you steer it (rocks, waves, capsizing, Ashlands water, monsters).
  - Bonemaw roast (level 3): 98 health, 30 stamina, 30 min. Bonemaw meat 2, Vineberry clusters 3, Ocean spice 1. Swim 15% faster and use 20% less stamina while swimming.
  - Hand-painted icons and matching 3D models (salt meat barrel, skewers on a serpent scale, biscuit stack on sailcloth, roast on driftwood). Strengths can be changed in the config (`2 - Food`: SeaRowingBonus, SeaSerpentDamageBonus, SeaShipProtection, SeaSwimSpeed, SeaSwimStamina); `FoodBuffs = false` turns the effects off. Each dish has its own config section (`Dish - <ID>`). Translated into all languages of the mod.
- README: new sea cuisine image, the dish overview now shows all 33 dishes including a column for the sea cuisine.

## 2.2.2
- Cleaner log: removed start-up lines that were only needed while testing (chest and boss lists, drink sound details, per-language statistics). Languages are only reported when texts are missing.
- The website link and the feedback section of the Thunderstore page now lead to our Discord instead of GitHub.

## 2.2.1
- README: Discord link moved to the top of the page.

## 2.2.0 (Eitr dishes for the early biomes, includes test version 2.1.1)
- New: **five eitr dishes for the early biomes**, one each for Meadows, Black Forest, Swamp, Mountains and Plains, cooked at the Runic Cauldron (2 portions per recipe). They give little health and stamina but a growing amount of eitr, always below the Mistlands dishes.
  - Elf dew bowl (Meadows, level 1): 10 health, 10 stamina, 25 eitr. Dandelion 5, Mushroom 3, Honey 2.
  - Seeress brew (Black Forest, level 1): 14 health, 14 stamina, 40 eitr. Thistle 4, Greydwarf eye 3, Blueberries 4.
  - Will-o'-the-wisp soup (Swamp, level 2): 18 health, 18 stamina, 50 eitr. Guck 2, Turnip 3, Thistle 3.
  - Moonfrost berry ice (Mountains, level 2): 22 health, 22 stamina, 60 eitr. Freeze gland 2, Blueberries 6, Honey 3.
  - Shaman porridge (Plains, level 2): 26 health, 26 stamina, 70 eitr. Cloudberries 8, Barley flour 3, Thistle 4.
  - Useful with magic mods or staffs brought from another world: Valheim itself has no magic before the Mistlands.
  - Hand-painted icons and matching 3D models with glowing food. Each dish has its own config section (`Dish - <ID>`). Translated into all languages of the mod.

## 2.1.0 (Battle rations, includes test version 2.0.1)
- New: **battle rations**, eight small snacks (bars and bites) for fights and journeys, one per biome, cooked at the Runic Cauldron in their own group "Battle rations" (3 per recipe).
  - They do **not use a food slot**: eating one gives a little health and stamina at once (from the Mistlands also eitr), followed by a small bonus for 5 minutes.
  - **One at a time:** while a ration is working you cannot eat another one; the message shows the remaining time. Rations work alongside food and meads.
  - Berry bite (Meadows): stamina regenerates 15% faster. Ranger's jerky (Black Forest): attacks cost 10% less stamina. Bog sausage bite (Swamp): health regenerates 20% faster. Wolf fat bar (Mountains): 25% less frost damage. Cloudberry bar (Plains): move 5% faster. Magecap cube (Mistlands): eitr regenerates 15% faster. Ember berry bar (Ashlands): 25% less fire damage. Moose power bar (Deep North): weapon damage +5%.
  - Frost and fire protection does not add up with frost/fire resistance meads or dishes (Valheim always uses the best protection).
  - New config section `8 - Battle Rations` (on/off, duration, amount per recipe, optionally also at the workbench) and one section per ration (ingredients, instant values, bonus).
  - Hand-painted icons in the style of 2.0 and matching 3D models (small bundles on leather, linen or a leaf, tied with cord). Translated into all languages of the mod.

## 2.0.0
- New: the Runic Cauldron and its three extensions have been completely remodeled in Valheim style. Each still changes its look with the cauldron level (Meadows, Swamp, Mistlands, Deep North).
  - **Runic Cauldron:** a log A-frame with carved posts, an iron-banded beam and a chain holding the pot, a stone ring around the fire, two lanterns, a rune stone with a glowing rune, jars, a ladle and a bench. Level decorations: antlers and ivy, then a skull, moss, cattails and glowing mushrooms, then large glowing mushrooms and purple crystals, and finally dragon heads, icicles, snow and a frost rune.
  - **Fermentation barrel:** now a lying barrel on a wooden trestle with animal heads and a wooden tap. The fermentation states are clearly visible: sealed bung while filled, a bubbling airlock with foam and glowing seams while fermenting, a wax seal and a small mead keg on top when ready.
  - **Drying rack:** a tall A-frame with bundles of herbs, mushroom strings, meat and fish, a basket, a hanging lantern and a rune stone.
  - **Ice distillery:** a copper still on a stone oven with glowing embers, a cooling coil in a wooden frame, bottles and a rune stone. Swamp level adds a tub of green water, Mistlands a purple crystal core, Deep North a block of ice.
- New model for **Wolf herb roast**: a seared roast with a cut face on a carved wooden board, two roasted onion halves, herb sprigs, a large wolf fang and a strip of grey wolf fur. New inventory icon to match.
- New: all 24 regular dishes have new hand-painted inventory icons in Valheim style and new 3D models built after them (carved wooden bowls, clay pots, iron pans and plates, carved boards, with the real ingredients on top, steam, mist or glowing details).
- New: the three seasonal dishes and the seven secret recipes also have new hand-painted icons and new 3D models built after them (layered berry cake with a dandelion wreath, a turnip with a glowing carved grin in a clay pot, glazed yule roast with carrots and a fir sprig, a big stuffed mushroom, coiled blood sausage, tied roulade with a frosty spiral cut, fried eggs in an iron pan, a dark loaf with glowing cuts and magecaps, sulphur skewers, a tall pancake tower).
- New: hand-painted icons for the three feast platters and the eight victory feasts (each with its boss trophy on the board).
- New: dropped feast platters and victory feasts now have their own 3D models matching the icons (a round carved board with the dishes; frosted for the Deep North and Mountains). Victory feasts also carry their boss trophy when lying on the ground. Placed on the serving tray they keep the Valheim feast look.
- New: hand-painted icons for the six animal feeds. Their feed sacks are now filled with the real ingredients (dandelions and raspberries, blueberries, carrots and mushrooms, turnips and thistles, wolf meat and a claw, barley and cloudberries, vineberries and smoke puffs); the symbol on the sack still glows in the biome colour.
- Fixed: parts of the fermentation states with a different material (for example the mead on the ready barrel) were always visible.
- Changed: mead now comes out at the new wooden tap.
- Changed: the three extensions are now placed at full size (before 75 %), so they match the cauldron. Their collision grows with them.


## 1.8.2
- New: Brazilian Portuguese, French, Polish and Simplified Chinese translation. All texts of the mod are now available in 8 languages: English, German, Russian, Spanish, Portuguese, French, Polish and Chinese.
- The config option `Language` now also has `Portuguese_Brazilian`, `French`, `Polish` and `Chinese`. With `Auto`, European Portuguese uses the Brazilian translation and Traditional Chinese uses the Simplified Chinese one.
- Changed: the mod is now called **Viking Feast** and has a new logo. Package, config file and save data stay the same, so nothing changes for existing worlds.

## 1.8.1
- New: Russian and Spanish translation. All texts of the mod (dishes, drinks, secret recipes, animal feed, victory feasts, stations, hints and messages) are now available in Russian and Spanish.
- The config option `Language` now also has `Russian` and `Spanish`. `Auto` uses the game language if the mod has it, otherwise English.
- If you change values in the config (for example the duration or percentages of the animal feed), texts with these numbers are shown in English instead of a translation with wrong numbers.
## 1.8.0
- New: victory feasts. One feast per boss, made from the boss trophy and ingredients of its biome at the Runic Cauldron (new group "Victory feasts (x/8)"), placed with the Serving Tray. 10 servings for the whole group, each a bit stronger than the best food of its biome, plus a 30-minute bonus:

  | Boss | Victory feast | Health / Stamina / Eitr | Bonus |
  |---|---|---|---|
  | Eikthyr | Stag king's roast | 38 / 38 / – | Move 10% faster |
  | The Elder | Elder's root feast | 48 / 48 / – | Attacks and chopping wood cost 15% less stamina |
  | Bonemass | Bog banquet | 58 / 58 / – | Less poison damage, health regenerates 25% faster |
  | Moder | Dragon feast | 70 / 70 / – | Less frost damage, 50% less fall damage |
  | Yagluth | Fire king's table | 80 / 80 / – | Your hits deal an extra 10% fire damage |
  | The Queen | Queen's banquet | 90 / 90 / 45 | +100 carry weight, 15% less damage from seekers, gjall and ticks |
  | Fader | Ember victory meal | 110 / 110 / 55 | Fire damage halved |
  | Kall Fimbulbringer | Fimbul banquet | 120 / 120 / 60 | Less frost damage, stamina regenerates 15% faster |

  - A victory feast unlocks once its boss has been defeated in your world. Until then it shows up as "???" with a hint which boss to defeat.
  - The first time you eat from a victory feast you get a message, e.g. "You celebrate the victory over Moder!".
  - Each platter looks like the vanilla feast of the boss's biome, tinted in the boss's colour, with the boss trophy on the platter as decoration.
- New config section `7 - Victory Feasts`: `Enabled`, `NeedBossKill`, `ShowMessage`, `TrophyDecoration`. Per feast `Victory - <Boss>`: on/off and ingredients, plus the position of the trophy on the platter (`TrophyTurn`, `TrophyTilt`, `TrophySize`, `TrophyHeight`, `TrophyBack`, `TrophySide`).
- Changed: animal feed icons reworked in Valheim style (light, texture, outline and shadow instead of a glow).
- Fixed: dishes, secret recipes and the flatbread dough still pointed to the vanilla item they were copied from. Spawn tools like Easy Spawner therefore listed many of them as "Queen's jam".

## 1.7.1
- Changed: the mod description on Thunderstore is now much shorter. All recipes with their values, ingredients and effects are in a sortable online recipe sheet instead (link at the top of the description): https://claude.ai/artifact/HViqJptevjZptkcLeBPn3C
- New in the recipe sheet: a list of every ingredient and every recipe that uses it, to sort and filter by ingredient.
- No changes to the mod itself.

## 1.7.0
- New: animal feed. 6 feeds at the Runic Cauldron (new group "Animal feed") for boar, wolf, lox, asksvin and hen. Each feed lasts 30 minutes and makes the animal glow in its colour:

  | Biome | Feed | Station level | Ingredients | Effect | Glow |
  |---|---|---|---|---|---|
  | Meadows | Taming herb | 1 | 4 Dandelion, 4 Raspberries, 1 Honey | Wild animals tame twice as fast and stay calm: they are not frightened (taming keeps going) and do not attack players. Hitting the animal cancels this for 10 seconds | light yellow-green |
  | Black Forest | Freya's lure | 1 | 4 Blueberries, 3 Carrots, 2 Yellow mushrooms | Faster breeding (pregnancy chance x2, pregnancy time /2) | pink |
  | Swamp | Norns' blessing | 2 | 3 Turnips, 3 Thistle, 1 Guck | 25% chance that an offspring is born with one more star (up to 2 stars) | dark green |
  | Mountains | Fenrir's bite | 2 | 2 Wolf meat, 1 Onion, 1 Fenris claw | +25% damage | icy blue |
  | Plains | Armor grain | 2 | 6 Barley, 3 Flax, 3 Cloudberries | 25% less damage taken | golden |
  | Ashlands | Ember shell | 3 | 4 Vineberries, 3 Smoke puffs, 1 Proustite powder | Fire damage halved, heals 2% health every 5 seconds | orange |

  - Feeding: look at the animal and press the hotbar key (or right-click the feed in the inventory next to the animal), or drop the feed on the ground. Hungry animals walk to it, fed animals eat it when they stand right next to it.
  - At most 2 feeds per animal at the same time. A third feed replaces the oldest one, the same feed again restarts its time.
  - Feed also counts as a meal for the animal (taming and breeding).
  - The hover text of the animal shows each active feed with its remaining time. With 2 feeds the glow alternates between both colours.
  - Works in multiplayer: active feeds are stored on the animal and apply for all players.
- New config section `6 - Animal Feed`: `Enabled`, `Glow` (glow on/off, takes effect immediately), `Duration` (default 1800 s), `TamingSpeed`, `TamingCalm`, `BreedingSpeed`, `StarChance`, `MaxStars`, `DamageBonus`, `DamageReduction`, `FireReduction`, `HealPercent`. Per feed `Feed - <ID>`: on/off, ingredients and portions (default 2).
- New: every feed has its own icon and its own 3D model: an open burlap sack with a cord, filled with feed in the colour of its biome and topped with matching ingredients. Each sack carries its own glowing symbol: taming herb a twig, Freya's lure a heart, Norns' blessing a star, Fenrir's bite two crossed bearded axes, armor grain a Viking round shield, ember shell a flame in a shield.
- Feed can be placed on item stands like the dishes and has the same size there.

## 1.6.1
- Fixed: some players saw the mod texts in German although their game was set to another language (reported on a dedicated server). The texts are now registered for every Valheim language: German for German, English for all others.
- New: `1 - General > Language` (`Auto`, `English`, `German`, default `Auto`). Choose the language of the mod texts yourself, independent of the game language. Each player sets it in their own config.

## 1.6.0
- New: 7 secret recipes, one per biome from the Black Forest to the Deep North. Each has its own icon, its own 3D model and a 10-minute special effect:

  | Biome | Dish | Health | Stamina | Eitr | Effect |
  |---|---|---|---|---|---|
  | Black Forest | Stuffed grave shroom | 44 | 16 | – | Sneaking costs 25% less stamina |
  | Swamp | Bog witch blood sausage | 54 | 19 | – | +10% damage against undead |
  | Mountains | Frost wolf roulade | 22 | 64 | – | 50% less fall damage |
  | Plains | Fuling fried egg | 50 | 50 | – | Blocking costs 15% less stamina |
  | Mistlands | Dvergr mushroom loaf | 30 | 22 | 75 | Sprinting costs 15% less stamina |
  | Ashlands | Sulphur skewer | 104 | 36 | – | Dodge rolls cost 20% less stamina |
  | Deep North | Ymir's pancake tower | 40 | 88 | 32 | You stagger 25% less |

  No secret dish is stronger in total than the best Valheim food of its biome.
- New: recipe scrolls. Secret recipes are learned with a scroll (right-click). Each scroll has its own icon and a wax seal in the colour of its biome.
  - Scrolls are found in chests of matching places: burial chambers and troll caves, sunken crypts, frost caves, fuling villages, dvergr ruins and infested mines, Ashlands fortresses and the Deep North.
  - Each chest rolls once, when it is opened for the first time (default chance 12%). This also works on servers and for chests that existed before the update.
  - Haldor sells every scroll once the boss of its biome has been defeated in your world (The Elder, Bonemass, Moder, Yagluth, The Queen, Fader, Kall Fimbulbringer).
  - Once you know a recipe, its scroll no longer appears in chests or at traders.
- New: the group "Secret recipes (x/7)" at the Runic Cauldron. Learned recipes are listed normally, recipes not learned yet appear as "???". Clicking one shows on the right where its scroll can be found, without revealing the dish.
- Changed: the built-in fire under the Runic Cauldron now always stays full. The wood never runs out and you no longer need to add any. Set `General > CauldronFireInfinite = false` to have it burn down like a campfire again.
- Changed: seasonal dishes can now be cooked all year by default (`5 - Seasonal > AlwaysAvailable = true`).
- Config reorganised: `1 - General`, `2 - Food`, `3 - Drinks`, `4 - Secret Recipes`, `5 - Seasonal` at the top, single dishes and drinks at the end. General settings start with their default values once; settings for single dishes and drinks are kept.
  - New in `4 - Secret Recipes`: `Enabled`, `NeedScroll` (false = secret recipes unlock like normal recipes), `ScrollChance` (default 0.12), `ScrollPrice` (default 250 coins), `LogChests` (writes each chest and its scroll roll to the log).
  - New per dish `Secret - <ID>`: on/off, values, ingredients, portions, `LootChests`, `SoldBy` and `SoldAfterBoss`.
  - New: `General > CauldronFireInfinite` (default `true`).
  - Fermentation time of the barrel now shows its real default (`FermentTime = 2400` s, like the vanilla Fermenter).
  - Removed: drinking sounds (fixed: burp for single meads, drinking + burp for kegs), size and range of the upgrades (fixed: 0.75 and 10 m) and the internal `BalanceVersion`.
- The game log lists all chests and all bosses with their keys once per start, to adjust `LootChests` and `SoldAfterBoss`.
- Removed the harmless "Icon fehlt: Mead_…" warnings for the four group kegs in the log.

## 1.5.3
- New: own 3D models for all 24 dishes and the 3 seasonal dishes (Midsummer Cake, Turnip Ghost Soup, Yule Roast). They match their icons and are shown when dropped on the ground and on item stands.
- On item stands all dishes now stand upright and have a uniform size of about 48 cm. Before, they showed the vanilla base foods, some of them tilted.

## 1.5.2
- Fixed: a finished mead keg taken out of the Fermentation Barrel showed a swamp feast platter on the ground. It now shows the keg with its symbol and coloured bands.
- New: sort buttons in the crafting menu. Three Valheim potions at the top right (healing, stamina and eitr mead) sort the dishes by health, stamina or eitr, highest first. Clicking the active potion again restores the normal order. Hovering over a potion shows what it sorts by (Health, Stamina, Eitr).
- New config option `General > SortButtons`: `RuneCauldron` (default, only at the Runic Cauldron), `Cooking` (Runic Cauldron, Cauldron, Food Preparation Table and Oven), `All` (every crafting station) or `Off`. Takes effect immediately.

## 1.5.1
- Fixed: the Fermentation Barrel was completely white when drinks were enabled. Its model now uses the same material as the other Runic Cauldron upgrades again.
- Short mod description on Thunderstore now mentions the drinks.

## 1.5.0
- New: drinks. 7 single meads and 4 mead kegs for groups, each with a small effect that Valheim does not have.
- Single meads (6 bottles, 10 minutes): make the mead base at the vanilla Mead Ketill and ferment it in the vanilla Fermenter or in the Fermentation Barrel.
  - Fisher's brew: fish bite more readily
  - Master cook's brew: eaten food lasts 10% longer
  - Hunter's brew: bows and crossbows draw 10% faster
  - Bog bitter: no wet effect
  - Helmsman's grog: side wind drives the ship 20% better (when steering)
  - Gardener's mead: 20% chance of an extra yield when harvesting and picking
  - Galdr mead: spells cost 10% less eitr
- Mead kegs (10 servings, 20 minutes): make the keg base at the Runic Cauldron (station level 2), ferment it in the Fermentation Barrel and place the keg with the Serving Tray.
  - Shield brothers' mead: -5% damage taken while a fellow player is nearby
  - Battle cry mead: +5% damage while a fellow player is nearby
  - Skald's brew: skills rise 10% faster
  - Rower's keg: +3% sailing speed per player on board (max +12%)
  - Feast bonus: a bit stronger with 3 or more players nearby. Rest bonus: you get rested faster.
- Every single mead has its own bottle model in its colour (on the ground and on item stands).
- At most 2 drinks are active at the same time; drinking a third ends the oldest.
- Runic Cauldron: the recipe list is split into two collapsible groups, Food and Mead (click the heading to open or close; config `[Drinks] RecipeGroups`).
- The Fermentation Barrel can now ferment mead (also without a roof), shows its state (empty, fermenting with foam, ready with mead at the tap) and the remaining time when you look at it (config `[Drinks] ShowFermentTime`, default on).
- Placed mead kegs show their symbol and two coloured bands on the barrel; drinking no longer plays the eating sound. New drinking sounds: single meads end with a burp, kegs play drinking + burp (config `DrinkSound`, `KegSound`: 0 = off, 1 = burp, 2 = drinking + burp).
- New config sections `[Drinks]` and `[Drink - <ID>]`: drinks on/off, ingredients, effect strength, duration, fermentation time, Mead Ketill / Runic Cauldron / vanilla Fermenter options.
- The mead bases show the effect of their mead in the tooltip.
- Fixed a floating iron ring above the collecting tank of the Fermentation Barrel.

## 1.4.7
- New food icons for all 24 dishes in Valheim's style: muted colours, fewer details, no glow.
- New build menu icons for the Runic Cauldron and its three upgrades, rendered from the actual models.
- Runic Cauldron and upgrades now use Valheim-like colours: darker wood, iron and stone, aged bone, cloudy glass and crystals, paler ice. The Mistlands stage is blue-violet instead of bright pink.
- Lanterns, crystals and glass only glow softly now, the same in every stage.
- The rune on the cauldron and the upgrades is replaced by a glowing sign for each stage: boar head (Standard), dead tree (Swamp), Seeker (Mistlands), snowflake (Deep North). The signs glow a bit brighter than the lanterns.
- New config option `[General] CookingStation`: cook the dishes at the Runic Cauldron (`RuneCauldron`, default), at the vanilla Cauldron (`Cauldron`) or at both (`Both`). At the vanilla Cauldron the dishes need the same station level, reached with the vanilla cauldron upgrades.

## 1.4.6
- 3 seasonal dishes that appear together with Valheim's seasonal events and disappear afterwards:
  Midsummer Berry Cake (Midsummer), Grinning Turnip Broth (Halloween), Yule Roast (Yule). Cooked dishes stay edible after the event.
- Seasonal dishes are 95-105 % of the best vanilla food of their biome (values can be changed in the config).
- Each seasonal dish has a small 10-minute effect: Midsummer joy (stamina regen +10 %), Ghostly vigor (health regen +10 %), Yule warmth (slightly less frost damage).
- New config options `[Seasonal] Enabled` and `AlwaysAvailable` (cook them all year).

## 1.4.5
- Rebalanced all dishes: their main stat is now 80-110 % of the best vanilla food of the same biome, based on how hard the ingredients are to get. Each dish has a clear focus (health, stamina or eitr).
- Dishes that need special fish (Trollfish, Northern Salmon, Pufferfish, Anglerfish) are at the upper end (about 110 %), because those fish are harder to get.
- All values can still be changed in the config (`[Dish - <ID>]` > `Health`, `Stamina`, `Eitr`).
- Health, stamina and eitr in existing configs are reset once to the new values. Other settings are kept.

## 1.4.4
- 3 new feast platters, placed with the vanilla Serving Tray (10 servings, 50 minutes, shared by everyone):
  Bog Feast (Swamp), Golden Harvest Table (Plains), Northern Lights Banquet (Deep North).
- Each platter has a focus instead of balanced stats: Bog Feast more health, Golden Harvest Table more stamina, Northern Lights Banquet more eitr.
- The platters keep the size and look of the vanilla feasts, slightly tinted (Bog Feast greenish, Golden Harvest Table golden, Northern Lights Banquet frosty blue), so they are easy to tell apart.
- Feasts are made at the Food Preparation Table by default, like in vanilla. Config `[Feasts] Station = RuneCauldron` moves them to the Runic Cauldron (station level 2/3/4). `[Feasts] Enabled` turns them off.
- Fixed: eating from the feast platters now gives the food stats.

## 1.4.3
- The Runic Cauldron now has a built-in fire. It works like a campfire: add wood, it burns down and goes out. The cauldron only cooks while the fire is burning.
- New config options under `[Piece - RuneCauldron]`: `IntegratedFire` (default `true`; set to `false` to use a separate fire like in vanilla) and `FireHeightOffset`.
- New build menu icon for the Runic Cauldron.
- Cauldron upgrades are smaller (75 % by default).
- Upgrades now count up to 10 m away from the Runic Cauldron (vanilla workbench: 5 m). Placing them close still works.
- New config options under `[Piece - Extensions]`: `Scale` (0.3 to 1.5) and `MaxDistance` (2 to 30 m).
- Every dish now has its own short description in Valheim style (German and English).
- 5 dishes now give a small extra effect for 10 minutes: Blood Seaweed Stew (slightly less poison damage), Frost Fish Roast (slightly less frost damage), Anglerfish Mist Soup (eitr regen +10 %), Ember Herb Soup (slightly less fire damage), Northern Lights Oat Porridge (stamina regen +10 %). Can be switched off with `[General] FoodBuffs = false`.
- While cooking at the Runic Cauldron, extra steam rises from the cauldron, coloured by its stage (standard, swamp green, mistlands purple, northern white-blue). Cooking time stays as in vanilla; it can be extended with `[Piece - RuneCauldron] CookTime`.
- New config option `[Piece - RuneCauldron] FireSmoke` (default `true`) to turn off the smoke of the built-in cauldron fire.

## 1.4.2
- New recipe values now apply automatically after updating: dish settings are stored under `[Dish - <ID>]` in the config. Old `[Food - …]` sections are ignored and can be deleted.
- Fish dishes need 2 fish (old configs could still show 3).

## 1.4.1
- Removed 15 dishes that were disabled by default. The mod now contains 24 dishes, all enabled.
  (If you had enabled one of the removed dishes, those items will disappear from your inventory.)
- Fixed Grilled Herb Fish and Frost Fish Roast showing no food stats in game (base item is now cooked fish).
- Fixed wrong item IDs; these dishes were skipped before and now work:
  Dragon Broth, Tick Broth, Volcanic Vulture Roast, Ember Herb Soup, Essence of Eternal Frost, Northern Lights Oat Porridge.
- Deep North ingredients verified against Valheim 1.0.
- Fish dishes now need 2 fish; Swamp Fish Stew uses Trollfish.
- Frost Fish Roast uses Northern Salmon, Pufferfish Barley Pan uses Pufferfish.
- Tick Broth uses Woodland Herb Blend, Dragon Broth uses Powdered Dragon Eggshells.
- German name fix: Vulkangeierbraten.
- Hearty Flatbread: dough at the Runic Cauldron, baked in the vanilla oven.
- New description with images and a full recipe table.

## 1.4.0
- Added three upgrades for the Runic Cauldron.
- The Runic Cauldron changes its appearance with each upgrade.
- Reworked food visuals and in-game icons.
- Improved transparency of selected food icons.
