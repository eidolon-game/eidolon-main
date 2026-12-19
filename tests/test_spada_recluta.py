"""Verifica offline degli identificatori usati dal Portatore e dalle due tabelle."""
from pathlib import Path
import re
import unittest

SOURCE = Path(__file__).resolve().parents[1] / "Source" / "LaGola"


class SpadaRecluta(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.code = (SOURCE / "GolaCharacter.cpp").read_text(encoding="utf-8")
        cls.db = (SOURCE / "GolaWeapons.cpp").read_text(encoding="utf-8")
        cls.gear = (SOURCE / "GolaGear.cpp").read_text(encoding="utf-8")

    def test_solo_spada_iniziale(self):
        rows = re.findall(r'DB\.Add\(W\(TEXT\("([^"]+)"\), C::(\w+), (\d+), \d+, TEXT\("[^"]*"\), TEXT\("([^"]+)"\)', self.db)
        self.assertEqual(len(rows), self.db.count("DB.Add(W("))
        shared = [name for name, _, _, mesh in rows if mesh == "Spada_Corta"]
        self.assertIn("Mazza di Ferro", shared)
        selected = re.findall(r'(?:N->Name|Weapon.Name) == TEXT\("([^"]+)"\)\);', self.code)
        self.assertEqual(selected, ["Spada Corta", "Spada Corta"])
        self.assertEqual([name for name in shared if name in selected], ["Spada Corta"])

    def test_inventario_e_cambio_a_parita_di_stile(self):
        self.assertIn('Add(TEXT("Lama del Discensore"), T::Spada,', self.gear)
        self.assertIn('Oggetto->Def == TEXT("Lama del Discensore")', self.code)
        self.assertIn('Ar->Def == TEXT("Lama del Discensore")', self.code)
        self.assertIn("ComponentHasTag(GolaTagLamaIniziale) == bIniziale", self.code)
        self.assertEqual(self.code.count("GolaSpadaVera(Mano)"), 1)
        self.assertIn("if (bSpadaIniziale && (!Oggetto || bLamaInMano)) GolaSpadaVera(Mano)", self.code)

    def test_modello_mancante(self):
        body = self.code.split("static void GolaModelloEquipaggiato(", 1)[1].split("\n}", 1)[0]
        before, _ = body.split("Mano->SetStaticMesh(Modello);", 1)
        self.assertNotIn("if (", before)
        self.assertIn("Mano->EmptyOverrideMaterials()", before)
        self.assertNotIn("WeaponMesh->SetStaticMesh(", self.code.split("void AGolaCharacter::AdeguaStileAllArma()", 1)[1])


if __name__ == "__main__":
    unittest.main()
