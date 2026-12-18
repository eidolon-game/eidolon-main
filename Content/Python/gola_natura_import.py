"""(21 nov) Natura vera per i dintorni di Soglia: alberi e rocce Poly Haven (fotogrammetria) importati con NANITE.
Brendon: "rendi il paesaggio realistico, con sassi, foreste... pensa a un open world". Sulla 1660 Ti solo Nanite regge migliaia di alberi da
mezzo milione di triangoli. Le varianti vengono estratte prima in Blender (Tools/Blender/albero_estrai.py) in Content_Raw/Natura/*.glb.
Qui: import in /Game/LaGola/Natura/<nome>, Nanite acceso, foglie e aghi in Masked (Nanite non disegna il traslucido). Log [NAT]."""
import unreal, os, glob
def log(s): unreal.log_warning("[NAT] " + str(s))
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
SRC = "D:/LaGola/Content_Raw/Natura"; DST = "/Game/LaGola/Natura"
try:
    for f in sorted(glob.glob(SRC + "/*.glb")):
        nome = os.path.splitext(os.path.basename(f))[0]; dest = DST + "/" + nome
        if EAL.does_directory_exist(dest) and EAL.list_assets(dest): log("gia importato " + nome)
        else:
            t = unreal.AssetImportTask(); t.filename = f; t.destination_path = dest; t.replace_existing = True; t.automated = True; t.save = True
            AT.import_asset_tasks([t]); log("importato %s: %d oggetti" % (nome, len(t.imported_object_paths)))
        for p in EAL.list_assets(dest, recursive=True):
            a = EAL.load_asset(p)
            if isinstance(a, unreal.StaticMesh):
                ns = a.get_editor_property("nanite_settings"); ns.set_editor_property("enabled", False); a.set_editor_property("nanite_settings", ns)   # (21 nov) progetto in SM5: niente Nanite
                EAL.save_loaded_asset(a); bb = a.get_bounding_box()
                log("  mesh %s nanite, ingombro %s .. %s, materiali %d" % (a.get_name(), bb.min, bb.max, len(a.get_editor_property("static_materials"))))
            elif isinstance(a, unreal.MaterialInstanceConstant):
                base = a.get_base_material(); bm = base.get_editor_property("blend_mode") if base else None
                o = a.get_editor_property("base_property_overrides")
                if bm == unreal.BlendMode.BLEND_TRANSLUCENT or "twig" in a.get_name().lower() or "leaf" in a.get_name().lower() or "needle" in a.get_name().lower():
                    o.set_editor_property("override_blend_mode", True); o.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
                    o.set_editor_property("override_two_sided", True); o.set_editor_property("two_sided", True)
                    a.set_editor_property("base_property_overrides", o); MEL.update_material_instance(a); EAL.save_loaded_asset(a)
                    log("  materiale %s -> Masked (era %s, padre %s)" % (a.get_name(), bm, base.get_name() if base else None))
                else: log("  materiale %s %s padre %s" % (a.get_name(), bm, base.get_name() if base else None))
    log("FINE")
except Exception:
    import traceback; log("ERRORE " + traceback.format_exc())
