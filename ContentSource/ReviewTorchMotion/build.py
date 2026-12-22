"""Generate isolated GLBs from the pinned torch draw calls. No shared scene."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import struct
import subprocess
import sys

import numpy as np
from PIL import Image

from motion import T, flat, tongues, palette, spark, embers

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1]/'Studio/Tools/web/first-descent/src/art.js'
MASTER = 'afb79fecb2e2fe7d13c6c435f83dcca8550fd4e9b9baf81e05d5f61629f65982'


def trace():
    assert sha256(SOURCE.read_bytes()).hexdigest()==MASTER
    return json.loads(subprocess.check_output(['node',str(HERE/'trace.mjs')]))


def generate(path, sample, revised):
    name = 'Torch11' if revised else 'Profile11'
    data = bytearray()
    doc = dict(asset=dict(version='2.0', generator='Eidolon / ReviewTorchMotion'),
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
    Image.fromarray(palette(revised)).save(image, 'PNG', optimize=True)
    doc['images'] = [dict(name=name+'-heat',mimeType='image/png',bufferView=view(image.getvalue()))]
    doc['textures'] = [dict(name=name+'-heat',source=0,sampler=0)]
    doc['samplers'] = [dict(wrapS=33071,wrapT=33071,magFilter=9729,minFilter=9987)]
    doc['materials'] = [dict(name=name+'-emission',doubleSided=True,alphaMode='BLEND',
        pbrMetallicRoughness=dict(baseColorFactor=[0,0,0,1],baseColorTexture=dict(index=0),
                                  metallicFactor=0,roughnessFactor=1),
        emissiveFactor=[1,1,1],emissiveTexture=dict(index=0),
        extensions={'KHR_materials_emissive_strength':dict(emissiveStrength=6.0)})]

    def mesh(label, positions, uv, faces, targets=None, weights=None):
        attributes = dict(POSITION=accessor(positions,'VEC3',34962,True),
                          TEXCOORD_0=accessor(uv,'VEC2',34962))
        part = dict(indices=accessor(faces,target=34963),attributes=attributes,material=0)
        m = dict(name=name+'-'+label,primitives=[part])
        if targets is not None:
            part['targets']=[dict(POSITION=accessor(delta,'VEC3',34962,True)) for delta in targets]
            m['weights']=weights.tolist()
        doc['meshes'].append(m)

    anim = dict(name=name+'-motion',channels=[],samplers=[])
    times = accessor(T,bounds=True)

    def track(node,prop,values):
        kind = 'SCALAR' if prop=='weights' else 'VEC3'
        output = accessor(values,kind)
        anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=node,path=prop)))
        # The planar reference must never interpolate a spark backwards on reset.
        method = 'STEP' if not revised and prop=='translation' else 'LINEAR'
        anim['samplers'].append(dict(input=times,output=output,interpolation=method))

    v,uv,f,targets,weights = (tongues if revised else flat)(sample)
    mesh('flame',v,uv,f,targets,weights[0])
    mesh('spark',*spark(revised))
    doc['nodes']=[dict(name=name,children=list(range(1,8))),dict(name=name+'-flame',mesh=0)]
    track(1,'weights',weights)
    for i,(p,scale) in enumerate(embers(sample,revised)):
        doc['nodes'].append(dict(name=name+'-spark-'+str(i+1),mesh=1,
                                 translation=p[0].tolist(),scale=scale[0].tolist()))
        track(2+i,'translation',p)
        if revised:
            track(2+i,'scale',scale)
    doc['animations']=[anim]
    doc['buffers']=[dict(byteLength=len(data))]
    header=json.dumps(doc,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    data+=b'\0'*(-len(data)%4)
    with path.open('xb') as out:
        out.write(struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(data),len(header),b'JSON'))
        out.write(header+struct.pack('<I4s',len(data),b'BIN\0')+data)


if __name__=='__main__':
    sample=trace()
    for i,p in enumerate(sys.argv[1:]):
        assert i < 2
        generate(Path(p),sample,bool(i))
