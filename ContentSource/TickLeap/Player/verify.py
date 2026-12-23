"""Measure both skinned participants, never the gap between the actor origins."""
import sys
import json
from pathlib import Path
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build as b
from build import m,H,W
import verify as ref
quick='--probe' in sys.argv
def read(file):
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False)
    s=bpy.context.scene
    return s,s.objects['TickRig'],s.objects['Kael'],s.objects['SK_OssuaryTick_S06']
def tree(v,t):
    return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
def matrix(r):
    return np.array([p.matrix for p in r.pose.bones])
def deform(v,a):
    return v@a[:3,:3].T+a[:3,3]
def inv(r):
    return np.linalg.inv(np.array([p.matrix_local for p in r.data.bones]))
s,r,k,o=read(H/'studio.blend')
pair=[]
for f in range(145):
    s.frame_set(f)
    pair.append(np.concatenate([matrix(r),matrix(k)]))
s,r,k,o=read(W/'Zecca_Kael.blend')
b.wall.at(s,55.8)
layers=b.target(s,k)
for item in s.objects:
    item.hide_viewport=item not in (o,r,k,k.parent,r.parent) and item not in [x for x,_,_ in layers]
graph=bpy.context.evaluated_depsgraph_get()
labels=np.array([o.vertex_groups[max(p.groups,key=lambda a:a.weight).group].name for p in o.data.vertices])
rest=b.coords(o)
faces=np.array([p.vertices[:] for p in o.data.polygons])
tips=[np.where((labels==leg+'_Hook')&(rest[:,2]<.0001))[0] for leg in m.LEGS]
assert all(len(x) for x in tips)
names=[p.name for p in r.pose.bones]+[p.name for p in k.pose.bones]
assert len(names)==46 and len(r.pose.bones)==29 and len(k.pose.bones)==17
ti,ki=inv(r),inv(k)
kt=[];count=0
for obj,ids,tri in layers:
    kt.append(tri+count)
    count+=len(ids)
kt=np.vstack(kt)
def positions():
    v=deform(b.coords(o.evaluated_get(graph)),np.array(o.matrix_world))
    q=np.vstack([deform(b.coords(body.evaluated_get(graph))[ids],np.array(body.matrix_world)) for body,ids,_ in layers])
    return v,q
def envelope(v,q,limit=.095):
    near=faces[v[faces,1].min(1)<q[:,1].max()+limit]
    front=kt[q[kt,1].max(1)>v[:,1].min()-limit]
    return near,front
def surface(v,q,limit=.095):
    near,front=envelope(v,q,limit)
    gap=v[:,1].min()-q[:,1].max()
    if not len(near) or not len(front):
        return gap*1000,None,None
    qa=tree(q,front)
    ids=np.unique(near)
    val,i=min((qa.find_nearest(v[j])[3],j) for j in ids)
    return 1000*val,str(labels[i]),np.array(qa.find_nearest(v[i])[0])
def calibration(v,q):
    # Find the first touching configuration along the locked axis.
    near,front=envelope(v,q,.16)
    root=tree(q,front)
    lo,hi=-.13,.17
    def collision(offset):
        return root.overlap(tree(v+[0,offset,0],near))
    if not collision(lo):
        return lo
    assert not collision(hi)
    for _ in range(13):
        mid=(lo+hi)/2
        if collision(mid):
            lo=mid
        else:
            hi=mid
    return hi
if quick:
    for label in b.CASES:
        b.activate(s,label)
        values=[]
        for f in np.round(np.arange(b.CASES[label][0]+1,b.CASES[label][0]+8,.1),2):
            b.wall.at(s,f)
            v,q=positions()
            values.append([float(f),round(calibration(v,q)*1000,2)])
        print(label,'fit',sorted(values,key=lambda x:-x[1])[:9],flush=True)
if quick:
    sys.exit(0)
assert b.wall.digest(W/'rules.h')=='90006bc2d1d560683fc0416ed1e74db2d282632db437aa31ef7d7c303a8259c5'
report=dict(source=b.wall.digest(H/'studio.blend'),blender=bpy.app.version_string,
            zecca=b.wall.BASE,kael=b.wall.digest(W/'Hit.blend'),
            selector=ref.probe(W),contact_hz=600,feet_hz=600,tests={})
cache=dict(names=names)
parts={}
for name in m.LEGS+['FangL','FangR']:
    inside=np.char.startswith(labels,name)
    ids,remap=np.unique(faces[inside[faces].all(1)].ravel(),return_inverse=True)
    parts[name]=(ids,remap.reshape(-1,3))
