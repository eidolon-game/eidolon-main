"""La Gola, cappella della Fiamma Vigile. Blender in background, misure in metri."""
import json
import sys
from math import cos, sin, tau
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

if not bpy.app.background:
    raise RuntimeError("Usare una sessione Blender dedicata in background")
root = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
out = root / "OggettiDungeon/Cenere"
out.mkdir(exist_ok=True, parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rng = np.random.default_rng(705)
pieces = []
data = {}


def material(name, color, roughness, metal=0, grain=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    bs = tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = roughness
    bs.inputs["Metallic"].default_value = metal
    if grain:
        # Rumore periodico su più scale. Il colore viene incorporato nel GLB.
        size = 512
        img = bpy.data.images.new("T_Gola_" + name, size, size, alpha=False)
        rgba = np.ones((size, size, 4), dtype=np.float32)
        v = np.zeros((size, size))
        for n in (4, 8, 32, 128, 512):
            grid = rng.normal(size=(n, n))
            t = np.arange(size) * n / size
            ix = t.astype(int)
            f = t - ix
            a = grid[:, ix] * (1-f) + grid[:, (ix+1) % n] * f
            v += (a[ix] * (1-f[:, None]) + a[(ix+1) % n] * f[:, None]) * .45
        rgba[:, :, :3] = np.clip(np.array(color)**(1/2.2) * (1+v[:, :, None]*grain), 0, 1)
        img.pixels.foreach_set(rgba.ravel())
        img.pack()
        tex = tree.nodes.new("ShaderNodeTexImage")
        tex.image = img
        tree.links.new(tex.outputs["Color"], bs.inputs["Base Color"])
    return mat


stone = material("Scisto", (.16, .15, .14), .89, grain=.23)
oak = material("RovereBruciato", (.089, .040, .019), .78, grain=.23)
iron = material("FerroBrunito", (.055, .052, .049), .44, .68, .15)
brass = material("OttoneAntico", (.52, .26, .07), .38, .72, .15)
cloth = material("DrappoVinaccia", (.145, .012, .014), .91, grain=.14)
wax = material("Sego", (.76, .58, .34), .65)
wick = material("Stoppino", (.016, .009, .004), .95)


def mesh(mat, verts, faces, bevel=0):
    geo = bpy.data.meshes.new(mat.name)
    geo.from_pydata(verts, [], faces)
    geo.update()
    obj = bpy.data.objects.new(mat.name, geo)
    scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    if bevel:
        bpy.context.view_layer.objects.active = obj
        mod = obj.modifiers.new("Smusso", 'BEVEL')
        mod.width, mod.segments = bevel, 1
        bpy.ops.object.modifier_apply(modifier=mod.name)
    pieces.append(obj)


def box(mat, x, y, z, w, d, h, bevel=.004):
    verts = [(x+i*w/2, y+j*d/2, z+k*h/2) for k in (-1, 1)
             for i, j in ((-1,-1), (1,-1), (1,1), (-1,1))]
    mesh(mat, verts, [(3,2,1,0), (4,5,6,7)] +
         [(i, (i+1)%4, (i+1)%4+4, i+4) for i in range(4)], bevel)


def turned(mat, x, y, profile, n=12, melt=False):
    verts, faces = [], []
    for k, (z, r) in enumerate(profile):
        for i in range(n):
            angle = tau*i/n
            dz = .008*sin(3*angle)+.003*cos(5*angle) if melt and k == 2 else 0
            verts.append((x+r*cos(angle), y+r*sin(angle), z+dz))
            if k:
                a = (k-1)*n+i
                b = (k-1)*n+(i+1)%n
                faces.append((a, b, b+n, a+n))
    mesh(mat, verts, faces + [tuple(reversed(range(n))), tuple(range(len(verts)-n, len(verts)))])


def band(mat, path, width, depth, y):
    # Nastro pieno nel piano verticale, per i bracci del lume e il ricamo.
    p = [Vector(v) for v in path]
    verts, faces = [], []
    for i, pt in enumerate(p):
        direction = (p[min(i+1, len(p)-1)] - p[max(i-1, 0)]).normalized()
        across = Vector((-direction.y, direction.x)) * width/2
        for sign, side in ((1,-1), (-1,-1), (-1,1), (1,1)):
            a = pt + sign * across
            verts.append((a.x, y+side*depth/2, a.y))
        if i:
            for j in range(4):
                a, b = 4*(i-1)+j, 4*(i-1)+(j+1)%4
                faces.append((a,b,b+4,a+4))
    end = len(verts)-4
    mesh(mat, verts, faces + [(3,2,1,0), tuple(range(end, end+4))])


def candle(x, y, base, height):
    z = base + height
    turned(wax, x, y, [(base,.041), (base+.013,.039), (z-.017,.038),
                        (z-.028,.026), (z-.031,.009)], 20, True)
    turned(wick, x, y, [(z-.032,.0035), (z,.0025)], 7)
    for i, length in enumerate((.042,.074,.028,.096,.050,.033,.066)):
        angle = i*2.39
        low = z-.019-length
        turned(wax, x+.037*cos(angle), y+.037*sin(angle),
               [(low,.003), (low+.008,.006), (z-.031,.005), (z-.023,.004)], 7)


def export(name, height):
    bpy.ops.object.select_all(action='DESELECT')
    for o in pieces:
        o.select_set(True)
    bpy.context.view_layer.objects.active = pieces[0]
    bpy.ops.object.join()
    pieces.clear()
    obj = bpy.context.object
    obj.name = obj.data.name = name
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.uv.cube_project(cube_size=.65, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    file = out / (name + ".glb")
    bpy.ops.export_scene.gltf(filepath=str(file), export_format='GLB', use_selection=True,
                              export_yup=True, export_animations=False, export_cameras=False)
    # Verifica il file esportato in una scena pulita, compresi scala e materiali.
    bpy.ops.object.delete()
    bpy.ops.import_scene.gltf(filepath=str(file))
    obj, = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    geo = obj.data
    geo.calc_loop_triangles()
    size = list(obj.dimensions)
    bottom = min((obj.matrix_world @ v.co).z for v in geo.vertices)
    if (abs(size[2]-height) > .0001 or abs(bottom) > .0001 or
            not geo.uv_layers or not geo.materials or len(geo.loop_triangles) > 6000 or
            any(t.area <= 1e-12 for t in geo.loop_triangles)):
        raise ValueError(f"{name} non valido, dimensioni {size}, base {bottom}")
    data[name] = dict(cm=[round(v*100, 2) for v in size], triangoli=len(geo.loop_triangles),
                      materiali=[m.name for m in geo.materials])
    print(name, data[name], flush=True)
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()


def altar():
    for z, w, d, h in ((.055,1.56,.84,.11), (.15,1.45,.76,.08),
                        (.86,1.46,.75,.10), (1.025,1.68,.90,.15)):
        box(stone, 0,0,z,w,d,h,.023)
    box(iron, 0,0,.93,1.54,.8,.04)
    box(oak, 0,0,.50,1.29,.62,.64,.015)
    for side in (-1, 1):
        for x in (-.58,-.40,.40,.58):
            box(oak, x,side*.327,.50,.126,.055,.62,.009)
        for z in (.24,.77):
            box(iron, 0,side*.36,z,1.36,.026,.069)
            for x in (-.59,-.41,.41,.59):
                box(brass, x,side*.375,z,.03,.012,.03)
        box(cloth, 0,side*.404,.587,.52,.021,.735,.005)
        for x in (-.233,.233):
            box(brass, x,side*.416,.588,.012,.006,.725,.001)
        for j in range(-3,4):
            box(brass, j*.065,side*.405,.193,.026,.022,.066,.003)
        # Sigillo della Fiamma Vigile, sette raggi per i Sette Ceri.
        for j in range(-3,4):
            a = j*.45
            band(brass, [(r*sin(a),.585+r*cos(a)) for r in (.19,.223)], .013,.008,side*.418)
        band(brass, [(-.14,.55),(0,.39),(.14,.55)],.018,.01,side*.418)
        band(brass, [(0,.47),(-.076,.55),(-.04,.63),(-.056,.71),(.043,.63),
                     (.068,.55),(0,.47)],.024,.012,side*.419)
        band(brass, [(0,.47),(.01,.54),(-.01,.60)],.021,.01,side*.419)
    export("AltareCenere", 1.10)


def lamp():
    turned(iron,0,0,[(0,.215),(.035,.215),(.067,.17),(.08,.14),(.16,.095),
                     (.21,.044),(.98,.032),(1.05,.072),(1.13,.043),(1.43,.026)], 12)
    for z, r in ((.04,.20),(.20,.063),(.31,.05),(.94,.05),(1.055,.078),(1.39,.05)):
        turned(brass,0,0,[(z-.016,r*.81),(z-.012,r),(z+.012,r),(z+.016,r*.81)])
    for side in (-1,1):
        band(iron, [(side*x,z) for x,z in [(0,.97),(.105,1.045),(.212,1.093),
             (.288,1.16),(.30,1.23),(.293,1.29)]], .031,.038,0)
        band(brass, [(side*x,z) for x,z in [(.01,1.28),(.064,1.19),(.115,1.15),
             (.17,1.164),(.202,1.205),(.19,1.242),(.155,1.247),(.145,1.22)]],.018,.023,0)
    for x,z,h in ((-.294,1.28,.197),(0,1.43,.27),(.294,1.28,.23)):
        turned(iron,x,0,[(z-.03,.03),(z,.066),(z+.046,.11),(z+.056,.11)])
        turned(brass,x,0,[(z+.042,.109),(z+.055,.113)])
        candle(x,0,z+.05,h)
    export("LumeCenere", 1.75)


def preview():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    view = bpy.context.scene
    view.render.engine = 'CYCLES'
    view.cycles.samples = 8
    view.cycles.use_denoising = True
    view.cycles.max_bounces = 3
    view.render.resolution_x, view.render.resolution_y = 1200, 800
    view.render.resolution_percentage = 100
    view.render.image_settings.file_format = 'PNG'
    view.world = bpy.data.worlds.new("Vespro")
    view.world.color = (.095, .115, .165)

    def place(name, pos):
        bpy.ops.import_scene.gltf(filepath=str(out / (name + ".glb")))
        bpy.context.object.location = pos

    place("AltareCenere", (-.41, 0, 0))
    place("LumeCenere", (.99, .22, 0))
    for x, y in ((-.95,.09),(-.83,-.06),(.15,.13)):
        place("CeroCenere", (x,y,1.10))
    bpy.ops.mesh.primitive_plane_add(size=200)
    bpy.context.object.data.materials.append(material("Suolo", (.024,.022,.021), .83))

    def aim(obj, point):
        obj.rotation_euler = (Vector(point)-obj.location).to_track_quat('-Z','Y').to_euler()

    for pos, power, color, size in (((-2,-2,3.8),440,(1,.76,.53),2),
                                    ((1.2,1.5,2.7),580,(1,.64,.34),1.6),
                                    ((1,-3,1.6),175,(.62,.76,1),2.6)):
        bpy.ops.object.light_add(type='AREA', location=pos)
        light = bpy.context.object
        light.data.energy, light.data.color, light.data.size = power, color, size
        aim(light, (0,0,.8))
    bpy.ops.object.camera_add(location=(2.65,-7,3.1))
    view.camera = bpy.context.object
    view.camera.data.type = 'ORTHO'
    view.camera.data.ortho_scale = 3.48
    aim(view.camera, (0,0,.816))
    view.render.filepath = str(root / "Cappella.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    # Ogni esportazione riparte senza altro contenuto in scena.
    altar()
    lamp()
    candle(0,0,0,.235)
    export("CeroCenere", .235)
    (root / "cappella.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    if "--anteprima" in sys.argv:
        preview()
