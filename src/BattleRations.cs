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
    /// <summary>Kampfrationen (ab 2.0.1, Konzept KONZEPT_KAMPFRATIONEN.md): kleine Riegel und Happen, die keinen Essensplatz belegen.
    /// Beim Essen etwas Gesundheit/Ausdauer/Eitr ueber 3 Sekunden, danach 5 Minuten ein kleiner Bonus.
    /// Alle Rationen teilen sich eine Kategorie: solange eine wirkt, kann man keine weitere essen.</summary>
    public partial class VikingFoodPlus
    {
        internal const string SecRations = "8 - Battle Rations";
        internal const string RationPrefix = "VFP_Ration_";
        internal const string RationCategory = "vfp_ration";

        private sealed class RationSpec
        {
            public string Id, De, En, DescDe, DescEn, Ingredients;
            public int Level;
            public float Hp, Stamina, Eitr, Bonus;
            public string Effect;   // stamregen, attack, healthregen, frost, speed, eitrregen, fire, damage
        }

        private static readonly RationSpec[] Rations = new RationSpec[] {
            new RationSpec { Id = "BerryBite", De = "Beerenhappen", En = "Berry bite", Level = 1, Ingredients = "Raspberry:3,Honey:1,Dandelion:1",
                Hp = 10, Stamina = 10, Eitr = 0, Effect = "stamregen", Bonus = 0.15f,
                DescDe = "Süß, klebrig und schnell gegessen.", DescEn = "Sweet, sticky and quickly eaten." },
            new RationSpec { Id = "RangerJerky", De = "Waldläufer-Trockenfleisch", En = "Ranger's jerky", Level = 1, Ingredients = "DeerMeat:1,MushroomYellow:1,Blueberries:2",
                Hp = 15, Stamina = 15, Eitr = 0, Effect = "attack", Bonus = 0.10f,
                DescDe = "Zäh wie der Waldläufer, der es erfunden hat.", DescEn = "As tough as the ranger who invented it." },
            new RationSpec { Id = "BogSausageBite", De = "Moorwurst-Happen", En = "Bog sausage bite", Level = 2, Ingredients = "Entrails:2,Bloodbag:1,Turnip:1",
                Hp = 20, Stamina = 15, Eitr = 0, Effect = "healthregen", Bonus = 0.20f,
                DescDe = "Nicht fragen, was drin ist. Einfach kauen.", DescEn = "Don't ask what's inside. Just chew." },
            new RationSpec { Id = "WolfFatBar", De = "Wolfsfett-Riegel", En = "Wolf fat bar", Level = 2, Ingredients = "WolfMeat:1,Onion:1,FreezeGland:1",
                Hp = 25, Stamina = 20, Eitr = 0, Effect = "frost", Bonus = 0.25f,
                DescDe = "Hält warm, wenn der Berg beißt.", DescEn = "Keeps you warm when the mountain bites." },
            new RationSpec { Id = "CloudberryBar", De = "Moltebeeren-Riegel", En = "Cloudberry bar", Level = 2, Ingredients = "BarleyFlour:2,Cloudberry:2,Honey:1",
                Hp = 30, Stamina = 25, Eitr = 0, Effect = "speed", Bonus = 0.05f,
                DescDe = "Knusprig gebacken, für flinke Beine.", DescEn = "Baked crisp, for nimble legs." },
            new RationSpec { Id = "MagecapCube", De = "Magierpilz-Würfel", En = "Magecap cube", Level = 3, Ingredients = "MushroomMagecap:2,MushroomJotunPuffs:1,RoyalJelly:1",
                Hp = 30, Stamina = 25, Eitr = 20, Effect = "eitrregen", Bonus = 0.15f,
                DescDe = "Leuchtet leicht. Kribbelt auf der Zunge.", DescEn = "Glows faintly. Tingles on the tongue." },
            new RationSpec { Id = "EmberBerryBar", De = "Glutbeeren-Riegel", En = "Ember berry bar", Level = 3, Ingredients = "AsksvinMeat:1,Vineberry:2,MushroomSmokePuff:1",
                Hp = 40, Stamina = 30, Eitr = 15, Effect = "fire", Bonus = 0.25f,
                DescDe = "Noch warm vom Aschland.", DescEn = "Still warm from the Ashlands." },
            new RationSpec { Id = "MoosePowerBar", De = "Elchfett-Kraftriegel", En = "Moose power bar", Level = 4, Ingredients = "MooseMeat:1,Oat:2,Lingonberry:2",
                Hp = 45, Stamina = 35, Eitr = 20, Effect = "damage", Bonus = 0.05f,
                DescDe = "Hafer, Fett und Beeren. Mehr braucht ein Krieger nicht.", DescEn = "Oats, fat and berries. A warrior needs nothing more." },
        };

        private ConfigEntry<bool> rationsEnabled;
        private ConfigEntry<float> rationDuration;
        private ConfigEntry<int> rationYield;
        private ConfigEntry<string> rationStation;
        private readonly Dictionary<string, ConfigEntry<bool>> ratEnabled = new Dictionary<string, ConfigEntry<bool>>();
        private readonly Dictionary<string, ConfigEntry<string>> ratIng = new Dictionary<string, ConfigEntry<string>>();
        private readonly Dictionary<string, ConfigEntry<float>> ratHp = new Dictionary<string, ConfigEntry<float>>(), ratSt = new Dictionary<string, ConfigEntry<float>>(),
            ratEitr = new Dictionary<string, ConfigEntry<float>>(), ratBonus = new Dictionary<string, ConfigEntry<float>>();

        private void BindRationConfig()
        {
            rationsEnabled = Config.Bind(SecRations, "Enabled", true,
                "Kampfrationen: kleine Riegel und Happen ohne Essensplatz, kurzer Bonus. Neustart noetig.");
            rationDuration = Config.Bind(SecRations, "Duration", 300f,
                new ConfigDescription("Wirkdauer in Sekunden. Solange eine Ration wirkt, kann man keine weitere essen. Neustart noetig.", new AcceptableValueRange<float>(30f, 1800f)));
            rationYield = Config.Bind(SecRations, "Yield", 3,
                new ConfigDescription("Stueck pro Herstellung. Neustart noetig.", new AcceptableValueRange<int>(1, 10)));
            rationStation = Config.Bind(SecRations, "CraftAt", "RuneCauldron",
                new ConfigDescription("Wo Rationen hergestellt werden: RuneCauldron = nur Runenkessel (Standard), RuneCauldronAndWorkbench = zusaetzlich an der Werkbank. Neustart noetig.",
                new AcceptableValueList<string>("RuneCauldron", "RuneCauldronAndWorkbench")));
            foreach (var r in Rations)
            {
                string sec = "Ration - " + r.Id;
                ratEnabled[r.Id] = Config.Bind(sec, "Enabled", true, "Diese Ration aktivieren; Neustart noetig.");
                ratIng[r.Id] = Config.Bind(sec, "Ingredients", r.Ingredients, "Prefab:Anzahl, kommagetrennt. Unbekannte Prefabs werden uebersprungen (Warnung im Log); Neustart noetig.");
                ratHp[r.Id] = Config.Bind(sec, "InstantHealth", r.Hp, "Gesundheit sofort (ueber 3 Sekunden); Neustart noetig.");
                ratSt[r.Id] = Config.Bind(sec, "InstantStamina", r.Stamina, "Ausdauer sofort (ueber 3 Sekunden); Neustart noetig.");
                ratEitr[r.Id] = Config.Bind(sec, "InstantEitr", r.Eitr, "Eitr sofort (ueber 3 Sekunden); Neustart noetig.");
                string what = BonusHelp(r.Effect);
                ratBonus[r.Id] = Config.Bind(sec, "Bonus", r.Bonus, new ConfigDescription(what + "; Neustart noetig.", new AcceptableValueRange<float>(0f, 1f)));
            }
        }

        private static string BonusHelp(string effect)
        {
            switch (effect)
            {
                case "stamregen": return "Ausdauer-Regeneration, 0.15 = +15 %";
                case "attack": return "Angriffe kosten weniger Ausdauer, 0.10 = -10 %";
                case "healthregen": return "Gesundheits-Regeneration, 0.20 = +20 %";
                case "frost": return "Weniger Frostschaden. Valheim kennt nur Stufen: bis 0.25 = -25 %, ab 0.5 = -50 %";
                case "speed": return "Laufgeschwindigkeit, 0.05 = +5 %";
                case "eitrregen": return "Eitr-Regeneration, 0.15 = +15 %";
                case "fire": return "Weniger Feuerschaden. Valheim kennt nur Stufen: bis 0.25 = -25 %, ab 0.5 = -50 %";
                case "damage": return "Waffenschaden, 0.05 = +5 %";
                default: return "Bonus";
            }
        }

        private void RegisterRations()
        {
            if (!rationsEnabled.Value) return;
            int ok = 0;
            foreach (var r in Rations)
            {
                if (!ratEnabled[r.Id].Value) continue;
                try { RegisterRation(r); ok++; }
                catch (Exception ex) { Logger.LogWarning("Kampfration " + r.Id + " übersprungen: " + ex.Message); }
            }
            Logger.LogInfo("Kampfrationen: " + ok + " registriert");
        }

        private void RegisterRation(RationSpec r)
        {
            string id = RationPrefix + r.Id, key = "vfp_ration_" + r.Id.ToLowerInvariant();
            var go = PrefabManager.Instance.CreateClonedPrefab(id, "QueensJam");
            if (go == null) throw new Exception("Vorlage QueensJam fehlt");
            var item = go.GetComponent<ItemDrop>();
            item.m_itemData.m_dropPrefab = go;
            var sh = item.m_itemData.m_shared;
            sh.m_name = "$" + key;
            sh.m_description = "$" + key + "_desc";
            // kein Essen: belegt keinen Essensplatz, wirkt nur ueber den Statuseffekt (wie Met)
            sh.m_food = 0f; sh.m_foodStamina = 0f; sh.m_foodEitr = 0f; sh.m_foodRegen = 0f; sh.m_foodBurnTime = 0f;
            sh.m_appendToolTip = null; sh.m_consumeStatusEffect = null;
            sh.m_maxStackSize = 20; sh.m_weight = 0.2f;
            try { ApplyEmbeddedIcon(item, "Ration_" + r.Id); } catch (Exception ex) { Logger.LogWarning("Icon " + r.Id + ": " + ex.Message); }
            Sprite icon = sh.m_icons != null && sh.m_icons.Length > 0 ? sh.m_icons[0] : null;
            sh.m_consumeStatusEffect = CreateRationEffect(r, key, icon);
            if (ModelLoader.Has(id))
            {
                try { ApplyDishModel(go, id); }
                catch (Exception ex) { Logger.LogWarning("Modell " + r.Id + ": " + ex.Message); }
            }
            ItemManager.Instance.AddItem(new CustomItem(go, true));

            var reqs = new List<RequirementConfig>();
            foreach (var part in ratIng[r.Id].Value.Split(','))
            {
                var t = part.Trim().Split(':');
                int n;
                if (t.Length != 2 || !int.TryParse(t[1], out n)) { Logger.LogWarning("Kampfration " + r.Id + ": Zutat ungueltig: " + part); continue; }
                if (PrefabManager.Instance.GetPrefab(t[0]) == null) { Logger.LogWarning("Kampfration " + r.Id + ": Zutat nicht gefunden, uebersprungen: " + t[0]); continue; }
                reqs.Add(new RequirementConfig(t[0], n));
            }
            if (reqs.Count == 0) throw new Exception("keine gueltigen Zutaten");
            var stations = new List<string> { Station };
            if (rationStation.Value == "RuneCauldronAndWorkbench") stations.Add("piece_workbench");
            foreach (var st in stations)
                ItemManager.Instance.AddRecipe(new CustomRecipe(new RecipeConfig {
                    Name = "Recipe_" + id + (st == Station ? "" : "_Workbench"), Item = id, CraftingStation = st,
                    MinStationLevel = st == Station ? r.Level : 1, Amount = rationYield.Value, Requirements = reqs.ToArray()
                }));
        }

        private StatusEffect CreateRationEffect(RationSpec r, string key, Sprite icon)
        {
            var se = ScriptableObject.CreateInstance<SE_VFPRation>();
            se.name = "SE_VFP_Ration_" + r.Id;
            se.m_name = "$" + key;
            se.m_tooltip = "$" + key + "_tip";
            se.m_category = RationCategory;
            se.m_ttl = rationDuration.Value;
            if (icon != null) se.m_icon = icon;
            const float instant = 3f;
            float hp = ratHp[r.Id].Value, st = ratSt[r.Id].Value, ei = ratEitr[r.Id].Value, b = ratBonus[r.Id].Value;
            if (hp > 0f) { se.m_healthOverTime = hp; se.m_healthOverTimeDuration = instant; se.m_healthOverTimeInterval = 1f; }
            if (st > 0f) { se.m_staminaOverTime = st; se.m_staminaOverTimeDuration = instant; }
            if (ei > 0f) { se.m_eitrOverTime = ei; se.m_eitrOverTimeDuration = instant; }
            switch (r.Effect)
            {
                case "stamregen": se.m_staminaRegenMultiplier = 1f + b; break;
                case "attack": se.m_attackStaminaUseModifier = -b; break;
                case "healthregen": se.m_healthRegenMultiplier = 1f + b; break;
                case "speed": se.m_speedModifier = b; break;
                case "eitrregen": se.m_eitrRegenMultiplier = 1f + b; break;
                case "frost": se.m_mods = DamageMods("Frost", b >= 0.5f ? "Resistant" : "SlightlyResistant"); break;
                case "fire": se.m_mods = DamageMods("Fire", b >= 0.5f ? "Resistant" : "SlightlyResistant"); break;
                case "damage": se.DamageBonus = b; break;
            }
            ItemManager.Instance.AddStatusEffect(new CustomStatusEffect(se, false));
            return se;
        }

        private static float Cfg(Dictionary<string, ConfigEntry<float>> d, string id, float def)
        {
            return d != null && d.ContainsKey(id) ? d[id].Value : def;
        }

        private static string Pct(float v) { return Mathf.RoundToInt(v * 100f).ToString(CultureInfo.InvariantCulture); }
        private static string Num(float v) { return Mathf.RoundToInt(v).ToString(CultureInfo.InvariantCulture); }

        private void AddRationTranslations(Dictionary<string, string> de, Dictionary<string, string> en)
        {
            de["vfp_group_ration"] = "Kampfrationen"; en["vfp_group_ration"] = "Battle rations";
            de["vfp_ration_busy"] = "Die letzte Ration wirkt noch"; en["vfp_ration_busy"] = "Your last ration is still working";
            float dur = rationDuration != null ? rationDuration.Value : 300f;
            string minDe = dur % 60f == 0f ? Num(dur / 60f) + " Minuten" : Num(dur) + " Sekunden";
            string minEn = dur % 60f == 0f ? Num(dur / 60f) + " minutes" : Num(dur) + " seconds";
            foreach (var r in Rations)
            {
                string key = "vfp_ration_" + r.Id.ToLowerInvariant();
                // ohne Config (Werkzeug tools/dump_texts) sind die Woerterbuecher null -> Standardwerte
                float hp = Cfg(ratHp, r.Id, r.Hp), st = Cfg(ratSt, r.Id, r.Stamina), ei = Cfg(ratEitr, r.Id, r.Eitr), b = Cfg(ratBonus, r.Id, r.Bonus);
                de[key] = r.De; en[key] = r.En;
                string nowDe = "Sofort: +" + Num(hp) + " Gesundheit, +" + Num(st) + " Ausdauer" + (ei > 0f ? ", +" + Num(ei) + " Eitr" : "") + ".";
                string nowEn = "Instantly: +" + Num(hp) + " health, +" + Num(st) + " stamina" + (ei > 0f ? ", +" + Num(ei) + " eitr" : "") + ".";
                string bDe, bEn;
                switch (r.Effect)
                {
                    case "stamregen": bDe = "Ausdauer lädt " + Pct(b) + " % schneller nach"; bEn = "Stamina regenerates " + Pct(b) + "% faster"; break;
                    case "attack": bDe = "Angriffe kosten " + Pct(b) + " % weniger Ausdauer"; bEn = "Attacks cost " + Pct(b) + "% less stamina"; break;
                    case "healthregen": bDe = "Gesundheit lädt " + Pct(b) + " % schneller nach"; bEn = "Health regenerates " + Pct(b) + "% faster"; break;
                    case "frost": bDe = (b >= 0.5f ? "50" : "25") + " % weniger Frostschaden"; bEn = (b >= 0.5f ? "50" : "25") + "% less frost damage"; break;
                    case "speed": bDe = Pct(b) + " % schneller laufen"; bEn = "Move " + Pct(b) + "% faster"; break;
                    case "eitrregen": bDe = "Eitr lädt " + Pct(b) + " % schneller nach"; bEn = "Eitr regenerates " + Pct(b) + "% faster"; break;
                    case "fire": bDe = (b >= 0.5f ? "50" : "25") + " % weniger Feuerschaden"; bEn = (b >= 0.5f ? "50" : "25") + "% less fire damage"; break;
                    default: bDe = "Waffenschaden +" + Pct(b) + " %"; bEn = "Weapon damage +" + Pct(b) + "%"; break;
                }
                de[key + "_tip"] = bDe + "."; en[key + "_tip"] = bEn + ".";
                de[key + "_desc"] = r.DescDe + "\n" + nowDe + "\n" + minDe + ": " + bDe + ".\nBelegt keinen Essensplatz.";
                en[key + "_desc"] = r.DescEn + "\n" + nowEn + "\n" + minEn + ": " + bEn + ".\nDoes not use a food slot.";
            }
        }

        private void ApplyRationPatches()
        {
            try
            {
                if (harmony == null) harmony = new Harmony(Guid);
                foreach (var t in typeof(RationPatches).GetNestedTypes(BindingFlags.Public | BindingFlags.NonPublic))
                {
                    try { harmony.CreateClassProcessor(t).Patch(); }
                    catch (Exception ex) { Logger.LogWarning("Kampfrationen-Patch " + t.Name + " nicht aktiv: " + ex.Message); }
                }
            }
            catch (Exception ex) { Logger.LogWarning("Kampfrationen-Patches: " + ex.Message); }
        }
    }

    /// <summary>Statuseffekt der Kampfrationen: SE_Stats plus Waffenschaden-Bonus.</summary>
    public class SE_VFPRation : SE_Stats
    {
        public float DamageBonus;

        public override void ModifyAttack(Skills.SkillType skill, ref HitData hitData)
        {
            base.ModifyAttack(skill, ref hitData);
            if (DamageBonus > 0f && hitData != null) hitData.ApplyModifier(1f + DamageBonus);
        }
    }

    public static class RationPatches
    {
        private static readonly MethodInfo RemainingTime = AccessTools.Method(typeof(StatusEffect), "GetRemaningTime") ?? AccessTools.Method(typeof(StatusEffect), "GetRemainingTime");

        /// <summary>Solange eine Ration wirkt, keine weitere essen (eigene Pruefung, mit Restzeit in der Meldung).</summary>
        [HarmonyPatch]
        public static class OneAtATime
        {
            public static IEnumerable<MethodBase> TargetMethods()
            {
                foreach (var m in typeof(Player).GetMethods(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance))
                    if (m.Name == "CanConsumeItem" && m.GetParameters().Length >= 1 && m.GetParameters()[0].ParameterType == typeof(ItemDrop.ItemData))
                        yield return m;
            }

            public static bool Prefix(Player __instance, ItemDrop.ItemData __0, ref bool __result)
            {
                try
                {
                    if (__instance == null || __0 == null || __0.m_shared == null) return true;
                    var se = __0.m_shared.m_consumeStatusEffect;
                    if (se == null || se.m_category != VikingFoodPlus.RationCategory) return true;
                    var seman = __instance.GetSEMan();
                    if (seman == null) return true;
                    foreach (var active in seman.GetStatusEffects())
                    {
                        if (active == null || active.m_category != VikingFoodPlus.RationCategory) continue;
                        string text = CauldronFire.Loc("$vfp_ration_busy");
                        if (string.IsNullOrEmpty(text) || text.StartsWith("[")) text = "Your last ration is still working";
                        if (RemainingTime != null)
                        {
                            float left = (float)RemainingTime.Invoke(active, null);
                            int s = Mathf.Max(1, Mathf.CeilToInt(left));
                            text += " (" + (s / 60) + ":" + (s % 60).ToString("00") + ")";
                        }
                        __instance.Message(MessageHud.MessageType.Center, text);
                        __result = false;
                        return false;
                    }
                }
                catch (Exception) { }
                return true;
            }
        }
    }
}
