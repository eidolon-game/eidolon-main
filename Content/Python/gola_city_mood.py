import unreal
# Soglia al crepuscolo: sole basso e arancio, lanterne calde ma sobrie, nebbia grigio-azzurra, esposizione fissa.
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
n = {"pl": 0, "sun": 0, "sky": 0, "fog": 0, "ppv": 0}
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.PointLight):
        c = a.get_component_by_class(unreal.PointLightComponent); c.set_intensity(900); c.set_editor_property("attenuation_radius", 1000); c.set_light_color(unreal.LinearColor(1.0, 0.7, 0.4, 1)); n["pl"] += 1
    elif isinstance(a, unreal.DirectionalLight):
        a.set_actor_rotation(unreal.Rotator(0.0, -9.0, 200.0), False)
        c = a.get_component_by_class(unreal.DirectionalLightComponent); c.set_intensity(4.0); c.set_light_color(unreal.LinearColor(1.0, 0.55, 0.3, 1)); n["sun"] += 1
    elif isinstance(a, unreal.SkyLight):
        c = a.get_component_by_class(unreal.SkyLightComponent); c.set_intensity(0.6); c.set_light_color(unreal.LinearColor(0.6, 0.7, 1.0, 1)); n["sky"] += 1
    elif isinstance(a, unreal.ExponentialHeightFog):
        c = a.get_component_by_class(unreal.ExponentialHeightFogComponent); c.set_editor_property("fog_density", 0.012); c.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.35, 0.3, 0.3, 1)); c.set_editor_property("start_distance", 800); n["fog"] += 1
if not [a for a in eas.get_all_level_actors() if isinstance(a, unreal.ExponentialHeightFog)]:
    f = eas.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0)); c = f.get_component_by_class(unreal.ExponentialHeightFogComponent)
    c.set_editor_property("fog_density", 0.012); c.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.35, 0.3, 0.3, 1)); c.set_editor_property("start_distance", 800); n["fog"] += 1
ppvs = [a for a in eas.get_all_level_actors() if isinstance(a, unreal.PostProcessVolume)] or [eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))]
for ppv in ppvs:
    ppv.set_editor_property("unbound", True); ppv.set_editor_property("priority", 10.0)
    s = ppv.get_editor_property("settings")
    s.set_editor_property("override_auto_exposure_method", True); s.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
    s.set_editor_property("override_auto_exposure_bias", True); s.set_editor_property("auto_exposure_bias", 1.2)
    s.set_editor_property("override_color_saturation", True); s.set_editor_property("color_saturation", unreal.Vector4(0.8, 0.8, 0.85, 1.0))
    s.set_editor_property("override_vignette_intensity", True); s.set_editor_property("vignette_intensity", 0.5)
    ppv.set_editor_property("settings", s); n["ppv"] += 1
# camera a livello strada, verso l'argano
unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(-1500, -1900, 190), unreal.Rotator(0.0, 4.0, 50.0))
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.log("city mood done %s" % n)
