"""Inspect exported streams and measure the garment reloaded in Blender 4.3."""
from collections import Counter
from io import BytesIO
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np
from PIL import Image

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render import VIEWS,read


def geometry(pts,tri):
    # Positions only, welded to 0.1 micrometre to identify seams at +/-pi.
    _,lookup=np.unique(np.round(pts,7),axis=0,return_inverse=True)
    joined=lookup.reshape(-1)[tri]
    edges=Counter()
    for a,b,c in joined:
        edges.update((tuple(sorted(k)) for k in ((a,b),(b,c),(c,a))))
    assert max(edges.values())==2
    graph={}
    for (a,b),n in edges.items():
        if n==1:
            graph.setdefault(a,set()).add(b)
            graph.setdefault(b,set()).add(a)
    assert all(len(neighbors)==2 for neighbors in graph.values())
    lengths=[]
    while graph:
        todo=[next(iter(graph))]
        group=set()
        while todo:
            i=todo.pop()
            if i not in group:
                group.add(i)
                todo.extend(graph.pop(i))
        lengths.append(len(group))
    return sorted(lengths)


def contacts(pts,tris):
    # Each run has a known topology in vest.py. Check the triangle order before use.
    sizes=[1728,1200,192,192]+3*[60,60,124,164]
    assert sum(sizes)==len(tris)
    chunks=np.split(tris,np.cumsum(sizes)[:-1])
    _,joined=np.unique(np.round(pts,7),axis=0,return_inverse=True)
    trees=[BVHTree.FromPolygons(pts,ts.tolist(),all_triangles=True) for ts in chunks]
    def overlap(a,b):
        return len(trees[a].overlap(trees[b]))
    selfhits=[]
    for chunk,tree in zip(chunks,trees):
        n=sum(a<b and set(joined[chunk[a]]).isdisjoint(joined[chunk[b]]) for a,b in tree.overlap(tree))
        selfhits.append(n)
    links=[]
    for i in (4,8,12):
        links.append(dict(tab_left_cloth=overlap(i,0),tab_right_cloth=overlap(i+1,0),
                          toggle_right=overlap(i+2,i+1),cord_left=overlap(i+3,i),
                          cord_toggle=overlap(i+3,i+2),cord_right=overlap(i+3,i+1)))
    trim=[overlap(i,0) for i in (1,2,3)]
    assert not any(selfhits) and min(trim)>0
    assert all(min(link.values())>0 for link in links)
    return dict(trim_cloth=trim,fastening_pairs=links,
                nonadjacent_self_hits_by_part=selfhits)


def projection(pts):
    out={}
    for key,(eye,target,lens) in VIEWS.items():
        delta=Vector(target)-Vector(eye)
        x,y,z=((pts-eye)@np.array(delta.to_track_quat('-Z','Y').to_matrix())).T
        assert np.max(z)<0
        x,y=720-1440*lens*x/(36*z),520+1440*lens*y/(36*z)
        out[key]=dict(eye_m=eye,target_m=target,lens_mm=lens,distance_m=round(delta.length,3),
                      bounds_px=np.round([x.min(),y.min(),x.max(),y.max()],1).tolist())
    return out


