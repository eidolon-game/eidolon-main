"""Ondata 3 (notte 3-4 nov): importa in Unreal
 - Content_Raw/Creatures/SK_*.fbx  -> /Game/LaGola/Creatures/<Nome>/ (skeletal mesh + scheletro + animazioni rinominate A_<Nome>_<Azione>)
 - Content_Raw/Env, Weapons, Capelli, Corna, Meshes (nuove) -> static mesh
 - Content_Raw/Audio/S_*.wav -> /Game/LaGola/Audio (S_Amb_* in loop)
Esegui dalla console Python dell'editor:  exec(open(r'D:/LaGola/Content/Python/gola_import3.py').read())"""
import unreal, os
PROJ=unreal.SystemLibrary.get_project_directory(); RAW=os.path.join(PROJ,"Content_Raw"); ROOT="/Game/LaGola"
AT=unreal.AssetToolsHelpers.get_asset_tools(); EAL=unreal.EditorAssetLibrary
import json
# reimporta solo gli FBX cambiati dall'ultima volta (i mostri sono stati rifatti di notte)
STAMP=os.path.join(PROJ,"Saved","gola_import_stamp.json")
try: OLD=json.load(open(STAMP))
except Exception: OLD={}
NEW=dict(OLD)
def changed(path):
    m=os.path.getmtime(path); NEW[path]=m; return OLD.get(path)!=m
def up_to_date(fbx, dest_pkg):
    """l'asset in Content esiste ed è più nuovo dell'FBX -> già importato (riprende dopo un crash senza rifare tutto)"""
    rel=dest_pkg.replace("/Game/","",1)
    ua=os.path.join(PROJ,"Content",*rel.split("/"))+".uasset"
    return os.path.exists(ua) and os.path.getmtime(ua)>=os.path.getmtime(fbx)
def save_stamp():
    try: json.dump(NEW,open(STAMP,"w"))
    except Exception: pass
def static_tasks(sub, dest):
    d=os.path.join(RAW,sub); tasks=[]
    if not os.path.isdir(d): return tasks
    for f in sorted(os.listdir(d)):
        if not f.lower().endswith(".fbx"): continue
        if up_to_date(os.path.join(d,f), f"{dest}/{f[:-4]}") or (EAL.does_asset_exist(f"{dest}/{f[:-4]}") and not changed(os.path.join(d,f))): continue
        changed(os.path.join(d,f))
        t=unreal.AssetImportTask(); t.filename=os.path.join(d,f); t.destination_path=dest; t.replace_existing=True; t.automated=True; t.save=True
        o=unreal.FbxImportUI(); o.import_mesh=True; o.import_as_skeletal=False; o.import_materials=True; o.import_textures=False
        o.static_mesh_import_data.set_editor_property("combine_meshes",True); o.static_mesh_import_data.set_editor_property("auto_generate_collision",True)
        o.static_mesh_import_data.set_editor_property("generate_lightmap_u_vs",False)
        try: o.static_mesh_import_data.set_editor_property("build_nanite",True)
        except Exception: pass
        t.options=o; tasks.append(t)
    return tasks
tasks=static_tasks("Env",ROOT+"/Env")+static_tasks("Weapons",ROOT+"/Weapons")+static_tasks("Capelli",ROOT+"/Capelli")+static_tasks("Corna",ROOT+"/Corna")+static_tasks("Meshes",ROOT+"/Meshes")+static_tasks("VFX",ROOT+"/VFX")+static_tasks("NPC_Props",ROOT+"/NPC_Props")
if tasks: AT.import_asset_tasks(tasks)
unreal.log("gola_import3: static importate %d"%len(tasks))

# ---- audio (Content_Raw/Audio/S_*.wav -> /Game/LaGola/Audio; gli S_Amb_* diventano loop) ----
AD=os.path.join(RAW,"Audio"); atasks=[]
if os.path.isdir(AD):
    for f in sorted(os.listdir(AD)):
        if not f.lower().endswith(".wav"): continue
        if up_to_date(os.path.join(AD,f), f"{ROOT}/Audio/{f[:-4]}") or (EAL.does_asset_exist(f"{ROOT}/Audio/{f[:-4]}") and not changed(os.path.join(AD,f))): continue
        changed(os.path.join(AD,f))
        t=unreal.AssetImportTask(); t.filename=os.path.join(AD,f); t.destination_path=ROOT+"/Audio"; t.replace_existing=True; t.automated=True; t.save=True; atasks.append(t)
    if atasks: AT.import_asset_tasks(atasks)
    for f in sorted(os.listdir(AD)):
        if f.startswith("S_Amb_") and f.lower().endswith(".wav"):
            a=EAL.load_asset(f"{ROOT}/Audio/{f[:-4]}")
            if a:
                try: a.set_editor_property("looping",True); EAL.save_loaded_asset(a)
                except Exception as e: unreal.log_warning("loop %s: %s"%(f,e))
unreal.log("gola_import3: audio importati %d"%len(atasks))
# ---- creature riggate ----
CD=os.path.join(RAW,"Creatures"); n=0
for f in sorted(os.listdir(CD)):
    if not f.lower().endswith(".fbx"): continue
    name=f[3:-4]; dest=f"{ROOT}/Creatures/{name}"
    if up_to_date(os.path.join(CD,f), f"{dest}/SK_{name}") and up_to_date(os.path.join(CD,f), f"{dest}/A_{name}_Idle"): continue
    if EAL.does_asset_exist(f"{dest}/SK_{name}") and EAL.does_asset_exist(f"{dest}/A_{name}_Idle") and not changed(os.path.join(CD,f)): continue
    changed(os.path.join(CD,f))
    t=unreal.AssetImportTask(); t.filename=os.path.join(CD,f); t.destination_path=dest; t.replace_existing=True; t.automated=True; t.save=True
    o=unreal.FbxImportUI(); o.import_mesh=True; o.import_as_skeletal=True; o.import_animations=True; o.import_materials=True; o.import_textures=False
    o.set_editor_property("mesh_type_to_import",unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    o.skeletal_mesh_import_data.set_editor_property("import_morph_targets",True)
    o.skeletal_mesh_import_data.set_editor_property("use_t0_as_ref_pose",False)
    o.anim_sequence_import_data.set_editor_property("import_bone_tracks",True)
    o.anim_sequence_import_data.set_editor_property("animation_length",unreal.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME)
    o.set_editor_property("create_physics_asset",True)
    t.options=o; AT.import_asset_tasks([t]); n+=1
    # rinomina le animazioni: "...Armature_<Azione>" -> A_<Nome>_<Azione>
    for p in EAL.list_assets(dest,recursive=False):
        a=EAL.load_asset(p)
        if isinstance(a,unreal.AnimSequence):
            base=p.split("/")[-1].split(".")[0]; nm=base.split("|")[-1]
            # il nome dell'azione può avere un "_" dentro (Shoot_Bow, Shoot_Pistol): prendi tutto ciò che segue "Armature_"
            act=nm.split("Armature_")[-1] if "Armature_" in nm else nm.split("_")[-1]
            newp=f"{dest}/A_{name}_{act}"
            if p.split(".")[0]==newp: continue
            if EAL.does_asset_exist(newp): EAL.delete_asset(newp)   # versione vecchia dello stesso FBX, sostituita
            EAL.rename_asset(p,newp)
    EAL.save_directory(dest); save_stamp()   # salva il progresso dopo ogni creatura
unreal.log("gola_import3: creature importate %d"%n)
os.makedirs(os.path.dirname(STAMP),exist_ok=True); json.dump(NEW,open(STAMP,"w"))
