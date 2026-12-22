"""Local glTF axes X right, Y up, Z towards the viewer. Only the effect moves."""
from math import pi
import numpy as np

FPS, LAST = 24, 75
T = np.arange(LAST+1)/FPS
SCALE, LIP = .86, 1.34
TAU = 2*pi


def palette(revised):
    """RGBA atlas. Rows are sampled from base to tip. Edges repeat along U."""
    bands = []
    flat = [[255,179,68],[255,249,198],[255,223,138],[255,179,68]]
    curves = [
        [(221,70,4,174),(255,168,8,193),(253,142,3,168),(237,106,0,134),
         (218,82,0,96),(172,61,0,61),(143,52,0,6)],
        [(255,126,17,245),(255,230,126,255),(255,220,95,255),(255,197,58,255),
         (255,179,28,240),(255,144,8,191),(255,109,2,63)],
        [(244,118,31,255),(255,231,143,255),(255,174,44,255)],
        [(230,87,10,232),(255,165,30,235),(255,155,13,193),(255,121,3,156),
         (241,97,0,110),(203,63,0,11)]]
    v = np.linspace(0,1,128)[:,None]
    u = np.linspace(0,TAU,32)[None,:]
    for i, curve in enumerate(curves):
        if not revised:
            data = np.broadcast_to([*flat[i],255],(128,32,4))
        else:
            q = v + (.111*np.sin(3*u-9*v)+.107*np.sin(2*u+11*v))*np.sin(pi*v)
            data = np.stack([np.interp(q,np.linspace(0,1,len(curve)),ch)
                             for ch in zip(*curve)],axis=-1)
            if i in (0,3):
                data[:,:,3] *= .80+.16*np.cos(3*u-6*v)+.04*np.sin(5*u+16*v)
        bands.append(data)
    return np.concatenate(bands,axis=1).round().astype('uint8')


def ellipse(n):
    a = TAU*np.arange(n)/n
    return np.stack([np.cos(a),np.sin(a)],axis=-1)


def spark(revised):
    if not revised:
        p = np.c_[ellipse(12), np.zeros(12)]
        tri = [[0,k-1,k] for k in range(2,12)]
    else:
        p = np.array([[1,0,0],[0,0,-1],[-1,0,0],[0,0,1],[0,-1,0],[0,1,0]])
        tri = [[k,(k+1)%4,5] for k in range(4)]+[[k,4,(k+1)%4] for k in range(4)]
    return p, np.c_[.625+.086*p[:,0],.50+.46*p[:,1]], tri


def embers(trace, revised):
    # Keep six seeds from torch(). A uses the original, discontinuous samples.
    for i, phase in enumerate(trace['phase']):
        raw = np.array([f['sparks'][i] for f in trace['frames']])
        if not revised:
            p = np.c_[raw[:,:2],np.full(len(T),.008)]
            scale = np.c_[raw[:,2:],np.full(len(T),.012)]
        else:
            f = np.arange(LAST+1)/LAST
            age = (2*f+phase)%1
            swirl = i+TAU*f
            x = .23*np.sin(swirl)*age+.034*np.cos(2*swirl+age*7)
            depth = .072*np.sin(i+age*4)+.04*np.sin(swirl*3)
            p = np.c_[x,1.52+age+.036*np.sin(TAU*age),depth]
            # Sleep through the interpolated return. Avoid singular node scales.
            t = np.clip(np.minimum((age-.035)/.105,(.965-age)/.29),0,1)
            size = np.maximum(.0001,t*t*(3-2*t)*(1-.56*age)*(.8+.2*np.sin(i*2+age*19)))
            scale = size[:,None]*raw[0,2]*np.array([.93,2.08,.93])
            p[-1], scale[-1] = p[0], scale[0]
        yield SCALE*p, SCALE*scale


def flat(trace):
    """Direct profile from recorded path and ellipse calls, with only a depth bias."""
    faces, tex, curves = [], [], []
    data = trace['frames']
    for i in range(3):
        p = np.array([f['tips'][i] for f in data]).reshape(len(T),3,2)
        curves.append(np.concatenate([p*[1,-1],np.full((len(T),3,1),i*.001)],2))
        tex.extend([(.03,.03),(.12,.97),(.22,.03)])
        faces.append([i*3,i*3+2,i*3+1])
    core = np.array([f['core'] for f in data])
    disk = ellipse(24)
    p = core[:,None,:2]+core[:,None,2:]*disk
    curves.append(np.concatenate([p,np.full((len(T),24,1),.005)],2))
    tex.extend(np.c_[.375+.095*disk[:,0],.50+.46*disk[:,1]])
    faces.extend([[9,8+k,9+k] for k in range(2,24)])
    coords = SCALE*np.concatenate(curves,1)
    h = coords[:,4,1]
    lo, hi = np.argmin(h), np.argmax(h)
    weights = ((h-h[lo])/np.ptp(h))[:,None]
    return coords[lo],np.array(tex),faces,(coords[hi]-coords[lo])[None],weights


