"""Generate only noah_civilian_vest, then adapt its mesh without changing the master."""
from hashlib import sha256
import json
from pathlib import Path
import runpy
import struct
import sys
import numpy as np

from vest import vest,unit,normals
from weave import textile


def glb(pos,faces,uv,images):
    # Split vertices at UV seams. Smooth normals before splitting.
    ns=normals(pos,faces)
    split,indices=np.unique(np.column_stack((faces.ravel(),uv.reshape(-1,2))),axis=0,return_inverse=True)
    idx=split[:,0].astype(int)
    p,n,t=pos[idx],ns[idx],split[:,1:]
    tris=indices.reshape(-1,3)
    a,b,c=p[tris].transpose(1,0,2)
    u,v,w=t[tris].transpose(1,0,2)
    s,r=v-u,w-u
    det=s[:,0]*r[:,1]-s[:,1]*r[:,0]
    assert abs(det).min()>1e-12
    tangents=((b-a)*r[:,1:2]-(c-a)*s[:,1:2])/det[:,None]
    bitangents=((c-a)*s[:,:1]-(b-a)*r[:,:1])/det[:,None]
    x,y=np.zeros_like(p),np.zeros_like(p)
    for col in tris.T:
        np.add.at(x,col,unit(tangents))
        np.add.at(y,col,unit(bitangents))
    tan=unit(x-n*(x*n).sum(axis=1,keepdims=True))
    sign=np.where((np.cross(n,tan)*y).sum(axis=1)<0,-1.,1.)
    assert np.linalg.norm(tan,axis=1).min()>.999

    views,accessors,buf=[],[],bytearray()
    def insert(raw,target=None):
        buf.extend(bytes(-len(buf)%4))
        view=dict(buffer=0,byteOffset=len(buf),byteLength=len(raw))
        if target:
            view['target']=target
        views.append(view)
        buf.extend(raw)
        return len(views)-1
    def channel(data,kind):
        index=kind=='SCALAR'
        arr=data.astype('<u2' if index else '<f4')
        item=dict(bufferView=insert(arr.tobytes(),34963 if index else 34962),
                  componentType=5123 if index else 5126,count=len(arr),type=kind)
        if data is p:
            item.update(min=arr.min(axis=0).tolist(),max=arr.max(axis=0).tolist())
        accessors.append(item)
        return len(accessors)-1
    attrs=dict(POSITION=channel(p,'VEC3'),NORMAL=channel(n,'VEC3'),
               TANGENT=channel(np.column_stack((tan,sign)),'VEC4'),TEXCOORD_0=channel(t,'VEC2'))
    primitive=dict(attributes=attrs,material=0,indices=channel(tris.ravel(),'SCALAR'))
    tex=[dict(bufferView=insert(raw),mimeType='image/jpeg',name='T_Vest16_'+key)
         for raw,key in zip(images,('BC','N','ORM'),strict=True)]
    mat=dict(name='M_NoahVest16',doubleSided=True,normalTexture=dict(index=1),
             occlusionTexture=dict(index=2),pbrMetallicRoughness=dict(
                 baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=2)))
    name='NoahCivilianVest16'
    doc=dict(asset=dict(version='2.0',generator='Eidolon Vest 16'),scene=0,scenes=[dict(nodes=[0])],
             nodes=[dict(mesh=0,name=name)],meshes=[dict(name=name,primitives=[primitive])],
             materials=[mat],images=tex,textures=[dict(source=i) for i in range(3)],
             bufferViews=views,accessors=accessors,buffers=[dict(byteLength=len(buf))])
    js=json.dumps(doc,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    buf.extend(bytes(-len(buf)%4))
    return struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(buf),len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf


def build(out):
    root=Path(__file__).resolve().parents[2]
    if root in out.parents or out==root:
        raise ValueError('Use external scratch')
    out.mkdir(parents=True,exist_ok=True)
    src=root/'Studio/Tools/character_art/generate_garments.py'
    hist=json.loads(src.with_name('cycle02-evidence.json').read_bytes())
    key='noah_civilian_vest'
    row,=[a for a in hist['assets'] if a['id']==key]
    if sha256(src.read_bytes()).hexdigest()!=hist['source_sha256']:
        raise ValueError('Source drift')
    if hist['source_sha256']!='fa00f9af3ce820bf8b727c9d4c82f1ba54edf791057f99dcd69b3a7b62971d71':
        raise ValueError('Wrong base')
    source=runpy.run_path(str(src))
    control=source['mesh_for'](key)
    a=control.export(file_type='glb')
    assert sha256(a).hexdigest()==row['checksum']=='28efdfd6dcc13d017b5881df0a31dbae609b8ec6dc19d72042b3c847bca144c0'
    (out/'Reference.glb').write_bytes(a)
    pos,faces,uv=vest(control)
    b=glb(pos,faces,uv,textile(source['PROFILES'][key][-1]))
    print(len(faces),len(b),sha256(b).hexdigest())
    (out/'NoahVest.glb').write_bytes(b)
    assert len(faces)<=5000 and len(b)<=2097152


if __name__=='__main__':
    build(Path(sys.argv[1]).resolve())
