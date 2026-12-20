"""Inventario locale di soli FBX binari generati da Tools/Blender/weapons.py.
Controlla il volume rispetto alla presa nominale. La posa in mano va vista in gioco.
"""
from pathlib import Path
import struct
import math
import re
import zlib
import hashlib

def geometria(path):
    data = path.read_bytes()
    if not data.startswith(b"Kaydara FBX Binary  \0\x1a\0"):
        raise ValueError(f"{path.name}: FBX binario richiesto")
    version, = struct.unpack_from("<I", data, 23)
    spec = struct.Struct("<QQQB" if version >= 7500 else "<IIIB")
    def nodes(start, limit):
        while start + spec.size <= limit:
            end, count, size, n = spec.unpack_from(data, start)
            if not end:
                return
            pos = start + spec.size
            name = data[pos:pos+n]
            pos += n
            if end > limit or pos+size > end:
                raise ValueError("Nodo FBX incompleto")
            if name in (b"Geometry", b"Model", b"Material", b"Vertices", b"P", b"PolygonVertexIndex"):
                yield name, data[pos:pos+size]
            if name in (b"Objects", b"Geometry", b"Model", b"GlobalSettings", b"Properties70"):
                yield from nodes(pos+size, end)
            start = end
    return list(nodes(27, len(data)))

def array_values(raw):
    n, compressed, length = struct.unpack_from("<III", raw, 1)
    if n > 3000000 or compressed not in (0, 1) or length != len(raw)-13:
        raise ValueError("Tabella FBX non valida")
    values = raw[13:]
    fmt = {b"d":"d", b"i":"i", b"f":"f"}[raw[:1]]
    if compressed:
        values = zlib.decompressobj().decompress(values, n*struct.calcsize(fmt)+1)
    return struct.unpack("<"+str(n)+fmt,values)

def vettore(nodes, key, default):
    prefix = b"S"+struct.pack("<I", len(key))+key+b"S"
    for tag, raw in nodes:
        if tag == b"P" and raw.startswith(prefix):
            return tuple(struct.unpack_from("<d", raw, j)[0] for j in (-26,-17,-8))
    return default

def esamina(path):
    nodes = geometria(path)
    def righe(tag):
        return [v for k, v in nodes if k == tag]
    def verifica(condizione, motivo):
        if not condizione:
            raise ValueError(f"{path.name}: {motivo}")
    def numero(key, tipo):
        prefix = b"S"+struct.pack("<I", len(key))+key+b"S"
        raw, = [v for v in righe(b"P") if v.startswith(prefix)]
        return struct.unpack_from("<"+tipo,raw,len(raw)-struct.calcsize(tipo))[0]
    verifica(numero(b"UpAxis","i")==2 and numero(b"UpAxisSign","i")==1 and
             numero(b"UnitScaleFactor","d")==100.0, "unità o asse inattesi")
    modello, = righe(b"Model")
    verifica(path.stem.encode("ascii")+b"\0\x01Model" in modello, "nome del modello non corrispondente")
    verifica(len(righe(b"Geometry"))==1 and len(righe(b"Material"))>0, "geometria o materiali mancanti")
    tx,ty,tz = vettore(nodes,b"Lcl Translation",(0,0,0))
    rx,ry,rz = vettore(nodes,b"Lcl Rotation",(0,0,0))
    verifica(max(abs(tx),abs(ty),abs(rx),abs(ry),abs(abs(rz)-180))<0.001 and math.isfinite(tz),
             "trasformazione diversa dal generatore")
    verifica(vettore(nodes,b"Lcl Scaling",(1,1,1)) == (1,1,1), "scala locale inattesa")
    vertici = array_values(righe(b"Vertices")[0])
    indici = array_values(righe(b"PolygonVertexIndex")[0])
    verifica(len(vertici)>=9 and not len(vertici)%3 and all(map(math.isfinite,vertici)), "vertici non validi")
    verifica(indici and indici[-1]<0 and all(0 <= (i if i>=0 else ~i) < len(vertici)//3 for i in indici),
             "indici non validi")
    z = vertici[2::3]
    basso,alto = round(100*(min(z)+tz),3),round(100*(max(z)+tz),3)
    verifica(-90 < basso < -2 and 15 < alto < 180, "origine dell'impugnatura fuori volume")
    verifica(all(min(vertici[i::3])<=0<=max(vertici[i::3]) for i in (0,1)), "presa disassata")
    return dict(nome=path.stem, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                z_cm=[basso,alto], spostamento_cm=round(tz*100,3), materiali=len(righe(b"Material")),
                vertici=len(vertici)//3, facce=sum(i<0 for i in indici))


def catalogo(progetto):
    testo=(progetto/"Source/LaGola/GolaWeapons.cpp").read_text(encoding="utf-8-sig")
    nomi=re.findall(r'DB\.Add\(W\(TEXT\("([^"]+)"\)', testo)
    chiavi={"SM_W_"+re.sub("['’]","",nome.replace(" ","_")) for nome in nomi}
    generatore=(progetto/"Tools/Blender/weapons.py").read_text(encoding="utf-8-sig")
    sorgenti={"SM_W_"+s for s in re.findall(r"^def S_(\w+)\(",generatore,re.M)}
    if len(chiavi)!=31 or len(nomi)!=31 or sorgenti!=chiavi|{"SM_W_Scudo"}:
        raise ValueError("Il catalogo delle armi e il generatore non concordano")
    return sorted(sorgenti)


def piano(progetto, cartella, contenuti):
    righe=[]
    for nome in catalogo(progetto):
        riga=esamina(cartella/(nome+".fbx"))
        pacchetto=contenuti/"LaGola/Weapons"/(nome+".uasset")
        if pacchetto.exists():
            with pacchetto.open("rb") as f:
                if f.read(4)!=bytes.fromhex("c1832a9e"):
                    raise ValueError(f"{nome}: intestazione pacchetto non valida")
        riga["presente"]=pacchetto.exists()
        righe.append(riga)
    if len({r["sha256"] for r in righe})!=len(righe):
        raise ValueError("Sorgenti FBX duplicati")
    return righe


if __name__=="__main__":
    import argparse
    import json
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cartella",type=Path,help="Content_Raw/Weapons degli originali")
    parser.add_argument("contenuti",type=Path,help="Content della copia di verifica")
    args=parser.parse_args()
    print(json.dumps(piano(Path(__file__).resolve().parents[1],args.cartella,args.contenuti),indent=2))
