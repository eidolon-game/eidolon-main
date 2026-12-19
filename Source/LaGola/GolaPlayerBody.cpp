// =====================================================================================
//  CORPO DEL GIOCATORE: SK_Gola_Corpo (MakeHuman CC0 → Blender) al posto del manichino.
//  Le 46 morph del creatore vengono pilotate dagli slider di FGolaAppearance; capelli, barba e corna
//  (SM_Capelli_* / SM_Corna_*) si agganciano all'osso della testa; animazioni scelte dallo stato.
// =====================================================================================
#include "GolaCharacter.h"
#include "GolaBodyScale.h"
#include "GolaAppearance.h"
#include "GolaAtelier.h"
#include "GolaGameMode.h"
#include "Kismet/GameplayStatics.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Animation/AnimSequence.h"
#include "AnimationRuntime.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "GolaAnimInstance.h"
float GolaRollDurata(); bool GolaStaCorrendo();   /* GolaCharacter.cpp */
#include "HAL/IConsoleManager.h"
#include "Rendering/SkeletalMeshRenderData.h"
#include "Rendering/SkeletalMeshLODRenderData.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/Texture2D.h"
#include "GroomComponent.h"
#include "GroomAsset.h"
#include "GroomBindingAsset.h"
#include "Misc/PackageName.h"
#include "GolaFoe.h"

// nel gioco lanciato dall'editor le animazioni si comprimono in background: usarne una a metà compressione faceva crashare (8 nov)
static bool GolaAnimPronta_Body(UAnimSequence* S) {
#if WITH_EDITOR
	if (!S) return false; S->AddToRoot(); S->WaitOnExistingCompression(true); return S->IsCompressedDataValid();
#else
	if (S) S->AddToRoot(); return S != nullptr;   // mai liberata dal garbage collector mentre è in uso (crash dei mostri dell'8 nov)
#endif
}

// impugnatura dell'arma sull'osso hand_r del corpo di Blender: non verificabile senza l'editor, quindi regolabile dal vivo
// (console: gola.ArmaP 90 / gola.ArmaY 0 / gola.ArmaR 0 / gola.ArmaX 4 ...), poi scrivi i valori buoni nei default qui sotto
static float GArmaP = -90.f, GArmaY = 0.f, GArmaR = 0.f, GArmaX = 0.f, GArmaZ = 0.f;
static FAutoConsoleVariableRef CVarArmaP(TEXT("gola.ArmaP"), GArmaP, TEXT("Pitch (gradi) dell'arma nella mano del corpo di Blender"));
static FAutoConsoleVariableRef CVarArmaY(TEXT("gola.ArmaY"), GArmaY, TEXT("Yaw (gradi) dell'arma nella mano"));
static FAutoConsoleVariableRef CVarArmaR(TEXT("gola.ArmaR"), GArmaR, TEXT("Roll (gradi) dell'arma nella mano"));
static FAutoConsoleVariableRef CVarArmaX(TEXT("gola.ArmaX"), GArmaX, TEXT("Spostamento X (cm) dell'arma nella mano"));
static FAutoConsoleVariableRef CVarArmaZ(TEXT("gola.ArmaZ"), GArmaZ, TEXT("Spostamento Z (cm) dell'arma nella mano"));

// (20 nov) CORPO METAHUMAN (prova): con gola.CorpoMH 1 il giocatore usa il corpo e il volto modello di MetaHuman (plugin MetaHumanCharacter),
// anatomia e mani vere, con le 34 animazioni riadattate da gola_mh_retarget.py (/Game/LaGola/MetaHuman/Anim/A_MH_*). I vestiti strappati,
// capelli e morph del vecchio corpo MakeHuman non valgono per questo scheletro: restano spenti finché non arrivano abiti e capelli MetaHuman.
static int32 GolaCorpoMHv = 0; static FAutoConsoleVariableRef GolaCvCorpoMH(TEXT("gola.CorpoMH"), GolaCorpoMHv, TEXT("1 = corpo MetaHuman (prova), 0 = corpo MakeHuman"));
static bool GolaMHAttivo = false; static TWeakObjectPtr<USkeletalMeshComponent> GolaMHVolto;
bool GolaCorpoMH() { return GolaMHAttivo; }
static int32 GolaMHAnimV = 1; static FAutoConsoleVariableRef GolaCvMHAnim(TEXT("gola.MHAnim"), GolaMHAnimV, TEXT("Prova: 0 = corpo MetaHuman in posa di riposo, senza animazioni"));
static const TCHAR* GolaBodyPath = TEXT("/Game/LaGola/Creatures/Gola_Corpo/SK_Gola_Corpo.SK_Gola_Corpo");

