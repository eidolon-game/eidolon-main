"""Reproject the paired source without discarding the sword's node offsets."""
import sys
import struct
import json
from pathlib import Path
import numpy as np
W=Path(sys.argv[1]).resolve()
H=Path(__file__).resolve().parent
sys.path[:0]=[str(W),str(H.parent/'UpperBody')]
from motion import skin
import paired
class Rigid:
    def read_bytes(self):
        src=bytearray((W.parent/'Sword.glb').read_bytes())
        n=struct.unpack_from('<I',src,12)[0]
        doc=json.loads(src[20:20+n])
        seen=set()
        for node in doc['nodes']:
            assert not {'scale','matrix','rotation'}&set(node)
            for pr in doc['meshes'][node['mesh']]['primitives']:
                idx=pr['attributes']['POSITION']
                if idx in seen:
                    continue
                seen.add(idx)
                a=doc['accessors'][idx]
                buf=doc['bufferViews'][a['bufferView']]
                view=np.frombuffer(src,'f',count=3*a['count'],offset=28+n+buf.get('byteOffset',0)).reshape(-1,3)
                view+=node.get('translation',[0,0,0])
        return src

quick='--probe' in sys.argv
p=dict(np.load(W/('probe.npz' if quick else 'pair.npz')))
frames=range(109)
if '--compose' not in sys.argv:
    studio=paired.Studio(p['names'])
    studio.mesh(W.parent/'Kael.glb',skin=skin)
    studio.mesh(Rigid(),47)
    floor=np.eye(4)
    floor[2,3]=-.18
    floor[0,3]=-1.
    floor2=floor.copy()
    floor2[0,3]=1.
    studio.mesh(W/"Floor.glb",48)
    studio.mesh(W/"Floor.glb",49)
    for f in ([0,22,30,54,86] if quick else frames):
        idx=list(p['frames']).index(f) if quick else f
        c=p['B'][idx,-1,:3,3]
        cameras=[([-1.42,3.36,1.56],[-.44,0,.98],9/16),(c+[.425,-.325,.165],c,.213)]
        for label in 'AB':
            if quick and label=='A':
                continue
            for j,image in enumerate(studio.render(np.concatenate([p[label][idx],floor[None],floor2[None]]),cameras,c)):
                image.save(W/f'{label}{j}_{f}.png',compress_level=1)
        if f%15==0:
            print(f,flush=True)
if not quick:
    def detail(f,j):
        return next(v for t,v in [(93,'Distacco'),(81,'Rilascio'),(65,'Ritorno'),(48,'Tenuta'),(30,'Sollevamento'),(16,'Chiusura'),(0,'Avvicinamento')] if f>=t)
    paired.publish(H/'proof',frames,'KAEL    /    Valdris 02',['Camera di studio   ·   3,50 m','Mano destra e impugnatura'],['Dita a riposo','Presa articolata'],detail,(12,25,54,86),rate=30)
