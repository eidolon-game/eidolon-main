#include "GolaCharacter.h"
#include "GolaTraccia.h"
#include "GolaTam.h"
#include "GolaBodyScale.h"
#include "Engine/OverlapResult.h"
#include "GolaAnimInstance.h"
#include "Misc/PackageName.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "GolaVfx.h"
#include "GolaProf.h"
#include "GolaFoe.h"
#include "GolaGameMode.h"
#include "GolaBakunawa.h"
#include "GolaScudoCenere.h"
#include "GolaChest.h"
#include "GolaFamiliar.h"
#include "GameFramework/SpringArmComponent.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/CapsuleComponent.h"
#include "Animation/SkeletalMeshActor.h"
#include "Animation/AnimSequence.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Components/StaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "GolaAudio.h"
#include "PhysicsEngine/PhysicsHandleComponent.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "InputActionValue.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "EngineUtils.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "UObject/ConstructorHelpers.h"
#include "InputMappingContext.h"
#include "InputAction.h"
#include "Misc/CommandLine.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/PointLight.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Engine/StaticMeshActor.h"
#include "Misc/Parse.h"
#include "HAL/IConsoleManager.h"
#include "GameFramework/PlayerController.h"
#include "NavigationInvokerComponent.h"
#include "UnrealClient.h"
#include "Misc/Paths.h"

AGolaCharacter::AGolaCharacter() {
	PrimaryActorTick.bCanEverTick = true;
	// i piani sono generati a runtime: il navmesh si costruisce attorno al giocatore (il volume creato a runtime non ha forma e il navmesh restava vuoto — i nemici non trovavano strade)
	{ UNavigationInvokerComponent* NI = CreateDefaultSubobject<UNavigationInvokerComponent>(TEXT("NavInvoker")); NI->SetGenerationRadii(4000.f, 4600.f); }
	GetCapsuleComponent()->InitCapsuleSize(38.f, 92.f);
	bUseControllerRotationYaw = false;
	GetCharacterMovement()->bOrientRotationToMovement = true;
	GetCharacterMovement()->RotationRate = FRotator(0, 720, 0);
	GetCharacterMovement()->MaxWalkSpeed = 520.f;
	GetCharacterMovement()->JumpZVelocity = 520.f;

	Boom = CreateDefaultSubobject<USpringArmComponent>("Boom");
	Boom->SetupAttachment(RootComponent);
	Boom->TargetArmLength = 420.f; Boom->bUsePawnControlRotation = true; Boom->SocketOffset = FVector(0, 60, 70);
	Boom->bEnableCameraLag = true; Boom->CameraLagSpeed = 12.f;
	Cam = CreateDefaultSubobject<UCameraComponent>("Cam");
	Cam->SetupAttachment(Boom, USpringArmComponent::SocketName);
	FPCam = CreateDefaultSubobject<UCameraComponent>("FPCam");
	FPCam->SetupAttachment(GetMesh(), "head");
	FPCam->SetRelativeLocation(FVector(10, 0, 0)); FPCam->bUsePawnControlRotation = true; FPCam->SetActive(false);

	WeaponMesh = CreateDefaultSubobject<UStaticMeshComponent>("WeaponMesh");
	WeaponMesh->SetupAttachment(GetMesh(), "hand_r"); WeaponMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	ShieldMesh = CreateDefaultSubobject<UStaticMeshComponent>("ShieldMesh");
	ShieldMesh->SetupAttachment(GetMesh(), "hand_l"); ShieldMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	MountMesh = CreateDefaultSubobject<UStaticMeshComponent>("MountMesh"); MountMesh->SetupAttachment(RootComponent); MountMesh->SetVisibility(false); MountMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	if (FPackageName::DoesPackageExist(TEXT("/Game/LaGola/Meshes/SM_Cavalcatura_Cavallo"))) {
		static ConstructorHelpers::FObjectFinder<UStaticMesh> Horse(TEXT("/Game/LaGola/Meshes/SM_Cavalcatura_Cavallo.SM_Cavalcatura_Cavallo"));
		if (Horse.Succeeded()) { MountMesh->SetStaticMesh(Horse.Object); MountMesh->SetRelativeScale3D(FVector(0.7f)); /* FBX già in cm */ MountMesh->SetRelativeLocation(FVector(0,0,-150)); MountMesh->SetRelativeRotation(FRotator(0,-90,0)); }
	}
	HairMesh = CreateDefaultSubobject<UStaticMeshComponent>("HairMesh"); HairMesh->SetupAttachment(GetMesh()); HairMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	BeardMesh = CreateDefaultSubobject<UStaticMeshComponent>("BeardMesh"); BeardMesh->SetupAttachment(GetMesh()); BeardMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	HornMesh = CreateDefaultSubobject<UStaticMeshComponent>("HornMesh"); HornMesh->SetupAttachment(GetMesh()); HornMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	PlayerAura = CreateDefaultSubobject<UPointLightComponent>("PlayerAura"); PlayerAura->SetupAttachment(RootComponent); PlayerAura->SetCastShadows(false); PlayerAura->SetRelativeLocation(FVector(0, 0, 40)); PlayerAura->SetIntensity(0.f); PlayerAura->SetAttenuationRadius(320.f); PlayerAura->SetCastShadows(false);
	MountRig = CreateDefaultSubobject<USkeletalMeshComponent>("MountRig"); MountRig->SetupAttachment(RootComponent); MountRig->SetVisibility(false); MountRig->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	GearMesh = CreateDefaultSubobject<USkeletalMeshComponent>("GearMesh"); GearMesh->SetupAttachment(GetMesh()); GearMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Grab = CreateDefaultSubobject<UPhysicsHandleComponent>("Grab");
	Grab->LinearDamping = 40.f; Grab->AngularDamping = 40.f; Grab->InterpolationSpeed = 30.f;

	// Il manichino è facoltativo. Le mani restano vuote fino alla scelta del modello.
	if (FPackageName::DoesPackageExist(TEXT("/Game/Characters/Mannequins/Meshes/SKM_Manny"))) {
		static ConstructorHelpers::FObjectFinder<USkeletalMesh> Manny(TEXT("/Game/Characters/Mannequins/Meshes/SKM_Manny.SKM_Manny"));
		if (Manny.Succeeded()) { GetMesh()->SetSkeletalMesh(Manny.Object); GetMesh()->SetRelativeLocation(FVector(0,0,-92)); GetMesh()->SetRelativeRotation(FRotator(0,-90,0)); }
	}
	// Input assets created by Content/Python/gola_setup.py
	static ConstructorHelpers::FObjectFinder<UInputMappingContext> FIMC(TEXT("/Game/LaGola/Input/IMC_Gola.IMC_Gola")); if (FIMC.Succeeded()) IMC = FIMC.Object;
	auto LoadIA = [](const TCHAR* N) -> UInputAction* { ConstructorHelpers::FObjectFinder<UInputAction> F(*FString::Printf(TEXT("/Game/LaGola/Input/%s.%s"), N, N)); return F.Succeeded() ? F.Object : nullptr; };
	IA_Move = LoadIA(TEXT("IA_Move")); IA_Look = LoadIA(TEXT("IA_Look")); IA_Attack = LoadIA(TEXT("IA_Attack")); IA_Block = LoadIA(TEXT("IA_Block")); IA_Roll = LoadIA(TEXT("IA_Roll"));
	IA_Interact = LoadIA(TEXT("IA_Interact")); IA_View = LoadIA(TEXT("IA_View")); IA_Grab = LoadIA(TEXT("IA_Grab")); IA_Throw = LoadIA(TEXT("IA_Throw"));
	IA_Class1 = LoadIA(TEXT("IA_Class1")); IA_Class2 = LoadIA(TEXT("IA_Class2")); IA_Class3 = LoadIA(TEXT("IA_Class3")); IA_Class4 = LoadIA(TEXT("IA_Class4"));
	IA_Dono1 = LoadIA(TEXT("IA_Dono1")); IA_Dono2 = LoadIA(TEXT("IA_Dono2")); IA_Dono3 = LoadIA(TEXT("IA_Dono3")); IA_Pause = LoadIA(TEXT("IA_Pause")); IA_Potion = LoadIA(TEXT("IA_Potion")); IA_Compass = LoadIA(TEXT("IA_Compass")); IA_Drink = LoadIA(TEXT("IA_Drink")); IA_Skills = LoadIA(TEXT("IA_Skills"));
}

void AGolaCharacter::BeginPlay() {
	Super::BeginPlay();
	GetMesh()->SetCanEverAffectNavigation(false);   // il corpo del giocatore non deve bucare il navmesh (fatto qui e non nel costruttore)
	// i comandi di gioco si attivano solo dopo il menù e il creatore (StartPlay): durante i menù l'input lo legge il HUD
	SetupGolaBody();
	SetClass(Cls); LastMsg.Empty();
	if (APlayerController* PCm = Cast<APlayerController>(GetController())) PCm->ConsoleCommand(TEXT("DisableAllScreenMessages"));   // niente scritte di debug del motore sopra il gioco
	Boom->ProbeSize = 16.f; GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	for (const TCHAR* MzModo : {TEXT("collaudo"), TEXT("foto"), TEXT("partita"), TEXT("camminata"), TEXT("provaatelier"), TEXT("salta")})
		if (FParse::Param(FCommandLine::Get(), MzModo) && !FParse::Param(FCommandLine::Get(), TEXT("rileggipartita"))) { GolaTracciaInizio(false); break; }
	if (FParse::Param(FCommandLine::Get(), TEXT("collaudo"))) { FGolaCreator::Randomize(Look); ApplyLook(); StartPlay(); StartSelfTest(); }
	else if (FParse::Param(FCommandLine::Get(), TEXT("foto"))) { StartPhotoTour(); }
	else if (FParse::Param(FCommandLine::Get(), TEXT("partita")) || FParse::Param(FCommandLine::Get(), TEXT("camminata"))) { FGolaCreator::Randomize(Look); ApplyLook(); StartPlay(); PartitaT = 0.f; }
	else if (FParse::Param(FCommandLine::Get(), TEXT("atelier"))) OpenCreator(false);
	else if (FParse::Param(FCommandLine::Get(), TEXT("salta"))) StartPlay();
	else EnterMenuCamera(0);
}

// ---------------- MENÙ / CREATORE / GIOCO ----------------
static void GolaInputMode(APlayerController* PC, bool bMenu) {
	if (!PC) return;
	PC->bShowMouseCursor = bMenu; PC->bEnableClickEvents = bMenu; PC->bEnableMouseOverEvents = bMenu;
	if (bMenu) { FInputModeGameAndUI M; M.SetHideCursorDuringCapture(false); M.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock); PC->SetInputMode(M); }
	else PC->SetInputMode(FInputModeGameOnly());
}
void AGolaCharacter::EnterMenuCamera(int32 State) {
	UIState = State; bCreatorOpen = (State == 2);
    // Lo sfondo scuro porta l'esposizione automatica a schiarire troppo i volti.
    // Alla chiusura del creatore tornano i valori del volume di Soglia o del piano.
    if (Cam)
    {
        Cam->PostProcessSettings.bOverride_AutoExposureBias = bCreatorOpen;
        if (bCreatorOpen) Cam->PostProcessSettings.AutoExposureBias = -3.25f;
    }
	// Posa della scheda originale di Grafica. Al rientro riprendono le animazioni.
	if (GetMesh()) GetMesh()->SetForceRefPose(bCreatorOpen);
	if (WeaponMesh) WeaponMesh->SetHiddenInGame(bCreatorOpen || bBodyHidden);
	if (ShieldMesh) ShieldMesh->SetHiddenInGame(bCreatorOpen || bBodyHidden);
	APlayerController* PC = Cast<APlayerController>(GetController());
	GolaInputMode(PC, State != 3);
	if (State == 3) { Boom->TargetArmLength = bMounted ? 620.f : 420.f; Boom->SocketOffset = FVector(0, 60, 70); Boom->bEnableCameraLag = true; Boom->bDoCollisionTest = true; return; }
	Boom->bEnableCameraLag = false;
	if (State == 2) {   // ritratto: la camera davanti al personaggio, lui a destra dello schermo (il pannello è a sinistra)
		Boom->TargetArmLength = 228.f; Boom->SocketOffset = FVector(0, -92, 0); Boom->bDoCollisionTest = false;
		if (PC) PC->SetControlRotation(FRotator(-2.f, GetActorRotation().Yaw + 180.f, 0));
	} else {            // titolo: veduta larga della piazza che gira piano
		Boom->TargetArmLength = 3400.f; Boom->SocketOffset = FVector(0, 0, 600); Boom->bDoCollisionTest = false;   // alto sopra i tetti, guarda verso la Gola (nord)
		if (PC) PC->SetControlRotation(FRotator(-20.f, 90.f, 0));
	}
}
// nasconde/mostra il corpo senza toccare la visibilità "logica" dei pezzi (lo scudo resta solo allo Scudiero, i capelli solo se ci sono)
void AGolaCharacter::SetBodyHidden(bool bHide) {
	bBodyHidden = bHide;
	for (USceneComponent* C : TArray<USceneComponent*>{ GetMesh(), GearMesh, HairMesh, BeardMesh, HornMesh, WeaponMesh, ShieldMesh }) if (UPrimitiveComponent* Pc = Cast<UPrimitiveComponent>(C)) Pc->SetHiddenInGame(bHide || (bCreatorOpen && (Pc == WeaponMesh || Pc == ShieldMesh)));
	{ extern void GolaPgPezziDi(AGolaCharacter*, TArray<USkeletalMeshComponent*>&); TArray<USkeletalMeshComponent*> Pz; GolaPgPezziDi(this, Pz); for (USkeletalMeshComponent* K : Pz) K->SetHiddenInGame(bHide); }
	for (UStaticMeshComponent* Pc : IrisParts) if (Pc) Pc->SetHiddenInGame(bHide);
}
// il creatore si fa in un "camerino": una pedana isolata fuori dalla città, con fondale scuro e luci, così si vede solo il personaggio
void AGolaCharacter::EnterCreatorStage(bool bEnter) {
	static const FVector Stage(-52000.f, -52000.f, 0.f);   // lontano da tutto: a (90 m, 90 m) ora c'è la città e dietro al personaggio si vedevano le case
	if (bEnter) {
		const bool bGiaSu = bOnStage; if (!bOnStage) PreStageLoc = GetActorLocation(); bOnStage = true;
		if (StageActors.Num() == 0) {
			UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")); UStaticMesh* Cyl = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
			auto Mk = [&](UStaticMesh* M, FVector L, FVector Sc) { AStaticMeshActor* A = GetWorld()->SpawnActor<AStaticMeshActor>(L, FRotator::ZeroRotator); A->SetMobility(EComponentMobility::Movable); A->GetStaticMeshComponent()->SetStaticMesh(M); A->SetActorScale3D(Sc); StageActors.Add(A); return A; };
			UMaterialInterface* MB = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/M_Gola.M_Gola"), nullptr, LOAD_NoWarn | LOAD_Quiet);
			auto Col = [&](AStaticMeshActor* A, FLinearColor C) { if (A && MB) { UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(MB, A); D->SetVectorParameterValue("Color", C); A->GetStaticMeshComponent()->SetMaterial(0, D); } };   // senza materiale si vedeva la scacchiera grigia di Unreal
			Col(Mk(Cube, Stage + FVector(0, 0, -50), FVector(30, 30, 1)), FLinearColor(0.06f, 0.05f, 0.05f));                 // pavimento scuro
			Col(Mk(Cyl, Stage + FVector(0, 0, -2), FVector(2.6f, 2.6f, 0.05f)), FLinearColor(0.07f, 0.062f, 0.058f));         // pedana di pietra scura (20 nov: niente più disco rosa)
			Col(Mk(Cube, Stage + FVector(-490, 0, 400), FVector(1, 30, 10)), FLinearColor(0.04f, 0.035f, 0.045f));            // fondale dietro
			auto Lt = [&](FVector L, float I, FLinearColor C) { APointLight* PL = GetWorld()->SpawnActor<APointLight>(L, FRotator::ZeroRotator); PL->PointLightComponent->SetCastShadows(false); PL->PointLightComponent->SetIntensityUnits(ELightUnits::Candelas); PL->PointLightComponent->SetIntensity(I); PL->PointLightComponent->SetLightColor(C); PL->PointLightComponent->SetAttenuationRadius(1500.f); StageActors.Add(PL); };
			Lt(Stage + FVector(185, -115, 230), 118.f, FLinearColor(1.f, 0.88f, 0.76f));   // luce principale calda
			Lt(Stage + FVector(145, 145, 145), 65.f, FLinearColor(0.6f, 0.7f, 1.f));      // riempimento freddo, più tenue
			Lt(Stage + FVector(-120, 0, 220), 48.f, FLinearColor(1.f, 0.6f, 0.36f));     // controluce di brace: stacca la sagoma dal fondo
		}
		{ /* a ogni ingresso (e a ogni cambio d'aspetto) ricontrolla i colori della pedana: nelle foto dopo la prima tornava la scacchiera grigia */
		  UMaterialInterface* MB2 = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/M_Gola.M_Gola"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		  static const FLinearColor StCol[3] = { FLinearColor(0.035f, 0.03f, 0.03f), FLinearColor(0.07f, 0.062f, 0.058f), FLinearColor(0.02f, 0.018f, 0.022f) };
		  int32 Si = 0;
		  for (AActor* SAc : StageActors) { AStaticMeshActor* Sm = Cast<AStaticMeshActor>(SAc); if (!IsValid(Sm)) continue; if (Si >= 3) break;
			UStaticMeshComponent* Smc = Sm->GetStaticMeshComponent(); UMaterialInstanceDynamic* Cur = Smc ? Cast<UMaterialInstanceDynamic>(Smc->GetMaterial(0)) : nullptr;
			if (MB2 && Smc && (!Cur || Cur->Parent != MB2)) { UMaterialInstanceDynamic* D2 = UMaterialInstanceDynamic::Create(MB2, Sm); D2->SetVectorParameterValue("Color", StCol[Si]); Smc->SetMaterial(0, D2); }
			Si++; } }
		if (!bGiaSu) { SetActorLocation(Stage + FVector(0, 0, 100)); SetActorRotation(FRotator(0, 0, 0)); } GetCharacterMovement()->StopMovementImmediately();
	} else if (bOnStage) { bOnStage = false; SetActorLocation(PreStageLoc + FVector(0, 0, 20)); }
}
void AGolaCharacter::StartPlay() {
	Pg.Init();
	if (Indossa.Num() == 0) for (const TCHAR* N : { TEXT("Cappuccio di cuoio"), TEXT("Giubba imbottita"), TEXT("Guanti da lavoro"), TEXT("Stivali da guado") }) for (const FGolaArmatura& A : FGolaGear::Armature()) if (A.Nome == N) { Indossa.Add(A); break; }   // vestiti di partenza
	if (Armi.Num() == 0) { Armi.Add(FGolaGear::Nuova(TEXT("Lama del Discensore"), true)); ArmaSel = 0; }   // l'arma iniziale non si perde mai
	AdeguaStileAllArma();
	APlayerController* PC = Cast<APlayerController>(GetController());
	if (PC) if (auto* Sub = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer())) if (IMC && !Sub->HasMappingContext(IMC)) Sub->AddMappingContext(IMC, 0);
	EnterMenuCamera(3);
	if (PC) { PC->SetControlRotation(FRotator(-12.f, GetActorRotation().Yaw, 0)); if (PC->PlayerCameraManager) { PC->PlayerCameraManager->ViewPitchMin = -65.f; PC->PlayerCameraManager->ViewPitchMax = 30.f; } }   // niente camera "da terra" che guarda il cielo
	LastMsg.Empty();
}
void AGolaCharacter::OpenCreator(bool bFromMirror) {
	bCreatorFromMirror = bFromMirror; CreatorTab = 0; CreatorRow = 0;
	if (APlayerController* PC = Cast<APlayerController>(GetController())) if (auto* Sub = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer())) if (IMC) Sub->RemoveMappingContext(IMC);
	GetCharacterMovement()->StopMovementImmediately();
	EnterCreatorStage(true);
	EnterMenuCamera(2);
}
void AGolaCharacter::CloseCreator(bool bConfirm) {
	EnterCreatorStage(false);
	ApplyLook(); ApplyClassGear();
	StartPlay();
}

void AGolaCharacter::SetupPlayerInputComponent(UInputComponent* PIC) {
	Super::SetupPlayerInputComponent(PIC);
	auto* EIC = Cast<UEnhancedInputComponent>(PIC); if (!EIC) return;
	auto B = [&](UInputAction* A, ETriggerEvent E, auto Fn) { if (A) EIC->BindAction(A, E, this, Fn); };
	B(IA_Move, ETriggerEvent::Triggered, &AGolaCharacter::Move);
	B(IA_Move, ETriggerEvent::Completed, &AGolaCharacter::Move);
	B(IA_Look, ETriggerEvent::Triggered, &AGolaCharacter::LookInput);
	B(IA_Attack, ETriggerEvent::Started, &AGolaCharacter::AttackPressed);
	B(IA_Attack, ETriggerEvent::Completed, &AGolaCharacter::AttackReleased);
	B(IA_Block, ETriggerEvent::Started, &AGolaCharacter::BlockPressed);
	B(IA_Block, ETriggerEvent::Completed, &AGolaCharacter::BlockReleased);
	B(IA_Roll, ETriggerEvent::Started, &AGolaCharacter::RollPressed);
	B(IA_Interact, ETriggerEvent::Started, &AGolaCharacter::InteractPressed);
	B(IA_View, ETriggerEvent::Started, &AGolaCharacter::ToggleView);
	B(IA_Grab, ETriggerEvent::Started, &AGolaCharacter::GrabPressed);
	B(IA_Throw, ETriggerEvent::Started, &AGolaCharacter::ThrowPressed);
	B(IA_Dono1, ETriggerEvent::Started, &AGolaCharacter::Dono1);
	B(IA_Dono2, ETriggerEvent::Started, &AGolaCharacter::Dono2);
	B(IA_Dono3, ETriggerEvent::Started, &AGolaCharacter::Dono3);
	B(IA_Pause, ETriggerEvent::Started, &AGolaCharacter::PausePressed);
	B(IA_Potion, ETriggerEvent::Started, &AGolaCharacter::PotionPressed);
	B(IA_Compass, ETriggerEvent::Started, &AGolaCharacter::CompassPressed);
	B(IA_Drink, ETriggerEvent::Started, &AGolaCharacter::Drink);
	B(IA_Skills, ETriggerEvent::Started, &AGolaCharacter::SkillsPressed);
	auto ClassOrChoice = [this](int32 I) { if (bCreatorOpen) { CreatorKey(I); return; } if (bSkillsOpen) { SkillsBuy(I); return; } if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) if (GM->InDialogue()) { GM->Choose(I); return; } if (I == 0) { ToggleMount(); return; } };   // 1 = fischia/smonta la cavalcatura (la classe si sceglie nel creatore o nel menu di prova F10)
	if (IA_Class1) EIC->BindActionValueLambda(IA_Class1, ETriggerEvent::Started, [=](const FInputActionValue&){ ClassOrChoice(0); });
	if (IA_Class2) EIC->BindActionValueLambda(IA_Class2, ETriggerEvent::Started, [=](const FInputActionValue&){ ClassOrChoice(1); });
	if (IA_Class3) EIC->BindActionValueLambda(IA_Class3, ETriggerEvent::Started, [=](const FInputActionValue&){ ClassOrChoice(2); });
	if (IA_Class4) EIC->BindActionValueLambda(IA_Class4, ETriggerEvent::Started, [=](const FInputActionValue&){ ClassOrChoice(3); });
	if (IA_Throw) EIC->BindActionValueLambda(IA_Throw, ETriggerEvent::Completed, [this](const FInputActionValue&) { extern bool GolaCaricaRilascia(AGolaCharacter*); extern void GolaPesanteArma(); if (GolaCaricaRilascia(this)) { GolaPesanteArma(); AttackPressed(); } });   /* (28 nov) rilascio del colpo forte caricato */
}

// ---------------- COLPO A TEMPO (27 nov, Docs/COMBATTIMENTO_NUOVO.md) ----------------
// Prima il danno partiva nell'istante del tasto, prima che la lama si muovesse. Ora ogni colpo ha una CARICA (il corpo si gira
// morbido verso il bersaglio e scatta verso di lui, niente camminata), poi il colpo (DoSwing), il FERMO di entrambi all'impatto
// e un RECUPERO in cui il tasto premuto resta in coda. La capriola annulla la carica. Tutto regolabile da console senza compilare.
static float GolaColpoT = -1.f, GolaDopoColpoT = 0.f, GolaScattoResto = 0.f, GolaScattoVel = 0.f; static FVector GolaScattoDir = FVector::ForwardVector;
static float GolaParaT = -10.f, GolaParaGap = 10.f;   /* (29 nov) ultima pressione del colpo leggero e distanza dalla precedente (parata) */
static bool GolaCodaL = false, GolaCodaP = false, GolaInColpo = false; static TWeakObjectPtr<AGolaFoe> GolaMira;
static float GCaricaL = 0.16f, GCaricaP = 0.30f, GRecuperoAtk = 0.14f, GScattoMaxL = 160.f, GScattoMaxP = 240.f, GHitStopG = 0.065f, GDurataLeggero = 0.55f, GMuoviRecupero = 0.25f;
static FAutoConsoleVariableRef CVarCaricaL(TEXT("gola.CaricaLeggero"), GCaricaL, TEXT("Secondi fra il tasto e il colpo leggero"));
static FAutoConsoleVariableRef CVarCaricaP(TEXT("gola.CaricaPesante"), GCaricaP, TEXT("Secondi fra il tasto e il colpo pesante"));
static FAutoConsoleVariableRef CVarRecAtk(TEXT("gola.RecuperoColpo"), GRecuperoAtk, TEXT("Recupero dopo il colpo: il tasto premuto parte alla fine"));
static FAutoConsoleVariableRef CVarScL(TEXT("gola.ScattoLeggero"), GScattoMaxL, TEXT("Scatto massimo verso il bersaglio (cm) del leggero"));
static FAutoConsoleVariableRef CVarScP(TEXT("gola.ScattoPesante"), GScattoMaxP, TEXT("Scatto massimo verso il bersaglio (cm) del pesante"));
static FAutoConsoleVariableRef CVarHsG(TEXT("gola.FermoGiocatore"), GHitStopG, TEXT("Fermo del giocatore all'impatto (s)"));
static FAutoConsoleVariableRef CVarDurL(TEXT("gola.DurataLeggero"), GDurataLeggero, TEXT("Durata dell'animazione del colpo leggero (s)"));
static FAutoConsoleVariableRef CVarMvR(TEXT("gola.MuoviRecupero"), GMuoviRecupero, TEXT("Quanto ti muovi durante il recupero (0-1)"));
/* (28 nov) STILE PER ARMA alla Monster Hunter: ogni arma un ritmo diverso. Moltiplica i tempi e le misure di base qui sopra.
   Carica (tempo prima del colpo), Recupero, Scatto (quanto ti porta avanti), Portata, Angolo, Danno, Stamina, Durata dell'animazione, Colpi della catena. */
struct FGolaStile { float Carica, Recupero, Scatto, Portata, Angolo, Danno, Stamina, Durata; int32 Colpi; const TCHAR* Nome; };
static FGolaStile GolaStileDi(AGolaCharacter* P) {
	using T = EGolaArmaTipo; T Tp = T::Spada;
	if (FGolaArma* A = P ? P->ArmaInMano() : nullptr) if (const FGolaArmaDef* D = FGolaGear::Arma(A->Def)) Tp = D->Tipo;
	switch (Tp) {
	case T::SpadaCorta:                 return { 0.75f, 0.70f, 0.90f, 0.90f, 1.00f, 0.85f, 0.75f, 0.80f, 4, TEXT("spada corta: rapida") };
	case T::Spadone: case T::LamaLunga: return { 1.85f, 1.90f, 0.80f, 1.25f, 1.35f, 1.70f, 1.80f, 1.55f, 3, TEXT("spadone: lento e devastante") };
	case T::Ascia:                      return { 1.50f, 1.60f, 0.90f, 1.10f, 1.15f, 1.45f, 1.50f, 1.35f, 3, TEXT("ascia: pesante") };
	case T::Mazza:                      return { 1.60f, 1.70f, 0.85f, 1.05f, 1.20f, 1.50f, 1.65f, 1.40f, 3, TEXT("mazza: stordisce") };
	case T::Lancia:                     return { 1.10f, 1.10f, 1.40f, 1.45f, 0.50f, 1.05f, 1.00f, 1.05f, 4, TEXT("lancia: portata lunga, colpi dritti") };
	case T::Pugnali: case T::DoppieLame:return { 0.55f, 0.55f, 0.85f, 0.80f, 1.15f, 0.60f, 0.60f, 0.62f, 6, TEXT("pugnali: raffiche") };
	case T::Bastone:                    return { 1.10f, 1.10f, 0.90f, 1.15f, 1.10f, 0.90f, 1.00f, 1.10f, 3, TEXT("bastone") };
	default:                            return { 1.00f, 1.00f, 1.00f, 1.00f, 1.00f, 1.00f, 1.00f, 1.00f, 4, TEXT("spada") };
	} }
float GolaDurataLeggero() { return GDurataLeggero; }   /* GolaPlayerBody.cpp */
float GolaDurataLeggeroDi(AGolaCharacter* P) { return GDurataLeggero * GolaStileDi(P).Durata; }
static AGolaFoe* GolaMiraScegli(AGolaCharacter* P) {   /* il bersaglio del colpo: quello agganciato, altrimenti il più vicino davanti alla camera */
	if (P->LockTarget.IsValid() && !P->LockTarget->bDead && FVector::Dist2D(P->LockTarget->GetActorLocation(), P->GetActorLocation()) < 450.f) return P->LockTarget.Get();
	AGolaFoe* MzBest = nullptr; const FVector Cf = FRotator(0, P->GetControlRotation().Yaw, 0).Vector(); float BS = 1e9f;
	for (TActorIterator<AGolaFoe> It(P->GetWorld()); It; ++It) { if (It->bDead || !It->bHostile) continue; FVector D = It->GetActorLocation() - P->GetActorLocation(); D.Z = 0; const float Dd = D.Size() - It->GetSimpleCollisionRadius(); if (Dd > 380.f) continue;
		const float Dot = FVector::DotProduct(Cf, D.GetSafeNormal()); if (Dot < -0.2f && Dd > 120.f) continue; const float S = Dd * (2.f - Dot); if (S < BS) { BS = S; MzBest = *It; } }
	return MzBest; }
static void GolaColpoInizia(AGolaCharacter* P, bool bPesante) {   /* parte la carica: bersaglio, scatto verso di lui */
	const FGolaStile MzSt = GolaStileDi(P); GolaColpoT = (bPesante ? GCaricaP : GCaricaL) * MzSt.Carica; GolaDopoColpoT = 0.f; AGolaFoe* Mz = P->bFirstPerson ? nullptr : GolaMiraScegli(P); GolaMira = Mz;
	const float MzMax = (bPesante ? GScattoMaxP : GScattoMaxL) * MzSt.Scatto;
	if (Mz) { FVector D = Mz->GetActorLocation() - P->GetActorLocation(); D.Z = 0.f; const float Cont = D.Size() - Mz->GetSimpleCollisionRadius() - P->GetSimpleCollisionRadius() - 40.f;
		GolaScattoDir = D.GetSafeNormal(); GolaScattoResto = FMath::Clamp(Cont, 0.f, MzMax); }
	else { GolaScattoDir = FRotator(0, (P->MoveInput.IsNearlyZero() ? P->GetActorRotation().Yaw : P->GetControlRotation().Yaw + FMath::RadiansToDegrees(FMath::Atan2(P->MoveInput.X, P->MoveInput.Y))), 0).Vector(); GolaScattoResto = MzMax * 0.4f; }
	GolaScattoVel = GolaScattoResto / FMath::Max(0.06f, GolaColpoT + 0.05f); }