// (20 nov) pelle, occhi, denti e ciglia MetaHuman: materiali ufficiali del plugin, senza login. Il corpo ha la sua texture di pelle;
// il volto modello no (arriverebbe dal servizio Epic): gli si dà un colore di pelle uniforme, pori e SSS li fa il materiale.
static int32 GolaMHPelleV = 1; static FAutoConsoleVariableRef GolaCvMHPelle(TEXT("gola.MHPelle"), GolaMHPelleV, TEXT("1 = materiali di pelle/occhi/denti MetaHuman sul corpo modello"));
static int32 GolaMHAbitoV = 1; static FAutoConsoleVariableRef GolaCvMHAbito(TEXT("gola.MHAbito"), GolaMHAbitoV, TEXT("1 = abiti medievali sul corpo MetaHuman (tunica a maglia, pantaloni, stivali: mh_abiti_adatta.py + gola_mh_abiti_import.py)"));
static TWeakObjectPtr<USkeletalMeshComponent> GolaMHAbito, GolaMHTreccia;
static int32 GolaMHTrecciaV = 1; static FAutoConsoleVariableRef GolaCvMHTreccia(TEXT("gola.MHTreccia"), GolaMHTrecciaV, TEXT("1 = capelli a treccia (mesh MakeHuman adattata) sul corpo MetaHuman"));
// (20 nov) capelli e sopracciglia: groom del plugin legati al volto (binding ufficiale). gola.MHCapelli 0 = rasato.
static int32 GolaMHCapelliV = 0; static FAutoConsoleVariableRef GolaCvMHCapelli(TEXT("gola.MHCapelli"), GolaMHCapelliV, TEXT("Capelli MetaHuman (prova: sul volto modello i ciuffi escono dietro la nuca): 0 nessuno, 1 corti, 2 a strati, 3 lunghi"));
static TWeakObjectPtr<UGroomComponent> GolaMHCapelli, GolaMHSopracc;
static void GolaMHGroom(AActor* Chi, USkeletalMeshComponent* Volto, TWeakObjectPtr<UGroomComponent>& Slot, const TCHAR* Nome, const TCHAR* Cartella, const TCHAR* Asset, const TCHAR* Legame) {
	UGroomComponent* G = Slot.Get();
	if (!Asset || !Volto) { if (G) G->SetVisibility(false); return; }
	UGroomAsset* Ga = LoadObject<UGroomAsset>(nullptr, *FString::Printf(TEXT("/MetaHumanCharacter/Optional/Grooms/GroomAssets/%s/%s/%s.%s"), Cartella, Asset, Asset, Asset));
	UGroomBindingAsset* Gb = LoadObject<UGroomBindingAsset>(nullptr, *FString::Printf(TEXT("/MetaHumanCharacter/Optional/Grooms/Bindings/%s/%s.%s"), Cartella, Legame, Legame));
	if (!Ga) { UE_LOG(LogTemp, Warning, TEXT("[MH] groom mancante %s"), Asset); return; }
	if (!G) { G = NewObject<UGroomComponent>(Chi, Nome); G->SetupAttachment(Volto); G->RegisterComponent(); Slot = G; }
	G->SetGroomAsset(Ga, Gb); G->SetVisibility(true);
	UE_LOG(LogTemp, Warning, TEXT("[MH] groom %s legame %s"), *GetNameSafe(Ga), *GetNameSafe(Gb));
}
static UTexture2D* GolaMHTinta(FLinearColor C) {
	static TMap<uint32, TWeakObjectPtr<UTexture2D>> Cache; const FColor Fc = C.ToFColor(true); const uint32 K = Fc.ToPackedARGB();
	if (TWeakObjectPtr<UTexture2D>* F = Cache.Find(K)) if (F->IsValid()) return F->Get();
	UTexture2D* T = UTexture2D::CreateTransient(4, 4, PF_B8G8R8A8); if (!T) return nullptr;
	FColor* Px = static_cast<FColor*>(T->GetPlatformData()->Mips[0].BulkData.Lock(LOCK_READ_WRITE)); for (int32 i = 0; i < 16; i++) Px[i] = Fc;
	T->GetPlatformData()->Mips[0].BulkData.Unlock(); T->SRGB = true; T->UpdateResource(); T->AddToRoot(); Cache.Add(K, T); return T;
}
static UMaterialInterface* GolaMHMat(const TCHAR* P) { UMaterialInterface* Mi = LoadObject<UMaterialInterface>(nullptr, P, nullptr, LOAD_NoWarn | LOAD_Quiet); if (!Mi) UE_LOG(LogTemp, Warning, TEXT("[MH] materiale mancante %s"), P); return Mi; }
static void GolaMHVesti(USkeletalMeshComponent* Corpo, USkeletalMeshComponent* Volto) {
	if (!GolaMHPelleV) return;
	if (Corpo) if (UMaterialInterface* B = GolaMHMat(TEXT("/MetaHumanCharacter/Materials/MI_Skin_Body_MHC.MI_Skin_Body_MHC"))) {
		UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(B, Corpo);
		if (UTexture* T = LoadObject<UTexture>(nullptr, TEXT("/Game/LaGola/MetaHuman/T_MH_Corpo_BC.T_MH_Corpo_BC"))) D->SetTextureParameterValue("Basecolor", T); /* pelle e biancheria di lino (gola_mh_tex_importa.py, dalla maschera della biancheria del plugin): mai nudi, finché non arrivano gli abiti medievali */
		Corpo->SetMaterial(0, D); }
	if (!Volto || !Volto->GetSkeletalMeshAsset()) return;
	const TArray<FSkeletalMaterial>& Sl = Volto->GetSkeletalMeshAsset()->GetMaterials();
	for (int32 i = 0; i < Sl.Num(); i++) { const FString N = Sl[i].MaterialSlotName.ToString().ToLower(); UMaterialInterface* Mi = nullptr; bool bPelle = false;
		if (N.StartsWith(TEXT("head"))) { bPelle = true; const TCHAR* Lod = N.Contains(TEXT("lod1")) ? TEXT("LOD1") : N.Contains(TEXT("lod2")) ? TEXT("LOD2") : N.Contains(TEXT("lod3")) ? TEXT("LOD3") : N.Contains(TEXT("lod4")) ? TEXT("LOD4") : N.Contains(TEXT("lod57")) ? TEXT("LOD57") : TEXT("LOD0");
			Mi = GolaMHMat(*FString::Printf(TEXT("/MetaHumanCharacter/Materials/MI_Skin_Head_UI_%s.MI_Skin_Head_UI_%s"), Lod, Lod)); }
		else if (N.StartsWith(TEXT("teeth"))) Mi = GolaMHMat(TEXT("/MetaHumanCharacter/Lookdev_UHM/Teeth/Materials/MI_teeth_unified_MH_preset.MI_teeth_unified_MH_preset"));
		else if (N.StartsWith(TEXT("eyeleft"))) Mi = GolaMHMat(TEXT("/MetaHumanCharacter/Lookdev_UHM/Eye/Materials/MI_eye_eyeball_unified_MH_preset_left.MI_eye_eyeball_unified_MH_preset_left"));
		else if (N.StartsWith(TEXT("eyeright"))) Mi = GolaMHMat(TEXT("/MetaHumanCharacter/Lookdev_UHM/Eye/Materials/MI_eye_eyeball_unified_MH_preset.MI_eye_eyeball_unified_MH_preset"));
		else if (N.StartsWith(TEXT("eyelashes_hilod"))) Mi = GolaMHMat(TEXT("/MetaHumanCharacter/Materials/MI_Eyelashes_HigherLODs.MI_Eyelashes_HigherLODs"));
		else if (N.StartsWith(TEXT("eyelashes"))) Mi = GolaMHMat(TEXT("/MetaHumanCharacter/Materials/MI_Eyelashes_LowerLODs.MI_Eyelashes_LowerLODs"));
		else if (N.StartsWith(TEXT("eyeshell"))) Mi = GolaMHMat(TEXT("/MetaHumanCharacter/Lookdev_UHM/Eye/Materials/MI_eye_occlusion_unified.MI_eye_occlusion_unified"));
		else if (N.StartsWith(TEXT("eyeedge"))) Mi = GolaMHMat(TEXT("/MetaHumanCharacter/Lookdev_UHM/Eye/Materials/MI_eye_lacrimal_fluid_unified.MI_eye_lacrimal_fluid_unified"));
		if (!Mi) continue;
		if (bPelle) { UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(Mi, Volto); if (UTexture2D* T = GolaMHTinta(FLinearColor(0.45f, 0.29f, 0.21f))) D->SetTextureParameterValue("Basecolor", T); Volto->SetMaterial(i, D); }
		else Volto->SetMaterial(i, Mi); }
}

