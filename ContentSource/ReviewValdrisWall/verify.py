"""Compare the actual GLBs and check the perimeter again after Blender import."""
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


def visibility(scene, court):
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
        counts = dict(perimeter=0, paving=0, buildings=0, sky=0)
        for j in range(90):
            for i in range(160):
                ray = look + ((i-79.5)*right + (44.5-j)*up)*(36/160/lens)
                hit,p,_,_,obj,_ = scene.ray_cast(graph,Vector(eye),ray.normalized())
                if not hit:
                    label = 'sky'
                elif obj != court:
                    label = 'buildings'
                else:
                    label = 'perimeter' if p.z > .02 else 'paving'
                counts[label] += 1
        result[key] = {k:round(v/144,2) for k,v in counts.items()}
    return result


def inspect_mesh(path, revised):
    import bpy
    from mathutils.bvhtree import BVHTree
    from render import setup

    scene, court = setup(path)
    coverage = visibility(scene, court)
    mesh = court.data
    xyz = np.empty(len(mesh.vertices)*3, np.float32)
    mesh.vertices.foreach_get('co', xyz)
    points, inverse = np.unique(xyz.reshape(-1, 3)[:, [0, 2, 1]]*[1, 1, -1],
                                axis=0, return_inverse=True)
    indices = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get('vertex_index', indices)
    faces = inverse.reshape(-1)[indices.reshape(-1, 3)]
    assert len(faces) == len(mesh.polygons) and len(mesh.materials) == (4 if revised else 3)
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
    tri_ids = label[faces[:, 0]]
    ids = np.flatnonzero(high[:,1] > .02)
    assert len(groups)-len(ids) == 756
    patch = faces[np.isin(tri_ids, ids)]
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
    # Rays from the square at 10 cm pitch plus all original panel joints.
    # See scripts/create_valdris_prologue.py for the 44 cm perimeter boxes.
    tests = hits = 0
    offsets = []
    for side in (-1,1):
        for axis,limit,half,count in [(0,13,18,30),(2,18,13,22)]:
            end = half-.30
            samples = np.r_[np.arange(-end,end,.10),np.linspace(-half,half,count+1)[1:-1]]
            for s in samples:
                point = [s,0,s]
                point[axis] = side*(limit-1)
                direction = [0,0,0]
                direction[axis] = side
                for z in (.12,1.65,3.37,5.58,7.02):
                    point[1] = z
                    hit,_,_,dist = tree.ray_cast(point,direction,1.6)
                    tests += 1
                    if hit is not None:
                        hits += 1
                        offsets.append(round((1-dist)*1000,2))
    # Count the 52 solid merlons, using only their caps in the revision.
    peaks = high[ids,1]
    if revised:
        peaks = peaks[(high-low)[ids,1] < .25]
    tops,counts = np.unique(peaks[peaks > 8.25].round(4),return_counts=True)
    return dict(visible_percent=coverage, blender=bpy.app.version_string, triangles=len(faces), slots=len(mesh.materials),
                components=len(groups), perimeter_parts=len(ids), ground_or_contact_chain=len(rooted),
                nonadjacent_self_intersections_within_parts=intersections,
                wall_rays=tests, panel_misses=tests-hits,
                wall_offset_mm=[min(offsets),max(offsets)],
                top_heights_m={str(h):int(n) for h,n in zip(tops,counts)})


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
    assert (uv[:,1] > 0).all() and (uv[:,1] < 1).all()
    a, b, c = uv[tri].astype(float).transpose(1, 0, 2)
    det = np.linalg.det(np.stack([b-a, c-a], axis=1))
    assert np.all(np.sign(det)[:,None] == tan[tri, 3])
    _, remap = np.unique(pos, axis=0, return_inverse=True)
    f = remap.reshape(-1)[tri]
    edges = np.c_[f.ravel(), np.roll(f, 1, axis=1).ravel()]
    _, cnt = np.unique(np.sort(edges, axis=1), axis=0, return_counts=True)
    assert np.all(cnt == 2) and len(np.unique(edges, axis=0)) == len(edges)
    return len(cnt)


