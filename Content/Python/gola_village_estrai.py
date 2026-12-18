# (22 nov) Legge la mappa del Medieval Village Megascans (World Partition) e scrive ogni pezzo statico:
# mesh, posizione, rotazione, scala, etichetta dell'attore -> D:/LaGola/Saved/village_pezzi.txt
# Servono per ricostruire a Soglia le case montate a mano nel campione (GolaCaseVillage in C++).
import unreal

MAPPA = "/Game/Maps/MedievalVillage_P_WP"
unreal.EditorLoadingAndSavingUtils.load_map(MAPPA)
try:
    descs = unreal.WorldPartitionBlueprintLibrary.get_actor_descs()
    guids = [d.guid for d in descs]
    unreal.log_warning("[VILLAGE] attori nella mappa: %d" % len(guids))
    unreal.WorldPartitionBlueprintLibrary.load_actors(guids)
except Exception as e:
    unreal.log_warning("[VILLAGE] world partition: %s" % e)

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
attori = eas.get_all_level_actors()
righe = []
def scrivi(mesh, t, etichetta):
    l, r, s = t.translation, t.rotation.rotator(), t.scale3d
    righe.append("%s\t%.1f %.1f %.1f\t%.2f %.2f %.2f\t%.3f %.3f %.3f\t%s" % (mesh, l.x, l.y, l.z, r.pitch, r.yaw, r.roll, s.x, s.y, s.z, etichetta))
for a in attori:
    try:
        et = a.get_actor_label()
    except Exception:
        et = a.get_name()
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        sm = c.static_mesh
        if not sm:
            continue
        mp = sm.get_path_name().split(".")[0]
        if isinstance(c, unreal.InstancedStaticMeshComponent):
            n = c.get_instance_count()
            for i in range(n):
                t = c.get_instance_transform(i, True)
                scrivi(mp, t, et + "#ism")
        else:
            scrivi(mp, c.get_world_transform(), et)
with open("D:/LaGola/Saved/village_pezzi.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(righe))
unreal.log_warning("[VILLAGE] pezzi scritti: %d da %d attori" % (len(righe), len(attori)))
