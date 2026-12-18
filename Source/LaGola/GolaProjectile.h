#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GolaTypes.h"
#include "GolaProjectile.generated.h"
UCLASS()
class LAGOLA_API AGolaProjectile : public AActor {
	GENERATED_BODY()
public:
	AGolaProjectile();
	virtual void Tick(float Dt) override;
	UPROPERTY(VisibleAnywhere) class UStaticMeshComponent* Mesh;
	FGolaAttackDef Atk; FVector Vel; float Life = 4.f; bool bReflected = false;
	UPROPERTY() AActor* Owner_ = nullptr;
	void SetLook(const TCHAR* Name);   // SM_Proiettile_<Name> da Blender (Spina, Anima, Fuoco, Ghiaccio, Bile); senza, resta la sfera
};
