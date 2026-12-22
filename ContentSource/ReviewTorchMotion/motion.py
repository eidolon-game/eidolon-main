"""Local glTF axes X right, Y up, Z towards the viewer. Only the effect moves."""
from math import pi
import numpy as np
from scipy.ndimage import map_coordinates

FPS, LAST = 24, 75
T = np.arange(LAST+1)/FPS
SCALE, LIP = .86, 1.34
TAU = 2*pi


def smooth(x):
    a = np.clip(x,0,1)
    return a*a*(3-2*a)


def plume(seed):
    """One 52x128 emissive field, straight alpha. Anchor the root, shred the crown."""
    rng=np.random.default_rng(seed)
    v,x=np.mgrid[0:1:128j,-1:1:52j]

    def curl(x,v,m,n):
        tile=rng.standard_normal((32,32))
        return map_coordinates(tile,[v*n,x*m],order=3,mode='grid-wrap')

    # Correlated shear across the flow, then successively shorter eddies.
    bend=.10*np.sin(12*v+seed)+.11*curl(x,v,1.1,4.1)+.06*curl(x,v,3,7)
    q=x+bend*(.6+v)
    w=v+.055*curl(q,v,2,4.5)
    eddy=curl(q,w,4,5)
    fine=curl(q,w,9,14)+.57*curl(q,w,15,26)
    stream=q+.108*eddy+.052*fine
    radius=.52+.10*np.sin(6*v)-.24*v
    center=1-abs(stream)/radius
    heat=center*.55+.72-1.12*v+.136*eddy+.066*fine
    # Intermittent islands of hot gas separated by genuinely transparent gaps.
    tear=curl(stream,w,7,10)+.62*fine+.52*curl(q,w,11,19)
    coverage=smooth(.67+1.14*center+.255*eddy+.18*fine)
    coverage*=smooth(1.05+(.60-1.64*v+tear*.88)*smooth((v-.05)/.40))
    coverage*=smooth((1.00-v+.08*tear)/.25)*smooth((1-v)/.09)*smooth((.97-abs(x))/.23)
    coverage*=smooth((v+.018)/.09)
    # Open up the high strands independently of the larger, slower folds.
    ash=curl(x+.43*w,v+.055*q,14,25)
    coverage*=1-smooth((v-.49)/.39)*(.24+.76*smooth(.54+.79*ash))
    heat+=.08*ash+.055*curl(q,w,13,16)+.09*smooth((.4-v)/.25)
    palette=[(99,26,1,24),(179,50,2,86),(235,78,1,131),
             (255,146,6,191),(255,213,46,232),(255,248,151,251)]
    rgba=np.stack([np.interp(heat,[-.34,.0,.24,.48,.76,1.08],c)
                   for c in zip(*palette)],axis=-1)
    rgba[:,:,3]*=coverage
    return rgba


def palette():
    # The rightmost column holds two ember regions, a cool trail and its hot core.
    v,x=np.mgrid[-1:1:64j,-1:1:24j]
    bands=[]
    for hot in (False,True):
        r=np.hypot((x-.16*v+.088*np.sin(5*v))*(1.55-.51*v),v-.08)
        band=np.empty((*v.shape,4))
        band[:,:,:3]=[255,223,91] if hot else [246,81,5]
        band[:,:,3]=(255 if hot else 157)*smooth((.88-r)/.69)*smooth((1-abs(x))/.36)
        bands.append(band)
    return np.hstack([plume(71),plume(182),np.vstack(bands)]).round().astype('uint8')


def spark():
    # Two crossed veils and a shrinking bright interior. No animated material.
    p,uv,tri,delta=[],[],[],[]
    for hot in (0,1):
        for angle in (.23,1.80):
            k=len(p)
            tri.extend([[k,k+1,k+2],[k,k+2,k+3]])
            for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                pos=np.array([x*np.cos(angle),y,-x*np.sin(angle)])
                if hot:
                    pos*=.81
                    pos[2]+=.032
                p.append(pos)
                delta.append(-pos*.996 if hot else np.zeros(3))
                uv.append(((116+x*11.5)/128,(hot*64+32+y*31.5)/128))
    return p,uv,tri,[delta],np.zeros(1)


