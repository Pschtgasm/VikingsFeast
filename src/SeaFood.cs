using System;
using System.Collections.Generic;
using System.Reflection;
using BepInEx.Configuration;
using HarmonyLib;
using Jotunn.Entities;
using Jotunn.Managers;
using UnityEngine;

namespace VikingFoodPlus
{
    /// <summary>Meeresküche / Seefahrer-Proviant (ab 2.2.3, Konzept KONZEPT_MEERESKUECHE.md): vier Gerichte ohne Fisch,
    /// deren Zusatz-Effekt so lange haelt wie das Gericht selbst.
    /// Pökelfleisch = schneller rudern beim Steuern, Seeschlangen-Spieße = mehr Schaden gegen Seeschlangen,
    /// Schiffszwieback = Schiff nimmt beim Steuern weniger Schaden, Knochenschlund-Braten = schneller und sparsamer schwimmen.</summary>
    public partial class VikingFoodPlus
    {
        private static readonly Dictionary<string, string> SeaEffects = new Dictionary<string, string> {
            {"SaltMeat", "rowing"}, {"SerpentSkewers", "serpent"}, {"ShipsBiscuit", "ship"}, {"BonemawRoast", "swim"}
        };
        internal static int SeaRowHash, SeaSerpentHash, SeaShipHash, SeaSwimHash;
        /// <summary>Item-Name des Gerichts ($vfp_saltmeat ...) -> Hash seines Effekts.</summary>
        internal static readonly Dictionary<string, int> SeaHashes = new Dictionary<string, int>();
        internal static float SeaRowBonus = 0.15f, SeaSerpentBonus = 0.15f, SeaShipProtection = 0.25f;
        private ConfigEntry<float> seaRowing, seaSerpent, seaShip, seaSwimSpeed, seaSwimStamina;

        private void BindSeaConfig()
        {
            seaRowing = Config.Bind(SecFood, "SeaRowingBonus", 15f, new ConfigDescription(
                "Pökelfleisch: so viel Prozent schneller rudert das Schiff, solange du es steuerst. Neustart noetig.", new AcceptableValueRange<float>(0f, 100f)));
            seaSerpent = Config.Bind(SecFood, "SeaSerpentDamageBonus", 15f, new ConfigDescription(
                "Seeschlangen-Spieße: so viel Prozent mehr Schaden gegen Seeschlangen und Knochenschlund-Seeschlangen. Neustart noetig.", new AcceptableValueRange<float>(0f, 100f)));
            seaShip = Config.Bind(SecFood, "SeaShipProtection", 25f, new ConfigDescription(
                "Schiffszwieback: so viel Prozent weniger Schaden nimmt das Schiff, solange du es steuerst. Neustart noetig.", new AcceptableValueRange<float>(0f, 90f)));
            seaSwimSpeed = Config.Bind(SecFood, "SeaSwimSpeed", 15f, new ConfigDescription(
                "Knochenschlund-Braten: so viel Prozent schneller schwimmen. Neustart noetig.", new AcceptableValueRange<float>(0f, 100f)));
            seaSwimStamina = Config.Bind(SecFood, "SeaSwimStamina", 20f, new ConfigDescription(
                "Knochenschlund-Braten: so viel Prozent weniger Ausdauer beim Schwimmen. Neustart noetig.", new AcceptableValueRange<float>(0f, 90f)));
            SeaRowBonus = seaRowing.Value / 100f; SeaSerpentBonus = seaSerpent.Value / 100f; SeaShipProtection = seaShip.Value / 100f;
        }

        /// <summary>Statuseffekt eines Meeresgerichts; er laeuft so lange wie das Gericht (Dauer aus der Config).</summary>
        private StatusEffect CreateSeaEffect(string foodId, string key, Sprite icon, float ttl)
        {
            var se = ScriptableObject.CreateInstance<SE_Stats>();
            se.name = "SE_VFP_" + foodId;
            se.m_name = "$vfp_buff_" + key;
            se.m_tooltip = "$vfp_buff_" + key + "_tip";
            se.m_ttl = ttl;
            if (icon != null) se.m_icon = icon;
            if (key == "swim")
            {
                se.m_swimSpeedModifier = seaSwimSpeed.Value / 100f;
                se.m_swimStaminaUseModifier = -seaSwimStamina.Value / 100f;
            }
            ItemManager.Instance.AddStatusEffect(new CustomStatusEffect(se, false));
            if (key == "rowing") SeaRowHash = se.NameHash();
            if (key == "serpent") SeaSerpentHash = se.NameHash();
            if (key == "ship") SeaShipHash = se.NameHash();
            if (key == "swim") SeaSwimHash = se.NameHash();
            SeaHashes["$vfp_" + foodId.ToLowerInvariant()] = se.NameHash();
            return se;
        }

