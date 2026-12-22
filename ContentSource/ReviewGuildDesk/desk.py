"""A visual variant of build_registration_desk. Coordinates in local metres."""
from math import cos, sin, pi
import bmesh
import bpy
from mathutils import Matrix, Vector
import numpy as np

OAK='M_OakPolished'
BRONZE='M_Bronze'
IRON='M_IronForged'


def prepare(src):
    def oak():
        # Two stains in one map. Preserve the original generator's directional pores.
        bc,h,r,m,ao=src.wood(11,(.59,.354,.196),(.194,.083,.036),.55,.22)
        rng=np.random.default_rng(257)
        line=src.fbm(rng,1.9,ax=22,ay=1)
        u,v=src.grid()
        rays=src.smooth(1.38,2.4,line)*src.smooth(-.4,1.1,src.fbm(rng,2.4))
        bc=bc*.70+np.array([.436,.251,.129])*.30
        bc*=1+.125*rays[...,None]
        bc*=src.lerp([.642,.606,.586],[1.,1.06,1.11],src.smooth(.48,.52,v))
        # Avoid a mechanical sheen on the wide boards.
        return bc,h*.8+.15*line,np.clip(r+.046*line,.37,.78),m,ao

    def bronze():
        # Restrict cold oxidation to isolated pits. Keep the plaque blank.
        bc,h,r,m,ao=src.metal(47,(.64,.433,.23),(.23,.29,.219),.011,.425,.92,True)
        rng=np.random.default_rng(945)
        lines=src.fbm(rng,1.35,ax=12,ay=1)
        mask=np.clip(1-m/.92,0,1)
        bc=src.lerp(bc,np.array([.548,.356,.168]),.78*mask)
        return bc*(1+.032*lines[...,None]),.44*h+.047*lines,np.clip(r-.2*mask,.34,.58),m+.59*mask,ao

    def feather():
        u,v=src.grid()
        f=src.fbm(np.random.default_rng(91),2)
        stripes=np.cos(2*pi*(v*92-abs(u-.5)*12+.24*f))
        tip=src.smooth(.68,.94,v+.035*f)
        tone=src.lerp((.677,.56,.37),(.218,.153,.097),tip)
        return tone*(.97+.054*stripes+.04*f)[...,None],.35*stripes,.68,0,1.

    src.MATERIALS[OAK]=(oak,.78,0)
    src.MATERIALS[BRONZE]=(bronze,.75,0)
    src.MATERIALS['M_Feather']=(feather,.64,0)
    src.MATERIALS['M_Ceramic']=(lambda:src.glaze(97,(.085,.196,.183)),.56,0)


def stain(ob,light):
    # Pack each board into one guarded band. Keep the offset and grain direction.
    layer=ob.data.uv_layers.active.data
    a,b=min(loop.uv.y for loop in layer),max(loop.uv.y for loop in layer)
    scale=min(.89,.417/max(b-a,.001))
    offset=(.75 if light else .25)+(.415-(b-a)*scale)*.38*sin(73*(a+b))
    for loop in layer:
        loop.uv.y=offset+(loop.uv.y-.5*(a+b))*scale
        loop.uv.x*=.85


def arch(src,cx,main):
    # A continuous machined profile, backed by the existing panel.
    # Each pair sets the radius inset and the depth of one lip or rebate.
    steps=[(0,.344),(0,.361),(.008,.371),(.017,.371),(.023,.363),
           (.025,.354),(.040,.354),(.055,.367),(.06,.369)]
    bm=bmesh.new()
    def outline(inset,d):
        w=.304-inset
        foot=.222+inset
        z=.839-inset
        rise=.103 if main else .075
        radius=(w*w+rise*rise)/(2*rise)
        points=[(-w+.036,foot),(w-.036,foot),(w,foot+.036)]
        for x in np.linspace(w,-w,15):
            points.append((x,z-radius+(radius*radius-x*x)**.5))
        points.append((-w,foot+.036))
        return [bm.verts.new((x,-d,h)) for x,h in points]
    rings=[outline(i,d) for i,d in steps]
    bm.faces.new(list(reversed(rings[0])))
    for a,b in zip(rings,rings[1:]):
        for i in range(len(a)):
            bm.faces.new((a[i-1],a[i],b[i],b[i-1]))
    bm.faces.new(rings[-1])
    return src.finish(bm,'Arc panel',OAK,Matrix.Translation((cx,0,0)),grain=2)


