"""Parametric MortarLeech study. Supply the published R28D GLB and a new filename."""
import io
import sys
from copy import deepcopy
from pathlib import Path

import numpy as np
from PIL import Image

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Studio/Tools/scripts/review_visual"))
from leech_rig import arr, blob, check, load, save, SPINE

PIN = "8af56d47a8f41a92d46ea12cca4cf5e9a2339179c546656a65e63b0ed11e0610"
BAND = "Filament vulnerability band"
TAU = np.pi * 2


def unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12)


def ramp(x, low, high):
    q = np.clip((x-low)/(high-low), 0, 1)
    return q*q*(3-2*q)


def bell(x):
    return np.exp(-x*x)


def mix(a, b, weight):
    return np.asarray(a) + (np.asarray(b)-a)*weight[..., None]


def png(data):
    image = Image.fromarray(np.clip(np.rint(data), 0, 255).astype('uint8'))
    buf = io.BytesIO()
    image.save(buf, format='PNG')
    return buf.getvalue()


def paint(kind, w, h):
    """Coordinates wrap around the shaft. Height slopes use +Y tangent-space normals."""
    y, x = np.indices((h, w), dtype=float)
    u, v = (x+.5)/w, (y+.5)/h
    rng = np.random.default_rng(411+h)
    def noise(cols, rows):
        lattice = rng.normal(size=(rows+1, cols))
        a, b = u*cols, v*rows
        i, j = a.astype(int), b.astype(int)
        f, g = ramp(a-i, 0, 1), ramp(b-j, 0, 1)
        def row(k):
            return lattice[k, i]*(1-f)+lattice[k, (i+1) % cols]*f
        return row(j)*(1-g)+row(j+1)*g
    grain = noise(w//2, h//2)
    haze = noise(9, 8)*.55 + noise(26, 19)*.29 + noise(74, 52)*.16
    hair = noise(w//4, 17)
    a = TAU*u
    if kind == 'Horn':
        t = 1-v
        growth = t+.011*np.sin(3*a+9*t)+.006*haze+.004*hair
        reed = np.sin(12*a+2*np.sin(t*7+a)+.55*haze)
        stria = noise(216, 8)*.57 + hair*.38 + grain*.14
        keratin = ramp(growth, .52, .98)
        ridge = sum(bell((growth-c)/.009) for c in (.21, .258, .30, .56, .587))
        dark = bell((growth-.18)/.047)+.6*bell((growth-.535)/.021)
        rgb = mix([49, 64, 61], [109, 124, 109], ramp(t, .14, .57))
        rgb = mix(rgb, [226, 190, 130], keratin)
        rgb *= (1+.125*haze+.12*stria+.06*reed+.14*ridge-.38*dark)[..., None]
        freckle = ramp(haze+.46*grain+.08*hair, 1.09, 1.52)*(1-keratin)
        rgb = mix(rgb, [194, 149, 95], freckle*.74)
        rgb *= (.66+.34*ramp(t, .07, .21))[..., None]
        height = .54*reed + .17*stria + .45*ridge + .08*grain + .22*freckle
        rough = .40-.09*keratin+.06*haze+.049*stria-.07*ridge
    elif kind == 'Spine':
        t = 1-2*v
        vein = np.sin(21*a+1.6*haze+3*t)+.5*hair
        rgb = mix([53, 32, 29], [191, 145, 78], ramp(t+.09*haze, 0, .66))
        rgb = mix(rgb, [235, 213, 158], ramp(t+.08*haze, .58, .99))
        rgb *= (1+.07*vein+.055*grain+.084*haze-.39*bell((t-.39)/.106))[..., None]
        height = .23*vein+.12*grain+.12*hair
        rough = .32+.05*haze+.04*grain
    else:
        # Atlas with gutters. Tissue uses the lower 3/4, sensory lip the upper 1/4.
        lip = v < .25
        t = np.where(lip, (v-.01)/.23, (v-.26)/.73)
        angle = a+.022*np.sin(4*a+5*t)+.014*haze
        fold = np.sin(18*angle+.9*np.sin(a*7)+.75*t)
        furrow = ((1-fold)*.5)**5
        vessel = bell(np.sin(angle*15+1.9*np.sin(t*6+4*a)+.24*haze)*6)
        small = noise(165, 109)
        edge = bell((t-.52)/.29)
        rgb = mix([48, 24, 31], [135, 62, 49], edge)
        rgb *= (1+.17*haze+.085*hair-.28*furrow-.14*vessel+.05*grain)[..., None]
        height = .57*fold-.45*furrow+.19*vessel+.15*small+.08*grain+.08*hair
        rough = .46-.13*edge+.065*haze+.04*grain+.075*furrow
        wave = t+.038*np.sin(5*a)+.012*haze
        exposed = bell((wave-.47)/.235)
        rim = bell((wave-.39)/.09)
        signal = mix([98, 13, 30], [249, 62, 29], exposed)
        signal = mix(signal, [255, 158, 68], .78*rim)
        rgb[lip] = (signal*(1-.22*furrow-.105*vessel+.08*haze+.045*grain)[..., None])[lip]
        height[lip] = (.23*fold+.32*rim+.05*grain+.07*hair)[lip]
        rough[lip] = (.32-.105*exposed+.025*grain+.04*haze)[lip]
    dy = np.gradient(height, axis=0)
    dx = (np.roll(height, -1, 1)-np.roll(height, 1, 1))*.5
    normal = unit(np.stack([-dx, dy, np.ones_like(dx)], axis=2))
    mr = np.stack([np.ones_like(dx), np.clip(rough, .18, .8), np.zeros_like(dx)], axis=2)
    return png(normal*127.5+127.5), png(rgb), png(255*mr)


def hook(doc, i):
    """One continuous, closed sheath, with shared ring normals at the old two cuts."""
    origin = np.array(doc['nodes'][9+i]['translation']) + SPINE[-1]
    angle = TAU*(i/3+.08)
    radial = np.array([np.cos(angle), 0, -np.sin(angle)])
    up = np.array([0, 1, 0])
    side = np.cross(up, radial)
    # Cubic spine in the original hook's plane, rooted at the R28 hinge.
    a = origin
    b = a + .178*radial + (.212+.018*i)*up
    c = a + .253*radial + (.351+.023*i)*up
    d = a + .102*radial + (.373+.021*i)*up
    n, m = 48, 32
    t, u = np.meshgrid(np.linspace(0, 1, n+1), np.linspace(0, 1, m+1), indexing='ij')
    q = t[..., None]
    center = (1-q)**3*a+3*(1-q)**2*q*b+3*(1-q)*q*q*c+q**3*d
    tangent = unit((1-q)**2*(b-a)+2*(1-q)*q*(c-b)+q*q*(d-c))
    across = np.cross(side, tangent)
    theta = TAU*u
    girth = (.083-.027*t-.052*t**3)
    girth += .007*bell((t-.202)/.05) - .005*bell((t-.296)/.047)
    girth *= 1+.038*np.sin(9*theta+3*t+i)+.023*np.cos(5*theta-8*t+i)
    oval = 1-.36*ramp(t, .3, .97)
    p = center+(girth*np.cos(theta))[..., None]*across+(girth*oval*np.sin(theta))[..., None]*side
    du = np.roll(p[:, :-1], -1, 1)-np.roll(p[:, :-1], 1, 1)
    du = unit(np.concatenate([du, du[:, :1]], axis=1))
    normal = unit(np.cross(du, np.gradient(p, axis=0)))
    pos = list(p.reshape(-1, 3))
    normals = list(normal.reshape(-1, 3))
    tangents = list(du.reshape(-1, 3))
    uv = list(np.stack([u, 1-t], axis=2).reshape(-1, 2))
    tri = []
    for row in range(n):
        for col in range(m):
            j = row*(m+1)+col
            k = j+m+1
            tri.extend([(j, j+1, k), (k, j+1, k+1)])
    for row, sign in ((0, -1), (n, 1)):
        j = len(pos)
        pos.extend(p[row, :-1])
        normals.extend([sign*tangent[row, 0]]*m)
        tangents.extend([across[row, 0]]*m)
        uv.extend([(.5+.13*np.cos(x), (.84 if not row else .16)-sign*.13*np.sin(x))
                   for x in theta[row, :-1]])
        # Radial fans also cover the fluted, locally concave root.
        pos.append(center[row, 0])
        normals.append(sign*tangent[row, 0])
        tangents.append(across[row, 0])
        uv.append((.5, .84 if not row else .16))
        for k in range(m):
            next_index = j+(k+1) % m
            tri.append((j+m, j+k, next_index) if row else (j+m, next_index, j+k))
    attrs = dict(POSITION=pos, NORMAL=normals, TANGENT=np.c_[tangents, -np.ones(len(pos))],
                 TEXCOORD_0=uv, JOINTS_0=np.tile([8+i, 0, 0, 0], (len(pos), 1)),
                 WEIGHTS_0=np.tile([1, 0, 0, 0], (len(pos), 1)))
    return attrs, np.array(tri)


def sculpt_lip(attrs, sl):
    # Deform the ring with a smooth field and transport its normal by inverse transpose.
    p = attrs['POSITION'][sl].astype(float)
    def warp(points):
        center = [-.015, 2.077, .077]
        x, y, z = (points-center).T
        a = np.arctan2(z, x)
        w = (x*x+z*z)/.0027
        r = 1+w*(.035+.05*np.sin(5*a)+.038*np.cos(8*a+.6))
        h = y*(1.145+.11*w*np.cos(5*a)) + w*(.0028*np.sin(3*a)+.0017*np.sin(8*a))
        return np.stack([r*x, h, r*z], axis=1)+center
    delta = np.eye(3)*.00001
    jac = np.stack([(warp(p+d)-warp(p-d))/.00002 for d in delta], axis=2)
    attrs['POSITION'][sl] = warp(p)
    n = attrs['NORMAL'][sl]
    n[:] = unit(np.linalg.solve(jac.transpose(0, 2, 1), n[..., None])[..., 0])
    t = attrs['TANGENT'][sl, :3]
    t[:] = unit((jac@t[..., None])[..., 0])


def tint(name, p):
    """Pigment around attachment zones, computed in bind space to follow deformation."""
    x, y, z = p.T
    r = np.hypot(x, z)
    cloudy = .53*np.sin(44*x+23*y+5*np.sin(z*16))+.3*np.sin(65*z+28*y)+.17*np.cos(118*x-71*y)
    color = np.ones_like(p)
    if name.startswith(('Ground', 'Mineral', 'Adhesion')):
        color = mix([.17, .24, .225], [.91, .79, .59], ramp(r+.019*cloudy, .28, .51))
        color *= (.46+.52*ramp(y, .004, .069)+.105*cloudy)[:, None]
    elif name.startswith('Anchored'):
        color = mix([.85, .67, .48], [.46, .71, .74], ramp(y+.055*cloudy, .07, .42))
        color = mix(color, [.61, .32, .33], ramp(y+.055*cloudy, 1.33, 1.73))
        color *= (.89+.105*cloudy-.39*bell((y-1.625)/.105))[:, None]
    elif name.startswith('Raised'):
        dist = np.hypot(x+.017, z-.045)
        color = mix([.34, .18, .19], [.64, .79, .74], ramp(dist+.009*cloudy, .075, .161))
        color *= (.86+.1*cloudy-.32*ramp(dist, .17, .23))[:, None]
    elif name.startswith('Tension'):
        color = mix([.21, .53, .58], [.69, .66, .55], ramp(y+.055*cloudy, .32, 1.51))
        color *= (.85+.135*cloudy)[:, None]
    elif name.startswith('Upper hook hinge'):
        color *= [.42, .47, .54]
    elif name.startswith('Feeding'):
        color *= [.62, .68, .68]
    return np.clip(color, 0, 1)


def build(src, dst):
    original = load(src, PIN)
    doc = deepcopy(original[0])
    doc['asset'].update(generator="Eidolon / MortarLeech / study 01",
                        copyright="Copyright 2026 EIDOLON project rights holders. All rights reserved.")
    views = [bytes(blob(original, i)) for i in range(len(doc['bufferViews']))]
    def push(data, **meta):
        doc['bufferViews'].append(dict(buffer=0, **meta))
        views.append(data)
        return len(views)-1
    def write(index, values):
        a = doc['accessors'][index]
        data = np.asarray(values, dtype=arr(original, index).dtype)
        views[a['bufferView']] = data.tobytes()
        a['count'] = len(data)
        if 'min' in a:
            a.update(min=data.min(0).tolist(), max=data.max(0).tolist())
    for slot, kind, w, h in [(2, 'Tissue', 1024, 1024), (4, 'Horn', 512, 1024), (5, 'Spine', 256, 512)]:
        mat = doc['materials'][slot]
        mat['pbrMetallicRoughness'].pop('baseColorFactor')
        mat['normalTexture']['scale'] = .85
        for offset, payload in enumerate(paint(kind, w, h)):
            stem = kind+'_'+('Normal', 'BaseColor', 'MR')[offset]
            if slot == 4:
                index = 6+offset
                views[doc['images'][index]['bufferView']] = payload
                doc['images'][index].update(mimeType='image/png', name=stem)
            else:
                index = len(doc['images'])
                doc['images'].append(dict(bufferView=push(payload), mimeType='image/png', name=stem))
            doc['textures'][3*slot+offset]['source'] = index
    for p in doc['meshes'][0]['primitives']:
        slot = p['material']
        if slot == 4:
            pieces, faces, records = [], [], []
            count = 0
            for i in range(3):
                attrs, tri = hook(doc, i)
                records.append(dict(name=f'Upper hook sheath {i+1}', first=count,
                                    count=len(attrs['POSITION']), triangles=len(tri)))
                pieces.append(attrs)
                faces.append(tri+count)
                count += len(attrs['POSITION'])
            p['extras']['source_parts'] = records
            for k, index in p['attributes'].items():
                write(index, np.vstack([part[k] for part in pieces]))
            write(p['indices'], np.vstack(faces).reshape(-1, 1))
            continue
        if slot == 3:
            continue
        attrs = {k: arr(original, index).copy() for k, index in p['attributes'].items()}
        colors = np.ones_like(attrs['POSITION'])
        for record in p['extras']['source_parts']:
            name, start = record['name'], record['first']
            sl = slice(start, start+record['count'])
            if slot == 2:
                v = attrs['TEXCOORD_0'][sl, 1]
                if name == BAND:
                    sculpt_lip(attrs, sl)
                    v[:] = .01+.23*v
                else:
                    v[:] = .26+.73*v
            if name == 'Filament point':
                # The tip UV starts again at the foot of the shaft in R28.
                attrs['TEXCOORD_0'][sl, 1] = .012+.085*attrs['TEXCOORD_0'][sl, 1]
                colors[sl] *= [.97, .94, .88]
            else:
                colors[sl] = tint(name, attrs['POSITION'][sl])
        for k, index in p['attributes'].items():
            write(index, attrs[k])
        p['attributes']['COLOR_0'] = len(doc['accessors'])
        doc['accessors'].append(dict(bufferView=push(colors.astype('<f4').tobytes(), target=34962),
                                     componentType=5126, count=len(colors), type='VEC3'))
    binary = bytearray()
    for view, data in zip(doc['bufferViews'], views, strict=True):
        view.update(byteOffset=len(binary), byteLength=len(data))
        binary.extend(data)
        binary.extend(bytes(-len(data) % 4))
    doc['buffers'][0]['byteLength'] = len(binary)
    return save(dst, doc, binary)


if __name__ == '__main__':
    print(build(*map(Path, sys.argv[1:])))
