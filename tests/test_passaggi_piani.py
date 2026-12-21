"""Controlli statici dei passaggi nel modulo LaGola. Solo libreria standard.

Eseguire con python -B tests/test_passaggi_piani.py -v dalla radice.
Per collaudare un file esterno, eseguirlo con la radice del progetto come cwd.
Questi controlli richiedono una verifica successiva in Unreal.
"""
from collections import deque
from pathlib import Path
import re
import unittest


def sorgente(nome):
    for radice in (Path(__file__).resolve().parents[1], Path.cwd()):
        file = radice / "Source" / "LaGola" / nome
        if file.is_file():
            testo = file.read_text(encoding="utf-8-sig")
            # Conserva i letterali, scarta i commenti anche in mezzo a una riga.
            return re.sub(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*.*?\*/',
                          lambda m: " " if m[0].startswith("/") else m[0],
                          testo, flags=re.S)
    raise FileNotFoundError("Modulo Source/LaGola mancante: " + nome)


def compatto(testo):
    return re.sub(r"\s+", "", testo)


def blocco(testo, prefisso):
    """Corpo tra graffe, comprese le istruzioni annidate, senza le stringhe spurie."""
    inizio = testo.index("{", testo.index(prefisso) + len(prefisso))
    livello = 0
    for m in re.compile(r'"(?:\\.|[^"\\])*"|[{}]').finditer(testo, inizio):
        if m[0] == "{":
            livello += 1
        elif m[0] == "}":
            livello -= 1
            if not livello:
                return testo[inizio + 1:m.start()]
    raise ValueError("Blocco incompleto: " + prefisso)


def in_ordine(testo, *parti):
    pos = 0
    for parte in parti:
        trovato = testo.find(parte, pos)
        if trovato < 0:
            raise AssertionError("Passaggio assente o fuori ordine: " + parte)
        pos = trovato + len(parte)


def fermate(testo):
    corpo = blocco(compatto(testo), "AGolaGameMode::AvampostoDi(int32PianoDopo)")
    if not re.fullmatch(r"return(?:PianoDopo==\d+\?\d+:)+0;", corpo):
        raise ValueError("Selettore avamposti non riconosciuto")
    return [(int(p), int(n)) for p, n in re.findall(r"PianoDopo==(\d+)\?(\d+):", corpo)]


def mappe(testo):
    dati = blocco(compatto(testo), "Mappe[4][16]")
    righe = re.findall(r'TEXT\(\s*"([^"]*)"\s*\)', dati)
    if len(righe) != 64 or any(len(r) != 26 for r in righe):
        raise ValueError("Attese quattro mappe da 16 righe e 26 colonne")
    return [righe[i:i + 16] for i in range(0, 64, 16)]


def distanze(mappa):
    """Distanza in celle fino a S e R. Attraversa solo pavimento libero."""
    celle = {(x, y): c for y, riga in enumerate(mappa)
             for x, c in enumerate(riga[:26])}
    punti = {}
    for c in "PSR":
        pos = [p for p, tipo in celle.items() if tipo == c]
        if len(pos) != 1:
            raise ValueError("Simbolo assente o doppio: " + c)
        punti[c] = pos[0]
    passi = {punti["P"]: 0}
    coda = deque(passi)
    while coda:
        x, y = coda.popleft()
        for p in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
            if p not in passi and celle.get(p) in (".", "S", "R"):
                passi[p] = passi[x, y] + 1
                if celle[p] == ".":
                    coda.append(p)
    return tuple(passi.get(punti[c]) for c in "SR")


