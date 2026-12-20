"""Casi sintetici. Nessuna dipendenza da Unreal o dati di partita."""
from pathlib import Path
import json
import struct
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT
if "--progetto" in sys.argv:
    i = sys.argv.index("--progetto")
    BASE = Path(sys.argv[i + 1])
    del sys.argv[i:i+2]
sys.path[:0] = [str(d) for r in (ROOT, BASE) for d in (r/"Tools", r/"Content/Python")]
import gola_discesa_rig as imp
import inventario_discesa_rig as inv
import verifica_rig_cripte as vr


class Scheletro:
    pass


class Corpo:
    def __init__(self, rig):
        self.rig = rig

    def get_editor_property(self, key):
        return {"skeleton": self.rig, "materials": [1]}[key]


class Clip(Corpo):
    durata = 1

    def __init__(self, rig, nome):
        super().__init__(rig)
        self.nome = nome

    def get_name(self):
        return self.nome

    def get_play_length(self):
        return self.durata


class Opzioni:
    def set_editor_property(self, nome, valore):
        setattr(self, nome, valore)


class Simulatore:
    SkeletalMesh = Corpo
    Skeleton = Scheletro
    AnimSequence = Clip
    AssetImportTask = SimpleNamespace
    FBXImportType = SimpleNamespace(FBXIT_SKELETAL_MESH=1)
    FBXAnimationLengthImportType = SimpleNamespace(FBXALIT_EXPORTED_TIME=1)

    def __init__(self, root):
        self.content = root/"Content"
        self.SystemLibrary = SimpleNamespace(get_project_directory=lambda: str(root))
        self.EditorAssetLibrary = self
        self.AssetToolsHelpers = SimpleNamespace(get_asset_tools=lambda: self)
        self.oggetti = {}
        self.creati = []
        self.salvati = []
        self.log_warning = lambda msg: None
        self.errore = None

    def FbxImportUI(self):
        o = Opzioni()
        o.skeletal_mesh_import_data = Opzioni()
        o.anim_sequence_import_data = Opzioni()
        return o

    def load_asset(self, nome):
        return self.oggetti.get(nome)

    def does_asset_exist(self, nome):
        return nome in self.oggetti

    def does_directory_exist(self, dest):
        return bool(self.list_assets(dest))

    def list_assets(self, dest, **kw):
        return [s for s in self.oggetti if s.startswith(dest+"/")]

    def rename_asset(self, vecchio, nuovo):
        if nuovo in self.oggetti:
            raise AssertionError("sovrascrittura")
        self.oggetti[nuovo] = self.oggetti.pop(vecchio)
        return True

    def save_directory(self, dest, **kw):
        self.salvati.append(dest)
        if self.errore != "memoria":
            for chiave in self.list_assets(dest):
                p = self.content / (chiave.removeprefix("/Game/") + ".uasset")
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(b"prova")
        return True

    def import_asset_tasks(self, tasks):
        task, = tasks
        if task.replace_existing or task.save:
            raise AssertionError("importazione non protetta")
        d = task.destination_path
        n = d.split("/")[-1]
        self.creati.append(n)
        rig = Scheletro()
        self.oggetti[f"{d}/SK_{n}"] = Corpo(rig)
        for key in getattr(self, "azioni", imp.RUOLI):
            if key == "Walk" and self.errore == "assente":
                continue
            c = Clip(rig, "Armature_"+key)
            if key == "Walk":
                if self.errore == "rig":
                    c.rig = Scheletro()
                if self.errore == "durata":
                    c.durata = 0
                if self.errore == "doppia":
                    self.oggetti[d+"/doppia"] = c
            self.oggetti[d+"/"+c.nome] = c


