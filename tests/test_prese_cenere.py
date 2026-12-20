"""Verifica casi dell'atelier, priorità dei modelli e geometria GLB opzionale."""
import json
import os
from pathlib import Path
import re
import struct
import unittest

ROOT = Path(__file__).resolve().parents[1]
def cpp(file):
    return (ROOT/"Source/LaGola"/(file+".cpp")).read_text(encoding="utf-8-sig")

source = cpp("GolaCharacter")
cases = re.findall(r'\{TEXT\("([^"]+)"\), TEXT\("([^"]+)"\), (\d), (\d), (true|false)\}', cpp("GolaProvaAtelier"))
items = dict(re.findall(r'Add\(TEXT\("([^"]+)"\), T::(\w+),', cpp("GolaGear")))
def table(name):
    t = source.split(name+" = {",1)[1].split("};",1)[0]
    return {k.replace("_",""): v for k,v in re.findall(r'TEXT\("(\w+)"\), TEXT\("(\w+)"\)',t)}
fbx = table("MzFamiglie")
glb = table("MzCenere")


class Prese(unittest.TestCase):
    def test_copertura(self):
        self.assertEqual(len(cases),20)
        self.assertEqual({items[c[0]] for c in cases},set(items.values()))
        self.assertEqual(len(set(fbx)|set(glb)),15)
        self.assertFalse(set(fbx)&set(glb))
        self.assertEqual(len(set(glb.values())),6)
        catalog = set(re.findall(r'DB\.Add\(W\(TEXT\("([^"]+)"\)', cpp("GolaWeapons")))
        for name,model,request,hand,pair in cases:
            t = items[name]
            if name == "Lama del Discensore":
                expected = "SM_valdris_recruit_sword"
            elif name in catalog:
                expected = "SM_W_"+name.replace(" ","_").replace("'","")
            else:
                expected = "SM_"+glb[t] if t in glb else "SM_W_"+fbx[t]
            self.assertEqual(expected,model,name)
            self.assertEqual(pair=="true", t in {"DoppieLame","DoppiePistole","Pugnali"} and hand=="0")
            two = t in {"Ascia","Lancia","Arco","Balestra","Bastone","Spadone","PistolaPesante","DoppieLame","DoppiePistole"}
            self.assertEqual(hand, "0" if two and request!="3" else request, name)

    def test_guardiano_con_due_pacchetti(self):
        # La presa 17 riproduce la coesistenza della vecchia spada e di quella importata.
        name, expected = cases[17][:2]
        self.assertEqual((name, expected), ("Spada Corta del Guardiano", "SM_W_Spada_Corta"))
        family = fbx[items[name]]
        lookup = source.split("static UStaticMesh* GolaCercaArma(", 1)[1].split("\n}", 1)[0]
        paths = {"+ Chiave)": "SM_W_" + name.replace(" ", "_"),
                 "+ *MzPresaComune)": "SM_W_" + family,
                 "/Meshes/SM_": "SM_" + family}
        ordered = [paths[key] for key in sorted(paths, key=lookup.index)]
        exact, legacy = paths["+ Chiave)"], paths["/Meshes/SM_"]
        for installed, result in (({legacy, expected}, expected), ({legacy}, legacy),
                                  ({exact, expected, legacy}, exact), (set(), None)):
            self.assertEqual(next((m for m in ordered if m in installed), None), result)
        self.assertEqual(cases[19][:2], ("Lama del Discensore", "SM_valdris_recruit_sword"))

    def test_scudo(self):
        helper = (ROOT/"Source/LaGola/GolaScudoCenere.h").read_text(encoding="utf-8")
        self.assertEqual(source.count("GolaScudoCenere::ApplicaLegno("),1)
        self.assertIn("if (bMzOriginale) GolaScudoCenere::ApplicaLegno(MzSx);",source)
        self.assertIn("MzSx->EmptyOverrideMaterials()",source)
        for part in ("SM_W_Scudo.SM_W_Scudo","M_W_legno.M_W_legno","T_Legno_Case_D"):
            self.assertLess(helper.index(part),helper.index("SetMaterial(IndiceParte, LegnoScudo)"))
        self.assertEqual(helper.count("->SetMaterial("),1)
        self.assertNotIn("SetRelative",helper)

    def test_coppia(self):
        self.assertIn("MzSx->SetStaticMesh(P->WeaponMesh->GetStaticMesh())",source)
        self.assertIn("MzSx->ComponentTags.Remove(GolaTagCoppia)",source)
        self.assertIn("P->ShieldMesh->SetVisibility(P->ManoSx == 0 &&",source)
        self.assertIn("MzSx->SetRelativeLocationAndRotation(FVector::ZeroVector, FRotator::ZeroRotator)",source)
        self.assertIn("GolaPreparaSinistra(this, D)",source)

    def test_uscita_prova(self):
        test = cpp("GolaProvaAtelier")
        self.assertIn('TEXT("provaprese")',test)
        self.assertNotIn('SaveGame(',test)
        for field in ("ArmaSel = Prima","Armi.RemoveAt(Slot)","ManoSx = ManoPrima","Ammo = Colpi","MaxAmmo = Capienza"):
            self.assertIn("P->"+field,test)

    @unittest.skipUnless(os.getenv("GOLA_PRESE"),"Impostare GOLA_PRESE sulla cartella dei GLB generati")
    def test_modelli(self):
        limits = {"Ascia":(110,135),"Lancia":(190,220),"Bastone":(155,180),
                  "Pugnali":(36,42),"DoppieLame":(65,75),"Balestra":(75,90)}
        for family,name in glb.items():
            raw = (Path(os.environ["GOLA_PRESE"])/(name+".glb")).read_bytes()
            magic,version,size,n,chunk = struct.unpack_from("<4sIII4s",raw)
            self.assertEqual((magic,version,size,chunk),(b"glTF",2,len(raw),b"JSON"))
            doc=json.loads(raw[20:20+n])
            self.assertEqual(len(doc["meshes"]),1)
            self.assertTrue(doc.get("images") and all("bufferView" in img for img in doc["images"]))
            low,high,tri = [],[],0
            for part in doc["meshes"][0]["primitives"]:
                self.assertIn("TEXCOORD_0",part["attributes"])
                self.assertIn("NORMAL",part["attributes"])
                self.assertIn("pbrMetallicRoughness",doc["materials"][part["material"]])
                a = doc["accessors"][part["attributes"]["POSITION"]]
                low.append(a["min"][1])
                high.append(a["max"][1])
                tri += doc["accessors"][part["indices"]]["count"]//3
            length=round(100*(max(high)-min(low)),2)
            self.assertTrue(min(low)<-.04 and max(high)>.15,name)
            self.assertTrue(limits[family][0]<=length<=limits[family][1],(name,length))
            self.assertTrue(0<tri<15000,(name,tri))
            print(name,length,"cm",tri,"triangoli")


if __name__=="__main__":
    unittest.main()
