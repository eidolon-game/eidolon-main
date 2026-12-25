"""One calibrated 130 cm bite with both actual rigs in each view."""
import sys
import numpy as np
from pathlib import Path
H=Path(__file__).resolve().parent
W=Path(sys.argv[1]).resolve()
sys.path[:0]=[str(W/'UpperBody'),str(W)]
from motion import skin
import paired
p=dict(np.load(W/'pair.npz'))
frames=range(64,173)
quick='--probe' in sys.argv
if '--compose' not in sys.argv:
    studio=paired.Studio(p['names'])
    studio.mesh(W.parent/'Kael.glb',skin=skin)
    studio.mesh(H.parents[1]/'FirstDescentRig/SK_CrawlerStrike.glb')
    floor=[]
    for x in (-1,1):
        studio.mesh(W/'Floor.glb',69+len(floor))
        M=np.eye(4)
        M[:3,3]=[x,-.85,-.18]
        floor.append(M)
    cameras=[([.45,-4.8,1.56],[.45,-1.30,.84],9/16),
             ([-2.25,-.34,1.0],[0,-.96,.865],.417)]
    for f in ([76,97,108,140] if quick else frames):
        for label in 'AB':
            pair=studio.render(np.concatenate([p[label][f-64],np.array(floor)]),cameras,[0,-.8,.89])
            for j,img in enumerate(pair):
                img.save(W/f'{label}{j}_{f}.png',compress_level=1)
        if f%15==0:
            print(f,flush=True)
if not quick:
    def detail(f,j):
        return next(v for t,v in ([(149,'Rientro'),(119,'Passo indietro'),(98,'Ferita'),(97,'Morso'),(64,'Attesa')] if not j else [(147,'Rientro'),(127,'Rilascio'),(119,'Tenuta'),(98,'Assorbimento'),(97,'Morso'),(86,'Guardia'),(66,'Ingresso'),(64,'Attesa')]) if f>=t)
    paired.publish(H/'proof',frames,'KAEL    /    Strisciante',['Camera di studio   ·   3,50 m','Trasferimento del peso'],['Senza guardia','Guardia mantenuta'],detail,(80,97,109,134))
