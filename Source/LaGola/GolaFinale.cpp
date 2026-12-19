// ============================================================================
//  IL FINALE (6 nov 2026, idea di Brendon)
//  Dopo Erebo e Nyx (piano 100) si scende al PIANO 101, il fondo: lì c'è Abel, il fratellino, Signore dello Xilabà.
//  FASE 1 (piano 101): lo scontro con Abel. A un terzo della vita rivela la verità: la parte finale della Gola è un GIGANTE
//    addormentato, e lui lo sta risvegliando per dominare il mondo. Ha infettato tutto il villaggio: sono suoi servi. Abel sale.
//  IL VILLAGGIO: torni a Soglia e tutti, abitanti e NPC, ti attaccano. Devi sconfiggerli tutti.
//    Col karma positivo: tuo padre Isaia si sacrifica per salvare tua madre Eva dalla folla. Provi a salvarlo, ma sono troppi
//    e non fai in tempo. Eva si salva.
//  FASE 2 (fuori): Abel tira fuori il gigante dalla Gola. Scontro a TASTI A TEMPO (quick time event): devi ucciderlo.
//  FASE 3 (fuori, dentro il gigante): gli entri dentro, lo squarci da dentro, gli dai fuoco. Abel esce fuori: lo finisci, e muore.
//  Poi, se Mira è stata pugnalata, muore tra le tue braccia ricordandoti la zuppa.
// ============================================================================
#include "GolaGameMode.h"
#include "GolaCharacter.h"
#include "GolaFoe.h"
#include "GolaAudio.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/PointLight.h"
#include "Components/PointLightComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/CharacterMovementComponent.h"

namespace {
	const FVector GOF(240000.f, 0.f, 0.f);   // il fondo (piano 101)
	const FVector GOG(280000.f, 0.f, 0.f);   // dentro il gigante
	FGolaAttackDef FinAtk(EGolaAtk K, float D, float W, float R, float C) { FGolaAttackDef A; A.Kind = K; A.Damage = D; A.Windup = W; A.Range = R; A.Cooldown = C; return A; }
}

AGolaFoe* AGolaGameMode::FinaleAbel(const FVector& At, bool bUltimo) {
	FGolaBossDef B; B.Name = bUltimo ? TEXT("Abel, l'Ultimo Pugnale") : TEXT("Abel, Signore dello Xilabà"); B.EvolvedName = B.Name; B.LairFloor = 101; B.bMini = false;
	FGolaMobDef& M = B.Mob; M.Name = TEXT("Abel"); M.Fam = EGolaFam::Demone; M.HP = bUltimo ? 6000 : 12000; M.Speed = 520; M.Scale = 1.6f; M.Tint = FLinearColor(0.08f, 0.07f, 0.06f); M.Aura = FLinearColor(0.6f, 0.05f, 0.05f); M.XP = 30000; M.Wits = 3;
	M.Attacks = { FinAtk(EGolaAtk::Normale, 120, 0.35f, 220, 0.6f),      // pugnalate rapide
		FinAtk(EGolaAtk::Proiettile, 140, 0.5f, 1800, 1.4f),             // pugnale d'ossidiana lanciato
		FinAtk(EGolaAtk::Carica, 200, 0.7f, 700, 3.f),                    // scatto dall'ombra
		FinAtk(EGolaAtk::Imparabile, 380, 1.4f, 300, 6.f) };              // il colpo dall'angolo non spazzato
	B.EvolvedAttacks = M.Attacks;
	AGolaFoe* F = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), FTransform(At), nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn); if (!F) return nullptr;
	F->InitBoss(B, 101); F->FinishSpawning(FTransform(At)); FloorActors.Add(F); ActiveBoss = F; BossBarName = F->BossName; FinAbel = F; return F;
}