bool GolaPgAttivo(); USkeletalMesh* GolaPgCorpo(); void GolaPgVesti(AGolaCharacter* C); void GolaPgPezziDi(AGolaCharacter* C, TArray<USkeletalMeshComponent*>& Out); void GolaPgVolto(const FGolaAppearance& L, TFunctionRef<void(const TCHAR*, float)> Set);   /* GolaProtagonista.cpp */
void AGolaCharacter::SetupGolaBody() {
	GolaMHAttivo = false;
	if (FParse::Param(FCommandLine::Get(), TEXT("corpomh"))) GolaCorpoMHv = 1;   /* -corpomh sulla riga di comando: le ExecCmds arrivano dopo BeginPlay */
	if (GolaCorpoMHv) if (USkeletalMesh* MhB = LoadObject<USkeletalMesh>(nullptr, TEXT("/MetaHumanCharacter/Body/IdentityTemplate/SKM_Body.SKM_Body"))) {
		USkeletalMeshComponent* M = GetMesh(); M->SetSkeletalMesh(MhB); M->SetAnimationMode(EAnimationMode::AnimationBlueprint); M->SetAnimInstanceClass(UGolaAnimInstance::StaticClass()); if (UGolaAnimInstance* Gi = Cast<UGolaAnimInstance>(M->GetAnimInstance())) Gi->bFissaBacino = true;   /* bacino fermo: il retarget lo spostava sotto terra */
		M->SetRelativeLocation(FVector(0, 0, -92)); M->SetRelativeRotation(FRotator(0, -90, 0)); bGolaBody = true; GolaMHAttivo = true; PlayerAnimCur.Empty();
		if (USkeletalMesh* MhF = LoadObject<USkeletalMesh>(nullptr, TEXT("/MetaHumanCharacter/Face/SKM_Face.SKM_Face"))) { USkeletalMeshComponent* F = GolaMHVolto.Get();
			if (!F) { F = NewObject<USkeletalMeshComponent>(this, TEXT("VoltoMH")); F->SetupAttachment(M); F->RegisterComponent(); GolaMHVolto = F; }
			F->SetSkeletalMesh(MhF); F->SetLeaderPoseComponent(M); F->SetCollisionEnabled(ECollisionEnabled::NoCollision); }
		GolaMHVesti(M, GolaMHVolto.Get());
		{ const int32 Cp = FMath::Clamp(GolaMHCapelliV, 0, 3); const TCHAR* Ca[] = { nullptr, TEXT("Hair_S_Messy"), TEXT("Hair_M_Layered"), TEXT("Hair_L_MessyClumps") };
			GolaMHGroom(this, GolaMHVolto.Get(), GolaMHCapelli, TEXT("CapelliMH"), TEXT("Hair"), Ca[Cp], Cp ? *FString::Printf(TEXT("%s_Binding"), Ca[Cp]) : nullptr);
			GolaMHGroom(this, GolaMHVolto.Get(), GolaMHSopracc, TEXT("SopraccMH"), TEXT("Eyebrows"), Cp ? TEXT("Eyebrows_M_Natural") : nullptr, TEXT("Eyebrows_M_Natural_Binding")); }
		if (GolaMHAbitoV) if (USkeletalMesh* Ab = LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/LaGola/MetaHuman/Abiti/SKM_MH_Abiti_Vichingo.SKM_MH_Abiti_Vichingo"))) {   /* abiti medievali adattati al corpo MetaHuman: sempre vestiti */
			USkeletalMeshComponent* A = GolaMHAbito.Get(); if (!A) { A = NewObject<USkeletalMeshComponent>(this, TEXT("AbitoMH")); A->SetupAttachment(M); A->RegisterComponent(); GolaMHAbito = A; }
			A->SetSkeletalMesh(Ab); A->SetLeaderPoseComponent(M); A->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			UE_LOG(LogTemp, Warning, TEXT("[MH] abito: %d materiali, %s, ingombro %s"), Ab->GetMaterials().Num(), Ab->GetMaterials().Num() ? *GetNameSafe(Ab->GetMaterials()[0].MaterialInterface) : TEXT("-"), *Ab->GetBounds().GetBox().ToString()); }
		if (GolaMHTrecciaV) if (USkeletalMesh* Ct = LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/LaGola/MetaHuman/Capelli/SKM_MH_Capelli_Treccia.SKM_MH_Capelli_Treccia"))) {   /* capelli MakeHuman adattati alla testa (mh_capelli_adatta.py + gola_mh_capelli_import.py), legati all osso della testa */
			USkeletalMeshComponent* C = GolaMHTreccia.Get(); if (!C) { C = NewObject<USkeletalMeshComponent>(this, TEXT("TrecciaMH")); C->SetupAttachment(M); C->RegisterComponent(); GolaMHTreccia = C; }
			C->SetSkeletalMesh(Ct); C->SetLeaderPoseComponent(M); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); }
		for (UPrimitiveComponent* Pc : TArray<UPrimitiveComponent*>{ GearMesh, HairMesh, BeardMesh, HornMesh }) if (Pc) Pc->SetVisibility(false);
		for (UStaticMeshComponent* Pc : IrisParts) if (Pc) Pc->SetVisibility(false);
		M->UpdateBounds(); UE_LOG(LogTemp, Warning, TEXT("[MH] corpo montato: pos %s visibile %d nascosto %d ingombro %s scala %s"), *M->GetComponentLocation().ToString(), M->IsVisible() ? 1 : 0, M->bHiddenInGame ? 1 : 0, *M->Bounds.GetBox().ToString(), *M->GetComponentScale().ToString());
		PlayerAnim(TEXT("Idle"), true); SetupMountRig(); return; }
	USkeletalMesh* SK = GolaPgCorpo(); if (!SK) SK = LoadObject<USkeletalMesh>(nullptr, GolaBodyPath);   /* (24 nov) il protagonista nuovo, se c e */
	if (!SK) return;   // non ancora importato: resta il manichino
	USkeletalMeshComponent* M = GetMesh();
	M->SetSkeletalMesh(SK); M->SetAnimationMode(EAnimationMode::AnimationBlueprint); M->SetAnimInstanceClass(UGolaAnimInstance::StaticClass());   /* (20 nov) animazioni che si fondono: niente più scatti */
	M->SetRelativeLocation(FVector(0, 0, -92)); M->SetRelativeRotation(FRotator(0, -90, 0));
	bGolaBody = true; PlayerAnimCur.Empty();
	for (UStaticMeshComponent* C : { HairMesh, BeardMesh, HornMesh }) if (C) C->AttachToComponent(M, FAttachmentTransformRules::SnapToTargetNotIncludingScale, TEXT("head"));
	if (GearMesh) { GearMesh->SetLeaderPoseComponent(M); }
	ApplyLook(); ApplyClassGear(); PlayerAnim(TEXT("Idle"), true); SetupMountRig();
}
// cavalcatura: SK_Cavalcatura_Cavallo (sella a ~1.83 m, 0.35 m dietro l'origine) scalato a 0.85 -> sella a 64 cm sopra il centro capsula
const TCHAR* AGolaCharacter::MountAsset() const { return MountKind == 1 ? TEXT("Cavalcatura_Cervo") : MountKind == 2 ? TEXT("Cavalcatura_Cinghiale") : TEXT("Cavalcatura_Cavallo"); }
float AGolaCharacter::MountSpeed() const { const float Base = MountKind == 1 ? 1350.f : MountKind == 2 ? 950.f : 1150.f;   // la cavalcatura scelta in scuderia corre secondo le sue statistiche
	if (const AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) if (GM->Stalla.IsValidIndex(GM->StallaSel)) return Base * GM->Stalla[GM->StallaSel].VelocitaSella();
	return Base; }
