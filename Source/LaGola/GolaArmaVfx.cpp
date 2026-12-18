// =====================================================================================
//  GolaArmaVfx (20 nov) — l'arma che si vede.
//  Brendon: "non ci sono fulmini se la spada è di fulmine… vorrei che fosse visivamente bello".
//  - L'elemento più forte dell'arma in mano (>= 8 punti) vive SEMPRE sulla lama: bagliore sovrapposto alla mesh,
//    una luce che respira o sfarfalla e particelle proprie dell'elemento (braci che salgono, brina che cade,
//    archi di fulmine che saltano lungo la lama, vortici di vento, pulviscolo sacro, fumo del Vuoto, gocce, spore).
//  - Ogni fendente lascia una SCIA vera: un nastro (ProceduralMesh) tra base e punta della lama negli ultimi istanti,
//    del colore dell'elemento (pallida se l'arma non ne ha).
//  Tutto è parametrico (tabella GArvDef): quando arriveranno effetti Niagara migliori si cambia solo la tabella/le mesh.
//  Prefisso Arv: unity build, niente nomi uguali ad altri .cpp.
// =====================================================================================
#include "GolaCharacter.h"
#include "GolaGear.h"
#include "ProceduralMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/StaticMesh.h"
#include "HAL/IConsoleManager.h"
#include "Particles/ParticleSystem.h"
#include "Particles/ParticleSystemComponent.h"
#include "Kismet/GameplayStatics.h"
#include "UObject/UnrealType.h"

static int32 GArvOn = 1;
static FAutoConsoleVariableRef GArvCVar(TEXT("gola.ArmaVfx"), GArvOn, TEXT("Elemento visibile sull'arma e scia dei fendenti (0 = spenti)"));
static int32 GArvProva = -1;
static FAutoConsoleVariableRef GArvCVarProva(TEXT("gola.ArmaVfxElem"), GArvProva, TEXT("Prova: forza l elemento mostrato sull arma (0-7, -1 = quello vero)"));

namespace {
	// Tipo: 0 braci, 1 brina, 2 fulmine, 3 vento, 4 sacro, 5 vuoto, 6 acqua, 7 erba
	struct FArvElem { FLinearColor Col; float Bagliore; float Su; float Lato; float Freq; float Vita; float Sz; float LuceI; };
	const FArvElem GArvDef[8] = {
		{ FLinearColor(1.f, 0.38f, 0.08f),  0.9f,  70.f, 18.f, 38.f, 0.55f, 1.6f, 380.f },   // Fuoco: braci che salgono
		{ FLinearColor(0.55f, 0.85f, 1.f),  0.7f, -14.f, 10.f, 22.f, 0.9f,  1.3f,  220.f },   // Gelo: brina che scende piano
		{ FLinearColor(0.62f, 0.75f, 1.f),  1.1f,   0.f, 40.f, 18.f, 0.18f, 0.9f, 520.f },   // Tuono: scintille rapide + archi
		{ FLinearColor(0.75f, 1.f, 0.85f),  0.45f, 10.f, 60.f, 40.f, 0.6f,  1.3f,  140.f },   // Vento: girano attorno alla lama
		{ FLinearColor(1.f, 0.85f, 0.45f),  0.85f, 22.f,  6.f, 20.f, 1.1f,  1.2f, 320.f },   // Sacro: pulviscolo d'oro lento
		{ FLinearColor(0.5f, 0.12f, 0.8f),  0.75f,-26.f, 12.f, 24.f, 0.8f,  1.2f,  160.f },   // Vuoto: fumo viola che cola giù
		{ FLinearColor(0.3f, 0.6f, 1.f),    0.6f, -90.f,  6.f, 16.f, 0.5f,  1.f,   170.f },   // Acqua: gocce che cadono
		{ FLinearColor(0.45f, 0.95f, 0.35f),0.55f,  14.f, 16.f, 16.f, 1.2f,  1.2f,  160.f } };// Erba: spore che fluttuano
	const FLinearColor GArvPallido(1.f, 0.92f, 0.8f);
	constexpr int32 GArvNPart = 26, GArvNArco = 7;