sole=s.objects['Kael | Guardolo']
sole_rest=b.coords(sole)
ids_shoe=[np.flatnonzero((sole_rest[:,0]*sign>0)&(abs(sole_rest[:,2])<1e-5)) for sign in [1,-1]]
assert all(len(u)==97 for u in ids_shoe)
for label in [b.A,*b.CASES,b.MISS]:
    b.activate(s,label)
    miss=label==b.MISS
    hit,yaw,depth=b.CASES[b.B if label in (b.A,b.MISS) else label]
    if miss:
        hit=m.LAND
    delay=81 if label==b.A or miss else 39
    ready=None
    shield=[];shoes=[]
    hits=[];samples=[];gaps=[];feet=[];low=[];own=[];diff=0.;carriage=0.;edge=[]
    for i in range(1441):
        f=i/10
        b.wall.at(s,f)
        enemy=np.array(o.matrix_world)
        kael=np.array(k.matrix_world)
        carriage=max(carriage,float(abs(kael-np.array(b.hero_matrix(f,b.B if label==b.A else label))).max()),
                     float(abs(enemy[1,3]+b.travel(f,hit))))
        v=deform(b.coords(o.evaluated_get(graph)),enemy)
        if not i:
            assert abs(kael[0,3])<1e-6 and 0<-kael[1,3]<=4
        shoes.append(deform(b.coords(sole.evaluated_get(graph))[ids_shoe[0].tolist()+ids_shoe[1].tolist()],np.array(sole.matrix_world)))
        if hit+5<=f<=hit+delay:
            shield.append(np.array(r.pose.bones["Shield"].head))
        low.append(float(v[:,2].min()*1000))
        feet.append([v[ids] for ids in tips])
        if i%10==0 or abs(f-hit-delay)<1e-5:
            pm=matrix(r)
            km=matrix(k)
            if abs(f-hit-delay)<1e-5:
                ready=float(np.abs(pm-pair[0][:29]).max())
            if i%10==0:
                if label==b.B:
                    diff=max(diff,float(np.abs(pair[i//10]-np.concatenate([pm,km])).max()))
                samples.append(np.concatenate([enemy@pm@ti,kael@km@ki]))
                by={}
                for name,(ids,tri) in parts.items():
                    limb=tree(v[ids],tri)
                    for key,obj in by.items():
                        if limb.overlap(obj):
                            own.append([f,name,key])
                    by[name]=limb
        if i%10 and not 53<=f<=66:
            continue
        _,q=positions()
        separation=np.max(np.maximum(v.min(0)-q.max(0),q.min(0)-v.max(0)))
        if f<=40 or miss:
            edge.append(float(separation*1000))
        if separation>0 and not hit-.1<=f<=hit+9 and f!=144:
            continue
        near,front=envelope(v,q,.004)
        if separation<=0 and len(near) and len(front) and tree(v,near).overlap(tree(q,front)):
            hits.append(f)
        if f==144:
            final_gap=surface(v,q,.15)[0]
        if hit-.1<=f<=hit+8 and not miss:
            gap,part,point=surface(v,q,.09)
            local=deform(point,np.linalg.inv(kael)).tolist() if point is not None else None
            gaps.append([f,gap,part,local])
    positions_out={}
    for leg,p in zip(m.LEGS,zip(*feet)):
        a=np.array(p)
        positions_out[leg]=[]
        for start,end in ref.intervals(a[:,:,2].min(1)<.0005):
            drift=float(np.linalg.norm(a[start:end,:,:2]-a[start,:,:2],axis=2).max()*1000)
            positions_out[leg].append([float(start)/10,float(end-1)/10,drift])
    shoes=np.array(shoes)
    slips=[]
    for a in shoes.transpose(1,0,2):
        for start,end in ref.intervals(a[:,2]<.002):
            drift=float(np.linalg.norm(a[start:end,:2]-a[start,:2],axis=1).max()*1000)
            slips.append([drift,float(start)/10,float(end-1)/10])
    print(label,'shoes',max(slips),shoes[:,:,2].min()*1000,flush=True)
    rec=report['tests'][label]=dict(land_frame=hit,depth_m=depth,angle=yaw,
          travel_cm=100*m.distance(hit),contact=min(gaps,key=lambda x:x[1]) if gaps else None,
          sole_mm=max(slips),shoe_floor_mm=float(shoes[:,:,2].min()*1000),
          overlap=hits,limb_overlap=own,ready_error=ready,recovery_frames=delay,release_mm=final_gap,
          shield_step_mm_600=float(np.linalg.norm(np.diff(shield,axis=0),axis=1).max()*1000),foot=positions_out,
          min_floor_mm=min(low),carriage_error=carriage,minimum_bound_mm=min(edge),reopen_error=diff)
    if label in (b.A,b.B):
        cache['A' if label==b.A else 'B']=np.array(samples)
        cache['player_y']=-m.distance(hit)-depth
        np.savez(W/'pair.npz',**cache)
    (H/'proof/checks.json').write_text(json.dumps(report,indent=2)+'\n')
    print(label,'contact',rec['contact'],'hits',len(hits),hits[:3],own[:2],'end',ready,'error',carriage,'feet',min(low),max(w[-1] for l in positions_out.values() for w in l),'bound',min(edge),flush=True)

def validate(tests):
    assert set(tests)=={b.A,*b.CASES,b.MISS}
    for label,t in tests.items():
        assert t['reopen_error']<5e-6 and t['carriage_error']<2e-6
        assert t['min_floor_mm']>-.1 and not t['limb_overlap']
        assert len(t['foot'])==8 and all(tracks and max(p[-1] for p in tracks)<.2 for tracks in t['foot'].values())
        assert t['shield_step_mm_600']<2.5
        if label==b.A:
            assert len(t['overlap'])>20
            continue
        assert not t['overlap'] and t['release_mm']>30
        assert t['sole_mm'][0]<(.53 if label==b.MISS else .25) and t['shoe_floor_mm']>-.5
        assert t['ready_error']<2e-6
        if label==b.MISS:
            assert t['minimum_bound_mm']>100 and t['contact'] is None
            continue
        f,dist,part,local=t['contact']
        assert part in ('FangL','FangR') and 0<dist<.5
        assert local[0]>.05 and local[1]<-.1 and .04<local[2]<.16
        assert 0<=f-t['land_frame']<=3
def subset(obj, fn):
    p = np.array([v.co[:] for v in obj.data.vertices])
    tri = np.array([p.vertices[:] for p in obj.data.polygons])
    chosen = tri[fn(*p[tri].mean(1).T)]
    ids, t = np.unique(chosen.ravel(), return_inverse=True)
    return obj, ids, t.reshape(-1, 3)


def hem(obj, vertical):
    t = np.array([p.vertices[:] for p in obj.data.polygons])
    p = np.array([v.co[:] for v in obj.data.vertices])[t]
    z = p[:, :, 2].mean(1)
    mask = (0.28 <= z) & (z <= 0.45)
    if vertical:
        n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        mask &= abs(n[:, 2]) < 0.75 * np.linalg.norm(n, axis=1)
    ids, tri = np.unique(t[mask].ravel(), return_inverse=True)
    return obj, ids, tri.reshape(-1, 3)

def body_tests():
    objs={o.name[7:]:o for o in s.objects if o.name.startswith('Kael | ')}
    boots = objs["Pelle ingrassata"]
    shirt = objs["Lino"]
    hand = subset(objs["Oliva"], lambda x, y, z: (abs(x) > 0.27) & (z < 1))
    tests = {
        "boots": tuple(
            subset(boots, lambda x, y, z, sign=sign: (x * sign > 0.001) & (z < 0.47))
            for sign in [-1, 1]
        ),
        "cuffs_torso": (
            subset(shirt, lambda x, y, z: (abs(x) > 0.27) & (z < 1.13)),
            subset(shirt, lambda x, y, z: abs(x) < 0.185),
        ),
        "hand_pants": (hand, subset(objs["Panno"], lambda x, y, z: z > 0.5)),
        "hand_tunic": (
            hand,
            subset(objs["Cuoio"], lambda x, y, z: (abs(x) < 0.197) & (z > 0.85)),
        ),
        "hand_leather": (hand, subset(boots, lambda x, y, z: z > 0.85)),
        "hand_shoulders": (hand, subset(objs["Spalle"], lambda x, y, z: z > 1.3)),
        "hem_leather": (hem(objs["Panno"], False), hem(boots, True)),
        "hem_cuff": (hem(objs["Panno"], False), hem(objs["Cuoio"], True)),
    }
    for ob in objs.values():
        ob.hide_viewport=False
    data={}
    for label in [*b.CASES,b.MISS]:
        b.activate(s,label)
        counts=data[label]={j:[] for j in tests}
        for f in range(145):
            s.frame_set(f)
            positions={}
            for name,(lhs,rhs) in tests.items():
                pair=[]
                for ob,ids,tri in (lhs,rhs):
                    if ob not in positions:
                        positions[ob]=b.coords(ob.evaluated_get(graph))
                    pair.append(tree(positions[ob][ids],tri))
                if pair[0].overlap(pair[1]):
                    counts[name].append(f)
        print(label,{j:len(items) for j,items in counts.items()},flush=True)
    return data

target=H/'proof/checks.json'
assert report['source']==b.wall.digest(H/'studio.blend')
report['body_60hz']=body_tests()
target.write_text(json.dumps(report,indent=2)+'\n')
validate(report['tests'])
for case,counts in report['body_60hz'].items():
    assert not any(frames for name,frames in counts.items() if not name.startswith('hem_'))
print('Verificati entrambi i rig, lato, appoggi e separazione.')
