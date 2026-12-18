// ERBA VIVA ATTORNO AL GIOCATORE (21 nov) — Brendon guarda la campagna di Soglia e vede un prato marrone a mattonelle con qualche ciuffo sparso.
// Un prato vero si fa come negli open world: ciuffi d'erba fotografici (Poly Haven grass_medium_01, varianti tiny/small/mid) fitti solo vicino
// alla camera, in celle da 12 m che si riciclano mentre cammini. Le posizioni nascono dal seme della cella: tornando indietro l'erba è identica.
// Ogni ciuffo si appoggia con un raggio verso il basso e cresce solo sul terreno (componente "Terreno"), mai su strade, case o staccionate.
// Macchie più fitte e più rade con un rumore a grande scala. Niente ombre proprie (costo); svanisce a 30 m. gola.Erba 0 = spenta, gola.ErbaDensita.
#include "CoreMinimal.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "GameFramework/Actor.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "HAL/IConsoleManager.h"
#include "CollisionQueryParams.h"

extern float GolaTerrenoAltezza(float X, float Y);

namespace {
TAutoConsoleVariable<int32> CVErba(TEXT("gola.Erba"), 1, TEXT("Erba fitta attorno al giocatore in campagna (0 spenta)"));
TAutoConsoleVariable<float> CVErbaDens(TEXT("gola.ErbaDensita"), 1.f, TEXT("Ciuffi per metro quadro (circa)"));
const float GeCella = 1200.f; const int32 GeRaggio = 3;   /* 7 x 7 celle = 84 m di lato */
const float GeRMin = 19500.f + 250.f, GeRMax = 19500.f + 9500.f;   /* campagna: fuori dalle mura (GtRMura) fino alle prime pendici */
const float GeCull = 3000.f; const FVector2D GeCentro(0.f, 10500.f);   /* il centro della Gola (GtCentro in GolaTerreno.cpp) */
struct FGeCella { FIntPoint Chiave = FIntPoint(INT32_MAX, INT32_MAX); TArray<UInstancedStaticMeshComponent*> C; };
TWeakObjectPtr<AActor> GeAttore; TArray<FGeCella> GeCelle; TArray<UStaticMesh*> GeMesh; FIntPoint GeUltima(INT32_MAX, INT32_MAX); bool GeVisibile = false;

void GeRiempi(UWorld* W, FGeCella& Ce, FIntPoint K)
{
	Ce.Chiave = K; for (UInstancedStaticMeshComponent* C : Ce.C) C->ClearInstances();
	const FVector2D O(K.X * GeCella, K.Y * GeCella);
	const float Rc = (O + FVector2D(GeCella * 0.5f) - GeCentro).Size(); if (Rc < GeRMin - GeCella || Rc > GeRMax + GeCella) return;
	FRandomStream R(HashCombine(GetTypeHash(K.X * 73856093), GetTypeHash(K.Y * 19349663)));
	const float Dens = FMath::Clamp(CVErbaDens.GetValueOnGameThread(), 0.f, 4.f);
	/* (21 nov) densita per variante (ciuffi a metro quadro): i piccoli fitti ma visibili solo vicino, gli alti piu radi e piu lontano. Niente raggi verso il basso
	   (migliaia per cella = scatti): la quota viene dalla funzione del terreno (la mesh ha celle da 4 m) e le quattro strade che escono dalle porte restano libere. */
	static const float DensV[] = { 3.2f, 2.8f, 0.6f, 0.8f };
	TArray<TArray<FTransform>> Per; Per.SetNum(Ce.C.Num());
	for (int32 v = 0; v < Ce.C.Num(); v++) { const int32 N = FMath::RoundToInt(GeCella * GeCella / 10000.f * DensV[FMath::Min(v, 3)] * Dens);
	  for (int32 i = 0; i < N; i++) {
		const FVector2D P = O + FVector2D(R.FRand() * GeCella, R.FRand() * GeCella); const FVector2D Dc = P - GeCentro; const float Rp = Dc.Size();
		const float Macchia = FMath::PerlinNoise2D(P / 2600.f) * 0.5f + 0.5f;   /* 0..1: radure e macchie fitte */
		const float Sc = R.FRandRange(2.0f, 3.0f) * (0.8f + 0.4f * Macchia); const float Yaw = R.FRand() * 360.f; const float Tieni = R.FRand();   /* i ciuffi Poly Haven sono alti 15-20 cm: a x2 erba al polpaccio */
		if (Rp < GeRMin || Rp > GeRMax || Tieni > 0.2f + (v >= 2 ? 1.1f * Macchia - 0.25f : 0.95f * Macchia)) continue;
		if (FMath::Abs(Dc.X) < 380.f || FMath::Abs(Dc.Y) < 380.f) continue;   /* le strade radiali (GolaBorgo, sezione 4) */
		const float E = 50.f; const float Z = GolaTerrenoAltezza(P.X, P.Y);
		const float Hx = GolaTerrenoAltezza(P.X + E, P.Y) - Z, Hy = GolaTerrenoAltezza(P.X, P.Y + E) - Z; if (FMath::Square(Hx) + FMath::Square(Hy) > FMath::Square(E * 0.6f)) continue;   /* niente erba sui pendii ripidi */
		Per[v].Add(FTransform(FRotator(0.f, Yaw, 0.f), FVector(P.X, P.Y, Z - 5.f), FVector(Sc)));
	  } }
	for (int32 v = 0; v < Ce.C.Num(); v++) if (Per[v].Num()) Ce.C[v]->AddInstances(Per[v], false, false, false);
}
}

