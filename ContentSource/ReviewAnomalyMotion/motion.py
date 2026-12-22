"""Anomaly only. Distances in metres in the coordinate system of the A01 wall.
Local +X along the path, +Y up, +Z out of the relief (glTF)."""
import numpy as np
from scipy.ndimage import gaussian_filter

T=np.arange(81)/25
# Centres of the horizontal beds and nearest vertical joints of SM_A01_Parete.
BEDS=(.577,.889,1.159,1.533,1.829,2.174)
JOINTS=(.279,-.288,.356,-.205,.349)


def smooth(a):
    c=np.clip(a,0,1)
    return c*c*(3-2*c)


def streak(seed):
    """Continuous low shoulder with a broken hairline and a travelling bright spot."""
    rng=np.random.default_rng(seed)
    y,x=np.mgrid[-1:1:104j,-1:1:256j]

    def field(height,width):
        a=gaussian_filter(rng.normal(size=x.shape),(height,width))
        return a/a.std()

    stone=field(1.2,2.3)
    fine=field(.6,1)
    long=field(5,14)
    dist=abs(y+.010*field(9,4)+.004*stone)
    rim=smooth((1-abs(x))/.42)*smooth((1-abs(y))/.39)
    ray=np.exp(-dist*(78+15*np.sin(x*17)))
    breaks=smooth(.57+.39*long+.20*stone+.13*fine)
    head=np.exp(-((x-(.14 if seed==719 else -.27))/.126)**2)
    inner=np.exp(-dist*14)*(.17+.21*head)
    halo=np.exp(-dist*2.75)*(.147+.135*head+.032*stone)
    energy=(1.10*ray*breaks+inner+halo)*(.74+.19*long+.13*fine+.58*head)
    a=np.clip(energy,0,1)*rim
    k=np.clip(energy,0,1)
    return np.stack([15+144*k**3,120+134*k,148+107*k,235*a],2)


def atlas(revised):
    if not revised:
        y,x=np.mgrid[-1:1:64j,-1:1:64j]
        return np.stack([x*0+212,x*0+255,x*0+255,
                         220*smooth((1-np.hypot(x,y))/.065)],2).round().astype('u1')
    # Two narrow joint variants and four soft, asymmetrical fragments.
    motes=[]
    for i in range(4):
        y,x=np.mgrid[-1:1:48j,-1:1:64j]
        q=x+.13*np.sin(3*y+i)*y-.08*y
        d=np.hypot(q*1.4,y)
        d2=np.hypot(q*(4-y),y*1.4)
        v=np.exp(-d*3.6)*.53+np.exp(-d2**2*3.8)*.95
        a=245*np.clip(v,0,1)*smooth((1-d)/.34)
        k=smooth(v)
        motes.append(np.stack([51+197*k,163+92*k,220+35*k,a],2))
    return np.vstack([streak(719),streak(805),np.hstack(motes)]).round().astype('u1')


def quad(kind):
    corners=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])
    if kind<0:
        uv=(corners+1)*.5
    elif kind<2:
        uv=(corners*[127.5,51.5]+[128,52+kind*104])/256
    else:
        uv=(corners*[31.5,23.5]+[32+(kind-2)*64,232])/256
    return np.c_[corners,np.zeros(4)],uv,[[0,1,2],[0,2,3]]


def tracks(trace,revised):
    raw=np.asarray(trace['frames'])
    # At the centre of the event, sample alternate ranks from the original column.
    # Eleven follow the wall, the other fifteen keep their ascending trajectories.
    order=np.argsort(raw[40,:,1])
    assigned={int(i):k for k,i in enumerate(order[2:24:2])}
    for i in range(26):
        x,y,w,h=raw[:,i,:].T
        phase=raw[0,i,1]/3
        age=y/3
        if not revised:
            p=np.c_[x,y,T*0+.253]
            scale=np.c_[w,h,T*0+1]
            yield -1,p,scale,False
            continue
        if i in assigned:
            k=assigned[i]
            vertical=k%2==1
            j=k//2
            # The source phase staggers the front, moving upward without a flash.
            delay=.088*k+.26*phase
            rise=smooth((T-delay)/.88)
            decay=smooth((3.2-T-.121*(10-k))/1.06)
            amount=rise*decay
            sweep=smooth((T-delay)/1.99)
            reach=(.79+.21*np.sin(T*4.1+phase*12))*amount
            if vertical:
                center=(BEDS[j+1]+BEDS[j])/2
                length=(BEDS[j+1]-BEDS[j])*.5
                p=np.c_[T*0+JOINTS[j],center+length*(sweep-.5)*.92,T*0+.184]
                extent=length*1.15*reach*(.78+.22*np.sin(6*T+j*8.5))
                width=.107*amount
            else:
                # Sample the unwrapped source phase for the sweep to avoid reset jumps.
                drift=np.cos(53*i+T*.67)*(.34+raw[40,i,1]*.24)
                center=-.05+.36*drift+(sweep-.5)*(.54 if j%2==0 else -.47)
                p=np.c_[center,T*0+BEDS[j],T*0+.185]
                extent=reach*(.39+.21*np.sin(j*8.2)+.34*np.sin(j*.64))
                width=amount*(.166+.038*np.cos(j*3.7))
            scale=np.c_[extent,width,T*0+1]
            kind=j%2
        else:
            # Taper on both sides of the wrap and through both ends of this one shot.
            a=smooth((age-.018)/.14)*smooth((.98-age)/.20)
            a*=smooth((T-.11*phase)/.55)*smooth((3.2-T)/.58)
            wave=i+5*T-2*age
            pull=.5-.5*np.cos(1.97*T+phase*5)
            px=.73*x+.048*np.sin(wave)
            py=.35+2.21*age+.048*np.sin(wave*.63)
            p=np.c_[px,py,.258+.27*pull+.12*np.sin(wave*.54)**2]
            size=a*(.62+.48*phase)*(.85+.15*np.sin(wave*1.27))
            scale=np.c_[w*3.91*size,h*size*(1.45+.48*np.sin(wave)),T*0+1]
            kind=2+i%4
            vertical=False
        yield kind,p,np.maximum(scale,1e-6),vertical
