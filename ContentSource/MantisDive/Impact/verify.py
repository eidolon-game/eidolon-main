"""Evaluate the surface of the shoulder separately from the character sweep."""
import sys
import json
from pathlib import Path
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from scipy.spatial.transform import Rotation
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build as b
from build import m,H,W
import verify as ref
quick='--probe' in sys.argv
def read(file):
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False)
    s=bpy.context.scene
    return s,s.objects['Mantid'],s.objects['Kael'],s.objects['Mantis18']
def tree(x,t):
    return BVHTree.FromPolygons(x.tolist(),t.tolist(),all_triangles=True)
def patch(x,t):
    ids,sub=np.unique(t.ravel(),return_inverse=True)
    return tree(x[ids],sub.reshape(-1,3))
def matrix(r):
    return np.array([p.matrix for p in r.pose.bones])
def inv(r):
    return np.linalg.inv(np.array([p.matrix_local for p in r.data.bones]))
def polys(o):
    return np.array([p.vertices[:] for p in o.data.polygons])
def deform(x,mat):
    return x@mat[:3,:3].T+mat[:3,3]
s,r,k,o=read(H/'studio.blend')
pair=[]
for f in range(213):
    s.frame_set(f)
    pair.append(np.concatenate([matrix(r),matrix(k)]))
s,r,k,o=read(W/'Mantide_Kael.blend')
labels=np.array([o.vertex_groups[max(p.groups,key=lambda a:a.weight).group].name for p in o.data.vertices])
names=[p.name for p in r.pose.bones]+[p.name for p in k.pose.bones]
assert len(names)==43 and len(k.pose.bones)==17
rest=ref.pts(o)
faces=polys(o)
blade=faces[(labels[faces[:,0]]=='Blade_R')]
ids,bt=np.unique(blade.ravel(),return_inverse=True)
bt=bt.reshape(-1,3)
layers={obj:polys(obj) for obj in s.objects if obj.type=='MESH' and obj.find_armature()==k}
g=bpy.context.evaluated_depsgraph_get()
def get(obj):
    return deform(ref.pts(obj.evaluated_get(g)),np.array(obj.matrix_world))
def body(near,margin=.01):
    out=[]
    lo,hi=near.min(0)-margin,near.max(0)+margin
    for ob,tri in layers.items():
        p=get(ob)
        if (p.min(0)>hi).any() or (p.max(0)<lo).any():
            continue
        mask=((p>lo)&(p<hi)).all(axis=1)
        if not mask.any():
            q=p[tri]
            sl=tri[((q.max(1)>=lo)&(q.min(1)<=hi)).all(1)]
        else:
            # Remove only triangles wholly beyond the same side of one bounding plane.
            candidate=tri[(p[:,1][tri].max(1)>=lo[1])]
            q=p[candidate]
            sl=candidate[((q.max(1)>=lo)&(q.min(1)<=hi)).all(1)]
        if len(sl):
            out.append((ob.name,patch(p,sl)))
    return out
def contact(v,targets):
    p=v[ids]
    a=tree(p,bt)
    hits=[n for n,t in targets if t.overlap(a)]
    if not targets:
        return hits,None
    d,n,j=min((t.find_nearest(p[j])[3],n,j) for n,t in targets for j in np.flatnonzero(p[:,1]<p[:,1].min()+.15))
    return hits,[1000*d,n,p[j].tolist()]
def fit(label):
    b.activate(s,label)
    h,_,a=b.CASES[label]
    values=[]
    for f in np.round(np.arange(h+.3,h+4.4,.1),2):
        b.at(s,f)
        v=get(o)
        segment=v[ids]
        head=np.array(r.matrix_world@r.pose.bones['Upper_R'].head)
        targets=body(segment,.091)
        gain=b.arc(f,h)
        def overlaps(x):
            p=(segment-head)@Rotation.from_euler('x',gain*(x-a),degrees=True).as_matrix().T+head
            test=tree(p,bt)
            return any(test.overlap(t) for _,t in targets)
        vals=np.arange(12,-10.1,-1.5)
        for i,x in enumerate(vals):
            if overlaps(x):
                if i==0:
                    print('over',label,f,flush=True)
                    break
                lo,hi=x,vals[i-1]
                for _ in range(10):
                    mid=(lo+hi)/2
                    if overlaps(mid):
                        lo=mid
                    else:
                        hi=mid
                values.append([float(hi),float(f)])
                break
    print(label,'fit',sorted(values,reverse=True)[:5],flush=True)
