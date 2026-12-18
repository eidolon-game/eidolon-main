// ARENA DEI PADRONI (27 nov) — Brendon: "concentrati totalmente sul combat system: nel menu di prova un accesso alla stanza del boss,
// con una cinematica d'ingresso (per ora ipersemplice), e fammi combattere coi boss partendo dal primo e proseguendo coi successivi".
// F10 → "Arena dei padroni": scendi al piano del padrone (il suo bioma), il piano viene ripulito dagli altri mostri, il padrone nasce
// davanti a te, cinematica di 4,5 s (camera bassa che gli gira attorno, ruggito, nome), poi si combatte. Battuto lui, dopo 5 s si passa
// al successivo (ordine del piano). Se muori, lo stesso padrone ricomincia. Modulo a parte, senza campi negli header.
#include "CoreMinimal.h"
#include "GolaGameMode.h"
#include "GolaCharacter.h"
#include "GolaFoe.h"
#include "GolaAudio.h"
#include "Kismet/GameplayStatics.h"
#include "EngineUtils.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Misc/App.h"

namespace {
	int32 GaFase = 0;            // 0 spenta, 1 attesa del piano, 2 cinematica, 3 combattimento, 4 vittoria (attesa del prossimo), 5 sconfitta
	int32 GaIdx = 0;             // posizione nell'elenco ordinato
	int32 GaPianoAtteso = -1;
	float GaT = 0.f;
	TWeakObjectPtr<AGolaFoe> GaBoss;
	TWeakObjectPtr<ACameraActor> GaCam;
	TArray<int32> GaOrdine;      // indici in GM->Bosses, ordinati per piano della tana
}

static void GaPreparaOrdine(AGolaGameMode* GM) {
	GaOrdine.Reset(); for (int32 i = 0; i < GM->Bosses.Num(); i++) GaOrdine.Add(i);
	GaOrdine.Sort([GM](int32 A, int32 B) { return GM->Bosses[A].LairFloor < GM->Bosses[B].LairFloor; });
}
int32 GolaArenaNumero(AGolaGameMode* GM) { if (GaOrdine.Num() != GM->Bosses.Num()) GaPreparaOrdine(GM); return GaOrdine.Num(); }
FString GolaArenaNome(AGolaGameMode* GM, int32 I) {
	if (GolaArenaNumero(GM) == 0) return TEXT("(nessuno)"); I = (I % GaOrdine.Num() + GaOrdine.Num()) % GaOrdine.Num();
	const FGolaBossDef& D = GM->Bosses[GaOrdine[I]]; return FString::Printf(TEXT("%d. %s (piano %d)"), I + 1, *D.Name, D.LairFloor); }
bool GolaArenaAttiva() { return GaFase > 0; }
bool GolaArenaCinematica() { return GaFase == 1 || GaFase == 2; }   /* (29 nov) niente mosse dei padroni durante la presentazione */
int32 GolaArenaFase() { return GaFase; }

void GolaArenaAvvia(AGolaGameMode* GM, int32 I) {
	if (!GM || GolaArenaNumero(GM) == 0) return;
	GaIdx = (I % GaOrdine.Num() + GaOrdine.Num()) % GaOrdine.Num(); const FGolaBossDef& D = GM->Bosses[GaOrdine[GaIdx]];
	GaPianoAtteso = FMath::Clamp(D.LairFloor, 1, 100); GaFase = 1; GaT = 0.f; GaBoss = nullptr;
	UE_LOG(LogTemp, Warning, TEXT("[ARENA] padrone %d/%d: %s, piano %d"), GaIdx + 1, GaOrdine.Num(), *D.Name, GaPianoAtteso);
	GM->EnterFloor(GaPianoAtteso);
}
void GolaArenaFerma() { GaFase = 0; GaBoss = nullptr; if (ACameraActor* C = GaCam.Get()) C->Destroy(); GaCam = nullptr; }

static void GaInput(APlayerController* PC, bool bBlocca) { if (!PC) return; PC->SetIgnoreMoveInput(bBlocca); PC->SetIgnoreLookInput(bBlocca); }

