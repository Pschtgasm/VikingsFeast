using System;
using System.Collections.Generic;
using System.Reflection;
using BepInEx.Configuration;
using HarmonyLib;
using Jotunn.Managers;
using UnityEngine;

namespace VikingFoodPlus
{
    /// <summary>Gedeckte Tafel (ab 2.4.1, KONZEPT_GEDECKTE_TAFEL.md): Gerichte einzeln mit dem Servierbrett aufstellen.
    /// Aufstellen, davon essen und abraeumen macht Valheim selbst (ItemDrop.MakePiece / Eat, WearNTear). Hier stehen:
    /// Eintrag im Servierbrett, Komfort fuer verschiedene Gerichte und der Tischgenossen-Bonus.</summary>
    public partial class VikingFoodPlus
    {
        internal const string SecTable = "9 - Set Table";
        private const string TableCategory = "Viking Feast";
        private ConfigEntry<bool> tableEnabled;
        internal static ConfigEntry<bool> TableComfort;
        internal static ConfigEntry<int> TableDishes1, TableDishes2;
        internal static ConfigEntry<float> TableRadius, TableBonus;
        /// <summary>Item-Namen ($vfp_...) aller aufstellbaren Gerichte.</summary>
        internal static readonly HashSet<string> TableItems = new HashSet<string>();
        private readonly List<GameObject> tablePrefabs = new List<GameObject>();
        private string trayTable;

        private void BindTableConfig()
        {
            tableEnabled = Config.Bind(SecTable, "Enabled", true,
                "Gedeckte Tafel: Gerichte einzeln mit dem Servierbrett aufstellen und davon essen. Vor dem Ausschalten alles abraeumen. Neustart noetig.");
            TableComfort = Config.Bind(SecTable, "ComfortEnabled", true,
                "Verschiedene aufgestellte Gerichte in der Naehe erhoehen den Komfort (nur unter einem Dach, wie Moebel). Sofort wirksam.");
            TableDishes1 = Config.Bind(SecTable, "DishesForComfort1", 3,
                new ConfigDescription("So viele verschiedene Gerichte fuer +1 Komfort. Diese Anzahl gilt auch fuer TableDurationBonus. Sofort wirksam.", new AcceptableValueRange<int>(1, 46)));
            TableDishes2 = Config.Bind(SecTable, "DishesForComfort2", 6,
                new ConfigDescription("So viele verschiedene Gerichte fuer +2 Komfort (Hoechstwert). Sofort wirksam.", new AcceptableValueRange<int>(1, 46)));
            TableRadius = Config.Bind(SecTable, "ComfortRadius", 10f,
                new ConfigDescription("Umkreis in Metern, in dem aufgestellte Gerichte zaehlen. Sofort wirksam.", new AcceptableValueRange<float>(2f, 30f)));
            TableBonus = Config.Bind(SecTable, "TableDurationBonus", 0.1f,
                new ConfigDescription("Wer von einer Tafel mit genug verschiedenen Gerichten isst, hat so viel laenger etwas davon (0.1 = 10 %, 0 = aus). Sofort wirksam.", new AcceptableValueRange<float>(0f, 1f)));
        }

        private void ApplyTablePatches()
        {
            if (harmony == null) harmony = new Harmony(Guid);
            foreach (var t in typeof(TablePatches).GetNestedTypes(BindingFlags.Public | BindingFlags.NonPublic))
            {
                try { harmony.CreateClassProcessor(t).Patch(); }
                catch (Exception ex) { Logger.LogWarning("Tafel-Patch " + t.Name + " nicht aktiv: " + ex.Message); }
            }
        }

