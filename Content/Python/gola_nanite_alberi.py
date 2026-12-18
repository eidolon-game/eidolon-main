# (15 nov) Nanite sui tronchi e sulle radici Poly Haven (100-340 mila triangoli l'uno, senza LOD): servono per gli ALBERI ROVESCIATI del Bosco.
# In DX12 Nanite li disegna a costo quasi fisso; in DX11 (modalità leggera) il motore usa la mesh ridotta di riserva.
# I materiali padre ricevono il flag used_with_nanite (senza: materiale di riserva grigio).
import unreal
EAL = unreal.EditorAssetLibrary
def log(*a): unreal.log_warning("[NANITE] " + " ".join(str(x) for x in a))
IDS = ["dead_tree_trunk", "dead_tree_trunk_02", "pine_roots", "root_cluster_01", "single_root", "namaqualand_cliff_01", "namaqualand_cliff_02", "rock_face_01", "rock_face_02"]
padri = set()
for i in IDS:
    for a in EAL.list_assets("/Game/LaGola/PH/" + i, recursive=True):
        o = EAL.load_asset(a)
        if not isinstance(o, unreal.StaticMesh): continue
        ns = o.get_editor_property("nanite_settings"); ns.set_editor_property("enabled", True)
        try: ns.set_editor_property("fallback_relative_error", 1.0)
        except Exception: pass
        o.set_editor_property("nanite_settings", ns); EAL.save_asset(a); log("nanite", a)
        for k in range(len(o.static_materials)):
            mi = o.static_materials[k].material_interface
            while isinstance(mi, unreal.MaterialInstance): mi = mi.get_editor_property("parent")
            if isinstance(mi, unreal.Material): padri.add(mi.get_path_name())
for p in padri:
    m = EAL.load_asset(p)
    if not m.get_editor_property("used_with_nanite"):
        m.set_editor_property("used_with_nanite", True); unreal.MaterialEditingLibrary.recompile_material(m); EAL.save_asset(p); log("flag nanite", p)
log("fatto", len(padri), "materiali padre")
