"""Deterministic wool, woven tape, wood and cord. No bitmap inputs or baked light."""
from io import BytesIO
import numpy as np
from PIL import Image


def textile(rgb):
    rng=np.random.default_rng(160311)
    size=1536
    maps=[np.zeros((size,size,3),dtype=np.uint8) for i in range(3)]

    def grid(h):
        nonlocal rows
        rows=h
        return np.indices((h,size),dtype='f')
    rows=0
    def noise(width,height=None):
        a=rng.normal(size=(max(2,rows//(height or width)),max(2,size//width))).astype('f')
        return np.asarray(Image.fromarray(a).resize((size,rows),Image.Resampling.BICUBIC))
    def paint(start,color,bump,rough,ao):
        v,u=np.gradient(bump)
        n=np.dstack((-u,v,np.ones_like(u)))
        n/=np.linalg.norm(n,axis=2,keepdims=True)
        orm=np.dstack((ao,rough,np.zeros_like(v)))
        for m,f in zip(maps,[color,(n+1)*127.5,orm*255]):
            m[start:start+rows]=np.clip(f,0,255).astype('uint8')

    y,x=grid(1224)
    warp=noise(34)
    nap=noise(1)
    uneven=noise(145,110)
    across=noise(14,2)
    along=noise(2,31)
    # Broken twill, a little hand-spun weft variation, and a low frequency dye bath.
    u=x+1.3*warp+.68*noise(8)+.58*uneven
    v=y+1.7*noise(40)+.52*noise(7)
    zig=abs((u+3)%52-26)
    rib=np.sin(1.37*(v+zig))
    yarn=np.sin(1.5*u)*np.sin(1.46*v)
    fleck=np.clip(noise(1,3)-1.65,0,1)
    grain=5*uneven+2.7*warp+4*across+3*along+7*nap+5.1*rib+3.3*yarn+31*fleck
    base=np.array(rgb)*[1.12,1.18,1.22]
    cloth=base+grain[:,:,None]*[.92,1.,1.03]+uneven[:,:,None]*[1.8,1.4,-2.3]
    paint(0,cloth,.075*nap+.12*rib+.054*yarn+.062*(across+along)+.075*fleck,
          .84+.036*across+.03*nap,.977+.022*yarn)

    y,x=grid(1224//12)
    # Binding. One stitch line per face and two fine woven selvedges.
    j=(y-8)/86
    dy=np.minimum(abs(j-.25),abs(j-.75))
    w=np.sin(1.43*x+.18*noise(3))*.58+np.sin(1.03*y)*.47+noise(1)*.52
    seam=np.exp(-((dy-.156)*41)**2)
    t=x+.45*noise(26)+.85*noise(41,100)
    d=np.hypot(np.maximum(0,abs(t%16-8)-4.5),dy*86+.41*noise(7))
    stitch=np.clip(2.1-d,0,1)
    c=[36,58,83]+(6*w+noise(13)*3)[:,:,None]+seam[:,:,None]*[25,30,39]
    c+=stitch[:,:,None]*[162,112,55]
    paint(1224,c,.105*w+.56*stitch+.17*seam,.77+.048*w,.965-.088*seam)

    y,x=grid(104)
    grain=np.sin(.61*y+.85*noise(90,11)+.5*noise(37,4))+.45*noise(41,1)
    p=noise(8,2)
    c=[144,81,35]+(grain*14+noise(34)*14+p*6+noise(1)*5)[:,:,None]*[1,.75,.41]
    paint(1326,c,.09*grain+.051*p,.51+.058*grain,.975+.02*p)

    y,x=grid(106)
    twist=np.sin(x*.23-y*.44+noise(13)*.33)
    s=noise(1)
    c=[166,125,72]+(twist*18+noise(3)*6+s*7)[:,:,None]
    paint(1430,c,.22*twist+.055*s,.73+.027*s,.94+.058*twist)
    result=[]
    for im,q in zip(maps,(94,91,86)):
        data=BytesIO()
        Image.fromarray(im).resize((1024,1024),Image.Resampling.LANCZOS).save(data,'JPEG',quality=q,optimize=True,subsampling=0)
        result.append(data.getvalue())
    return result