void AGolaCharacter::SetupMountRig() {
	if (!MountRig) return;
	const TCHAR* A = MountAsset();
	USkeletalMesh* SK = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Creatures/%s/SK_%s.SK_%s"), A, A, A));
	if (!SK) return;
	// sella misurata in Blender: cavallo 1.83 m a 0.35 m dietro l'origine, cervo 1.77 m a 0.35 m, cinghiale 1.77 m a 0.5 m (dietro la gobba)
	const float S = MountKind == 1 ? 0.87f : MountKind == 2 ? 0.88f : 0.85f; const float Back = MountKind == 2 ? 44.f : 30.f;
	MountRig->SetSkeletalMesh(SK); MountRig->SetAnimationMode(EAnimationMode::AnimationSingleNode);
	MountRig->SetRelativeScale3D(FVector(S)); MountRig->SetRelativeLocation(FVector(Back, 0, -92)); MountRig->SetRelativeRotation(FRotator(0, -90, 0));
	bMountRigged = true; MountRig->SetVisibility(bMounted); MountAnimCur.Empty();
	if (MountMesh) MountMesh->SetVisibility(bMounted && !bMountRigged);   // niente cavallo statico doppione
}
void AGolaCharacter::SwitchMount() {
	MountKind = (MountKind + 1) % 3; SetupMountRig(); GetCharacterMovement()->MaxWalkSpeed = MountSpeed();
	GetCharacterMovement()->RotationRate = FRotator(0, MountKind == 1 ? 300 : MountKind == 2 ? 200 : 240, 0);
	Say(MountKind == 1 ? TEXT("Il cervo bianco: veloce e leggero, travolge poco.") : MountKind == 2 ? TEXT("Il cinghiale da guerra: lento, ma chi travolge non si rialza.") : TEXT("Il cavallo: il giusto mezzo."));
}
void AGolaCharacter::UpdateMountAnim() {
	if (!bMountRigged || !bMounted || !MountRig) return;
	const float V = GetVelocity().Size2D();
	const TCHAR* Act = V > 650.f ? TEXT("Run") : V > 30.f ? TEXT("Walk") : TEXT("Idle");
	if (MountAnimCur == Act) return;
	const TCHAR* MA = MountAsset();
	UAnimSequence* S = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Creatures/%s/A_%s_%s.A_%s_%s"), MA, MA, Act, MA, Act));
	if (!S) S = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Creatures/%s/A_%s_Walk.A_%s_Walk"), MA, MA, MA));
	if (GolaAnimPronta_Body(S)) { MountRig->PlayAnimation(S, true); MountRig->SetPlayRate(V > 30.f ? FMath::Clamp(V / (V > 650.f ? MountSpeed() : 520.f), 0.6f, 1.4f) : 1.f); }
	MountAnimCur = Act;
}
void AGolaCharacter::ApplyClassGear() {
	if (!bGolaBody || !GearMesh) return; if (GolaMHAttivo) { GearMesh->SetVisibility(false); return; }
	if (GolaPgAttivo()) { GolaPgVesti(this); ApplyMorphs(); return; }
	const TCHAR* Set = Cls == EGolaClass::Scudiero ? TEXT("Scudiero") : Cls == EGolaClass::Arciere ? TEXT("Arciere") : Cls == EGolaClass::Pistolero ? TEXT("Pistolero") : TEXT("Spadaccino");
	USkeletalMesh* SK = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Creatures/Gola_Set_%s/SK_Gola_Set_%s.SK_Gola_Set_%s"), Set, Set, Set));
	GearMesh->SetSkeletalMesh(SK); GearMesh->SetVisibility(SK != nullptr); GearMesh->SetLeaderPoseComponent(GetMesh()); ApplyMorphs();
	GearMesh->SetRelativeScale3D(FVector(1.06f, 1.06f, 1.012f));   // "seconda pelle": un filo più larga del corpo, così non si compenetra con la pelle
	// i set di Blender sono quasi neri (stoffa 0.07): colori della classe, così si legge la sagoma
	if (SK) if (AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) {
		const FLinearColor Cloth = Cls == EGolaClass::Scudiero ? FLinearColor(0.12f, 0.2f, 0.45f) : Cls == EGolaClass::Arciere ? FLinearColor(0.16f, 0.32f, 0.13f) : Cls == EGolaClass::Pistolero ? FLinearColor(0.42f, 0.3f, 0.12f) : FLinearColor(0.5f, 0.08f, 0.06f);
		AGolaGameMode::TintByName(GearMesh, GM->BaseMat, 7, Cloth); }
}

