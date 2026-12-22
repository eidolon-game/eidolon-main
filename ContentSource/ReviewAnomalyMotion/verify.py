"""Read back GLB keys, subframes, wall registration and rendered motion."""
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


def blender_samples(path):
    import bpy
    from render import read
    sc,root,objects=read(path)
    assert len(bpy.data.actions)==26
    assert all(tuple(a.frame_range)==(0,80) for a in bpy.data.actions)
    mat=objects[0].active_material
    shader,=[n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED']
    assert shader.inputs['Alpha'].is_linked and shader.inputs['Emission Color'].is_linked
    assert shader.inputs['Emission Strength'].default_value==4
    result=[]
    for k in range(161):
        sc.frame_set(k//2,subframe=.5*(k%2))
        graph=bpy.context.evaluated_depsgraph_get()
        cloud=[]
        for ob in objects:
            ev=ob.evaluated_get(graph)
            assert len(ev.data.vertices)==4 and ob.active_material==mat
            cloud.append([list(ev.matrix_world @ v.co) for v in ev.data.vertices])
        result.append(cloud)
    return np.array(result)[:,:,:,[0,2,1]]*[1,1,-1]


def sample_all():
    import bpy
    from render import CONTEXT
    a,b,folder,out=map(Path,sys.argv[sys.argv.index('--')+1:])
    data=dict(A=blender_samples(a),B=blender_samples(b),blender=bpy.app.version_string)
    for name,digest in CONTEXT.items():
        assert sha256((folder/(name+'.glb')).read_bytes()).hexdigest()==digest
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str((folder/'Parete.glb').resolve()))
    wall,=bpy.context.selected_objects
    bpy.context.view_layer.update()

    def surface(x,y):
        ok,hit,_,_=wall.ray_cast((x,-.60,y),(0,1,0),distance=1.2)
        assert ok
        return -hit.y

    # Compare the actual reimported centre of every moving strip against the mortar.
    # Test the two flanks 32 mm away to distinguish a seam from bare stone.
    rays=[]
    for i in range(26):
        vertices=data['B'][:,i]
        center=vertices.mean(axis=1)
        extent=np.linalg.norm(vertices[:,1]-vertices[:,0],axis=1)
        if center[:,2].max()>.20:
            continue
        vertical=abs(vertices[80,1,1]-vertices[80,0,1])>.001
        dx,dy=(.032,0) if vertical else (0,.032)
        for k,(x,y,z) in enumerate(center):
            if extent[k]>.02:
                rays.append([i,k,vertical,x,y,z,surface(x,y),
                             surface(x+dx,y+dy),surface(x-dx,y-dy)])
    np.savez(out,**data,probes=np.array(rays))


def audit(path,observed,revised):
    from PIL import Image
    doc,buf=glb(path)
    assert len(doc['images'])==len(doc['materials'])==len(doc['textures'])==1
    png=contents(doc,buf,doc['images'][0]['bufferView'])
    with Image.open(BytesIO(png)) as image:
        assert image.mode=='RGBA' and image.size==((256,256) if revised else (64,64))
        image.load()
    assert doc['extensionsUsed']==['KHR_materials_emissive_strength']
    assert not doc.get('extensions') and not doc.get('cameras') and not doc.get('skins')
    assert doc['materials'][0]['doubleSided'] and doc['materials'][0]['alphaMode']=='BLEND'
    assert len(doc['nodes'])==27 and observed.shape==(161,26,4,3)
    clip,=doc['animations']
    assert len(clip['channels'])==(52 if revised else 26)
    curves={}
    for ch in clip['channels']:
        sampler=clip['samplers'][ch['sampler']]
        assert sampler['interpolation']==('LINEAR' if revised else 'STEP')
        times=accessor(doc,buf,sampler['input']).ravel()
        assert np.allclose(times,np.arange(81)/25)
        data=accessor(doc,buf,sampler['output'])
        expanded=np.empty((161,3))
        expanded[::2]=data
        expanded[1::2]=.5*(data[:-1]+data[1:]) if revised else data[:-1]
        curves[ch['target']['node'],ch['target']['path']]=expanded
    error=0.
    tris=0
    for n,node in enumerate(doc['nodes'][1:],1):
        part,=doc['meshes'][node['mesh']]['primitives']
        pos=accessor(doc,buf,part['attributes']['POSITION'])
        tris+=doc['accessors'][part['indices']]['count']//3
        scale=curves[n,'scale'] if revised else np.tile(node['scale'],(161,1))
        assert np.all(scale>0)
        xyz=pos*scale[:,None,:]
        if 'rotation' in node:
            assert np.allclose(node['rotation'],[0,0,2**-.5,2**-.5])
            xyz=xyz[:,:,[1,0,2]]*[-1,1,1]
        xyz+=curves[n,'translation'][:,None,:]
        error=max(error,float(np.abs(xyz-observed[:,n-1]).max()))
    assert error<1e-5,error
    assert tris<1000 and path.stat().st_size<=131072
    center=observed.mean(2)
    jumps=np.where(np.diff(center[::2,:,1],axis=0)<-.50)
    half=np.linalg.norm(observed-center[:,:,None],axis=3).max(axis=2)
    radius=max(float(half[2*i:2*i+3,j].max()) for i,j in zip(*jumps))
    if revised:
        assert radius<.00001 and half[[0,-1]].max()<.00001
        assert np.ptp(center[:,:,2])>.30
    return dict(sha256=sha256(path.read_bytes()).hexdigest(),bytes=path.stat().st_size,
                mesh_nodes=26,meshes=len(doc['meshes']),materials=1,triangles_instanced=tris,
                texture_rgba=list(image.size),texture_png_bytes=len(png),clip=clip['name'],
                channels=len(curves),keys=81,seconds=3.2,samples_reimported=161,
                max_corner_error_m=round(error,10),wraps=len(jumps[0]),
                max_radius_across_wrap_mm=round(radius*1000,6),
                max_radius_first_last_mm=round(float(half[[0,-1]].max())*1000,6),
                depth_span_centres_mm=round(float(np.ptp(center[:,:,2])*1000),3))


def registration(probes):
    details=[]
    for i in np.unique(probes[:,0]):
        rows=probes[probes[:,0]==i]
        v=bool(rows[0,2])
        mortar=rows[:,6]<.149
        banks=rows[:,7:9].min(1)>.151
        details.append(dict(source_index=int(i),axis='vertical' if v else 'horizontal',
                    fixed_mm=round(float(rows[0,3 if v else 4])*1000,2),
                    probes=len(rows),mortar=int(mortar.sum()),two_raised_sides=int(banks.sum())))
    assert len(details)==11 and (probes[:,6]<.149).all()
    return dict(two_raised_sides=sum(row['two_raised_sides'] for row in details),
                surface_tests=len(probes),mortar_hits=int((probes[:,6]<.149).sum()),
                strips=details)


def check_media(folder):
    from PIL import Image
    results={}
    for view in ('shoulder','approach','detail'):
        images=[]
        for label in ('before','after'):
            with Image.open(folder/f'{view}_{label}.png') as im:
                assert im.size==(1280,720)
                images.append(np.array(im.convert('RGB'),dtype=np.int16))
        delta=np.max(np.abs(images[1]-images[0]),axis=2)
        changed=int((delta>24).sum())
        assert changed>2000
        entry=dict(frame=40,size=[1280,720],pixels_changed_over_24=changed)
        # Entire height, starting well before the opening, at the same instant.
        if view!='detail':
            start=384 if view=='approach' else 640
            window=delta[:,start:]
            assert window.max()==0
            entry.update(unchanged_from_x=start,identical_pixels=int(window.size))
        results[view]=entry
    path=folder/'motion.mp4'
    stream,=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames',
        '-show_entries','stream=codec_name,width,height,r_frame_rate,duration,nb_read_frames',
        '-of','json',str(path)]))['streams']
    assert stream==dict(codec_name='h264',width=1280,height=770,r_frame_rate='25/1',
                        duration='3.200000',nb_read_frames='80')
    results['clip']=stream
    for row,view in enumerate(('shoulder','detail')):
        for col,label in enumerate(('before','after')):
            crop=f'crop=640:360:{640*col}:{50+row*360}'
            raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-vf',crop,
                                         '-pix_fmt','rgb24','-f','rawvideo','-'])
            film=np.frombuffer(raw,dtype='u1').reshape(80,360,640,3)
            # Check decoded motion, including a control crop on the stationary set.
            d=np.abs(np.diff(film.astype('i2'),axis=0)).max(3)
            lo,hi=(118,315) if view=='shoulder' else (80,569)
            wall=d[:,:,582:630]
            effect=d[:,:,lo:hi]
            pairs=int(((effect>18).sum((1,2))>2).sum())
            assert pairs>61 and effect.mean()>4*wall.mean()
            entry=dict(changing_pairs_of_79=pairs,mean_delta_effect=round(float(effect.mean()),4),
                       mean_delta_control=round(float(wall.mean()),4))
            if view=='shoulder' and label=='after':
                change=np.abs(film.astype('i2')-film[0]).max(3)
                hot=change[:,:,lo:hi]>30
                entry['peak_changed_pixels']=int(hot.sum((1,2)).max())
                entry['last_changed_pixels']=int(hot[-1].sum())
                assert entry['last_changed_pixels']<.04*entry['peak_changed_pixels']
                entry['exit_max_difference_from_start']=int(change[:,:,360:].max())
            results[view][label]=entry
    return results


