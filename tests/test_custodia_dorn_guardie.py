"""LG-CUSTODIA-60-ia. Controlli statici e modello Python, senza avviare UE.

Con --base DIR legge soltanto git show d662e9d nella copia indicata.
Senza --base verifica anche i collegamenti nella copia integrata.
"""
from pathlib import Path
import json
import re
import subprocess
import sys
import unittest

RADICE = Path(__file__).resolve().parents[1]
BASE = None
if "--base" in sys.argv:
    i = sys.argv.index("--base")
    BASE = Path(sys.argv[i + 1])
    del sys.argv[i:i + 2]


def leggi(nome):
    rel = "Source/LaGola/Gola" + nome
    if BASE and nome != "CustodiaGuardie.cpp":
        return subprocess.check_output(["git", "show", "d662e9d:" + rel], cwd=BASE).decode("utf-8-sig")
    return (RADICE / rel).read_text(encoding="utf-8-sig")


def compatto(testo):
    return "".join(re.sub(r"//[^\n]*|/\*.*?\*/", "", testo, flags=re.S).split())


CPP = compatto(leggi("CustodiaGuardie.cpp"))
GM = compatto(leggi("GameMode.cpp"))
CITTA = compatto(leggi("City.cpp"))
NEMICI = compatto(leggi("Foe.cpp"))
GIORNI = int(re.search(r"constexprint64Giorni=(\d+);", CPP)[1])
QUOTA = int(re.search(r"constexprint64Quota=(\d+);", CPP)[1])
SOGLIA = int(re.search(r"GM->World.Wanted<(\d+)", CPP)[1])
MAX = 2**31 - 1


class ContrattiDorn(unittest.TestCase):
    def test_api_e_precedenza(self):
        self.assertIn("voidGolaCustodiaGuardie(AGolaGameMode*GM)", CPP)
        self.assertIn("boolGolaCustodiaTregua(constAGolaGameMode*GM)", CPP)
        self.assertIn('returnGM->Flags.Contains(TEXT("cust_dorn_morto"))||'
                      '(GM->Flags.Contains(TEXT("cust_dorn_patto"))&&GM->World.Wanted<3);', CPP)
        self.assertIn("if(Patto&&!Morto)GolaDorn::Salda(GM);", CPP)
        self.assertEqual((GIORNI, QUOTA, SOGLIA), (7, 100, 3))
        self.assertNotRegex(CPP, r"World\.(Wanted|Day|Taglia|Onore|Crimes)[=+\-]|->Destroy\(|->Npcs|->AddCrime")
        self.assertNotIn('Flags.Add(TEXT("cust_dorn_', CPP)

    def test_contabilita(self):
        self.assertIn('Prefisso(TEXT("cust_dorn_saldo_"))', CPP)
        self.assertIn('if(Ultimo!=0||!LeggiGiorno(Voce,Ultimo))return;', CPP)
        self.assertIn("if(Numero>MAX_int32)returnfalse;", CPP)
        self.assertIn("if(Ultimo==0){GM->Flags.Add(Prefisso+FString::FromInt(Oggi));return;}", CPP)
        self.assertIn("if(Oggi<=Ultimo)return;", CPP)
        self.assertIn("Maturate=(int64(Oggi)-Ultimo)/Giorni;", CPP)
        self.assertIn("if(!IsValid(P)||P->HP<=0.f||P->Monete<0)return;", CPP)
        self.assertIn("Capienza=(int64(MAX_int32)-P->Monete)/Quota;", CPP)
        self.assertIn("Rate=FMath::Min(Maturate,Capienza);if(!Rate)return;", CPP)
        self.assertIn("Nuovo=static_cast<int32>(Ultimo+Rate*Giorni);", CPP)
        self.assertIn("Accredito=static_cast<int32>(Rate*Quota);", CPP)
        self.assertIn("GM->Flags.Remove(Prefisso+FString::FromInt(Ultimo));"
                      "GM->Flags.Add(Prefisso+FString::FromInt(Nuovo));P->Monete+=Accredito;", CPP)
        self.assertEqual(CPP.count("P->Monete+="), 1)
        for segno in ("S->World=World;", "World=S->World;", "S->Flags=Flags.Array();",
                      "Flags=TSet<FString>(S->Flags);", "S->Monete=P->Monete;", "P->Monete=S->Monete;"):
            self.assertIn(segno, GM)

    def test_ronda_e_arresto(self):
        for segno in ("!IsValid(Guardia)||!Guardia->bGuard||Guardia->bDead",
                      "Guardia->Tags.Remove(InRonda);", "Guardia->Tags.AddUnique(InRonda);",
                      "Mente->StopMovement();", "Movimento->StopMovementImmediately();",
                      "Guardia->Stagger(0.f);", "Guardia->bHostile=false;", "Guardia->PatrolT=0.f;",
                      'GM->CurDlg.Id==TEXT("guardia")&&GM->DlgNpc==TEXT("guardia")',
                      "GM->DlgNode=-1;GM->DlgNpc.Empty();"):
            self.assertIn(segno, CPP)
        self.assertIn("Windup=0;CurAtk=-1;", NEMICI)
        self.assertIn("Guards.Add(F);", GM)
        self.assertIn("Guards.Add(F);", CITTA)
        self.assertIn("GM->GuardReached(this);", NEMICI)

    def test_agganci(self):
        if BASE:
            # Sulla base non integrata controllo soltanto le sedi richieste al PM.
            self.assertIn("World.Wanted>=2&&Guards.Num()<2+World.Wanted", GM)
            self.assertIn("World.Wanted>=2&&GuardWakeT<=0.f", CITTA)
            self.assertIn("if(bGuard&&!bHostile)", NEMICI)
            self.assertIn("GM&&GM->World.Wanted>=2&&!GM->bInPrison", NEMICI)
            self.assertIn("voidAGolaGameMode::SlowWorldTick(){", GM)
            return
        lento = GM.split("voidAGolaGameMode::SlowWorldTick(){", 1)[1].split("voidAGolaGameMode::GuardReached(", 1)[0]
        self.assertLess(lento.index("GolaCustodiaGuardie(this);"), lento.index("if(CurrentFloor==0)"))
        self.assertIn("!GolaCustodiaTregua(this)&&Guards.Num()", lento)
        self.assertIn("!GolaCustodiaTregua(this)&&GuardWakeT", CITTA)
        self.assertIn("bGuard&&GolaCustodiaTregua(", NEMICI)
        self.assertIn("if(bMzTreguaDorn&&bHostile)", NEMICI)
        self.assertIn("if(GM&&!bMzTreguaDorn&&GM->World.Wanted>=2", NEMICI)


