Liest alle Mod-Texte (Englisch + Deutsch) aus der gebauten DLL aus, ohne Valheim zu starten.
Aufruf (aus diesem Ordner):
  dotnet run -c Release -- <Ausgabeordner> C:\mods\VikingsFeast\bin\Release\netstandard2.1\VikingFoodPlus.dll
Ergebnis: <Ausgabeordner>\texts_en_de.tsv (Schluessel TAB Englisch TAB Deutsch).
Damit fehlende oder veraltete Zeilen in Translations\Russian.txt und Spanish.txt finden.
Pfade: Standard sind Steam-Valheim und das Profil TestMods im Thunderstore Mod Manager; anders per Umgebungsvariable VALHEIM_MANAGED bzw. BEPINEX_DIR.
