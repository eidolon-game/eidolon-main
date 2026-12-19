// Incluso soltanto in GolaFinale.cpp. Nessun gesto o suono nella casa vuota.
namespace GolaFinaleZero
{
	bool Ammissibile(const AGolaGameMode* GM, bool bCasa)
	{
		if (GM->CurrentFloor != 0 || GM->InteriorKind != TEXT("casa_mia") || GM->FinFase != 0 ||
			GM->Flags.Contains(TEXT("fin_iniziato")) || GM->Flags.Contains(TEXT("finale_fatto")) ||
			GM->Flags.Contains(TEXT("zero_mira")) || GM->Flags.Contains(TEXT("ninna_nyx")) ||
			GM->Flags.Contains(TEXT("ninna_erebo"))) return false;
		if (bCasa) return GM->World.Onore < 0.f && GM->Flags.Contains(TEXT("fam_fatto")) &&
			GM->Flags.Contains(TEXT("mira_morta")) &&
			((GM->Flags.Contains(TEXT("fam_morta_mamma")) && GM->Flags.Contains(TEXT("fam_sparito_papa"))) ||
			(GM->Flags.Contains(TEXT("fam_morto_papa")) && GM->Flags.Contains(TEXT("fam_sparita_mamma"))));
		return GM->World.Onore >= 0.f && GM->FamPath == 2 && GM->FamPositive >= 2 &&
			!GM->Flags.Contains(TEXT("mira_morta"));
	}

	void Chiudi(AGolaGameMode* GM, const TCHAR* Esito)
	{
		GM->Flags.Add(Esito);
		GM->Flags.Add(TEXT("finale_fatto"));
		GM->Flags.Add(TEXT("mira_morta"));
		GM->FinFase = 5;
		GM->ActiveBoss = nullptr;
		GM->BossBarName.Empty();
		GM->SaveGame(TEXT("finale_zero"));
		// Non è una discesa al 101. Il registro del percorso rimane parziale.
	}

	void Ritorno(AGolaGameMode* GM, AGolaCharacter* P)
	{
		if (!GM->Flags.Contains(TEXT("zero_mira")) || GM->Flags.Contains(TEXT("finale_fatto"))) return;
		GM->EnterCity();
		if (GM->Flags.Contains(TEXT("zero_mira_vinta")))
		{
			GM->FinFase = 6;
			return;
		}
		const FVector Luogo = P->GetActorLocation() + FVector(650, 0, 60);
		FGolaBossDef Duello;
		Duello.Name = TEXT("Mira, le frecce di gesso");
		Duello.EvolvedName = Duello.Name;
		Duello.LairFloor = 0;
		Duello.bMini = false;
		FGolaMobDef& MzMira = Duello.Mob;
		MzMira.Name = TEXT("Mira");
		MzMira.Fam = EGolaFam::Errante;
		MzMira.HP = 220.f;
		MzMira.Speed = 420.f;
		MzMira.Attacks = { FinAtk(EGolaAtk::Proiettile, 38, .95f, 1750, 2.f),
			FinAtk(EGolaAtk::Carica, 28, .8f, 560, 3.2f), FinAtk(EGolaAtk::Normale, 20, .45f, 190, 1.1f) };
		AGolaFoe* MzF = GM->GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), FTransform(Luogo),
			nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn);
		if (!MzF) { GM->Msg(TEXT("Torna all'Argano per ritrovare Mira.")); return; }
		MzF->InitBoss(Duello, FMath::Clamp(GM->DeepestFloor, 1, 100));
		MzF->FinishSpawning(FTransform(Luogo));
		GM->FloorActors.Add(MzF);
		GM->FinDuelloMira = MzF;
		GM->ActiveBoss = MzF;
		GM->BossBarName = MzF->BossName;
		GM->FinFase = 6;
		GM->FinT = 0.f;
		P->IFrames = 4.f;
		GM->ShowArea(TEXT("Mira torna"), TEXT("Le frecce portano ancora il suo segno di gesso."));
	}
}

