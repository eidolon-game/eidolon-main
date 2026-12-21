"""Il falò aggiunge solo un componente grafico al braciere delle discese."""
import json
import math
import os
from pathlib import Path
import re
import runpy
import struct
import subprocess
import tempfile
import unittest
import zlib

ROOT = Path(__file__).resolve().parents[1]
CPP = (ROOT/"Source/LaGola/GolaFaloCenere.cpp").read_text(encoding="utf-8")
FX = runpy.run_path(str(ROOT/"Content/Python/gola_falo_cenere.py"))
BASES = [tuple(map(float,s.split(","))) for s in re.findall(
    r"\{([^{}]+)\}",CPP.split("Focolai[][4]")[1].split(";")[0])]


def fbx_points(blob):
    # La prima geometria è quella visibile. La seconda è la collisione.
    version = struct.unpack_from("<I",blob,23)[0]
    header = struct.Struct("<IIIB" if version<7500 else "<QQQB")
    def nodes(i):
        while i+header.size<=len(blob):
            end,_,size,n = header.unpack_from(blob,i)
            if not end:
                break
            if end<=i or end>len(blob):
                raise ValueError("Nodo FBX incompleto")
            j = i+header.size+n
            if blob[i+header.size:j]==b"Vertices":
                yield blob[j:j+size]
            if j+size+header.size<end:
                yield from nodes(j+size)
            i = end
    raw = next(nodes(27))
    n,comp,total = struct.unpack_from("<III",raw,1)
    data = raw[13:13+total]
    if comp:
        data = zlib.decompress(data)
    if n%3 or chr(raw[0]) not in "fd":
        raise ValueError("Formato vertici")
    xyz = struct.unpack("<"+str(n)+chr(raw[0]),data)
    return list(zip(xyz[::3],xyz[1::3],xyz[2::3]))


def coals(blob):
    size = struct.unpack_from("<I",blob,12)[0]
    doc = json.loads(blob[20:20+size])
    face = next(q for q in doc["meshes"][0]["primitives"] if doc["materials"][q["material"]]["name"]=="M_Coals")
    def unpack(ref,fmt):
        a = doc["accessors"][ref]
        view = doc["bufferViews"][a["bufferView"]]
        start = 28+size+view.get("byteOffset",0)+a.get("byteOffset",0)
        step = view.get("byteStride",struct.calcsize(fmt))
        return [struct.unpack_from(fmt,blob,start+i*step) for i in range(a["count"])]
    pts = [(x*100,y*100,z*100) for x,z,y in unpack(face["attributes"]["POSITION"],"<3f")]
    idx = [i for i, in unpack(face["indices"],"<H")]
    return pts,[(pts[a],pts[b],pts[c]) for a,b,c in zip(idx[::3],idx[1::3],idx[2::3])]


def height(faces,x,y):
    hits = []
    for a,b,c in faces:
        dx,dy = b[0]-a[0],b[1]-a[1]
        ex,ey = c[0]-a[0],c[1]-a[1]
        det = dx*ey-dy*ex
        if abs(det)<.00001:
            continue
        u = ((x-a[0])*ey-(y-a[1])*ex)/det
        v = ((y-a[1])*dx-(x-a[0])*dy)/det
        if min(u,v,1-u-v)>=-.0001:
            hits.append(a[2]*(1-u-v)+b[2]*u+c[2]*v)
    return max(hits)


