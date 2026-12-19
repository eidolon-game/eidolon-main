"""LG-TRAMA-01-ia. Controlli statici, da eseguire dalla radice con Python -B."""
from pathlib import Path
import re
import unittest


def leggi(nome):
    testo = (Path("Source/LaGola") / nome).read_text(encoding="utf-8-sig")
    testo = re.sub(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*.*?\*/',
                   lambda m: " " if m[0].startswith("/") else m[0], testo, flags=re.S)
    return re.sub(r"\s+", "", testo)


class CantoLuttoPiano100(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.culto = leggi("GolaCult.cpp")
        cls.tick = cls.culto.split("voidAGolaGameMode::CoppiaTick(", 1)[1]
        cls.canto = cls.culto.partition("boolGcCantoTick(")[2].partition("voidAGolaGameMode::CoppiaInizia(")[0]

    def ordine(self, testo, *parti):
        for parte in parti:
            prima, trovata, testo = testo.partition(parte)
            self.assertTrue(trovata, "Assente o fuori ordine: " + parte)

    def test_interfaccia_e_condizioni(self):
        self.ordine(self.culto, '#include"GolaNinna.h"',
                    "externboolGolaConfermaCanto(AGolaGameMode*GM,AGolaCharacter*P,boolbRestaNyx);")
        self.ordine(self.canto, "!P||!MzPC", "P->HP<=0.f", "P->DeathFx>0.f", "P->bAttacking",
                    "P->UIState!=3", "GM->bPaused", "GM->MenuKind!=0", "GM->InDialogue()",
                    "GolaArenaAttiva()", "!MzVivo->Tags.Contains(GcLuttoVisto)", "MzVivo->HP<=0.f",
                    "MzVivo->bInEvoluzione", "!GolaStanzaBossDentro(P->GetActorLocation())",
                    "!GcPuoCantare(P->Look.Sesso,bRestaNyx)", "!GolaSetteVersi(GM)",
                    "returnfalse;", "P->LastMsg=MzInvito;")

    def test_morte_confermata_e_superstite_unico(self):
        self.ordine(self.tick, "if(CurrentFloor!=100)return;",
                    'if(Flags.Contains(TEXT("ninna_nyx"))||Flags.Contains(TEXT("ninna_erebo")))return;',
                    "bE=E&&!E->bDead,bN=N&&!N->bDead;", "Viva=bE?E:N;",
                    "if(E&&N&&E->bDead!=N->bDead&&!GolaArenaAttiva())Viva->Tags.AddUnique(GcLuttoVisto);",
                    'if(bCoppiaLutto&&bE!=bN&&!Flags.Contains(TEXT("coppia_morta")))',
                    "if(GcCantoTick(this,P,bN?N:E,bN))return;")

    def test_sei_combinazioni_e_orientamenti(self):
        # Legge i tre valori dalla condizione C++, senza eseguire codice esterno.
        scelta = re.search(r"returnMzSesso==EGolaSesso::(\w+)\|\|\(bRestaNyx\?"
                           r"MzSesso==EGolaSesso::(\w+):MzSesso==EGolaSesso::(\w+)\);", self.culto)
        self.assertIsNotNone(scelta)
        neutro, nyx, erebo = scelta.groups()
        for sesso, attesi in [("Maschile", (True, False)), ("Femminile", (False, True)),
                              ("Neutro", (True, True))]:
            self.assertEqual(tuple(sesso in (neutro, valore) for valore in (nyx, erebo)), attesi, sesso)
        self.ordine(leggi("GolaCharacter.cpp"), 'if(Bn.StartsWith(TEXT("Erebo")))returnVU;',
                    'if(Bn.StartsWith(TEXT("Nyx")))returnSA;')

    def test_consenso_e_rilascio(self):
        self.ordine(self.canto, "if(!bMzVisibile||", "!MzPC->IsInputKeyDown(MzTasto)",
                    "Tags.Remove(MzSegno);returnfalse;",
                    "if(MzPC->WasInputKeyJustPressed(MzTasto))MzVivo->Tags.AddUnique(MzSegno);",
                    "Tags.Contains(MzSegno)&&MzPC->GetInputKeyTimeDown(MzTasto)>=1.f;",
                    "if(!MzConferma(EKeys::O,GcPremutoO)&&!MzConferma(EKeys::Gamepad_FaceButton_Right,GcPremutoPad))returnfalse;",
                    "Tags.Remove(GcPremutoO);", "Tags.Remove(GcPremutoPad);", "GcNascondiCanto(P);",
                    "returnGolaConfermaCanto(GM,P,bRestaNyx);")
        self.assertEqual(self.culto.count("GolaConfermaCanto("), 2)  # dichiarazione e chiamata

    def test_percorso_ordinario(self):
        self.assertNotRegex(self.canto, r"Flags\.Add|->Destroy\(|->bDead=|->HP=|OnFoeDied\(|->Hurt\(")
        self.assertEqual(self.tick.count('Flags.Add(TEXT("coppia_morta"))'), 1)
        self.ordine(self.tick, "GcCantoTick(", "(bCoppiaLutto||(E&&N))&&!bE&&!bN",
                    'Flags.Add(TEXT("coppia_morta"));GolaMoodRefresh();')


if __name__ == "__main__":
    unittest.main(verbosity=2)
