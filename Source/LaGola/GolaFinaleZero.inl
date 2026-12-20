// Incluso soltanto in GolaFinale.cpp. Nessun gesto o suono nella casa vuota.
#include "Engine/World.h"
#include "GameFramework/Controller.h"
#include "Components/PrimitiveComponent.h"

extern float GolaTerrenoAltezza(float X, float Y);
extern bool GolaCasaLibera(const FVector& P, float Yaw, float Larg, float Prof, float Margine);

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

	// La piazza ha un ripiano davanti alla chiesa. Escludi case, falò e arredi
	// lungo l'intero tragitto, anche quando il navigatore si sta ricostruendo.
	bool Piazza(AGolaCharacter* P, FVector& Giocatore, FVector& Luogo)
	{
		UWorld* MzMondo = P->GetWorld();
		const AGolaFoe* MzModello = GetDefault<AGolaFoe>();
		const float MzHp = P->GetSimpleCollisionHalfHeight();
		const float MzHm = MzModello->GetSimpleCollisionHalfHeight();
		const float MzH = FMath::Max(MzHp, MzHm);
		const float MzR = FMath::Max(P->GetSimpleCollisionRadius(), MzModello->GetSimpleCollisionRadius()) + 8.f;
		const FCollisionShape MzCorpo = FCollisionShape::MakeCapsule(MzR, FMath::Max(MzR, MzH));
		FCollisionQueryParams MzQ;
		MzQ.AddIgnoredActor(P);
		// In centimetri, tratti ai lati del falò e due passaggi longitudinali.
		const FVector MzCentri[] = { {0,-150,0}, {0,-40,0}, {0,70,0}, {0,-770,0}, {0,-890,0},
			{265,-380,0}, {-245,-380,0} };
		for (const FVector& MzCentro : MzCentri)
		{
			const bool bMzVerticale = MzCentro.X != 0.;
			const FVector MzDir = bMzVerticale ? FVector::RightVector : FVector::ForwardVector;
			if (!GolaCasaLibera(MzCentro, bMzVerticale ? 90.f : 0.f, 640.f, 0.f, MzR + 25.f)) continue;
			FVector MzPrimo = FVector::ZeroVector, MzUltimo = FVector::ZeroVector;
			bool bMzLibero = true;
			for (int32 MzI = -8; MzI <= 8; ++MzI)
			{
				FVector MzPunto = MzCentro + MzDir * (40.f * MzI);
				MzPunto.Z = GolaTerrenoAltezza(MzPunto.X, MzPunto.Y);
				FHitResult MzHit;
				if (!MzMondo->LineTraceSingleByChannel(MzHit, MzPunto + FVector(0,0,240), MzPunto - FVector(0,0,60), ECC_Pawn, MzQ) ||
					MzHit.bStartPenetrating || !P->GetCharacterMovement()->IsWalkable(MzHit) ||
					!MzHit.GetComponent() || MzHit.GetComponent()->GetCollisionObjectType() != ECC_WorldStatic ||
					FMath::Abs(MzHit.ImpactPoint.Z - MzPunto.Z) > 20. ||
					(MzI > -8 && FMath::Abs(MzHit.ImpactPoint.Z - MzUltimo.Z) > 10.))
				{
					bMzLibero = false;
					break;
				}
				MzUltimo = MzHit.ImpactPoint;
				if (MzI == -8) MzPrimo = MzUltimo;
			}
			if (!bMzLibero) continue;
			const FVector MzAlza(0, 0, MzH + 6.f);
			const FVector MzOcchi(0, 0, 135.f);
			if (MzMondo->OverlapBlockingTestByChannel(MzPrimo + MzAlza, FQuat::Identity, ECC_Pawn, MzCorpo, MzQ) ||
				MzMondo->OverlapBlockingTestByChannel(MzUltimo + MzAlza, FQuat::Identity, ECC_Pawn, MzCorpo, MzQ) ||
				MzMondo->SweepTestByChannel(MzPrimo + MzAlza, MzUltimo + MzAlza, FQuat::Identity, ECC_Pawn, MzCorpo, MzQ) ||
				MzMondo->LineTraceTestByChannel(MzPrimo + MzOcchi, MzUltimo + MzOcchi, ECC_Visibility, MzQ)) continue;
			Giocatore = MzPrimo + FVector(0, 0, MzHp + 6.f);
			Luogo = MzUltimo + FVector(0, 0, MzHm + 6.f);
			return true;
		}
		return false;
	}

	void Ritorno(AGolaGameMode* GM, AGolaCharacter* P)
	{
		if (!GM->Flags.Contains(TEXT("zero_mira")) || GM->Flags.Contains(TEXT("finale_fatto"))) return;
		GM->EnterCity();
		GM->FinFase = 6;
		GM->FinPasso = 1;
		GM->FinT = 0.f;
		GM->AreaT = 0.f;
		P->IFrames = FMath::Max(P->IFrames, 2.f);
	}

	void Riprova(AGolaGameMode* GM)
	{
		UE_LOG(LogTemp, Warning, TEXT("[MIRA] duello non avviato, ripresa all'Argano"));
		if (AGolaFoe* MzResiduo = GM->FinDuelloMira.Get())
		{
			GM->FloorActors.Remove(MzResiduo);
			MzResiduo->Destroy();
		}
		GM->FinaleChiudi();
		GM->Msg(TEXT("La piazza è ingombra. Torna all'Argano per ritrovare Mira."));
	}

	// All'inizio di FinaleTick, prima del controllo del duello senza attore.
	// 1 attende il ritorno della luce, 2 attende la risposta, 0 lascia il duello al gioco.
	bool PrimaDelDuello(AGolaGameMode* GM, AGolaCharacter* P, float Dt)
	{
		if (GM->FinFase != 6 || GM->FinPasso == 0) return false;
		if (!IsValid(P) || P->HP <= 0.f || P->DeathFx > 0.f || GM->bPaused || GM->MenuKind != 0 ||
			P->UIState != 3 || P->bSkillsOpen) return true;
		P->IFrames = FMath::Max(P->IFrames, 1.f);
		if (GM->FadeNeroT > 0.f) return true;
		GM->FinT = FMath::Min(2.f, GM->FinT + FMath::Clamp(Dt, 0.f, 0.1f));
		if (GM->FinPasso == 2)
		{
			const AGolaFoe* MzPresente = GM->FinDuelloMira.Get();
			if (!MzPresente || MzPresente->bDead) { Riprova(GM); return true; }
			if (!GM->InDialogue())
			{
				GM->FinT = 0.f;
				GolaEpilogo::Dialogo(GM, TEXT("zero_mira_ritorno"), TEXT("Mira"),
					TEXT("Un uomo della setta mi ha cresciuta. Ogni giorno mi ripeteva che non mi hai mai cercata."),
					TEXT("Mira…"));
			}
			return true;
		}
		// Anche Continua ha un suo schiarimento nel HUD (0,7 al secondo).
		if (GM->FinT < 1.5f || GM->InDialogue()) return true;
		if (GM->Flags.Contains(TEXT("zero_mira_vinta")))
		{
			GM->FinPasso = 0;
			return false;
		}
		FVector MzInizio, Luogo;
		if (GM->CurrentFloor != 0 || GM->InInterior() || !Piazza(P, MzInizio, Luogo))
		{
			Riprova(GM);
			return true;
		}
		if (P->bMounted) P->ToggleMount();
		const FRotator MzVerso = (Luogo - MzInizio).GetSafeNormal2D().Rotation();
		const FTransform MzPosa(FRotator(0.f, MzVerso.Yaw + 180.f, 0.f), Luogo);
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
		AGolaFoe* MzF = GM->GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), MzPosa,
			nullptr, nullptr, ESpawnActorCollisionHandlingMethod::DontSpawnIfColliding);
		if (!MzF) { Riprova(GM); return true; }
		MzF->InitBoss(Duello, FMath::Clamp(GM->DeepestFloor, 1, 100));
		MzF->bHostile = false;
		MzF->FinishSpawning(MzPosa);
		if (!IsValid(MzF) || !MzF->GetActorLocation().Equals(Luogo, 1.f) ||
			!P->SetActorLocationAndRotation(MzInizio, MzVerso, false, nullptr, ETeleportType::TeleportPhysics))
		{
			if (IsValid(MzF)) MzF->Destroy();
			Riprova(GM);
			return true;
		}
		if (!GolaMiraArco(MzF)) UE_LOG(LogTemp, Warning, TEXT("[MIRA_ARCO] KO presa o modello"));
		P->GetCharacterMovement()->StopMovementImmediately();
		if (AController* MzControllo = P->GetController())
			MzControllo->SetControlRotation(FRotator(-6.f, MzVerso.Yaw, 0.f));
		P->LockTarget.Reset();
		MzF->SetActorTickEnabled(false);
		MzF->bInEvoluzione = true; // stessa protezione dai colpi delle scene dei padroni
		GM->FloorActors.Add(MzF);
		GM->FinDuelloMira = MzF;
		GM->FinPasso = 2;
		GM->FinT = 0.f;
		UE_LOG(LogTemp, Display, TEXT("[MIRA] piazza %s -> %s"), *MzInizio.ToCompactString(), *Luogo.ToCompactString());
		return true;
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
	if (IdZero == TEXT("zero_mira_ritorno"))
	{
		if (Idx != 0 || FinFase != 6 || FinPasso != 2 || FinT < 0.5f || FadeNeroT > 0.f || bPaused ||
			!Flags.Contains(TEXT("zero_mira")) || Flags.Contains(TEXT("zero_mira_vinta")) || Flags.Contains(TEXT("finale_fatto"))) return;
		AGolaCharacter* MzDiscensore = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0));
		AGolaFoe* MzRitorno = FinDuelloMira.Get();
		if (!MzDiscensore || MzDiscensore->HP <= 0.f || !MzRitorno || MzRitorno->bDead) return;
		DlgNode = -1;
		FinPasso = 0;
		FinT = 0.f;
		MzDiscensore->IFrames = FMath::Max(MzDiscensore->IFrames, 4.f);
		MzRitorno->bInEvoluzione = false;
		MzRitorno->bHostile = true;
		MzRitorno->Freeze(1.f);
		MzRitorno->SetActorTickEnabled(true);
		UE_LOG(LogTemp, Display, TEXT("[MIRA] risposta ricevuta, duello iniziato"));
		ActiveBoss = MzRitorno;
		BossBarName = MzRitorno->BossName;
		ShowArea(TEXT("Mira torna"), TEXT("Le frecce portano ancora il suo segno di gesso."));
		return;
	}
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
