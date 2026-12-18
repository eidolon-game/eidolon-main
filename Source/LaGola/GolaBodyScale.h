#pragma once
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"

// Alcune esportazioni di SK_Gola_Corpo hanno mesh e animazioni in metri.
// La capsula e gli accessori statici sono gia' in centimetri.
inline float GolaUnitaCorpo(const USkeletalMeshComponent* Corpo)
{
    const USkeletalMesh* Modello = Corpo ? Corpo->GetSkeletalMeshAsset() : nullptr;
    static const FName NomeCorpo(TEXT("SK_Gola_Corpo"));
    if (!Modello || Modello->GetFName() != NomeCorpo) return 1.f;
    const double Altezza = Modello->GetBounds().BoxExtent.Z * 2.0;
    return Altezza >= 1.0 && Altezza <= 2.5 ? 100.f : 1.f;
}

inline FVector GolaScalaAccessori(const USkeletalMeshComponent* Corpo)
{
    return Corpo->GetComponentScale() / GolaUnitaCorpo(Corpo);
}
