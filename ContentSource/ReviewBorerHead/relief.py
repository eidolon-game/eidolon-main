"""Procedural mineral laminae in the original wrap UV and pigment for the two eyes."""
from io import BytesIO
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates


def smooth(t):
    x = np.clip(t, 0, 1)
    return x*x*(3-2*x)


def mix(a, b, value):
    return a + (np.asarray(b)-a)*value[..., None]


def encode(rgb, fmt='PNG'):
    stream = BytesIO()
    image = Image.fromarray(np.clip(np.rint(rgb), 0, 255).astype(np.uint8))
    options = {'quality': 96, 'subsampling': 0} if fmt == 'JPEG' else {'compress_level': 9}
    image.save(stream, fmt, **options)
    return stream.getvalue()


def mineral(keel):
    # V runs towards the nose. U is the angle around the existing cross sections.
    size = 512 if keel else 1024
    rng = np.random.default_rng(213 if keel else 53)
    v, u = (np.indices((size, size), dtype=float)+.5)/size

    def noise(w, h, a=u, b=v):
        field = rng.standard_normal((h, w))
        return map_coordinates(field, [b*h, a*w], order=3, mode='grid-wrap')

    def band(x, r):
        return np.exp(-(x/r)**2)

    side = (u+.25) % 1 - .5
    rough = noise(48, 32)
    cloud = noise(12, 8)
    grain = noise(size//2, size//3)
    grit = rng.standard_normal((size, size))
    d = abs(side)+.007*noise(17, 8)+.0015*rough
    scrape = u+.009*noise(21, 4)+.002*rough
    run = noise(size//3, 11, scrape)
    scratch = smooth((noise(size//2, 13, scrape)-1.02)/1.5)*smooth(.58+.8*cloud)
    # Discontinuous bedding and spalls. Break the layers before the undercut.
    split = .019*noise(15, 9)+.005*rough+.0017*grain
    strata = v-.31*d+split
    stripe = noise(8, size//5, u, strata)
    flake = smooth((noise(71, 39)+.4*grain-.67)*1.8)
    pit = smooth((noise(size//4, size//4)+.56*grit-1.3)*1.63)
    wear = smooth(.5+.27*run+.17*grain+.29*cloud)
    if keel:
        # Weathered siderite with a lighter cutting edge, darker iron-rich seams.
        bright = (.24+.76*wear)*smooth((.175-d)*11)
        tip = smooth((v-.57)*2.7)
        color = mix(np.array([37., 26., 19.]), (116, 77, 43), bright)
        color = mix(color, (153, 113, 72), tip*(.24+.5*wear))
        color = mix(color, (172, 141, 96), .58*scratch+.17*flake)
        height = .14*run+.065*rough+.046*grain+.027*grit+.053*stripe
        gloss = 173-31*bright-27*tip
        beds = [(.19, .23), (.48, -.17), (.74, .27)]
    else:
        # Dense dark shale along the flanks. Warm chips interrupt the cold core.
        top = smooth((.31-d)*8)*smooth((v-.06)*4.5)
        color = mix(np.array([24., 19., 19.]), (31, 33, 34), top)
        color = mix(color, (71, 46, 27), .42*flake*smooth(.36+.49*cloud))
        color = mix(color, (81, 69, 58), scratch*(.22+.58*v))
        height = .056*run+.047*rough+.051*grain+.024*grit+.054*stripe
        gloss = 192-18*top-17*wear
        beds = [(.134, -.21), (.307, -.44), (.527, -.62), (.742, -.48), (.863, -.28)]
    color *= (1+.09*cloud+.064*rough+.053*stripe+.048*grain+.041*grit)[..., None]
    for index, (start, slope) in enumerate(beds):
        offset = .016*noise(9, 5) + .004*noise(45, 23) + .0011*grain
        line = v-start-slope*d-offset
        strength = smooth((.43-d)*8)*smooth((v-.03)*13)
        strength *= .36+.64*smooth(.46+.49*noise(15, 14)+.25*rough)
        if keel:
            strength *= .62
        groove = strength*band(line, .008)
        lip = strength*band(line-.022, .017)*(.56+.44*wear)
        chip = strength*band(line-.013, .005)*(.35+.65*wear)
        color = mix(color, (11, 7, 6), .9*groove)
        color = mix(color, (96, 59, 34) if not keel else (146, 108, 70), lip*.73)
        color = mix(color, (149, 106, 64), chip*.66)
        height += .78*lip-.83*groove+.14*chip
        gloss += 39*groove-38*lip-30*chip
    if not keel:
        # A strip from the underside is reused for the upturned orbital lip.
        line = u-.757+.0014*rough+.0008*grain
        rim = band(line,.009)*(.32+.54*wear)*smooth((v-.17)*8)*smooth((.8-v)*7)
        color = mix(color, (94, 67, 42), rim)
        height += .26*rim
        gloss -= 24*rim
    # Fine axial polishing marks stop short of the root. No emissive channel.
    height -= .19*pit+.19*scratch+.083*flake
    color *= (1-.46*pit)[..., None]
    gloss += 11*rough+10*grain+7*grit+36*pit-21*scratch
    dh, dw = np.gradient(gaussian_filter(height, .62, mode='wrap'))
    normal = np.stack([-dw*2.55, dh*2.55, np.ones_like(dw)], axis=-1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    packed = np.stack([np.full_like(gloss, 255), gloss, np.zeros_like(gloss)], axis=-1)
    return encode(127.5*(normal+1)), encode(color, 'JPEG'), encode(packed)


def pigment():
    y, x = (np.indices((64, 128), dtype=float)+.5)
    a, b = (x-68)/25, (y-32)/14
    radius = np.hypot(a, b)
    rng = np.random.default_rng(97)
    fleck = map_coordinates(rng.normal(size=(10, 76)),
                            [radius*4, np.arctan2(a, b)*76/(2*np.pi)], mode='grid-wrap')
    iris = np.array([175., 82., 18.])*(1+.093*fleck[..., None])
    iris = mix(iris, (227, 141, 33), smooth(1.3-radius)*.8)
    iris = mix(iris, (54, 20, 6), smooth((radius-.82)*1.23))
    iris = mix(iris, (19, 7, 5), smooth((1-np.hypot(a/.165, b/.59))*6))
    return encode(iris)
