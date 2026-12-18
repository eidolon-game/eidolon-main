"""La Gola — genera i LOD automatici per le static mesh (e, se possibile, per gli scheletrici dei mostri).

Perché: quasi tutti i nostri asset (Quaternius, Poly Haven, Fab, Blender) hanno un solo LOD, quindi una botte a 80 m
costa quanto una a 2 m. Vedi Docs\\OTTIMIZZAZIONE.md §4 ("LOD delle static mesh") e §5 ("LOD scheletrici").

Cosa fa:
  1. static mesh in /Game/LaGola e nelle cartelle Fab usate: se hanno 1 solo LOD, più di SOGLIA_TRIANGOLI triangoli
     e Nanite spento, aggiunge 3 LOD (50% / 25% / 12% dei triangoli) con screen size calcolati in automatico;
  2. skeletal mesh in /Game/LaGola/Creatures e /Game/LaGola/Nemici: se hanno 1 solo LOD li porta a LOD_SCHELETRICI_TOTALI
     con SkeletalMeshEditorSubsystem.regenerate_lod (riduzione di default del motore); se l'API non c'è, scrive solo nel log;
  3. salva gli asset a gruppi (LOTTO) e libera la memoria tra un gruppo e l'altro (il PC ha 16 GB).

Esecuzione (con l'editor CHIUSO, mai mentre gira un altro Unreal):
  "D:\\Epic Games\\UE_5.8\\Engine\\Binaries\\Win64\\UnrealEditor-Cmd.exe" D:\\LaGola\\LaGola.uproject -run=pythonscript
      -script="D:/LaGola/Content/Python/gola_lod.py" -unattended -nosplash -nopause
Prova a vuoto (elenca soltanto, non modifica né salva): impostare prima la variabile d'ambiente GOLA_LOD_PROVA=1.
Il log usa unreal.log_warning con prefisso "[LOD]" (nei commandlet print non si vede):
  findstr /C:"[LOD]" D:\\LaGola\\Saved\\Logs\\LaGola.log

Nota: si modificano solo i LOD degli asset del progetto (le copie in Content), nessun asset viene cancellato.
Per tornare indietro su una mesh: StaticMeshEditorSubsystem.remove_lods(mesh) oppure "Remove LODs" nell'editor.
"""
import os
import unreal

# ------------------------------------------------------------------ impostazioni
CARTELLE_STATICHE = (
    "/Game/LaGola",
    "/Game/MedievalDungeon",
    "/Game/UndergroundTunnel",
    "/Game/SoulCave",
    "/Game/Scene_OldMine",
    "/Game/BillemotdonggulLavaTubePack",
    "/Game/Burlap_Sacks",
    "/Game/Hanseatic_Barrel",
    "/Game/TA_Sample_Statue",
)
CARTELLE_SCHELETRICHE = ("/Game/LaGola/Creatures", "/Game/LaGola/Nemici")

SOGLIA_TRIANGOLI = 2000          # sotto questa soglia un LOD in più non vale la memoria che occupa
# (percentuale di triangoli da tenere, screen size): il primo è il LOD0 originale; gli screen size servono solo
# se AUTO_SCREEN_SIZE è False (altrimenti li calcola il motore in base ai bounds e alla riduzione)
RIDUZIONI = ((1.0, 1.0), (0.5, 0.45), (0.25, 0.2), (0.12, 0.08))
AUTO_SCREEN_SIZE = True
LOD_SCHELETRICI_TOTALI = 3       # LOD0 + 2 ridotti (screen size di default del motore)
LOTTO = 40                       # asset per gruppo: dopo ogni gruppo si salva e si libera la memoria
PROVA = os.environ.get("GOLA_LOD_PROVA", "") == "1"

EAL = unreal.EditorAssetLibrary


def log(msg):
    unreal.log_warning("[LOD] " + msg)


def sottosistema(nome):
    """Restituisce il sottosistema editor se esiste in questa versione, altrimenti None."""
    cls = getattr(unreal, nome, None)
    if cls is None:
        return None
    try:
        return unreal.get_editor_subsystem(cls)
    except Exception as e:
        log("sottosistema %s non disponibile: %s" % (nome, e))
        return None


SMES = sottosistema("StaticMeshEditorSubsystem")
if SMES is None and getattr(unreal, "EditorStaticMeshLibrary", None) is not None:
    # (13 nov) nei commandlet il sottosistema non c'e': riserva con la vecchia libreria (stesse funzioni)
    class _SmesRiserva:
        L = unreal.EditorStaticMeshLibrary
        def get_nanite_settings(self, m): return m.get_editor_property("nanite_settings")
        def get_lod_count(self, m): return self.L.get_lod_count(m)
        def set_lods(self, m, opt): return self.L.set_lods(m, opt)
        def get_lod_screen_sizes(self, m): return self.L.get_lod_screen_sizes(m)
    SMES = _SmesRiserva()
    log("uso EditorStaticMeshLibrary come riserva per le static mesh")
