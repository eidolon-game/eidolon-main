// GolaVfx: effetti di colpo, parata, morte, magia, aura, sangue; scossa della camera e hit-stop.
// Budget (GTX 1660 Ti): max 40 effetti vivi (pool riciclato), max 6 lampi di luce insieme (senza ombre, raggio <= 400),
// max 4 schegge per effetto, niente effetti oltre 5000 cm dalla camera, quantità ridotta con Effetti a qualità bassa.
// Console: gola.Vfx 0 spegne tutto (per confronti di prestazioni), gola.VfxLuci 0 spegne solo i lampi.
#include "GolaVfx.h"
#include "GolaCharacter.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Particles/ParticleSystem.h"
#include "Particles/ParticleSystemComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Engine/CollisionProfile.h"
#include "Materials/MaterialInterface.h"
#include "Kismet/GameplayStatics.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/WorldSettings.h"
#include "UObject/UnrealType.h"
#include "UObject/UObjectGlobals.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformTime.h"
#include "Containers/Ticker.h"
#include "Scalability.h"
#include "Materials/MaterialInstanceDynamic.h"

// ---------------------------------------------------------------- impostazioni
static int32 GolaVfx_On = 1;
static FAutoConsoleVariableRef GolaVfx_CVarOn(TEXT("gola.Vfx"), GolaVfx_On, TEXT("Effetti di combattimento GolaVfx (0 = spenti)"));
static int32 GolaVfx_LuciOn = 1;
static FAutoConsoleVariableRef GolaVfx_CVarLuci(TEXT("gola.VfxLuci"), GolaVfx_LuciOn, TEXT("Lampi di luce degli effetti GolaVfx (0 = spenti)"));
static constexpr int32 GolaVfx_MaxVivi = 40;
static constexpr int32 GolaVfx_MaxLuci = 6;
static constexpr float GolaVfx_DistMax = 5000.f;

// percorsi degli asset già nel progetto
static const TCHAR* GolaVfx_PTorcia   = TEXT("/Game/MedievalDungeon/Particles/P_Torch_Fire.P_Torch_Fire");
static const TCHAR* GolaVfx_PBrace    = TEXT("/Game/MedievalDungeon/Particles/P_Pit_Fire.P_Pit_Fire");
static const TCHAR* GolaVfx_PScintille= TEXT("/Game/SoulCave/EffectsMobile/Sparks/ParticleSystems/P_WeldSparks.P_WeldSparks");
static const TCHAR* GolaVfx_PPolvere  = TEXT("/Game/SoulCave/Effects/Particles/Dust/P_DustFlow_Mobile.P_DustFlow_Mobile");
static const TCHAR* GolaVfx_PNebbia   = TEXT("/Game/SoulCave/Effects/Particles/Snow/P_Mist_Unlit_Still2.P_Mist_Unlit_Still2");
static const TCHAR* GolaVfx_PSpruzzo  = TEXT("/Game/SoulCave/EffectsMobile/Water/ParticleSystems/P_WaterSplash_Foam_Light_Mobile.P_WaterSplash_Foam_Light_Mobile");
static const TCHAR* GolaVfx_PSpruzzoG = TEXT("/Game/SoulCave/EffectsMobile/Water/ParticleSystems/P_WaterSplash_Foam.P_WaterSplash_Foam");
static const TCHAR* GolaVfx_PGocce    = TEXT("/Game/SoulCave/EffectsMobile/Water/ParticleSystems/P_WaterDrips_Anim.P_WaterDrips_Anim");
static const TCHAR* GolaVfx_PVapore   = TEXT("/Game/SoulCave/EffectsMobile/Steam/ParticleSystems/P_Steam_Jet_Emissive_Subtle.P_Steam_Jet_Emissive_Subtle");
static const TCHAR* GolaVfx_NFuoco    = TEXT("/Game/TorchFire/FX/NS_TorchFire_Standard.NS_TorchFire_Standard");
static const TCHAR* GolaVfx_NMagia    = TEXT("/Game/TorchFire/FX/NS_TorchFire_Magic.NS_TorchFire_Magic");
static const TCHAR* GolaVfx_NGhiaccio = TEXT("/Game/TorchFire/FX/NS_TorchFire_Ice.NS_TorchFire_Ice");
static const TCHAR* GolaVfx_NSelvaggio= TEXT("/Game/TorchFire/FX/NS_TorchFire_Wild.NS_TorchFire_Wild");
static const TCHAR* GolaVfx_Cubo      = TEXT("/Engine/BasicShapes/Cube.Cube");

