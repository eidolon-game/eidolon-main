"""A/B of both characters on exactly the same interrupted trajectory."""
from pathlib import Path
import math
import sys
import numpy as np
W=Path(sys.argv[1]).resolve()
H=Path(__file__).resolve().parent
sys.path[:0]=[str(W),str(H.parent/'UpperBody')]
import paired
from motion import skin
p=dict(np.load(W/'pair.npz'))
frames=range(96,169)
quick='--probe' in sys.argv
if '--compose' not in sys.argv:
    studio=paired.Studio(p['names'])
    studio.mesh(W.parent/'Kael.glb',skin=skin)
    studio.mesh(W/'Wall.glb',47)
    studio.mesh(W/'Floor.glb',48)
    studio.mesh(W/'Floor.glb',49)
    front=np.eye(4)
    front[2,3]=-.18
    rear=front.copy()
    front[1,3]=-1.
    rear[1,3]=1.
    for f in ([104,109,119,125,155] if quick else frames):
        idx=f-96
        y=p['path'][idx,1]
        a=math.radians(30)
        d=np.array([math.sin(a),-math.cos(a),0])
        offset=np.array([-.34*math.cos(a),y-.34*math.sin(a),0])
        cameras=[(offset-3.50*d+[0,0,1.56],offset+[0,0,.92],9/16),
                 ([1.81,y+.18,.94],[0,y-.06,.861],.536)]
        for label in 'AB':
            if label=='A' or 102<f<162:
                pair=studio.render(np.concatenate([p[label][idx],p['wall'][None],front[None],rear[None]]),cameras,[0,y,.94])
            for j,img in enumerate(pair):
                img.save(W/f'{label}{j}_{f}.png',compress_level=1)
        if f%15==0:
            print(f,flush=True)
if not quick:
    def detail(f,j):
        state=next(v for t,v in [(162,'Riposo'),(140,'Rientro'),(122,'Destro'),(115,'Sinistro'),(108,'Arresto XY'),(102,'Q'),(96,'Fermo')] if f>=t)
        return (state+'    /    Piano limite   %+.1f mm'%p['AB'[j]+'gap'][f-96]).replace('.',',')
    paired.publish(H/'proof',frames,'KAEL    /    Q e parete',['Camera di studio   ·   3,50 m','Profilo e appoggi'],['Coda libera','Ricezione corta'],detail,(108,114,119,125))
