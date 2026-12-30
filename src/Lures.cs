using System;
using System.Collections.Generic;
using System.Globalization;
using System.Reflection;
using BepInEx.Configuration;
using HarmonyLib;
using Jotunn.Configs;
using Jotunn.Entities;
using Jotunn.Managers;
using UnityEngine;

namespace VikingFoodPlus
{
    /// <summary>Koeder (ab 2.4.2, KONZEPT_KOEDER.md): 8 Koeder, einer je Biom, in 3 Stufen (24 Gegenstaende, VFP_Lure_&lt;Id&gt;, _2, _3).
    /// Benutzen wirft den Koeder auf den Boden. Passende Kreaturen im Umkreis lassen alles stehen, laufen hin und fressen.
    /// Stufe 1 = ohne Stern, Stufe 2 = bis 1 Stern, Stufe 3 = alle. Ist nichts in der Naehe, erscheint eine passende Kreatur.
    /// Bosse und Mini-Bosse sind im Code gesperrt, auch wenn sie jemand in die Config schreibt.</summary>
    public partial class VikingFoodPlus
    {
        internal const string SecLures = "10 - Lures";
        internal const string LurePrefix = "VFP_Lure_", ThrownPrefix = "VFP_LureThrown_";

        internal sealed class LureSpec
        {
            public string Id, De, En, DescDe, DescEn, CatchDe, CatchEn, Ingredients, Creatures, Trophy2, Trophy3, BossKey, BossDe, BossEn;
            public int Level;
            public Heightmap.Biome Biome;
            public Color Haze;
            /// <summary>Kreatur-Prefab -> Gewicht beim Erscheinen (0 = wird nur angelockt). Aus der Config gelesen.</summary>
            public readonly Dictionary<string, float> Catch = new Dictionary<string, float>();
            public string Key { get { return "vfp_lure_" + Id.ToLowerInvariant(); } }
        }

        internal static readonly LureSpec[] Lures = {
            new LureSpec { Id = "GameLure", De = "Wildköder", En = "Game lure", Level = 1, Ingredients = "Raspberry:4,Dandelion:3,Honey:1",
                Creatures = "Deer:4,Boar:4,Neck:2", Trophy2 = "TrophyDeer", Trophy3 = "TrophyBoar", BossKey = "defeated_eikthyr", BossDe = "Eikthyr", BossEn = "Eikthyr",
                Biome = Heightmap.Biome.Meadows, Haze = new Color(0.72f, 0.95f, 0.35f), CatchDe = "Hirsche, Wildschweine und Necks", CatchEn = "deer, boars and necks",
                DescDe = "Süße Beeren und Honig, in Blätter geschnürt.", DescEn = "Sweet berries and honey, tied up in leaves." },
            new LureSpec { Id = "ForestLure", De = "Waldköder", En = "Forest lure", Level = 1, Ingredients = "MushroomYellow:3,Blueberries:3,GreydwarfEye:1",
                Creatures = "Greydwarf:5,Greydwarf_Shaman:2,Greydwarf_Elite:1,Troll:1,Bjorn:1", Trophy2 = "TrophyGreydwarf", Trophy3 = "TrophyFrostTroll", BossKey = "defeated_gdking", BossDe = "den Ältesten", BossEn = "the Elder",
                Biome = Heightmap.Biome.BlackForest, Haze = new Color(0.35f, 0.85f, 0.75f), CatchDe = "Grauzwerge, Trolle und Bären", CatchEn = "greydwarfs, trolls and bears",
                DescDe = "Das Auge schaut zurück. Der Wald auch.", DescEn = "The eye looks back. So does the forest." },
            new LureSpec { Id = "BloodLure", De = "Blutköder", En = "Blood lure", Level = 2, Ingredients = "Entrails:2,Bloodbag:1,RawMeat:1",
                Creatures = "Draugr:3,Draugr_Ranged:1", Trophy2 = "TrophyDraugr", Trophy3 = "TrophyDraugrElite", BossKey = "defeated_bonemass", BossDe = "die Knochenmasse", BossEn = "Bonemass",
                Biome = Heightmap.Biome.Swamp, Haze = new Color(0.80f, 0.12f, 0.10f), CatchDe = "Draugr", CatchEn = "draugr",
                DescDe = "Tote vergessen viel, aber nicht den Hunger.", DescEn = "The dead forget much, but never hunger." },
            new LureSpec { Id = "WolfLure", De = "Wolfsköder", En = "Wolf lure", Level = 2, Ingredients = "WolfMeat:2,Blueberries:2,FreezeGland:1",
                Creatures = "Wolf:5,Fenring:1", Trophy2 = "TrophyWolf", Trophy3 = "TrophyFenring", BossKey = "defeated_dragon", BossDe = "Moder", BossEn = "Moder",
                Biome = Heightmap.Biome.Mountain, Haze = new Color(0.60f, 0.80f, 1.00f), CatchDe = "Wölfe und Fenringe", CatchEn = "wolves and fenrings",
                DescDe = "Ein Heulen in der Ferne. Dann ein zweites, näher.", DescEn = "A howl in the distance. Then another, closer." },
            new LureSpec { Id = "FulingCake", De = "Goblinkuchen", En = "Fuling cake", Level = 2, Ingredients = "BarleyFlour:2,Cloudberry:3,Honey:1",
                Creatures = "Goblin:3,GoblinArcher:1", Trophy2 = "TrophyGoblin", Trophy3 = "TrophyGoblinBrute", BossKey = "defeated_goblinking", BossDe = "Yagluth", BossEn = "Yagluth",
                Biome = Heightmap.Biome.Plains, Haze = new Color(1.00f, 0.72f, 0.20f), CatchDe = "Fulinge", CatchEn = "fulings",
                DescDe = "Gebacken nach Goblinart: außen Kuchen, innen Falle.", DescEn = "Baked the fuling way: cake outside, trap inside." },
            new LureSpec { Id = "CrawlerLure", De = "Krabbelköder", En = "Crawler lure", Level = 3, Ingredients = "Sap:1,MushroomMagecap:2,Bloodbag:1",
                Creatures = "Seeker:2,SeekerBrood:2,Tick:2", Trophy2 = "TrophySeeker", Trophy3 = "TrophySeekerBrute", BossKey = "defeated_queen", BossDe = "die Königin", BossEn = "the Queen",
                Biome = Heightmap.Biome.Mistlands, Haze = new Color(0.65f, 0.35f, 0.95f), CatchDe = "Sucher, Sucherbrut und Zecken", CatchEn = "seekers, seeker broods and ticks",
                DescDe = "Im Nebel raschelt es. Viele Beine, ein Ziel.", DescEn = "Something rustles in the mist. Many legs, one goal." },
            new LureSpec { Id = "EmberLure", De = "Glutköder", En = "Ember lure", Level = 3, Ingredients = "VoltureMeat:1,Vineberry:2,MushroomSmokePuff:1",
                Creatures = "Charred_Melee:3,Charred_Twitcher:3,Asksvin:2", Trophy2 = "TrophyAsksvin", Trophy3 = "TrophyCharredMelee", BossKey = "defeated_fader", BossDe = "Fader", BossEn = "Fader",
                Biome = Heightmap.Biome.AshLands, Haze = new Color(1.00f, 0.42f, 0.10f), CatchDe = "Asksvine und Verkohlte", CatchEn = "asksvins and charred",
                DescDe = "Glimmt noch. Riecht für Verkohlte nach Zuhause.", DescEn = "Still glowing. To the charred it smells like home." },
            new LureSpec { Id = "FrostLure", De = "Frostköder", En = "Frost lure", Level = 4, Ingredients = "Oat:2,Lingonberry:3,Honey:1",
                Creatures = "Moose:2,Greydwarf_Frozen:3,GoblinDeepNorth:3", Trophy2 = "TrophyGoblin", Trophy3 = "TrophyMoose", BossKey = "defeated_frozenking", BossDe = "Kall Fimbulbringer", BossEn = "Kall Fimbulbringer",
                Biome = Heightmap.Biome.DeepNorth, Haze = new Color(0.75f, 0.92f, 1.00f), CatchDe = "Elche, gefrorene Grauzwerge und Fulinge des Nordens", CatchEn = "moose, frozen greydwarfs and northern fulings",
                DescDe = "Hafer und Beeren unter Raureif. Der Norden hat Hunger.", DescEn = "Oats and berries under frost. The North is hungry." },
        };

