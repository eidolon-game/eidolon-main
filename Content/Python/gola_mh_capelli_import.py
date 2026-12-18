"""(20 nov) Capelli per il corpo MetaHuman, passo Unreal (dopo Tools/Blender/mh_capelli_adatta.py): come gola_mh_abiti_import.py, ma tutti i pesi sull osso della testa.
1) importa gli abiti adattati (mesh statica, con materiali e texture) in /Game/LaGola/MetaHuman/Abiti
2) Geometry Script: pesi ossei copiati dal corpo modello SKM_Body (punto piu vicino della superficie) e nuovo skeletal mesh
   sullo scheletro MetaHuman vero: l'orientamento delle ossa resta quello del corpo, il leader pose funziona.
Log [MHA]."""
import unreal, sys
def log(s): unreal.log_warning("[MHA] " + str(s))
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary
NOME = "Treccia"
SRC = "D:/LaGola/Content_Raw/MetaHuman/SM_MH_Capelli_%s.fbx" % NOME
DST = "/Game/LaGola/MetaHuman/Capelli"
try:
    t = unreal.AssetImportTask(); t.filename = SRC; t.destination_path = DST; t.destination_name = "SM_MH_Capelli_" + NOME; t.replace_existing = True; t.automated = True; t.save = True
    o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = False; o.import_materials = True; o.import_textures = True
    o.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)
    o.static_mesh_import_data.set_editor_property("combine_meshes", True)
    o.static_mesh_import_data.set_editor_property("generate_lightmap_u_vs", False)
    t.options = o; AT.import_asset_tasks([t]); log("importati: %s" % list(t.imported_object_paths))
    sm = None
    for p in t.imported_object_paths:
        a = EAL.load_asset(p)
        if isinstance(a, unreal.StaticMesh): sm = a
    if not sm: sm = EAL.load_asset(DST + "/SM_MH_Abiti_" + NOME)
    body = unreal.load_asset("/MetaHumanCharacter/Body/IdentityTemplate/SKM_Body")
    skel = body.get_editor_property("skeleton")
    log("statico %s ingombro %s | corpo %s" % (sm, sm.get_bounding_box(), body.get_bounds().box_extent if hasattr(body, "get_bounds") else "?"))
    GS = unreal.GeometryScript_AssetUtils; BW = unreal.GeometryScript_BoneWeights; NA = unreal.GeometryScript_NewAssetUtils
    dm_abito = unreal.DynamicMesh(); dm_corpo = unreal.DynamicMesh()
    r = GS.copy_mesh_from_static_mesh(sm, dm_abito, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    log("copia abito: %s" % (r,))
    r = GS.copy_mesh_from_skeletal_mesh(body, dm_corpo, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    log("copia corpo: %s" % (r,))
    log("abito tri %d, corpo tri %d" % (dm_abito.get_triangle_count(), dm_corpo.get_triangle_count()))
    try: log("ingombri: abito %s corpo %s" % (unreal.GeometryScript_MeshQueries.get_mesh_bounding_box(dm_abito), unreal.GeometryScript_MeshQueries.get_mesh_bounding_box(dm_corpo)))
    except Exception as e: log("ingombri? %s" % e)
    opz = unreal.GeometryScriptTransferBoneWeightsOptions()
    r = BW.transfer_bone_weights_from_mesh(dm_corpo, dm_abito, opz)
    log("pesi trasferiti: %s, ha pesi %s" % (r, BW.mesh_has_bone_weights(dm_abito)))
    try:   # capelli: tutto sulla testa (il punto piu vicino del corpo sarebbe il collo)
        bi = BW.get_bone_index(dm_abito, "head"); log("osso testa: %s" % (bi,))
        idx = bi[-1] if isinstance(bi, tuple) else bi   # (mesh, trovato, indice)
        bw = unreal.GeometryScriptBoneWeight(); bw.set_editor_property("bone_index", idx if isinstance(idx, int) else int(idx)); bw.set_editor_property("weight", 1.0)
        log("pesi sulla testa: %s" % (BW.set_all_vertex_bone_weights(dm_abito, [bw]),))
    except Exception as e: log("pesi testa? %s" % e)
    dest = DST + "/SKM_MH_Capelli_" + NOME
    if EAL.does_asset_exist(dest): EAL.delete_asset(dest)
    co = unreal.GeometryScriptCreateNewSkeletalMeshAssetOptions()
    try:
        mats = GS.get_section_material_list_from_static_mesh(sm, unreal.GeometryScriptMeshReadLOD())
        log("materiali: %s" % (mats,))
    except Exception as e: mats = None; log("materiali? %s" % e)
    if mats:   # i materiali vanno nelle opzioni, nell ordine degli ID materiale: impostati dopo, lo skeletal usava il primo per tutte le sezioni
        mm = {}
        for i, mi in enumerate(mats[0]): mm[str(mats[2][i]) if i < len(mats[2]) else "Slot%d" % i] = mi
        co.set_editor_property("materials", mm); log("materiali nelle opzioni: %s" % list(mm.keys()))
    res = NA.create_new_skeletal_mesh_asset_from_mesh(dm_abito, skel, dest, co)
    log("creato: %s" % (res,))
    sk = EAL.load_asset(dest)
    if sk and sm:
        try:
            ms = []   # stesso ordine degli ID materiale della mesh dinamica (sezioni), non quello degli slot statici: prima la tunica prendeva la texture degli stivali
            lista, indici, nomi = mats[0], mats[1], mats[2]
            for i, mi in enumerate(lista):
                m = unreal.SkeletalMaterial(); m.set_editor_property("material_interface", mi); m.set_editor_property("material_slot_name", nomi[i] if i < len(nomi) else "Slot%d" % i); ms.append(m)
                log("  sezione %d -> %s" % (i, mi.get_name() if mi else None))
            sk.set_editor_property("materials", ms); log("materiali sullo skeletal: %d" % len(ms))
        except Exception as e: log("materiali skeletal? %s" % e)
        EAL.save_asset(dest)
    log("FINE")
except Exception:
    import traceback; log("ERRORE " + traceback.format_exc())