void AGolaGameMode::EnterFinale() {
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); if (!P) return;
	if (InInterior()) ExitInterior();
	ClearFloor(); CurrentFloor = 101; DeepestFloor = FMath::Max(DeepestFloor, 101);
	InteriorKind = TEXT("finale_fondo"); InteriorReturn = GOF; FinFase = 1; FinT = 0.f; FinPasso = 0;
	auto Add = [&](AActor* X) { if (X) InteriorActors.Add(X); return X; };
	// il fondo: un cerchio di sale bianco, e al centro la culla
	Add(Prop(CylMesh, GOF + FVector(0, 0, -50), FVector(60.f, 60.f, 1.f), FLinearColor(0.85f, 0.83f, 0.78f)));
	for (int32 k = 0; k < 28; k++) { const float A = k / 28.f * 2.f * PI; Add(Prop(CubeMesh, GOF + FVector(FMath::Cos(A) * 2900.f, FMath::Sin(A) * 2900.f, 400), FVector(6.5f, 1.f, 9.f), FLinearColor(0.7f, 0.68f, 0.62f)))->SetActorRotation(FRotator(0, FMath::RadiansToDegrees(A) + 90.f, 0)); }
	// Il volume di collisione resta semplice anche con il modello dettagliato.
    extern UStaticMesh* GolaNuovoModello(const TCHAR*, const TCHAR*);
    const FVector MzBaseCulla = GOF + FVector(0, 600, 0);
    AActor* MzBloccoCulla = Add(Prop(CubeMesh, MzBaseCulla + FVector(0,0,25), FVector(.9,.6,.5), FLinearColor(.42f,.28f,.16f)));
    if (UStaticMesh* MzCulla = GolaNuovoModello(TEXT("Oggetti"), TEXT("CullaCenere")))
    {
        const FBox MzLimiti = MzCulla->GetBoundingBox();
        const FVector MzMisure = MzLimiti.GetSize();
        if (MzMisure.Z > 0.01 && MzMisure.X > 0.01 && MzMisure.Y > 0.01)
        {
            const double MzScala = 50.0 / MzMisure.Z;
            const bool bMzRuota = MzMisure.Y > MzMisure.X;
            const FRotator MzRotazione(0, bMzRuota ? 90 : 0, 0);
            const FVector MzCentro(MzLimiti.GetCenter().X, MzLimiti.GetCenter().Y, MzLimiti.Min.Z);
            const FVector MzOrigine = MzBaseCulla - MzRotazione.RotateVector(MzCentro * MzScala);
            if (AActor* MzVista = Add(Prop(MzCulla, MzOrigine, FVector(MzScala), FLinearColor(1,1,1,0), false)))
            {
                MzVista->SetActorRotation(MzRotazione);
                if (MzBloccoCulla) MzBloccoCulla->SetActorHiddenInGame(true);
                UE_LOG(LogTemp, Log, TEXT("[FINALE] CullaCenere altezza=50 cm"));
            }
        }
    }
	if (APointLight* L = GetWorld()->SpawnActor<APointLight>(GOF + FVector(0, 0, 900), FRotator::ZeroRotator)) { L->PointLightComponent->SetIntensity(9000.f); L->PointLightComponent->SetAttenuationRadius(5000.f); L->PointLightComponent->SetLightColor(FLinearColor(1.f, 0.85f, 0.75f)); Add(L); }
	bFinMira = !Flags.Contains(TEXT("mira_morta"));   // Mira è qui: Abel l'ha portata giù con sé
	if (bFinMira) FinMiraA = Add(Prop(CylMesh, GOF + FVector(300, 450, 30), FVector(0.5f, 1.6f, 0.4f), FLinearColor(0.55f, 0.3f, 0.3f), false));   // Mira a terra
	P->SetActorLocation(GOF + FVector(0, -1600, 120));
	ShowArea(TEXT("PIANO 101 — IL FONDO"), TEXT("sale bianco, una culla vuota, e tuo fratello"));
	Msg(TEXT("In fondo alla Gola non c'è il Cuore del Patto. C'è una culla. E in piedi accanto alla culla, alto come un uomo, c'è Abel."));
	if (bFinMira) { Flags.Add(TEXT("mira_pugnalata")); Msg(TEXT("Mira è lì. Ti vede, prova a chiamarti. Abel le si avvicina senza fretta e la pugnala, una volta, sotto le costole. «Lei voleva la zuppa. Io volevo il mondo.»")); }
	FinaleAbel(GOF + FVector(0, 300, 160), false);
	SaveGame(TEXT("finale"));
}

