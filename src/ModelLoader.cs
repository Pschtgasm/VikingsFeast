using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.IO.Compression;
using System.Text;
using System.Reflection;
using UnityEngine;

namespace VikingFoodPlus
{
    /// <summary>Laedt die in die DLL eingebetteten Modelle (Ordner Models: .vfm aus tools/meshlib.py pack_obj, Farben .mtl) und baut daraus Kind-Objekte.</summary>
    public static class ModelLoader
    {
        private struct MatDef { public Color Kd; public Color Ke; public string Tex; }

        /// <summary>Mittlere Helligkeit der Texturen (MEAN in tools/make_textures.py): die Materialfarbe wird damit ausgeglichen.</summary>
        /// <summary>Stationen behalten ihre Farben, alles andere wird bei hellen Farben gedaempft (Soften).</summary>
        private static readonly HashSet<string> Stations = new HashSet<string> { "VFP_RuneCauldron", "VFP_FermentBarrel", "VFP_RuneDryingRack", "VFP_IceDistillery", "VFP_FireLogs", "VFP_Keg" };
        private const float SoftFrom = 0.42f, SoftSlope = 0.35f;

        /// <summary>Helle Farben (Brei, Brot, Sahne) ueberstrahlen in der Mittagssonne: Helligkeit ueber SoftFrom nur zu SoftSlope mitnehmen, Farbton bleibt.</summary>
        private static Color Soften(Color c)
        {
            float l = 0.30f * c.r + 0.59f * c.g + 0.11f * c.b;
            if (l <= SoftFrom) return c;
            float k = (SoftFrom + (l - SoftFrom) * SoftSlope) / l;
            return new Color(c.r * k, c.g * k, c.b * k, c.a);
        }

        private const float TextureMean = 0.70f;
        private const float ReliefStrength = 1.6f;
        private sealed class Surface { public Texture2D Color; public Texture2D Relief; }
        private static readonly Dictionary<string, Surface> Surfaces = new Dictionary<string, Surface>();

        private static string ReadResource(string name)
        {
            var asm = typeof(ModelLoader).Assembly;
            using (var s = asm.GetManifestResourceStream("VikingFoodPlus.Models." + name))
            {
                if (s == null) throw new Exception("Modell-Ressource fehlt: " + name);
                using (var r = new StreamReader(s)) return r.ReadToEnd();
            }
        }

        /// <summary>Gibt es das eingebettete Modell (VFM und MTL)?</summary>
        public static bool Has(string model)
        {
            var asm = typeof(ModelLoader).Assembly;
            return asm.GetManifestResourceInfo("VikingFoodPlus.Models." + model + ".vfm") != null
                && asm.GetManifestResourceInfo("VikingFoodPlus.Models." + model + ".mtl") != null;
        }

        private static float F(string s) { return float.Parse(s, CultureInfo.InvariantCulture); }

        private static Dictionary<string, MatDef> ParseMtl(string text)
        {
            var d = new Dictionary<string, MatDef>(); string cur = null; MatDef m = new MatDef();
            foreach (var raw in text.Split('\n'))
            {
                var t = raw.Trim().Split(' ');
                if (t[0] == "newmtl") { if (cur != null) d[cur] = m; cur = t[1]; m = new MatDef(); }
                else if (t[0] == "Kd") m.Kd = new Color(F(t[1]), F(t[2]), F(t[3]));
                else if (t[0] == "map_Kd") m.Tex = t[1];
                else if (t[0] == "Ke") m.Ke = new Color(F(t[1]), F(t[2]), F(t[3]));
            }
            if (cur != null) d[cur] = m;
            return d;
        }

