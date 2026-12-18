#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GolaChest.generated.h"
UENUM() enum class EChestContent : uint8 { Item, Key, Mimic, Trap, Materials };
UCLASS()
class LAGOLA_API AGolaChest : public AActor {
	GENERATED_BODY()
public:
	AGolaChest();
	UPROPERTY(VisibleAnywhere) class UStaticMeshComponent* Box;
	UPROPERTY(VisibleAnywhere) class UStaticMeshComponent* Lid;
	bool bBig = false, bOpened = false; EChestContent Content = EChestContent::Item; int32 Floor = 1;
	void Setup(bool bInBig, int32 InFloor, bool bForceKey);
	/** Mode: 0 = apri normalmente, 1 = colpisci prima (sicuro contro mimic/trappole, può rompere l'oggetto), 2 = calcia (apre a distanza) */
	void Open(class AGolaCharacter* P, int32 Mode);
	FString Describe() const;
};
