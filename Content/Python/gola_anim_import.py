"""Reimporta SOLO le animazioni degli FBX elencati in Content_Raw/anim_da_importare.txt (uno per riga, es. Gola_Corpo)
sullo scheletro già esistente, e sostituisce gli asset A_<Nome>_<Azione>. Log con prefisso [ANIMIMP]."""
import unreal, os
PROJ=unreal.SystemLibrary.get_project_directory(); RAW=os.path.join(PROJ,"Content_Raw"); ROOT="/Game/LaGola"
AT=unreal.AssetToolsHelpers.get_asset_tools(); EAL=unreal.EditorAssetLibrary
LST=os.path.join(RAW,"anim_da_importare.txt")
names=[l.strip() for l in open(LST,encoding="utf-8").read().splitlines() if l.strip()] if os.path.exists(LST) else []
SKIP={"Sit"}
def log(s): unreal.log_warning("[ANIMIMP] "+s)
log("da importare: %s"%names)
for name in names:
    fbx=os.path.join(RAW,"Creatures","SK_%s.fbx"%name); dest=f"{ROOT}/Creatures/{name}"; tmp=f"{ROOT}/_AnimTmp/{name}"
    sk=EAL.load_asset(f"{dest}/SK_{name}_Skeleton")
    if not sk or not os.path.exists(fbx): log("manca scheletro o fbx: %s"%name); continue
    if EAL.does_directory_exist(tmp): EAL.delete_directory(tmp)
    t=unreal.AssetImportTask(); t.filename=fbx; t.destination_path=tmp; t.replace_existing=True; t.automated=True; t.save=False
    o=unreal.FbxImportUI(); o.import_mesh=False; o.import_as_skeletal=True; o.import_animations=True; o.import_materials=False; o.import_textures=False
    o.set_editor_property("mesh_type_to_import",unreal.FBXImportType.FBXIT_ANIMATION); o.skeleton=sk
    o.anim_sequence_import_data.set_editor_property("import_bone_tracks",True)
    o.anim_sequence_import_data.set_editor_property("animation_length",unreal.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME)
    t.options=o; AT.import_asset_tasks([t])
    got=EAL.list_assets(tmp,recursive=True); n=0
    for p in got:
        a=EAL.load_asset(p)
        if not isinstance(a,unreal.AnimSequence): continue
        base=p.split("/")[-1].split(".")[0]
        act=base.split("Armature_")[-1] if "Armature_" in base else base.split("|")[-1]
        for pre in ("SK_%s_Anim_"%name, "SK_%s_"%name): 
            if act.startswith(pre): act=act[len(pre):]
        if act in SKIP: unreal.EditorAssetLibrary.delete_asset(p); continue   # "Sit" della libreria è seduto su una sedia invisibile: resta quello vecchio
        newp=f"{dest}/A_{name}_{act}"
        if EAL.does_asset_exist(newp): EAL.delete_asset(newp)
        ok=EAL.rename_asset(p,newp); EAL.save_asset(newp); n+=1
        log("%s -> %s (%s)"%(base,newp,ok))
    for stray in ("Bow","Pistol"):
        sp=f"{dest}/A_{name}_{stray}"
        if EAL.does_asset_exist(sp): EAL.delete_asset(sp)
    if EAL.does_directory_exist(tmp): EAL.delete_directory(tmp)
    log("%s: %d animazioni sostituite"%(name,n))
open(LST,"w").close()