/** Aspetto di ogni elemento. Mat = M_VFX_<Mat> (gli stessi abbinamenti della scia dell'arma in GolaCharacter.cpp). */
struct FGolaVfxElemDef {
	FLinearColor Col; const TCHAR* Mat;
	const TCHAR* PartColpo; const TCHAR* PartImpatto; const TCHAR* PartAura;
	const TCHAR* MeshImpatto; float ImpS0, ImpS1; bool bAlSuolo;   // forma dell'impatto della magia e se va appoggiata a terra
	const TCHAR* MeshAura;
};
static const FGolaVfxElemDef& GolaVfx_Elem(int32 VxE) {
	static const FGolaVfxElemDef VxTab[9] = {
		/* Fuoco  */ { FLinearColor(1.f, 0.45f, 0.12f), TEXT("Fuoco"),    GolaVfx_PTorcia,    GolaVfx_PBrace,     GolaVfx_NFuoco,     TEXT("Colonna_Fuoco"),     0.25f, 0.55f, true,  nullptr },
		/* Gelo   */ { FLinearColor(0.5f, 0.8f, 1.f),   TEXT("Ghiaccio"), GolaVfx_PNebbia,    GolaVfx_NGhiaccio,  GolaVfx_NGhiaccio,  TEXT("Spuntoni_Ghiaccio"), 0.35f, 0.75f, true,  nullptr },
		/* Tuono  */ { FLinearColor(0.65f, 0.75f, 1.f), TEXT("Fulmine"),  GolaVfx_PScintille, GolaVfx_PScintille, GolaVfx_PScintille, TEXT("Fulmine"),           0.4f,  0.8f,  true,  nullptr },
		/* Vento  */ { FLinearColor(0.8f, 1.f, 0.9f),   TEXT("Scia"),     GolaVfx_PPolvere,   GolaVfx_PPolvere,   GolaVfx_PPolvere,   TEXT("Onda_Urto"),         0.3f,  1.4f,  true,  nullptr },
		/* Sacro  */ { FLinearColor(1.f, 0.88f, 0.55f), TEXT("Cura"),     nullptr,            nullptr,            nullptr,            TEXT("Colonna_Fuoco"),     0.2f,  0.5f,  true,  TEXT("Anello_Cura") },
		/* Vuoto  */ { FLinearColor(0.45f, 0.12f, 0.7f), TEXT("Vuoto"),   GolaVfx_PVapore,    GolaVfx_NMagia,     GolaVfx_NMagia,     TEXT("Bocca_Vuoto"),       0.3f,  0.9f,  true,  nullptr },
		/* Acqua  */ { FLinearColor(0.25f, 0.55f, 1.f), TEXT("Ghiaccio"), GolaVfx_PSpruzzo,   GolaVfx_PSpruzzoG,  GolaVfx_PGocce,     TEXT("Onda_Urto"),         0.3f,  1.2f,  true,  nullptr },
		/* Erba   */ { FLinearColor(0.45f, 0.95f, 0.35f), TEXT("Cura"),   nullptr,            GolaVfx_NSelvaggio, GolaVfx_NSelvaggio, TEXT("Anello_Cura"),       0.3f,  1.4f,  true,  nullptr },
		/* Fisico */ { FLinearColor(1.f, 0.75f, 0.45f), TEXT("Fuoco"),    nullptr,            GolaVfx_PPolvere,   nullptr,            TEXT("Onda_Urto"),         0.3f,  1.0f,  true,  nullptr },
	};
	return VxTab[(VxE >= 0 && VxE < 8) ? VxE : 8];
}
FLinearColor GolaVfx_Colore(int32 Elemento) { return GolaVfx_Elem(Elemento).Col; }

