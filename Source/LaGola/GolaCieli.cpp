// CIELI DEGLI STRATI (15 nov) — Brendon: "rendi il cielo di ogni dungeon incredibile, li vorrei diversi e tutti sensati in base all'area".
// Lore: la Gola ha inghiottito cieli interi ("cieli rubati"): ogni strato ha il suo, uno solo, riconoscibile da lontano.
// Una cupola enorme (raggio 5 km) col materiale /Game/LaGola/Cieli/M_GolaCielo (Content\Python\gola_cieli.py): foto di cielo Poly Haven
// in proiezione equirettangolare + l'effetto dello strato calcolato nello shader (Tipo 0-9). Costo: solo i pixel del cielo, niente nubi volumetriche.
// Il sole (luce direzionale) viene girato dove il cielo dello strato ha la sua fonte di luce. Nei piani chiusi e in città la cupola sparisce.
#include "CoreMinimal.h"
#include "GolaMemoria.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/Texture2D.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/DirectionalLight.h"
#include "Components/LightComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Engine/ExponentialHeightFog.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/VolumetricCloudComponent.h"
#include "HAL/IConsoleManager.h"

namespace {
struct FGcStrato { const TCHAR* Tex; float Tipo; FLinearColor Tinta, Accento; float SoleEl, SoleAz, Luce; };
// Tinta: moltiplica la foto. Accento: colore dell'effetto (sale, spore, nebbia, forza dell'aurora in .r, mare, fulmini, corona, crepe, vene, braci).
const FGcStrato GcStrati[10] = {
	{ TEXT("kloofendal_misty_morning_puresky"), 0.f, FLinearColor(0.85f, 0.9f, 1.f),   FLinearColor(0.9f, 0.95f, 1.f),   47.f,  37.f, 1.0f },   // Cripte di Sale
	{ TEXT("qwantani_late_afternoon_puresky"),  1.f, FLinearColor(1.f, 0.84f, 0.6f),   FLinearColor(1.f, 0.78f, 0.42f),  20.f,  37.f, 0.85f },   // Bosco Rovesciato
	{ TEXT("kloofendal_overcast_puresky"),      2.f, FLinearColor(0.6f, 0.72f, 0.75f), FLinearColor(0.42f, 0.5f, 0.52f), 30.f,  34.f, 0.8f },   // Lago degli Annegati
	{ TEXT("qwantani_night_puresky"),           3.f, FLinearColor(0.8f, 0.9f, 1.1f),   FLinearColor(1.2f, 1.f, 1.f),     35.f, 300.f, 1.4f },   // Caldera Bianca
	{ TEXT("kloppenheim_02_puresky"),           4.f, FLinearColor(0.6f, 0.72f, 0.8f),  FLinearColor(0.012f, 0.07f, 0.1f), 72.f,  90.f, 0.9f },   /* (23 nov) mare sopra la testa più profondo e scuro: chiaro sembrava un acquario */   // Mare Sepolto
	{ TEXT("wasteland_clouds_puresky"),         5.f, FLinearColor(0.75f, 0.75f, 0.85f),FLinearColor(0.65f, 0.8f, 1.f),   14.f,  44.f, 0.9f },   // Selva di Pietra viva
	{ TEXT("qwantani_moonrise_puresky"),        6.f, FLinearColor(0.5f, 0.45f, 0.6f),  FLinearColor(1.f, 0.85f, 0.55f),  34.f, 200.f, 1.0f },   // Sole Nero
	{ TEXT("the_sky_is_on_fire"),               7.f, FLinearColor(0.85f, 0.8f, 0.75f), FLinearColor(1.f, 0.55f, 0.2f),   12.f, 105.f, 0.9f },   // Rovescio del Tempo
	{ TEXT("industrial_sunset_02_puresky"),     8.f, FLinearColor(1.f, 0.35f, 0.33f),  FLinearColor(0.9f, 0.12f, 0.12f), 18.f,  33.f, 0.8f },   // il Ventre
	{ TEXT("qwantani_dusk_2_puresky"),          9.f, FLinearColor(0.75f, 0.1f, 0.08f), FLinearColor(1.f, 0.45f, 0.15f),  15.f,  40.f, 0.75f },   // la Bocca
};
TWeakObjectPtr<AStaticMeshActor> GcCupola; TWeakObjectPtr<UMaterialInstanceDynamic> GcMid; int32 GcUltimo = -1;
}

