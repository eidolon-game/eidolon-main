"""Le due lame di Cenere. Python 3.10+ standard, senza editor o risorse esterne.

python -B Tools/Blender/lame_cenere.py CARTELLA
Misure costruttive in mm. Nei GLB unita' metriche, Y in alto, presa centrata
in (0,0,0), piatto nel piano XY. Una sola istanza della lama da coppia.
"""
import argparse
import hashlib
import json
from math import atan2, cos, dist, hypot, pi, sin, tau
from pathlib import Path
import random
import struct
import zlib

FERRO, FILO, GOLA, CUOIO, LEGNO, OTTONE = range(6)
# Nome, texture, tinta lineare, scala UV in mm
MATERIALI = (
    ("Ferro_brunito", 0, (.186, .207, .223), 95),
    ("Filo_affilato", 0, (1., 1., 1.), 76),
    ("Incavo_brunito", 0, (.062, .069, .074), 85),
    ("Cuoio_bruno", 1, (1., 1., 1.), 52),
    ("Frassino_scuro", 2, (1., 1., 1.), 74),
    ("Ottone_ossidato", 3, (.85, .84, .81), 25),
)


def png(size, rgb):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag+data))
    scan = b"".join(b"\0" + rgb[i:i+3*size] for i in range(0, len(rgb), 3*size))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(scan, 5)) + chunk(b"IEND", b""))


def superfici():
    """Campi periodici. sRGB per il colore, rugosita' G e metallo B lineari."""
    rng = random.Random(391)
    for k, nome in enumerate(("Acciaio", "Pelle", "Frassino", "Ottone")):
        n = (192, 128, 128, 96)[k]
        colori, mr = bytearray(), bytearray()
        for j in range(n):
            y = tau*j/n
            for i in range(n):
                x = tau*i/n
                grana = rng.uniform(-1, 1)
                macchia = sin(3*x+2*y)+.6*sin(8*y-5*x)+.45*cos(11*x+7*y)
                if k == 0:
                    # Tracce lunghe della mola e graffi fini incrociati
                    graffio = max(0, sin(37*x-4*y+.35*sin(y)))**20
                    v = 7*macchia+4*sin(61*x+y)+6*grana+13*graffio
                    rgb = (198+v, 201+v, 202+v)
                    ruvido, metallo = 98-1.2*v, 237
                elif k == 1:
                    piega = max(0, cos(8*y+5*x+sin(7*x-y)+2*macchia))**8
                    v = 7*macchia+9*grana-14*piega
                    rgb = (95+v, 52+.72*v, 32+.5*v)
                    ruvido, metallo = 164-.8*v, 0
                elif k == 2:
                    vena = 15*x+1.6*sin(y+3*x)+.55*cos(7*x-2*y)
                    v = 8*sin(vena)-20*max(0, cos(vena))**10+6*sin(3*vena)+7*grana
                    rgb = (79+v, 47+.8*v, 30+.52*v)
                    ruvido, metallo = 141-.7*v, 0
                else:
                    ossido = min(1., max(0., macchia+grana*.45-.72))
                    v = 12*grana+8*macchia
                    rgb = (193+v-127*ossido, 141+v-38*ossido, 74+v+19*ossido)
                    ruvido, metallo = 114-v+71*ossido, 218-134*ossido
                colori.extend(min(255, max(0, round(c))) for c in rgb)
                mr.extend((255, round(ruvido), round(metallo)))
        yield nome+"_colore", png(n, colori)
        yield nome+"_MR", png(n, mr)


def differenza(a, b):
    return tuple(i-j for i, j in zip(a, b))


def normale(a, b, c):
    x, y, z = differenza(b, a)
    i, j, k = differenza(c, a)
    r = (y*k-z*j, z*i-x*k, x*j-y*i)
    l = hypot(*r)
    if l < 1e-8:
        raise ValueError("Faccia degenere")
    return tuple(t/l for t in r)


def ovale(n, fase=0):
    return [(cos(fase+i*tau/n), sin(fase+i*tau/n)) for i in range(n)]


OTTAGONO = [(-.72,-1), (.72,-1), (1,-.58), (1,.58),
            (.72,1), (-.72,1), (-1,.58), (-1,-.58)]