class Discesa(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=ROOT/"tests")
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        (self.root/"Content").mkdir()
        self.m = self.root/"gruppo.json"
        self.nomi = imp.PRIMI["bakunawa"]
        self.ue = Simulatore(self.root)
        for n in self.nomi:
            self.fbx(n)
        self.dati = imp.piano(self.root, "bakunawa", self.nomi)
        inv.scrivi(self.m, self.dati)

    def fbx(self, n, ruoli=imp.RUOLI):
        dati = b"Kaydara FBX Binary  \0\x1a\0LimbNode Cluster Skin " + n.encode()
        dati += b"".join(b"Armature|"+x.encode()+b"\0\x01AnimStack" for x in sorted(ruoli))
        (self.root/f"SK_{n}.fbx").write_bytes(dati)

    def esegui(self, gruppo="bakunawa"):
        with patch.object(imp, "verifica_disco"):
            imp.esegui(self.ue, self.root, self.m, self.root, gruppo)

    def test_importazione_ripetuta(self):
        self.esegui()
        self.esegui()
        self.assertEqual(self.ue.creati, list(self.nomi))
        self.assertEqual(len(self.ue.salvati), 2)
        for n in self.nomi:
            for a in imp.RUOLI:
                self.assertIn(f"{imp.cr.RADICE}/{n}/A_{n}_{a}", self.ue.oggetti)

    def test_secondo_occupato_prima_di_creare_il_primo(self):
        self.ue.oggetti[f"{imp.cr.RADICE}/{self.nomi[1]}/Altro"] = object()
        with self.assertRaises(ValueError):
            self.esegui()
        self.assertFalse(self.ue.creati)

    def test_residui_su_disco(self):
        d = self.root/"Content/LaGola/Creatures"/self.nomi[1]
        d.mkdir(parents=True)
        (d/"vuoto.uasset").touch()
        with self.assertRaises(ValueError):
            self.esegui()
        self.assertFalse(self.ue.creati)

    def test_nemici_prevale(self):
        n = self.nomi[1]
        self.ue.oggetti[f"/Game/LaGola/Nemici/{n}/SK_{n}"] = object()
        with self.assertRaises(ValueError):
            self.esegui()
        self.assertFalse(self.ue.creati)

    def test_esistente_incompleto(self):
        self.esegui()
        n = self.nomi[0]
        self.ue.oggetti.pop(f"{imp.cr.RADICE}/{n}/A_{n}_Hurt")
        with self.assertRaises(ValueError):
            self.esegui()
        self.assertEqual(len(self.ue.creati), 2)

    def test_solo_in_memoria(self):
        self.ue.errore = "memoria"
        with self.assertRaisesRegex(ValueError, "non persistito"):
            self.esegui()
        self.assertEqual(self.ue.creati, [self.nomi[0]])
        with self.assertRaisesRegex(ValueError, "non persistito"):
            self.esegui()

    def test_validazione_prima_del_salvataggio(self):
        for caso in ("rig", "durata", "doppia", "assente"):
            with self.subTest(caso=caso):
                self.ue = Simulatore(self.root)
                self.ue.errore = caso
                with self.assertRaises(ValueError):
                    self.esegui()
                self.assertFalse(self.ue.salvati)

    def test_hash_mutato(self):
        f = self.root/f"SK_{self.nomi[1]}.fbx"
        f.write_bytes(f.read_bytes()+b".")
        with self.assertRaises(ValueError):
            self.esegui()
        self.assertFalse(self.ue.creati)

    def test_ruoli_fbx(self):
        self.fbx(self.nomi[1], imp.RUOLI-{"Hurt"})
        with self.assertRaises(ValueError):
            self.esegui()

    def test_limiti(self):
        for nomi in ([], ["../X"], ["X"], self.nomi*2, self.nomi[::-1], self.nomi[:1]*2):
            with self.assertRaises(ValueError):
                imp.selezione("bakunawa", nomi)
        with self.assertRaises(ValueError):
            self.esegui("camazotz")
        with self.assertRaises(FileExistsError):
            inv.scrivi(self.m, {})
        self.assertEqual(json.loads(self.m.read_text()), self.dati)

    def test_destinazione(self):
        with self.assertRaises(ValueError):
            imp.esegui(self.ue, self.root, self.m, self.root.parent, "bakunawa")
        with self.assertRaises(ValueError):
            imp.verifica_disco(SimpleNamespace(drive="X:"))

    def test_indice(self):
        p = self.root/"prova.fbx"
        for versione, fmt in ((7400, "<IIIB"), (7500, "<QQQB")):
            inizio = b"Kaydara FBX Binary  \0\x1a\0"+struct.pack("<I", versione)
            prop = b"S"+struct.pack("<I", 13)+b"Armature|Idle"
            fine = len(inizio)+2*struct.calcsize(fmt)+9+len(prop)
            p.write_bytes(inizio+struct.pack(fmt, fine, 0, 0, 5)+b"Takes"+
                          struct.pack(fmt, fine, 1, len(prop), 4)+b"Take"+prop)
            self.assertEqual(inv.indice(p), ["Idle"])
            p.write_bytes(p.read_bytes()[:-1])
            with self.assertRaises(ValueError):
                inv.indice(p)

    def test_catalogo(self):
        nomi, boss, rig, _ = inv.catalogo(BASE, [], vr)
        self.assertEqual(len(boss), 40)
        self.assertIn("Abel", nomi["Camazotz_di_Xibalba"])
        self.assertEqual(rig["Nyx"], "Yuki_Onna")
        self.assertEqual(rig["Erebo"], "Il_Patto")
        self.assertEqual(rig["Rahu"], "Surtr_dalla_Fiamma_Nera")
        self.assertEqual(rig["Matrona del Velluto"], "Matrona_Velluto")
        self.assertNotIn("Matrona_del_Velluto", nomi)


