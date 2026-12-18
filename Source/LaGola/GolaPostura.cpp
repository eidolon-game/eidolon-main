// LA POSTURA DEI NEMICI (18 nov) — Brendon: "migliora il combat system" (Docs\COMBATTIMENTO.md). Principio preso dai giochi d'azione "di spada" (deviare
// bene i colpi sbilancia l'avversario): ogni mostro ha una barra di POSTURA che sale con i parry (molto i perfetti), le guardie dello scudo, i colpi che lo
// interrompono mentre carica un attacco, e un poco con ogni colpo. Se lo lasci respirare cala da sola (più lenta se è ferito). Quando si riempie la postura
// SI ROMPE: il mostro barcolla a lungo e il prossimo colpo è un'ESECUZIONE (uccide un mostro normale, toglie un quinto della vita a un padrone).
// Modulo a parte, senza campi negli header (cambiare GolaFoe.h ricompilerebbe quasi tutto).
#include "CoreMinimal.h"
#include "Engine/World.h"
#include "Components/StaticMeshComponent.h"
#include "Kismet/GameplayStatics.h"
#include "GolaFoe.h"
#include "GolaCharacter.h"
#include "GolaGameMode.h"
#include "GolaAudio.h"

void GolaVfx_Scossa(UWorld* Mondo, const FVector& Pos, float Forza, float Raggio);   // GolaVfx.cpp
void GolaVfx_HitStop(UWorld* Mondo, float Dur, float Dilatazione);

namespace {
struct FGpStato { float Val = 0.f, Max = 0.f, Quiete = 0.f, RottaT = 0.f, Blocco = 0.f; };   // Blocco: dopo una rottura i padroni non si sbilanciano per un po' (niente esecuzioni a catena)
TMap<TWeakObjectPtr<AGolaFoe>, FGpStato> GpMappa;
FGpStato& GpDi(AGolaFoe* F)
{
	FGpStato& S = GpMappa.FindOrAdd(F);
	if (S.Max <= 0.f) S.Max = F->bBoss ? 520.f : F->bMini ? 340.f : F->bElite ? 130.f : 85.f + FMath::Clamp(F->Def.Scale - 1.f, 0.f, 2.f) * 30.f;   // i grossi reggono di più
	return S;
}
}

float GolaPosturaFrazione(AGolaFoe* F) { if (!F) return 0.f; const FGpStato* S = GpMappa.Find(F); return S && S->Max > 0.f ? FMath::Clamp(S->Val / S->Max, 0.f, 1.f) : 0.f; }
bool GolaPosturaRotta(AGolaFoe* F) { if (!F) return false; const FGpStato* S = GpMappa.Find(F); return S && S->RottaT > 0.f; }
void GolaPosturaPulisci() { GpMappa.Reset(); }

// aggiunge postura; se si riempie la rompe. Q in "punti" (un parry perfetto ~38, un normale ~16, un colpo ~danno x 0,08)
void GolaPosturaColpo(AGolaFoe* F, float Q, AGolaCharacter* P)
{
	if (!F || F->bDead || Q <= 0.f) return;
	FGpStato& S = GpDi(F); if (S.RottaT > 0.f || S.Blocco > 0.f) return;
	if (F->bBoss || F->bMini) Q *= 0.6f;   /* (18 nov) Brendon: niente falle per battere il padrone in 2 secondi */
	S.Val += Q; S.Quiete = 1.6f;
	if (S.Val < S.Max) return;
	// POSTURA ROTTA
	S.Val = S.Max; S.RottaT = F->bBoss ? 3.2f : F->bMini ? 2.9f : 2.6f;
	F->Stagger(S.RottaT);
	if (F->Ring) F->Ring->SetVisibility(true);
	if (UWorld* W = F->GetWorld()) { GolaVfx_Scossa(W, F->GetActorLocation(), 14.f, 900.f); GolaVfx_HitStop(W, 0.09f, 0.05f);
		if (AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(W))) GM->SpawnVFX(TEXT("Onda_Urto"), F->GetActorLocation() - FVector(0, 0, 60), FRotator::ZeroRotator, 0.4f, 1.8f, 0.45f); }
	GolaSfx(F, TEXT("Colpo_Metallo"), F->GetActorLocation(), 1.2f, 0.55f);
	if (P) P->Say(FString::Printf(TEXT("POSTURA ROTTA — %s barcolla: colpisci per l'ESECUZIONE"), *F->Def.Name));
}