class Falo(unittest.TestCase):
    @unittest.skipUnless(os.getenv("GOLA_BRACIERE"),"GLB e FBX privati")
    def test_origine_e_carbone_del_braciere(self):
        base = Path(os.environ["GOLA_BRACIERE"])
        mesh = fbx_points(base.with_suffix(".fbx").read_bytes())
        pts,faces = coals(base.with_suffix(".glb").read_bytes())
        self.assertAlmostEqual(max(p[2] for p in mesh)*100.,108.47665,delta=.003)
        fbx = {(round(x*100,3),round(-y*100,3),round(z*100,3)) for x,y,z in mesh}
        self.assertTrue(all(tuple(round(v,3) for v in p) in fbx for p in pts))
        for x,y,h,r in BASES:
            for a,b in ((x,y),(-x,-y),(-y,x),(y,-x),(x,-y),(-x,y),(y,x),(-y,-x)):
                top = height(faces,a,b)
                self.assertGreater(top,97.)
                self.assertGreater(97.+h-top,13.)
                self.assertLess(math.hypot(a,b)+r,30.)

    def test_geometria_e_aggancio(self):
        self.assertEqual(len(BASES),9)
        self.assertIn("SetCollisionEnabled(ECollisionEnabled::NoCollision)",CPP)
        self.assertIn("SetCanEverAffectNavigation(false)",CPP)
        self.assertIn("Fiamme->SetupAttachment(Cesto)",CPP)
        self.assertIn("Fuoco->Tags.Contains(Marchio)",CPP)
        self.assertIn(FX["NAME"],CPP)
        self.assertEqual(CPP.count("CreateMeshSection_LinearColor("),1)
        for word in ("SpawnActor", "SetActorLocation", "Interactables", "Tick(", "PointLight", "SaveGame"):
            self.assertNotIn(word,CPP)
        # Sei anelli con due triangoli per lato e per anello, fondi compresi.
        rings = len(re.search(r"Quota\[\] = \{(.*?)\}",CPP)[1].split(","))
        self.assertEqual(2*rings*(len(BASES)*8+16*5+11*4),2352)

    def test_movimento_e_scomparsa(self):
        self.assertIn("t*t",FX["MOVIMENTO"])
        self.assertIn("5530.",FX["VISIBILE"])
        self.assertIn("SetCullDistance(5900.f)",CPP)
        self.assertIn("if (Dati.x > 1.05) return float3(0.,0.,0.)",FX["MOVIMENTO"])
        self.assertIn("1.-smoothstep(.59,.87,eta)",FX["VISIBILE"])
        for j in range(361):
            phase = math.tau*j/360
            for i in range(120):
                t = i/24
                sway = 5.9*math.sin(7.9*t+phase*1.6)+3.6*math.sin(13.9*t-phase)+2.4*math.sin(3.1*t+phase)
                self.assertGreater(min(q[2] for q in BASES)+sway,12.)
                self.assertLess(97.+max(q[2] for q in BASES)+sway,173.)

    def test_fuoco_dopo_import_e_prima_dell_import(self):
        names = ('CaricaFuoco(TEXT("M_GolaFaloAmbra"))',
                 'CaricaFuoco(TEXT("M_GolaFaloCenere"))',
                 'GolaCeri::Materiale(Fuoco,')
        pos = [CPP.index(t) for t in names]
        self.assertEqual(pos, sorted(pos))
        self.assertIn('FMath::IsFinite(Prova)', CPP)
        self.assertIn('FMath::Clamp(Prova,.18f,2.f)', CPP)
        self.assertIn('clamp(Vigore,.18,2.)', FX["LUCE"])
        self.assertIn('abs(dot(Normale, Occhio))', FX["LUCE"])

    def test_andamento_ambra_e_centro(self):
        # Campionare il contributo emesso prima di esposizione e tonemapping.
        src = FX["LUCE"]
        palette = {
            k:tuple(float(x) for x in components.split(","))
            for k,components in re.findall(r"float3 (\w+) = float3\(([\d.,]+)\)",src)
        }
        def smooth(a,b,t):
            z = min(1.,max(0.,(t-a)/(b-a)))
            return z*z*(3.-2.*z)
        def mix(a,b,x):
            return tuple(i*(1.-x)+j*x for i,j in zip(a,b))
        def value(t,f,phase,clock):
            lift = .057*math.sin(clock*6.4+1.7*phase)+.027*math.cos(clock*13.2-phase)
            v = min(1.,max(0.,t+lift*(1.-t)))
            core = smooth(.055,.275,v)*(1.-smooth(.285,.55,v))*smooth(.42,.99,f)
            vein = .5+.5*math.sin(14.*t-clock*8.9+phase+.7*math.sin(clock*4.3+phase*3.1))
            out = mix(palette["radice"],palette["oro"],smooth(.03,.24,v))
            out = mix(out,palette["bordo"],smooth(.34,.98,t))
            out = mix(palette["bordo"],out,.19+.81*smooth(.035,.82,f))
            out = mix(out,palette["sale"],core*(.54+.46*vein))
            gain = .92+.11*math.sin(clock*7.9+phase*1.6)+.06*math.sin(clock*13.9-phase)
            return tuple(x*gain for x in out)
        for i in range(len(BASES)):
            phase = math.tau*((.373+.61803399*i)%1.)
            for frame in range(90):
                sec = frame/30.
                center = value(.29,1.,phase,sec)
                rim = value(.29,0.,phase,sec)
                self.assertGreater(center[1],3.*rim[1])
                self.assertGreater(center[1],4.*value(1.,1.,phase,sec)[1])
                for step in range(21):
                    r,g,b = value(step/20.,.99,phase,sec)
                    self.assertTrue(.5<=r<3.76 and r>g>b>0. and b<.252)

    def test_tre_ingressi_luce_del_solo_falo(self):
        class Node(dict):
            def set_editor_property(self,key,val):
                self[key] = val
        class API:
            MaterialExpressionCameraVectorWS = "view"
            MaterialExpressionPixelNormalWS = "normal"
            MaterialExpressionScalarParameter = "gain"
            def create_material_expression(self, obj, kind, x, y):
                return Node(kind=kind)
        data = dict(FX["ingressi"](API(),API(),object()))
        self.assertEqual([x["kind"] for x in data.values()],["view","normal","gain"])
        self.assertEqual(data["Vigore"]["default_value"],1.0)
        self.assertEqual(data["Vigore"]["parameter_name"],"Vigore")
        for key in data:
            self.assertIn(key,FX["LUCE"])
            self.assertNotIn(key,FX["MOVIMENTO"])
            self.assertNotIn(key,FX["VISIBILE"])

    @unittest.skipUnless(os.getenv("GOLA_DXC"), "compilatore shader DirectX locale")
    def test_hlsl(self):
        vertex = ("float3 move(float2 Dati, float Tempo) {"+FX["MOVIMENTO"] +
                  "}\nfloat4 main(float3 Q : POSITION, float2 uv : TEXCOORD0) : SV_Position "
                  "{return float4(Q + move(uv,Q.x),1.0);}")
        pixel = ("float3 col(float2 Dati, float Tempo, float3 Occhio, float3 Normale, float Vigore) {"+FX["LUCE"] +
                 "}\nfloat vis(float Distanza, float2 Dati, float Tempo) {"+FX["VISIBILE"] +
                 "}\nfloat4 main(float4 Q : SV_Position, float2 uv : TEXCOORD0) : SV_Target "
                 "{return float4(col(uv,Q.x,Q.xyz,Q.yzx,Q.z),vis(Q.y,uv,Q.x));}")
        with tempfile.TemporaryDirectory() as temp:
            for profile,source in (("vs_6_0",vertex),("ps_6_0",pixel)):
                f = Path(temp)/(profile+".hlsl")
                output = f.with_suffix(".dxil")
                f.write_text(source,encoding="utf-8")
                cmd = [os.environ["GOLA_DXC"],"-WX","-E","main","-T",profile,"-Fo",str(output),str(f)]
                status = subprocess.run(cmd,capture_output=True,timeout=30)
                self.assertEqual(status.returncode,0,(status.stderr+status.stdout).decode("utf-8","replace"))
                self.assertGreater(output.stat().st_size,256)


if __name__=="__main__":
    unittest.main()