if quick:
    for label in b.CASES:
        fit(label)
    sys.exit(0)
def limb_parts():
    sets={}
    for n in m.CHAINS:
        sets[n]=np.char.endswith(labels,'_'+n)
        sets['Low_'+n]=np.isin(labels,['Shin_'+n,'Toe_'+n])
    for side in 'LR':
        sets['Blade_'+side]=np.isin(labels,['Fold_'+side,'Blade_'+side])
    sets['Thorax']=labels=='Thorax'
    parts={}
    for n,mask in sets.items():
        subset,tri=np.unique(faces[mask[faces].all(1)].ravel(),return_inverse=True)
        parts[n]=(subset,tri.reshape(-1,3))
    return parts
parts=limb_parts()
def self_cross(v):
    found=[]
    objects={}
    for name,(indices,tri) in parts.items():
        item=tree(v[indices],tri)
        for key,other in objects.items():
            if name=='Thorax':
                if key in m.CHAINS:
                    continue
            elif name.startswith('Low_') or key.startswith('Low_'):
                continue
            if item.overlap(other):
                found.append([key,name])
        objects[name]=item
    return found
tips=[np.flatnonzero((labels=='Toe_'+n)&(rest[:,2]<.0001)) for n in m.CHAINS]
assert all(len(p)==2 for p in tips)
sole=s.objects['Kael | Guardolo']
boot=np.flatnonzero(abs(ref.pts(sole)[:,2])<1e-5)
assert len(boot)==194
ti,ki=inv(r),inv(k)
groups=ref.vertex_order(W,rest,np.array([names.index(n) for n in labels]))
cache=dict(names=names,groups=groups)
info=dict(source=b.sha(H/'studio.blend'),blender=bpy.app.version_string,origin=b.BASE,
          hz=600,bvh_hz=60,impact_hz=600,partitions=list(parts),tests={})
def fine_contact(label,record):
    b.activate(s,label)
    # Inspect the neighbours on both sides of the coarser minimum.
    mid=round(100*record['nearest'][1])
    scan=[(mid+i)/100 for i in range(-14,15)]
    def test(f):
        b.at(s,f)
        v=get(o)
        hits,nearest=contact(v,body(v[ids],.04))
        if hits:
            record['intersections'].extend([[f,name,['Blade_R']] for name in hits])
        if nearest:
            gap,material,world=nearest
            if gap<record['nearest'][0]:
                record['nearest']=[gap,f,material,deform(np.array(world),np.linalg.inv(np.array(k.matrix_world))).tolist()]
    for f in scan:
        test(f)
    peak=round(1000*record['nearest'][1])
    for i in range(-13,14):
        test((peak+i)/1000)
    record['refine']={'center_6000Hz':mid/100,'center_60000Hz':peak/1000}

