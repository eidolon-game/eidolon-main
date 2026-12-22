"""Rebuild S06 from the four pinned Eidolon sources, then add only the windup."""
import json
import runpy
import struct
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
import numpy as np
import windup

BASE=Path(__file__).resolve().parents[2]
SOURCE=BASE/'Studio/Tools/recovery/secondary'
RECIPE={
    'tick/build.py':'87ae09752cc2d86d67e70aa2d78ab69c55aa57d9eff09dbdcbf255028b1e5330',
    'geometry.py':'7b8acc8964275cbf006cd489f65a3d0a58885b309dff1746fcacff568062f585',
    'textures.py':'133aacbfe38e373da02ffb8db333fb08a21a8f55e4a5f477cc90ef09cb750f98',
    'export.py':'fb63870448b478f97e1c432857dc7d438c6c458de138b2e336d5c77ebbb63e34',
}


def extend(raw,s06):
    n=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+n])
    data=bytearray(raw[28+n:])
    views=doc['bufferViews']
    accessors=doc['accessors']
    attrs=doc['meshes'][0]['primitives'][0]['attributes']
    for key,idx in {**attrs,'indices':doc['meshes'][0]['primitives'][0]['indices']}.items():
        views[accessors[idx]['bufferView']]['target']=34963 if key=='indices' else 34962
    def array(slot,dtype):
        acc=accessors[attrs[slot]]
        start=views[acc['bufferView']]['byteOffset']
        return np.frombuffer(data,dtype,count=4*acc['count'],offset=start)
    # S06 leaves the secondary index populated on a zero-weight seam.
    unused=array('WEIGHTS_0','<f4')==0
    joints=array('JOINTS_0','<u2')
    print('Unused joint ids cleared:',np.count_nonzero(joints[unused]))
    joints[unused]=0
    del joints
    for image in doc['images']:
        image['name']=image['name'].replace('T_S06_', 'T_Tick17_')
    def append(values,kind):
        a=values.astype('<f4')
        data.extend(bytes(-len(data)%4))
        views.append(dict(buffer=0,byteOffset=len(data),byteLength=a.nbytes))
        data.extend(a.tobytes())
        entry=dict(bufferView=len(views)-1,componentType=5126,count=len(values),type=kind)
        if kind=='SCALAR':
            entry.update(min=[float(a.min())],max=[float(a.max())])
        accessors.append(entry)
        return len(accessors)-1
    ani=dict(name=windup.NAME,channels=[],samplers=[])
    time=append(windup.TIMES,'SCALAR')
    for node,path,values in windup.tracks(s06):
        output=append(values,'VEC4' if path=='rotation' else 'VEC3')
        ani['channels'].append(dict(sampler=len(ani['samplers']),target=dict(node=node,path=path)))
        ani['samplers'].append(dict(input=time,output=output,interpolation='LINEAR'))
    doc['animations'].append(ani)
    doc['asset']['generator']='Eidolon S06 + Tick17'
    doc['buffers'][0]['byteLength']=len(data)
    js=json.dumps(doc,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    data.extend(bytes(-len(data)%4))
    result=struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(data),len(js),b'JSON')+js+struct.pack('<I4s',len(data),b'BIN\0')+data
    assert len(result)-len(raw)<=128*1024
    return result


def rig(work):
    for f,h in RECIPE.items():
        if sha256((SOURCE/f).read_bytes()).hexdigest()!=h:
            raise ValueError(f)
    argv=sys.argv
    try:
        sys.argv=[str(SOURCE/'tick/build.py'),str(work)]
        return runpy.run_path(sys.argv[0])
    finally:
        sys.argv=argv


def build(work):
    if work==BASE or BASE in work.parents:
        raise ValueError('External scratch required')
    out=work/'tick/export'
    out.mkdir(parents=True,exist_ok=False)
    s06=rig(work)
    subprocess.run([sys.executable,'-B',SOURCE/'textures.py','tick'],cwd=work,check=True)
    subprocess.run(['blender','-b','--factory-startup','--disable-autoexec','-t','1',
                    '--python-exit-code','1','-P',SOURCE/'export.py','--',work/'SK_OssuaryTick_S06.npz'],
                   cwd=work,check=True)
    raw=(out/'SK_OssuaryTick_S06.glb').read_bytes()
    for label,data in [('Reference',raw),('OssuaryTick',extend(raw,s06))]:
        (work/(label+'.glb')).write_bytes(data)
        print(label,len(data),sha256(data).hexdigest())


if __name__=='__main__':
    build(Path(sys.argv[1]).resolve())