def audit(path,revised):
    from build import read, groups, perimeter
    from PIL import Image
    doc, data = read(path)
    assert len(doc['meshes']) == len(doc['nodes']) == 1
    assert not doc.get('animations') and not doc.get('skins')
    records, faces, low, high = groups(doc,data)
    picks = list(set(faces[3])) if revised else perimeter(low,high)
    outside, counts = sha256(), []
    for i, ((attrs,idx), labels) in enumerate(zip(records,faces)):
        mask = np.isin(labels,picks)
        counts.append(int(mask.sum()))
        if i < 3:
            assert not revised or not mask.any()
            outside.update(np.array([i,len(idx[~mask])],dtype='<u4').tobytes())
            for arr in attrs:
                outside.update(arr[idx[~mask]].tobytes())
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
                  perimeter_triangles=sum(counts),perimeter_parts=len(picks),components=len(low),
                  paving_parts=len(low)-len(picks),paving_attributes_sha256=outside.hexdigest(),
                  images=len(images),texels=sum(x['size'][0]*x['size'][1] for x in images),
                  textures=images,
                  bounds_gltf_m=[low.min(0).round(6).tolist(),high.max(0).round(6).tolist()])
    result['paving_triangles'] = result['triangles']-sum(counts)
    if revised:
        result['closed_edges'] = check_shells(records[3])
        (pos,_,uv,_), tri = records[3]
        assert np.all((abs(pos[:,0]) >= 12.7199)|(abs(pos[:,2]) >= 17.7199))
        assert np.all(np.ptp(np.searchsorted([.766,.908],uv[:,1])[tri],axis=1)==0)
        border = abs(uv[:,1,None]-[0,.766,.908,1]).min()
        result['min_band_margin_512_px'] = round(float(border*512),2)
        assert border*512 >= 6
        result['basis_checked'] = True
    lock = [{k: doc.get(k) for k in ('nodes','scene','scenes','samplers')},
            doc['materials'][:3],doc['textures'][:3],doc['images'][:3],images[:3]]
    return result, lock


def media(folder):
    from PIL import Image
    proof = {}
    for name in ['return','court','approach','detail']:
        views = []
        for stage in ['before','after']:
            with Image.open(folder/f'{name}_{stage}.png') as pic:
                pic.load()
                assert pic.size == ((1280,720) if name=='detail' else (1440,810))
                views.append(np.array(pic.convert('RGB'),dtype=np.float32))
        assert not np.array_equal(*views)
        proof[name] = dict(pixels=list(pic.size),mean_abs_channel_change=round(
            float(np.abs(views[1]-views[0]).mean()),3))
    clip = folder/'return.mp4'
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
    for key in ('paving_triangles','paving_parts','paving_attributes_sha256','bounds_gltf_m'):
        assert a[key]==b[key],key
    assert a['paving_triangles']==45360 and b['perimeter_triangles']==14128
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'walls.json'
        subprocess.run(['blender','-b','--factory-startup','--disable-autoexec','-t','4',
                        '--python-exit-code','1','-P',str(HERE/'verify.py'),'--',
                        str(SOURCE),str(candidate),str(path)],check=True)
        imported = json.loads(path.read_text())
    for info,scene in zip((a,b),imported):
        assert info['triangles']==scene['triangles'] and info['components']==scene['components']
        assert info['perimeter_parts']==scene['perimeter_parts']
        assert sum(scene['top_heights_m'].values())==52
        info['reimport'] = scene
    new = b['reimport']
    assert new['ground_or_contact_chain']==new['perimeter_parts']
    assert not new['panel_misses'] and not new['nonadjacent_self_intersections_within_parts']
    assert new['wall_rays']==a['reimport']['wall_rays']==6580
    for view,coverage in new['visible_percent'].items():
        assert coverage['buildings']==a['reimport']['visible_percent'][view]['buildings']
    delta = {k:b[k]-a[k] for k in ('bytes','triangles','vertices','materials','primitives',
                                    'images','texels','perimeter_parts','paving_triangles')}
    result = dict(before=a,after=b,delta=delta,preserved_original_images=3,
                  preserved_other_materials=3,same_node_and_scene=True,
                  unreal='NON ESEGUITO',game='NON ESEGUITO')
    if proof:
        result['proof'] = media(*proof)
    dest.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(delta))


if __name__ == '__main__' and '--' not in sys.argv:
    verify(*map(Path,sys.argv[1:]))
