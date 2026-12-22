"""Tileable grain and chipped enamel derived from deterministic scalar fields."""
import bpy
import numpy as np


def textures(folder, painted):
    n = 256 if painted else 512
    rng = np.random.default_rng(229 + int(painted))
    y, x = np.mgrid[:n, :n]/n

    def noise(rows, cols):
        knots = rng.standard_normal((rows, cols))
        j, k = np.floor(y*rows).astype(int), np.floor(x*cols).astype(int)
        a, b = y*rows-j, x*cols-k
        a, b = a*a*(3-2*a), b*b*(3-2*b)
        l = (1-a)*knots[j, k] + a*knots[(j+1) % rows, k]
        r = (1-a)*knots[j, (k+1) % cols] + a*knots[(j+1) % rows, (k+1) % cols]
        return (1-b)*l + b*r

    broad = .6*noise(4, 4) + .3*noise(13, 5)
    fine = rng.normal(size=x.shape)
    if painted:
        grit = noise(86, 91)
        worn = np.clip((.53*grit + .32*noise(27, 39) + .36*broad + .19*fine - .89)*2.8, 0, 1)
        value = .84 + .11*broad + .054*grit + .027*fine
        rgb = np.repeat(value[:, :, None], 3, axis=2)
        rgb += worn[:, :, None] * (-.26, -.19, -.15)
        height = .029*fine + .057*grit - .26*worn
        rough = .393 + .085*broad + .034*grit + .29*worn
    else:
        # Long fibres, pores and a meandering band of denser latewood.
        phase = 32*y + .75*noise(4, 3) + .22*noise(8, 4) + .06*noise(16, 10)
        band = (.5 + .5*np.cos(phase*2*np.pi))**7
        fibre = .46*noise(179, 6) + .20*noise(368, 39)
        pores = np.clip(-fibre + .28*fine - .73, 0, 1)
        value = .81 + .103*broad + .126*fibre - .19*band - .26*pores + .023*fine
        rgb = value[:, :, None]*(1, .974, .925)
        height = .075*fibre + .022*fine - .136*band - .15*pores
        rough = .551 + .068*broad + .08*band + .074*fibre
    dx, dy = [np.roll(height, -1, k) - np.roll(height, 1, k) for k in (1, 0)]
    normal = np.stack((-dx, -dy, np.ones_like(height)), axis=2)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    mr = np.stack((np.ones_like(rough), np.clip(rough, .26, .86), np.zeros_like(rough)), axis=2)
    result = []
    for i, (role, pixels) in enumerate(zip(('BaseColor', 'Normal', 'MR'), (rgb, normal*.5+.5, mr))):
        name = ('Enamel_' if painted else 'Grain_') + role
        image = bpy.data.images.new(name, width=n, height=n, alpha=False)
        image.colorspace_settings.name = 'Non-Color' if i else 'sRGB'
        buf = np.ones((n, n, 4), dtype=np.float32)
        buf[:, :, :3] = np.clip(pixels, 0, 1)
        image.pixels.foreach_set(buf.ravel())
        image.filepath_raw = str(folder / (name + '.png'))
        image.file_format = 'PNG'
        image.save()
        image.pack()
        result.append(image)
    return result


def finish(mat, images):
    mat.use_nodes = True
    nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
    nodes.clear()
    shader = nodes.new('ShaderNodeBsdfPrincipled')
    output = nodes.new('ShaderNodeOutputMaterial')
    output.location = (480, 0)
    link(shader.outputs[0], output.inputs[0])
    base, normal, mr = [nodes.new('ShaderNodeTexImage') for _ in images]
    for i, tex in enumerate((base, normal, mr)):
        tex.image = images[i]
        tex.location = (-820, 240-i*370)
    bump = nodes.new('ShaderNodeNormalMap')
    bump.location = (-360, -130)
    split = nodes.new('ShaderNodeSeparateColor')
    split.location = (-360, -540)
    link(base.outputs[0], shader.inputs['Base Color'])
    link(normal.outputs[0], bump.inputs['Color'])
    link(bump.outputs[0], shader.inputs['Normal'])
    link(mr.outputs[0], split.inputs['Color'])
    link(split.outputs['Green'], shader.inputs['Roughness'])
    link(split.outputs['Blue'], shader.inputs['Metallic'])
