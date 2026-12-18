# (22 nov) Elenca mesh scheletriche e animazioni dei pacchetti con creature (per i mostri realistici dei piani 1-10).
import unreal
out = []
for radice in ["/Game/Human_Skeleton", "/Game/Monster", "/Game/LaGola/Nemici/Scheletro_Sale", "/Game/LaGola/Nemici/Goblin"]:
    try:
        assets = unreal.EditorAssetLibrary.list_assets(radice, recursive=True, include_folder=False)
    except Exception as e:
        out.append("%s: %s" % (radice, e)); continue
    for p in assets:
        d = unreal.EditorAssetLibrary.find_asset_data(p); cls = str(d.asset_class_path.asset_name)
        if cls in ("SkeletalMesh", "Skeleton", "AnimSequence", "Blueprint"):
            extra = ""
            if cls == "SkeletalMesh":
                sk = unreal.EditorAssetLibrary.load_asset(p)
                try:
                    skel = sk.get_editor_property("skeleton")
                    bb = sk.get_bounds()
                    extra = " skel=%s altezza=%.0f" % (skel.get_path_name() if skel else "-", bb.box_extent.z * 2)
                except Exception as e:
                    extra = " (%s)" % e
            if cls == "AnimSequence":
                a = unreal.EditorAssetLibrary.load_asset(p)
                try:
                    extra = " skel=%s len=%.2f" % (a.get_editor_property("skeleton").get_name(), a.get_play_length())
                except Exception:
                    pass
            out.append("%s\t%s%s" % (cls, p.split(".")[0], extra))
open("D:/LaGola/Saved/pacchetti_scheletri.txt", "w", encoding="utf-8").write("\n".join(out))
unreal.log_warning("[PACCHETTI] %d voci" % len(out))
