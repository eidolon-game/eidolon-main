# -*- coding: utf-8 -*-
# (29 nov) Scalda la cache (Zen/DDC) con tutto quello che il gioco usa: nel gioco avviato dall'editor ogni texture, modello
# scheletrico o statico e animazione mai costruiti si costruiscono DURANTE la partita (scatti di 1-4,6 s: FSkeletalMeshLODModel
# ::Serialize, "Building texture", AnimSequenceCompilingManager). Dopo questo giro la partita li legge gia pronti.
# Lancialo con -dpcvars=Editor.AsyncAssetCompilation=0,... (vedi Tools/scalda_ddc.sh) cosi ogni costruzione finisce prima
# del pezzo dopo. Commandlet, righe "[SCALDA]".
import unreal, os, glob
def log(m): unreal.log_warning("[SCALDA] " + str(m))
EAL = unreal.EditorAssetLibrary
TIPI = ("Texture2D", "SkeletalMesh", "StaticMesh", "AnimSequence")
voglio = []
# 1) tutto cio che i piani caricano (elenchi della precarica)
for f in glob.glob("D:/LaGola/Saved/Precarica/strato_*.txt"):
    for r in open(f, encoding="utf-8", errors="ignore"):
        r = r.strip()
        if r.startswith("/Game/"): voglio.append(r.split(".")[0])
# 2) cartelle usate in citta e dal personaggio
CARTELLE = ["/Game/LaGola/PH_unisci", "/Game/LaGola/PH", "/Game/LaGola/NPC", "/Game/LaGola/Protagonista",
            "/Game/LaGola/Nemici", "/Game/LaGola/Creatures", "/Game/LaGola/GS", "/Game/ParagonAurora"]
for c in CARTELLE:
    try:
        for p in EAL.list_assets(c, recursive=True):
            d = EAL.find_asset_data(p)
            if d and str(d.asset_class_path.asset_name) in TIPI: voglio.append(p.split(".")[0])
    except Exception as e: log("ERRORE elenco %s: %s" % (c, e))
visti = set(); lista = []
for p in voglio:
    if p not in visti: visti.add(p); lista.append(p)
log("asset da scaldare: %d" % len(lista))
# il commandlet non ha il renderer e NON costruisce texture e modelli: scrive solo l elenco; li costruisce il gioco con -scaldaddc
open("D:/LaGola/Saved/Precarica/scalda.txt", "w", encoding="utf-8").write(chr(10).join(lista) + chr(10))
log("FINE: elenco scritto in Saved/Precarica/scalda.txt")
