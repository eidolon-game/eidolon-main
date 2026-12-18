import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.DirectionalLight):
        a.set_actor_rotation(unreal.Rotator(0, -45, 35), False)   # Rotator(roll, pitch, yaw)
        c = a.get_component_by_class(unreal.DirectionalLightComponent); c.set_intensity(6.0); c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_editor_property("atmosphere_sun_light", True)
    if isinstance(a, unreal.SkyLight):
        c = a.get_component_by_class(unreal.SkyLightComponent); c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_editor_property("real_time_capture", True); c.set_intensity(1.5)
    if isinstance(a, unreal.PostProcessVolume):
        s = a.get_editor_property("settings"); s.set_editor_property("override_auto_exposure_min_brightness", True); s.set_editor_property("auto_exposure_min_brightness", 1.0); s.set_editor_property("override_auto_exposure_max_brightness", True); s.set_editor_property("auto_exposure_max_brightness", 1.0); a.set_editor_property("settings", s)
unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(0, -7500, 4200), unreal.Rotator(0, -28, 90))
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.log("gola_light done")
