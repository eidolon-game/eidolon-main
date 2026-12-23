"""Both variants stop at the same sweep. Render the original triangulation."""
import sys
import numpy as np
from pathlib import Path
H=Path(__file__).resolve().parent
W=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(W))
import paired
p=dict(np.load(W/'pair.npz'))
frames=range(16,137)
quick='--probe' in sys.argv
if '--compose' not in sys.argv:
    studio=paired.Studio(p['names'])
    studio.mesh(W/'Tick.glb')
    studio.mesh(W/'Wall.glb',29)
    stage=[p['wall']]
    for x in (-1,1):
        for y in (-2,0,2):
            studio.mesh(W/'Floor.glb',29+len(stage))
            floor=np.eye(4)
            floor[:3,3]=[x,y,-.18]
            stage.append(floor)
    for f in ([32,47,49,63,105] if quick else frames):
        y=-max(0.,min(1.568,(f-39)*9.8/60))
        cameras=[([2.10,1.66,1.56],[0,-1.14,.42],9/16),
                 ([-1.02,y-.364,.242],[-.09,y-.277,.235],.345)]
        for label in 'AB':
            if label=='A' or f>=49:
                pair=studio.render(np.concatenate([p[label][f],np.array(stage)]),cameras,[0,y,.3])
            for j,img in enumerate(pair):
                img.save(W/f'{label}{j}_{f}.png',compress_level=1)
        if f%15==0:
            print(f,flush=True)
if not quick:
    def detail(f,j):
        gap=p['AB'[j]+'gap'][f]
        state=next(v for t,v in [(130,'Fine recupero'),(72,'Rientro'),(59,'Appoggio'),(49,'Arresto'),(39,'Balzo'),(16,'Carico')] if f>=t)
        return (state+'    /    Piano della pietra   %+.1f mm'%gap).replace('.',',')
    paired.publish(H/'proof',frames,'ZECCA    /    Ossario',['Camera di studio   ·   3,50 m','Urto sulla pietra'],['Coda a vuoto','Urto e recupero'],detail,(48,52,63,84))
