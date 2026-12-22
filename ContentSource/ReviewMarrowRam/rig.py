"""Marrow Ram. Bake two forefoot strokes with a two-link solve on each leg."""
from math import radians, sqrt, sin, cos, pi
from pathlib import Path
import sys
import json
import struct
import bpy
from mathutils import Vector,Quaternion

# Front is local -Y. A left forefoot (+X) is on the viewer's right head-on.
LIMBS=[(s,k,('Fore' if k==0 else 'Hind')+('_L' if s==1 else '_R')) for s in (1,-1) for k in (0,1)]
CENTER=Vector((0,0,.87))
HEAD=Vector((0,-.619,.891))
CLIP='Ram19_TwoScrapes_115'


def joints(s,k):
    # Original world centres from make_marrow_ram.py, basis same as the imported GLB.
    y=(-.565,.762)[k]
    return [Vector(p) for p in [(s*(.467,.431)[k],y,.923),
            (s*(.716,.616)[k],y+(-.063,.139)[k],.515),
            (s*(.784,.689)[k],y+(-.147,.035)[k],.122)]]


def group(name):
    if name.startswith(('Low neck','Underslung muzzle','Orbital ridge','Eye ',
                        'Offset brow','Jaw tusk','Cranial wedge','Forehead median')):
        return 'Head'
    for s,k,label in LIMBS:
        tag=f' {s} {k}'
        if name=='Upper leg'+tag:
            return 'Upper_'+label
        if name in ('Lower leg'+tag,'Kneecap'+tag) or name.startswith('Knee strain'+tag+' '):
            return 'Shank_'+label
        if name.startswith('Cloven hoof'+tag+' '):
            return 'Hoof_'+label
    return 'Barrel'


def tendon(ob):
    # The original fibres had exposed cut ends. Follow the cap in shank space
    # so that neither end lifts out when the upper leg folds above it.
    _,_,s,k,_,f=ob.name.split()
    s,k,f=int(s),int(k),int(f)
    knee=joints(s,k)[1]
    mat=ob.matrix_world
    inv=mat.inverted()
    a=.38+(f-1)*.145
    for v in ob.data.vertices:
        p=mat@v.co-knee
        t=round((p.y+.078)*6/.156)/6
        assert 0<=t<=1
        source=Vector((s*.077+(f-1-2.5)*.019,.156*(t-.5),
                       .079+.095*.16*sin(pi*t)+.003*sin(t*5+f-1)))
        y=.156*(t-.5)
        r=sqrt(1-(y/.135)**2)*(.85+.165*sin(pi*t))
        arc=Vector((s*r*.123*cos(a),y,r*.122*sin(a)))
        v.co=inv@(knee+arc+p-source)
    if ob.data.has_custom_normals:
        ob.data.normals_split_custom_set([(0,0,0)]*len(ob.data.loops))
    ob.data.update()


def sole(ob):
    # Reuse each half hoof. Broaden the load surface and rake the leading wall.
    # Keep the original ankle centre and preserve both sides of the cleft.
    m=ob.matrix_world
    inv=m.inverted()
    pts=[m@v.co for v in ob.data.vertices]
    cx,cy,cz=[(min(v[k] for v in pts)+max(v[k] for v in pts))/2 for k in range(3)]
    toe=int(ob.name.split()[-1])
    for v,p in zip(ob.data.vertices,pts):
        h=(p.z-cz)/.084
        front=(cy-p.y)/.149
        w=1.065-.225*h
        p.x=cx+(p.x-cx)*w+toe*(.005+.014*front-.006*h)
        p.y=cy+(p.y-cy)*(1.06-.17*h)+.050*h
        p.y=max(p.y,cy-.172+h*.090)
        p.z=max(0.,.055+.114*h)
        v.co=inv@p
    if ob.data.has_custom_normals:
        ob.data.normals_split_custom_set([(0,0,0)]*len(ob.data.loops))
    ob.data.update()