static void GolaColpoTick(AGolaCharacter* P, float Dt) {   /* rotazione morbida e scatto (spazzata: si ferma contro il nemico) */
	if (GolaColpoT > 0.f) { FVector Vd = GolaScattoDir; if (AGolaFoe* Mz = GolaMira.Get()) if (!Mz->bDead) { Vd = Mz->GetActorLocation() - P->GetActorLocation(); Vd.Z = 0.f; Vd.Normalize(); }
		const FRotator Mr = FMath::RInterpTo(P->GetActorRotation(), FRotator(0, Vd.Rotation().Yaw, 0), Dt, 22.f); P->SetActorRotation(Mr); }
	if (GolaScattoResto > 0.f) { const float Mp = FMath::Min(GolaScattoResto, GolaScattoVel * Dt); GolaScattoResto -= Mp; FHitResult Hs; P->AddActorWorldOffset(GolaScattoDir * Mp, true, &Hs); if (Hs.bBlockingHit) GolaScattoResto = 0.f; } }
static void GolaColpoAnnulla() { GolaColpoT = -1.f; GolaDopoColpoT = 0.f; GolaScattoResto = 0.f; GolaCodaL = GolaCodaP = false; }
float GolaFermoGiocatore() { return GHitStopG; }
bool GolaCaricaInCorso();   /* colpo forte caricato (piu sotto) */
static bool GolaRallentatore = false; static double GolaContrattaccoFino = 0.0; static TWeakObjectPtr<AGolaFoe> GolaContrattaccoSu;   /* (27 nov) schivata/parata perfetta: rallentatore e contrattacco */
static void GolaRallenta(AGolaCharacter* P, float SecReali, float Scala) {   /* il mondo rallenta, tu no (Stellar Blade / Bayonetta) */
	GolaRallentatore = true; UGameplayStatics::SetGlobalTimeDilation(P, Scala); P->CustomTimeDilation = 1.f / Scala; TWeakObjectPtr<AGolaCharacter> WP = P; FTimerHandle Th;
	P->GetWorldTimerManager().SetTimer(Th, [WP]() { GolaRallentatore = false; if (WP.IsValid()) { UGameplayStatics::SetGlobalTimeDilation(WP.Get(), 1.f); WP->CustomTimeDilation = 1.f; } }, SecReali * Scala, false); }
static bool GolaL1Usato = false;   /* (29 nov) L1 usato come modificatore: al rilascio niente mossa speciale */
bool GolaL1ModificatoreUsato() { const bool b = GolaL1Usato; GolaL1Usato = false; return b; }
static bool GolaL1Tenuto(const AGolaCharacter* P) { const APlayerController* Pc = P ? Cast<APlayerController>(P->GetController()) : nullptr; return Pc && Pc->IsInputKeyDown(EKeys::Gamepad_LeftShoulder); }
static bool GolaColpoIstant = false; void GolaColpoIstantaneo(bool b) { GolaColpoIstant = b; }   /* collaudo: tanti tasti nello stesso fotogramma, il colpo parte subito come prima */

// ---------------- Input handlers ----------------
void AGolaCharacter::Move(const FInputActionValue& V) {
	MoveInput = V.Get<FVector2D>();
	if (bStaggered || bRolling || bSkillsOpen) return;
	if (auto* GMm = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) if (GMm->MenuKind > 0) { MoveInput = FVector2D::ZeroVector; return; }   // bacheca/negozio aperti
	if (auto* GMd = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) if (GMd->InDialogue()) { MoveInput = FVector2D::ZeroVector; return; }   // mentre parli resti fermo: le frecce scelgono la risposta
	float MzStorto = 0.f; if (auto* GMe = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) MzStorto = FMath::Clamp(GMe->Ebbrezza / 6.f, 0.f, 1.f);
	const FRotator YawRot(0, GetControlRotation().Yaw + (MzStorto > 0.f ? FMath::Sin(GetWorld()->GetTimeSeconds() * 0.7f) * 22.f * MzStorto : 0.f), 0);   // ubriaco: il passo va un po' dove vuole lui
	const float MzK = GolaColpoT > 0.f ? 0.f : GolaCaricaInCorso() ? 0.25f : GolaDopoColpoT > 0.f ? GMuoviRecupero : 1.f;   /* caricando il colpo forte ti muovi piano */   /* (27 nov) mentre colpisci non cammini: lo spostamento lo fa lo scatto del colpo */
	if (MzK <= 0.f) return;
	AddMovementInput(FRotationMatrix(YawRot).GetUnitAxis(EAxis::X), MoveInput.Y * MzK);
	AddMovementInput(FRotationMatrix(YawRot).GetUnitAxis(EAxis::Y), MoveInput.X * MzK);
}
// L'ALCOL SULLA VISTA (richiesta di Brendon, come The Witcher o GTA): la camera ondeggia, immagine un po' sdoppiata e sfocata ai bordi, colori sbavati.
// Cresce con quanto hai bevuto (Ebbrezza 0..6) e passa col tempo (CiboTick la fa scendere di un'unità al minuto).
static void GolaEbbrezzaTick(AGolaCharacter* Me) {
	AGolaGameMode* GMe = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(Me)); const float U = GMe ? FMath::Clamp(GMe->Ebbrezza / 6.f, 0.f, 1.f) : 0.f;
	static float UPrima = 0.f; if (U <= 0.f && UPrima <= 0.f) return; UPrima = U;   // da sobri non tocca niente
	const float Tt = Me->GetWorld()->GetTimeSeconds();
	for (UCameraComponent* C : { Me->Cam, Me->FPCam }) { if (!C) continue;
		FPostProcessSettings& PP = C->PostProcessSettings; C->PostProcessBlendWeight = 1.f;
		PP.bOverride_SceneFringeIntensity = U > 0.01f; PP.SceneFringeIntensity = 4.5f * U;   // aberrazione: i bordi si sdoppiano in rosso e blu
		PP.bOverride_VignetteIntensity = U > 0.01f; PP.VignetteIntensity = 0.4f + 0.6f * U;
		PP.bOverride_ColorSaturation = U > 0.01f; PP.ColorSaturation = FVector4(1.f + 0.25f * U, 1.f + 0.1f * U, 1.f - 0.1f * U, 1.f);   // colori un po' sbavati e caldi
		PP.bOverride_MotionBlurAmount = U > 0.01f; PP.MotionBlurAmount = 0.5f + 1.5f * U;
		C->SetRelativeRotation(FRotator(FMath::Sin(Tt * 1.1f) * 2.5f * U, C->GetRelativeRotation().Yaw, FMath::Sin(Tt * 0.8f) * 6.f * U));   // la testa che gira
		C->SetFieldOfView(90.f + FMath::Sin(Tt * 0.6f) * 5.f * U); }
}
void AGolaCharacter::LookInput(const FInputActionValue& V) { const FVector2D L = V.Get<FVector2D>(); AddControllerYawInput(L.X); AddControllerPitchInput(-L.Y); }

void AGolaCharacter::ToggleView() {
	if (ChordGate(4)) return;
	bFirstPerson = !bFirstPerson;
	Cam->SetActive(!bFirstPerson); FPCam->SetActive(bFirstPerson);
	GetCharacterMovement()->bOrientRotationToMovement = !bFirstPerson;
	bUseControllerRotationYaw = bFirstPerson;
	{ extern void GolaPgPezziDi(AGolaCharacter*, TArray<USkeletalMeshComponent*>&); TArray<USkeletalMeshComponent*> Pz; GolaPgPezziDi(this, Pz); for (USkeletalMeshComponent* K : Pz) { const FString Nk = K->GetName(); if (Nk.Contains(TEXT("Capelli")) || Nk.Contains(TEXT("Barba")) || Nk.Contains(TEXT("Baffi")) || Nk.Contains(TEXT("Sopracc"))) K->SetOwnerNoSee(bFirstPerson); } }   /* (25 nov) in prima persona niente capelli davanti agli occhi */
	GetMesh()->SetOwnerNoSee(false); // keep arms visible; head hidden via material in FP
	Say(bFirstPerson ? TEXT("Prima persona") : TEXT("Terza persona"));
}

void AGolaCharacter::ToggleLock() {
	if (LockTarget.IsValid()) { LockTarget = nullptr; return; }
	const FVector Fw = FRotator(0, GetControlRotation().Yaw, 0).Vector(); AGolaFoe* Best = nullptr; float BS = 1e9f;
	for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) { if (It->bDead || !It->bHostile) continue; const FVector D = It->GetActorLocation() - GetActorLocation(); const float Dist = D.Size(); if (Dist > 1800.f) continue;
		const float Sc = Dist * (2.f - FVector::DotProduct(D.GetSafeNormal2D(), Fw)); if (Sc < BS) { BS = Sc; Best = *It; } }
	LockTarget = Best; if (!Best) Say(TEXT("Nessun nemico da agganciare qui vicino."));
}
bool AGolaCharacter::CanCallMount(FString& Why) const {
	AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(GetWorld()));
	if (MountsOwned == 0) { Why = TEXT("Non hai una cavalcatura. Comprane una alla Stalla di Soglia (a ovest della piazza) con le monete."); return false; }
	if (GetCharacterMovement()->IsSwimming() || GetCharacterMovement()->IsFalling()) { Why = TEXT("Nessun animale ti raggiunge qui."); return false; }
	if (GM && GM->InInterior()) { Why = TEXT("Non puoi far entrare un cavallo in casa. Esci prima."); return false; }
	if (GM && GM->CurrentFloor > 0) {
		if (GM->CurrentFloor % 10 == 0) { Why = TEXT("Nella tana del padrone l'animale si rifiuta di scendere."); return false; }
		if (GM->ActiveBoss) { Why = TEXT("Il padrone del piano ti guarda: nessun animale si avvicina."); return false; }
		const int32 Biome = (GM->CurrentFloor - 1) / 10;   // 2 lago, 4 mare: troppa acqua
		if (Biome == 2 || Biome == 4) { Why = TEXT("Troppa acqua: la cavalcatura non può arrivare fin qui."); return false; }
		for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && It->bHostile && FVector::Dist(It->GetActorLocation(), GetActorLocation()) < 900.f) { Why = TEXT("Troppi nemici vicini: il fischio si perde nel combattimento."); return false; }
	}
	return true;
}
void AGolaCharacter::ToggleMount() {
	AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this));
	if (!bMounted) { FString Why; if (!CanCallMount(Why)) { Say(Why); return; }
		if (!OwnsMount(MountKind)) for (int32 k = 0; k < 3; k++) if (OwnsMount(k)) { MountKind = k; SetupMountRig(); break; }
		if (GM) GM->SpawnVFX(TEXT("Onda_Urto"), GetActorLocation() - FVector(0, 0, 85), FRotator::ZeroRotator, 0.2f, 1.4f, 0.5f); }
	bMounted = !bMounted; MountMesh->SetVisibility(bMounted && !bMountRigged); if (MountRig) MountRig->SetVisibility(bMounted && bMountRigged); MountAnimCur.Empty();
	GetCharacterMovement()->MaxWalkSpeed = bMounted ? MountSpeed() : 520.f; GetCharacterMovement()->RotationRate = FRotator(0, bMounted ? (MountKind == 1 ? 300 : MountKind == 2 ? 200 : 240) : 720, 0);
	GetMesh()->SetRelativeLocation(FVector(0,0, bMounted ? (bMountRigged ? -21.f : -20.f) : -92.f * Look.HeightCm() / 180.f)); PlayerAnimCur.Empty(); PlayerAnimLock = 0.f; Boom->TargetArmLength = bMounted ? 620.f : 420.f;
	Say(bMounted ? TEXT("Fischi: la tua cavalcatura arriva al galoppo. In sella travolgi i nemici, ma non puoi combattere (1 per smontare).") : TEXT("Smonti.")); GolaSfx(this, TEXT("Cavalcatura"), GetActorLocation(), 0.8f);
}
// stato della rotolata e della corsa (un solo giocatore: niente campi nuovi nell'header, che farebbero ricompilare tutto)
UMaterialInterface* GolaVfxAdditivo(const FString& NomeMat);   /* GolaVfx.cpp */
static FVector GolaRollDir = FVector::ForwardVector, GolaRollStart = FVector::ZeroVector; static float GolaRollDur = 0.5f, GolaRollDist = 400.f, GolaRollVelBase = 0.f, GolaRollAccBase = 2048.f, GolaRollCoda = 0.f, GolaAtkCoda = 0.f, GolaCorsaVelBase = 0.f; static bool GolaRollPasso = false, GolaCorsa = false;
// (19 nov) LEGGERO / PESANTE su due tasti (Docs\COMBATTIMENTO.md): il pesante è R / Y del pad (quando non tieni un oggetto) e il clic destro per chi non lo usa
// per scudo, arco o magia. Le COMBO dipendono dalla sequenza: L-L-P Squarcio (lancia in aria i piccoli), L-P-P Rintocco (colpo a terra tutto attorno),
// P-P Spezzaguardia (tanta postura), L-L-L-P Mietitura (giro completo); pesante dopo la capriola = affondo pesante, in corsa = spallata, in aria = picchiata.
static bool GolaPesanteNext = false, GolaCodaPesante = false, GolaPicchiata = false; static FString GolaSeq; static float GolaSeqT = -10.f, GolaPicchiataT = 0.f; static int32 GolaSwingTipo = 0, GolaTipoMemo = 0;
static const TCHAR* GolaAnimOVecchia(const TCHAR* Nome) {   /* l'animazione nuova se c'è, altrimenti il vecchio Attack3 */	static TMap<FString, bool> MzC; const FString K(Nome); if (const bool* B = MzC.Find(K)) return *B ? Nome : TEXT("Attack3");	const bool bOk = FPackageName::DoesPackageExist(FString::Printf(TEXT("/Game/LaGola/Creatures/Gola_Corpo/A_Gola_Corpo_%s"), Nome)); MzC.Add(K, bOk); return bOk ? Nome : TEXT("Attack3"); }
float GolaFameMulDanno(); float GolaFameRisucchio(float Dmg); void GolaFameAggiungi(float Q); void GolaFameDivora(AGolaCharacter* P, AGolaFoe* F); void GolaFameTick(AGolaCharacter* P, float Dt);   /* GolaFame.cpp */
void GolaPosturaColpo(AGolaFoe* F, float Q, AGolaCharacter* P);   /* GolaPostura.cpp */
int32 GolaUltimaCombo() { return GolaTipoMemo; }   /* per il collaudo: tipo dell'ultimo colpo (0 leggero, 1 pesante, 2 Squarcio, 3 Rintocco, 4 Spezzaguardia, 5 Mietitura, 6 affondo pesante, 7 spallata, 8 picchiata) */
void GolaPesanteArma() { GolaPesanteNext = true; }   /* il prossimo AttackPressed è un colpo pesante (collaudo) */
void AGolaCharacter::AttackPressed() {
	if (GolaL1Tenuto(this) && !GolaPesanteNext) { GolaL1Usato = true; Dono1(); return; }   /* (29 nov) L1+Quadrato = primo dono */
	const bool bPes = GolaPesanteNext; GolaPesanteNext = false;
	if (!bPes) { const float MzOra = GetWorld()->GetTimeSeconds(); GolaParaGap = MzOra - GolaParaT; GolaParaT = MzOra; }   /* (29 nov) parata alla Raiden: conta il momento in cui premi, anche se il colpo va in coda al recupero */
	if (auto* Gq = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) if (Gq->QteAttivo()) { Gq->QtePremi(0, this); return; }   // tasti a tempo del gigante
	if (bRolling) { GolaAtkCoda = RollT + 0.25f; GolaCodaPesante = bPes; return; }   /* (13 nov) premuto in capriola: parte appena finisce (ed è un Affondo) */ if (bStaggered) return;
	if (auto* GMm = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) if (GMm->MenuKind > 0) return;
	if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) if (GM->InDialogue()) { const int32 N = GM->CurDlg.Nodes[GM->DlgNode].Choices.Num(); GM->Choose(N > 0 ? FMath::Clamp(DlgSel, 0, N - 1) : 0); DlgSel = 0; return; }
	if (bMounted) { Say(TEXT("Smonta per combattere (E alla stalla o premi 1)")); return; }
	if (FPlatformTime::Seconds() < GolaContrattaccoFino && GolaContrattaccoSu.IsValid() && !GolaContrattaccoSu->bDead && Cls != EGolaClass::Arciere && Cls != EGolaClass::Pistolero) {   /* (27 nov) CONTRATTACCO: scatto alle sue spalle e colpo critico */
		AGolaFoe* MzF = GolaContrattaccoSu.Get(); GolaContrattaccoFino = 0.0; GolaContrattaccoSu = nullptr;
		const FVector MzD = MzF->GetActorForwardVector().GetSafeNormal2D(); const FVector MzDove = MzF->GetActorLocation() - MzD * (MzF->GetSimpleCollisionRadius() + 110.f);
		if (auto* GMw = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) { GMw->SpawnVFX(TEXT("Scia"), GetActorLocation(), FRotator(0, (MzDove - GetActorLocation()).Rotation().Yaw, 0), 0.8f, 1.4f, 0.3f); }
		SetActorLocation(FVector(MzDove.X, MzDove.Y, GetActorLocation().Z), true, nullptr, ETeleportType::TeleportPhysics); SetActorRotation(FRotator(0, MzD.Rotation().Yaw, 0)); LockTarget = MzF;
		SwingMul = FMath::Max(SwingMul, 2.5f); bCritNext = true; GolaColpoT = -1.f; GolaDopoColpoT = 0.f; GolaCodaL = GolaCodaP = false; AttackCd = 0.f; Say(TEXT("CONTRATTACCO")); }
	if (ManoSx == 3) { extern void GolaMagiaPremi(AGolaCharacter*, bool); GolaMagiaPremi(this, false); return; }   // magia in entrambe le mani: tieni per caricare (o getto), rilascia per lanciare; L2 runa
	if (Cls == EGolaClass::Arciere) { bBowCharging = true; BowCharge = 0;   /* (27 nov) tendere in aria o subito dopo una schivata = rallentatore per mirare */
		if (!GolaRallentatore && (GetCharacterMovement()->IsFalling() || GetWorld()->GetTimeSeconds() - LastRollEnd < 0.6f)) { GolaRallenta(this, 1.3f, 0.3f); Say(TEXT("Mira...")); } return; }
	if (Cls == EGolaClass::Pistolero) { DoShoot(); return; }
	// MGR parry: the swing itself IS the parry when timed against an incoming hit (handled in ReceiveHit via AttackT window)
	if (AGolaChest* Ch = NearChest()) if (Ch->bBig) { Ch->Open(this, 1); return; }
	if (bPes) {   // ---- COLPO PESANTE ----
		if (GolaColpoT > 0.f || GolaDopoColpoT > 0.f) { GolaCodaP = true; GolaCodaL = false; return; }   /* (27 nov) premuto durante un colpo: parte alla fine del recupero */
		if (AttackCd > 0.2f) return;   // niente raffica: il pesante si impegna
		if (Stamina < 12.f) { Say(TEXT("Troppo stanco per un colpo pesante.")); return; }
		const float Ora = GetWorld()->GetTimeSeconds();
		if (Ora - GolaSeqT > 1.1f) GolaSeq.Empty();
		GolaSeq += TEXT("P"); GolaSeqT = Ora; if (GolaSeq.Len() > 4) GolaSeq = GolaSeq.Right(4);
		SwingGap = Ora - LastSwingAt; LastSwingAt = Ora; Stamina -= 12.f;
		// in aria (dopo il rampino o un salto): PICCHIATA, piombi giù e colpisci tutto attorno all'atterraggio
		if (GetCharacterMovement()->IsFalling()) { FHitResult Hg; FCollisionQueryParams Qg; Qg.AddIgnoredActor(this);
			const bool bAlto = !GetWorld()->LineTraceSingleByChannel(Hg, GetActorLocation(), GetActorLocation() - FVector(0, 0, 260.f), ECC_WorldStatic, Qg);
			if (bAlto) { GolaPicchiata = true; GolaPicchiataT = 2.f; GolaTipoMemo = 8; LaunchCharacter(GetActorForwardVector() * 250.f + FVector(0, 0, -2400.f), true, true);
				bAttacking = true; AttackT = 0.f; AttackCd = 0.8f; PlayerAnimLock = 0.f; PlayerAnim(FCString::Strcmp(GolaAnimOVecchia(TEXT("Aur_Melee_Attack_Air")), TEXT("Attack3")) != 0 ? TEXT("Aur_Melee_Attack_Air") : GolaAnimOVecchia(TEXT("Picchiata")), false, 0.6f); LastCombo = 0; Say(TEXT("Picchiata")); GolaSeq.Empty(); return; } }
		int32 Tp = 1; const TCHAR* Nome = nullptr;
		if (Ora - LastRollEnd < 0.35f || GolaCodaPesante) { Tp = 6; Nome = TEXT("Affondo pesante"); LastRollEnd = -10.f; GolaCodaPesante = false;
			LaunchCharacter(GetActorForwardVector() * 950.f + FVector(0, 0, 40), true, false); }
		else if (GolaCorsa && GetVelocity().Size2D() > 600.f) { Tp = 7; Nome = TEXT("Spallata"); LaunchCharacter(GetActorForwardVector() * 800.f, true, false); GolaCorsa = false;
			if (GolaCorsaVelBase > 0.f) { GetCharacterMovement()->MaxWalkSpeed = GolaCorsaVelBase; GolaCorsaVelBase = 0.f; } }
		else if (GolaSeq.EndsWith(TEXT("LLLP"))) { Tp = 5; Nome = TEXT("MIETITURA"); }
		else if (GolaSeq.EndsWith(TEXT("LLP"))) { Tp = 2; Nome = TEXT("SQUARCIO"); }
		else if (GolaSeq.EndsWith(TEXT("LPP"))) { Tp = 3; Nome = TEXT("RINTOCCO"); }
		else if (GolaSeq.EndsWith(TEXT("PP"))) { Tp = 4; Nome = TEXT("SPEZZAGUARDIA"); }
		if (Tp >= 2 && Tp <= 5) GolaSeq.Empty();   // il finale chiude la catena
		GolaSwingTipo = Tp; GolaTipoMemo = Tp;
		bAttacking = true; AttackT = 0.f; AttackCd = Tp == 5 ? 0.9f : 0.75f; Combo = 0;   // Combo 0 = colpo pesante per animazione e spinta
		{ static const TCHAR* MzAn[8] = { TEXT("Attack3"), TEXT("Pesante"), TEXT("Squarcio"), TEXT("Rintocco"), TEXT("Spezzaguardia"), TEXT("Mietitura"), TEXT("AffondoPesante"), TEXT("Spallata") };   /* animazioni Mixamo riadattate (Tools/Blender/mixamo_retarget.py) */
		  PlayerAnimLock = 0.f; { static const TCHAR* MzAu[8] = { nullptr, TEXT("Aur_Primary_Attack_Slow_A"), nullptr, TEXT("Aur_Primary_Attack_Slow_D"), TEXT("Aur_Primary_Attack_Slow_C"), nullptr, TEXT("Aur_Primary_Attack_Slow_B"), nullptr };   /* (27 nov) colpi pesanti di Aurora dove ci sono */
		    const int32 MzT = FMath::Clamp(Tp, 0, 7); const TCHAR* MzSc = MzAu[MzT] && FCString::Strcmp(GolaAnimOVecchia(MzAu[MzT]), TEXT("Attack3")) != 0 ? MzAu[MzT] : GolaAnimOVecchia(MzAn[MzT]);
		    PlayerAnim(MzSc, false, Tp == 5 ? 0.7f : 0.55f); LastCombo = 0; }
		  { const float MzLen = GolaAnimLunghezza(GetMesh()); const float MzVoluta = Tp == 5 ? 0.95f : 0.8f; if (MzLen > MzVoluta) GolaAnimRate(GetMesh(), FMath::Min(MzLen / MzVoluta, 2.8f)); PlayerAnimLock = MzVoluta; } }   /* le animazioni Mixamo sono lunghe: si accelerano per stare nel colpo */
		if (Nome) Say(Nome);
		GolaColpoInizia(this, true); MeleeHoldT = -1.f;   /* (27 nov) il danno parte alla fine della carica (Tick) */
		if (GolaColpoIstant) { GolaColpoT = -1.f; GolaScattoResto = 0.f; GolaInColpo = true; DoSwing(); GolaInColpo = false; GolaDopoColpoT = 0.f; }
		return; }
	if (GolaColpoT > 0.f || GolaDopoColpoT > 0.f) { GolaCodaL = true; GolaCodaP = false; return; }
	{ static float GStamLeggero = 6.f; static FAutoConsoleVariableRef CVarStL(TEXT("gola.StaminaLeggero"), GStamLeggero, TEXT("Stamina di un colpo leggero")); if (!bGodMode) { const float MzStL = GStamLeggero * GolaStileDi(this).Stamina; if (Stamina < MzStL) { Say(TEXT("Troppo stanco: fermati un attimo.")); return; } Stamina -= MzStL; } }   /* (27 nov) difficolta: niente colpi infiniti */
	if (AttackCd > 0.2f && Combo >= GolaStileDi(this).Colpi - 1) return;   /* (27 nov) il 4° colpo in coda parte a fine recupero (0,3 s): prima il blocco lo perdeva */
	{ const float Now = GetWorld()->GetTimeSeconds(); SwingGap = Now - LastSwingAt; LastSwingAt = Now;
	  if (Now - GolaSeqT > 1.1f) GolaSeq.Empty(); GolaSeq += TEXT("L"); GolaSeqT = Now; if (GolaSeq.Len() > 4) GolaSeq = GolaSeq.Right(4); GolaTipoMemo = 0; GolaSwingTipo = 0; }
	if (GolaCorsa && GetVelocity().Size2D() > 600.f && Stamina >= 8.f && GetWorld()->GetTimeSeconds() - LastRollEnd >= 0.35f) {   /* (13 nov) ATTACCO IN CORSA: il fendente sfrutta lo slancio */		Stamina -= 8.f; SwingMul = 1.4f; SwingRangeAdd = 60.f; LaunchCharacter(GetActorForwardVector() * 520.f, true, false); PlayerAnimLock = 0.f; GolaCorsa = false; if (GolaCorsaVelBase > 0.f) { GetCharacterMovement()->MaxWalkSpeed = GolaCorsaVelBase; GolaCorsaVelBase = 0.f; } }
	if (GetWorld()->GetTimeSeconds() - LastRollEnd < 0.35f && Stamina >= 10.f) {   // AFFONDO: attacchi appena finita la capriola -> scatto in avanti, colpo più forte e più lungo
		Stamina -= 10.f; SwingMul = 1.8f; SwingRangeAdd = 90.f; LastRollEnd = -10.f;
		LaunchCharacter(GetActorForwardVector() * 750.f + FVector(0, 0, 40), true, false); PlayerAnimLock = 0.f; PlayerAnim(TEXT("Attack3"), false, 0.45f); Say(TEXT("Affondo")); }
	bAttacking = true; AttackT = 0.f; AttackCd = 0.45f; Combo = (Combo + 1) % FMath::Max(2, GolaStileDi(this).Colpi);   /* (28 nov) catena lunga quanto vuole l arma */
	GolaColpoInizia(this, false); MeleeHoldT = 0.f;
	if (GolaColpoIstant) { GolaColpoT = -1.f; GolaScattoResto = 0.f; GolaInColpo = true; DoSwing(); GolaInColpo = false; GolaDopoColpoT = 0.f; }
}
void AGolaCharacter::ChargedSpin() {
	MeleeHoldT = -1.f; if (Stamina < 30.f) { Say(TEXT("Troppo stanco per il fendente caricato.")); return; }
	Stamina -= 30.f; bAttacking = true; AttackT = 0.f; AttackCd = 0.7f; PlayerAnimLock = 0.f; PlayerAnim(TEXT("Attack3"), false, 0.6f);
	if (auto* GMv = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) { GMv->SpawnVFX(TEXT("Lame_Orbitanti"), GetActorLocation(), FRotator::ZeroRotator, 1.0f, 1.9f, 0.5f, 900.f, this); GMv->SpawnVFX(TEXT("Onda_Urto"), GetActorLocation() - FVector(0, 0, 85), FRotator::ZeroRotator, 0.3f, 3.2f, 0.4f); }
	const float Base = Weapon.Attack * (1.f + 0.08f * (WeaponLevel - 1)) * (1.f + 0.03f * StatForza);
	int32 N = 0; for (AGolaFoe* F : FoesInCone(330.f, 180.f)) { DealDamage(F, Base * 2.2f, false); if (!F->bDead) F->Stagger(0.6f); N++; }
	Kick(16.f, 0.25f); Say(N > 0 ? FString::Printf(TEXT("FENDENTE CARICATO — %d colpiti"), N) : TEXT("Fendente caricato"));
}
void AGolaCharacter::AttackReleased() { { extern void GolaMagiaRilascia(AGolaCharacter*, bool); if (ManoSx == 3) GolaMagiaRilascia(this, false); }
	MeleeHoldT = -1.f;
	if (Cls == EGolaClass::Arciere && bBowCharging) { bBowCharging = false; DoShoot(); }
}
void AGolaCharacter::BlockPressed() {
	if (ManoSx == 3) { extern void GolaMagiaPremi(AGolaCharacter*, bool); GolaMagiaPremi(this, true); return; }
	if (ManoSx == 2 && !ArmaADueMani() && Cls != EGolaClass::Arciere) { extern void GolaMagiaPremi(AGolaCharacter*, bool); GolaMagiaPremi(this, false); return; }   // magia nell'altra mano: L2 la lancia
	if (Cls == EGolaClass::Scudiero) { if (bBlocking) return;   // l'input arriva a ogni frame finché tieni premuto: la guardia perfetta vale solo nell'istante in cui alzi lo scudo
		bBlocking = true; BlockRaisedAt = GetWorld()->GetTimeSeconds(); GetCharacterMovement()->MaxWalkSpeed = 240.f; GolaSfx(this, TEXT("Blocco"), GetActorLocation(), 0.5f, 0.8f);
		if (auto* GMv = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GMv->SpawnVFX(TEXT("Cupola_Scudo"), GetActorLocation() - FVector(0, 0, 80), FRotator::ZeroRotator, 0.8f, 1.0f, 0.45f, 0.f, this); }
	else if (Cls == EGolaClass::Arciere) { bBowCharging = true; }
	else if (Cls != EGolaClass::Pistolero) {   /* (19 nov) chi non usa il clic destro per scudo, arco o magia ci ha il COLPO PESANTE (tenerlo premuto non ripete) */
		static double MzUltimoDx = -10.0; const double MzOra = GetWorld()->GetRealTimeSeconds(); const bool bTenuto = MzOra - MzUltimoDx < 0.15; MzUltimoDx = MzOra;
		if (bTenuto) return;
		if (auto* GMq = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) if (GMq->MenuKind > 0 || GMq->InDialogue()) return;
		GolaPesanteNext = true; AttackPressed(); GolaPesanteNext = false; }
}
void AGolaCharacter::BlockReleased() { { extern void GolaMagiaRilascia(AGolaCharacter*, bool); if (ManoSx == 3) GolaMagiaRilascia(this, true); else if (ManoSx == 2) GolaMagiaRilascia(this, false); } bBlocking = false; GetCharacterMovement()->MaxWalkSpeed = 520.f; }
void AGolaCharacter::RollPressed() {
	if (auto* Gq = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) if (Gq->QteAttivo()) { Gq->QtePremi(1, this); return; }
	if (auto* GMm = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) if (GMm->MenuKind > 0) return;
	if (AGolaChest* Ch = NearChest()) if (Ch->bBig) { Ch->Open(this, 2); return; }
	// (13 nov, Brendon: "la rotolata è penosa") ROTOLATA NUOVA: niente più lancio con saltello. Movimento guidato a terra con una curva
	// (scatto all'inizio, frenata alla fine), il corpo si gira subito nella direzione della schivata, durata e animazione allineate.
	// - da ferma senza direzione: la mischia fa un passo indietro corto, gli altri una capriola in avanti;
	// - camminando: capriola nella direzione del movimento; correndo: più lunga, e alla fine riparti già di corsa;
	// - durante un attacco: l'attacco si interrompe subito (il colpo, se è già partito, resta);
	// - premuta durante la capriola: resta in coda e parte appena finisce (catene di schivate); l'attacco premuto in capriola diventa l'Affondo.
	if (bMounted) return;
	if (bRolling) { if (RollT < 0.22f) GolaRollCoda = RollT + 0.2f; return; }   // in coda
	const bool bSoloPasso = (Cls != EGolaClass::Arciere && Cls != EGolaClass::Pistolero) && MoveInput.IsNearlyZero();
	const float Costo = bSoloPasso ? 12.f : (HasPerk("piede_leggero") ? 17.f : 22.f); if (Stamina < Costo) { Say(TEXT("Troppo stanco per schivare.")); return; }
	Stamina -= Costo; bRolling = true; RollStartAt = GetWorld()->GetTimeSeconds(); bAttacking = false; GolaColpoAnnulla(); PlayerAnimLock = 0.f; if (bBlocking) BlockReleased();
	const bool bDiCorsa = GolaCorsa && GetVelocity().Size2D() > 600.f;
	GolaRollDir = MoveInput.IsNearlyZero() ? (bSoloPasso ? -GetActorForwardVector() : GetActorForwardVector()) : FRotator(0, GetControlRotation().Yaw, 0).RotateVector(FVector(MoveInput.Y, MoveInput.X, 0)).GetSafeNormal2D();
	GolaRollDur = bSoloPasso ? 0.36f : (bDiCorsa ? 0.72f : 0.62f); GolaRollDist = bSoloPasso ? 240.f : (bDiCorsa ? 540.f : 430.f);   /* (29 nov) durata da Dark Souls */ RollT = GolaRollDur; GolaRollPasso = bSoloPasso; GolaRollStart = GetActorLocation();
	{ bool bMzPes = false; for (const FGolaArmatura& MzA : Indossa) bMzPes |= MzA.bPesante;   /* (28 nov) come Dark Souls: ~0,4 s di invulnerabilita su una capriola di ~0,6; armatura pesante = capriola corta e lenta, meno protetta */
	  IFrames = bSoloPasso ? 0.2f : (HasPerk("schivata_ombra") ? 0.5f : 0.4f) * (bMzPes ? 0.7f : 1.f); if (bMzPes && !bSoloPasso) { GolaRollDur *= 1.2f; GolaRollDist *= 0.8f; RollT = GolaRollDur; } }
	if (!bSoloPasso) SetActorRotation(FRotator(0, GolaRollDir.Rotation().Yaw, 0));
	UCharacterMovementComponent* RCm = GetCharacterMovement(); if (GolaRollVelBase <= 0.f) GolaRollVelBase = RCm->MaxWalkSpeed; GolaRollAccBase = RCm->MaxAcceleration; RCm->MaxAcceleration = 20000.f;
	RCm->bOrientRotationToMovement = false;
}
AGolaChest* AGolaCharacter::NearChest() const { AGolaChest* Best = nullptr; float D = 260.f; for (TActorIterator<AGolaChest> It(GetWorld()); It; ++It) { if (It->bOpened) continue; const float d = FVector::Dist(It->GetActorLocation(), GetActorLocation()); if (d < D) { D = d; Best = *It; } } return Best; }
void AGolaCharacter::SetFamiliar(uint8 K) { if (K == 3) if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GM->AddGola(15.f, TEXT("patto con lo Spettro")); if (Familiar) Familiar->Destroy(); Familiar = GetWorld()->SpawnActor<AGolaFamiliar>(GetActorLocation() + FVector(0,0,150), FRotator::ZeroRotator); Familiar->Init((EFamiliarKind)K, this); Say(FString::Printf(TEXT("Nuovo famiglio: %s"), *Familiar->Name)); }
void AGolaCharacter::CompassPressed() { if (!bHasCompass) { Say(TEXT("Non hai una Bussola di Sangue.")); return; } if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) { Say(GM->CompassReading()); CompassT = 6.f; } }
// il bersaglio di un colpo: le debolezze della famiglia, e quelle dei due dei della Gola al piano 100 —
// Erebo, l'Oscurità, cede al SACRO e si nutre del Vuoto; Nyx, la Notte, cede al VUOTO e il Sacro le scivola addosso.
// Visto che Sacro e Vuoto si annullano, contro la coppia serve cambiare arma (o pietre) a metà battaglia
// ELEMENTI DI UN MOSTRO: quelli con cui attacca sono anche quelli a cui resiste (un mostro del fuoco non brucia).
// Dal BIOMA del piano (ogni 10 piani): un mostro normale ne usa 1 o più (fissi dal nome), un padrone tutti quelli del bioma.
// Le regine del Velluto hanno il loro (Morrigan tutti); Erebo il Vuoto, Nyx il Sacro.
// debolezze: FGolaGear::DeboleA (ogni elemento ne batte due ed è battuto da due; Sacro e Vuoto si battono a vicenda)
static uint32 GolaElementiDi(const AGolaFoe* From, int32 Fl) {
	if (!From) return 0u; enum { FU = 1, GE = 2, TU = 4, VE = 8, SA = 16, VU = 32, AC = 64, ER = 128 };
	const FString& Bn = From->BossName;
	if (Bn.StartsWith(TEXT("Morrigan"))) return FU | GE | TU | VE | SA | VU | AC | ER;
	if (Bn.Contains(TEXT("Regina del Fuoco"))) return FU; if (Bn.Contains(TEXT("Regina del Gelo"))) return GE; if (Bn.Contains(TEXT("Regina dell'Acqua"))) return AC; if (Bn.Contains(TEXT("Regina dell'Erba"))) return ER; if (Bn.Contains(TEXT("Regina del Tuono"))) return TU;
	if (Bn.Contains(TEXT("Regina del Vento"))) return VE; if (Bn.Contains(TEXT("Regina del Sacro"))) return SA; if (Bn.Contains(TEXT("Regina del Vuoto"))) return VU;
	if (Bn.StartsWith(TEXT("Erebo"))) return VU; if (Bn.StartsWith(TEXT("Nyx"))) return SA;
		static const uint32 Bioma[10] = { VU | SA,        // Cripte di Sale: sale benedetto e morti che non dormono
		                                   VE | VU | ER,   // Bosco Rovesciato: spore, radici e vento al contrario
		                                   GE | TU | AC,   // Lago degli Annegati
		                                   GE | FU,        // Caldera Bianca: il fuoco che gela
		                                   AC | TU | VE,   // Mare Sepolto
		                                   TU | VE,        // Pietra che Respira
		                                   FU | VU,        // Sole Nero
		                                   VU | SA | TU,   // Tempo Rotto
		                                   FU | VU,        // Ventre
		                                   FU | GE | TU | VE | SA | VU | AC | ER };   // la Bocca: tutto
		uint32 M = Fl > 0 ? Bioma[FMath::Clamp((Fl - 1) / 10, 0, 9)] : 0u;
		if (M && !(From->bBoss || From->bMini)) {   // mostro normale: un sottoinsieme fisso (dal nome) di 1..N elementi del bioma
			TArray<int32> Bits; for (int32 e = 0; e < GOLA_NELEM; e++) if (M & (1u << e)) Bits.Add(e);
			const uint32 Hh = GetTypeHash(From->Def.Name); const int32 Quanti = 1 + (int32)(Hh % (uint32)Bits.Num()); M = 0u;
			for (int32 k = 0; k < Quanti; k++) M |= 1u << Bits[(Hh / 7u + k) % (uint32)Bits.Num()]; }
	return M | From->ElemExtra;   // padroni che hanno mangiato minerali (loro elemento + Sacro) o umani (Vuoto)
}
FGolaBersaglio AGolaCharacter::BersaglioDi(const AGolaFoe* F) {
	FGolaBersaglio B = FGolaGear::BersaglioFamiglia(F->Def.Fam, F->bBoss ? 30.f : F->bMini ? 15.f : 0.f);
	{ const AGolaGameMode* Gb = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this)); const uint32 Me = GolaElementiDi(F, Gb ? Gb->CurrentFloor : 0);
	  for (int32 e = 0; e < GOLA_NELEM; e++) if (Me & (1u << e)) B.Debol[e] = FMath::Min(B.Debol[e], 0.f) - 0.5f;   // resiste agli elementi con cui attacca
	  for (int32 e = 0; e < GOLA_NELEM; e++) if (Me & (1u << e)) for (int32 o = 0; o < GOLA_NELEM; o++) if ((FGolaGear::DeboleA(e) & (1u << o)) && !(Me & (1u << o))) B.Debol[o] = FMath::Max(B.Debol[o], 0.f) + 0.5f; }   // ed è debole a chi batte i suoi elementi
	const FString N = F->BossName.IsEmpty() ? F->Def.Name : F->BossName;
	if (N.StartsWith(TEXT("Erebo"))) { B.Debol[4] = 1.5f; B.Debol[5] = -0.8f; }
	else if (N.StartsWith(TEXT("Nyx"))) { B.Debol[5] = 1.5f; B.Debol[4] = -0.8f; }
	return B;
}
void AGolaCharacter::PotionPressed() { if (Potions <= 0) { Say(TEXT("Niente erbe.")); return; } Potions--; PlayerAnim(TEXT("Drink"), false, 0.9f); GolaSfx(this, TEXT("Pozione"), GetActorLocation(), 0.8f); const bool bDenso = HasPerk("sangue_denso"); if (!bDenso) Lacer = FMath::Min(100.f, Lacer + 1.f); AddVuoto(-25.f); HP = FMath::Min(MaxHP * (1.f - Lacer / 200.f), HP + (bDenso ? 65.f : 40.f)); if (auto* GMv = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GMv->SpawnVFX(TEXT("Anello_Cura"), GetActorLocation() - FVector(0, 0, 80), FRotator::ZeroRotator, 0.6f, 1.1f, 1.0f, 120.f, this); Say(bDenso ? TEXT("Erba amara: +65 vita, Vuoto -25") : TEXT("Erba amara: +40 vita, Vuoto -25, Grigiore +1")); }
void AGolaCharacter::InteractPressed() {
	if (GolaL1Tenuto(this)) { GolaL1Usato = true; GrabPressed(); return; }   /* (29 nov) L1+Cerchio = strappo/rampino */
	if (auto* Gq = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) if (Gq->QteAttivo()) { Gq->QtePremi(2, this); return; }
	if (bSkillsOpen) { SkillsBuy(SkillSel); return; }
	if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) if (GM->InDialogue()) { const int32 N = GM->CurDlg.Nodes[GM->DlgNode].Choices.Num(); GM->Choose(N > 0 ? FMath::Clamp(DlgSel, 0, N - 1) : 0); DlgSel = 0; return; }
	if (AGolaChest* Ch = NearChest()) { Ch->Open(this, 0); return; } if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GM->Interact(this); }