	struct FArvStato {
		TWeakObjectPtr<AGolaCharacter> P;
		TArray<TWeakObjectPtr<UStaticMeshComponent>> Part; TArray<FVector> PartV; TArray<float> PartT, PartVita, PartSz;
		TArray<TWeakObjectPtr<UStaticMeshComponent>> Arco;
		TWeakObjectPtr<UPointLightComponent> Luce;
		TWeakObjectPtr<UProceduralMeshComponent> Scia;
		TWeakObjectPtr<UMaterialInstanceDynamic> MatPart, MatScia, MatArco, MatOver;
		TArray<FVector> SciaA, SciaB; TArray<float> SciaT;
		bool bMaterialeAssente = false;
		int32 Elem = -2; float Acc = 0.f, ArcoT = 0.f, Tempo = 0.f; bool bArcoOn = false; float SciaFine = -1.f;
	};
	FArvStato GArv;
	// particelle vere del progetto (Niagara di TorchFire, Cascade di SoulCave) agganciate lungo la lama: si cambiano qui quando arriveranno effetti migliori
	const TCHAR* GArvFx[8] = { TEXT("/Game/TorchFire/FX/NS_TorchFire_Standard.NS_TorchFire_Standard"), TEXT("/Game/TorchFire/FX/NS_TorchFire_Ice.NS_TorchFire_Ice"),
		TEXT("/Game/SoulCave/EffectsMobile/Sparks/ParticleSystems/P_WeldSparks.P_WeldSparks"), nullptr, TEXT("/Game/TorchFire/FX/NS_TorchFire_Standard.NS_TorchFire_Standard"),
		TEXT("/Game/TorchFire/FX/NS_TorchFire_Magic.NS_TorchFire_Magic"), TEXT("/Game/SoulCave/EffectsMobile/Water/ParticleSystems/P_WaterDrips_Anim.P_WaterDrips_Anim"), TEXT("/Game/TorchFire/FX/NS_TorchFire_Wild.NS_TorchFire_Wild") };
	const float GArvFxScala[8] = { 0.42f, 0.36f, 0.55f, 0.f, 0.2f, 0.34f, 0.5f, 0.3f };
	TArray<TWeakObjectPtr<UFXSystemComponent>> GArvFxC;
	void ArvChiama(UObject* O, const TCHAR* Nome, UObject* Arg, bool bArg) {
		UFunction* F = O ? O->FindFunction(FName(Nome)) : nullptr; if (!F || F->ParmsSize > 256) return;
		alignas(16) uint8 Buf[256]; FMemory::Memzero(Buf, sizeof(Buf));
		for (TFieldIterator<FProperty> It(F); It && It->HasAnyPropertyFlags(CPF_Parm); ++It) { FProperty* Pr = *It; Pr->InitializeValue_InContainer(Buf);
			if (FObjectPropertyBase* Op = CastField<FObjectPropertyBase>(Pr)) Op->SetObjectPropertyValue_InContainer(Buf, Arg); else if (FBoolProperty* Bp = CastField<FBoolProperty>(Pr)) Bp->SetPropertyValue_InContainer(Buf, bArg); }
		O->ProcessEvent(F, Buf);
	}
	UFXSystemComponent* ArvFx(USceneComponent* Su, const TCHAR* Path, const FVector& Rel, float Scala) {
		if (!Su || !Path) return nullptr;
		UFXSystemAsset* Fx = LoadObject<UFXSystemAsset>(nullptr, Path, nullptr, LOAD_NoWarn | LOAD_Quiet); if (!Fx) return nullptr;
		if (UParticleSystem* Ps = Cast<UParticleSystem>(Fx)) return UGameplayStatics::SpawnEmitterAttached(Ps, Su, NAME_None, Rel, FRotator::ZeroRotator, FVector(Scala), EAttachLocation::KeepRelativeOffset, false, EPSCPoolMethod::None, true);
		static UClass* NiCls = LoadObject<UClass>(nullptr, TEXT("/Script/Niagara.NiagaraComponent"), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!NiCls || !NiCls->IsChildOf(UFXSystemComponent::StaticClass())) return nullptr;
		UFXSystemComponent* C = NewObject<UFXSystemComponent>(Su->GetOwner(), NiCls, NAME_None, RF_Transient); if (!C) return nullptr;
		C->bAutoActivate = false; ArvChiama(C, TEXT("SetAsset"), Fx, true);
		C->SetupAttachment(Su); C->SetRelativeLocation(Rel); C->SetUsingAbsoluteScale(true); C->SetWorldScale3D(FVector(Scala)); C->SetCastShadow(false); C->RegisterComponent(); C->Activate(true);
		return C;
	}
	void ArvFxVia() { for (auto& C : GArvFxC) if (C.IsValid()) C->DestroyComponent(); GArvFxC.Reset(); }

