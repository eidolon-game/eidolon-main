"""Controlli offline. Legge il C++ e i cataloghi, senza caricare Unreal."""
import itertools
import os
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("GOLA_BASE", ROOT))


def source(filename):
    path = Path("Source", "LaGola", filename)
    local = ROOT / path
    return (local if local.exists() else BASE / path).read_text(encoding="utf-8")


CHAR = source("GolaCharacter.cpp")
PG = source("GolaProtagonista.cpp")
GEAR = source("GolaGear.cpp")


def body(signature, text=CHAR):
    return text.split(signature, 1)[1].split("\n}", 1)[0]


def kinds(rule):
    line = next(s for s in GEAR.splitlines() if s.startswith("bool FGolaGear::" + rule + "("))
    return set(re.findall(r"T == X::(\w+)", line))


TYPES = re.search(r"enum class EGolaArmaTipo : uint8 \{([^}]+)", source("GolaGear.h"))[1]
TYPES = {s.strip() for s in TYPES.split(",")}
ITEMS = dict(re.findall(r'Add\(TEXT\("([^"]+)"\), T::(\w+),', GEAR))
FALLBACKS = dict(re.findall(r'case EGolaArmaTipo::(\w+): return TEXT\("(\w+)"\);',
                            body("static const TCHAR* GolaRipiegoArma(")))
SYNC = body("void AGolaCharacter::AdeguaStileAllArma(")
EQUIP = body("void AGolaCharacter::EquipWeapon(")
INSTALL = body("static void GolaModelloEquipaggiato(")


def hand(request, two, shield):
    """Interpreta in ordine i rami effettivi della funzione pura, senza eval."""
    flags = {"DueMani": two, "ConScudo": shield}
    flags.update({f"Richiesta == {n}": request == n for n in range(4)})
    for line in body("static uint8 GolaManoConsentita(").split("{", 1)[1].splitlines():
        line = line.partition("//")[0].strip()
        if not line:
            continue
        match = re.fullmatch(r"(?:if \(([^)]+)\) )?return ([0-3]);", line)
        if not match:
            raise AssertionError(f"Ramo non verificato: {line}")
        if not match[1] or all(flags[name] for name in match[1].split(" && ")):
            return int(match[2])
    raise AssertionError("Manca il ripiego")


