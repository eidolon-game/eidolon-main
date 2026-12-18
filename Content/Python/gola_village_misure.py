# (22 nov) Elenca i pezzi del Medieval Village Megascans (case modulari, tetti, paglia, oggetti) con misure e materiali.
# Scrive D:/LaGola/Saved/village_misure.txt: percorso, dimensioni (cm) x y z, minimo z, numero triangoli LOD0, materiali.
# Imposta anche il flag "usato con mesh istanziate" sui materiali dei pezzi (senza, in istanza vengono grigi).
import unreal

RADICI = ["/Game/Meshes/Houses", "/Game/Meshes/Fences", "/Game/Meshes/Lantern", "/Game/Meshes/Well", "/Game/Meshes/Rope", "/Game/Meshes/Cloth",
          "/Game/Megascans/3D_Assets"]
out = []
mat_visti = set()
mel = unreal.MaterialEditingLibrary
for radice in RADICI:
    try:
        assets = unreal.EditorAssetLibrary.list_assets(radice, recursive=True, include_folder=False)
    except Exception as e:
        unreal.log_warning("[VILLAGE] radice %s: %s" % (radice, e)); continue
    for p in assets:
        data = unreal.EditorAssetLibrary.find_asset_data(p)
        if str(data.asset_class_path.asset_name) != "StaticMesh":
            continue
        sm = unreal.EditorAssetLibrary.load_asset(p)
        if not sm:
            continue
        bb = sm.get_bounding_box()
        mn, mx = bb.min, bb.max
        tri = 0
        try:
            tri = unreal.EditorStaticMeshLibrary.get_number_verts(sm, 0)
        except Exception:
            pass
        mats = []
        for i in range(len(sm.static_materials)):
            m = sm.static_materials[i].material_interface
            if m:
                mats.append(m.get_path_name())
                base = m
                try:
                    while isinstance(base, unreal.MaterialInstance) and base.get_editor_property("parent"):
                        base = base.get_editor_property("parent")
                except Exception:
                    pass
                if isinstance(base, unreal.Material) and base.get_path_name() not in mat_visti:
                    mat_visti.add(base.get_path_name())
                    try:
                        if not base.get_editor_property("used_with_instanced_static_meshes"):
                            base.set_editor_property("used_with_instanced_static_meshes", True)
                            unreal.EditorAssetLibrary.save_loaded_asset(base)
                    except Exception as e:
                        unreal.log_warning("[VILLAGE] flag %s: %s" % (base.get_path_name(), e))
        out.append("%s\t%.0f %.0f %.0f\tzmin %.0f\tvert %d\t%s" % (p.split(".")[0], mx.x - mn.x, mx.y - mn.y, mx.z - mn.z, mn.z, tri, ",".join(x.split("/")[-1] for x in mats)))
with open("D:/LaGola/Saved/village_misure.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(out))
unreal.log_warning("[VILLAGE] %d mesh elencate, %d materiali base controllati" % (len(out), len(mat_visti)))