	UMaterialInstanceDynamic* ArvMat(AGolaCharacter* P, FLinearColor C, float Forza) {
		if (GArv.bMaterialeAssente) return nullptr;
		static TWeakObjectPtr<UMaterialInterface> MatAdditivo;
		UMaterialInterface* Base = MatAdditivo.Get();
		if (!Base) Base = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/VFX/M_VFX_Additivo.M_VFX_Additivo"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!Base) {
			GArv.bMaterialeAssente = true;
			UE_LOG(LogTemp, Display, TEXT("[Gola] Materiale additivo non disponibile. Resto degli effetti attivo."));
			return nullptr;
		}
		MatAdditivo = Base;
		UMaterialInstanceDynamic* M = UMaterialInstanceDynamic::Create(Base, P); M->SetVectorParameterValue(TEXT("Colore"), C); M->SetScalarParameterValue(TEXT("Forza"), Forza); return M;
	}
	UStaticMeshComponent* ArvPezzo(AGolaCharacter* P, UStaticMesh* Mesh) {
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(P); C->SetStaticMesh(Mesh); C->SetMobility(EComponentMobility::Movable);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(false); C->bReceivesDecals = false; C->SetGenerateOverlapEvents(false);
		C->SetUsingAbsoluteLocation(true); C->SetUsingAbsoluteRotation(true); C->SetUsingAbsoluteScale(true);
		C->RegisterComponent(); C->SetVisibility(false); return C;
	}
	// base e punta della lama in coordinate del mondo (dall'ingombro della mesh: l'asse più lungo, la punta è il capo lontano dall'impugnatura)
	bool ArvLama(UStaticMeshComponent* W, FVector& Base, FVector& Punta) {
		if (!W || !W->GetStaticMesh() || W->bHiddenInGame || !W->IsVisible()) return false;
		const FBox B = W->GetStaticMesh()->GetBoundingBox(); const FVector E = B.GetExtent(), C = B.GetCenter();
		int32 Ax = 0; if (E.Y > E[Ax]) Ax = 1; if (E.Z > E[Ax]) Ax = 2;
		FVector A0 = C, A1 = C; A0[Ax] = B.Min[Ax]; A1[Ax] = B.Max[Ax];
		if (A0.SizeSquared() > A1.SizeSquared()) Swap(A0, A1);   // A0 vicino all'impugnatura (origine della mesh), A1 la punta
		const FTransform T = W->GetComponentTransform();
		Base = T.TransformPosition(FMath::Lerp(A0, A1, 0.22f)); Punta = T.TransformPosition(A1);
		return FVector::DistSquared(Base, Punta) > 25.f;
	}
	void ArvSpegniTutto() {
		for (auto& C : GArv.Part) if (C.IsValid()) C->SetVisibility(false);
		for (auto& C : GArv.Arco) if (C.IsValid()) C->SetVisibility(false);
		if (GArv.Luce.IsValid()) GArv.Luce->SetVisibility(false);
		if (GArv.Scia.IsValid()) GArv.Scia->ClearAllMeshSections();
		ArvFxVia(); GArv.Elem = -2;
		GArv.SciaA.Reset(); GArv.SciaB.Reset(); GArv.SciaT.Reset();
	}
	void ArvSegmento(UStaticMeshComponent* C, const FVector& A, const FVector& B, float Spess) {
		const FVector D = B - A; const float L = D.Size(); if (L < 0.5f) { C->SetVisibility(false); return; }
		C->SetWorldLocationAndRotation((A + B) * 0.5f, D.Rotation()); C->SetWorldScale3D(FVector(L / 100.f, Spess, Spess)); C->SetVisibility(true);
	}
}

