import unreal
s = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
unreal.log_warning("[MHS] " + str([m for m in dir(s) if "lod" in m.lower()]))