// ---------------------------------------------------------------- caricamento (AddToRoot: mai liberati dal GC mentre in uso)
static UObject* GolaVfx_Carica(const FString& VxPath, UClass* VxCls) {
	static TMap<FString, UObject*> VxCache; static TSet<FString> VxMancano;
	if (UObject** VxF = VxCache.Find(VxPath)) return *VxF;
	if (VxMancano.Contains(VxPath)) return nullptr;
	UObject* VxO = StaticLoadObject(VxCls, nullptr, *VxPath, nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (VxO) { VxO->AddToRoot(); VxCache.Add(VxPath, VxO); } else VxMancano.Add(VxPath);
	return VxO;
}
static UStaticMesh* GolaVfx_Mesh(const TCHAR* VxNome) {
	if (!VxNome || !*VxNome) return nullptr;
	const FString VxP = VxNome[0] == TEXT('/') ? FString(VxNome) : FString::Printf(TEXT("/Game/LaGola/VFX/SM_VFX_%s.SM_VFX_%s"), VxNome, VxNome);
	return Cast<UStaticMesh>(GolaVfx_Carica(VxP, UStaticMesh::StaticClass()));
}
// (13 nov) Gli M_VFX_* importati da Blender sono OPACHI: nel collaudo fendenti e onde erano lastre bianche piene.
// Ogni effetto ora usa un'istanza di M_VFX_Additivo (luce che si somma, a due facce) col colore del suo materiale.
UMaterialInterface* GolaVfxAdditivo(const FString& NomeMat) {
	static TMap<FString, UMaterialInstanceDynamic*> Cache; if (UMaterialInstanceDynamic** Tr = Cache.Find(NomeMat)) return *Tr;
	if (NomeMat.Contains(TEXT("Sangue"))) return nullptr;   // il sangue resta opaco (gocce scure)
	UMaterialInterface* Base = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/VFX/M_VFX_Additivo.M_VFX_Additivo"), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!Base) return nullptr;
	struct FC { const TCHAR* K; FLinearColor C; float F; };
	static const FC T[] = { { TEXT("Pericolo"), FLinearColor(1.f, 0.06f, 0.03f), 0.7f }, { TEXT("Fuoco_Freddo"), FLinearColor(0.35f, 0.75f, 1.f), 3.f }, { TEXT("Fuoco"), FLinearColor(1.f, 0.42f, 0.1f), 4.f }, { TEXT("Meteora_Lava"), FLinearColor(1.f, 0.35f, 0.05f), 4.f },
		{ TEXT("Ghiaccio"), FLinearColor(0.55f, 0.85f, 1.f), 2.5f }, { TEXT("Fulmine"), FLinearColor(0.6f, 0.75f, 1.f), 5.f }, { TEXT("Scia"), FLinearColor(0.8f, 1.f, 0.85f), 1.6f },
		{ TEXT("Cura"), FLinearColor(1.f, 0.85f, 0.5f), 2.5f }, { TEXT("Vuoto"), FLinearColor(0.5f, 0.12f, 0.8f), 2.5f }, { TEXT("Ombra"), FLinearColor(0.35f, 0.1f, 0.5f), 1.5f },
		{ TEXT("Rune"), FLinearColor(1.f, 0.75f, 0.35f), 2.5f }, { TEXT("Onda"), FLinearColor(0.9f, 0.85f, 0.75f), 1.2f }, { TEXT("Fendente"), FLinearColor(1.f, 0.9f, 0.75f), 1.4f },
		{ TEXT("Lame"), FLinearColor(0.85f, 0.9f, 1.f), 1.6f }, { TEXT("Scudo"), FLinearColor(0.6f, 0.8f, 1.f), 1.2f }, { TEXT("Catene"), FLinearColor(0.7f, 0.6f, 0.5f), 1.2f },
		{ TEXT("Tentacoli"), FLinearColor(0.4f, 0.1f, 0.5f), 1.5f }, { TEXT("Bocca"), FLinearColor(0.6f, 0.1f, 0.2f), 1.5f }, { TEXT("Sfera"), FLinearColor(0.8f, 0.7f, 1.f), 2.f },
		{ TEXT("Mano"), FLinearColor(0.6f, 0.55f, 0.5f), 1.5f }, { TEXT("Meteora_Roccia"), FLinearColor(0.8f, 0.5f, 0.3f), 1.5f } };
	FLinearColor C(1.f, 0.85f, 0.7f); float Fz = 1.5f; for (const FC& X : T) if (NomeMat.Contains(X.K)) { C = X.C; Fz = X.F; break; }
	UMaterialInstanceDynamic* Mi = UMaterialInstanceDynamic::Create(Base, GetTransientPackage()); Mi->SetVectorParameterValue(TEXT("Colore"), C); Mi->SetScalarParameterValue(TEXT("Forza"), Fz * 0.3f);   /* (13 nov) con la forza piena e l'esposizione dei piani chiusi gli effetti diventavano lastre bianche */
	Mi->AddToRoot(); Cache.Add(NomeMat, Mi); return Mi;
}
static UMaterialInterface* GolaVfx_Mat(const TCHAR* VxNome) {
	if (!VxNome || !*VxNome) return nullptr;
	const FString VxP = VxNome[0] == TEXT('/') ? FString(VxNome) : FString::Printf(TEXT("/Game/LaGola/VFX/M_VFX_%s.M_VFX_%s"), VxNome, VxNome);
	if (UMaterialInterface* VxAdd = GolaVfxAdditivo(FString(VxNome))) return VxAdd;   /* (13 nov) additivo, non lastre bianche */
	return Cast<UMaterialInterface>(GolaVfx_Carica(VxP, UMaterialInterface::StaticClass()));
}

// ---------------------------------------------------------------- Niagara per riflessione (niente dipendenza dal modulo Niagara)
static void GolaVfx_ChiamaUFunc(UObject* VxO, const TCHAR* VxNome, UObject* VxArgObj, bool bVxArg) {
	UFunction* VxF = VxO ? VxO->FindFunction(FName(VxNome)) : nullptr;
	if (!VxF || VxF->ParmsSize > 256) return;
	alignas(16) uint8 VxBuf[256]; FMemory::Memzero(VxBuf, sizeof(VxBuf));
	for (TFieldIterator<FProperty> VxIt(VxF); VxIt && VxIt->HasAnyPropertyFlags(CPF_Parm); ++VxIt) {
		FProperty* VxP = *VxIt; VxP->InitializeValue_InContainer(VxBuf);
		if (FObjectPropertyBase* VxOp = CastField<FObjectPropertyBase>(VxP)) VxOp->SetObjectPropertyValue_InContainer(VxBuf, VxArgObj);
		else if (FBoolProperty* VxBp = CastField<FBoolProperty>(VxP)) VxBp->SetPropertyValue_InContainer(VxBuf, bVxArg);
	}
	VxO->ProcessEvent(VxF, VxBuf);
}
static UClass* GolaVfx_ClasseNiagara() {
	static UClass* VxCls = nullptr; static bool bVxProvato = false;
	if (!bVxProvato) { bVxProvato = true;
		VxCls = FindObject<UClass>(nullptr, TEXT("/Script/Niagara.NiagaraComponent"));
		if (!VxCls) VxCls = LoadObject<UClass>(nullptr, TEXT("/Script/Niagara.NiagaraComponent"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (VxCls && !VxCls->IsChildOf(UFXSystemComponent::StaticClass())) VxCls = nullptr;
		if (VxCls) VxCls->AddToRoot(); }
	return VxCls;
}

// particelle fermate che aspettano di sparire: se un sistema in loop non finisce mai da solo, lo si distrugge dopo 3 s
struct FGolaVfxCoda { TWeakObjectPtr<UFXSystemComponent> C; double Fine = 0.0; };
static TArray<FGolaVfxCoda> GolaVfx_CodaArr;
static void GolaVfx_InCoda(UFXSystemComponent* VxC) { if (VxC) { FGolaVfxCoda VxQ; VxQ.C = VxC; VxQ.Fine = FPlatformTime::Seconds() + 3.0; GolaVfx_CodaArr.Add(VxQ); } }
static void GolaVfx_PulisciCoda() {
	const double VxOra = FPlatformTime::Seconds();
	for (int32 i = GolaVfx_CodaArr.Num() - 1; i >= 0; --i) { UFXSystemComponent* VxC = GolaVfx_CodaArr[i].C.Get();
		if (!VxC) { GolaVfx_CodaArr.RemoveAtSwap(i); continue; }
		if (VxOra >= GolaVfx_CodaArr[i].Fine) { VxC->DestroyComponent(); GolaVfx_CodaArr.RemoveAtSwap(i); } }
}

static UFXSystemComponent* GolaVfx_CreaParticelle(AActor* VxOwn, const TCHAR* VxPath, float VxScala, const FRotator& VxRot) {
	if (!VxOwn || !VxPath || !VxOwn->GetRootComponent()) return nullptr;
	UFXSystemAsset* VxFx = Cast<UFXSystemAsset>(GolaVfx_Carica(VxPath, UFXSystemAsset::StaticClass()));
	if (!VxFx) return nullptr;
	if (UParticleSystem* VxPs = Cast<UParticleSystem>(VxFx))
		return UGameplayStatics::SpawnEmitterAttached(VxPs, VxOwn->GetRootComponent(), NAME_None, FVector::ZeroVector, VxRot, FVector(VxScala), EAttachLocation::KeepRelativeOffset, true, EPSCPoolMethod::None, true);
	UClass* VxCls = GolaVfx_ClasseNiagara(); if (!VxCls) return nullptr;
	UFXSystemComponent* VxC = NewObject<UFXSystemComponent>(VxOwn, VxCls, NAME_None, RF_Transient);
	if (!VxC) return nullptr;
	VxC->bAutoActivate = false;
	GolaVfx_ChiamaUFunc(VxC, TEXT("SetAutoDestroy"), nullptr, true);
	GolaVfx_ChiamaUFunc(VxC, TEXT("SetAsset"), VxFx, true);
	VxC->SetupAttachment(VxOwn->GetRootComponent()); VxC->SetRelativeRotation(VxRot); VxC->SetRelativeScale3D(FVector(VxScala));
	VxC->SetCastShadow(false); VxC->RegisterComponent(); VxC->Activate(true);
	return VxC;
}

// ---------------------------------------------------------------- attore riciclato
static TArray<TWeakObjectPtr<AGolaVfxBurst>> GolaVfx_Pool;   // effetti di tutti i mondi (quelli dei livelli chiusi diventano nulli e si tolgono)
AGolaVfxBurst::AGolaVfxBurst() {
	PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.bStartWithTickEnabled = false;
	SetCanBeDamaged(false);
	Radice = CreateDefaultSubobject<USceneComponent>(TEXT("Radice")); RootComponent = Radice; Radice->SetMobility(EComponentMobility::Movable);
	auto VxPrep = [](UStaticMeshComponent* VxC) {
		VxC->SetMobility(EComponentMobility::Movable);
		VxC->SetCollisionProfileName(UCollisionProfile::NoCollision_ProfileName); VxC->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		VxC->SetGenerateOverlapEvents(false); VxC->CanCharacterStepUpOn = ECB_No; VxC->SetCastShadow(false);
		VxC->bReceivesDecals = false; VxC->SetVisibility(false); };
	Forma = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Forma")); Forma->SetupAttachment(Radice); VxPrep(Forma);
	for (int32 i = 0; i < 4; i++) { UStaticMeshComponent* VxS = CreateDefaultSubobject<UStaticMeshComponent>(*FString::Printf(TEXT("Scheggia%d"), i)); VxS->SetupAttachment(Radice); VxPrep(VxS); Schegge.Add(VxS); SVel[i] = FVector::ZeroVector; }
	Luce = CreateDefaultSubobject<UPointLightComponent>(TEXT("Luce")); Luce->SetupAttachment(Radice);
	Luce->SetMobility(EComponentMobility::Movable); Luce->SetCastShadows(false); Luce->SetAttenuationRadius(300.f); Luce->SetIntensity(0.f); Luce->SetVisibility(false);
	SetActorEnableCollision(false);
}
bool AGolaVfxBurst::LuceAccesa() const { return bAcceso && Luce && Luce->IsVisible(); }

void AGolaVfxBurst::Avvia(const FVector& Pos, const FGolaVfxDesc& D) {
	SetActorLocationAndRotation(Pos, FRotator::ZeroRotator);
	T = 0.f; bAcceso = true; bLoopOn = D.bLoop; bPulsaOn = D.bPulsa; float VxDur = 0.05f;
	// forma principale
	Forma->SetVisibility(false);
	if (UStaticMesh* VxM = GolaVfx_Mesh(D.Mesh)) {
		Forma->SetStaticMesh(VxM); Forma->EmptyOverrideMaterials();
		if (UMaterialInterface* VxMi = GolaVfx_Mat(D.Mat)) for (int32 i = 0; i < Forma->GetNumMaterials(); i++) Forma->SetMaterial(i, VxMi);
		Forma->SetRenderCustomDepth(D.bSangue); if (D.bSangue) Forma->SetCustomDepthStencilValue(1);
		Forma->SetRelativeLocationAndRotation(FVector::ZeroVector, D.Rot); Forma->SetRelativeScale3D(FVector(FMath::Max(0.001f, D.S0)));
		FS0 = D.S0; FS1 = D.S1; DurF = FMath::Max(0.02f, D.DurForma); SpinY = D.Spin; Forma->SetVisibility(true); VxDur = FMath::Max(VxDur, DurF); }
	// lampo
	Luce->SetVisibility(false); LI0 = 0.f;
	if (D.LuceI > 0.f && GolaVfx_LuciOn) {
		int32 VxAccese = 0; for (const TWeakObjectPtr<AGolaVfxBurst>& VxW : GolaVfx_Pool) { const AGolaVfxBurst* VxO = VxW.Get(); if (VxO && VxO != this && VxO->GetWorld() == GetWorld() && VxO->LuceAccesa()) VxAccese++; }
		if (VxAccese < GolaVfx_MaxLuci || D.bLoop) {
			LI0 = D.LuceI; LDur = FMath::Max(0.03f, D.LuceDur); bSfarf = D.bSfarfalla;
			Luce->SetLightColor(D.LuceCol); Luce->SetAttenuationRadius(FMath::Min(400.f, D.LuceR)); Luce->SetIntensity(LI0); Luce->SetVisibility(true);
			VxDur = FMath::Max(VxDur, LDur); } }
	// particelle
	bPartViva = false;
	if (D.Particella) if (UFXSystemComponent* VxP = GolaVfx_CreaParticelle(this, D.Particella, D.PartScala, D.PartRot)) {
		Particelle = VxP; bPartViva = true; PDur = FMath::Max(0.05f, D.PartDur); VxDur = FMath::Max(VxDur, PDur); }
	// schegge
	NSch = 0;
	const int32 VxQual = Scalability::GetQualityLevels().EffectsQuality;
	const int32 VxN = FMath::Clamp(VxQual <= 0 ? D.NSchegge / 2 : D.NSchegge, 0, 4);
	if (VxN > 0) if (UStaticMesh* VxCubo = GolaVfx_Mesh(GolaVfx_Cubo)) {
		UMaterialInterface* VxMs = GolaVfx_Mat(D.MatSchegge ? D.MatSchegge : D.Mat);
		const FVector VxDir = D.SchDir.GetSafeNormal(UE_SMALL_NUMBER, FVector::UpVector);
		SSc = D.SchScala; SDur = FMath::Max(0.05f, D.SchDur); SGrav = D.SchGrav;
		for (int32 i = 0; i < VxN; i++) { UStaticMeshComponent* VxS = Schegge[i]; if (!VxS) continue;
			VxS->SetStaticMesh(VxCubo); VxS->EmptyOverrideMaterials(); if (VxMs) VxS->SetMaterial(0, VxMs);
			VxS->SetRenderCustomDepth(D.bSangue); if (D.bSangue) VxS->SetCustomDepthStencilValue(1);
			VxS->SetRelativeLocationAndRotation(FVector::ZeroVector, FRotator(FMath::FRandRange(0.f, 360.f), FMath::FRandRange(0.f, 360.f), 0.f));
			VxS->SetRelativeScale3D(FVector(SSc, SSc * 0.6f, SSc * 1.8f)); VxS->SetVisibility(true);
			SVel[i] = FMath::VRandCone(VxDir, FMath::DegreesToRadians(55.f)) * D.SchVel * FMath::FRandRange(0.6f, 1.2f); NSch++; }
		if (NSch > 0) VxDur = FMath::Max(VxDur, SDur); }
	Durata = VxDur;
	SeguiA = D.Segui; bSegue = D.Segui != nullptr; Off = D.Segui ? Pos - D.Segui->GetActorLocation() : FVector::ZeroVector;
	SetActorTickEnabled(true);
}

void AGolaVfxBurst::Spegni() {
	bAcceso = false; bLoopOn = false; bSegue = false; SeguiA.Reset();
	if (Forma) Forma->SetVisibility(false);
	for (UStaticMeshComponent* VxS : Schegge) if (VxS) VxS->SetVisibility(false);
	if (Luce) { Luce->SetIntensity(0.f); Luce->SetVisibility(false); }
	if (Particelle) { Particelle->Deactivate(); Particelle->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform); GolaVfx_InCoda(Particelle); Particelle = nullptr; }
	bPartViva = false; NSch = 0;
	SetActorTickEnabled(false);
}

void AGolaVfxBurst::Tick(float Dt) {
	Super::Tick(Dt);
	if (!bAcceso) { SetActorTickEnabled(false); return; }
	T += Dt;
	if (bSegue) { AActor* VxSg = SeguiA.Get(); if (!VxSg || VxSg->IsActorBeingDestroyed()) { Spegni(); return; } SetActorLocation(VxSg->GetActorLocation() + Off); }
	// forma: cresce (ease-out), poi sparisce; in loop pulsa
	if (Forma && Forma->IsVisible()) {
		if (T < DurF) { const float VxK = T / DurF; const float VxE = 1.f - FMath::Square(1.f - VxK); Forma->SetRelativeScale3D(FVector(FMath::Max(0.001f, FMath::Lerp(FS0, FS1, VxE)))); }
		else if (bLoopOn) Forma->SetRelativeScale3D(FVector(FS1 * (bPulsaOn ? 1.f + 0.08f * FMath::Sin(T * 5.f) : 1.f)));
		else Forma->SetVisibility(false);
		if (SpinY != 0.f) Forma->AddRelativeRotation(FRotator(0.f, SpinY * Dt, 0.f)); }
	// schegge: volano, cadono, rimpiccioliscono
	for (int32 i = 0; i < NSch; i++) { UStaticMeshComponent* VxS = Schegge[i]; if (!VxS || !VxS->IsVisible()) continue;
		if (T >= SDur) { VxS->SetVisibility(false); continue; }
		SVel[i].Z -= SGrav * Dt; VxS->SetRelativeLocation(VxS->GetRelativeLocation() + SVel[i] * Dt);
		const float VxK = 1.f - 0.75f * (T / SDur); VxS->SetRelativeScale3D(FVector(SSc, SSc * 0.6f, SSc * 1.8f) * VxK); }
	// lampo: cala col quadrato; il fulmine sfarfalla
	if (Luce && Luce->IsVisible()) {
		const float VxFl = bSfarf ? (FMath::FRand() < 0.45f ? 0.25f : 1.f) : 1.f;
		if (bLoopOn) Luce->SetIntensity(LI0 * (0.85f + 0.15f * FMath::Sin(T * 7.f)) * VxFl);
		else if (T >= LDur) Luce->SetVisibility(false);
		else Luce->SetIntensity(LI0 * FMath::Square(1.f - T / LDur) * VxFl); }
	// particelle: fermate a tempo (anche i sistemi in loop delle torce), poi si spengono da sole
	if (bPartViva && !bLoopOn && T >= PDur && Particelle) {
		Particelle->Deactivate(); Particelle->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform); GolaVfx_InCoda(Particelle); Particelle = nullptr; bPartViva = false; }
	if (!bLoopOn && T >= Durata) Spegni();
}

// ---------------------------------------------------------------- pool
static AGolaVfxBurst* GolaVfx_Prendi(UWorld* Mondo) {
	GolaVfx_PulisciCoda();
	AGolaVfxBurst* VxVecchio = nullptr; float VxAv = -1.f; int32 VxVivi = 0;
	for (int32 i = GolaVfx_Pool.Num() - 1; i >= 0; --i) { AGolaVfxBurst* VxB = GolaVfx_Pool[i].Get();
		if (!VxB || VxB->IsActorBeingDestroyed()) { GolaVfx_Pool.RemoveAtSwap(i); continue; }
		if (VxB->GetWorld() != Mondo) continue;
		if (!VxB->Acceso()) return VxB;
		VxVivi++; if (!VxB->InLoop() && VxB->Avanzamento() > VxAv) { VxAv = VxB->Avanzamento(); VxVecchio = VxB; } }
	if (VxVivi >= GolaVfx_MaxVivi) { if (VxVecchio) { VxVecchio->Spegni(); return VxVecchio; } return nullptr; }   // pieno: si ricicla quello più vicino alla fine
	FActorSpawnParameters VxSp; VxSp.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn; VxSp.ObjectFlags |= RF_Transient;
	AGolaVfxBurst* VxNew = Mondo->SpawnActor<AGolaVfxBurst>(AGolaVfxBurst::StaticClass(), FTransform::Identity, VxSp);
	if (VxNew) GolaVfx_Pool.Add(VxNew);
	return VxNew;
}
static bool GolaVfx_Visibile(UWorld* Mondo, const FVector& VxPos) {
	if (!Mondo || !GolaVfx_On || Mondo->bIsTearingDown || IsRunningDedicatedServer()) return false;
	if (APlayerCameraManager* VxCm = UGameplayStatics::GetPlayerCameraManager(Mondo, 0)) return FVector::DistSquared(VxCm->GetCameraLocation(), VxPos) < FMath::Square(GolaVfx_DistMax);
	return true;
}
AGolaVfxBurst* GolaVfx_Lancia(UWorld* Mondo, const FVector& Pos, const FGolaVfxDesc& D) {
	if (!D.bLoop && !GolaVfx_Visibile(Mondo, Pos)) return nullptr;
	if (D.bLoop && (!Mondo || !GolaVfx_On)) return nullptr;
	AGolaVfxBurst* VxB = GolaVfx_Prendi(Mondo); if (!VxB) return nullptr;
	VxB->Avvia(Pos, D); return VxB;
}
static FVector GolaVfx_Suolo(UWorld* Mondo, const FVector& VxPos) {
	FHitResult VxH; FCollisionQueryParams VxQ(SCENE_QUERY_STAT(GolaVfxSuolo), false);
	if (Mondo && Mondo->LineTraceSingleByChannel(VxH, VxPos + FVector(0, 0, 30), VxPos - FVector(0, 0, 400), ECC_WorldStatic, VxQ)) return VxH.ImpactPoint + FVector(0, 0, 3);
	return VxPos - FVector(0, 0, 85);
}
static bool GolaVfx_Basso() { return Scalability::GetQualityLevels().EffectsQuality <= 0; }

// ---------------------------------------------------------------- effetti
void GolaVfx_Colpo(UWorld* Mondo, const FVector& Pos, const FVector& Normal, int32 Elemento, float Forza, bool bCritico) {
	if (!GolaVfx_Visibile(Mondo, Pos)) return;
	const FGolaVfxElemDef& VxE = GolaVfx_Elem(Elemento);
	const float VxK = FMath::Clamp(0.6f + Forza / 80.f, 0.6f, 1.6f) * (bCritico ? 1.5f : 1.f);
	FGolaVfxDesc VxD;
	VxD.Mesh = TEXT("Sfera"); VxD.Mat = VxE.Mat; VxD.S0 = 0.06f * VxK; VxD.S1 = 0.38f * VxK; VxD.DurForma = 0.14f;
	if (Elemento == GolaVfxElem::Vuoto) { VxD.S0 = 0.4f * VxK; VxD.S1 = 0.03f; VxD.DurForma = 0.2f; }   // il Vuoto implode invece di esplodere
	VxD.LuceCol = VxE.Col; VxD.LuceI = (bCritico ? 6000.f : 2500.f) * (Elemento == GolaVfxElem::Vuoto ? 0.35f : 1.f); VxD.LuceR = bCritico ? 400.f : 260.f; VxD.LuceDur = 0.12f;
	VxD.bSfarfalla = Elemento == GolaVfxElem::Tuono;
	VxD.Particella = Elemento < 0 ? (bCritico ? GolaVfx_PScintille : nullptr) : VxE.PartColpo; VxD.PartScala = 0.35f * VxK; VxD.PartDur = 0.25f;
	VxD.NSchegge = bCritico ? 4 : 2; VxD.MatSchegge = Elemento < 0 ? TEXT("Fuoco") : VxE.Mat; VxD.SchDir = Normal.GetSafeNormal(UE_SMALL_NUMBER, FVector::UpVector) + FVector(0, 0, 0.5f);
	VxD.SchVel = 380.f * VxK; VxD.SchScala = 0.035f; VxD.SchDur = 0.3f;
	if (Elemento == GolaVfxElem::Gelo) { VxD.NSchegge = 4; VxD.SchScala = 0.06f; VxD.SchDur = 0.5f; }   // schegge di ghiaccio più grosse
	GolaVfx_Lancia(Mondo, Pos, VxD);
	if (bCritico) {   // anello di taglio sul critico + scossa + hit-stop
		FGolaVfxDesc VxR; VxR.Mesh = TEXT("Onda_Urto"); VxR.Mat = VxE.Mat; VxR.Rot = Normal.IsNearlyZero() ? FRotator::ZeroRotator : FRotator(Normal.Rotation().Pitch + 90.f, Normal.Rotation().Yaw, 0.f);
		VxR.S0 = 0.08f; VxR.S1 = 0.55f; VxR.DurForma = 0.18f; GolaVfx_Lancia(Mondo, Pos, VxR);
		GolaVfx_Scossa(Mondo, Pos, 10.f); GolaVfx_HitStop(Mondo, 0.06f, 0.05f); }
}

void GolaVfx_Parata(UWorld* Mondo, const FVector& Pos, const FVector& VersoAttaccante, bool bPerfetta) {
	if (!GolaVfx_Visibile(Mondo, Pos)) return;
	const FVector VxV = VersoAttaccante.GetSafeNormal(UE_SMALL_NUMBER, FVector::ForwardVector);
	FGolaVfxDesc VxD;
	VxD.Mesh = TEXT("Onda_Urto"); VxD.Mat = bPerfetta ? TEXT("Cura") : TEXT("Scia"); VxD.Rot = FRotator(VxV.Rotation().Pitch + 90.f, VxV.Rotation().Yaw, 0.f);
	VxD.S0 = 0.05f; VxD.S1 = bPerfetta ? 0.9f : 0.45f; VxD.DurForma = bPerfetta ? 0.22f : 0.15f;
	VxD.LuceCol = bPerfetta ? FLinearColor(1.f, 0.9f, 0.6f) : FLinearColor(1.f, 0.95f, 0.85f); VxD.LuceI = bPerfetta ? 7000.f : 3000.f; VxD.LuceR = bPerfetta ? 400.f : 250.f; VxD.LuceDur = bPerfetta ? 0.18f : 0.1f;
	VxD.Particella = GolaVfx_PScintille; VxD.PartScala = bPerfetta ? 0.6f : 0.35f; VxD.PartDur = 0.2f; VxD.PartRot = VxV.Rotation();
	VxD.NSchegge = bPerfetta ? 4 : 3; VxD.MatSchegge = TEXT("Fuoco"); VxD.SchDir = VxV + FVector(0, 0, 0.6f); VxD.SchVel = 520.f; VxD.SchScala = 0.03f; VxD.SchDur = 0.35f;
	GolaVfx_Lancia(Mondo, Pos, VxD);
	GolaVfx_Scossa(Mondo, Pos, bPerfetta ? 12.f : 5.f);
	if (bPerfetta) GolaVfx_HitStop(Mondo, 0.08f, 0.05f);
}

void GolaVfx_Morte(UWorld* Mondo, const FVector& Pos, int32 Elemento, float Scala, bool bGrande) {
	if (!GolaVfx_Visibile(Mondo, Pos)) return;
	const FGolaVfxElemDef& VxE = GolaVfx_Elem(Elemento); const float VxS = FMath::Clamp(Scala, 0.4f, 4.f);
	const FVector VxSuolo = GolaVfx_Suolo(Mondo, Pos);
	FGolaVfxDesc VxD;   // polvere che si alza da terra + anello basso
	VxD.Mesh = TEXT("Onda_Urto"); VxD.Mat = Elemento < 0 ? TEXT("Scia") : VxE.Mat; VxD.S0 = 0.2f * VxS; VxD.S1 = (bGrande ? 2.6f : 0.9f) * VxS; VxD.DurForma = bGrande ? 0.6f : 0.35f;
	VxD.Particella = GolaVfx_PPolvere; VxD.PartScala = 0.5f * VxS; VxD.PartDur = bGrande ? 1.2f : 0.5f;
	VxD.LuceCol = VxE.Col; VxD.LuceI = bGrande ? 8000.f : 1800.f; VxD.LuceR = bGrande ? 400.f : 250.f; VxD.LuceDur = bGrande ? 0.45f : 0.15f;
	GolaVfx_Lancia(Mondo, VxSuolo, VxD);
	if (Elemento >= 0 && !GolaVfx_Basso()) {   // la firma dell'elemento che l'ha ucciso (Sacro e Vuoto hanno già la loro scena in OnKilledFoe)
		if (Elemento != GolaVfxElem::Sacro && Elemento != GolaVfxElem::Vuoto) {
			FGolaVfxDesc VxM; VxM.Mesh = VxE.MeshImpatto; VxM.Mat = VxE.Mat; VxM.S0 = VxE.ImpS0 * VxS * 0.7f; VxM.S1 = VxE.ImpS1 * VxS * 0.7f; VxM.DurForma = 0.5f;
			VxM.Particella = VxE.PartImpatto; VxM.PartScala = 0.45f * VxS; VxM.PartDur = 0.6f;
			GolaVfx_Lancia(Mondo, VxE.bAlSuolo ? VxSuolo : Pos, VxM); } }
	if (bGrande) {   // padroni: brace che resta, onda grande, camera che trema
		FGolaVfxDesc VxB; VxB.Particella = GolaVfx_PBrace; VxB.PartScala = 1.2f; VxB.PartDur = 2.5f; GolaVfx_Lancia(Mondo, VxSuolo, VxB);
		GolaVfx_Scossa(Mondo, Pos, 20.f, 3000.f); }
}

void GolaVfx_MagiaLancio(UWorld* Mondo, const FVector& Pos, const FVector& Dir, int32 Elemento, bool bForte) {
	if (!GolaVfx_Visibile(Mondo, Pos)) return;
	const FGolaVfxElemDef& VxE = GolaVfx_Elem(Elemento);
	FGolaVfxDesc VxD;   // bagliore nella mano
	VxD.Mesh = TEXT("Sfera"); VxD.Mat = VxE.Mat; VxD.S0 = 0.05f; VxD.S1 = bForte ? 0.45f : 0.22f; VxD.DurForma = 0.18f;
	VxD.LuceCol = VxE.Col; VxD.LuceI = bForte ? 5000.f : 2500.f; VxD.LuceR = bForte ? 400.f : 220.f; VxD.LuceDur = bForte ? 0.3f : 0.15f; VxD.bSfarfalla = Elemento == GolaVfxElem::Tuono;
	VxD.Particella = VxE.PartColpo ? VxE.PartColpo : VxE.PartAura; VxD.PartScala = bForte ? 0.4f : 0.22f; VxD.PartDur = 0.25f; VxD.PartRot = Dir.Rotation();
	VxD.NSchegge = bForte ? 3 : 0; VxD.SchDir = Dir; VxD.SchVel = 600.f; VxD.SchScala = 0.03f; VxD.SchDur = 0.25f; VxD.SchGrav = 200.f;
	GolaVfx_Lancia(Mondo, Pos, VxD);
	if (bForte) {   // cerchio runico ai piedi
		FGolaVfxDesc VxC; VxC.Mesh = TEXT("Cerchio_Runico"); VxC.Mat = VxE.Mat; VxC.S0 = 0.3f; VxC.S1 = 0.9f; VxC.DurForma = 0.5f; VxC.Spin = 120.f;
		GolaVfx_Lancia(Mondo, GolaVfx_Suolo(Mondo, Pos), VxC); }
}

void GolaVfx_MagiaImpatto(UWorld* Mondo, const FVector& Pos, int32 Elemento, float Raggio) {
	if (!GolaVfx_Visibile(Mondo, Pos)) return;
	const FGolaVfxElemDef& VxE = GolaVfx_Elem(Elemento); const float VxK = FMath::Clamp(Raggio / 420.f, 0.35f, 2.5f);
	const FVector VxSuolo = GolaVfx_Suolo(Mondo, Pos);
	FGolaVfxDesc VxD;   // forma dell'elemento (colonna, spuntoni, fulmine, onda, bocca...)
	VxD.Mesh = VxE.MeshImpatto; VxD.Mat = VxE.Mat; VxD.S0 = VxE.ImpS0 * VxK; VxD.S1 = VxE.ImpS1 * VxK; VxD.DurForma = Elemento == GolaVfxElem::Tuono ? 0.22f : 0.45f;
	if (Elemento == GolaVfxElem::Vento) VxD.Spin = 360.f;
	VxD.LuceCol = VxE.Col; VxD.LuceI = (Elemento == GolaVfxElem::Vuoto ? 1500.f : 5000.f) * FMath::Min(1.5f, VxK + 0.3f); VxD.LuceR = 400.f; VxD.LuceDur = Elemento == GolaVfxElem::Tuono ? 0.25f : 0.2f;
	VxD.bSfarfalla = Elemento == GolaVfxElem::Tuono;
	VxD.Particella = VxE.PartImpatto; VxD.PartScala = 0.6f * VxK; VxD.PartDur = 0.6f;
	VxD.NSchegge = GolaVfx_Basso() ? 0 : 4; VxD.MatSchegge = VxE.Mat; VxD.SchDir = FVector::UpVector; VxD.SchVel = 500.f * VxK; VxD.SchScala = Elemento == GolaVfxElem::Gelo ? 0.07f : 0.04f; VxD.SchDur = 0.5f;
	GolaVfx_Lancia(Mondo, VxE.bAlSuolo ? VxSuolo : Pos, VxD);
	FGolaVfxDesc VxS;   // nucleo sul bersaglio
	VxS.Mesh = TEXT("Sfera"); VxS.Mat = VxE.Mat; VxS.S0 = 0.1f * VxK; VxS.S1 = 0.7f * VxK; VxS.DurForma = 0.2f;
	if (Elemento == GolaVfxElem::Vuoto) { VxS.S0 = 0.8f * VxK; VxS.S1 = 0.05f; VxS.DurForma = 0.3f; }
	if (Elemento == GolaVfxElem::Sacro) { VxS.Mesh = TEXT("Anello_Cura"); VxS.S0 = 0.3f * VxK; VxS.S1 = 1.4f * VxK; VxS.DurForma = 0.5f; VxS.Spin = 40.f; }
	GolaVfx_Lancia(Mondo, Elemento == GolaVfxElem::Sacro ? VxSuolo : Pos, VxS);
	if (Raggio >= 400.f) GolaVfx_Scossa(Mondo, Pos, 9.f);
}

AGolaVfxBurst* GolaVfx_Aura(AActor* A, int32 Elemento) {
	if (!A || !A->GetWorld()) return nullptr;
	const FGolaVfxElemDef& VxE = GolaVfx_Elem(Elemento);
	FGolaVfxDesc VxD; VxD.bLoop = true; VxD.Segui = A;
	VxD.LuceCol = VxE.Col; VxD.LuceI = Elemento == GolaVfxElem::Vuoto ? 500.f : 1200.f; VxD.LuceR = 260.f; VxD.bSfarfalla = Elemento == GolaVfxElem::Tuono;
	VxD.Particella = GolaVfx_Basso() ? nullptr : VxE.PartAura; VxD.PartScala = 0.35f;
	if (VxE.MeshAura) { VxD.Mesh = VxE.MeshAura; VxD.Mat = VxE.Mat; VxD.S0 = 0.1f; VxD.S1 = 0.55f; VxD.DurForma = 0.4f; VxD.Spin = 40.f; VxD.bPulsa = true; }
	const FVector VxPos = A->GetActorLocation() - FVector(0, 0, A->GetSimpleCollisionHalfHeight() * 0.9f);   // ai piedi
	return GolaVfx_Lancia(A->GetWorld(), VxPos, VxD);
}
void GolaVfx_AuraSpegni(AGolaVfxBurst* Aura) { if (IsValid(Aura) && Aura->InLoop()) Aura->Spegni();   /* solo se è ancora un'aura: un effetto riciclato nel frattempo non si tocca */ }

void GolaVfx_Sangue(UWorld* Mondo, const FVector& Pos, const FVector& Dir, float Quantita) {
	if (!GolaVfx_Visibile(Mondo, Pos)) return;
	const float VxQ = FMath::Clamp(Quantita, 0.f, 1.f);
	FGolaVfxDesc VxD; VxD.bSangue = true;
	VxD.Mesh = TEXT("Sfera"); VxD.Mat = TEXT("Fendente_Sangue"); VxD.S0 = 0.04f; VxD.S1 = 0.12f + 0.15f * VxQ; VxD.DurForma = 0.12f;
	VxD.NSchegge = 2 + FMath::RoundToInt(2.f * VxQ); VxD.MatSchegge = TEXT("Fendente_Sangue"); VxD.SchDir = Dir.GetSafeNormal(UE_SMALL_NUMBER, FVector::UpVector) + FVector(0, 0, 0.4f);
	VxD.SchVel = 300.f + 200.f * VxQ; VxD.SchScala = 0.03f + 0.02f * VxQ; VxD.SchDur = 0.55f; VxD.SchGrav = 1800.f;
	GolaVfx_Lancia(Mondo, Pos, VxD);
}

void GolaVfx_Scossa(UWorld* Mondo, const FVector& Pos, float Forza, float Raggio) {
	if (!Mondo || !GolaVfx_On) return;
	AGolaCharacter* VxP = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(Mondo, 0)); if (!VxP) return;
	const float VxA = 1.f - FMath::Clamp(FVector::Dist(VxP->GetActorLocation(), Pos) / FMath::Max(1.f, Raggio), 0.f, 1.f);
	if (VxA > 0.05f) VxP->Kick(Forza * VxA, 0.1f + 0.1f * VxA);
}

