#pragma once
#include "CoreMinimal.h"
#include "GolaDialogue.generated.h"

USTRUCT(BlueprintType)
struct FGolaChoice {
	GENERATED_BODY()
	UPROPERTY(BlueprintReadOnly) FString Text;
	UPROPERTY(BlueprintReadOnly) int32 Next = -1;          // node index, -1 = end
	UPROPERTY(BlueprintReadOnly) FString RepRace;           // "Elfi","Orchi","Nani","Umani","Fate","Demoni"
	UPROPERTY(BlueprintReadOnly) int32 RepDelta = 0;
	UPROPERTY(BlueprintReadOnly) FString Flag;              // sets a story flag when chosen
	UPROPERTY(BlueprintReadOnly) FString RequireFlag;       // only shown if flag set
};

USTRUCT(BlueprintType)
struct FGolaNode {
	GENERATED_BODY()
	UPROPERTY(BlueprintReadOnly) FString Speaker;
	UPROPERTY(BlueprintReadOnly) FString Line;
	UPROPERTY(BlueprintReadOnly) TArray<FGolaChoice> Choices;
};

USTRUCT(BlueprintType)
struct FGolaDialogue {
	GENERATED_BODY()
	UPROPERTY(BlueprintReadOnly) FString Id;
	UPROPERTY(BlueprintReadOnly) TArray<FGolaNode> Nodes;
};

/** Static dialogue database: Sela (elfa), Ghorza (orca), Brannock (nano), Oste, Concilio, Maestra di Gilda. */
struct FGolaDialogueDB {
	static FGolaDialogue Get(const FString& Id, const TSet<FString>& Flags, int32 Floor);
};