// il colpo su un mostro con la postura rotta è un'esecuzione: ritorna il danno da usare (e consuma la rottura); -1 se non è un'esecuzione
float GolaPosturaEsecuzione(AGolaFoe* F, float Dmg, AGolaCharacter* P)
{
	if (!GolaPosturaRotta(F)) return -1.f;
	FGpStato& S = GpDi(F); S.RottaT = 0.f; S.Val = 0.f; S.Quiete = 2.5f;
	// padroni: l'esecuzione è un premio, non una scorciatoia: 2x il colpo, tra il 6% e il 10% della vita (minori 10-15%), poi 40 s (minori 25) senza postura
	if (F->bBoss || F->bMini) S.Blocco = F->bBoss ? 40.f : 25.f;
	const float D = (F->bBoss || F->bMini) ? FMath::Clamp(Dmg * 2.f, F->MaxHP * (F->bBoss ? 0.06f : 0.10f), F->MaxHP * (F->bBoss ? 0.10f : 0.15f)) : F->HP + 1.f;
	if (UWorld* W = F->GetWorld()) { UGameplayStatics::SetGlobalTimeDilation(W, 0.25f); FTimerHandle Th; TWeakObjectPtr<UWorld> Ww = W;
		W->GetTimerManager().SetTimer(Th, [Ww]() { if (Ww.IsValid()) UGameplayStatics::SetGlobalTimeDilation(Ww.Get(), 1.f); }, 0.1f, false);   // 0,4 s di gioco al rallentatore
		GolaVfx_Scossa(W, F->GetActorLocation(), 18.f, 1200.f);
		if (AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(W))) GM->SpawnVFX(TEXT("Onda_Urto"), F->GetActorLocation() - FVector(0, 0, 60), FRotator::ZeroRotator, 0.5f, 2.2f, 0.5f); }
	GolaSfx(F, TEXT("Colpo_Metallo"), F->GetActorLocation(), 1.4f, 0.4f);
	/* (28 nov) ESECUZIONE alla Zandatsu (Revengeance): raffica di tagli attorno al nemico, sangue, e il premio: vita e stamina tornano (ti nutri del colpo) */
	const bool bMzDebole = !F->bBoss && !F->bMini && !F->bElite;   /* Brendon: la Zandatsu solo sui nemici deboli (come in Revengeance) */
	if (bMzDebole) if (UWorld* W2 = F->GetWorld()) if (AGolaGameMode* GM2 = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(W2))) {
		const FVector Fc = F->GetActorLocation() + FVector(0, 0, 40.f);
		for (int32 k = 0; k < 6; k++) GM2->SpawnVFX(k % 2 ? TEXT("Fendente_Sangue") : TEXT("Fendente"), Fc + FVector(0, 0, k * 12.f - 30.f), FRotator(FMath::FRandRange(-40.f, 40.f), k * 60.f, FMath::FRandRange(-60.f, 60.f)), 0.9f, 1.6f, 0.35f + k * 0.04f);
		GM2->SpawnVFX(TEXT("Lame_Orbitanti"), F->GetActorLocation(), FRotator::ZeroRotator, 1.0f, 1.8f, 0.4f, 1200.f, F); }
	if (P && bMzDebole) { P->HP = FMath::Min(P->MaxHP, P->HP + P->MaxHP * 0.15f); P->Stamina = P->MaxStamina; P->Kick(18.f, 0.35f);
		P->Say(FString::Printf(TEXT("ESECUZIONE — %s  (vita +15%%, stamina piena)"), *F->Def.Name)); }
	else if (P) P->Say(FString::Printf(TEXT("ESECUZIONE — %s"), *F->Def.Name));   /* padroni ed elite: colpo di grazia senza Zandatsu */
	return D;
}

void GolaPosturaTick(UWorld* W, float Dt)
{
	for (auto It = GpMappa.CreateIterator(); It; ++It) {
		AGolaFoe* F = It.Key().Get(); if (!F || F->bDead) { It.RemoveCurrent(); continue; }
		FGpStato& S = It.Value();
		if (S.Blocco > 0.f) S.Blocco -= Dt;
		if (S.RottaT > 0.f) { S.RottaT -= Dt; if (S.RottaT <= 0.f) { S.Val = S.Max * 0.45f; S.Quiete = 1.f; } continue; }   // si rialza mezzo sbilanciato
		if (S.Quiete > 0.f) { S.Quiete -= Dt; continue; }
		const float Hf = F->MaxHP > 0.f ? FMath::Clamp(F->HP / F->MaxHP, 0.f, 1.f) : 1.f;
		S.Val = FMath::Max(0.f, S.Val - Dt * S.Max * (0.05f + 0.15f * Hf));   // ferito recupera più piano: conviene insistere
	}
}
