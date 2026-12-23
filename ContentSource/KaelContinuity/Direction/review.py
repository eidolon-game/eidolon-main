"""One 90-degree launch. Same applied trajectory for both actions."""
import sys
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
    for x in (-1,1,3):
        studio.mesh(W/'Floor.glb',47+len(stage))
        M=np.eye(4)
        M[:3,3]=[x,0,-.18]
        stage.append(M)
    for f in ([100,102,106,111,118,144] if quick else frames):
        idx=f-96
        x=p['path'][idx,0]
        cameras=[([x-.45,3.5,1.56],[x-.45,0,.93],9/16),
                 ([x+1.65,-1.85,1.17],[x,0,.90],.442)]
        for label in 'AB':
            if label=='A' or 102<=f<114:
                pair=studio.render(np.concatenate([p[label][idx],np.array(stage)]),cameras,[x,0,.94])
            for j,img in enumerate(pair):
                img.save(W/f'{label}{j}_{f}.png',compress_level=1)
        if f%15==0:
            print(f,flush=True)
if not quick:
    def detail(f,j):
        state=next(v for t,v in [(162,'Riposo'),(125,'Recupero'),(115,'Appoggio'),(114,'Raccordo'),(103,'Volo'),(102,'Q'),(96,'Fermo')] if f>=t)
        return (state+'    /    Suola   %+.1f mm'%p['AB'[j]+'foot'][f-96]).replace('.',',')
    paired.publish(H/'proof',frames,'KAEL    /    Schivata',['Camera di studio   ·   3,50 m','Partenza laterale da fermo'],['Taglio diretto','Ingresso in volo'],detail,(102,105,109,115))
