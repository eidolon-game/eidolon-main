import unreal
E=unreal.EditorAssetLibrary
for p in ("/Game/LaGola/Creatures/Gola_Corpo/SK_Gola_Corpo","/Game/LaGola/Protagonista/SK_PG_Corpo","/Game/LaGola/Protagonista/SK_PG_Veste_Tunica"):
    a=E.load_asset(p); b=a.get_bounds(); unreal.log_warning("[MIS] %s origine %s mezze %s" % (p,b.origin,b.box_extent))
unreal.log_warning("[MIS] normale %s" % E.does_asset_exist("/Engine/EngineMaterials/BaseFlattenNormalMap"))