class CambioArmi(unittest.TestCase):
    def test_mani_catalogo(self):
        self.assertEqual(len(TYPES), 15)
        self.assertEqual(TYPES, set(ITEMS.values()))
        two, shield = kinds("DueMani"), kinds("ConScudo")
        self.assertEqual(shield, {"Spada", "SpadaCorta", "Mazza", "LamaLunga"})
        self.assertEqual(two, {"Spadone", "Ascia", "Lancia", "Arco", "Balestra", "Bastone",
                               "PistolaPesante", "DoppiePistole", "DoppieLame"})
        self.assertIn("GolaManoConsentita(ManoSx, D && FGolaGear::DueMani(D->Tipo), D && FGolaGear::ConScudo(D->Tipo))", SYNC)
        for kind, requested in itertools.product(TYPES | {None}, (0, 1, 2, 3, 255)):
            with self.subTest(tipo=kind, richiesta=requested):
                expected = {0: 0, 1: int(kind in shield), 2: 0 if kind in two else 2, 3: 3, 255: 0}
                self.assertEqual(hand(requested, kind in two, kind in shield), expected[requested])

    def test_stesso_stile_e_cambio_in_posto(self):
        identity = body("static FName GolaIdentitaArma(")
        self.assertIn("D - FGolaGear::Armi().GetData()", identity)
        self.assertIn("return P && A.IsValidIndex(*P) ? &A[*P] : nullptr;", GEAR)
        self.assertIn("ComponentHasTag(GolaIdentitaArma(D))", SYNC)
        self.assertIn("ComponentTags.RemoveAll", INSTALL)
        self.assertIn("ComponentTags.Add(GolaIdentitaArma(", INSTALL)
        self.assertNotIn("if (C == Cls)", SYNC)
        self.assertIn("if (!bStessaArma)", SYNC)
        self.assertLess(SYNC.index("if (!bStessaArma)"), SYNC.index("GolaCercaArma("))
        self.assertIn("GolaCercaArma(D->Nome, GolaRipiegoArma(D->Tipo))", SYNC)
        self.assertIn("GolaModelloEquipaggiato(WeaponMesh, MzModello, Ar, bIniziale);", SYNC)
        self.assertIn("if (C != Cls || ManoSx == 3 || (bBlocking && ManoSx != 1))", SYNC)
        self.assertEqual(ITEMS["Lama di Brace"], ITEMS["Lama Sacrata"])
        self.assertIn("if (!bStessaArma || ManoSx == 3)", SYNC)

    def test_ripieghi_per_tipo(self):
        self.assertEqual(set(FALLBACKS), TYPES)
        for kind, model in FALLBACKS.items():
            self.assertEqual(model.replace("_", ""), kind)
        search = body("static UStaticMesh* GolaCercaArma(")
        self.assertIn("if (UStaticMesh* Specifica =", search)
        self.assertLess(search.index("return Specifica;"), search.index("/Meshes/SM_"))
        self.assertIn("/Weapons/SM_W_", search)
        self.assertIn("FPackageName::DoesPackageExist", CHAR)
        order = ["return Specifica;", "if (!Ripiego) return nullptr;", "return MzArte;",
                 "return MzFamiglia;", "/Meshes/SM_"]
        positions = [search.index(step) for step in order]
        self.assertEqual(positions, sorted(positions))
        self.assertEqual(search.count("/Meshes/SM_"), 1)
        self.assertIn('if (UStaticMesh* MzFamiglia = GolaCaricaPresa(TEXT("/Game/LaGola/Weapons/SM_W_") + *MzPresaComune)) return MzFamiglia;', search)
        self.assertIn('if (UStaticMesh* MzArte = GolaNuovoModello(TEXT("Oggetti"), **MzOggetto)) return MzArte;', search)
        self.assertIn("UStaticMesh* MzModello = nullptr;", SYNC)
        self.assertNotIn("if (!Ar) return;", SYNC)
        self.assertNotIn("WeaponMesh->SetStaticMesh(Cube", CHAR)
        self.assertNotIn("ShieldMesh->SetStaticMesh(Cube", CHAR)
        self.assertIn("Mano->SetStaticMesh(Modello);", INSTALL)
        self.assertLess(INSTALL.index("EmptyOverrideMaterials"), INSTALL.index("SetStaticMesh(Modello)"))
        self.assertLess(INSTALL.index("SetVisibility(false)"), INSTALL.index("GolaArmaVfxTick("))
        self.assertIn("SetOverlayMaterial(nullptr)", INSTALL)

    def test_cambio_classe_e_salvataggio(self):
        choose = body("void AGolaCharacter::SetClass(")
        self.assertEqual(choose.count("EquipWeapon("), 1)
        self.assertNotIn("GolaModelloEquipaggiato(", choose)
        self.assertNotIn("WeaponMesh->SetStaticMesh", choose)
        self.assertIn("if (!bMzAnteprima && !bMzRamoLama)", EQUIP)
        self.assertLess(EQUIP.index("AdeguaStileAllArma();"), EQUIP.index("GolaCercaArma("))
        self.assertIn('N->Cls == EGolaClass::Scudiero ? TEXT("Mazza")', EQUIP)
        self.assertIn("N->Cls == EGolaClass::Spadaccino", EQUIP)
        self.assertIn("EGolaArmaTipo::Balestra", SYNC)
        self.assertIn("FGolaGear::DaFuoco(D->Tipo)", SYNC)
        self.assertIn("ManoSx == 1 ? EGolaClass::Scudiero", SYNC)
        self.assertIn("Ammo = FMath::Min(Ammo, MaxAmmo)", SYNC)
        self.assertIn("AdeguaStileAllArma();", body("void AGolaCharacter::StartPlay("))

    def test_cenere_anche_senza_vecchi_pacchetti(self):
        sword = body("void GolaSpadaVera(", PG)
        self.assertNotIn("!W->GetStaticMesh()", sword)
        self.assertIn('Ar->Def == TEXT("Lama del Discensore")', SYNC)
        self.assertIn("if (bSpadaIniziale && (!Oggetto || bLamaInMano)) GolaSpadaVera(Mano);", INSTALL)
        self.assertIn("Limiti.IsInside(FVector::ZeroVector)", sword)
        self.assertIn("Limiti.Min.Z > -15", sword)
        self.assertIn("Limiti.Max.Z > 85 && Limiti.Max.Z < 95", sword)
        self.assertIn("GetStaticMaterials().Num() == 4", sword)
        self.assertIn("if (!Parte.MaterialInterface)", sword)
        self.assertLess(sword.index("SetStaticMesh(Recluta)"), sword.index("/Game/Megascans/"))
        self.assertIn("return;", sword.split("SetStaticMesh(Recluta)", 1)[1].split("/Game/Megascans/")[0])

    def test_presa_scudo_e_magia(self):
        hands = body("static void GolaMostraPrese(")
        self.assertIn("WeaponMesh->SetVisibility(P->ManoSx != 3 && P->WeaponMesh->GetStaticMesh() != nullptr)", hands)
        self.assertIn("ShieldMesh->SetVisibility(P->ManoSx == 1 && P->ShieldMesh->GetStaticMesh() != nullptr)", hands)
        self.assertTrue(SYNC.rstrip().endswith("GolaMostraPrese(this);"))
        self.assertIn('WeaponMesh->SetupAttachment(GetMesh(), "hand_r")', CHAR)
        self.assertIn('ShieldMesh->SetupAttachment(GetMesh(), "hand_l")', CHAR)
        self.assertNotIn("WeaponMesh->SetRelativeLocation", CHAR)
        self.assertIn("GArmaP = -90.f", source("GolaPlayerBody.cpp"))
        self.assertIn("WeaponMesh->SetRelativeLocation(WL)", source("GolaPlayerBody.cpp"))
        self.assertIn("WeaponMesh->SetWorldScale3D(GolaScalaAccessori(GetMesh()))", SYNC)
        self.assertIn("MzSx->SetWorldScale3D(MzScala * (bMzOriginale ? 1.f : 0.55f))", CHAR)
        self.assertIn("AdeguaStileAllArma(); GolaArmaVfxTick(this, Dt);", CHAR)


if __name__ == "__main__":
    unittest.main()