def quill(src):
    # Follow the master direction at the mouth. The vane twists with the rachis.
    origin=Vector((.24,-.04,1.10))
    axis=Vector((.18,.35,1)).normalized()
    across=Vector((1,0,-.18)).normalized()
    normal=axis.cross(across).normalized()

    def point(t):
        return (origin+axis*t+across*(.020*(t/.26)**2)-normal*(.007*(t/.26)**2)
                +Vector((0,0,.001851*(t/.26)**2)))
    ts=np.linspace(0,.26,22)
    shaft=src.tube('Quill shaft',[point(t) for t in ts],.0019,'M_Feather',
                   sides=8,radii=[.0022-.0018*(t/.26)**1.6 for t in ts],uv_scale=3)
    # The original tube unwrap gives a constant U on each cap.
    # Use an independent planar projection for both small end faces.
    shaft_uv=shaft.data.uv_layers.active.data
    for face in shaft.data.polygons:
        if len(face.vertices)>4:
            for i in face.loop_indices:
                delta=shaft.data.vertices[shaft.data.loops[i].vertex_index].co-face.center
                shaft_uv[i].uv=(.5+delta.dot(across)*15,.5+delta.dot(normal)*15)
    shaft.data.update()
    bm=bmesh.new()
    uv=bm.loops.layers.uv.verify()
    coords={}
    rings=[]
    # Unequal flags. Small splits are changes of outline, with closed edges.
    for i,t in enumerate(np.linspace(0,1,51)):
        root=point(.073+.187*t)
        turn=.62*t-.32
        tangent=across*cos(turn)+normal*sin(turn)
        width=.00036+.0164*sin(pi*(.05+.95*t))**.74*(1.17-.45*t)
        vs=[]
        for lateral,side in [(-1,0),(-.32,0),(0,0),(.32,0),(1,0),
                             (1,1),(.32,1),(0,1),(-.32,1),(-1,1)]:
            n=width*lateral*(.72 if lateral<0 else 1.)
            if lateral==1:
                n*={6:.46,14:.78,27:.44,28:.7,39:.87}.get(i,1.)
            if lateral==-1:
                n*={3:.69,11:.49,19:.84,32:.66,42:.78}.get(i,1.)
            p=root+tangent*n+axis*(.63*abs(n))
            p+=normal*(.0026*sin(pi*t)*abs(lateral)**2+.00054*(side-.5))
            vertex=bm.verts.new(p)
            vs.append(vertex)
            coords[vertex]=(.5+.46*lateral,.045+.92*t)
        rings.append(vs)
    for a,b in zip(rings,rings[1:]):
        for j in range(len(a)):
            bm.faces.new((a[j-1],a[j],b[j],b[j-1]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1])
    for face in bm.faces:
        for loop in face.loops:
            loop[uv].uv=coords[loop.vert]
    # Reproject end caps and the slim edges instead of collapsing UV area.
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    for face in bm.faces:
        if len(face.verts)>4:
            for loop in face.loops:
                co=loop.vert.co
                loop[uv].uv=(co.dot(across)*9,co.dot(normal)*9)
        elif len({coords[v][0] for v in face.verts})==1:
            for loop in face.loops:
                co=loop.vert.co
                loop[uv].uv=(co.dot(normal)*4,co.dot(axis)*4)
    return [shaft,src.finish(bm,'Split vane', 'M_Feather',uv=False)]


def adapt(src,parts):
    out=[]
    for ob in parts:
        name=ob.name.split('.')[0]
        if name in {'Raised field','Quill vane','Quill shaft'}:
            bpy.data.objects.remove(ob,do_unlink=True)
            continue
        if name in ('Plaque field','Bronze plaque','Plaque rivet'):
            ob.location.y-=.008
            if name=='Bronze plaque':
                ob.scale.y*=1.06
        if name.startswith('Top_'):
            # A level writing surface, keeping the original board seams and edge wear.
            for v in ob.data.vertices:
                if v.co.z>.024:
                    v.co.z=1.05-ob.location.z
            ob.data.update()
        if name=='Front rail' and ob.location.z>.5:
            ob.scale.x*=1.005
        if name=='Panel board':
            ob.scale.x*=1.022
        if name=='Corner strap front':
            ob.scale.x*=1.52
        if name=='Corner strap side':
            ob.scale.y*=1.23
        if name=='Plinth shoe':
            ob.scale.z*=1.06
        out.append(ob)

    def box(name,size,loc,mat=OAK,b=.004,seg=1):
        out.append(src.box(name,size,mat,loc,bevel=b,seg=seg))
    for x in (-.74,0,.74):
        out.append(arch(src,x,x==0))
    # Long shadow under the top and narrow highlight above the plinth.
    for z,h,d in ((.189,.028,.023),(.886,.032,.027),(.967,.037,.031)):
        box('Beaded rail',(2.129,d,h),(0,-.38,z),b=.008,seg=2)
    box('Base rim',(2.317,.742,.026),(0,0,.096),b=.007,seg=2)
    for x in (-.37,.37):
        box('Stile filet',(.032,.021,.574),(x,-.381,.537),b=.007,seg=2)
        for z in (.227,.843):
            box('Stop',(.108,.026,.046),(x,-.38,z),b=.007,seg=2)
            out.append(src.rivet('Peg',(x,-.393,z),(0,-1,0),BRONZE,.009,.005,12))
    for sign in (-1,1):
        for z in (.151,.926):
            x=sign*.978
            box('Hinge return',(.231,.012,.038),(x,-.382,z),IRON,.006,2)
            for dx in (-.087,.067):
                out.append(src.rivet('Clench',(x+sign*dx,-.388,z),(0,-1,0),IRON,.009,.005,10))
        box('Collar',(.115,.013,.045),(sign*1.11,-.38,.958),IRON,b=.004)
        box('Collar',(.115,.013,.044),(sign*1.11,-.38,.132),IRON,b=.004)
    # Two beads along the edges of the plaque. The writing field stays unobstructed.
    for z in (.567,.673):
        box('Plaque bead',(.272,.004,.0055),(0,-.380,z),BRONZE,b=.0015,seg=2)
    out.extend(quill(src))
    # Short ferrule and lip of the existing writing set, no new props.
    out.append(src.revolve('Ferrule',[(0,.025),(.013,.025),(.013,.030),
        (.012,.033),(.012,.036),(0,.036)],BRONZE,seg=20,loc=(.42,.06,1.05),uv_scale=6))
    out.append(src.torus('Lip',(.24,-.04,1.109),.018,.00135,BRONZE,seg=24))
    for ob in out:
        if ob.data.materials[0].name==OAK:
            name=ob.name.split('.')[0]
            stain(ob,name.startswith('Top_') or name in (
                'Arc panel','Side field','Breadboard','Beaded rail','Stile filet','Stop','Seal handle'))
    return out