void AGolaGameMode::FinaleTick(float Dt, AGolaCharacter* P) {
	if (FinFase <= 0 || !P) return;
	FinT += Dt;
	switch (FinFase) {
	case 1: {   // FASE 1: Abel al piano 101. A un terzo della vita, la verità
		AGolaFoe* A = FinAbel.Get();
		if (FinPasso == 0 && (!A || A->bDead || A->HP < A->MaxHP * 0.34f)) { FinPasso = 1; FinT = 0.f; P->IFrames = 6.f;
			Msg(TEXT("Abel ride. «Credevi che la Gola fosse un pozzo? È una bocca. Io sono sceso per svegliare chi ce l'ha.»"));
			Msg(TEXT("Il sale sotto i tuoi piedi respira. Sotto il fondo c'è una spalla, poi una costola grande come una strada: la parte finale della Gola è un GIGANTE."));
			Msg(TEXT("«Il villaggio è già mio. Li ho toccati uno a uno, negli angoli che nessuno spazza. Vai a casa, fratello. Ti stanno aspettando.»")); }
		if (FinPasso == 1 && FinT > 6.f) {   // Abel sale nel buio; tu torni a Soglia, e Soglia è sua
			if (A) A->Destroy(); FinAbel = nullptr; ActiveBoss = nullptr; BossBarName.Empty();
			ExitInterior(); EnterCity(); FinFase = 2; FinT = 0.f; FinPasso = 0; FinUccisi = 0; FinServi.Empty();
			FinServiTot = 0; for (const FGolaCrowdAgent& Ag : Crowd) if (!Ag.bDead) FinServiTot++;
			for (FGolaCrowdAgent& Ag : Crowd) { Ag.bInside = true; if (CrowdPool.IsValidIndex(Ag.Body)) { if (AActor* X = CrowdPool[Ag.Body].A.Get()) X->SetActorHiddenInGame(true); CrowdPool[Ag.Body].Agent = -1; } Ag.Body = -1; }   // nessuno vive più la sua vita
			ShowArea(TEXT("SOGLIA — I SERVI DI ABEL"), TEXT("tutto il villaggio ti attacca: sconfiggili tutti"));
			Msg(FString::Printf(TEXT("Soglia è in silenzio. Poi le porte si aprono tutte insieme. Hanno gli occhi neri, tutti: il fornaio, le guardie, le lavandaie, il vecchio Tobia. Sono %d."), FinServiTot)); }
		break; }
	case 2: {   // IL VILLAGGIO: arrivano a ondate, fino all'ultimo
		int32 Vivi = 0; for (int32 i = FinServi.Num() - 1; i >= 0; i--) { AGolaFoe* F = FinServi[i].Get(); if (!F || F->bDead) { FinServi.RemoveAt(i); FinUccisi++; continue; } Vivi++; }
		const int32 Restano = FMath::Max(0, FinServiTot - FinUccisi);
		FinOndaT -= Dt;
		if (FinOndaT <= 0.f && Vivi < 14 && Restano - Vivi > 0) { FinOndaT = 1.5f;
			const int32 N = FMath::Min(4, Restano - Vivi);
			for (int32 k = 0; k < N; k++) { const FVector At = P->GetActorLocation() + FRotator(0, FMath::FRandRange(0.f, 360.f), 0).Vector() * FMath::FRandRange(1300.f, 2000.f) + FVector(0, 0, 120);
				FGolaMobDef G; G.Name = TEXT("Servo di Abel"); G.Fam = EGolaFam::Errante; G.HP = 70; G.Speed = 360; G.Scale = 1.f; G.Tint = FLinearColor(0.2f, 0.2f, 0.22f); G.XP = 4;
				G.Attacks = { FinAtk(EGolaAtk::Normale, 9, 0.45f, 130, 1.f) };
				AGolaFoe* F = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), FTransform(At), nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn); if (!F) continue;
				F->Init(G, 101, false); F->bHostile = true; F->Aware = EGolaAware::Allerta; F->FinishSpawning(FTransform(At)); FloorActors.Add(F); FinServi.Add(F); } }
		// col karma positivo: Isaia si sacrifica per Eva. Provi a salvarlo, ma sono troppi
		if (World.Onore >= 0.f && !Flags.Contains(TEXT("isaia_sacrificio")) && FinUccisi >= FinServiTot / 3) {
			if (FinPasso == 0) { FinPasso = 1; FinT = 0.f; FinIsaiaPos = CityPlace(TEXT("casa_mia"));
				Msg(TEXT("Un urlo dalla casa: è Eva. La folla le è addosso. Isaia le si para davanti con un attizzatoio: «Corri, Eva! CORRI!» Raggiungili!"));
				for (int32 k = 0; k < 10; k++) { const FVector At = FinIsaiaPos + FRotator(0, k * 36.f, 0).Vector() * 500.f + FVector(0, 0, 120);   // troppa gente tra te e loro
					FGolaMobDef G; G.Name = TEXT("Servo di Abel"); G.Fam = EGolaFam::Errante; G.HP = 70; G.Speed = 360; G.Scale = 1.f; G.Tint = FLinearColor(0.2f, 0.2f, 0.22f); G.XP = 4; G.Attacks = { FinAtk(EGolaAtk::Normale, 9, 0.45f, 130, 1.f) };
					AGolaFoe* F = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), FTransform(At), nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn); if (!F) continue;
					F->Init(G, 101, false); F->bHostile = true; F->Aware = EGolaAware::Allerta; F->FinishSpawning(FTransform(At)); FloorActors.Add(F); FinServi.Add(F); FinServiTot++; } }
			if (FinPasso == 1 && (FinT > 14.f || FVector::Dist2D(P->GetActorLocation(), FinIsaiaPos) < 500.f)) {   // non fai in tempo: quando arrivi, è già finita
				FinPasso = 2; Flags.Add(TEXT("isaia_sacrificio")); Flags.Add(TEXT("eva_salva")); Flags.Add(TEXT("fam_morto_papa"));
				Msg(TEXT("Arrivi tardi. Erano troppi. Isaia è a terra sulla soglia di casa, l'attizzatoio ancora in mano. Ha tenuto la porta il tempo che serviva: Eva è scappata dal retro, verso la chiesa."));
				Msg(TEXT("Sul suo viso non c'è paura. C'è una specie di sollievo. Come uno che finalmente ha fatto la cosa giusta.")); } }
		// col karma negativo nessuno si para davanti a nessuno: anche loro sono di Abel
		if (World.Onore < 0.f && !Flags.Contains(TEXT("fam_servi")) && FinUccisi >= FinServiTot / 3) { Flags.Add(TEXT("fam_servi")); Flags.Add(TEXT("fam_morto_papa"));
			Msg(TEXT("Tra la folla riconosci due facce. Isaia ed Eva camminano tenendosi per mano, gli occhi bianchi di sale. Non ti chiamano. Ti vengono incontro come tutti gli altri."));
			Msg(TEXT("Non c'è niente da salvare. Li abbatti come gli altri, e la folla si richiude sopra di loro.")); }
		if (FinUccisi % 25 == 0 && FinUccisi > 0 && FinUccisi != FinUltimoAvviso) { FinUltimoAvviso = FinUccisi; Msg(FString::Printf(TEXT("Servi di Abel rimasti: %d"), Restano)); }
		if (Restano <= 0) {   // il villaggio è caduto: dalla Gola sale il gigante
			FinFase = 3; FinT = 0.f; FinPasso = 0; QteOk = 0;
			for (FGolaCrowdAgent& Ag : Crowd) Ag.bDead = true;
			ShowArea(TEXT("IL GIGANTE DELLA GOLA"), TEXT("Abel lo tira fuori dal pozzo"));
			Msg(TEXT("Il silenzio dura un respiro. Poi la terra trema fino alle mura. Nel cuore di Soglia, dalla Gola emerge una testa grande come il castello. Il gigante si aggrappa all'orlo, allunga un braccio e appoggia la mano sulle case, che si piegano come grano. Sulla sua spalla c'è Abel."));
			// Il gigante emerge dalla voragine al centro di Soglia.
			const FVector Gb = GolaVoragine + FVector(0, 0, -15000);
			FinGigante.Empty(); FinGiganteOff.Empty();
			auto Pezzo = [&](UStaticMesh* M, const FVector& Off, const FVector& S, FLinearColor C, const FRotator& Rr) { if (AActor* X = Prop(M, Gb + Off, S, C, false)) { X->SetActorRotation(Rr); FinGigante.Add(X); FinGiganteOff.Add(Off); } };
			const FLinearColor Sale(0.78f, 0.76f, 0.7f), Carne(0.45f, 0.3f, 0.28f);
			Pezzo(CylMesh, FVector(0, 0, 4000), FVector(55.f, 45.f, 90.f), Sale, FRotator::ZeroRotator);               // il busto (90 m)
			Pezzo(SphereMesh, FVector(0, -800, 10500), FVector(40.f, 36.f, 38.f), Carne, FRotator::ZeroRotator);       // la testa
			Pezzo(SphereMesh, FVector(-1400, -2600, 11000), FVector(5.f, 5.f, 5.f), FLinearColor(0.9f, 0.1f, 0.05f), FRotator::ZeroRotator);   // gli occhi rossi
			Pezzo(SphereMesh, FVector(1400, -2600, 11000), FVector(5.f, 5.f, 5.f), FLinearColor(0.9f, 0.1f, 0.05f), FRotator::ZeroRotator);
			Pezzo(CylMesh, FVector(-4200, 0, 6500), FVector(16.f, 16.f, 70.f), Sale, FRotator(0, 0, 15.f));          // il braccio sinistro, aggrappato all'orlo
			Pezzo(CylMesh, FVector(3000, -8000, 5500), FVector(15.f, 15.f, 110.f), Sale, FRotator(-62.f, 90.f, 0));   // il braccio destro, allungato verso Soglia
			Pezzo(SphereMesh, FVector(3000, -16500, 1200), FVector(22.f, 26.f, 10.f), Carne, FRotator::ZeroRotator);  // la mano, appoggiata oltre le mura
		}
		break; }
	case 3: {   // FASE 2: il gigante esce dalla Gola. Tasti a tempo
		const float Su = FMath::Clamp(FinT / 8.f, 0.f, 1.f); const float Z = -15000.f + 15000.f * FMath::InterpEaseOut(0.f, 1.f, Su, 2.f) + (QteOk >= QteN ? -15000.f * FMath::Clamp((FinT - FinCadeT) / 5.f, 0.f, 1.f) : 0.f);
		for (int32 i = 0; i < FinGigante.Num(); i++) if (AActor* X = FinGigante[i].Get()) X->SetActorLocation(GolaVoragine + FVector(0, 0, Z) + FinGiganteOff[i]);
		if (FinT < 8.5f) break;
		if (QteOk >= QteN) { if (FinT - FinCadeT > 5.5f) {   // è caduto: gli entri dentro
				for (auto& W : FinGigante) if (AActor* X = W.Get()) X->Destroy(); FinGigante.Empty(); FinaleDentro(P); } break; }
		if (QteKind < 0) { QteKind = FMath::RandRange(0, 2); QteMax = FMath::Lerp(1.9f, 1.1f, QteOk / (float)FMath::Max(1, QteN - 1)); QteT = QteMax;
			static const TCHAR* Cosa[] = { TEXT("La mano del gigante cala sulla piazza."), TEXT("Il gigante spalanca la bocca: dentro c'è la Gola."), TEXT("Abel lancia pugnali dalla spalla."), TEXT("Il gigante ti afferra per una gamba."), TEXT("Una costola si stacca e cade."), TEXT("Ti arrampichi sul braccio, verso la gola."), TEXT("L'occhio rosso è a un passo.") };
			Msg(Cosa[QteOk % UE_ARRAY_COUNT(Cosa)]); }
		QteT -= Dt;
		if (QteT <= 0.f) { QteKind = -1; P->HP = FMath::Max(1.f, P->HP - P->MaxHP * 0.12f); P->Kick(18.f, 0.25f); Msg(TEXT("Troppo lento: il colpo ti prende in pieno.")); }
		break; }
	case 4: {   // FASE 3: dentro il gigante. Squarcia, poi fuoco
		if (FinPasso == 1 && FinT > 3.f) { FinPasso = 2; FinaleAbel(GOG + FVector(0, 900, 160), true);
			Msg(TEXT("Il gigante brucia da dentro. La carne si apre e Abel esce dal fuoco, nero, con il pugnale fuso alla mano. «Era mio. Era MIO.»")); }
		if (FinPasso == 2) if (AGolaFoe* A = FinAbel.Get()) if (A->bDead) { FinPasso = 3; FinFase = 5; FinT = 0.f; FinaleFine(P); }
		break; }
	default: break;
	}
}

