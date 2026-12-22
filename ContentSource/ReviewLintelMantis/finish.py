"""Pass C. Local hard-shell transitions on B's rigid groups, no new material or image."""
from math import cos, sin, pi, exp
import bpy
from mathutils import Vector


def pigment(ob,fn):
    mesh=ob.data
    layer=mesh.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
    mesh.color_attributes.active_color_index=0
    for i,v in enumerate(mesh.vertices):
        layer.data[i].color=(*[max(0,min(c,1)) for c in fn(i,ob.matrix_world@v.co)],1)
    mesh.update()


def remove(sc,name):
    ob=sc.objects[name]
    mat=ob.data.materials[0]
    bpy.data.objects.remove(ob,do_unlink=True)
    return mat


def mottled(p):
    x,y,z=p
    return (.78+.12*sin(134*x+88*z+sin(y*177)*2)+.13*sin(313*z+121*y-246*x)
            +.07*cos(77*y+66*x-23*z))


def eyes(sc,s,shell,green):
    # The broadest part sits below the outer corner. Tip the ocular surface outward.
    amber=remove(sc,f'Compound eye {s}')
    remove(sc,f'Beveled ommatidia {s}')
    shader=amber.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Roughness'].default_value=.273
    shader.inputs['Base Color'].default_value=(.235,.083,.019,1)
    center=Vector((s*.161,-.262,1.346))
    axis=Vector((s*.41,-.91,.065)).normalized()
    guide=Vector((.91,.41*s,.282*s))
    up=axis.cross(guide).normalized()
    along=up.cross(axis)
    # Ocular arch narrows towards the jaw. The last ring curls under the lens.
    for lens in (False,True):
        if lens:
            name=f'Compound eye {s}'
            stations=[-.04,.073]
            radii=[.098,.098]
            height=[.054,.054]
            n,m=22,44
        else:
            name=f'Orbital lip {s}'
            stations=[-.063,-.031,-.002,.018,.026,.028]
            radii=[.074,.111,.118,.113,.103,.077]
            height=[.048,.064,.072,.069,.057,.035]
            n,m=10,32
        path=[center+axis*k for k in stations]
        ob=shell(name,path,radii,height,guide,n,m,amber if lens else green)
        def color(i,p):
            u=(i//m)/n
            a=(i%m)*2*pi/m
            lateral=s*cos(a)
            high=sin(a)
            # Taper the medial corner, lift the external ridge. Very slight alternating
            # relief breaks up the reflection without painting light into the export.
            v=ob.data.vertices[i]
            if lens:
                # Scale the taper with each ring. Collapse the relief at the pole
                # so it cannot fold through the centre of the cornea.
                angle=pi*(.705-.693*u)
                r=sin(angle)
                v.co=center+axis*(.073*cos(angle))
                v.co+=r*(along*(.098*cos(a))+up*(.054*high))
                v.co.z+=r*(.013*high*lateral-.009*lateral*lateral)
                v.co+=axis*(.00083*sin(i*39.47+s)*sin(pi*u)*r)
                light=exp(-((r-.781)/.196)**2)
                pigment=(.046+.91*light)*(.73-.26*high)*(.815+.18*cos(i*32.32+4*s))
                return (pigment,pigment*(.74-.22*high),pigment*.45+.066)
            v.co.z+=.013*high*lateral-.009*lateral*lateral
            v.co.z+=.012*max(0,high)*(.7+.3*lateral)
            k=(.13+.72*exp(-((u-.58)/.22)**2))*mottled(p)
            return (k*.93,k*.89,k*.77)
        pigment(ob,color)


def chest(sc,shell):
    bone=remove(sc,'Ventral keel')
    for s in (-1,1):
        for i in range(4):
            remove(sc,f'Laminar Thoracic rib {s} {i}')
    # Transverse sternites: a recessed root under the plate above, a returned lip
    # and a continuous median keel. Narrow the fan towards the abdomen.
    for i,(base,span,h,reach) in enumerate([
            (.766,.166,.078,.178),(.879,.202,.081,.202),
            (1.001,.218,.085,.225),(1.135,.235,.094,.235)]):
        path=[]
        depths=[]
        heights=[]
        for j in range(-8,9):
            t=abs(j/8)
            path.append((j/8*span,0,0))
            depths.append(.014+.049*(1-t**3)+.016*exp(-t*9))
            heights.append(h*(1-.77*t**4))
        n,m=36,16
        ob=shell('Sternite '+str(i),path,depths,heights,(0,-1,0),n,m,bone)
        def color(j,p):
            t=abs(2*(j//m)/n-1)
            a=j%m*2*pi/m
            lower=sin(a)
            central=exp(-t*16)
            flank=exp(-((t-.71)/.135)**2)
            v=ob.data.vertices[j]
            v.co.y+=-reach+.058+(.152+.040*i/3)*t**2.5
            v.co.y-=max(0,cos(a))*(.011*central+.013*flank+.002*sin(t*36+i))
            v.co.z+=base-.046+(.078+.012*i)*t**.85+.009*sin(pi*t*1.5+i*.41)
            v.co.z-=max(0,lower)*(.013*central+.012*flank)
            v.co.x*=1+.043*lower
            rim=exp(-((lower-.71)/.21)**2)
            band=exp(-((lower+.52)/.22)**2)
            k=(.19+.27*central+.18*flank+.52*rim-.14*band)*mottled(v.co)
            k*=.36+.64*max(0,cos(a))
            return (k*(.62+rim*.62),k,k*(1.02-rim*.39))
        pigment(ob,color)


def arm(sc,s,shell):
    green=remove(sc,f'Raptorial upper arm {s}')
    remove(sc,f'Raptorial elbow {s}')
    remove(sc,f'Carpal cup {s}')
    def sheath(name,stations,guide,n=17,m=16):
        xyz=[(s*x,y,z) for x,y,z,w,d in stations]
        ob=shell(name,xyz,[k[3] for k in stations],[k[4] for k in stations],
                 guide,n,m,green)
        def color(i,p):
            u=(i//m)/n
            a=i%m*2*pi/m
            ridge=max(0,cos(a))**7
            v=ob.data.vertices[i]
            v.co+=Vector(guide)*(.017*ridge*sin(pi*u))
            k=(.16+.54*sin(pi*u)+.44*ridge+.17*cos(5*a+.9*u))*mottled(p)
            return (k*(.82+.48*ridge),k,k*(.95-.30*ridge))
        pigment(ob,color)
    sheath(f'Raptorial upper arm {s}',[
        (.126,.047,1.224,.036,.041),(.174,-.013,1.239,.083,.067),
        (.237,-.095,1.233,.086,.072),(.31,-.189,1.198,.058,.056),
        (.399,-.276,1.158,.046,.043),(.467,-.342,1.172,.034,.033)],
        (0,-.21,.977))
    # Proximal shield flares off the shoulder onto the humeral taper.
    sheath(f'Raptorial upper arm {s} shield',[
        (.142,.023,1.237,.061,.055),(.191,-.016,1.256,.092,.089),
        (.25,-.08,1.268,.081,.091),(.303,-.147,1.252,.057,.065),
        (.349,-.202,1.227,.024,.037),(.379,-.215,1.222,.003,.004)],
        (0,-.51,.86))
    sheath(f'Raptorial elbow {s}',[
        (.355,-.243,1.166,.026,.027),(.404,-.297,1.16,.057,.052),
        (.469,-.344,1.174,.075,.073),(.499,-.374,1.188,.072,.058),
        (.519,-.402,1.179,.043,.036),(.539,-.426,1.166,.002,.002)],
        (0,-.65,-.76))
    sheath(f'Carpal cup {s}',[
        (.467,-.368,1.309,.021,.036),(.468,-.38,1.379,.055,.057),
        (.465,-.397,1.408,.067,.061),(.462,-.421,1.44,.058,.047),
        (.456,-.435,1.475,.043,.033),(.448,-.441,1.512,.004,.004)],
        (s*.78,-.625,0))



def apply(sc,shell):
    green=sc.objects['Head'].data.materials[0]
    chest(sc,shell)
    for side in (-1,1):
        eyes(sc,side,shell,green)
        arm(sc,side,shell)
    for ob in sc.objects:
        if ob.data.color_attributes:
            continue
        def color(i,p):
            if ob.name in ('Vertical thorax','Head') or ob.name.startswith(('Leg hinge','Femur')):
                k=mottled(p)
                if ob.name.startswith('Leg hinge'):
                    k*=.37
                if ob.name=='Vertical thorax':
                    k*=.43
                if ob.name=='Head':
                    k*=.62+.29*cos(p.x*43+sin(80*p.z))
                return (k*.88,k,k*.86)
            return (1,1,1)
        pigment(ob,color)
