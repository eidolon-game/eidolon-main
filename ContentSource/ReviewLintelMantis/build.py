"""Reconstruct the static catacombs catalog entry before rigging. Linux, Blender 4.3.2."""
from pathlib import Path
from hashlib import sha256
import subprocess
import sys
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SRC=ROOT/'Studio/Tools/scripts'
RECIPE={
    "creatures/make_lintel_mantis.py": "e3f66eeeac480d54d7448feeb3f071d18ce6a342d4acd7bb6b75906ecb76d104",
    "creatures/make_catacomb_crawler.py": "b8e17f6c892464a8a8f52fd4a4c8b602ad2fee02a5e222ce9a9ce1f13d4aa781",
    "assets/refine_catalog_surfaces.py": "0317b3eb389bddf7d97fcbf596053558e14b266a89135da3383783b4d56e517d",
    "assets/surface_tiles.py": "dd4c4fb90a628721f29e9771424c8f9afb9efb5d171db01a750313696e819d01",
    "creatures/refine_catacomb_armor.py": "1184050db84ef95ed261d77cbe74fca442878a31f5d00b7a0ed9dd1740398420"
}


def blender(script,*args):
    subprocess.run(['blender','-b','--factory-startup','--disable-autoexec','-t','1',
                    '--python-exit-code','1','-P',script,'--',*args],check=True)


def check():
    for file,expected in RECIPE.items():
        if sha256((SRC/file).read_bytes()).hexdigest()!=expected:
            raise ValueError(file)


def stabilize(src,dst):
    """Order sphere corners consistently before weathering. Preserve position/UV and winding."""
    import numpy as np
    from refine_catalog_surfaces import decode_glb,encode_glb,append_view
    d,old=decode_glb(src.read_bytes())
    specs=d['accessors']
    views=d['bufferViews']
    d['accessors']=[]
    d['bufferViews']=[]
    data=bytearray()
    def get(i):
        a=specs[i]
        assert not a.get('byteOffset',0)
        v=views[a['bufferView']]
        return np.frombuffer(old,dtype={5126:'<f4',5123:'<u2'}[a['componentType']],
                             offset=v.get('byteOffset',0),count=v['byteLength']//(4 if a['componentType']==5126 else 2)).reshape(a['count'],-1)
    def add(i,x):
        v=views[specs[i]['bufferView']]
        a=dict(specs[i],bufferView=append_view(d,data,x.tobytes(),v.get('target')))
        d['accessors'].append(a)
        return len(d['accessors'])-1
    count=0
    for mesh in d['meshes']:
        p,=mesh['primitives']
        attrs=p['attributes']
        values={k:get(i) for k,i in attrs.items()}
        tri=get(p['indices']).reshape(-1,3)
        if mesh['name'].startswith('Sphere'):
            count+=1
            keys=np.hstack([values['POSITION'],values['TEXCOORD_0']])
            ix=np.lexsort(keys.T[::-1])
            assert len(np.unique(keys,axis=0))==len(ix)
            values={k:v[ix] for k,v in values.items()}
            tri=np.argsort(ix)[tri]
            tri=np.take_along_axis(tri,(tri.argmin(axis=1)[:,None]+np.arange(3))%3,axis=1)
            tri=tri[np.lexsort(tri.T[::-1])].astype('<u2')
            # Recompute smooth angle-weighted normals once in a stable summation order.
            points,inv=np.unique(values['POSITION'].astype(float),axis=0,return_inverse=True)
            sums=np.zeros_like(points)
            def unit(x):
                return x/np.linalg.norm(x,axis=1)[:,None]
            for i in range(3):
                a,b,c=inv[np.roll(tri,-i,axis=1)].T
                u,v=unit(points[b]-points[a]),unit(points[c]-points[a])
                angle=np.arccos(np.clip(np.sum(u*v,axis=1),-1.,1.))
                np.add.at(sums,a,unit(np.cross(u,v))*angle[:,None])
            values['NORMAL']=unit(sums)[inv].astype('<f4')
            assert np.isfinite(values['NORMAL']).all()
        for k,i in attrs.items():
            attrs[k]=add(i,values[k])
        p['indices']=add(p['indices'],tri)
    assert count==13
    dst.write_bytes(encode_glb(d,data))


def finish(work):
    sys.path.insert(0,str(SRC/'assets'))
    from refine_catalog_surfaces import upgrade
    stabilize(work/'prototype/LintelMantis.glb',work/'ordered.glb')
    print(upgrade(work/'ordered.glb',work/'catalog.glb',1024))
    blender(Path(__file__).resolve(),'surface',work)


def reference(work):
    check()
    if work==ROOT or ROOT in work.parents:
        raise ValueError('Use empty external scratch')
    (work/'prototype').mkdir(parents=True,exist_ok=False)
    blender(SRC/'creatures/make_lintel_mantis.py',work/'prototype')
    finish(work)


def surface(work):
    check()
    sys.path.insert(0,str(SRC/'creatures'))
    from refine_catacomb_armor import reset,import_glb,mantis_form,export_asset,check_tangent_channels
    reset()
    objects=import_glb(work/'catalog.glb')
    mantis_form(objects)
    path=work/'Reference.glb'
    export_asset(path)
    print('Textured primitives',check_tangent_channels(path))


if __name__=='__main__':
    if '--' in sys.argv:
        mode,directory=sys.argv[sys.argv.index('--')+1:]
        assert mode=='surface'
        surface(Path(directory))
    else:
        work=Path(sys.argv[1]).resolve()
        reference(work)
        if sys.argv[2:]!=['--reference']:
            assert sha256((work/'Reference.glb').read_bytes()).hexdigest()=='badfda4214d42405495935931c41fcf8303c48b2f6e50a4eec032e238fd676f8'
            blender(HERE/'rig.py',work/'Reference.glb',work/'Draft.glb')
            assert sha256((work/'Draft.glb').read_bytes()).hexdigest()=='34a8d910da0e7d03fa31328b1411c1623774cfac2d39871b57e84c8949e370fc'
            blender(HERE/'rig.py',work/'Reference.glb',work/'LintelMantis.glb','refine')
        for f in ('Reference.glb','Draft.glb','LintelMantis.glb'):
            if (work/f).exists():
                raw=(work/f).read_bytes()
                print(f,len(raw),sha256(raw).hexdigest())