        private ConfigEntry<bool> luresEnabled, lureInCombat, lureSpawn, lureNeedBoss;
        private ConfigEntry<float> lureRadius, lureEat, lureFull, lureCooldown;
        private ConfigEntry<int> lureMax, lureYield, lureUpgrade, lureSpawnMin, lureSpawnMax;
        private readonly Dictionary<string, ConfigEntry<bool>> lureOn = new Dictionary<string, ConfigEntry<bool>>();
        private readonly Dictionary<string, ConfigEntry<string>> lureIng = new Dictionary<string, ConfigEntry<string>>(), lureCatch = new Dictionary<string, ConfigEntry<string>>(),
            lureTr2 = new Dictionary<string, ConfigEntry<string>>(), lureTr3 = new Dictionary<string, ConfigEntry<string>>();

        private void BindLureConfig()
        {
            luresEnabled = Config.Bind(SecLures, "Enabled", true, "Koeder: einer je Biom, hinwerfen lockt passende Kreaturen an. Neustart noetig.");
            lureRadius = Config.Bind(SecLures, "Radius", 20f, new ConfigDescription("Umkreis in Metern, in dem Kreaturen den Koeder wittern. Sofort wirksam.", new AcceptableValueRange<float>(5f, 40f)));
            lureEat = Config.Bind(SecLures, "EatSeconds", 8f, new ConfigDescription("So lange wird gefressen, danach ist der Koeder weg. Sofort wirksam.", new AcceptableValueRange<float>(2f, 30f)));
            lureMax = Config.Bind(SecLures, "MaxCreatures", 3, new ConfigDescription("Hoechstens so viele Kreaturen pro Koeder. Sofort wirksam.", new AcceptableValueRange<int>(1, 10)));
            lureFull = Config.Bind(SecLures, "FullSeconds", 60f, new ConfigDescription("So lange ist eine Kreatur nach dem Fressen satt und reagiert auf keinen Koeder. Sofort wirksam.", new AcceptableValueRange<float>(0f, 600f)));
            lureCooldown = Config.Bind(SecLures, "ThrowCooldown", 30f, new ConfigDescription("Sekunden zwischen zwei Wuerfen. Sofort wirksam.", new AcceptableValueRange<float>(0f, 300f)));
            lureInCombat = Config.Bind(SecLures, "WorksInCombat", true, "true = Koeder lockt auch Kreaturen an, die gerade kaempfen. Sofort wirksam.");
            lureSpawn = Config.Bind(SecLures, "SpawnIfNoneNearby", true, "true = sind weniger als SpawnMin passende Kreaturen in der Naehe, erscheinen weitere (zusammen SpawnMin bis SpawnMax; nur im passenden Biom, nie ein Boss). Sofort wirksam.");
            lureSpawnMin = Config.Bind(SecLures, "SpawnMin", 2, new ConfigDescription("Sind weniger passende Kreaturen in der Naehe, fuellt der Koeder auf. Sofort wirksam.", new AcceptableValueRange<int>(1, 10)));
            lureSpawnMax = Config.Bind(SecLures, "SpawnMax", 3, new ConfigDescription("Auf hoechstens so viele Kreaturen fuellt der Koeder auf (nie mehr als MaxCreatures). Sofort wirksam.", new AcceptableValueRange<int>(1, 10)));
            lureNeedBoss = Config.Bind(SecLures, "Tier3NeedsBoss", true, "true = Stufe 3 erst herstellbar, wenn der Boss des Bioms besiegt ist. Sofort wirksam.");
            lureYield = Config.Bind(SecLures, "Yield", 3, new ConfigDescription("Stueck pro Herstellung (Stufe 1). Neustart noetig.", new AcceptableValueRange<int>(1, 10)));
            lureUpgrade = Config.Bind(SecLures, "LuresPerUpgrade", 3, new ConfigDescription("So viele Koeder der Stufe darunter kostet einer der naechsten Stufe (plus eine Trophaee). Neustart noetig.", new AcceptableValueRange<int>(1, 10)));
            foreach (var l in Lures)
            {
                string sec = "Lure - " + l.Id;
                lureOn[l.Id] = Config.Bind(sec, "Enabled", true, "Diesen Koeder aktivieren; Neustart noetig.");
                lureIng[l.Id] = Config.Bind(sec, "Ingredients", l.Ingredients, "Zutaten der Stufe 1. Prefab:Anzahl, kommagetrennt; Neustart noetig.");
                lureCatch[l.Id] = Config.Bind(sec, "Creatures", l.Creatures, "Kreaturen, die der Koeder anlockt. Prefab:Gewicht, kommagetrennt. Gewicht = wie oft sie erscheint, wenn nichts in der Naehe ist (0 = nur anlocken). Bosse sind immer gesperrt. Neustart noetig.");
                lureTr2[l.Id] = Config.Bind(sec, "TrophyTier2", l.Trophy2, "Trophaee fuer Stufe 2 (Prefab); Neustart noetig.");
                lureTr3[l.Id] = Config.Bind(sec, "TrophyTier3", l.Trophy3, "Trophaee fuer Stufe 3 (Prefab); Neustart noetig.");
            }
            SyncLureRules();
            Config.SettingChanged += (s, a) => SyncLureRules();
        }

