"""Read the actual exported channels back in Blender and compare two passes."""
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
    assert len(bpy.data.actions)==(13 if revised else 7)
    if revised:
        spark=doc['meshes'][1]['primitives'][0]
        ember=accessor(doc,buf,spark['attributes']['POSITION'])
        delta=accessor(doc,buf,spark['targets'][0]['POSITION'])
        assert len(set(o.data for o in sparks))==6
        assert all(len(o.data.shape_keys.key_blocks)==2 for o in sparks)
    shader,=[n for n in flame.active_material.node_tree.nodes if n.type=='BSDF_PRINCIPLED']
    assert shader.inputs['Alpha'].is_linked and shader.inputs['Emission Color'].is_linked
    assert abs(shader.inputs['Emission Strength'].default_value-(4 if revised else 6))<1e-6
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
            if step%2==0:
                return values[k]
            return (values[k]+values[k+1])*.5

        reference=base+np.einsum('k,kij->ij',at((1,'weights')),targets)
        # This pinned Blender version keeps the authored vertex order.
        err=max(err,float(np.max(abs(xyz-reference))))
        for j in range(6):
            target=at((2+j,'translation'))
            radius=at((2+j,'scale'))
            err=max(err,float(np.max(abs(target-p[j]))),float(np.max(abs(radius-scale[j]))))
            if revised:
                local=np.empty_like(ember,dtype=np.float32)
                vertices=sparks[j].evaluated_get(graph).data.vertices
                vertices.foreach_get('co',local.ravel())
                ref=ember+delta*at((2+j,'weights'))
                err=max(err,float(np.max(abs(local[:,[0,2,1]]*[1,1,-1]-ref))))
        poses.append(xyz)
        sizes.append(scale)
        trails.append(p)
    assert err<1e-5,err
    return np.array(poses),np.array(trails),np.array(sizes),err,bpy.app.version_string


def run_import():
    a,b,dest=sys.argv[sys.argv.index('--')+1:]
    result={}
    for name,path in [('B',a),('C',b)]:
        xyz,p,rad,err,blender=imported(path,name=='C')
        for key,value in zip(['xyz','p','rad','err','version'],[xyz,p,rad,err,blender]):
            result[name+key]=value
    np.savez(dest,**result)


def audit(path,values,key):
    from PIL import Image
    revised=key=='C'
    doc,buf=glb(path)
    assert len(doc['materials'])==len(doc['images'])==len(doc['textures'])==1
    tex,=doc['images']
    png=contents(doc,buf,tex['bufferView'])
    with Image.open(BytesIO(png)) as im:
        assert im.size==(128,128) and im.mode=='RGBA'
        alpha=np.array(im)[:,:,3]
    assert len(doc['meshes'])==(7 if revised else 2) and len(doc['nodes'])==8
    assert not doc.get('cameras') and not doc.get('skins')
    assert not doc.get('extensions') and doc['extensionsUsed']==['KHR_materials_emissive_strength']
    material=doc['materials'][0]
    assert material['doubleSided'] and material['alphaMode']=='BLEND'
    strength=material['extensions']['KHR_materials_emissive_strength']['emissiveStrength']
    assert strength==(4 if revised else 6)
    assert material['emissiveTexture']['index']==material['pbrMetallicRoughness']['baseColorTexture']['index']==0
    clip,=doc['animations']
    assert all(s['interpolation']=='LINEAR' for s in clip['samplers'])
    assert len(clip['channels'])==(19 if revised else 13)
    for s in clip['samplers']:
        values_by_time=accessor(doc,buf,s['output']).reshape(76,-1)
        assert np.array_equal(values_by_time[0],values_by_time[-1])
    mesh,spark=[m['primitives'][0] for m in doc['meshes'][:2]]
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
    cycle_error=max(float(abs(v[-1]-v[0]).max()) for v in (xyz,p,r))
    dy=np.diff(p[::2,:,1],axis=0)
    frame,particle=np.where(dy<-.30)
    assert (np.bincount(particle,minlength=6)==2).all() and dy[dy>=-.30].min()>-.01
    assert len(frame)==12 and cycle_error<1e-5
    jump_size=max(float(r[2*i:2*i+3,j].max()) for i,j in zip(frame,particle))
    assert jump_size<.00001 and nf+6*ns<1000 and path.stat().st_size<=131072
    assert np.all(abs(xyz[:,0,1]-1.303*.86)<1e-5)
    step=np.linalg.norm(np.diff(xyz[::2],axis=0),axis=-1).max(axis=1)*1000
    # The transparent outer row in C is not a visible flame tip.
    details={}
    if revised:
        assert all(m['primitives']==[spark] for m in doc['meshes'][1:])
        assert all(n['mesh']==i for i,n in enumerate(doc['nodes'][1:]))
        a=alpha[:,:104]
        assert not a[-1].any() and not a[:,[0,51,52,103]].any()
        assert a[96:].mean()<.3*a[16:48].mean()
        bands={}
        for region,section in [('lower',a[16:48]),('upper',a[96:])]:
            bands[region]=dict(mean_alpha_255=round(float(section.mean()),2),
                               zero_texels=int((section==0).sum()),
                               partial_texels=int(((section>0)&(section<255)).sum()),
                               total=section.size)
        # Fractional radius of the luminous inner layer. Nodes retain separate scales.
        shrink=[accessor(doc,buf,clip['samplers'][c['sampler']]['output']).ravel()
                for c in clip['channels'] if c['target']['node']>1 and c['target']['path']=='weights']
        core=1-.996*np.array(shrink)
        assert core.shape==(6,76) and np.all(np.ptp(core,axis=1)>.7)
        assert (np.ptp(r[::2,:,1].max(axis=0))>.003)
        details.update(atlas_plume_strips=bands,
                       spark_core_relative_radius_range=np.stack([core.min(1),core.max(1)],1).round(4).tolist())
    return dict(sha256=sha256(path.read_bytes()).hexdigest(),bytes=path.stat().st_size,
                vertices_distinct_buffers=flame_v+spark_v,vertices_instanced=flame_v+6*spark_v,
                triangles_distinct_buffers=nf+ns,triangles_instanced=nf+6*ns,
                mesh_nodes=7,meshes=len(doc['meshes']),materials=1,
                texture_png_bytes=len(png),texture_rgba=[128,128],emissive_strength=strength,
                clip=clip['name'],channels=len(clip['channels']),samples_per_channel=76,seconds=3.125,
                morph_targets=len(mesh['targets']),extra_targets_per_spark=len(spark.get('targets',[])),
                unique_position_deltas_bytes=(len(mesh['targets'])*flame_v+len(spark.get('targets',[]))*spark_v)*12,
                blender=str(values[key+'version']),reimport_samples=151,
                max_reimport_error=round(float(values[key+'err']),9),
                min_flame_triangle_area_mm2=round(float(area.min()*1e6),3),
                spark_resets=len(frame),max_spark_scale_across_reset_mm=round(jump_size*1000,5),
                peak_spark_half_height_mm=(r[::2,:,1].max(0)*1000).round(2).tolist(),
                endpoint_difference=round(cycle_error,9),
                p95_step_max_flame_mm=round(float(np.percentile(step,95)),3),
                final_step_max_flame_mm=round(float(step[-1]),3),**details)