def tongues(trace):
    """A wave rolls up each taper. Drive the central height from the sampled source."""
    turns = np.arange(LAST)/LAST
    a = turns[:,None]*TAU
    lift = np.array([-f['tips'][1][3]-LIP-.58 for f in trace['cycle'][:-1]])[:,None]
    lines, tex, faces = [], [], []
    root = 0
    # Centre, flanks and low hot core. The cross-sections share a common foot.
    for j,(side,band,n,m,length,width,z0) in enumerate([
            (0,0,16,9,.58,.116,-.036),(-1,3,12,7,.33,.078,.005),
            (1,0,12,7,.33,.080,.008),(0,1,13,8,.345,.084,.070)]):
        u = np.linspace(0,1,n+1)[None,:]
        phi = [0,2.1,4.25,.55][j]
        # Slow draft, billow and faster breakup travel up at different speeds.
        gust = np.sin(2*a-2.7*u+.4)
        roll = np.sin(4*a-6.8*u+phi)
        flick = np.sin(6*a-9*u+1.3*phi)
        trail = np.sin(9*a-13*u+.7*phi)
        spin = np.cos(3*a-5*u+phi)
        eddy = np.cos(7*a-11*u+1.2*phi)
        root_x = side*.076
        cx = root_x+side*.072*u+.054*u*gust+.040*u*roll+.023*u*flick
        cx += .013*u*trail+.018*u**2*spin+.029*u**2
        cz = z0+.037*u*spin+.021*u*eddy+.018*u*gust
        if not j:
            height = length+.89*lift+.027*np.cos(3*a)+.022*np.sin(7*a)
        elif j==3:
            height = length+.49*lift+.021*np.sin(4*a+phi)
            cx *= .59
        else:
            height = length+.32*lift+.072*np.sin(4*a+phi)+.054*np.sin(3*a-phi)
            height += .037*np.sin(7*a+phi)
        cy = LIP-.037+(height+.037)*u
        radial = width*(.61+.57*np.sin(pi*u**.66))*(1-u)**.79
        radial = radial*(1+.145*roll+.12*flick+.084*eddy+.07*trail)
        levels = []
        for k in range(n+1):
            ids = []
            for l in range(m if k<n else 1):
                theta = TAU*l/m + .14*k+.5*j
                r = radial[:,k]*(1+.135*np.sin(3*theta-.6*k)+.077*np.cos(2*theta+.2*k))
                x = cx[:,k]+np.cos(theta)*r
                z = cz[:,k]-.81*np.sin(theta)*r
                ids.append(root)
                root += 1
                lines.append(np.stack([x,cy[:,k],z],1))
                tex.append(((band+.12+.76*l/m)/4,.035+.93*k/n))
            levels.append(ids)
        for lo,hi in zip(levels,levels[1:]):
            for k in range(m):
                q = (k+1)%m
                if len(hi)>1:
                    faces.extend([[lo[k],lo[q],hi[q]],[lo[k],hi[q],hi[k]]])
                else:
                    faces.append([lo[k],lo[q],hi[0]])
        faces.extend([[levels[0][0],levels[0][k],levels[0][k-1]] for k in range(2,m)])
    xyz = np.stack(lines,1)*SCALE
    # Exact harmonic basis, 12 bounded morph weights instead of 75 meshes.
    basis = np.hstack([fn(a*k) for k in (2,3,4,6,7,9) for fn in (np.sin,np.cos)])
    coefs = np.einsum('tk,tij->kij',basis,xyz)*2/LAST
    base = xyz.mean(0)-coefs.sum(0)
    weights = .5+.5*np.vstack([basis,basis[0]])
    assert np.allclose(base+np.einsum('tk,kij->tij',weights[:-1],2*coefs),xyz)
    return base,np.array(tex),faces,2*coefs,weights
