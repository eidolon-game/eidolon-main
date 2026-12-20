"""Prove sintetiche in memoria. Nessun pacchetto del gioco richiesto."""
from io import BytesIO
from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Tools"))
import verifica_rig_cripte as rig


def campo(s):
    return struct.pack("<I", len(s) + 1) + s.encode("ascii") + b"\0"


def pacco(nome, classe, scheletro=None):
    dati = rig.MAGIA + campo(Path(nome).name) + campo("/Script/Engine." + classe)
    if scheletro:
        ref = f"/Script/Engine.Skeleton'/Game/{scheletro}.{Path(scheletro).name}'"
        dati += campo("Skeleton") + campo(ref)
    return dati + rig.MAGIA


class Prove(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).resolve().parent
        self.files = {}
        with patch.object(Path, "is_dir", return_value=True):
            self.arch = rig.Archivio(self.root)

        def apri(file, modo):
            self.assertEqual(modo, "rb")
            key = file.relative_to(self.root).with_suffix("").as_posix()
            if key not in self.files:
                raise FileNotFoundError(key)
            return BytesIO(self.files[key])

        mock = patch.object(Path, "open", apri)
        mock.start()
        self.addCleanup(mock.stop)

    def installa(self, mesh, ossa="Altro/Armatura", classe="SkeletalMesh"):
        self.files[mesh] = pacco(mesh, classe, ossa)
        self.files[ossa] = pacco(ossa, "Skeleton")

    def scegli(self, nome="Ghoul", base=None, statici=None, vecchi=False):
        voce = dict(nome=nome, base=base or nome, tipo="nemico", forma=0)
        return rig.risolvi(voce, {"Ratto di sale": "Ratto_Sale"}, statici or {}, self.arch, vecchi)

    def test_priorita_nemici_e_riferimento_non_convenzionale(self):
        primo = rig.percorso("Ghoul", "Nemici")
        self.installa(primo)
        self.installa(rig.percorso("Ghoul"), "Altro/Secondo")
        esito = self.scegli()
        self.assertEqual(esito["corpo"], primo)
        self.assertEqual(esito["scheletro"], "Altro/Armatura")
        self.assertFalse(esito["avvisi"])

    def test_scheletro_omonimo_non_basta(self):
        nome = rig.percorso("Ghoul")
        self.files[nome] = pacco(nome, "SkeletalMesh", "Altro/Assente")
        self.files[nome + "_Skeleton"] = pacco(nome + "_Skeleton", "Skeleton")
        self.assertEqual(self.scegli()["esito"], "primitive")
        self.assertEqual(self.arch.prove[nome]["stato"], "scheletro non confermato")

    def test_puntatore_troncamento_classe_e_oggetto(self):
        self.files.update(Lfs=b"version https://git-lfs.github.com/spec/v1",
                          Tronco=pacco("Tronco", "Skeleton")[:-1],
                          Classe=pacco("Classe", "StaticMesh"),
                          Oggetto=pacco("Diverso", "Skeleton"),
                          Tag=pacco("Tag", "SkeletalMesh"))
        for nome in self.files:
            classe = "SkeletalMesh" if nome == "Tag" else "Skeleton"
            self.assertNotEqual(self.arch.controlla(nome, classe)["stato"], "ok")

    def test_pacchetto_fuori_content(self):
        with self.assertRaises(ValueError):
            self.arch.controlla("../segreto", "Skeleton")

    def test_ripiego_evoluto_e_riuso(self):
        self.installa(rig.percorso("Gashadokuro"))
        base = self.scegli("Gashadokuro")
        evo = self.scegli("Re delle Ossa Cave", "Gashadokuro")
        self.assertEqual(evo["esito"], "rig base")
        self.assertEqual(evo["codice"], "Re_delle_Ossa_Cave")
        r = rig.riepiloga([base, evo], self.arch)
        self.assertEqual(r["con_avvisi"], 2)
        self.assertEqual(r["condivisi"][base["corpo"]], ["Gashadokuro", "Re delle Ossa Cave"])

    def test_evoluto_proprio_prima_del_base(self):
        self.installa(rig.percorso("Annis_Faccia_Blu", "Nemici"))
        alt = rig.percorso("Annis_dalle_Mille_Dita")
        self.installa(alt)
        self.assertEqual(self.scegli("Annis dalle Mille Dita", "Annis Faccia Blu")["corpo"], alt)

    def test_statico_solo_per_nome_visualizzato(self):
        path = "LaGola/Meshes/SM_Annis"
        self.files[path] = pacco(path, "StaticMesh")
        statici = {"Annis": "Annis"}
        self.assertEqual(self.scegli("Annis", statici=statici)["esito"], "statico")
        self.assertEqual(self.scegli("Evoluta", "Annis", statici)["esito"], "primitive")

    def test_ratto_procedurale_e_opzione(self):
        ph = "LaGola/PH/street_rat/street_rat_2k/StaticMeshes/street_rat_a_LOD0"
        self.files[ph] = pacco(ph, "StaticMesh")
        self.installa(rig.percorso("Ratto_Sale"))
        self.assertEqual(self.scegli("Ratto di sale")["corpo"], ph)
        self.assertEqual(self.scegli("Ratto di sale", vecchi=True)["esito"], "rig")

    def test_mimic_condizionato(self):
        self.installa(rig.MIMIC)
        self.installa(rig.MORSO, classe="AnimSequence")
        self.assertEqual(self.scegli("Mimic")["esito"], "rig Mimic")

    def test_mimic_scheletri_diversi(self):
        self.installa(rig.MIMIC)
        self.installa(rig.MORSO, "Altro/Diverso", "AnimSequence")
        self.installa(rig.percorso("Mimic"))
        voce = self.scegli("Mimic")
        self.assertEqual(voce["esito"], "rig")
        self.assertTrue(voce["avvisi"])

    def test_proposta_non_attiva_e_scheletro_condiviso(self):
        self.installa(rig.percorso("Goblin"))
        self.installa(rig.percorso("Ghoul"))
        voci = [self.scegli(n) for n in ("Goblin", "Ghoul", "Hobgoblin")]
        r = rig.riepiloga(voci, self.arch)
        self.assertFalse(r["condivisi"])
        self.assertEqual(voci[2]["esito"], "primitive")
        self.assertEqual(voci[2]["proposta"]["gia_usato_da"], ["Goblin"])
        self.assertEqual(r["condivisi_con_proposte"][rig.percorso("Goblin")], ["Goblin", "Hobgoblin"])

    def test_tabelle_distinte(self):
        def blocco(funzione, nome):
            return ("static FString " + funzione + "(const FString& Name) {"
                    'static const TMap<FString, FString> M = {{TEXT("Re"),TEXT("' + nome + '")}}; }')
        cpp = blocco("MeshFor", "Base") + blocco("CreatureFor", "Evoluto")
        self.assertEqual(rig.tabella(cpp, "MeshFor")["Re"], "Base")
        self.assertEqual(rig.tabella(cpp, "CreatureFor")["Re"], "Evoluto")

    def test_fascia_piani_e_catalogo_incompleto(self):
        def mob(n, minimo):
            return (f'Mob(TEXT("{n}"), EGolaFam::Bestia, {minimo}, 15, 2, 0, 30, 430, '
                    '0.62f /* taglia */, FLinearColor(1,2,3), 2, 8, {})')
        righe = ["Mobs.Add(" + mob(str(i), i) + ");" for i in range(1, 12)]
        righe += ["Mobs.Add(Clan(" + mob("C" + str(i), 1) + "));" for i in range(4)]
        for piano, mini in [(5, "true"), (10, "false"), (15, "true")]:
            righe.append(f'Boss(TEXT("B{piano}"), TEXT("E{piano}"), {piano}, {mini}, '
                         + mob(f"B{piano}", 1) + ", {});")
        chest = 'M.Name = TEXT("Mimic");'
        voci = rig.catalogo("\n".join(righe), chest)
        self.assertEqual(len(voci), 19)
        self.assertEqual(voci[9]["piani"], [10, 10])
        self.assertEqual(voci[-2]["nome"], "E10")
        self.assertEqual(voci[-2]["scala"], 0.775)
        with self.assertRaises(ValueError):
            rig.catalogo("\n".join(righe[1:]), chest)


if __name__ == "__main__":
    unittest.main()
