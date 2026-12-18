#include "GolaFamiliar.h"
#include "GolaCharacter.h"
#include "GolaFoe.h"
#include "GolaChest.h"
#include "GolaGameMode.h"
#include "Components/StaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Kismet/GameplayStatics.h"
#include "EngineUtils.h"
#include "UObject/ConstructorHelpers.h"

AGolaFamiliar::AGolaFamiliar() {
	PrimaryActorTick.bCanEverTick = true;
	static ConstructorHelpers::FObjectFinder<UStaticMesh> S(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> M(TEXT("/Game/LaGola/M_Gola.M_Gola"));
	Body = CreateDefaultSubobject<UStaticMeshComponent>("Body"); RootComponent = Body; Body->SetStaticMesh(S.Object); Body->SetRelativeScale3D(FVector(0.28f)); Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	if (M.Succeeded()) Body->SetMaterial(0, M.Object);
	Glow = CreateDefaultSubobject<UPointLightComponent>("Glow"); Glow->SetupAttachment(Body); Glow->SetIntensity(1200); Glow->SetAttenuationRadius(700);
}
void AGolaFamiliar::Init(EFamiliarKind K, AGolaCharacter* P) {
	Kind = K; Owner_ = P; FLinearColor C = FLinearColor::White; bModel = false;
	{ const TCHAR* N = K == EFamiliarKind::Corvo ? TEXT("Famiglio_Corvo") : K == EFamiliarKind::Lucciola ? TEXT("Famiglio_Lucciola") : K == EFamiliarKind::Salamandra ? TEXT("Famiglio_Salamandra") : TEXT("Famiglio_Spettro");
	  if (UStaticMesh* SM = GolaMesh(N)) { Body->SetStaticMesh(SM); bModel = true; } }
	switch (K) {
		case EFamiliarKind::Corvo: Name = TEXT("Corvo di Sela"); C = FLinearColor(0.08f,0.08f,0.1f); Glow->SetIntensity(200); Body->SetRelativeScale3D(FVector(0.35f, 0.2f, 0.2f)); break;
		case EFamiliarKind::Lucciola: Name = TEXT("Lucciola Amara"); C = FLinearColor(1.f,0.9f,0.4f); Glow->SetIntensity(3500); Glow->SetLightColor(FLinearColor(1.f,0.85f,0.4f)); Body->SetRelativeScale3D(FVector(0.15f)); break;
		case EFamiliarKind::Salamandra: Name = TEXT("Salamandra di Brannock"); C = FLinearColor(1.f,0.35f,0.05f); Glow->SetLightColor(FLinearColor(1.f,0.4f,0.1f)); Body->SetRelativeScale3D(FVector(0.4f, 0.22f, 0.18f)); break;
		case EFamiliarKind::Spettro: Name = TEXT("Spettro del Grigiore"); C = FLinearColor(0.5f,0.5f,0.6f,0.5f); Glow->SetLightColor(FLinearColor(0.6f,0.6f,0.8f)); Body->SetRelativeScale3D(FVector(0.3f, 0.3f, 0.6f)); break;
	}
	// la scala del switch è per la sfera segnaposto: il modello di Blender ha già le sue proporzioni (e i suoi materiali)
	if (bModel) Body->SetRelativeScale3D(FVector(K == EFamiliarKind::Lucciola ? 1.6f : 0.9f));
	else if (auto* MID = Body->CreateAndSetMaterialInstanceDynamic(0)) MID->SetVectorParameterValue("Color", C);
}
FString AGolaFamiliar::Describe() const {
	switch (Kind) {
		case EFamiliarKind::Corvo: return FString::Printf(TEXT("%s L%d — esplora la mappa (raggio x2), gracchia vicino a chiavi e mimic"), *Name, Level);
		case EFamiliarKind::Lucciola: return FString::Printf(TEXT("%s L%d — luce, +%d vita ogni 5 s, Vuoto -1/min"), *Name, Level, 2 + Level);
		case EFamiliarKind::Salamandra: return FString::Printf(TEXT("%s L%d — morde (%d danni), assorbe un colpo imparabile ogni 20 s%s"), *Name, Level, 6 + Level * 3, bShieldReady ? TEXT(" [pronto]") : TEXT(""));
		default: return FString::Printf(TEXT("%s L%d — Doni x2, ma ti mangia 1 vita/s"), *Name, Level);
	}
}
bool AGolaFamiliar::TryAbsorb() { if (Kind != EFamiliarKind::Salamandra || !bShieldReady) return false; bShieldReady = false; ShieldCd = 20.f; return true; }

void AGolaFamiliar::Tick(float Dt) {
	Super::Tick(Dt); if (!Owner_) return;
	AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this));
	Level = FMath::Max(1, Owner_->Level / 2); if (Owner_->HasPerk("patto_famiglio")) Level = Level * 3 / 2 + 1;
	// follow: hover behind-left shoulder, bobbing
	BobT += Dt; const FVector Target = Owner_->GetActorLocation() + Owner_->GetActorRightVector() * -70.f + Owner_->GetActorForwardVector() * -40.f + FVector(0, 0, 130 + FMath::Sin(BobT * 3.f) * 12.f);
	{ const FVector Prev = GetActorLocation(); SetActorLocation(FMath::VInterpTo(Prev, Target, Dt, 6.f));
	  // guarda dove va (testa del modello verso -Y, come la fauna), da fermo guarda dove guardi tu
	  const FVector Mv = GetActorLocation() - Prev;
	  const float WantYaw = (Mv.SizeSquared2D() > 0.25f ? Mv.Rotation().Yaw : Owner_->GetActorRotation().Yaw) - 90.f;
	  SetActorRotation(FMath::RInterpTo(GetActorRotation(), FRotator(0.f, WantYaw, 0.f), Dt, 5.f));
	  if (Kind == EFamiliarKind::Corvo && bModel) Body->SetRelativeScale3D(FVector(0.9f * (0.55f + 0.45f * FMath::Abs(FMath::Sin(BobT * 9.f))), 0.9f, 0.9f));   // battito d'ali
	}
	if (ShieldCd > 0) { ShieldCd -= Dt; if (ShieldCd <= 0) bShieldReady = true; }
	switch (Kind) {
		case EFamiliarKind::Corvo:
			if (GM && GM->CurrentFloor > 0) { GM->RevealAround(Owner_->GetActorLocation() + Owner_->GetActorForwardVector() * 1200.f); ScoutT -= Dt;
				if (ScoutT <= 0) { ScoutT = 4.f; for (TActorIterator<AGolaChest> It(GetWorld()); It; ++It) if (!It->bOpened && FVector::Dist(It->GetActorLocation(), GetActorLocation()) < 1500 && (It->Content == EChestContent::Key || It->Content == EChestContent::Mimic)) { Owner_->Say(It->Content == EChestContent::Key ? TEXT("Il corvo gracchia: la chiave è vicina.") : TEXT("Il corvo gracchia nervoso: quella cassa respira.")); break; } } }
			break;
		case EFamiliarKind::Lucciola:
			HealT += Dt; if (HealT >= 5.f) { HealT = 0; Owner_->HP = FMath::Min(Owner_->MaxHP * (1.f - Owner_->Lacer / 200.f), Owner_->HP + 2 + Level); Owner_->AddVuoto(-0.08f * 5.f); }
			break;
		case EFamiliarKind::Salamandra:
			BiteCd -= Dt; if (BiteCd <= 0) for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && FVector::Dist(It->GetActorLocation(), Owner_->GetActorLocation()) < 260.f) { It->Hurt(6.f + Level * 3.f, Owner_); if (It->bDead) Owner_->OnKilledFoe(*It); BiteCd = 1.5f; break; }
			break;
		case EFamiliarKind::Spettro:
			Owner_->HP -= Dt; if (Owner_->HP <= 0) Owner_->Die();
			break;
	}
}
