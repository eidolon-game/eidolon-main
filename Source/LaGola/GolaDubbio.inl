// Incluso solo da GolaFamily.cpp. Le chiavi famd_ passano da FamChoose, mai dai famigli.
namespace GolaDubbio
{
    static bool Attiva(const AGolaGameMode* GM)
    {
        return GM && GM->FinFase == 0 && !GM->Flags.Contains(TEXT("fam_niente"))
            && !GM->Flags.Contains(TEXT("fin_iniziato")) && !GM->Flags.Contains(TEXT("finale_fatto"))
            && !GM->Flags.Contains(TEXT("zero_mira"));
    }

    static bool Papa(const AGolaGameMode* GM)
    {
        return GM->Flags.Contains(TEXT("fam_dubbio_papa"));
    }

    static bool PuoIndagare(const AGolaGameMode* GM)
    {
        if (!Attiva(GM) || GM->DeepestFloor < 50 || GM->Flags.Contains(TEXT("fam_indagine"))) return false;
        const int32 Padrone = GM->MajorBrainOf(50);
        return GM->Brains.IsValidIndex(Padrone) && !GM->Brains[Padrone].bAlive;
    }

    static void Morte(AGolaGameMode* GM, bool bIsaia)
    {
        GM->Flags.Add(bIsaia ? TEXT("fam_morto_papa") : TEXT("fam_morto_mamma"));
        if (!bIsaia) GM->Flags.Add(TEXT("fam_morta_mamma")); // casa e finale zero delle partite precedenti
    }

    static void Nodo(AGolaGameMode* GM, const FString& Voce, const FString& Riga,
                     const FString& Testo, int32 Prossimo = -1, const FString& Azione = FString())
    {
        FGolaNode& Scena = GM->CurDlg.Nodes.AddDefaulted_GetRef();
        Scena.Speaker = Voce;
        Scena.Line = Riga;
        FGolaChoice& Comando = Scena.Choices.AddDefaulted_GetRef();
        Comando.Text = Testo;
        Comando.Next = Prossimo;
        Comando.Flag = Azione;
    }

