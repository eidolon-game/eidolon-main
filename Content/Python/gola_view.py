"""Set lights movable (no lightmass needed), fix up materials, place the editor camera for a city overview, save."""
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
n = 0
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.LightComponentBase):
        c.set_mobility(unreal.ComponentMobility.MOVABLE); n += 1
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
unreal.log(f"lights movable: {n}")
# stronger sun + sky so the overview reads
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.DirectionalLight): a.get_component_by_class(unreal.DirectionalLightComponent).set_intensity(4.0); a.set_actor_rotation(unreal.Rotator(-40, 35, 0), False)
    if isinstance(a, unreal.SkyLight): a.get_component_by_class(unreal.SkyLightComponent).set_intensity(1.0)
unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(-3800, -5200, 2600), unreal.Rotator(-24, 45, 0))
les.save_current_level()
unreal.log("gola_view done")