bool AGolaGameMode::ZeroInvito(const FString& K)
{
	const bool bMzCasa = K == TEXT("fam_neonato");
	if (!bMzCasa && K != TEXT("fam_mamma") && K != TEXT("fam_papa")) return false;
	if (K == TEXT("fam_mamma") && (Flags.Contains(TEXT("fam_morta_mamma")) || Flags.Contains(TEXT("fam_sparita_mamma")))) return false;
	if (K == TEXT("fam_papa") && (Flags.Contains(TEXT("fam_morto_papa")) || Flags.Contains(TEXT("fam_sparito_papa")))) return false;
	if (!GolaFinaleZero::Ammissibile(this, bMzCasa)) return false;
	GolaEpilogo::Dialogo(this, bMzCasa ? TEXT("zero_casa") : K == TEXT("fam_mamma") ? TEXT("zero_mamma") : TEXT("zero_papa"),
		bMzCasa ? TEXT("La culla vuota") : K == TEXT("fam_mamma") ? TEXT("Eva") : TEXT("Isaia"),
		bMzCasa ? TEXT("Ero sceso per la mia famiglia. È rimasta solo la polvere sulle scodelle. Voglio ancora scendere?")
			: TEXT("Non scendere più. Ti prego."),
		bMzCasa ? TEXT("Continua la ricerca") : TEXT("Parliamo ancora"), bMzCasa ? TEXT("Resta a casa") : TEXT("Va bene"));
	return true;
}

void AGolaGameMode::ZeroScegli(int32 Idx)
{
	const FString IdZero = CurDlg.Id;
	DlgNode = -1;
	AGolaCharacter* MzP = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (!MzP || MzP->HP <= 0.f || Idx < 0 || Idx > 1 || Flags.Contains(TEXT("finale_fatto"))) return;
	if (IdZero == TEXT("zero_giudizio"))
	{
		if (FinFase != 6 || !Flags.Contains(TEXT("zero_mira")) || !Flags.Contains(TEXT("zero_mira_vinta"))) return;
		const bool bMzPerdono = Idx == 0;
		GolaFinaleZero::Chiudi(this, bMzPerdono ? TEXT("zero_perdono") : TEXT("zero_lutto"));
		FadeNero(3.f, TEXT("Mira torna"));
		GolaEpilogo::Dialogo(this, TEXT("fin_epilogo"), TEXT("Mira torna"),
			bMzPerdono ? TEXT("La abbracci. Non sopravvivi al suo ultimo colpo. La città la condanna. Sul bordo della Gola si posa una mano enorme. Abel è ancora laggiù.")
				: TEXT("Riporti Mira a casa per il funerale. Chi ti ha chiesto di restare non riesce a perdonarti. Sull'orlo della Gola si posa una mano enorme."),
			TEXT("Chiudi"));
		return;
	}
	const bool bMzCasa = IdZero == TEXT("zero_casa") || IdZero == TEXT("zero_conferma_casa");
	if (!GolaFinaleZero::Ammissibile(this, bMzCasa)) return;
	if (IdZero == TEXT("zero_casa") || IdZero == TEXT("zero_mamma") || IdZero == TEXT("zero_papa"))
	{
		if (Idx == 0)
		{
			if (!bMzCasa) FamTalk(IdZero == TEXT("zero_mamma") ? TEXT("fam_mamma") : TEXT("fam_papa"));
			return;
		}
		GolaEpilogo::Dialogo(this, bMzCasa ? TEXT("zero_conferma_casa") : TEXT("zero_conferma_mira"),
			TEXT("Lasciare la Gola"), TEXT("Se resti, la discesa si fermerà qui e la decisione verrà salvata."),
			TEXT("Torna indietro"), TEXT("Conferma e resta"));
		return;
	}
	if (Idx != 1) return;
	if (IdZero == TEXT("zero_conferma_casa"))
	{
		GolaFinaleZero::Chiudi(this, TEXT("zero_casa_vuota"));
		FadeNero(4.f, TEXT("Passano gli anni. La casa resta vuota."));
		GolaEpilogo::Dialogo(this, TEXT("zero_ascolto"), TEXT("La casa vuota"),
			TEXT("Se stai attraversando un momento difficile, parlane con qualcuno."), TEXT("Chiudi"));
	}
	else if (IdZero == TEXT("zero_conferma_mira"))
	{
		Flags.Add(TEXT("zero_mira"));
		SaveGame(TEXT("zero_mira"));
		FadeNero(3.f, TEXT("Gli anni passano. Una freccia colpisce la porta."));
		GolaFinaleZero::Ritorno(this, MzP);
	}
}