SKES_CLS = getattr(unreal, "SkeletalMeshEditorSubsystem", None)


def elenco_asset(cartelle, nome_classe):
    """Percorsi degli asset di una classe nelle cartelle date, filtrati dall'Asset Registry (senza caricarli tutti)."""
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    risultato = []
    for cartella in cartelle:
        if not EAL.does_directory_exist(cartella):
            log("cartella assente, salto: %s" % cartella)
            continue
        try:
            dati = ar.get_assets_by_path(cartella, recursive=True)
        except Exception as e:
            log("lettura registry fallita per %s: %s" % (cartella, e))
            continue
        for d in dati:
            try:
                classe = str(d.asset_class_path.asset_name)
            except Exception:
                classe = str(getattr(d, "asset_class", ""))
            if classe == nome_classe:
                risultato.append(str(d.package_name) + "." + str(d.asset_name))
    # niente doppioni (le cartelle Fab non si sovrappongono a /Game/LaGola, ma per sicurezza)
    return sorted(set(risultato))


def nanite_acceso(mesh):
    try:
        if SMES is not None:
            return bool(SMES.get_nanite_settings(mesh).enabled)
    except Exception:
        pass
    try:
        return bool(mesh.get_editor_property("nanite_settings").get_editor_property("enabled"))
    except Exception:
        return False


def conta_lod_statica(mesh):
    try:
        return mesh.get_num_lods()
    except Exception:
        return SMES.get_lod_count(mesh)


def opzioni_riduzione():
    """StaticMeshReductionOptions (5.x); se manca si ripiega sulla vecchia EditorScriptingMeshReductionOptions."""
    cls_opt = getattr(unreal, "StaticMeshReductionOptions", None) or getattr(unreal, "EditorScriptingMeshReductionOptions")
    cls_set = getattr(unreal, "StaticMeshReductionSettings", None) or getattr(unreal, "EditorScriptingMeshReductionSettings")
    opt = cls_opt()
    impostazioni = []
    for perc, schermo in RIDUZIONI:
        s = cls_set()
        s.set_editor_property("percent_triangles", perc)
        s.set_editor_property("screen_size", schermo)
        impostazioni.append(s)
    opt.set_editor_property("auto_compute_lod_screen_size", AUTO_SCREEN_SIZE)
    opt.set_editor_property("reduction_settings", impostazioni)
    return opt


def salva(asset_modificati):
    if PROVA:
        return
    for a in asset_modificati:
        try:
            EAL.save_loaded_asset(a, False)
        except Exception as e:
            log("salvataggio fallito %s: %s" % (a.get_path_name(), e))


def libera_memoria():
    try:
        unreal.SystemLibrary.collect_garbage()
    except Exception:
        pass


# ------------------------------------------------------------------ 1. static mesh
def lod_statiche():
    if SMES is None:
        log("StaticMeshEditorSubsystem assente: static mesh saltate")
        return
    percorsi = elenco_asset(CARTELLE_STATICHE, "StaticMesh")
    log("static mesh trovate: %d (soglia %d triangoli, prova=%s)" % (len(percorsi), SOGLIA_TRIANGOLI, PROVA))
    opt = opzioni_riduzione()
    fatte = saltate_lod = saltate_nanite = saltate_piccole = errori = 0
    for inizio in range(0, len(percorsi), LOTTO):
        lotto = percorsi[inizio:inizio + LOTTO]
        modificati = []
        for p in lotto:
            try:
                mesh = EAL.load_asset(p)
                if not isinstance(mesh, unreal.StaticMesh):
                    continue
                if conta_lod_statica(mesh) > 1:
                    saltate_lod += 1
                    continue
                if nanite_acceso(mesh):
                    saltate_nanite += 1
                    continue
                tri = mesh.get_num_triangles(0)
                if tri <= SOGLIA_TRIANGOLI:
                    saltate_piccole += 1
                    continue
                if PROVA:
                    log("PROVA: %s (%d triangoli) avrebbe 4 LOD" % (p, tri))
                    fatte += 1
                    continue
                n = SMES.set_lods(mesh, opt)
                if n is None or n < 2:
                    log("set_lods non ha creato LOD: %s (risposta %s)" % (p, n))
                    errori += 1
                    continue
                schermi = []
                try:
                    schermi = [round(x, 3) for x in SMES.get_lod_screen_sizes(mesh)]
                except Exception:
                    pass
                log("ok %s: %d tri -> %d LOD, screen size %s" % (p, tri, n, schermi))
                modificati.append(mesh)
                fatte += 1
            except Exception as e:
                errori += 1
                log("ERRORE %s: %s" % (p, e))
        salva(modificati)
        libera_memoria()
        log("lotto %d-%d di %d completato" % (inizio + 1, min(inizio + LOTTO, len(percorsi)), len(percorsi)))
    log("STATICHE: con LOD nuovi %d | già con LOD %d | Nanite %d | sotto soglia %d | errori %d"
        % (fatte, saltate_lod, saltate_nanite, saltate_piccole, errori))