void AGolaGameMode::QtePremi(int32 K, AGolaCharacter* P) {
	if (QteKind < 0 || !P) return;
	if (K == QteKind) { QteOk++; QteKind = -1; P->Kick(10.f, 0.12f); GolaSfx2D(this, TEXT("Colpo_Carne"), 0.9f, 0.6f);
		if (QteOk >= QteN) { FinCadeT = FinT; Msg(TEXT("Affondi la lama nell'occhio rosso fino all'elsa. Il gigante urla, e l'urlo è la Gola. Poi cade all'indietro, nel pozzo da cui è uscito, e la sua bocca resta aperta.")); }
		else Msg(FString::Printf(TEXT("Fatto! (%d/%d)"), QteOk, QteN)); }
	else { QteKind = -1; P->HP = FMath::Max(1.f, P->HP - P->MaxHP * 0.12f); P->Kick(18.f, 0.25f); Msg(TEXT("Sbagliato: il gigante ti scaraventa via.")); }
}

void AGolaGameMode::FinaleDentro(AGolaCharacter* P) {
	if (!P) return;
	InteriorKind = TEXT("finale_gigante"); InteriorReturn = GOG; FinFase = 4; FinT = 0.f; FinPasso = 0; FinSquarci = 0;
	auto Add = [&](AActor* X) { if (X) InteriorActors.Add(X); return X; };
	const FLinearColor Carne(0.42f, 0.16f, 0.14f), Vena(0.55f, 0.08f, 0.1f);
	Add(Prop(CylMesh, GOG + FVector(0, 0, -50), FVector(40.f, 40.f, 1.f), Carne));
	for (int32 k = 0; k < 16; k++) { const float A = k / 16.f * 2.f * PI; Add(Prop(CylMesh, GOG + FVector(FMath::Cos(A) * 1900.f, FMath::Sin(A) * 1900.f, 600), FVector(2.4f, 2.4f, 12.f), FLinearColor(0.85f, 0.8f, 0.7f)))->SetActorRotation(FRotator(0, 0, 25.f)); }   // le costole
	for (int32 v = 0; v < 3; v++) { const float A = v / 3.f * 2.f * PI + 0.5f; const FVector Vp = GOG + FVector(FMath::Cos(A) * 1300.f, FMath::Sin(A) * 1300.f, 120);
		AActor* X = Add(Prop(CylMesh, Vp, FVector(1.f, 1.f, 3.f), Vena)); if (X) Interactables.Add({X, TEXT("fin_squarcia"), TEXT("Squarcia la vena del gigante")}); }
	AActor* Cuore = Add(Prop(SphereMesh, GOG + FVector(0, 900, 200), FVector(4.f, 4.f, 4.f), FLinearColor(0.7f, 0.12f, 0.1f))); if (Cuore) Interactables.Add({Cuore, TEXT("fin_fuoco"), TEXT("Dai fuoco al cuore del gigante (prima squarcia le vene)")});
	if (APointLight* L = GetWorld()->SpawnActor<APointLight>(GOG + FVector(0, 0, 700), FRotator::ZeroRotator)) { L->PointLightComponent->SetIntensity(5000.f); L->PointLightComponent->SetAttenuationRadius(3000.f); L->PointLightComponent->SetLightColor(FLinearColor(1.f, 0.4f, 0.3f)); Add(L); }
	P->SetActorLocation(GOG + FVector(0, -1200, 120)); P->HP = FMath::Max(P->HP, P->MaxHP * 0.5f);
	ShowArea(TEXT("DENTRO IL GIGANTE"), TEXT("squarcialo da dentro, poi dagli fuoco"));
	Msg(TEXT("Scivoli giù per la sua gola. Dentro è caldo, e batte. Tre vene grosse come tronchi portano il sangue al cuore."));
}

