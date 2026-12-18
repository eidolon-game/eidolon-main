// METEO E ARIA DEI BIOMI (15 nov) — ogni strato ha qualcosa nell'aria, attorno alla camera: un solo gruppo di istanze (poche centinaia di puntini additivi)
// aggiornato a ogni fotogramma, così costa pochissimo sulla 1660 Ti. Cripte: granelli di sale che cadono; Bosco: spore dorate che fluttuano; Lago: pioggia;
// Caldera: neve; Mare: plancton luminoso che sale; Selva: polvere; Sole Nero: cenere nera; Rovescio del Tempo: cenere che SALE; Ventre: spore rosse; Bocca: braci.
// Più una NEBBIA BASSA che segue il giocatore dove ha senso (Lago, Bosco, Ventre). Spento in città e negli interni.
#include "CoreMinimal.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/LocalFogVolumeComponent.h"
#include "Engine/LocalFogVolume.h"

namespace {
struct FGmStile { FLinearColor Col; float Forza; int32 N; float Vz; float Vento; float Sc; float Allung; float Nebbia; FLinearColor NebbiaCol; };
// Vz: velocità verticale (negativa = cade), Allung: >1 = gocce allungate (pioggia), Nebbia: densità della nebbia bassa (0 = niente)
const FGmStile GmStili[10] = {
	{ FLinearColor(0.9f, 0.92f, 1.f),  0.8f, 220, -35.f,  15.f, 0.035f, 1.f,  0.f,  FLinearColor::Black },                 // Cripte: sale
	{ FLinearColor(1.f, 0.85f, 0.4f),  1.2f, 260,  12.f,  30.f, 0.04f,  1.f,  0.25f, FLinearColor(0.35f, 0.4f, 0.3f) },     // Bosco: spore e foschia
	{ FLinearColor(0.7f, 0.8f, 0.9f),  0.7f, 520, -900.f, 60.f, 0.032f, 18.f, 0.6f, FLinearColor(0.45f, 0.52f, 0.55f) },    // Lago: pioggia e nebbia bassa
	{ FLinearColor(0.95f, 0.97f, 1.f), 1.f, 420, -110.f, 80.f, 0.07f, 1.f,  0.f,  FLinearColor::Black },                 // Caldera: neve
	{ FLinearColor(0.4f, 1.f, 0.9f),   1.4f, 200,  25.f,  10.f, 0.03f,  1.f,  0.f,  FLinearColor::Black },                 // Mare: plancton
	{ FLinearColor(0.75f, 0.7f, 0.6f), 0.5f, 200, -15.f,  90.f, 0.03f,  1.f,  0.f,  FLinearColor::Black },                 // Selva: polvere
	{ FLinearColor(0.05f, 0.04f, 0.06f), 0.4f, 240, -40.f, 25.f, 0.05f, 1.f,  0.f,  FLinearColor::Black },                 // Sole Nero: cenere nera
	{ FLinearColor(0.6f, 0.55f, 0.5f), 0.6f, 260,  60.f,  20.f, 0.045f, 1.f,  0.f,  FLinearColor::Black },                 // Tempo: cenere che sale
	{ FLinearColor(1.f, 0.25f, 0.2f),  1.1f, 220,   8.f,  15.f, 0.04f,  1.f,  0.35f, FLinearColor(0.4f, 0.1f, 0.1f) },     // Ventre: spore rosse e vapore
	{ FLinearColor(1.f, 0.45f, 0.12f), 2.f,  200,  90.f,  30.f, 0.035f, 1.f,  0.f,  FLinearColor::Black },                 // Bocca: braci
};
TWeakObjectPtr<AActor> GmHost; TWeakObjectPtr<UInstancedStaticMeshComponent> GmIsm; TWeakObjectPtr<ALocalFogVolume> GmNebbia;
TArray<FVector> GmPos; int32 GmStrato = -1; const float GmRaggio = 2200.f, GmAlto = 1500.f;
}