# ------------------------------------------------------------------ 2. skeletal mesh
def conta_lod_scheletrica(mesh):
    for fn in (lambda: SKES_CLS.get_lod_count(mesh),
               lambda: unreal.EditorSkeletalMeshLibrary.get_lod_count(mesh),
               lambda: len(mesh.get_editor_property("lod_info"))):
        try:
            return int(fn())
        except Exception:
            continue
    return -1


def rigenera_lod_scheletrica(mesh):
    """regenerate_lod è statica (ScriptMethod) nel sottosistema; in alternativa la vecchia EditorSkeletalMeshLibrary."""
    tentativi = []
    if SKES_CLS is not None and hasattr(SKES_CLS, "regenerate_lod"):
        tentativi.append(lambda: SKES_CLS.regenerate_lod(mesh, LOD_SCHELETRICI_TOTALI, False, False))
    if hasattr(mesh, "regenerate_lod"):
        tentativi.append(lambda: mesh.regenerate_lod(LOD_SCHELETRICI_TOTALI, False, False))
    lib = getattr(unreal, "EditorSkeletalMeshLibrary", None)
    if lib is not None and hasattr(lib, "regenerate_lod"):
        tentativi.append(lambda: lib.regenerate_lod(mesh, LOD_SCHELETRICI_TOTALI, False, False))
    if not tentativi:
        return None
    ultimo = None
    for t in tentativi:
        try:
            return bool(t())
        except Exception as e:
            ultimo = e
    raise ultimo


def lod_scheletriche():
    percorsi = elenco_asset(CARTELLE_SCHELETRICHE, "SkeletalMesh")
    log("skeletal mesh trovate: %d (obiettivo %d LOD)" % (len(percorsi), LOD_SCHELETRICI_TOTALI))
    fatte = saltate = errori = 0
    for inizio in range(0, len(percorsi), LOTTO):
        modificati = []
        for p in percorsi[inizio:inizio + LOTTO]:
            try:
                mesh = EAL.load_asset(p)
                if not isinstance(mesh, unreal.SkeletalMesh):
                    continue
                n = conta_lod_scheletrica(mesh)
                if n > 1:
                    saltate += 1
                    continue
                if PROVA:
                    log("PROVA: %s (LOD attuali %d) avrebbe %d LOD" % (p, n, LOD_SCHELETRICI_TOTALI))
                    fatte += 1
                    continue
                if fatte >= int(os.environ.get("GOLA_LOD_MAX", "999999")):   # (13 nov) a lotti: oltre ~100 la memoria del commandlet si riempie
                    log("raggiunto il limite di questo giro (GOLA_LOD_MAX): rilanciare per continuare")
                    salva(modificati)   # (24 nov) prima usciva senza salvare: a ogni giro rifaceva le stesse 15
                    return
                esito = rigenera_lod_scheletrica(mesh)
                if esito is None:
                    log("API regenerate_lod non disponibile: %s lasciata com'è (fare a mano: LOD Settings > Number of LODs)" % p)
                    saltate += 1
                    continue
                dopo = conta_lod_scheletrica(mesh)
                if esito and dopo > 1:
                    log("ok %s: %d -> %d LOD" % (p, n, dopo))
                    modificati.append(mesh)
                    fatte += 1
                else:
                    log("regenerate_lod senza effetto: %s (esito %s, LOD %d)" % (p, esito, dopo))
                    errori += 1
            except Exception as e:
                errori += 1
                log("ERRORE %s: %s" % (p, e))
        salva(modificati)
        libera_memoria()
    log("SCHELETRICHE: con LOD nuovi %d | saltate %d | errori %d" % (fatte, saltate, errori))


# ------------------------------------------------------------------ avvio
log("inizio (prova a vuoto)" if PROVA else "inizio")
try:
    if os.environ.get("GOLA_LOD_SOLO_SCHELETRI", "") != "1": lod_statiche()
except Exception as e:
    log("ERRORE generale static mesh: %s" % e)
try:
    lod_scheletriche()
except Exception as e:
    log("ERRORE generale skeletal mesh: %s" % e)
log("fine")
