"""Broken fibres, brushed pigment and a separate strip for rolling contact."""
import bpy
import numpy as np


def textures(folder, painted):
    n = 256 if painted else 512
    rng = np.random.default_rng(229 + int(painted))
    y, x = np.mgrid[:n, :n]/n

    def noise(rows, cols, v=y):
        knots = rng.standard_normal((rows, cols))
        j, k = np.floor(v*rows).astype(int) % rows, np.floor(x*cols).astype(int)
        a, b = np.mod(v*rows, 1.), x*cols-k
        a, b = a*a*(3-2*a), b*b*(3-2*b)
        l = (1-a)*knots[j, k] + a*knots[(j+1) % rows, k]
        r = (1-a)*knots[j, (k+1) % cols] + a*knots[(j+1) % rows, (k+1) % cols]
        return (1-b)*l + b*r

    broad = .6*noise(4, 4) + .3*noise(13, 5)
    fine = rng.normal(size=x.shape)
    if painted:
        # Pigment and brush ridges on intact paint. No general chip mask.
        stroke = noise(141, 8, y+.008*noise(4, 4))
        drag = noise(53, 6)
        value = .814 + .085*broad + .058*drag + .042*stroke + .015*fine
        rgb = value[:, :, None]*(1., .98, .965)
        height = .014*fine + .038*stroke + .022*drag
        rough = .658 + .061*broad + .029*stroke + .024*drag

        # The top strip is sampled only by the cylindrical running surface.
        # Small irregular skips in the paint expose the underlying wood.
        tread = y > .773
        pressure = np.exp(-((y-.876)/.036)**2)
        skips = .48*noise(48, 37) + .36*noise(144, 89) + .17*fine
        rubbed = pressure*np.clip(.23+skips, 0, 1)
        bare = np.clip((rubbed-.49)*4.8, 0, 1)
        coat = value[:, :, None]*(.82, .26, .19)
        wood = (.87+.053*drag+.08*stroke)[:, :, None]*(1., .69, .39)
        pigment = coat + rubbed[:, :, None]*(.07, .14, .053)
        rgb[tread] = (pigment*(1-bare[:, :, None])+wood*bare[:, :, None])[tread]
        rough[tread] -= (.12*rubbed-.09*bare)[tread]
        height[tread] -= (.09*bare)[tread]
    else:
        # Local longitudinal bundles vary independently in length and density.
        # A shallow deviation of the fibres replaces periodic growth bands.
        v = y + .011*noise(5, 3) + .0032*noise(9, 6) + .0009*noise(23, 12)
        wash = noise(24, 3, v)
        early = noise(57, 5, v)
        fibre = .65*noise(145, 9, v) + .38*noise(283, 31, v)
        streak = np.clip((noise(113, 5, v)-.88)*1.9, 0, 1)
        broken = np.clip(.46+.39*noise(34, 14)+.16*fine, 0, 1)
        late = streak*broken
        pores = np.clip((-fibre+.27*fine-.79)*1.5, 0, 1)
        value = .814 + .054*broad + .041*wash + .031*early + .066*fibre
        value += .012*fine - .144*late - .131*pores
        rgb = value[:, :, None]*(1., .965, .91)
        height = .038*fibre + .012*fine - .053*late - .087*pores
        rough = .555 + .048*broad + .032*wash + .038*fibre + .08*pores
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