        /// <summary>Erzeugt unter parent ein Wurzelobjekt "VFP_CustomGeometry" mit einem Kind je OBJ-Objekt.</summary>
        public static GameObject Build(GameObject parent, string model, Material baseMat)
        {
            var mats = ParseMtl(ReadResource(model + ".mtl"));
            var root = new GameObject("VFP_CustomGeometry");
            root.transform.SetParent(parent.transform, false);

            using (var res = typeof(ModelLoader).Assembly.GetManifestResourceStream("VikingFoodPlus.Models." + model + ".vfm"))
            {
                if (res == null) throw new Exception("Modell-Ressource fehlt: " + model);
                using (var zip = new GZipStream(res, CompressionMode.Decompress))
                using (var buf = new MemoryStream())
                {
                    zip.CopyTo(buf); buf.Position = 0;
                    using (var r = new BinaryReader(buf, Encoding.UTF8))
                    {
                        if (r.ReadInt32() != 0x314D4656) throw new Exception("Modellformat unbekannt: " + model);   // "VFM1"
                        float scale = r.ReadSingle(); bool textured = r.ReadByte() != 0; int parts = r.ReadInt32();
                        for (int p = 0; p < parts; p++)
                            BuildPart(root.transform, model, r, scale, textured, mats, baseMat);
                    }
                }
            }
            return root;
        }

        /// <summary>Ein Teil = ein Material. OBJ ist rechtshaendig, Unity linkshaendig: X spiegeln und Dreieckswicklung umdrehen.</summary>
        private static void BuildPart(Transform root, string model, BinaryReader r, float scale, bool textured, Dictionary<string, MatDef> mats, Material baseMat)
        {
            string name = r.ReadString(), mat = r.ReadString();
            int nv = r.ReadInt32(), nt = r.ReadInt32();
            var verts = new Vector3[nv]; var uvs = new Vector2[nv]; var tris = new int[nt * 3];
            for (int i = 0; i < nv; i++) { float x = r.ReadInt16() * scale, y = r.ReadInt16() * scale, z = r.ReadInt16() * scale; verts[i] = new Vector3(-x, y, z); }
            Vector3[] normals = null;
            if (textured)
            {
                for (int i = 0; i < nv; i++) { float u = r.ReadUInt16() / 1024f, v = r.ReadUInt16() / 1024f; uvs[i] = new Vector2(u, v); }
                normals = new Vector3[nv];
                for (int i = 0; i < nv; i++) { float x = r.ReadSByte(), y = r.ReadSByte(), z = r.ReadSByte(); normals[i] = new Vector3(-x, y, z).normalized; }
            }
            for (int i = 0; i < nt; i++) { int a = r.ReadUInt16(), b = r.ReadUInt16(), c = r.ReadUInt16(); tris[i * 3] = a; tris[i * 3 + 1] = c; tris[i * 3 + 2] = b; }

            var mesh = new Mesh { name = model + "_" + name };
            mesh.vertices = verts;
            mesh.uv = uvs;
            mesh.triangles = tris;
            if (textured) { mesh.normals = normals; mesh.RecalculateTangents(); }   // Tangenten fuer das Relief
            else mesh.RecalculateNormals();
            mesh.RecalculateBounds();
            var go = new GameObject(name);
            go.transform.SetParent(root, false);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var mr = go.AddComponent<MeshRenderer>();
            mr.sharedMaterial = MakeMaterial(baseMat, mats.ContainsKey(mat) ? mats[mat] : new MatDef { Kd = Color.gray }, textured, !Stations.Contains(model));
            mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.On;
            mr.receiveShadows = true;
        }

