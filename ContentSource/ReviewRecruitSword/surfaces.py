"""Original, tileable PBR maps. Linear inputs, sRGB albedo, tangent +Y, G rough/B metal."""
import bpy
import numpy as np


def field(rng, n, rows, columns):
    """Periodic, smooth value noise with independent scales along the two axes."""
    knots = rng.normal(size=(rows, columns))
    y, x = np.indices((n, n)) * np.array([rows/n, columns/n])[:, None, None]
    i, j = y.astype(int), x.astype(int)
    a, b = y-i, x-j
    a, b = a*a*(3-2*a), b*b*(3-2*b)
    left = (1-a)*knots[i, j] + a*knots[(i+1) % rows, j]
    right = (1-a)*knots[i, (j+1) % columns] + a*knots[(i+1) % rows, (j+1) % columns]
    return (1-b)*left + b*right


def maps(kind):
    n = 512
    rng = np.random.default_rng(814 + kind)

    def noise(y, x):
        return field(rng, n, y, x)

    body = .55*noise(4, 5) + .28*noise(10, 13) + .17*noise(25, 30)
    grain = rng.normal(size=(n, n))
    fleck = noise(135, 123)
    pits = np.clip(.45*body + .42*fleck + .12*grain - .48, 0, 1)
    if kind < 2:
        # Drawn steel changes grain along the length, without baking a highlight.
        streaks = noise(5, 193)*.5 + noise(25, 84)*.3 + .2*noise(63, 317)
        nicks = np.clip(noise(7, 290) - 1.65, 0, 1)
        tint = (.155, .205, .255) if kind == 0 else (.65, .71, .76)
        value = 1 + .21*body + .09*streaks - .22*pits + .12*nicks
        rgb = value[:, :, None]*tint
        height = .052*streaks + .020*grain - .14*pits - .12*nicks
        rough = (.535 if kind == 0 else .375) + .085*body + .044*streaks + .15*pits
        metal = .91 - .21*pits
    elif kind == 2:
        # Mottled bronze, darker and less metallic in oxidised patches.
        oxide = np.clip(-.95*body + .19*fleck + .18*noise(60, 67) - .55, 0, 1)
        abrasion = np.clip(noise(184, 9) - 1.8, 0, 1)
        value = 1 + .28*body + .055*grain + .22*abrasion - .65*pits
        rgb = (value*(1-oxide))[:, :, None]*(.32, .195, .085) + oxide[:, :, None]*(.035, .092, .081)
        height = .030*grain + .18*body - .38*pits - .09*abrasion + .062*fleck
        rough = .42 - .094*body + .22*oxide + .17*pits - .12*abrasion
        metal = .80 - .60*oxide - .28*pits
        # Small non-canonical workshop test stamp, cut into the patina.
        y, x = np.indices((n, n))
        x = abs(((x+.5)/n - .47)*160)
        y = ((y+.5)/n - .78)*160
        def line(ax, ay, bx, by):
            dx, dy = bx-ax, by-ay
            t = np.clip(((x-ax)*dx + (y-ay)*dy)/(dx*dx+dy*dy), 0, 1)
            return np.hypot(x-ax-t*dx, y-ay-t*dy)
        dist = np.minimum.reduce([line(0, -6.5, 6.4, 2.8), line(6.4, 2.8, 10.1, 2.8),
                                  line(0, -1.5, 2.45, 2.4), line(2.45, 2.4, 0, 6.1)])
        cut = np.clip((1.06-dist-.10*fleck)/.63, 0, 1)
        lip = np.exp(-((dist-1.08)/.37)**2)
        rgb *= (1 - .84*cut + .59*lip)[:, :, None]
        height += -.85*cut + .14*lip
        rough += .17*cut - .12*lip
    else:
        # Broken, compressed hide grain with pale creases.
        crease = np.exp(-14*(noise(55, 39) + .24*fleck)**2)
        value = 1 + .32*body + .14*fleck + .09*grain - .38*pits + .13*crease
        rgb = value[:, :, None]*(.185, .052, .019)
        height = .116*fleck + .048*grain - .25*crease - .26*pits
        rough = .65 - .087*body + .073*crease + .08*fleck
        metal = np.zeros_like(rough)
    dx, dy = [np.roll(height, -1, k) - np.roll(height, 1, k) for k in (1, 0)]
    normal = np.stack((-dx, -dy, np.ones_like(dx)), axis=2)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    mr = np.stack((np.ones_like(metal), np.clip(rough, .21, .94), metal), axis=2)
    return rgb, .5 + .5*normal, mr


def finish(mat, kind, directory):
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    nodes.clear()
    shader = nodes.new('ShaderNodeBsdfPrincipled')
    output = nodes.new('ShaderNodeOutputMaterial')
    output.location = (480, 0)
    link(shader.outputs[0], output.inputs[0])
    textures = []
    for i, (suffix, values) in enumerate(zip(('BaseColor', 'Normal', 'MR'), maps(kind))):
        name = mat.name + '_' + suffix
        image = bpy.data.images.new(name, width=512, height=512, alpha=False)
        image.colorspace_settings.name = 'Non-Color' if i else 'sRGB'
        buf = np.ones((512, 512, 4), dtype=np.float32)
        buf[:, :, :3] = np.clip(values, 0, 1)
        image.pixels.foreach_set(buf.ravel())
        image.filepath_raw = str(directory / (name + '.png'))
        image.file_format = 'PNG'
        image.save()
        image.pack()
        tex = nodes.new('ShaderNodeTexImage')
        tex.image = image
        tex.location = (-820, 240-i*370)
        textures.append(tex.outputs[0])
    bump = nodes.new('ShaderNodeNormalMap')
    bump.location = (-360, -130)
    split = nodes.new('ShaderNodeSeparateColor')
    split.location = (-360, -540)
    link(textures[0], shader.inputs['Base Color'])
    link(textures[1], bump.inputs['Color'])
    link(bump.outputs[0], shader.inputs['Normal'])
    link(textures[2], split.inputs['Color'])
    link(split.outputs['Green'], shader.inputs['Roughness'])
    link(split.outputs['Blue'], shader.inputs['Metallic'])