void GolaArmaVfxTick(AGolaCharacter* P, float Dt) {
	if (!P || !P->GetWorld()) return;
	if (GArv.P.Get() != P) { GArv = FArvStato(); GArv.P = P; }
	UStaticMeshComponent* W = P->WeaponMesh;
	FVector Base, Punta;
	if (!GArvOn || P->bBodyHidden || !ArvLama(W, Base, Punta)) { ArvSpegniTutto(); return; }
	GArv.Tempo += Dt;
	// elemento più forte dell'arma in mano
	int32 El = -1; float Ev = 0.f;
	if (FGolaArma* A = P->ArmaInMano()) { const FGolaArmaValori V = A->Totale(); for (int32 e = 0; e < GOLA_NELEM; e++) if (V.Elem[e] > Ev) { Ev = V.Elem[e]; El = e; } }
	if (Ev < 8.f) El = -1;
	if (GArvProva >= 0 && GArvProva < 8) { El = GArvProva; Ev = 60.f; }
	const float Pot = El >= 0 ? FMath::Clamp(0.55f + Ev / 120.f, 0.55f, 1.3f) : 0.f;   // più punti = effetto più ricco
	// creazione pigra dei pezzi
	static UStaticMesh* Cubo = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
	static UStaticMesh* Sfera = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	if (!Cubo || !Sfera) return;
	if (GArv.Part.Num() == 0) {
		for (int32 i = 0; i < GArvNPart; i++) { GArv.Part.Add(ArvPezzo(P, Sfera)); GArv.PartV.Add(FVector::ZeroVector); GArv.PartT.Add(1.f); GArv.PartVita.Add(0.f); GArv.PartSz.Add(1.f); }
		for (int32 i = 0; i < GArvNArco; i++) GArv.Arco.Add(ArvPezzo(P, Cubo));
		UPointLightComponent* L = NewObject<UPointLightComponent>(P); L->SetMobility(EComponentMobility::Movable); L->SetCastShadows(false); L->SetAttenuationRadius(280.f); L->SetIntensity(0.f);
		L->RegisterComponent(); L->SetUsingAbsoluteLocation(true); L->SetVisibility(false); GArv.Luce = L;
		UProceduralMeshComponent* S = NewObject<UProceduralMeshComponent>(P); S->SetCollisionEnabled(ECollisionEnabled::NoCollision); S->SetCastShadow(false); S->bUseAsyncCooking = true;
		S->SetUsingAbsoluteLocation(true); S->SetUsingAbsoluteRotation(true); S->SetUsingAbsoluteScale(true); S->RegisterComponent(); S->SetWorldTransform(FTransform::Identity); GArv.Scia = S;
	}
	// materiali dell'elemento (si rifanno quando cambia l'arma o l'elemento)
	const FLinearColor Col = El >= 0 ? GArvDef[El].Col : GArvPallido;
	if (El != GArv.Elem || (!GArv.bMaterialeAssente && (!GArv.MatPart.IsValid() || !GArv.MatScia.IsValid()))) {
		GArv.Elem = El;
		GArv.MatPart = ArvMat(P, Col, El >= 0 ? 1.4f : 0.6f); GArv.MatScia = ArvMat(P, Col, El >= 0 ? 0.3f : 0.12f); GArv.MatArco = ArvMat(P, FLinearColor(0.85f, 0.9f, 1.f), 2.6f);
		GArv.MatOver = El >= 0 ? ArvMat(P, Col, GArvDef[El].Bagliore * 0.2f) : nullptr;
		for (auto& C : GArv.Part) if (C.IsValid()) { C->SetMaterial(0, GArv.MatPart.Get()); C->SetVisibility(false); }
		for (auto& C : GArv.Arco) if (C.IsValid()) C->SetMaterial(0, GArv.MatArco.Get());
		if (GArv.Scia.IsValid()) GArv.Scia->SetMaterial(0, GArv.MatScia.Get());
		W->SetOverlayMaterial(GArv.MatOver.Get());   // la lama stessa si accende del colore dell'elemento
		for (float& T : GArv.PartT) T = 1.f;
		ArvFxVia();
		if (El >= 0 && GArvFx[El] && W->GetStaticMesh()) { const FBox Bx = W->GetStaticMesh()->GetBoundingBox(); const FVector Ex = Bx.GetExtent(), Cx = Bx.GetCenter(); int32 Ax = 0; if (Ex.Y > Ex[Ax]) Ax = 1; if (Ex.Z > Ex[Ax]) Ax = 2;
			FVector L0 = Cx, L1 = Cx; L0[Ax] = Bx.Min[Ax]; L1[Ax] = Bx.Max[Ax]; if (L0.SizeSquared() > L1.SizeSquared()) Swap(L0, L1);
			for (const float U : { 0.5f, 0.9f }) if (UFXSystemComponent* Fc = ArvFx(W, GArvFx[El], FMath::Lerp(L0, L1, U), GArvFxScala[El] * (U > 0.8f ? 0.8f : 1.f))) GArvFxC.Add(Fc); }
	}
	const FVector Asse = Punta - Base; const float Lung = Asse.Size(); const FVector Dir = Asse / FMath::Max(1.f, Lung);
	FVector Perp1 = FVector::CrossProduct(Dir, FVector::UpVector); if (Perp1.SizeSquared() < 0.01f) Perp1 = FVector::CrossProduct(Dir, FVector::RightVector); Perp1.Normalize();
	const FVector Perp2 = FVector::CrossProduct(Dir, Perp1);
	// ---- bagliore che respira (o sfarfalla, per il fulmine)
	if (GArv.MatOver.IsValid() && El >= 0) {
		const float Resp = El == 2 ? (FMath::FRand() < 0.25f ? 1.6f : 0.6f) : 0.8f + 0.2f * FMath::Sin(GArv.Tempo * (El == 0 ? 9.f : 3.f));
		GArv.MatOver->SetScalarParameterValue(TEXT("Forza"), GArvDef[El].Bagliore * 0.2f * Resp * Pot);   /* (20 nov) a 0.35 la lama era una spada laser bianca */
	}
	// ---- luce sulla lama
	if (UPointLightComponent* L = GArv.Luce.Get()) {
		if (El >= 0) { const float Fl = El == 0 ? 0.75f + 0.25f * FMath::PerlinNoise1D(GArv.Tempo * 7.f) * 2.f : El == 2 ? (GArv.bArcoOn ? 1.5f : 0.35f) : 0.85f + 0.15f * FMath::Sin(GArv.Tempo * 2.f);
			L->SetWorldLocation(Base + Asse * 0.6f); L->SetLightColor(Col); L->SetIntensity(GArvDef[El].LuceI * 0.75f * Pot * FMath::Max(0.1f, Fl)); L->SetVisibility(true); }
		else L->SetVisibility(false);
	}
	// Senza il materiale additivo restano la luce e gli effetti esterni. Evita geometrie opache.
	if (GArv.bMaterialeAssente) return;
	// ---- particelle dell'elemento
	if (El >= 0) {
		const FArvElem& D = GArvDef[El];
		GArv.Acc += Dt * D.Freq * Pot * (P->bAttacking ? 1.8f : 1.f);
		while (GArv.Acc >= 1.f) { GArv.Acc -= 1.f;
			int32 Li = -1; for (int32 i = 0; i < GArv.PartT.Num(); i++) if (GArv.PartT[i] >= 1.f) { Li = i; break; } if (Li < 0) break;
			const float U = FMath::FRandRange(0.05f, 1.f); const FVector Pos = Base + Asse * U + (Perp1 * FMath::FRandRange(-1.f, 1.f) + Perp2 * FMath::FRandRange(-1.f, 1.f)) * 1.5f;
			const FVector Lat = (Perp1 * FMath::FRandRange(-1.f, 1.f) + Perp2 * FMath::FRandRange(-1.f, 1.f)).GetSafeNormal() * D.Lato * FMath::FRandRange(0.4f, 1.f);
			GArv.PartV[Li] = FVector(0, 0, D.Su * FMath::FRandRange(0.6f, 1.2f)) + Lat; GArv.PartT[Li] = 0.f; GArv.PartVita[Li] = D.Vita * FMath::FRandRange(0.7f, 1.3f); GArv.PartSz[Li] = D.Sz * FMath::FRandRange(0.6f, 1.2f);
			if (UStaticMeshComponent* C = GArv.Part[Li].Get()) { C->SetWorldLocation(Pos); C->SetVisibility(true); } }
		for (int32 i = 0; i < GArv.Part.Num(); i++) { UStaticMeshComponent* C = GArv.Part[i].Get(); if (!C) continue;
			if (GArv.PartT[i] >= 1.f) { if (C->IsVisible()) C->SetVisibility(false); continue; }
			GArv.PartT[i] += Dt / FMath::Max(0.05f, GArv.PartVita[i]); const float Tt = FMath::Min(1.f, GArv.PartT[i]);
			FVector V = GArv.PartV[i];
			if (El == 3) V = V + FVector::CrossProduct(FVector::UpVector, (C->GetComponentLocation() - (Base + Asse * 0.5f))).GetSafeNormal() * 90.f;   // vento: gira attorno alla lama
			if (El == 7) V += FVector(FMath::Sin(GArv.Tempo * 3.f + i), FMath::Cos(GArv.Tempo * 2.5f + i), 0.f) * 12.f;                      // spore: ondeggiano
			C->SetWorldLocation(C->GetComponentLocation() + V * Dt);
			const float Sz = GArv.PartSz[i] * (El == 5 ? (0.6f + Tt * 1.4f) : (1.f - Tt)) * 0.016f;   // il fumo del Vuoto si allarga, il resto si spegne
			if (El == 0 || El == 2 || El == 6) { const FVector Vn = V.GetSafeNormal(); C->SetWorldRotation(Vn.Rotation()); C->SetWorldScale3D(FVector(Sz * (El == 6 ? 2.2f : 3.f), Sz * 0.6f, Sz * 0.6f)); }   // scintille e gocce allungate nel moto
			else C->SetWorldScale3D(FVector(Sz)); }
	} else for (auto& C : GArv.Part) if (C.IsValid() && C->IsVisible()) C->SetVisibility(false);
	// ---- archi di fulmine: una spezzata che salta lungo la lama, rifatta ogni 50-90 ms, a raffiche
	GArv.ArcoT -= Dt;
	if (El == 2) {
		if (GArv.ArcoT <= 0.f) { GArv.ArcoT = FMath::FRandRange(0.05f, 0.09f); GArv.bArcoOn = FMath::FRand() < (P->bAttacking ? 0.9f : 0.6f);
			if (GArv.bArcoOn) { const float U0 = FMath::FRandRange(0.f, 0.5f), U1 = FMath::FRandRange(0.55f, 1.05f); const bool bFuori = FMath::FRand() < 0.35f;   // a volte l'arco salta fuori dalla lama
				FVector Prev = Base + Asse * U0;
				for (int32 k = 0; k < GArv.Arco.Num(); k++) { const float Fk = (k + 1.f) / GArv.Arco.Num();
					FVector Nx = Base + Asse * FMath::Lerp(U0, U1, Fk) + (Perp1 * FMath::FRandRange(-1.f, 1.f) + Perp2 * FMath::FRandRange(-1.f, 1.f)) * (bFuori ? 14.f * FMath::Sin(Fk * PI) + 3.f : 4.f);
					if (UStaticMeshComponent* C = GArv.Arco[k].Get()) ArvSegmento(C, Prev, Nx, FMath::FRandRange(0.007f, 0.013f) * Pot);
					Prev = Nx; } }
			else for (auto& C : GArv.Arco) if (C.IsValid()) C->SetVisibility(false); }
	} else for (auto& C : GArv.Arco) if (C.IsValid() && C->IsVisible()) C->SetVisibility(false);
	// ---- scia del fendente: base e punta degli ultimi 0,14 s, nastro che si assottiglia verso il passato
	const float Ora = GArv.Tempo;
	if (P->bAttacking) GArv.SciaFine = Ora + 0.06f;
	if (Ora < GArv.SciaFine) { GArv.SciaA.Add(Base); GArv.SciaB.Add(Punta); GArv.SciaT.Add(Ora); }
	while (GArv.SciaT.Num() && Ora - GArv.SciaT[0] > 0.09f) { GArv.SciaA.RemoveAt(0); GArv.SciaB.RemoveAt(0); GArv.SciaT.RemoveAt(0); }
	if (UProceduralMeshComponent* S = GArv.Scia.Get()) {
		const int32 N = GArv.SciaT.Num();
		if (N < 2) S->ClearAllMeshSections();
		else { TArray<FVector> Vx; TArray<int32> Tri; Vx.Reserve(N * 2); Tri.Reserve((N - 1) * 6);
			for (int32 i = 0; i < N; i++) { const float Fr = (float)i / (N - 1); /* 0 = il più vecchio */
				const FVector Pt = GArv.SciaB[i], Bs = FMath::Lerp(GArv.SciaA[i], Pt, 0.9f + 0.08f * (1.f - Fr)); Vx.Add(Bs); Vx.Add(Pt);   /* solo la punta: nastro che si stringe verso il passato */ }
			for (int32 i = 0; i < N - 1; i++) { const int32 A0 = i * 2; Tri.Append({ A0, A0 + 2, A0 + 1, A0 + 1, A0 + 2, A0 + 3 }); }
			S->CreateMeshSection(0, Vx, Tri, TArray<FVector>(), TArray<FVector2D>(), TArray<FColor>(), TArray<FProcMeshTangent>(), false);
			if (GArv.MatScia.IsValid()) S->SetMaterial(0, GArv.MatScia.Get()); }
	}
}