class Patto(unittest.TestCase):
    def test_ouroboros_due_passaggi(self):
        with tempfile.TemporaryDirectory(dir=ROOT/"tests") as temp:
            root = Path(temp).resolve()
            (root/"Content").mkdir()
            ue = Simulatore(root)
            ue.azioni = imp.RUOLI | {"Command", "Eat"}
            nomi = imp.PATTO["ouroboros"]
            for nome in nomi:
                corpo = b"Kaydara FBX Binary  \0\x1a\0LimbNode Cluster Skin " + nome.encode()
                clip = b"".join(b"Armature|"+x.encode()+b"\0\x01AnimStack" for x in sorted(ue.azioni))
                (root/f"SK_{nome}.fbx").write_bytes(corpo + clip)
            m = root/"simulazione.json"
            inv.scrivi(m, imp.piano(root, "ouroboros", nomi))
            with patch.object(imp, "verifica_disco"):
                for _ in range(2):
                    imp.esegui(ue, root, m, root, "ouroboros")
            self.assertEqual(ue.creati, list(nomi))
            self.assertEqual(len(ue.salvati), 2)
            self.assertEqual(len(ue.oggetti), 20)
            for nome in nomi:
                dest = f"{imp.cr.RADICE}/{nome}"
                self.assertIn(f"{dest}/A_{nome}_Command", ue.oggetti)

    def test_regina_e_forme_reali(self):
        nomi, boss, rig, _ = inv.catalogo(BASE, [], vr)
        self.assertEqual(nomi["Morrigan"], {"Morrigan, la Regina del Velluto"})
        self.assertEqual(rig["Morrigan, la Regina del Velluto"], "Morrigan")
        for piano, modelli in [(5, ("Annis_Faccia_Blu", "Annis_dalle_Mille_Dita")),
                               (10, ("Gashadokuro", "Re_delle_Ossa_Cave")),
                               (80, imp.PATTO["ouroboros"]), (95, imp.PATTO["prima_gola"])]:
            effettivi = tuple(rig.get(b["nome"], b["nome"].replace(" ", "_"))
                              for b in boss if b["piano"] == piano)
            self.assertEqual(effettivi, modelli)

    def test_gruppi_chiusi(self):
        for nome, gruppo in imp.PATTO.items():
            self.assertEqual(imp.selezione(nome, gruppo), gruppo)
            with self.assertRaises(ValueError):
                imp.selezione(nome, gruppo[:-1])
            with self.assertRaises(ValueError):
                imp.selezione(nome, ("Gashadokuro",))
        self.assertFalse(imp.PADRONI_PATTO.intersection(imp.cr.NOMI))
        for gruppo in imp.PRIMI.values():
            self.assertFalse(imp.PADRONI_PATTO.intersection(gruppo))

    def test_comando_richiesto(self):
        with patch.object(imp.cr, "leggi_fbx", return_value={"clip": sorted(imp.RUOLI)}), \
             patch.object(Path, "resolve", lambda p, **kw: p):
            with self.assertRaisesRegex(ValueError, "Command"):
                imp.piano(ROOT, "morrigan", ["Morrigan"])

    def controlla(self, problema="", esito="rig"):
        nome = "Re_delle_Ossa_Cave"
        def verifica(path, classe):
            self.assertTrue(path.startswith("LaGola/Nemici/" + nome + "/A_" + nome + "_"))
            a = path.split("_")[-1]
            if a == "Command" and problema == a:
                return {"stato": "assente"}
            if a == problema:
                return {"stato": "ok", "scheletro": "diverso"}
            if a not in imp.RUOLI | {"Command"}:
                return {"stato": "assente"}
            return {"stato": "ok", "scheletro": "giusto"}
        dati = {nome: dict(clip=list(imp.RUOLI), stato="completo", scheletro="giusto")}
        v = dict(codice=nome, esito=esito, tipo="boss evoluto", scheletro="giusto",
                 corpo=vr.percorso(nome, "Nemici"))
        return inv.controlla_scelta(v, dati, SimpleNamespace(controlla=verifica), vr, imp)

    def test_prefisso_reale_e_ruoli(self):
        self.assertTrue(self.controlla()["ok"])
        for key in ["Hurt", "Command", "Attack2", "Special", "Hit", "Attack1"]:
            self.assertIn(key, self.controlla(key)["problemi"])
        for esito in ("rig base", "statico", "primitive"):
            self.assertFalse(self.controlla(esito=esito)["ok"])

    def test_mimic(self):
        for scheletro in ("altro", "cassa"):
            arch = SimpleNamespace(controlla=lambda *args: dict(stato="ok", scheletro=scheletro))
            v = dict(codice="Mimic", esito="rig Mimic", corpo=vr.MIMIC, scheletro="cassa")
            r = inv.controlla_scelta(v, {}, arch, vr, imp)
            self.assertEqual(r["ok"], scheletro == "cassa")

    def test_gruppo_parziale_escluso(self):
        voci = {n: dict(azione="candidato") for n in imp.PADRONI_PATTO}
        voci["Ouroboros_Spezzato"]["azione"] = "verifica"
        r = inv.rapporto_patto([], [], voci, SimpleNamespace(prove={}), vr, imp)
        self.assertNotIn("ouroboros", r["gruppi"])
        self.assertIn("ouroboros", r["esclusioni"])
        self.assertEqual(list(r["gruppi"]), ["morrigan", "prima_gola"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
