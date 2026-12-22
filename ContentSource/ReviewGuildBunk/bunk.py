"""Adapt the existing recruit bed for the specified Guild dormitory envelope.
Coordinates are local Blender metres. All finish maps start with the Eidolon recipe.
"""
from math import cos, sin, pi, exp
import numpy as np

import bpy
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree

OAK='M_OakWorn'
IRON='M_IronForged'
RISE=1.012


def prepare(src):
    # Keep the material families, adjusting the value separation under low light.
    src.MATERIALS[OAK]=(lambda:src.wood(23,(.59,.381,.208),(.187,.084,.031),
                                      .59,.37,grey=.11),.85,0)
    def wool():
        bc,h,r,m,ao=src.fabric(71,(.493,.141,.078),87,.94,fuzz=.78,twill=True)
        u,v=src.grid()
        # Dyed borders in the weave, no insignia or extra material.
        d=np.minimum(u,1-u)
        t=np.minimum(v,1-v)
        trim=np.minimum(d,t)
        def band(c,w):
            return 1-src.smooth(w,w+.002,abs(trim-c))
        stripe=(.76*band(.069,.010)+.54*band(.047,.002)+.54*band(.092,.002))
        stitch=band(.028,.002)*src.smooth(-.35,.35,np.cos(2*pi*98*(u+v)))
        bc*=1-.29*band(.07,.032)[:,:,None]
        bc=src.lerp(bc,np.array([.80,.572,.315])*(.77+.25*h[:,:,None]),stripe+.47*stitch)
        return bc,h+.16*stitch,r,m,ao
    src.MATERIALS['M_Wool']=(wool,1.,0)
    # The hidden underside of each mattress needs less sampling than the close-up original.
    original=src.lattice_box
    def lattice(name,*args,**kw):
        if name=='Mattress':
            kw['div']=(32,13,3)
        return original(name,*args,**kw)
    src.lattice_box=lattice


def attach(ob,shift=(0,0,0),scale=(1,1,1)):
    ob.matrix_world=Matrix.Translation(shift) @ Matrix.Diagonal((*scale,1)) @ ob.matrix_world
    return ob


def copy(ob):
    other=ob.copy()
    other.data=ob.data.copy()
    bpy.context.collection.objects.link(other)
    return other


def surface(ob):
    p=[ob.matrix_world @ v.co for v in ob.data.vertices]
    bvh=BVHTree.FromPolygons(p,[p.vertices[:] for p in ob.data.polygons])
    def elevation(x,y):
        hit=bvh.ray_cast((x,y,3),(0,0,-1))[0]
        return hit.z if hit else 0.
    return elevation


def linen(src,original,elevation,level):
    # Ease in the bottom to sit on the ticking and pinch the ends of the pillow.
    shift=.018 if level else -.022
    ob=attach(original,(0,shift,level*RISE+.014),(1,.94,1))
    inv=ob.matrix_world.inverted()
    for vert in ob.data.vertices:
        x,y,z=ob.matrix_world @ vert.co
        a=(x-.72)/.17
        b=(y-shift)/.29
        belly=max(0,1-a*a)*max(0,1-b*b)
        h=z-level*RISE
        # The corners settle under their own weight.
        z-=.021*(1-belly)
        if h>.56:
            z+=.028*belly-.019*exp(-((a-.07)**2+(b*1.15)**2)*4)
            z+=.006*sin(14*b+3*a+level)*abs(a)**3
        if h<.554:
            z=max(elevation(x,y)+.0025,z-.020*belly)
        vert.co=inv @ Vector((x,y,z))
    ob.data.update()
    return ob


def cover(src,level,elevation):
    # Recut the original sheet on the narrower mattress. Rows go head to foot,
    # columns over one hanging edge, across the top and down the other side.
    rows,cols=((32,31),(27,27))[level]
    pts=np.empty((rows,cols,3))
    profile=np.array([(0,.499),(.275,.493),(.33,.485),(.356,.484),
                      (.395,.468),(.414,.426),(.420,.378),(.420,.227)])
    arc=np.r_[0,np.linalg.norm(np.diff(profile,axis=0),axis=1).cumsum()]
    arc/=arc[-1]
    for i,s in enumerate(np.linspace(0,1,rows)):
        for j,t in enumerate(np.linspace(-1,1,cols)):
            side=-1 if t<0 else 1
            a=abs(t)
            # Different folded-back edges on the two levels, with rounded returns.
            head=(.389 if level else .444)+.022*sin(3*t+level)+.026*t
            x=head*(1-s)-.849*s
            y,z=[np.interp(a,arc,profile[:,n]) for n in (0,1)]
            hip=np.clip((a-.46)/.25,0,1)
            hem=np.clip((a-.71)/.29,0,1)
            f=sin(11*x+1.6*t+level*2.4)+.57*cos(24*x-2*t+level)
            fold=exp(-((x+.16+.21*t+.23*level)/.09)**2)
            close=exp(-((x+.52-.14*t-.10*level)/.048)**2)
            z+=level*RISE
            z+=max(0.,.009+.005*f+.025*fold+.012*close)*(1-hip)
            z+=(.022+.009*sin(6*t))*exp(-((s-.058)/.05)**2)*(1-hip)
            # Longitudinal drape hangs lower on the near side of the lower berth.
            # Keep the return descending even where the upper foot corner lifts.
            lift=.046+.034*level+.022*side+.021*f+.021*fold+.057*s**6
            z+=hem*min(.136,lift)
            y+=hip*(.009*f+.008*fold)+.012*hem*sin(7*x+.85*side+level)
            y=min(y,.443)
            if a>.67:
                y=max(y,.401)
            if a<.54:
                z=max(z,elevation(x,y*side)+.012)
            pts[i,j]=(x,y*side,z)
    cloth=src.sheet('Wool '+str(level),pts,.010,'M_Wool')
    uv=cloth.data.uv_layers.active.data
    # The source uses the same UV for the upper and lower rims. Open side UVs
    # inward into the unpatterned selvedge and leave a filtering margin.
    n=2*(rows-1)*(cols-1)
    for face in cloth.data.polygons:
        loops=face.loop_indices
        if face.index<n:
            for idx in loops:
                uv[idx].uv=uv[idx].uv*.973+Vector((.0135,.0135))
        else:
            a,b,c,d=[uv[k].uv.copy() for k in loops]
            for k,point in zip(loops,[a,b,c,d]):
                v=cloth.data.loops[k].vertex_index
                scale=.973 if v<rows*cols else .994
                uv[k].uv=(point-Vector((.5,.5)))*scale+Vector((.5,.5))
    cloth.data.update()
    return cloth


