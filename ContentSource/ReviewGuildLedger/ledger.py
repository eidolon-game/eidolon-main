"""Ledger 15. Closed gatherings with a splayed fore-edge and a turned corner."""
from hashlib import sha256
from pathlib import Path

src = Path(__file__).resolve().parents[2]/'Studio/Tools/recovery/guild-ledger/make.py'
raw = src.read_bytes()
if sha256(raw).hexdigest() != 'd93cea4d1ea3f31a795339d4b29510414feed207e7d311d591f393cd786927bb':
    raise ValueError('Different S05 geometry')
# Import the original binding, ribbon and writer, without running the export loop.
helpers = raw.decode().split('for low in (False,True):')[0]
helpers = helpers.replace('T_S05_', 'T_Ledger15_').replace('image/png','image/jpeg').replace('.png','.jpg')
helpers = helpers.replace('M_S05_Binding','M_Ledger15').replace('EIDOLON S05','EIDOLON Ledger15')
helpers = helpers.replace('    js=json.dumps', '''    for i in range(5):
        views[i]['target'] = 34963 if i==4 else 34962
    js=json.dumps''')
exec(compile(helpers,str(src),'exec'))


def gathering(s):
    nx,ny=26,16
    # One solid per side. Follow the old camber, lift only the upper corner.
    def sample(i,j,f,offset):
        t=(i/nx)**1.24
        h=j/ny*2-1
        x=.002+.229*t
        y=.161*h
        z=.0065+(height(x,y,s)-.0065)*f
        edge=max((x-.150)/.081,0)**2
        fold=max((x-.231-y-.087)/.074,0)**2
        z+=edge*(.0018+.0016*sin(y*39+s))*f**4
        z+=fold*(.011 if s==1 else .0026)*f**6
        # Close the profile at the gutter. Leave the ribbon's centreline alone.
        lip=min(1,t*5)
        x+=t**3*(offset+.00074*sin(y*46+9*f+s)+.00035*cos(y*107+2*f))
        y+=h**5*lip*(offset+.00062*cos(x*79+s+7*f)+.00058*sin(x*31+19*f+s))
        return v((s*x,y,z))

    cells=[(i,0) for i in range(nx)]+[(nx,j) for j in range(ny)]
    cells+=[(i,ny) for i in range(nx,0,-1)]+[(0,j) for j in range(ny,0,-1)]
    def surface(i,j):
        return uv(1024+s*(13+990*(i/nx)**1.24),1418-1396*j/ny)
    def ring(f,offset):
        return [sample(i,j,f,offset) for i,j in cells]

    last=ring(0,-.0012)
    middle=v((s*.113,0,.0065))
    for k,a in enumerate(last):
        n=(k+1)%len(last)
        face([middle,a,last[n]],[surface(nx/2,ny/2),surface(*cells[k]),surface(*cells[n])])

    def next_ring(row,f):
        nonlocal last,prev
        sleeve(last,row,1656-208*prev,1656-208*f)
        prev,last=f,row
    prev=0
    for k,(f,dx) in enumerate([(.19,.0012),(.42,-.00045),(.60,.0016),(.81,.00021),(.944,.00165)]):
        offset=dx+.00057*sin(k*17+s*2)
        next_ring(ring(f-.027,offset),f-.027)
        next_ring(ring(f,-.0019),f)

    top={(i,j):sample(i,j,1,.00148) for j in range(ny+1) for i in range(nx+1)}
    next_ring([top[p] for p in cells],1)
    for i in range(nx):
        for j in range(ny):
            q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            face([top[p] for p in q],[surface(*p) for p in q])


bpy.ops.wm.read_factory_settings(use_empty=True)
low=False
label='SM_Guild_Ledger_Study15'
verts,faces,uvs=[],[],[]
binding()
gathering(-1)
gathering(1)
silk()
mesh=bpy.data.meshes.new(label)
mesh.from_pydata(verts,[],faces)
layer=mesh.uv_layers.new()
for poly,coords in zip(mesh.polygons,uvs,strict=True):
    for i,coord in zip(poly.loop_indices,coords,strict=True):
        layer.data[i].uv=coord
bm=bmesh.new()
bm.from_mesh(mesh)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
for e in bm.edges:
    assert e.is_manifold
    e.smooth=e.calc_face_angle()<.92
for f in bm.faces:
    f.smooth=True
bmesh.ops.triangulate(bm,faces=list(bm.faces))
bm.to_mesh(mesh)
bm.free()
mesh.update()
assert len(mesh.polygons)<=12000
mesh.materials.append(bpy.data.materials.new('M_Ledger15'))
glb(mesh,label,out/'GuildLedger.glb')
