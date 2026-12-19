"""Verifica indipendente dei dati binari del GLB. Solo libreria standard."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import hypot, isfinite
from pathlib import Path
import struct
import zlib


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def sub(a,b):
    return tuple(i-j for i,j in zip(a,b))


def cross(a,b):
    x,y,z = a
    u,v,w = b
    return y*w-z*v,z*u-x*w,x*v-y*u


def dot(a,b):
    return sum(i*j for i,j in zip(a,b))


def png_pixels(data):
    require(data[:8]==b"\x89PNG\r\n\x1a\n","Firma PNG")
    pix = bytearray()
    p = 8
    while p < len(data):
        size, tag = struct.unpack_from(">I4s",data,p)
        part = data[p+8:p+8+size]
        crc, = struct.unpack_from(">I",data,p+8+size)
        require(crc==zlib.crc32(tag+part),"CRC PNG")
        p += 12+size
        if tag==b"IHDR":
            w,h,depth,kind,cm,fm,interlace = struct.unpack(">IIBBBBB",part)
            require((depth,kind,cm,fm,interlace)==(8,2,0,0,0),"Formato PNG")
        elif tag==b"IDAT":
            pix.extend(part)
        elif tag==b"IEND":
            break
    raw = zlib.decompress(pix)
    require(p==len(data) and tag==b"IEND" and len(raw)==h*(3*w+1),"Lunghezza PNG")
    require(not any(raw[::3*w+1]),"Filtro PNG inatteso")
    return w,h,b"".join(raw[i+1:i+w*3+1] for i in range(0,len(raw),w*3+1))


def unpack(path):
    data = path.read_bytes()
    magic,rev,length,size,kind = struct.unpack_from("<4sIII4s",data)
    require((magic,rev,length,kind)==(b"glTF",2,len(data),b"JSON") and size%4==0,"Intestazione")
    doc = json.loads(data[20:20+size])
    n,kind = struct.unpack_from("<I4s",data,20+size)
    blob = data[28+size:]
    require(kind==b"BIN\0" and len(blob)==n and doc['buffers']==[{'byteLength':n}],"Blocco BIN")
    require(doc['asset']['version']=='2.0' and len(doc['nodes'])==len(doc['meshes'])==1,"Una sola mesh")
    require(doc['nodes']==[{'mesh':0,'name':'CullaCenere'}] and doc['scenes'][doc['scene']]['nodes']==[0],"Trasformazione")
    def view(i):
        item=doc['bufferViews'][i]
        p,q=item['byteOffset'],item['byteLength']
        require(item['buffer']==0 and p%4==0 and 0<=p<p+q<=n,"BufferView")
        return blob[p:p+q]

    def rows(i,typ):
        a=doc['accessors'][i]
        fmt,ct={'VEC3':('<3f',5126),'VEC2':('<2f',5126),'SCALAR':('<H',5123)}[typ]
        require(a['type']==typ and a['componentType']==ct,"Tipo accessore")
        vals=list(struct.iter_unpack(fmt,view(a['bufferView'])))
        require(len(vals)==a['count'] and all(isfinite(x) for v in vals for x in v),"Dati accessore")
        if "min" in a:
            require(a['min']==list(map(min,zip(*vals))) and a['max']==list(map(max,zip(*vals))),"Limiti")
        return vals

    images=[]
    for im in doc['images']:
        require("uri" not in im and im["mimeType"]=="image/png","Texture esterna")
        images.append(png_pixels(view(im["bufferView"])))
    require(len(images)==2 and doc["textures"]==[{"source":0},{"source":1}],"Mappe rovere")
    batches=[]
    for prim in doc['meshes'][0]['primitives']:
        attrs=prim['attributes']
        pos=rows(attrs['POSITION'],'VEC3')
        norm=rows(attrs['NORMAL'],'VEC3')
        uv=rows(attrs['TEXCOORD_0'],'VEC2')
        idx=[v[0] for v in rows(prim['indices'],'SCALAR')]
        require(prim['mode']==4 and len(pos)==len(norm)==len(uv) and len(idx)%3==0,"Triangoli")
        require(set(idx)==set(range(len(pos))) and all(abs(hypot(*v)-1)<1e-5 for v in norm),"Indici o normali")
        material=doc['materials'][prim['material']]
        pbr=material['pbrMetallicRoughness']
        require(all(0<=v<=1 for v in [*pbr['baseColorFactor'],pbr['roughnessFactor'],pbr['metallicFactor']]),"Valori PBR")
        if prim["material"]<2:
            require(pbr["baseColorTexture"]["index"]==0 and pbr["metallicRoughnessTexture"]["index"]==1,"Mappe PBR")
        batches.append((pos,norm,uv,idx,material))
    require(len(batches)==len(doc['materials'])==5,"Materiali")
    return batches,images


def inspect(path):
    batches,images=unpack(path)
    stats={}
    vertices=[]
    for pos,norm,uv,idx,mat in batches:
        vertices.extend(pos)
        edges=Counter()
        connected=defaultdict(set)
        volumes=defaultdict(float)
        for k in range(0,len(idx),3):
            ia,ib,ic=idx[k:k+3]
            a,b,c=pos[ia],pos[ib],pos[ic]
            face=cross(sub(b,a),sub(c,a))
            require(hypot(*face)>1e-12,"Faccia degenere")
            require(all(dot(face,norm[i])>0 for i in (ia,ib,ic)),"Normale invertita")
            (u,v),(s,t)=sub(uv[ib],uv[ia]),sub(uv[ic],uv[ia])
            require(abs(u*t-v*s)>1e-13,"UV collassata")
            for p,q in ((a,b),(b,c),(c,a)):
                edges[p,q]+=1
                connected[p].add(q)
            volumes[a]+=dot(a,cross(b,c))/6
        require(all(n==1 and edges[q,p]==1 for (p,q),n in edges.items()),"Spigoli aperti o duplicati")
        count=0
        while connected:
            todo=[next(iter(connected))]
            vol=0.
            while todo:
                p=todo.pop()
                if p in connected:
                    todo.extend(connected.pop(p))
                    vol+=volumes[p]
            require(vol>1e-12,"Componente con volume non positivo")
            count+=1
        stats[mat['name']]={"vertici":len(pos),"triangoli":len(idx)//3,"solidi":count}
    lo,hi=[list(map(op,zip(*vertices))) for op in (min,max)]
    require(all(abs(a-b)<1e-6 for a,b in zip(lo+hi,[-.45,0,-.30,.45,.50,.30])),"Ingombro o perno errato")
    footprint=set((round(x,4),round(z,4)) for x,y,z in vertices if abs(y)<1e-7)
    require(all(any(x*s>.32 and z*t>.01 for x,z in footprint) for s in (-1,1) for t in (-1,1)),"Appoggio pattini")
    require(not any(abs(x)<.33 and abs(z)<.115 and y>.17 for x,y,z in vertices),"Vano sopra il fondo")
    return dict(esito="OK",file=path.name,byte=path.stat().st_size,sha256=sha256(path.read_bytes()).hexdigest(),
                assi_glb="X lunghezza, Y altezza, Z larghezza",min_m=[round(x,6) for x in lo],
                max_m=[round(x,6) for x in hi],appoggi_distinti=len(footprint),materiali=stats,
                totali={k:sum(item[k] for item in stats.values()) for k in ["vertici","triangoli","solidi"]},
                png_incorporati=[[w,h] for w,h,_ in images],controlli=["GLB, accessori e indici",
                "CRC PNG, UV, materiali PBR", "normali, aree, bordi chiusi e volumi positivi per componente",
                "ingombro, quattro quadranti di appoggio, nessun vertice nel vano centrale sopra 17 cm"])


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('glb',type=Path)
    cli.add_argument('--esito',type=Path)
    args=cli.parse_args()
    result=json.dumps(inspect(args.glb),indent=2,ensure_ascii=False)
    if args.esito:
        with args.esito.open("x",encoding="utf-8",newline="\n") as out:
            out.write(result+"\n")
    print(result)
