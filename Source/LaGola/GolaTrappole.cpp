// TRAPPOLE PER I MOSTRI (15 nov) — Brendon: "vorrei la possibilità di piazzare trappole per terra, per i mostri"; "le trappole nel negozio di armi".
// La TRAPPOLA A GANASCE si compra dal fabbro (Brannock) e negli avamposti; [U] la posa a terra davanti a te (massimo 5 armate per piano).
// Il primo mostro che ci mette piede: le ganasce si chiudono, lo feriscono (25 + 2 x piano) e lo tengono fermo 3,5 s (i padroni solo 1,2 s);
// la trappola chiusa resta un attimo e poi sparisce. Non scatta coi padroni ancora lontani: solo chi la calpesta davvero.
#include "CoreMinimal.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/PointLight.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "GolaCharacter.h"
#include "GolaGameMode.h"
#include "GolaFoe.h"
#include "GolaAudio.h"

UMaterialInterface* GcmPBR(UObject* Outer, const TCHAR* Id, float Scala, FLinearColor Tinta);   // GolaCittaMateriali.cpp
void GolaVfx_Sangue(UWorld* Mondo, const FVector& Pos, const FVector& Dir, float Quantita);      // GolaVfx.cpp

const TCHAR* GolaTrappolaNome = TEXT("Trappola a ganasce");

namespace {
struct FGtTrappola { FVector Pos; TArray<TWeakObjectPtr<AStaticMeshActor>> Denti; TWeakObjectPtr<AActor> Base; bool bScattata = false; float T = 0.f; TWeakObjectPtr<AGolaFoe> Preso; };
TArray<FGtTrappola> GtTrappole; float GtControllo = 0.f;
}

void GolaTrappolePulisci() { GtTrappole.Reset(); }

static void GolaTrappolaPosa(AGolaGameMode* GM, AGolaCharacter* P)
{
	UWorld* W = GM->GetWorld(); int32* N = GM->Materials.Find(GolaTrappolaNome);
	if (!N || *N <= 0) { P->Say(TEXT("Non hai trappole: il fabbro le vende (Trappola a ganasce).")); return; }
	int32 Armate = 0; for (const FGtTrappola& Tr : GtTrappole) if (!Tr.bScattata && Tr.Base.IsValid()) Armate++;
	if (Armate >= 5) { P->Say(TEXT("Hai già cinque trappole armate su questo piano.")); return; }
	// a terra, un passo e mezzo davanti
	const FVector Da = P->GetActorLocation() + P->GetActorForwardVector() * 150.f; FHitResult H; FCollisionQueryParams Q; Q.AddIgnoredActor(P);
	if (!W->LineTraceSingleByChannel(H, Da + FVector(0, 0, 100.f), Da - FVector(0, 0, 400.f), ECC_Visibility, Q)) { P->Say(TEXT("Lì non c'è terra dove posarla.")); return; }
	const FVector Pt = H.ImpactPoint + FVector(0, 0, 2.f);
	static UStaticMesh* Cil = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder")); if (Cil && !Cil->IsRooted()) Cil->AddToRoot();   /* (15 nov) senza radice il GC la liberava al cambio di piano: crash in GfPezzo */
	static UStaticMesh* Cono = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cone.Cone")); if (Cono && !Cono->IsRooted()) Cono->AddToRoot();   /* (15 nov) senza radice il GC la liberava al cambio di piano: crash in GfPezzo */
	UMaterialInterface* Ferro = GcmPBR(W->GetWorldSettings(), TEXT("rusty_metal_02"), 60.f, FLinearColor(0.55f, 0.45f, 0.38f));
	if (!Ferro) Ferro = GcmPBR(W->GetWorldSettings(), TEXT("old_stone_wall"), 60.f, FLinearColor(0.25f, 0.22f, 0.2f));
	auto Pezzo = [&](UStaticMesh* M, const FTransform& Tr) -> AStaticMeshActor* { AStaticMeshActor* A = W->SpawnActor<AStaticMeshActor>(Tr.GetLocation(), Tr.Rotator()); if (!A) return nullptr;
		A->GetStaticMeshComponent()->SetMobility(EComponentMobility::Movable); A->GetStaticMeshComponent()->SetStaticMesh(M); A->SetActorScale3D(Tr.GetScale3D());
		A->GetStaticMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision); if (Ferro) A->GetStaticMeshComponent()->SetMaterial(0, Ferro); GM->FloorActors.Add(A); return A; };
	FGtTrappola Tr; Tr.Pos = Pt;
	Tr.Base = Pezzo(Cil, FTransform(FRotator::ZeroRotator, Pt + FVector(0, 0, 3.f), FVector(0.75f, 0.75f, 0.05f)));   // la piastra
	for (int32 k = 0; k < 12; k++) { const float A = k / 12.f * 2.f * PI; const FVector Dk(FMath::Cos(A), FMath::Sin(A), 0.f);   // i denti, aperti verso l'esterno
		Tr.Denti.Add(Pezzo(Cono, FTransform(FRotationMatrix::MakeFromZ((Dk * 0.8f + FVector(0, 0, 0.6f)).GetSafeNormal()).Rotator(), Pt + Dk * 34.f + FVector(0, 0, 8.f), FVector(0.07f, 0.07f, 0.16f)))); }
	GtTrappole.Add(Tr); (*N)--;
	GolaSfx(P, TEXT("Colpo_Metallo"), Pt, 0.4f, 0.8f);
	P->Say(FString::Printf(TEXT("Trappola armata. Te ne restano %d."), *N));
}

