"""Visualise the half-turn around the first foot at the original 60 Hz."""
import sys
import math
import numpy as np
from pathlib import Path
H=Path(__file__).resolve().parent
W=Path(sys.argv[1]).resolve()
sys.path[:0]=[str(H.parent/'UpperBody'),str(W)]
from motion import skin
import paired
p=dict(np.load(W/'pair.npz'))
frames=range(96,169)
quick='--probe' in sys.argv
if '--compose' not in sys.argv:
    studio=paired.Studio(p['names'])
    studio.mesh(W.parent/'Kael.glb',skin=skin)
    stage=[]
    for y in (-1,1,3):
        studio.mesh(W/'Floor.glb',47+len(stage))
        M=np.eye(4)
        M[:3,3]=[0,y,-.18]
        stage.append(M)
    for f in ([105,110,115,119,124,138] if quick else frames):
        idx=f-96
        y=p['path'][idx,1]
        centre=min(2.025,y+.28)
        cameras=[([-.45,y+3.5,1.56],[-.45,y,.93],9/16),
                 ([1.42,centre-.575,.78],[0,centre,.39],.367)]
        for label in 'AB':
            if label=='A' or 102<f<162:
                pair=studio.render(np.concatenate([p[label][idx],np.array(stage)]),cameras,[0,y,.94])
            for j,img in enumerate(pair):
                img.save(W/f'{label}{j}_{f}.png',compress_level=1)
        if f%15==0:
            print(f,flush=True)
if not quick:
    def detail(f,j):
        state=next(v for t,v in [(162,'Riposo'),(125,'Destro'),(115,'Sinistro'),(103,'Volo'),(102,'Q'),(96,'Fermo')] if f>=t)
        return state+'    /    Rotazione   %.0f°'%math.degrees(p['yaw'][f-96])
    paired.publish(H/'proof',frames,'KAEL    /    Q a 180°',['Camera di studio   ·   3,50 m','Ricezione sul lastricato'],['Posa frontale','Appoggio orientato'],detail,(114,116,119,122))