        private void SyncLureRules()
        {
            LureRules.Radius = lureRadius.Value; LureRules.EatSeconds = lureEat.Value; LureRules.Max = lureMax.Value; LureRules.FullSeconds = lureFull.Value;
            LureRules.Cooldown = lureCooldown.Value; LureRules.InCombat = lureInCombat.Value; LureRules.Spawn = lureSpawn.Value; LureRules.NeedBoss = lureNeedBoss.Value;
            LureRules.SpawnMin = lureSpawnMin.Value; LureRules.SpawnMax = lureSpawnMax.Value;
        }

        private void RegisterLures()
        {
            if (!luresEnabled.Value) return;
            int ok = 0;
            foreach (var l in Lures)
            {
                if (!lureOn[l.Id].Value) continue;
                try { RegisterLure(l); ok++; }
                catch (Exception ex) { Logger.LogWarning("Köder " + l.Id + " übersprungen: " + ex.Message); }
            }
            try { LureRules.EatEffect = FindEatEffect(); } catch (Exception) { }
            Logger.LogInfo("Köder: " + ok + " registriert (je 3 Stufen)");
        }

        private static EffectList FindEatEffect()
        {
            var boar = PrefabManager.Instance.GetPrefab("Boar");
            var h = boar != null ? boar.GetComponent<Humanoid>() : null;
            return h != null ? h.m_consumeItemEffects : null;
        }

        private void RegisterLure(LureSpec l)
        {
            l.Catch.Clear();
            foreach (var part in lureCatch[l.Id].Value.Split(','))
            {
                var t = part.Trim().Split(':'); if (t[0].Length == 0) continue;
                float w = 1f; if (t.Length > 1) float.TryParse(t[1], NumberStyles.Float, CultureInfo.InvariantCulture, out w);
                var prefab = PrefabManager.Instance.GetPrefab(t[0]);
                var ch = prefab != null ? prefab.GetComponent<Character>() : null;
                if (ch == null || prefab.GetComponent<BaseAI>() == null) { Logger.LogWarning("Köder " + l.Id + ": Kreatur nicht gefunden, übersprungen: " + t[0]); continue; }
                if (LureRules.IsBossLike(ch, t[0])) { Logger.LogWarning("Köder " + l.Id + ": Bosse sind gesperrt, übersprungen: " + t[0]); continue; }
                l.Catch[t[0]] = Mathf.Max(0f, w);
            }
            if (l.Catch.Count == 0) throw new Exception("keine gueltigen Kreaturen");
            var reqs = new List<RequirementConfig>();
            foreach (var part in lureIng[l.Id].Value.Split(','))
            {
                var t = part.Trim().Split(':'); int n;
                if (t.Length != 2 || !int.TryParse(t[1], out n)) { Logger.LogWarning("Köder " + l.Id + ": Zutat ungültig: " + part); continue; }
                if (PrefabManager.Instance.GetPrefab(t[0]) == null) { Logger.LogWarning("Köder " + l.Id + ": Zutat nicht gefunden, übersprungen: " + t[0]); continue; }
                reqs.Add(new RequirementConfig(t[0], n));
            }
            if (reqs.Count == 0) throw new Exception("keine gueltigen Zutaten");

            string below = null;
            for (int tier = 1; tier <= 3; tier++)
            {
                string id = LurePrefix + l.Id + (tier == 1 ? "" : "_" + tier), key = l.Key + (tier == 1 ? "" : "_" + tier);
                string trophy = tier == 2 ? lureTr2[l.Id].Value.Trim() : tier == 3 ? lureTr3[l.Id].Value.Trim() : null;
                if (trophy != null && PrefabManager.Instance.GetPrefab(trophy) == null) { Logger.LogWarning("Köder " + l.Id + " Stufe " + tier + " übersprungen, Trophäe fehlt: " + trophy); break; }
                var go = PrefabManager.Instance.CreateClonedPrefab(id, "QueensJam");
                if (go == null) throw new Exception("Vorlage QueensJam fehlt");
                var item = go.GetComponent<ItemDrop>();
                item.m_itemData.m_dropPrefab = go;
                var sh = item.m_itemData.m_shared;
                sh.m_name = "$" + key; sh.m_description = "$" + key + "_desc";
                // kein Essen: der UseItem-Patch wirft den Koeder
                sh.m_food = 0f; sh.m_foodStamina = 0f; sh.m_foodEitr = 0f; sh.m_foodRegen = 0f; sh.m_foodBurnTime = 0f;
                sh.m_appendToolTip = null; sh.m_consumeStatusEffect = null;
                sh.m_maxStackSize = 20; sh.m_weight = 0.5f;
                try { ApplyEmbeddedIcon(item, "Lure_" + l.Id + (tier == 1 ? "" : "_" + tier)); } catch (Exception ex) { Logger.LogWarning("Icon " + id + ": " + ex.Message); }
                string model = LurePrefix + l.Id;
                if (ModelLoader.Has(model))
                {
                    try { ApplyDishModel(go, model); }
                    catch (Exception ex) { Logger.LogWarning("Modell " + l.Id + ": " + ex.Message); }
                }
                if (tier == 1) RegisterThrownLure(l, go);
                ItemManager.Instance.AddItem(new CustomItem(go, true));
                var need = tier == 1 ? reqs.ToArray() : new[] { new RequirementConfig(below, lureUpgrade.Value), new RequirementConfig(trophy, 1) };
                ItemManager.Instance.AddRecipe(new CustomRecipe(new RecipeConfig {
                    Name = "Recipe_" + id, Item = id, CraftingStation = Station, MinStationLevel = l.Level, Amount = tier == 1 ? lureYield.Value : 1, Requirements = need }));
                LureRules.ByName[sh.m_name] = new KeyValuePair<LureSpec, int>(l, tier);
                if (tier == 3)
                    LureRules.BossGated.Add(new[] { id, sh.m_name, "$" + l.Key + "_hint", id, "$vfp_lure_locked", "$vfp_lure_locked_desc", l.BossKey, "$" + l.Key });
                below = id;
            }
        }

