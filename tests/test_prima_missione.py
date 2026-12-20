"""Prova statica. Dalla radice del progetto: python -B tests/test_prima_missione.py -v"""
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tests"))
from test_passaggi_piani import blocco, compatto, fermate, in_ordine, sorgente


def verifica_indizi(obiettivo):
    """I suggerimenti restano secondari e dipendono da progressi già salvati."""
    citta = blocco(obiettivo, "if(CurrentFloor==0)")
    in_ordine(citta, 'if(!Flags.Contains("obj_gilda"))', 'Flags.Contains(TEXT("visita_casa_dovuta"))',
              'Text=TEXT("Passadacasaprimadiscendere");',
              'Sub=DeepestFloor<1?TEXT("Daiancheun\'occhiataallavecchiaculla")',
              'Find(TEXT("door:casa_mia"))', 'returntrue;',
              'Text=TEXT("ScendinellaGolaconl\'Argano");',
              'Sub=DeepestFloor<5?TEXT("Raggiungiilmoloanorddellapiazza")',
              'if(DeepestFloor>=1&&DeepestFloor<5&&FamPath==0&&FamStage()==0&&!Flags.Contains(TEXT("fam_fatto"))){'
              'Sub=Flags.Contains(TEXT("abel_visto"))?TEXT("Moloanord.Puoichiederedituofratelloincittà")'
              ':TEXT("Moloanord.Acasapuoicontrollarelaculla");}',
              'Find(TEXT("stairs_down"))){Where=A->GetActorLocation();returntrue;}')