bool AGolaGameMode::FinaleInteract(const FString& K, AGolaCharacter* P) {
	if (FinFase != 4 || !P) return false;
	if (K == TEXT("fin_squarcia")) { for (int32 i = Interactables.Num() - 1; i >= 0; i--) if (Interactables[i].Kind == K && Interactables[i].Actor && FVector::DistSquared2D(Interactables[i].Actor->GetActorLocation(), P->GetActorLocation()) < 400.f * 400.f) {
			SpawnVFX(TEXT("Sangue"), Interactables[i].Actor->GetActorLocation(), FRotator::ZeroRotator, 1.f, 3.f, 1.f); Interactables[i].Actor->SetActorHiddenInGame(true); Interactables.RemoveAt(i); FinSquarci++;
			Msg(FinSquarci < 3 ? FString::Printf(TEXT("Squarci la vena: il gigante sussulta. (%d/3)"), FinSquarci) : FString(TEXT("Anche l'ultima vena è aperta. Il cuore batte a vuoto. Ora il fuoco."))); return true; }
		return true; }
	if (K == TEXT("fin_fuoco")) {
		if (FinSquarci < 3) { Msg(TEXT("Il cuore è troppo pieno di sangue per bruciare. Squarcia prima le vene.")); return true; }
		if (FinPasso >= 1) return true; FinPasso = 1; FinT = 0.f;
		for (int32 k = 0; k < 8; k++) SpawnVFX(TEXT("Colonna_Fuoco"), GOG + FRotator(0, k * 45.f, 0).Vector() * FMath::FRandRange(300.f, 1500.f), FRotator::ZeroRotator, 0.8f, 2.f, 12.f);
		GolaSfx2D(this, TEXT("Esplosione"), 1.f, 0.6f); Msg(TEXT("Dai fuoco al cuore del gigante. Brucia come una lanterna enorme, e tutto il gigante si accende da dentro."));
		return true; }
	return false;
}

