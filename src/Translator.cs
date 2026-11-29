using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Text;

namespace VikingFoodPlus
{
    /// <summary>
    /// Weitere Sprachen (ab 1.8.1). Je Sprache eine eingebettete Datei Translations/&lt;Sprache&gt;.txt (UTF-8),
    /// eine Zeile pro Text: Schlüssel TAB englischer Ausgangstext TAB Übersetzung. Zeilenumbruch im Text = \n, Tab = \t, Backslash = \\.
    /// Zeilen mit # am Anfang sind Kommentare.
    /// Eine Übersetzung gilt nur, solange der englische Text noch genau so lautet. Hat jemand in der Config Werte geändert
    /// (z. B. Dauer oder Prozente beim Tierfutter) oder wurde der Text später geändert, wird Englisch angezeigt statt einer falschen Zahl.
    /// </summary>
    internal static class Translator
    {
        public static Dictionary<string, string> Build(string language, Dictionary<string, string> en, out int translated, out int stale)
        {
            translated = 0; stale = 0;
            var result = new Dictionary<string, string>(en);
            var file = Load(language);
            foreach (var kv in en)
            {
                string[] entry;
                if (!file.TryGetValue(kv.Key, out entry)) continue;
                if (entry[0] == kv.Value) { result[kv.Key] = entry[1]; translated++; }
                else stale++;
            }
            return result;
        }

        /// <summary>Schlüssel -> { englischer Ausgangstext, Übersetzung }</summary>
        public static Dictionary<string, string[]> Load(string language)
        {
            var map = new Dictionary<string, string[]>();
            var asm = Assembly.GetExecutingAssembly();
            using (var s = asm.GetManifestResourceStream("VikingFoodPlus.Translations." + language + ".txt"))
            {
                if (s == null) return map;
                using (var r = new StreamReader(s, Encoding.UTF8))
                {
                    string line;
                    while ((line = r.ReadLine()) != null)
                    {
                        if (line.Length == 0 || line[0] == '#') continue;
                        var p = line.Split('\t');
                        if (p.Length < 3 || p[2].Length == 0) continue;
                        map[p[0]] = new[] { Unescape(p[1]), Unescape(p[2]) };
                    }
                }
            }
            return map;
        }

        public static string Escape(string s) { return s.Replace("\\", "\\\\").Replace("\t", "\\t").Replace("\r", "").Replace("\n", "\\n"); }

        public static string Unescape(string s)
        {
            if (s.IndexOf('\\') < 0) return s;
            var sb = new StringBuilder(s.Length);
            for (int i = 0; i < s.Length; i++)
            {
                char c = s[i];
                if (c == '\\' && i + 1 < s.Length)
                {
                    char n = s[++i];
                    sb.Append(n == 'n' ? '\n' : n == 't' ? '\t' : n);
                }
                else sb.Append(c);
            }
            return sb.ToString();
        }
    }
}