void AGolaCharacter::PausePressed() { /* il menù di pausa lo apre il HUD (Esc / Start), che legge i tasti anche a gioco fermo */ }

// ---------------- Skyrim-style grab ----------------
void AGolaCharacter::GrabPressed() {
	if (bCreatorOpen) { CreatorIdx = (CreatorIdx - 1 + FGolaCreator::Fields().Num()) % FGolaCreator::Fields().Num(); return; }
	if (bSkillsOpen) { SkillsCycle(-1); return; }
	if (Held) { Grab->ReleaseComponent(); Held = nullptr; return; }
	FHitResult H; const FVector S = (bFirstPerson ? FPCam : Cam)->GetComponentLocation();
	const FVector E = S + (bFirstPerson ? FPCam : Cam)->GetForwardVector() * 450.f;
	FCollisionQueryParams Q; Q.AddIgnoredActor(this);
	if (GetWorld()->LineTraceSingleByChannel(H, S, E, ECC_PhysicsBody, Q) && H.GetComponent() && H.GetComponent()->IsSimulatingPhysics() && H.GetComponent()->GetMass() < (HasPerk("spalle_larghe") ? 240.f : 120.f)) {
		Held = H.GetComponent(); HeldDist = FMath::Clamp(H.Distance, 120.f, 300.f);
		Grab->GrabComponentAtLocationWithRotation(Held, NAME_None, H.ImpactPoint, Held->GetComponentRotation());
	}
}
/* (28 nov) COLPO FORTE CARICATO alla Monster Hunter: tieni Triangolo (R) per caricare, rilascia per colpire. Tre livelli (0,25 / 0,75 / 1,25 s), a ogni livello
   un lampo sull'arma e un suono; al terzo il colpo fa piu del doppio e rompe la postura. Un tocco breve resta il colpo forte normale. Dopo 1,6 s parte da solo. */
void GolaAnimRate(USkeletalMeshComponent* M, float R);   /* GolaAnimInstance.cpp */
static bool GolaCaricaPes = false; static double GolaCaricaDa = 0.0; static int32 GolaCaricaLiv = 0;
bool GolaCaricaInCorso() { return GolaCaricaPes; }
bool GolaCaricaRilascia(AGolaCharacter* P) {   /* true = ora parte il colpo forte (lo lancia il chiamante, che puo chiamare AttackPressed) */
	if (!GolaCaricaPes || !P) return false; GolaCaricaPes = false;
	const float Tenuto = (float)(FPlatformTime::Seconds() - GolaCaricaDa); const int32 Liv = Tenuto < 0.25f ? 0 : Tenuto < 0.75f ? 1 : Tenuto < 1.25f ? 2 : 3;
	if (Liv > 0) { P->SwingMul = FMath::Max(P->SwingMul, 1.f + 0.55f * Liv); P->SwingRangeAdd = FMath::Max(P->SwingRangeAdd, 30.f * Liv); P->Say(FString::Printf(TEXT("COLPO CARICATO %s"), Liv == 3 ? TEXT("AL MASSIMO") : Liv == 2 ? TEXT("II") : TEXT("I"))); if (Liv == 3) P->Kick(14.f, 0.3f); }
	if (P->GetMesh()) GolaAnimRate(P->GetMesh(), 1.f); P->PlayerAnimLock = 0.f;
	return true; }
static bool GolaCaricaTick(AGolaCharacter* P, float Dt) {
	if (!GolaCaricaPes) return false;
	if (P->bRolling || P->bStaggered || P->HP <= 0.f) { GolaCaricaPes = false; if (P->GetMesh()) GolaAnimRate(P->GetMesh(), 1.f); P->PlayerAnimLock = 0.f; return false; }
	const float Tenuto = (float)(FPlatformTime::Seconds() - GolaCaricaDa); const int32 Liv = Tenuto < 0.25f ? 0 : Tenuto < 0.75f ? 1 : Tenuto < 1.25f ? 2 : 3;
	if (Liv > GolaCaricaLiv) { GolaCaricaLiv = Liv;   // lampo sull'arma a ogni livello
		if (AGolaGameMode* G = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(P))) G->SpawnVFX(TEXT("Sfera"), P->GetActorLocation() + P->GetActorForwardVector() * 60.f + FVector(0, 0, 40.f), FRotator::ZeroRotator, 0.15f + 0.12f * Liv, 0.35f + 0.25f * Liv, 0.25f, 0.f, P);
		GolaSfx2D(P, TEXT("Blocco"), 0.5f + 0.2f * Liv, 0.7f + 0.2f * Liv); P->Kick(3.f + 2.f * Liv, 0.12f); }
	return Tenuto > 1.6f && GolaCaricaRilascia(P); }
void AGolaCharacter::ThrowPressed() {
	if (GolaL1Tenuto(this)) { GolaL1Usato = true; Dono2(); return; }   /* (29 nov) pad alla Revengeance: L1+Triangolo = secondo dono */
	if (bCreatorOpen) { CreatorIdx = (CreatorIdx + 1) % FGolaCreator::Fields().Num(); return; }
	if (bSkillsOpen) { SkillsCycle(+1); return; }
	if (!Held && ManoSx == 3) return;
	if (!Held) {   /* (19 nov) senza un oggetto in mano, R / Y del pad è il COLPO PESANTE */
		if (Cls == EGolaClass::Arciere || Cls == EGolaClass::Pistolero) return;
		if (auto* GMq = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) if (GMq->MenuKind > 0 || GMq->InDialogue() || GMq->bPescaRilasciabile) return;
		if (Stamina >= 12.f && !bRolling && !bStaggered && !bMounted && GolaColpoT <= 0.f) {   /* (28 nov) parte la carica: il colpo arriva al rilascio (GolaCaricaRilascia) */
			GolaCaricaPes = true; GolaCaricaDa = FPlatformTime::Seconds(); GolaCaricaLiv = 0; PlayerAnimLock = 0.f; PlayerAnim(TEXT("Pesante"), false, 2.0f); if (GetMesh()) GolaAnimRate(GetMesh(), 0.12f); return; }
		GolaPesanteNext = true; AttackPressed(); GolaPesanteNext = false; return; }
	UPrimitiveComponent* C = Held; Grab->ReleaseComponent(); Held = nullptr;
	C->AddImpulse((bFirstPerson ? FPCam : Cam)->GetForwardVector() * (HasPerk("spalle_larghe") ? 2600.f : 1800.f) * C->GetMass());
}
void AGolaCharacter::UpdateGrab(float Dt) {
	if (!Held) return;
	UCameraComponent* C = bFirstPerson ? FPCam : Cam;
	Grab->SetTargetLocationAndRotation(C->GetComponentLocation() + C->GetForwardVector() * HeldDist, C->GetComponentRotation());
}

// ---------------- Class / weapons ----------------
void GolaSpadaVera(UStaticMeshComponent* W);
void GolaArmaVfxTick(AGolaCharacter* P, float Dt);

static const FName GolaTagLamaIniziale(TEXT("GolaLamaIniziale"));
static const FName GolaTagDefArma(TEXT("GolaDefArma"));
static const FName GolaTagAnteprimaArma(TEXT("GolaAnteprimaArma"));

// Arma() restituisce un elemento del catalogo statico Armi(). Il numero distingue
// anche due definizioni dello stesso tipo, senza costruire stringhe a ogni Tick.
static FName GolaIdentitaArma(const FGolaArmaDef* D)
{
	return FName(GolaTagDefArma, D ? int32(D - FGolaGear::Armi().GetData()) + 1 : 0);
}

static const TCHAR* GolaRipiegoArma(EGolaArmaTipo Tipo)
{
	switch (Tipo)
	{
	case EGolaArmaTipo::Spada: return TEXT("Spada");
	case EGolaArmaTipo::SpadaCorta: return TEXT("Spada_Corta");
	case EGolaArmaTipo::LamaLunga: return TEXT("Lama_Lunga");
	case EGolaArmaTipo::Spadone: return TEXT("Spadone");
	case EGolaArmaTipo::Mazza: return TEXT("Mazza");
	case EGolaArmaTipo::Ascia: return TEXT("Ascia");
	case EGolaArmaTipo::Lancia: return TEXT("Lancia");
	case EGolaArmaTipo::Pugnali: return TEXT("Pugnali");
	case EGolaArmaTipo::Bastone: return TEXT("Bastone");
	case EGolaArmaTipo::Arco: return TEXT("Arco");
	case EGolaArmaTipo::Balestra: return TEXT("Balestra");
	case EGolaArmaTipo::Pistola: return TEXT("Pistola");
	case EGolaArmaTipo::PistolaPesante: return TEXT("Pistola_Pesante");
	case EGolaArmaTipo::DoppiePistole: return TEXT("Doppie_Pistole");
	case EGolaArmaTipo::DoppieLame: return TEXT("Doppie_Lame");
	default: return nullptr;
	}
}

static UStaticMesh* GolaCaricaPresa(const FString& Pacchetto)
{
	if (!FPackageName::IsValidLongPackageName(Pacchetto) || !FPackageName::DoesPackageExist(Pacchetto)) return nullptr;
	const FString Percorso = Pacchetto + TEXT(".") + FPackageName::GetShortName(Pacchetto);
	return LoadObject<UStaticMesh>(nullptr, *Percorso, nullptr, LOAD_NoWarn | LOAD_Quiet);
}

UStaticMesh* GolaNuovoModello(const TCHAR* Gruppo, const TCHAR* Nome);

static UStaticMesh* GolaCercaArma(const FString& Nome, const TCHAR* Ripiego)
{
	const FString Chiave = Nome.Replace(TEXT(" "), TEXT("_")).Replace(TEXT("'"), TEXT("")).Replace(TEXT("’"), TEXT(""));
	if (!Chiave.IsEmpty() && !Chiave.Contains(TEXT("/")) && !Chiave.Contains(TEXT("\\")))
	{
		if (UStaticMesh* Specifica = GolaCaricaPresa(TEXT("/Game/LaGola/Weapons/SM_W_") + Chiave)) return Specifica;
	}
	// Il pezzo di famiglia precede il vecchio modello generico, anche quando coesistono.
	if (!Ripiego) return nullptr;
	static const TMap<FString, FString> MzFamiglie = {
		{ TEXT("Spada"), TEXT("Lama_del_Sale") },
		{ TEXT("Spada_Corta"), TEXT("Spada_Corta") },
		{ TEXT("Lama_Lunga"), TEXT("Spada_dei_Nomi") },
		{ TEXT("Spadone"), TEXT("Giudizio_delle_Bestie") },
		{ TEXT("Mazza"), TEXT("Mazza_di_Ferro") },
		{ TEXT("Arco"), TEXT("Arco_Corto") },
		{ TEXT("Pistola"), TEXT("Rosa_di_Fata") },
		{ TEXT("Doppie_Pistole"), TEXT("Rosa_di_Fata") },
		{ TEXT("Pistola_Pesante"), TEXT("Archibugio_Runico") }
	};
	static const TMap<FString, FString> MzCenere = {
		{ TEXT("Ascia"), TEXT("AsciaCenere") },
		{ TEXT("Lancia"), TEXT("LanciaCenere") },
		{ TEXT("Bastone"), TEXT("BastoneCenere") },
		{ TEXT("Balestra"), TEXT("BalestraCenere") },
		{ TEXT("Pugnali"), TEXT("PugnaleCenere") },
		{ TEXT("Doppie_Lame"), TEXT("LamaGemellaCenere") }
	};
	const FString MzTipo(Ripiego);
	if (const FString* MzOggetto = MzCenere.Find(MzTipo))
	{
		if (UStaticMesh* MzArte = GolaNuovoModello(TEXT("Oggetti"), **MzOggetto)) return MzArte;
	}
	if (const FString* MzPresaComune = MzFamiglie.Find(MzTipo))
	{
		if (UStaticMesh* MzFamiglia = GolaCaricaPresa(TEXT("/Game/LaGola/Weapons/SM_W_") + *MzPresaComune)) return MzFamiglia;
	}
	return GolaCaricaPresa(FString(TEXT("/Game/LaGola/Meshes/SM_")) + MzTipo);
}

static void GolaModelloEquipaggiato(UStaticMeshComponent* Mano, UStaticMesh* Modello,
	const FGolaArma* Oggetto, bool bSpadaIniziale)
{
	// Chiude la scia precedente anche fra armi dello stesso elemento.
	Mano->SetVisibility(false);
	GolaArmaVfxTick(Cast<AGolaCharacter>(Mano->GetOwner()), 0.f);
	Mano->SetOverlayMaterial(nullptr);
	Mano->EmptyOverrideMaterials();
	Mano->SetStaticMesh(Modello); // Anche nullptr, altrimenti resta visibile l'arma precedente.
	Mano->ComponentTags.RemoveAll([](const FName& Tag) {
		return Tag.GetComparisonIndex() == GolaTagDefArma.GetComparisonIndex();
	});
	Mano->ComponentTags.Remove(GolaTagAnteprimaArma);
	Mano->ComponentTags.Add(GolaIdentitaArma(Oggetto ? FGolaGear::Arma(Oggetto->Def) : nullptr));
	const bool bLamaInMano = Oggetto && Oggetto->Def == TEXT("Lama del Discensore");
	if (bLamaInMano) Mano->ComponentTags.AddUnique(GolaTagLamaIniziale);
	else Mano->ComponentTags.Remove(GolaTagLamaIniziale);
	if (bSpadaIniziale && (!Oggetto || bLamaInMano)) GolaSpadaVera(Mano);
}

static uint8 GolaManoConsentita(uint8 Richiesta, bool DueMani, bool ConScudo)
{
	// 3 ripone l'arma per lanciare con entrambe le mani, anche partendo da un arco.
	if (Richiesta == 3) return 3;
	if (DueMani) return 0;
	if (Richiesta == 1 && ConScudo) return 1;
	if (Richiesta == 2) return 2;
	return 0;
}

static const FName GolaTagCoppia(TEXT("GolaArmaSinistra"));

static void GolaPreparaSinistra(AGolaCharacter* P, const FGolaArmaDef* D)
{
	// Si cambia modello solo al cambio di equipaggiamento. La magia può
	// nascondere la seconda presa senza perdere la selezione dei pugnali.
	UStaticMeshComponent* MzSx = P->ShieldMesh;
	const bool bMzCoppia = D && (D->Tipo == EGolaArmaTipo::DoppiePistole
		|| D->Tipo == EGolaArmaTipo::DoppieLame || D->Tipo == EGolaArmaTipo::Pugnali);
	if (!bMzCoppia && !MzSx->ComponentHasTag(GolaTagCoppia) && MzSx->GetStaticMesh()) return;
	MzSx->SetVisibility(false);
	MzSx->EmptyOverrideMaterials();
	MzSx->SetOverlayMaterial(nullptr);
	const FVector MzScala = GolaScalaAccessori(P->GetMesh());
	if (bMzCoppia)
	{
		MzSx->ComponentTags.AddUnique(GolaTagCoppia);
		MzSx->SetStaticMesh(P->WeaponMesh->GetStaticMesh());
		MzSx->SetWorldScale3D(MzScala);
	}
	else
	{
		MzSx->ComponentTags.Remove(GolaTagCoppia);
		UStaticMesh* MzScudo = GolaCercaArma(TEXT("Scudo"), TEXT("Scudo"));
		MzSx->SetStaticMesh(MzScudo);
		MzSx->SetRelativeLocationAndRotation(FVector::ZeroVector, FRotator::ZeroRotator);
		// Il nuovo scudo di 82 cm ha già la misura di gioco.
		const bool bMzOriginale = MzScudo && MzScudo->GetName() == TEXT("SM_W_Scudo");
		MzSx->SetWorldScale3D(MzScala * (bMzOriginale ? 1.f : 0.55f));
		if (bMzOriginale) GolaScudoCenere::ApplicaLegno(MzSx);
	}
}

// hand_r e hand_l sono i polsi. Si ricava il centro di presa nel mondo
// dalle ossa della mano corrente, anche quando il corpo cambia scala.
namespace GolaPalmo
{
	static bool Centro(const USkeletalMeshComponent* Corpo, bool Sinistra, FVector& Punto)
	{
		static const FName Dx[] = {
			TEXT("metacarpal1_R"), TEXT("metacarpal4_R"), TEXT("finger2-1_R"), TEXT("finger3-1_R"),
			TEXT("finger4-1_R"), TEXT("finger5-1_R"), TEXT("finger1-2_R")
		};
		static const FName Sx[] = {
			TEXT("metacarpal1_L"), TEXT("metacarpal4_L"), TEXT("finger2-1_L"), TEXT("finger3-1_L"),
			TEXT("finger4-1_L"), TEXT("finger5-1_L"), TEXT("finger1-2_L")
		};
		const FName* Nomi = Sinistra ? Sx : Dx;
		FVector Ossa[UE_ARRAY_COUNT(Dx)];
		for (int32 I = 0; I < int32(UE_ARRAY_COUNT(Ossa)); ++I)
		{
			if (Corpo->GetBoneIndex(Nomi[I]) == INDEX_NONE) return false;
			Ossa[I] = Corpo->GetBoneLocation(Nomi[I]);
			if (Ossa[I].ContainsNaN()) return false;
		}
		const FVector Base = (Ossa[0] + Ossa[1]) * 0.5;
		const FVector Nocche = (Ossa[2] + Ossa[3] + Ossa[4] + Ossa[5]) * 0.25;
		const FVector Larghezza = Ossa[5] - Ossa[2];
		const FVector Normale = FVector::CrossProduct(Larghezza, Nocche - Base).GetSafeNormal();
		if (Normale.IsNearlyZero()) return false;
		// Il pollice indica il lato interno del palmo. Limita la profondità
		// alla mezza larghezza della mano quando il pollice si apre.
		const FVector Mezzo = (Base + Nocche) * 0.5;
		const double Limite = Larghezza.Size() * 0.5;
		const double Profondita = FVector::DotProduct(Ossa[6] - Mezzo, Normale);
		Punto = Mezzo + Normale * FMath::Clamp(Profondita, -Limite, Limite);
		return true;
	}

	static FVector CentroManico(FName Modello)
	{
		// Centimetri locali della mesh, dai manici in weapons.py. Archi:
		// il pivot è sulla corda. Sulle pistole è alla base della canna.
		static const TMap<FName, FVector> Centri = {
			{ TEXT("SM_W_Arco_Corto"), FVector(0,14,0) },
			{ TEXT("SM_W_Arco_della_Nebbia"), FVector(0,16,0) },
			{ TEXT("SM_W_Arco_di_Spine"), FVector(0,17,0) },
			{ TEXT("SM_W_Arco_del_Tuono"), FVector(0,17,0) },
			{ TEXT("SM_W_Arco_di_Nerys"), FVector(0,22,0) },
			{ TEXT("SM_W_Arco_del_Leshy"), FVector(0,20,0) },
			{ TEXT("SM_W_Arco_del_Patto"), FVector(0,22,0) },
			{ TEXT("SM_W_Rosa_di_Fata"), FVector(0,-6,-4) },
			{ TEXT("SM_W_Canto_di_Nerys"), FVector(0,-6,-4) },
			{ TEXT("SM_W_Archibugio_Runico"), FVector(0,-1.62,0) },
			{ TEXT("SM_W_Spada_Corta"), FVector(0,0,-1.5) },
			{ TEXT("SM_W_Lama_di_Brace"), FVector(0,0,-1.5) },
			{ TEXT("SM_W_Lama_del_Sale"), FVector(0,0,-1.5) },
			{ TEXT("SM_W_Spada_dei_Nomi"), FVector(0,0,-1.5) },
			{ TEXT("SM_W_Giudizio_delle_Bestie"), FVector(0,0,-6.5) },
			{ TEXT("SM_W_Mazza_di_Ferro"), FVector(0,0,-1.5) },
			{ TEXT("SM_valdris_recruit_sword"), FVector(0,0,1.5) }
		};
		if (const FVector* CentroLocale = Centri.Find(Modello)) return *CentroLocale;
		// Pugnale, lama gemella, aste e balestra di Cenere hanno già la presa all'origine.
		return FVector::ZeroVector;
	}

	static void Allinea(AGolaCharacter* P, UStaticMeshComponent* Arma, bool Sinistra, const FRotator& Rotazione)
	{
		const USkeletalMeshComponent* Corpo = P->GetMesh();
		if (!Arma->GetStaticMesh() || !Corpo || !Corpo->GetSkeletalMeshAsset()) return;
		const FName Polso = Arma->GetAttachSocketName();
		if (Arma->GetAttachParent() != Corpo || Corpo->GetBoneIndex(Polso) == INDEX_NONE) return;
		const FTransform Mano = Corpo->GetSocketTransform(Polso);
		static const bool Prova = FParse::Param(FCommandLine::Get(), TEXT("provaprese"));
		static double Prossima[2] = {};
		const int32 Lato = Sinistra ? 1 : 0;
		const bool Registra = Prova && Arma->IsVisible() && !Arma->bHiddenInGame
			&& FPlatformTime::Seconds() >= Prossima[Lato];
		if (Registra) Prossima[Lato] = FPlatformTime::Seconds() + 0.4;

		// Stessa regolazione manuale del corpo, assoluta: mai sommarla alla
		// posizione del fotogramma precedente, neppure con due armi uguali.
		static const IConsoleVariable* VarX = IConsoleManager::Get().FindConsoleVariable(TEXT("gola.ArmaX"));
		static const IConsoleVariable* VarZ = IConsoleManager::Get().FindConsoleVariable(TEXT("gola.ArmaZ"));
		FVector Posizione = FVector(VarX ? VarX->GetFloat() : 0.f, 0.f, VarZ ? VarZ->GetFloat() : 0.f)
			/ GolaUnitaCorpo(Corpo);
		FVector Palmo = FVector::ZeroVector;
		const bool Valido = Centro(Corpo, Sinistra, Palmo);
		const FVector Manico = CentroManico(Arma->GetStaticMesh()->GetFName());
		if (Valido)
		{
			const FQuat Orientamento = Mano.GetRotation() * Rotazione.Quaternion();
			const FVector Delta = Orientamento.RotateVector(Manico * Arma->GetComponentScale());
			Posizione += Mano.InverseTransformPosition(Palmo - Delta);
		}
		if (!Arma->GetRelativeLocation().Equals(Posizione, 0.00001)
			|| !Arma->GetRelativeRotation().Equals(Rotazione, 0.01f))
			Arma->SetRelativeLocationAndRotation(Posizione, Rotazione);
		if (!Registra) return;
		if (!Valido)
		{
			UE_LOG(LogTemp, Warning, TEXT("[PALMO_PRESE] %s ossa insufficienti, presa originale"), *Polso.ToString());
			return;
		}
		const FVector Presa = Arma->GetComponentTransform().TransformPosition(Manico);
		UE_LOG(LogTemp, Log, TEXT("[PALMO_PRESE] %s modello=%s mano=%d polso_palmo_cm=%.3f palmo_presa_cm=%.3f"),
			*Polso.ToString(), *GetNameSafe(Arma->GetStaticMesh()), P->ManoSx,
			FVector::Dist(Mano.GetLocation(), Palmo), FVector::Dist(Palmo, Presa));
	}
}

