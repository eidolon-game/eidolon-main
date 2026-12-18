"""La Gola — crea la mappa di gioco pulita /Game/LaGola/Maps/Gola.
La vecchia mappa Soglia contiene i segnaposto di gola_setup.py (case-cubo, pali) che si sovrappongono alla città
che il GameMode costruisce da solo in BeginPlay: la telecamera finiva dentro un muro.
Qui: solo luce (sole, cielo, atmosfera, nebbia, post-process), GameMode = GolaGameMode, ed è la mappa di avvio.
Esegui dalla console Python dell'editor: exec(open(r'D:/LaGola/Content/Python/gola_mappa.py').read())"""
import unreal
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
PATH = "/Game/LaGola/Maps/Gola"
if unreal.EditorAssetLibrary.does_asset_exist(PATH): LES.load_level(PATH)
else: LES.new_level(PATH)
for a in EAS.get_all_level_actors():   # riparti da vuoto (solo se rilanci lo script)
    if not isinstance(a, unreal.WorldSettings): EAS.destroy_actor(a)

def spawn(cls, loc=(0, 0, 0), rot=(0, 0, 0), label=""):
    a = EAS.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(*rot))
    if label: a.set_actor_label(label)
    return a

sun = spawn(unreal.DirectionalLight, (0, 0, 2000), (0, -38, 35), "Sole")   # roll, pitch, yaw
lc = sun.get_component_by_class(unreal.DirectionalLightComponent)
lc.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
lc.set_editor_property("intensity", 6.0)
lc.set_editor_property("light_color", unreal.Color(255, 228, 196, 255))
try: lc.set_editor_property("atmosphere_sun_light", True)
except Exception: pass
spawn(unreal.SkyAtmosphere, (0, 0, 0), label="Atmosfera")
sky = spawn(unreal.SkyLight, (0, 0, 500), label="LuceCielo")
sc = sky.get_component_by_class(unreal.SkyLightComponent)
sc.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE); sc.set_editor_property("real_time_capture", True); sc.set_editor_property("intensity", 1.0)
fog = spawn(unreal.ExponentialHeightFog, (0, 0, -200), label="Nebbia")
fc = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
fc.set_editor_property("fog_density", 0.025); fc.set_editor_property("fog_height_falloff", 0.35)
try: fc.set_editor_property("volumetric_fog", True)
except Exception: pass
pp = spawn(unreal.PostProcessVolume, (0, 0, 0), label="PostProcess")
pp.set_editor_property("unbound", True)
s = pp.get_editor_property("settings")
for k, v in (("override_vignette_intensity", True), ("vignette_intensity", 0.45), ("override_bloom_intensity", True), ("bloom_intensity", 0.8),
             ("override_auto_exposure_bias", True), ("auto_exposure_bias", 0.3), ("override_film_grain_intensity", True), ("film_grain_intensity", 0.15)):
    try: s.set_editor_property(k, v)
    except Exception: pass
pp.set_editor_property("settings", s)

ws = unreal.EditorLevelLibrary.get_editor_world().get_world_settings()
ws.set_editor_property("default_game_mode", unreal.load_class(None, "/Script/LaGola.GolaGameMode"))
LES.save_current_level()
# mappa di avvio per editor e gioco
gms = unreal.get_default_object(unreal.GameMapsSettings)
try:
    gms.set_editor_property("editor_startup_map", unreal.SoftObjectPath(PATH + ".Gola"))
    gms.set_editor_property("game_default_map", unreal.SoftObjectPath(PATH + ".Gola"))
    gms.save_config()
except Exception as e: unreal.log_warning("mappa di avvio non impostata: %s" % e)
unreal.log_warning("gola_mappa: mappa Gola pronta (solo luci, GameMode GolaGameMode)")
