"""Vetro di miele, cornici di scisto e imposte per le dodici case Cenere.

In officina le aperture guardano -Y. Le fasce U indicano vetro, legno, ferro,
pietra, ottone. Il materiale di gioco usa una sola sezione per ciascun modello.
"""
import argparse
import json
import math
import struct
from pathlib import Path


def unit_normal(a, b, c):
    x, y, z = (j-i for i, j in zip(a, b))
    u, v, w = (j-i for i, j in zip(a, c))
    n = (y*w-z*v, z*u-x*w, x*v-y*u)
    length = math.hypot(*n)
    if length < 1.e-10:
        raise ValueError("Faccia degenerata")
    return tuple(q/length for q in n)


class Piece:
    def __init__(self, name):
        self.name = name
        self.vertices, self.normals, self.uv, self.indices = [], [], [], []

    def face(self, points, group, tex=None):
        first = len(self.vertices)
        n = unit_normal(*points[:3])
        if tex is None:
            tex = ((0.,0.), (1.,0.), (1.,1.), (0.,1.))
        if len(points) != len(tex):
            raise ValueError("Coordinate di superficie incomplete")
        for (x,y,z), (u,v) in zip(points, tex):
            self.vertices.append((x,z,y))
            self.normals.append((n[0],n[2],n[1]))
            self.uv.append((group+.02+.96*u,.02+.96*v))
        for j in range(1,len(points)-1):
            self.indices.extend((first,first+j+1,first+j))

    def ledge(self, x, width, contour, group):
        # Profilo convesso in profondità e altezza, percorso in senso antiorario.
        left = [(x-width*.5,y,z) for y,z in contour]
        right = [(x+width*.5,y,z) for y,z in contour]
        n = len(contour)
        for i in range(n):
            j = (i+1)%n
            self.face([left[i],left[j],right[j],right[i]],group,
                      [(0.,0.),(0.,1.),(1.,1.),(1.,0.)])
        ys, zs = zip(*contour)
        uv = [((y-min(ys))/(max(ys)-min(ys)),(z-min(zs))/(max(zs)-min(zs))) for y,z in contour]
        self.face(left[::-1],group,uv[::-1])
        self.face(right,group,uv)

    def bar(self, x, width, front, back, z1, z2, group):
        self.ledge(x, width, [(front,z1),(back,z1),(back,z2),(front,z2)],group)

    def glb(self):
        blob, views, accessors = bytearray(), [], []

        def push(values, count, kind, fmt):
            while len(blob)%4:
                blob.append(0)
            start = len(blob)
            for row in values:
                blob.extend(struct.pack("<"+fmt, *row))
            views.append({"buffer": 0, "byteOffset": start, "byteLength": len(blob)-start,
                          "target": 34963 if kind=="SCALAR" else 34962})
            accessors.append({"bufferView": len(views)-1, "type": kind, "count": count,
                              "componentType": 5123 if kind=="SCALAR" else 5126})

        push(self.vertices,len(self.vertices),"VEC3","3f")
        accessors[0]["min"] = list(map(min,zip(*self.vertices)))
        accessors[0]["max"] = list(map(max,zip(*self.vertices)))
        push(self.normals,len(self.normals),"VEC3","3f")
        push(self.uv,len(self.uv),"VEC2","2f")
        push(((i,) for i in self.indices),len(self.indices),"SCALAR","H")
        while len(blob)%4:
            blob.append(0)
        primitive = {"attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2}, "indices": 3, "material": 0}
        mat = {"name":"M_"+self.name, "pbrMetallicRoughness":{
            "baseColorFactor":[.163,.111,.063,1.],"metallicFactor":.04,"roughnessFactor":.71}}
        doc = {"asset":{"version":"2.0","generator":"Soglia / Vetro di miele"},
               "buffers":[{"byteLength":len(blob)}], "bufferViews":views, "accessors":accessors,
               "materials":[mat], "meshes":[{"name":"SM_"+self.name, "primitives":[primitive]}],
               "nodes":[{"name":self.name,"mesh":0}], "scenes":[{"nodes":[0]}], "scene":0}
        info = json.dumps(doc, separators=(",",":"), allow_nan=False).encode("utf-8")
        info += b" "*(-len(info)%4)
        return (struct.pack("<4sIII4s",b"glTF",2,28+len(info)+len(blob),len(info),b"JSON")
                + info + struct.pack("<I4s",len(blob),b"BIN\0")+blob)


def window():
    m = Piece("VetroMiele")
    m.face([(-.365,0.,-.57),(.365,0.,-.57),(.365,0.,.57),(-.365,0.,.57)],0)
    # Davanzale sagomato con gocciolatoio e architrave ribassato.
    m.ledge(0., 1.128, [(-.164,-.644),(-.109,-.693),(.162,-.693),
                        (.162,-.548),(-.127,-.556),(-.164,-.584)],3)
    m.ledge(0., 1.064, [(-.102,.575),(-.073,.552),(.147,.552),
                        (.147,.715),(-.053,.715),(-.102,.675)],1)
    # Piattina di ferro sotto l'architrave.
    m.bar(0.,.914,-.117,-.094,.592,.632,2)
    return m


def shutter():
    m = Piece("ImpostaCenere")
    # Due assi asimmetriche separate da uno scuretto, con il dorso unito.
    m.ledge(0., .235, [(-.034,-.576),(-.009,-.61),(.038,-.61),
                       (.038,.61),(-.017,.61),(-.034,.594)],1)
    m.bar(-.005,.006,-.0355,-.032,-.57,.592,2)
    for z in (-.378,.365):
        m.bar(0.,.243,-.048,-.032,z-.034,z+.034,2)
        for x in (-.081,.081):
            # La borchia è appoggiata sulla bandella. Lato nascosto aperto.
            m.face([(x-.013,-.049,z),(x,-.049,z-.014),(x+.013,-.049,z),(x,-.049,z+.014)],4)
    return m


def build(root):
    folder = Path(root)/"OggettiDungeon"/"Cenere"
    folder.mkdir(parents=True, exist_ok=True)
    for mesh in (window(), shutter()):
        output = folder/(mesh.name+".glb")
        blob = mesh.glb()
        if output.exists():
            if output.read_bytes() != blob:
                raise FileExistsError(output)
        else:
            with output.open("xb") as file:
                file.write(blob)
        print(f"{mesh.name} {len(mesh.indices)//3} triangoli {len(blob)} byte")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cartella", type=Path)
    build(parser.parse_args().cartella)
