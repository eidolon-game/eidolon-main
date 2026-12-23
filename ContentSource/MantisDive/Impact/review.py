"""Render both meshes from the reopened study. No game asset is emitted."""
from pathlib import Path
import struct
import io
import json
import sys
import numpy as np
from PIL import Image
W=Path(sys.argv[1]).resolve()
H=Path(__file__).resolve().parent
sys.path.insert(0,str(W))
import paired
p=dict(np.load(W/'pair.npz'))
def mantis(studio):
    # The reviewed creature has rigid triangles. Use the 26-bone vertex map from verify.py.
    data=(W/'Mantis.glb').read_bytes()
    n=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+n])
    buf=memoryview(data)[28+n:]
    def view(k):
        spec=doc['bufferViews'][k]
        i=spec.get('byteOffset',0)
        return buf[i:i+spec['byteLength']]
    def array(k):
        a=doc['accessors'][k]
        return np.frombuffer(view(a['bufferView']),{5126:'f',5121:'B',5123:'H',5125:'I'}[a['componentType']]).reshape(a['count'],-1)
    ctx=studio.ctx
    cursor=0
    for part in doc['meshes'][0]['primitives']:
        attrs=part['attributes']
        pos,norm=[array(attrs[key]) for key in ('POSITION','NORMAL')]
        uv=array(attrs['TEXCOORD_0']) if 'TEXCOORD_0' in attrs else np.zeros((len(pos),2))
        joints=np.zeros((len(pos),4),'f')
        weights=np.zeros_like(joints)
        joints[:,0]=p['groups'][cursor:cursor+len(pos)]
        weights[:,0]=1
        cursor+=len(pos)
        vertices=ctx.buffer(np.column_stack([pos,norm,uv,joints,weights]).astype('f'))
        ix=ctx.buffer(array(part['indices']).astype('i'))
        lit=ctx.vertex_array(studio.lit,[(vertices,'3f 3f 2f 4f 4f','pos','n','uv','j','w')],ix)
        cast=ctx.vertex_array(studio.cast,[(vertices,'3f 20x 4f 4f','pos','j','w')],ix)
        mat=doc['materials'][part['material']]['pbrMetallicRoughness']
        color=np.array(mat.get('baseColorFactor',[1,1,1])[:3],float)
        if 'COLOR_0' in attrs:
            color*=array(attrs['COLOR_0'])[:,:3].mean(0)/255
        tex=studio.white
        if 'baseColorTexture' in mat and 'TEXCOORD_0' in attrs:
            k=doc['textures'][mat['baseColorTexture']['index']]['source']
            im=Image.open(io.BytesIO(view(doc['images'][k]['bufferView']))).convert('RGB')
            tex=ctx.texture(im.size,3,im.tobytes())
            tex.build_mipmaps()
        studio.triangles.append((lit,cast,color.tolist(),tex,None))
    assert cursor==len(p['groups'])
quick='--probe' in sys.argv
frames=range(39,213)
if '--compose' not in sys.argv:
    studio=paired.Studio(p['names'])
    mantis(studio)
    studio.names[:26]=['creature']*26
    studio.mesh(W.parent/'Kael.glb')
    tiles=[]
    for y,z in [(0,1.8),(-1,0),(-3,0),(-5,0)]:
        studio.mesh(W/'Floor.glb',43+len(tiles))
        M=np.eye(4)
        M[:3,3]=[0,y,z-.18]
        tiles.append(M)
    for f in ([45,69,75,79,88,121] if quick else frames):
        v=np.clip((f-57)/16.8,0,1)
        z=1.5+1.05*(1-v)-.48*np.clip((f-75)/9,0,1)
        focus=-.23-3.38*v
        cameras=[([-.45,-7.5,1.56],[-.45,-4,1.19],9/16),
                 ([1.82,focus-1.42,z+.88],[0,focus,z],.394)]
        for label in 'AB':
            if label=="B" and f>126:
                pair=holding
            elif label=="A" or f>=71:
                pair=studio.render(np.concatenate([p[label][f],np.array(tiles)]),cameras,[0,focus,z])
            if f==126 and label=="B":
                holding=pair
            for j,img in enumerate(pair):
                img.save(W/f'{label}{j}_{f}.png',compress_level=1)
        if f%15==0:
            print(f,flush=True)
if not quick:
    def detail(f,j):
        return next(v for t,v in [(209,'Riposo'),(125,'Coda del mancato' if not j else 'Riposo'),(92,'Recupero'),(83,'Appoggi'),(77,'Ritiro'),(74,'Stop XY'),(57,'Picchiata'),(39,'Carico')] if f>=t)
    paired.publish(H/'proof',frames,'MANTIDE    /    Kael',['Camera di studio   ·   3,50 m','Discesa ipotizzata dopo lo stop'],['Coda a vuoto','Recupero in 0,85 s'],detail,(75,80,88,125))