static void GolaMostraPrese(AGolaCharacter* P)
{
	P->WeaponMesh->SetVisibility(P->ManoSx != 3 && P->WeaponMesh->GetStaticMesh() != nullptr);
	const FRotator MzDx = P->WeaponMesh->GetRelativeRotation();
	GolaPalmo::Allinea(P, P->WeaponMesh, false, MzDx);
	if (P->ShieldMesh->ComponentHasTag(GolaTagCoppia))
	{
		P->ShieldMesh->SetVisibility(P->ManoSx == 0 && P->ShieldMesh->GetStaticMesh() != nullptr);
		const FRotator MzRot(MzDx.Pitch, -MzDx.Yaw, -MzDx.Roll);
		GolaPalmo::Allinea(P, P->ShieldMesh, true, MzRot);
	}
	else P->ShieldMesh->SetVisibility(P->ManoSx == 1 && P->ShieldMesh->GetStaticMesh() != nullptr);
	GolaScudoCenere::AggiornaPresa(P->ShieldMesh);
}

void AGolaCharacter::AdeguaStileAllArma() {
	const FGolaArma* Ar = ArmaInMano();
	if (!Ar && Armi.IsEmpty() && WeaponMesh->ComponentHasTag(GolaTagAnteprimaArma))
	{
		GolaMostraPrese(this);
		return;
	}
	const FGolaArmaDef* D = Ar ? FGolaGear::Arma(Ar->Def) : nullptr;
	ManoSx = GolaManoConsentita(ManoSx, D && FGolaGear::DueMani(D->Tipo), D && FGolaGear::ConScudo(D->Tipo));
	const bool bIniziale = Ar && Ar->Def == TEXT("Lama del Discensore");
	const bool bStessaArma = WeaponMesh->ComponentHasTag(GolaIdentitaArma(D))
		&& WeaponMesh->ComponentHasTag(GolaTagLamaIniziale) == bIniziale
		&& !WeaponMesh->ComponentHasTag(GolaTagAnteprimaArma);
	const EGolaClass C = D && (D->Tipo == EGolaArmaTipo::Arco || D->Tipo == EGolaArmaTipo::Balestra) ? EGolaClass::Arciere
		: D && FGolaGear::DaFuoco(D->Tipo) ? EGolaClass::Pistolero
		: ManoSx == 1 ? EGolaClass::Scudiero : EGolaClass::Spadaccino;
	if (D)
	{
		const int32 MzCapienza = (D->Tipo == EGolaArmaTipo::PistolaPesante ? 2 : D->Tipo == EGolaArmaTipo::DoppiePistole ? 12 : 6)
			+ (HasPerk("tamburo_largo") ? 2 : 0);
		if (MaxAmmo != MzCapienza) { MaxAmmo = MzCapienza; Ammo = FMath::Min(Ammo, MaxAmmo); }
	}
	if (C != Cls || ManoSx == 3 || (bBlocking && ManoSx != 1))
	{
		if (bBlocking) GetCharacterMovement()->MaxWalkSpeed = 520.f;
		bBlocking = false;
		bBowCharging = false;
	}
	if (!bStessaArma || ManoSx == 3)
	{
		bBowCharging = false;
		MeleeHoldT = -1.f;
		if (GolaCaricaPes)
		{
			GolaCaricaPes = false;
			PlayerAnimLock = 0.f;
			GolaAnimRate(GetMesh(), 1.f);
		}
	}
	Cls = C;
	Weapon.Cls = C;
	if (!bStessaArma)
	{
		// Un cambio della sola mano sinistra conserva anche un'evoluzione di EquipWeapon.
		UStaticMesh* MzModello = nullptr;
		if (D) MzModello = bIniziale ? GolaCercaArma(TEXT("Spada Corta"), TEXT("Spada_Corta"))
			: GolaCercaArma(D->Nome, GolaRipiegoArma(D->Tipo));
		GolaModelloEquipaggiato(WeaponMesh, MzModello, Ar, bIniziale);
		GolaPreparaSinistra(this, D);
		WeaponMesh->SetWorldScale3D(GolaScalaAccessori(GetMesh()));
	}
	GolaMostraPrese(this);
}

void AGolaCharacter::SetClass(EGolaClass C) {
	if (Armi.IsEmpty()) Cls = C;
	if (const FGolaWeaponNode* MzBase = FGolaWeaponDB::Starter(C)) EquipWeapon(MzBase->Name);
	ApplyClassGear();
	Say(FString::Printf(TEXT("Classe: %s — %s"), *UEnum::GetDisplayValueAsText(Cls).ToString(), *Weapon.Name));
}

TArray<AGolaFoe*> AGolaCharacter::FoesInCone(float Range, float HalfAngleDeg) const {
	TArray<AGolaFoe*> Out; const FVector F = bFirstPerson ? FPCam->GetForwardVector() : GetActorForwardVector();
	for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) {
		if (It->bDead) continue;
		FVector D = It->GetActorLocation() - GetActorLocation(); const float Dist = D.Size(); D.Z = 0; D.Normalize();
		if (Dist - It->GetSimpleCollisionRadius() * 0.8f <= Range && FVector::DotProduct(FVector(F.X, F.Y, 0).GetSafeNormal(), D) >= FMath::Cos(FMath::DegreesToRadians(HalfAngleDeg))) {
			FHitResult H; FCollisionQueryParams Q; Q.AddIgnoredActor(this); Q.AddIgnoredActor(*It);   // niente colpi attraverso i muri
			if (GetWorld()->LineTraceSingleByChannel(H, GetActorLocation() + FVector(0, 0, 40), It->GetActorLocation() + FVector(0, 0, 20), ECC_WorldStatic, Q) && H.Distance > 60.f) continue;
			Out.Add(*It); }
	}
	return Out;
}

static float GSlashYaw = 90.f;
static FAutoConsoleVariableRef CVarSlashYaw(TEXT("gola.SlashYaw"), GSlashYaw, TEXT("Correzione di rotazione della mezzaluna del fendente"));
void AGolaCharacter::DoSwing() {
	const float Base = Weapon.Attack * (1.f + 0.08f * (WeaponLevel - 1)) * (1.f + 0.03f * StatForza);
	const bool bHeavy = (Combo == 0) || GolaSwingTipo > 0;
	if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) if (GM->CurrentFloor == 0) { FHitResult H; FCollisionQueryParams Q; Q.AddIgnoredActor(this); if (GetWorld()->LineTraceSingleByChannel(H, GetActorLocation(), GetActorLocation() + GetActorForwardVector() * 220.f, ECC_WorldStatic, Q) && H.GetActor() && H.GetActor()->Tags.Contains("npc")) { FString Id; for (const FName& T : H.GetActor()->Tags) if (T != "npc") Id = T.ToString(); GM->AddCrime(TEXT("aggressione"), 2, true, H.GetActor()->GetActorLocation()); GM->NpcEvent(Id, "danno", 1, TEXT("ti ha colpito")); if (FGolaNpcState* N = GM->NpcById(Id)) { for (const FString& K : N->Kin) GM->NpcEvent(K, "danno_parente", 1, TEXT("ha colpito ") + N->Name); for (auto& Kv : N->Social) if (Kv.Value > 0.5f) GM->NpcEvent(Kv.Key, "danno_amico", 1, TEXT("ha colpito ") + N->Name); } Say(TEXT("Hai colpito un abitante di Soglia.")); return; } }
	const bool bDanza = (Combo == 3 && HasPerk("danza_di_lame"));
	if (!bFirstPerson) {   // mira morbida: nella partita automatica i colpi andavano a vuoto su un nemico al fianco — il fendente si gira verso il bersaglio agganciato o il nemico più vicino davanti alla camera
		AGolaFoe* Best = (LockTarget.IsValid() && !LockTarget->bDead && FVector::Dist2D(LockTarget->GetActorLocation(), GetActorLocation()) < 400.f) ? LockTarget.Get() : nullptr;
		if (!Best) { const FVector Cf = FRotator(0, GetControlRotation().Yaw, 0).Vector(); float BS = 1e9f;
			for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) { if (It->bDead || !It->bHostile) continue; FVector D = It->GetActorLocation() - GetActorLocation(); D.Z = 0; const float Dd = D.Size() - It->GetSimpleCollisionRadius(); if (Dd > 300.f) continue;
				const float Dot = FVector::DotProduct(Cf, D.GetSafeNormal()); if (Dot < -0.2f && Dd > 120.f) continue; const float S = Dd * (2.f - Dot); if (S < BS) { BS = S; Best = *It; } } }
		if (Best) { const FVector D = Best->GetActorLocation() - GetActorLocation(); SetActorRotation(FRotator(0, D.Rotation().Yaw, 0)); } }
	if (auto* GMv = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) {   // fendente visibile: mezzaluna che si apre davanti
		const FRotator R(bHeavy ? -8.f : 0.f, GetActorRotation().Yaw + GSlashYaw, (Combo % 2) ? 25.f : -25.f);   // nel video la mezzaluna usciva a sinistra del personaggio: +90 la porta davanti   // la mezzaluna di Blender è centrata sull'origine e si apre verso +X
		static int32 GMzMezzaluna = 0; static FAutoConsoleVariableRef CVarMzMl(TEXT("gola.Mezzaluna"), GMzMezzaluna, TEXT("(28 nov) 1 = vecchia mezzaluna grigia del fendente (ora c e la scia vera della lama, GolaArmaVfx)"));
		if (bDanza || GMzMezzaluna) GMv->SpawnVFX(bDanza ? TEXT("Lame_Orbitanti") : bHeavy ? TEXT("Fendente_Sangue") : TEXT("Fendente"), GetActorLocation() + FVector(0, 0, 20), R, bDanza ? 1.2f : 0.9f, bDanza ? 1.6f : 1.25f, bDanza ? 0.45f : 0.32f, bDanza ? 720.f : 0.f, bDanza ? this : nullptr);
		// la SCIA DELL'ELEMENTO: ogni elemento dell'arma aggiunge la sua mezzaluna (fuoco, ghiaccio, fulmine, vento, luce, vuoto).
		// Con più elementi le scie si sovrappongono sfalsate: l'arma di Fuoco e Tuono fa una mezzaluna rossa con dentro una azzurra che sfrigola
		if (!bDanza) if (FGolaArma* Ae = ArmaInMano()) { const FGolaArmaValori Tv = Ae->Totale(); int32 n = 0;
			static const TCHAR* Mat[GOLA_NELEM] = { TEXT("Fuoco"), TEXT("Ghiaccio"), TEXT("Fulmine"), TEXT("Scia"), TEXT("Cura"), TEXT("Vuoto"), TEXT("Ghiaccio"), TEXT("Cura") };   // l'Acqua usa la scia del ghiaccio, l'Erba quella verde della cura
			float Tot = 0.f; for (int32 e = 0; e < GOLA_NELEM; e++) Tot += Tv.Elem[e];
			for (int32 e = 0; e < GOLA_NELEM && n < 3; e++) if (Tv.Elem[e] >= 4.f && Tv.Elem[e] >= Tot * 0.2f) {
				const float Peso = FMath::Clamp(Tv.Elem[e] / 60.f, 0.3f, 1.f);
				const FRotator Re(R.Pitch + n * 6.f, R.Yaw + (n % 2 ? 7.f : -7.f) * n, R.Roll * (n % 2 ? -1.f : 1.f));
				if (AActor* X = GMv->SpawnVFX(TEXT("Fendente"), GetActorLocation() + FVector(0, 0, 20 + n * 14.f), Re, (0.95f + 0.12f * n) * (0.85f + 0.3f * Peso), (1.3f + 0.12f * n) * (0.85f + 0.3f * Peso), 0.3f + 0.06f * n))
					if (UMaterialInterface* Mm = GolaVfxAdditivo(FString(Mat[e])))
						if (UStaticMeshComponent* Cm = X->FindComponentByClass<UStaticMeshComponent>()) for (int32 i = 0; i < Cm->GetNumMaterials(); i++) Cm->SetMaterial(i, Mm);
				n++; } } }
	float Mul = SwingMul; const float RAdd = SwingRangeAdd; SwingMul = 1.f; SwingRangeAdd = 0.f;
	if (bCritNext) { Mul *= 2.2f; bCritNext = false; Kick(12.f, 0.18f); Say(TEXT("CRITICO")); }
	{ const int32 Tp = GolaSwingTipo; GolaSwingTipo = 0;
	  float Rg = bDanza ? 300.f : bHeavy ? 230.f : 200.f, An = bDanza ? 180.f : 60.f, Mt = bHeavy ? 1.6f : 1.f, Pz = 0.f;
	  switch (Tp) { case 1: Rg = 240.f; An = 70.f; Mt = 1.7f; Pz = 12.f; break; case 2: Rg = 230.f; An = 60.f; Mt = 2.0f; Pz = 10.f; break;
		case 3: Rg = 320.f; An = 180.f; Mt = 1.8f; Pz = 16.f; break; case 4: Rg = 240.f; An = 60.f; Mt = 1.5f; Pz = 36.f; break;
		case 5: Rg = 300.f; An = 180.f; Mt = 1.5f; Pz = 8.f; break; case 6: Rg = 270.f; An = 50.f; Mt = 2.4f; Pz = 20.f; break; case 7: Rg = 220.f; An = 70.f; Mt = 1.2f; Pz = 18.f; break; default: break; }
	  if (!bDanza) { const FGolaStile MzSw = GolaStileDi(this); Rg *= MzSw.Portata; An = FMath::Min(180.f, An * MzSw.Angolo); Mt *= MzSw.Danno; if (MzSw.Danno >= 1.45f && Tp == 0) Pz = FMath::Max(Pz, 6.f); }   /* (28 nov) stile dell arma; le armi pesanti rompono anche la postura col leggero */
	  if (Tp > 0) if (auto* GMx = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) {   // effetti propri dei colpi pesanti
		if (Tp == 3) GMx->SpawnVFX(TEXT("Onda_Urto"), GetActorLocation() - FVector(0, 0, 85), FRotator::ZeroRotator, 0.3f, 2.6f, 0.4f);
		if (Tp == 5) GMx->SpawnVFX(TEXT("Lame_Orbitanti"), GetActorLocation(), FRotator::ZeroRotator, 1.0f, 1.7f, 0.5f, 900.f, this);
		if (Tp == 2) GMx->SpawnVFX(TEXT("Fendente_Sangue"), GetActorLocation() + FVector(0, 0, 40), FRotator(70.f, GetActorRotation().Yaw + GSlashYaw, 0.f), 0.9f, 1.4f, 0.35f);
		Kick(Tp == 3 || Tp == 5 ? 12.f : 8.f, 0.18f); }
	  for (AGolaFoe* F : FoesInCone(Rg + RAdd, An)) { if (!bDanza && Tp == 0 && Mul <= 1.f && F->TryDodge(this)) continue; DealDamage(F, Base * Mt * Mul, Mul > 2.f);
		if (F->bDead || Tp == 0) continue; const bool bPic = !F->bBoss && !F->bMini && !F->bElite && F->Def.Scale <= 1.35f;
		if (Pz > 0.f) GolaPosturaColpo(F, Pz, this);
		GolaFameAggiungi(1.5f);   // i colpi pesanti a segno nutrono di più la Fame
		if (Tp == 2 && bPic) { F->LaunchCharacter(FVector(0, 0, 760.f), true, true); F->Stagger(1.3f); }   // Squarcio: lo lancia in aria, inseguilo col rampino o aspettalo giù
		if ((Tp == 3 || Tp == 1 || Tp == 6) && bPic) F->Stagger(Tp == 3 ? 0.7f : 0.35f);
		if (Tp == 7 && bPic) { F->LaunchCharacter(GetActorForwardVector() * 950.f + FVector(0, 0, 220.f), true, true); F->Stagger(0.8f); } } }
}
void AGolaCharacter::DoShoot() {
	if (Cls == EGolaClass::Pistolero) {
		if (ReloadT > 0) return;
		if (Ammo <= 0) { const FGolaArma* Ar0 = ArmaInMano(); const FGolaArmaDef* D0 = Ar0 ? FGolaGear::Arma(Ar0->Def) : nullptr; const float RB = D0 && D0->Tipo == EGolaArmaTipo::PistolaPesante ? 3.2f : D0 && D0->Tipo == EGolaArmaTipo::DoppiePistole ? 2.8f : 2.2f; ReloadT = HasPerk("mano_lesta") ? RB * 0.5f : RB; Say(TEXT("Ricarica...")); PlayerAnim(TEXT("Reload"), false, ReloadT); return; }
		Ammo--;
	}
	PlayerAnim(Cls == EGolaClass::Arciere ? TEXT("Shoot_Bow") : TEXT("Shoot_Pistol"), false, Cls == EGolaClass::Arciere ? 0.5f : 0.35f);   // il corpo tira davvero
	GolaSfx(this, Cls == EGolaClass::Arciere ? TEXT("Freccia") : TEXT("Sparo"), GetActorLocation(), 0.9f);
	float Charge = (Cls == EGolaClass::Arciere) ? FMath::Clamp(BowCharge * (HasPerk("corda_tesa") ? 1.3f : 1.f), 0.2f, 1.5f) : 1.f;
	const bool bFull = (Cls == EGolaClass::Arciere && Charge >= 1.5f);
	if (bFull && HasPerk("punta_pesante")) Charge *= 2.f;
	if (Cls == EGolaClass::Pistolero && Ammo == 0 && HasPerk("ultimo_colpo")) Charge *= 3.f;
	UCameraComponent* C = bFirstPerson ? FPCam : Cam;
	FHitResult H; FCollisionQueryParams Q; Q.AddIgnoredActor(this);
	const FVector S = C->GetComponentLocation(); FVector E = S + C->GetForwardVector() * 3000.f;
	if (LockTarget.IsValid() && !LockTarget->bDead) E = S + (LockTarget->GetActorLocation() + FVector(0, 0, 30) - S).GetSafeNormal() * 3000.f;   // bersaglio agganciato: la mira va dritta su di lui
	const bool bHitAny = GetWorld()->LineTraceSingleByChannel(H, S, E, ECC_Pawn, Q);
	// scia visibile del colpo (freccia o proiettile): dalla mano al punto colpito, dura un istante
	if (AGolaGameMode* GMt = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) {
		const FVector From = WeaponMesh ? WeaponMesh->GetComponentLocation() : GetActorLocation(); const FVector To = bHitAny ? H.ImpactPoint : E; const FVector D = To - From;
		if (AActor* T = GMt->Prop(GMt->CubeMesh, From + D * 0.5f, FVector(D.Size() / 100.f, 0.025f, 0.025f), Cls == EGolaClass::Arciere ? FLinearColor(0.9f, 0.85f, 0.6f) : FLinearColor(1.f, 0.7f, 0.25f), false)) { T->SetActorRotation(D.Rotation()); T->SetLifeSpan(Cls == EGolaClass::Arciere ? 0.15f : 0.07f); }
		TracerCount++; }
	if (bHitAny)
		if (AGolaFoe* F = Cast<AGolaFoe>(H.GetActor())) { const bool bMzTesta = H.ImpactPoint.Z > F->GetActorLocation().Z + F->GetSimpleCollisionHalfHeight() * 0.45f; if (bMzTesta) { Say(TEXT("COLPO ALLA TESTA")); Kick(6.f, 0.15f); }   /* (27 nov) testa e punti deboli: danno doppio */
			DealDamage(F, (bMzTesta ? 2.f : 1.f) * Weapon.Attack * Charge * (1.f + 0.03f * StatDestrezza) * (1.f + 0.08f * (WeaponLevel - 1)), false); if (bFull && HasPerk("punta_pesante")) F->Stagger(1.0f); }
	// freccia a piena carica: trapassa e colpisce anche chi sta dietro (metà danno)
	if (bFull) { int32 N = 0; AGolaFoe* First = bHitAny ? Cast<AGolaFoe>(H.GetActor()) : nullptr; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) { AGolaFoe* F2 = *It; if (F2 == First || F2->bDead || N >= 3) continue; const FVector Pt = FMath::ClosestPointOnSegment(F2->GetActorLocation(), S, E); if (FVector::Dist(Pt, F2->GetActorLocation()) < F2->GetSimpleCollisionRadius() + 40.f && FVector::Dist(S, Pt) > 150.f) { DealDamage(F2, Weapon.Attack * Charge * 0.5f, false); N++; } } if (N > 0) Say(FString::Printf(TEXT("Freccia trapassante: +%d"), N)); }
	if (bFull && HasPerk("pioggia")) for (AGolaFoe* F : FoesInCone(1800.f, 25.f)) { if (H.GetActor() != F) DealDamage(F, Weapon.Attack * Charge * 0.6f, false); }
	BowCharge = 0;
	if (auto* GMv = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GMv->SpawnVFX(TEXT("Sfera"), H.bBlockingHit ? H.ImpactPoint : E, FRotator::ZeroRotator, 0.15f, bFull ? 0.9f : 0.5f, 0.2f);   // lampo dove colpisce
}