void GolaMeteoImposta(UWorld* W, int32 F)
{
	if (!W) return;
	const int32 B = F > 0 && F != 69 ? FMath::Clamp((F - 1) / 10, 0, 9) : -1;
	if (B == GmStrato && GmIsm.IsValid()) return;
	GmStrato = B;
	if (AActor* H = GmHost.Get()) H->Destroy(); if (ALocalFogVolume* N = GmNebbia.Get()) N->Destroy(); GmHost = nullptr; GmIsm = nullptr; GmNebbia = nullptr; GmPos.Reset();
	if (B < 0) return;
	const FGmStile& S = GmStili[B];
	static UStaticMesh* Sfera = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere")); if (Sfera && !Sfera->IsRooted()) Sfera->AddToRoot();
	static UMaterialInterface* Add = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/VFX/M_VFX_Additivo.M_VFX_Additivo")); if (Add && !Add->IsRooted()) Add->AddToRoot();
	if (!Sfera || !Add) return;
	AActor* H = W->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator); if (!H) return;
	USceneComponent* Rt = NewObject<USceneComponent>(H, TEXT("Meteo")); H->SetRootComponent(Rt); Rt->RegisterComponent();
	UInstancedStaticMeshComponent* I = NewObject<UInstancedStaticMeshComponent>(H); I->SetStaticMesh(Sfera); I->SetupAttachment(Rt); I->SetMobility(EComponentMobility::Movable);
	I->SetCollisionEnabled(ECollisionEnabled::NoCollision); I->SetCastShadow(false); I->SetCanEverAffectNavigation(false); I->RegisterComponent();
	UMaterialInstanceDynamic* M = UMaterialInstanceDynamic::Create(Add, H); M->SetVectorParameterValue(TEXT("Colore"), S.Col); M->SetScalarParameterValue(TEXT("Forza"), S.Forza); I->SetMaterial(0, M);
	if (B == 6) { M->SetScalarParameterValue(TEXT("Forza"), 0.f); }   // la cenere nera non brilla
	FRandomStream R(F * 71 + 3); TArray<FTransform> Tr;
	for (int32 k = 0; k < S.N; k++) { const FVector P(R.FRandRange(-GmRaggio, GmRaggio), R.FRandRange(-GmRaggio, GmRaggio), R.FRandRange(-GmAlto * 0.3f, GmAlto)); GmPos.Add(P);
		const float Sc = S.Sc * R.FRandRange(0.6f, 1.4f); Tr.Add(FTransform(FRotator::ZeroRotator, P, FVector(Sc, Sc, Sc * S.Allung))); }
	I->AddInstances(Tr, false, false);
	GmHost = H; GmIsm = I;
	if (S.Nebbia > 0.f) if (ALocalFogVolume* N = W->SpawnActor<ALocalFogVolume>(FVector::ZeroVector, FRotator::ZeroRotator)) {
		const float Sc = 4500.f / ULocalFogVolumeComponent::GetBaseVolumeSize(); N->SetActorScale3D(FVector(Sc, Sc, 900.f / ULocalFogVolumeComponent::GetBaseVolumeSize()));
		if (ULocalFogVolumeComponent* C = N->GetComponent()) { C->SetRadialFogExtinction(0.f); C->SetHeightFogExtinction(S.Nebbia); C->SetHeightFogFalloff(300.f); C->SetHeightFogOffset(-0.9f); C->SetFogAlbedo(S.NebbiaCol); C->SetFogPhaseG(0.3f); }
		GmNebbia = N; }
	UE_LOG(LogTemp, Log, TEXT("[Gola] meteo dello strato %d: %d particelle%s"), B, S.N, S.Nebbia > 0.f ? TEXT(" e nebbia bassa") : TEXT(""));
}

void GolaMeteoTick(UWorld* W, float Dt)
{
	UInstancedStaticMeshComponent* I = GmIsm.Get(); if (!W || !I || GmStrato < 0) return;
	APlayerController* PC = W->GetFirstPlayerController(); if (!PC || !PC->PlayerCameraManager) return;
	const FVector Cam = PC->PlayerCameraManager->GetCameraLocation(); const FGmStile& S = GmStili[GmStrato]; const float T = W->GetTimeSeconds();
	if (AActor* H = GmHost.Get()) H->SetActorLocation(FVector(Cam.X, Cam.Y, Cam.Z - GmAlto * 0.35f));
	if (ALocalFogVolume* N = GmNebbia.Get()) N->SetActorLocation(FVector(Cam.X, Cam.Y, Cam.Z - 400.f));
	TArray<FTransform> Tr; Tr.Reserve(GmPos.Num());
	for (int32 k = 0; k < GmPos.Num(); k++) { FVector& P = GmPos[k]; const float Fase = k * 1.37f;
		P.Z += S.Vz * Dt; P.X += (S.Vento + 20.f * FMath::Sin(T * 0.7f + Fase)) * Dt; P.Y += 15.f * FMath::Cos(T * 0.5f + Fase) * Dt;
		if (P.Z < -GmAlto * 0.3f) P.Z += GmAlto * 1.3f; if (P.Z > GmAlto) P.Z -= GmAlto * 1.3f;
		if (P.X > GmRaggio) P.X -= 2.f * GmRaggio; if (P.X < -GmRaggio) P.X += 2.f * GmRaggio; if (P.Y > GmRaggio) P.Y -= 2.f * GmRaggio; if (P.Y < -GmRaggio) P.Y += 2.f * GmRaggio;
		const float Sc = S.Sc * (0.7f + 0.3f * ((k * 7919) % 100) / 100.f); Tr.Add(FTransform(FRotator::ZeroRotator, P, FVector(Sc, Sc, Sc * S.Allung))); }
	I->BatchUpdateInstancesTransforms(0, Tr, false, true, true);
}
