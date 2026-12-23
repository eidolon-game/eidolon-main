"""Both rigs in one projection. Duplicate joint names are scoped by GLB."""
from pathlib import Path
import sys
import numpy as np
W=Path(sys.argv[1]).resolve()
H=Path(__file__).resolve().parent
sys.path.insert(0,str(W))
import paired
p=dict(np.load(W/'pair.npz'))
frames=range(0,141)
quick='--probe' in sys.argv
if '--compose' not in sys.argv:
    studio=paired.Studio(p['names'])
    studio.mesh(W/'Tick.glb')
    studio.names[:29]=['creature']*29
    studio.mesh(W.parent/'Kael.glb')
    tiles=[]
    for y in [0,-2,-4]:
        studio.mesh(W/'Floor.glb',46+len(tiles))
        M=np.eye(4)
        M[:3,3]=[0,y,-.18]
        tiles.append(M)
    y=float(p['player_y'])
    for f in ([39,53,59,64,98] if quick else frames):
        follow=min(1.,max(0.,(f-39)/17))
        focus=y+.34+(1-follow)*2.77
        cameras=[([-.43,y-3.5,1.56],[-.43,y,.87],9/16),
                 ([-1.41,focus-.26,.43],[0,focus,.31],.275)]
        for label in 'AB':
            if label=='A' or f>=56:
                pair=studio.render(np.concatenate([p[label][f],np.array(tiles)]),cameras,[0,focus,.55])
            for j,img in enumerate(pair):
                img.save(W/f'{label}{j}_{f}.png',compress_level=1)
        if f%15==0:
            print(f,flush=True)
if not quick:
    def detail(f,j):
        return next(v for t,v in [(95,'Recupero lungo' if not j else 'Disponibile'),(67,'Separazione'),(61,'Appoggio'),(56,'Arresto e risposta'),(39,'Balzo'),(12,'Passo laterale'),(0,'Carico')] if f>=t)
    paired.publish(H/'proof',frames,'ZECCA    /    Kael',['Camera di studio   ·   3,50 m','Contatto e separazione'],['Coda a vuoto','Recupero breve'],detail,(56,59,65,95))
