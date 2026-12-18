// FUNGHI-TORRE DEI PIANI 11-15 (15 nov) — riferimenti di Brendon: funghi giganti con piattaforme attorno al gambo, scale a spirale, ponti di corda
// tra un fungo e l'altro, cappelli che brillano sotto (ciano, rosa, viola), lanterne. Un secondo livello percorribile sopra il suolo del Bosco.
// Tutto in pochi gruppi di istanze (gradini e assi, piattaforme e pali, gambi, cappelli, lamelle): pochi draw call per la 1660 Ti.
// In cima a ogni torre un forziere; sul bordo della piattaforma alta un anello del rampino per salire in fretta.
#include "CoreMinimal.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "Engine/PointLight.h"
#include "Components/PointLightComponent.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "GolaChest.h"

UMaterialInterface* GcmPBR(UObject* Outer, const TCHAR* Id, float Scala, FLinearColor Tinta);   // GolaCittaMateriali.cpp
float GolaRilievoQuota(float X, float Y);                                                        // GolaPavimento.cpp
void GolaAncoraAggiungi(UWorld* W, TArray<AActor*>& FA, const FVector& Anello, const FVector& Arrivo);   // GolaRampino.cpp

void GolaFunghiTorrePiano(UWorld* W, TArray<AActor*>& FA, const TArray<FVector>& Centri, int32 F)
{
	if (!W || F < 11 || F > 15 || Centri.Num() < 60) return;
	static UStaticMesh* Cubo = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")); if (Cubo && !Cubo->IsRooted()) Cubo->AddToRoot();
	static UStaticMesh* Cil = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder")); if (Cil && !Cil->IsRooted()) Cil->AddToRoot();
	static UStaticMesh* Cono = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cone.Cone")); if (Cono && !Cono->IsRooted()) Cono->AddToRoot();
	static UStaticMesh* Sfera = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere")); if (Sfera && !Sfera->IsRooted()) Sfera->AddToRoot();
	static UMaterialInterface* Neon = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/Env/M_FungoNeon.M_FungoNeon")); if (Neon && !Neon->IsRooted()) Neon->AddToRoot();
	static UMaterialInterface* Bagliore = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/VFX/M_VFX_Additivo.M_VFX_Additivo")); if (Bagliore && !Bagliore->IsRooted()) Bagliore->AddToRoot();
	if (!Cubo || !Cil || !Cono) return;
	AActor* Host = W->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator); if (!Host) return;
	USceneComponent* Rt = NewObject<USceneComponent>(Host, TEXT("FunghiTorre")); Host->SetRootComponent(Rt); Rt->RegisterComponent(); FA.Add(Host);
	auto Gruppo = [&](UStaticMesh* M, UMaterialInterface* Mat, bool bCol, bool bOmbra) { UHierarchicalInstancedStaticMeshComponent* C = NewObject<UHierarchicalInstancedStaticMeshComponent>(Host); C->SetStaticMesh(M); C->SetupAttachment(Rt);
		C->SetCollisionEnabled(bCol ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision); if (bCol) C->SetCollisionResponseToAllChannels(ECR_Block); C->SetCastShadow(bOmbra); C->SetCanEverAffectNavigation(false);
		if (Mat) C->SetMaterial(0, Mat); C->RegisterComponent(); return C; };
	UMaterialInterface* Legno = GcmPBR(Host, TEXT("weathered_peeling_timber"), 120.f, FLinearColor(0.62f, 0.5f, 0.4f));
	UMaterialInterface* Corteccia = GcmPBR(Host, TEXT("weathered_peeling_timber"), 300.f, FLinearColor(0.85f, 0.78f, 0.7f));
	UMaterialInterface* Cappello = GcmPBR(Host, TEXT("leaves_forest_ground"), 400.f, FLinearColor(0.55f, 0.45f, 0.6f));
	UHierarchicalInstancedStaticMeshComponent* GAssi = Gruppo(Cubo, Legno, true, false), * GTondi = Gruppo(Cil, Legno, true, false), * GGambi = Gruppo(Cil, Corteccia, true, true), * GCappelli = Gruppo(Cono, Cappello, false, true);
	UHierarchicalInstancedStaticMeshComponent* GLamelle[2] = { nullptr, nullptr }; UHierarchicalInstancedStaticMeshComponent* GLuci = nullptr;
	if (Neon) for (int32 k = 0; k < 2; k++) { UMaterialInstanceDynamic* Mn = UMaterialInstanceDynamic::Create(Neon, Host);
		Mn->SetVectorParameterValue(TEXT("ColoreA"), k ? FLinearColor(1.f, 0.3f, 0.75f) : FLinearColor(0.2f, 0.9f, 1.f)); Mn->SetVectorParameterValue(TEXT("ColoreB"), k ? FLinearColor(0.6f, 0.25f, 1.f) : FLinearColor(0.3f, 0.55f, 1.f));
		Mn->SetScalarParameterValue(TEXT("Forza"), 2.6f); Mn->SetScalarParameterValue(TEXT("Lamelle"), 160.f); GLamelle[k] = Gruppo(Cil, Mn, false, false); }
	if (Sfera && Bagliore) { UMaterialInstanceDynamic* Ml = UMaterialInstanceDynamic::Create(Bagliore, Host); Ml->SetVectorParameterValue(TEXT("Colore"), FLinearColor(1.f, 0.7f, 0.35f)); Ml->SetScalarParameterValue(TEXT("Forza"), 2.5f); GLuci = Gruppo(Sfera, Ml, false, false); }
	FRandomStream R(F * 2203 + 9);
	struct FTorre { FVector Base; float RG; float Z1, Z2; float RP; }; TArray<FTorre> Torri;
	extern TArray<FVector> GolaTorriPerFoto; GolaTorriPerFoto.Reset();
	const int32 NT = 5 + (F % 3);
	for (int32 t = 0; t < 600 && Torri.Num() < NT; t++) {
		const FVector C = Centri[R.RandRange(0, Centri.Num() - 1)]; bool bOk = true; for (const FTorre& Q : Torri) if (FVector::Dist2D(Q.Base, C) < 2600.f) { bOk = false; break; } if (!bOk) continue;
		int32 Vicini = 0; for (const FVector& Q : Centri) if (FVector::Dist2D(Q, C) < 700.f) Vicini++; if (Vicini < 18) continue;   // solo dove c'è spazio attorno (niente torri nei corridoi)
		FTorre T; T.Base = FVector(C.X, C.Y, GolaRilievoQuota(C.X, C.Y)); T.RG = R.FRandRange(150.f, 240.f); T.Z1 = R.FRandRange(550.f, 700.f); T.Z2 = T.Z1 + R.FRandRange(550.f, 700.f); T.RP = T.RG + 380.f;
		const float Alt = T.Z2 + R.FRandRange(600.f, 1100.f); const float DCap = R.FRandRange(1600.f, 2600.f), HCap = DCap * 0.22f;
		// gambo, un poco più largo alla base
		GGambi->AddInstance(FTransform(FRotator::ZeroRotator, T.Base + FVector(0, 0, Alt * 0.5f), FVector(T.RG / 50.f, T.RG / 50.f, Alt / 100.f)), true);
		GGambi->AddInstance(FTransform(FRotator::ZeroRotator, T.Base + FVector(0, 0, 120.f), FVector(T.RG * 1.5f / 50.f, T.RG * 1.5f / 50.f, 2.4f)), true);
		// il cappello e sotto le lamelle che brillano
		GCappelli->AddInstance(FTransform(FRotator::ZeroRotator, T.Base + FVector(0, 0, Alt + HCap * 0.5f), FVector(DCap / 100.f, DCap / 100.f, HCap / 100.f)), true);
		if (GLamelle[0]) GLamelle[R.RandRange(0, 1)]->AddInstance(FTransform(FRotator::ZeroRotator, T.Base + FVector(0, 0, Alt - 4.f), FVector(DCap * 0.97f / 100.f, DCap * 0.97f / 100.f, 0.05f)), true);
		// due piattaforme di assi attorno al gambo, con i pali della ringhiera
		for (const float Zp : { T.Z1, T.Z2 }) { GTondi->AddInstance(FTransform(FRotator::ZeroRotator, T.Base + FVector(0, 0, Zp - 15.f), FVector(T.RP / 50.f, T.RP / 50.f, 0.3f)), true);
			for (int32 k = 0; k < 14; k++) { if (Zp == T.Z1 && k == 0) continue; const float A = k / 14.f * 2.f * PI; GTondi->AddInstance(FTransform(FRotator::ZeroRotator, T.Base + FVector(FMath::Cos(A) * (T.RP - 20.f), FMath::Sin(A) * (T.RP - 20.f), Zp + 50.f), FVector(0.1f, 0.1f, 1.f)), true); }
			if (GLuci) for (int32 k = 0; k < 4; k++) { const float A = (k + 0.5f) / 4.f * 2.f * PI; GLuci->AddInstance(FTransform(FRotator::ZeroRotator, T.Base + FVector(FMath::Cos(A) * (T.RP - 20.f), FMath::Sin(A) * (T.RP - 20.f), Zp + 110.f), FVector(0.2f)), true); } }
		// SCALA A CHIOCCIOLA: dal suolo alla prima piattaforma, poi alla seconda (gradini di 35 cm)
		const float Rs = T.RG + 110.f; float A0 = R.FRandRange(0.f, 2.f * PI);
		for (float Z = 35.f; Z < T.Z2 - 10.f; Z += 35.f) { if (FMath::Abs(Z - T.Z1) < 30.f) { A0 += 0.9f; continue; }
			A0 += 0.24f; GAssi->AddInstance(FTransform(FRotator(0.f, FMath::RadiansToDegrees(A0), 0.f), T.Base + FVector(FMath::Cos(A0) * Rs, FMath::Sin(A0) * Rs, Z - 10.f), FVector(1.7f, 0.75f, 0.12f)), true); }
		if (APointLight* L = W->SpawnActor<APointLight>(T.Base + FVector(0, 0, Alt - 300.f), FRotator::ZeroRotator)) {
			L->PointLightComponent->SetLightColor(FLinearColor(0.4f, 0.85f, 1.f)); L->PointLightComponent->SetIntensity(9000.f); L->PointLightComponent->SetAttenuationRadius(DCap * 0.9f); L->PointLightComponent->SetCastShadows(false); FA.Add(L); }
		// il forziere in cima e l'anello del rampino sul bordo della piattaforma alta
		if (AGolaChest* Ch = W->SpawnActor<AGolaChest>(T.Base + FVector(T.RG + 160.f, 0.f, T.Z2 + 30.f), FRotator(0.f, R.FRandRange(0.f, 360.f), 0.f))) { Ch->Setup(R.FRand() < 0.35f, F, false); FA.Add(Ch); }
		GolaAncoraAggiungi(W, FA, T.Base + FVector(-(T.RP - 30.f), 0.f, T.Z2 + 160.f), T.Base + FVector(-(T.RP - 120.f), 0.f, T.Z2 + 10.f));
		GolaTorriPerFoto.Add(T.Base + FVector(0, 0, T.Z2));
		Torri.Add(T);
	}
	// PONTI DI ASSI tra le piattaforme alte delle torri vicine, con un po' di pancia e le corde ai lati
	int32 NPonti = 0;
	TSet<uint64> Fatti;   /* ogni torre si collega almeno alla sua vicina (fino a 70 m), piu le coppie vicine */
	for (int32 i = 0; i < Torri.Num(); i++) for (int32 j = 0; j < Torri.Num(); j++) { if (i == j) continue;
		int32 Vic = -1; float Vd = 1e12f; for (int32 k = 0; k < Torri.Num(); k++) if (k != i) { const float Dk = FVector::Dist2D(Torri[i].Base, Torri[k].Base); if (Dk < Vd) { Vd = Dk; Vic = k; } }
		const FTorre& A = Torri[i]; const FTorre& Bt = Torri[j]; const float D = FVector::Dist2D(A.Base, Bt.Base); if (!(j == Vic && D < 7000.f) && D > 4200.f) continue;
		const uint64 Kp = ((uint64)FMath::Min(i, j) << 32) | (uint64)FMath::Max(i, j); if (Fatti.Contains(Kp)) continue; Fatti.Add(Kp);
		const FVector Dir = (Bt.Base - A.Base).GetSafeNormal2D(); const FVector P0 = A.Base + Dir * (A.RP - 40.f) + FVector(0, 0, A.Z2), P1 = Bt.Base - Dir * (Bt.RP - 40.f) + FVector(0, 0, Bt.Z2);
		const int32 N = FMath::Max(6, FMath::RoundToInt(FVector::Dist(P0, P1) / 160.f)); FVector Prev = P0; const FVector Lat = FVector::CrossProduct(Dir, FVector::UpVector);
		for (int32 s = 1; s <= N; s++) { const float u = (float)s / N; FVector Q = FMath::Lerp(P0, P1, u); Q.Z -= FMath::Sin(u * PI) * FMath::Min(150.f, D * 0.03f); const FVector Ds = Q - Prev;
			GAssi->AddInstance(FTransform(FRotationMatrix::MakeFromX(Ds.GetSafeNormal()).Rotator(), Prev + Ds * 0.5f - FVector(0, 0, 10.f), FVector(Ds.Size() / 100.f + 0.05f, 1.4f, 0.1f)), true);
			for (const float Sd : { -1.f, 1.f }) GTondi->AddInstance(FTransform(FRotator::ZeroRotator, Q + Lat * Sd * 75.f + FVector(0, 0, 45.f), FVector(0.06f, 0.06f, 0.95f)), true);
			Prev = Q; }
		NPonti++;
	}
	UE_LOG(LogTemp, Log, TEXT("[Gola] funghi-torre del piano %d: %d torri, %d ponti"), F, Torri.Num(), NPonti);
}
TArray<FVector> GolaTorriPerFoto;   // per le prove fotografiche: base della torre con la quota della piattaforma alta