class Lama:
    def __init__(self, nome):
        self.nome = nome
        self.lotti = [([], [], [], [], {}) for _ in MATERIALI]

    def faccia(self, mat, punti, uv):
        pos, norm, tex, ind, cache = self.lotti[mat]
        n = normale(*punti)
        for p, st in zip(punti, uv):
            key = p, n, st
            if key not in cache:
                cache[key] = len(pos)
                pos.append(tuple(v*.001 for v in p))
                norm.append(n)
                tex.append(tuple(v/MATERIALI[mat][3] for v in st))
            ind.append(cache[key])

    def solido(self, sezioni, materiali, punta=None):
        """Anelli orientati in XZ lungo +Y o una sua rotazione propria.
        Sviluppo UV perimetrale continuo sul fianco, taglio su una generatrice.
        """
        n = len(sezioni[0])
        if isinstance(materiali, int):
            materiali = [materiali]*n
        campione = sezioni[len(sezioni)//2]
        u = [0.]
        for i in range(n):
            u.append(u[-1]+dist(campione[i], campione[(i+1)%n]))
        v = 0.
        for a, b in zip(sezioni, sezioni[1:]):
            w = v+sum(map(dist, a, b))/n
            for i, mat in enumerate(materiali):
                j = (i+1)%n
                s, t = u[i], u[i+1]
                self.faccia(mat, (a[i], b[i], b[j]), ((s,v), (s,w), (t,w)))
                self.faccia(mat, (a[i], b[j], a[j]), ((s,v), (t,w), (t,v)))
            v = w
        if punta:
            a = sezioni[-1]
            for i, mat in enumerate(materiali):
                s, t = u[i], u[i+1]
                self.faccia(mat, (a[i], punta, a[(i+1)%n]),
                            ((s,v), ((s+t)/2,v+dist(a[i],punta)), (t,v)))
        for fine in range(1 if punta else 2):
            anello = sezioni[-1][::-1] if fine else sezioni[0]
            if punta:
                # Chiusura a strisce del tallone concavo, senza ventaglio sugli incavi
                for i in range(n//2-1):
                    for ids in ((i,i+1,n-2-i), (i,n-2-i,n-1-i)):
                        tri = [anello[k] for k in ids]
                        self.faccia(FERRO, tri, [(x,z) for x,y,z in tri])
                continue
            centro = tuple(sum(col)/n for col in zip(*anello))
            # Proiezione sulla coppia di assi con area maggiore
            asse = max(range(3), key=lambda k: abs(normale(centro, *anello[:2])[k]))
            for i in range(n):
                tri = centro, anello[i], anello[(i+1)%n]
                uv = [tuple(x for k, x in enumerate(p) if k != asse) for p in tri]
                self.faccia(materiali[0], tri, uv)

    def tornio(self, profilo, mat, sagoma=OTTAGONO, inclinazione=0):
        self.solido([[(x*r, y+inclinazione*x, z*d) for x,z in sagoma]
                     for y,r,d in profilo], mat)

    def borchia(self, x, y, r, dietro, davanti, mat, n=10, altezza=1.):
        # Due rivetti o intarsi speculari sul piatto, asse locale Y ruotato su Z.
        for segno in (-1, 1):
            self.solido([[(x+a*r*s, y-segno*b*r*altezza*s, segno*z)
                           for a,b in ovale(n)]
                          for z,s in [(dietro,1.), (davanti,.78)]], mat)

    def presa(self, lunga):
        # Anima ovale con due spalle a vista. Fasce sovrapposte al legno
        # con bordi smussati e taglio obliquo, senza cambiare il centro.
        o = ovale(12, pi/12)
        self.tornio([(-57,15,11), (-52,16,12), (-35,14.4,11.3), (0,14,10.7),
                     (35,14.4,11.3), (52,16,12), (57,15,11)], LEGNO, o)
        for i in range(9):
            c = 10*(i-4)
            r = 15.4+.00056*c*c
            self.tornio([(c+h,r+q,r*.76+q) for h,q in
                         [(-4.86,-1.2), (-3.6,.56), (3.18,.18), (4.86,-1.14)]],
                        CUOIO, o, -3 if lunga else 3)
        for lato in (-1, 1):
            self.tornio([(lato*54+h, r, r*.77) for h,r in
                         [(-3,16),(-1.9,17.4),(1.9,17.4),(3,16)]], FERRO, o)
            self.tornio([(lato*54+h,17.65,13.65) for h in (-.88,.88)], OTTONE, o)
        if lunga:
            prof = [(-94,5,4), (-90,14,9), (-82,19,12), (-76,20,13),
                    (-67,16,11), (-62,14,10), (-56,15,11)]
        else:
            prof = [(-85,8,7), (-81,17,11), (-74,21,13), (-70,21,13),
                    (-64,16,11), (-61,14,10), (-56,15,11)]
        self.tornio(prof, FERRO)
        self.tornio([(-62,15,11),(-60,16,12),(-58.5,15,11)], OTTONE)
        y = -78 if lunga else -72
        self.borchia(0,y,7.8,9,13.8,GOLA,4,1.14)
        self.borchia(0,y,5.5,11,14.3,OTTONE,4,1.12)
        self.borchia(0,y,2.7,13,14.8,FERRO,4,1.15)

    def guardia(self, lunga):
        # Bracci a sezione ottagonale. I tagli trasversali seguono la tangente.
        if lunga:
            linea = [(-69,92,3,3), (-64,89,6,5), (-57,83,6.6,6), (-48,74,5,5),
                     (-35,67,5.8,6), (-18,64,8,8), (0,64,10,10),
                     (20,62,7.8,8), (36,57,6,6), (50,47,5,5),
                     (59,33,5.6,5), (62,18,6.4,5.6), (61,11,3,3)]
        else:
            dx = [(0,64,9.5,9), (19,64,7.5,7), (32,61,5,5),
                  (43,55,4,4), (50,53,6.4,5), (56,51,3.8,3)]
            linea = [(-x,y,r,d) for x,y,r,d in dx[:0:-1]]+dx
        anelli = []
        for i,(x,y,r,d) in enumerate(linea):
            a, b = linea[max(0,i-1)], linea[min(len(linea)-1,i+1)]
            t = atan2(b[1]-a[1], b[0]-a[0])
            anelli.append([(x+u*r*sin(t), y-u*r*cos(t), v*d) for u,v in OTTAGONO])
        self.solido(anelli, FERRO)
        for x,y,r,d in (linea[1], linea[-2]):
            self.borchia(x,y,2.8,d-2,d+.8,OTTONE,8)
        self.tornio([(56,14,11), (60,21,13), (67,21,13), (74,16,10), (77,14,8)], FERRO)
        self.tornio([(73,17.5,10.8), (75,16.5,10.3), (76,15.7,9.6)], OTTONE)
        self.borchia(0,65,10,8,14,GOLA,4,1.)
        self.borchia(0,65,7,10,14.6,OTTONE,4,1.12)
        self.borchia(0,65,4.2,12,15.1,FERRO,4,1.25)
        self.borchia(0,65,1.75,14,15.65,OTTONE,8)
        for x in (-12,12):
            self.borchia(x,64,1.65,11,13.7,OTTONE,8)

    def lama(self, lunga):
        # Dal dorso sinistro verso il filo destro, gli incavi sono modellati
        # su entrambe le facce. L'ultima sezione converge in un solo vertice.
        if lunga:
            meta = [(-1,.50),(-.86,.97),(-.68,1),(-.56,.60),(-.33,.58),
                    (-.23,.91),(.27,.78),(.80,.31),(1,.047)]
            finiture = [FERRO, FERRO, GOLA, GOLA, FERRO, FERRO, FERRO, FILO]
            # quota, centro laterale, semilarghezza, semispessore
            livelli = [(70,0,17,4.2),(85,0,18,4.2),(101,0,18,4),
                       (107,-1,16.8,3.95),(136,-.6,17.5,3.9),
                       (196,5,18,3.65),(280,14,19,3.4),(356,22,20,3.2),
                       (423,28,22,3.1),(475,32,24,3),(514,33,24.5,2.9),
                       (540,31,23,2.8),(562,27,18.5,2.45),
                       (586,18,13,1.9),(604,9,6.4,1.1)]
            punta = (0,616,0)
        else:
            meta = [(-1,.045),(-.71,.56),(-.29,.91),(-.20,.62),
                    (0,1.14),(.20,.62),(.29,.91),(.71,.56),(1,.045)]
            finiture = [FILO, FERRO, GOLA, FERRO, FERRO, GOLA, FERRO, FILO]
            livelli = [(70,0,14,4),(81,0,16,4),(94,0,19,4),(101,0,19,4),
                       (115,0,15,3.8),(142,0,14,3.6),(180,0,16,3.25),
                       (211,0,16.8,3),(240,0,15.4,2.7),(270,0,11,2.2),
                       (301,0,4.2,1.1)]
            punta = (0,315,0)
        sezione = [(x,-z) for x,z in meta] + meta[::-1]
        mats = finiture + [FILO] + finiture[::-1] + [FERRO if lunga else FILO]
        self.solido([[(cx+x*r,y,z*d) for x,z in sezione]
                     for y,cx,r,d in livelli], mats, punta)
        # Sigillo di bottega a losanghe sul forte
        f = 1 if lunga else 0
        self.borchia(f,89,4.5,1.8,4.95,GOLA,4,1.95)
        self.borchia(f,89,3.1,3.3,5.28,OTTONE,4,1.95)
        self.borchia(f,89,1.55,4.7,5.5,FERRO,4,1.85)
        for y,r in [(102,1.9),(109,1.12)]:
            self.borchia(f,y,r,2.8,4.9,OTTONE,4,1.56)

    def costruisci(self, lunga):
        self.presa(lunga)
        self.guardia(lunga)
        self.lama(lunga)
        return self


def glb(lama, immagini):
    dati = bytearray()
    viste, accessi, gruppi, img, mats = [], [], [], [], []

    def aggiungi(raw, target=None):
        vista = dict(buffer=0, byteLength=len(raw), byteOffset=len(dati))
        if target:
            vista["target"] = target
        viste.append(vista)
        dati.extend(raw)
        dati.extend(bytes(-len(dati)%4))
        return len(viste)-1

    def attributo(valori, dim, limiti=False):
        fmt = "<%df" % dim
        raw = b"".join(struct.pack(fmt, *v) for v in valori)
        a = dict(bufferView=aggiungi(raw,34962), componentType=5126,
                 count=len(valori), type="VEC"+str(dim))
        if limiti:
            assi = list(zip(*struct.iter_unpack(fmt, raw)))
            a.update(min=list(map(min, assi)), max=list(map(max, assi)))
        accessi.append(a)
        return len(accessi)-1

    for i, (pos,norm,uv,ind,_) in enumerate(lama.lotti):
        attr = dict(POSITION=attributo(pos,3,True), NORMAL=attributo(norm,3),
                    TEXCOORD_0=attributo(uv,2))
        raw = struct.pack("<%dH"%len(ind), *ind)
        accessi.append(dict(bufferView=aggiungi(raw,34963), componentType=5123,
                            count=len(ind), type="SCALAR"))
        gruppi.append(dict(attributes=attr, indices=len(accessi)-1, material=i, mode=4))
        nome, mappa, tinta, _ = MATERIALI[i]
        pbr = dict(baseColorFactor=[*tinta,1], baseColorTexture=dict(index=2*mappa),
                   metallicRoughnessTexture=dict(index=2*mappa+1),
                   roughnessFactor=(.68 if i == FILO else 1.), metallicFactor=1.)
        mats.append(dict(name=nome, pbrMetallicRoughness=pbr))
    for nome, raw in immagini:
        img.append(dict(name=nome, mimeType="image/png", bufferView=aggiungi(raw)))
    extra = dict(units="m", up="+Y", lengthAxis="+Y", pivot="grip_center",
                 gripCenter=[0,0,0], gripRangeY=[-.051,.051])
    doc = dict(asset=dict(version="2.0", generator="La Gola - lame_cenere.py"),
               scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name=lama.nome,mesh=0)],
               meshes=[dict(name=lama.nome, primitives=gruppi, extras=extra)],
               materials=mats, images=img, textures=[dict(source=i) for i in range(len(img))],
               buffers=[dict(byteLength=len(dati))], bufferViews=viste, accessors=accessi)
    testo = json.dumps(doc, separators=(",",":"), allow_nan=False).encode("ascii")
    testo += b" "*(-len(testo)%4)
    return (struct.pack("<4sIII4s", b"glTF",2,28+len(testo)+len(dati),len(testo),b"JSON")
            + testo + struct.pack("<I4s",len(dati),b"BIN\0") + dati)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destinazione", type=Path)
    cartella = parser.parse_args().destinazione
    immagini = list(superfici())
    risultati = {}
    for nome, lunga in [("PugnaleCenere", False), ("LamaGemellaCenere", True)]:
        modello = Lama(nome).costruisci(lunga)
        raw = glb(modello, immagini)
        file = cartella/(nome+".glb")
        if file.exists() and file.read_bytes() != raw:
            parser.error(f"File diverso presente in {file}. Nessuna sovrascrittura.")
        risultati[file] = raw, sum(len(g[3])//3 for g in modello.lotti)
    cartella.mkdir(parents=True, exist_ok=True)
    for file,(raw,tri) in risultati.items():
        if not file.exists():
            with file.open("xb") as f:
                f.write(raw)
        print(file, tri, "triangoli", len(raw), "byte", hashlib.sha256(raw).hexdigest())


if __name__ == "__main__":
    main()
