"""One in-place anticipation on the original 29 joints. World coordinates in metres, Z up."""
import numpy as np
from scipy.spatial.transform import Rotation

NAME='Tick17_Windup_065'
FPS=60
TIMES=np.arange(40,dtype=float)/FPS


def ease(t,a,b):
    f=np.clip((t-a)/(b-a),0,1)
    return f*f*(3-2*f)


def solve(s06,t):
    rest=s06['rest']
    R,Z,basis,unit=[s06[k] for k in ('R','Z','basis','unit')]
    # Gather, transfer to the rear pairs and briefly brace before the release.
    alert=ease(t,0,.105)
    gather=ease(t,.075,.48)
    load=ease(t,.24,.57)
    lock=ease(t,.54,.65)
    shift=.011*alert-.032*gather-.055*load+.005*lock
    drop=.009*alert-.071*gather-.014*load+.004*lock
    pitch=.044*alert-.134*gather+.019*lock
    sway=.0045*np.sin(2*np.pi*t/.65)*np.sin(np.pi*t/.65)**2
    body=rest[1][0]+np.array([sway,-shift,drop])
    shell=R([0,1,0],sway*5)@R([1,0,0],pitch)
    neck=body+shell@(rest[2][0]-rest[1][0])
    aim=R([1,0,0],.06*alert+.103*gather-.073*lock)
    joints=[rest[0],(body,shell),(neck,aim)]
    for j,side in ((3,-1),(4,1)):
        jaw=neck+aim@(rest[j][0]-rest[2][0])
        joints.append((jaw,aim@Z(side*(.114*alert+.36*load-.056*lock))))
    for i,(side,k) in enumerate(s06['legs']):
        j=5+i*3
        hip=body+shell@(rest[j][0]-rest[1][0])
        foot,ankle=rest[j+2]
        a=np.linalg.norm(rest[j+1][0]-rest[j][0])
        b=np.linalg.norm(foot-rest[j+1][0])
        d=foot-hip
        length=np.linalg.norm(d)
        assert abs(a-b)<length<a+b
        axis=d/length
        pole=np.array([side*(.78+.34*gather),[-.54,-.22,.17,.57][k],1.3-.24*load])
        out=unit(pole-axis*(pole@axis))
        along=(a*a-b*b+length*length)/(2*length)
        knee=hip+axis*along+out*np.sqrt(a*a-along*along)
        tangent=unit(np.cross(axis,out))
        joints.extend([(hip,basis(knee-hip,tangent)),(knee,basis(foot-knee,tangent)),(foot,ankle)])
    return s06['transform'](joints)


def tracks(s06):
    world=np.stack([solve(s06,t) for t in TIMES])
    assert np.allclose(world[0],s06['W'][0],atol=1e-10)
    local=world.copy()
    for j,p in enumerate(s06['parents']):
        if p>=0:
            local[:,j]=np.linalg.inv(world[:,p])@world[:,j]
    for j,name in enumerate(s06['names']):
        for path in ('translation','rotation'):
            if path=='translation':
                values=local[:,j,:3,3]
                if j!=1:
                    assert np.max(np.ptp(values,axis=0))<1e-10
                    continue
            else:
                values=Rotation.from_matrix(local[:,j,:3,:3]).as_quat()
                for i in range(1,len(values)):
                    if values[i]@values[i-1]<0:
                        values[i]*=-1
            if np.max(np.ptp(values,axis=0))>1e-10:
                yield j+1,path,values