// slider 0..1 con 0.5 = medio → peso morph con segno (le morph vanno da -2 a +4 in Blender)
static float Sgn(float V, float K = 2.f) { return (V - 0.5f) * K; }

void AGolaCharacter::ApplyMorphs() {
	USkeletalMeshComponent* M = GetMesh(); if (!M || !bGolaBody) return; if (GolaMHAttivo) return;
	USkeletalMeshComponent* G = (GearMesh && GearMesh->GetSkinnedAsset()) ? GearMesh : nullptr;
	TArray<USkeletalMeshComponent*> MzPz;
	if (GolaPgAttivo()) GolaPgPezziDi(this, MzPz);
	if (GolaPgAttivo() && GolaAtelier::Attivo(Look))
	{
		const auto PesiAtelier = GolaAtelier::Pesi(Look);
		GolaAtelier::Applica(M, PesiAtelier);
		if (G) GolaAtelier::Applica(G, PesiAtelier);
		for (USkeletalMeshComponent* Parte : MzPz) GolaAtelier::Applica(Parte, PesiAtelier);
		return;
	}
	M->ClearMorphTargets();
	if (G) G->ClearMorphTargets();
	for (USkeletalMeshComponent* Pz : MzPz) Pz->ClearMorphTargets();
	auto Set = [M, G, &MzPz](const TCHAR* N, float W) { if (FMath::Abs(W) > 0.001f) { M->SetMorphTarget(FName(N), W); if (G) G->SetMorphTarget(FName(N), W); for (USkeletalMeshComponent* Pz : MzPz) Pz->SetMorphTarget(FName(N), W); } };   // i vestiti hanno le stesse morph del corpo
	auto Pair = [&Set](const TCHAR* Up, const TCHAR* Down, float V, float K = 2.f) { const float W = Sgn(V, K); if (W >= 0.f) Set(Up, W); else Set(Down, -W); };
	const FGolaAppearance& L = Look;
	// sesso del corpo e specie
	if (L.Sesso == EGolaSesso::Femminile) Set(TEXT("Femminile"), 1.f); else if (L.Sesso == EGolaSesso::Maschile) Set(TEXT("Maschile"), 1.f);
	switch (L.Specie) {
		case EGolaSpecie::Elfo: case EGolaSpecie::ElfoScuro: Set(TEXT("Orecchie_Elfo"), 1.4f + 0.3f * L.TrattoSpecie); Set(TEXT("Testa_Ovale"), 0.4f); break;
		case EGolaSpecie::Orco: Set(TEXT("Mascella"), 1.2f); Set(TEXT("Collo_Grosso"), 1.f); Set(TEXT("Naso_Grande"), 0.6f); break;
		case EGolaSpecie::Nano: Set(TEXT("Mani_Grandi"), 0.8f); Set(TEXT("Busto_Profondo"), 0.8f); Set(TEXT("Naso_Grande"), 0.8f); break;
		case EGolaSpecie::Demone: Set(TEXT("Mascella"), 0.5f); Set(TEXT("Orecchie_Elfo"), 0.8f); break;
		default: break;
	}
	// corpo
	Pair(TEXT("Muscoli"), TEXT("Gracile"), L.Muscoli, 3.f);
	Pair(TEXT("Pesante"), TEXT("Magro"), L.Grasso, 3.f);
	Pair(TEXT("Seno"), TEXT("Seno_Piccolo"), L.Seno, 3.f);
	Pair(TEXT("Glutei"), TEXT("Glutei_Piccoli"), L.Glutei, 3.f);
	Pair(TEXT("Fianchi"), TEXT("Fianchi_Stretti"), L.Fianchi);
	Pair(TEXT("Cosce"), TEXT("Cosce_Sottili"), L.Cosce);
	Set(TEXT("Spalle_Larghe"), Sgn(L.Spalle)); Set(TEXT("Busto_Profondo"), Sgn(L.Torace)); Set(TEXT("Braccia"), Sgn(L.Braccia, 3.f));
	Set(TEXT("Polpacci"), Sgn(L.Polpacci)); Set(TEXT("Mani_Grandi"), Sgn(L.Mani)); Set(TEXT("Piedi_Grandi"), Sgn(L.Piedi)); Set(TEXT("Collo_Grosso"), Sgn(L.Collo));
	Set(TEXT("Vita_Alta"), Sgn(L.Vita)); Set(TEXT("Pancia"), FMath::Max(0.f, Sgn(L.Grasso, 2.f)) * 0.7f);
	// volto
	if (GolaPgAttivo()) { GolaPgVolto(L, [&Set](const TCHAR* N, float W) { Set(N, W); }); Set(TEXT("Orecchie_Grandi"), Sgn(L.Orecchie)); }
	else {
	Set(TEXT("Mascella"), Sgn(L.Mascella)); Set(TEXT("Mento"), Sgn(L.Mento)); Set(TEXT("Labbra"), Sgn(L.Labbra));
	Pair(TEXT("Naso_Grande"), TEXT("Naso_Piccolo"), L.Naso); Set(TEXT("Naso_Aquilino"), FMath::Max(0.f, Sgn(L.NasoLargo)));
	Set(TEXT("Orecchie_Grandi"), Sgn(L.Orecchie)); Pair(TEXT("Testa_Squadrata"), TEXT("Testa_Ovale"), L.Zigomi, 1.5f);
	}
	Set(TEXT("Viso_Vecchio"), FMath::Max(0.f, (L.Eta - 0.3f) * 2.5f));
	if (L.Eta > 0.7f) Set(L.Sesso == EGolaSesso::Femminile ? TEXT("Anziano_F") : TEXT("Anziano_M"), (L.Eta - 0.7f) * 3.f);
}

