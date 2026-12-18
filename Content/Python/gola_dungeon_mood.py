import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
n = {"pl": 0, "fog": 0, "sky": 0, "sun": 0, "ppv": 0}
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.PointLight):
        c = a.get_component_by_class(unreal.PointLightComponent); c.set_intensity(2500); c.set_editor_property("attenuation_radius", 1400); c.set_light_color(unreal.LinearColor(1.0, 0.62, 0.3, 1)); n["pl"] += 1
    elif isinstance(a, unreal.ExponentialHeightFog):
        c = a.get_component_by_class(unreal.ExponentialHeightFogComponent); c.set_editor_property("fog_density", 0.02); c.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.01, 0.01, 0.012, 1)); c.set_editor_property("start_distance", 300); n["fog"] += 1
    elif isinstance(a, unreal.SkyLight):
        a.get_component_by_class(unreal.SkyLightComponent).set_intensity(0.03); n["sky"] += 1
    elif isinstance(a, unreal.DirectionalLight):
        a.get_component_by_class(unreal.DirectionalLightComponent).set_intensity(0.0); n["sun"] += 1
    elif isinstance(a, unreal.SkyAtmosphere) or isinstance(a, unreal.VolumetricCloud):
        a.set_actor_hidden_in_game(True); a.set_editor_property("hidden", True)
ppvs = [a for a in eas.get_all_level_actors() if isinstance(a, unreal.PostProcessVolume)]
if not ppvs:
    ppvs = [eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))]
for ppv in ppvs:
    ppv.set_editor_property("unbound", True); ppv.set_editor_property("priority", 10.0)
    s = ppv.get_editor_property("settings")
    s.set_editor_property("override_auto_exposure_method", True); s.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
    s.set_editor_property("override_auto_exposure_bias", True); s.set_editor_property("auto_exposure_bias", 3.0)
    s.set_editor_property("override_auto_exposure_min_brightness", True); s.set_editor_property("auto_exposure_min_brightness", 0.6)
    s.set_editor_property("override_auto_exposure_max_brightness", True); s.set_editor_property("auto_exposure_max_brightness", 0.6)
    s.set_editor_property("override_color_saturation", True); s.set_editor_property("color_saturation", unreal.Vector4(0.7, 0.7, 0.75, 1.0))
    s.set_editor_property("override_vignette_intensity", True); s.set_editor_property("vignette_intensity", 0.7)
    ppv.set_editor_property("settings", s); n["ppv"] += 1
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.log("mood done %s" % n)
