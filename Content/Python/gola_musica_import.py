# -*- coding: utf-8 -*-
# (27 nov) Musiche generate (D:\AI\musica.ps1) -> /Game/LaGola/Musica/M_*, in loop. Commandlet:
#   UnrealEditor-Cmd.exe D:\LaGola\LaGola.uproject -run=pythonscript -script="D:/LaGola/Content/Python/gola_musica_import.py" -unattended -nosplash -nopause
import os, unreal
SRC = "D:/LaGola/Content_Raw/Musica"; DEST = "/Game/LaGola/Musica"
EAL = unreal.EditorAssetLibrary
def log(m): unreal.log_warning("[MUSICA] " + str(m))
fs = sorted(f for f in os.listdir(SRC) if f.lower().endswith(".wav")) if os.path.isdir(SRC) else []
log("brani da importare: %d" % len(fs))
tasks = []
for f in fs:
    t = unreal.AssetImportTask(); t.filename = os.path.join(SRC, f); t.destination_path = DEST
    t.replace_existing = True; t.automated = True; t.save = True; tasks.append(t)
if tasks: unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
n = 0
for f in fs:
    p = DEST + "/" + os.path.splitext(f)[0]
    a = EAL.load_asset(p)
    if a is None: log("NON importato: " + p); continue
    try:
        a.set_editor_property("looping", True)
        EAL.save_loaded_asset(a); n += 1
    except Exception as e: log("ERRORE %s: %s" % (p, e))
log("FINE: %d brani in loop" % n)
