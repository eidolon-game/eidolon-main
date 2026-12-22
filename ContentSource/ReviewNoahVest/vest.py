"""Draft a sleeveless vest on the 48-sector source shell. Metres, Y up, +Z front."""
from math import pi, sin, cos, exp
import numpy as np


def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-15)


def normals(pos,tri):
    a,b,c=pos[tri].transpose(1,0,2)
    area=np.cross(b-a,c-a)
    n=np.zeros_like(pos)
    for ids in tri.T:
        np.add.at(n,ids,area)
    return unit(n)


def vest(reference):
    original=reference.vertices.reshape(9,49,3)
    top=original[-1,24,1]
    # Reindex the seam at the opening. Preserve the prototype's vertical datum.
    sectors=original[:,[i%48 for i in range(24,73)]]
    def source(i,f):
        row=min(int(f*8),7)
        w=f*8-row
        return sectors[row,i]*(1-w)+sectors[row+1,i]*w

    pos=[]
    faces=[]
    coords=[]
    def point(p):
        pos.append(np.array(p,dtype=float))
        return len(pos)-1
    def quad(ids,uv):
        for ii in ((0,1,2),(0,2,3)):
            faces.append([ids[i] for i in ii])
            coords.append([uv[i] for i in ii])
    def strip(a,b,u,v,lo,hi):
        quad([a[0],a[1],b[1],b[0]],[(u,lo),(v,lo),(v,hi),(u,hi)])

    # Draped body below the arms. Compress the old tube slightly above the hem.
    waist=.555
    nx,ny=10,8
    rows=[]
    for j in range(nx+1):
        f=waist*j/nx
        row=[]
        for i in range(49):
            x,y,z=source(i,f)
            a=2*pi*i/48
            side=1 if i<24 else -1
            d=min(i,48-i)
            hem=exp(-19*f)
            g=(.0056+.011*hem+.0012*sin(10*f))*exp(-.45*d)
            x+=side*g
            x*=1+.063*hem-.028*sin(f*5)
            y+=hem*(.005*exp(-.74*d)+.0025*sin(4*a+1)+.0014*sin(7*a))
            # Bias folds towards the lower centre and the armhole, fade at the closures.
            factor=min(1,d*.4)
            fold=(.003*sin(6*a+1.7*f)+.0016*sin(10*a-4*f)+.00083*cos(16*a+6*f))
            fold+=.0037*sin(27*f+4*a)*exp(-((f-.22)/.18)**2)
            fold+=.0032*cos(21*f-5*a)*exp(-((f-.53)/.15)**2)
            x+=sin(a)*fold*factor
            z+=cos(a)*fold*factor
            z+=(.0043*sin(8*f-.63)+.0017*sin(a*3+5*f))*cos(a)
            row.append(point((x,y,z)))
        rows.append(row)

    def body_uv(i,j):
        # Same weave per half, split at the side seams.
        u=(i+12)%24
        return 48+60*u,1184-j*63
    def join(a,b,j,first,last):
        for i in range(first,last):
            lo=body_uv(i,j)[1]
            hi=body_uv(i,j+1)[1]
            u=body_uv(i,j)[0]
            strip((a[i],a[i+1]),(b[i],b[i+1]),u,u+60,lo,hi)
    for j in range(nx):
        join(rows[j],rows[j+1],j,0,48)

    # Four upper panels, physically shared shoulder seams. The top row turns
    # around the neck before continuing outwards to the shoulder.
    seams={}
    for side in (1,-1):
        for front in (True,False):
            sign=1 if front else -1
            start=(0 if side>0 else 48) if front else 24
            step=side*sign
            keys=[start+step*k for k in range(13)]
            last=rows[-1]
            for j in range(1,ny+1):
                t=j/ny
                layer={}
                for k,i in enumerate(keys):
                    shared=('rear',j) if not front and k==0 else (side,k)
                    use_shared=(not front and k==0) or (j==ny and k>=4)
                    if use_shared and shared in seams:
                        layer[i]=seams[shared]
                        continue
                    x,y,z=pos[rows[-1][i]]
                    w=k/12
                    if k<=4:
                        g=k/4
                        ex=.009+.046*sin(pi*g/2) if front else .055*sin(pi*g/2)
                        ey=top-(.083 if front else .025)*(1-g**1.35)
                        ez=sign*(.071 if front else .053)*cos(pi*g/2)
                    else:
                        h=(k-4)/8
                        ex=.055+.055*h
                        ey=top-.018*h**1.95
                        ez=0
                    wave=sin(pi*t)
                    arm=w**1.1
                    spring=wave**.68
                    x=x*(1-t)+side*(ex*t-.009*arm*spring)
                    ease=t+.64*t**3*(1-t)*min(1,k/4)
                    y=y*(1-ease)+ey*ease
                    z=z*(1-.39*wave*arm)*cos(t*pi/2)+ez*(1-cos(t*pi/2))
                    z+=sign*(.042*arm*spring+.0032*wave*sin(12*w+side+t*4)*sin(pi*w))
                    if not front and k==0:
                        x=0
                    layer[i]=point((x,y,z))
                    if use_shared:
                        seams[shared]=layer[i]
                join(last,layer,nx+j-1,min(keys),max(keys))
                last=layer

    # Walk the actual unpaired edges. One continuous binding around both fronts,
    # hem and neckline, and one around each armhole.
    # Project a fastening to the actual front of the garment.
    cloth=np.array(pos)[np.array(faces)]
    def z_at(x,y):
        a,b,c=cloth.transpose(1,0,2)
        u,v=b-a,c-a
        dx,dy=x-a[:,0],y-a[:,1]
        det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
        ok=abs(det)>1e-13
        det=np.where(ok,det,1)
        l=(dx*v[:,1]-dy*v[:,0])/det
        m=(dy*u[:,0]-dx*u[:,1])/det
        mask=ok&(l>=-1e-7)&(m>=-1e-7)&(l+m<=1.0000001)
        z=(a[:,2]+u[:,2]*l+v[:,2]*m)[mask].max()
        assert z>0
        return z

    ns=normals(np.array(pos),np.array(faces))
    free=set()
    for tri in faces:
        for a,b in zip(tri,tri[1:]+tri[:1]):
            if (b,a) in free:
                free.remove((b,a))
            else:
                free.add((a,b))
    edges=dict(free)
    assert len(free)==len(edges)
    perimeters=[]
    while edges:
        first=min(edges)
        path=[first]
        while edges[path[-1]]!=first:
            path.append(edges.pop(path[-1]))
        del edges[path[-1]]
        perimeters.append(path)
    assert sorted(map(len,perimeters))==[16,16,100]

    def tube(path,axes,width,depth,sides,v0,v1,closed,repeat=1):
        p=np.array(path)
        tangent=np.roll(p,-1,0)-np.roll(p,1,0)
        if not closed:
            tangent[0]=p[1]-p[0]
            tangent[-1]=p[-1]-p[-2]
        axis=unit(tangent)
        b=unit(np.cross(axes,axis))
        c=unit(np.cross(axis,b))
        rings=[]
        for j,o in enumerate(p):
            rings.append([point(o+b[j]*width[j]*cos(2*pi*i/sides)+c[j]*depth[j]*sin(2*pi*i/sides))
                          for i in range(sides)])
        if closed:
            p=np.vstack([p,p[0]])
            rings.append(rings[0])
        lengths=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
        for j,(prev,nxt) in enumerate(zip(rings,rings[1:])):
            u,v=lengths[j:j+2]/lengths[-1]*repeat
            for i in range(sides):
                ii=(i+1)%sides
                # Circumference then longitudinal axis for outward normals.
                lo,hi=[v0+(v1-v0)*k/sides for k in (i,i+1)]
                quad([prev[i],prev[ii],nxt[ii],nxt[i]],[(u,lo),(u,hi),(v,hi),(v,lo)])
        if not closed:
            for end in (0,-1):
                cap=rings[end][::(-1 if end==0 else 1)]
                for i in range(1,sides-1):
                    faces.append([cap[0],cap[i],cap[i+1]])
                    coords.append([(675+26*cos(2*pi*k/sides),(v0+v1)/2+26*sin(2*pi*k/sides))
                                   for k in (0,i,i+1)])

    for path in perimeters:
        count=len(path)
        guide=unit(ns[path]+.65*(np.roll(ns[path],1,0)+np.roll(ns[path],-1,0)))
        tube([pos[i] for i in path],guide,np.full(count,.0039),np.full(count,.0017),
             6,1232,1318,True,1536*(1 if count==16 else 3))

    # Three wooden toggles. Each loop turns over its toggle and returns through
    # the left panel. All dimensions and offsets are local to this garment.
    for r,j in enumerate((3,6,9)):
        center=(pos[rows[j][0]]+pos[rows[j][48]])*.5
        def local(x,y,z):
            return center+np.array((x,y,z))*.001
        # Rounded reinforcement tabs. Each returns slightly into the front panel.
        for side in (-1,1):
            cy=center[1]
            cx=(.023 if side==1 else -.030)
            wide=.014 if side==1 else .013
            high=.0096
            outer=[]
            for radius,rise in ((1.03,-.0018),(1.,.0012),(.87,.0024)):
                edge=[]
                for k in range(10):
                    a=2*pi*k/10
                    x=cx+wide*radius*cos(a)
                    y=cy+high*radius*sin(a)
                    edge.append(point((x,y,z_at(x,y)+rise)))
                outer.append(edge)
            for h,(near,far) in enumerate(zip(outer,outer[1:])):
                for i in range(10):
                    ii=(i+1)%10
                    strip((near[i],near[ii]),(far[i],far[ii]),i*20,i*20+20,1232+h*14,1246+h*14)
            for j1 in (0,2):
                mid=point((cx,cy,z_at(cx,cy)+(-.0016 if j1==0 else .0034)))
                edge=outer[j1] if j1 else outer[j1][::-1]
                for k in range(10):
                    faces.append([mid,edge[k],edge[(k+1)%10]])
                    coords.append([(275,1275)]+[(275+32*cos(i*pi/5),1275+15*sin(i*pi/5)) for i in (k,k+1)])
        dx=14.4
        levels=[-17,-16,-12,-3,3,12,16,17]
        radii=np.array([2.4,4.6,5.3,4.,4.,5.3,4.6,2.4])*.001
        off=(z_at(dx*.001,center[1])-center[2])*1000
        pin=[local(dx+y*(r-1)*.082,y,off+5.9+.007*y*y) for y in levels]
        tube(pin,(0,0,1),radii,radii,8,1336,1418,False,184)
        left=(z_at(-.030,center[1])-center[2])*1000
        cord=[(-30,5,left+.9),(-25,5,left+3.7),(-11,4,5.1),(3,3.3,7.4),(12,3,off+11),
              (17,2.6,off+11.7),(21,1,off+8),(21,-1.3,off+4.5),(17,-3.5,off+2.2),
              (11,-3.4,off+2.2),(2,-3.7,4),(-12,-4,4.6),(-26,-5,left+3.6),(-30,-5,left+.9)]
        radius=np.full(len(cord),.00162)
        tube([local(*p) for p in cord],(0,1,.16),radius,radius,6,1440,1520,False,410)
    return np.array(pos),np.array(faces),np.array(coords)/1536