        /// <summary>Macht alle registrierten Gerichte aufstellbar. Laeuft nach der Registrierung der Gerichte.</summary>
        private void PrepareTableDishes()
        {
            var feaster = PrefabManager.Instance.GetPrefab("Feaster");
            var tray = feaster != null ? feaster.GetComponent<ItemDrop>() : null;
            var table = tray != null ? tray.m_itemData.m_shared.m_buildPieces : null;
            if (table == null) throw new Exception("Servierbrett (Feaster) oder sein Bau-Menue nicht gefunden");
            trayTable = table.gameObject.name;

            // Vorbild fuer Gerichte, deren Vorlage selbst nicht aufstellbar ist: ein Valheim-Gericht aus dem Servierbrett
            GameObject sample = null;
            foreach (var p in table.m_pieces)
                if (p != null && p.GetComponent<ItemDrop>() != null && p.GetComponent<Piece>() != null && p.GetComponent<WearNTear>() != null) { sample = p; break; }

            var ids = new List<string>();
            foreach (var food in Foods) ids.Add("VFP_" + food.Id);
            foreach (var sp in Secrets) ids.Add("VFP_Secret_" + sp.Id);
            int copied = 0;
            foreach (var id in ids)
            {
                var go = PrefabManager.Instance.GetPrefab(id);
                if (go == null) continue;   // in der Config abgeschaltet
                try
                {
                    if (PrepareTableDish(go, sample)) copied++;
                    tablePrefabs.Add(go);
                    TableItems.Add(go.GetComponent<ItemDrop>().m_itemData.m_shared.m_name);
                }
                catch (Exception ex) { Logger.LogWarning("Tafel: " + id + " nicht aufstellbar: " + ex.Message); }
            }
            PieceManager.OnPiecesRegistered += AddDishesToTray;
            Logger.LogInfo("Gedeckte Tafel: " + tablePrefabs.Count + " Gerichte aufstellbar" + (copied > 0 ? " (" + copied + " nach Vorbild " + sample.name + ")" : "") + ".");
        }

        /// <summary>true = Bau-Teile mussten vom Vorbild uebernommen werden.</summary>
        private static bool PrepareTableDish(GameObject go, GameObject sample)
        {
            var item = go.GetComponent<ItemDrop>();
            var shared = item.m_itemData.m_shared;
            bool copied = false;
            var piece = go.GetComponent<Piece>();
            var wear = go.GetComponent<WearNTear>();
            if ((piece == null || wear == null) && sample == null) throw new Exception("kein aufstellbares Valheim-Gericht als Vorbild gefunden");
            if (piece == null) { piece = go.AddComponent<Piece>(); CopyPlainFields(sample.GetComponent<Piece>(), piece); copied = true; }
            if (wear == null) { wear = go.AddComponent<WearNTear>(); CopyPlainFields(sample.GetComponent<WearNTear>(), wear); copied = true; }
            piece.m_name = shared.m_name;
            piece.m_description = shared.m_description;
            if (shared.m_icons != null && shared.m_icons.Length > 0) piece.m_icon = shared.m_icons[0];
            piece.m_enabled = true;
            piece.m_craftingStation = null;
            piece.m_resources = new[] { new Piece.Requirement { m_resItem = item, m_amount = 1, m_amountPerLevel = 0, m_recover = true } };
            // Komfort zaehlt TablePatches.Comfort; ueber m_comfort wuerde jedes Gericht einzeln zaehlen, auch lose am Boden
            piece.m_comfort = 0;
            // Manche Vorlagen tauschen beim Aufstellen das Modell; unser Modell soll in beiden Faellen sichtbar bleiben
            if (item.m_pieceEnableObj != null) item.m_pieceEnableObj.SetActive(false);
            if (item.m_pieceDisabledObj != null) item.m_pieceDisabledObj.SetActive(true);
            item.m_pieceEnableObj = null;
            item.m_pieceDisabledObj = null;
            return copied;
        }

        /// <summary>Kopiert Werte und Verweise auf Assets, aber keine Verweise auf Teile des Vorbilds selbst.</summary>
        private static void CopyPlainFields(Component from, Component to)
        {
            foreach (var f in from.GetType().GetFields(BindingFlags.Public | BindingFlags.Instance))
            {
                if (f.IsInitOnly || f.IsLiteral) continue;
                var v = f.GetValue(from);
                var c = v as Component; var g = v as GameObject;
                if (c != null) g = c.gameObject;
                if (g != null && g.transform.root == from.transform.root) continue;
                f.SetValue(to, v);
            }
        }

        /// <summary>Bei jedem Weltstart: Gerichte in das Bau-Menue des Servierbretts eintragen (Joetunn ueberspringt vorhandene).</summary>
        private void AddDishesToTray()
        {
            int ok = 0;
            foreach (var go in tablePrefabs)
            {
                try { PieceManager.Instance.RegisterPieceInPieceTable(go, trayTable, TableCategory); ok++; }
                catch (Exception ex) { Logger.LogWarning("Tafel: " + (go != null ? go.name : "?") + " nicht im Servierbrett: " + ex.Message); }
            }
            Logger.LogInfo("Gedeckte Tafel: " + ok + " Gerichte im Servierbrett.");
        }