def settle(ob,base):
    # Find the lowest vertical position above the support within 0.01 mm,
    # then allow clearance for the glTF triangulation.
    def triangles(part):
        part.data.calc_loop_triangles()
        return [tuple(f.vertices) for f in part.data.loop_triangles]
    tree=BVHTree.FromPolygons([base.matrix_world @ p.co for p in base.data.vertices],
                              triangles(base),all_triangles=True)
    coords=[ob.matrix_world @ p.co for p in ob.data.vertices]
    faces=triangles(ob)
    def touches(dz):
        other=BVHTree.FromPolygons([(x,y,z+dz) for x,y,z in coords],faces,all_triangles=True)
        return bool(tree.overlap(other))
    lo,hi=-.029,.03
    assert touches(lo) and not touches(hi)
    for i in range(13):
        mid=(lo+hi)/2
        if touches(mid):
            lo=mid
        else:
            hi=mid
    return attach(ob,(0,0,hi+.00065))


def adapt(src,original):
    groups={}
    for ob in original:
        groups.setdefault(ob.name.split('.')[0],[]).append(ob)
    result=[]
    # Four continuous stiles, the original cap profile and both sets of rails.
    for ob in groups['Post']:
        h=max(v.co.z for v in ob.data.vertices)-min(v.co.z for v in ob.data.vertices)
        attach(ob,scale=(.985,.92,1.858/h))
        ob.location.z=.929
        result.append(ob)
    for ob in groups['Post cap']:
        attach(ob,scale=(.985,.92,1.4))
        ob.location.z=1.879
        result.append(ob)
    for name in ('Side rail','Slat ledger','Slat','End rail top','End rail low','End board'):
        for ob in groups[name]:
            if name in ('End rail top','End board') and ob.location.x<0:
                continue
            for level in (0,1):
                elem=copy(ob)
                k={'Side rail':.844,'Slat':.845,'Slat ledger':.848}.get(name,.908)
                attach(elem,(0,0,RISE*level),(1.0 if name=="Side rail" else .987,k,1))
                if name=='End rail top' and level:
                    elem.location.z=1.846
                result.append(elem)
    for level in (0,1):
        mattress=attach(copy(groups['Mattress'][0]),(0,0,level*RISE),(.974,.836,1))
        # Flatten the bottom where the straw rests on the tops of the slats.
        inv=mattress.matrix_world.inverted()
        for v in mattress.data.vertices:
            p=mattress.matrix_world@v.co
            p.z=max(p.z,.3263+level*RISE)
            v.co=inv@p
        mattress.data.update()
        elevation=surface(mattress)
        pillow=linen(src,copy(groups['Pillow'][0]),elevation,level)
        cloth=cover(src,level,elevation)
        result.extend([mattress,settle(pillow,mattress),settle(cloth,mattress)])
    # Fixed foot ladder integrated in the end frame. Not an interaction.
    def timber(name,size,loc,material=OAK,b=.005,seg=1,**kw):
        result.append(src.box(name,size,material,loc,bevel=b,seg=seg,**kw))
    def pin(loc,direction,r=.011):
        result.append(src.rivet('Clench',loc,direction,IRON,radius=r,height=.006,seg=8))
    for sign in (-1,1):
        timber('Ladder cheek',(.066,.052,1.044),(-.951,sign*.225,.852),b=.007,seg=2)
        for z in (.617,.923,1.227):
            pin((-.983,sign*.225,z),(-1,0,0))
    for z in (.617,.923,1.227):
        timber('Worn tread',(.073,.416,.046),(-.951,0,z),b=.008,seg=2,wear=.0009)
    # Leave the top of the ladder open. Each long guard seats directly in the posts.
    for side in (-1,1):
        timber('Guard', (1.848,.052,.093),(0,side*.389,1.773),b=.009,seg=2,bend=-.004)
        timber('Guard lip', (1.84,.058,.024),(0,side*.389,1.819),b=.006,seg=2,bend=-.004)
        for sx in (-1,1):
            x,y=sx*.946,side*.396
            for z in (.326,1.338,1.774):
                timber('Iron binding',(.094,.091,.058),(x,y,z),IRON,.004)
                pin((x,side*.441,z),(0,side,0))
                pin((sx*.993,y,z),(sx,0,0),.009)
            timber('Foot shoe',(.1,.098,.081),(x,y,.05),IRON)
            for z in (.124,1.843):
                timber('Stopped bead',(.094,.09,.022),(x,y,z),b=.004)
    for ob in original:
        if ob not in result:
            bpy.data.objects.remove(ob,do_unlink=True)
    return result
