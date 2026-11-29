using System; using System.IO; using System.Linq; using System.Reflection; using System.Collections.Generic; using System.Runtime.CompilerServices; using System.Text;
// Liest alle Mod-Texte (Englisch + Deutsch) aus der gebauten DLL aus und prueft die Uebersetzungsdateien. Aufruf siehe README.txt.
class P {
  static string Esc(string s) { return s.Replace("\\", "\\\\").Replace("\t", "\\t").Replace("\r", "").Replace("\n", "\\n"); }
  static void Main(string[] a) {
    var appData = Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData);
    var bep = Environment.GetEnvironmentVariable("BEPINEX_DIR") ?? Path.Combine(appData, @"Thunderstore Mod Manager\DataFolder\Valheim\profiles\TestMods\BepInEx");
    var managed = Environment.GetEnvironmentVariable("VALHEIM_MANAGED") ?? @"C:\Program Files (x86)\Steam\steamapps\common\Valheim\valheim_Data\Managed";
    var dirs = new[] { managed, Path.Combine(bep, "core"), Path.Combine(bep, @"plugins\ValheimModding-Jotunn") };
    AppDomain.CurrentDomain.AssemblyResolve += (o, e) => { var n = new AssemblyName(e.Name).Name + ".dll"; foreach (var d in dirs) { var f = Path.Combine(d, n); if (File.Exists(f)) return Assembly.LoadFrom(f); } return null; };
    var asm = Assembly.LoadFrom(a[1]);
    var t = asm.GetType("VikingFoodPlus.VikingFoodPlus");
    var obj = RuntimeHelpers.GetUninitializedObject(t);
    var m = t.GetMethod("BuildTranslations", BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public);
    var args = new object[2]; m.Invoke(obj, args);
    var de = (Dictionary<string,string>)args[0]; var en = (Dictionary<string,string>)args[1];
    var sb = new StringBuilder();
    foreach (var k in en.Keys.OrderBy(x => x, StringComparer.Ordinal)) sb.Append(k).Append('\t').Append(Esc(en[k])).Append('\t').Append(de.ContainsKey(k) ? Esc(de[k]) : "").Append('\n');
    File.WriteAllText(Path.Combine(a[0], "texts_en_de.tsv"), sb.ToString(), new UTF8Encoding(false));
    var tr = asm.GetType("VikingFoodPlus.Translator");
    var langs = (string[])t.GetField("ExtraLanguages", BindingFlags.Static | BindingFlags.NonPublic | BindingFlags.Public).GetValue(null);
    foreach (var lang in langs) {
      var bargs = new object[] { lang, en, 0, 0 };
      tr.GetMethod("Build").Invoke(null, bargs);
      Console.WriteLine(lang + ": uebersetzt " + bargs[2] + ", veraltet " + bargs[3] + ", fehlen " + (en.Count - (int)bargs[2] - (int)bargs[3]));
    }
    Console.WriteLine("Texte: " + en.Count + " -> " + Path.Combine(a[0], "texts_en_de.tsv"));
  }
}