void AGolaCharacter::ApplyHeadParts() {
	if (GolaPgAttivo() && GolaAtelier::Attivo(Look))
	{
		for (UStaticMeshComponent* Vecchio : { HairMesh, BeardMesh, HornMesh })
			if (Vecchio) Vecchio->SetVisibility(false);
		for (UStaticMeshComponent* Iride : IrisParts) if (Iride) Iride->SetVisibility(false);
		return;
	}
	if (GolaMHAttivo) return;
	USkeletalMeshComponent* M = GetMesh(); if (!M || !M->GetSkinnedAsset()) return;
	// i pezzi di Blender hanno l'origine sull'osso della testa ma sono orientati come il modello: annulla la rotazione di riposo dell'osso
	const FReferenceSkeleton& RS = M->GetSkinnedAsset()->GetRefSkeleton(); const int32 HI = RS.FindBoneIndex(TEXT("head"));
	FQuat Rel = FQuat::Identity; if (HI != INDEX_NONE) Rel = FAnimationRuntime::GetComponentSpaceTransformRefPose(RS, HI).GetRotation().Inverse();
	auto Put = [&Rel, M](UStaticMeshComponent* C, const FString& Folder, const FString& Name) {
		if (!C) return; UStaticMesh* SM = Name.IsEmpty() ? nullptr : LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/%s/%s.%s"), *Folder, *Name, *Name));
		C->SetStaticMesh(SM); C->SetVisibility(SM != nullptr); C->SetRelativeLocation(FVector::ZeroVector); C->SetRelativeRotation(Rel);
		C->SetWorldScale3D(GolaScalaAccessori(M));   // l'osso della testa del corpo di Blender ha scala 100: senza questo i capelli diventavano una lastra di 60 m
	};
	static const TCHAR* Hair[] = { TEXT("Corti"), TEXT("Lunghi"), TEXT("Coda"), TEXT("Cresta"), TEXT("Treccine"), TEXT("Chignon"), TEXT("Selvaggi") };
	static const TCHAR* Horns[] = { TEXT("Montone"), TEXT("Demone"), TEXT("Diavolo_Lunghe"), TEXT("Toro"), TEXT("Cervo_Piccole"), TEXT("Corona_Ossea") };
	const int32 Hi = FMath::Abs(Look.Capelli) % 8; Put(HairMesh, TEXT("Capelli"), Hi == 7 ? FString() : FString(TEXT("SM_Capelli_")) + Hair[Hi]);   // 7 = rasato
	static const TCHAR* Beards[] = { TEXT("Barba_Corta"), TEXT("Pizzetto"), TEXT("Baffi"), TEXT("Barba_Folta"), TEXT("Barba_Lunga"), TEXT("Barba_Nanica") };   // Barba 1..6
	Put(BeardMesh, TEXT("Capelli"), Look.Barba > 0 ? FString(TEXT("SM_Capelli_")) + Beards[(Look.Barba - 1) % 6] : FString());
	const int32 Ci = Look.Corna > 0 ? Look.Corna : (Look.Specie == EGolaSpecie::Demone ? 2 : 0);
	Put(HornMesh, TEXT("Corna"), Ci <= 0 ? FString() : FString(TEXT("SM_Corna_")) + Horns[(Ci - 1) % 6]);
	if (HornMesh && Ci > 0) HornMesh->SetWorldScale3D(GolaScalaAccessori(M) * (0.7f + 0.6f * Look.CornaLung));
	ApplyIris();
}