void GolaVfx_HitStop(UWorld* Mondo, float Dur, float Dilatazione) {
	if (!Mondo || !GolaVfx_On || Mondo->bIsTearingDown) return;
	if (!FMath::IsNearlyEqual(UGameplayStatics::GetGlobalTimeDilation(Mondo), 1.f, 0.001f)) return;   // c'è già un rallentatore (parata, schivata perfetta): non sovrapporre
	static double VxUltimo = 0.0; const double VxOra = FPlatformTime::Seconds(); if (VxOra - VxUltimo < 0.25) return; VxUltimo = VxOra;   // non a raffica
	UGameplayStatics::SetGlobalTimeDilation(Mondo, Dilatazione);
	const float VxDil = UGameplayStatics::GetGlobalTimeDilation(Mondo);   // quella vera (clampata dai WorldSettings)
	TWeakObjectPtr<UWorld> VxW = Mondo;
	FTSTicker::GetCoreTicker().AddTicker(TEXT("GolaVfxHitStop"), FMath::Max(0.01f, Dur), [VxW, VxDil](float) {   // tempo REALE: un timer del mondo, rallentato, durerebbe 20 volte tanto
		if (UWorld* VxX = VxW.Get()) if (!VxX->bIsTearingDown && FMath::IsNearlyEqual(UGameplayStatics::GetGlobalTimeDilation(VxX), VxDil, 0.0005f)) UGameplayStatics::SetGlobalTimeDilation(VxX, 1.f);
		return false; });
}
