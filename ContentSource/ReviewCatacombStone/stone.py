"""Tileable bedding, broken scales and inclusions for the Catacombs stone set.

Distances in the height field are mm. The three maps share one 512-square tile.
"""
from io import BytesIO

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates


def encode(rgb, fmt):
    out = BytesIO()
    data = np.clip(np.rint(rgb), 0, 255).astype(np.uint8)
    options = dict(quality=93, subsampling=0) if fmt == 'JPEG' else dict(compress_level=9)
    Image.fromarray(data).save(out, fmt, **options)
    return out.getvalue()


def ramp(field, start, end):
    t = np.clip((field-start)/(end-start), 0, 1)
    return t*t*(3-2*t)


def maps():
    n = 512
    rng = np.random.default_rng(194205)
    v, u = np.indices((n, n), dtype=float)/n

    def noise(w, h=None, x=u, y=v):
        h = h or w
        a = rng.normal(size=(h, w))
        m = map_coordinates(a, [y*h, x*w], order=3, mode='grid-wrap')
        return (m-m.mean())/m.std()

    def soften(a, sigma):
        return gaussian_filter(a, sigma, mode='wrap')

    # Displace the rock bed at several scales, independently of the joints.
    x = u + .035*noise(5) + .008*noise(17) + .003*noise(48) + .001*noise(133)
    y = v + .016*noise(4) + .006*noise(11) + .002*noise(41) + .0009*noise(123)
    mass = noise(5, 7, x, y)
    bed = noise(6, 19, x, y) + .42*noise(17, 47, x, y)
    split = noise(10, 15, x, y) + .35*noise(31, 55, x, y) + .16*noise(95, 104, x, y)
    cleft = ramp(split, -.69, -.42)
    ledge = ramp(bed+.24*split, .55, .69)
    flake = noise(46, 81, x, y) + .56*noise(165, 189, x, y)
    chips = ramp(flake + .5*split, -1.0, -1.72)
    fine = noise(278, 354)
    sand = rng.normal(size=(n, n))
    pores = ramp(.82*fine + .65*sand + .31*noise(66), 1.1, 2.55)
    # Partial mineral seams. The mask breaks up the vein before it forms a loop.
    seam = np.exp(-((bed-.53)/.093)**2)*ramp(mass-.43*flake, .06, 1.08)
    grit = noise(138, 178, x, y)
    crust = ramp(noise(9, 12, x, y) + .51*flake + .3*fine, 1.12, 2.22)
    iron = ramp(noise(8, 13, x, y) + .3*split + .24*grit, .53, 1.97)
    grain = noise(87, 98)
    rough = .65 + .35*ramp(.5*bed - mass + .29*flake, -1, 1)
    height = (1.95*mass + .96*bed + .81*split + 2.52*cleft + 1.68*ledge
              + rough*(.43*flake - 1.36*chips + .38*grit + .41*grain + .34*fine)
              + .27*sand - 2.55*pores + .47*crust - .85*seam)
    # Discontinuous sheets along bedding planes, occasional deeper detached edges.
    shear = noise(21, 93, x, y) + .37*noise(81, 173, x, y)
    fault = ramp(shear, -.72, -.4)*ramp(-bed + .27*grit, -.54, .93)
    seams = np.exp(-((split + .37*bed)/.118)**2)*ramp(.56 - mass, .2, 1.11)
    # A few long fractures follow softer layers. Their shoulders catch the light.
    xf = u + .013*noise(5) + .003*noise(18)
    yf = v + .012*noise(5) + .003*noise(13) + .0018*noise(29) + .0009*noise(109)
    bedding = noise(4, 13, xf, yf) + .19*noise(11, 23, x, y) + .035*grit
    broken = ramp(noise(9, 17, x, y) - .4*bed + .16*grit, -.62, .83)
    crack = np.exp(-(bedding/.104)**2)*broken
    rim = np.exp(-((bedding-.19)/.17)**2)*broken
    height = soften(.79*height + 1.02*fault - 1.12*seams - 3.45*crack + .9*rim, .28)
    # Top to bottom image rows run against tangent-space Y in a glTF normal map.
    def slope(axis):
        return (np.roll(height, -1, axis) - np.roll(height, 1, axis))/(2*2.27)
    normal = np.stack((-slope(1), slope(0), np.ones_like(v)), axis=-1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    cavity = np.minimum(height-soften(height, 3.1), 0)
    tone = (201 + 7.2*mass + 3.7*bed + 3*split + 4*grain + 3.5*grit + 2.1*sand
            + 3.2*flake + 9*(cleft-.69) + 7*(ledge-.3) - 11*chips - 38*pores
            + 5.7*cavity + 15*crust + 33*seam - 22*seams + 10*fault - 61*crack + 23*rim)
    warm = 9*iron + 3.7*noise(5, 9, x, y) - 2*mass
    colour = np.stack((tone+warm, tone-.15*warm, tone-1.69*warm-4*crust), axis=-1)
    micro = np.clip(177 + 18*noise(7, 9, x, y) + 7*grain + 6*flake
                    + 9*chips + 12*pores + 12*crust - 16*ledge - 14*mass, 102, 231)
    packed = np.stack((np.full_like(v, 255), micro, np.zeros_like(v)), axis=-1)
    return (encode(colour, 'JPEG'), encode(127.5*(1+normal), 'PNG'), encode(packed, 'PNG'))