def embers(trace):
    # Keep the six source phases and two lifts per lap. Decouple cooling from size.
    f=np.arange(LAST+1)/LAST
    for i,phase in enumerate(trace['phase']):
        raw=trace['frames'][0]['sparks'][i]
        age=(2*f+phase)%1
        spin=i+TAU*f
        drift=age*(1.43-.43*age)
        x=.23*np.sin(spin)*drift+.037*np.cos(2*spin+age*7)+.022*np.sin(16*age+i)
        z=.072*np.sin(i+age*4)+.04*np.sin(spin*3)
        y=1.49+drift*(.79+.23*np.sin(i*11.1))+.032*np.sin(11*age+i)
        p=np.c_[x,y,z]
        pulse=.5+.32*np.sin(i*2+age*21)+.18*np.cos(i+age*36)
        rise=smooth((age-.035)/.093)
        fade=smooth((.962-age)/(.37+.10*np.cos(i*4)))
        envelope=rise*fade*(1-.4*age)
        size=envelope*(.58+.57*pulse)*(.96+.22*np.cos(11*i))
        r=np.maximum(.0001,size)*raw[2]
        scale=np.c_[2.18*r, (2.51+1.60*np.sin(i*4+age*11)**2)*r,2.06*r]
        cooling=smooth((age-.14+.11*np.sin(i*4))/.71)
        shrink=1-rise*(1-cooling)*(.70+.30*(1-pulse))
        p[-1],scale[-1],shrink[-1]=p[0],scale[0],shrink[0]
        yield SCALE*p,SCALE*scale,shrink[:,None]


def tongues(trace):
    """Four curved carriers. Advect the folds vertically on a periodic basis."""
    a=np.arange(LAST)[:,None]*TAU/LAST
    lift=np.array([-f['tips'][1][3]-LIP-.58 for f in trace['cycle'][:-1]])[:,None]
    lines,tex,faces=[],[],[]
    # Side, atlas strip, rows, columns, height, half width, depth and yaw.
    for j,(side,band,n,m,length,width,z0,angle) in enumerate([
            (0,0,16,4,.885,.255,.028,.09),(0,1,13,4,.792,.231,-.047,1.01),
            (-1,1,11,3,.546,.164,-.013,-.84),(1,0,11,3,.589,.177,.033,.65)]):
        u=np.linspace(0,1,n+1)[None,:]
        phi=[0,1.6,3.5,4.9][j]
        gust=np.sin(2*a-2.7*u+.4)
        roll=np.sin(4*a-8.3*u+phi)
        flick=np.sin(6*a-11.4*u+1.3*phi)
        trail=np.sin(9*a-17*u+.7*phi)
        spin=np.cos(3*a-5*u+phi)
        eddy=np.cos(7*a-12*u+1.2*phi)
        cx=side*(.067+.081*u)+.063*u*gust+.057*u*roll+.034*u*flick
        cx+=.025*u*trail+.035*u**2*spin+.034*u**2
        cz=z0+.047*u*spin+.037*u*eddy+.029*u*gust
        if not j:
            height=length+.98*lift+.038*np.cos(3*a)+.037*np.sin(7*a)
        else:
            height=length+.42*lift+.085*np.sin(4*a+phi)+.077*np.sin(3*a-phi)
            height+=.045*np.sin(7*a+phi)
        cy=LIP-.037+height*u+.036*u*roll+.025*u*eddy
        span=width*(.76+.31*np.sin(pi*u**.72)-.12*u)
        span=span*(1+u*(.21*roll+.17*flick+.14*eddy+.11*trail))
        root=len(lines)
        for k in range(n+1):
            for l,t in enumerate(np.linspace(-1,1,m+1)):
                r=span[:,k]*t
                fold=width*(.14*t*t+.09*t*np.sin(5*k/n+phi)+.126*u[0,k]*t*spin[:,k])
                x=cx[:,k]+r*np.cos(angle)+fold*np.sin(angle)
                z=cz[:,k]-r*np.sin(angle)+fold*np.cos(angle)
                lines.append(np.stack([x,cy[:,k],z],1))
                tex.append(((band*52+26+25.5*t*(1 if j<2 else -1))/128,(.5+127*k/n)/128))
                if k<n and l<m:
                    b=root+k*(m+1)+l
                    faces.extend([[b,b+1,b+m+2],[b,b+m+2,b+m+1]])
    xyz = np.stack(lines,1)*SCALE
    # Exact harmonic basis, 12 bounded morph weights instead of 75 meshes.
    basis = np.hstack([fn(a*k) for k in (2,3,4,6,7,9) for fn in (np.sin,np.cos)])
    coefs = np.einsum('tk,tij->kij',basis,xyz)*2/LAST
    base = xyz.mean(0)-coefs.sum(0)
    weights = .5+.5*np.vstack([basis,basis[0]])
    assert np.allclose(base+np.einsum('tk,kij->tij',weights[:-1],2*coefs),xyz)
    return base,np.array(tex),faces,2*coefs,weights