def check(label):
    b.activate(s,label)
    h,total,aim,stop,yaw=b.distances(label)
    miss=label==b.MISS
    end=m.READY if miss else h+51
    rec=info['tests'][label]=dict(stop_frame=None if miss else h,ready_frame=end,angle=yaw,
          travel_cm=100*(total if miss else stop),lock_cm=100*aim)
    tracks=[];shoes=[];frames=[];gaps=[];inter=[];collisions=[];zmin=[];sep=[];reopen=0.;carriage=0.
    hidden=False
    for i in range(2121):
        f=i/10
        skip=(f<69 or (label in b.CASES and 128<f<212))
        if skip!=hidden:
            for ob in layers:
                if ob!=sole:
                    ob.hide_viewport=skip
            hidden=skip
        b.at(s,f)
        enemy=np.array(o.matrix_world)
        kael=np.array(k.matrix_world)
        mp,kp=b.track(f,label)
        carriage=max(carriage,float(abs(enemy[:3,3]-np.array(mp)).max()),float(abs(kael[:3,3]-np.array(kp)).max()))
        v=get(o)
        shoes.append(get(sole)[boot])
        floor=1.8*((v[:,1]>=-1)&(v[:,1]<=1)&(abs(v[:,0])<=1))
        zmin.append(float((v[:,2]-floor).min()*1000))
        v0=v[tips].copy()
        v0[:,:,2]-=floor[tips]
        tracks.append(v0)
        if abs(f-h)<1e-4 and not miss:
            rec.update(stop_low_mm=float(v[:,2].min()*1000),unresolved_vertical_mm=1000*float(enemy[2,3]))
        if abs(f-end)<1e-4:
            rec.update(ready_error=float(np.abs(matrix(r)-pair[0][:26]).max()))
        if i%10==0:
            pm,km=matrix(r),matrix(k)
            if label==b.B:
                reopen=max(reopen,float(np.abs(np.concatenate([pm,km])-pair[i//10]).max()))
            frames.append(np.concatenate([enemy@pm@ti,kael@km@ki]))
            if label!=b.A:
                found=self_cross(v)
                if found:
                    collisions.append([f,found])
        if i%10 and (miss or not h-.5<=f<=h+9):
            continue
        # Before F69 Kael and the locked dive are far apart along the attack axis.
        # After F128 the hit pair is constant. Keep the final separation measurement.
        if f<69 or (label in b.CASES and 128<f<212):
            continue
        band=h-.2<=f<=h+4.1 and not miss
        margin=.07 if band else .001
        target=body(v,margin) if not miss else []
        if miss:
            q=np.vstack([get(ob) for ob in layers])
            bound=np.max(np.maximum(v.min(0)-q.max(0),q.min(0)-v.max(0)))
            if bound<=0:
                target=body(v,margin)
        if target:
            # The entire mesh is tested, even when the predicted shoulder contact is absent.
            main=tree(v,faces)
            for name,t in target:
                cross=main.overlap(t)
                if cross:
                    inter.append([f,name,sorted(set(labels[faces[j,0]] for j,_ in cross))])
            if band:
                _,nearest=contact(v,target)
                if nearest:
                    gap,material,world=nearest
                    gaps.append([gap,f,material,deform(np.array(world),np.linalg.inv(kael)).tolist()])
        if f==212 or miss:
            q=np.vstack([get(ob) for ob in layers])
            sep.append(float(np.max(np.maximum(v.min(0)-q.max(0),q.min(0)-v.max(0)))*1000))
    contacts={}
    for j,name in enumerate(m.CHAINS):
        leg=np.array(tracks)[:,j]
        windows=[]
        for start,finish in ref.intervals(abs(leg[:,:,2].min(1))<.0005):
            q=leg[round(start*10):round(finish*10)+1,:,:2]
            windows.append([start,finish,float(np.linalg.norm(q-q[0],axis=2).max()*1000)])
        contacts[name]=windows
    shoes=np.array(shoes)
    drift=[]
    for vert in shoes.transpose(1,0,2):
        for start,finish in ref.intervals(vert[:,2]<.002):
            xy=vert[round(start*10):round(finish*10)+1,:2]
            drift.append(float(np.linalg.norm(xy-xy[0],axis=1).max()*1000))
    rec.update(foot=contacts,nearest=min(gaps) if gaps else None,intersections=inter,
               limbs=collisions,sole_mm=max(drift),min_floor_mm=min(zmin),
               min_shoe_mm=float(shoes[:,:,2].min()*1000),release_bound_mm=sep[-1],
               miss_clearance_mm=min(sep) if miss else None,carriage_error=carriage,reopen=reopen)
    if label in b.CASES:
        fine_contact(label,rec)
    if label in (b.A,b.B):
        cache['A' if label==b.A else 'B']=np.array(frames)
        np.savez(W/(label+'.npz'),**cache)
    (W/(label+'.json')).write_text(json.dumps(dict(source=info['source'],test=rec)))
    print(label,'nearest',rec['nearest'],'contacts',len(inter),inter[:2],inter[-1:],'self',len(collisions),collisions[:1],'rest',rec['ready_error'],'feet',max(w[-1] for l in contacts.values() for w in l),max(drift),'floor',min(zmin),rec['min_shoe_mm'],'end',sep[-1],carriage,reopen,flush=True)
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
        for f in range(66,128):
            s.frame_set(f)
            positions={}
            for name,(lhs,rhs) in tests.items():
                pair=[]
                for ob,ids,tri in (lhs,rhs):
                    if ob not in positions:
                        positions[ob]=ref.pts(ob.evaluated_get(g))
                    pair.append(tree(positions[ob][ids],tri))
                if pair[0].overlap(pair[1]):
                    counts[name].append(f)
        print(label,{j:len(items) for j,items in counts.items()},flush=True)
    return data


def supplement():
    data=body_tests()
    extra={}
    for label in [*b.CASES,b.MISS]:
        b.activate(s,label)
        wrist=[]
        thorax=[]
        for i in range(66*4,128*4+1):
            b.at(s,i/4)
            wrist.append([np.array(k.pose.bones['Hand.'+side].head) for side in 'LR'])
            thorax.append(np.array(r.pose.bones['Thorax'].head))
        s.frame_set(212)
        p=get(o)
        # With x, y and z bounds overlapping, measure the actual sampled separation.
        q=np.vstack([get(ob) for ob in layers])
        shell=tree(p,faces)
        front=q[q[:,1]>p[:,1].min()-.3]
        gap=min((shell.find_nearest(pt)[3] for pt in front),default=.3)
        extra[label]=dict(body_cross=data[label],final_player_vertex_mm=1000*float(gap),
            wrist_step_240mm=float(np.linalg.norm(np.diff(wrist,axis=0),axis=-1).max()*1000),
            chest_step_240mm=float(np.linalg.norm(np.diff(thorax,axis=0),axis=-1).max()*1000))
        print(label,'release and speed',gap,extra[label]['wrist_step_240mm'],extra[label]['chest_step_240mm'],flush=True)
    return extra


def probe_angles():
    import subprocess
    program=r"""
#include "rules.h"
#include <iostream>
#include <iomanip>
using namespace EidolonLintelMantis;
int main() {
  std::cout << std::setprecision(14);
  for(int hz:{30,60,120}) for(double lock:{368.,400.,5680./13.})
  for(int yaw:{0,25,60}) for(bool hit:{false,true}) {
    Attack a;
    if(a.Begin(false,lock)||a.Begin(true,19.99)||a.Begin(true,520.01))return 1;
    if(!a.Begin(true,lock)||a.Begin(true,lock)||a.Land(true))return 2;
    const double ledge=165./std::max(.55,std::cos(yaw*std::acos(-1.)/180));
    const double dist=lock-80.,total=a.LockedDistanceCm;
    double d=0;
    int stop=0,ready=0;
    const float dt=1.f/hz;
    for(int tick=1;tick<=hz*5;++tick){
      if(a.Current==Phase::Dive) {
        d+=a.DiveDistance(dt);
        if(d>=dist){
          if(!a.Land(hit)||a.Land(hit)||a.Begin(true,lock))return 3;
          if(std::abs(a.DamageMultiplier()-(hit?1.:1.6))>1.e-6)return 4;
          stop=tick;
          continue;
        }
      }
      a.AdvanceTime(dt);
      if(a.Current==Phase::Ready){ready=tick;break;}
    }
    if(!stop||ready<=stop||a.DamageMultiplier()!=1||!a.Begin(true,lock))return 5;
    std::cout<<hz<<" "<<lock<<" "<<yaw<<" "<<hit<<" "<<stop<<" "<<ready<<" "
      <<180*(1.-DropProgress(dist,ledge,total))<<"\n";
  }
}
"""
    subprocess.run(['c++','-std=c++17','-x','c++','-','-o','angles'],cwd=W,input=program,text=True,check=True)
    records=[]
    for row in subprocess.check_output([W/'angles'],text=True).splitlines():
        hz,lock,yaw,hit,stop,ready,height=map(float,row.split())
        records.append(dict(hz=int(hz),lock_cm=lock,ledge_angle_deg=int(yaw),
            player=bool(hit),stop_tick=int(stop),ready_tick=int(ready),residual_height_cm=height))
        if yaw==0 and hit:
            t=next(t for t in info['tests'].values() if t['stop_frame'] and abs(t['lock_cm']-lock)<1e-4)
            assert abs(height*10-t['unresolved_vertical_mm'])<.01
    assert len(records)==54
    return records

def validate(result):
    tests=result['tests']
    assert len(tests[b.A]['intersections'])>0
    assert {r['hz'] for r in result['rules']}=={30,60,120}
    assert sorted((r['land_tick'],r['ready_tick'],r['damage_multiplier'])
                  for r in result['rules'] if r['hz']==60)==[(74,125,1),(74,200,1.6),(83,209,1.6)]
    for label in [*b.CASES,b.MISS]:
        t=tests[label]
        miss=label==b.MISS
        assert t['carriage_error']<2e-6 and t['reopen']<5e-6
        assert t['ready_error']<2e-6
        assert not t['intersections'] and not t['limbs'],label
        assert t['min_floor_mm']>-.1 and t['min_shoe_mm']>-.5
        assert t['sole_mm']<(.53 if miss else .25)
        assert len(t['foot'])==6
        for windows in t['foot'].values():
            assert len(windows)==2 and max(u[2] for u in windows)<.2
        if miss:
            assert t['miss_clearance_mm']>100 and t['nearest'] is None
            assert abs(t['ready_frame']-208.2)<1e-5
        else:
            gap,frame,hit,p=t['nearest']
            assert 0<gap<.5 and hit=='Kael | Spalle' and p[0]<0 and 1.28<p[2]<1.55,(label,t['nearest'])
            assert 0<=frame-t['stop_frame']<=3
            assert abs(t['ready_frame']-t['stop_frame']-51)<1e-5
        ext=result['extra'][label]
        assert ext['final_player_vertex_mm']>30
        assert ext['wrist_step_240mm']<(25 if miss else 14) and ext['chest_step_240mm']<26
        for part,hits in ext['body_cross'].items():
            if not part.startswith('hem_'):
                assert not hits,(label,part,hits[:5])
    print("OK",len(tests),"sequenze con i due rig")

def finish():
    sources={
        '../Kael.glb':'0e4b21da427bc4f4137c58048199395abbfe6886e5ba7f7bec4befee2c72730f',
        'Mantis.glb':'b79c215a9381a3c0181949a5e2c3550ee2351a6bb596f5ba0278f191cf54d2cf',
        'continuity.py':'58af4c2e9b9c8f023ebab83df5e7518d2ecc1b5f9b620353e65ddcca62f6c15d',
        'stage.py':'a7dc30e7dc704f1b9ffea5b8557749d34c45dc43c7d1e4c9c341136070710e3e',
        'rules.h':'53c2611735805fa5227e338641e22af510a6c7eb69c0150585088bca58b65759',
        'paired.py':'4871c640bbdbf3aa8ca200de65bbc0dc71ccc44369524836c9c715c7af847e7a',
        'Floor.glb':'5c783930aa0207dfb66ebc68ac345e005a21aba2791f9d0befbef2df05150015',
        'KaelArms.blend':'200d269df14cc07e642c18e086483f27dcd290518a6d6d13a46eb9ba31d149c4',
        'Hit.blend':'e7a6abcf3fa35d1219d3d8371b1171619e7f46bdf808d898d99d4cd6293fbb72',
    }
    assert all(b.sha(W/name)==value for name,value in sources.items())
    info['inputs']=sources
    for label in [b.A,*b.CASES,b.MISS]:
        part=json.loads((W/(label+'.json')).read_text())
        assert part['source']==info['source']
        info['tests'][label]=part['test']
    info['rules']=ref.probe(W)
    info['rule_variants_only']=probe_angles()
    extra=json.loads((W/'body.json').read_text())
    assert extra['source']==info['source']
    info['extra']=extra['data']
    cache.update(dict(np.load(W/(b.A+'.npz'))))
    cache.update(dict(np.load(W/(b.B+'.npz'))))
    assert np.abs(cache['B'][126:]-cache['B'][126]).max()<2e-6
    assert np.abs(cache['B'][:71]-cache['A'][:71]).max()<2e-6
    validate(info)
    np.savez(W/'pair.npz',**cache)
    (H/'proof/checks.json').write_text(json.dumps(info,indent=2)+'\n')
if '--case' in sys.argv:
    label=sys.argv[sys.argv.index('--case')+1]
    assert label in (b.A,*b.CASES,b.MISS)
    check(label)
elif '--body-only' in sys.argv:
    (W/'body.json').write_text(json.dumps(dict(source=info['source'],data=supplement())))
else:
    if '--assemble' not in sys.argv:
        for label in [b.A,*b.CASES,b.MISS]:
            check(label)
        (W/'body.json').write_text(json.dumps(dict(source=info['source'],data=supplement())))
    finish()