void AGolaGameMode::FinaleFine(AGolaCharacter* P) {
	Flags.Add(TEXT("finale_fatto")); ActiveBoss = nullptr; BossBarName.Empty();
	Msg(TEXT("Abel cade in ginocchio. Per un momento ha di nuovo la faccia di un neonato, e ti guarda come ti guardava dalla culla. Poi si sbriciola in sale nero. Il gigante smette di bruciare."));
	if (Flags.Contains(TEXT("mira_pugnalata"))) {
		Msg(TEXT("Torni giù a prendere Mira. La sollevi. Pesa niente. Le dici che andrà tutto bene."));
		Msg(TEXT("Mira: «Quindi... quando torniamo a casa... la finiamo, la zuppa? Me l'avevi promesso. Tutte le volte dicevi la prossima volta...»"));
		Msg(TEXT("Le dici di sì. Lei sorride, e chiude gli occhi. Muore mentre la porti in braccio.")); }
	if (Flags.Contains(TEXT("fam_servi"))) Msg(TEXT("Davanti a casa tua la porta è aperta. Dentro, sul tavolo, due scodelle di zuppa fredda. Non c'è più nessuno ad aspettarti."));
	if (Flags.Contains(TEXT("eva_salva"))) Msg(TEXT("Sui gradini della Chiesa c'è Eva. Ti aspetta. È l'unica cosa rimasta di casa."));
	ShowArea(TEXT("FINE"), Flags.Contains(TEXT("eva_salva")) ? TEXT("la Gola è chiusa. Eva è viva.") : TEXT("la Gola è chiusa."));
	SaveGame(TEXT("finale_fatto"));
}
