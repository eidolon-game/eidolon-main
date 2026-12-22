"""Build only the paired raptorial chains from the recovered static Mantis."""
from math import pi,cos,sin,radians
from pathlib import Path
import sys
import json
import struct
import bpy
from mathutils import Vector,Matrix,Quaternion

CLIP='Mantis18_Lower_095'
SIDES=((-1,'L'),(1,'R'))


def pivots(s):
    # Coordinates from make_lintel_mantis.py, local -Y towards the arena.
    return [Vector(p) for p in ((s*.154,.015,1.241),(s*.469,-.344,1.174),(s*.465,-.390,1.414))]


def spline(points,u):
    q=u*(len(points)-1)
    j=min(int(q),len(points)-2)
    t=q-j
    a,b,c,d=[points[max(0,min(j+i,len(points)-1))] for i in (-1,0,1,2)]
    return (2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)*.5


def shell(name,points,widths,depths,guide,n,m,material,edge=None):
    # A rounded dorsal ridge and a thin continuous ventral bevel.
    points=list(map(Vector,points))
    xyz=[]
    faces=[]
    coords=[]
    trim=[]
    for i in range(n+1):
        u=i/n
        p=spline(points,u)
        axis=(spline(points,min(1,u+.002))-spline(points,max(0,u-.002))).normalized()
        v=axis.cross(Vector(guide)).normalized()
        w=v.cross(axis)
        width=spline(widths,u)
        depth=spline(depths,u)
        assert min(width,depth)>0
        for j in range(m):
            angle=2*pi*j/m
            x,y=cos(angle),sin(angle)
            ridge=1-.38*x if edge else 1.
            xyz.append(p+w*width*x+v*depth*y*ridge)
            if i==n:
                continue
            a=i*m+j
            b=i*m+(j+1)%m
            faces.append((a,b,b+m,a+m))
            coords.append([(j/m,u),((j+1)/m,u),((j+1)/m,(i+1)/n),(j/m,(i+1)/n)])
            trim.append(edge is not None and min(j,m-1-j)<2 and i>=3)
    for loop in (list(reversed(range(m))),list(range(n*m,(n+1)*m))):
        faces.append(loop)
        coords.append([(.5+.38*cos(2*pi*j/m),.5+.38*sin(2*pi*j/m)) for j in loop])
        trim.append(False)
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(xyz,[],faces)
    mesh.update()
    assert not mesh.validate()
    ob=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(ob)
    mesh.materials.append(material)
    if edge:
        mesh.materials.append(edge)
    uv=mesh.uv_layers.new(name='UVMap')
    for f,co,light in zip(mesh.polygons,coords,trim):
        f.material_index=int(light)
        f.use_smooth=len(co)==4
        for idx,xy in zip(f.loop_indices,co):
            uv.data[idx].uv=xy
    return ob


def replace_blade(sc,s):
    old=sc.objects[f'Curved raptorial blade {s}']
    edge=sc.objects[f'Blade tooth {s} 0'].data.materials[0]
    outer=old.data.materials[0]
    joint=sc.objects[f'Raptorial upper arm {s}'].data.materials[0]
    for obj in [old]+[sc.objects[f'Blade tooth {s} {i}'] for i in range(4)]:
        bpy.data.objects.remove(obj,do_unlink=True)
    # Trace the same folded silhouette, carrying its base into the existing hinge.
    path=[(s*x,y,z) for x,y,z in [
        (.465,-.376,1.372),(.459,-.410,1.442),(.438,-.454,1.548),
        (.404,-.459,1.665),(.354,-.415,1.770),(.300,-.329,1.846),(.259,-.220,1.882)]]
    widths=[.026,.066,.081,.071,.052,.029,.002]
    depths=[.023,.043,.043,.034,.023,.013,.0018]
    guide=Vector((-.67*s,-.76,0))
    shell(f'Crescent {s}',path,widths,depths,guide,34,16,outer,edge)
    line=list(map(Vector,path))
    for i,(u,length) in enumerate(((.24,.083),(.363,.099),(.493,.079),(.615,.058))):
        p=spline(line,u)
        w=spline(widths,u)
        forward=(spline(line,u+.01)-spline(line,u-.01)).normalized()
        inward=(guide-forward*forward.dot(guide)).normalized()
        start=p+inward*w*.56
        tip=p+inward*(w+length)+forward*.040
        section=[start,start+inward*.041,start.lerp(tip,.77)-forward*.011,tip]
        scale=(1,.99,.80,.62)[i]
        radii=[r*scale for r in (.028,.022,.011,.0017)]
        shell(f'Barb {s} {i}',section,radii,radii,forward,8,10,edge)
    c=pivots(s)[2]
    theta=[pi*(.015+.97*i/12) for i in range(13)]
    cup=[c+Vector((0,0,-.068*cos(a))) for a in theta]
    shell(f'Carpal cup {s}',cup,[.071*sin(a) for a in theta],
          [.079*sin(a) for a in theta],(1,0,0),12,20,joint)