def check_media(folder):
    from PIL import Image
    result={}
    for name in ('passage','detail','side'):
        images=[]
        for label in ('before','after'):
            with Image.open(folder/f'{name}_{label}.png') as im:
                assert im.size==(912,912)
                images.append(np.array(im.convert('RGB'),dtype=float))
        diff=np.max(abs(images[1]-images[0]),axis=2)
        result[name]=dict(size=list(im.size),pixels_changed_over_24=int((diff>24).sum()))
        assert result[name]['pixels_changed_over_24']>800
    with Image.open(folder/'source.png') as im:
        im.load()
        assert im.size==(1536,536)
    path=folder/'motion.mp4'
    stream,=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames',
        '-show_entries','stream=codec_name,width,height,r_frame_rate,duration,nb_read_frames',
        '-of','json',str(path)]))['streams']
    assert stream==dict(codec_name='h264',width=1248,height=920,r_frame_rate='24/1',
                        duration='3.125000',nb_read_frames='75')
    result['clip']=stream
    # Crop out the labels. Include the wrap from the last displayed key back to 0.
    for row,label in enumerate(('before','after')):
        for col,(name,dist) in enumerate([('detail',1.25),('side',2.45),('passage',4.50)]):
            crop=f'crop=416:416:{col*416}:{row*460+44}'
            raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-vf',crop,
                                         '-pix_fmt','rgb24','-f','rawvideo','-'])
            film=np.frombuffer(raw,dtype='u1').reshape(75,416,416,3)
            ppm=416*30/(36*dist)
            def x(m):
                return round(208+ppm*m)
            def y(h):
                return round(208+ppm*(1.58-h))
            luma=film @ np.array([.2126,.7152,.0722],dtype='f4')
            delta=np.abs(np.roll(luma,-1,axis=0)-luma)
            fire=delta[:,y(2.15):y(1.19),x(-.35):x(.35)]
            wall=delta[:,y(2.15):y(1.19),6:59]
            count=int(((fire>18).sum(axis=(1,2))>2).sum())
            assert fire.mean()>wall.mean()*4 and count>=68
            # A screen-space proxy only. Count split rows in the hot upper region.
            r,g,b=film[:,y(1.94):y(1.45),x(-.30):x(.30)].astype('i2').transpose(3,0,1,2)
            hot=(r>190)&(r-b>54)&(g>65)
            adjacent=hot[:,:,1:]&hot[:,:,:-1]
            runs=(adjacent[:,:,1:]&~adjacent[:,:,:-1]).sum(axis=2)+adjacent[:,:,0]
            active=int((runs>0).sum())
            split=int((runs>1).sum())
            assert active>0
            result[name][label]=dict(distance_m=dist,frame_pairs_including_loop=75,
                changed_pairs=count,mean_luma_step_flame=round(float(fire.mean()),4),
                mean_luma_step_wall=round(float(wall.mean()),4),
                seam_luma_step_flame=round(float(fire[-1].mean()),4),
                active_upper_rows=active,split_upper_rows=split,split_percent=round(100*split/active,2))
    return result


def verify(a,candidate,dest,*media):
    from build import trace, generate, MASTER
    assert sha256(a.read_bytes()).hexdigest()=='8b32ceea947deecf66061f3c22d558bd981b8addaf23bc339030a72f1e94e48f'
    sample=trace()
    with tempfile.TemporaryDirectory() as tmp:
        b=Path(tmp)/'Test.glb'
        generate(b,sample)
        assert b.read_bytes()==candidate.read_bytes()
        out=Path(tmp)/'samples.npz'
        subprocess.run(['blender','-b','--factory-startup','--disable-autoexec','-t','4',
                        '--python-exit-code','1','-P',str(HERE/'verify.py'),'--',str(a),
                        str(candidate),str(out)],check=True)
        with np.load(out) as values:
            before,after=audit(a,values,'B'),audit(candidate,values,'C')
    delta={k:after[k]-before[k] for k in ('bytes','triangles_instanced','vertices_instanced',
                                           'materials','channels','morph_targets')}
    result=dict(source_sha256=MASTER,previous_commit='e3d8e358db1bd331599458f4845b0dbbb5770b8c',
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
