import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.LightComponentBase): c.set_mobility(unreal.ComponentMobility.MOVABLE)
    for c in a.get_components_by_class(unreal.StaticMeshComponent): c.set_mobility(unreal.ComponentMobility.MOVABLE)
    if isinstance(a, unreal.SkyLight): a.get_component_by_class(unreal.SkyLightComponent).set_intensity(0.15)
ps = [a for a in eas.get_all_level_actors() if isinstance(a, unreal.PlayerStart)]
p = ps[0].get_actor_location() if ps else unreal.Vector(0, 0, 0)
unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(p.x, p.y, 170), unreal.Rotator(0, -6, 30))
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.log(f"dungeon view at {p}")
