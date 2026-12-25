"""Ch02 B, shoulder and close cameras in the same scene local frame."""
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
frames=range(331)
if '--compose' not in sys.argv:
    studio=paired.Studio(p['names'])
    studio.mesh(W.parent/'Kael.glb',skin=skin)
    studio.mesh(W/'Wall.glb',47)
    studio.mesh(W/'Floor.glb',48)
    studio.mesh(W/'Floor.glb',49)
    floor=np.eye(4)
    floor[2,3]=-.18
    floor[0,3]=-1.
    right=floor.copy()
    right[0,3]=1.
    a=math.radians(35)
    d=np.array([math.sin(a),-math.cos(a),0])
    offset=np.array([-math.cos(a)*.45,-math.sin(a)*.45,0])
    cameras=[(offset-3.50*d+[0,0,1.56],offset+[0,0,.92],9/16),
             ([1.22,-.43,1.44],[0,-.585,1.341],.195)]
    for f in ([0,40,62,165,251,280] if '--sample' in sys.argv else frames):
        for key in 'AB':
            if key=='A' or 20<f<298:
                images=studio.render(np.concatenate([p[key][f],p['wall'][None],floor[None],right[None]]),cameras,[0,-.3,1.1])
            for j,img in enumerate(images):
                img.save(W/f'{key}{j}_{f}.png',compress_level=1)
        if f%15==0:
            print(f,flush=True)
if '--sample' not in sys.argv:
    def detail(f,j):
        d=p['AB'[j]+'dist'][f]
        state=next(v for t,v in [(285,'Rientro'),(244,'Rilascio'),(210,'Recupero'),(120,'Voce'),(53,'Appoggio'),(14,'Dolore'),(0,'Osservazione')] if f>=t)
        return (state+'    /    Piano della pietra   %+.1f mm'%d).replace('.',',')
    paired.publish(H/'proof',frames,'KAEL    /    Anomalia',['Camera di studio   ·   3,50 m','Contatto della mano sinistra'],['Gesto dalla spalla','Palmo vincolato'],detail,(42,62,162,251),rate=30)