    static void Apri(AGolaGameMode* GM, const TCHAR* Id)
    {
        GM->DlgNpc.Empty();
        GM->CurDlg = FGolaDialogue();
        GM->CurDlg.Id = Id;
        GM->DlgNode = 0;
        if (AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(GM, 0))) P->DlgSel = 0;
    }

    static void Notte(AGolaGameMode* GM)
    {
        const bool bPapa = Papa(GM);
        Apri(GM, TEXT("dubbio_notte"));
        Nodo(GM, bPapa ? TEXT("Isaia") : TEXT("Eva"),
            TEXT("Ti aspetta sulla porta col catino già pieno. «Vieni. Questa sera gli facciamo il bagno insieme.»"),
            TEXT("Guarda nell’acqua"), 1);
        Nodo(GM, TEXT("La sera"),
            TEXT("Nel catino un uomo adulto, rannicchiato nella culla con le ginocchia al petto, ti guarda e sorride. ")
            TEXT("Sull’acqua resta la culla vuota. Alzi gli occhi. Abel è solo un neonato bagnato."),
            TEXT("Aspetta la notte"), 2);
        Nodo(GM, TEXT("La notte"),
            TEXT("Togliete la fascia ad Abel. La pelle è liscia. Non ha l’ombelico."),
            TEXT("All’alba"), 3);
        FString Alba;
        if (GM->Flags.Contains(TEXT("fam_strage_a")))
            Alba = bPapa
                ? TEXT("Porta aperta. Sangue fino alla culla vuota. Eva è morta. Isaia è sparito. Mira dormiva alla Casa del Peccato.")
                : TEXT("Porta aperta. Sangue fino alla culla vuota. Isaia è morto. Eva è sparita. Mira dormiva alla Casa del Peccato.");
        else if (GM->Flags.Contains(TEXT("fam_strage_b")))
            Alba = bPapa
                ? TEXT("Abel è sparito. Eva è morta. Le tracce di sangue di Isaia arrivano fino a un tombino.")
                : TEXT("Abel è sparito. Isaia è morto. Le tracce di sangue di Eva arrivano fino a un tombino.");
        else
            Alba = bPapa
                ? TEXT("La porta è chiusa da dentro. La culla è vuota. Trovi Isaia pugnalato. Eva stringe ancora il catino.")
                : TEXT("La porta è chiusa da dentro. La culla è vuota. Trovi Eva pugnalata. Isaia non riesce a posare il catino.");
        if (GM->Flags.Contains(TEXT("fam_fatto"))) Alba += TEXT(" Cerca alla grata delle fogne.");
        Nodo(GM, TEXT("Il mattino"), Alba, TEXT("Prosegui"), -1, TEXT("famd_dub_fine"));
    }

    static void Mira(AGolaGameMode* GM)
    {
        if ((GM->FamPath == 2 && GM->Flags.Contains(TEXT("fam_indagine")))
            || (GM->World.Onore >= 0.f && !GM->Flags.Contains(TEXT("fam_strage_a")))) return;
        if (GM->DeepestFloor >= 30) GM->Flags.Add(TEXT("mira_cenere"));
        if (GM->DeepestFloor >= 40) GM->Flags.Add(TEXT("mira_strada"));
        if (GM->DeepestFloor >= 55 && !GM->Flags.Contains(TEXT("mira_morta")))
        {
            GM->Flags.Add(TEXT("mira_morta"));
            GM->ShowArea(TEXT("NOTIZIE DA SOGLIA"), TEXT("La tenutaria della Casa del Peccato cerca il fratello di Mira."));
        }
    }

    static void Indagine(AGolaGameMode* GM)
    {
        if (!PuoIndagare(GM)) return;
        Mira(GM);
        const bool bPapa = Papa(GM);
        const bool bStrage = GM->World.Onore < 0.f || GM->Flags.Contains(TEXT("mira_morta"));
        GM->Flags.Add(TEXT("fam_indagine"));
        GM->Flags.Add(TEXT("fam_notte_in_attesa"));
        Morte(GM, bStrage ? !bPapa : bPapa);
        if (bStrage)
        {
            GM->FamPath = 1;
            GM->FamPositive = 0;
            GM->FamPosDay = 0;
            GM->FamDegrado = FMath::Max(80.f, GM->FamDegrado);
            GM->Flags.Add(TEXT("fam_fatto"));
            GM->Flags.Add(bPapa ? TEXT("fam_sparito_papa") : TEXT("fam_sparita_mamma"));
            if (GM->Flags.Contains(TEXT("mira_morta"))) GM->Flags.Add(TEXT("fam_strage_b"));
            else
            {
                GM->Flags.Add(TEXT("fam_strage_a"));
                GM->Flags.Add(TEXT("fam_rapito"));
            }
        }
        else
        {
            GM->FamPath = 2;
            // Una partita precedente può aver già registrato la partenza di Mira.
            if (GM->FamPositive < 2)
            {
                GM->FamPositive = 1;
                GM->FamPosDay = FMath::Min(60, GM->DeepestFloor);
            }
            GM->Flags.Remove(TEXT("mira_cenere"));
            GM->Flags.Remove(TEXT("mira_strada"));
        }
        // Al mattino il giocatore è sulla soglia. Rientrando, i corpi e la culla
        // vengono ricreati dallo stato nuovo, senza conservare le figure della sera.
        if (GM->InteriorKind == TEXT("casa_mia")) GM->ExitInterior();
        if (!GM->InDialogue() && GM->MenuKind == 0) Notte(GM);
    }

    static void Offerta(AGolaGameMode* GM, bool bDomanda)
    {
        const bool bPapa = Papa(GM);
        const FString Nome = bPapa ? TEXT("Isaia") : TEXT("Eva");
        Apri(GM, TEXT("dubbio_visita"));
        if (bDomanda)
        {
            Nodo(GM, Nome, TEXT("«Te lo ricordi quando è nato Abel? Che tempo faceva?»"),
                TEXT("Pioveva… mi pare."), 1);
            FGolaChoice& Ricordo = GM->CurDlg.Nodes[0].Choices.AddDefaulted_GetRef();
            Ricordo.Text = TEXT("Non me lo ricordo.");
            Ricordo.Next = 1;
            FString Dettaglio;
            if (!GM->Flags.Contains(TEXT("fam_conf_latte")))
            {
                GM->Flags.Add(TEXT("fam_conf_latte"));
                Dettaglio = TEXT("«Porto il latte nella stanza di Abel e subito caglia. Solo lì.»");
            }
            else if (!GM->Flags.Contains(TEXT("fam_conf_cane")))
            {
                GM->Flags.Add(TEXT("fam_conf_cane"));
                Dettaglio = TEXT("«Il cane dei vicini. L’hanno trovato morto sotto la sua finestra.»");
            }
            else if (!GM->Flags.Contains(TEXT("fam_conf_lune")))
            {
                GM->Flags.Add(TEXT("fam_conf_lune"));
                Dettaglio = TEXT("«Il lavoro, i litigi, la casa che cade a pezzi… È cominciato tutto nove lune fa.»");
            }
            else Dettaglio = TEXT("«La culla è tiepida anche quando è vuota. E se dipendesse tutto da Abel?»");
            Nodo(GM, Nome, FString(TEXT("Cerchi quel giorno nella memoria. Non c’è. ")) + Dettaglio,
                TEXT("Ascolta"), PuoIndagare(GM) ? 2 : -1);
        }
        if (!PuoIndagare(GM)) return;
        Nodo(GM, Nome, TEXT("«Non ne ho parlato con nessuno. Se mi sbaglio? Stasera guardiamo insieme?»"),
            TEXT("Indaghiamo."), -1, TEXT("famd_dub_agisci"));
        FGolaChoice& Rimanda = GM->CurDlg.Nodes.Last().Choices.AddDefaulted_GetRef();
        Rimanda.Text = bPapa ? TEXT("Lascia stare, sei solo stanco.") : TEXT("Lascia stare, sei solo stanca.");
        Rimanda.Flag = TEXT("famd_dub_rimanda");
    }

    static void Scelta(AGolaGameMode* GM, const FString& Azione)
    {
        if (!Attiva(GM) || !GM->CurDlg.Nodes.IsValidIndex(GM->DlgNode)) return;
        const FGolaNode& Corrente = GM->CurDlg.Nodes[GM->DlgNode];
        if (!Corrente.Choices.ContainsByPredicate([&Azione](const FGolaChoice& C) { return C.Flag == Azione; })) return;
        if (Azione == TEXT("famd_dub_fine") && GM->CurDlg.Id == TEXT("dubbio_notte"))
        {
            GM->DlgNode = -1;
            GM->Flags.Remove(TEXT("fam_notte_in_attesa"));
            GM->SaveGame(TEXT("La notte di Abel"));
            return;
        }
        if (GM->InteriorKind != TEXT("casa_mia") || !PuoIndagare(GM)) return;
        if (Azione == TEXT("famd_dub_apri") && GM->CurDlg.Id == TEXT("famiglia"))
        {
            Offerta(GM, false);
            return;
        }
        if (GM->CurDlg.Id != TEXT("dubbio_visita")) return;
        GM->DlgNode = -1;
        if (Azione == TEXT("famd_dub_agisci")) Indagine(GM);
        GM->SaveGame(TEXT("Visita a casa"));
    }
}