class Passaggi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gm = compatto(sorgente("GolaGameMode.cpp"))
        cls.geom = blocco(cls.gm, "AGolaGameMode::BuildFloorGeometry(int32F)")
        cls.ingresso = blocco(cls.gm, "AGolaGameMode::EnterFloor(int32F)")
        cls.azioni = blocco(cls.gm, "AGolaGameMode::Interact(AGolaCharacter*P)")
        cls.scale = blocco(cls.azioni, 'if(K=="stairs_down")')
        cls.gancio = blocco(cls.azioni, 'if(K=="bocca")')
        cls.tana = blocco(cls.azioni, 'if(K=="lair_door")')
        cls.tick = blocco(cls.gm, "AGolaGameMode::Tick(floatDt)")
        cls.fine_gancio = blocco(cls.tick, "if(BoccaDescent<=0)")
        cls.av = sorgente("GolaOutpost.cpp")
        cls.vel = compatto(sorgente("GolaVelluto.cpp"))
        cls.finale = blocco(compatto(sorgente("GolaFinale.cpp")), "AGolaGameMode::EnterFinale()")
        cls.hud = compatto(sorgente("GolaHUD.cpp"))

    def test_piani_e_tane(self):
        dati = re.findall(r'Boss\(TEXT\("[^"]+"\),TEXT\("[^"]+"\),(\d+),(false|true),', self.gm)
        self.assertEqual(sorted(int(p) for p, mini in dati if mini == "false"), list(range(10, 101, 10)))
        self.assertEqual(sorted(int(p) for p, mini in dati if mini == "true"), list(range(5, 96, 10)))
        in_ordine(self.geom, "bLairFloor=(F%10==0);", "StairsDown=bLairFloor?Lair+",
                  "bLairOpen=false;", "if(LB<0||!Brains[LB].bAlive)bLairOpen=true;",
                  'if(bLairFloor&&!bLairOpen)', 'TEXT("lair_door")')

    def test_chiave_e_portatore(self):
        in_ordine(self.ingresso, "bKeyOnMob=false;", "CurrentFloor=F;", "BuildFloorGeometry(F);",
                  "P->bHasFloorKey=false;", "if(bKeyOnMob)", "if(Can.Num())", "Pc->bCarriesKey=true;")
        in_ordine(self.geom, "bKeyOnMob=true;")
        in_ordine(self.gm, "if(F->bCarriesKey){F->bCarriesKey=false;DropKey(",
                  "if(AActor*K=KeyDrop.Get())", "P->bHasFloorKey=true;", "KeyDrop=nullptr;")

    def test_rifiuto_senza_chiave(self):
        # Controlla il return nel ramo di rifiuto, prima di qualunque discesa.
        for ramo in (self.scale, self.tana, self.gancio):
            with self.subTest(azione=ramo[:28]):
                self.assertTrue(ramo.startswith("if("))
                guardia = ramo.split("{", 1)[0]
                self.assertIn("!P->bHasFloorKey", guardia)
                self.assertTrue(blocco(ramo, guardia).endswith("return;"))
        in_ordine(self.scale, "CurrentFloor>0&&!P->bHasFloorKey&&!(CurrentFloor%10==0&&bLairOpen)",
                  "if(CurrentFloor>0&&CurrentFloor%10==0)", "MajorBrainOf(CurrentFloor)",
                  "if(!bLairOpen||!Brains.IsValidIndex(MzGuardiano)||Brains[MzGuardiano].bAlive)",
                  "return;", "bPortaAperta")
        in_ordine(self.tana, "GolaStanzaBoss(", "if(!P->SetActorLocation(", "return;",
                  "P->bHasFloorKey=false;", "bLairOpen=true;", 'TEXT("tana_aperta%d")')

    def test_scala_padrone_anche_assente(self):
        # Valuta le clausole effettive del C++ senza eseguire codice dai sorgenti.
        piano = blocco(self.scale, "if(CurrentFloor>0&&CurrentFloor%10==0)")
        cond = piano.split("if(", 1)[1].split("){", 1)[0].split("||")
        self.assertTrue(blocco(piano, "if(").endswith("return;"))
        for aperta in (False, True):
            for indice in (False, True):
                for vivo in (False, True):
                    valori = {"!bLairOpen": not aperta, "!Brains.IsValidIndex(MzGuardiano)": not indice,
                              "Brains[MzGuardiano].bAlive": vivo}
                    bloccata = any(valori[c] for c in cond)
                    self.assertEqual(bloccata, not (aperta and indice and not vivo))
        self.assertNotIn("ActiveBoss", piano)

    def test_richiamo_con_e_senza_timer(self):
        tick = blocco(self.gm, "AGolaGameMode::WorldTick(")
        in_ordine(tick, "B.bVagante)continue;", "if(B.bTraveling)", "B.Floor=B.Dest;",
                  "if(B.Floor==CurrentFloor){SpawnBossActor(b);")
        condizione = "if(MzRichiamo.Floor!=CurrentFloor||MzRichiamo.bTraveling)"
        self.assertIn(condizione, self.tana)
        richiamo = blocco(self.tana, condizione)
        in_ordine(richiamo, "MzRichiamo.Dest=CurrentFloor;", "if(MzRichiamo.bVagante)",
                  "MzRichiamo.bTraveling=false;", "MzRichiamo.Floor=CurrentFloor;",
                  "SpawnBossActor(MzLb);", "else{", "MzRichiamo.bTraveling=true;", "MzRichiamo.TravelT=6.f;")
        self.assertEqual(self.tana.count("SpawnBossActor("), 1)
        self.assertNotRegex(self.tana, r"bVagante=|bAlive=|bEvolved=")
        in_ordine(self.ingresso, "Brains[b].Floor==F&&!Brains[b].bTraveling)SpawnBossActor(b);")
        in_ordine(self.tana, "ActiveBoss->BrainIdx==MzLb", "P->LockTarget=ActiveBoss;",
                  "GolaBakunawa::Ingresso(this,P,MzC);")

    def test_transiti_non_sovrapponibili(self):
        in_ordine(self.azioni, 'if((PortaApreT>0.f||BoccaDescent>0.f)&&',
                  '(K=="stairs_down"||K=="stairs_up"||K=="return"||K=="lair_door"))return;',
                  'if(K=="lair_door")', 'if(K=="stairs_down")', 'if(K=="bocca")',
                  'if(BoccaDescent>0.f)return;', 'BoccaDescent=6.f;', 'if(K=="stairs_up")')
        in_ordine(self.scale, "TracciaDa=CurrentFloor;", "EnterAvamposto(Av);return;", "EnterFloor(CurrentFloor+1);")
        in_ordine(self.azioni, "TracciaDa=-AvampostoN*20;", "ExitInterior();EnterFloor(F);")
        in_ordine(self.ingresso, "F==FMath::Abs(TracciaDa)+1", 'TEXT("uscita_giocata%d")',
                  'TEXT("discesa_avamposto%d")', "TracciaDa=0;")

    def test_patto_e_duello(self):
        in_ordine(self.gancio, 'GolaSetteVersi(this)&&(Flags.Contains(TEXT("ninna_nyx"))!=',
                  'Flags.Contains(TEXT("ninna_erebo")))', 'Flags.Contains(TEXT("coppia_morta"))',
                  '!Flags.Contains(TEXT("ninna_nyx"))&&!Flags.Contains(TEXT("ninna_erebo"))',
                  'if((!bMzSconfitti&&!bMzPatto)||!bLairOpen||!Brains.IsValidIndex(MzPadrone)||',
                  'Brains[MzPadrone].bAlive', 'return;', 'BoccaDescent=6.f;')
        canto = blocco(compatto(sorgente("GolaFinale.cpp")), "boolGolaConfermaCanto(")
        in_ordine(canto, "GM->Flags.Add(Patto);", "GM->Brains[Indice].bAlive=false;",
                  "GM->CoppiaErebo.Reset();", "GM->CoppiaNyx.Reset();", "GolaTraccia(Patto);")

    def test_accesso_fisico_avamposti(self):
        # Percorso conservativo sui centri liberi. Non cammina dentro il modello S o R.
        self.assertIn("InitCapsuleSize(38.f,92.f)", compatto(sorgente("GolaCharacter.cpp")))
        focus = blocco(self.gm, "AGolaGameMode::FocusInteractable(")
        in_ordine(focus, "Dist>340.f", "FMath::Abs(D.Z)>300.f", "CD<300.f")
        av = compatto(self.av)
        in_ordine(av, "AT=200.f", "case'S':", "FVector(2.2f,0.4f,1.2f)",
                  "case'R':", "FVector(0.8f,0.8f,1.4f)")
        self.assertIn("InteriorReturn+FVector(-800,400,0)", compatto(sorgente("GolaNerys.cpp")))
        self.assertIn("InteriorReturn+FVector((I+2)*200,600,0)", compatto(sorgente("GolaBakunawa.cpp")))
        for n, righe in enumerate(mappe(self.av), 1):
            with self.subTest(avamposto=n):
                for c in "SR":
                    self.assertIsNotNone(self.avvicinamento(righe, c, n))
                chiusa = [r.replace(".", "#") for r in righe]
                # Lo scalo del 40 ha S già accanto a P. R deve invece essere irraggiungibile.
                self.assertIsNone(self.avvicinamento(chiusa, "R", n))

    @staticmethod
    def avvicinamento(righe, meta, numero):
        celle = {(x,y): c for y,r in enumerate(righe) for x,c in enumerate(r)}
        p, fine = [next(xy for xy,c in celle.items() if c == segno) for segno in ("P",meta)]
        libere = {xy for xy,c in celle.items() if c in ".P"}
        # Esclude anche pontile e segno di pesca generati dal primo quadrato 3x3.
        lago = next(((x,y) for y in range(13,0,-1) for x in range(1,23)
                     if all(celle.get((x+i,y+j)) == "." for i in (-1,0,1) for j in (-1,0,1))), None)
        if lago:
            libere.difference_update((lago[0],lago[1]-k) for k in (1,2))
        # Il banco del mercante sporge di 160 cm, più 38 cm di capsula.
        # Per gli altri arredi le semidimensioni orizzontali sono inferiori.
        altri = {xy for xy,c in celle.items() if c in "FMBTCG1234SR" and c != meta}
        if lago:
            altri.add((lago[0],lago[1]-1.9))
        if numero == 4:
            altri.add((9,10))  # Nerys
            altri.update((x,11) for x in range(15,19))  # quattro ospiti possibili all'80
            libere.difference_update(altri)
        coda = deque([(p,0)])
        libere.discard(p)
        while coda:
            (x,y),d = coda.popleft()
            if abs(x-fine[0])+abs(y-fine[1]) == 1 and all(
                    ((x-a)**2+(y-b)**2)*200**2 >= 300**2 for a,b in altri):
                return d
            for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if q in libere:
                    libere.remove(q)
                    coda.append((q,d+1))
        return None


    def test_corda_e_porta(self):
        in_ordine(self.geom, "BkD=FMath::Clamp((F-1)/10,0,9);",
                  "bScendiCorda=!bLairFloor&&F<BoccaStart&&(BkD==1||BkD==3||BkD==4||BkD==7)",
                  "elsebScendiCorda=false;", "bPortaAperta=false;")
        apertura = blocco(self.scale, "if(CurrentFloor>0&&!bPortaAperta)")
        in_ordine(apertura, "if(bScendiCorda||!ExitLeaf.IsValid()){PortaApertaECorda();return;}",
                  "PortaApreT=PortaDurata;", "DisableMovement();")
        self.assertTrue(apertura.endswith("return;"))
        self.assertNotRegex(apertura, r"EnterFloor|EnterAvamposto|Checkpoint=")
        in_ordine(self.tick, "if(PortaApreT<=0.f)", "PortaApertaECorda();")
        in_ordine(blocco(self.gm, "AGolaGameMode::PortaApertaECorda()"), "bPortaAperta=true;")
        in_ordine(self.azioni, 'if(K=="stairs_up")', "if(CurrentFloor>BoccaStart)", "return;",
                  "if(CurrentFloor<=1)", "EnterCity();", "bMzRientro&&bArrivoVerificato&&CurrentFloor==0",
                  'GolaPassoPiano(1,0,TEXT("corda"));', 'SaveGame(TEXT("Cordadirisalita"));', "return;}", "EnterFloor(CurrentFloor-1);")

    def test_avamposti(self):
        self.assertEqual(fermate(self.av), [(21, 1), (41, 2), (61, 3), (81, 4)])
        av = compatto(self.av)
        in_ordine(av, "if(!P||N<1||N>4)return;", "AvampostoN=N;", "CurrentFloor=N*20;",
                  "DeepestFloor=FMath::Max(DeepestFloor,N*20+1);", 'TEXT("avamposto_%d"),N',
                  "HN=16,WN=26;", "Mappe[N-1][y]", "case'P':Arrivo=",
                  "case'S':Punto(", 'TEXT("avamposto_scendi")', "case'R':Punto(",
                  'TEXT("avamposto_ritorno")', "P->SetActorLocation(Arrivo)")
        ramo = "if(constint32Av=AvampostoDi(CurrentFloor+1)){EnterAvamposto(Av);return;}"
        apertura = blocco(self.scale, "if(CurrentFloor>0&&!bPortaAperta)")
        in_ordine(self.scale, apertura, "Checkpoint=CurrentFloor+1;", "TracciaDa=CurrentFloor;",
                  ramo, "EnterFloor(CurrentFloor+1);")
        self.assertEqual(self.scale.count("EnterFloor("), 1)
        in_ordine(self.azioni, 'if(K==TEXT("avamposto_scendi")){constint32F=AvampostoN*20+1;',
                  "ExitInterior();EnterFloor(F);return;", 'if(K==TEXT("avamposto_ritorno"))',
                  "ExitInterior();EnterCity();return;")
        in_ordine(self.hud, "AGolaGameMode::AvampostoDi(F);", "if(Av&&GM->Flags.Contains(",
                  'TEXT("avamposto_%d"),Av', "GM->EnterAvamposto(Av);return;")

    def test_uscite_avamposti(self):
        for n, pianta in enumerate(mappe(self.av), 1):
            with self.subTest(avamposto=n):
                self.assertNotIn(None, distanze(pianta))

    def test_negativi_mappe(self):
        pianta = mappe(self.av)[0]
        for c in "PSR":
            with self.subTest(manca=c), self.assertRaisesRegex(ValueError, "Simbolo"):
                distanze([r.replace(c, ".") for r in pianta])
        chiusa = [r.replace(".", "#") for r in pianta]
        self.assertEqual(distanze(chiusa), (None, None))

    def test_negativo_fermata_inesistente(self):
        alterato = compatto(self.av).replace("PianoDopo==81?4:", "PianoDopo==101?4:")
        for dati, valido in ((self.av, True), (alterato, False)):
            self.assertEqual(all(p == n * 20 + 1 and 1 <= n <= 4
                                 for p, n in fermate(dati)), valido)
        self.assertNotIn(101, dict(fermate(self.av)))

    def test_velluto_prima_vittoria(self):
        in_ordine(self.geom, "if(F==69)BuildVelluto(Rooms);")
        in_ordine(self.azioni, 'K==TEXT("stairs_down")||K==TEXT("stairs_up")||K==TEXT("return")',
                  'CurrentFloor==69&&VellutoBloccato()){VellutoGuerra();', "return;", 'if(K=="stairs_down")')
        in_ordine(self.vel, 'bVellutoVinto=Flags.Contains(TEXT("velluto_vinto"));',
                  "for(int32q=0;q<9;q++)", "B.LairFloor=69;")
        in_ordine(blocco(self.vel, "AGolaGameMode::VellutoBloccato()"),
                  "if(bVellutoVinto||CurrentFloor!=69)returnfalse;",
                  "GolaEReginaVelluto(*It)&&!It->bArresa&&!It->bDead)returntrue;")
        resa = blocco(self.vel, "AGolaGameMode::VellutoArresa(")
        in_ordine(resa, "if(!GolaEReginaVelluto(F))return;", "GolaEReginaVelluto(*It)&&!It->bArresa)",
                  "return;", "bVellutoVinto=true;", 'Flags.Add(TEXT("velluto_vinto"));',
                  "P->bHasFloorKey=true;")

    def test_rientro_69_gia_vinto(self):
        # Controesempio: nessun ostile valido e nessuna nuova resa.
        in_ordine(self.gm, 'if(F==69&&!(M.Name.Contains(TEXT("Succub"))||'
                  'M.Name==TEXT("MatronadelVelluto")))return0.f;')
        in_ordine(compatto(sorgente("GolaFoe.cpp")), 'bSeduce=true;bHostile=false;',
                  'if(Gv->bVellutoGuerra)', 'GMv->VellutoArresa(this);return;')
        in_ordine(self.ingresso, 'if(bKeyOnMob)', 'It->bHostile', 'if(Can.Num()==0)',
                  'It->bHostile', 'if(Can.Num())')
        dopo_reset = self.ingresso.split("P->bHasFloorKey=false;", 1)[1]
        accesso = self.scale.split("{", 1)[0]
        ripristino = re.search(r'if\(F==69&&(?:bVellutoVinto|Flags.Contains\(TEXT\("velluto_vinto"\)\))\)'
                                r'\{?P->bHasFloorKey=true;', dopo_reset)
        esenzione = re.search(r'!\(CurrentFloor==69&&(?:bVellutoVinto|Flags.Contains\(TEXT\("velluto_vinto"\)\))\)', accesso)
        self.assertTrue(ripristino or esenzione,
                        "69 gia vinto, senza portatore: nessuna chiave ripristinata o esenzione sulle scale")

    def test_uscite_bocca(self):
        in_ordine(compatto(sorgente("GolaGameMode.h")), "int32BoccaStart=91;")
        # Entrambe le varianti, con modello e con geometria di riserva.
        in_ordine(self.geom, 'if(F>=BoccaStart&&GolaMesh(TEXT("La_Bocca")))',
                  'Interactables.Add({Hook,TEXT("bocca")', '}elseif(F>=BoccaStart){',
                  'Interactables.Add({Hook,TEXT("bocca")', '}else{AActor*Dn=',
                  'Interactables.Add({Dn,TEXT("stairs_down")')
        in_ordine(self.gancio, "BoccaDescent=6.f;", "BoccaTarget=CurrentFloor+1;")
        in_ordine(self.tick, "if(BoccaDescent>0)", "BoccaDescent-=Dt;", "if(BoccaDescent<=0)")
        in_ordine(self.fine_gancio, "EnterFloor(BoccaTarget);")

    def test_100_tana_aperta_chiave_spesa(self):
        in_ordine(self.tana, "P->bHasFloorKey=false;", "bLairOpen=true;")
        guardia = self.gancio.split("{", 1)[0]
        self.assertTrue(re.search(r"bLairOpen|coppia_morta", guardia) is not None,
                        "100: il gancio rifiuta la discesa anche dopo aver speso la chiave nella tana")

    def test_100_non_salta_il_boss(self):
        in_ordine(self.gm, "if(D.LairFloor==100&&CurrentFloor==100)CoppiaInizia(")
        prima = self.gancio.split("BoccaDescent=", 1)[0]
        self.assertRegex(prima, r'(?:ActiveBoss|Brains\[|coppia_morta|CoppiaErebo|CoppiaNyx).*return;',
                         "100: il gancio accetta la sola chiave anche con il padrone vivo e presente")

    def test_bocca_chiave_e_duello(self):
        in_ordine(self.gancio, "if(!P->bHasFloorKey&&!(CurrentFloor==100&&bLairOpen))",
                  "return;", "if(CurrentFloor==100)", "Brains[MzPadrone].bAlive",
                  "!CoppiaNyx->bDead", "!CoppiaErebo->bDead", "return;", "BoccaDescent=6.f;")

    def test_coppia_stessa_arena_e_superstite(self):
        in_ordine(self.gm, "FTransform(MzSpL)", "CoppiaInizia(Foe,MzSpL);")
        morte = blocco(self.gm, "AGolaGameMode::OnFoeDied(AGolaFoe*F)")
        in_ordine(morte, "bMzSuperstite=MzAltro&&!MzAltro->bDead;",
                  "F->bBoss&&!bMzSuperstite", "GolaStanzaBossDentro(",
                  "if(bMzSuperstite){ActiveBoss=MzAltro;", "else{if(bMzDuello)",
                  "MajorBrainOf(100)", "Brains[MzIndice].bAlive=false;")
        culto = compatto(sorgente("GolaCult.cpp"))
        in_ordine(culto, "(bCoppiaLutto||(E&&N))&&!bE&&!bN", 'Flags.Add(TEXT("coppia_morta"))')

    def test_ripresa_prima_di_entrare(self):
        gioco = compatto(sorgente("GolaTest.cpp"))
        in_ordine(gioco, "autoMzProgressoQA=", "GM->DeepestFloor,GM->Checkpoint,GM->World.BossesDead",
                  'TEXT("velluto_vinto")', 'TEXT("coppia_morta")', "bLetto=GM->LoadGame();",
                  "GM->DeepestFloor>=PianoInizio", "GM->Flags.Contains(MzProgressoQA())",
                  "if(!bRipreso)", "GM->EnterFloor(PianoInizio)", "GM->Flags.Add(MzProgressoQA())")

    def test_prova_tana_e_avamposto(self):
        gioco = compatto(sorgente("GolaTest.cpp"))
        in_ordine(gioco, "bMzDuelloInCorso=", "!bMzDuelloInCorso", "bMzCercaTana=",
                  'TEXT("avamposto_scendi")', 'TEXT("lair_door")', 'TEXT("bocca")',
                  "bMzInterazione=true;", "if(bMzInterazione&&Dist<260.f", "Inj(IA_Interact")

    def test_finale_dedicato(self):
        in_ordine(self.finale, "ClearFloor();CurrentFloor=101;", 'InteriorKind=TEXT("finale_fondo");',
                  "FinFase=1;", "FinaleAbel(")
        self.assertNotIn("EnterFinale(", self.scale)
        in_ordine(self.scale, "if(CurrentFloor>=BoccaStart)return;", "EnterFloor(CurrentFloor+1);")

    def test_100_101_dal_gancio(self):
        # Una chiamata in stairs_down o nel collaudo non prova il percorso del gancio.
        prima = self.fine_gancio.split("EnterFloor(BoccaTarget);")[0]
        ingresso = self.ingresso.split("BuildFloorGeometry(F);")[0]
        finale = r"(?:==101|>100|>=101)\)\{?EnterFinale\(\);(?:return;|\}?else)"
        percorsi = ((prima, "BoccaTarget"), (ingresso, "F"))
        self.assertTrue(any(re.search(r"if\(" + var + finale, codice) for codice, var in percorsi),
                        "100 -> 101: il gancio raggiunge EnterFloor(101) senza deviazione a EnterFinale")

    def test_argano_non_genera_un_101_ordinario(self):
        # Anche dopo un accesso diretto al finale, il 101 non e' un piano procedurale.
        menu = self.hud.split("int32&F=GM->ArganoSel;", 1)
        self.assertEqual(len(menu), 2)
        prima = menu[1].split("GM->EnterFloor(F);", 1)[0]
        ingresso = self.ingresso.split("BuildFloorGeometry(F);", 1)[0]
        espone_101 = ("DeepestFloor=FMath::Max(DeepestFloor,101);" in self.finale
                      and menu[0].endswith(("Max=FMath::Max(1,GM->DeepestFloor);",
                                            "Max=FMath::Clamp(GM->DeepestFloor,1,101);")))
        if espone_101:
            limite = r"if\(F(?:>100|>=101|==101)\).*?return;"
            self.assertTrue(any(re.search(limite, s) for s in (prima, ingresso)),
                            "Argano: con Max a 101 la conferma chiama EnterFloor(F)")


if __name__ == "__main__":
    unittest.main()
