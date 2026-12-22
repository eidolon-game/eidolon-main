"""Compare the actual GLBs and check the entrance again after Blender import."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def visibility(scene, entrance):
    """First visible surface on a fixed 160x90 grid in each camera."""
    import bpy
    from mathutils import Vector
    from render import STILLS
    graph = bpy.context.evaluated_depsgraph_get()
    result = {}
    for key, ((eye, target, lens), _) in STILLS.items():
        look = (Vector(target)-Vector(eye)).normalized()
        right = look.cross(Vector((0,0,1))).normalized()
        up = right.cross(look)
        counts = dict(entrance=0, context=0, sky=0)
        for j in range(90):
            for i in range(160):
                ray = look + ((i-79.5)*right + (44.5-j)*up)*(36/160/lens)
                hit,p,_,_,obj,_ = scene.ray_cast(graph,Vector(eye),ray.normalized())
                if not hit:
                    label = 'sky'
                elif obj != entrance:
                    label = 'context'
                else:
                    label = 'entrance'
                counts[label] += 1
        result[key] = {k:round(v/144,2) for k,v in counts.items()}
    return result


def inspect_mesh(path, revised):
    import bpy
    from mathutils.bvhtree import BVHTree
    from render import setup

    scene, entrance = setup(path)
    coverage = visibility(scene, entrance)
    mesh = entrance.data
    xyz = np.empty(len(mesh.vertices)*3, np.float32)
    mesh.vertices.foreach_get('co', xyz)
    points, inverse = np.unique(xyz.reshape(-1, 3)[:, [0, 2, 1]]*[1, 1, -1],
                                axis=0, return_inverse=True)
    indices = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get('vertex_index', indices)
    faces = inverse.reshape(-1)[indices.reshape(-1, 3)]
    assert len(faces) == len(mesh.polygons) and len(mesh.materials) == 6
    # Re-discover physical components after importing, independent of source indices.
    parent = list(range(len(points)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for a, b, c in faces.tolist():
        parent[root(b)] = root(a)
        parent[root(c)] = root(a)
    groups, label = np.unique([root(i) for i in range(len(parent))], return_inverse=True)
    low = np.full((len(groups), 3), np.inf)
    high = -low
    np.minimum.at(low, label, points)
    np.maximum.at(high, label, points)
    mid = (low+high)/2
    ids = range(len(groups))
    patch = faces
    tree = BVHTree.FromPolygons(points.tolist(),patch.tolist(),all_triangles=True)
    attr = label[patch[:,0]]
    adj = {i:set() for i in ids}
    intersections = 0
    for a,b in tree.overlap(tree):
        if a >= b:
            continue
        i,j = attr[a],attr[b]
        if i == j:
            if not set(patch[a]).intersection(patch[b]):
                intersections += 1
        else:
            adj[i].add(j)
            adj[j].add(i)
    rooted = {i for i in ids if low[i,1] <= .016}
    while True:
        more = set().union(*(adj[i] for i in rooted))-rooted
        if not more:
            break
        rooted.update(more)
    if revised and len(rooted) != len(ids):
        print('Disconnected parts', [mid[i].round(3) for i in ids if i not in rooted][:5])
    # Cast through all eight gaps above the diagonal braces.
    depth = []
    for x in (np.arange(-4,4)+.5)*.239:
        for h in (1.93,2.05,2.47,2.65):
            hit,_,_,dist = tree.ray_cast((x,h,.6),(0,0,-1),3)
            assert hit is not None
            depth.append(round(float(.6-dist),4))
    # Check how each bar meets the new yoke and how the merlons sit on the sill.
    def single(condition, x):
        i, = np.flatnonzero(condition & (abs(mid[:,0]-x)<1.e-4))
        return i

    bars = [single((low[:,1]<.001) & (high[:,1]>2.4) & ((high-low)[:,0]<.1),i*.239)
            for i in range(-4,5)]
    contacts = sum(any(low[j,1]<.001 and high[j,1]>3.50 and high[j,2]>.10
                       and high[j,2]<.11 for j in adj[i]) for i in bars)
    offsets = []
    for x in np.array([-3,-1,1,3])*.677:
        seat = single(abs(mid[:,1]-4.42)<.0001,x)
        merlon = single((low[:,1]>4.54) & (low[:,1]<4.70),x)
        offsets.append(round(float((low[merlon,1]-high[seat,1])*1000),2))
    unsealed = rays = 0
    for x in np.arange(-2.29,2.30,.05):
        for h in np.arange(.05,4.35,.05):
            hit,_,_,_ = tree.ray_cast((x,h,.6),(0,0,-1),3)
            rays += 1
            unsealed += hit is None
    return dict(visible_percent=coverage,blender=bpy.app.version_string,triangles=len(faces),
                slots=len(mesh.materials),components=len(groups),ground_or_contact_chain=len(rooted),
                nonadjacent_self_intersections_within_parts=intersections,
                backing_samples=len(depth),backing_d_m=[min(depth),max(depth)],
                bars_touching_iron_yoke=int(contacts),merlon_base_minus_ledge_top_mm=offsets,
                bar_front_behind_authored_box_mm=round(float((.4-high[bars,2].max())*1000),2),
                blind_facade_rays=rays,blind_facade_misses=unsealed)


def reimport():
    a,b,dest = map(Path,sys.argv[sys.argv.index('--')+1:])
    results = [inspect_mesh(a,False),inspect_mesh(b,True)]
    dest.write_text(json.dumps(results,indent=2))


if __name__ == '__main__' and '--' in sys.argv:
    reimport()


def check_shells(record):
    (pos, norm, uv, tan), tri = record
    assert np.isfinite(np.column_stack([pos, norm, uv, tan])).all()
    p, q, r = pos[tri].astype(float).transpose(1, 0, 2)
    n = np.cross(q-p, r-p)
    n /= np.linalg.norm(n, axis=1)[:, None]
    assert ((norm[tri]*n[:, None]).sum(-1) > .9).all()
    assert np.allclose(np.linalg.norm(norm, axis=1), 1)
    assert np.allclose(np.linalg.norm(tan[:, :3], axis=1), 1)
    assert np.all(np.abs((norm*tan[:, :3]).sum(1)) < 2e-6)
    assert np.all(np.abs(tan[:, 3]) == 1)
    assert np.isfinite(uv).all()
    a, b, c = uv[tri].astype(float).transpose(1, 0, 2)
    det = np.linalg.det(np.stack([b-a, c-a], axis=1))
    assert np.all(np.sign(det)[:,None] == tan[tri, 3])
    _, remap = np.unique(pos, axis=0, return_inverse=True)
    f = remap.reshape(-1)[tri]
    edges = np.c_[f.ravel(), np.roll(f, 1, axis=1).ravel()]
    _, cnt = np.unique(np.sort(edges, axis=1), axis=0, return_counts=True)
    assert np.all(cnt == 2) and len(np.unique(edges, axis=0)) == len(edges)
    volume = np.sum(p*np.cross(q,r))/6
    assert volume > 0
    return len(cnt)


def audit(path,revised):
    from build import read, groups, selected
    from PIL import Image
    doc, data = read(path)
    assert len(doc['meshes']) == len(doc['nodes']) == 1
    assert not doc.get('animations') and not doc.get('skins')
    records, faces, low, high = groups(doc,data)
    original = [] if revised else selected(low,high)
    outside = sha256()
    changed = []
    volume = np.zeros(len(low))
    preserved = set()
    for i, ((attrs,idx), labels, expected) in enumerate(zip(records,faces,[4512,0,0,0,180,288],strict=True)):
        mask = np.arange(len(idx)) < expected if revised else ~np.isin(labels,original)
        p,q,r = attrs[0][idx].astype(float).transpose(1,0,2)
        np.add.at(volume,labels,(p*np.cross(q,r)).sum(1)/6)
        assert mask.sum()==expected
        preserved.update(labels[mask])
        outside.update(np.array([i,expected],dtype='<u4').tobytes())
        for arr in attrs:
            outside.update(arr[idx[mask]].tobytes())
        if revised and np.any(~mask):
            used, remap = np.unique(idx[~mask],return_inverse=True)
            changed.append(([v[used] for v in attrs],remap.reshape(-1,3)))
    assert len(preserved)==83 and np.all(volume>0)
    images = []
    for im in doc['images']:
        blob = data[im['bufferView']]
        with Image.open(BytesIO(blob)) as pic:
            pic.load()
            images.append(dict(name=im['name'],size=list(pic.size),bytes=len(blob),
                               sha256=sha256(blob).hexdigest()))
    result = dict(sha256=sha256(path.read_bytes()).hexdigest(),bytes=path.stat().st_size,
                  triangles=sum(len(t) for _,t in records),
                  vertices=sum(len(arr[0]) for arr,_ in records),
                  primitives=len(records),materials=len(doc['materials']),
                  components=len(low),retained_parts=len(preserved),retained_triangles=4980,
                  retained_attributes_sha256=outside.hexdigest(),
                  images=len(images),texels=sum(x['size'][0]*x['size'][1] for x in images),
                  textures=images,
                  bounds_gltf_m=[low.min(0).round(6).tolist(),high.max(0).round(6).tolist()])
    if revised:
        # Metal bevels and rivets can span two slots. Check the complete new mesh.
        fields, indices = [], []
        offset = 0
        for attrs,idx in changed:
            fields.append(attrs)
            indices.append(idx+offset)
            offset += len(attrs[0])
        record = [np.concatenate(f) for f in zip(*fields)],np.concatenate(indices)
        result['new_closed_edges'] = check_shells(record)
        result['basis_checked'] = True
        assert len(set(im['name'] for im in images))==9
    lock = [{k:doc.get(k) for k in ('nodes','scene','scenes','samplers')},
            [doc['materials'][k] for k in (0,4,5)],[i['sha256'] for i in images[:3]],
            [i['source'] for i in doc['textures']]]
    return result, lock


def media(folder):
    from PIL import Image
    proof = {}
    for name in ['square','passage','side','detail']:
        views = []
        for stage in ['before','after']:
            with Image.open(folder/f'{name}_{stage}.png') as pic:
                pic.load()
                assert pic.size == ((1280,720) if name=='detail' else (1440,810))
                views.append(np.array(pic.convert('RGB'),dtype=np.float32))
        assert not np.array_equal(*views)
        proof[name] = dict(pixels=list(pic.size),mean_abs_channel_change=round(
            float(np.abs(views[1]-views[0]).mean()),3))
    clip = folder/'approach.mp4'
    stream, = json.loads(subprocess.check_output(
        ['ffprobe','-v','error','-count_frames','-show_entries',
         'stream=codec_name,width,height,r_frame_rate,duration,nb_read_frames',
         '-of','json',str(clip)]))['streams']
    assert stream == dict(codec_name='h264',width=1280,height=444,r_frame_rate='24/1',
                          duration='2.000000',nb_read_frames='48')
    proof['clip'] = stream
    return proof


def verify(candidate,dest,*proof):
    from build import SOURCE, MASTER
    a,lock = audit(SOURCE,False)
    b,revised = audit(candidate,True)
    assert a['sha256'] == MASTER and lock == revised
    for key in ('retained_triangles','retained_parts','retained_attributes_sha256','bounds_gltf_m',
                'images','texels','primitives','materials'):
        assert a[key]==b[key],key
    assert a['triangles']==6240 and b['triangles']<=7800
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'walls.json'
        subprocess.run(['blender','-b','--factory-startup','--disable-autoexec','-t','4',
                        '--python-exit-code','1','-P',str(HERE/'verify.py'),'--',
                        str(SOURCE),str(candidate),str(path)],check=True)
        imported = json.loads(path.read_text())
    for info,scene in zip((a,b),imported):
        assert info['triangles']==scene['triangles'] and info['components']==scene['components']
        assert not scene['blind_facade_misses'] and scene['backing_samples']==32
        info['reimport'] = scene
    old,new = a['reimport'],b['reimport']
    assert new['ground_or_contact_chain']==new['components']
    assert new['bar_front_behind_authored_box_mm']==old['bar_front_behind_authored_box_mm']==342
    assert not new['nonadjacent_self_intersections_within_parts']
    assert old['backing_d_m']==[-.02]*2 and new['backing_d_m']==[-1.68]*2
    assert not old['bars_touching_iron_yoke'] and new['bars_touching_iron_yoke']==9
    assert old['merlon_base_minus_ledge_top_mm']==[10.]*4
    assert max(new['merlon_base_minus_ledge_top_mm'])<0
    delta = {k:b[k]-a[k] for k in ('bytes','triangles','vertices','materials','primitives',
                                    'images','texels','components')}
    result = dict(before=a,after=b,delta=delta,preserved_original_images=3,
                  preserved_other_materials=3,same_node_and_scene=True,
                  unreal='NON ESEGUITO',game='NON ESEGUITO')
    if proof:
        result['proof'] = media(*proof)
    dest.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(delta))


if __name__ == '__main__' and '--' not in sys.argv:
    verify(*map(Path,sys.argv[1:]))