FVector GolaCieloSoleDir(int32 F)
{
	const FGcStrato& S = GcStrati[FMath::Clamp((F - 1) / 10, 0, 9)];
	const float El = FMath::DegreesToRadians(S.SoleEl), Az = FMath::DegreesToRadians(S.SoleAz);
	return FVector(FMath::Cos(El) * FMath::Cos(Az), FMath::Cos(El) * FMath::Sin(Az), FMath::Sin(El));
}

void GolaMareSoffitto(UWorld* W, int32 F, bool bAperto);   // GolaAcqua.cpp
void GolaMareSoffittoSegui(const FVector& Cam);

void GolaCieloStrato(UWorld* W, int32 F, bool bAperto)
{
	if (!W) return;
	GolaMareSoffitto(W, F, bAperto);   /* (23 nov notte) Mare Sepolto: il mare sopra la testa */
	const bool bOn = F > 0 && bAperto;
	{ /* (21 nov) NUVOLE VOLUMETRICHE su Soglia: il cielo della città era un gradiente azzurro vuoto. Materiale semplice del motore, campioni ridotti per la 1660 Ti
	     (scheda in città a ~12 ms: c'è margine). Si accendono solo in città (F <= 0); i piani hanno la cupola fotografica. gola.Nuvole 0 le spegne. */
	  static TAutoConsoleVariable<int32> CVNuvole(TEXT("gola.Nuvole"), GolaMemoriaRidotta() ? 0 : 1, TEXT("Nuvole volumetriche sopra Soglia (0 spente)"));
	  static TWeakObjectPtr<AActor> GcNuvole;
	if (GcNuvole.IsValid() && GcNuvole->GetWorld() != W) GcNuvole.Reset();
	  const bool bNuv = F <= 0 && CVNuvole.GetValueOnGameThread() != 0;
	  if (bNuv && !GcNuvole.IsValid()) {
		if (UMaterialInterface* MzCl = LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/EngineSky/VolumetricClouds/m_SimpleVolumetricCloud_Inst.m_SimpleVolumetricCloud_Inst"))) {
			FActorSpawnParameters Sp; Sp.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
			if (AActor* A = W->SpawnActor<AActor>(AActor::StaticClass(), FTransform::Identity, Sp)) {
				UVolumetricCloudComponent* C = NewObject<UVolumetricCloudComponent>(A, TEXT("Nuvole")); A->SetRootComponent(C);
				C->SetMaterial(MzCl); C->SetLayerBottomAltitude(2.2f); C->SetLayerHeight(4.5f);   /* km: base a 2,2 km, sopra i monti attorno alla conca */
				C->SetViewSampleCountScale(0.3f); C->SetReflectionViewSampleCountScale(0.2f); C->SetShadowViewSampleCountScale(0.3f);   /* (22 nov) 1,9 ms con 0,5 */ C->SetShadowTracingDistance(8.f);
				C->RegisterComponent(); GcNuvole = A; UE_LOG(LogTemp, Log, TEXT("[Gola] nuvole volumetriche accese"));
			} }
		else UE_LOG(LogTemp, Warning, TEXT("[Gola] nuvole: manca m_SimpleVolumetricCloud_Inst"));
	  }
	  if (GcNuvole.IsValid()) { GcNuvole->SetActorHiddenInGame(!bNuv); if (USceneComponent* R = GcNuvole->GetRootComponent()) R->SetVisibility(bNuv); }
	}
	// Il cielo di riserva deve sopravvivere a un lotto mancante o incompleto.
	if (GcCupola.IsValid() && GcCupola->GetWorld() != W)
	{
		GcCupola.Reset();
		GcMid.Reset();
		GcUltimo = -1;
	}
	auto GcScegliSfondo = [W, F](bool bCupolaPronta, const TCHAR* Motivo) {
		if (GcCupola.IsValid()) GcCupola->SetActorHiddenInGame(!bCupolaPronta);
		for (TActorIterator<ASkyAtmosphere> It(W); It; ++It)
			if (USkyAtmosphereComponent* C = It->GetComponent()) C->SetVisibility(!bCupolaPronta);
		for (TActorIterator<AExponentialHeightFog> It(W); It; ++It)
			if (UExponentialHeightFogComponent* C = It->GetComponent()) C->SetFogCutoffDistance(bCupolaPronta ? 420000.f : 0.f);
		if (Motivo)
		{
			GcUltimo = -1;
			UE_LOG(LogTemp, Warning, TEXT("[CIELI] piano=%d atmosfera di riserva, manca %s"), F, Motivo);
		}
	};
	if (!bOn) { GcScegliSfondo(false, nullptr); return; }
	if (!GcCupola.IsValid()) {
		UStaticMesh* Sfera = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"));
		UMaterialInterface* Mat = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/Cieli/M_GolaCielo.M_GolaCielo"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!Sfera || !Mat) { GcScegliSfondo(false, Sfera ? TEXT("M_GolaCielo") : TEXT("sfera")); return; }
		FActorSpawnParameters Sp; Sp.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		AStaticMeshActor* A = W->SpawnActor<AStaticMeshActor>(FVector::ZeroVector, FRotator::ZeroRotator, Sp);
		if (!A) { GcScegliSfondo(false, TEXT("cupola")); return; }
		A->SetActorHiddenInGame(true);
		UStaticMeshComponent* C = A->GetStaticMeshComponent(); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(Sfera);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(false); C->bAffectDistanceFieldLighting = false; C->bAffectDynamicIndirectLighting = false;
		C->SetCanEverAffectNavigation(false); C->LDMaxDrawDistance = 0.f; C->SetCullDistance(0.f); C->bNeverDistanceCull = true; C->SetBoundsScale(1.f);
		A->SetActorScale3D(FVector(10000.f));   /* sfera base di raggio 50 cm -> 5 km */
		UMaterialInstanceDynamic* M = UMaterialInstanceDynamic::Create(Mat, A);
		if (!M) { A->Destroy(); GcScegliSfondo(false, TEXT("istanza del cielo")); return; }
		C->SetMaterial(0, M);
		GcCupola = A; GcMid = M; GcUltimo = -1;
	}
	const int32 B = FMath::Clamp((F - 1) / 10, 0, 9); const FGcStrato& S = GcStrati[B];
	if (UMaterialInstanceDynamic* M = GcMid.Get()) {
		if (GcUltimo != B) {
			UTexture2D* T = LoadObject<UTexture2D>(nullptr, *FString::Printf(
				TEXT("/Game/LaGola/Cieli/T_Cielo_%s.T_Cielo_%s"), S.Tex, S.Tex), nullptr, LOAD_NoWarn | LOAD_Quiet);
			if (!T) { GcScegliSfondo(false, S.Tex); return; }
			M->SetTextureParameterValue(TEXT("Cielo"), T);
			GcUltimo = B;
		}
		const FVector Sd = GolaCieloSoleDir(F);
		M->SetScalarParameterValue(TEXT("Tipo"), S.Tipo); M->SetScalarParameterValue(TEXT("Luce"), S.Luce);
		M->SetScalarParameterValue(TEXT("Giro"), 0.f);   /* il sole della foto coincide con SoleEl/SoleAz (misurati sulle foto) */
		M->SetVectorParameterValue(TEXT("Tinta"), S.Tinta); M->SetVectorParameterValue(TEXT("Accento"), S.Accento);
		M->SetVectorParameterValue(TEXT("SoleDir"), FLinearColor(Sd.X, Sd.Y, Sd.Z, 0.f));
		// il sole viene da dove il cielo ha la sua luce
		for (TActorIterator<ADirectionalLight> It(W); It; ++It) { if (It->GetRootComponent() && It->GetRootComponent()->Mobility != EComponentMobility::Movable) It->GetRootComponent()->SetMobility(EComponentMobility::Movable);
			It->SetActorRotation((-Sd).Rotation()); }
	}
	else { GcScegliSfondo(false, TEXT("materiale dinamico")); return; }
	GcScegliSfondo(true, nullptr);
	UE_LOG(LogTemp, Log, TEXT("[Gola] cielo dello strato %d: %s (tipo %.0f)"), B, S.Tex, S.Tipo);
}

// la cupola segue la camera: lontano dall'origine (Cripte grandi, interni a X = 200000) la camera finiva fuori dalla sfera e il cielo era nero
void GolaCieloSegui(UWorld* W)
{
	extern void GolaFinestreVespro(UWorld* Mondo);
	GolaFinestreVespro(W);
	AStaticMeshActor* A = GcCupola.Get(); if (!W || !A || A->GetWorld() != W || A->IsHidden()) return;
	if (APlayerController* PC = W->GetFirstPlayerController()) if (PC->PlayerCameraManager) A->SetActorLocation(PC->PlayerCameraManager->GetCameraLocation());
}