// IRIDE: il bulbo di Blender è un'unica sfera bianca (M_Occhi). Trovo i due bulbi dai vertici della sezione degli occhi
// e metto davanti a ciascuno un disco colorato (iride) e uno nero (pupilla), attaccati all'osso della testa.
void AGolaCharacter::ApplyIris() {
	for (UStaticMeshComponent* Pc : IrisParts) if (Pc) Pc->SetVisibility(false);
	static bool bDischi = false; if (!bDischi) return;   // disattivato: nel primo piano del collaudo i dischi stavano sulle guance
	USkeletalMeshComponent* M = GetMesh(); if (!M || !M->GetSkeletalMeshAsset()) return;
	USkeletalMesh* SK = M->GetSkeletalMeshAsset(); FSkeletalMeshRenderData* RD = SK->GetResourceForRendering(); if (!RD || RD->LODRenderData.Num() == 0) return;
	const FSkeletalMeshLODRenderData& L = RD->LODRenderData[0];
	const TArray<FName> Sl = M->GetMaterialSlotNames(); int32 EyeMat = INDEX_NONE;
	for (int32 i = 0; i < Sl.Num(); i++) { const FString N = Sl[i].ToString().ToLower(); if (N.Contains(TEXT("occhi")) || N.Contains(TEXT("eye"))) EyeMat = i; }
	if (EyeMat == INDEX_NONE) return;
	TArray<FVector> Pts; const FRawStaticIndexBuffer16or32Interface* IB = L.MultiSizeIndexContainer.GetIndexBuffer(); if (!IB || IB->Num() == 0 || !L.StaticVertexBuffers.PositionVertexBuffer.GetVertexData()) { UE_LOG(LogTemp, Warning, TEXT("[IRIDE] dati CPU del corpo non disponibili")); return; }
	for (const FSkelMeshRenderSection& Se : L.RenderSections) if (Se.MaterialIndex == EyeMat) for (uint32 t = 0; t < Se.NumTriangles * 3 && Se.BaseIndex + t < (uint32)IB->Num(); t += 7) { const uint32 V = IB->Get(Se.BaseIndex + t); if (V < L.StaticVertexBuffers.PositionVertexBuffer.GetNumVertices()) Pts.Add(FVector(L.StaticVertexBuffers.PositionVertexBuffer.VertexPosition(V))); }
	if (Pts.Num() < 8) return; UE_LOG(LogTemp, Log, TEXT("[IRIDE] %d punti"), Pts.Num());
	FVector C(0); for (const FVector& P : Pts) C += P; C /= Pts.Num();
	FVector Ext(0); for (const FVector& P : Pts) Ext = Ext.ComponentMax((P - C).GetAbs());
	const int32 Lat = Ext.X >= Ext.Y ? 0 : 1;   // asse laterale = quello su cui i due bulbi sono più distanti
	FVector Cs[2] = { FVector(0), FVector(0) }; int32 Ns[2] = { 0, 0 };
	for (const FVector& P : Pts) { const int32 k = P[Lat] < C[Lat] ? 0 : 1; Cs[k] += P; Ns[k]++; }
	if (!Ns[0] || !Ns[1]) return; Cs[0] /= Ns[0]; Cs[1] /= Ns[1];
	float R = 0; for (const FVector& P : Pts) { const int32 k = P[Lat] < C[Lat] ? 0 : 1; R = FMath::Max(R, (P - Cs[k]).Size()); }
	// avanti del personaggio nello spazio del componente
	const FVector Fw = M->GetComponentTransform().InverseTransformVectorNoScale(GetActorForwardVector()).GetSafeNormal();
	const FReferenceSkeleton& RS = SK->GetRefSkeleton(); const int32 HI = RS.FindBoneIndex(TEXT("head")); if (HI == INDEX_NONE) return;
	const FTransform HeadCS = FAnimationRuntime::GetComponentSpaceTransformRefPose(RS, HI);
	UStaticMesh* Sph = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	AGolaGameMode* GMc = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this)); if (!Sph || !GMc || !GMc->BaseMat) return;
	while (IrisParts.Num() < 4) { UStaticMeshComponent* Pc = NewObject<UStaticMeshComponent>(this); Pc->SetCollisionEnabled(ECollisionEnabled::NoCollision); Pc->SetCastShadow(false); Pc->RegisterComponent(); Pc->AttachToComponent(M, FAttachmentTransformRules::KeepRelativeTransform, TEXT("head")); Pc->SetStaticMesh(Sph); IrisParts.Add(Pc); }
	const FQuat Q = FRotationMatrix::MakeFromZ(Fw).ToQuat();
	for (int32 e = 0; e < 2; e++) for (int32 k = 0; k < 2; k++) {
		const bool bPupil = k == 1; const float D = R * (bPupil ? 0.42f : 0.95f) * 2.f / 100.f;   // la sfera base è 100 cm
		const FTransform CS(Q, Cs[e] + Fw * R * (bPupil ? 0.93f : 0.86f), FVector(D, D, R * 0.35f * 2.f / 100.f));
		UStaticMeshComponent* Pc = IrisParts[e * 2 + k]; Pc->SetRelativeTransform(CS.GetRelativeTransform(HeadCS));
		UMaterialInstanceDynamic* Mi = UMaterialInstanceDynamic::Create(GMc->BaseMat, Pc); Mi->SetVectorParameterValue("Color", bPupil ? FLinearColor(0.01f, 0.01f, 0.01f) : Look.OcchiColore); Pc->SetMaterial(0, Mi);
		Pc->SetVisibility(true); Pc->SetHiddenInGame(bBodyHidden);
	}
}

/* (27 nov) la clip di Aurora se esiste (gola_aurora_rt.py le crea come A_Gola_Corpo_Aur_*), altrimenti quella vecchia; la risposta si ricorda */
static const TCHAR* GpbAur(const TCHAR* Aur, const TCHAR* Vecchia) { static TMap<FString, bool> MzC; const FString K(Aur); if (const bool* B = MzC.Find(K)) return *B ? Aur : Vecchia;
	const bool bOk = FPackageName::DoesPackageExist(FString::Printf(TEXT("/Game/LaGola/Creatures/Gola_Corpo/A_Gola_Corpo_%s"), Aur)); MzC.Add(K, bOk); return bOk ? Aur : Vecchia; }
void AGolaCharacter::PlayerAnim(const TCHAR* Act, bool bLoop, float Lock) {
	if (!bGolaBody) return;
	if (PlayerAnimCur == Act && bLoop) return;
	if (PlayerAnimLock > 0.f && Lock <= 0.f) return;
	if (GolaMHAttivo && !GolaMHAnimV) return;
	UAnimSequence* S = GolaMHAttivo ? LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/LaGola/MetaHuman/Anim/A_MH_%s.A_MH_%s"), Act, Act)) : LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Creatures/Gola_Corpo/A_Gola_Corpo_%s.A_Gola_Corpo_%s"), Act, Act));   /* corpo MetaHuman: animazioni riadattate */
	if (!GolaAnimPronta_Body(S)) return;
	const FString MzAk(Act); const bool bMzLoco = MzAk == TEXT("Idle") || MzAk == TEXT("Walk") || MzAk == TEXT("Run") || MzAk == TEXT("Aur_Idle") || MzAk == TEXT("Aur_Jog_Fwd_Combat");   /* (20 nov) dissolvenze: lente per il passo, rapide per colpi e ferite */
	const float MzFz = bMzLoco ? (MzAk == TEXT("Idle") ? 0.22f : 0.25f) : MzAk == TEXT("Death") ? 0.2f : MzAk == TEXT("Block") ? 0.12f : MzAk == TEXT("Hurt") ? 0.06f : MzAk == TEXT("Dodge") ? 0.07f : 0.1f;
	GolaAnimGioca(GetMesh(), S, bLoop, MzFz, bMzLoco && MzAk != TEXT("Idle") && (PlayerAnimCur == TEXT("Walk") || PlayerAnimCur == TEXT("Run"))); GolaAnimRate(GetMesh(), 1.f); PlayerAnimCur = Act; PlayerAnimLock = Lock;
}