        /// <summary>Eingebettete Oberflaeche (Ordner Textures): RGB = Farbmuster, Alpha = Hoehe fuer das Relief. Einmal laden, alle Modelle teilen sie.</summary>
        private static Surface GetSurface(string name)
        {
            Surface s;
            if (Surfaces.TryGetValue(name, out s)) return s;
            s = null;
            try
            {
                using (var stream = typeof(ModelLoader).Assembly.GetManifestResourceStream("VikingFoodPlus.Textures.vfp_" + name + ".png"))
                {
                    if (stream == null) throw new Exception("Ressource fehlt");
                    var bytes = new byte[stream.Length]; int read = 0, n;
                    while (read < bytes.Length && (n = stream.Read(bytes, read, bytes.Length - read)) > 0) read += n;
                    var src = new Texture2D(2, 2, TextureFormat.RGBA32, false);
                    if (!ImageConversion.LoadImage(src, bytes)) throw new Exception("PNG nicht lesbar");
                    int w = src.width, h = src.height;
                    var px = src.GetPixels();
                    UnityEngine.Object.Destroy(src);
                    var col = new Color[px.Length]; var rel = new Color[px.Length];
                    for (int y = 0; y < h; y++)
                        for (int x = 0; x < w; x++)
                        {
                            int i = y * w + x;
                            // Deckkraft 1: Valheims Shader schneidet durchsichtige Stellen aus
                            col[i] = new Color(px[i].r, px[i].g, px[i].b, 1f);
                            float dx = px[y * w + (x + 1) % w].a - px[y * w + (x + w - 1) % w].a;
                            float dy = px[(y + 1) % h * w + x].a - px[(y + h - 1) % h * w + x].a;
                            var nrm = new Vector3(-dx * ReliefStrength, -dy * ReliefStrength, 1f).normalized;
                            // Unity liest X aus Rot * Alpha und Y aus Gruen (gilt fuer beide Normalmap-Formate)
                            rel[i] = new Color(nrm.x * 0.5f + 0.5f, nrm.y * 0.5f + 0.5f, nrm.z * 0.5f + 0.5f, 1f);
                        }
                    // Punktfilter wie bei Valheims eigenen Texturen
                    var color = new Texture2D(w, h, TextureFormat.RGBA32, true) { name = "vfp_" + name, wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Point, anisoLevel = 1 };
                    color.SetPixels(col); color.Apply(true, true);
                    var relief = new Texture2D(w, h, TextureFormat.RGBA32, true, true) { name = "vfp_" + name + "_n", wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Bilinear };
                    relief.SetPixels(rel); relief.Apply(true, true);
                    s = new Surface { Color = color, Relief = relief };
                }
            }
            catch (Exception ex) { Debug.LogWarning("[Viking Feast] Textur " + name + ": " + ex.Message); }
            Surfaces[name] = s;
            return s;
        }

        private static Material MakeMaterial(Material baseMat, MatDef def, bool textured, bool soften)
        {
            var m = new Material(baseMat);
            // Vanilla-Texturen entfernen, damit die Farbe sauber durchkommt
            if (m.HasProperty("_MainTex")) m.SetTexture("_MainTex", Texture2D.whiteTexture);
            foreach (var p in new[] { "_BumpMap", "_MetallicGlossMap", "_EmissionMap", "_ChitinTex", "_TerrainColorTex" })
                if (m.HasProperty(p)) m.SetTexture(p, null);
            var color = def.Kd;
            if (soften && textured && def.Tex != null) color = def.Kd = Soften(def.Kd);
            var surface = textured && def.Tex != null && m.HasProperty("_MainTex") ? GetSurface(def.Tex) : null;
            if (surface != null)
            {
                m.SetTexture("_MainTex", surface.Color);
                m.SetTextureScale("_MainTex", Vector2.one); m.SetTextureOffset("_MainTex", Vector2.zero);
                color = new Color(def.Kd.r / TextureMean, def.Kd.g / TextureMean, def.Kd.b / TextureMean);
                if (m.HasProperty("_BumpMap") && surface.Relief != null)
                {
                    m.SetTexture("_BumpMap", surface.Relief);
                    m.SetTextureScale("_BumpMap", Vector2.one); m.SetTextureOffset("_BumpMap", Vector2.zero);
                    if (m.HasProperty("_BumpScale")) m.SetFloat("_BumpScale", 1f);
                    m.EnableKeyword("_NORMALMAP");
                }
            }
            if (m.HasProperty("_Color")) m.SetColor("_Color", color);
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", color);
            if (m.HasProperty("_Metallic")) m.SetFloat("_Metallic", 0f);
            if (m.HasProperty("_Glossiness")) m.SetFloat("_Glossiness", surface != null && def.Tex == "broth" ? 0.30f : 0.12f);   // Suppe, Honig und Sosse glaenzen feucht
            bool glow = def.Ke.r + def.Ke.g + def.Ke.b > 0.35f;
            if (m.HasProperty("_EmissionColor"))
            {
                m.SetColor("_EmissionColor", glow ? def.Ke * 1.6f : Color.black);
                if (glow) m.EnableKeyword("_EMISSION");
            }
            return m;
        }
    }