def verify(candidate,folder,dest,*media):
    from build import trace,generate,MASTER
    trace_data=trace()
    with tempfile.TemporaryDirectory() as tmp:
        a,b,out=[Path(tmp)/name for name in ('Reference.glb','Test.glb','eval.npz')]
        generate(a,trace_data,False)
        generate(b,trace_data,True)
        assert b.read_bytes()==candidate.read_bytes()
        subprocess.run(['blender','-b','--factory-startup','--disable-autoexec','-t','3',
                        '--python-exit-code','1','-P',str(HERE/'verify.py'),'--',str(a),
                        str(candidate),str(folder),str(out)],check=True)
        with np.load(out) as samples:
            original=np.array(trace_data['frames'])
            base=samples['A'][::2,:,:,:2]
            assert np.allclose(base.mean(2),original[:,:,:2],atol=1e-6)
            assert np.allclose(np.ptp(base,axis=2)*.5,original[:,:,2:],atol=1e-6)
            before=audit(a,samples['A'],False)
            after=audit(candidate,samples['B'],True)
            wall=registration(samples['probes'])
            version=str(samples['blender'])
    delta={k:after[k]-before[k] for k in ('bytes','triangles_instanced','channels','materials')}
    result=dict(source_sha256=MASTER,profile_matches_26_ovals_at_81_keys=True,blender=version,
                before=before,after=after,delta=delta,wall=wall,unreal='NON ESEGUITO',game='NON ESEGUITO')
    if media:
        result['proof']=check_media(*media)
    dest.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(delta))


if __name__=='__main__':
    if '--' in sys.argv:
        sample_all()
    else:
        verify(*map(Path,sys.argv[1:]))