void AGolaCharacter::UpdatePlayerAnim(float Dt) {
	if (GolaMHAttivo) { static double MzUlt = 0.0; const double MzOra = FPlatformTime::Seconds(); if (MzOra - MzUlt > 4.0) { MzUlt = MzOra; USkeletalMeshComponent* Mm = GetMesh(); Mm->UpdateBounds();
		UE_LOG(LogTemp, Warning, TEXT("[MH] controllo: mesh %s visibile %d nascosto %d attore nascosto %d pos %s ingombro %s anim %s corpo-nascosto %d"), *GetNameSafe(Mm->GetSkinnedAsset()), Mm->IsVisible() ? 1 : 0, Mm->bHiddenInGame ? 1 : 0, IsHidden() ? 1 : 0, *Mm->GetComponentLocation().ToString(), *Mm->Bounds.GetBox().ToString(), *PlayerAnimCur, bBodyHidden ? 1 : 0); } }
	if (!bGolaBody) return;
	PlayerAnimLock = FMath::Max(0.f, PlayerAnimLock - Dt);
	if (WeaponMesh) { const FRotator WR(GArmaP, GArmaY, GArmaR); if (!WeaponMesh->GetRelativeRotation().Equals(WR, 0.01f)) WeaponMesh->SetRelativeRotation(WR); const FVector WL = FVector(GArmaX, 0.f, GArmaZ) / GolaUnitaCorpo(GetMesh()); if (!WeaponMesh->GetRelativeLocation().Equals(WL, 0.01f)) WeaponMesh->SetRelativeLocation(WL); }
	if (HP <= 0.f) { if (PlayerAnimCur != TEXT("Death")) PlayerAnim(TEXT("Death"), false, 99.f); return; }
	if (bRolling) { const float RD = GolaRollDurata(); const TCHAR* RA = RD < 0.f ? GpbAur(TEXT("Aur_Ability_RMB_Bwd"), TEXT("Walk")) : TEXT("Dodge");   /* (29 nov) la capriola vera: lo scatto di Aurora sembrava un lampo di un istante */   /* passo indietro: scatto indietro di Aurora (27 nov), altrimenti camminata all'indietro veloce */
		const bool bMzVecchio = RD < 0.f && FCString::Strcmp(RA, TEXT("Walk")) == 0;
		if (PlayerAnimCur != RA) { PlayerAnim(RA, bMzVecchio, FMath::Abs(RD)); { const float Len = GolaAnimLunghezza(GetMesh()); if (Len > 0.05f) GolaAnimRate(GetMesh(), bMzVecchio ? -2.2f : Len / FMath::Abs(RD)); } } if (bMzVecchio) GolaAnimRate(GetMesh(), -2.2f); return; }   /* (13 nov) la capriola dura quanto il movimento */
	if (bStaggered) { const TCHAR* MzH = GpbAur(TEXT("Aur_HitReact_Front"), TEXT("Hurt")); if (PlayerAnimCur != MzH) PlayerAnim(MzH, false, 0.35f); return; }
	if (bAttacking && Combo != LastCombo) { LastCombo = Combo;   /* (27 nov) "attacca sempre uguale": catena di 4 colpi diversi; le clip di Aurora (gola_aurora_rt.py) se ci sono, altrimenti Leggero1-3 Mixamo */
		static const TCHAR* A[] = { TEXT("Attack3"), TEXT("Leggero1"), TEXT("Leggero2"), TEXT("Leggero3") };
		static const TCHAR* Au[] = { TEXT("Aur_Primary_Attack_Slow_B"), TEXT("Aur_Primary_Attack_A"), TEXT("Aur_Primary_Attack_B"), TEXT("Aur_Primary_Attack_C") }; extern float GolaDurataLeggeroDi(AGolaCharacter*);
		const int32 MzI = FMath::Abs(Combo) % 4; const float MzDur = GolaDurataLeggeroDi(this) * (Combo == 0 ? 1.25f : 1.f); PlayerAnim(GpbAur(Au[MzI], A[MzI]), false, MzDur);
		{ const float MzLen = GolaAnimLunghezza(GetMesh()); if (MzLen > 0.05f) GolaAnimRate(GetMesh(), FMath::Clamp(MzLen / MzDur, 0.6f, 2.6f)); } return; }
	if (!bAttacking) LastCombo = -1;
	if (bBlocking) { PlayerAnim(TEXT("Block"), true); return; }
	if (bMounted) { PlayerAnim(TEXT("Ride"), true); UpdateMountAnim(); return; }   // in sella: postura da cavaliere, il cavallo cammina/galoppa da sé
	const float V = GetVelocity().Size2D();
	const bool bCorre = GolaStaCorrendo() || V > 650.f;   /* (13 nov) camminata e corsa distinte: prima a 520 partiva già l'animazione di corsa */
	const bool bMzGuardia = LockTarget.IsValid() && !LockTarget->bDead;   /* (28 nov) in combattimento (bersaglio agganciato): posa di guardia e corsa da combattimento di Aurora */
	PlayerAnim(bCorre ? (bMzGuardia ? GpbAur(TEXT("Aur_Jog_Fwd_Combat"), TEXT("Run")) : TEXT("Run")) : V > 20.f ? TEXT("Walk") : (bMzGuardia ? GpbAur(TEXT("Aur_Idle"), TEXT("Idle")) : TEXT("Idle")), true);
	if (PlayerAnimLock <= 0.f && V > 20.f) GolaAnimRate(GetMesh(), bCorre ? FMath::Clamp(V / 760.f, 0.8f, 1.35f) : FMath::Clamp(V / 430.f, 0.55f, 1.3f));   /* passo a tempo con la velocità: niente piedi che scivolano */
	else if (V <= 20.f && PlayerAnimLock <= 0.f) GolaAnimRate(GetMesh(), 1.f);
	{ /* (20 nov) inclinazione in curva: il corpo si piega verso l interno della svolta, proporzionale a velocità e rapidità della svolta */
	  static float MzYawPrec = 0.f, MzPiega = 0.f; const float MzYaw = GetActorRotation().Yaw; const float MzRate = Dt > 0.f ? FMath::FindDeltaAngleDegrees(MzYawPrec, MzYaw) / Dt : 0.f; MzYawPrec = MzYaw;
	  const float MzMeta = (GetCharacterMovement() && GetCharacterMovement()->IsMovingOnGround() && !bAttacking) ? FMath::Clamp(MzRate * FMath::Min(V, 800.f) / 520.f * 0.012f, -8.f, 8.f) : 0.f;
	  MzPiega = FMath::FInterpTo(MzPiega, MzMeta, Dt, 6.f); GetMesh()->SetRelativeRotation(FRotator(0.f, -90.f, 0.f)); GetMesh()->AddLocalRotation(FRotator(MzPiega, 0.f, 0.f)); }   /* il pitch locale della mesh (girata di -90) è il rollio del corpo: positivo = piega a destra */
}
