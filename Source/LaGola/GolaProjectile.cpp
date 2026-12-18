#include "GolaProjectile.h"
#include "GolaCharacter.h"
#include "GolaFoe.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Kismet/GameplayStatics.h"
#include "UObject/ConstructorHelpers.h"
AGolaProjectile::AGolaProjectile() {
	PrimaryActorTick.bCanEverTick = true;
	static ConstructorHelpers::FObjectFinder<UStaticMesh> S(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>("Mesh"); RootComponent = Mesh;
	if (S.Succeeded()) Mesh->SetStaticMesh(S.Object);
	Mesh->SetRelativeScale3D(FVector(0.25f)); Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}
void AGolaProjectile::SetLook(const TCHAR* Name) {
	if (UStaticMesh* SM = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Meshes/SM_Proiettile_%s.SM_Proiettile_%s"), Name, Name))) {
		Mesh->SetStaticMesh(SM); Mesh->EmptyOverrideMaterials(); Mesh->SetRelativeScale3D(FVector(1.f));
	}
}
void AGolaProjectile::Tick(float Dt) {
	Super::Tick(Dt); Life -= Dt; if (Life <= 0) { Destroy(); return; }
	const FVector Next = GetActorLocation() + Vel * Dt;
	FHitResult H; FCollisionQueryParams Q; Q.AddIgnoredActor(this); if (Owner_) Q.AddIgnoredActor(Owner_);
	if (GetWorld()->LineTraceSingleByChannel(H, GetActorLocation(), Next, ECC_WorldStatic, Q)) { Destroy(); return; }
	SetActorLocation(Next);
	if (!bReflected) {
		if (AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0))) {
			if (FVector::Dist(P->GetActorLocation(), GetActorLocation()) < 90.f) {
				// MGR: perfect parry reflects the projectile back
				const bool bWasAttacking = P->bAttacking && P->AttackT <= 0.30f;
				const bool bHit = P->ReceiveHit(Cast<AGolaFoe>(Owner_), Atk, Owner_ ? Owner_->GetActorLocation() : GetActorLocation());
				if (!bHit && bWasAttacking && P->Cls == EGolaClass::Spadaccino && Owner_) { bReflected = true; Vel = (Owner_->GetActorLocation() - GetActorLocation()).GetSafeNormal() * 1600.f; SetActorRotation(Vel.Rotation()); Atk.Damage *= 2.f; Life = 3.f; return; }
				Destroy();
			}
		}
	} else if (AGolaFoe* F = Cast<AGolaFoe>(Owner_)) {
		if (!F->bDead && FVector::Dist(F->GetActorLocation(), GetActorLocation()) < 120.f) { F->Hurt(Atk.Damage, Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0))); Destroy(); }
	}
}