void AGolaCharacter::DealDamage(AGolaFoe* F, float Dmg, bool bPerfect) {
	if (!F || F->bDead) return;
	if (auto* GMc = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) Dmg *= GMc->CiboMulDanno() * StatiMulDanno();   // taverna: coraggio del cibo e dell'alcol
	Dmg *= ModoMulDanno();   // modalità (Berserk, Furtiva alle spalle, Patto...)
	BarraMossa = FMath::Min(100.f, BarraMossa + 4.f); BarraModo = FMath::Min(100.f, BarraModo + 2.5f);   // le barre si riempiono colpendo
	if (ModoAtt == 1) HP = FMath::Min(MaxHP, HP + Dmg * 0.08f);   // Bestia: ogni colpo ti restituisce vita
	if (ModoAtt == 18) HP = FMath::Min(MaxHP, HP + Dmg * 0.2f);   // Sangue Rubato: tanta vita a ogni colpo
	if (ModoAtt == 3) { FineModalita(); }   // Furtiva: il primo colpo (quasi letale) ti scopre
	int32 ElemC = -1;   // elemento principale del colpo: lascia il suo stato anche sul nemico
	if (bColpoMagico && (ModoAtt == 11 || ModoAtt == 12)) ElemColpoMagico = ElemPatto();   // Patto / Tradimento valgono anche per la magia
	if (bColpoMagico && ModoAtt == 16) { const FGolaBersaglio Bt = BersaglioDi(F); int32 Be = 0; for (int32 e = 1; e < GOLA_NELEM; e++) if (Bt.Debol[e] > Bt.Debol[Be]) Be = e; ElemColpoMagico = Be; }   // Tempesta: anche la magia trova la debolezza
	if (bColpoMagico) {   // magia: un colpo dell'elemento scelto, contro le debolezze del bersaglio
		FGolaArmaValori V; V.Attacco = MagiaPotenza * 0.35f; V.Elem[FMath::Clamp(ElemColpoMagico, 0, GOLA_NELEM - 1)] = MagiaPotenza * 0.65f;
		const FGolaColpo C = FGolaGear::Danno(V, 1.f, (1.f + 0.02f * StatSpirito) * (HasPerk("eco_elementale") ? 1.2f : 1.f), 0.03f, 2.f, 0.f, BersaglioDi(F));
		Dmg = (C.Totale + C.Elementale * Pg.Magia * 0.01f) * ModoMulDanno(); PopElem = ElemColpoMagico; bPopCrit = C.bCritico; ElemC = ElemColpoMagico;
	} else
	if (FGolaArma* Ar = ArmaInMano()) {   // SISTEMA DARK CLOUD: elementi, ammazza-famiglia, critico, assorbi vita, usura che rompe l'arma
		FGolaArmaValori V = Ar->Totale(); const float Base = FMath::Max(1.f, V.Attacco);
		if (ModoAtt == 16) {   // TEMPESTA: gli otto elementi girano sull'arma e ogni colpo prende quello a cui il nemico è più debole
			const FGolaBersaglio Bt = BersaglioDi(F); int32 Be = 0; for (int32 e = 1; e < GOLA_NELEM; e++) if (Bt.Debol[e] > Bt.Debol[Be]) Be = e;
			V.Elem[Be] = FMath::Min(99.f, V.Elem[Be] + FMath::Max(20.f, Base * 0.9f)); }
		if (ModoAtt == 11 || ModoAtt == 12) { const int32 Ep = FMath::Clamp(ElemPatto(), 0, GOLA_NELEM - 1); V.Elem[Ep] = FMath::Min(99.f, V.Elem[Ep] + FMath::Max(25.f, Base * 0.8f)); }   // Patto / Tradimento: il colpo è del tuo elemento (o di quello tradito)
		if (ModoAtt == 6) { const int32 Er = (int32)(GetWorld()->GetTimeSeconds() * 2.f) % GOLA_NELEM; V.Elem[Er] = FMath::Min(99.f, V.Elem[Er] + FMath::Max(12.f, Base * 0.3f)); }   // Danza delle Lame: gli elementi ruotano sull'arma
		const EGolaAbilita AbA = AbilitaArma();   // abilità Skyrim: il livello dell'abilità e i talenti cambiano danno, critico e assorbi vita
		const FGolaColpo C = FGolaGear::Danno(V, (Dmg / FMath::Max(1.f, Weapon.Attack)) * DamageMul() * FGolaPerks::MulDanno(Pg, AbA), (1.f + 0.02f * StatSpirito) * (HasPerk("eco_elementale") ? 1.2f : 1.f), FGolaPerks::BonusCritico(Pg, AbA) + 0.005f * StatDestrezza + (HasPerk("nervi_saldi") ? 0.1f : 0.f), HasPerk("occhio_del_corvo") ? 3.f : 2.f, FGolaPerks::AssorbiVita(Pg, AbA), BersaglioDi(F));
		Dmg = (C.Totale + C.Elementale * Pg.Magia * 0.01f) * (FuriaT > 0.f ? 2.f : 1.f);   // la Magia dei livelli potenzia la parte elementale
		if (C.Cura > 0.f) HP = FMath::Min(MaxHP, HP + C.Cura); (void)Base;   // (un commento a metà riga aveva spento l'assorbimento di vita)
		PopElem = C.Elementale > C.Fisico * 0.25f ? C.ElemPrincipale : -1; bPopCrit = C.bCritico; ElemC = PopElem;   // il numero del danno prende il colore dell'elemento
		if (C.bCritico) { Say(TEXT("Critico!")); Kick(10.f, 0.12f); if (HasPerk("morso_della_serpe")) ElemC = 7; }   // morso della serpe: il critico avvelena
		UsaAbilita(AbA, C.Totale / 10.f);
		if (CoteT > 0.f) Dmg *= 1.15f;   // cote: il filo appena ravvivato taglia di più
		if (Ar->bIniziale && Ar->WHP <= 0.f) Dmg *= 0.5f;   // arma iniziale rotta: metà danno finché non la ripari
		const bool bRotta = OlioT > 0.f ? false : FGolaGear::Usura(*Ar, FMath::Max(0.3f, 1.f - 0.02f * StatVita) * (HasPerk("mani_di_fabbro") ? 0.7f : 1.f));   // olio d'arma: per un po' l'arma non si consuma
		if (bRotta && Ar->WHP <= 0.f) {
			if (Ar->bIniziale) { Say(FString::Printf(TEXT("%s si è rotta: finché non la ripari (fucina o polvere riparatrice) fa metà danno."), *Ar->Def)); }   // l'avviso SOLO quando si rompe (regola di Brendon): resta a 0, rotta, non si perde
			else { const FString Nm = Ar->Def; Armi.RemoveAt(ArmaSel); ArmaSel = Armi.Num() ? 0 : -1; Say(FString::Printf(TEXT("%s si è spezzata! L'hai persa."), *Nm)); } }
	} else {
	Dmg *= DamageMul(); if (WeaponWHP <= 0) Dmg *= 0.25f;
	// elemental vs family
	// affinità dell'arma (stile Dark Cloud): la statistica della famiglia aggiunge danni; Sacro ferisce Non morti e Demoni; Vuoto ferisce gli Erranti e gli Spiriti
	Dmg += WStats.Get(FGolaWeaponDB::AffinityOf(F->Def.Fam)) * 0.35f;
	if (F->Def.Fam == EGolaFam::NonMorto || F->Def.Fam == EGolaFam::Demone) Dmg += WStats.Sacro * 0.3f;
	if (F->Def.Fam == EGolaFam::Errante || F->Def.Fam == EGolaFam::Spirito) Dmg += WStats.Vuoto * 0.3f;
	if (Weapon.Skills.Contains(TEXT("+50% danni ai Non morti")) && F->Def.Fam == EGolaFam::NonMorto) Dmg *= 1.5f;
	if (Weapon.Skills.Contains(TEXT("Danni +1% per punto di Vuoto"))) Dmg *= 1.f + Vuoto / 100.f;
	if (Weapon.Skills.Contains(TEXT("+40% ai Non morti e alle Bestie")) && (F->Def.Fam == EGolaFam::NonMorto || F->Def.Fam == EGolaFam::Bestia)) Dmg *= 1.4f;
	if (F->Def.Fam == EGolaFam::NonMorto) Dmg += Weapon.Sacro + Weapon.Spirito;
	if (F->Def.Fam == EGolaFam::Bestia) Dmg += Weapon.Bestia;
	Dmg += Weapon.Fuoco + Weapon.Gelo + Weapon.Tuono;
	WeaponWHP = FMath::Max(0.f, WeaponWHP - 0.4f);
	if (Weapon.Skills.Contains(TEXT("ruba"))) HP = FMath::Min(MaxHP, HP + Dmg * 0.08f);
	if (bPerfect && Weapon.Skills.Contains(TEXT("gelo_parry"))) F->Freeze(2.5f);
	}
	if (HasPerk("furia_della_gola") && HP < MaxHP * 0.3f) Dmg *= 1.4f;   // furia della Gola: ferito, colpisci più forte
	if (HasPerk("colpo_nell_ombra") && F->Aware == EGolaAware::Ignaro) Dmg *= 1.5f;   // colpo nell'ombra: non ti ha ancora visto
	if (HasPerk("mietitore") && !F->bBoss && !F->bMini && F->HP - Dmg < F->MaxHP * 0.15f) Dmg = FMath::Max(Dmg, F->HP + 1.f);   // il mietitore finisce chi è già quasi a terra
	{ extern float GolaPosturaEsecuzione(AGolaFoe* F, float Dmg, AGolaCharacter* P); extern void GolaPosturaColpo(AGolaFoe* F, float Q, AGolaCharacter* P);   /* (18 nov) POSTURA (GolaPostura.cpp) */
	  const float MzEs = bColpoMagico ? -1.f : GolaPosturaEsecuzione(F, Dmg, this);   /* postura rotta: questo colpo e un esecuzione */
	  if (MzEs < 0.f) Dmg *= GolaFameMulDanno();   /* (19 nov) più Fame, colpi più forti */
	  if (MzEs >= 0.f) { Dmg = MzEs; GolaFameDivora(this, F); } else GolaPosturaColpo(F, Dmg * 0.08f + ((F->Ring && F->Ring->IsVisible()) ? 10.f : 0.f) + (bPerfect ? 6.f : 0.f), this); }   /* interromperlo mentre carica sbilancia di piu */
	F->Hurt(Dmg, this); GolaFameAggiungi(bPerfect ? 6.f : 1.5f); HP = FMath::Min(MaxHP, HP + GolaFameRisucchio(Dmg));   /* (19 nov) ogni colpo nutre la Fame; sopra 75 ti ridà un filo di vita */
	if (ModoAtt == 19 && !F->bDead && Dmg > 0.f) {   // ECO: un attimo dopo il colpo ne arriva l'eco, a metà forza (l'eco non fa a sua volta eco)
		TWeakObjectPtr<AGolaFoe> Wf = F; TWeakObjectPtr<AGolaCharacter> Me = this; const float Ed = Dmg * 0.5f; FTimerHandle Te;
		GetWorldTimerManager().SetTimer(Te, [Wf, Me, Ed]() { AGolaFoe* X = Wf.Get(); AGolaCharacter* Pm = Me.Get(); if (!X || !Pm || X->bDead) return;
			X->Hurt(Ed, Pm); Pm->Pops.Add({ X->GetActorLocation() + FVector(0, 0, 130.f * X->GetActorScale3D().Z), Ed, (float)Pm->GetWorld()->GetTimeSeconds(), false }); if (Pm->Pops.Num() > 24) Pm->Pops.RemoveAt(0);
			if (AGolaGameMode* G2 = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(Pm))) G2->SpawnVFX(TEXT("Cerchio_Runico"), X->GetActorLocation() - FVector(0, 0, 70), FRotator::ZeroRotator, 0.2f, 0.5f, 0.3f, 60.f);
			if (X->bDead) Pm->OnKilledFoe(X); }, 0.3f, false); }
	// STATI SUI NEMICI: il Fuoco brucia (danni nel tempo), il Gelo congela un attimo, il Tuono stordisce, il Vento butta indietro
	if (ElemC >= 0 && (ElemC <= 3 || ElemC >= 6) && !F->bDead && FMath::FRand() < (F->bBoss || F->bMini ? 0.08f : 0.22f) * (HasPerk("tempesta_degli_otto") ? 2.f : 1.f) + (HasPerk("morso_della_serpe") && bPopCrit ? 1.f : 0.f)) { AGolaGameMode* Gs = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this));
		if (ElemC == 6) { F->Stagger(F->bBoss ? 0.2f : 0.6f); if (!F->bBoss && !F->bMini) F->LaunchCharacter((F->GetActorLocation() - GetActorLocation()).GetSafeNormal2D() * 600.f, true, false); }   // l'Acqua lo travolge
		else if (ElemC == 0 || ElemC == 7) { const bool bErba = ElemC == 7; TWeakObjectPtr<AGolaFoe> Wf = F; TWeakObjectPtr<AGolaCharacter> Me = this; const float Br = FMath::Max(1.f, Dmg * 0.12f); TSharedRef<int32> N = MakeShared<int32>(0); TSharedRef<FTimerHandle> Th = MakeShared<FTimerHandle>();
			GetWorldTimerManager().SetTimer(*Th, [Wf, Me, Br, N, Th, bErba]() { AGolaFoe* X = Wf.Get(); AGolaCharacter* Pm = Me.Get(); if (!X || !Pm || X->bDead || ++(*N) > 4) { if (Pm) Pm->GetWorldTimerManager().ClearTimer(*Th); return; }
				X->Hurt(Br, Pm); if (X->bDead) Pm->OnKilledFoe(X); if (AGolaGameMode* G2 = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(Pm))) G2->SpawnVFX(bErba ? TEXT("Anello_Cura") : TEXT("Colonna_Fuoco"), X->GetActorLocation() - FVector(0, 0, 60), FRotator::ZeroRotator, 0.15f, 0.35f, 0.4f, 0.f, X); }, 0.8f, true); }   // il Fuoco brucia, l'Erba avvelena
		else if (ElemC == 1) { F->Freeze(F->bBoss ? 0.5f : 1.4f); if (Gs) Gs->SpawnVFX(TEXT("Spuntoni_Ghiaccio"), F->GetActorLocation() - FVector(0, 0, 70), FRotator::ZeroRotator, 0.4f, 0.7f, 1.2f); }
		else if (ElemC == 2) { F->Stagger(F->bBoss ? 0.3f : 0.9f); if (Gs) Gs->SpawnVFX(TEXT("Cerchio_Runico"), F->GetActorLocation() - FVector(0, 0, 70), FRotator::ZeroRotator, 0.3f, 0.6f, 0.4f, 90.f); }
		else if (!F->bBoss && !F->bMini) F->LaunchCharacter((F->GetActorLocation() - GetActorLocation()).GetSafeNormal2D() * 1200.f + FVector(0, 0, 350.f), true, true); }
	// feedback del colpo: scintille sul nemico, piccola spinta indietro, scossa della camera
	{ const FVector VxDir = (F->GetActorLocation() - GetActorLocation()).GetSafeNormal2D();   /* (12 nov) effetti veri del colpo: GolaVfx.cpp */
	  const FVector VxPos = F->GetActorLocation() + FVector(0, 0, 40.f * F->GetActorScale3D().Z) - VxDir * F->GetSimpleCollisionRadius() * 0.6f;
	  GolaVfx_Colpo(GetWorld(), VxPos, VxDir, ElemC, Dmg * (bPerfect ? 1.5f : 1.f), bPopCrit);
	  if (F->Def.Fam != EGolaFam::Spirito && F->Def.Fam != EGolaFam::NonMorto && !F->Def.Name.Contains(TEXT("Statua")) && !F->Def.Name.Contains(TEXT("Golem")))
		GolaVfx_Sangue(GetWorld(), VxPos, VxDir, FMath::Clamp(Dmg / FMath::Max(1.f, F->MaxHP) * 3.f, 0.2f, 1.f));
	  if (F->bDead) GolaVfx_Morte(GetWorld(), F->GetActorLocation(), ElemC, F->GetActorScale3D().Z, F->bBoss || F->bMini); }
	if (!F->bDead && !F->bBoss && !F->bMini) F->LaunchCharacter((F->GetActorLocation() - GetActorLocation()).GetSafeNormal2D() * (bPerfect ? 650.f : Combo == 0 ? 420.f : 180.f), true, false);
	Kick(F->bDead ? 11.f : bPerfect ? 14.f : Combo == 0 ? 8.f : 4.f, F->bDead ? 0.2f : 0.12f);
	// "peso" del colpo: il mostro si blocca per un istante quando lo prendi (hit-stop), così il colpo si sente
	{ extern float GolaFermoGiocatore(); const float MzFg = GolaFermoGiocatore() * (Combo == 0 ? 1.6f : 1.f) * (F->bDead ? 1.4f : 1.f);   /* (27 nov) FERMO anche del giocatore (Wukong: entrambi fermi ~0,1 s); conserva la dilatazione delle modalità */
	  if (GolaInColpo && !GolaRallentatore && MzFg > 0.f && CustomTimeDilation > 0.2f) { const float MzPrima = CustomTimeDilation; CustomTimeDilation = MzPrima * 0.04f; TWeakObjectPtr<AGolaCharacter> WP = this; FTimerHandle Thp;
		GetWorldTimerManager().SetTimer(Thp, [WP, MzPrima]() { if (WP.IsValid() && WP->CustomTimeDilation < MzPrima * 0.1f) WP->CustomTimeDilation = MzPrima; }, MzFg, false); } }
	if (!F->bDead) { F->CustomTimeDilation = 0.05f; TWeakObjectPtr<AGolaFoe> WF = F; FTimerHandle Th; GetWorldTimerManager().SetTimer(Th, [WF]() { if (WF.IsValid()) WF->CustomTimeDilation = 1.f; }, Combo == 0 ? 0.12f : 0.07f, false); }   /* (19 nov) i colpi pesanti si fermano di più */
	Pops.Add({ F->GetActorLocation() + FVector(FMath::FRandRange(-30.f, 30.f), FMath::FRandRange(-30.f, 30.f), 110.f * F->GetActorScale3D().Z), Dmg, (float)GetWorld()->GetTimeSeconds(), false }); Pops.Last().Elem = PopElem; Pops.Last().bCrit = bPopCrit; PopElem = -1; bPopCrit = false; if (Pops.Num() > 24) Pops.RemoveAt(0);
	if (F->bDead) { OnKilledFoe(F);   // uccisione: il mondo si ferma per un istante (si sente che è finito)
		// il KARMA dell'elemento: chi uccide col Vuoto scende, chi uccide col Sacro sale (gli dei e i padroni pesano di più)
		// le morti di luce e d'ombra hanno un costo (copie del corpo, timer, effetti): al massimo 4 al secondo e solo vicino a te.
		// Nel collaudo del finale il villaggio intero (1600 servi) moriva in un colpo solo e il gioco si piantava
		static double MorteT = 0.0; static int32 MorteN = 0; const double Ora = GetWorld()->GetTimeSeconds(); if (Ora - MorteT > 1.0) { MorteT = Ora; MorteN = 0; }
		const bool bScena = MorteN < 4 && FVector::DistSquared(F->GetActorLocation(), GetActorLocation()) < 3000.f * 3000.f;
		if (PopElem == 4 || PopElem == 5) if (AGolaGameMode* GK = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) {
			const float Q = F->bBoss ? 3.f : F->bMini ? 1.f : 0.25f;
			const FVector Fl = F->GetActorLocation() - FVector(0, 0, 80.f * F->GetActorScale3D().Z);
			auto Mt = [&](AActor* X, const TCHAR* M) { if (!X) return; if (UMaterialInterface* Mm = GolaVfxAdditivo(FString(M)))
				if (UStaticMeshComponent* Cm = X->FindComponentByClass<UStaticMeshComponent>()) for (int32 i = 0; i < Cm->GetNumMaterials(); i++) Cm->SetMaterial(i, Mm); };
			if (bScena) MorteN++;
			if (!bScena) {}   // il karma conta lo stesso, l'effetto no
			else if (PopElem == 4) {   // PURIFICATO: lo spirito si stacca dal corpo e ASCENDE nella luce; il corpo resta a terra, finalmente fermo
				Mt(GK->SpawnVFX(TEXT("Anello_Cura"), Fl + FVector(0, 0, 5), FRotator::ZeroRotator, 0.3f, 1.6f * F->GetActorScale3D().X, 1.6f, 40.f), TEXT("Cura"));
				Mt(GK->SpawnVFX(TEXT("Colonna_Fuoco"), Fl, FRotator::ZeroRotator, 0.25f * F->GetActorScale3D().X, 0.5f * F->GetActorScale3D().X, 2.2f), TEXT("Cura"));
				USkeletalMeshComponent* Km = F->GetMesh(); USkeletalMesh* Sk = Km ? Km->GetSkeletalMeshAsset() : nullptr;
				if (Sk && Km->IsVisible()) if (ASkeletalMeshActor* Sp = GetWorld()->SpawnActor<ASkeletalMeshActor>(Km->GetComponentLocation(), Km->GetComponentRotation())) {
					USkeletalMeshComponent* Gk = Sp->GetSkeletalMeshComponent(); Gk->SetSkeletalMesh(Sk); Gk->SetWorldScale3D(Km->GetComponentScale()); Gk->SetCollisionEnabled(ECollisionEnabled::NoCollision); Gk->SetCastShadow(false);
					if (UMaterialInterface* Mm = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/VFX/M_VFX_Cura.M_VFX_Cura"), nullptr, LOAD_NoWarn | LOAD_Quiet)) for (int32 m = 0; m < Gk->GetNumMaterials(); m++) Gk->SetMaterial(m, Mm);
					Gk->SetAnimationMode(EAnimationMode::AnimationSingleNode);
					if (UAnimSequence* Id = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Creatures/%s/A_%s_Idle.A_%s_Idle"), *F->CreatureAsset, *F->CreatureAsset, *F->CreatureAsset), nullptr, LOAD_NoWarn | LOAD_Quiet)) Gk->PlayAnimation(Id, true);
					Sp->SetLifeSpan(3.f); TWeakObjectPtr<ASkeletalMeshActor> WS = Sp; const FVector S0 = Gk->GetComponentScale(); TSharedRef<float> T = MakeShared<float>(0.f); TSharedRef<FTimerHandle> Ta = MakeShared<FTimerHandle>(); TWeakObjectPtr<UWorld> WW = GetWorld();
					GetWorldTimerManager().SetTimer(*Ta, FTimerDelegate::CreateLambda([WS, S0, T, Ta, WW]() { if (!WS.IsValid() || *T > 2.6f) { if (WW.IsValid()) WW->GetTimerManager().ClearTimer(*Ta); return; } *T += 0.03f; const float a = FMath::Clamp(*T / 2.4f, 0.f, 1.f);
						WS->AddActorWorldOffset(FVector(0, 0, 4.f + 10.f * a)); WS->GetSkeletalMeshComponent()->SetWorldScale3D(S0 * (1.f + 0.25f * a) * (a > 0.75f ? FMath::Max(0.05f, (1.f - a) * 4.f) : 1.f)); }), 0.03f, true); }
				if (F->bBoss || F->bMini || FMath::FRand() < 0.15f) Say(TEXT("Lo spirito si stacca dal corpo e sale nella luce. Per un attimo sembra in pace.")); }
			else {   // DIVORATO DAL VUOTO: sotto si apre una bocca nera, mani d'ombra lo afferrano e lo trascinano giù, nel terreno
				Mt(GK->SpawnVFX(TEXT("Bocca_Vuoto"), Fl + FVector(0, 0, 5), FRotator::ZeroRotator, 0.2f, 1.2f * F->GetActorScale3D().X, 1.9f, -60.f), TEXT("Vuoto"));
				for (int32 h = 0; h < 6; h++) { const float Ah = h * 60.f + FMath::FRandRange(-15.f, 15.f); const FVector Dh = FRotator(0, Ah, 0).Vector() * 70.f * F->GetActorScale3D().X;
					Mt(GK->SpawnVFX(TEXT("Mano_Gola"), Fl + Dh - FVector(0, 0, 40), FRotator(-35.f, Ah + 180.f, 0), 0.12f * F->GetActorScale3D().X, 0.22f * F->GetActorScale3D().X, 1.7f), TEXT("Ombra")); }
				if (UCapsuleComponent* Cc = F->GetCapsuleComponent()) Cc->SetCollisionEnabled(ECollisionEnabled::NoCollision);
				TWeakObjectPtr<AGolaFoe> WF = F; TSharedRef<float> T = MakeShared<float>(0.f); const float Prof = 260.f * F->GetActorScale3D().Z; TSharedRef<FTimerHandle> Tv = MakeShared<FTimerHandle>(); TWeakObjectPtr<UWorld> WW = GetWorld();
				GetWorldTimerManager().SetTimer(*Tv, FTimerDelegate::CreateLambda([WF, T, Prof, Tv, WW]() { if (!WF.IsValid() || *T > 1.8f) { if (WW.IsValid()) WW->GetTimerManager().ClearTimer(*Tv); return; } *T += 0.03f; if (*T < 0.35f) return;   // prima lo afferrano, poi giù
					const float v = Prof / 1.3f * 0.03f; WF->AddActorWorldOffset(FVector(0, 0, -v), false, nullptr, ETeleportType::TeleportPhysics);
					if (*T > 1.7f) WF->SetActorHiddenInGame(true); }), 0.03f, true);
				if (F->bBoss || F->bMini || FMath::FRand() < 0.15f) Say(TEXT("Mani nere escono dal buco e se lo portano giù. Il terreno si richiude.")); }
			GK->AddOnore(PopElem == 4 ? Q : -Q, PopElem == 4 ? TEXT("ucciso col Sacro") : TEXT("ucciso col Vuoto")); }
		UGameplayStatics::SetGlobalTimeDilation(this, 0.15f); FTimerHandle Tk; GetWorldTimerManager().SetTimer(Tk, [this]{ UGameplayStatics::SetGlobalTimeDilation(this, 1.f); }, 0.012f, false); }
}

void AGolaCharacter::OnKilledFoe(AGolaFoe* F) {
	if (F && ModoAtt == 10) { static bool bNecro = false; if (!bNecro) { bNecro = true;   // Necromanzia: chi uccidi si rialza come spirito e colpisce i nemici vicini; ogni servo costa vita
		HP = FMath::Max(1.f, HP - 3.f); int32 N = 0; const FVector L = F->GetActorLocation();
		for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) { AGolaFoe* O = *It; if (O == F || O->bDead || FVector::DistSquared(O->GetActorLocation(), L) > 450.f * 450.f || N >= 3) continue; O->Hurt(F->MaxHP * 0.4f + 15.f, this); if (O->bDead) OnKilledFoe(O); N++; }
		if (AGolaGameMode* Gn = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) Gn->SpawnVFX(TEXT("Tentacoli"), L - FVector(0, 0, 90), FRotator::ZeroRotator, 0.3f, 1.0f, 0.7f, 90.f);
		bNecro = false; } }
	if (F && FMath::FRand() < (F->bBoss || F->bMini ? 0.8f : 0.05f)) if (AGolaGameMode* Gd = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) {   // a volte lasciano una cura per gli stati
		static const TCHAR* Cure[6] = { TEXT("Antidoto"), TEXT("Unguento di malva"), TEXT("Sale"), TEXT("Ambra isolante"), TEXT("Lacrima d'ombra"), TEXT("Candela benedetta") };
		if (FMath::FRand() < 0.5f) { static const TCHAR* Pv[6] = { TEXT("Polvere riparatrice"), TEXT("Polvere riparatrice"), TEXT("Polvere d'ABS"), TEXT("Olio d'arma"), TEXT("Cote"), TEXT("Polvere riparatrice") };
			const TCHAR* Q = (F->bBoss && FMath::FRand() < 0.5f) ? TEXT("Polvere di potenziamento") : Pv[FMath::RandRange(0, 5)]; Gd->Materials.FindOrAdd(Q)++; Say(FString::Printf(TEXT("Trovi: %s"), Q)); }
		else { const int32 Ci = F->Def.Name.ToLower().Contains(TEXT("ragn")) || F->Def.Name.ToLower().Contains(TEXT("serp")) ? 0 : FMath::RandRange(0, 5); Gd->Materials.FindOrAdd(Cure[Ci])++; Say(FString::Printf(TEXT("Trovi: %s"), Cure[Ci])); } }
	if (false) if (AGolaGameMode* Gs = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) {   // le succubi sconfitte finiscono alla Casa del Peccato
		int32& N = Gs->Rep.FindOrAdd(TEXT("succubi_bordello")); N++; if (N == 1) Say(TEXT("La succube sconfitta si inchina: «Va bene, Discensore. Lavorerò per te, su a Soglia.» La Casa del Peccato apre le porte."));
		else if (N % 10 == 0) Say(FString::Printf(TEXT("Al Casa del Peccato ora lavorano %d succubi."), N)); }
	AddXP(F->Def.XP * (F->bElite ? 3 : 1));
	if (FGolaArma* Ar = ArmaInMano()) if (FGolaGear::DaiABS(*Ar, F->Def.XP * (F->bBoss ? 4.f : F->bMini ? 2.f : F->bElite ? 1.5f : 1.f)) > 0) { Say(FString::Printf(TEXT("%s sale a +%d e assorbe gli accessori."), *Ar->Def, Ar->Livello)); if (FGolaGear::EvoluzioniPronte(*Ar).Num()) Say(TEXT("Può evolvere: portala alla fucina.")); }
	WeaponABS += F->Def.XP; if (WeaponABS >= WeaponLevel * 60) { WeaponABS = 0; WeaponLevel++; WStats.Attacco += 1.f + WeaponLevel * 0.2f; Say(FString::Printf(TEXT("%s sale al livello %d (Attacco %.0f)"), *Weapon.Name, WeaponLevel, WStats.Attacco)); }
	WStats.Ref(FGolaWeaponDB::AffinityOf(F->Def.Fam)) += (F->bBoss ? 6.f : F->bMini ? 3.f : F->bElite ? 1.5f : 0.5f);   // ogni uccisione nutre l'affinità dell'arma
	Weapon.Attack = WStats.Attacco; Weapon.Fuoco = WStats.Fuoco; Weapon.Gelo = WStats.Gelo; Weapon.Tuono = WStats.Tuono; Weapon.Sacro = WStats.Sacro; Weapon.Bestia = WStats.Bestia; Weapon.Spirito = WStats.Spirito;
	GuildPoints += F->Def.XP / 2;
	if (F->Def.Fam == EGolaFam::NonMorto && Weapon.Skills.Contains(TEXT("alba"))) HP = FMath::Min(MaxHP, HP + 8);
	if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GM->OnKill(F);
}

// ---------------- Being hit: MGR parry / shield / roll ----------------
bool AGolaCharacter::TryParry(AGolaFoe* From, const FGolaAttackDef& Atk, const FVector& FromLoc, bool& bPerfect) {
	bPerfect = false;
	if (Cls == EGolaClass::Arciere || Cls == EGolaClass::Pistolero || !Atk.Parryable()) return false;   /* (27 nov) parata alla Raiden con ogni arma da mischia, non solo lo Spadaccino */
	// MGR rule: must be pushing a direction toward the attacker (within 75°) AND have pressed attack recently (window 0.30s, perfect <=0.10s)
	if (MoveInput.IsNearlyZero()) { FVector MzTf = FromLoc - GetActorLocation(); MzTf.Z = 0; if (FVector::DotProduct(GetActorForwardVector(), MzTf.GetSafeNormal()) < 0.5f) return false; }   /* senza direzione vale se lo stai guardando */
	else { const FVector Want = FRotator(0, GetControlRotation().Yaw, 0).RotateVector(FVector(MoveInput.Y, MoveInput.X, 0)).GetSafeNormal();
		FVector ToFoe = FromLoc - GetActorLocation(); ToFoe.Z = 0; ToFoe.Normalize();
		if (FVector::DotProduct(Want, ToFoe) < FMath::Cos(FMath::DegreesToRadians(75.f))) return false; }
	const float Win = (HasPerk("occhio_freddo") ? 0.45f : 0.30f) + (Atk.Kind == EGolaAtk::Normale ? 0.15f : 0.f), PWin = HasPerk("occhio_freddo") ? 0.15f : 0.10f;   /* (28 nov) come Raiden: i colpi normali si parano con piu margine, la parata perfetta resta stretta */
	const float MzDaPress = FMath::Min(GetWorld()->GetTimeSeconds() - GolaParaT, bAttacking ? AttackT : 99.f); if (MzDaPress > Win) return false;   /* (29 nov) dal momento della pressione (anche in coda al recupero) */
	if (GolaParaGap < 0.5f) return false;   // martellare l'attacco non para: la parata vuole un colpo singolo a tempo
	bPerfect = MzDaPress <= PWin;
	return true;
}
void AGolaCharacter::Riposte(AGolaFoe* F) {
	const bool bTempo = HasPerk("tempo_lento"); if (bTempo) Stamina = MaxStamina;
	/* (27 nov) parata perfetta alla Raiden: lampo, rallentatore lungo, scossa forte, il prossimo colpo è critico e ti porta addosso a lui */
	if (!GolaRallentatore) GolaRallenta(this, bTempo ? 0.9f : 0.6f, 0.2f); bCritNext = true; GolaContrattaccoFino = FPlatformTime::Seconds() + 1.0; GolaContrattaccoSu = F;
	Kick(16.f, 0.3f); GolaSfx(this, TEXT("Colpo_Metallo"), GetActorLocation(), 1.4f, 1.3f); GolaSfx2D(this, TEXT("Blocco"), 1.f, 0.7f);
	if (auto* GMf = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) { const FVector Mz = (GetActorLocation() + F->GetActorLocation()) * 0.5f + FVector(0, 0, 60.f); GMf->SpawnVFX(TEXT("Onda_Urto"), Mz, FRotator(90.f, 0.f, 0.f), 0.2f, 2.2f, 0.25f); GMf->SpawnVFX(TEXT("Fulmine"), Mz, FRotator::ZeroRotator, 0.4f, 0.9f, 0.2f); }
	if (auto* GMv = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GMv->SpawnVFX(TEXT("Catene"), F->GetActorLocation() - FVector(0, 0, 60), FRotator::ZeroRotator, 0.7f, 1.1f, 0.8f, 90.f, F);   // catene che lo inchiodano
	F->Stagger(1.4f);
	if (auto* GMv = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GMv->SpawnVFX(TEXT("Onda_Urto"), F->GetActorLocation() - FVector(0, 0, 60), FRotator::ZeroRotator, 0.3f, 1.4f, 0.35f);
	DealDamage(F, Weapon.Attack * (HasPerk("contraccolpo") ? 3.5f : 2.5f) * (1.f + 0.08f * (WeaponLevel - 1)), true);
	Say(TEXT("PARRY PERFETTO"));
}
bool AGolaCharacter::ReceiveHit(AGolaFoe* From, const FGolaAttackDef& Atk, const FVector& FromLoc) {
	if (From) { LastHitBy = From; LastHitTime = GetWorld()->GetTimeSeconds(); }
	if ((IFrames > 0 || bRolling) && !bGodMode && From && PerfectDodgeCd <= 0.f && GetWorld()->GetTimeSeconds() - RollStartAt < 0.3f) {
		// SCHIVATA PERFETTA: hai schivato all'ultimo istante -> mondo al rallentatore per un attimo e il prossimo colpo è critico
		PerfectDodgeCd = 1.2f; bCritNext = true; GolaFameAggiungi(8.f); Stamina = FMath::Min(MaxStamina, Stamina + 15.f); Say(TEXT("SCHIVATA PERFETTA — attacca: gli sei alle spalle"));
		/* (27 nov) alla Stellar Blade: il mondo al 25% per 0,7 s (tu a velocità piena) e un attacco ora ti porta dietro di lui */
		if (!GolaRallentatore) GolaRallenta(this, 0.7f, 0.25f); GolaContrattaccoFino = FPlatformTime::Seconds() + 0.9; GolaContrattaccoSu = From; GolaSfx2D(this, TEXT("Magia"), 0.6f, 0.6f);
		if (auto* GMv = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GMv->SpawnVFX(TEXT("Onda_Urto"), GetActorLocation() - FVector(0, 0, 85), FRotator::ZeroRotator, 0.2f, 1.6f, 0.3f);
		Kick(6.f, 0.15f); }
	if (IFrames > 0 || bGodMode) return false;            /* (28 nov) invulnerabile solo nei primi istanti della capriola (IFrames 0,32 s), non per tutta la capriola: era quasi immortale */
	if (bAvatar) { HP -= Atk.Damage * 0.3f; return true; } // Ultima Forma: no stagger
	bool bPerfect;
	if (TryParry(From, Atk, FromLoc, bPerfect)) { GolaVfx_Parata(GetWorld(), GetActorLocation() + (FromLoc - GetActorLocation()).GetSafeNormal2D() * 50.f + FVector(0, 0, 30), FromLoc - GetActorLocation(), bPerfect); UsaAbilita(EGolaAbilita::Parata, Atk.Damage / 5.f); bAttacking = false; if (From) From->ParriedCount++; if (bPerfect && From) Riposte(From); else Say(TEXT("Parato")); { extern void GolaPosturaColpo(AGolaFoe* F, float Q, AGolaCharacter* P); GolaPosturaColpo(From, bPerfect ? 38.f : 16.f, this); } return false; }   /* il parry sbilancia: dopo il contraccolpo, cosi non diventa subito un esecuzione */
	if (Cls == EGolaClass::Scudiero && bBlocking) {
		FVector ToFoe = FromLoc - GetActorLocation(); ToFoe.Z = 0; ToFoe.Normalize();
		const bool bFront = FVector::DotProduct(GetActorForwardVector(), ToFoe) >= FMath::Cos(FMath::DegreesToRadians(60.f));
		if (bFront && Atk.Kind != EGolaAtk::Imparabile) {
			const float Since = GetWorld()->GetTimeSeconds() - BlockRaisedAt;
			const float PG = HasPerk("guardia_di_ferro") ? 0.25f : PerfectGuardWindow;
			if (Since <= PG) { if (From) From->Stagger(HasPerk("guardia_di_ferro") ? 1.5f : 0.7f); if (HasPerk("urto_di_scudo") && From) { From->LaunchCharacter(ToFoe * 800.f + FVector(0,0,250), true, true); for (AGolaFoe* O : FoesInCone(300.f, 70.f)) if (O != From) O->Stagger(0.8f); } Say(TEXT("Guardia perfetta")); { extern void GolaPosturaColpo(AGolaFoe* F, float Q, AGolaCharacter* P); GolaPosturaColpo(From, 30.f, this); } return false; }
			{ extern void GolaPosturaColpo(AGolaFoe* F, float Q, AGolaCharacter* P); GolaPosturaColpo(From, 8.f, this); } const float Cost = Atk.Damage * (HasPerk("muro") ? 0.5f : 0.85f); Stamina -= Cost; HP -= Atk.Damage * 0.15f; GolaVfx_Parata(GetWorld(), GetActorLocation() + ToFoe * 45.f + FVector(0, 0, 20), ToFoe, Since <= PG); GolaSfx(this, TEXT("Blocco"), GetActorLocation(), 1.f);
			if (Stamina <= 0) { Stamina = 0; bBlocking = false; bStaggered = true; StaggerT = 1.2f; Say(TEXT("Guardia rotta!")); }
			return true;
		}
	}
	if (Atk.Kind == EGolaAtk::Imparabile && Familiar && Familiar->TryAbsorb()) { Say(TEXT("La salamandra assorbe il colpo!")); return false; }
	float Dmg = Atk.Damage * (LacerLevel() >= 1 ? 0.9f : 1.f) * (HasPerk("pelle_dura") ? 0.9f : 1.f);
	{ bool bPes = false; for (const FGolaArmatura& A : Indossa) bPes |= A.bPesante;
	  // ELEMENTI del colpo: dipendono dal BIOMA del piano (ogni 10 piani); un mostro ne usa 1 o più, un padrone tutti quelli del suo bioma.
	  // Il 40% del danno è elementale, diviso tra i suoi elementi; ogni parte è ridotta dalla resistenza delle armature a quell'elemento.
	  if (From) { enum { FU = 1, GE = 2, TU = 4, VE = 8, SA = 16, VU = 32 };
		const AGolaGameMode* GMe = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this)); const int32 Fl = GMe ? GMe->CurrentFloor : 0;
		uint32 M = GolaElementiDi(From, Fl);   // gli stessi elementi a cui il mostro resiste
		if (M) { int32 NE = 0; float Mul = 0.f;
			for (int32 e = 0; e < GOLA_NELEM; e++) if (M & (1u << e)) { float Rs = 0.f;   /* il protagonista non ha resistenze sue: lo proteggono solo armature e gemme */ for (const FGolaArmatura& Ar : Indossa) { Rs += Ar.Res[e]; for (const FGolaAccessorio& Gm : Ar.Slot) Rs += Gm.Res[e]; } if (ModoVuln & (1u << e)) Rs = -1.f;   /* Patto e Tradimento: un elemento ti ferisce di più */ Mul += Rs > 0.05f ? 0.25f : Rs < -0.05f ? 2.f : 1.f; NE++; }   /* stessa regola dei tuoi colpi: armature resistenti x0.25, vulnerabili x2, neutre x1 */
			Dmg = Dmg * 0.6f + Dmg * 0.4f * (Mul / NE);
			static const int32 StatoDi[GOLA_NELEM] = { 1, 2, 3, -1, 4, 5, -1, 0 }; for (int32 e = 0; e < GOLA_NELEM; e++) if ((M & (1u << e)) && StatoDi[e] >= 0) AccumulaStato(StatoDi[e], Atk.Damage * (e >= 4 && e <= 5 ? 0.6f : 1.1f));  } }   // gli elementi del colpo lasciano il loro stato; l'Erba avvelena (spore, spine); l'Acqua non lascia stati, fa solo male
	  const float Def = DifesaArmature() * FGolaPerks::MulDifesa(Pg, bPes); Dmg *= 100.f / (100.f + Def * 2.f); UsaAbilita(bPes ? EGolaAbilita::ArmaturaPesante : EGolaAbilita::ArmaturaLeggera, Atk.Damage / 8.f); if (FuriaT > 0.f) Dmg *= 0.5f;   // armature: la Difesa riduce il colpo
	  const uint32 Ab = AbilArmature(); if ((Ab & GolaAbil::Spine) && From) From->Hurt(Atk.Damage * 0.15f, this);   // spine: rimandi una parte del colpo
	  if ((Ab & GolaAbil::UltimoRespiro) && !bUltimoRespiroUsato && HP - Dmg <= 0.f) { bUltimoRespiroUsato = true; Dmg = FMath::Max(0.f, HP - 1.f); IFrames = 1.f; Say(TEXT("ULTIMO RESPIRO: l'amuleto si spezza e ti tiene in piedi.")); } }
	if (From && (From->Def.Fam == EGolaFam::Spirito || From->Def.Fam == EGolaFam::Demone || From->Def.Fam == EGolaFam::Errante)) AddVuoto(4.f);
	if (From) { const FString Nm = From->Def.Name.ToLower(); if (Nm.Contains(TEXT("ragn")) || Nm.Contains(TEXT("serp")) || Nm.Contains(TEXT("scorp")) || Nm.Contains(TEXT("melm")) || Nm.Contains(TEXT("vesp")) || Nm.Contains(TEXT("ratt")) || Nm.Contains(TEXT("fung")) || Nm.Contains(TEXT("succub"))) AccumulaStato(0, Atk.Damage * 1.3f);   // morsi, pungiglioni e spore avvelenano
		if (Nm.Contains(TEXT("succub")) || Nm == TEXT("matrona del velluto")) {   // le succubi: il bacio ruba la vita, il salto ti butta giù
			if (Atk.Kind == EGolaAtk::Imparabile) { From->HP = FMath::Min(From->MaxHP, From->HP + Dmg * 1.5f); Say(TEXT("Un bacio della succube: ti ruba il fiato e la vita.")); }
			else if (Atk.Kind == EGolaAtk::Carica) { bStaggered = true; StaggerT = 0.8f; }
			// le regine colpiscono col loro elemento (Morrigan, la Regina dai capelli neri, con tutti, uno a caso a ogni colpo):
			// Fuoco brucia, Gelo congela, Tuono paralizza, Vento butta via, Sacro accende la luccicanza, Vuoto la disperazione, Acqua toglie fiato e trascina, Erba avvelena
			const FString& Bn = From->BossName; int32 El = -1;   // indice dell'elemento (come in GolaGear)
			if (Bn.StartsWith(TEXT("Morrigan"))) El = FMath::RandRange(0, GOLA_NELEM - 1);
			else { static const TCHAR* Ch[GOLA_NELEM] = { TEXT("del Fuoco"), TEXT("del Gelo"), TEXT("del Tuono"), TEXT("del Vento"), TEXT("del Sacro"), TEXT("del Vuoto"), TEXT("dell'Acqua"), TEXT("dell'Erba") };
				for (int32 e = 0; e < GOLA_NELEM; e++) if (Bn.Contains(Ch[e])) { El = e; break; } }
			if (El >= 0) { const float Q = Atk.Damage * 0.5f;
				static const int32 StatoReg[GOLA_NELEM] = { 1, 2, 3, -1, 4, 5, -1, 0 };
				if (StatoReg[El] >= 0) AccumulaStato(StatoReg[El], Q);
				else if (El == 3) LaunchCharacter((GetActorLocation() - From->GetActorLocation()).GetSafeNormal2D() * 1400.f + FVector(0, 0, 450.f), true, true);
				else if (El == 6) { Stamina = FMath::Max(0.f, Stamina - 15.f); LaunchCharacter((From->GetActorLocation() - GetActorLocation()).GetSafeNormal2D() * 600.f, true, false); } } } }
	Dmg /= StatiMulDifesa();
	Dmg *= ModoMulSubito();   // modalità: Berserk e Corazza senti meno dolore, Furtiva sei fragile
	if (ModoAtt == 7 && From) { From->Hurt(Atk.Damage * 0.8f, this); Say(TEXT("Specchio: colpo rimandato")); }
	if (ModoAtt == 18 && Dmg > 0.f) { FineModalita(); }   // Sangue Rubato: finisce appena qualcuno ti ferisce   // Specchio: pari da solo e rimandi
	if (ModoAtt == 15 && !bModoRespiro && HP - Dmg <= 0.f) { bModoRespiro = true; Dmg = 0.f; HP = MaxHP * 0.5f; IFrames = 1.f; Say(TEXT("ULTIMO RESPIRO: ti rialzi con metà vita.")); }
	BarraMossa = FMath::Min(100.f, BarraMossa + Dmg * 0.6f); BarraModo = FMath::Min(100.f, BarraModo + Dmg * 0.4f);   // anche venire colpiti carica le barre
	HP -= Dmg; if (Dmg > 0.f) GolaVfx_Sangue(GetWorld(), GetActorLocation() + FVector(0, 0, 40), GetActorLocation() - FromLoc, FMath::Clamp(Dmg / FMath::Max(1.f, MaxHP) * 4.f, 0.2f, 1.f)); bAttacking = false; Kick(FMath::Clamp(Dmg * 0.6f, 6.f, 22.f), 0.22f); GolaSfx(this, TEXT("Colpo_Giocatore"), GetActorLocation(), 0.9f); Pops.Add({ GetActorLocation() + FVector(0, 0, 90), Dmg, (float)GetWorld()->GetTimeSeconds(), true });
	if ((Atk.Kind == EGolaAtk::Pesante || Atk.Kind == EGolaAtk::Carica) && ModoAtt != 0 && ModoAtt != 14 && !GolaCaricaPes && !(GolaColpoT > 0.f && GolaStileDi(this).Danno >= 1.45f)) { bStaggered = true; StaggerT = 0.5f; }   /* (28 nov) super armatura: caricando con spadone, ascia o mazza non ti interrompono */   // Berserk e Corazza Viva: non ti fermi
	if (HP <= 0) Die();
	return true;
}

void AGolaCharacter::Die() {
	if (bGodMode) { HP = FMath::Max(HP, MaxHP * 0.25f); return; }   // invincibile (menu di prova, collaudi): nessuna morte, nemmeno dai danni nel tempo (luce/ombra, veleno) che non passano da TakeHit
	if (HasPerk("seconda_vita") && !bSecondLifeUsed) { bSecondLifeUsed = true; HP = 1.f; IFrames = 1.5f; Say(TEXT("SECONDA VITA: qualcosa ti trattiene a 1 HP.")); return; }
	Lacer = FMath::Min(100.f, Lacer + 5.f); ApplyLacerCap(); DeathFx = 4.f;   // schermata "sei caduto" disegnata dal HUD
	extern bool GolaArenaAttiva();
    AGolaGameMode* MzMondo = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this));
    const bool bMzCaduto = MzMondo && MzMondo->CurrentFloor >= 1 && MzMondo->CurrentFloor <= 100 &&
        MzMondo->FinFase == 0 && !GolaArenaAttiva() && !FParse::Param(FCommandLine::Get(), TEXT("collaudo"));
    if (MzMondo) MzMondo->OnPlayerDied(this);
    HP = MaxHP * 0.6f; Stamina = MaxStamina; Vuoto = FMath::Max(0.f, Vuoto - 30.f);
	Sete = 100.f; AcquaBenedetta = FMath::Max(AcquaBenedetta, 1); bAttacking = false; bRolling = false; bStaggered = false; PlayerAnimLock = 0.f; PlayerAnimCur.Empty(); if (GetMesh()) GolaAnimRate(GetMesh(), 1.f);   // risvegliandoti non resti sdraiato con l'animazione di morte (bug segnalato) e non muori subito di nuovo di sete
    if (bMzCaduto && HP > 0.f && MzMondo->CurrentFloor == 0 && MzMondo->bArrivoVerificato)
    {
        UE_LOG(LogTemp, Display, TEXT("[RISVEGLIO] vita=%.1f massimo=%.1f monete=%d lacerazione=%.1f"), HP, MaxHP, Monete, Lacer);
        MzMondo->SaveGame(TEXT("Risveglio a Soglia"));
    }
}