void GolaDubbioInizio(AGolaGameMode* GM)
{
    if (!GM) return;
    auto& F = GM->Flags;
    if (F.Contains(TEXT("fam_morta_mamma"))) F.Add(TEXT("fam_morto_mamma"));
    if (F.Contains(TEXT("fam_morto_mamma"))) F.Add(TEXT("fam_morta_mamma"));
    if (F.Contains(TEXT("fam_dubbio_papa"))) F.Remove(TEXT("fam_dubbio_mamma"));
    else if (!F.Contains(TEXT("fam_dubbio_mamma")))
    {
        // Nei vecchi salvataggi del fatto il superstite è quello scomparso.
        const bool bPapa = F.Contains(TEXT("fam_sparito_papa")) ||
            (!F.Contains(TEXT("fam_sparita_mamma")) && FMath::RandBool());
        F.Add(bPapa ? TEXT("fam_dubbio_papa") : TEXT("fam_dubbio_mamma"));
    }
    if (!GolaDubbio::Attiva(GM) || F.Contains(TEXT("fam_indagine"))) return;
    if (F.Contains(TEXT("fam_fatto")))
    {
        F.Add(TEXT("fam_indagine"));
        if (F.Contains(TEXT("mira_morta"))) F.Add(TEXT("fam_strage_b"));
        else { F.Add(TEXT("fam_strage_a")); F.Add(TEXT("fam_rapito")); }
    }
}

void GolaDubbioPiano(AGolaGameMode* GM)
{
    if (!GolaDubbio::Attiva(GM)) return;
    GolaDubbioInizio(GM);
    const bool bMiraPrima = GM->Flags.Contains(TEXT("mira_morta"));
    const bool bPrima = GM->Flags.Contains(TEXT("fam_indagine"));
    const bool bRapito = GM->Flags.Contains(TEXT("fam_rapito"));
    const int32 PrimaMira = GM->FamPositive;
    GolaDubbio::Mira(GM);
    if (GM->DeepestFloor >= 60 && !bPrima) GolaDubbio::Indagine(GM);
    else if (GM->Flags.Contains(TEXT("fam_notte_in_attesa")) && !GM->InDialogue() && GM->MenuKind == 0)
        GolaDubbio::Notte(GM);
    if (GM->FamPath == 2 && GM->FamPositive == 1 && GM->DeepestFloor >= GM->FamPosDay + 3)
    {
        GM->FamPositive = 2;
        GM->ShowArea(TEXT("MIRA È PARTITA"), TEXT("Ha preso l’arco. Cerca le sue frecce e i suoi fogli nella Gola."));
    }
    if (GM->DeepestFloor >= 85 && GM->Flags.Contains(TEXT("fam_strage_b")) && !bRapito)
    {
        GM->Flags.Add(TEXT("fam_rapito"));
        GM->ShowArea(TEXT("LE FOGNE DI SOGLIA"), GolaDubbio::Papa(GM)
            ? TEXT("La setta ha portato via Isaia. È rimasto solo il segno della terza campana.")
            : TEXT("La setta ha portato via Eva. È rimasto solo il segno della terza campana."));
    }
    if (GM->InteriorKind != TEXT("avamposto") && (bMiraPrima != GM->Flags.Contains(TEXT("mira_morta"))
        || bPrima != GM->Flags.Contains(TEXT("fam_indagine")) || PrimaMira != GM->FamPositive
        || bRapito != GM->Flags.Contains(TEXT("fam_rapito"))))
        GM->SaveGame(TEXT("Notizie da casa"));
}

