"""(21 nov) LOD da fogliame per un albero Poly Haven: si tolgono CARD intere a caso (isole di facce di aghi/rami), non si semplifica la geometria
(le card separate non si possono ridurre: la semplificazione si fermava a 94 mila triangoli). Tronco: decimate.
Uso: blender -b --python albero_lod.py -- <in.glb> <out_prefisso> 0.3 0.1 0.03   -> <out_prefisso>_LOD1.glb ..."""
import bpy, bmesh, sys, random
a = sys.argv[sys.argv.index("--") + 1:]
SRC, OUT, FRAZ = a[0], a[1], [float(x) for x in a[2:]] or [0.3, 0.1, 0.03]
for li, fr in enumerate(FRAZ, start=1):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=SRC)
    random.seed(1234 + li)
    for o in [x for x in bpy.context.scene.objects if x.type == 'MESH']:
        me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        foglia = {i for i, m in enumerate(me.materials) if m and any(k in m.name.lower() for k in ("twig", "leaf", "needle", "dead_branch"))}
        visti = set(); togli = []
        for f in bm.faces:
            if f.index in visti or f.material_index not in foglia: continue
            isola = []; pila = [f]; visti.add(f.index)
            while pila:
                g = pila.pop(); isola.append(g)
                for e in g.edges:
                    for h in e.link_faces:
                        if h.index not in visti and h.material_index == g.material_index: visti.add(h.index); pila.append(h)
            if random.random() > fr: togli.extend(isola)
        bmesh.ops.delete(bm, geom=list(set(togli)), context='FACES')
        bm.to_mesh(me); bm.free()
        # tronco e corteccia: semplificati
        dec = o.modifiers.new("dec", 'DECIMATE'); dec.ratio = max(0.05, fr * 1.5); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="dec")
        print("LOD", li, o.name, "triangoli", sum(len(p.vertices) - 2 for p in me.polygons))
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath="%s_LOD%d.glb" % (OUT, li), export_format='GLB', use_selection=True)
print("FATTO")
