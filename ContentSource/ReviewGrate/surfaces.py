"""Hammered iron and cast bronze. No external maps. Tile in the long axis of each piece."""
import bpy
import numpy as np


def paint(folder, bronze):
    n = 256 if bronze else 512
    rng = np.random.default_rng(4703 if bronze else 4704)
    y, x = np.mgrid[:n, :n]/n

    def noise(h, w):
        a = rng.standard_normal((h, w))
        i, j = (y*h).astype(int), (x*w).astype(int)
        u, v = x*w-j, y*h-i
        u, v = u*u*(3-2*u), v*v*(3-2*v)
        row = (1-u)*a[i, j]+u*a[i, (j+1) % w]
        nxt = (1-u)*a[(i+1) % h, j]+u*a[(i+1) % h, (j+1) % w]
        return (1-v)*row+v*nxt

    wash = .68*noise(4, 4)+.32*noise(10, 6)
    blows = noise(23, 18)
    scale = noise(57, 45)
    drag = noise(n//2, 9)
    grit = rng.normal(size=x.shape)
    pits = np.clip(.46*scale + .22*grit + .33*wash - .85, 0, 1)
    tarnish = np.clip(.56*wash + .29*blows + .19*scale + .1*grit - .3, 0, 1)
    value = 1 + .075*wash + .063*blows + .039*scale + .029*drag + .019*grit
    if bronze:
        clean, oxide = (.89, .644, .345), (.232, .364, .313)
        tarnish *= .79
        rough = .449 + .047*wash + .042*blows + .023*drag
    else:
        clean, oxide = (.345, .382, .429), (.29, .24, .21)
        rough = .548 + .057*wash + .039*blows + .031*drag
    base = value[:, :, None]*clean
    base += tarnish[:, :, None]*(oxide-base)
    base *= (1-.48*pits[:, :, None])
    relief = .095*blows+.032*scale+.019*drag+.009*grit-.108*pits
    du, dv = (np.roll(relief, -1, i)-np.roll(relief, 1, i) for i in (1, 0))
    normal = np.stack((-du, -dv, np.ones_like(du)), axis=2)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    rough = np.clip(rough + .22*tarnish + .15*pits, .28, .9)
    metal = np.clip(.89 - .73*tarnish - .36*pits, .05, .92)
    mr = np.stack((np.ones_like(metal), rough, metal), axis=2)
    maps = []
    for role, values in [('BaseColor', base), ('Normal', normal*.5+.5), ('MR', mr)]:
        name = ('Bronze_' if bronze else 'Iron_') + role
        image = bpy.data.images.new(name, width=n, height=n, alpha=False)
        image.colorspace_settings.name = 'sRGB' if role == 'BaseColor' else 'Non-Color'
        rgba = np.ones((n, n, 4), np.float32)
        rgba[:, :, :3] = np.clip(values, 0, 1)
        image.pixels.foreach_set(rgba.ravel())
        image.filepath_raw = str(folder / (name+'.png'))
        image.file_format = 'PNG'
        image.save()
        image.pack()
        maps.append(image)
    return maps


def assign(mat, folder, bronze):
    nodes = mat.node_tree.nodes
    nodes.clear()
    connect = mat.node_tree.links.new
    shader = nodes.new('ShaderNodeBsdfPrincipled')
    connect(shader.outputs[0], nodes.new('ShaderNodeOutputMaterial').inputs['Surface'])
    textures = []
    for image in paint(folder, bronze):
        tex = nodes.new('ShaderNodeTexImage')
        tex.image = image
        textures.append(tex.outputs['Color'])
    colour, normal, mr = textures
    connect(colour, shader.inputs['Base Color'])
    bump = nodes.new('ShaderNodeNormalMap')
    connect(normal, bump.inputs['Color'])
    connect(bump.outputs[0], shader.inputs['Normal'])
    separate = nodes.new('ShaderNodeSeparateColor')
    connect(mr, separate.inputs['Color'])
    connect(separate.outputs['Green'], shader.inputs['Roughness'])
    connect(separate.outputs['Blue'], shader.inputs['Metallic'])