        /// <summary>Der geworfene Koeder: Kopie des Gegenstands ohne ItemDrop (kann nicht aufgesammelt oder gestapelt werden), nicht dauerhaft gespeichert.</summary>
        private static void RegisterThrownLure(LureSpec l, GameObject itemGo)
        {
            var go = PrefabManager.Instance.CreateClonedPrefab(ThrownPrefix + l.Id, itemGo);
            if (go == null) throw new Exception("geworfener Koeder nicht moeglich");
            foreach (var d in go.GetComponents<ItemDrop>()) DestroyImmediate(d);
            var nv = go.GetComponent<ZNetView>();
            if (nv == null) throw new Exception("ZNetView fehlt");
            nv.m_persistent = false;
            go.AddComponent<ThrownLure>().LureId = l.Id;
            AddLureHaze(go, l.Haze);
            PrefabManager.Instance.AddPrefab(go);
        }

        /// <summary>Schwacher farbiger Dunst und Lichtschein am Boden.</summary>
        private static void AddLureHaze(GameObject go, Color color)
        {
            var lg = new GameObject("VFP_LureGlow"); lg.transform.SetParent(go.transform, false); lg.transform.localPosition = Vector3.up * 0.45f;
            var light = lg.AddComponent<Light>();
            light.type = LightType.Point; light.color = color; light.intensity = 0.9f; light.range = 3.5f; light.shadows = LightShadows.None;
            var mat = CauldronCooking.HazeMaterial();
            if (mat == null) return;
            var root = new GameObject("VFP_LureHaze"); root.transform.SetParent(go.transform, false); root.transform.localPosition = Vector3.up * 0.15f;
            var ps = root.AddComponent<ParticleSystem>();
            var main = ps.main;
            main.loop = true; main.playOnAwake = true; main.maxParticles = 30;
            main.startLifetime = new ParticleSystem.MinMaxCurve(2f, 3.5f); main.startSpeed = new ParticleSystem.MinMaxCurve(0.10f, 0.25f);
            main.startSize = new ParticleSystem.MinMaxCurve(0.35f, 0.70f); main.startRotation = new ParticleSystem.MinMaxCurve(0f, Mathf.PI * 2f);
            main.startColor = new Color(color.r, color.g, color.b, 0.35f); main.gravityModifier = -0.01f; main.simulationSpace = ParticleSystemSimulationSpace.World;
            var em = ps.emission; em.rateOverTime = 7f;
            var shape = ps.shape; shape.shapeType = ParticleSystemShapeType.Circle; shape.radius = 0.35f; shape.rotation = new Vector3(-90f, 0f, 0f);
            var fade = ps.colorOverLifetime; fade.enabled = true;
            var g = new Gradient();
            g.SetKeys(new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) },
                      new[] { new GradientAlphaKey(0f, 0f), new GradientAlphaKey(0.6f, 0.3f), new GradientAlphaKey(0f, 1f) });
            fade.color = new ParticleSystem.MinMaxGradient(g);
            var r = root.GetComponent<ParticleSystemRenderer>(); r.renderMode = ParticleSystemRenderMode.Billboard; r.sharedMaterial = mat;
        }

        private void AddLureTranslations(Dictionary<string, string> de, Dictionary<string, string> en)
        {
            de["vfp_group_lure"] = "Köder"; en["vfp_group_lure"] = "Lures";
            de["vfp_lure_wait"] = "Zu früh für den nächsten Köder"; en["vfp_lure_wait"] = "Too soon for another lure";
            de["vfp_lure_comes"] = "Etwas hat den Köder gewittert ..."; en["vfp_lure_comes"] = "Something has caught the scent ...";
            de["vfp_lure_nothing"] = "Hier beißt nichts an"; en["vfp_lure_nothing"] = "Nothing here takes the bait";
            de["vfp_lure_locked"] = "??? – Köder Stufe III"; en["vfp_lure_locked"] = "??? – Tier III lure";
            de["vfp_lure_locked_desc"] = "Besiege den Boss, um die höchste Stufe dieses Köders herzustellen."; en["vfp_lure_locked_desc"] = "Defeat the boss to craft the highest tier of this lure.";
            string[] tierDe = { "Stufe I: Kreaturen ohne Stern.", "Stufe II: Kreaturen bis zu einem Stern.", "Stufe III: Kreaturen mit beliebig vielen Sternen." };
            string[] tierEn = { "Tier I: creatures without a star.", "Tier II: creatures with up to one star.", "Tier III: creatures with any number of stars." };
            const string howDe = "Benutzen, um ihn zu werfen. Sind zu wenige in der Nähe, kommen weitere, aber nur im passenden Biom. Bosse beißen nie an.";
            const string howEn = "Use it to throw it. If too few are nearby, more will come, but only in the matching biome. Bosses never take the bait.";
            foreach (var l in Lures)
            {
                de[l.Key + "_hint"] = "Besiege " + l.BossDe + "."; en[l.Key + "_hint"] = "Defeat " + l.BossEn + ".";
                for (int t = 0; t < 3; t++)
                {
                    string k = l.Key + (t == 0 ? "" : "_" + (t + 1)), num = t == 0 ? "" : t == 1 ? " II" : " III";
                    de[k] = l.De + num; en[k] = l.En + num;
                    de[k + "_desc"] = l.DescDe + "\n\n<color=#ffd27a>Lockt an: " + l.CatchDe + ".\n" + tierDe[t] + "</color>\n" + howDe;
                    en[k + "_desc"] = l.DescEn + "\n\n<color=#ffd27a>Attracts: " + l.CatchEn + ".\n" + tierEn[t] + "</color>\n" + howEn;
                }
            }
        }

        private void ApplyLurePatches()
        {
            try
            {
                if (harmony == null) harmony = new Harmony(Guid);
                foreach (var t in typeof(LurePatches).GetNestedTypes(BindingFlags.Public | BindingFlags.NonPublic))
                {
                    try { harmony.CreateClassProcessor(t).Patch(); }
                    catch (Exception ex) { Logger.LogWarning("Köder-Patch " + t.Name + " nicht aktiv: " + ex.Message); }
                }
            }
            catch (Exception ex) { Logger.LogWarning("Köder-Patches: " + ex.Message); }
        }
    }

    /// <summary>Werte aus der Config und feste Regeln der Koeder.</summary>
    internal static class LureRules
    {
        public static float Radius = 20f, EatSeconds = 8f, FullSeconds = 60f, Cooldown = 30f;
        public static int Max = 3, SpawnMin = 2, SpawnMax = 3;
        public static bool InCombat = true, Spawn = true, NeedBoss = true;
        public static EffectList EatEffect;
        /// <summary>Item-Name ($vfp_lure_...) -> Koeder und Stufe.</summary>
        public static readonly Dictionary<string, KeyValuePair<VikingFoodPlus.LureSpec, int>> ByName = new Dictionary<string, KeyValuePair<VikingFoodPlus.LureSpec, int>>();
        /// <summary>Stufe 3: { Item, Name, Hinweis, Icon-Prefab, Titel, Erklaerung, Boss-Schluessel, Name der Stufe 1 }, Aufbau wie RecipeGroups.VictoryItems.</summary>
        public static readonly List<string[]> BossGated = new List<string[]>();
        public const string FullKey = "vfp_lure_full";

        /// <summary>Feste Sperre fuer Bosse, Mini-Bosse und Hildirs Gegner. Auch eine geaenderte Config kommt hier nicht vorbei.</summary>
        public static bool IsBossLike(Character c, string prefab)
        {
            if (c == null || c.IsBoss() || !string.IsNullOrEmpty(c.m_bossEvent)) return true;
            if (!string.IsNullOrEmpty(c.m_defeatSetGlobalKey) && c.m_defeatSetGlobalKey.StartsWith("defeated_", StringComparison.OrdinalIgnoreCase)) return true;
            string n = (prefab ?? "").ToLowerInvariant();
            foreach (var bad in new[] { "hildir", "boss", "brutebro", "dyrnwyn", "eikthyr", "gd_king", "bonemass", "goblinking", "seekerqueen", "fader", "frozenking", "fimbul" }) if (n.Contains(bad)) return true;
            return n == "dragon";
        }

        /// <summary>Passt die Kreatur zum Koeder? (Art, Sterne, wild, kein Boss, kein Ueberfall)</summary>
        public static bool Fits(VikingFoodPlus.LureSpec l, int tier, Character c)
        {
            if (l == null || c == null || c.IsDead() || c.IsPlayer() || c.IsTamed()) return false;
            string n = VikingFoodPlus.PrefabName(c.gameObject);
            if (!l.Catch.ContainsKey(n) || IsBossLike(c, n)) return false;
            int stars = c.GetLevel() - 1;
            if (tier == 1 && stars > 0 || tier == 2 && stars > 1) return false;
            var mai = c.GetComponent<MonsterAI>();
            return mai == null || !mai.IsEventCreature();
        }

        public static bool IsFull(ZNetView nv) { return nv.GetZDO().GetLong(FullKey, 0L) > AnimalFeed.Now(); }
        public static void SetFull(ZNetView nv, float seconds) { if (nv != null && nv.IsValid() && nv.IsOwner()) nv.GetZDO().Set(FullKey, AnimalFeed.Now() + (long)seconds); }
        public static float FlatDistance(Vector3 a, Vector3 b) { a.y = b.y; return Vector3.Distance(a, b); }
        /// <summary>So nah muss eine Kreatur zum Fressen heran.</summary>
        public static float Reach(Character c) { return 1.3f + c.GetRadius(); }
    }

    /// <summary>Ein geworfener Koeder in der Welt. Nur sein Besitzer waehlt die Kreaturen aus und schreibt sie in die ZDO ("vfp_guests");
    /// gelenkt wird jede Kreatur von dem Rechner, dem sie gehoert (LureMind).</summary>
    public class ThrownLure : MonoBehaviour
    {
        internal static readonly List<ThrownLure> Active = new List<ThrownLure>();
        internal const string TierKey = "vfp_lure_tier", GuestKey = "vfp_guests", FilledKey = "vfp_lure_filled";
        public string LureId;

        private ZNetView nview;
        private VikingFoodPlus.LureSpec spec;
        private readonly List<string> guests = new List<string>();
        private string rawGuests = "";
        private float age, idle, eaten, nextTick, nextSpawn = 2f;
        private bool hadGuest, gaveUp;

        private void Awake()
        {
            nview = GetComponent<ZNetView>();
            foreach (var l in VikingFoodPlus.Lures) if (l.Id == LureId) spec = l;
            if (nview == null || nview.GetZDO() == null || spec == null) return;   // Vorlage, nicht in der Welt
            Active.Add(this);
            var body = GetComponent<Rigidbody>();
            if (body != null) body.constraints = RigidbodyConstraints.FreezeRotationX | RigidbodyConstraints.FreezeRotationZ;   // landet aufrecht
        }

        private void OnDestroy()
        {
            if (Active.Remove(this)) LureMind.LureGone(this);
        }

        internal bool IsGuest(string id) { return guests.Contains(id); }

        private int Tier { get { return Mathf.Clamp(nview.GetZDO().GetInt(TierKey, 1), 1, 3); } }

        private void Update()
        {
            if (spec == null || nview == null || !nview.IsValid() || Time.time < nextTick) return;
            const float step = 0.25f;
            nextTick = Time.time + step;
            try
            {
                if (nview.IsOwner()) OwnerTick(step);
                else ReadGuests();
            }
            catch (Exception ex) { Debug.LogWarning("[Viking Feast] Köder: " + ex.Message); nextTick = Time.time + 5f; }
        }

        private void ReadGuests()
        {
            string raw = nview.GetZDO().GetString(GuestKey, "");
            if (raw == rawGuests) return;
            rawGuests = raw; guests.Clear();
            foreach (var g in raw.Split(';')) if (g.Length > 0) guests.Add(g);
            if (guests.Count > 0) hadGuest = true;
        }

        private void WriteGuests()
        {
            string raw = string.Join(";", guests.ToArray());
            if (raw == rawGuests) return;
            rawGuests = raw; nview.GetZDO().Set(GuestKey, raw);
        }

        private void OwnerTick(float dt)
        {
            ReadGuests();
            age += dt;
            int tier = Tier;
            var pos = transform.position;
            // 1. Gaeste pruefen: tot, weg, satt (auch nach einem Treffer) -> raus
            bool eating = false;
            var all = Character.GetAllCharacters();
            for (int i = guests.Count - 1; i >= 0; i--)
            {
                Character c = null;
                foreach (var x in all) if (x != null && x.GetZDOID().ToString() == guests[i]) { c = x; break; }
                var nv = c != null ? c.GetComponent<ZNetView>() : null;
                if (c == null || c.IsDead() || nv == null || !nv.IsValid() || LureRules.IsFull(nv)) { guests.RemoveAt(i); continue; }
                if (LureRules.FlatDistance(c.transform.position, pos) <= LureRules.Reach(c) + 0.6f) eating = true;
            }
            // 2. freie Plaetze mit den naechsten passenden Kreaturen fuellen
            while (guests.Count < LureRules.Max)
            {
                Character best = null; float bestD = LureRules.Radius;
                foreach (var c in all)
                {
                    if (c == null) continue;
                    float d = Vector3.Distance(c.transform.position, pos);
                    if (d > bestD || !LureRules.Fits(spec, tier, c)) continue;
                    var nv = c.GetComponent<ZNetView>(); var ai = c.GetComponent<BaseAI>();
                    if (nv == null || !nv.IsValid() || ai == null || LureRules.IsFull(nv)) continue;
                    if (!LureRules.InCombat && ai.IsAlerted()) continue;
                    if (Taken(c.GetZDOID().ToString())) continue;
                    best = c; bestD = d;
                }
                if (best == null) break;
                guests.Add(best.GetZDOID().ToString()); hadGuest = true;
            }
            // 3. zu wenige da: einmal auf 2 bis 3 Kreaturen auffuellen (steht schon eine da, nach 2 Sekunden, sonst nach 5), notfalls alle 3 Sekunden ein neuer Versuch
            if (!gaveUp && age >= nextSpawn && (guests.Count > 0 || age >= 5f) && !nview.GetZDO().GetBool(FilledKey, false))
            {
                nextSpawn = age + 3f;
                bool can = LureRules.Spawn && RightPlace();
                int least = Mathf.Min(LureRules.Max, LureRules.SpawnMin), came = 0;
                if (guests.Count >= least) nview.GetZDO().Set(FilledKey, true);      // genug da
                else
                {
                    if (can)
                    {
                        int want = Mathf.Min(LureRules.Max, UnityEngine.Random.Range(LureRules.SpawnMin, Mathf.Max(LureRules.SpawnMin, LureRules.SpawnMax) + 1));
                        Vector3? pack = null;      // die erste gibt die Richtung vor, die anderen kommen neben ihr
                        while (guests.Count < want)
                        {
                            var c = TrySpawn(tier, pack) ?? (pack != null ? TrySpawn(tier, null) : null);
                            if (c == null) break;
                            if (pack == null) pack = c.transform.position;
                            guests.Add(c.GetZDOID().ToString()); came++;
                        }
                    }
                    if (came > 0) { hadGuest = true; eaten = 0f; nview.GetZDO().Set(FilledKey, true); }   // der Koeder bleibt liegen, bis auch die Neuen fressen koennen
                    else if (!can || age >= 29f) gaveUp = true;
                    var pl = Player.m_localPlayer;
                    if ((came > 0 || gaveUp && !hadGuest) && pl != null && Vector3.Distance(pl.transform.position, pos) < 40f)
                        pl.Message(MessageHud.MessageType.Center, came > 0 ? "$vfp_lure_comes" : "$vfp_lure_nothing", 0, null, false);
                }
            }
            WriteGuests();
            // 4. aufgefressen, liegen geblieben oder zu alt
            if (eating) eaten += dt;
            idle = guests.Count == 0 ? idle + dt : 0f;
            if (eaten >= LureRules.EatSeconds || idle >= 30f || age >= 120f) ZNetScene.instance.Destroy(gameObject);
        }

        /// <summary>Frisst die Kreatur schon an einem anderen Koeder?</summary>
        private bool Taken(string id)
        {
            foreach (var l in Active) if (l != null && l.IsGuest(id)) return true;
            return false;
        }

        /// <summary>Im passenden Biom und nicht in einem Dungeon? Nur dann erscheint eine Kreatur.</summary>
        private bool RightPlace()
        {
            var pos = transform.position;
            return !Character.InInterior(pos) && Heightmap.FindBiome(pos) == spec.Biome;
        }

        /// <summary>Eine Kreatur mit genau den Sternen der Stufe, moeglichst 25 bis 35 m entfernt, auch an einer Basis.
        /// Findet sich kein guter Platz, wird es Schritt fuer Schritt naeher und lockerer versucht, damit im passenden Biom immer etwas kommt.
        /// pack = Platz der ersten Kreatur: 2 bis 6 m daneben suchen (Rudel).</summary>
        private Character TrySpawn(int tier, Vector3? pack)
        {
            var pos = transform.position; var zs = ZoneSystem.instance;
            if (zs == null || ZNetScene.instance == null) return null;
            float sum = 0f; foreach (var w in spec.Catch.Values) sum += w;
            if (sum <= 0f) return null;
            float roll = UnityEngine.Random.Range(0f, sum); string pick = null;
            foreach (var kv in spec.Catch) { if (kv.Value <= 0f) continue; pick = kv.Key; roll -= kv.Value; if (roll <= 0f) break; }
            var prefab = pick != null ? ZNetScene.instance.GetPrefab(pick) : null;
            if (prefab == null || LureRules.IsBossLike(prefab.GetComponent<Character>(), pick)) return null;
            float[] near = { 25f, 18f, 12f, 6f }, far = { 35f, 30f, 25f, 20f }, fromPlayer = { 14f, 12f, 8f, 4f };
            for (int i = 0; i < 100; i++)
            {
                int step = i / 25;
                float a = UnityEngine.Random.Range(0f, Mathf.PI * 2f), d = UnityEngine.Random.Range(near[step], far[step]), h, h2;
                if (pack != null) d = UnityEngine.Random.Range(2f, 6f);
                var p = (pack ?? pos) + new Vector3(Mathf.Sin(a) * d, 0f, Mathf.Cos(a) * d);
                if (!zs.IsZoneLoaded(p) || !zs.GetGroundHeight(p, out h)) continue;
                p.y = h;
                if (h < zs.m_waterLevel + 0.2f || Heightmap.FindBiome(p) != spec.Biome || zs.IsLava(p) || Player.IsPlayerInRange(p, fromPlayer[step])) continue;
                if (Mathf.Abs(zs.GetSolidHeight(p) - h) > 0.6f) continue;   // Haus, Mauer oder Felsen ueber dem Boden
                if (step < 3)
                {
                    if (Mathf.Abs(h - pos.y) > 14f || EffectArea.IsPointInsideNoMonsterArea(p) != null) continue;
                    if (pack != null && Mathf.Abs(h - pack.Value.y) > 2f) continue;   // Rudel auf gleicher Hoehe, nicht auf dem Felsen daneben
                    if (!zs.GetGroundHeight(p + Vector3.right * 1.5f, out h2) || Mathf.Abs(h2 - h) > 1.5f) continue;   // zu steil
                }
                var go = Instantiate(prefab, p + Vector3.up * 0.3f, Quaternion.LookRotation(new Vector3(pos.x - p.x, 0f, pos.z - p.z)));
                var c = go.GetComponent<Character>();
                if (c != null) c.SetLevel(tier);
                return c;
            }
            return null;
        }
    }

    /// <summary>Lenkt Kreaturen, die ein Koeder ausgewaehlt hat. Laeuft nur beim Besitzer der Kreatur.</summary>
    internal static class LureMind
    {
        private sealed class State
        {
            public ZNetView View; public Character Self; public string Id;
            public ThrownLure Lure; public bool AtLure;
            public float LastHurt, BestDist, Stuck, NextBite;
        }

        private static readonly Dictionary<BaseAI, State> States = new Dictionary<BaseAI, State>();
        private static readonly FieldInfo HurtField = AccessTools.Field(typeof(BaseAI), "m_timeSinceHurt");
        private static readonly FieldInfo TargetField = AccessTools.Field(typeof(MonsterAI), "m_targetCreature"), StaticField = AccessTools.Field(typeof(MonsterAI), "m_targetStatic"),
            AnimalTarget = AccessTools.Field(typeof(AnimalAI), "m_target");
        private static readonly MethodInfo WakeMethod = AccessTools.Method(typeof(MonsterAI), "Wakeup"), AlertMethod = AccessTools.Method(typeof(BaseAI), "SetAlerted", new[] { typeof(bool) }),
            MoveMethod = AccessTools.Method(typeof(BaseAI), "MoveTo", new[] { typeof(float), typeof(Vector3), typeof(float), typeof(bool) });
        /// <summary>BaseAI.UpdateAI ohne die Ueberschreibung in MonsterAI/AnimalAI (Heilung, Zeitzaehler, Springen).</summary>
        private static readonly Func<BaseAI, float, bool> BaseUpdate = AccessTools.MethodDelegate<Func<BaseAI, float, bool>>(AccessTools.Method(typeof(BaseAI), "UpdateAI", new[] { typeof(float) }), null, false);

        /// <summary>true = der Koeder lenkt diese Kreatur, Valheims eigene KI wird uebersprungen.</summary>
        internal static bool Drive(BaseAI ai, float dt, ref bool result)
        {
            if (ThrownLure.Active.Count == 0 || ai == null) return false;
            State st;
            if (!States.TryGetValue(ai, out st))
            {
                st = new State { View = ai.GetComponent<ZNetView>(), Self = ai.GetComponent<Character>() };
                States[ai] = st;
            }
            if (st.View == null || !st.View.IsValid() || !st.View.IsOwner() || st.Self == null || st.Self.IsDead()) return false;
            if (st.Id == null) st.Id = st.Self.GetZDOID().ToString();
            ThrownLure lure = null;
            foreach (var l in ThrownLure.Active) if (l != null && l.IsGuest(st.Id)) { lure = l; break; }
            if (lure == null || LureRules.IsFull(st.View)) { st.Lure = null; return false; }

            float hurt = (float)HurtField.GetValue(ai);
            var pos = lure.transform.position;
            float dist = LureRules.FlatDistance(st.Self.transform.position, pos);
            var mai = ai as MonsterAI;
            if (st.Lure != lure)
            {
                st.Lure = lure; st.AtLure = false; st.LastHurt = hurt; st.BestDist = dist; st.Stuck = 0f; st.NextBite = 0f;
                if (mai != null && mai.IsSleeping()) WakeMethod.Invoke(mai, null);
            }
            if (hurt < st.LastHurt)      // Treffer: sofort zurueck in den Kampf, 10 Sekunden lang kein Koeder
            {
                LureRules.SetFull(st.View, 10f); st.Lure = null;
                return false;
            }
            if (mai != null) { TargetField.SetValue(mai, null); StaticField.SetValue(mai, null); }
            else if (ai is AnimalAI) AnimalTarget.SetValue(ai, null);
            if (ai.IsAlerted()) AlertMethod.Invoke(ai, new object[] { false });

            result = BaseUpdate(ai, dt);
            st.LastHurt = (float)HurtField.GetValue(ai);
            if (!result) return true;

            float reach = LureRules.Reach(st.Self);
            if (dist <= reach || (st.AtLure && dist <= reach + 0.5f))
            {
                st.AtLure = true;
                ai.StopMoving();
                var dir = pos - st.Self.transform.position; dir.y = 0f;
                if (dir.sqrMagnitude > 0.01f) ai.LookTowards(dir.normalized);
                if (Time.time >= st.NextBite) { st.NextBite = Time.time + 2f; Bite(st, mai, pos); }
                return true;
            }
            st.AtLure = false;
            MoveMethod.Invoke(ai, new object[] { dt, pos, reach * 0.7f, dist > 6f });
            // kein Weg zum Koeder (Wasser, Mauer): nach 6 Sekunden ohne Fortschritt aufgeben
            if (dist < st.BestDist - 0.5f) { st.BestDist = dist; st.Stuck = 0f; }
            else if ((st.Stuck += dt) > 6f) { LureRules.SetFull(st.View, 30f); st.Lure = null; }
            return true;
        }

        private static void Bite(State st, MonsterAI mai, Vector3 pos)
        {
            try
            {
                // Fress-Animation haben nur Kreaturen, die auch in Valheim fressen
                if (mai != null && mai.m_consumeItems != null && mai.m_consumeItems.Count > 0)
                {
                    var anim = st.Self.GetComponent<ZSyncAnimation>();
                    if (anim != null) anim.SetTrigger("consume");
                }
                var h = st.Self as Humanoid;
                var fx = h != null && h.m_consumeItemEffects != null && h.m_consumeItemEffects.m_effectPrefabs != null && h.m_consumeItemEffects.m_effectPrefabs.Length > 0 ? h.m_consumeItemEffects : LureRules.EatEffect;
                if (fx != null) fx.Create(pos, Quaternion.identity);
            }
            catch (Exception) { }
        }

        /// <summary>Koeder weg: wer davon gefressen hat, ist satt. Alte Eintraege aufraeumen.</summary>
        internal static void LureGone(ThrownLure lure)
        {
            try
            {
                var dead = new List<BaseAI>();
                foreach (var kv in States)
                {
                    if (kv.Key == null) { dead.Add(kv.Key); continue; }
                    if (kv.Value.Lure != lure) continue;
                    if (kv.Value.AtLure) LureRules.SetFull(kv.Value.View, LureRules.FullSeconds);
                    kv.Value.Lure = null;
                }
                if (ThrownLure.Active.Count == 0) States.Clear();
                else foreach (var d in dead) States.Remove(d);
            }
            catch (Exception) { States.Clear(); }
        }
    }

    /// <summary>Harmony-Patches der Koeder.</summary>
    public static class LurePatches
    {
        private static float nextThrow;

        [HarmonyPatch(typeof(MonsterAI), "UpdateAI")]
        public static class MonsterTick
        {
            public static bool Prefix(MonsterAI __instance, float __0, ref bool __result) { return RunVanilla(__instance, __0, ref __result); }
        }

        [HarmonyPatch(typeof(AnimalAI), "UpdateAI")]
        public static class AnimalTick
        {
            public static bool Prefix(AnimalAI __instance, float __0, ref bool __result) { return RunVanilla(__instance, __0, ref __result); }
        }

        private static bool warned;
        private static bool RunVanilla(BaseAI ai, float dt, ref bool result)
        {
            try { return !LureMind.Drive(ai, dt, ref result); }
            catch (Exception ex)
            {
                if (!warned) { warned = true; Debug.LogWarning("[Viking Feast] Köder: " + ex); }
                return true;
            }
        }

        /// <summary>Hotbar-Taste oder Rechtsklick: Koeder werfen statt essen.</summary>
        [HarmonyPatch(typeof(Humanoid), "UseItem")]
        public static class Throw
        {
            public static bool Prefix(Humanoid __instance, Inventory __0, ItemDrop.ItemData __1)
            {
                KeyValuePair<VikingFoodPlus.LureSpec, int> lure;
                if (__1 == null || __1.m_shared == null || !LureRules.ByName.TryGetValue(__1.m_shared.m_name, out lure)) return true;
                var pl = __instance as Player;
                if (pl == null) return false;
                try
                {
                    var hover = pl.GetHoverObject();
                    if (hover != null && hover.GetComponentInParent<ItemStand>() != null) return true;   // Objektstaender: Valheim stellt ihn auf
                    if (pl != Player.m_localPlayer || pl.IsDead() || pl.IsTeleporting()) return false;
                    var inv = __0 ?? pl.GetInventory();
                    if (inv == null || !inv.ContainsItem(__1)) return false;
                    float left = nextThrow - Time.time;
                    if (left > 0f && left <= LureRules.Cooldown)
                    {
                        pl.Message(MessageHud.MessageType.Center, "$vfp_lure_wait (" + Mathf.CeilToInt(left) + " s)", 0, null, false);
                        return false;
                    }
                    var prefab = ZNetScene.instance != null ? ZNetScene.instance.GetPrefab(VikingFoodPlus.ThrownPrefix + lure.Key.Id) : null;
                    if (prefab == null) return false;
                    var dir = pl.GetLookDir();
                    var flat = new Vector3(dir.x, 0f, dir.z).normalized;
                    var go = UnityEngine.Object.Instantiate(prefab, pl.GetEyePoint() + flat * 0.7f, Quaternion.LookRotation(flat));
                    var nv = go.GetComponent<ZNetView>();
                    if (nv == null || !nv.IsValid()) { UnityEngine.Object.Destroy(go); return false; }
                    nv.GetZDO().Set(ThrownLure.TierKey, lure.Value);
                    var body = go.GetComponent<Rigidbody>();
                    if (body != null) { body.WakeUp(); body.AddForce(flat * 7.5f + Vector3.up * (3.5f + 4f * Mathf.Clamp(dir.y, -0.7f, 0.7f)), ForceMode.VelocityChange); }   // rund 8 m weit
                    inv.RemoveOneItem(__1);
                    nextThrow = Time.time + LureRules.Cooldown;
                    var anim = pl.GetComponent<ZSyncAnimation>();
                    if (anim != null) anim.SetTrigger("interact");
                }
                catch (Exception ex) { Debug.LogWarning("[Viking Feast] Köder: " + ex.Message); }
                return false;
            }
        }

        /// <summary>Stufe 3 gibt es erst nach dem Bosssieg: Rezept sonst abgeschaltet (Liste, Lernen). Am Runenkessel steht dann ??? mit Hinweis.</summary>
        internal static void SyncRecipes()
        {
            try
            {
                if (ObjectDB.instance == null || ZoneSystem.instance == null || LureRules.BossGated.Count == 0) return;
                foreach (var g in LureRules.BossGated)
                {
                    bool open = !LureRules.NeedBoss || VikingFoodPlus.BossDefeated(g[6]);
                    foreach (var r in ObjectDB.instance.m_recipes)
                        if (r != null && r.m_item != null && r.m_item.name == g[0]) { r.m_enabled = open; break; }
                }
            }
            catch (Exception) { }
        }

        [HarmonyPatch(typeof(InventoryGui), "UpdateRecipeList")]
        public static class GateList { [HarmonyPriority(Priority.First)] public static void Prefix() { SyncRecipes(); } }

        [HarmonyPatch(typeof(Player), "UpdateKnownRecipesList")]
        public static class GateLearn { public static void Prefix() { SyncRecipes(); } }
    }
}