// ---------------- Progression ----------------
// Il rito non deve cancellare gli aumenti permanenti maturati durante il piano.
static void GolaAvanzaVitaRito(AGolaCharacter* P, float Delta)
{
    AGolaGameMode* Mondo = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(P));
    if (Mondo && Mondo->RitoVitaSalvata > 0.f) Mondo->RitoVitaSalvata += Delta;
}
void AGolaCharacter::AddXP(int32 Amount) {
	XP += Amount;
	while (XP >= Level * 100) { XP -= Level * 100; Level++; FreePoints += 2; PerkPoints += 1; MaxHP += 6; GolaAvanzaVitaRito(this, 6.f); MaxStamina += 4; GolaSfx2D(this, TEXT("Livello"), 0.8f); Say(FString::Printf(TEXT("Livello %d! +2 punti attributo, +1 punto abilità (K)"), Level)); }
	ApplyLacerCap();
}
void AGolaCharacter::ApplyLacerCap() { const float Cap = MaxHP * (1.f - Lacer / 200.f); HP = FMath::Min(HP, Cap); }
int32 AGolaCharacter::LacerLevel() const { return Lacer >= 90 ? 5 : Lacer >= 70 ? 4 : Lacer >= 50 ? 3 : Lacer >= 30 ? 2 : Lacer >= 15 ? 1 : 0; }
FString AGolaCharacter::VuotoLevelName() const { return Vuoto >= 100 ? TEXT("Consumato") : Vuoto >= 75 ? TEXT("Erosione") : Vuoto >= 50 ? TEXT("Crepe") : Vuoto >= 25 ? TEXT("Sussurri") : TEXT("Lucido"); }
float AGolaCharacter::DamageMul() const { float M = 1.f; if (Vuoto >= 75) M *= HasPerk("voce_del_fondo") ? 1.5f : 1.25f; if (bAvatar) M *= 2.f; if (Cls == EGolaClass::Spadaccino && HasPerk("filo_vivo")) M *= 1.15f; return M; }
void AGolaCharacter::AddVuoto(float A) { if (A > 0.f) A = GolaBakunawa::Vuoto(this, A); if (A > 0 && HasPerk("mente_chiusa")) A *= 0.75f; const float Res = 1.f - 0.04f * StatSpirito - (LacerLevel() >= 4 ? 0.3f : 0.f); Vuoto = FMath::Clamp(Vuoto + A * FMath::Max(0.2f, Res), 0.f, 100.f); }
void AGolaCharacter::RestAtFire() { Sete = 100.f; bSecondLifeUsed = false; Vuoto = FMath::Max(0.f, Vuoto - 60.f); HP = MaxHP * (1.f - Lacer / 200.f); Stamina = MaxStamina; WeaponWHP = 100; Ammo = MaxAmmo; Say(TEXT("Il fuoco ti scalda. Il Vuoto si ritira.")); }
void AGolaCharacter::Say(const FString& S) { LastMsg = S; LastMsgT = 3.5f + S.Len() / 25.f; UE_LOG(LogTemp, Log, TEXT("[Gola] %s"), *S); }

// ---------------- Doni del Grigiore ----------------
void AGolaCharacter::Dono1() { // Passo Grigio (30%)
	if (ChordGate(1)) return;   // L1+R1 insieme = mossa speciale
	if (LacerLevel() < 2 || DonoCd1 > 0) return; DonoCd1 = 4.f; Lacer = FMath::Min(100.f, Lacer + 0.2f);
	const FVector Dir = MoveInput.IsNearlyZero() ? GetActorForwardVector() : FRotator(0, GetControlRotation().Yaw, 0).RotateVector(FVector(MoveInput.Y, MoveInput.X, 0)).GetSafeNormal();
	FHitResult H; const FVector S = GetActorLocation(), E = S + Dir * 500.f;
	FCollisionQueryParams Q; Q.AddIgnoredActor(this);
	const FVector Dest = GetWorld()->LineTraceSingleByChannel(H, S, E, ECC_WorldStatic, Q) ? H.Location - Dir * 50.f : E;
	if (auto* GMv = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GMv->SpawnVFX(TEXT("Ali_Ombra"), S - FVector(0, 0, 40), FRotator(0, GetActorRotation().Yaw - 90.f, 0), 0.8f, 1.1f, 0.6f);
	SetActorLocation(Dest, true); IFrames = 0.2f; Say(TEXT("Passo Grigio")); PlayerAnim(TEXT("Cast"), false, 0.3f); GolaSfx(this, TEXT("Magia"), GetActorLocation(), 0.7f, 1.3f);
}
void AGolaCharacter::Dono2() { // Mano di Cenere (50%)
	if (ChordGate(2)) return;
	if (LacerLevel() < 3 || DonoCd2 > 0) return; DonoCd2 = 9.f; Lacer = FMath::Min(100.f, Lacer + 0.5f);
	const float FamMul = (Familiar && Familiar->Kind == EFamiliarKind::Spettro) ? 2.f : 1.f;
	for (AGolaFoe* F : FoesInCone(320.f, 180.f)) { F->Stagger(1.0f); F->Hurt((20.f + Lacer * 0.6f) * FamMul, this); if (F->bDead) OnKilledFoe(F); }
	Say(TEXT("Mano di Cenere")); PlayerAnim(TEXT("CastAOE"), false, 0.8f); GolaSfx(this, TEXT("Esplosione"), GetActorLocation(), 0.9f, 0.9f); if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) { GM->AddGola(1.f, TEXT("Dono"));
		GM->SpawnVFX(TEXT("Mano_Gola"), GetActorLocation() + GetActorForwardVector() * 180.f - FVector(0, 0, 250), FRotator(0, GetActorRotation().Yaw - 90.f, 0), 0.9f, 1.15f, 0.8f);
		GM->SpawnVFX(TEXT("Tentacoli"), GetActorLocation() - FVector(0, 0, 90), FRotator::ZeroRotator, 0.3f, 1.2f, 0.7f, 90.f); }
}
void AGolaCharacter::Dono3() { // Ultima Forma (90%)
	if (ChordGate(3)) return;   // L3+R3 insieme = modalità
	if (LacerLevel() < 5 || DonoCd3 > 0 || bAvatar) return; DonoCd3 = 60.f; bAvatar = true; AvatarT = 10.f; Lacer = FMath::Min(100.f, Lacer + 2.f);
	Say(TEXT("ULTIMA FORMA")); PlayerAnim(TEXT("Command"), false, 1.0f); if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) { GM->AddGola(4.f, TEXT("Ultima Forma"));
		GM->SpawnVFX(TEXT("Cerchio_Runico"), GetActorLocation() - FVector(0, 0, 88), FRotator::ZeroRotator, 0.5f, 1.3f, 10.f, 25.f, this);
		GM->SpawnVFX(TEXT("Bocca_Vuoto"), GetActorLocation() - GetActorForwardVector() * 120.f + FVector(0, 0, 60), FRotator(0, GetActorRotation().Yaw - 90.f, 0), 0.2f, 1.0f, 1.2f); }
}

void AGolaCharacter::VuotoTick(float Dt) {
	if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) {
		if (GM->CurrentFloor > 0) {
			UndergroundTime += Dt; AddVuoto(Dt * (0.15f + 0.02f * GM->CurrentFloor));
			if (UndergroundTime >= 600.f) { UndergroundTime = 0; Lacer = FMath::Min(100.f, Lacer + 1.f); ApplyLacerCap(); }
		}
	}
	if (Vuoto >= 75) HP -= Dt * 0.8f;
	if (Vuoto >= 25) { WhisperT -= Dt; if (WhisperT <= 0) { WhisperT = FMath::FRandRange(12.f, 25.f); static const TCHAR* W[] = { TEXT("...torna su..."), TEXT("...chi sei?..."), TEXT("...il fondo ti chiama..."), TEXT("...non eri tu, quello..."), TEXT("...dimentica il tuo nome...") }; Say(W[FMath::RandRange(0, 4)]); } }
	if (bGodMode && Vuoto > 60.f) Vuoto = 60.f;   // nei collaudi in godmode il Vuoto non ti fa crollare
	if (Vuoto >= 100) { Say(TEXT("Consumato. Crolli.")); if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GM->OnPlayerDied(this); Vuoto = 40; }
	if (HP <= 0) Die();
}

bool GolaVistaAttiva();   /* GolaHUD.cpp: menu PERSONAGGIO aperto */
/* (29 nov) OCCLUSIONE DELLA CAMERA: pilastri, casse e pali tra la camera e il giocatore spariscono finche coprono (nelle Cripte
   si vedeva solo pietra per secondi interi). Solo oggetti piccoli e medi (raggio < 9 m): muri e pavimenti restano. */
