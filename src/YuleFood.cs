using System;
using System.Collections.Generic;
using System.Reflection;
using HarmonyLib;
using UnityEngine;

namespace VikingFoodPlus
{
    /// <summary>Weihnachtsgerichte (ab 2.3.1), Saisongerichte neben dem Julfest-Braten. Werte und Regeneration laufen ueber Buffs,
    /// hier stehen nur die beiden Sonderfaelle:
    /// Gebrannte Bucheckern = keine Kaelte (Cold, nachts oder nass); Eiseskaelte (Freezing) bleibt.
    /// Honig-Lebkuchen = Mitspieler in der Naehe bekommen beim Essen denselben Effekt.</summary>
    public partial class VikingFoodPlus
    {
        internal const float YuleShareRange = 10f;
        internal const string YuleShareItem = "$vfp_honeygingerbread";
        internal static int YuleWarmHash, YuleJoyHash;

        private static void RememberYuleEffect(string foodId, StatusEffect effect)
        {
            if (foodId == "RoastedBeechnuts") YuleWarmHash = effect.NameHash();
            if (foodId == "HoneyGingerbread") YuleJoyHash = effect.NameHash();
        }

        private void ApplyYulePatches()
        {
            if (harmony == null) harmony = new Harmony(Guid);
            foreach (var t in typeof(YulePatches).GetNestedTypes(BindingFlags.Public | BindingFlags.NonPublic))
            {
                try { harmony.CreateClassProcessor(t).Patch(); }
                catch (Exception ex) { Logger.LogWarning("Weihnachts-Patch " + t.Name + " nicht aktiv: " + ex.Message); }
            }
        }
    }

    /// <summary>Harmony-Patches der Weihnachtsgerichte.</summary>
    public static class YulePatches
    {
        /// <summary>Gebrannte Bucheckern: Valheim legt "Cold" in UpdateEnvStatusEffects laufend neu an; das hier verhindert es
        /// und entfernt einen schon vorhandenen Kaelte-Effekt.</summary>
        [HarmonyPatch]
        public static class NoCold
        {
            public static MethodBase TargetMethod()
            {
                foreach (var m in typeof(SEMan).GetMethods(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance))
                {
                    if (m.Name != "AddStatusEffect") continue;
                    var ps = m.GetParameters();
                    if (ps.Length > 0 && ps[0].ParameterType == typeof(int)) return m;
                }
                return null;
            }

            public static bool Prefix(SEMan __instance, int __0, ref StatusEffect __result)
            {
                if (__0 != SEMan.s_statusEffectCold || VikingFoodPlus.YuleWarmHash == 0) return true;
                if (!__instance.HaveStatusEffect(VikingFoodPlus.YuleWarmHash)) return true;
                if (__instance.HaveStatusEffect(SEMan.s_statusEffectCold)) __instance.RemoveStatusEffect(SEMan.s_statusEffectCold, true);
                __result = null;
                return false;
            }
        }

        /// <summary>Honig-Lebkuchen: Wer isst, teilt den Effekt mit allen Mitspielern im Umkreis (Valheim schickt ihn per RPC an deren Besitzer).</summary>
        [HarmonyPatch(typeof(Player), "ConsumeItem")]
        public static class ShareJoy
        {
            public static void Postfix(Player __instance, ItemDrop.ItemData __1, bool __result)
            {
                if (__result && __instance == Player.m_localPlayer) Share(__instance, __1);
            }

            /// <summary>Auch fuer das Essen von der gedeckten Tafel (SetTable.cs).</summary>
            internal static void Share(Player player, ItemDrop.ItemData item)
            {
                try
                {
                    if (item == null || VikingFoodPlus.YuleJoyHash == 0 || item.m_shared.m_name != VikingFoodPlus.YuleShareItem) return;
                    var list = new List<Player>();
                    Player.GetPlayersInRange(player.transform.position, VikingFoodPlus.YuleShareRange, list);
                    foreach (var p in list)
                        if (p != null && p != player && !p.IsDead() && p.GetSEMan() != null) p.GetSEMan().AddStatusEffect(VikingFoodPlus.YuleJoyHash, true);
                }
                catch (Exception) { }
            }
        }
    }
}