bool GolaDubbioVisita(AGolaGameMode* GM)
{
    if (!GolaDubbio::Attiva(GM) || GM->InteriorKind != TEXT("casa_mia") || GM->CurrentFloor != 0
        || GM->InDialogue() || GM->MenuKind != 0 || GM->DeepestFloor < 1) return false;
    GolaDubbioInizio(GM);
    if (GM->Flags.Contains(TEXT("fam_notte_in_attesa"))) { GolaDubbio::Notte(GM); return true; }
    if (GM->Flags.Contains(TEXT("fam_indagine"))) return false;
    if (GM->DeepestFloor >= 60 && GolaDubbio::PuoIndagare(GM))
    {
        GolaDubbio::Indagine(GM);
        GM->SaveGame(TEXT("La notte di Abel"));
        return true;
    }
    bool bDomanda = false;
    if (GM->Flags.Remove(TEXT("fam_visita_due"))) bDomanda = true;
    else if (GM->Flags.Remove(TEXT("fam_visita_una"))) GM->Flags.Add(TEXT("fam_visita_due"));
    else GM->Flags.Add(TEXT("fam_visita_una"));
    const bool bOfferta = GolaDubbio::PuoIndagare(GM);
    if (bDomanda || bOfferta) GolaDubbio::Offerta(GM, bDomanda);
    GM->SaveGame(TEXT("Visita a casa"));
    return bDomanda || bOfferta;
}

bool GolaDubbioGrata(AGolaGameMode* GM)
{
    if (!GolaDubbio::Attiva(GM) || GM->InteriorKind != TEXT("fogne") || GM->InDialogue()) return false;
    const bool bPapa = GolaDubbio::Papa(GM);
    if (GM->Flags.Contains(TEXT("fam_strage_a")) && !GM->Flags.Contains(TEXT("fam_fogne_indizio")))
    {
        GM->Flags.Add(TEXT("fam_fogne_indizio"));
        GolaDubbio::Apri(GM, TEXT("dubbio_fogne"));
        GolaDubbio::Nodo(GM, TEXT("La grata"), bPapa ? TEXT("Il cappello di Isaia è impigliato nella grata. Sul ferro, il segno della terza campana.")
                     : TEXT("Lo scialle di Eva è impigliato nella grata. Sul ferro, il segno della terza campana."), TEXT("Prosegui"));
    }
    else if (GM->Flags.Contains(TEXT("fam_strage_b")) && GM->DeepestFloor < 85
        && !GM->Flags.Contains(TEXT("fam_rapito")) && !GM->Flags.Contains(TEXT("fam_fogne_incontro")))
    {
        GM->Flags.Add(TEXT("fam_fogne_incontro"));
        GolaDubbio::Apri(GM, TEXT("dubbio_fogne"));
        GolaDubbio::Nodo(GM, bPapa ? TEXT("Isaia") : TEXT("Eva"), TEXT("«È stato il piccolo.»"), TEXT("Resta in silenzio"));
    }
    else return false;
    GM->SaveGame(TEXT("La grata delle fogne"));
    return true;
}

FString GolaDubbioTenutaria(const AGolaGameMode* GM)
{
    if (GM && GM->Flags.Contains(TEXT("fam_strage_a")))
        return TEXT("La tenutaria ti ferma sulla porta. «Mira aveva saputo di casa sua. Stanotte ha preso il doppio della cenere. ")
            TEXT("Non ce l’ha fatta.» Fra la polvere bianca sul cuscino ci sono granelli di sale nero.");
    return TEXT("La tenutaria ti ferma sulla porta della Casa del Peccato. «Sei il fratello di Mira? È morta stanotte. Troppa cenere bianca.»");
}