static AGolaFoe* GaFaiNascere(AGolaGameMode* GM, AGolaCharacter* P) {
	// pulizia: via tutti gli altri mostri del piano (anche il padrone che vaga), così è un duello
	for (TActorIterator<AGolaFoe> It(P->GetWorld()); It; ++It) if (!It->bDead) It->Destroy();
	GM->ActiveBoss = nullptr;
	/* (28 nov) STANZA DEL PADRONE sempre uguale (GolaStanzaBoss.cpp): entri dal varco a sud, lui ti aspetta oltre il cerchio del duello */
	const FGolaBossDef& D = GM->Bosses[GaOrdine[GaIdx]];
	extern FVector GolaStanzaBoss(AGolaGameMode*, const FString&, int32); const FVector MzC = GolaStanzaBoss(GM, D.Name, D.LairFloor);
	P->SetActorLocation(MzC + FVector(0.f, -1550.f, P->GetSimpleCollisionHalfHeight() + 10.f), false, nullptr, ETeleportType::TeleportPhysics);
	const FVector PL = P->GetActorLocation(); const FVector Best(MzC.X, MzC.Y + 650.f, PL.Z);
	const FTransform Tr(FRotator(0, (PL - Best).Rotation().Yaw, 0), Best + FVector(0, 0, 160.f));
	AGolaFoe* F = P->GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), Tr, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn);
	if (!F) return nullptr;
	F->InitBoss(D, GM->CurrentFloor); F->FinishSpawning(Tr);
	GM->ActiveBoss = F; GM->BossBarName = F->BossName + F->BossTitolo; GM->IntroFloor = GM->CurrentFloor;   // la presentazione la fa l'arena
	P->SetActorRotation(FRotator(0, (Best - PL).Rotation().Yaw, 0)); if (APlayerController* PC = Cast<APlayerController>(P->GetController())) PC->SetControlRotation(FRotator(-8.f, (Best - PL).Rotation().Yaw, 0));
	P->HP = P->MaxHP; P->Stamina = P->MaxStamina; P->Sete = 100.f; P->LockTarget = F;
	UE_LOG(LogTemp, Warning, TEXT("[ARENA] %s nato a %.0f m"), *F->BossName, FVector::Dist2D(Best, PL) / 100.f);
	return F;
}

