"""Launch before the stop. Same applied trajectory for both actions."""
import sys
import numpy as np
from pathlib import Path
H=Path(__file__).resolve().parent
W=Path(sys.argv[1]).resolve()
sys.path[:0]=[str(H.parent/'UpperBody'),str(W)]
from motion import skin
import paired
p=dict(np.load(W/'pair.npz'))
frames=range(90,169)
quick='--probe' in sys.argv
if '--compose' not in sys.argv:
    studio=paired.Studio(p['names'])
    studio.mesh(W.parent/'Kael.glb',skin=skin)
    stage=[]
    for y in (-3,-1,1):
        studio.mesh(W/'Floor.glb',47+len(stage))
        M=np.eye(4)
        M[:3,3]=[0,y,-.18]
        stage.append(M)
    for f in ([100,102,106,111,118,144] if quick else frames):
        idx=f-90
        y=p['path'][idx,1]
        cameras=[([-.45,y+3.5,1.56],[-.45,y,.93],9/16),
                 ([2.26,y-.47,1.01],[0,y-.06,.88],.433)]
        for label in 'AB':
            if label=='A' or 102<=f<114:
                pair=studio.render(np.concatenate([p[label][idx],np.array(stage)]),cameras,[0,y,.94])
            for j,img in enumerate(pair):
                img.save(W/f'{label}{j}_{f}.png',compress_level=1)
        if f%15==0:
            print(f,flush=True)
if not quick:
    def detail(f,j):
        state=next(v for t,v in [(162,'Riposo'),(125,'Recupero'),(115,'Appoggio'),(114,'Raccordo'),(103,'Volo'),(102,'Q'),(96,'Frenata'),(90,'Corsa')] if f>=t)
        return (state+'    /    Suola   %+.1f mm'%p['AB'[j]+'foot'][f-90]).replace('.',',')
    paired.publish(H/'proof',frames,'KAEL    /    Schivata',['Camera di studio   ·   3,50 m','Frenata a 200 cm/s'],['Taglio diretto','Frenata interrotta'],detail,(101,102,106,115))