void GolaTrappoleTick(UWorld* W, float Dt)
{
	if (!W) return;
	AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(W)); AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(W, 0)); APlayerController* PC = W->GetFirstPlayerController();
	if (!GM || !P || !PC) return;
	if (GM->CurrentFloor > 0 && !GM->InInterior() && GM->MenuKind == 0 && !GM->InDialogue() && PC->WasInputKeyJustPressed(EKeys::U)) GolaTrappolaPosa(GM, P);
	if (GtTrappole.Num() == 0) return;
	GtControllo -= Dt; const bool bControlla = GtControllo <= 0.f; if (bControlla) GtControllo = 0.1f;
	for (FGtTrappola& Tr : GtTrappole) {
		if (!Tr.Base.IsValid()) continue;
		if (Tr.bScattata) {   // chiusa: i denti si stringono, il mostro resta preso, poi la trappola sparisce
			Tr.T += Dt; const float C = FMath::Clamp(Tr.T / 0.12f, 0.f, 1.f);
			for (int32 k = 0; k < Tr.Denti.Num(); k++) if (AStaticMeshActor* D = Tr.Denti[k].Get()) { const float A = k / 12.f * 2.f * PI; const FVector Dk(FMath::Cos(A), FMath::Sin(A), 0.f);
				D->SetActorLocationAndRotation(Tr.Pos + Dk * FMath::Lerp(34.f, 14.f, C) + FVector(0, 0, 8.f + 14.f * C), FRotationMatrix::MakeFromZ((Dk * FMath::Lerp(0.8f, -0.9f, C) + FVector(0, 0, 0.6f)).GetSafeNormal()).Rotator()); }
			if (Tr.T > 6.f) { for (TWeakObjectPtr<AStaticMeshActor>& D : Tr.Denti) if (D.IsValid()) D->Destroy(); if (Tr.Base.IsValid()) Tr.Base->Destroy(); }
			continue;
		}
		if (!bControlla) continue;
		for (TActorIterator<AGolaFoe> It(W); It; ++It) { AGolaFoe* F = *It; if (F->bDead || FVector::Dist2D(F->GetActorLocation(), Tr.Pos) > 75.f || FMath::Abs(F->GetActorLocation().Z - Tr.Pos.Z) > 200.f) continue;
			Tr.bScattata = true; Tr.T = 0.f; Tr.Preso = F;
			F->Hurt(25.f + 2.f * GM->CurrentFloor, P); F->Freeze(F->bBoss ? 1.2f : 3.5f);
			GolaVfx_Sangue(W, Tr.Pos + FVector(0, 0, 40.f), FVector::UpVector, 1.f); GolaSfx(P, TEXT("Colpo_Metallo"), Tr.Pos, 1.f, 0.7f);
			break; }
	}
	GtTrappole.RemoveAll([](const FGtTrappola& Tr) { return !Tr.Base.IsValid(); });
}

// per il collaudo
void GolaTrappolaPosaProva(AGolaGameMode* GM, AGolaCharacter* P) { if (GM && P) GolaTrappolaPosa(GM, P); }
int32 GolaTrappoleScattate() { int32 N = 0; for (const FGtTrappola& Tr : GtTrappole) if (Tr.bScattata) N++; return N; }
bool GolaTrappolaUltima(FVector& Pos) { if (!GtTrappole.Num()) return false; Pos = GtTrappole.Last().Pos; return true; }