def rig(sc):
    meshes=list(sc.objects)
    assert len(meshes)==85
    for ob in meshes:
        if ob.name.startswith('Cloven hoof'):
            sole(ob)
        if ob.name.startswith('Knee strain'):
            tendon(ob)
        ob.vertex_groups.new(name=group(ob.name)).add(range(len(ob.data.vertices)),1.,'REPLACE')
        ob.data.uv_layers.active.name='UVMap'
    bpy.ops.object.select_all(action='SELECT')
    bpy.context.view_layer.objects.active=sc.objects['Low barrel body']
    bpy.ops.object.join()
    skin=bpy.context.object
    skin.name='MarrowRam19'
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    assert len(skin.data.materials)==7
    bpy.ops.object.select_all(action='DESELECT')
    data=bpy.data.armatures.new('Ram')
    arm=bpy.data.objects.new('Ram',data)
    sc.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    def bone(name,pivot,parent):
        b=data.edit_bones.new(name)
        b.head=pivot
        b.tail=pivot+Vector((0,.12,0))
        b.parent=parent
        return b
    root=bone('Root',Vector(),None)
    body=bone('Barrel',CENTER,root)
    bone('Head',HEAD,body)
    for s,k,label in LIMBS:
        parent=body
        for stem,pivot in zip(('Upper','Shank','Hoof'),joints(s,k)):
            parent=bone(stem+'_'+label,pivot,parent)
    bpy.ops.object.mode_set(mode='OBJECT')
    skin.parent=arm
    skin.modifiers.new('Ram skin','ARMATURE').object=arm
    return arm


def ease(t,a,b):
    w=max(0.,min(1.,(t-a)/(b-a)))
    return w*w*(3-2*w)


def rot(i,angle):
    return Quaternion(Vector((int(i==0),int(i==1),int(i==2))),radians(angle))


def solve(anchors,hip,ankle,fold):
    # Pole in the original knee plane at rest. Flex toward the hindquarters
    # as the active toe comes up. Neither segment is ever stretched.
    a,b,c=anchors
    u,v=b-a,c-b
    axis=ankle-hip
    span=axis.length
    assert abs(u.length-v.length)<span<u.length+v.length,(span,u.length+v.length)
    axis.normalize()
    along=(u.length_squared-v.length_squared+span*span)/(2*span)
    pole=u-u.project(c-a)+Vector((0,fold,0))
    normal=(pole-axis*pole.dot(axis)).normalized()
    knee=hip+axis*along+normal*sqrt(max(0,u.length_squared-along*along))
    return u.rotation_difference(knee-hip),v.rotation_difference(ankle-knee)


def pose(frame):
    # Endpoints 0, 36 (0.60 s), 69 (1.15 s). Advance through the air, set
    # both toes down, rake back under load, then transfer weight.
    first=frame<36
    t=frame/36 if first else (frame-36)/33
    side=1 if first else -1
    preload=ease(frame,0,8)
    drop=ease(frame,48,67)
    sway=ease(t,0,.25)-ease(t,.54,1.)
    pulse=ease(t,.28,.62)-ease(t,.63,.97)
    lift=ease(t,.08,.31)-ease(t,.31,.58)
    reach=ease(t,.14,.52)-ease(t,.58,.91)
    start=ease(t,.09,.27)-ease(t,.35,.56)
    shift=Vector((-side*.036*sway,-.022*preload-.053*drop+.028*pulse,
                  -.031*preload-.055*pulse-.027*drop))
    body=rot(1,-side*2.4*sway)@rot(0,1.5*pulse+2.4*drop)
    # Plate lifts on the first beat. Load the opposite shoulder, then tuck
    # for the straight charge. Only the preparation is in this animation.
    pitch=-12*(ease(frame,0,12)-ease(frame,14,34))+4*ease(frame,27,46)+15*drop
    head=rot(1,-side*8*sway)@rot(0,pitch)
    q={'Barrel':body,'Head':head}
    for s,k,label in LIMBS:
        anchors=joints(s,k)
        hip=CENTER+shift+body@(anchors[0]-CENTER)
        active=s==side and k==0
        ankle=anchors[2].copy()
        foot=Quaternion()
        fold=.025*preload if k==0 else 0.
        if active:
            ankle+=Vector((s*.034*lift,-.198*reach+.032*start,.205*lift))
            foot=rot(0,14*start-5*lift)
            fold+=.24*lift+.054*reach
        upper,shank=solve(anchors,hip,ankle,fold)
        q['Upper_'+label]=body.inverted()@upper
        q['Shank_'+label]=upper.inverted()@shank
        q['Hoof_'+label]=shank.inverted()@foot
    return shift,q


