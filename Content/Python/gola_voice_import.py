"""La Gola — importa il doppiaggio provvisorio (Content_Raw/Audio/Voci/V_*.wav, voci Piper) in /Game/LaGola/Audio/Voci.
Importa solo i file nuovi: rigenerare una battuta = cancellare il suo asset e rilanciare."""
import unreal, os
PROJ = unreal.SystemLibrary.get_project_directory(); RAW = os.path.join(PROJ, "Content_Raw", "Audio", "Voci"); DST = "/Game/LaGola/Audio/Voci"
EAL = unreal.EditorAssetLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools()
import zipfile
AUD = os.path.join(PROJ, "Content_Raw", "Audio")   # i pacchetti Voci_*.zip arrivano dal cloud: si scompattano qui
for zf in sorted(os.listdir(AUD)):
    if zf.startswith("Voci") and zf.endswith(".zip"):
        os.makedirs(RAW, exist_ok=True)
        with zipfile.ZipFile(os.path.join(AUD, zf)) as z: z.extractall(RAW)
        os.remove(os.path.join(AUD, zf)); print("VOCI scompattato", zf)
tasks = []
if os.path.isdir(RAW):
    for f in sorted(os.listdir(RAW)):
        if not f.lower().endswith(".wav") or EAL.does_asset_exist(DST + "/" + f[:-4]): continue
        t = unreal.AssetImportTask(); t.filename = os.path.join(RAW, f); t.destination_path = DST; t.automated = True; t.save = True; t.replace_existing = True; tasks.append(t)
for i in range(0, len(tasks), 50): AT.import_asset_tasks(tasks[i:i + 50])
print("VOCI importate %d" % len(tasks))