        private static void AddTableTranslations(Dictionary<string, string> de, Dictionary<string, string> en)
        {
            de["vfp_table_mate"] = "Tischgenosse: Das Gericht hält länger."; en["vfp_table_mate"] = "Table companion: the dish lasts longer.";
        }
    }

    /// <summary>Zaehlt aufgestellte Gerichte.</summary>
    internal static class SetTable
    {
        private static readonly FieldInfo InstancesField = AccessTools.Field(typeof(ItemDrop), "s_instances");
        private static readonly HashSet<string> seen = new HashSet<string>();

        /// <summary>Zahl der verschiedenen aufgestellten Gerichte im Umkreis (lose Items und die Bau-Vorschau zaehlen nicht).</summary>
        public static int DistinctDishes(Vector3 pos)
        {
            var all = InstancesField != null ? InstancesField.GetValue(null) as List<ItemDrop> : null;
            if (all == null) return 0;
            float r = VikingFoodPlus.TableRadius.Value, r2 = r * r;
            seen.Clear();
            foreach (var it in all)
            {
                if (it == null || (it.transform.position - pos).sqrMagnitude > r2) continue;
                if (IsSetDish(it)) seen.Add(it.m_itemData.m_shared.m_name);
            }
            return seen.Count;
        }

        public static bool IsSetDish(ItemDrop it)
        {
            if (!VikingFoodPlus.TableItems.Contains(it.m_itemData.m_shared.m_name) || !it.IsPiece()) return false;
            var nview = it.GetComponent<ZNetView>();
            return nview != null && nview.IsValid();
        }
    }

    /// <summary>Harmony-Patches der Gedeckten Tafel.</summary>
    public static class TablePatches
    {
        [HarmonyPatch(typeof(SE_Rested), "CalculateComfortLevel", new[] { typeof(bool), typeof(Vector3) })]
        public static class Comfort
        {
            public static void Postfix(bool __0, Vector3 __1, ref int __result)
            {
                if (!__0 || !VikingFoodPlus.TableComfort.Value) return;   // Moebel zaehlen auch nur unter einem Dach
                int n = SetTable.DistinctDishes(__1);
                if (n >= VikingFoodPlus.TableDishes2.Value) __result += 2;
                else if (n >= VikingFoodPlus.TableDishes1.Value) __result += 1;
            }
        }

        /// <summary>Vom Tisch essen: laengere Wirkung an einer abwechslungsreichen Tafel und Teilen der Julfreude
        /// (Valheim geht hier nicht ueber Player.ConsumeItem).</summary>
        [HarmonyPatch(typeof(ItemDrop), "Eat")]
        public static class EatAtTable
        {
            // Vor dem Essen zaehlen: danach ist das Gericht schon weg
            public static void Prefix(ItemDrop __instance, out int __state)
            {
                __state = 0;
                try { if (SetTable.IsSetDish(__instance)) __state = SetTable.DistinctDishes(__instance.transform.position); }
                catch (Exception) { }
            }

            public static void Postfix(ItemDrop __instance, bool __result, int __state)
            {
                try
                {
                    var player = Player.m_localPlayer;
                    if (!__result || __state == 0 || player == null) return;
                    var shared = __instance.m_itemData.m_shared;
                    YulePatches.ShareJoy.Share(player, __instance.m_itemData);
                    float bonus = VikingFoodPlus.TableBonus.Value;
                    if (bonus <= 0f || __state < VikingFoodPlus.TableDishes1.Value) return;
                    foreach (var food in player.GetFoods())
                    {
                        if (food.m_item.m_shared.m_name != shared.m_name) continue;
                        food.m_time = shared.m_foodBurnTime * (1f + bonus);
                        // Effekte, die so lange wie das Gericht halten (Meereskueche), laufen mit
                        var se = shared.m_consumeStatusEffect;
                        if (se != null && Mathf.Abs(se.m_ttl - shared.m_foodBurnTime) < 1f)
                        {
                            var active = player.GetSEMan().GetStatusEffect(se.NameHash());
                            if (active != null) active.m_ttl = se.m_ttl * (1f + bonus);
                        }
                        player.Message(MessageHud.MessageType.TopLeft, "$vfp_table_mate", 0, null, false);
                        break;
                    }
                }
                catch (Exception ex) { Debug.LogWarning("[Viking Feast] Tafel: " + ex.Message); }
            }
        }
    }
}