def seat_tips(sc):
    # The six existing tarsal cones stop about 8.62 mm above local z=0.
    # Extend just the terminal ring, without moving any shin, socket or pivot.
    for ob in sc.objects:
        if not ob.name.startswith('Clinging foot '):
            continue
        m=ob.matrix_world
        dz=min((m@v.co).z for v in ob.data.vertices)
        assert .008<dz<.009
        for v in ob.data.vertices:
            if v.co.z>0:
                v.co-=m.to_3x3().inverted()@Vector((0,0,dz))
        if ob.data.has_custom_normals:
            ob.data.normals_split_custom_set([(0,0,0)]*len(ob.data.loops))
        ob.data.update()


def assigned(name):
    for s,label in SIDES:
        if name.startswith((f'Raptorial upper arm {s}',f'Raptorial elbow {s}',f'Blade hinge {s} ')):
            return 'Upper_'+label
        if name in (f'Raptorial folding joint {s}',f'Carpal cup {s}'):
            return 'Fold_'+label
        if name.startswith((f'Crescent {s}',f'Barb {s} ')):
            return 'Blade_'+label
    return 'Root'


def rig(sc):
    meshes=[o for o in sc.objects if o.type=='MESH']
    for ob in meshes:
        ob.vertex_groups.new(name=assigned(ob.name)).add(range(len(ob.data.vertices)),1.,'REPLACE')
        ob.data.uv_layers.active.name='UVMap'
    bpy.ops.object.select_all(action='SELECT')
    bpy.context.view_layer.objects.active=sc.objects['Crescent 1']
    bpy.ops.object.join()
    skin=bpy.context.object
    tri=skin.modifiers.new("Triangulate caps","TRIANGULATE")
    tri.keep_custom_normals=True
    bpy.ops.object.modifier_apply(modifier=tri.name)
    skin.name='Mantis18'
    assert len(skin.data.materials)==7
    bpy.ops.object.select_all(action='DESELECT')
    data=bpy.data.armatures.new('Mantid')
    arm=bpy.data.objects.new('Mantid',data)
    sc.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    root=data.edit_bones.new('Root')
    root.head=(0,0,0)
    root.tail=(0,.1,0)
    for s,label in SIDES:
        parent=root
        for role,pivot in zip(('Upper','Fold','Blade'),pivots(s)):
            b=data.edit_bones.new(role+'_'+label)
            b.head=pivot
            b.tail=pivot+Vector((0,.1,0))
            b.parent=parent
            parent=b
    bpy.ops.object.mode_set(mode='OBJECT')
    skin.parent=arm
    skin.modifiers.new('Rigid chitin','ARMATURE').object=arm
    return arm


def ease(t,a,b):
    w=max(0.,min(1.,(t-a)/(b-a)))
    return w*w*(3-2*w)


def orientation(axis,degrees):
    return Quaternion(Vector(axis),radians(degrees))


def motion(arm):
    for f in range(58):
        for s,label in SIDES:
            t=f/60
            ready=ease(t,0,.145)
            lead=ease(t,.110,.57)
            fold=ease(t,.155,.67)
            sweep=ease(t,.19+.016*s,.715+.016*s)
            check=ease(t,.72,.89)
            ax=orientation((1,0,0),-4*ready+27*lead-2*check)
            yaw=orientation((0,0,1),s*(5*ready+17*lead-2*check))
            upper=yaw@ax
            elbow=yaw@orientation((1,0,0),-4*ready+66*fold-3*check)
            tip=orientation((0,0,1),s*(6*ready-39*sweep+2*check))@orientation(
                (1,0,0),-5*ready+154*sweep-6*check)
            tip=tip@orientation((-.206*s,.170,.468),s*64*sweep)
            prev=Quaternion()
            for name,q in zip(('Upper','Fold','Blade'),(upper,elbow,tip)):
                bone=arm.pose.bones[name+'_'+label]
                bone.rotation_mode='QUATERNION'
                bone.rotation_quaternion=prev.inverted()@q
                bone.keyframe_insert(data_path='rotation_quaternion',frame=f)
                prev=q
    act=arm.animation_data.action
    act.name=CLIP
    for fc in act.fcurves:
        for k in fc.keyframe_points:
            k.interpolation='LINEAR'