def animate(arm):
    prev={}
    for frame in range(70):
        shift,q=pose(frame)
        body=arm.pose.bones['Barrel']
        body.location=shift
        body.keyframe_insert(data_path='location',frame=frame)
        for name,rotation in q.items():
            if name in prev and rotation.dot(prev[name])<0:
                rotation.negate()
            prev[name]=rotation
            b=arm.pose.bones[name]
            b.rotation_mode='QUATERNION'
            b.rotation_quaternion=rotation
            b.keyframe_insert(data_path='rotation_quaternion',frame=frame)
    act=arm.animation_data.action
    act.name=CLIP
    for fc in act.fcurves:
        for key in fc.keyframe_points:
            key.interpolation='LINEAR'


def compact(path):
    # Eliminate constant keys, redundant attributes on untextured eyes and
    # the identity parent of the skinned node. Never change an image payload.
    raw=path.read_bytes()
    n=struct.unpack_from('<I',raw,12)[0]
    d=json.loads(raw[20:20+n])
    old=raw[28+n:]
    arm=d['nodes'][-1]
    assert set(arm)=={'children','name'} and arm['name']=='Ram'
    assert d['scenes'][0]['nodes']==[len(d['nodes'])-1]
    d['scenes'][0]['nodes']=arm['children']
    d['nodes'].pop()
    animation,=d['animations']
    samplers,channels=[],[]
    for ch in animation['channels']:
        sm=animation['samplers'][ch['sampler']]
        target=ch['target']
        node=d['nodes'][target['node']]['name']
        dynamic=(target['path']=='rotation' and node!='Root') or (
            target['path']=='translation' and node=='Barrel')
        if not dynamic:
            acc=d['accessors'][sm['output']]
            view=d['bufferViews'][acc['bufferView']]
            k=4 if acc['type']=='VEC4' else 3
            values=struct.unpack_from('<'+str(k*acc['count'])+'f',old,view['byteOffset'])
            defaults={'scale':[1,1,1],'rotation':[0,0,0,1],'translation':[0,0,0]}
            rest=d['nodes'][target['node']].get(target['path'],defaults[target['path']])
            assert max(abs(a-b) for a,b in zip(values,rest*acc['count']))<1e-6
            continue
        ch['sampler']=len(samplers)
        samplers.append(sm)
        channels.append(ch)
    assert len(channels)==15
    animation.update(channels=channels,samplers=samplers)
    refs=[]
    for prim in d['meshes'][0]['primitives']:
        attrs=prim['attributes']
        mat=d['materials'][prim['material']]
        if 'normalTexture' not in mat:
            assert mat['name']=='Low-set amber eye' and 'Texture' not in str(mat)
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
        data.extend(old[pos:pos+view['byteLength']])
    d['buffers'][0]['byteLength']=len(data)
    data.extend(bytes(-len(data)%4))
    js=json.dumps(d,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(data),len(js),b'JSON')+
                     js+struct.pack('<I4s',len(data),b'BIN'+bytes(1))+data)


def build(src,out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=60
    sc.frame_start=0
    sc.frame_end=69
    bpy.ops.import_scene.gltf(filepath=str(src.resolve()))
    bpy.context.view_layer.update()
    arm=rig(sc)
    animate(arm)
    sc.frame_set(0)
    bpy.ops.export_scene.gltf(filepath=str(out.resolve()),export_format='GLB',
        export_tangents=True,export_animations=True,export_animation_mode='ACTIONS',
        export_force_sampling=True,export_frame_range=True,export_def_bones=True,
        export_optimize_animation_size=True,export_skins=True)
    compact(out)
    assert out.stat().st_size-src.stat().st_size<=4*1024**2


if __name__=='__main__':
    build(*(Path(p) for p in sys.argv[sys.argv.index('--')+1:]))