void GolaErbaTick(UWorld* W, bool bCitta)
{
	if (!W) return;
	const bool bOn = bCitta && CVErba.GetValueOnGameThread() != 0;
	if (!bOn) { if (GeVisibile && GeAttore.IsValid()) { GeAttore->SetActorHiddenInGame(true); GeVisibile = false; } return; }
	APlayerController* PC = W->GetFirstPlayerController(); if (!PC || !PC->PlayerCameraManager) return;
	const FVector Cam = PC->PlayerCameraManager->GetCameraLocation();
	if (!GeAttore.IsValid()) {
		GeMesh.Reset(); GeCelle.Reset();
		for (const TCHAR* Nm : { TEXT("grass_medium_01_mid_a_LOD0"), TEXT("grass_medium_01_mid_b_LOD0"), TEXT("grass_medium_01_large_a_LOD0"), TEXT("grass_medium_01_mid_c_LOD0") }   /* i "tiny" sono foglie di 10 cm */) {
			UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/PH/grass_medium_01/grass_medium_01_2k/StaticMeshes/%s.%s"), Nm, Nm), nullptr, LOAD_NoWarn | LOAD_Quiet);
			if (M) { GeMesh.Add(M); UE_LOG(LogTemp, Log, TEXT("[Gola] erba: %s, %d triangoli, ingombro %s"), Nm, M->GetNumTriangles(0), *M->GetBounds().BoxExtent.ToString()); } }
		if (!GeMesh.Num()) { UE_LOG(LogTemp, Warning, TEXT("[Gola] erba: mancano i ciuffi grass_medium_01")); CVErba->Set(0); return; }
		UMaterialInterface* GeMat = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/Natura/Mat/M_Gola_Erba.M_Gola_Erba"), nullptr, LOAD_NoWarn | LOAD_Quiet);   /* gola_erba_mat.py: verde vivo, luce in controluce */
		UE_LOG(LogTemp, Log, TEXT("[Gola] erba: materiale %s"), GeMat ? TEXT("M_Gola_Erba") : TEXT("di Poly Haven"));
		FActorSpawnParameters Sp; Sp.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		AActor* A = W->SpawnActor<AActor>(AActor::StaticClass(), FTransform::Identity, Sp); if (!A) return;
		USceneComponent* Rt = NewObject<USceneComponent>(A, TEXT("Radice")); A->SetRootComponent(Rt); Rt->RegisterComponent();
		const int32 Lato = GeRaggio * 2 + 1; GeCelle.SetNum(Lato * Lato);
		for (FGeCella& Ce : GeCelle) for (UStaticMesh* M : GeMesh) {
			UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(A); C->SetupAttachment(Rt); C->SetStaticMesh(M); C->SetMobility(EComponentMobility::Movable);
			C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCanEverAffectNavigation(false); C->SetCastShadow(false); C->bAffectDistanceFieldLighting = false;
			{ const float MzCu = GeMesh.IndexOfByKey(M) < 2 ? 1700.f : GeCull; C->SetCullDistances(MzCu * 0.6f, MzCu); }   /* piccoli fino a 17 m, alti fino a 30 */
			if (GeMat) C->SetMaterial(0, GeMat); C->RegisterComponent(); Ce.C.Add(C); }
		GeAttore = A; GeUltima = FIntPoint(INT32_MAX, INT32_MAX);
	}
	if (!GeVisibile) { GeAttore->SetActorHiddenInGame(false); GeVisibile = true; }
	const FIntPoint Qui(FMath::FloorToInt(Cam.X / GeCella), FMath::FloorToInt(Cam.Y / GeCella));
	if (Qui == GeUltima) return;
	GeUltima = Qui;
	TSet<FIntPoint> Servono; for (int32 dy = -GeRaggio; dy <= GeRaggio; dy++) for (int32 dx = -GeRaggio; dx <= GeRaggio; dx++) Servono.Add(FIntPoint(Qui.X + dx, Qui.Y + dy));
	TArray<int32> Libere; for (int32 i = 0; i < GeCelle.Num(); i++) { if (Servono.Contains(GeCelle[i].Chiave)) Servono.Remove(GeCelle[i].Chiave); else Libere.Add(i); }
	int32 j = 0; for (const FIntPoint& K : Servono) if (j < Libere.Num()) GeRiempi(W, GeCelle[Libere[j++]], K);
	{ static int32 GeLog = 0; if (GeLog++ < 40) { int32 Tot = 0; for (const FGeCella& Ce : GeCelle) for (UInstancedStaticMeshComponent* C : Ce.C) Tot += C->GetInstanceCount(); UE_LOG(LogTemp, Log, TEXT("[Gola] erba: camera (%.0f, %.0f) raggio %.0f, celle nuove %d, ciuffi %d"), Cam.X, Cam.Y, (FVector2D(Cam) - GeCentro).Size(), j, Tot); } }
}
