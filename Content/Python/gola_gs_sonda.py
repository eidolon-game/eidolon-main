import unreal
def log(*a): unreal.log_warning(" ".join(str(x) for x in ("GSSONDA",) + a))
for cls in ("GeometryScript_Primitives", "GeometryScript_MeshDeformers", "GeometryScript_Normals", "GeometryScript_UVs", "GeometryScript_AssetUtils", "GeometryScript_MeshSubdivide", "GeometryScript_MeshModeling", "GeometryScript_Remeshing"):
    c = getattr(unreal, cls, None)
    log(cls, "MANCA" if c is None else ", ".join(n for n in dir(c) if not n.startswith("_") and n[0].islower())[:1500])
for st in ("GeometryScriptPerlinNoiseOptions", "GeometryScriptPerlinNoiseLayerOptions", "GeometryScriptCreateNewStaticMeshAssetOptions", "GeometryScriptPrimitiveOptions", "GeometryScriptCalculateNormalsOptions", "GeometryScriptSplitNormalsOptions"):
    s = getattr(unreal, st, None)
    log(st, "MANCA" if s is None else ", ".join(n for n in dir(s()) if not n.startswith("_"))[:600])
try:
    m = unreal.DynamicMesh(); log("DynamicMesh() ok", m)
except Exception as e:
    log("DynamicMesh() errore", e)
