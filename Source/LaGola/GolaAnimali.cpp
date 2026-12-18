// ANIMALI DI SOGLIA (24 nov) — Brendon: "potrebbero esserci animali in giro in città tipo gatti o topi piccolini".
// Gatti (Animal Cat, Fab), corvi e maiali (Animal Variety Pack, Protofactor). Camminano, si fermano, annusano; gatti e corvi scappano se ti avvicini.
// Oltre 70 m non si muovono e non si vedono. Si muovono solo su terreno libero (un raggio davanti, uno sotto). gola.Animali 0 li spegne.
#include "CoreMinimal.h"
#include "Engine/World.h"
#include "Engine/SkeletalMesh.h"
#include "Animation/AnimSequence.h"
#include "Animation/SkeletalMeshActor.h"
#include "Components/SkeletalMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "HAL/IConsoleManager.h"
#include "GolaGameMode.h"
#include "GolaCharacter.h"

float GolaTerrenoAltezza(float X, float Y);
namespace {
struct FGanSpecie { const TCHAR* Mesh; const TCHAR* Idle; const TCHAR* Idle2; const TCHAR* Walk; const TCHAR* Run; float Alto, VelWalk, VelRun, Paura; int32 Num; };
// Alto = altezza in cm a cui portare il modello; Paura = distanza a cui scappa (0 = non scappa)
const FGanSpecie GanSpecie[3] = {
	{ TEXT("/Game/Animal-Cat-FreeBundle/Meshes/SKM_Cat"), TEXT("/Game/Animal-Cat-FreeBundle/Animations/Movement/AS_Cat_Idle"), TEXT("/Game/Animal-Cat-FreeBundle/Animations/Movement/AS_Cat_Idle"), TEXT("/Game/Animal-Cat-FreeBundle/Animations/Movement/AS_Cat_Walk"), TEXT("/Game/Animal-Cat-FreeBundle/Animations/Movement/AS_Cat_Run"), 32.f, 55.f, 330.f, 260.f, 7 },
	{ TEXT("/Game/AnimalVarietyPack/Crow/Meshes/SK_Crow"), TEXT("/Game/AnimalVarietyPack/Crow/Animations/ANIM_Crow_IdleLookAround"), TEXT("/Game/AnimalVarietyPack/Crow/Animations/ANIM_Crow_EatSomething"), TEXT("/Game/AnimalVarietyPack/Crow/Animations/ANIM_Crow_Walk"), TEXT("/Game/AnimalVarietyPack/Crow/Animations/ANIM_Crow_Fly"), 30.f, 22.f, 420.f, 320.f, 9 },
	{ TEXT("/Game/AnimalVarietyPack/Pig/Meshes/SK_Pig"), TEXT("/Game/AnimalVarietyPack/Pig/Animations/ANIM_Pig_IdleLookAround"), TEXT("/Game/AnimalVarietyPack/Pig/Animations/ANIM_Pig_SniffleforFood"), TEXT("/Game/AnimalVarietyPack/Pig/Animations/ANIM_Pig_Walk"), TEXT("/Game/AnimalVarietyPack/Pig/Animations/ANIM_Pig_Run"), 85.f, 45.f, 250.f, 0.f, 3 },
};
struct FGanBestia { TWeakObjectPtr<ASkeletalMeshActor> A; int32 Sp = 0, Stato = 0; float T = 0.f, Yaw = 0.f, Quota = 0.f; FVector Casa = FVector::ZeroVector; };
TArray<FGanBestia> GanBestie; bool bGanFatto = false; TWeakObjectPtr<UWorld> GanMondo;
TAutoConsoleVariable<int32> CVAnimali(TEXT("gola.Animali"), 1, TEXT("Gatti, corvi e maiali di Soglia (0 spenti)"));

template<class T> T* GanLoad(const FString& S)
{
	FString Nome = FPaths::GetBaseFilename(S); T* O = LoadObject<T>(nullptr, *(S + TEXT(".") + Nome), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (O && !O->IsRooted()) O->AddToRoot(); return O;
}
void GanAnima(FGanBestia& B, const TCHAR* P, float Ritmo)
{
	static TMap<FString, UAnimSequence*> Cache; UAnimSequence** C = Cache.Find(P); UAnimSequence* S = C ? *C : Cache.Add(P, GanLoad<UAnimSequence>(P)); if (!S || !B.A.IsValid()) return;
#if WITH_EDITOR
	S->WaitOnExistingCompression(true); if (!S->IsCompressedDataValid()) return;
#endif
	USkeletalMeshComponent* M = B.A->GetSkeletalMeshComponent(); M->PlayAnimation(S, true); M->SetPlayRate(Ritmo); M->SetPosition(FMath::FRand() * S->GetPlayLength(), false);
}
bool GanSuolo(UWorld* W, const FVector& P, AActor* Escludi, float& Z)
{
	FHitResult H; FCollisionQueryParams Q(NAME_None, false, Escludi);
	if (W->LineTraceSingleByChannel(H, P + FVector(0, 0, 180.f), P - FVector(0, 0, 400.f), ECC_Visibility, Q) && H.ImpactNormal.Z > 0.75f) { Z = H.ImpactPoint.Z; return true; }
	return false;
}
void GanCrea(AGolaGameMode* GM)
{
	UWorld* W = GM->GetWorld(); static const TCHAR* Posti[6] = { TEXT("piazza"), TEXT("mercato"), TEXT("locanda"), TEXT("esuli"), TEXT("tempio"), TEXT("cimitero") };
	int32 Fatte = 0;
	for (int32 s = 0; s < 3; s++) {
		USkeletalMesh* Sk = GanLoad<USkeletalMesh>(GanSpecie[s].Mesh); if (!Sk) { UE_LOG(LogTemp, Warning, TEXT("[ANIMALI] manca %s"), GanSpecie[s].Mesh); continue; }
		const FBoxSphereBounds Bd = Sk->GetBounds(); const float Sc = GanSpecie[s].Alto / FMath::Max(0.5f, (float)Bd.BoxExtent.Z * 2.f);
		for (int32 k = 0; k < GanSpecie[s].Num; k++) for (int32 t = 0; t < 12; t++) {
			const FVector C = GM->PlaceLoc(Posti[(k + s * 2) % 6]); if (C.Z <= -4000.f) continue;
			const float Ang = FMath::FRand() * 2.f * PI, Rg = FMath::FRandRange(400.f, 1800.f); FVector P(C.X + FMath::Cos(Ang) * Rg, C.Y + FMath::Sin(Ang) * Rg, 0.f);
			P.Z = GolaTerrenoAltezza(P.X, P.Y); float Z = 0.f; if (!GanSuolo(W, P, nullptr, Z)) continue; if (FMath::Abs(Z - P.Z) > 60.f) continue; P.Z = Z;   /* niente tetti */
			FActorSpawnParameters Sp; Sp.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
			const float Yw = FMath::FRand() * 360.f; ASkeletalMeshActor* A = W->SpawnActor<ASkeletalMeshActor>(P, FRotator(0.f, Yw - 90.f, 0.f), Sp); if (!A) continue;
			A->Tags.Add(TEXT("GolaNoTerreno")); USkeletalMeshComponent* M = A->GetSkeletalMeshComponent(); M->SetSkeletalMesh(Sk); M->SetAnimationMode(EAnimationMode::AnimationSingleNode); M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			M->SetCanEverAffectNavigation(false); M->bEnableUpdateRateOptimizations = true; M->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered; A->SetActorScale3D(FVector(Sc));
			if (s == 0) { if (UMaterialInterface* Mi = GanLoad<UMaterialInterface>(FString::Printf(TEXT("/Game/Animal-Cat-FreeBundle/Materials/MI_Cat_%02d"), 1 + k % 7))) for (int32 m = 0; m < M->GetNumMaterials(); m++) M->SetMaterial(m, Mi); }   /* sette mantelli diversi */
			FGanBestia B; B.A = A; B.Sp = s; B.Casa = P; B.Yaw = Yw; B.T = FMath::FRandRange(0.5f, 5.f); GanAnima(B, GanSpecie[s].Idle, 1.f); GanBestie.Add(B); Fatte++; break; }
	}
	UE_LOG(LogTemp, Warning, TEXT("[ANIMALI] %d animali in giro per Soglia"), Fatte);
}
}

void GolaAnimaliTick(AGolaGameMode* GM, float Dt, AGolaCharacter* P)
{
	if (!GM || !P || !GM->GetWorld()) return; UWorld* W = GM->GetWorld();
	if (GanMondo.Get() != W) { GanMondo = W; GanBestie.Reset(); bGanFatto = false; }
	const bool bOn = CVAnimali.GetValueOnGameThread() != 0 && GM->CurrentFloor <= 0 && !GM->InInterior();
	if (bOn && !bGanFatto && W->GetTimeSeconds() > 8.f) { bGanFatto = true; GanCrea(GM); }
	const FVector Pl = P->GetActorLocation();
	for (FGanBestia& B : GanBestie) {
		ASkeletalMeshActor* A = B.A.Get(); if (!A) continue; const FGanSpecie& S = GanSpecie[B.Sp];
		const FVector L = A->GetActorLocation(); const float D = FVector::Dist2D(Pl, L); const bool bVedi = bOn && D < 7000.f;
		if (A->IsHidden() == bVedi) A->SetActorHiddenInGame(!bVedi);
		if (!bVedi) continue;
		B.T -= Dt;
		if (S.Paura > 0.f && D < S.Paura && B.Stato != 2) { B.Stato = 2; B.T = 2.2f; B.Yaw = (L - Pl).Rotation().Yaw + FMath::FRandRange(-35.f, 35.f); GanAnima(B, S.Run, 1.f); }
		else if (B.T <= 0.f) {
			if (B.Stato == 0) { B.Stato = 1; B.T = FMath::FRandRange(2.f, 6.f); B.Yaw = FVector::Dist2D(L, B.Casa) > 1500.f ? (B.Casa - L).Rotation().Yaw : FMath::FRand() * 360.f; GanAnima(B, S.Walk, 1.f); }
			else { B.Stato = 0; B.T = FMath::FRandRange(3.f, 9.f); GanAnima(B, FMath::RandBool() ? S.Idle : S.Idle2, 1.f); } }
		if (B.Stato > 0) {
			const FRotator Rn = FMath::RInterpTo(A->GetActorRotation(), FRotator(0.f, B.Yaw - 90.f, 0.f), Dt, B.Stato == 2 ? 10.f : 3.f);
			const FVector Dir = FRotator(0.f, Rn.Yaw + 90.f, 0.f).Vector(); const float V = (B.Stato == 2 ? S.VelRun : S.VelWalk) * Dt;
			FHitResult H; FCollisionQueryParams Q(NAME_None, false, A); float Z = 0.f; const FVector Nuovo = L + Dir * V; const FVector Occhio(L.X, L.Y, L.Z + 22.f);
			if (B.Sp == 1 && B.Stato == 2) B.Quota = FMath::Min(B.Quota + 160.f * Dt, 350.f);   /* il corvo prende quota */
			const float Base = L.Z - A->GetActorScale3D().X * 0.f;
			if (W->LineTraceSingleByChannel(H, Occhio, Occhio + Dir * (45.f + V), ECC_Visibility, Q) && H.ImpactNormal.Z < 0.6f) { B.Yaw += FMath::RandBool() ? 110.f : -110.f; A->SetActorRotation(Rn); }
			else if (GanSuolo(W, FVector(Nuovo.X, Nuovo.Y, Base - B.Quota), A, Z) && FMath::Abs(Z - (Base - B.Quota)) < 55.f + 4.f * FMath::Max(1.f, V)) A->SetActorLocationAndRotation(FVector(Nuovo.X, Nuovo.Y, Z + B.Quota), Rn);
			else { B.Yaw += 150.f; A->SetActorRotation(Rn); }
		}
		if (!(B.Sp == 1 && B.Stato == 2) && B.Quota > 0.f) { const float Giu = FMath::Min(B.Quota, 130.f * Dt); B.Quota -= Giu; A->AddActorWorldOffset(FVector(0, 0, -Giu)); }   /* e poi si posa */
	}
}
// per le foto di prova: l animale piu vicino di una specie (0 gatto, 1 corvo, 2 maiale)
bool GolaAnimaleVicino(const FVector& Da, int32 Specie, FVector& Pos)
{
	float Best = 1e18f; bool bOk = false;
	for (const FGanBestia& B : GanBestie) if (B.Sp == Specie && B.A.IsValid()) { const float D = FVector::DistSquared2D(Da, B.A->GetActorLocation()); if (D < Best) { Best = D; Pos = B.A->GetActorLocation(); bOk = true; } }
	return bOk;
}