def passo(stato, oggi, patto=True, morto=False, vivo=True):
    """Modello separato, con il periodo e la quota ricavati dal sorgente."""
    if morto or not patto or oggi < 1:
        return
    if "ultimo" not in stato:
        stato["ultimo"] = oggi
        return
    if not vivo or stato["oro"] < 0 or oggi <= stato["ultimo"]:
        return
    n = min((oggi - stato["ultimo"]) // GIORNI, (MAX - stato["oro"]) // QUOTA)
    stato["ultimo"] += n * GIORNI
    stato["oro"] += n * QUOTA


class SimulazioneDorn(unittest.TestCase):
    def test_riposo_ritardo_e_ricarica(self):
        dati = dict(oro=27)
        for giorno in (44, 44, 45, 50):
            passo(dati, giorno)
        self.assertEqual(dati, dict(oro=27, ultimo=44))
        for giorno, atteso in ((51, 127), (51, 127), (48, 127), (67, 327), (71, 327), (72, 427)):
            dati = json.loads(json.dumps(dati))
            passo(dati, giorno)
            self.assertEqual(dati["oro"], atteso)

    def test_nessuna_rata_persa_o_doppia(self):
        for inizio in range(1, 15):
            for intervallo in (1, 2, 3, 6, 7, 8, 15, 23):
                dati = dict(oro=0)
                for giorno in range(inizio, inizio + 365, intervallo):
                    passo(dati, giorno)
                    passo(dati, giorno)
                    self.assertEqual(dati["oro"], ((giorno - inizio) // 7) * 100)

    def test_massimo_e_assenza_del_giocatore(self):
        dati = dict(oro=MAX - 125, ultimo=1)
        passo(dati, 22, vivo=False)
        self.assertEqual(dati["ultimo"], 1)
        passo(dati, 22)
        self.assertEqual(dati, dict(oro=MAX - 25, ultimo=8))
        dati["oro"] -= 200
        passo(dati, 22)
        self.assertEqual(dati, dict(oro=MAX - 25, ultimo=22))
        passo(dati, MAX)
        self.assertLessEqual(dati["oro"], MAX)

    def test_esiti_e_livelli(self):
        for morto, patto, attesi in ((False, False, ()), (False, True, (0, 1, 2)),
                                    (True, False, (0, 1, 2, 3, 4)), (True, True, (0, 1, 2, 3, 4))):
            livelli = tuple(i for i in range(5) if morto or (patto and i < SOGLIA))
            self.assertEqual(livelli, attesi)
            dati = dict(oro=10, ultimo=1)
            passo(dati, 8, patto, morto)
            self.assertEqual(dati["oro"], 110 if patto and not morto else 10)


if __name__ == "__main__":
    unittest.main(verbosity=2)