static TSet<TWeakObjectPtr<UPrimitiveComponent>> GolaOcclNascosti;
static void GolaCameraOcclusione(AGolaCharacter* P) {
	if (!P || !P->Cam || P->bFirstPerson) return;
	const FVector Da = P->Cam->GetComponentLocation(), A = P->GetActorLocation() + FVector(0, 0, 40.f);
	TArray<FHitResult> Hits; FCollisionQueryParams Q(SCENE_QUERY_STAT(GolaOccl), false, P); FCollisionObjectQueryParams Oq; Oq.AddObjectTypesToQuery(ECC_WorldStatic); Oq.AddObjectTypesToQuery(ECC_WorldDynamic);
	TSet<UPrimitiveComponent*> Ora;
	if (P->GetWorld()->SweepMultiByObjectType(Hits, Da, A, FQuat::Identity, Oq, FCollisionShape::MakeSphere(18.f), Q))
		for (const FHitResult& H : Hits) { UPrimitiveComponent* C = H.GetComponent(); if (!C || Cast<AGolaFoe>(H.GetActor()) || C->Bounds.SphereRadius > 1600.f) continue;   /* (1 dic) 16 m: i massi grandi della Pietra coprivano mezzo schermo */ Ora.Add(C); }
	{ TArray<FOverlapResult> Ov; if (P->GetWorld()->OverlapMultiByObjectType(Ov, Da, FQuat::Identity, Oq, FCollisionShape::MakeSphere(30.f), Q)) for (const FOverlapResult& O : Ov) { UPrimitiveComponent* C = O.GetComponent(); if (C && !Cast<AGolaFoe>(O.GetActor()) && C->Bounds.SphereRadius < 2000.f) Ora.Add(C); } }   /* camera dentro un blocco: la scansione partiva gia dentro e non lo vedeva */
	{ TArray<FOverlapResult> OvP; FCollisionObjectQueryParams OqP; OqP.AddObjectTypesToQuery(ECC_Pawn); if (P->GetWorld()->OverlapMultiByObjectType(OvP, Da, FQuat::Identity, OqP, FCollisionShape::MakeSphere(70.f), Q)) for (const FOverlapResult& O : OvP) if (AGolaFoe* MzF = Cast<AGolaFoe>(O.GetActor())) if (!MzF->bDead && MzF != P->LockTarget.Get()) { TArray<UPrimitiveComponent*> MzCs; MzF->GetComponents<UPrimitiveComponent>(MzCs); for (UPrimitiveComponent* MzC : MzCs) if (MzC && (MzC->IsA<USkeletalMeshComponent>() || MzC->IsA<UStaticMeshComponent>())) Ora.Add(MzC); } }   /* (1 dic) camera DENTRO un mostro gigante (non il bersaglio): lo si nasconde finche ne esce */
	{ TArray<FHitResult> HitsP; FCollisionObjectQueryParams OqP2; OqP2.AddObjectTypesToQuery(ECC_Pawn); if (P->GetWorld()->SweepMultiByObjectType(HitsP, Da, A + (Da - A).GetSafeNormal() * 60.f, FQuat::Identity, OqP2, FCollisionShape::MakeSphere(12.f), Q)) for (const FHitResult& Hp : HitsP) if (AGolaFoe* MzF2 = Cast<AGolaFoe>(Hp.GetActor())) if (!MzF2->bDead && MzF2 != P->LockTarget.Get() && FVector::Dist(MzF2->GetActorLocation(), A) > 150.f) { TArray<UPrimitiveComponent*> MzCs2; MzF2->GetComponents<UPrimitiveComponent>(MzCs2); for (UPrimitiveComponent* MzC2 : MzCs2) if (MzC2 && (MzC2->IsA<USkeletalMeshComponent>() || MzC2->IsA<UStaticMeshComponent>())) Ora.Add(MzC2); } }   /* (1 dic) mostri grossi sulla linea camera-giocatore (manichini al 65, Feto di Pietra all 85): nascosti finche coprono; il bersaglio e chi ti e addosso restano */
	for (auto It = GolaOcclNascosti.CreateIterator(); It; ++It) { UPrimitiveComponent* C = It->Get(); if (!C) { It.RemoveCurrent(); continue; } if (!Ora.Contains(C)) { C->SetVisibility(true); It.RemoveCurrent(); } }
	for (UPrimitiveComponent* C : Ora) if (C->IsVisible() && !GolaOcclNascosti.Contains(C)) { C->SetVisibility(false); GolaOcclNascosti.Add(C); }
}
void AGolaCharacter::Tick(float Dt) {
#if !UE_BUILD_SHIPPING
	static const bool bProvaAtelier = FParse::Param(FCommandLine::Get(), TEXT("provaatelier"));
	if (bProvaAtelier) { extern void GolaProvaAtelier(AGolaCharacter*, float); GolaProvaAtelier(this, Dt); }
#endif
	 GOLA_PROF("Personaggio"); GolaCameraOcclusione(this); { extern void GolaArenaTick(AGolaCharacter*, float); GolaArenaTick(this, Dt); extern void GolaMusicaTick(AGolaCharacter*, float); GolaMusicaTick(this, Dt); extern void GolaMagiaTick(AGolaCharacter*, float); GolaMagiaTick(this, Dt); }   /* (27 nov) arena dei padroni (GolaArena.cpp) */ { extern void GolaOsservatoreTick(UWorld*, APlayerController*, float); static float MzOssT = 0.f; MzOssT += Dt; GolaOsservatoreTick(GetWorld(), Cast<APlayerController>(GetController()), MzOssT); }   /* (20 nov) scatti e popping: Saved/osservatore.txt */
	Super::Tick(Dt);
#if !UE_BUILD_SHIPPING
	static const bool bMzProvaDiscesa = FParse::Param(FCommandLine::Get(), TEXT("provadiscesa"));
	if (bMzProvaDiscesa)
	{
		extern void GolaTracciaDiscesa(AGolaCharacter*, float);
		GolaTracciaDiscesa(this, Dt);
	}
#endif
	UpdatePlayerAnim(Dt); AuraTick(Dt); AdeguaStileAllArma(); GolaArmaVfxTick(this, Dt); StatiTick(Dt); GolaEbbrezzaTick(this);
	GolaFameTick(this, Dt);   /* (19 nov) la Fame si spegne se non attacchi */
	if (GolaPicchiata) { GolaPicchiataT -= Dt;   /* PICCHIATA: all'atterraggio colpisce tutto attorno */
		if (!GetCharacterMovement()->IsFalling() || GolaPicchiataT <= 0.f) { GolaPicchiata = false;
			if (GolaPicchiataT > 0.f) { const float Bp = Weapon.Attack * (1.f + 0.08f * (WeaponLevel - 1)) * (1.f + 0.03f * StatForza);
				if (auto* GMp = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GMp->SpawnVFX(TEXT("Onda_Urto"), GetActorLocation() - FVector(0, 0, 85), FRotator::ZeroRotator, 0.3f, 3.0f, 0.4f);
				Kick(16.f, 0.25f); int32 Np = 0;
				for (AGolaFoe* F : FoesInCone(330.f, 180.f)) { DealDamage(F, Bp * 1.9f, false); if (!F->bDead) { GolaPosturaColpo(F, 18.f, this); if (!F->bBoss && !F->bMini) F->Stagger(0.6f); } Np++; }
				if (Np > 0) GolaFameAggiungi(3.f); } } }
	if (FuriaT > 0.f) FuriaT -= Dt; if (OlioT > 0.f) { OlioT -= Dt; if (OlioT <= 0.f) Say(TEXT("L'olio sull'arma si è asciugato.")); } if (CoteT > 0.f) CoteT -= Dt;
	if (HasPerk("arma_viva")) { ArmaVivaT += Dt; if (ArmaVivaT >= 10.f) { ArmaVivaT = 0.f; if (FGolaArma* Av = ArmaInMano()) Av->WHP = FMath::Min(Av->WHPMax, Av->WHP + 1.f); } }   // arma viva: si ricuce da sola
	if ((AbilArmature() & GolaAbil::Rigenerazione) && HP > 0.f && HP < MaxHP) HP = FMath::Min(MaxHP, HP + 0.6f * Dt);   // rigenerazione da armatura o arma
	if (LastMsgT > 0.f) { LastMsgT -= Dt; if (LastMsgT <= 0.f) LastMsg.Empty(); }
	if (UIState == 3 && !GolaVistaAttiva()) {   // al chiuso la camera sbatteva sul muro dietro e il cappello copriva mezza stanza: si alza e guarda sopra la testa
		bool bChiuso = false; if (const AGolaGameMode* Gi = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) bChiuso = Gi->InInterior();
		/* (28 nov) INQUADRATURA DA DUELLO alla Wukong: con un nemico agganciato vicino la camera si avvicina e si abbassa, il protagonista sta a sinistra e il nemico a destra (prima: lontana, alta, il protagonista scuro dentro la sagoma del padrone). gola.CamDuello 0 per spegnerla. */
		static int32 GCamDuello = 1; static FAutoConsoleVariableRef CVarCamD(TEXT("gola.CamDuello"), GCamDuello, TEXT("Camera piu vicina e di lato col bersaglio agganciato"));
		static float GDuelloK = 0.f; const bool bDuello = GCamDuello && !bChiuso && !bMounted && LockTarget.IsValid() && !LockTarget->bDead && FVector::Dist2D(LockTarget->GetActorLocation(), GetActorLocation()) < 1600.f;
		GDuelloK = FMath::FInterpTo(GDuelloK, bDuello ? 1.f : 0.f, Dt, 3.f);
		{ /* (28 nov) LUCE DI RIEMPIMENTO sulla camera nei piani: il protagonista vestito di scuro spariva contro le pareti delle cripte. Debole, senza ombre. gola.LuceEroe 0 per spegnerla. */
		  static float GLuceEroe = 1.f; static FAutoConsoleVariableRef CVarLE(TEXT("gola.LuceEroe"), GLuceEroe, TEXT("Forza della luce di riempimento sul protagonista nei piani (0 = spenta)"));
		  static TWeakObjectPtr<UPointLightComponent> GLe; const AGolaGameMode* Gle = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this)); const bool bLeOn = GLuceEroe > 0.f && Gle && Gle->CurrentFloor > 0 && !bChiuso;
		  if (bLeOn && !GLe.IsValid() && Cam) { UPointLightComponent* L = NewObject<UPointLightComponent>(this); L->SetupAttachment(Boom); L->SetRelativeLocation(FVector(-150.f, 20.f, 70.f)); L->SetCastShadows(false); L->SetIntensityUnits(ELightUnits::Candelas);
			L->SetAttenuationRadius(420.f); L->SetLightColor(FLinearColor(1.f, 0.9f, 0.78f)); L->SetSourceRadius(40.f); L->bAffectsWorld = true; L->RegisterComponent(); GLe = L; }
		  if (UPointLightComponent* L = GLe.Get()) { L->SetVisibility(bLeOn); if (bLeOn) L->SetIntensity(18.f * GLuceEroe * (1.f + 0.6f * GDuelloK)); } }
		{ /* (28 nov) NIENTE OGGETTI TRA CAMERA E PROTAGONISTA: statue, colonne e arredi piccoli che coprono la visuale spariscono finché coprono (i muri li gestisce gia il braccio della camera). gola.Copertura 0 per spegnere. */
		  static int32 GCopertura = 1; static FAutoConsoleVariableRef CVarCop(TEXT("gola.Copertura"), GCopertura, TEXT("Nasconde gli oggetti piccoli fra camera e protagonista"));
		  static TMap<TWeakObjectPtr<UPrimitiveComponent>, float> GCop; const float MzOra = GetWorld()->GetTimeSeconds();
		  if (GCopertura && Cam && !bFirstPerson) { TArray<FHitResult> MzHs; FCollisionQueryParams Qp(SCENE_QUERY_STAT(GolaCopertura), false, this); if (LockTarget.IsValid()) Qp.AddIgnoredActor(LockTarget.Get());
			const FVector A0 = Cam->GetComponentLocation(); const FVector A1 = GetActorLocation() + FVector(0, 0, 40.f);
			GetWorld()->SweepMultiByObjectType(MzHs, A0, A1, FQuat::Identity, FCollisionObjectQueryParams(FCollisionObjectQueryParams::AllObjects), FCollisionShape::MakeSphere(30.f), Qp);
			for (const FHitResult& Hh : MzHs) { UPrimitiveComponent* Pc = Hh.GetComponent(); if (!Pc || Pc->Bounds.SphereRadius > 800.f || Cast<APawn>(Hh.GetActor()) || Cast<UInstancedStaticMeshComponent>(Pc)) continue; if (!GCop.Contains(Pc) && !Pc->IsVisible()) continue; GCop.FindOrAdd(Pc) = MzOra + 0.35f; Pc->SetVisibility(false); } }
		  for (auto It = GCop.CreateIterator(); It; ++It) if (!GCopertura || MzOra > It->Value) { if (UPrimitiveComponent* Pc = It->Key.Get()) Pc->SetVisibility(true); It.RemoveCurrent(); } }
		const float MzTaglia = (LockTarget.IsValid() && !LockTarget->bDead) ? FMath::Clamp(FMath::Max(LockTarget->GetSimpleCollisionRadius() / 80.f, LockTarget->GetSimpleCollisionHalfHeight() / 160.f), 1.f, 3.4f) : 1.f;   /* (28 nov) coi padroni enormi la camera da duello si allontana e sale: Gashadokuro riempiva lo schermo */
		const FVector Base = bChiuso ? FVector(0, 115, 210) : FMath::Lerp(FVector(0, 60, 70), FVector(0, 95, 40 + 70.f * (MzTaglia - 1.f)), GDuelloK); if (!bMounted) Boom->TargetArmLength = FMath::FInterpTo(Boom->TargetArmLength, bChiuso ? 470.f : FMath::Lerp(420.f, 320.f * MzTaglia, GDuelloK), Dt, 4.f);   // al chiuso più di lato e più lontana: il cappello copriva ancora il centro in basso (richiesta 2 di Brendon, 8 nov)
		if (ShakeT > 0.f) { ShakeT -= Dt; const float K = ShakeAmp * FGolaOpt::Get().Scossa * FMath::Max(0.f, ShakeT / ShakeDur); Boom->SocketOffset = Base + FVector(0, FMath::FRandRange(-K, K), FMath::FRandRange(-K, K)); } else Boom->SocketOffset = Base; }
	if (MeleeHoldT >= 0.f && (Cls == EGolaClass::Spadaccino || Cls == EGolaClass::Scudiero)) { MeleeHoldT += Dt; if (MeleeHoldT > 0.25f && MeleeHoldT - Dt <= 0.25f) GolaSfx(this, TEXT("Blocco"), GetActorLocation(), 0.35f, 1.6f); if (MeleeHoldT >= 0.7f) ChargedSpin(); }
	if (LockTarget.IsValid()) { AGolaFoe* LT = LockTarget.Get(); if (LT->bDead || FVector::Dist(LT->GetActorLocation(), GetActorLocation()) > ((LT->bBoss || LT->bMini) ? 5000.f : 2200.f)) LockTarget = nullptr;
		else if (APlayerController* LPC = Cast<APlayerController>(GetController())) { const FRotator Want = (LT->GetActorLocation() - GetActorLocation()).Rotation(); FRotator Cur = LPC->GetControlRotation(); Cur.Yaw = FMath::RInterpTo(FRotator(0, Cur.Yaw, 0), FRotator(0, Want.Yaw, 0), Dt, 8.f).Yaw; { float Pc = FRotator::NormalizeAxis(Cur.Pitch); Pc = FMath::FInterpTo(Pc, FMath::Clamp(Want.Pitch * 0.5f - 6.f, -18.f, 8.f), Dt, 3.f); Cur.Pitch = Pc; }   /* (28 nov) camera bassa sul duello: guarda il nemico quasi orizzontale */ LPC->SetControlRotation(Cur); } }
	if (TestStep >= 0) TestTick(Dt);
	if (PartitaT >= 0.f) PartitaTick(Dt);
	if (PhotoStep >= 0) PhotoTick(Dt);
	if (UIState == 0 || UIState == 1) { if (APlayerController* PC = Cast<APlayerController>(GetController())) PC->SetControlRotation(FRotator(-24.f, 90.f + 28.f * FMath::Sin(GetWorld()->GetTimeSeconds() * 0.05f), 0)); return; }
	if (UIState != 3) return;
	PlayT += Dt; DeathFx = FMath::Max(0.f, DeathFx - Dt);
	{ // REGISTRAZIONE della partita del giocatore (GIOCA.bat passa -registra): un fotogramma ogni 2 s in Saved/Video, così Claude rivede i difetti
	  static const bool bReg = FParse::Param(FCommandLine::Get(), TEXT("registra")); static float RegT = 0.f; static int32 RegN = 0;
	  if (bReg && UIState == 3 && RegN < 1500) { RegT -= Dt; if (RegT <= 0.f) { RegT = 2.f; FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Registrazioni") / FString::Printf(TEXT("gioco_%04d.png"), RegN++), true, false); } } }
	// la camera non deve mai finire dentro il corpo: se si avvicina troppo (muro alle spalle) il corpo sparisce invece di riempire lo schermo
	if (!bFirstPerson && Cam) { const bool bTooClose = !bCreatorOpen && FVector::Dist(Cam->GetComponentLocation(), GetActorLocation() + FVector(0, 0, 50)) < 75.f; if (bTooClose != bBodyHidden) SetBodyHidden(bTooClose); }
	{ const float Spd = GetVelocity().Size2D(); if (Spd > 60.f && GetCharacterMovement()->IsMovingOnGround()) { StepT -= Dt; if (StepT <= 0.f) { StepT = bMounted ? 0.24f : FMath::Clamp(180.f / Spd, 0.28f, 0.6f); GolaSfx(this, TEXT("Passo"), GetActorLocation() - FVector(0, 0, 80), bMounted ? 0.5f : 0.3f, bMounted ? 0.7f : 1.f, 0.15f); } } else StepT = 0.f; }
	AttackCd = FMath::Max(0.f, AttackCd - Dt); IFrames = FMath::Max(0.f, IFrames - Dt);
	{ const float CdMul = HasPerk("abbraccio_grigio") ? 1.33f : 1.f; DonoCd1 = FMath::Max(0.f, DonoCd1 - Dt * CdMul); DonoCd2 = FMath::Max(0.f, DonoCd2 - Dt * CdMul); DonoCd3 = FMath::Max(0.f, DonoCd3 - Dt * CdMul); }
	if (bAttacking) { AttackT += Dt; if (AttackT > 0.5f) bAttacking = false; }
	{ /* (28 nov) SCENDI DALLA TESTA: dopo un balzo del padrone il protagonista restava in bilico sulla capsula del mostro, "in caduta" ferma, finché la sentinella non lo riportava giù (6 s, camera in alto, lui invisibile). Ora scivola subito di lato. */
	  static float MzSopraT = 0.f; UCharacterMovementComponent* MzCm = GetCharacterMovement();
	  if (MzCm && MzCm->IsFalling()) { MzSopraT += Dt;   /* (28 nov) senza condizione sulla velocita: in cima rimbalzava */
		if (MzSopraT > 0.3f) { for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) { AGolaFoe* Mf = *It; if (Mf->bDead) continue; const float Rr = Mf->GetSimpleCollisionRadius() + GetSimpleCollisionRadius();
			FVector Dd = GetActorLocation() - Mf->GetActorLocation(); if (Dd.Z <= Mf->GetSimpleCollisionHalfHeight() * 0.5f || Dd.Size2D() > Rr + 30.f) continue;
			Dd.Z = 0.f; Dd = Dd.IsNearlyZero() ? -GetActorForwardVector() : Dd.GetSafeNormal(); const FVector MzDest = Mf->GetActorLocation() + Dd * (Rr + 40.f) + FVector(0, 0, GetActorLocation().Z - Mf->GetActorLocation().Z);
			FHitResult MzH; SetActorLocation(MzDest, true, &MzH, ETeleportType::TeleportPhysics); MzCm->Velocity = Dd * 300.f + FVector(0, 0, -200.f); MzSopraT = 0.f;
			UE_LOG(LogTemp, Warning, TEXT("[COLPO] scivolato giu da %s"), *Mf->GetName()); break; } } }
	  else MzSopraT = 0.f; }
	{ /* (29 nov) GUARDIA del tempo del personaggio: rallentatore e fermo all impatto cambiano CustomTimeDilation; se resta alterato (timer saltato) tutto il personaggio va a 4x o si blocca. Lo si rimette a 1 e lo si scrive nel registro. */
	  static double GolaDilVisto = 0.0; const float MzGd = UGameplayStatics::GetGlobalTimeDilation(this); const bool MzStrano = !GolaRallentatore && !FMath::IsNearlyEqual(CustomTimeDilation, 1.f, 0.01f) && (MzGd >= 0.99f || CustomTimeDilation < 0.5f);
	  if (!MzStrano) GolaDilVisto = 0.0; else { const double MzOra = FPlatformTime::Seconds(); if (GolaDilVisto <= 0.0) GolaDilVisto = MzOra; else if (MzOra - GolaDilVisto > 0.6) { UE_LOG(LogTemp, Warning, TEXT("[DIL] tempo del personaggio rimesso a 1 (era %.2f, mondo %.2f)"), CustomTimeDilation, MzGd); CustomTimeDilation = 1.f; GolaDilVisto = 0.0; } } }
	if (GolaCaricaTick(this, Dt)) { GolaPesanteNext = true; AttackPressed(); GolaPesanteNext = false; }   /* carica al massimo: parte da sola */
	{ GolaColpoTick(this, Dt);   /* (27 nov) colpo a tempo: carica -> colpo -> recupero con la coda */
	  if (GolaColpoT > 0.f) { if (bStaggered || HP <= 0.f) GolaColpoAnnulla(); else { GolaColpoT -= Dt; if (GolaColpoT <= 0.f) { GolaColpoT = -1.f; bAttacking = true; GolaInColpo = true; DoSwing(); GolaInColpo = false; GolaDopoColpoT = GRecuperoAtk * GolaStileDi(this).Recupero; } } }
	  else if (GolaDopoColpoT > 0.f) { GolaDopoColpoT -= Dt; if (GolaDopoColpoT <= 0.f && (GolaCodaL || GolaCodaP) && !bRolling && !bStaggered) { const bool bMzP = GolaCodaP; GolaCodaL = GolaCodaP = false; GolaPesanteNext = bMzP; AttackPressed(); GolaPesanteNext = false; } } }
	GolaRollCoda = FMath::Max(0.f, GolaRollCoda - Dt); GolaAtkCoda = FMath::Max(0.f, GolaAtkCoda - Dt);
	if (bRolling) { RollT -= Dt; UCharacterMovementComponent* RCm = GetCharacterMovement();
		const float U = FMath::Clamp(1.f - RollT / FMath::Max(0.05f, GolaRollDur), 0.f, 1.f);
		{ const float MzCurva = GolaRollDist / (GolaRollDur * 0.75f) * (1.f - 0.75f * U * U); const float MzResto = FMath::Max(0.f, GolaRollDist - FVector::Dist2D(GetActorLocation(), GolaRollStart));
		  RCm->MaxWalkSpeed = FMath::Clamp(FMath::Max(MzCurva * 0.6f, MzResto / FMath::Max(RollT, Dt)), 0.f, GolaRollDist / GolaRollDur * 2.2f);
		  /* (29 nov) capriola INDIPENDENTE dagli fps: in ogni istante si sa dove dovresti essere (curva che rallenta alla fine) e la velocita porta esattamente li.
		     Prima con pochi fps restava a un terzo della strada (33-80 cm su 240, "dura un millisecondo"). */
		  const float MzMeta = GolaRollDist * (1.f - (1.f - U) * (1.f - U)); const float MzFatto = FVector::Dist2D(GetActorLocation(), GolaRollStart);
		  const float MzVel = FMath::Clamp((MzMeta - MzFatto) / FMath::Max(Dt, 0.004f), 0.f, 3500.f);
		  RCm->Velocity.X = GolaRollDir.X * MzVel; RCm->Velocity.Y = GolaRollDir.Y * MzVel; RCm->MaxWalkSpeed = FMath::Max(RCm->MaxWalkSpeed, MzVel + 50.f); }
		AddMovementInput(GolaRollDir, 1.f);
		if (RollT <= 0) { bRolling = false; LastRollEnd = GetWorld()->GetTimeSeconds(); RCm->MaxAcceleration = GolaRollAccBase; RCm->bOrientRotationToMovement = !bFirstPerson;
			RCm->MaxWalkSpeed = GolaRollVelBase > 0.f ? GolaRollVelBase : 520.f; GolaRollVelBase = 0.f;
			if (MoveInput.IsNearlyZero()) RCm->Velocity *= 0.25f;   /* senza direzione ti fermi pulito, niente pattinata */
			if (GolaAtkCoda > 0.f) { GolaAtkCoda = 0.f; GolaPesanteNext = GolaCodaPesante; AttackPressed(); GolaCodaPesante = false; }
			else if (GolaRollCoda > 0.f) { GolaRollCoda = 0.f; RollPressed(); } } }
	PerfectDodgeCd = FMath::Max(0.f, PerfectDodgeCd - Dt);
	if (bStaggered) { StaggerT -= Dt; if (StaggerT <= 0) bStaggered = false; }
	if (bAvatar) { AvatarT -= Dt; if (AvatarT <= 0) bAvatar = false; }
	if (ReloadT > 0) { ReloadT -= Dt; if (ReloadT <= 0) Ammo = MaxAmmo; }
	ModoTick(Dt);
	if (bBowCharging) BowCharge += Dt;
	if (Cls == EGolaClass::Arciere && Cam) { static float MzFovBase = -1.f; if (MzFovBase < 0.f) MzFovBase = Cam->FieldOfView;   /* (27 nov) tendendo l arco la camera stringe: si mira */
		const float MzFv = bBowCharging ? MzFovBase - 24.f * FMath::Clamp(BowCharge / 1.5f, 0.f, 1.f) : MzFovBase; if (!FMath::IsNearlyEqual(Cam->FieldOfView, MzFv, 0.05f)) Cam->SetFieldOfView(FMath::FInterpTo(Cam->FieldOfView, MzFv, Dt, 8.f)); }
	const float Regen = (bBlocking ? 6.f : 18.f) * (Vuoto >= 50 ? 0.6f : 1.f) * (1.f + 0.03f * StatStamina) * (HasPerk("fiato_lungo") ? 1.3f : 1.f);
	Stamina = FMath::Min(MaxStamina, Stamina + Regen * Dt);
	{ // (13 nov) CORSA: tieni premuto Ctrl, oppure tieni premuto Spazio / B dopo la schivata. Consuma stamina; a secco ti fermi finché non riprendi fiato.
	  static bool bStanco = false; APlayerController* CPc = Cast<APlayerController>(GetController()); UCharacterMovementComponent* CCm = GetCharacterMovement();
	  const bool bTasto = CPc && (CPc->IsInputKeyDown(EKeys::LeftControl) || CPc->IsInputKeyDown(EKeys::RightControl) || CPc->IsInputKeyDown(EKeys::SpaceBar) || CPc->IsInputKeyDown(EKeys::Gamepad_RightShoulder));   /* (29 nov) corsa su R1 come la Ninja Run di Revengeance */
	  if (Stamina <= 1.f) bStanco = true; else if (Stamina >= 30.f) bStanco = false;
	  const bool bVuole = bTasto && !bStanco && MoveInput.Size() > 0.4f && !bBlocking && !bMounted && !bAttacking && !bStaggered && HP > 0.f && CCm->IsMovingOnGround();
	  if (bRolling) { /* la capriola decide da sé; la corsa riprende appena finisce, se tieni ancora premuto */ }
	  else if (bVuole && !GolaCorsa) { GolaCorsa = true; GolaCorsaVelBase = CCm->MaxWalkSpeed; CCm->MaxWalkSpeed = GolaCorsaVelBase * 1.55f; }
	  else if (!bVuole && GolaCorsa) { GolaCorsa = false; if (GolaCorsaVelBase > 0.f) CCm->MaxWalkSpeed = GolaCorsaVelBase; GolaCorsaVelBase = 0.f; if (bStanco) Say(TEXT("Senza fiato.")); }
	  if (GolaCorsa && !bRolling) { Stamina = FMath::Max(0.f, Stamina - (Regen + 15.f) * Dt); if (GolaCorsaVelBase > 0.f && CCm->MaxWalkSpeed < GolaCorsaVelBase * 1.5f) CCm->MaxWalkSpeed = GolaCorsaVelBase * 1.55f; } }
	{ FHitResult H; FCollisionQueryParams Q; Q.AddIgnoredActor(this); if (GetWorld()->LineTraceSingleByChannel(H, GetActorLocation(), GetActorLocation() - FVector(0,0,160), ECC_WorldStatic, Q) && H.GetActor() && H.GetActor()->Tags.Contains("colata_gelo")) { Stamina = FMath::Max(0.f, Stamina - 14.f * Dt); if (FMath::Fmod(GetWorld()->GetTimeSeconds(), 3.f) < Dt) Say(TEXT("Il fuoco freddo ti svuota la stamina.")); } }
	UpdateGrab(Dt); VuotoTick(Dt); SeteTick(Dt);
	if (bMounted) { TrampleCd -= Dt; if (TrampleCd <= 0 && GetVelocity().Size() > 700.f) for (AGolaFoe* F : FoesInCone(220.f, 50.f)) { const float TM = MountKind == 2 ? 1.8f : MountKind == 1 ? 0.6f : 1.f; F->Stagger(1.2f * TM); F->Hurt((25.f + Level * 2.f) * TM, this); F->LaunchCharacter(GetVelocity().GetSafeNormal() * 900.f * TM + FVector(0,0,300), true, true); TrampleCd = 0.6f; if (F->bDead) OnKilledFoe(F); } }
}

// ---------------- SETE / ACQUA BENEDETTA ----------------
void AGolaCharacter::SeteTick(float Dt) {
	AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this)); if (!GM || GM->CurrentFloor <= 0) return;
	// ~4 minuti per svuotarsi al piano 1, più in fretta scendendo; la Caldera Bianca (31-40) secca il doppio
	float Drain = (100.f / 420.f) * (1.f + GM->CurrentFloor * 0.02f) * ((GM->CurrentFloor >= 31 && GM->CurrentFloor <= 40) ? 2.f : 1.f);
	if (HasPerk("gola_di_pietra")) Drain *= 0.65f;
	if (bMounted) Drain *= 1.4f;
	const float Prev = Sete; Sete = FMath::Max(0.f, Sete - Drain * Dt);
	if (Prev > 25.f && Sete <= 25.f) Say(TEXT("Hai la gola secca. Bevi (J) prima che sia tardi."));
	if (Prev > 8.f && Sete <= 8.f) Say(TEXT("La sete sta per finire: tra poco perderai vita."));
	if (bGodMode) Sete = FMath::Max(Sete, 30.f);   // nei collaudi invulnerabili non si muore di sete (il giro dei biomi moriva al piano 17)
	if (Sete <= 0.f) { HP -= Dt * 1.5f; Stamina = FMath::Min(Stamina, MaxStamina * 0.5f); if (FMath::Fmod(GetWorld()->GetTimeSeconds(), 4.f) < Dt) { Say(AcquaBenedetta > 0 ? TEXT("STAI MORENDO DI SETE: premi J per bere!") : TEXT("STAI MORENDO DI SETE: torna a Soglia o cerca una fonte!")); Kick(4.f, 0.15f); } }
}
void AGolaCharacter::Drink() {
	if (AcquaBenedetta <= 0) { Say(TEXT("Nessuna Acqua benedetta. Cerca fonti, casse o l'erborista.")); return; }
	AcquaBenedetta--; Sete = FMath::Min(100.f, Sete + 60.f); if (auto* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) GM->AddGola(-0.5f, TEXT("acqua benedetta"));
	if (HasPerk("acqua_viva")) { HP = FMath::Min(MaxHP * (1.f - Lacer / 200.f), HP + 20.f); AddVuoto(-10.f); Say(TEXT("Acqua benedetta: Sete +60, Vita +20, Vuoto -10")); }
	else Say(TEXT("Bevi l'acqua benedetta: la sete passa. Sete +60"));
}

// ---------------- ALBERI DELLE ABILITÀ ----------------
int32 AGolaCharacter::AttrValue(const FString& A) const { return A == "Vita" ? StatVita : A == "Stamina" ? StatStamina : A == "Forza" ? StatForza : A == "Destrezza" ? StatDestrezza : StatSpirito; }
EGolaTree AGolaCharacter::CurrentTree() const { return FGolaSkillDB::TreeByIdx(SkillTreeIdx); }
TArray<FGolaPerk> AGolaCharacter::TreePerks(EGolaTree T) const { TArray<FGolaPerk> R; for (const FGolaPerk& K : FGolaSkillDB::All()) if (K.Tree == T) R.Add(K); return R; }
bool AGolaCharacter::CanBuyPerk(const FString& Id, FString& Why) const {
	const FGolaPerk* K = FGolaSkillDB::Find(Id); if (!K) { Why = TEXT("?"); return false; }
	if (Perks.Contains(Id)) { Why = TEXT("già preso"); return false; }
	// niente classi: chi scende nella Gola impara quello che vuole (tutti gli alberi aperti)
	const FString Attr = FGolaSkillDB::TreeAttr(K->Tree); const int32 Need = FGolaSkillDB::TierReq(K->Tier);
	if (AttrValue(Attr) < Need) { Why = FString::Printf(TEXT("%s %d/%d"), *FGolaSkillDB::AttrNome(K->Tree), AttrValue(Attr), Need); return false; }
	if (!K->Req.IsEmpty() && !Perks.Contains(K->Req)) { const FGolaPerk* Pa = FGolaSkillDB::Find(K->Req); Why = FString::Printf(TEXT("serve %s"), Pa ? *Pa->Name : *K->Req); return false; }   // la linea dell'albero: prima il perk genitore
	if (PerkPoints < K->Cost) { Why = FString::Printf(TEXT("%d punti abilità"), K->Cost); return false; }
	Why = TEXT("acquistabile"); return true;
}
bool AGolaCharacter::BuyPerk(const FString& Id) {
	FString Why; if (!CanBuyPerk(Id, Why)) { Say(FString::Printf(TEXT("Non puoi: %s"), *Why)); return false; }
	const FGolaPerk* K = FGolaSkillDB::Find(Id); PerkPoints -= K->Cost; Perks.Add(Id);
	if (Id == "tamburo_largo") { MaxAmmo += 2; Ammo = MaxAmmo; }
	Say(FString::Printf(TEXT("Perk: %s — %s"), *K->Name, *K->Desc)); return true;
}
void AGolaCharacter::SkillsPressed() { bSkillsOpen = !bSkillsOpen; if (bSkillsOpen) SkillSel = 0; Say(bSkillsOpen ? TEXT("Abilità personali: Q/R cambia attributo, frecce muovi, Invio compra, + alza l'attributo, K chiude") : TEXT("")); }
void AGolaCharacter::SkillsCycle(int32 Dir) { SkillTreeIdx = (SkillTreeIdx + Dir + 5) % 5; SkillSel = 0; }
bool AGolaCharacter::SpendAttr(int32 TreeIdx) {   // alla Cyberpunk: i punti attributo alzano Forza/Riflessi/Tempra/Arcano/Sangue freddo (max 20) e aprono le fasce dell'albero
	const EGolaTree T = FGolaSkillDB::TreeByIdx(TreeIdx); const FString A = FGolaSkillDB::TreeAttr(T);
	if (FreePoints <= 0) { Say(TEXT("Nessun punto attributo: arrivano salendo di livello.")); return false; }
	int32* V = A == "Forza" ? &StatForza : A == "Destrezza" ? &StatDestrezza : A == "Vita" ? &StatVita : A == "Spirito" ? &StatSpirito : &StatStamina;
	if (*V >= FGolaSkillDB::MaxAttr) { Say(FString::Printf(TEXT("%s è già al massimo (%d)."), *FGolaSkillDB::AttrNome(T), FGolaSkillDB::MaxAttr)); return false; }
	(*V)++; FreePoints--;
	if (A == "Forza") { MaxHP += 2.f; GolaAvanzaVitaRito(this, 2.f); HP += 2.f; } else if (A == "Vita") { MaxHP += 5.f; GolaAvanzaVitaRito(this, 5.f); HP += 5.f; } else if (A == "Stamina") { MaxStamina += 3.f; Stamina += 3.f; }
	for (int32 t = 1; t <= 4; t++) if (*V == FGolaSkillDB::TierReq(t)) Say(FString::Printf(TEXT("%s %d: si apre la fascia %d dell'albero %s."), *FGolaSkillDB::AttrNome(T), *V, t, *FGolaSkillDB::TreeName(T)));
	GolaSfx2D(this, TEXT("Livello"), 0.5f); return true;
}
void AGolaCharacter::SkillsBuy(int32 Idx) { if (Idx < 0) { SpendAttr(SkillTreeIdx); return; } TArray<FGolaPerk> L = TreePerks(CurrentTree()); if (Idx < L.Num()) BuyPerk(L[Idx].Id); }   // -1 = il sigillo dell'attributo

// ---------------- CREATORE DEL PERSONAGGIO ----------------
void AGolaCharacter::CreatorKey(int32 K) {
	const TArray<FString>& F = FGolaCreator::Fields(); const FString& Fd = F[CreatorIdx];
	const bool bInt = (Fd == "Specie" || Fd == "Sesso" || Fd == "Voce" || Fd == "Genitali" || Fd == "VoltoBase" || Fd == "Capelli" || Fd == "Barba" || Fd == "Sopracciglia" || Fd == "Cicatrici" || Fd == "Tatuaggi" || Fd == "Trucco" || Fd == "Piercing" || Fd == "TrattoSpecie" || Fd == "Corna");
	if (K == 0) FGolaCreator::Set(Look, Fd, FGolaCreator::Get(Look, Fd) - (bInt ? 1.f : 0.05f));
	else if (K == 1) FGolaCreator::Set(Look, Fd, FGolaCreator::Get(Look, Fd) + (bInt ? 1.f : 0.05f));
	else if (K == 2) FGolaCreator::Randomize(Look);
	else { bCreatorOpen = false; ApplyLook(); Say(Look.Describe()); return; }
	ApplyLook();
}
void AGolaCharacter::ApplyLook() {
	if (bOnStage) EnterCreatorStage(true);   /* ricontrolla i colori della pedana */
	// scala del corpo sui segnaposto: altezza e corporatura (i morph target arriveranno con i modelli definitivi)
	const float H = Look.HeightCm() / 180.f; const float Wd = FGolaAppearance::Mid(Look.Corporatura) * (0.8f + Look.Muscoli * 0.3f) * (0.9f + Look.Grasso * 0.3f);
	GetMesh()->SetRelativeScale3D(FVector(Wd, Wd, H)); GetCapsuleComponent()->SetCapsuleHalfHeight(92.f * H);
	if (USkeletalMeshComponent* M = GetMesh()) for (int32 i = 0; i < M->GetNumBones(); i++) { const FName B = M->GetBoneName(i); const FVector S = Look.BoneScale(B); if (!S.Equals(FVector(1.f))) { /* applicato dal PoseableMesh/AnimBP quando disponibile */ } }
	if (bGolaBody) { GetMesh()->SetRelativeScale3D(FVector(H * GolaUnitaCorpo(GetMesh()))); if (!bMounted) GetMesh()->SetRelativeLocation(FVector(0, 0, -92.f * H)); ApplyHeadParts();   // i piedi restano a terra anche per nani e giganti
		{ extern bool GolaPgAttivo(); extern void GolaPgVesti(AGolaCharacter*); if (GolaPgAttivo()) { GolaPgVesti(this); ApplyMorphs(); VoltoKarma = -999.f; return; } }   /* (24 nov) protagonista nuovo: pelli, capelli e vestiti fotografici */
		ApplyMorphs();
		// colore della pelle e dei capelli dal creatore (i materiali di Blender erano grigi)
		if (AGolaGameMode* GMc = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) if (GMc->BaseMat) {
			USkeletalMeshComponent* M = GetMesh(); const TArray<FName> Sl = M->GetMaterialSlotNames();
			bool bIrideVera = false; for (const FName& Sn : Sl) if (Sn.ToString().ToLower().Contains(TEXT("iride"))) bIrideVera = true;   // modello con disco dell'iride e pupilla veri
			for (int32 i = 0; i < M->GetNumMaterials(); i++) { const FString N = (Sl.IsValidIndex(i) ? Sl[i].ToString() : FString()).ToLower(); FLinearColor C; if (N.Contains(TEXT("pelle"))) C = Look.Pelle * 0.62f; else if (N.Contains(TEXT("intimo"))) C = FLinearColor(0.25f, 0.2f, 0.16f); else if (N.Contains(TEXT("iride"))) C = Look.OcchiColore; else if (N.Contains(TEXT("pupilla"))) C = FLinearColor(0.01f, 0.01f, 0.01f); else if (N.Contains(TEXT("denti"))) C = FLinearColor(0.82f, 0.79f, 0.7f); /* i denti restavano col materiale dell'import FBX, senza flag per le morph: materiale di riserva */ else if (N.Contains(TEXT("occhi")) || N.Contains(TEXT("eye"))) C = bIrideVera ? FLinearColor(0.9f, 0.88f, 0.84f) : FLinearColor::LerpUsingHSV(FLinearColor(0.85f, 0.85f, 0.85f), Look.OcchiColore, 0.6f); else continue;   // iride: per ora il colore tinge il bulbo (i dischi separati finivano sulle guance)
				const TCHAR* Tx = N.Contains(TEXT("pelle")) ? TEXT("PelleUmana") : N.Contains(TEXT("intimo")) ? TEXT("Stoffa") : nullptr;   // pelle e intimo con la trama vera, occhi lisci
				if (UMaterialInstanceDynamic* D = AGolaGameMode::SkinMID(M, GMc->BaseMat, Tx, C, Tx && N.Contains(TEXT("pelle")) ? 5.f : 6.f))  {   /* (20 nov) provato a ritirare la pelle sotto i vestiti (SpintaProfondita in M_GolaSkin4): i vestiti hanno buchi veri, si vedeva il vuoto. Il parametro resta a 0 */
					M->SetMaterial(i, D); } }
			for (UStaticMeshComponent* Hc : { HairMesh, BeardMesh }) if (Hc && Hc->GetStaticMesh()) for (int32 i = 0; i < Hc->GetNumMaterials(); i++) { if (UMaterialInstanceDynamic* D = AGolaGameMode::SkinMID(Hc, GMc->BaseMat, TEXT("Pelliccia"), Look.CapelliColore, 8.f)) Hc->SetMaterial(i, D); } VoltoKarma = -999.f; }
		return; }   // il corpo vero cambia forma con le morph, non con la scala
	if (UMaterialInstanceDynamic* MID = GetMesh()->CreateAndSetMaterialInstanceDynamic(0)) { MID->SetVectorParameterValue("Color", Look.Pelle); MID->SetVectorParameterValue("HairColor", Look.CapelliColore); }
}

// ---------------- ARMA STILE DARK CLOUD ----------------
void AGolaCharacter::EquipWeapon(const FString& Name) {
	const FGolaWeaponNode* N = FGolaWeaponDB::Find(Name); if (!N) return;
	const FGolaWeaponStats Old = WStats;
	Weapon.Name = N->Name; Weapon.Cls = N->Cls; Weapon.Skills.Empty(); if (!N->Skill.IsEmpty()) Weapon.Skills.Add(N->Skill);
	Weapon.EvolveTo.Empty(); for (const auto& B : N->Branches) Weapon.EvolveTo.Add(B.To);
	// l'evoluzione conserva le affinità accumulate (come in Dark Cloud) e porta l'attacco alla base del nuovo tier se più alto
	WStats = Old; WStats.Attacco = FMath::Max(Old.Attacco, N->Base.Attacco);
	Weapon.Attack = WStats.Attacco; WeaponWHP = 100;
	// Il salvataggio contiene sia il ramo storico sia la selezione dell'inventario.
	// Un nome storico (es. Spada Corta) non deve sovrascrivere una mazza selezionata.
	const FGolaArma* MzOggetto = ArmaInMano();
	const bool bMzAnteprima = Armi.IsEmpty();
	const bool bMzRamoLama = MzOggetto && MzOggetto->Def == TEXT("Lama del Discensore")
		&& N->Cls == EGolaClass::Spadaccino;
	if (!bMzAnteprima && !bMzRamoLama)
	{
		AdeguaStileAllArma();
		return;
	}

	// La vecchia tabella assegna Spada_Corta anche a mazze ed evoluzioni.
	const TCHAR* MzTipo = N->Cls == EGolaClass::Scudiero ? TEXT("Mazza")
		: N->Cls == EGolaClass::Spadaccino && N->Tier > 1 ? TEXT("Spada") : *N->Mesh;
	UStaticMesh* MzPresa = GolaCercaArma(N->Name, MzTipo);
	if (bMzAnteprima)
	{
		GolaModelloEquipaggiato(WeaponMesh, MzPresa, nullptr, N->Name == TEXT("Spada Corta"));
		WeaponMesh->ComponentTags.AddUnique(GolaTagAnteprimaArma);
		GolaPreparaSinistra(this, nullptr);
		if (N->Cls != EGolaClass::Scudiero && ManoSx == 1) ManoSx = 0;
		GolaMostraPrese(this);
	}
	else
	{
		GolaModelloEquipaggiato(WeaponMesh, MzPresa, MzOggetto, Weapon.Name == TEXT("Spada Corta"));
		GolaPreparaSinistra(this, nullptr);
		AdeguaStileAllArma();
	}
	WeaponMesh->SetWorldScale3D(GolaScalaAccessori(GetMesh()));
}
bool AGolaCharacter::TryEvolve(int32 Idx, FString& Out) {
	const FGolaWeaponNode* N = FGolaWeaponDB::Find(Weapon.Name); if (!N || !N->Branches.IsValidIndex(Idx)) { Out = TEXT("Nessun ramo."); return false; }
	FString Missing; const int32 Ok = FGolaWeaponDB::BranchProgress(WStats, N->Branches[Idx], Missing);
	if (Ok < N->Branches[Idx].Req.Num()) { Out = FString::Printf(TEXT("%s: mancano %s"), *N->Branches[Idx].To, *Missing); return false; }
	EquipWeapon(N->Branches[Idx].To); Out = FString::Printf(TEXT("L'arma diventa %s. %s"), *Weapon.Name, *FGolaWeaponDB::Find(Weapon.Name)->Skill); return true;
}
bool AGolaCharacter::ApplyGem(const FString& Material, FString& Out) {
	const FString St = FGolaWeaponDB::GemStat(Material); WStats.Ref(St) += (St == "Attacco" ? 2.f : 6.f); Weapon.Attack = WStats.Attacco;
	Out = FString::Printf(TEXT("%s -> %s +%.0f"), *Material, *St, St == "Attacco" ? 2.f : 6.f); return true;
}
FString AGolaCharacter::WeaponSheet() const {
	const FGolaWeaponNode* N = FGolaWeaponDB::Find(Weapon.Name);
	FString S = FString::Printf(TEXT("%s (tier %d, L%d)  Att %.0f  Fuoco %.0f  Gelo %.0f  Tuono %.0f  Sacro %.0f  Vuoto %.0f  Bestia %.0f  Spirito %.0f  NonMorto %.0f  WHP %.0f\n"), *Weapon.Name, N ? N->Tier : 1, WeaponLevel, WStats.Attacco, WStats.Fuoco, WStats.Gelo, WStats.Tuono, WStats.Sacro, WStats.Vuoto, WStats.Bestia, WStats.Spirito, WStats.NonMorto, WeaponWHP);
	if (N) for (int32 i = 0; i < N->Branches.Num(); i++) { FString Miss; const int32 Ok = FGolaWeaponDB::BranchProgress(WStats, N->Branches[i], Miss); S += FString::Printf(TEXT("  [%d] -> %s  (%d/%d)  %s%s\n"), i + 1, *N->Branches[i].To, Ok, N->Branches[i].Req.Num(), Ok == N->Branches[i].Req.Num() ? TEXT("PRONTA") : *Miss, *N->Branches[i].Desc); }
	return S;
}