    /// <summary>Basis: schaltet Kind-Objekte "S1_".."S4_" je nach Stufe um. "B_"/"D_"-Teile bleiben immer sichtbar.</summary>
    public abstract class StageSwitcher : MonoBehaviour
    {
        private readonly List<KeyValuePair<int, GameObject>> stageParts = new List<KeyValuePair<int, GameObject>>();
        private int shown = -1;
        private float timer;

        protected abstract int DefaultStage { get; }
        protected abstract int CurrentStage();

        protected virtual void Awake()
        {
            var root = transform.Find("VFP_CustomGeometry");
            if (root == null) return;
            foreach (Transform c in root)
            {
                // Namen wie "S3_Caps" -> Stufe 3
                if (c.name.Length > 3 && c.name[0] == 'S' && char.IsDigit(c.name[1]) && c.name[2] == '_')
                    stageParts.Add(new KeyValuePair<int, GameObject>(c.name[1] - '0', c.gameObject));
            }
            Apply(DefaultStage);
        }

        private void Update()
        {
            timer -= Time.deltaTime;
            if (timer > 0f) return;
            timer = 0.5f;
            int stage;
            try { stage = CurrentStage(); } catch (Exception) { stage = DefaultStage; }
            Apply(stage);
        }

        private void Apply(int stage)
        {
            if (stage == shown) return;
            shown = stage;
            foreach (var kv in stageParts) kv.Value.SetActive(kv.Key == stage);
        }
    }

    /// <summary>Runenkessel: Stufe 1 Standard, 2 Sumpf, 3 Nebelland, 4 Hoher Norden (= Stationslevel).</summary>
    public class CauldronStageVisuals : StageSwitcher
    {
        public static readonly List<CauldronStageVisuals> All = new List<CauldronStageVisuals>();
        public int Level = 1;
        public bool Valid;   // false bei Platzierungs-Vorschau (kein ZNetView)
        private CraftingStation station;
        private MethodInfo getLevel;

        protected override int DefaultStage { get { return 1; } }

        protected override void Awake()
        {
            station = GetComponent<CraftingStation>();
            try { if (station != null) getLevel = typeof(CraftingStation).GetMethod("GetLevel"); } catch (Exception) { getLevel = null; }
            base.Awake();
        }

        private void OnEnable() { if (!All.Contains(this)) All.Add(this); }
        private void OnDisable() { All.Remove(this); }

        protected override int CurrentStage()
        {
            Valid = false;
            if (getLevel == null || station == null) return 1;
            var args = getLevel.GetParameters().Length == 0 ? new object[0] : new object[] { true };
            int level = Mathf.Clamp((int)getLevel.Invoke(station, args), 1, 4);
            Level = level; Valid = true;
            return level;
        }
    }

    /// <summary>Erweiterung: uebernimmt die Optik der Stufe des naechsten Runenkessels (2..4).
    /// Ohne Kessel in der Naehe (z.B. Platzierungs-Vorschau) gilt die eigene Stufe OwnTier.</summary>
    public class ExtensionStageVisuals : StageSwitcher
    {
        public int OwnTier = 2;
        private const float SearchRadius = 40f;

        protected override int DefaultStage { get { return OwnTier; } }

        protected override int CurrentStage()
        {
            CauldronStageVisuals best = null; float bestDist = SearchRadius;
            foreach (var c in CauldronStageVisuals.All)
            {
                if (c == null || !c.Valid) continue;
                float d = Vector3.Distance(transform.position, c.transform.position);
                if (d < bestDist) { bestDist = d; best = c; }
            }
            return best == null ? OwnTier : Mathf.Clamp(best.Level, 2, 4);
        }
    }
}
