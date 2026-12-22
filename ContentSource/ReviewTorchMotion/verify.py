"""Read the actual exported channels back in Blender and compare against the trace."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
sys.dont_write_bytecode=True


def glb(path):
    b=Path(path).read_bytes()
    assert struct.unpack_from('<4sII',b)==(b'glTF',2,len(b))
    n=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+n]), b[28+n:]


def contents(doc,buf,view):
    v=doc['bufferViews'][view]
    start=v.get('byteOffset',0)
    return buf[start:start+v['byteLength']]


def accessor(doc,buf,i):
    acc=doc['accessors'][i]
    data=contents(doc,buf,acc['bufferView'])
    dtype={5126:'<f4',5123:'<u2'}[acc['componentType']]
    a=np.frombuffer(data,dtype).reshape(acc['count'],-1)
    assert np.isfinite(a).all()
    return a.astype(float)


def imported(path, revised):
    import bpy
    from render import read
    scene, flame, sparks=read(path)
    doc,buf=glb(path)
    obj=doc['meshes'][0]['primitives'][0]
    base=accessor(doc,buf,obj['attributes']['POSITION'])
    targets=np.stack([accessor(doc,buf,t['POSITION']) for t in obj['targets']])
    assert len(flame.data.shape_keys.key_blocks)==1+len(targets)
    clip,=doc['animations']
    assert len(bpy.data.actions)==7
    assert all(tuple(a.frame_range)==(0,75) for a in bpy.data.actions)
    curves={}
    for c in clip['channels']:
        s=clip['samplers'][c['sampler']]
        times=accessor(doc,buf,s['input']).ravel()
        assert np.allclose(times,np.arange(76)/24)
        key=c['target']['node'],c['target']['path']
        curves[key]=accessor(doc,buf,s['output']).reshape(76,-1)
    # Half steps catch unintended backwards streaks at spark respawns.
    poses=[]
    sizes=[]
    trails=[]
    err=0.
    for step in range(151):
        k=step//2
        scene.frame_set(k,subframe=(step%2)*.5)
        graph=bpy.context.evaluated_depsgraph_get()
        vertices=flame.evaluated_get(graph).data.vertices
        xyz=np.empty((len(vertices),3),np.float32)
        vertices.foreach_get('co',xyz.ravel())
        xyz=xyz[:,[0,2,1]]*[1,1,-1]
        p=np.array([list(o.matrix_world.translation) for o in sparks])[:,[0,2,1]]*[1,1,-1]
        scale=np.array([list(o.scale) for o in sparks])[:,[0,2,1]]
        assert (scale>0).all() and np.isfinite(xyz).all()

        def at(key):
            values=curves[key]
            if step%2==0 or (not revised and key[1]=='translation'):
                return values[k]
            return (values[k]+values[k+1])*.5

        reference=base+np.einsum('k,kij->ij',at((1,'weights')),targets)
        # This pinned Blender version keeps the authored vertex order.
        err=max(err,float(np.max(abs(xyz-reference))))
        for j in range(6):
            target=at((2+j,'translation'))
            radius=at((2+j,'scale')) if revised else doc['nodes'][2+j]['scale']
            err=max(err,float(np.max(abs(target-p[j]))),float(np.max(abs(radius-scale[j]))))
        poses.append(xyz)
        sizes.append(scale)
        trails.append(p)
    assert err<1e-5,err
    return np.array(poses),np.array(trails),np.array(sizes),err,bpy.app.version_string


def run_import():
    a,b,dest=sys.argv[sys.argv.index('--')+1:]
    result={}
    for name,path in [('a',a),('b',b)]:
        xyz,p,rad,err,blender=imported(path,name=='b')
        for key,value in zip(['xyz','p','rad','err','version'],[xyz,p,rad,err,blender]):
            result[name+key]=value
    np.savez(dest,**result)


def audit(path,values,key):
    from PIL import Image
    revised=key=='b'
    doc,buf=glb(path)
    assert len(doc['materials'])==len(doc['images'])==len(doc['textures'])==1
    tex,=doc['images']
    png=contents(doc,buf,tex['bufferView'])
    with Image.open(BytesIO(png)) as im:
        assert im.size==(128,128) and im.mode=='RGBA'
        im.load()
    assert len(doc['meshes'])==2 and len(doc['nodes'])==8
    assert not doc.get('cameras') and not doc.get('skins')
    assert not doc.get('extensions') and doc['extensionsUsed']==['KHR_materials_emissive_strength']
    material=doc['materials'][0]
    assert material['doubleSided'] and material['alphaMode']=='BLEND'
    assert material['extensions']['KHR_materials_emissive_strength']['emissiveStrength']==6
    mesh,spark=[m['primitives'][0] for m in doc['meshes']]
    def count(idx):
        return doc['accessors'][idx]['count']
    flame_v=count(mesh['attributes']['POSITION'])
    spark_v=count(spark['attributes']['POSITION'])
    nf,ns=(count(p['indices'])//3 for p in [mesh,spark])
    xyz,p,r=(values[key+k] for k in ('xyz','p','rad'))
    assert xyz.shape==(151,flame_v,3) and p.shape==r.shape==(151,6,3)
    faces=accessor(doc,buf,mesh['indices']).astype(int).reshape(-1,3)
    a,b,c=xyz[:,faces].transpose(2,0,1,3)
    area=np.linalg.norm(np.cross(b-a,c-a),axis=-1)*.5
    assert np.all(area>1e-10)
    if revised:
        edges=np.c_[faces.ravel(),np.roll(faces,1,axis=1).ravel()]
        _,n=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
        assert np.all(n==2) and len(np.unique(edges,axis=0))==len(edges)
    # Extract the three tips in left, centre, right order from the actual reimport.
    tips=xyz[::2,[229,144,314] if revised else [1,4,7]]
    cycle_error=max(float(abs(v[-1]-v[0]).max()) for v in (xyz,p,r))
    wraps=np.diff(p[::2,:,1],axis=0)<-.5
    frame,spark_id=np.where(wraps)
    # Largest radius (in any axis) at both ends and midpoint of a reset.
    jump_size=max(float(r[2*i:2*i+3,j].max()) for i,j in zip(frame,spark_id))
    assert len(frame)==12
    if revised:
        assert cycle_error<1e-5 and jump_size<.00001
        assert np.all(np.ptp(tips[:,:,0],axis=0)>.05)
        assert np.ptp(xyz[:,:,2],axis=1).min()>.1
        assert nf+6*ns<1000 and path.stat().st_size<=131072
        assert np.all(abs(xyz[:,0,1]-1.303*.86)<1e-5)
    y=tips[:-1,:,1]
    step=np.linalg.norm(np.diff(xyz[::2],axis=0),axis=-1).max(axis=1)*1000
    if revised:
        assert step[-1] <= np.percentile(step,95)
        assert np.max(abs(np.corrcoef(y.T)-np.eye(3)))<.80
    sample_tips={str(k):(tips[k]*1000).round(3).tolist() for k in (0,14,25,37,50,62,74,75)}
    return dict(sha256=sha256(path.read_bytes()).hexdigest(),bytes=path.stat().st_size,
                vertices_stored=flame_v+spark_v,vertices_instanced=flame_v+6*spark_v,
                triangles_stored=nf+ns,triangles_instanced=nf+6*ns,mesh_nodes=7,
                primitives_stored=2,materials=1,texture_png_bytes=len(png),texture_rgba=[128,128],
                clip=doc['animations'][0]['name'],channels=len(doc['animations'][0]['channels']),
                samples_per_channel=76,seconds=3.125,morph_targets=len(mesh['targets']),
                position_deltas_bytes=len(mesh['targets'])*flame_v*12,
                blender=str(values[key+'version']),reimport_samples=151,
                max_reimport_error=round(float(values[key+'err']),9),
                min_flame_triangle_area_mm2=round(float(area.min()*1e6),3),
                peak_to_peak_x_mm=(1000*np.ptp(tips[:,:,0],axis=0)).round(2).tolist(),
                height_correlation=np.corrcoef(y.T).round(4).tolist(),
                minimum_depth_mm=round(float(1000*np.ptp(xyz[:,:,2],axis=1).min()),2),
                spark_resets=len(frame),max_spark_radius_across_reset_mm=round(jump_size*1000,5),
                endpoint_difference=round(cycle_error,9),
                tip_positions_xyz_mm_left_center_right=sample_tips,
                p95_step_max_flame_mm=round(float(np.percentile(step,95)),3),
                final_step_max_flame_mm=round(float(step[-1]),3),
                flame_height_m=[round(float(n),5) for n in
                                [xyz[:,:,1].max(axis=1).min(),xyz[:,:,1].max()]])


def check_media(folder):
    from PIL import Image
    result={}
    for name in ('passage','detail','side'):
        images=[]
        for label in ('before','after'):
            with Image.open(folder/f'{name}_{label}.png') as im:
                assert im.size==((1440,900) if name=='passage' else (1280,960))
                images.append(np.array(im.convert('RGB'),dtype=float))
        diff=np.max(abs(images[1]-images[0]),axis=2)
        result[name]=dict(size=list(im.size),pixels_changed_over_24=int((diff>24).sum()))
        assert result[name]['pixels_changed_over_24']>1500
    with Image.open(folder/'source.png') as im:
        im.load()
        assert im.size==(1536,536)
    path=folder/'motion.mp4'
    stream,=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames',
        '-show_entries','stream=codec_name,width,height,r_frame_rate,duration,nb_read_frames',
        '-of','json',str(path)]))['streams']
    assert stream==dict(codec_name='h264',width=1344,height=668,r_frame_rate='24/1',
                        duration='3.125000',nb_read_frames='75')
    result['clip']=stream
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),
                                 '-pix_fmt','gray','-f','rawvideo','-'])
    film=np.frombuffer(raw,dtype='u1').reshape(75,668,1344)[:,54:630]
    for label,half in zip(('before','after'),np.split(film,2,axis=2)):
        frame_delta=np.abs(np.diff(half.astype(np.int16),axis=0))
        fire=frame_delta[:,180:390,224:448]
        wall=frame_delta[:,180:390,10:138]
        count=int(((fire>18).sum(axis=(1,2))>2).sum())
        assert fire.mean()>wall.mean()*4 and count>=68
        result[label]=dict(frame_pairs=74,changed_pairs=count,
                           mean_luma_step_flame=round(float(fire.mean()),4),
                           mean_luma_step_wall=round(float(wall.mean()),4))
    return result


def verify(candidate,dest,*media):
    from build import trace, generate, MASTER
    sample=trace()
    with tempfile.TemporaryDirectory() as tmp:
        a=Path(tmp)/'Profile.glb'
        b=Path(tmp)/'Test.glb'
        generate(a,sample,False)
        generate(b,sample,True)
        assert b.read_bytes()==candidate.read_bytes()
        out=Path(tmp)/'samples.npz'
        subprocess.run(['blender','-b','--factory-startup','--disable-autoexec','-t','4',
                        '--python-exit-code','1','-P',str(HERE/'verify.py'),'--',str(a),
                        str(candidate),str(out)],check=True)
        with np.load(out) as values:
            before,after=audit(a,values,'a'),audit(candidate,values,'b')
            raw=np.array([f['tips'] for f in sample['frames']]).reshape(76,9,2)*[.86,-.86]
            assert np.allclose(values['axyz'][::2,:9,:2],raw,atol=1e-6)
            core=np.array([f['core'] for f in sample['frames']])*.86
            disk=values['axyz'][::2,9:,:2]
            assert np.allclose(disk.mean(1),core[:,:2],atol=1e-6)
            assert np.allclose(np.ptp(disk,axis=1)/2,core[:,2:],atol=1e-6)
            emb=np.array([f['sparks'] for f in sample['frames']])*.86
            assert np.allclose(values['ap'][::2,:,:2],emb[:,:,:2],atol=1e-6)
            assert np.allclose(values['arad'][::2,:,:2],emb[:,:,2:],atol=1e-6)
    delta={k:after[k]-before[k] for k in ('bytes','triangles_instanced','vertices_instanced',
                                           'materials','channels','morph_targets')}
    result=dict(source_sha256=MASTER,profile_matches_source_samples=True,
                before=before,after=after,delta=delta,unreal='NON ESEGUITO',game='NON ESEGUITO')
    if media:
        result['proof']=check_media(*media)
    dest.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(delta))


if __name__=='__main__':
    if '--' in sys.argv:
        run_import()
    else:
        verify(*map(Path,sys.argv[1:]))