class PrimaMissione(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gm = compatto(sorgente("GolaGameMode.cpp"))
        cls.obj = blocco(cls.gm, "AGolaGameMode::CurrentObjective(")
        cls.azioni = blocco(cls.gm, "AGolaGameMode::Interact(")
        cls.citta = blocco(cls.gm, "AGolaGameMode::BuildCity()")

    def test_indizi_facoltativi(self):
        verifica_indizi(self.obj)
        self.assertNotRegex(self.obj, r"Flags\.(Add|Remove)|SaveGame\(|OpenMenu\(")
        in_ordine(self.obj, "if(!P->bHasFloorKey)", 'Text=TEXT("TrovalaChiavedelPiano")',
                  'TEXT("Scendialpiano%d")')

    def test_casa_e_molo(self):
        in_ordine(self.citta, 'if(ArgM&&PozM)', 'Prop(CubeMesh,GolaMoloGabbia()',
                  'C->SetVisibility(false)', 'Interactables.Add({Arg,TEXT("stairs_down"),TEXT("GabbiadeiDiscensori',
                  '}else{', 'Interactables.Add({Arg,TEXT("stairs_down"),TEXT("ArganodellaGola')
        self.assertNotIn("Arg->SetActorHiddenInGame(true)", self.citta)
        in_ordine(self.citta, 'BuildCityDistricts(House);', '!Flags.Contains(TEXT("mira_cucina_fatta"))',
                  'Flags.Add(TEXT("visita_casa_dovuta"))')
        in_ordine(blocco(self.gm, "AGolaGameMode::EnterInterior("),
                  'Interactables.Add({Crib,TEXT("fam_neonato")', 'DeepestFloor<1?TEXT("Lavecchiaculla,vuota")',
                  'if(Kind==TEXT("casa_mia")){Flags.Remove(TEXT("visita_casa_dovuta"));',
                  'VisitaGiorno=(DeepestFloor/5+1)*5;')

    def test_distanza_orizzontale_dal_pontile(self):
        molo = compatto(sorgente("GolaMolo.cpp"))
        def numero(pattern, testo):
            return float(re.search(pattern, testo)[1])
        bordo = numero(r"GmY1=([0-9.]+)f", molo)
        centro = numero(r"GmGabbiaY=([0-9.]+)f", molo)
        scarto = numero(r"FVector\(0.f,GmGabbiaY-([0-9.]+)f,", blocco(molo, "GolaMoloGabbia()"))
        limite = numero(r"Dist>([0-9.]+)f", blocco(self.gm, "AGolaGameMode::FocusInteractable("))
        self.assertLessEqual(abs(centro - scarto - bordo), limite)

    def test_discesa_reale_e_ritorno(self):
        in_ordine(self.azioni, 'Best=FocusInteractable(P);', 'K=Best->Kind;',
                  'if((K=="stairs_down"||K=="stairs_down_argano")&&CurrentFloor==0&&Flags.Contains(TEXT("visita_casa_dovuta"))',
                  'TEXT("collaudo")', 'TEXT("partita")', 'return;}',
                  'if(K=="stairs_down"&&CurrentFloor==0&&DeepestFloor>1', 'PianoMissione()', 'OpenMenu(6);return;}',
                  'if(K=="stairs_down"){if(CurrentFloor>0&&!P->bHasFloorKey')
        scale = blocco(self.azioni, 'if(K=="stairs_down")')
        self.assertTrue(scale.endswith('if(constint32Av=AvampostoDi(CurrentFloor+1)){EnterAvamposto(Av);return;}constint32MzPartenza=CurrentFloor;EnterFloor(CurrentFloor+1);if(bArrivoVerificato&&CurrentFloor==MzPartenza+1&&(MzPartenza==0||MzPartenza==1))GolaPassoPiano(MzPartenza,CurrentFloor,MzPartenza==0?TEXT("gabbia"):TEXT("uscita"));return;'))
        self.assertNotIn(1, dict(fermate(sorgente("GolaOutpost.cpp"))))
        in_ordine(blocco(self.gm, "AGolaGameMode::EnterFloor("), 'CurrentFloor=F;',
                  'DeepestFloor=FMath::Max(DeepestFloor,F);', 'BuildFloorGeometry(F);',
                  'P->SetActorLocation(TileToWorld(StairsUp,140));', 'P->bHasFloorKey=false;')
        in_ordine(self.azioni, 'if(K=="stairs_up")', 'if(CurrentFloor<=1){constboolbMzRientro=CurrentFloor==1;GArrivoCorde=true;EnterCity();', 'if(bMzRientro&&bArrivoVerificato&&CurrentFloor==0){GolaPassoPiano(1,0,TEXT("corda"));SaveGame(TEXT("Cordadirisalita"));}return;}',
                  'if(K=="return"){constint32MzOrigine=CurrentFloor;SaveGame(TEXT("PietradelRitorno"));EnterCity();if(MzOrigine==1&&bArrivoVerificato&&CurrentFloor==0)GolaPassoPiano(1,0,TEXT("pietra"));')
        in_ordine(blocco(self.gm, "AGolaGameMode::EnterCity()"), 'CurrentFloor=0;', 'BuildCity();')

    def test_culla_e_domanda_per_persona(self):
        famiglia = compatto(sorgente("GolaFamily.cpp"))
        in_ordine(blocco(famiglia, "AGolaGameMode::FamilyLine("),
                  'DeepestFloor<1&&Who==TEXT("fam_neonato")', 'Èvuotadaanni',
                  'DeepestFloor>=1&&St==0', '!Flags.Contains(TEXT("abel_visto"))', 'salutaAbel')
        in_ordine(self.azioni, 'Msg(FamilyLine(K));if(K==TEXT("fam_neonato")&&DeepestFloor>=1)Flags.Add(TEXT("abel_visto"));')
        self.assertEqual(self.gm.count('Flags.Add(TEXT("abel_visto"))'), 1)
        in_ordine(blocco(self.gm, 'AGolaGameMode::View()'), 'V.Flags=Flags;')
        in_ordine(blocco(self.gm, 'AGolaGameMode::TalkToNpc('), 'V=View();', 'FGolaNpcBrain::WillTalk', 'FGolaNpcBrain::BuildMenu(*N,V)')
        in_ordine(compatto(sorgente("GolaNPC.cpp")),
                  'if(W.Flags.Contains("abel_visto")&&!W.Flags.Contains(TEXT("abel_chiesto_")+N.Id))',
                  'Ch(TEXT("Tiricordidimiofratello?DiAbel?"),TEXT("npc_abel"))')
        in_ordine(self.gm, 'if(F=="npc_abel"){Flags.Add(TEXT("abel_chiesto_")+N->Id);')

    def test_nessuna_anticipazione(self):
        atto = re.search(r'Acts\[\]=\{TEXT\("([^"]+)"\)', self.gm)[1]
        self.assertNotRegex(atto, r"Abel|fratello|Noah")
        self.assertNotRegex(self.obj + atto + blocco(self.gm, 'if(F=="npc_abel")'),
                            r"(?i)Xilabà|signoredel|ultimopugnale|Noah|piano101")

    def test_persistenza(self):
        salva = blocco(self.gm, "AGolaGameMode::SaveGame(")
        carica = blocco(self.gm, "AGolaGameMode::LoadGame(")
        in_ordine(salva, "S->Flags=Flags.Array();", "S->DeepestFloor=DeepestFloor;")
        in_ordine(carica, "Flags=TSet<FString>(S->Flags);", "DeepestFloor=S->DeepestFloor;")
        for nome in ("VisitaGiorno", "FamPath", "FamDegrado"):
            self.assertIn(f"S->{nome}={nome};", salva)
            self.assertIn(f"{nome}=S->{nome};", carica)

    def test_negativi(self):
        for prima, dopo in (("DeepestFloor>=1", "DeepestFloor>=0"),
                            ('Sub=Flags.Contains(TEXT("abel_visto"))', 'Sub=true'),
                            ('Find(TEXT("stairs_down"))', 'Find(TEXT("door:casa_mia"))'),
                            ('tuofratello', 'ilSignoredelloXilabà')):
            with self.subTest(regressione=dopo), self.assertRaises(AssertionError):
                verifica_indizi(self.obj.replace(prima, dopo))


if __name__ == "__main__":
    unittest.main()