// AURA DEL PORTATORE: sempre presente ma discreta; racconta lo stato a colpo d'occhio
void AGolaCharacter::AuraTick(float Dt) {
	if (!PlayerAura) return;
	AuraPh += Dt;
	FLinearColor Base = Cls == EGolaClass::Scudiero ? FLinearColor(1.f, 0.8f, 0.35f) : Cls == EGolaClass::Arciere ? FLinearColor(0.45f, 0.9f, 0.45f) : Cls == EGolaClass::Pistolero ? FLinearColor(1.f, 0.45f, 0.2f) : FLinearColor(0.55f, 0.7f, 1.f);
	const float L = FMath::Clamp(Lacer / 100.f, 0.f, 1.f);
	FLinearColor Col = FLinearColor::LerpUsingHSV(Base, FLinearColor(0.55f, 0.35f, 0.9f), FMath::SmoothStep(0.3f, 0.9f, L));   // il Grigiore si vede
	float I = 600.f + 1400.f * L;
	const float HPf = HP / FMath::Max(1.f, MaxHP);
	if (HPf < 0.3f) { const float Pulse = 0.5f + 0.5f * FMath::Sin(AuraPh * (6.f + 10.f * (0.3f - HPf))); Col = FLinearColor::LerpUsingHSV(Col, FLinearColor(1.f, 0.08f, 0.05f), 0.7f); I += 2500.f * Pulse; }
	if (bAvatar) { Col = FLinearColor(0.45f, 0.05f, 0.9f); I = 7000.f + 3000.f * FMath::Sin(AuraPh * 3.f); }
	// nella Gola l'aura fa anche da lanterna: luce calda che illumina qualche metro attorno (prima non si vedeva niente)
	float Rad = bAvatar ? 700.f : 320.f + 200.f * L;
	if (AGolaGameMode* GMa = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) if (GMa->CurrentFloor > 0 && !bAvatar) { I += 1700.f; Rad = 1350.f; Col = FMath::Lerp(FLinearColor(1.f, 0.7f, 0.42f), Col, 0.15f); PlayerAura->SetRelativeLocation(FVector(-40, 30, 140)); }   /* più bassa: a 230 bruciava il soffitto in una macchia bianca */   // lanterna più tenue e più alta: da vicino "bruciava" il personaggio e il soffitto
	else { PlayerAura->SetRelativeLocation(FVector(-70, 30, 190)); I *= 0.45f; }   // in città: dietro e sopra la testa, più tenue (dentro il petto faceva una macchia bianca)
	PlayerAura->SetLightColor(Col); PlayerAura->SetIntensity(HP > 0.f && !bOnStage ? I : 0.f); PlayerAura->SetAttenuationRadius(Rad);   /* sulla pedana del creatore ci sono già le sue luci */
	PlayerAura->SetSourceRadius(40.f); PlayerAura->SetSoftSourceRadius(60.f);   /* sorgente larga: niente macchia bianca puntiforme sul petto */
}

EGolaAbilita AGolaCharacter::AbilitaArma() const {
	const FGolaArma* Ar = Armi.IsValidIndex(ArmaSel) ? &Armi[ArmaSel] : nullptr; const FGolaArmaDef* D = Ar ? FGolaGear::Arma(Ar->Def) : nullptr; if (!D) return EGolaAbilita::UnaMano;
	switch (D->Tipo) { case EGolaArmaTipo::Spadone: case EGolaArmaTipo::Ascia: case EGolaArmaTipo::Mazza: case EGolaArmaTipo::Lancia: return EGolaAbilita::DueMani;
		case EGolaArmaTipo::Arco: case EGolaArmaTipo::Balestra: return EGolaAbilita::Tiro; case EGolaArmaTipo::Bastone: return EGolaAbilita::Distruzione; default: return EGolaAbilita::UnaMano; }
}
void AGolaCharacter::UsaAbilita(EGolaAbilita A, float Quanto) {
	const int32 Lv0 = Pg.Livello; const int32 Su = FGolaPerks::Usa(Pg, A, Quanto); if (Su <= 0) return;
	Say(FString::Printf(TEXT("%s sale a %.0f"), FGolaPerks::Nome(A), Pg.Ab[(int32)A].Livello));
	if (Pg.Livello > Lv0) { Say(FString::Printf(TEXT("LIVELLO %d — +1 punto talento. Scegli Vita, Stamina o Magia."), Pg.Livello)); GolaSfx(this, TEXT("Pozione"), GetActorLocation(), 1.f, 0.6f);
		Say(TEXT("Premi K per scegliere Vita, Stamina o Magia.")); }   // la scelta si fa nel menu delle costellazioni (K)
}
float AGolaCharacter::DifesaArmature() const { float D = 0.f; for (const FGolaArmatura& A : Indossa) D += A.DifesaTot(); return D; }
uint32 AGolaCharacter::AbilArmature() const { uint32 M = 0; for (const FGolaArmatura& A : Indossa) M |= A.Abil; if (const FGolaArma* Ar = Armi.IsValidIndex(ArmaSel) ? &Armi[ArmaSel] : nullptr) M |= Ar->Totale().Abil; return M; }

// ======================= STATI ALTERATI E VOLTO DEL KARMA =======================
const TCHAR* AGolaCharacter::NomeStato(int32 I) { static const TCHAR* N[6] = { TEXT("Avvelenato"), TEXT("Bruciatura"), TEXT("Congelamento"), TEXT("Paralisi"), TEXT("Luccicanza"), TEXT("Disperazione") }; return N[FMath::Clamp(I, 0, 5)]; }
FLinearColor AGolaCharacter::ColoreStato(int32 I) { static const FLinearColor C[6] = { FLinearColor(0.35f, 0.85f, 0.2f), FLinearColor(1.f, 0.42f, 0.08f), FLinearColor(0.55f, 0.85f, 1.f), FLinearColor(1.f, 0.92f, 0.25f), FLinearColor(1.f, 0.96f, 0.75f), FLinearColor(0.32f, 0.12f, 0.45f) }; return C[FMath::Clamp(I, 0, 5)]; }
float AGolaCharacter::KarmaOra() const { if (const AGolaGameMode* G = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) return G->World.Onore; return 0.f; }
void AGolaCharacter::AccumulaStato(int32 I, float Q) {
	if (I < 0 || I > 5 || Q <= 0.f || bGodMode) return; const float Prima = Stato[I];
	Stato[I] = FMath::Clamp(Stato[I] + Q, 0.f, 100.f);
	if (I == 2 && Stato[2] >= 100.f && GeloBloccoT <= 0.f) { GeloBloccoT = 1.6f; Stato[2] = 45.f; bStaggered = true; StaggerT = 1.6f; Say(TEXT("CONGELATO: sei un blocco di ghiaccio!")); if (auto* G = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) G->SpawnVFX(TEXT("Spuntoni_Ghiaccio"), GetActorLocation() - FVector(0, 0, 85), FRotator::ZeroRotator, 0.6f, 1.f, 1.6f); }
	if (Prima < 1.f && Stato[I] >= 1.f) {
		if (I == 4) Say(KarmaOra() >= 0.f ? TEXT("LUCCICANZA: la luce ti riconosce e ti dà forza.") : TEXT("LUCCICANZA: la luce ti rifiuta e ti brucia dentro."));
		else if (I == 5) Say(KarmaOra() <= 0.f ? TEXT("DISPERAZIONE: il buio ti riconosce e ti nutre.") : TEXT("DISPERAZIONE: il buio ti stringe il cuore."));
		else Say(FString(NomeStato(I)).ToUpper() + TEXT("!")); }
}
float AGolaCharacter::StatiMulDanno() const {
	const float K = FMath::Clamp(FMath::Abs(KarmaOra()) / 100.f, 0.f, 1.f), Fz = 0.4f + 0.6f * K; float M = 1.f;
	const float L = Stato[4] / 100.f, B = Stato[5] / 100.f;
	if (L > 0.f) M *= KarmaOra() >= 0.f ? 1.f + 0.4f * L * Fz : 1.f - 0.3f * L * Fz;
	if (B > 0.f) M *= KarmaOra() <= 0.f ? 1.f + 0.4f * B * Fz : 1.f - 0.3f * B * Fz;
	if (Stato[3] > 0.f) M *= 0.9f; if (Stato[0] > 0.f) M *= 0.92f;
	return M;
}
float AGolaCharacter::StatiMulDifesa() const {
	const float K = FMath::Clamp(FMath::Abs(KarmaOra()) / 100.f, 0.f, 1.f), Fz = 0.4f + 0.6f * K; float M = 1.f;
	const float L = Stato[4] / 100.f, B = Stato[5] / 100.f;
	if (L > 0.f) M *= KarmaOra() >= 0.f ? 1.f + 0.3f * L * Fz : 1.f - 0.25f * L * Fz;
	if (B > 0.f) M *= KarmaOra() <= 0.f ? 1.f + 0.3f * B * Fz : 1.f - 0.25f * B * Fz;
	if (GeloBloccoT > 0.f) M *= 1.3f;   // il ghiaccio fa da corazza
	return FMath::Max(0.3f, M);
}
float AGolaCharacter::StatiMulVel() const {
	if (GeloBloccoT > 0.f) return 0.02f; float M = 1.f - 0.5f * Stato[2] / 100.f;
	if (ParalisiT > 0.f) M *= 0.1f; else if (Stato[3] > 0.f) M *= 0.85f;
	if (LuceNemica() || BuioNemico()) M *= 0.85f;
	if ((Stato[4] > 1.f && KarmaOra() >= 0.f) || (Stato[5] > 1.f && KarmaOra() <= 0.f)) M *= 1.1f;
	return M;
}
void AGolaCharacter::StatiTick(float Dt) {
	if (UIState != 3 || HP <= 0.f || !GetWorld()) return;
	AGolaGameMode* G = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this)); const FVector Pl = GetActorLocation();
	// decadimento
	static const float Dec[6] = { 3.f, 11.f, 9.f, 8.f, 2.5f, 2.5f }; for (int32 i = 0; i < 6; i++) if (Stato[i] > 0.f) Stato[i] = FMath::Max(0.f, Stato[i] - Dec[i] * Dt);
	// il buio: nel dungeon, lontano da torce e luci, cresce la disperazione; la luce la scaccia
	BuioCheckT -= Dt; if (BuioCheckT <= 0.f && G) { BuioCheckT = 0.5f; bAlBuio = false;
		if (G->CurrentFloor > 0) { bool bLuce = false; for (const auto& Lw : G->FloorLights) if (Lw.IsValid() && FVector::DistSquared(Lw->GetActorLocation(), Pl) < 1200.f * 1200.f) { bLuce = true; break; } bAlBuio = !bLuce; } }
	if (!bAlBuio && Stato[5] > 0.f) Stato[5] = FMath::Max(0.f, Stato[5] - 4.f * Dt);   // la disperazione la danno solo i mostri del Vuoto; al buio però non si spegne
	// effetti nel tempo
	if (Stato[0] > 0.f) { HP -= (0.6f + 1.4f * Stato[0] / 100.f) * Dt; Stamina = FMath::Max(0.f, Stamina - 4.f * Dt); }
	if (Stato[1] > 0.f) HP -= (1.f + 3.f * Stato[1] / 100.f) * Dt;
	if (GeloBloccoT > 0.f) { GeloBloccoT -= Dt; bStaggered = true; StaggerT = FMath::Max(StaggerT, 0.1f); }
	if (ParalisiT > 0.f) ParalisiT -= Dt;
	else if (Stato[3] > 10.f && FMath::FRand() < Dt * (0.25f + 0.6f * Stato[3] / 100.f)) { ParalisiT = 0.45f; bStaggered = true; StaggerT = 0.45f; Kick(4.f, 0.15f); GolaSfx(this, TEXT("Blocco"), Pl, 0.5f); }
	// luce o buio che combattono contro di te: si vede che soffri
	const bool bSoffre = LuceNemica() || BuioNemico();
	if (bSoffre) { const float I = (LuceNemica() ? Stato[4] : Stato[5]) / 100.f; HP -= (0.5f + 1.5f * I) * Dt; SoffreT -= Dt;
		if (SoffreT <= 0.f) { SoffreT = FMath::FRandRange(2.f, 3.5f); PlayerAnim(TEXT("Hurt"), false, 0.35f); Kick(5.f + 6.f * I, 0.25f);
			static const TCHAR* LL[3] = { TEXT("La luce ti scava la pelle: il tuo cuore la rifiuta."), TEXT("Ti brucia gli occhi. Non è fatta per te."), TEXT("La luce urla il tuo nome e tu ti pieghi.") };
			static const TCHAR* BB[3] = { TEXT("Il buio ti entra nel petto e ti stringe."), TEXT("Senti le mani del buio, ma tu non sei suo."), TEXT("Ti manca il fiato: il buio ti vuole spegnere.") };
			Say(LuceNemica() ? LL[FMath::RandRange(0, 2)] : BB[FMath::RandRange(0, 2)]);
			if (G) G->SpawnVFX(LuceNemica() ? TEXT("Anello_Cura") : TEXT("Tentacoli"), Pl - FVector(0, 0, 85), FRotator(0, FMath::FRandRange(0.f, 360.f), 0), 0.5f, 0.9f, 0.6f, 0.f, this); } }
	// effetti visivi periodici
	StatiVfxT -= Dt; if (StatiVfxT <= 0.f && G) { StatiVfxT = 0.7f;
		if (Stato[1] > 5.f) G->SpawnVFX(TEXT("Colonna_Fuoco"), Pl - FVector(0, 0, 80), FRotator::ZeroRotator, 0.15f, 0.3f, 0.4f, 0.f, this);
		if (Stato[3] > 5.f && FMath::FRand() < 0.6f) G->SpawnVFX(TEXT("Cerchio_Runico"), Pl - FVector(0, 0, 85), FRotator::ZeroRotator, 0.3f, 0.5f, 0.3f, 90.f, this);
		if (Stato[2] > 20.f) G->SpawnVFX(TEXT("Colonna_Fuoco_Freddo"), Pl - FVector(0, 0, 80), FRotator::ZeroRotator, 0.15f, 0.25f, 0.5f, 0.f, this);
		if (Stato[4] > 5.f && !LuceNemica()) G->SpawnVFX(TEXT("Anello_Cura"), Pl - FVector(0, 0, 85), FRotator::ZeroRotator, 0.4f, 0.6f, 0.6f, 40.f, this);
		if (Stato[5] > 5.f && !BuioNemico()) G->SpawnVFX(TEXT("Ali_Ombra"), Pl, GetActorRotation(), 0.5f, 0.6f, 0.7f, 0.f, this); }
	// alone sul corpo: il colore dello stato più forte
	{ int32 Top = -1; float V = 8.f; for (int32 i = 0; i < 6; i++) if (Stato[i] > V) { V = Stato[i]; Top = i; }
		static const TCHAR* OvM[6] = { TEXT("Cura"), TEXT("Fuoco"), TEXT("Ghiaccio"), TEXT("Fulmine"), TEXT("Cura"), TEXT("Vuoto") };
		static int32 UltimoOv = -2; static TWeakObjectPtr<AGolaCharacter> Chi; if (Chi.Get() != this) { UltimoOv = -2; Chi = this; }
		if (Top != UltimoOv) { UltimoOv = Top; UMaterialInterface* Mm = nullptr;
			if (Top >= 0) Mm = LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("/Game/LaGola/VFX/M_VFX_%s.M_VFX_%s"), OvM[Top], OvM[Top]), nullptr, LOAD_NoWarn | LOAD_Quiet);
			if (USkeletalMeshComponent* Me = GetMesh()) Me->SetOverlayMaterial(Mm); } }
	// velocità
	if (UCharacterMovementComponent* CM = GetCharacterMovement()) { const float Base = bMounted ? MountSpeed() : (bBlocking ? 240.f : 520.f); CM->MaxWalkSpeed = Base * StatiMulVel(); }
	// tetto della vita: ferita del Grigiore e stanchezza delle succubi
	{ float Cap = MaxHP * (1.f - Lacer / 200.f); if (G && G->Flags.Contains(TEXT("succubi_stanco"))) Cap *= 0.75f; HP = FMath::Min(HP, Cap); }
	if (HP <= 0.f && DeathFx <= 0.f) Die();
	// il volto segue il karma
	VoltoT -= Dt; if (VoltoT <= 0.f) { VoltoT = 1.f; AggiornaVolto(); }
}
void AGolaCharacter::AggiornaVolto() {
	const float K = FMath::Clamp(KarmaOra() / 100.f, -1.f, 1.f);
	if (FMath::Abs(K - VoltoKarma) < 0.02f) return; VoltoKarma = K;
	AGolaGameMode* G = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this)); USkeletalMeshComponent* M = GetMesh(); if (!M) return;
	const float A = FMath::Pow(FMath::Abs(K), 1.2f);   // intensità: poco karma = quasi niente, karma estremo = trasformazione
	const bool bAng = K >= 0.f;
	const FLinearColor PelleT = bAng ? FLinearColor(1.f, 0.96f, 0.88f) : FLinearColor(0.42f, 0.06f, 0.07f);
	const FLinearColor OcchiT = bAng ? FLinearColor(2.2f, 1.9f, 1.1f) : FLinearColor(1.8f, 0.08f, 0.02f);
	const FLinearColor CapT = bAng ? FLinearColor(0.95f, 0.92f, 0.82f) : FLinearColor(0.02f, 0.01f, 0.015f);
	const TArray<FName> Sl = M->GetMaterialSlotNames();
	for (int32 i = 0; i < M->GetNumMaterials(); i++) { const FString N = (Sl.IsValidIndex(i) ? Sl[i].ToString() : FString()).ToLower();
		UMaterialInstanceDynamic* D = Cast<UMaterialInstanceDynamic>(M->GetMaterial(i)); if (!D) continue;
		if (N.Contains(TEXT("pelle"))) {  { extern bool GolaPgAttivo(); extern FLinearColor GolaPgTintaPelle(const FGolaAppearance&); if (GolaPgAttivo()) { const FLinearColor Tp = GolaPgTintaPelle(Look); D->SetVectorParameterValue("Tinta", FMath::Lerp(Tp, bAng ? FLinearColor(1.25f, 1.2f, 1.1f) : FLinearColor(0.6f, 0.16f, 0.16f), A * 0.7f)); } } D->SetVectorParameterValue("Color", FMath::Lerp(Look.Pelle * 0.62f, PelleT * (bAng ? 0.85f : 0.6f), A * 0.75f)); }
		else if (N.Contains(TEXT("iride"))) D->SetVectorParameterValue("Color", FMath::Lerp(Look.OcchiColore, OcchiT, A)); }
	for (int32 e = 0; e < IrisParts.Num(); e += 2) if (IrisParts[e]) if (UMaterialInstanceDynamic* D = Cast<UMaterialInstanceDynamic>(IrisParts[e]->GetMaterial(0))) D->SetVectorParameterValue("Color", FMath::Lerp(Look.OcchiColore, OcchiT, A));
	for (UStaticMeshComponent* Hc : { HairMesh, BeardMesh }) if (Hc) for (int32 i = 0; i < Hc->GetNumMaterials(); i++) if (UMaterialInstanceDynamic* D = Cast<UMaterialInstanceDynamic>(Hc->GetMaterial(i))) D->SetVectorParameterValue("Color", FMath::Lerp(Look.CapelliColore, CapT, A * 0.8f));
	// oltre metà karma compaiono i segni: aureola sopra la testa (angelo) o corna (demone)
	static const FName TagS(TEXT("SegnoKarma")); TArray<USceneComponent*> Fig; M->GetChildrenComponents(false, Fig);
	for (USceneComponent* C : Fig) if (C && C->ComponentHasTag(TagS)) C->DestroyComponent();
	if (A < 0.35f || !G) return;
	const float Sz = FMath::GetMappedRangeValueClamped(FVector2D(0.35f, 1.f), FVector2D(0.4f, 1.f), A);
	auto Pezzo = [&](const TCHAR* Shape, const FVector& Loc, const FRotator& Rot, const FVector& Sc, const TCHAR* Mat, const FLinearColor& Col) {
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->ComponentTags.Add(TagS); C->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, Shape));
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(false); C->RegisterComponent();
		C->AttachToComponent(M, FAttachmentTransformRules::SnapToTargetNotIncludingScale, TEXT("head")); C->SetRelativeLocationAndRotation(Loc, Rot); C->SetWorldScale3D(Sc);
		UMaterialInterface* Mm = Mat ? LoadObject<UMaterialInterface>(nullptr, Mat, nullptr, LOAD_NoWarn | LOAD_Quiet) : nullptr;
		if (Mm) C->SetMaterial(0, Mm); else if (G->BaseMat) { UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(G->BaseMat, C); D->SetVectorParameterValue("Color", Col); C->SetMaterial(0, D); } };
	if (bAng) Pezzo(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"), FVector(0, 0, 32), FRotator::ZeroRotator, FVector(0.32f, 0.32f, 0.012f) * Sz, TEXT("/Game/LaGola/VFX/M_VFX_Cura.M_VFX_Cura"), FLinearColor(2.f, 1.8f, 1.f));
	else for (int32 s = -1; s <= 1; s += 2) Pezzo(TEXT("/Engine/BasicShapes/Cone.Cone"), FVector(4, 7.f * s, 18), FRotator(-15, 0, 22.f * s), FVector(0.05f, 0.05f, 0.16f) * Sz, nullptr, FLinearColor(0.08f, 0.02f, 0.02f));
}

UTextureRenderTarget2D* AGolaCharacter::Ritratto() {
	if (!GetWorld() || !GetMesh()) return nullptr;
	if (!RitrattoRT) { RitrattoRT = NewObject<UTextureRenderTarget2D>(this); RitrattoRT->ClearColor = FLinearColor(0.02f, 0.015f, 0.02f, 1.f); RitrattoRT->InitAutoFormat(256, 256); RitrattoRT->UpdateResourceImmediate(true); }
	if (!RitrattoCap) { RitrattoCap = NewObject<USceneCaptureComponent2D>(this); RitrattoCap->SetupAttachment(GetRootComponent()); RitrattoCap->RegisterComponent();
		RitrattoCap->TextureTarget = RitrattoRT; RitrattoCap->bCaptureEveryFrame = false; RitrattoCap->bCaptureOnMovement = false; RitrattoCap->FOVAngle = 26.f;
		RitrattoCap->PrimitiveRenderMode = ESceneCapturePrimitiveRenderMode::PRM_UseShowOnlyList; RitrattoCap->ShowOnlyActors.Add(this); RitrattoCap->CaptureSource = ESceneCaptureSource::SCS_FinalColorLDR;
		RitrattoCap->ShowFlags.SetLighting(true);   /* (20 nov) ritratto con la luce vera: senza era una sagoma piatta rossa e gialla */ RitrattoCap->ShowFlags.SetFog(false); RitrattoCap->ShowFlags.SetAtmosphere(false); RitrattoCap->ShowFlags.SetPostProcessing(false); RitrattoCap->ShowFlags.SetMotionBlur(false); }
	const double Ora = FPlatformTime::Seconds(); if (Ora - RitrattoUltimo < 0.12) return RitrattoRT; RitrattoUltimo = Ora;   // al massimo 8 riprese al secondo
	FVector Testa = GetMesh()->DoesSocketExist(TEXT("head")) ? GetMesh()->GetSocketLocation(TEXT("head")) : GetActorLocation() + FVector(0, 0, 70);
	const FVector Fw = GetActorForwardVector(); const FVector CamPos = Testa + Fw * 150.f + FVector(0, 0, -2.f);   /* più lontano: il cappello a tesa larga riempiva tutto il ritratto */
	RitrattoCap->SetWorldLocationAndRotation(CamPos, (Testa + FVector(0, 0, -12.f) - CamPos).Rotation()); RitrattoCap->CaptureScene();
	return RitrattoRT;
}

// ======================= OGGETTI (menu alla Dark Cloud) =======================
// le cure degli stati sono materiali speciali nella borsa della Gilda (GM->Materials): cadono dai mostri e si comprano
int32 AGolaCharacter::CuraDi(const FString& N) {
	if (N == TEXT("Antidoto")) return 0; if (N == TEXT("Unguento di malva")) return 1; if (N == TEXT("Sale")) return 2;
	if (N == TEXT("Ambra isolante")) return 3; if (N == TEXT("Lacrima d'ombra")) return 4; if (N == TEXT("Candela benedetta")) return 5; return -1; }
FString AGolaCharacter::DescOggetto(const FString& N) {
	if (GolaTam::Oggetto(N)) return GolaTam::Descrizione(N);
	if (N == TEXT("Erbe")) return TEXT("Erbe amare della Gola. Ridanno vita.");
	if (N == TEXT("Acqua benedetta")) return TEXT("Toglie la sete e allontana il Vuoto.");
	switch (CuraDi(N)) {
	case 0: return TEXT("Cura l'avvelenamento.");
	case 1: return TEXT("Spegne la bruciatura e lenisce la pelle.");
	case 2: return TEXT("Scioglie il congelamento, anche quando sei un blocco di ghiaccio.");
	case 3: return TEXT("Ferma la paralisi.");
	case 4: return TEXT("Spegne la luccicanza. Utile a chi ha il cuore scuro e la luce lo rifiuta.");
	case 5: return TEXT("Scaccia la disperazione. Utile a chi ha il cuore puro e il buio lo rifiuta.");
	default: break; }
	if (N == TEXT("Polvere riparatrice")) return TEXT("Ripara del tutto l'arma che hai in mano (WHP al massimo).");
	if (N == TEXT("Polvere di potenziamento")) return TEXT("Fa salire subito di un livello l'arma in mano: assorbe gli accessori incastonati.");
	if (N == TEXT("Polvere d'ABS")) return TEXT("Riempie un terzo della barra ABS dell'arma in mano.");
	if (N == TEXT("Olio d'arma")) return TEXT("Per due minuti l'arma in mano non si consuma.");
	if (N == TEXT("Cote")) return TEXT("Ravviva il filo: più danno per un minuto e mezzo e un po' di WHP.");
	if (N.StartsWith(TEXT("Pesce: "))) return TEXT("Un pesce: la taverna lo cucina per pochi spiccioli.");
	return TEXT("Materiale della Gola: serve alla forgia, alle missioni della Gilda o si vende.");
}
int32 AGolaCharacter::QuantiOggetti(const FString& N) const {
	if (GolaTam::Oggetto(N)) return GolaTam::Quantita(this, N);
	if (N == TEXT("Erbe")) return Potions; if (N == TEXT("Acqua benedetta")) return AcquaBenedetta;
	if (const AGolaGameMode* G = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) return G->Materials.FindRef(N); return 0; }
bool AGolaCharacter::UsaOggetto(const FString& N) {
	if (GolaTam::Oggetto(N)) return GolaTam::Usa(this, N);
	if (N.IsEmpty() || QuantiOggetti(N) <= 0) { if (!N.IsEmpty()) Say(FString::Printf(TEXT("Niente %s."), *N)); return false; }
	if (N == TEXT("Erbe")) { PotionPressed(); return true; }
	if (N == TEXT("Acqua benedetta")) { Drink(); AccumulaStato(5, 0.f); Stato[5] = FMath::Max(0.f, Stato[5] - 35.f); return true; }
	if (EPolvere(N)) { AGolaGameMode* Gp = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this)); FGolaArma* Ar = ArmaInMano(); if (!Gp || !Ar) { Say(TEXT("Non hai un'arma in mano.")); return false; }
		bool bOk = true;
		if (N == TEXT("Polvere riparatrice")) { if (Ar->WHP >= Ar->WHPMax) { Say(TEXT("L'arma è già integra.")); return false; } FGolaGear::Ripara(*Ar, 1.f); WeaponWHP = 100.f; Say(FString::Printf(TEXT("%s torna integra (WHP %.0f)."), *Ar->Def, Ar->WHPMax)); }
		else if (N == TEXT("Polvere di potenziamento")) { const float Manca = Ar->AbsPerLivello() - Ar->ABS; FGolaGear::DaiABS(*Ar, Manca / ((Ar->V.Abil & GolaAbil::AbsSu) ? 1.5f : 1.f) + 0.01f); Say(FString::Printf(TEXT("%s sale subito a +%d e assorbe quello che aveva incastonato."), *Ar->Def, Ar->Livello)); }
		else if (N == TEXT("Polvere d'ABS")) { FGolaGear::DaiABS(*Ar, Ar->AbsPerLivello() * 0.3f); Say(TEXT("L'arma beve la polvere: ABS +30%.")); }
		else if (N == TEXT("Olio d'arma")) { OlioT = HasPerk("alchimista") ? 180.f : 120.f; Say(TEXT("Olio d'arma: per due minuti l'arma non si consuma.")); }
		else if (N == TEXT("Cote")) { CoteT = HasPerk("alchimista") ? 135.f : 90.f; FGolaGear::Ripara(*Ar, 0.25f); Say(TEXT("Cote: ravvivi il filo. Più danno per un minuto e mezzo, e un po' di WHP.")); }
		else bOk = false;
		if (bOk) { Gp->Materials.FindOrAdd(N)--; if (Gp->Materials.FindRef(N) <= 0) Gp->Materials.Remove(N); GolaSfx(this, TEXT("Colpo_Metallo"), GetActorLocation(), 0.6f); }
		return bOk; }
	const int32 C = CuraDi(N); if (C < 0) { Say(TEXT("Non si usa così: serve alla forgia o alla Gilda.")); return false; }
	AGolaGameMode* G = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this)); if (!G) return false;
	G->Materials.FindOrAdd(N)--; if (G->Materials.FindRef(N) <= 0) G->Materials.Remove(N);
	if (HasPerk("alchimista")) HP = FMath::Min(MaxHP, HP + 15.f);   // mani d'alchimista: le cure curano anche la carne
	Stato[C] = 0.f; if (C == 2) { GeloBloccoT = 0.f; StaggerT = 0.f; bStaggered = false; } if (C == 3) ParalisiT = 0.f;
	PlayerAnim(TEXT("Drink"), false, 0.7f); G->SpawnVFX(TEXT("Anello_Cura"), GetActorLocation() - FVector(0, 0, 85), FRotator::ZeroRotator, 0.4f, 1.f, 0.6f, 40.f, this);
	Say(FString::Printf(TEXT("%s: %s passato."), *N, NomeStato(C))); return true;
}
bool AGolaCharacter::ButtaOggetto(const FString& N) {
	if (GolaTam::Oggetto(N)) return false;
	if (QuantiOggetti(N) <= 0) return false;
	if (N == TEXT("Erbe")) Potions--; else if (N == TEXT("Acqua benedetta")) AcquaBenedetta--;
	else if (AGolaGameMode* G = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this))) { G->Materials.FindOrAdd(N)--; if (G->Materials.FindRef(N) <= 0) G->Materials.Remove(N); }
	for (FString& A : Attivi) if (A == N && QuantiOggetti(N) <= 0) A.Empty();
	return true;
}

bool AGolaCharacter::EPolvere(const FString& N) { return N == TEXT("Polvere riparatrice") || N == TEXT("Polvere di potenziamento") || N == TEXT("Polvere d'ABS") || N == TEXT("Olio d'arma") || N == TEXT("Cote"); }
float GolaRollDurata() { return GolaRollPasso ? -GolaRollDur : GolaRollDur; }   /* GolaPlayerBody: animazione della schivata alla durata giusta (negativo = passo indietro) */
bool GolaStaCorrendo() { return GolaCorsa; }