        private void ApplySeaPatches()
        {
            try
            {
                if (harmony == null) harmony = new Harmony(Guid);
                foreach (var t in typeof(SeaPatches).GetNestedTypes(BindingFlags.Public | BindingFlags.NonPublic))
                {
                    try { harmony.CreateClassProcessor(t).Patch(); }
                    catch (Exception ex) { Logger.LogWarning("Meeresküche-Patch " + t.Name + " nicht aktiv: " + ex.Message); }
                }
            }
            catch (Exception ex) { Logger.LogWarning("Meeresküche-Patches: " + ex.Message); }
        }

        /// <summary>true, wenn der lokale Spieler dieses Schiff steuert und den Effekt hat.</summary>
        internal static bool LocalSteersWith(Ship ship, int hash)
        {
            var p = Player.m_localPlayer;
            return hash != 0 && ship != null && p != null && p.GetControlledShip() == ship && p.GetSEMan() != null && p.GetSEMan().HaveStatusEffect(hash);
        }
    }

    /// <summary>Harmony-Patches der Meeresküche.</summary>
    public static class SeaPatches
    {
        private static readonly FieldInfo BackwardForce = typeof(Ship).GetField("m_backwardForce", BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);

        /// <summary>Pökelfleisch: Paddelkraft (Valheim nutzt m_backwardForce fuer langsam vor und zurueck) fuer diesen Physik-Schritt erhoehen.</summary>
        [HarmonyPatch(typeof(Ship), "CustomFixedUpdate")]
        public static class SaltMeatRowing
        {
            public static void Prefix(Ship __instance, out float __state)
            {
                __state = -1f;
                try
                {
                    if (BackwardForce == null || !VikingFoodPlus.LocalSteersWith(__instance, VikingFoodPlus.SeaRowHash)) return;
                    __state = (float)BackwardForce.GetValue(__instance);
                    BackwardForce.SetValue(__instance, __state * (1f + VikingFoodPlus.SeaRowBonus));
                }
                catch (Exception) { __state = -1f; }
            }

            public static void Postfix(Ship __instance, float __state)
            {
                if (__state >= 0f && BackwardForce != null) BackwardForce.SetValue(__instance, __state);
            }
        }

        /// <summary>Schiffszwieback: alle Schaeden am Schiff (Felsen, Wellen, Kentern, Aschland, Monster) laufen ueber WearNTear.RPC_Damage beim Besitzer.</summary>
        [HarmonyPatch(typeof(WearNTear), "RPC_Damage")]
        public static class BiscuitShipProtection
        {
            public static void Prefix(WearNTear __instance, HitData __1)
            {
                try
                {
                    if (__1 == null || VikingFoodPlus.SeaShipHash == 0) return;
                    var ship = __instance.GetComponent<Ship>();
                    if (ship != null && VikingFoodPlus.LocalSteersWith(ship, VikingFoodPlus.SeaShipHash)) __1.m_damage.Modify(1f - VikingFoodPlus.SeaShipProtection);
                }
                catch (Exception) { }
            }
        }

        /// <summary>Der Effekt eines Meeresgerichts endet, sobald das Gericht nicht mehr im Essensplatz ist
        /// (Brechbeere, die einzelne Gerichte herauswirft, ClearFood, Tod). Geprueft zweimal pro Sekunde am lokalen Spieler.</summary>
        [HarmonyPatch(typeof(Player), "UpdateFood")]
        public static class SeaEffectFollowsFood
        {
            private static float timer;

            public static void Postfix(Player __instance)
            {
                try
                {
                    if (__instance != Player.m_localPlayer) return;
                    timer += Time.deltaTime;
                    if (timer < 0.5f) return;
                    timer = 0f;
                    var seman = __instance.GetSEMan();
                    if (seman == null) return;
                    foreach (var kv in VikingFoodPlus.SeaHashes)
                    {
                        if (kv.Value == 0 || !seman.HaveStatusEffect(kv.Value)) continue;
                        bool eaten = false;
                        foreach (var food in __instance.GetFoods())
                            if (food != null && food.m_item != null && food.m_item.m_shared.m_name == kv.Key) { eaten = true; break; }
                        if (!eaten) seman.RemoveStatusEffect(kv.Value, true);
                    }
                }
                catch (Exception) { }
            }
        }

        /// <summary>Seeschlangen-Spieße: mehr Schaden gegen Seeschlangen und Knochenschlund-Seeschlangen.</summary>
        [HarmonyPatch(typeof(Character), "Damage")]
        public static class SerpentHunter
        {
            public static void Prefix(Character __instance, HitData __0)
            {
                try
                {
                    if (__0 == null || VikingFoodPlus.SeaSerpentHash == 0) return;
                    if (!(__0.GetAttacker() is Player ap) || ap.GetSEMan() == null || !ap.GetSEMan().HaveStatusEffect(VikingFoodPlus.SeaSerpentHash)) return;
                    string n = VikingFoodPlus.PrefabName(__instance.gameObject).ToLowerInvariant();
                    if (n == "serpent" || n == "bonemawserpent") __0.m_damage.Modify(1f + VikingFoodPlus.SeaSerpentBonus);
                }
                catch (Exception) { }
            }
        }
    }
}