void GolaArenaTick(AGolaCharacter* P, float Dt) {
	if (GaFase == 0 || !P) return;
	AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(P)); if (!GM) return;
	APlayerController* PC = Cast<APlayerController>(P->GetController());
	const float RDt = FApp::GetDeltaTime(); GaT += RDt;   // tempo reale: la cinematica non rallenta col rallentatore
	if (GaFase >= 2 && GaFase != 5 && GM->CurrentFloor != GaPianoAtteso) { UE_LOG(LogTemp, Warning, TEXT("[ARENA] uscito dal piano: arena chiusa")); GaInput(PC, false); GolaArenaFerma(); return; }
	if (GaFase == 1) {   // il piano si costruisce; poi un attimo per assestarsi
		if (GM->CurrentFloor != GaPianoAtteso) { GaT = 0.f; return; }
		if (GaT < 2.5f) return;
		AGolaFoe* F = GaFaiNascere(GM, P); if (!F) { GolaArenaFerma(); return; }
		GaBoss = F; GaFase = 2; GaT = 0.f; GaInput(PC, true); F->CustomTimeDilation = 0.f;   // fermo finché non lo presenti
		if (PC) { ACameraActor* C = P->GetWorld()->SpawnActor<ACameraActor>(); if (C) { C->GetCameraComponent()->bConstrainAspectRatio = false; C->GetCameraComponent()->SetFieldOfView(62.f); GaCam = C; PC->SetViewTarget(C); } }
		return; }
	AGolaFoe* F = GaBoss.Get();
	if (GaFase == 2) {   // CINEMATICA: 0-1,4 s camera bassa sui piedi che sale; 1,4 s ruggito e scossa; 2,2 s nome; 3,6 s ritorno alla camera di gioco
		if (!F) { GaInput(PC, false); GolaArenaFerma(); return; }
		const float Sc = FMath::Max(1.f, F->GetActorScale3D().Z), Alt = F->GetSimpleCollisionHalfHeight();
		{ FVector MzVp = P->GetActorLocation() - F->GetActorLocation(); MzVp.Z = 0.f; if (!MzVp.IsNearlyZero()) F->SetActorRotation(FRotator(0.f, MzVp.Rotation().Yaw, 0.f)); }   /* (29 nov) guarda il giocatore per tutta la cinematica: compariva di spalle */
		const FVector Fc = F->GetActorLocation(); const float Y0 = (P->GetActorLocation() - F->GetActorLocation()).Rotation().Yaw;   /* (28 nov) dal lato del giocatore: prima la camera lo inquadrava di spalle (il modello non guarda lungo il suo asse X) */
		const float U = FMath::Clamp(GaT / 3.6f, 0.f, 1.f), E = U * U * (3.f - 2.f * U);
		const float Ang = Y0 + FMath::Lerp(35.f, -25.f, E), Dist = FMath::Lerp(260.f, 620.f, E) * FMath::Max(FMath::Sqrt(Sc), FMath::Clamp(Alt / 110.f, 1.f, 2.f)), Hc = FMath::Lerp(-0.6f, 0.15f, E) * Alt;
		const FVector CamL = Fc + FRotator(0, Ang, 0).Vector() * Dist + FVector(0, 0, Hc);
		const FVector Mira = Fc + FVector(0, 0, FMath::Lerp(0.2f, 0.55f, E) * Alt);
		if (ACameraActor* C = GaCam.Get()) { const float Tr = GaT > 1.4f && GaT < 2.0f ? FMath::Sin(GaT * 90.f) * 6.f * (2.0f - GaT) : 0.f;   // tremito del ruggito
			C->SetActorLocationAndRotation(CamL + FVector(0, 0, Tr), (Mira - CamL).Rotation()); }
		static bool bRug = false; if (GaT < 0.1f) bRug = false;
		if (!bRug && GaT >= 1.4f) { bRug = true; F->CustomTimeDilation = 1.f; F->PlayAnim(TEXT("Roar"), false, 1.6f); if (F->CurAnim != TEXT("Roar")) F->PlayAnim(TEXT("Special"), false, 1.6f); if (F->CurAnim != TEXT("Roar") && F->CurAnim != TEXT("Special")) F->PlayAnim(TEXT("Attack2"), false, 1.6f);
			GolaSfx(F, TEXT("Ruggito"), Fc, 1.2f, 0.7f); GolaSfx2D(F, TEXT("Boss"), 0.9f); P->Kick(14.f, 0.6f);
			GM->SpawnVFX(TEXT("Onda_Urto"), Fc - FVector(0, 0, Alt * 0.9f), FRotator::ZeroRotator, 0.4f, 4.0f * Sc, 0.7f); }
		if (GaT >= 2.2f && GaT - RDt < 2.2f) GM->ShowArea(F->BossName.ToUpper(), AGolaGameMode::BossEpithet(F->BossName));
		if (GaT >= 3.6f) { if (PC) PC->SetViewTargetWithBlend(P, 0.6f, VTBlend_Cubic); }
		if (GaT >= 4.3f) { GaInput(PC, false); if (ACameraActor* C = GaCam.Get()) C->Destroy(); GaCam = nullptr; F->CustomTimeDilation = 1.f; GaFase = 3; GaT = 0.f;
			UE_LOG(LogTemp, Warning, TEXT("[ARENA] combattimento: %s"), *F->BossName); }
		return; }
	if (GaFase == 3) {
		if (P->HP <= 0.f) { GaFase = 5; GaT = 0.f; GM->Msg(TEXT("Sei caduto. Il padrone ti aspetta di nuovo.")); return; }
		if (!F || F->bDead) { GaFase = 4; GaT = 0.f; UGameplayStatics::SetGlobalTimeDilation(P, 0.35f);
			const int32 Nx = GaIdx + 1; GM->Msg(Nx < GaOrdine.Num() ? FString::Printf(TEXT("Padrone battuto. Prossimo: %s"), *GM->Bosses[GaOrdine[Nx]].Name) : FString(TEXT("Hai battuto tutti i padroni della Gola.")));
			UE_LOG(LogTemp, Warning, TEXT("[ARENA] battuto %d/%d"), GaIdx + 1, GaOrdine.Num()); }
		return; }
	if (GaFase == 4) {   // vittoria: 1 s di rallentatore, poi 5 s e il prossimo
		if (GaT > 1.0f && GaT - RDt <= 1.0f) UGameplayStatics::SetGlobalTimeDilation(P, 1.f);
		if (GaT > 6.f) { if (GaIdx + 1 < GaOrdine.Num()) GolaArenaAvvia(GM, GaIdx + 1); else GolaArenaFerma(); }
		return; }
	if (GaFase == 5) {   // sconfitta: si riprova lo stesso
		if (GaT > 5.f) { P->HP = P->MaxHP; GolaArenaAvvia(GM, GaIdx); }
		return; }
}