def compact(path):
    # Eliminate constant keys, redundant attributes on untextured eyes and
    # the identity parent of the skinned node. Never change an image payload.
    raw=path.read_bytes()
    n=struct.unpack_from('<I',raw,12)[0]
    d=json.loads(raw[20:20+n])
    old=raw[28+n:]
    arm=d['nodes'][-1]
    assert set(arm)=={'children','name'} and arm['name']=='Mantid'
    assert d['scenes'][0]['nodes']==[len(d['nodes'])-1]
    d['scenes'][0]['nodes']=arm['children']
    d['nodes'].pop()
    animation,=d['animations']
    samplers,channels=[],[]
    for ch in animation['channels']:
        sm=animation['samplers'][ch['sampler']]
        target=ch['target']
        if d['accessors'][sm['input']]['count']==2:
            acc=d['accessors'][sm['output']]
            view=d['bufferViews'][acc['bufferView']]
            values=struct.unpack_from('<'+('8f' if acc['type']=='VEC4' else '6f'),old,view['byteOffset'])
            k=len(values)//2
            defaults={'scale':[1,1,1],'rotation':[0,0,0,1],'translation':[0,0,0]}
            rest=d['nodes'][target['node']].get(target['path'],defaults[target['path']])
            assert max(abs(a-b) for a,b in zip(values,rest*2))<1e-6
            continue
        assert target['path']=='rotation'
        ch['sampler']=len(samplers)
        samplers.append(sm)
        channels.append(ch)
    assert len(channels)==6
    animation.update(channels=channels,samplers=samplers)
    # Preserve B's slot order even if the eyes were rebuilt after the membranes.
    if d['materials'][5]['name']=='Mottled wing membrane':
        assert d['materials'][6]['name']=='Amber compound eyes'
        d['materials'][5:]=reversed(d['materials'][5:])
        parts=d['meshes'][0]['primitives']
        for p in parts:
            if p['material'] in (5,6):
                p['material']=11-p['material']
        parts.sort(key=lambda p:p['material'])
    refs=[]
    packed={}
    for prim in d['meshes'][0]['primitives']:
        attrs=prim['attributes']
        if 'COLOR_0' in attrs:
            # Drop plain white. Quantize pigment only, never position, UV or weights.
            import numpy as np
            a=d['accessors'][attrs['COLOR_0']]
            v=d['bufferViews'][a['bufferView']]
            i=v['byteOffset']
            assert a['componentType']==5123 and a['normalized'] and a['type']=='VEC4'
            assert v['byteLength']==a['count']*8 and not a.get('byteOffset',0)
            colors=np.frombuffer(old,'<u2',offset=i,count=a['count']*4)
            if colors.min()==65535:
                del attrs['COLOR_0']
            else:
                packed[i]=np.rint(colors/257.).astype('u1').tobytes()
                v['byteLength']=len(packed[i])
                a['componentType']=5121
        mat=d['materials'][prim['material']]
        if 'normalTexture' not in mat:
            assert mat['name']=='Amber compound eyes' and 'Texture' not in str(mat)
            del attrs['TANGENT'],attrs['TEXCOORD_0']
        refs.append((prim,'indices'))
        refs.extend((attrs,key) for key in attrs)
    refs.append((d['skins'][0],'inverseBindMatrices'))
    refs.extend((s,k) for s in samplers for k in ('input','output'))
    def remap(key,pointers):
        indices=sorted({obj[idx] for obj,idx in pointers})
        order={n:i for i,n in enumerate(indices)}
        d[key]=[d[key][i] for i in indices]
        for obj,idx in pointers:
            obj[idx]=order[obj[idx]]
    remap('accessors',refs)
    remap('bufferViews',[(x,'bufferView') for x in d['accessors']+d['images']])
    data=bytearray()
    for view in d['bufferViews']:
        pos=view.get('byteOffset',0)
        data.extend(bytes(-len(data)%4))
        view['byteOffset']=len(data)
        data.extend(packed.get(pos,old[pos:pos+view['byteLength']]))
    d['buffers'][0]['byteLength']=len(data)
    data.extend(bytes(-len(data)%4))
    js=json.dumps(d,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(data),len(js),b'JSON')+
                     js+struct.pack('<I4s',len(data),b'BIN'+bytes(1))+data)


def build(path,out,refine=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=60
    sc.frame_start=0
    sc.frame_end=57
    bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
    assert len(sc.objects)==84
    bpy.context.view_layer.update()
    seat_tips(sc)
    for s,_ in SIDES:
        replace_blade(sc,s)
    if refine:
        assert str(refine)=='refine'
        sys.dont_write_bytecode=True
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from finish import apply
        apply(sc,shell)
    arm=rig(sc)
    motion(arm)
    sc.frame_set(0)
    bpy.ops.export_scene.gltf(filepath=str(out.resolve()),export_format='GLB',
        export_tangents=True,export_animations=True,export_animation_mode='ACTIONS',
        export_force_sampling=True,export_frame_range=True,export_def_bones=True,
        export_optimize_animation_size=True,export_skins=True,
        **({'export_vertex_color':'ACTIVE'} if refine else {}))
    compact(out)
    assert out.stat().st_size-path.stat().st_size<=3*1024**2


if __name__=='__main__':
    build(*(Path(p) for p in sys.argv[sys.argv.index('--')+1:]))
