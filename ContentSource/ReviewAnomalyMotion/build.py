"""Generate an isolated GLB from the pinned anomaly loop. No shared scene."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import struct
import subprocess
import sys

import numpy as np
from PIL import Image

from motion import T, atlas, tracks, quad

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1]/'Studio/Tools/web/first-descent/src/art.js'
MASTER = 'afb79fecb2e2fe7d13c6c435f83dcca8550fd4e9b9baf81e05d5f61629f65982'


def trace():
    assert sha256(SOURCE.read_bytes()).hexdigest()==MASTER
    return json.loads(subprocess.check_output(['node',str(HERE/'trace.mjs')]))


def generate(path, sample, revised):
    name = 'Anomaly12' if revised else 'Trace12'
    data = bytearray()
    doc = dict(asset=dict(version='2.0', generator='Eidolon / ReviewAnomalyMotion'),
               scene=0, scenes=[dict(nodes=[0])], nodes=[], meshes=[], accessors=[],
               bufferViews=[], extensionsUsed=['KHR_materials_emissive_strength'])

    def view(buf, target=None):
        data.extend(b'\0'*(-len(data)%4))
        v = dict(buffer=0,byteOffset=len(data),byteLength=len(buf))
        if target:
            v['target']=target
        data.extend(buf)
        doc['bufferViews'].append(v)
        return len(doc['bufferViews'])-1

    def accessor(v, kind='SCALAR', target=None, bounds=False):
        index = target==34963
        a = np.asarray(v,dtype='<u2' if index else '<f4').reshape(
            -1,{'SCALAR':1,'VEC3':3,'VEC2':2}[kind])
        entry = dict(count=len(a),componentType=5123 if index else 5126,type=kind,
                     bufferView=view(a.tobytes(),target))
        if bounds:
            entry.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        doc['accessors'].append(entry)
        return len(doc['accessors'])-1

    image = BytesIO()
    Image.fromarray(atlas(revised)).save(image, 'PNG', optimize=True)
    doc['images'] = [dict(name=name+'-cold',mimeType='image/png',bufferView=view(image.getvalue()))]
    doc['textures'] = [dict(name=name+'-cold',source=0,sampler=0)]
    doc['samplers'] = [dict(wrapS=33071,wrapT=33071,magFilter=9729,minFilter=9987)]
    doc['materials'] = [dict(name=name+'-emission',doubleSided=True,alphaMode='BLEND',
        pbrMetallicRoughness=dict(baseColorFactor=[0,0,0,1],baseColorTexture=dict(index=0),
                                  metallicFactor=0,roughnessFactor=1),
        emissiveFactor=[1,1,1],emissiveTexture=dict(index=0),
        extensions={'KHR_materials_emissive_strength':dict(emissiveStrength=4.0)})]

    def mesh(kind):
        pos,uv,faces=quad(kind)
        attrs=dict(POSITION=accessor(pos,'VEC3',34962,True),
                   TEXCOORD_0=accessor(uv,'VEC2',34962))
        part=dict(indices=accessor(faces,target=34963),attributes=attrs,material=0)
        doc['meshes'].append(dict(name=f'{name}-sheet-{kind}',primitives=[part]))
        return len(doc['meshes'])-1

    anim=dict(name=name+'-observation',channels=[],samplers=[])
    times=accessor(T,bounds=True)

    def track(node,prop,values):
        idx=len(anim['samplers'])
        anim['channels'].append(dict(sampler=idx,target=dict(node=node,path=prop)))
        # Original point samples jump on wrap. Never draw an interpolated return.
        anim['samplers'].append(dict(input=times,output=accessor(values,'VEC3'),
                                     interpolation='LINEAR' if revised else 'STEP'))

    ids={}
    doc['nodes']=[dict(name=name,children=list(range(1,27)))]
    for i,(kind,p,scale,turn) in enumerate(tracks(sample,revised)):
        if kind not in ids:
            ids[kind]=mesh(kind)
        node=dict(name=f'{name}-{i:02}',mesh=ids[kind],
                  translation=p[0].tolist(),scale=scale[0].tolist())
        if turn:
            node['rotation']=[0,0,2**-.5,2**-.5]
        doc['nodes'].append(node)
        track(i+1,'translation',p)
        if revised:
            track(i+1,'scale',scale)
    doc['animations']=[anim]
    doc['buffers']=[dict(byteLength=len(data))]
    header=json.dumps(doc,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    data+=b'\0'*(-len(data)%4)
    with path.open('xb') as out:
        out.write(struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(data),len(header),b'JSON'))
        out.write(header+struct.pack('<I4s',len(data),b'BIN\0')+data)


if __name__=='__main__':
    before,after=map(Path,sys.argv[1:])
    sample=trace()
    generate(before,sample,False)
    generate(after,sample,True)
