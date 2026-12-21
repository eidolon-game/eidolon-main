#pragma once

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GolaGameMode.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/PackageName.h"

namespace GolaScudoCenere
{
	void AggiornaPresa(UStaticMeshComponent* Disco);

	// Solo al montaggio dello scudo. La stessa componente ospita anche le armi doppie.
	inline bool ApplicaLegno(UStaticMeshComponent* ManoSinistra)
	{
		const UStaticMesh* ModelloScudo = ManoSinistra ? ManoSinistra->GetStaticMesh() : nullptr;
		if (!ModelloScudo || ModelloScudo->GetPathName() != TEXT("/Game/LaGola/Weapons/SM_W_Scudo.SM_W_Scudo"))
			return false;

		// Risolvi la parte dal materiale di origine, anche se cambia l'ordine degli slot.
		const auto& PartiScudo = ModelloScudo->GetStaticMaterials();
		for (int32 IndiceParte = 0; IndiceParte < PartiScudo.Num(); ++IndiceParte)
		{
			const UMaterialInterface* OriginaleScudo = PartiScudo[IndiceParte].MaterialInterface;
			if (!OriginaleScudo || OriginaleScudo->GetPathName() != TEXT("/Game/LaGola/Weapons/M_W_legno.M_W_legno"))
				continue;
			if (ManoSinistra->GetMaterial(IndiceParte) != OriginaleScudo)
				return false;
			if (!FPackageName::DoesPackageExist(TEXT("/Game/LaGola/Materials/M_GolaSkin4"))
				|| !FPackageName::DoesPackageExist(TEXT("/Game/LaGola/Textures/T_Legno_Case_D")))
				return false;

			// SkinMID proietta in locale. 80 cm di tavola per 1,20 ripetizioni/m.
			// Base nulla conserva il materiale importato se manca la texture.
			UMaterialInstanceDynamic* LegnoScudo = AGolaGameMode::SkinMID(
				ManoSinistra, nullptr, TEXT("Legno_Case"), FLinearColor(1.f, 0.68f, 0.39f, 1.f), 1.20f);
			if (!LegnoScudo) return false;
			LegnoScudo->SetScalarParameterValue(TEXT("Bright"), 2.5f);
			ManoSinistra->SetMaterial(IndiceParte, LegnoScudo);
			return true;
		}
		return false;
	}
}