def check(path,after):
    raw=path.read_bytes()
    magic,version,count,n,tag=struct.unpack_from('<4sIII4s',raw)
    assert (magic,version,count,tag)==(b'glTF',2,len(raw),b'JSON')
    doc=json.loads(raw[20:20+n])
    data=raw[28+n:]
    assert len(doc['meshes'])==len(doc['materials'])==len(doc['buffers'])==1
    assert not any(key in doc for key in ('animations','skins','cameras','extensionsRequired'))
    prim,=doc['meshes'][0]['primitives']
    assert prim.get('mode',4)==4 and prim['material']==0
    mat=doc['materials'][0]
    assert mat['doubleSided'] and mat.get('alphaMode','OPAQUE')=='OPAQUE'
    def buf(i):
        view=doc['bufferViews'][i]
        assert view['buffer']==0 and 'byteStride' not in view
        start=view.get('byteOffset',0)
        return data[start:start+view['byteLength']]
    def accessor(i):
        a=doc['accessors'][i]
        dt={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']]
        cols=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)[a['type']]
        arr=np.frombuffer(buf(a['bufferView']),dt,a['count']*cols,a.get('byteOffset',0))
        assert np.isfinite(arr).all()
        return arr.reshape(-1,cols).astype(float if dt=='<f4' else int)
    attr={key:accessor(i) for key,i in prim['attributes'].items()}
    xyz=attr['POSITION'][:,[0,2,1]]*[1,-1,1]
    tri=accessor(prim['indices']).reshape(-1,3)
    assert tri.max()<len(xyz)
    a,b,c=xyz[tri].transpose(1,0,2)
    area=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
    assert min(area)>1e-12
    u,v,w=attr['TEXCOORD_0'][tri].transpose(1,0,2)
    du,dv=v-u,w-u
    assert min(abs(du[:,0]*dv[:,1]-du[:,1]*dv[:,0]))>1e-12
    pics={}
    for i in doc.get('images',[]):
        blob=buf(i['bufferView'])
        with Image.open(BytesIO(blob)) as im:
            im.load()
            assert im.size==(1024,1024) and im.mode=='RGB' and im.format=='JPEG'
        pics[i['name']]=dict(sha256=sha256(blob).hexdigest(),bytes=len(blob))
    if after:
        assert len(pics)==len(doc['textures'])==3 and len(raw)<=2097152 and len(tri)<=5000
        assert all('sampler' not in tex for tex in doc['textures'])
        pbr=mat['pbrMetallicRoughness']
        for slot,key in [(pbr['baseColorTexture'],'BC'),(mat['normalTexture'],'N'),
                         (pbr['metallicRoughnessTexture'],'ORM'),(mat['occlusionTexture'],'ORM')]:
            img=doc['textures'][slot['index']]['source']
            assert doc['images'][img]['name']=='T_Vest16_'+key
        normals,tan=attr['NORMAL'],attr['TANGENT'][:,:3]
        for vectors in (normals,tan):
            assert np.max(abs(np.linalg.norm(vectors,axis=1)-1))<1e-5
        assert np.max(abs((normals*tan).sum(axis=1)))<1e-5
    else:
        assert sha256(raw).hexdigest()=='28efdfd6dcc13d017b5881df0a31dbae609b8ec6dc19d72042b3c847bca144c0'
    obj=read(path)
    pts=np.array([obj.matrix_world@v.co for v in obj.data.vertices])
    tris=np.array([tuple(f.vertices) for f in obj.data.polygons])
    assert len(obj.data.materials)==1 and obj.data.materials[0].name==mat['name']
    assert len(pts)==len(xyz) and len(tris)==len(tri)
    assert np.allclose(pts[tris],xyz[tri],atol=1e-7,rtol=0)
    boundary=geometry(pts,tris)
    assert boundary==([16,16,100] if after else [48,48])
    return dict(sha256=sha256(raw).hexdigest(),bytes=len(raw),material=mat['name'],
                primitive_count=1,double_sided=True,images_1024=pics,vertices=len(pts),triangles=len(tris),
                triangle_positions_match=True,minimum_area_mm2=round(float(min(area))*1e6,5),
                boundary_loops_edges=boundary,size_cm=np.round(np.ptp(pts,axis=0)*100,4).tolist(),
                minimum_cm=np.round(pts.min(axis=0)*100,4).tolist(),
                maximum_cm=np.round(pts.max(axis=0)*100,4).tolist(),
                contact_triangle_pairs=contacts(pts,tris) if after else None,
                projection_1440x1040=projection(pts))


if __name__=='__main__':
    a,b,out=map(Path,sys.argv[sys.argv.index('--')+1:])
    report=dict(blender=bpy.app.version_string,before=check(a,False),after=check(b,True))
    out.write_text(json.dumps(report,indent=2)+'\n')
