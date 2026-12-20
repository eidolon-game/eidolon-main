#include "ContentStreaming.h"
#include "GolaTraccia.h"
#if !UE_BUILD_SHIPPING
#include "GolaSave.h"
#endif
#include "GolaDubbio.h"
#include "GolaNinna.h"
#include "GolaAudio.h"
#include "Engine/SkeletalMesh.h"
#include "Containers/Ticker.h"
#include "GolaGear.h"
#include "Sound/SoundBase.h"
#include "Materials/Material.h"
#include "Components/MeshComponent.h"
// =====================================================================================
//  COLLAUDO AUTOMATICO: prova ogni comando e ogni sistema del personaggio e scrive l'esito
//  in Saved/collaudo.txt (e nel log con [COLLAUDO]).  Si avvia con  -collaudo  sulla riga di comando
//  (Tools\collaudo.bat) oppure dalla console con  gola.Collaudo .
//  I comandi passano dall'Enhanced Input (InjectInputForAction): si prova la stessa strada dei tasti veri.
// =====================================================================================
#include "GolaCharacter.h"
#include "GolaGameMode.h"
#include "GolaAnimInstance.h"
#include "Animation/SkeletalMeshActor.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "GolaFoe.h"
#include "GolaChest.h"
#include "GolaPassoGriglia.h"
#include "Components/CapsuleComponent.h"
#include "EnhancedInputSubsystems.h"
#include "InputAction.h"
#include "InputActionValue.h"
#include "InputMappingContext.h"
#include "GameFramework/SpringArmComponent.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Camera/PlayerCameraManager.h"
#include "EngineUtils.h"
#include "Misc/FileHelper.h"
#include "Misc/App.h"
#include "HAL/PlatformOutputDevices.h"
#include "Misc/Paths.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "UnrealClient.h"
#include "Camera/CameraActor.h"
#include "Camera/PlayerCameraManager.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "NavigationSystem.h"
#include "NavigationPath.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/StaticMesh.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "Materials/Material.h"
#include "GolaOssEventi.h"
// Scatti e finestre di 10 s in [OSSERVA]. I cambi di corpo e le posizioni
// prima/dopo sono nel log completo [OSS_VIS], inclusi i casi incerti.
static int32 GOssV = 0; static FAutoConsoleVariableRef GOssCv(TEXT("gola.Osserva"), GOssV, TEXT("1 = annota scatti e cambi di personaggio nel log di gioco"));
int32 GOssFotoFrame = -100;   // fotogramma in cui si e chiesta una foto: lo scatto che segue e colpa della foto, non del gioco
static void GolaOsservatore(UWorld* W, APlayerController* PC, float Tgioco) {
	if (!W || !PC || !PC->PlayerCameraManager) return;
	static TArray<FString> OLog; static float AccT = 0.f, Peggio = 0.f; static int32 Frames = 0, Scatti = 0, ScattiTot = 0, Pop = 0; static TArray<float> Tempi;
	auto ONote = [&](const FString& L) { OLog.Add(FString::Printf(TEXT("[%6.1fs] %s"), Tgioco, *L)); UE_LOG(LogTemp, Warning, TEXT("[OSSERVA] %s"), *L);
		if (OLog.Num() % 10 == 1 || L.StartsWith(TEXT("==="))) FFileHelper::SaveStringArrayToFile(OLog, *(FPaths::ProjectSavedDir() / TEXT("osservatore.txt")), FFileHelper::EEncodingOptions::ForceUTF8); };
	if (OLog.Num() == 0) ONote(TEXT("=== OSSERVATORE — ") + FDateTime::Now().ToString());
    static const bool bOssMisura = FParse::Param(FCommandLine::Get(), TEXT("senzafoto"));
    static const bool bOssProfila = !bOssMisura && !FParse::Param(FCommandLine::Get(), TEXT("novideo"));
    if (bOssProfila)
    {
	{ static bool bMzProf = false; if (!bMzProf && Tgioco > 40.f && GEngine) { bMzProf = true; GEngine->Exec(W, TEXT("profilegpu")); ONote(TEXT("ProfileGPU lanciato (risultato nel registro del gioco)")); } }
	{ static int32 MzSt = 0; if (GEngine && MzSt == 0 && Tgioco > 55.f && !FParse::Param(FCommandLine::Get(), TEXT("foto"))) { MzSt = 1; GEngine->Exec(W, TEXT("stat game")); } else if (GEngine && MzSt == 1 && Tgioco > 60.f) { MzSt = 2; GEngine->Exec(W, TEXT("stat dumpave -num=120 -ms=0.25")); ONote(TEXT("statistiche del thread di gioco nel registro (stat dumpave)")); } else if (GEngine && MzSt == 2 && Tgioco > 72.f) { MzSt = 3; GEngine->Exec(W, TEXT("stat none")); } }   /* (21 nov) la tabella di stat game restava sullo schermo e copriva tutte le foto */
    }
    const float Dv = (float)FApp::GetDeltaTime();
    const FVector Cam = PC->PlayerCameraManager->GetCameraLocation();
	const bool bColpaFoto = GFrameCounter - (uint64)FMath::Max(0, GOssFotoFrame) <= 1;
	if (Tgioco > 5.f && !bColpaFoto) { Frames++; AccT += Dv; Tempi.Add(Dv); Peggio = FMath::Max(Peggio, Dv);
		if (Dv > 0.05f) { Scatti++; ScattiTot++; UE_LOG(LogTemp, Display, TEXT("[OSS_SCATTO] frame=%llu ms=%.2f t=%.3f x=%.0f y=%.0f z=%.0f"),
            GFrameCounter, Dv * 1000.f, Tgioco, Cam.X, Cam.Y, Cam.Z);
            if (Scatti <= 12) ONote(FString::Printf(TEXT("SCATTO %.0f ms a (%.0f,%.0f,%.0f)"), Dv * 1000.f, Cam.X, Cam.Y, Cam.Z)); } }
	if (AccT >= 10.f && Frames > 0) { Tempi.Sort(); const float P99 = Tempi[FMath::Clamp((int32)(Tempi.Num() * 0.99f), 0, Tempi.Num() - 1)];
		{ static bool bMzProf2 = false; if (bOssProfila && !bMzProf2 && Tgioco > 60.f && AccT > 0.f && Frames / AccT < 30.f && GEngine) { bMzProf2 = true; GEngine->Exec(W, TEXT("profilegpu")); ONote(FString::Printf(TEXT("ProfileGPU nel tratto lento (%.0f fps) a %s"), Frames / AccT, *Cam.ToCompactString())); } }   /* (22 nov) il profilo a 40 s cadeva nel tratto veloce */
		ONote(FString::Printf(TEXT("=== 10 s: %.0f fps medi, 99%% sotto %.0f ms, peggiore %.0f ms, scatti >50 ms: %d (totale %d), popping totale %d"), Frames / AccT, P99 * 1000.f, Peggio * 1000.f, Scatti, ScattiTot, Pop));
		AccT = 0.f; Frames = 0; Scatti = 0; Peggio = 0.f; Tempi.Reset(); }
    Pop += GolaOssEventi(W, PC, Tgioco);

    // Seconda sessione dedicata alle immagini. Un intervallo corto a cavallo
    // del difetto, con un tetto di 40 richieste. Non si cattura durante la misura.
    static const float InizioOssFoto = []()
    {
        float Inizio = -1.f;
        FParse::Value(FCommandLine::Get(), TEXT("ossfoto="), Inizio);
        return Inizio;
    }();
    if (!bOssMisura && InizioOssFoto >= 0.f && Tgioco >= InizioOssFoto &&
        Tgioco < InizioOssFoto + 10.f && !FScreenshotRequest::IsScreenshotRequested())
    {
        static float ProssimaFoto = 0.f;
        static int32 NumeroFoto = 0;
        if (Tgioco >= ProssimaFoto && NumeroFoto < 40)
        {
            const FString Nome = FString::Printf(TEXT("oss_%03d_%llu.png"), NumeroFoto++, GFrameCounter);
            static const FString Cartella = FPaths::ProjectSavedDir() / TEXT("Foto") / TEXT("Osservatore") / FDateTime::Now().ToString(TEXT("%Y%m%d_%H%M%S"));
            IFileManager::Get().MakeDirectory(*Cartella, true);
            GOssFotoFrame = int32(GFrameCounter);
            FScreenshotRequest::RequestScreenshot(Cartella / Nome, true, false);
            UE_LOG(LogTemp, Display, TEXT("[OSS_FOTO] richiesta=%s frame=%llu t=%.3f"), *Nome, GFrameCounter, Tgioco);
            ProssimaFoto = Tgioco + 0.25f;
        }
    }
}
void GolaOsservatoreTick(UWorld* W, APlayerController* PC, float T) { static const bool bCmd = FParse::Param(FCommandLine::Get(), TEXT("camminata")) || FParse::Param(FCommandLine::Get(), TEXT("osserva")); if (GOssV || bCmd) GolaOsservatore(W, PC, T); }

static FAutoConsoleCommandWithWorld GolaCollaudoCmd(TEXT("gola.Collaudo"), TEXT("Prova automatica di tutti i comandi e sistemi"),
	FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* W) { if (AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(W, 0))) { if (P->UIState != 3) P->StartPlay(); P->StartSelfTest(); } }));

#include "GolaProvaCuore83.inl"
namespace {
	struct FTestState { FGolaProvaCuore83 Cuore; int32 Phase = 0; FString Npc; FVector Pos; float Yaw = 0; float Stam = 0; int32 Pot = 0, Acq = 0; float HP = 0; TWeakObjectPtr<AGolaFoe> Foe; float FoeHP = 0; TWeakObjectPtr<AGolaChest> Chest; int32 Ok = 0, Ko = 0; int32 Acq2 = 0; float Z0 = 0, Z1 = 0; FString Txt; };
	FTestState GT; float P_SeteStart = 0.f;
}

// -fotozonapiano: una parete può separare la camera a distanza fissa dal soggetto.
// Alcune piante inseriscono A/L fra gli arredi senza registrarli come gruppo.
static AActor* GolaFotoArredoZona(const AGolaGameMode& MzGM, bool bMzLume, bool bMzGruppo, const FVector& MzPunto)
{
    const FName MzNome(bMzLume ? TEXT("SM_LumeCenere") : TEXT("SM_AltareCenere"));
    const FName MzKit(bMzLume ? TEXT("SM_CandleHolder_Iron") : TEXT("SM_Alter"));
    for (AActor* MzAttore : MzGM.FloorActors)
    {
        if (!IsValid(MzAttore) || MzAttore->IsHidden()) continue;
        if (bMzGruppo && FVector::DistSquared2D(MzAttore->GetActorLocation(), MzPunto) > 25.) continue;
        const AStaticMeshActor* MzStatico = Cast<AStaticMeshActor>(MzAttore);
        if (!MzStatico || !MzStatico->GetStaticMeshComponent()) continue;
        const UStaticMesh* MzMesh = MzStatico->GetStaticMeshComponent()->GetStaticMesh();
        if (MzMesh && (MzMesh->GetFName() == MzNome || MzMesh->GetFName() == MzKit)) return MzAttore;
    }
    return nullptr;
}

static bool GolaFotoOcchiPiano(AGolaGameMode& MzGM, const UCharacterMovementComponent* MzMovimento,
    const FVector& MzBase, float MzYaw, bool bMzQuotaFissa, bool bMzAffaccio, AActor* MzArredo,
    FVector& MzCamera, FRotator& MzSguardo)
{
    UWorld* MzMondo = MzGM.GetWorld();
    if (!MzMondo || !MzMovimento || MzBase.ContainsNaN() || !FMath::IsFinite(MzYaw)
        || MzBase.GetAbsMax() > 1.e7 || !FMath::IsFinite(MzGM.Tile) || MzGM.Tile < 1.f || MzGM.MapN <= 0) return false;

    const FVector MzMira = MzBase + FVector(0., 0., 105.);
    const FCollisionShape MzIngombro = FCollisionShape::MakeCapsule(35.f, 84.f);
    const FCollisionShape MzLente = FCollisionShape::MakeSphere(18.f);
    FCollisionQueryParams MzVista;
    // Si può guardare il lume stesso. Il suo ingombro resta attivo per i piedi e il corpo.
    if (MzArredo) MzVista.AddIgnoredActor(MzArredo);
    FCollisionQueryParams MzDettaglio = MzVista;
    MzDettaglio.bTraceComplex = true;
    // Il parapetto invisibile degli affacci blocca Visibility, ma lascia passare Camera.
    const ECollisionChannel MzCanale = bMzAffaccio ? ECC_Camera : ECC_Visibility;

    // Prima la direzione richiesta, poi angoli alternati fino al lato opposto.
    // Per un singolo arredo si parte più vicini, così è leggibile a 960x540.
    const double MzDistanze[] = {900., 650., 460., 330., 240.};
    for (int32 MzIndice = 0; MzIndice < 24; ++MzIndice)
    {
        const int32 MzDelta = ((MzIndice + 1) / 2) * (MzIndice % 2 ? 15 : -15);
        const FVector MzDir = FRotator(0., FRotator::NormalizeAxis(MzYaw) + MzDelta, 0.).Vector();
        for (const double MzDistanza : MzDistanze)
        {
            if (MzArredo && MzDistanza > 460.) continue;
            FVector MzPiede = MzBase - MzDir * MzDistanza;
            // Le tane a quota esplicita possono trovarsi fuori dalla griglia del piano.
            const FIntPoint MzCella(FMath::RoundToInt(MzPiede.X / MzGM.Tile) + MzGM.MapN / 2,
                FMath::RoundToInt(MzPiede.Y / MzGM.Tile) + MzGM.MapN / 2);
            if (MzGM.IsVoid(MzCella)) continue;
            const bool bMzInMappa = MzGM.Walk(MzCella);
            if (!bMzInMappa && !bMzQuotaFissa) continue;
            if (!bMzQuotaFissa) MzPiede.Z = GolaRilievoQuota(MzPiede.X, MzPiede.Y);
            const FVector MzSonda(0., 0., 70.);
            FHitResult MzSuolo;
            if (!MzMondo->LineTraceSingleByChannel(MzSuolo, MzPiede + MzSonda, MzPiede - MzSonda, ECC_Pawn)
                || !MzSuolo.IsValidBlockingHit() || !MzMovimento->IsWalkable(MzSuolo)
                || FMath::Abs(MzSuolo.ImpactPoint.Z - MzPiede.Z) > 40.) continue;
            if (!bMzInMappa && (!MzSuolo.GetActor() || !MzSuolo.GetActor()->ActorHasTag(TEXT("StanzaBoss")))) continue;

            const FVector MzOcchi = MzSuolo.ImpactPoint + FVector(0., 0., 170.);
            const FRotator MzVerso = (MzMira - MzOcchi).Rotation();
            if (FMath::Abs(MzVerso.Pitch) > 35.) continue;
            if (MzMondo->OverlapBlockingTestByChannel(MzSuolo.ImpactPoint + FVector(0., 0., 100.),
                    FQuat::Identity, ECC_Pawn, MzIngombro)
                || MzMondo->OverlapBlockingTestByChannel(MzOcchi, FQuat::Identity, MzCanale, MzLente)
                || MzMondo->SweepTestByChannel(MzOcchi, MzMira, FQuat::Identity, MzCanale, MzLente, MzVista)
                || MzMondo->LineTraceTestByChannel(MzOcchi, MzMira, MzCanale, MzDettaglio)) continue;

            // Evita anche la fessura fra due muri che lascerebbe libero solo il centro.
            const FVector MzLato(-MzDir.Y * 55., MzDir.X * 55., 0.);
            if (MzMondo->LineTraceTestByChannel(MzOcchi, MzMira + MzLato, MzCanale, MzDettaglio)
                || MzMondo->LineTraceTestByChannel(MzOcchi, MzMira - MzLato, MzCanale, MzDettaglio)) continue;

            MzCamera = MzOcchi;
            MzSguardo = MzVerso;
            return true;
        }
    }
    return false;
}

// ---------------- FOTO: giro di inquadrature salvate in Saved/Foto (per controllare la grafica senza guardare a mano) ----------------
static FAutoConsoleCommandWithWorld GolaFotoCmd(TEXT("gola.Foto"), TEXT("Giro di foto automatiche in Saved/Foto"),
	FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* W) { if (AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(W, 0))) P->StartPhotoTour(); }));
void AGolaCharacter::StartPhotoTour() { PhotoStep = 0; PhotoT = 0.f; bPhotoPrepared = false; }
void AGolaCharacter::PhotoTick(float Dt) {
	PhotoT += Dt;
	APlayerController* PC = Cast<APlayerController>(GetController()); if (!PC) return;
	AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this));
	auto Shot = [&](const TCHAR* Name) { if (FCString::Strstr(Name, TEXT("09_piazza")) || FCString::Strstr(Name, TEXT("11_piano1")) || FCString::Strstr(Name, TEXT("funghi_2"))) if (GEngine) GEngine->Exec(GetWorld(), TEXT("ProfileGPU"));   /* (14 nov) costo GPU per passaggio nel log */
		FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Foto") / FString(Name) + TEXT(".png"), true, false); UE_LOG(LogTemp, Warning, TEXT("[FOTO] %s"), Name);
		if (FParse::Param(FCommandLine::Get(), TEXT("fotodiag"))) { /* (21 nov) -fotodiag: griglia 8x5 di raggi dalla camera, nel registro cosa c'è in ogni punto dello scatto e con che materiale ([FOTODIAG] x% y%) */
			int32 MzVx = 0, MzVy = 0; PC->GetViewportSize(MzVx, MzVy); FCollisionQueryParams MzQ(SCENE_QUERY_STAT(FotoDiag), true); MzQ.AddIgnoredActor(this);
			for (int32 gy = 0; gy < 5; gy++) for (int32 gx = 0; gx < 8; gx++) { FVector MzO, MzD; if (!PC->DeprojectScreenPositionToWorld(MzVx * (gx + 0.5f) / 8.f, MzVy * (gy + 0.5f) / 5.f, MzO, MzD)) continue;
				FHitResult MzH; if (!GetWorld()->LineTraceSingleByChannel(MzH, MzO, MzO + MzD * 60000.f, ECC_Visibility, MzQ)) continue; UPrimitiveComponent* MzC = MzH.GetComponent(); if (!MzC) continue;
				UMaterialInterface* MzM = MzC->GetMaterial(0); const UStaticMeshComponent* MzS = Cast<UStaticMeshComponent>(MzC);
				UE_LOG(LogTemp, Warning, TEXT("[FOTODIAG] %s x%d y%d: %s [%s] scala %s pos %s / %s / mesh %s / materiale %s (padre %s) a %.0f m"), Name, (gx * 100 + 50) / 8, (gy * 100 + 50) / 5, *GetNameSafe(MzC->GetOwner()), MzC->GetOwner() && MzC->GetOwner()->Tags.Num() ? *MzC->GetOwner()->Tags[0].ToString() : TEXT("-"), *MzC->GetComponentScale().ToCompactString(), *MzC->GetComponentLocation().ToCompactString(), *MzC->GetName(),
					MzS && MzS->GetStaticMesh() ? *MzS->GetStaticMesh()->GetName() : TEXT("-"), *GetNameSafe(MzM), MzM && MzM->GetMaterial() ? *MzM->GetMaterial()->GetName() : TEXT("-"), MzH.Distance / 100.f); } } };
	auto FreeCam = [&](FVector L, FRotator R) { if (!PhotoCam) PhotoCam = GetWorld()->SpawnActor<ACameraActor>(L, R); PhotoCam->SetActorLocationAndRotation(L, R); PC->SetViewTarget(PhotoCam); };
	auto Mine = [&]() { PC->SetViewTarget(this); };
#if !UE_BUILD_SHIPPING
	// -foto -fotocomparsa -storia=varro. Usa l'interazione di gioco e lo slot di collaudo.
	if (GM && FParse::Param(FCommandLine::Get(), TEXT("fotocomparsa")))
	{
		auto FineComparsa = [&](const TCHAR* Esito)
		{
			UE_LOG(LogTemp, Display, TEXT("[COMPARSA] %s"), Esito);
			PhotoStep = -1;
			PC->ConsoleCommand(TEXT("quit"));
		};
		if (PhotoStep == 0)
		{
			if (UIState == 2) CloseCreator(true); else if (UIState != 3) StartPlay();
			GM->CloseMenu();
			if (GM->CurrentFloor > 0) GM->EnterCity();
			GM->World.Hour = 12.f;
			bGodMode = true;
			PhotoStep = 1;
			PhotoT = 0.f;
			return;
		}
		if (PhotoStep == 3)
		{
			if (PhotoT >= 1.5f) FineComparsa(TEXT("PASS Corrado Varro visibile e dialogo aperto"));
			return;
		}
		FInteractable* MzVarro = GM->Interactables.FindByPredicate([](const FInteractable& It)
		{
			return It.Kind == TEXT("sto_npc:varro:varro_padre") && IsValid(It.Actor) && !It.Actor->IsHidden();
		});
		if (!MzVarro)
		{
			if (PhotoT > 35.f) FineComparsa(TEXT("FAIL Corrado non visibile"));
			return;
		}
		ASkeletalMeshActor* MzCorpo = Cast<ASkeletalMeshActor>(MzVarro->Actor);
		USkeletalMeshComponent* MzMesh = MzCorpo ? MzCorpo->GetSkeletalMeshComponent() : nullptr;
		if (!MzMesh || !MzMesh->GetSkeletalMeshAsset() || !MzMesh->GetAnimInstance() || !MzMesh->IsVisible())
		{
			FineComparsa(TEXT("FAIL corpo o animatore"));
			return;
		}
		if (PhotoStep == 1)
		{
			const FVector MzCentro = MzMesh->Bounds.Origin;
			const FVector MzDa = MzCentro + MzCorpo->GetActorRightVector() * 240.f + FVector(0,0,45);
			SetActorHiddenInGame(true);
			FreeCam(MzDa, (MzCentro - MzDa).Rotation());
			PhotoStep = 2;
			PhotoT = 0.f;
			return;
		}
		if (PhotoT < 4.f) return;
		const FVector MzPos = MzCorpo->GetActorLocation();
		SetActorLocation(MzPos + FVector(85,0,90), false, nullptr, ETeleportType::TeleportPhysics);
		PC->SetControlRotation(FRotator(0,180,0));
		GM->FocusActor.Reset();
		if (GM->FocusInteractable(this) != MzVarro || GM->DlgNode >= 0)
		{
			FineComparsa(TEXT("FAIL bersaglio o conversazione gia aperta"));
			return;
		}
		GM->Interact(this);
		if (GM->CurDlg.Id != TEXT("sto_varro") || GM->DlgNode != 0 || !GM->CurDlg.Nodes.IsValidIndex(0)
			|| GM->CurDlg.Nodes[0].Line.IsEmpty() || GM->CurDlg.Nodes[0].Choices.IsEmpty())
		{
			FineComparsa(TEXT("FAIL dialogo senza testo o scelte"));
			return;
		}
		Shot(TEXT("comparsa_varro"));
		PhotoStep = 3;
		PhotoT = 0.f;
		return;
	}
#endif
	// -foto -fotoarte: controllo nella citta e su una casella reale, nel salvataggio di prova.
	if (GM && FParse::Param(FCommandLine::Get(), TEXT("fotoarte"))) {
		static TWeakObjectPtr<AGolaChest> MzProvaCassa;
		static TWeakObjectPtr<AGolaFoe> MzProvaMimic;
		if (PhotoStep >= 7) { PhotoStep = -1; UE_LOG(LogTemp, Display, TEXT("[FOTO] FINE arte")); PC->ConsoleCommand(TEXT("quit")); return; }
		bGodMode = true;
		if (!bPhotoPrepared) {
			bPhotoPrepared = true;
			if (PhotoStep == 0) {
				if (UIState == 2) CloseCreator(true); else if (UIState != 3) StartPlay();
				GM->CloseMenu();
				if (GM->CurrentFloor > 0) GM->EnterCity();
			} else if (PhotoStep <= 2) {
				extern float GolaTerrenoAltezza(float X, float Y);
				const FVector MzCentro(-1200, 200, GolaTerrenoAltezza(-1200, 200) + 300);
				const FVector MzDa = MzCentro + (PhotoStep == 1 ? FVector(1800, -1800, 2250) : FVector(1250, -1530, 420));
				FreeCam(MzDa, (MzCentro - MzDa).Rotation());
			} else if (PhotoStep == 3) {
				GM->EnterFloor(1);
				Mine();
			} else if (PhotoStep == 4) {
				// La lanterna e la luce di riempimento appartengono al giocatore.
				// Inquadrare la cassa davanti a lui evita di spegnerle nascondendo l'intero attore.
				const FVector MzPos = GetActorLocation() - FVector(143, 232, GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
				MzProvaCassa = GetWorld()->SpawnActor<AGolaChest>(MzPos + FVector(0, 0, 40), FRotator::ZeroRotator);
				if (MzProvaCassa.IsValid()) MzProvaCassa->Setup(true, 1, false);
				const FVector MzDa = MzPos + FVector(105, 170, 114);
				FreeCam(MzDa, (MzPos + FVector(0, 0, 48) - MzDa).Rotation());
			} else if (PhotoStep == 5 && MzProvaCassa.IsValid()) {
				MzProvaCassa->Content = EChestContent::Trap;
				MzProvaCassa->Open(this, 2);
			} else if (PhotoStep == 6 && MzProvaCassa.IsValid() && GM->Mobs.Num()) {
				const FVector MzPerno = MzProvaCassa->GetActorLocation();
				MzProvaCassa->Destroy();
				const FTransform MzT(FRotator(0, 90, 0), MzPerno + FVector(0, 0, 50));
				MzProvaMimic = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), MzT, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
				if (MzProvaMimic.IsValid()) {
					FGolaMobDef MzMostro = GM->Mobs[0];
					MzMostro.Name = TEXT("Mimic");
					MzMostro.Scale = 1.f;
					MzProvaMimic->Init(MzMostro, 1, false);
					MzProvaMimic->FinishSpawning(MzT);
					MzProvaMimic->GetCharacterMovement()->DisableMovement();
					MzProvaMimic->SetActorEnableCollision(false);
					MzProvaMimic->SetActorTickEnabled(false);
					MzProvaMimic->PlayAnim(TEXT("Attack"), false, 0.6f);
					MzProvaMimic->GetMesh()->SetPlayRate(0.35f);
				}
			}
			PhotoT = 0.f;
		}
		const float MzAttesa = PhotoStep == 0 ? 8.f : PhotoStep == 6 ? 0.95f : PhotoStep == 3 ? 6.f : 3.f;
		if (PhotoStep > 0 && PhotoT >= MzAttesa && PhotoT - Dt < MzAttesa) {
			if (PhotoStep == 3 && GetMesh())
            {
                const auto* MzPg = GetMesh();
                FBox MzPoseBounds(ForceInit);
                for (const FTransform& MzPoseBone : MzPg->GetComponentSpaceTransforms())
                    MzPoseBounds += MzPg->GetComponentTransform().TransformPosition(MzPoseBone.GetLocation());
                if (MzPoseBounds.IsValid)
                {
                    UE_LOG(LogTemp, Display, TEXT("[ARTE] scheletro_cm=%s centro_relativo=%s anim=%s mesh_nascosta=%d rendering=%d"),
                        *MzPoseBounds.GetSize().ToString(), *(MzPoseBounds.GetCenter() - GetActorLocation()).ToString(),
                        *PlayerAnimCur, int32(MzPg->bHiddenInGame), int32(MzPg->WasRecentlyRendered(0.5f)));
                }
                UE_LOG(LogTemp, Display, TEXT("[ARTE] protagonista=%s visibile=%d nascosto=%d attore=%d posa=%d ingombro=%s"),
                    *GetNameSafe(MzPg->GetSkeletalMeshAsset()), int32(MzPg->IsVisible()), int32(bBodyHidden),
                    int32(IsHidden()), MzPg->GetComponentSpaceTransforms().Num(), *MzPg->Bounds.BoxExtent.ToString());
            }
            if (PhotoStep == 5 && MzProvaCassa.IsValid()) UE_LOG(LogTemp, Display, TEXT("[ARTE] angolo coperchio %.1f"), MzProvaCassa->Lid->GetAttachParent()->GetRelativeRotation().Roll);
			Shot(*FString::Printf(TEXT("arte_%02d"), PhotoStep));
		}
		if (PhotoT >= MzAttesa + 0.6f) { PhotoStep++; PhotoT = 0.f; bPhotoPrepared = false; }
		return;
	}
	const float Wt = 2.5f;   // attesa prima di ogni scatto (streaming, ombre)
	// (15 nov) -foto -fotocieli: il giro dei CIELI. Per ogni strato entra in un piano a cielo aperto e scatta verso il sole e verso l'affaccio più vicino.
	// (20 nov) -foto -fotomh: il corpo e il volto modello di MetaHuman (dal plugin) nel camerino, accanto al corpo attuale. Fronte, lato, dietro.
	if (FParse::Param(FCommandLine::Get(), TEXT("fotomh")) && GM) {
		static TWeakObjectPtr<AActor> MzMh;
		if (PhotoStep >= 4) { Mine(); EnterCreatorStage(false); PhotoStep = -1; UE_LOG(LogTemp, Warning, TEXT("[FOTO] FINE")); PC->ConsoleCommand(TEXT("quit")); return; }
		bGodMode = true;
		if (!bPhotoPrepared) { bPhotoPrepared = true;
			if (PhotoStep == 0) { if (UIState == 2) CloseCreator(true); else if (UIState != 3) StartPlay(); GM->CloseMenu(); EnterCreatorStage(true);
				USkeletalMesh* Bd = LoadObject<USkeletalMesh>(nullptr, TEXT("/MetaHumanCharacter/Body/IdentityTemplate/SKM_Body.SKM_Body"));
				USkeletalMesh* Fc = LoadObject<USkeletalMesh>(nullptr, TEXT("/MetaHumanCharacter/Face/SKM_Face.SKM_Face"));
				UE_LOG(LogTemp, Warning, TEXT("[MH] corpo %s volto %s"), *GetNameSafe(Bd), *GetNameSafe(Fc));
				if (Bd) { AActor* A = GetWorld()->SpawnActor<AActor>(GetActorLocation() + FVector(0.f, 150.f, -92.f), FRotator::ZeroRotator);
					USkeletalMeshComponent* B = NewObject<USkeletalMeshComponent>(A, TEXT("Corpo")); A->SetRootComponent(B); B->SetSkeletalMesh(Bd); B->RegisterComponent(); A->SetActorLocation(GetActorLocation() + FVector(0.f, 150.f, -92.f));
					if (Fc) { USkeletalMeshComponent* F = NewObject<USkeletalMeshComponent>(A, TEXT("Volto")); F->SetSkeletalMesh(Fc); F->SetupAttachment(B); F->RegisterComponent(); F->SetLeaderPoseComponent(B); }
					FBox Bx = A->GetComponentsBoundingBox(true); UE_LOG(LogTemp, Warning, TEXT("[MH] ingombro %s"), *Bx.ToString()); MzMh = A; } }
			const FVector C = GetActorLocation() + FVector(0.f, 75.f, 0.f); const float Ang = PhotoStep == 1 ? 0.f : PhotoStep == 2 ? 90.f : 180.f;
			const FVector MzCm = C + FRotator(0.f, Ang, 0.f).RotateVector(FVector(330.f, 0.f, 10.f)); if (PhotoStep > 0) FreeCam(MzCm, (C - MzCm).Rotation()); }
		const float Attesa = PhotoStep == 0 ? 6.f : 2.5f;
		if (PhotoStep > 0 && PhotoT >= Attesa && PhotoT - Dt < Attesa) Shot(*FString::Printf(TEXT("mh_%d"), PhotoStep));
		if (PhotoT >= Attesa + 0.6f) { PhotoStep++; PhotoT = 0.f; bPhotoPrepared = false; }
		return;
	}
	// (20 nov) -foto -fotofolla: otto cittadini della folla da vicino (2,5 m, altezza del viso). Brendon: "tutti grigi, senza occhi, oggetti incastrati nel corpo,
	// alcuni senza texture, un cilindro immobile che era un cittadino". Il registro scrive mesh, materiali e scala di ognuno ([FOLLA]).
	// (21 nov) -foto -fotozona=X,Y[,Altezza]: una zona della citta dall'alto (zona_1), di sbieco (zona_2) e ad altezza d'occhi da sud (zona_3): per capire percorsi e blocchi
	{ static FString MzZona; static bool bMzZ = FParse::Value(FCommandLine::Get(), TEXT("fotozona="), MzZona, false);   /* false: non fermarsi alla virgola */
	  if (bMzZ && GM) { TArray<FString> MzZs; MzZona.ParseIntoArray(MzZs, TEXT(";")); if (MzZs.Num() == 0) MzZs.Add(MzZona); const int32 MzZi = FMath::Clamp((FMath::Max(PhotoStep, 1) - 1) / 3, 0, MzZs.Num() - 1); const int32 MzSub = PhotoStep <= 0 ? 0 : (PhotoStep - 1) % 3 + 1;   /* (22 nov) piu zone: X,Y,H;X2,Y2,H2 */
		  int32 MzPiano = 0; FParse::Value(FCommandLine::Get(), TEXT("fotozonapiano="), MzPiano);   /* (22 nov) -fotozonapiano=N: le zone in un piano del dungeon; come X si puo dare un simbolo della pianta (C, ~, *) */
		  // Nel dungeon X,Y,H,,Yaw mantiene la quota automatica e la direzione richiesta.
		  TArray<FString> MzP; MzZs[MzZi].ParseIntoArray(MzP, TEXT(","), MzPiano <= 0); float Zx = MzP.Num() > 0 ? FCString::Atof(*MzP[0]) : 0.f, Zy = MzP.Num() > 1 ? FCString::Atof(*MzP[1]) : 0.f; const float Zh = MzP.Num() > 2 && !MzP[2].IsEmpty() ? FCString::Atof(*MzP[2]) : 6000.f;
		  bool bMzCentroZona = false;
		  if (MzPiano > 0 && MzP.Num() > 0 && !MzP[0].IsEmpty() && !MzP[0].IsNumeric() && MzP[0] != TEXT("EID")) { extern void GolaSezioniGruppi(TCHAR, float, TArray<FVector2D>&, TArray<float>&); TArray<FVector2D> MzG; TArray<float> MzRg; GolaSezioniGruppi(MzP[0][0], 400.f, MzG, MzRg); if (MzG.Num()) { bMzCentroZona = true; Zx = MzG[0].X; Zy = MzG[0].Y; } }
		  if (MzPiano > 0 && MzP.Num() > 0 && MzP[0] == TEXT("AFF") && GM->BuchiVuoto.Num()) { const FVector2D MzBc = GM->BuchiVuoto[0].GetCenter(); const FVector MzAw = GM->TileToWorld(FIntPoint(FMath::FloorToInt(MzBc.X), FMath::FloorToInt(MzBc.Y))); Zx = MzAw.X; Zy = MzAw.Y; }   /* (24 nov) X=AFF: il primo affaccio del piano */
		  if (MzP.Num() > 0 && MzP[0] == TEXT("EID")) { extern FVector GEidolonPrimo; Zx = GEidolonPrimo.X; Zy = GEidolonPrimo.Y; }   /* (18 dic) il primo modello di Simone del piano (le posizioni cambiano a ogni partita) */
		if (PhotoStep > 3 * MzZs.Num()) { PhotoStep = -1; UE_LOG(LogTemp, Warning, TEXT("[FOTO] FINE")); PC->ConsoleCommand(TEXT("quit")); return; }
		bGodMode = true;
		if (!bPhotoPrepared) { bPhotoPrepared = true;
			AActor* MzArredoZona = nullptr;
			if (PhotoStep > 0 && MzPiano > 0 && MzP.Num() && (MzP[0] == TEXT("L") || MzP[0] == TEXT("A")))
			{
				MzArredoZona = GolaFotoArredoZona(*GM, MzP[0] == TEXT("L"), bMzCentroZona, FVector(Zx, Zy, 0.));
				if (!bMzCentroZona)
				{
					if (!MzArredoZona)
					{
						UE_LOG(LogTemp, Warning, TEXT("[ZONA_OCCHI] KO zona=%d arredo %s assente"), MzZi + 1, *MzP[0]);
						PhotoStep = (MzZi + 1) * 3 + 1;
						PhotoT = 0.f;
						bPhotoPrepared = false;
						return;
					}
					const FVector MzPosArredo = MzArredoZona->GetActorLocation();
					Zx = static_cast<float>(MzPosArredo.X);
					Zy = static_cast<float>(MzPosArredo.Y);
					UE_LOG(LogTemp, Display, TEXT("[ZONA_OCCHI] zona=%d arredo=%s senza gruppo"), MzZi + 1, *GetNameSafe(MzArredoZona));
				}
			}
			extern float GolaRilievoQuota(float X, float Y); extern float GolaTerrenoAltezza(float X, float Y); const float Zt = MzP.Num() > 3 && !MzP[3].IsEmpty() ? FCString::Atof(*MzP[3]) : (MzPiano > 0 ? GolaRilievoQuota(Zx, Zy) : GolaTerrenoAltezza(Zx, Zy));   /* (18 dic) 4o valore: quota del suolo data a mano (le tane non hanno la quota del rilievo) */
			if (PhotoStep == 0) { if (UIState == 2) CloseCreator(true); else if (UIState != 3) StartPlay(); GM->CloseMenu(); if (MzPiano > 0) GM->EnterFloor(MzPiano); else if (GM->CurrentFloor > 0) GM->EnterCity(); }
			else if (MzSub == 1) { FreeCam(FVector(Zx, Zy, Zt + Zh), FRotator(-89.f, 0.f, 0.f)); FString MzCmd; if (FParse::Value(FCommandLine::Get(), TEXT("fotocmd="), MzCmd, false)) { TArray<FString> MzCs; MzCmd.ParseIntoArray(MzCs, TEXT(";")); for (const FString& Cc : MzCs) PC->ConsoleCommand(Cc.Replace(TEXT("_"), TEXT(" "))); } }   /* -fotocmd=showflag.fog_0;r.X_1 : comandi prima degli scatti */
			else if (MzSub == 2) { const FVector C(Zx - Zh * 0.5f, Zy - Zh * 0.5f, Zt + Zh * 0.45f); FreeCam(C, (FVector(Zx, Zy, Zt) - C).Rotation()); }
			else if (MzPiano > 0)
			{
				const float MzYawOcchi = MzP.Num() > 4 && !MzP[4].IsEmpty() ? FCString::Atof(*MzP[4]) : 90.f;
				const bool bMzQuotaOcchi = MzP.Num() > 3 && !MzP[3].IsEmpty();
				const bool bMzVistaAffaccio = MzP.Num() > 0 && MzP[0] == TEXT("AFF");
				FVector MzCameraZona;
				FRotator MzSguardoZona;
				if (!GolaFotoOcchiPiano(*GM, GetCharacterMovement(), FVector(Zx, Zy, Zt), MzYawOcchi,
					bMzQuotaOcchi, bMzVistaAffaccio, MzArredoZona, MzCameraZona, MzSguardoZona))
				{
					UE_LOG(LogTemp, Warning, TEXT("[ZONA_OCCHI] KO zona=%d nessuna visuale libera per (%.0f,%.0f,%.0f)"), MzZi + 1, Zx, Zy, Zt);
					// Mai salvare la vista obliqua precedente sotto il nome dello scatto a terra.
					++PhotoStep;
					PhotoT = 0.f;
					bPhotoPrepared = false;
					return;
				}
				FreeCam(MzCameraZona, MzSguardoZona);
				UE_LOG(LogTemp, Display, TEXT("[ZONA_OCCHI] OK zona=%d camera=%s mira=%s yawRichiesto=%.1f yaw=%.1f pitch=%.1f"),
					MzZi + 1, *MzCameraZona.ToCompactString(), *FVector(Zx, Zy, Zt + 105.).ToCompactString(),
					MzYawOcchi, MzSguardoZona.Yaw, MzSguardoZona.Pitch);
			}
			else
			{
				const float MzDist = 2500.f;
				const float MzYaw = MzP.Num() > 4 ? FCString::Atof(*MzP[4]) : 90.f;
				const FVector MzDir = FRotator(0.f, MzYaw, 0.f).Vector();
				const FVector C(Zx - MzDir.X * MzDist, Zy - MzDir.Y * MzDist,
					GolaTerrenoAltezza(Zx - MzDir.X * MzDist, Zy - MzDir.Y * MzDist) + 170.f);
				FreeCam(C, FRotator(-3.f, MzYaw, 0.f));
			}
		}
		const float Attesa = PhotoStep == 0 ? 10.f : 3.f;
		if (PhotoStep > 0 && PhotoT >= Attesa && PhotoT - Dt < Attesa) { if (PC->PlayerCameraManager) for (int32 Mk = 0; Mk < 4; Mk++) { const FVector MzC = PC->PlayerCameraManager->GetCameraLocation(); const FVector MzF = (PC->PlayerCameraManager->GetCameraRotation() + FRotator(-3.f - Mk * 4.f, 0.f, 0.f)).Vector(); FHitResult MzH; FCollisionQueryParams MzQ; MzQ.bTraceComplex = true;
			if (GetWorld()->LineTraceSingleByChannel(MzH, MzC, MzC + MzF * 30000.f, ECC_Visibility, MzQ) && MzH.GetComponent()) { const UStaticMeshComponent* MzS = Cast<UStaticMeshComponent>(MzH.GetComponent()); UE_LOG(LogTemp, Warning, TEXT("[ZONA] foto %d raggio %d: %s / %s / %s a %.0f m, quota %.0f"), PhotoStep, Mk, *GetNameSafe(MzH.GetActor()), *MzH.GetComponent()->GetName(), MzS && MzS->GetStaticMesh() ? *MzS->GetStaticMesh()->GetName() : TEXT("-"), MzH.Distance / 100.f, MzH.ImpactPoint.Z); } else UE_LOG(LogTemp, Warning, TEXT("[ZONA] foto %d raggio %d: niente"), PhotoStep, Mk); }
			Shot(*(MzZs.Num() > 1 ? FString::Printf(TEXT("zona%d_%d"), MzZi + 1, MzSub) : FString::Printf(TEXT("zona_%d"), MzSub))); }
		// Il primo scatto resta disponibile. Il confronto usa la stessa camera.
		const bool bMzDoppiaZona = PhotoStep > 0 && MzPiano > 0 && MzSub == 1
			&& FParse::Param(FCommandLine::Get(), TEXT("fotocarico"));
		const float MzUltimoScatto = Attesa + (bMzDoppiaZona ? 7.f : 0.f);
		if (bMzDoppiaZona)
		{
			const bool bMzPrimoScatto = PhotoT >= Attesa && PhotoT - Dt < Attesa;
			const bool bMzRiscontro = PhotoT >= MzUltimoScatto && PhotoT - Dt < MzUltimoScatto;
			if (bMzPrimoScatto || bMzRiscontro)
				UE_LOG(LogTemp, Display, TEXT("[ZONA_CARICO] zona=%d t=%.2f richieste=%d camera=%s"),
					MzZi + 1, PhotoT, IStreamingManager::Get().GetNumWantingResources(),
					PC->PlayerCameraManager ? *PC->PlayerCameraManager->GetCameraLocation().ToCompactString() : TEXT("assente"));
			if (bMzRiscontro && !bMzPrimoScatto)
				Shot(*FString::Printf(TEXT("zona%d_1_dopo"), MzZi + 1));
		}
		if (PhotoT >= MzUltimoScatto + 0.6f) { PhotoStep++; PhotoT = 0.f; bPhotoPrepared = false; }
		return; } }
	// (23 nov) -foto -fotomostro=Nome1,Nome2: ogni creatura di /Game/LaGola/Nemici nel camerino, con i suoi materiali: di fronte (Idle), di lato (Walk), da vicino e mentre attacca
	{ static FString MzMo; static bool bMzMo = FParse::Value(FCommandLine::Get(), TEXT("fotomostro="), MzMo, false); static TWeakObjectPtr<ASkeletalMeshActor> MzMa; static TWeakObjectPtr<AGolaFoe> MzFo; static TArray<FString> MzNomi;
	  if (bMzMo && GM) { if (MzNomi.Num() == 0) MzMo.ParseIntoArray(MzNomi, TEXT(","));
		const int32 MzI = PhotoStep <= 0 ? 0 : (PhotoStep - 1) / 5, MzSub = PhotoStep <= 0 ? 0 : (PhotoStep - 1) % 5;   /* 5 scatti: fermo, cammina, da vicino, attacco, e il mostro VERO del gioco accanto al personaggio */
		if (MzI >= MzNomi.Num()) { PhotoStep = -1; UE_LOG(LogTemp, Warning, TEXT("[FOTO] FINE")); PC->ConsoleCommand(TEXT("quit")); return; }
		bGodMode = true; static const FVector MzSt(-52000.f, -52000.f, 0.f);
		auto MzAnim = [&](const FString& N, const TCHAR* Clip) { UAnimSequence* S = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Nemici/%s/A_%s_%s.A_%s_%s"), *N, *N, Clip, *N, Clip), nullptr, LOAD_NoWarn | LOAD_Quiet);
			if (S && MzMa.IsValid()) {
#if WITH_EDITOR
				S->WaitOnExistingCompression(true); if (!S->IsCompressedDataValid()) return;
#endif
				S->AddToRoot(); MzMa->GetSkeletalMeshComponent()->PlayAnimation(S, true); } };
		if (!bPhotoPrepared) { bPhotoPrepared = true;
			if (PhotoStep == 0) { if (UIState == 2) CloseCreator(true); else if (UIState != 3) StartPlay(); GM->CloseMenu(); if (GM->CurrentFloor > 0) GM->EnterCity(); }
			else { const FString N = MzNomi[MzI];
				if (MzSub == 0) { EnterCreatorStage(true); if (MzMa.IsValid()) MzMa->Destroy(); if (MzFo.IsValid()) MzFo->Destroy();   /* il mostro vero dello scatto 5 non resta nelle foto del successivo */
					USkeletalMesh* Sk = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Nemici/%s/SK_%s.SK_%s"), *N, *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet);
					if (ASkeletalMeshActor* A = Sk ? GetWorld()->SpawnActor<ASkeletalMeshActor>(MzSt + FVector(0.f, 450.f, 0.f), FRotator(0.f, -90.f, 0.f)) : nullptr) { A->GetSkeletalMeshComponent()->SetSkeletalMesh(Sk); A->GetSkeletalMeshComponent()->SetAnimationMode(EAnimationMode::AnimationSingleNode); MzMa = A; { const float MzH = Sk->GetBounds().BoxExtent.Z * 2.f; if (MzH < 50.f) { A->SetActorScale3D(FVector(190.f / FMath::Max(MzH, 0.5f))); A->GetSkeletalMeshComponent()->SetForcedLOD(1); } }   /* primo piano: dettaglio pieno (i confini ingranditi spostavano la telecamera) */ }   /* modelli in metri (goblin Bento): portati a 1,9 m */
					UE_LOG(LogTemp, Warning, TEXT("[MOSTRO] %s: %s"), *N, MzMa.IsValid() ? TEXT("caricato") : TEXT("SK MANCANTE")); MzAnim(N, TEXT("Idle")); }
				else if (MzSub == 1) MzAnim(N, TEXT("Walk")); else if (MzSub == 3) MzAnim(N, TEXT("Attack1"));
				if (MzSub == 4) { if (MzMa.IsValid()) MzMa->Destroy(); const FString Nn = N.Replace(TEXT("_"), TEXT(" ")); const FGolaMobDef* Df = nullptr;
					extern FString GolaCreaturaPer(const FString&); for (const FGolaMobDef& Md : GM->Mobs) if (Md.Name == Nn || (!Df && GolaCreaturaPer(Md.Name) == N)) Df = &Md; for (const FGolaBossDef& Bd : GM->Bosses) if (!Df && Bd.Mob.Name == Nn) Df = &Bd.Mob;
					const FVector Pp = GetActorLocation(); const FTransform Tf(FRotator(0.f, 180.f, 0.f), Pp + FVector(0.f, 400.f, 150.f));
					if (Df) if (AGolaFoe* Fo = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), Tf)) { Fo->Init(*Df, 70, false); Fo->bHostile = false; Fo->FinishSpawning(Tf); MzFo = Fo;
						FVector Mn, Ex; Fo->GetActorBounds(true, Mn, Ex); const float Hh = FMath::Max(200.f, Ex.Z * 2.f); const FVector Mid = (Pp + Fo->GetActorLocation()) * 0.5f; const FVector Cl = Mid + FVector(Hh * 1.4f + 400.f, 0.f, Hh * 0.35f);
						FreeCam(Cl, (Mid + FVector(0.f, 0.f, Hh * 0.25f) - Cl).Rotation()); UE_LOG(LogTemp, Warning, TEXT("[MOSTRO] %s nel gioco: scala %.2f, alto %.0f cm"), *N, Fo->GetActorScale3D().X, Ex.Z * 2.f); }
					else UE_LOG(LogTemp, Warning, TEXT("[MOSTRO] %s: nessuna definizione nel gioco"), *N); }
				if (MzMa.IsValid() && MzSub < 4) { FVector Mn, Ex; MzMa->GetActorBounds(false, Mn, Ex); const float Hh = FMath::Max(80.f, Ex.Z * 2.f); const FVector Cc = Mn + FVector(0.f, 0.f, Ex.Z);
					const FVector Dir = MzSub != 0 ? FVector(1.f, 0.f, 0.f) : FVector(0.f, -1.f, 0.f); const float D = MzSub == 2 ? Hh * 0.15f + 90.f : Hh * 1.25f + 150.f;   /* il mostro guarda verso +X */
					FVector Tg = MzSub == 2 ? Cc + FVector(0.f, 0.f, Ex.Z * 0.45f) : Cc;
					if (MzSub == 2) { USkeletalMeshComponent* MzSc = MzMa->GetSkeletalMeshComponent(); TArray<FName> MzOssa; MzSc->GetBoneNames(MzOssa);   /* da vicino: la testa */
						for (const FName& Bo : MzOssa) if (Bo.ToString().Equals(TEXT("head"), ESearchCase::IgnoreCase) || Bo.ToString().EndsWith(TEXT("_Head"), ESearchCase::IgnoreCase)) { Tg = MzSc->GetBoneLocation(Bo); break; } } const FVector Cl = Tg + Dir * D + FVector(0.f, 0.f, MzSub == 2 ? 0.f : Hh * 0.1f); FreeCam(Cl, (Tg - Cl).Rotation()); } } }
		const float Attesa = PhotoStep == 0 ? 10.f : 3.f;
		if (PhotoStep > 0 && PhotoT >= Attesa && PhotoT - Dt < Attesa) Shot(*FString::Printf(TEXT("mostro_%s_%d"), *MzNomi[MzI], MzSub + 1));
		if (PhotoT >= Attesa + 0.6f) { PhotoStep++; PhotoT = 0.f; bPhotoPrepared = false; }
		return; } }
	// (18 dic, unione Eidolon) -foto -fotoeidolon[=Nome1,Nome2]: i modelli del GPT di Simone (/Game/Eidolon/Modelli) nel camerino, di fronte e di tre quarti; senza elenco tutti
	{ static bool bEdFo = FParse::Param(FCommandLine::Get(), TEXT("fotoeidolon")) || FCommandLine::Get() && FCString::Strstr(FCommandLine::Get(), TEXT("fotoeidolon=")); static TArray<FString> EdNomi; static TWeakObjectPtr<AStaticMeshActor> EdMa;
	  if (bEdFo && GM) { if (EdNomi.Num() == 0) { FString EdL; if (FParse::Value(FCommandLine::Get(), TEXT("fotoeidolon="), EdL, false)) EdL.ParseIntoArray(EdNomi, TEXT(","));
			else { TArray<FString> EdDirs; IFileManager::Get().FindFiles(EdDirs, *(FPaths::ProjectContentDir() / TEXT("Eidolon/Modelli/*")), false, true); for (const FString& D : EdDirs) if (!D.StartsWith(TEXT("_"))) EdNomi.Add(D); EdNomi.Sort(); }
			UE_LOG(LogTemp, Warning, TEXT("[EIDOLON] %d modelli da fotografare"), EdNomi.Num()); if (EdNomi.Num() == 0) EdNomi.Add(TEXT("-")); }
		const int32 EdI = PhotoStep <= 0 ? 0 : (PhotoStep - 1) / 2, EdSub = PhotoStep <= 0 ? 0 : (PhotoStep - 1) % 2;
		if (EdI >= EdNomi.Num()) { PhotoStep = -1; UE_LOG(LogTemp, Warning, TEXT("[FOTO] FINE")); PC->ConsoleCommand(TEXT("quit")); return; }
		bGodMode = true;
		if (!bPhotoPrepared) { bPhotoPrepared = true;
			if (PhotoStep == 0) { if (UIState == 2) CloseCreator(true); else if (UIState != 3) StartPlay(); GM->CloseMenu(); if (GM->CurrentFloor > 0) GM->EnterCity(); }
			else { const FString N = EdNomi[EdI]; const FString EdAs = N.StartsWith(TEXT("SM_")) ? N : TEXT("SM_") + N;
				if (EdSub == 0) { EnterCreatorStage(true); SetActorHiddenInGame(true); /* il corpo di riserva (cubo) copriva i modelli */ if (EdMa.IsValid()) EdMa->Destroy();
					UStaticMesh* EdM = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Eidolon/Modelli/%s/%s.%s"), *N, *EdAs, *EdAs), nullptr, LOAD_NoWarn | LOAD_Quiet);
					if (AStaticMeshActor* A = EdM ? GetWorld()->SpawnActor<AStaticMeshActor>(FVector(-52000.f, -51550.f, 0.f), FRotator::ZeroRotator) : nullptr) { A->SetMobility(EComponentMobility::Movable); A->GetStaticMeshComponent()->SetStaticMesh(EdM); EdMa = A; }
					if (EdMa.IsValid()) { const FBox EdB = EdM->GetBoundingBox(); UE_LOG(LogTemp, Warning, TEXT("[EIDOLON] %s: %.0f x %.0f x %.0f cm, %d materiali"), *N, EdB.GetSize().X, EdB.GetSize().Y, EdB.GetSize().Z, EdM->GetStaticMaterials().Num()); }
					else UE_LOG(LogTemp, Warning, TEXT("[EIDOLON] %s: MESH MANCANTE"), *N); }
				if (EdMa.IsValid()) { FVector Mn, Ex; EdMa->GetActorBounds(false, Mn, Ex); const float R = FMath::Max3(Ex.X, Ex.Y, Ex.Z);
					const FVector Dir = EdSub == 0 ? FVector(0.f, -1.f, 0.25f) : FVector(0.7f, -0.7f, 0.45f); const FVector Cl = Mn + Dir.GetSafeNormal() * (R * 2.6f + 60.f); FreeCam(Cl, (Mn - Cl).Rotation()); } } }
		const float Attesa = PhotoStep == 0 ? 10.f : 2.5f;
		if (PhotoStep > 0 && PhotoT >= Attesa && PhotoT - Dt < Attesa) Shot(*FString::Printf(TEXT("eidolon_%s_%d"), *EdNomi[EdI], EdSub + 1));
		if (PhotoT >= Attesa + 0.6f) { PhotoStep++; PhotoT = 0.f; bPhotoPrepared = false; }
		return; } }
	// (24 nov) -foto -fotoanimali: gatto, corvo e maiale di Soglia da vicino (animale_0..2) e di nuovo dopo qualche secondo (animale_3..5)
	{ static const bool bMzAn = FParse::Param(FCommandLine::Get(), TEXT("fotoanimali")); static int32 MzAnK = -1; static float MzAnT = 0.f; static bool bMzAnS = false;
	  if (bMzAn && GM) { bGodMode = true; MzAnT += Dt; extern bool GolaAnimaleVicino(const FVector&, int32, FVector&);
		if (MzAnK < 0) { if (UIState == 2) CloseCreator(true); else if (UIState != 3) StartPlay(); GM->CloseMenu(); if (MzAnT > 22.f) { MzAnK = 0; MzAnT = 0.f; } }
		else { FVector Pa; if (GolaAnimaleVicino(GetActorLocation(), MzAnK % 3, Pa)) { const float Da = (MzAnK % 3) == 2 ? 420.f : 220.f; const FVector Ca = Pa + FVector(-Da, Da * 0.35f, Da * 0.45f); FreeCam(Ca, (Pa + FVector(0, 0, 15.f) - Ca).Rotation()); }
			if (!bMzAnS && MzAnT > 4.f) { bMzAnS = true; Shot(*FString::Printf(TEXT("animale_%d"), MzAnK)); }
			if (MzAnT > 5.f) { MzAnK++; MzAnT = 0.f; bMzAnS = false; if (MzAnK > 5) { UE_LOG(LogTemp, Warning, TEXT("[FOTO] FINE animali")); PC->ConsoleCommand(TEXT("quit")); } } }
		return; } }
	// (24 nov) -foto -fotocieli: il cielo di tutti e dieci i biomi in un solo avvio (piani 2, 12, ... 92), camera in alto di 32 gradi: cielo_01..10
	{ static const bool bMzCi = FParse::Param(FCommandLine::Get(), TEXT("fotocieli")); static int32 MzCiB = -1; static float MzCiT = 0.f; static bool bMzCiS = false;
	  if (bMzCi && GM) { bGodMode = true; MzCiT += Dt;
		if (MzCiB < 0) { if (UIState == 2) CloseCreator(true); else if (UIState != 3) StartPlay(); GM->CloseMenu(); MzCiB = 0; FParse::Value(FCommandLine::Get(), TEXT("fotocielida="), MzCiB); MzCiT = 0.f; bMzCiS = false; GM->EnterFloor(MzCiB * 10 + 2); }
		else { FreeCam(GetActorLocation() + FVector(0, 0, 170.f), FRotator(32.f, GetActorRotation().Yaw, 0.f));
			if (!bMzCiS && MzCiT > 14.f) { bMzCiS = true; Shot(*FString::Printf(TEXT("cielo_%02d"), MzCiB + 1)); }
			if (MzCiT > 15.5f) { MzCiB++; MzCiT = 0.f; bMzCiS = false; if (MzCiB > 9) { UE_LOG(LogTemp, Warning, TEXT("[FOTO] FINE cieli")); PC->ConsoleCommand(TEXT("quit")); } else GM->EnterFloor(MzCiB * 10 + 2); } }
		return; } }
	// (23 nov notte) -foto -clipmare=A|B: clip del cielo del Mare Sepolto (piano 41) per Brendon, 10 fotogrammi al secondo per 12 s in Saved/Video/mare_<A|B>
	// (A = solo la cupola dipinta; B = con la superficie d'acqua vera sopra la testa). La camera guarda in alto e gira piano.
	{ static FString MzCm; static const bool bMzCm = FParse::Value(FCommandLine::Get(), TEXT("clipmare="), MzCm, false); static int32 MzCf = 0, MzCn = 0; static float MzCt = 0.f, MzCr = 0.f;
	  if (bMzCm && GM) { bGodMode = true; MzCt += Dt;
		if (MzCf == 0) { if (UIState == 2) CloseCreator(true); else if (UIState != 3) StartPlay(); GM->CloseMenu(); GM->EnterFloor(41); MzCf = 1; MzCt = 0.f; }
		else if (MzCf == 1 && MzCt > 18.f) { MzCf = 2; MzCt = 0.f; }
		else if (MzCf == 2) { FreeCam(GetActorLocation() + FVector(0, 0, 170.f), FRotator(38.f, GetActorRotation().Yaw + MzCt * 7.f, 0.f));
			if ((MzCr -= Dt) <= 0.f && MzCn < 120) { MzCr = 0.1f; FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Video") / (TEXT("mare_") + MzCm) / FString::Printf(TEXT("f%04d.png"), MzCn++), false, false); }
			if (MzCn >= 120 && MzCt > 13.f) { UE_LOG(LogTemp, Warning, TEXT("[FOTO] FINE clip mare %s"), *MzCm); PC->ConsoleCommand(TEXT("quit")); } }
		return; } }
	// (27 nov) -foto -clipcombat [-clipcombatpiano=N]: VIDEO DEL COMBATTIMENTO per confrontarlo con Wukong (Docs/COMBATTIMENTO_NUOVO.md).
	// Da lanciare con -benchmark -fps=60: il tempo di gioco avanza di 1/60 s a fotogramma anche se lo scatto rallenta, quindi i PNG sono un vero 60 fps.
	// Copione: catena leggera L-L-L-L, pesante, capriola, L-L-P (Squarcio), poi 4 s fermi a subire gli attacchi del mostro. Camera di tre quarti.
	// Fotogrammi in Saved/Video/combat/f%04d.png; nel registro "[CLIP] t=... <azione>" per sapere cosa succede in ogni fotogramma.
	{ static const bool bMzCc = FParse::Param(FCommandLine::Get(), TEXT("clipcombat")); static int32 MzCcF = 0, MzCcN = 0, MzCcPasso = 0; static float MzCcT = 0.f; static TWeakObjectPtr<AGolaFoe> MzCcFoe;
	  if (bMzCc && GM) { bGodMode = true; MzCcT += Dt;
		static int32 MzAr = 0; static int32 MzIn = 0; extern int32 GolaArenaFase(); extern void GolaArenaAvvia(AGolaGameMode*, int32);
		if (MzCcF == 0) { if (UIState == 2) CloseCreator(true); else if (UIState != 3) StartPlay(); GM->CloseMenu(); FParse::Value(FCommandLine::Get(), TEXT("arena="), MzAr);
			if (MzAr > 0) { GolaArenaAvvia(GM, MzAr - 1); MzCcF = 10; } else { int32 MzP = 2; FParse::Value(FCommandLine::Get(), TEXT("clipcombatpiano="), MzP); GM->EnterFloor(MzP); MzCcF = 1; } MzCcT = 0.f; }
		else if (MzCcF == 10) {   /* -arena=N: padrone dell'arena, si registra anche la cinematica d'ingresso (intro_*.png) */
			static int32 MzInSalta = 0; if (GolaArenaFase() == 2 && MzIn < 160 && (++MzInSalta % 2) == 0) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Video") / TEXT("combat") / FString::Printf(TEXT("intro_%04d.png"), MzIn++), false, false);
			if (GolaArenaFase() == 3 && GM->ActiveBoss) { AGolaFoe* MzB = GM->ActiveBoss; MzCcFoe = MzB; const FVector Fl = MzB->GetActorLocation(); FVector Dr = GetActorLocation() - Fl; Dr.Z = 0.f; Dr = Dr.IsNearlyZero() ? FVector::ForwardVector : Dr.GetSafeNormal();
				SetActorLocation(Fl + Dr * (300.f + MzB->GetSimpleCollisionRadius()) + FVector(0, 0, 30.f), false, nullptr, ETeleportType::TeleportPhysics); SetActorRotation(FRotator(0, (-Dr).Rotation().Yaw, 0)); LockTarget = MzB;
				UE_LOG(LogTemp, Warning, TEXT("[CLIP] padrone %s, cinematica %d fotogrammi"), *MzB->BossName, MzIn); MzCcF = 2; MzCcT = 0.f; MzCcPasso = 0; MzCcN = 0; }
			else if (MzCcT > 120.f) { UE_LOG(LogTemp, Warning, TEXT("[CLIP] arena non partita")); PC->ConsoleCommand(TEXT("quit")); } }
		else if (MzCcF == 1 && MzCcT > 25.f) {
			AGolaFoe* MzB = nullptr; float MzBd = 1e14f; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && !It->bBoss && !It->bMini && It->bHostile) { const float d = FVector::DistSquared(It->GetActorLocation(), GetActorLocation()); const float Sc = d / FMath::Max(1.f, It->MaxHP * It->MaxHP); if (Sc < MzBd) { MzBd = Sc; MzB = *It; } }   /* (28 nov) il piu resistente vicino (prima un ratto: morto in 2 colpi, video vuoto) */
			if (MzB) { MzCcFoe = MzB; const FVector Fl = MzB->GetActorLocation(); FVector Dr = GetActorLocation() - Fl; Dr.Z = 0.f; Dr = Dr.IsNearlyZero() ? FVector::ForwardVector : Dr.GetSafeNormal();
				SetActorLocation(Fl + Dr * 300.f + FVector(0, 0, 30.f), false, nullptr, ETeleportType::TeleportPhysics); SetActorRotation(FRotator(0, (-Dr).Rotation().Yaw, 0)); LockTarget = MzB;
				UE_LOG(LogTemp, Warning, TEXT("[CLIP] bersaglio %s (vita %.0f)"), *MzB->Def.Name, MzB->MaxHP); }
			else UE_LOG(LogTemp, Warning, TEXT("[CLIP] nessun mostro sul piano"));
			MzCcF = 2; MzCcT = 0.f; MzCcPasso = 0; MzCcN = 0; }
		else if (MzCcF == 2) {
			if (MzCcFoe.IsValid() && MzCcFoe->bDead && !MzCcFoe->bBoss) { AGolaFoe* MzNx = nullptr; float MzNd = 2000.f * 2000.f; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && It->bHostile) { const float d = FVector::DistSquared(It->GetActorLocation(), GetActorLocation()); if (d < MzNd) { MzNd = d; MzNx = *It; } }
				if (MzNx) { MzCcFoe = MzNx; LockTarget = MzNx; UE_LOG(LogTemp, Warning, TEXT("[CLIP] t=%.2f nuovo bersaglio %s"), MzCcT, *MzNx->Def.Name); } }   /* (28 nov) morto il primo, si passa al vicino */
			AGolaFoe* Fo = MzCcFoe.Get(); const FVector Mid = Fo ? (GetActorLocation() + Fo->GetActorLocation()) * 0.5f : GetActorLocation();
			const float Yw = GetActorRotation().Yaw; const FVector MzCl = Mid + FRotator(0, Yw + 115.f, 0).Vector() * 560.f + FVector(0, 0, 200.f);
			static const bool bMzLato = FParse::Param(FCommandLine::Get(), TEXT("clipcamlato"));   /* (28 nov) di base la camera VERA di gioco (quella di lato metteva il padrone davanti al protagonista) */
			if (bMzLato) FreeCam(MzCl, (Mid + FVector(0, 0, 60.f) - MzCl).Rotation()); else if (PC->GetViewTarget() != this) PC->SetViewTarget(this);
			struct FMzAz { float T; int32 A; const TCHAR* N; }; static const FMzAz Cop[] = { { 0.5f, 0, TEXT("leggero 1") }, { 0.85f, 0, TEXT("leggero 2") }, { 1.2f, 0, TEXT("leggero 3") }, { 1.55f, 0, TEXT("leggero 4") },
				{ 3.0f, 1, TEXT("pesante") }, { 4.3f, 2, TEXT("capriola") }, { 4.9f, 0, TEXT("leggero") }, { 5.3f, 0, TEXT("leggero") }, { 5.7f, 1, TEXT("pesante (Squarcio)") } };
			while (MzCcPasso < (int32)UE_ARRAY_COUNT(Cop) && MzCcT >= Cop[MzCcPasso].T) { const FMzAz& Az = Cop[MzCcPasso++];
				if (Az.A == 1) { extern void GolaPesanteArma(); GolaPesanteArma(); AttackPressed(); } else if (Az.A == 2) RollPressed(); else AttackPressed();
				UE_LOG(LogTemp, Warning, TEXT("[CLIP] t=%.2f f%04d %s (combo %d)"), MzCcT, MzCcN, Az.N, Combo); }
			if (Fo && MzCcT > 1.f) { static float MzLog = 0.f; if ((MzLog -= Dt) <= 0.f) { MzLog = 0.25f; UE_LOG(LogTemp, Warning, TEXT("[CLIP] t=%.2f f%04d mostro vita %.0f/%.0f anim %s | io %s cam %s vista %s fp %d braccio %.0f"), MzCcT, MzCcN, Fo->HP, Fo->MaxHP, *Fo->CurAnim, *GetActorLocation().ToCompactString(), PC->PlayerCameraManager ? *PC->PlayerCameraManager->GetCameraLocation().ToCompactString() : TEXT("?"), *GetNameSafe(PC->GetViewTarget()), (int32)bFirstPerson, Boom ? Boom->TargetArmLength : -1.f);
				UE_LOG(LogTemp, Warning, TEXT("[CLIP] corpo %s vis %d nasc %d raggio %.0f scala radice %s mondo %s clip %s"), *GetNameSafe(GetMesh()->GetSkeletalMeshAsset()), (int32)GetMesh()->IsVisible(), (int32)GetMesh()->bHiddenInGame, GetMesh()->Bounds.SphereRadius, *GetMesh()->GetBoneTransform(0).GetScale3D().ToCompactString(), *GetMesh()->GetComponentScale().ToCompactString(), *PlayerAnimCur);
				{ FVector2D MzSp(-1, -1), MzSb(-1, -1); PC->ProjectWorldLocationToScreen(GetMesh()->Bounds.Origin, MzSp); PC->ProjectWorldLocationToScreen(Fo->GetActorLocation(), MzSb); { FString MzOs; int32 MzNan = 0; const int32 MzNb = GetMesh()->GetNumBones(); for (int32 Bi = 0; Bi < MzNb; Bi++) { const FTransform Tb = GetMesh()->GetBoneTransform(Bi); if (Tb.ContainsNaN() || Tb.GetScale3D().GetMin() < 0.01f) { MzNan++; if (MzOs.Len() < 200) MzOs += GetMesh()->GetBoneName(Bi).ToString() + TEXT(" "); } }
				  UE_LOG(LogTemp, Warning, TEXT("[CLIP] ossa %d, rotte %d: %s | testa %s"), MzNb, MzNan, *MzOs, *GetMesh()->GetSocketLocation(TEXT("head")).ToCompactString()); }
				UE_LOG(LogTemp, Warning, TEXT("[CLIP] padrone yaw %.0f, verso di me %.0f, mesh rel %.0f, radice %s"), Fo->GetActorRotation().Yaw, (GetActorLocation() - Fo->GetActorLocation()).Rotation().Yaw, Fo->GetMesh() ? Fo->GetMesh()->GetRelativeRotation().Yaw : 0.f, *GetNameSafe(Fo->GetMesh() ? Fo->GetMesh()->GetSkeletalMeshAsset() : nullptr));
				UE_LOG(LogTemp, Warning, TEXT("[CLIP] schermo io %s (centro corpo %s) padrone %s a %s, cam rot %s"), *MzSp.ToString(), *GetMesh()->Bounds.Origin.ToCompactString(), *MzSb.ToString(), *Fo->GetActorLocation().ToCompactString(), PC->PlayerCameraManager ? *PC->PlayerCameraManager->GetCameraRotation().ToCompactString() : TEXT("?")); } } }
			static int32 MzCcSalta = 0; if (MzCcT > 0.3f && MzCcT < 12.f && MzCcN < 800 && (MzCcT < 6.5f || (++MzCcSalta % 3) == 0)) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Video") / TEXT("combat") / FString::Printf(TEXT("f%04d.png"), MzCcN++), false, false);
			if (MzCcT >= 12.f) { UE_LOG(LogTemp, Warning, TEXT("[FOTO] FINE clip combattimento (%d fotogrammi)"), MzCcN); PC->ConsoleCommand(TEXT("quit")); } }
		return; } }
	if (FParse::Param(FCommandLine::Get(), TEXT("fotofolla")) && GM) {
		static TArray<TWeakObjectPtr<AActor>> MzFila; static const FVector MzSt(-52000.f, -52000.f, 0.f);
		if (PhotoStep >= 3 + MzFila.Num() && PhotoStep > 3) { PhotoStep = -1; UE_LOG(LogTemp, Warning, TEXT("[FOTO] FINE")); PC->ConsoleCommand(TEXT("quit")); return; }
		bGodMode = true;
		if (!bPhotoPrepared) { bPhotoPrepared = true;
			if (PhotoStep == 0) { if (UIState == 2) CloseCreator(true); else if (UIState != 3) StartPlay(); GM->CloseMenu(); if (GM->CurrentFloor > 0) GM->EnterCity(); }
			else if (PhotoStep == 1) {   /* il camerino: una copia ferma di ogni tipo di cittadino, con le sue mesh e i suoi materiali */
				EnterCreatorStage(true); SetActorHiddenInGame(true); MzFila.Reset(); TSet<FString> MzVisti;
				for (const FGolaCrowdBody& B : GM->CrowdPool) { AActor* Src = B.A.Get(); if (!Src) continue; USkeletalMeshComponent* K = Src->FindComponentByClass<USkeletalMeshComponent>(); if (!K || !K->GetSkeletalMeshAsset()) continue;
					const FString Nm = K->GetSkeletalMeshAsset()->GetName(); if (MzVisti.Contains(Nm) || MzVisti.Num() >= 6) continue; MzVisti.Add(Nm);
					const FVector L = MzSt + FVector(-400.f + MzFila.Num() * 160.f, 450.f, 0.f);
					if (ASkeletalMeshActor* C = GetWorld()->SpawnActor<ASkeletalMeshActor>(L, FRotator(0.f, 180.f, 0.f))) { USkeletalMeshComponent* Kc = C->GetSkeletalMeshComponent(); Kc->SetSkeletalMesh(K->GetSkeletalMeshAsset());
						for (int32 m = 0; m < K->GetNumMaterials(); m++) Kc->SetMaterial(m, K->GetMaterial(m)); const bool bMzU = Nm.StartsWith(TEXT("SK_Umano_")); if (bMzU) { Kc->SetAnimationMode(EAnimationMode::AnimationBlueprint); Kc->SetAnimInstanceClass(UGolaAnimInstance::StaticClass()); } else Kc->SetAnimationMode(EAnimationMode::AnimationSingleNode);
						if (bMzU) { if (UAnimSequence* MzAn = LoadObject<UAnimSequence>(nullptr, TEXT("/Game/LaGola/NPC/Umani/Anim2/A_Umano_CivIdle.A_Umano_CivIdle"))) GolaAnimGioca(Kc, MzAn, true, 0.f); } else if (UAnimSingleNodeInstance* Si = K->GetSingleNodeInstance()) if (UAnimationAsset* An = Si->GetAnimationAsset()) { Kc->PlayAnimation(An, true); Kc->SetPosition(0.4f); Kc->bPauseAnims = true; }
						FString Mats; for (int32 m = 0; m < K->GetNumMaterials(); m++) Mats += FString::Printf(TEXT(" [%d]%s/%s"), m, K->GetMaterialSlotNames().IsValidIndex(m) ? *K->GetMaterialSlotNames()[m].ToString() : TEXT("?"), *GetNameSafe(K->GetMaterial(m)));
						C->GetSkeletalMeshComponent()->UpdateBounds(); UE_LOG(LogTemp, Warning, TEXT("[FOLLA] %d: %s ingombro %s scala src %s —%s"), MzFila.Num(), *Nm, *C->GetSkeletalMeshComponent()->Bounds.GetBox().ToString(), *Src->GetActorScale3D().ToString(), *Mats); MzFila.Add(C); } }
				const FVector Cl = MzSt + FVector(0.f, -380.f, 150.f); FreeCam(Cl, (MzSt + FVector(0.f, 450.f, 100.f) - Cl).Rotation()); }
			else if (PhotoStep == 2) { for (auto& F : MzFila) if (F.IsValid()) F->SetActorRotation(FRotator(0.f, 90.f, 0.f)); const FVector Cl = MzSt + FVector(0.f, -380.f, 150.f); FreeCam(Cl, (MzSt + FVector(0.f, 450.f, 100.f) - Cl).Rotation()); }
			else { const int32 I = PhotoStep - 3; if (MzFila.IsValidIndex(I) && MzFila[I].IsValid()) { AActor* F = MzFila[I].Get(); F->SetActorRotation(FRotator(0.f, 180.f, 0.f));
				FVector Mn, Ext; F->GetActorBounds(false, Mn, Ext); const FVector Hd(F->GetActorLocation().X, F->GetActorLocation().Y, Mn.Z + Ext.Z * 0.55f); const FVector Cl = Hd + FVector(0.f, -125.f, 5.f); FreeCam(Cl, (Hd - Cl).Rotation()); } } }
		const float Attesa = PhotoStep == 0 ? 10.f : PhotoStep == 1 ? 6.f : 2.5f;
		if (PhotoStep > 0 && PhotoT >= Attesa && PhotoT - Dt < Attesa) Shot(*FString::Printf(TEXT("folla_%02d"), PhotoStep));
		if (PhotoT >= Attesa + 0.6f) { PhotoStep++; PhotoT = 0.f; bPhotoPrepared = false; }
		return;
	}
	// (20 nov) -foto -fotocase: le case generate (GolaCasaProc) viste da vicino. Case scelte per distanza dalla Gola: bassifondi, popolo, verso le mura.
	if (FParse::Param(FCommandLine::Get(), TEXT("fotocase")) && GM) {
		static TArray<FVector> MzCase;
		if (PhotoStep >= 11) { Mine(); PhotoStep = -1; UE_LOG(LogTemp, Warning, TEXT("[FOTO] FINE")); PC->ConsoleCommand(TEXT("quit")); return; }
		bGodMode = true;
		if (!bPhotoPrepared) { bPhotoPrepared = true;
			if (PhotoStep == 0) { if (UIState == 2) CloseCreator(true); else if (UIState != 3) StartPlay(); GM->CloseMenu(); if (GM->CurrentFloor > 0) GM->EnterCity();
				MzCase = GM->CityHomes; const FVector Gc = GM->GolaVoragine; MzCase.Sort([&](const FVector& A, const FVector& B) { return FVector::DistSquared2D(A, Gc) < FVector::DistSquared2D(B, Gc); }); }
			else if (PhotoStep >= 9) { extern void GolaCasaProc(const FVector& P, float Yaw, float Larg, float Prof, int32 Piani, int32 Stile, uint32 Seme);   /* banco di prova: le quattro case tipo nel camerino */
				const FVector Sb(-52000.f, -48000.f, 0.f); if (PhotoStep == 9) for (int32 Mz = 0; Mz < 4; Mz++) GolaCasaProc(Sb + FVector(Mz * 1600.f, 0.f, 0.f), Mz == 0 ? -154.f : Mz == 1 ? -163.f : Mz == 2 ? 160.f : 200.f, 700.f, 960.f, 2, 0, 1234 + Mz);   /* le ultime due larghe: falde verso la strada */
				const FVector Cb = Sb + FVector(2400.f, PhotoStep == 9 ? -2600.f : 2600.f, 900.f); FreeCam(Cb, (Sb + FVector(2400.f, 0.f, 500.f) - Cb).Rotation()); }
			else if (MzCase.Num()) { extern float GolaTerrenoAltezza(float X, float Y);
				const int32 Idx = FMath::Clamp((int32)((PhotoStep - 1) / 8.f * (MzCase.Num() - 1)), 0, MzCase.Num() - 1); const FVector H = MzCase[Idx]; const FVector Gc = GM->GolaVoragine;
				const FVector Dir = (H - Gc).GetSafeNormal2D(); const FVector Lat(-Dir.Y, Dir.X, 0.f);   // la porta guarda la Gola: la camera sta dalla parte della Gola, un po' di lato
				const bool bAlto = PhotoStep % 3 == 0; const float Zt = GolaTerrenoAltezza(H.X, H.Y);
				const FVector C = H - Dir * (bAlto ? 2600.f : 1300.f) + Lat * (bAlto ? 900.f : 500.f) + FVector(0, 0, Zt + (bAlto ? 1500.f : 170.f));
				FreeCam(C, (FVector(H.X, H.Y, Zt + (bAlto ? 200.f : 450.f)) + Dir * 500.f - C).Rotation());
				UE_LOG(LogTemp, Warning, TEXT("[CASE] foto %d: casa %d di %d a %.0f m dalla Gola, porta (%.0f %.0f)"), PhotoStep, Idx, MzCase.Num(), FVector::Dist2D(H, Gc) / 100.f, H.X, H.Y); } }
		const float Attesa = PhotoStep == 0 ? 8.f : 3.f;
		if (PhotoStep > 0 && PhotoT >= Attesa && PhotoT - Dt < Attesa) if (PC->PlayerCameraManager) { const FVector MzC = PC->PlayerCameraManager->GetCameraLocation(); FHitResult MzH;   /* cosa c e al centro della foto */
			for (int32 Mk = -1; Mk <= 1; Mk++) { const FVector MzF = (PC->PlayerCameraManager->GetCameraRotation() + FRotator(0.f, Mk * 12.f, 0.f)).Vector();
				if (GetWorld()->LineTraceSingleByChannel(MzH, MzC, MzC + MzF * 6000.f, ECC_Visibility) && MzH.GetComponent()) { const UStaticMeshComponent* MzS = Cast<UStaticMeshComponent>(MzH.GetComponent());
					UE_LOG(LogTemp, Warning, TEXT("[CASE] foto %d dir %d: %s / %s / %s"), PhotoStep, Mk, *GetNameSafe(MzH.GetActor()), *MzH.GetComponent()->GetClass()->GetName(), MzS && MzS->GetStaticMesh() ? *MzS->GetStaticMesh()->GetName() : TEXT("-")); } } }
		if (PhotoStep > 0 && PhotoT >= Attesa && PhotoT - Dt < Attesa) Shot(*FString::Printf(TEXT("case_%02d"), PhotoStep));
		if (PhotoT >= Attesa + 0.6f) { PhotoStep++; PhotoT = 0.f; bPhotoPrepared = false; }
		return;
	}
	// (20 nov) -foto -fotoarmi: gli otto elementi sull'arma da vicino, ognuno a metà fendente (scia) e uno da fermo. Per regolare GolaArmaVfx guardando davvero.
	if (FParse::Param(FCommandLine::Get(), TEXT("fotoarmi")) && GM) {
		static const TCHAR* MzEn[8] = { TEXT("fuoco"), TEXT("gelo"), TEXT("tuono"), TEXT("vento"), TEXT("sacro"), TEXT("vuoto"), TEXT("acqua"), TEXT("erba") };
		if (PhotoStep >= 11) { Mine(); EnterCreatorStage(false); PC->ConsoleCommand(TEXT("gola.ArmaVfxElem -1")); PhotoStep = -1; UE_LOG(LogTemp, Warning, TEXT("[FOTO] FINE")); PC->ConsoleCommand(TEXT("quit")); return; }
		bGodMode = true;
		const int32 MzE = PhotoStep >= 1 && PhotoStep <= 8 ? PhotoStep - 1 : 2;   /* 9 e 10: tuono da fermo e senza elemento */
		if (!bPhotoPrepared) { bPhotoPrepared = true;
			if (PhotoStep == 0) { if (UIState == 2) CloseCreator(true); else if (UIState != 3) StartPlay(); GM->CloseMenu(); EnterCreatorStage(true); }   /* il camerino: fondale scuro, niente mostri davanti */
			PC->ConsoleCommand(*FString::Printf(TEXT("gola.ArmaVfxElem %d"), PhotoStep == 10 ? -1 : MzE));
			const FVector MzL = GetActorLocation(); const FVector MzC = MzL + GetActorRightVector() * 150.f + GetActorForwardVector() * 130.f + FVector(0, 0, 45.f);
			if (PhotoStep > 0) FreeCam(MzC, (MzL + GetActorForwardVector() * 40.f + FVector(0, 0, 10.f) - MzC).Rotation()); }
		const float Attesa = PhotoStep == 0 ? 7.f : 2.2f;
		if (PhotoStep >= 1 && PhotoStep <= 8 && PhotoT >= Attesa - 0.2f && PhotoT - Dt < Attesa - 0.2f) AttackPressed();   /* lo scatto cade a metà fendente: si vede la scia */
		if (PhotoStep > 0 && PhotoT >= Attesa && PhotoT - Dt < Attesa) Shot(*FString::Printf(TEXT("armi_%02d_%s%s"), PhotoStep, PhotoStep == 10 ? TEXT("nessuno") : MzEn[MzE], PhotoStep >= 9 ? TEXT("_fermo") : TEXT("")));
		if (PhotoT >= Attesa + 0.6f) { PhotoStep++; PhotoT = 0.f; bPhotoPrepared = false; }
		return;
	}
	// (15 nov) -foto -fotofunghi: la discesa dei funghi nel Bosco Rovesciato. Foto dall'alto, poi il giocatore sul fungo più profondo (deve restarci) e dentro una corrente (deve salire)
	if (FParse::Param(FCommandLine::Get(), TEXT("fotofunghi")) && GM) {
		extern bool GolaCorrentePrima(FVector& Base, float& ZTop);
		static FVector MzFondo = FVector::ZeroVector; static float MzZ0 = 0.f;
		if (PhotoStep >= 5) { Mine(); PhotoStep = -1; UE_LOG(LogTemp, Warning, TEXT("[FOTO] FINE")); PC->ConsoleCommand(TEXT("quit")); return; }
		bGodMode = true;
		if (!bPhotoPrepared) { bPhotoPrepared = true;
			if (PhotoStep == 0) { if (UIState == 2) CloseCreator(true); else if (UIState != 3) StartPlay(); GM->CloseMenu(); { int32 MzPf = 12; FParse::Value(FCommandLine::Get(), TEXT("fotofunghipiano="), MzPf); GM->EnterFloor(MzPf); }
				for (auto& I : GM->Interactables) if (I.Kind == TEXT("stairs_down") && I.Actor) MzFondo = I.Actor->GetActorLocation(); UE_LOG(LogTemp, Warning, TEXT("[FUNGHI] fungo più profondo a (%.0f %.0f %.0f)"), MzFondo.X, MzFondo.Y, MzFondo.Z); }
			else if (PhotoStep == 1 && FParse::Param(FCommandLine::Get(), TEXT("fotoalto"))) FreeCam(FVector(0, 0, 150000.f), FRotator(-89.f, 0.f, 0.f));   /* diagnosi: tutto il piano dall alto */
			else if (PhotoStep == 1) { const FVector MzC = MzFondo + FVector(-1000.f, -800.f, 1300.f); FreeCam(MzC, (MzFondo + FVector(0, 0, 250.f) - MzC).Rotation()); }
			else if (PhotoStep == 2) { Mine(); SetActorLocation(MzFondo + FVector(0, 0, 140.f), false, nullptr, ETeleportType::TeleportPhysics); MzZ0 = GetActorLocation().Z; }
			else if (PhotoStep == 3) { UE_LOG(LogTemp, Warning, TEXT("[FUNGHI] sul fungo: z da %.0f a %.0f (%s)"), MzZ0, GetActorLocation().Z, FMath::Abs(GetActorLocation().Z - MzZ0) < 150.f ? TEXT("RESTA IN PIEDI") : TEXT("CADE"));
				FVector Cb; float Ct; if (GolaCorrentePrima(Cb, Ct)) { SetActorLocation(FVector(Cb.X, Cb.Y, Ct - 380.f), false, nullptr, ETeleportType::TeleportPhysics); MzZ0 = GetActorLocation().Z; } }
			else { UE_LOG(LogTemp, Warning, TEXT("[FUNGHI] nella corrente: z da %.0f a %.0f (%s)"), MzZ0, GetActorLocation().Z, GetActorLocation().Z > MzZ0 + 120.f ? TEXT("SALE") : TEXT("NON SALE")); } }
		const float Attesa = PhotoStep == 0 ? 6.f : 3.f;
		if (PhotoStep > 0 && PhotoT >= Attesa && PhotoT - Dt < Attesa) Shot(*FString::Printf(TEXT("funghi_%d"), PhotoStep));
		if (PhotoT >= Attesa + 0.8f) { PhotoStep++; PhotoT = 0.f; bPhotoPrepared = false; }
		return;
	}
	// (15 nov) -foto -fotoacqua: l'acqua di quattro strati (Bosco, Lago, Caldera, Mare): la pozza o il lago più vicino, poi le cascate sulla parete
	if (FParse::Param(FCommandLine::Get(), TEXT("fotoacqua")) && GM) {
		extern bool GolaAcquaLago(FVector& Pos); static const int32 Pi[4] = { 15, 25, 35, 45 };
		const int32 S = PhotoStep / 3, Sub = PhotoStep % 3;
		if (S >= 4) { Mine(); PhotoStep = -1; UE_LOG(LogTemp, Warning, TEXT("[FOTO] FINE")); PC->ConsoleCommand(TEXT("quit")); return; }
		bGodMode = true;
		if (!bPhotoPrepared) { bPhotoPrepared = true;
			if (Sub == 0) { if (UIState == 2) CloseCreator(true); else if (UIState != 3) StartPlay(); GM->CloseMenu(); GM->EnterFloor(Pi[S]); Mine(); }
			else if (Sub == 1) { FVector Tg; if (!GolaAcquaLago(Tg)) { Tg = GetActorLocation(); float Bd = 1e18f; for (TActorIterator<AStaticMeshActor> It(GetWorld()); It; ++It) { UStaticMeshComponent* C = It->GetStaticMeshComponent();
					if (C && C->GetMaterial(0) && C->GetMaterial(0)->GetName().Contains(TEXT("MaterialInstanceDynamic")) && C->GetMaterial(0)->GetMaterial() && C->GetMaterial(0)->GetMaterial()->GetName() == TEXT("M_GolaAcqua")) { const float D2 = FVector::DistSquared(It->GetActorLocation(), GetActorLocation()); if (D2 < Bd) { Bd = D2; Tg = It->GetActorLocation(); } } } }
				const FVector MzC = Tg + FVector(-700.f, -500.f, 380.f); FreeCam(MzC, (Tg - MzC).Rotation()); }
			else FreeCam(GetActorLocation() + FVector(0, 0, 300.f), FRotator(12.f, 0.f, 0.f)); }
		const float Attesa = Sub == 0 ? 0.5f : (Sub == 1 ? 8.f : 3.f);
		if (Sub > 0 && PhotoT >= Attesa && PhotoT - Dt < Attesa) Shot(*FString::Printf(TEXT("acqua_%d_piano%d_%s"), S, Pi[S], Sub == 1 ? TEXT("pozza") : TEXT("cascate")));
		if (PhotoT >= Attesa + 0.8f) { PhotoStep++; PhotoT = 0.f; bPhotoPrepared = false; }
		return;
	}
	// (15 nov) -foto -fototorri: i funghi-torre dei piani 11-15 (dal suolo verso l'alto, dalla piattaforma alta, dall'alto sui ponti)
	if (FParse::Param(FCommandLine::Get(), TEXT("fototorri")) && GM) {
		extern TArray<FVector> GolaTorriPerFoto;
		if (PhotoStep >= 4) { Mine(); PhotoStep = -1; UE_LOG(LogTemp, Warning, TEXT("[FOTO] FINE")); PC->ConsoleCommand(TEXT("quit")); return; }
		bGodMode = true;
		if (!bPhotoPrepared) { bPhotoPrepared = true; const FVector Tz = GolaTorriPerFoto.Num() ? GolaTorriPerFoto[0] : GetActorLocation();
			if (PhotoStep == 0) { if (UIState == 2) CloseCreator(true); else if (UIState != 3) StartPlay(); GM->CloseMenu(); GM->EnterFloor(13); UE_LOG(LogTemp, Warning, TEXT("[TORRI] %d torri"), GolaTorriPerFoto.Num()); }
			else if (PhotoStep == 1) { const FVector MzC = FVector(Tz.X - 1500.f, Tz.Y - 900.f, Tz.Z - 1000.f); FreeCam(MzC, (Tz + FVector(0, 0, 400.f) - MzC).Rotation()); }
			else if (PhotoStep == 2) { Mine(); SetActorLocation(Tz + FVector(300.f, 0, 120.f), false, nullptr, ETeleportType::TeleportPhysics); if (PC) PC->SetControlRotation(FRotator(-8.f, 0.f, 0.f)); }
			else { UE_LOG(LogTemp, Warning, TEXT("[TORRI] sulla piattaforma: z %.0f (piattaforma a %.0f) %s"), GetActorLocation().Z, Tz.Z, GetActorLocation().Z > Tz.Z ? TEXT("RESTA SU") : TEXT("CADUTO"));
				const FVector MzC = Tz + FVector(-2600.f, -2600.f, 2200.f); FreeCam(MzC, (Tz - MzC).Rotation()); } }
		const float Attesa = PhotoStep == 0 ? 6.f : 3.f;
		if (PhotoStep > 0 && PhotoT >= Attesa && PhotoT - Dt < Attesa) Shot(*FString::Printf(TEXT("torri_%d"), PhotoStep));
		if (PhotoT >= Attesa + 0.8f) { PhotoStep++; PhotoT = 0.f; bPhotoPrepared = false; }
		return;
	}
	// (15 nov) -foto -fotointerni: Gilda, Locanda, erborista, fucina (dalla porta verso il fondo)
	if (FParse::Param(FCommandLine::Get(), TEXT("fotointerni")) && GM) {
		static const TCHAR* Porte[4] = { TEXT("door:guild"), TEXT("door:inn"), TEXT("door:shop"), TEXT("door:smith") };
		if (PhotoStep >= 5) { Mine(); PhotoStep = -1; UE_LOG(LogTemp, Warning, TEXT("[FOTO] FINE")); PC->ConsoleCommand(TEXT("quit")); return; }
		bGodMode = true;
		if (!bPhotoPrepared) { bPhotoPrepared = true;
			if (PhotoStep == 0) { if (UIState == 2) CloseCreator(true); else if (UIState != 3) StartPlay(); GM->CloseMenu(); }
			else { if (GM->InInterior()) GM->ExitInterior(); const FString Want = Porte[PhotoStep - 1];
				for (auto& I : GM->Interactables) if (I.Actor && I.Kind == Want) { FString Lb = I.Label; Lb.RemoveFromStart(TEXT("Entra — ")); GM->EnterInterior(Want.Mid(5), Lb, I.Actor); break; }
				Mine(); if (PC) PC->SetControlRotation(FRotator(-6.f, 90.f, 0.f)); } }
		const float Attesa = PhotoStep == 0 ? 6.f : 3.f;
		if (PhotoStep > 0 && PhotoT >= Attesa && PhotoT - Dt < Attesa) Shot(*FString::Printf(TEXT("interno_%d"), PhotoStep));
		if (PhotoT >= Attesa + 0.8f) { PhotoStep++; PhotoT = 0.f; bPhotoPrepared = false; }
		return;
	}
	// (15 nov) -foto -fotochiesa: la chiesa della Fiamma Vigile da quattro punti (sagrato, tre quarti, fianco, dal basso)
	if (FParse::Param(FCommandLine::Get(), TEXT("fotochiesa")) && GM) {
		extern float GolaTerrenoAltezza(float X, float Y);
		static const FVector Pos[4] = { FVector(0, -4200, 170), FVector(-1700, -4300, 600), FVector(-2600, -600, 400), FVector(1500, -3900, 150) };
		static const FVector Mira[4] = { FVector(0, -1900, 700), FVector(0, -1600, 900), FVector(0, -1300, 800), FVector(0, -1900, 2200) };
		if (!bPhotoPrepared && PhotoStep == 9) { bPhotoPrepared = true; extern float GolaTerrenoAltezza(float X, float Y);   /* il canale e la cascata nella Gola */
			const FVector MzO(-3000.f, 5304.f, 0.f), MzD(-0.5f, -0.866f, 0.f), MzP(0.866f, -0.5f, 0.f); FVector MzC = MzO + MzD * 1600.f + MzP * 1100.f; MzC.Z = GolaTerrenoAltezza(MzC.X, MzC.Y) + 450.f;
			FreeCam(MzC, (FVector(MzO.X, MzO.Y, GolaTerrenoAltezza(MzO.X + MzD.X * 200.f, MzO.Y + MzD.Y * 200.f) - 500.f) - MzC).Rotation()); }
		if (PhotoStep >= 10) { Mine(); PhotoStep = -1; UE_LOG(LogTemp, Warning, TEXT("[FOTO] FINE")); PC->ConsoleCommand(TEXT("quit")); return; }
		bGodMode = true;
		if (!bPhotoPrepared && PhotoStep == 8) { bPhotoPrepared = true; if (GM->InInterior()) GM->ExitInterior(); extern float GolaTerrenoAltezza(float X, float Y);   /* l orlo della Gola con gli ex voto */
			const FVector MzC(500.f, 3400.f, GolaTerrenoAltezza(500.f, 3400.f) + 230.f); FreeCam(MzC, (FVector(-300.f, 4700.f, GolaTerrenoAltezza(-300.f, 4700.f) + 20.f) - MzC).Rotation()); }
		if (!bPhotoPrepared && PhotoStep >= 5) { bPhotoPrepared = true;   /* dentro: la navata dalla porta, dall alto verso l altare, il braciere da vicino */
			if (PhotoStep == 5) { for (auto& I : GM->Interactables) if (I.Actor && I.Kind == TEXT("door:temple")) { GM->EnterInterior(TEXT("temple"), TEXT("Chiesa della Fiamma Vigile"), I.Actor); break; } Mine(); }
			else if (PhotoStep == 6) FreeCam(FVector(200000.f, -1300.f, 760.f), FRotator(-14.f, 90.f, 0.f));
			else FreeCam(FVector(200000.f + 150.f, 500.f, 260.f), FRotator(2.f, 95.f, 0.f)); }
		if (!bPhotoPrepared) { bPhotoPrepared = true;
			if (PhotoStep == 0) { if (UIState == 2) CloseCreator(true); else if (UIState != 3) StartPlay(); GM->CloseMenu(); }
			else { const int32 k = PhotoStep - 1; FVector L = Pos[k]; L.Z += GolaTerrenoAltezza(L.X, L.Y); FVector T = Mira[k]; T.Z += GolaTerrenoAltezza(T.X, T.Y); FreeCam(L, (T - L).Rotation()); } }
		const float Attesa = PhotoStep == 0 ? 8.f : 3.f;
		if (PhotoStep > 0 && PhotoT >= Attesa && PhotoT - Dt < Attesa) Shot(*FString::Printf(TEXT("chiesa_%d"), PhotoStep));
		if (PhotoT >= Attesa + 0.8f) { PhotoStep++; PhotoT = 0.f; bPhotoPrepared = false; }
		return;
	}
	if (FParse::Param(FCommandLine::Get(), TEXT("fotocieli")) && GM) {
		extern bool GolaCieloAperto(int32 F); extern FVector GolaCieloSoleDir(int32 F);
		const int32 S = PhotoStep / 4, Sub = PhotoStep % 4;
		if (S >= 10) { Mine(); PhotoStep = -1; UE_LOG(LogTemp, Warning, TEXT("[FOTO] FINE")); PC->ConsoleCommand(TEXT("quit")); return; }
		int32 Fp = S * 10 + 1; for (int32 k = 1; k <= 9; k++) if (GolaCieloAperto(S * 10 + k)) { Fp = S * 10 + k; break; }
		const float Attesa = Sub == 0 ? 0.5f : (Sub == 1 ? 9.f : 3.f);
		extern bool GolaAlberoVivoVicino(const FVector& Da, FVector& Pos, float& Alt);
		if (!bPhotoPrepared) { bPhotoPrepared = true;
			bGodMode = true;   /* i mostri non devono riportarci in città durante le foto */
			if (Sub == 0) { if (UIState == 2) CloseCreator(true); else if (UIState != 3) StartPlay(); GM->CloseMenu(); GM->EnterFloor(Fp); Mine(); }   /* prima si gioca: altrimenti resta il menu del titolo */
			else if (Sub == 1) { const FVector Sd = GolaCieloSoleDir(Fp); const FVector MzCam = GetActorLocation() + FVector(0, 0, 250);
				if (S == 1) FreeCam(MzCam, (FVector(0, 0, 7500.f) - MzCam).Rotation());   /* Bosco: l albero colossale capovolto sopra il centro */
				else if (S == 2 || S == 3 || S == 4 || S == 5 || S == 7 || S == 8 || S == 9) { extern FVector GolaFormaGigantePos; FreeCam(MzCam, (GolaFormaGigantePos - MzCam).Rotation()); }   /* la forma gigante dello strato */
				else FreeCam(MzCam, FRotator(S == 4 ? 50.f : 20.f, FMath::RadiansToDegrees(FMath::Atan2(Sd.Y, Sd.X)), 0.f)); }
			else if (Sub == 3) { FVector Ap; float Aa = 700.f; if (GolaAlberoVivoVicino(GetActorLocation(), Ap, Aa)) { const FVector MzT = Ap + FVector(0, 0, Aa * 0.55f); FVector MzC = Ap + (GetActorLocation() - Ap).GetSafeNormal2D() * 1400.f + FVector(0, 0, 500.f);   /* (15 nov) 8 direzioni: la prima con la vista libera sull albero */
				FCollisionQueryParams MzQ; MzQ.AddIgnoredActor(this); for (int32 MzK = 0; MzK < 8; MzK++) { const FVector MzD = FRotator(0.f, MzK * 45.f, 0.f).Vector(); const FVector MzP = Ap + MzD * 1400.f + FVector(0, 0, 500.f); FHitResult MzH; if (!GetWorld()->LineTraceSingleByChannel(MzH, MzP, MzT + MzD * 250.f, ECC_Visibility, MzQ)) { MzC = MzP; break; } }
				FreeCam(MzC, (MzT - MzC).Rotation()); } else Mine(); }
			else { FVector Tg = GetActorLocation() + FVector(3000, 0, 0); float Best = 1e12f;
				for (const FBox2D& Bv : GM->BuchiVuoto) { const FVector C = GM->TileToWorld(FIntPoint(FMath::RoundToInt((Bv.Min.X + Bv.Max.X) * 0.5f), FMath::RoundToInt((Bv.Min.Y + Bv.Max.Y) * 0.5f))); const float D2 = FVector::DistSquared2D(C, GetActorLocation()); if (D2 < Best) { Best = D2; Tg = C; } }
				const FVector Dir = (Tg - GetActorLocation()).GetSafeNormal2D(); const FVector MzCam = Tg - Dir * 2200.f + FVector(0, 0, 600);
				FreeCam(MzCam, FRotator(12.f, Dir.Rotation().Yaw, 0.f)); } }
		if (Sub > 0 && PhotoT >= Attesa && PhotoT - Dt < Attesa) { const FString Nm = FString::Printf(TEXT("cielo_%02d_piano%d_%s"), S, Fp, Sub == 1 ? TEXT("sole") : Sub == 2 ? TEXT("affaccio") : TEXT("albero")); Shot(*Nm); }
		if (PhotoT >= Attesa + 0.8f) { PhotoStep++; PhotoT = 0.f; bPhotoPrepared = false; }
		return;
	}
	struct FStep { int32 Kind; FVector L; FRotator R; const TCHAR* N; };
	// Kind: 0 = vista del giocatore con imbardata R.Yaw, 1 = camera libera, 2 = titolo, 3 = creatore, 4 = entra nel piano 1, 5 = torna in città, 9 = fine
	static const FStep Steps[] = {
		{2, FVector::ZeroVector, FRotator::ZeroRotator, TEXT("01_titolo")},
		{3, FVector::ZeroVector, FRotator::ZeroRotator, TEXT("02_creatore")},
		{15, FVector::ZeroVector, FRotator::ZeroRotator, TEXT("02a_volto_iride")},
		{12, FVector::ZeroVector, FRotator(0, 0, 1), TEXT("02b_elfo_femmina")},
		{12, FVector::ZeroVector, FRotator(0, 0, 2), TEXT("02c_orco_scudiero")},
		{12, FVector::ZeroVector, FRotator(0, 0, 3), TEXT("02d_nano_arciere")},
		{12, FVector::ZeroVector, FRotator(0, 0, 5), TEXT("02e_demone_pistolero")},
		{0, FVector::ZeroVector, FRotator(-12, 0, 0), TEXT("03_gioco_est")},
		{0, FVector::ZeroVector, FRotator(-12, 90, 0), TEXT("04_gioco_nord")},
		{0, FVector::ZeroVector, FRotator(-12, 180, 0), TEXT("05_gioco_ovest")},
		{0, FVector::ZeroVector, FRotator(-12, 270, 0), TEXT("06_gioco_sud")},
		{1, FVector(0, -300, 6500), FRotator(-89, 0, 0), TEXT("07_citta_dallalto")},
		{1, FVector(-2600, -3000, 1400), FRotator(-22, 45, 0), TEXT("08_citta_obliqua")},
		{1, FVector(0, 5200, 3000), FRotator(-52, 90, 0), TEXT("08b_gola_dall_orlo")},   // (13 nov) dentro la voragine, dal bordo sud
		{1, FVector(0, -900, 260), FRotator(-8, 90, 0), TEXT("09_piazza_altezza_occhi")},
		{11, FVector::ZeroVector, FRotator::ZeroRotator, TEXT("09b_dialogo")},
		{13, FVector::ZeroVector, FRotator::ZeroRotator, TEXT("09c_interno_gilda")},
		{14, FVector::ZeroVector, FRotator::ZeroRotator, TEXT("09d_interno_locanda")},
		{16, FVector::ZeroVector, FRotator::ZeroRotator, TEXT("09e_bacheca_gilda")},
		{17, FVector::ZeroVector, FRotator::ZeroRotator, TEXT("09f_negozio")},
		{20, FVector::ZeroVector, FRotator::ZeroRotator, TEXT("09g_mappa_citta")},
		{21, FVector::ZeroVector, FRotator::ZeroRotator, TEXT("09h_equipaggiamento")},
		{22, FVector::ZeroVector, FRotator::ZeroRotator, TEXT("09i_negozio_manina")},
		{23, FVector::ZeroVector, FRotator::ZeroRotator, TEXT("09j_cielo_talenti")}, {24, FVector::ZeroVector, FRotator::ZeroRotator, TEXT("09k_abilita")}, {25, FVector::ZeroVector, FRotator::ZeroRotator, TEXT("09l_inventario")}, {26, FVector::ZeroVector, FRotator::ZeroRotator, TEXT("09m_armi")},
		{4, FVector::ZeroVector, FRotator::ZeroRotator, TEXT("10_piano1_arrivo")},
		{0, FVector::ZeroVector, FRotator(-12, 90, 0), TEXT("11_piano1_nord")},
		{0, FVector::ZeroVector, FRotator(-12, 270, 0), TEXT("12_piano1_sud")},
		{20, FVector::ZeroVector, FRotator(0, 0, 1), TEXT("13j_mappa_piano")},
		{10, FVector::ZeroVector, FRotator::ZeroRotator, TEXT("13b_mostro_1")},
		{10, FVector::ZeroVector, FRotator(0, 0, 1), TEXT("13c_mostro_2")},
		{10, FVector::ZeroVector, FRotator(0, 0, 2), TEXT("13d_mostro_3")},
		{18, FVector::ZeroVector, FRotator(0, 0, 0), TEXT("13e_velluto_succube")},
		{18, FVector::ZeroVector, FRotator(0, 0, 1), TEXT("13f_velluto_scarlatta")},
		{18, FVector::ZeroVector, FRotator(0, 0, 2), TEXT("13g_velluto_zaffira")},
		{18, FVector::ZeroVector, FRotator(0, 0, 3), TEXT("13h_velluto_morrigan")},
		{19, FVector::ZeroVector, FRotator::ZeroRotator, TEXT("13i_casa_del_peccato")},
		{5, FVector::ZeroVector, FRotator::ZeroRotator, TEXT("14_ritorno")},
		{6, FVector::ZeroVector, FRotator::ZeroRotator, TEXT("15_posa_Idle")},
		{6, FVector::ZeroVector, FRotator::ZeroRotator, TEXT("16_posa_Walk")},
		{6, FVector::ZeroVector, FRotator::ZeroRotator, TEXT("17_posa_Attack")},
		{6, FVector::ZeroVector, FRotator::ZeroRotator, TEXT("18_posa_Sit")},
		{7, FVector::ZeroVector, FRotator::ZeroRotator, TEXT("19_solo_vestiti")},
		{7, FVector::ZeroVector, FRotator(1, 0, 0), TEXT("19b_vestiti_senza_leader")},
		{8, FVector::ZeroVector, FRotator(90, 0, 0), TEXT("20_arma_P90")},
		{8, FVector::ZeroVector, FRotator(0, 0, 90), TEXT("21_arma_R90")},
		{8, FVector::ZeroVector, FRotator(0, 90, 0), TEXT("22_arma_Y90")},
		{8, FVector::ZeroVector, FRotator(-90, 0, 0), TEXT("23_arma_Pm90")},
		{9, FVector::ZeroVector, FRotator::ZeroRotator, TEXT("")} };
	if (PhotoStep >= (int32)UE_ARRAY_COUNT(Steps)) { PhotoStep = -1; return; }
	{ /* (20 nov) -fotosolo=09j,09k: solo gli scatti che cominciano cosi (il primo passo resta: prepara la partita) */ static FString MzSolo; static bool bMzSoloLetto = false; if (!bMzSoloLetto) { bMzSoloLetto = true; FParse::Value(FCommandLine::Get(), TEXT("fotosolo="), MzSolo, false); }
	  if (!MzSolo.IsEmpty() && PhotoStep > 0 && PhotoT <= 0.f) { TArray<FString> MzP; MzSolo.ParseIntoArray(MzP, TEXT(","));
		while (PhotoStep < (int32)UE_ARRAY_COUNT(Steps) - 1) { bool bOk = false; for (const FString& Pp : MzP) if (FString(Steps[PhotoStep].N).StartsWith(Pp)) bOk = true; if (bOk) break; PhotoStep++; } } }
	const FStep& St = Steps[PhotoStep];
	if (PhotoStep == 0 && !bPhotoPrepared) {   // inventario: cosa c'è di grosso in città (per scovare modelli fuori scala)
		TArray<FString> Inv; for (TActorIterator<AActor> It(GetWorld()); It; ++It) { AActor* A = *It; FVector O, E; A->GetActorBounds(false, O, E); if (E.GetMax() < 300.f || E.GetMax() > 500000.f) continue;
			FString MeshN; if (UStaticMeshComponent* C = A->FindComponentByClass<UStaticMeshComponent>()) { if (C->GetStaticMesh()) MeshN = C->GetStaticMesh()->GetName(); } else if (USkeletalMeshComponent* K = A->FindComponentByClass<USkeletalMeshComponent>()) { if (K->GetSkinnedAsset()) MeshN = K->GetSkinnedAsset()->GetName(); }
			Inv.Add(FString::Printf(TEXT("%-40s %-28s centro (%.0f,%.0f,%.0f) mezze misure (%.0f,%.0f,%.0f) scala %.2f"), *A->GetName(), *MeshN, O.X, O.Y, O.Z, E.X, E.Y, E.Z, A->GetActorScale3D().GetMax())); }
		Inv.Sort(); FFileHelper::SaveStringArrayToFile(Inv, *(FPaths::ProjectSavedDir() / TEXT("inventario_citta.txt")), FFileHelper::EEncodingOptions::ForceUTF8); }
	if (St.Kind == 9) { Mine(); PhotoStep = -1; UE_LOG(LogTemp, Warning, TEXT("[FOTO] FINE")); if (FParse::Param(FCommandLine::Get(), TEXT("foto"))) PC->ConsoleCommand(TEXT("quit")); return; }
	if (!bPhotoPrepared) { bPhotoPrepared = true;   // preparazione dell'inquadratura (una volta)
		if (St.Kind == 2) { if (IMC) if (auto* Sub = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer())) Sub->RemoveMappingContext(IMC); EnterMenuCamera(0); Mine(); }
		else if (St.Kind == 3) { OpenCreator(false); Mine(); }
		else if (St.Kind == 0) { if (UIState == 2) CloseCreator(true); else if (UIState != 3) StartPlay(); if (Look.Specie != EGolaSpecie::Umano) { Look.Specie = EGolaSpecie::Umano; Look.Sesso = EGolaSesso::Maschile; Look.Corna = 0; ApplyLook(); } Mine(); PC->SetControlRotation(St.R); }   // dopo le foto del creatore torna umano
		else if (St.Kind == 12) { const int32 Sp = (int32)St.R.Roll; Look.Specie = (EGolaSpecie)Sp; Look.Sesso = Sp == 1 ? EGolaSesso::Femminile : EGolaSesso::Maschile; if (Sp == 5) Look.Corna = 2;
			Look.Muscoli = Sp == 2 ? 0.85f : 0.5f; Look.Altezza = Sp == 3 ? 0.1f : Sp == 2 ? 0.85f : 0.5f; Look.Capelli = Sp; Look.Barba = Sp == 3 ? 6 : 0;
			Look.Pelle = Sp == 2 ? FLinearColor(0.35f, 0.5f, 0.3f) : Sp == 5 ? FLinearColor(0.55f, 0.15f, 0.15f) : Sp == 1 ? FLinearColor(0.9f, 0.78f, 0.68f) : FLinearColor(0.7f, 0.5f, 0.38f);
			SetClass(Sp == 2 ? EGolaClass::Scudiero : Sp == 3 ? EGolaClass::Arciere : Sp == 5 ? EGolaClass::Pistolero : EGolaClass::Spadaccino); ApplyLook(); LastMsg.Empty(); Mine(); }
		else if (St.Kind == 11) { Mine(); if (GM) { for (auto& I : GM->Interactables) if (I.Actor && I.Kind.StartsWith("npc_") && !I.Actor->IsHidden()) { SetActorLocation(I.Actor->GetActorLocation() + FVector(160, 0, 40)); PC->SetControlRotation(FRotator(-10, 180, 0)); GM->TalkToNpc(I.Kind.Mid(4)); break; } } }
		else if (St.Kind == 10) {   // primo piano di un mostro (il n-esimo vivo), luce di servizio per vederne i colori
			int32 Want = (int32)St.R.Roll, k = 0; AGolaFoe* Fo = nullptr; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead) { if (k++ == Want) { Fo = *It; break; } }
			if (Fo) { const FVector L = Fo->GetActorLocation(); const FVector Dir = FVector(1, 0.4f, 0).GetSafeNormal(); const float R = 260.f + Fo->GetSimpleCollisionRadius() * 2.f; FreeCam(L + Dir * R + FVector(0, 0, 80), (-Dir).Rotation() + FRotator(-10, 0, 0));
				Fo->CustomTimeDilation = 0.f; UE_LOG(LogTemp, Warning, TEXT("[FOTO] mostro %s"), *Fo->Def.Name); } }
		else if (St.Kind == 7 || St.Kind == 8) {
			if (St.Kind == 7) { GetMesh()->SetHiddenInGame(true); HairMesh->SetHiddenInGame(true); WeaponMesh->SetHiddenInGame(true);
				if (St.R.Pitch > 0.5f) GearMesh->SetLeaderPoseComponent(nullptr);
				auto BoneInfo = [](USkeletalMeshComponent* K, const TCHAR* Bn) { const int32 I = K->GetBoneIndex(Bn); if (I == INDEX_NONE) return FString(TEXT("(manca)")); const FTransform T = K->GetBoneTransform(I); return FString::Printf(TEXT("pos (%.0f,%.0f,%.0f) scala %.2f"), T.GetLocation().X, T.GetLocation().Y, T.GetLocation().Z, T.GetScale3D().X); };
				UE_LOG(LogTemp, Warning, TEXT("[FOTO] ossa: corpo head %s hand_r %s | vestiti head %s hand_r %s | ossa vestiti %d corpo %d, materiali vestiti %d"), *BoneInfo(GetMesh(), TEXT("head")), *BoneInfo(GetMesh(), TEXT("hand_r")), *BoneInfo(GearMesh, TEXT("head")), *BoneInfo(GearMesh, TEXT("hand_r")), GearMesh->GetNumBones(), GetMesh()->GetNumBones(), GearMesh->GetNumMaterials());
				for (int32 Mi = 0; Mi < GearMesh->GetNumMaterials(); Mi++) UE_LOG(LogTemp, Warning, TEXT("[FOTO] materiale vestiti %d: %s"), Mi, GearMesh->GetMaterial(Mi) ? *GearMesh->GetMaterial(Mi)->GetName() : TEXT("nessuno")); }
			else { GetMesh()->SetHiddenInGame(false); HairMesh->SetHiddenInGame(false); GearMesh->SetLeaderPoseComponent(GetMesh());   /* dopo la foto 'vestiti senza leader' i vestiti restavano a T accanto al corpo */ IConsoleManager::Get().FindConsoleVariable(TEXT("gola.ArmaP"))->Set(*FString::SanitizeFloat(St.R.Pitch)); IConsoleManager::Get().FindConsoleVariable(TEXT("gola.ArmaY"))->Set(*FString::SanitizeFloat(St.R.Yaw)); IConsoleManager::Get().FindConsoleVariable(TEXT("gola.ArmaR"))->Set(*FString::SanitizeFloat(St.R.Roll)); }
			PlayerAnimCur.Empty(); PlayerAnim(TEXT("Idle"), true, 6.f);
			const FVector F = GetActorForwardVector(); FreeCam(GetActorLocation() + F * 230.f + GetActorRightVector() * 60.f + FVector(0, 0, 40), (-F).Rotation() + FRotator(-8, -12, 0));
			UE_LOG(LogTemp, Warning, TEXT("[FOTO] vestiti %s visibili %d nascosti %d raggio %.0f, corpo raggio %.0f"), GearMesh->GetSkinnedAsset() ? *GearMesh->GetSkinnedAsset()->GetName() : TEXT("-"), GearMesh->IsVisible() ? 1 : 0, GearMesh->bHiddenInGame ? 1 : 0, GearMesh->Bounds.SphereRadius, GetMesh()->Bounds.SphereRadius); }
		else if (St.Kind == 6) { const FString Act = FString(St.N).RightChop(FString(St.N).Find(TEXT("posa_")) + 5); PlayerAnimCur.Empty(); PlayerAnim(*Act, true, 6.f);
			const FVector F = GetActorForwardVector(); FreeCam(GetActorLocation() + F * 320.f + FVector(0, 0, 30), (-F).Rotation() + FRotator(-5, 0, 0)); }
		else if (St.Kind == 1) { FVector L = St.L; if (GM && GM->CurrentFloor > 0) L += FVector(GetActorLocation().X, GetActorLocation().Y, 0); else { extern float GolaTerrenoAltezza(float X, float Y); L.Z += GolaTerrenoAltezza(L.X, L.Y); }   /* (14 nov) la citta e a conca: la camera delle foto segue il terreno */ FreeCam(L, St.R); }
		else if (St.Kind == 4) { int32 FotoPiano = 1; FParse::Value(FCommandLine::Get(), TEXT("fotopiano="), FotoPiano); if (GM) GM->EnterFloor(FMath::Clamp(FotoPiano, 1, 100)); Mine(); }   // (13 nov) -fotopiano=N per fotografare un bioma qualsiasi
		else if (St.Kind == 13 || St.Kind == 14) { Mine(); if (GM) { FString MzInt; const FString Want = St.Kind == 13 ? FString(TEXT("door:guild")) : FParse::Value(FCommandLine::Get(), TEXT("fotointerno="), MzInt) ? TEXT("door:") + MzInt : FString(TEXT("door:inn"));   /* (18 dic) -fotointerno=casa_mia: lo scatto 09d entra in un altro interno */ GM->Flags.Add(TEXT("mira_cucina_fatta")); if (GM->InInterior()) GM->ExitInterior();
			for (auto& I : GM->Interactables) if (I.Actor && I.Kind == Want) { FString L = I.Label; L.RemoveFromStart(TEXT("Entra — ")); GM->EnterInterior(Want.Mid(5), L, I.Actor); break; }
			FreeCam(GetActorLocation() + FVector(0, -120, 160), FRotator(-14, 90, 0)); } }
		else if (St.Kind == 16 || St.Kind == 17) { Mine(); if (GM) { GM->CloseMenu(); GM->Flags.Add(TEXT("erb_seen")); Monete = FMath::Max(Monete, 140); if (St.Kind == 16) GM->OpenMenu(1); else GM->NegozioApri(TEXT("erborista")); } }   // la bottega di Maud ora ha la manina (prima la foto mostrava la vecchia lista)
		else if (St.Kind == 15) { if (UIState != 2) OpenCreator(false); Look.OcchiColore = FLinearColor(0.25f, 0.45f, 0.8f); ApplyLook(); Mine();
			const FVector Hd = GetMesh()->GetSocketLocation(TEXT("head")); const FVector F = GetActorForwardVector(); FreeCam(Hd + F * 55.f + FVector(0, 0, 8), (-F).Rotation()); }
		else if (St.Kind == 5) { if (GM) GM->EnterCity(); Mine(); }
		else if (St.Kind == 18 && GM) {   // il Velluto: primo piano di una succube o di una regina coi modelli nuovi
			if (GM->CurrentFloor != 69) GM->EnterFloor(69);
			static const TCHAR* Chi[4] = { TEXT(""), TEXT("Scarlatta"), TEXT("Zaffira"), TEXT("Morrigan") }; const int32 Wq = (int32)St.R.Roll; AGolaFoe* Fo = nullptr;
			for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && (Wq == 0 ? It->Def.Name == TEXT("Succube") : It->BossName.StartsWith(Chi[Wq]))) { Fo = *It; break; }
			if (Fo) { for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) It->SetActorHiddenInGame(*It != Fo && FVector::Dist(It->GetActorLocation(), Fo->GetActorLocation()) < 700.f);   /* solo lei in foto: le regine stanno vicine e Scarlatta copriva Morrigan */ const FVector L = Fo->GetActorLocation(); FVector Dir = Fo->GetActorForwardVector(); FVector Cp = L + Dir * 260.f + Fo->GetActorRightVector() * 110.f + FVector(0, 0, 40);
			{ FCollisionQueryParams Qc; Qc.AddIgnoredActor(Fo); Qc.AddIgnoredActor(this); for (int32 a = 0; a < 8; a++) { FHitResult Hc; if (!GetWorld()->LineTraceSingleByChannel(Hc, L + FVector(0, 0, 60), Cp, ECC_Visibility, Qc)) break; Dir = Dir.RotateAngleAxis(45.f, FVector::UpVector); Cp = L + Dir * 260.f + FVector(0, 0, 40); } }   /* la camera finiva dentro un muro del Velluto: gira attorno finché la vede */ FreeCam(Cp, (L + FVector(0, 0, 30) - Cp).Rotation()); Fo->CustomTimeDilation = 0.f; UE_LOG(LogTemp, Warning, TEXT("[FOTO] velluto %s %s modello %s"), *Fo->Def.Name, *Fo->BossName, *Fo->CreatureAsset); }   // camera di tre quarti, verso il viso
			else UE_LOG(LogTemp, Warning, TEXT("[FOTO] velluto: nessuno trovato (%d)"), Wq); }
		else if ((St.Kind >= 20 && St.Kind <= 26 && St.Kind != 19) && GM) {   // le schermate nuove: mappa, equipaggiamento, negozio con la manina
			Mine(); GM->CloseMenu(); if (St.Kind == 20 && (int32)St.R.Roll == 1) { if (GM->CurrentFloor < 1) GM->EnterFloor(1); for (int32 k = 0; k < GM->Seen.Num(); k++) GM->Seen[k] = 1; }   // la pianta tutta scoperta, per vederla intera
			else { if (GM->CurrentFloor > 0) GM->EnterCity(); if (GM->InInterior()) GM->ExitInterior(); }
			if (St.Kind == 20) GM->OpenMenu(16);
			if (St.Kind == 21) { if (!ArmatureBorsa.Num()) for (const FGolaArmatura& A : FGolaGear::Armature()) if (A.Posto == EGolaPosto::Corpo) { ArmatureBorsa.Add(A); break; } GM->OpenMenu(15); }
			if (St.Kind == 22) { Monete = FMath::Max(Monete, 500); GM->NegozioApri(TEXT("armaiolo")); }
			if (St.Kind == 23) GM->OpenMenu(13); if (St.Kind == 24 && !bSkillsOpen) SkillsPressed(); if (St.Kind == 25) GM->OpenMenu(14); if (St.Kind == 26) GM->OpenMenu(10); }
		else if (St.Kind == 19 && GM) {   // la Casa del Peccato: le file delle trenta cortigiane
			Mine(); if (GM->CurrentFloor > 0) GM->EnterCity(); if (GM->InInterior()) GM->ExitInterior();
			for (auto& I : GM->Interactables) if (I.Actor && I.Kind == TEXT("door:piacere")) { GM->EnterInterior(TEXT("piacere"), TEXT("La Casa del Peccato"), I.Actor); break; }
			FreeCam(FVector(200000.f, -900.f, 300.f), FRotator(-12, 90, 0)); }   // gli interni ora stanno a X = 200000
	}
	if (PhotoT >= Wt && PhotoT - Dt < Wt) { Shot(St.N);
		if (APlayerController* MzPc = GetWorld()->GetFirstPlayerController()) if (MzPc->PlayerCameraManager) {   /* (19 nov) cosa c'è davanti alla camera: per riconoscere gli oggetti che coprono la foto */
			const FVector MzC = MzPc->PlayerCameraManager->GetCameraLocation(); for (int32 MzK = 0; MzK < 2; MzK++) { const FVector MzF = (MzPc->PlayerCameraManager->GetCameraRotation() + FRotator(MzK * 14.f, 0.f, 0.f)).Vector(); FHitResult MzH; FCollisionQueryParams MzQ; MzQ.AddIgnoredActor(this);
			if (GetWorld()->LineTraceSingleByChannel(MzH, MzC, MzC + MzF * 1500.f, ECC_Visibility, MzQ) && MzH.GetActor()) { const UStaticMeshComponent* MzSm = Cast<UStaticMeshComponent>(MzH.GetComponent());
				{ FVector MzO2, MzE2; MzH.GetActor()->GetActorBounds(false, MzO2, MzE2); UE_LOG(LogTemp, Warning, TEXT("[FOTO] %s: davanti a %.0f cm %s.%s (%s) a %s; attore a %s rot %s, ingombro y %.0f..%.0f; camera %s"), St.N, MzH.Distance, *MzH.GetActor()->GetName(), *MzH.GetComponent()->GetName(), MzSm && MzSm->GetStaticMesh() ? *MzSm->GetStaticMesh()->GetName() : TEXT("-"), *MzH.ImpactPoint.ToCompactString(), *MzH.GetActor()->GetActorLocation().ToCompactString(), *MzH.GetActor()->GetActorRotation().ToCompactString(), MzO2.Y - MzE2.Y, MzO2.Y + MzE2.Y, *MzC.ToCompactString()); } } } } }
	if (PhotoT >= Wt + 0.6f) { if ((St.Kind == 16 || St.Kind == 17 || (St.Kind >= 20 && St.Kind <= 26)) && GM) { GM->CloseMenu(); if (bSkillsOpen) SkillsPressed(); } if (St.Kind == 11 && GM) for (int k = 0; k < 12 && GM->InDialogue(); k++) GM->Choose(0); PhotoStep++; PhotoT = 0.f; bPhotoPrepared = false; }
}

void AGolaCharacter::StartSelfTest() { TestStep = 0; { int32 MzDal = 0; if (FParse::Value(FCommandLine::Get(), TEXT("collaudodal="), MzDal) && MzDal > 0) TestStep = MzDal; }   /* (23 nov) -collaudodal=N: parte dal passo N (per riprovare una prova sola) */  TestT = 0.f; TestLog.Empty(); GT = FTestState(); TestLog.Add(TEXT("COLLAUDO LA GOLA — ") + FDateTime::Now().ToString()); }

void AGolaCharacter::TestTick(float Dt) {
	TestT += Dt;
	// "video" del collaudo: durante i passi di movimento e combattimento salva un fotogramma ogni 0,15 s in Saved/Video
	// (ciclo.bat li cancella all'inizio del giro successivo e alla fine della notte)
	{ static float RecT = 0.f; static int32 Fr = 0, LastStep = -99; static const TSet<int32> Rec = { 1, 6, 8, 19, 20, 21, 22, 34, 37 };
	  if (TestStep != LastStep) { LastStep = TestStep; Fr = 0; RecT = 0.f; }
	  if (Rec.Contains(TestStep) && FParse::Param(FCommandLine::Get(), TEXT("video")) && Fr < 26) { RecT -= Dt; if (RecT <= 0.f) { RecT = 0.15f; FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Video") / FString::Printf(TEXT("passo%02d_%02d.png"), TestStep, Fr++), true, false); } } }
	APlayerController* PC = Cast<APlayerController>(GetController());
	UEnhancedInputLocalPlayerSubsystem* Sub = PC ? ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer()) : nullptr;
	AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this));
	auto Inj = [&](UInputAction* A, FVector V) { if (Sub && A) Sub->InjectInputForAction(A, FInputActionValue(V), {}, {}); };
	auto Res = [&](const FString& Name, bool bOk, const FString& Det) { const FString L = FString::Printf(TEXT("%s  %-30s %s   [z=%.0f]"), bOk ? TEXT("OK ") : TEXT("KO "), *Name, *Det, GetActorLocation().Z); TestLog.Add(L); UE_LOG(LogTemp, Warning, TEXT("[COLLAUDO] %s"), *L); (bOk ? GT.Ok : GT.Ko)++; };
	auto Flat = [](FVector V) { V.Z = 0; return V; };
	// direzione libera: la prima di 8 in cui un raggio lungo Dist dal punto O non tocca muri, oggetti o persone (i test non devono partire contro un ostacolo)
	auto FreeDir = [&](const FVector& O, float Dist, AActor* Ign) { FCollisionQueryParams Qp; Qp.AddIgnoredActor(this); if (Ign) Qp.AddIgnoredActor(Ign);
		for (int32 k = 0; k < 8; k++) { const FVector Dir = FRotator(0.f, k * 45.f, 0.f).Vector(); FHitResult Hh;
			if (!GetWorld()->SweepSingleByChannel(Hh, O + FVector(0, 0, 40), O + FVector(0, 0, 40) + Dir * Dist, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeSphere(45.f), Qp)) return Dir; }
		return FVector(1, 0, 0); };
	// ogni passo ha fasi: 0 = preparazione (una volta), 1 = azione (una volta, dopo un attimo), 2 = verifica
	int32& Ph = GT.Phase;
	auto Next = [&]() { TestStep++; TestT = 0.f; Ph = 0; };
	auto Once = [&](int32 Want, float After) { if (Ph == Want && TestT >= After) { Ph++; return true; } return false; };
	auto Press = [&](UInputAction* A) { Inj(A, FVector(1, 0, 0)); };   // un "tocco": un solo frame
	const float Yaw = GetControlRotation().Yaw;
	{ // GUARDIA: ogni cambio di passo finisce nel log; un passo fermo da più di 120 s viene segnato KO e si va avanti
	  // (la notte dell'8 nov il collaudo si è incastrato dopo la prova della Setta e il ciclo l'ha chiuso a forza dopo 30 minuti, senza resoconto)
	  static int32 UltimoPasso = -1, UltimaFase = -1; static double InizioPasso = 0.0; const double Ora = FPlatformTime::Seconds();
	  if (TestStep != UltimoPasso) { UltimoPasso = TestStep; UltimaFase = Ph; InizioPasso = Ora; UE_LOG(LogTemp, Warning, TEXT("[TEST] passo %d"), TestStep); }
	  else if (Ph != UltimaFase) { UltimaFase = Ph; InizioPasso = Ora; }   // ogni fase che avanza conta come progresso (la prova dei padroni ne fa 20 di fila nello stesso passo)
	  else if (Ora - InizioPasso > 120.0) { Res(FString::Printf(TEXT("Passo %d bloccato"), TestStep), false, FString::Printf(TEXT("fermo da 120 s alla fase %d, piano %d"), Ph, GM ? GM->CurrentFloor : -1)); if (TestStep == 83 && Ph > 0 && GM) GT.Cuore.Chiudi(GM, this);
		else { bGodMode = false; if (GM) { GM->CloseMenu(); if (GM->InInterior()) GM->ExitInterior(); } }
		const bool bMzSoloCuore = TestStep == 83 && FParse::Param(FCommandLine::Get(), TEXT("solofinale"));
		Next(); if (bMzSoloCuore) TestStep = 10000; return; } }
	  { static float VidT = 0.f; static int32 VidN = 0; VidT -= GetWorld()->GetDeltaSeconds(); if (VidT <= 0.f && VidN < 20000 && !FParse::Param(FCommandLine::Get(), TEXT("novideo"))) { VidT = 2.f;   /* (25 nov) era 0,1 s: una foto a fotogramma, il collaudo andava a 2 fps */ FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Video") / TEXT("collaudo") / FString::Printf(TEXT("f%05d_passo%03d.png"), VidN++, TestStep), true, false); } }   /* (Brendon, 13 nov) "fai un video di tutta la prova e analizzalo": un fotogramma al secondo */
	switch (TestStep) {
	case 0: if (Once(0, 1.5f)) {
		Res(TEXT("Mappatura comandi"), Sub && IMC && Sub->HasMappingContext(IMC), IMC ? TEXT("IMC_Gola attivo") : TEXT("IMC_Gola mancante"));
		int32 Miss = 0; for (UInputAction* A : { IA_Move, IA_Look, IA_Attack, IA_Block, IA_Roll, IA_Interact, IA_View, IA_Grab, IA_Throw, IA_Dono1, IA_Dono2, IA_Dono3, IA_Pause, IA_Potion, IA_Drink, IA_Skills, IA_Compass }) if (!A) Miss++;
		Res(TEXT("Azioni di input caricate"), Miss == 0, FString::Printf(TEXT("%d mancanti"), Miss));
		if (Sub) { int32 Pad = 0, Arr = 0; for (UInputAction* A : { IA_Move, IA_Look, IA_Attack, IA_Block, IA_Roll, IA_Interact, IA_View, IA_Grab, IA_Throw, IA_Dono1, IA_Dono2, IA_Dono3, IA_Pause, IA_Potion, IA_Drink, IA_Skills, IA_Compass }) if (A) for (const FKey& Kk : Sub->QueryKeysMappedToAction(A)) { if (Kk.IsGamepadKey()) Pad++; if (A == IA_Move && (Kk == EKeys::Up || Kk == EKeys::Down)) Arr++; }
		  Res(TEXT("Tasti controller"), Pad >= 12,   /* (29 nov) pad alla Revengeance: L1, R1 e R2 li gestisce il codice */ FString::Printf(TEXT("%d mappature gamepad"), Pad)); Res(TEXT("Frecce per muoversi"), Arr >= 2, FString::Printf(TEXT("%d"), Arr)); }
		Res(TEXT("Corpo del giocatore"), bGolaBody, bGolaBody ? TEXT("SK_Gola_Corpo") : TEXT("manichino di riserva"));
		Res(TEXT("Vestiti della classe"), GearMesh && GearMesh->GetSkinnedAsset() && GearMesh->IsVisible(), GearMesh && GearMesh->GetSkinnedAsset() ? *GearMesh->GetSkinnedAsset()->GetName() : TEXT("nessun set caricato"));
		Res(TEXT("Animazione"), !PlayerAnimCur.IsEmpty(), PlayerAnimCur);
		if (GearMesh && GearMesh->GetSkinnedAsset()) { const float Rg = GearMesh->Bounds.SphereRadius, Rb = GetMesh()->Bounds.SphereRadius; Res(TEXT("Taglia dei vestiti"), Rg > Rb * 0.5f && Rg < Rb * 1.6f, FString::Printf(TEXT("vestiti %.0f cm, corpo %.0f cm, materiali %d"), Rg, Rb, GearMesh->GetNumMaterials())); }
		for (UStaticMeshComponent* Pc : { HairMesh, BeardMesh, HornMesh, WeaponMesh, ShieldMesh }) if (Pc && Pc->GetStaticMesh() && Pc->IsVisible()) Res(FString(TEXT("Misura ")) + Pc->GetName(), Pc->Bounds.SphereRadius < 150.f, FString::Printf(TEXT("%s raggio %.0f cm"), *Pc->GetStaticMesh()->GetName(), Pc->Bounds.SphereRadius));
		{ FVector O, E; GetActorBounds(false, O, E); FString Big; TArray<UPrimitiveComponent*> Cs; GetComponents<UPrimitiveComponent>(Cs); for (UPrimitiveComponent* Pc : Cs) if (Pc->Bounds.SphereRadius > 300.f && Pc->IsVisible()) Big += FString::Printf(TEXT("%s(%.0f, visibile %d) "), *Pc->GetName(), Pc->Bounds.SphereRadius, Pc->IsVisible() ? 1 : 0);
		  Res(TEXT("Ingombro del personaggio"), Big.IsEmpty(), FString::Printf(TEXT("mezze misure %.0f x %.0f x %.0f  %s"), E.X, E.Y, E.Z, *Big)); }
		Res(TEXT("Corpo visibile"), GetMesh()->IsVisible() && GetMesh()->GetSkinnedAsset() != nullptr, FString::Printf(TEXT("raggio %.0f cm"), GetMesh()->Bounds.SphereRadius));
		Res(TEXT("A terra"), GetCharacterMovement()->IsMovingOnGround(), FString::Printf(TEXT("z=%.0f"), GetActorLocation().Z));
		const float CD = FVector::Dist(Cam->GetComponentLocation(), GetActorLocation());
		Res(TEXT("Distanza camera"), CD > 200.f && CD < 600.f, FString::Printf(TEXT("%.0f cm"), CD));
		GT.Pos = GetActorLocation(); Next(); } break;
	// --- movimento: 4 direzioni (si tiene premuto: un'iniezione per frame)
	case 1: case 2: case 3: case 4: {
		static const FVector Dv[] = { FVector(0, 1, 0), FVector(0, -1, 0), FVector(1, 0, 0), FVector(-1, 0, 0) };
		static const TCHAR* Nm[] = { TEXT("Avanti (W)"), TEXT("Indietro (S)"), TEXT("Destra (D)"), TEXT("Sinistra (A)") };
		static const float Ya[] = { 0.f, 180.f, 90.f, -90.f };
		const int32 i = TestStep - 1;
		const float T0 = i == 0 ? 3.f : 0.f;   /* (21 nov) il primo passo aspetta 3 s: all'avvio il gioco carica ancora e il personaggio fa 72 cm invece di 150 */
		if (TestT < T0) break;
		if (Once(0, T0)) GT.Pos = GetActorLocation();
		if (TestT < T0 + 1.2f) Inj(IA_Move, Dv[i]);
		else if (TestT > T0 + 1.4f) { const FVector D = Flat(GetActorLocation() - GT.Pos); const float Al = FVector::DotProduct(D.GetSafeNormal(), FRotator(0, Yaw + Ya[i], 0).Vector());
			Res(Nm[i], D.Size() > 150.f && Al > 0.7f, FString::Printf(TEXT("%.0f cm, allineamento %.2f"), D.Size(), Al)); Next(); } } break;
	case 5: if (Once(0, 0.f)) GT.Yaw = Yaw; if (TestT < 0.5f) Inj(IA_Look, FVector(4, 0, 0)); else if (TestT > 0.7f) { const float DY = FMath::Abs(FMath::FindDeltaAngleDegrees(GT.Yaw, Yaw)); Res(TEXT("Girare la camera (mouse)"), DY > 5.f, FString::Printf(TEXT("%.0f gradi"), DY)); Next(); } break;
	case 6: if (Once(0, 0.2f)) Press(IA_Attack); if (Ph == 1 && (bAttacking || AttackCd > 0.f)) { Res(TEXT("Attacco (clic sinistro)"), true, FString::Printf(TEXT("animazione %s"), *PlayerAnimCur)); Ph = 9; } if (TestT > 1.2f) { if (Ph != 9) Res(TEXT("Attacco (clic sinistro)"), false, TEXT("nessun fendente")); Next(); } break;
	case 7: if (TestT < 0.5f) Inj(IA_Block, FVector(1, 0, 0)); else if (Once(0, 0.5f)) { Res(TEXT("Parata / arco (clic destro)"), Cls == EGolaClass::Scudiero ? bBlocking : Cls == EGolaClass::Arciere ? bBowCharging : true, FString::Printf(TEXT("classe %s (lo Spadaccino para attaccando)"), *UEnum::GetDisplayValueAsText(Cls).ToString())); } else if (TestT > 1.f) Next(); break;
	case 8: { static float MaxZ = 0.f, Z0 = 0.f; static FVector P1 = FVector::ZeroVector; static bool bAffondo = false;
		if (Once(0, 0.3f)) { SetActorRotation(FRotator(0.f, (-FreeDir(GetActorLocation(), 400.f, nullptr)).Rotation().Yaw, 0.f)); GT.Stam = Stamina; GT.Pos = GetActorLocation(); Press(IA_Roll); }   /* (14 nov) le spalle verso uno spazio libero: dietro c era il braciere di pietra (con collisione) */
		if (Once(1, 1.0f)) { Res(TEXT("Schivata (Spazio)"), FVector::Dist2D(GetActorLocation(), GT.Pos) > 60.f, FString::Printf(TEXT("%.0f cm, stamina %.0f -> %.0f; dil %.2f mondo %.2f ignoraMov %d modo %d rolling %d RollT %.2f vmax %.0f"), FVector::Dist2D(GetActorLocation(), GT.Pos), GT.Stam, Stamina, CustomTimeDilation, UGameplayStatics::GetGlobalTimeDilation(this), (GetController() && GetController()->IsMoveInputIgnored()) ? 1 : 0, (int32)GetCharacterMovement()->MovementMode.GetValue(), bRolling ? 1 : 0, RollT, GetCharacterMovement()->MaxWalkSpeed)); Stamina = MaxStamina; }   /* (29 nov) diagnosi: la schivata da ferma faceva 33 cm */
		if (TestT > 1.0f && TestT < 2.2f) Inj(IA_Move, FVector(0, 1, 0));   /* (13 nov) capriola camminando: a terra, nella direzione del movimento; poi un'altra con l'attacco in coda = Affondo */
		static FVector2D MiIn = FVector2D::ZeroVector; static float DCap = 0.f;
		if (Once(2, 1.2f)) { { const float MzYw = FreeDir(GetActorLocation(), 400.f, nullptr).Rotation().Yaw; SetActorRotation(FRotator(0.f, MzYw, 0.f)); if (PC) PC->SetControlRotation(FRotator(-10.f, MzYw, 0.f)); }   /* (30 nov) avanti = verso lo spazio libero: prima rotolava contro l ostacolo (59-277 cm) */ P1 = GetActorLocation(); Z0 = P1.Z; MaxZ = Z0; bAffondo = false; MiIn = MoveInput; Press(IA_Roll); }
		if (Ph == 3 && TestT < 1.85f) MaxZ = FMath::Max(MaxZ, GetActorLocation().Z);
		if (Once(3, 1.85f)) { DCap = FVector::Dist2D(GetActorLocation(), P1); Res(TEXT("Capriola camminando (a terra, lunga)"), DCap > 280.f && MaxZ - Z0 < 45.f, FString::Printf(TEXT("%.0f cm, salto %.0f cm, direzione premuta (%.1f,%.1f)"), DCap, MaxZ - Z0, MiIn.X, MiIn.Y)); Stamina = MaxStamina; Press(IA_Roll); }
		if (Ph == 4 && (bRolling || TestT > 2.6f)) { Ph = 5; Press(IA_Attack); }   /* (19 nov) l'attacco quando la capriola è davvero partita: con pochi fps partiva in ritardo */
		if (Ph >= 5 && TestT < 3.6f && LastRollEnd < 0.f) bAffondo = true;
		if (Once(5, 3.6f)) { Res(TEXT("Attacco in coda alla capriola (Affondo)"), bAffondo, bAffondo ? FString() : FString::Printf(TEXT("l'attacco premuto in capriola si è perso (fine capriola %.2f s fa, cd %.2f, combo %d, stamina %.0f, in capriola %d)"), GetWorld()->GetTimeSeconds() - LastRollEnd, AttackCd, Combo, Stamina, bRolling ? 1 : 0)); Next(); } } break;
	case 9: if (Once(0, 0.2f)) Press(IA_View); if (Once(1, 0.8f)) { Res(TEXT("Prima persona (V)"), bFirstPerson, TEXT("")); Press(IA_View); } if (Once(2, 1.4f)) { Res(TEXT("Ritorno in terza persona (V)"), !bFirstPerson, TEXT("")); Next(); } break;
	case 10: if (Ph == 1 && TestT < 1.2f) { UPrimitiveComponent* B = GetCharacterMovement()->GetMovementBase(); const FVector V = GetVelocity(); if (V.Size() > 1200.f || FMath::Fmod(TestT, 0.2f) < Dt) TestLog.Add(FString::Printf(TEXT("     t=%.2f z=%.0f v=(%.0f,%.0f,%.0f) modo=%d base=%s"), TestT, GetActorLocation().Z, V.X, V.Y, V.Z, (int32)GetCharacterMovement()->MovementMode.GetValue(), B ? *B->GetOwner()->GetName() : TEXT("-"))); }
		if (Once(0, 0.2f)) { GT.Pot = Potions; HP = MaxHP * 0.5f; GT.HP = HP; Press(IA_Potion); } if (Once(1, 1.2f)) { Res(TEXT("Erba curativa (H)"), Potions == GT.Pot - 1 && HP > GT.HP, FString::Printf(TEXT("erbe %d -> %d, vita %.0f -> %.0f"), GT.Pot, Potions, GT.HP, HP)); Next(); } break;
	case 11: if (Once(0, 0.2f)) { GT.Acq = AcquaBenedetta; Press(IA_Drink); } if (Once(1, 0.8f)) { Res(TEXT("Acqua benedetta (J)"), AcquaBenedetta == GT.Acq - 1, FString::Printf(TEXT("%d -> %d"), GT.Acq, AcquaBenedetta)); Next(); } break;
	case 12: if (Once(0, 0.1f)) { Lacer = 95.f; DonoCd1 = DonoCd2 = DonoCd3 = 0.f; Press(IA_Dono1); } if (Once(1, 0.6f)) { Res(TEXT("Passo Grigio (Shift)"), DonoCd1 > 0.f, TEXT("")); Press(IA_Dono2); } if (Once(2, 1.2f)) { Res(TEXT("Mano di Cenere (F)"), DonoCd2 > 0.f, TEXT("")); Press(IA_Dono3); } if (Once(3, 1.8f)) { Res(TEXT("Ultima Forma (G)"), DonoCd3 > 0.f || bAvatar, TEXT("")); Lacer = 0.f; HP = MaxHP; Next(); } break;
	case 13: if (Once(0, 0.2f)) Press(IA_Skills); if (Once(1, 0.7f)) { Res(TEXT("Abilità (K)"), bSkillsOpen, TEXT("")); Press(IA_Skills); } if (Once(2, 1.2f)) { Res(TEXT("Chiudere abilità (K)"), !bSkillsOpen, TEXT("")); Next(); } break;
	case 14: if (Once(0, 0.2f)) { MountsOwned |= 1; ToggleMount(); GT.Pos = GetActorLocation(); GT.FoeHP = 0.f; if (APlayerController* PCm = Cast<APlayerController>(GetController())) PCm->SetControlRotation(FRotator(0.f, FreeDir(GetActorLocation(), 900.f, nullptr).Rotation().Yaw, 0.f)); } if (Ph == 1 && TestT > 0.4f && TestT < 1.8f) { Inj(IA_Move, FVector(0, 1, 0)); GT.FoeHP = FMath::Max(GT.FoeHP, (float)GetVelocity().Size2D()); } if (Once(1, 2.0f)) { { const float Dd = FVector::Dist2D(GetActorLocation(), GT.Pos); Res(TEXT("Cavalcatura"), bMounted && (Dd > 500.f || GT.FoeHP > 700.f) && Dd < 4000.f, FString::Printf(TEXT("%.0f cm in sella (velocita' massima raggiunta %.0f), da (%.0f,%.0f,%.0f) a (%.0f,%.0f,%.0f), limite %.0f"), Dd, GT.FoeHP, GT.Pos.X, GT.Pos.Y, GT.Pos.Z, GetActorLocation().X, GetActorLocation().Y, GetActorLocation().Z, GetCharacterMovement()->MaxWalkSpeed)); } ToggleMount(); Res(TEXT("Smontare"), !bMounted, TEXT("")); SetActorLocation(GT.Pos); Next(); } break;   // torna al punto di partenza: gli altri test partono da lì
	case 15: if (Once(0, 0.f) && GM) {   // parlare con un NPC: mi metto davanti al primo che trovo
		bool bFound = false; for (auto& I : GM->Interactables) if (I.Actor && I.Kind.StartsWith("npc_") && !I.Actor->IsHidden()) { const FVector L = I.Actor->GetActorLocation(); SetActorLocation(L + FVector(140, 0, 40)); if (PC) PC->SetControlRotation(FRotator(-10, 180, 0)); GT.Npc = I.Label; bFound = true; break; }
		if (!bFound) { Res(TEXT("Dialogo con NPC"), false, TEXT("nessun NPC in città")); Next(); break; } }
		if (Once(1, 0.6f)) { if (GM) { GM->WorldMsgT = 0.f; FInteractable* Fi = GM->FocusInteractable(this); GT.Npc += FString::Printf(TEXT(" | a fuoco: %s"), Fi ? *Fi->Label : TEXT("niente")); } Press(IA_Interact); }
		if (Once(2, 1.4f)) { const bool bD = GM && GM->InDialogue(); const bool bRefused = GM && GM->WorldMsgT > 0.f && !GM->WorldMsg.IsEmpty(); Res(TEXT("Dialogo con NPC (E)"), bD || bRefused, bD ? GM->CurDlg.Nodes[GM->DlgNode].Speaker : bRefused ? FString(TEXT("rifiuta: ")) + GM->WorldMsg : FString(TEXT("nessuna reazione da ")) + GT.Npc); for (int k = 0; k < 12 && GM && GM->InDialogue(); k++) GM->Choose(0); Next(); } break;
	case 16: if (Once(0, 0.f) && GM) GM->EnterFloor(1); if (Once(1, 2.5f) && GM) {
		int32 NF = 0; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead) { NF++; if (!GT.Foe.IsValid()) GT.Foe = *It; }
		int32 NC = 0; for (TActorIterator<AGolaChest> It(GetWorld()); It; ++It) { NC++; if (!GT.Chest.IsValid() && !It->bOpened) GT.Chest = *It; }
		Res(TEXT("Piano 1 generato"), GM->CurrentFloor == 1 && NF > 0 && NC > 0, FString::Printf(TEXT("%d mostri, %d casse"), NF, NC));
		Res(TEXT("A terra nel piano"), GetCharacterMovement()->IsMovingOnGround(), FString::Printf(TEXT("z=%.0f"), GetActorLocation().Z));
		FString OT, OS; FVector OW; const bool bObj = GM->CurrentObjective(this, OT, OW, OS); Res(TEXT("Obiettivo del piano"), bObj && !OT.IsEmpty(), OT + (OW.IsZero() ? TEXT(" (senza segnalino)") : TEXT(" (con segnalino)")));
		Next(); } break;
	case 17: if (Once(0, 0.f)) { if (!GT.Chest.IsValid()) { Res(TEXT("Aprire una cassa (E)"), false, TEXT("nessuna cassa")); Next(); break; } const FVector C = GT.Chest->GetActorLocation(); SetActorLocation(C + FVector(85, 0, 70)); }
		if (Once(1, 0.8f)) Press(IA_Interact); if (Once(2, 1.5f)) { Res(TEXT("Aprire una cassa (E)"), GT.Chest.IsValid() && GT.Chest->bOpened, GT.Chest.IsValid() ? FString::Printf(TEXT("dist %.0f"), FVector::Dist(GT.Chest->GetActorLocation(), GetActorLocation())) : TEXT("")); Next(); } break;
	case 18: {   // combattimento: resto attaccato al mostro e lo colpisco per 4 secondi
		if (Once(0, 0.f)) { if (!GT.Foe.IsValid()) { Res(TEXT("Colpire un mostro"), false, TEXT("nessun mostro")); Next(); break; } GT.FoeHP = GT.Foe->HP; HP = MaxHP; }
		if (GT.Foe.IsValid() && !GT.Foe->bDead) { AGolaFoe* F = GT.Foe.Get(); const FVector D = Flat(F->GetActorLocation() - GetActorLocation()); if (D.Size() > 150.f + F->GetSimpleCollisionRadius()) SetActorLocation(F->GetActorLocation() - D.GetSafeNormal() * (110.f + F->GetSimpleCollisionRadius()) + FVector(0, 0, 30)); SetActorRotation(FRotator(0, D.Rotation().Yaw, 0)); IFrames = 1.f; }
		if (FMath::Fmod(TestT, 0.6f) < FMath::Fmod(TestT - Dt, 0.6f)) Press(IA_Attack);
		if (TestT > 4.f) { const float NowHP = GT.Foe.IsValid() ? GT.Foe->HP : -1.f; Res(TEXT("Colpire un mostro"), !GT.Foe.IsValid() || NowHP < GT.FoeHP || GT.Foe->bDead, FString::Printf(TEXT("%s vita %.0f -> %.0f"), GT.Foe.IsValid() ? *GT.Foe->Def.Name : TEXT("?"), GT.FoeHP, NowHP)); IFrames = 0.f; Next(); } } break;
	// --- COMBATTIMENTO: combo, parata, scudo, arco, pistola, abilità ---
	case 19: {   // combo dello Spadaccino: tre fendenti di fila, animazioni diverse
		if (Once(0, 0.f)) { SetClass(EGolaClass::Spadaccino); Combo = 0; AttackCd = 0.f; GT.Npc.Empty(); }
		for (int k = 0; k < 3; k++) if (Once(1 + k, 0.3f + k * 0.42f)) { Press(IA_Attack); }
		if (Ph >= 2 && Ph <= 4 && !PlayerAnimCur.IsEmpty() && !GT.Npc.Contains(PlayerAnimCur)) GT.Npc += PlayerAnimCur + TEXT(" ");
		if (Once(4, 2.0f)) { int32 Distinct = 0; for (const TCHAR* An : { TEXT("Attack "), TEXT("Attack2 "), TEXT("Attack3 "), TEXT("Leggero1 "), TEXT("Leggero2 "), TEXT("Leggero3 "), TEXT("Aur_Primary_Attack_A "), TEXT("Aur_Primary_Attack_B "), TEXT("Aur_Primary_Attack_C "), TEXT("Aur_Primary_Attack_Slow_B ") })   /* (28 nov) la catena ora usa Leggero1-3 o le clip di Aurora */ if (GT.Npc.Contains(An)) Distinct++; Res(TEXT("Combo a 3 colpi"), Distinct >= 2, FString::Printf(TEXT("animazioni viste: %s"), *GT.Npc)); Next(); } } break;
	case 20: {   // parata alla Metal Gear: attacco verso il nemico mentre ti colpisce
		AGolaFoe* F = nullptr; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead) { F = *It; break; }
		if (!F) { Res(TEXT("Parata (attacco verso il nemico)"), false, TEXT("nessun mostro")); Next(); break; }
		if (Once(0, 0.f)) { const FVector D = Flat(F->GetActorLocation() - GetActorLocation()); SetActorLocation(F->GetActorLocation() - D.GetSafeNormal() * (F->GetSimpleCollisionRadius() + 120.f) + FVector(0, 0, 30));   /* (1 dic) fuori dalla capsula: i mostri larghi ora l hanno larga quanto il corpo */ if (PC) PC->SetControlRotation(FRotator(-10, D.Rotation().Yaw, 0)); SetActorRotation(FRotator(0, D.Rotation().Yaw, 0)); AttackCd = 0.f; Combo = 0; HP = MaxHP; IFrames = 0.f; }
		if (Once(1, 0.5f)) { MoveInput = FVector2D(0, 1); AttackPressed(); FGolaAttackDef A; A.Kind = EGolaAtk::Normale; A.Damage = 20.f; GT.HP = HP; const bool bHit = ReceiveHit(F, A, F->GetActorLocation()); MoveInput = FVector2D::ZeroVector;
			Res(TEXT("Parata (attacco verso il nemico)"), !bHit && HP >= GT.HP, FString::Printf(TEXT("vita %.0f -> %.0f, colpo %s"), GT.HP, HP, bHit ? TEXT("subito") : TEXT("parato"))); UGameplayStatics::SetGlobalTimeDilation(this, 1.f); }
		if (Once(2, 1.0f)) { FGolaAttackDef A; A.Kind = EGolaAtk::Imparabile; A.Damage = 10.f; MoveInput = FVector2D(0, 1); bAttacking = true; AttackT = 0.f; GT.HP = HP; const bool bHit = ReceiveHit(F, A, F->GetActorLocation()); MoveInput = FVector2D::ZeroVector;
			Res(TEXT("Attacco rosso non parabile"), bHit && HP < GT.HP, FString::Printf(TEXT("vita %.0f -> %.0f"), GT.HP, HP)); HP = MaxHP; bStaggered = false; Next(); } } break;
	case 21: {   // Scudiero: guardia frontale
		AGolaFoe* F = nullptr; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead) { F = *It; break; }
		if (!F) { Next(); break; }
		if (Once(0, 0.f)) { { int32 Mz = -1; for (int32 i = 0; i < Armi.Num(); i++) if (const FGolaArmaDef* Dm = FGolaGear::Arma(Armi[i].Def)) if (Dm->Tipo == EGolaArmaTipo::Mazza) Mz = i;   // senza classi lo scudo viene dalla mazza in mano
				if (Mz < 0) for (const FGolaArmaDef& Dm : FGolaGear::Armi()) if (Dm.Tipo == EGolaArmaTipo::Mazza) { Armi.Add(FGolaGear::Nuova(Dm.Nome)); Mz = Armi.Num() - 1; break; } if (Mz >= 0) ArmaSel = Mz; }
			ManoSx = 1;   /* lo scudo nell'altra mano (7 novembre: non viene più da solo con la mazza) */ SetClass(EGolaClass::Scudiero); const FVector D = Flat(F->GetActorLocation() - GetActorLocation()); SetActorRotation(FRotator(0, D.Rotation().Yaw, 0)); HP = MaxHP; Stamina = MaxStamina; IFrames = 0.f; bRolling = false; }
		if (Ph == 1 && TestT < 1.2f) Inj(IA_Block, FVector(1, 0, 0));
		if (Once(1, 0.8f)) { FGolaAttackDef A; A.Kind = EGolaAtk::Normale; A.Damage = 30.f; GT.HP = HP; GT.Stam = Stamina; IFrames = 0.f; const FVector D = Flat(F->GetActorLocation() - GetActorLocation()); SetActorRotation(FRotator(0, D.Rotation().Yaw, 0)); ReceiveHit(F, A, F->GetActorLocation());
			Res(TEXT("Scudo alzato (clic destro)"), bBlocking && GT.HP - HP < 10.f && (Stamina < GT.Stam || GT.HP - HP < 0.5f) /* parata perfetta: niente stamina */, FString::Printf(TEXT("danno %.0f su 30, stamina %.0f -> %.0f, scudo visibile %d"), GT.HP - HP, GT.Stam, Stamina, ShieldMesh->IsVisible() ? 1 : 0)); }
		if (Once(2, 1.6f)) { Res(TEXT("Scudo abbassato"), !bBlocking, TEXT("")); ManoSx = 0; Next(); } } break;
	case 22: {   // Arciere: carica e tira
		if (Once(0, 0.f)) { int32 Ai = -1; for (int32 i = 0; i < Armi.Num(); i++) if (const FGolaArmaDef* Da = FGolaGear::Arma(Armi[i].Def)) if (Da->Tipo == EGolaArmaTipo::Arco) Ai = i;   // senza classi l'arco viene dall'arma in mano
			if (Ai < 0) for (const FGolaArmaDef& Da : FGolaGear::Armi()) if (Da.Tipo == EGolaArmaTipo::Arco) { Armi.Add(FGolaGear::Nuova(Da.Nome)); Ai = Armi.Num() - 1; break; } if (Ai >= 0) ArmaSel = Ai;
			SetClass(EGolaClass::Arciere); AdeguaStileAllArma(); GT.Pot = TracerCount; }
		if (Ph == 1 && TestT < 1.0f) Inj(IA_Attack, FVector(1, 0, 0));   // tieni premuto = carica, rilascia = tira
		if (Once(1, 1.4f)) { Res(TEXT("Arco: carica e tiro"), TracerCount > GT.Pot, FString::Printf(TEXT("frecce tirate %d, carica %.1f"), TracerCount - GT.Pot, BowCharge));
			for (int32 i = 0; i < Armi.Num(); i++) if (const FGolaArmaDef* Ds = FGolaGear::Arma(Armi[i].Def)) if (Ds->Tipo == EGolaArmaTipo::Spada) { ArmaSel = i; break; } AdeguaStileAllArma(); Next(); } } break;   // rimette la spada in mano per i test di mischia che seguono
	case 23: {   // Pistolero: sei colpi, poi ricarica
		if (Once(0, 0.f)) { Res(TEXT("Pistola: colpi e ricarica"), true, TEXT("saltato: senza classi nessuna arma in mano dà lo stile pistola (non ci sono armi da fuoco)")); Next(); break; }
		if (Ph == 1 && FMath::Fmod(TestT, 0.25f) < FMath::Fmod(TestT - Dt, 0.25f) && TestT < 2.4f) Press(IA_Attack);
		if (Once(1, 2.6f)) { Res(TEXT("Pistola: colpi e ricarica"), Ammo < MaxAmmo || ReloadT > 0.f, FString::Printf(TEXT("colpi %d/%d, ricarica %.1fs"), Ammo, MaxAmmo, ReloadT)); SetClass(EGolaClass::Spadaccino); Next(); } } break;
	case 24: {   // abilità: comprare un perk e vederlo attivo
		if (Once(0, 0.f)) { StatVita = StatStamina = StatForza = StatDestrezza = StatSpirito = 10; PerkPoints = 5; SkillTreeIdx = 0;
			const TArray<FGolaPerk> L = TreePerks(CurrentTree()); FString Id = L.Num() ? L[0].Id : FString(); const int32 Before = PerkPoints; const bool bOk = !Id.IsEmpty() && BuyPerk(Id);
			Res(TEXT("Comprare un'abilità"), bOk && HasPerk(Id) && PerkPoints < Before, FString::Printf(TEXT("%s, punti %d -> %d"), *Id, Before, PerkPoints)); Next(); } } break;
	case 25: if (Once(0, 0.f) && GM) { P_SeteStart = Sete; } if (Once(1, 3.f)) { Res(TEXT("La sete scende nel dungeon"), Sete < P_SeteStart, FString::Printf(TEXT("%.1f -> %.1f"), P_SeteStart, Sete)); Next(); } break;
	case 26: if (Once(0, 0.f) && GM) GM->EnterCity(); if (Once(1, 2.0f)) { Res(TEXT("Ritorno a Soglia"), GM && GM->CurrentFloor == 0 && GetCharacterMovement()->IsMovingOnGround(), TEXT("")); Next(); } break;
	case 27: if (Once(0, 0.2f)) { HP = -1.f; } if (Once(1, 1.5f)) { Res(TEXT("Morte e risveglio"), HP > 0.f && DeathFx > 0.f, FString::Printf(TEXT("vita %.0f, Grigiore %.0f%%"), HP, Lacer)); Next(); } break;
	// --- percorso del gioco: gilda -> argano -> piano 1 -> chiave -> piano 2 -> pietra del ritorno ---
	// --- edifici: porta della Gilda -> dentro -> bancone di Orwen -> fuori ---
	case 28: case 29: case 30: {
		static const TCHAR* Kn[] = { TEXT("door:guild"), TEXT("guild"), TEXT("exit") };
		static const TCHAR* Nm[] = { TEXT("Entrare nella Gilda (E alla porta)"), TEXT("Bancone della Gilda (Orwen)"), TEXT("Uscire dall'edificio") };
		const int32 j = TestStep - 28;
		if (Once(0, 0.6f) && GM) { if (j == 0 && GM->CurrentFloor != 0) GM->EnterCity(); bool bF = false;
			for (auto& I : GM->Interactables) if (I.Actor && I.Kind == Kn[j]) { const FVector L = I.Actor->GetActorLocation(); const FVector Off = j == 0 ? FVector(0, -150, 0) : j == 1 ? FVector(0, -130, 0) : FVector(0, 130, 0);
				SetActorLocation(L + Off + FVector(0, 0, 60)); if (PC) PC->SetControlRotation(FRotator(-10, j == 2 ? -90.f : 90.f, 0)); GT.Npc = I.Label; bF = true; break; }
			if (!bF) { Res(Nm[j], false, FString::Printf(TEXT("nessun '%s'"), Kn[j])); Next(); break; } }
		if (Once(1, 1.2f) && GM) { GM->WorldMsgT = 0.f; FInteractable* Fi = GM->FocusInteractable(this); GT.Npc += FString::Printf(TEXT(" | a fuoco: %s"), Fi ? *Fi->Label : TEXT("niente")); Press(IA_Interact); }
		if (Once(2, 3.0f) && GM) { bool bOk = j == 0 ? GM->InInterior() : j == 1 ? GM->Flags.Contains("obj_gilda") : (!GM->InInterior() && GetCharacterMovement()->IsMovingOnGround());
			if (j == 1) for (int k = 0; k < 12 && GM->InDialogue(); k++) GM->Choose(0);
			Res(Nm[j], bOk, FString::Printf(TEXT("[%s] %s"), *GT.Npc, *GM->WorldMsg)); Next(); } } break;
	// --- monete: un nemico ucciso si dissolve e lascia monete che vengono raccolte ---
	case 34: if (Once(0, 0.f) && GM) { GM->EnterFloor(1); GT.Pot = Monete; } if (Once(1, 1.5f) && GM) { GM->SpawnMob(1, true); }
		if (Once(2, 2.2f) && GM) { for (TActorIterator<AGolaFoe> F(GetWorld()); F; ++F) if (!F->bDead && F->bHostile) { SetActorLocation(F->GetActorLocation() + FVector(-120, 0, 30)); F->Hurt(99999.f, this); break; } }
		if (Once(3, 6.5f) && GM) { Res(TEXT("Nemico in fumo + monete raccolte"), Monete > GT.Pot, FString::Printf(TEXT("monete %d -> %d"), GT.Pot, Monete)); Next(); } break;
	// --- cavalcatura: comprarla alla stalla e richiamarla col tasto 1 ---
	case 35: if (Once(0, 0.f) && GM) { GM->EnterCity(); Monete += 100; MountsOwned = 0; MountKind = 0; }
		if (Once(1, 1.0f) && GM) { for (auto& I : GM->Interactables) if (I.Actor && I.Kind == TEXT("stable")) { SetActorLocation(I.Actor->GetActorLocation() + FVector(0, -150, 60)); if (PC) PC->SetControlRotation(FRotator(-10, 90, 0)); break; } }
		if (Once(2, 1.8f)) Press(IA_Interact);
		if (Once(3, 3.0f)) { const bool bBought = OwnsMount(0); if (bMounted) ToggleMount(); ToggleMount(); Res(TEXT("Comprare e richiamare il cavallo"), bBought && bMounted, FString::Printf(TEXT("posseduti %d, in sella %d, monete %d"), MountsOwned, bMounted ? 1 : 0, Monete)); if (bMounted) ToggleMount(); Next(); } break;
	// --- lore: la prima pagina sorteggiata nelle Cripte si raccoglie e si legge ---
	case 36: if (!AGolaGameMode::bLoreOn) { Res(TEXT("Pagina del diario"), true, TEXT("diario spento per ora")); Next(); break; }
		if (Once(0, 0.f) && GM) { for (int k = 0; k < 20; k++) GM->Flags.Remove(FString::Printf(TEXT("pagina_%d"), k)); const int32 MzPrima = GolaPianoPrimaPagina(GM); if (MzPrima < 1) { Res(TEXT("Pagina del diario"), false, TEXT("blocco senza pagina")); Next(); break; } GM->EnterFloor(MzPrima); }
		if (Once(1, 1.5f) && GM) { bool bF = false; for (auto& I : GM->Interactables) if (I.Actor && I.Kind.StartsWith(TEXT("pagina:"))) { SetActorLocation(I.Actor->GetActorLocation() + FVector(-110, 0, 70)); if (PC) PC->SetControlRotation(FRotator(-20, 0, 0)); bF = true; break; }
			if (!bF) { Res(TEXT("Pagina del diario"), false, TEXT("nessuna pagina sul piano estratto")); Next(); break; } }
		if (Once(2, 2.3f)) Press(IA_Interact);
		if (Once(3, 3.3f) && GM) { const bool bOk = GM->InDialogue() && GM->CurDlg.Id == TEXT("pagina"); Res(TEXT("Pagina del diario"), bOk, bOk ? GM->CurDlg.Nodes[0].Speaker : GM->WorldMsg); for (int k = 0; k < 4 && GM->InDialogue(); k++) GM->Choose(0); Next(); } break;
	// --- fendente caricato: tieni premuto l'attacco ---
	case 37: if (Once(0, 0.f)) { SetClass(EGolaClass::Spadaccino); Stamina = MaxStamina; LastMsg.Empty(); if (GM) GM->SpawnMob(FMath::Max(1, GM->CurrentFloor), true); }
		if (Ph == 1 && TestT > 0.8f && TestT < 2.0f) Inj(IA_Attack, FVector(1, 0, 0));
		if (Once(1, 2.4f)) { Res(TEXT("Fendente caricato (tieni premuto)"), LastMsg.Contains(TEXT("caricato")), FString::Printf(TEXT("stamina %.0f, msg: %s"), Stamina, *LastMsg)); Next(); } break;
	// --- taglie della Gilda: prendi una taglia alla bacheca e riscuotila ---
	case 38: if (Once(0, 0.f) && GM) { GM->EnterCity(); GM->Quests.Empty(); GM->Board.Empty(); for (auto& I : GM->Interactables) if (I.Actor && I.Kind == TEXT("door:guild")) { FString L = I.Label; L.RemoveFromStart(TEXT("Entra — ")); GM->EnterInterior(TEXT("guild"), L, I.Actor); break; } }
		if (Once(1, 1.2f) && GM) { for (auto& I : GM->Interactables) if (I.Actor && I.Kind == TEXT("bacheca")) { SetActorLocation(I.Actor->GetActorLocation() + FVector(130, 0, 0)); if (PC) PC->SetControlRotation(FRotator(-5, 180, 0)); break; } }
		if (Once(2, 2.0f)) Press(IA_Interact);
		if (Once(3, 3.0f) && GM) { GT.Acq = GM->MenuKind; GT.Pot = Monete; FString W; int32 Locked = 0, Acc = -1; for (int32 b = 0; b < GM->Board.Num(); b++) { if (GM->Board[b].Rank > (int32)Rank) Locked++; else if (Acc < 0 && GM->Board[b].Type != 4) Acc = b; }
			GT.Npc = FString::Printf(TEXT("offerte %d (bloccate per rango %d)"), GM->Board.Num(), Locked); if (Acc >= 0 && GM->AcceptQuest(Acc, W)) { GM->Quests.Last().Have = GM->Quests.Last().Need; if (GM->Quests.Last().Type == 2) GM->Materials.FindOrAdd(TEXT("Sale nero")) += GM->Quests.Last().Need; GM->TurnIn(GM->Quests.Num() - 1, W); } GM->CloseMenu(); }
		if (Once(4, 4.0f) && GM) { Res(TEXT("Bacheca: menu, missioni per rango, consegna"), GT.Acq == 1 && Monete > GT.Pot, FString::Printf(TEXT("%s, monete %d -> %d"), *GT.Npc, GT.Pot, Monete)); GM->ExitInterior(); Next(); } break;
	// --- aggancio del bersaglio (Tab) ---
	case 39: if (Once(0, 0.f) && GM) { GM->EnterFloor(1); }
		if (Once(1, 1.5f) && GM) { GM->SpawnMob(1, true); }
		if (Once(2, 2.3f)) { for (TActorIterator<AGolaFoe> F(GetWorld()); F; ++F) if (!F->bDead && F->bHostile && !F->bGuard) { SetActorLocation(F->GetActorLocation() + FVector(-500, 0, 40)); if (PC) PC->SetControlRotation(FRotator(-10, 0, 0)); break; } LockTarget = nullptr; ToggleLock(); }
		if (Once(3, 3.3f)) { Res(TEXT("Aggancio del bersaglio (Tab)"), LockTarget.IsValid(), LockTarget.IsValid() ? LockTarget->Def.Name : TEXT("nessuno")); LockTarget = nullptr; Next(); } break;
	// --- chiave del piano: la porta un mostro a caso (invisibile); ucciso, la lascia cadere ---
	case 40: if (Once(0, 0.f) && GM) { bHasFloorKey = false; GM->EnterFloor(1); }
		if (Once(1, 1.8f) && GM) { int32 NK = 0; AGolaFoe* KF = nullptr; for (TActorIterator<AGolaFoe> F(GetWorld()); F; ++F) if (F->bCarriesKey && !F->bDead) { NK++; KF = *F; }
			GT.Acq = NK; if (KF) { SetActorLocation(KF->GetActorLocation() + FVector(-150, 0, 40)); DealDamage(KF, 99999.f, false); } }
		if (Once(2, 4.0f) && GM) { if (AActor* K = GM->KeyDrop.Get()) SetActorLocation(K->GetActorLocation() + FVector(0, 0, 60)); }
		if (Once(3, 5.0f)) { Res(TEXT("Chiave dal mostro ucciso"), GT.Acq == 1 && bHasFloorKey, FString::Printf(TEXT("portatori %d, chiave %d"), GT.Acq, bHasFloorKey ? 1 : 0)); Next(); } break;
	// --- esame di promozione: con i punti del rango E appare sulla bacheca; superato, sali di rango ---
	case 41: if (Once(0, 0.f) && GM) { GM->Quests.Empty(); GM->Board.Empty(); const EGuildRank R0 = Rank; GT.Pot = (int32)R0; GuildPoints = AGolaGameMode::RankPoints((int32)R0 + 1); GM->RefreshBoard(this); FString W; int32 Ex = -1; for (int32 b = 0; b < GM->Board.Num(); b++) if (GM->Board[b].Type == 4) Ex = b;
			GT.Acq = Ex; if (Ex >= 0 && GM->AcceptQuest(Ex, W)) { GM->Quests.Last().Have = GM->Quests.Last().Need; GM->TurnIn(GM->Quests.Num() - 1, W); GT.Npc = W; } }
		if (Once(1, 0.5f)) { Res(TEXT("Esame di promozione"), GT.Acq >= 0 && (int32)Rank == GT.Pot + 1, FString::Printf(TEXT("rango %d -> %d  %s"), GT.Pot, (int32)Rank, *GT.Npc.Left(60))); Next(); } break;
	case 31: case 32: case 33: {
		static const TCHAR* Kinds[] = { TEXT("guild"), TEXT("stairs_down"), TEXT("stairs_down"), TEXT("return") };
		static const TCHAR* Names[] = { TEXT("Gilda (E alla porta)"), TEXT("Argano: scendere al piano 1"), TEXT("Scale: scendere al piano 2"), TEXT("Pietra del Ritorno") };
		const int32 i = TestStep - 30;
		if (Once(0, 0.f) && GM) {
			if (i == 2) bHasFloorKey = true;
			if (i == 3) { GM->EnterFloor(5); }
			GT.Pot = GM->CurrentFloor; GT.Npc.Empty(); }
		if (Once(1, i == 3 ? 2.5f : 0.6f) && GM) { bool bF = false; for (auto& I : GM->Interactables) if (I.Actor && I.Kind == Kinds[i]) { const FVector L = I.Actor->GetActorLocation(); SetActorLocation(FVector(L.X + 120.f, L.Y, L.Z + 60.f)); if (PC) PC->SetControlRotation(FRotator(-10, 180, 0)); GT.Npc = I.Label; bF = true; break; }
			if (!bF) { Res(Names[i], false, FString::Printf(TEXT("nessun '%s' qui (piano %d)"), Kinds[i], GM->CurrentFloor)); Next(); break; } }
		if (Once(2, (i == 3 ? 2.5f : 0.6f) + 0.6f) && GM) { GM->WorldMsgT = 0.f; FInteractable* Fi = GM->FocusInteractable(this); GT.Npc += FString::Printf(TEXT(" | a fuoco: %s"), Fi ? *Fi->Label : TEXT("niente")); Press(IA_Interact); }
		if (Once(3, (i == 3 ? 2.5f : 0.6f) + 2.6f) && GM && i == 2 && GM->bPortaAperta && GM->CurrentFloor == 1) Press(IA_Interact);   // (8 nov) la porta si apre e poi si sceglie: di nuovo Interagisci per scendere
		if (i == 3 && Ph == 4 && GM && GM->CurrentFloor != 0 && TestT < 14.f) { if (FMath::Fmod(TestT, 1.5f) < FMath::Fmod(TestT - Dt, 1.5f)) { GM->WorldMsgT = 0.f; Press(IA_Interact); } break; }   /* (21 nov) la Pietra: si ripreme come farebbe un giocatore finché il piano non cambia (con la città più pesante il primo tocco arrivava durante il caricamento) */
		if (Once(4, (i == 3 ? 2.5f : 0.6f) + 3.8f) && GM) {
			bool bOk = false; FString Det;
			if (i == 0) { bOk = GM->Flags.Contains("obj_gilda"); Det = GM->InDialogue() ? GM->CurDlg.Nodes[GM->DlgNode].Speaker : GM->WorldMsg; for (int k = 0; k < 12 && GM->InDialogue(); k++) GM->Choose(0); }
			else if (i == 1) { bOk = GM->CurrentFloor == 1; Det = FString::Printf(TEXT("piano %d  %s"), GM->CurrentFloor, *GM->WorldMsg); }
			else if (i == 2) { bOk = GM->CurrentFloor == 2 || GM->BoccaDescent > 0.f; Det = FString::Printf(TEXT("piano %d  %s"), GM->CurrentFloor, *GM->WorldMsg); }
			else { bOk = GM->CurrentFloor == 0; Det = FString::Printf(TEXT("piano %d"), GM->CurrentFloor); }
			Res(Names[i], bOk, Det + TEXT("  [") + GT.Npc + TEXT("]")); Next(); } } break;
	// --- schivata perfetta: un colpo che arriva appena iniziata la capriola -> rallentatore + prossimo colpo critico ---
	case 42: if (Once(0, 0.f) && GM) { GM->EnterFloor(1); SetClass(EGolaClass::Spadaccino); bCritNext = false; PerfectDodgeCd = 0.f; Stamina = MaxStamina; HP = MaxHP; }
		if (Once(1, 1.5f) && GM) { GM->SpawnMob(1, true); }
		if (Once(2, 2.2f)) { AGolaFoe* F = nullptr; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && It->bHostile && !It->bGuard) { F = *It; break; }
			if (F) { MoveInput = FVector2D::ZeroVector; RollPressed(); FGolaAttackDef A; A.Kind = EGolaAtk::Normale; A.Damage = 10.f; GT.HP = HP; ReceiveHit(F, A, F->GetActorLocation()); GT.Stam = HP; } GT.Acq = bCritNext ? 1 : 0; }   // la vita si misura subito: dopo, un altro mostro può graffiarti
		if (Once(3, 2.8f)) { Res(TEXT("Schivata perfetta -> colpo critico"), GT.Acq == 1 && GT.Stam >= GT.HP, FString::Printf(TEXT("critico pronto %d, vita %.0f"), GT.Acq, HP)); bCritNext = false; Next(); } break;
	// --- affondo: attacchi appena finita la capriola -> colpo più forte e più lungo ---
	case 43: if (Once(0, 0.f)) { SetClass(EGolaClass::Spadaccino); Stamina = MaxStamina; AttackCd = 0.f; Combo = 0; LastRollEnd = GetWorld()->GetTimeSeconds(); LastMsg.Empty(); AttackPressed(); GT.Npc = LastMsg; }   // il messaggio dell affondo si legge subito: dopo arriva quello del livello dell arma
		if (Once(1, 0.6f)) { Res(TEXT("Affondo dopo la capriola"), GT.Npc.Contains(TEXT("Affondo")) || LastMsg.Contains(TEXT("Affondo")) || LastRollEnd < 0.f, FString::Printf(TEXT("msg: %s"), *LastMsg.Left(40))); Next(); } break;
	// --- morte e risveglio: non resti sdraiato e la sete riparte piena (bug segnalato dal tester) ---
	case 44: if (Once(0, 0.f) && GM) { GM->EnterFloor(1); bGodMode = false; }
		if (Once(1, 1.0f)) { Sete = 0.f; HP = 0.5f; }
		if (Once(2, 3.0f)) { Res(TEXT("Morte e risveglio (anim e sete)"), HP > 0.f && Sete > 90.f && PlayerAnimLock < 1.f, FString::Printf(TEXT("vita %.0f sete %.0f lock %.1f anim %s"), HP, Sete, PlayerAnimLock, *PlayerAnimCur)); Next(); } break;
	// --- texture vere: il corpo del giocatore e i mostri riggati usano M_GolaSkin (non più grigio piatto) ---
	case 45: if (Once(0, 0.f) && GM) { GM->EnterFloor(1); }
		if (Once(1, 1.5f) && GM) { GM->SpawnMob(1, true); }
		if (Once(2, 2.5f)) { auto CountSkin = [](UMeshComponent* M) { int32 n = 0; if (M) for (int32 i = 0; i < M->GetNumMaterials(); i++) if (UMaterialInterface* Mi = M->GetMaterial(i)) if (UMaterial* B = Mi->GetMaterial()) if (B->GetName().Contains(TEXT("GolaSkin")) || B->GetName().StartsWith(TEXT("M_PG_")) || (!B->GetName().Contains(TEXT("WorldGrid")) && !B->GetName().Contains(TEXT("DefaultMaterial")) && !B->GetName().Contains(TEXT("DefaultDeferred")))) n++;   /* (29 nov) i mostri Fab hanno i materiali del loro pacchetto: conta tutto cio che non e il materiale di riserva */ return n; };
			const int32 Pn = CountSkin(GetMesh()); int32 Fn = 0, Ft = 0; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (It->bRigged) { Fn += CountSkin(It->GetMesh()); Ft += It->GetMesh()->GetNumMaterials(); }
			Res(TEXT("Texture su giocatore e mostri"), Pn > 0 && Fn > 0, FString::Printf(TEXT("giocatore %d slot, mostri %d/%d slot"), Pn, Fn, Ft)); Next(); } break;
	// --- bottega: si apre, il prezzo si paga, l'erba arriva ---
	case 46: if (Once(0, 0.f) && GM) { GM->EnterCity(); Monete = 200; GT.Pot = Potions; GM->NegozioApri(TEXT("erborista")); }   // la bottega di Maud con la manina: si compra davvero dal negozio
		if (Once(1, 1.0f) && GM) { GT.Acq = GM->MenuKind; const int32 Pr = GM->ShopPrice(15, this); const bool bBuy = GM->NegozioVoci.Num() >= 3 && GM->NegozioVoci[0].Nome == TEXT("Erba curativa") && GM->NegozioCompra(0, this);
			GM->CloseMenu(); Res(TEXT("Bottega di Maud"), GT.Acq == 11 && bBuy && Potions == GT.Pot + 1 && Monete == 200 - Pr, FString::Printf(TEXT("menu %d, erbe %d->%d, monete %d"), GT.Acq, GT.Pot, Potions, Monete)); Next(); } break;
	// --- doppiaggio provvisorio: la battuta di Maud ha il suo file audio ---
	case 47: if (Once(0, 0.f) && GM) { const FString L = TEXT("Entra, entra. Pulisciti i piedi: la Gola si attacca alle suole."); const FString Nm = FString::Printf(TEXT("V_%08x_F"), AGolaGameMode::VoiceHash(L));
			USoundBase* Sn = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Audio/Voci/%s.%s"), *Nm, *Nm)); GM->VoiceLine(TEXT("Maud"), FString(TEXT("«")) + L + TEXT("»"), false);
			Res(TEXT("Doppiaggio: voce di Maud"), Sn != nullptr, FString::Printf(TEXT("%s %s, durata %.1f s"), *Nm, Sn ? TEXT("trovato") : TEXT("MANCA"), Sn ? Sn->GetDuration() : 0.f)); Next(); } break;
	// --- stili di lotta: un non-morto trattiene il colpo, un errante finta ---
	case 48: if (Once(0, 0.f) && GM) { GM->EnterFloor(1); }
		if (Once(1, 1.5f) && GM) { GM->SpawnMob(1, true); }
		if (Once(2, 2.2f)) { AGolaFoe* F = nullptr; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && It->bHostile && !It->bGuard && It->Def.Attacks.Num()) { F = *It; break; }
			int32 Delayed = 0, Feints = 0; FString Det = TEXT("nessun mostro");
			if (F) { F->bForceStyle = true; const EGolaFam Was = F->Def.Fam; const float Base = F->Def.Attacks[0].Windup; TArray<FGolaAttackDef> Keep = F->Def.Attacks;
				for (auto& A : F->Def.Attacks) { A.Kind = EGolaAtk::Normale; A.Windup = FMath::Max(0.6f, A.Windup); }
				F->Def.Fam = EGolaFam::NonMorto; for (int k = 0; k < 30; k++) { F->TestStartAttack(this); if (F->GetWindup() > F->Def.Attacks[0].Windup + 0.2f) Delayed++; F->Stagger(0.01f); }
				F->Def.Fam = EGolaFam::Errante; for (int k = 0; k < 100; k++) { F->TestStartAttack(this); if (F->IsFeinting()) Feints++; F->Stagger(0.01f); }
				F->Def.Fam = Was; F->Def.Attacks = Keep; F->bForceStyle = false; Det = FString::Printf(TEXT("%s: ritardati %d/30, finte %d/100 (base %.2fs)"), *F->Def.Name, Delayed, Feints, Base); }
			Res(TEXT("Stili di lotta (ritardo e finta)"), Delayed > 3 && Feints >= 5, Det); Next(); } break;
	// --- boss: finestra di punizione (+50%) e cerchi a terra che esplodono ---
	case 49: if (Once(0, 0.f) && GM) { GM->EnterFloor(1); bGodMode = false; HP = MaxHP; }
		if (Once(1, 1.5f) && GM) { GM->SpawnMob(1, true); }
		if (Once(2, 2.2f)) { AGolaFoe* F = nullptr; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && It->bHostile && !It->bGuard) { F = *It; break; }
			GT.Acq = 0; GT.HP = HP; GT.Npc = TEXT("nessun mostro");
			if (F) { F->HP = F->MaxHP = 5000.f; const float H0 = F->HP; F->Hurt(10.f, nullptr); const float Normal = H0 - F->HP; F->TriggerExhaust(); const float H1 = F->HP; F->Hurt(10.f, nullptr); const float Exh = H1 - F->HP;
				GT.Acq = (Exh > Normal * 1.4f) ? 1 : 0; GT.Npc = FString::Printf(TEXT("%s: colpo normale %.0f, da esausto %.0f"), *F->Def.Name, Normal, Exh);
				F->bMini = true; F->BossPhase = 1; F->SpawnBossAoE(this); GT.Pot = F->BossAoe.Num(); F->SetActorLocation(GetActorLocation() + FVector(900, 0, 0)); } }
		if (Once(3, 4.0f)) { Res(TEXT("Boss: esausto e cerchi a terra"), GT.Acq == 1 && GT.Pot >= 2 && HP < GT.HP, FString::Printf(TEXT("%s; cerchi %d; vita %.0f -> %.0f"), *GT.Npc, GT.Pot, GT.HP, HP)); bGodMode = false; Next(); } break;
	// --- missioni con storia: premessa, salvataggio e caricamento non la perdono ---
	case 50: if (Once(0, 0.f) && GM) { int32 WithStory = 0; FString Ex; for (int32 k = 0; k < 12; k++) { const FGolaQuest Q = GM->MakeQuest(FMath::RandRange(0, 2), this); const FString St = GM->QuestStory(Q, false); if (!St.IsEmpty() && !St.Contains(TEXT("{"))) { WithStory++; if (Ex.IsEmpty()) Ex = St.Left(60); } }
			const TArray<FGolaQuest> Keep = GM->Quests; GM->Quests.Empty(); FGolaQuest Q2 = GM->MakeQuest(0, this); Q2.Story = 3; GM->Quests.Add(Q2); const FString Ser = GM->SerializeQuests(); GM->LoadQuests(Ser); const int32 Back = GM->Quests.Num() ? GM->Quests[0].Story : -9; GM->Quests = Keep;
			Res(TEXT("Missioni con storia"), WithStory >= 10 && Back == 3, FString::Printf(TEXT("%d/12 con storia, salvataggio %d; es. %s"), WithStory, Back, *Ex)); Next(); } break;
	// --- fucina di Brannock: si apre come menu e la gemma alza l'affinità dell'arma ---
	case 51: if (Once(0, 0.f) && GM) { GM->EnterCity(); GM->Flags.Add(TEXT("brannoc_seen")); GM->OpenMenu(4); GT.Acq = GM->MenuKind; const FString St = FGolaWeaponDB::GemStat(TEXT("Sale nero")); const float B0 = WStats.Get(St); FString Out; ApplyGem(TEXT("Sale nero"), Out); const float B1 = WStats.Get(St); GM->CloseMenu();
			Res(TEXT("Fucina di Brannock (menu e gemme)"), GT.Acq == 4 && B1 > B0, FString::Printf(TEXT("menu %d, %s %.0f -> %.0f"), GT.Acq, *St, B0, B1)); Next(); } break;
	// --- salvataggio: scrive e rilegge monete, materiali, missioni e segni (su uno slot di prova, mai quello vero) ---
	case 52: if (Once(0, 0.f) && GM) { const int32 M0 = Monete; GM->Materials.FindOrAdd(TEXT("Zanna")) = 7; GM->Flags.Add(TEXT("prova_salvataggio")); GM->SaveGame(TEXT("collaudo"));
			Monete = M0 + 999; GM->Materials.FindOrAdd(TEXT("Zanna")) = 0; GM->Flags.Remove(TEXT("prova_salvataggio")); const bool bL = GM->LoadGame();
			const int32* Z = GM->Materials.Find(TEXT("Zanna")); const bool bOk = bL && Monete == M0 && Z && *Z == 7 && GM->Flags.Contains(TEXT("prova_salvataggio")) && FString(AGolaGameMode::SaveSlot()) == TEXT("LaGola_collaudo");
			Res(TEXT("Salvataggio e caricamento"), bOk, FString::Printf(TEXT("slot %s, caricato %d, monete %d (atteso %d), zanne %d"), AGolaGameMode::SaveSlot(), bL ? 1 : 0, Monete, M0, Z ? *Z : -1)); Next(); } break;
	// --- bestiario: la specie uccisa entra con la sua scheda ---
	case 53: if (Once(0, 0.f) && GM) { GM->EnterFloor(1); }
		if (Once(1, 1.5f) && GM) { GM->SpawnMob(1, true); }
		if (Once(2, 2.2f)) { AGolaFoe* F = nullptr; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && It->bHostile && !It->bGuard) { F = *It; break; }
			FString Nm = F ? F->Def.Name : FString(); if (F) F->Hurt(F->HP + 100000.f, this); const FString E = GM->BestiaryEntry(Nm);
			Res(TEXT("Bestiario"), F && GM->BestiaryKills.Contains(Nm) && E.Contains(TEXT("Debole a")), FString::Printf(TEXT("%s: %s"), *Nm, *E.Left(70))); Next(); } break;
	// --- combo dei boss: ogni padrone ha la sua sequenza con un ritmo, e la combo si svolge passo per passo ---
	case 54: if (Once(0, 0.f) && GM) { GM->EnterFloor(1); }
		if (Once(1, 1.5f) && GM) { GM->SpawnMob(1, true); }
		if (Once(2, 2.2f)) { AGolaFoe* F = nullptr; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && It->bHostile && !It->bGuard) { F = *It; break; }
			int32 Steps = 0, Applied = 0; FString Nm;
			if (F) { F->bMini = true; F->BossName = TEXT("Gashadokuro"); if (F->BuildBossCombo()) { Steps = F->ComboQ.Num(); Nm = F->ComboName; while (F->ComboQ.Num() > 0 && Applied < 10) { F->ApplyComboStep(this); Applied++; } } F->BossName.Empty(); F->bMini = false; }
			Res(TEXT("Combo dei boss"), Steps >= 2 && Applied == Steps && !Nm.IsEmpty(), FString::Printf(TEXT("%s: %d mosse, eseguite %d"), *Nm, Steps, Applied)); Next(); } break;
	// --- argano: scendi direttamente a un piano già conquistato ---
	case 55: if (Once(0, 0.f) && GM) { GM->EnterCity(); GM->DeepestFloor = FMath::Max(GM->DeepestFloor, 7); GM->ArganoSel = 6; GM->OpenMenu(6); GT.Acq = GM->MenuKind; GM->CloseMenu(); GM->EnterFloor(GM->ArganoSel); }
		if (Once(1, 1.5f) && GM) { Res(TEXT("Argano: scegli il piano conquistato"), GT.Acq == 6 && GM->CurrentFloor == 6, FString::Printf(TEXT("menu %d, piano %d (più profondo %d)"), GT.Acq, GM->CurrentFloor, GM->DeepestFloor)); GM->EnterCity(); Next(); } break;
	// --- porta della tana: la Chiave del Piano apre la stanza del boss (e la richiama se vaga) ---
	case 56: if (Once(0, 0.f) && GM) { GM->EnterFloor(10); }
		if (Once(1, 2.f) && GM) { int32 Doors = 0; AActor* D0 = nullptr; for (auto& I : GM->Interactables) if (I.Kind == TEXT("lair_door") && I.Actor) { Doors++; if (!D0) D0 = I.Actor; }
			const int32 LB = GM->MajorBrainOf(10); const bool bAlive = LB >= 0 && GM->Brains[LB].bAlive; bool bLocked = false, bOpened = false;
			if (D0) { const FVector In = GM->TileToWorld(GM->Lair, 0.f); FVector L = D0->GetActorLocation(); const FVector Dir = (In - L).GetSafeNormal2D(); L += Dir * 150.f; L.Z = GetActorLocation().Z + 40.f;
				SetActorLocation(L, false, nullptr, ETeleportType::TeleportPhysics); if (Controller) Controller->SetControlRotation((-Dir).Rotation());
				bHasFloorKey = false; GM->Interact(this); bLocked = !GM->bLairOpen && IsValid(D0);
				bHasFloorKey = true; GM->Interact(this); bOpened = GM->bLairOpen && !bHasFloorKey; }
			int32 Left = 0; for (auto& I : GM->Interactables) if (I.Kind == TEXT("lair_door")) Left++;
			Res(TEXT("Porta della tana"), bAlive ? (Doors > 0 && bLocked && bOpened && Left == 0) : GM->bLairOpen, FString::Printf(TEXT("porte %d, chiusa senza chiave %d, aperta con chiave %d, rimaste %d, padrone vivo %d"), Doors, bLocked, bOpened, Left, bAlive)); GM->EnterCity(); Next(); } break;
	// --- opzioni: limiti e voci disattivabili (in collaudo non scrive il file) ---
	case 57: if (Once(0, 0.f) && GM) { FGolaOpt& O = FGolaOpt::Get(); const FGolaOpt Old = O;
			O.Interfaccia = 2.f; O.Sfx = -1.f; O.Clamp(); const bool bClamp = FMath::IsNearlyEqual(O.Interfaccia, 1.3f) && O.Sfx == 0.f;
			O.bVoci = false; GM->LastVoiced.Empty(); GM->VoiceLine(TEXT("Sela"), TEXT("«Prova.»"), false); const bool bMuted = GM->LastVoiced.IsEmpty();
			O = Old; Res(TEXT("Opzioni"), bClamp && bMuted, FString::Printf(TEXT("limiti %d, doppiaggio spento %d"), bClamp, bMuted)); Next(); } break;
	// --- ogni padrone ha combo sue (nessuno ricade su quelle generiche di famiglia) ---
	case 58: if (Once(0, 0.f) && GM) { GM->SpawnMob(1, true); }
		if (Once(1, 0.8f) && GM) { AGolaFoe* F = nullptr; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && It->bHostile && !It->bGuard) { F = *It; break; }
			if (!F) { GM->SpawnMob(FMath::Max(1, GM->CurrentFloor), true); for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && It->bHostile && !It->bGuard) { F = *It; break; } }   /* (29 nov) nessun mostro a portata: se ne fa nascere uno */
			static const TCHAR* Gen[] = { TEXT("Assalto"), TEXT("Colpo Trattenuto"), TEXT("Danza Spettrale"), TEXT("Inganno"), TEXT("Soffio e Coda"), TEXT("Ricordo di Discensore") };
			int32 Own = 0; FString Miss;
			if (F) { const FString Old = F->BossName; for (const FGolaBossDef& B : GM->Bosses) { F->BossName = B.Name; bool bGen = !F->BuildBossCombo(); for (const TCHAR* G : Gen) if (F->ComboName == G) bGen = true; if (bGen) Miss += B.Name + TEXT(", "); else Own++; } F->ComboQ.Empty(); F->BossName = Old; }
			Res(TEXT("Combo proprie di ogni padrone"), F && Miss.IsEmpty(), FString::Printf(TEXT("%d/%d con combo propria%s%s"), Own, GM->Bosses.Num(), Miss.IsEmpty() ? TEXT("") : TEXT(" — generiche: "), *Miss)); Next(); } break;
	// --- presentazione dei padroni: ognuno ha il suo epiteto ---
	case 59: if (Once(0, 0.f) && GM) { int32 Own = 0; FString Miss; for (const FGolaBossDef& B : GM->Bosses) { if (AGolaGameMode::BossEpithet(B.Name) != TEXT("un padrone della Gola") && AGolaGameMode::BossEpithet(B.EvolvedName) != TEXT("un padrone della Gola")) Own++; else Miss += B.Name + TEXT(", "); }
			Res(TEXT("Epiteti dei padroni"), Miss.IsEmpty(), FString::Printf(TEXT("%d/%d%s%s"), Own, GM->Bosses.Num(), Miss.IsEmpty() ? TEXT("") : TEXT(" — mancano: "), *Miss)); Next(); } break;
	// --- eventi della tana: anello in fase 1, croce + bordo che si stringe in fase 2 ---
	case 60: if (Once(0, 0.f) && GM) { GM->SpawnMob(1, true); }
		if (Once(1, 0.8f) && GM) { AGolaFoe* F = nullptr; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && It->bHostile && !It->bGuard) { F = *It; break; }
			int32 A1 = -1, A2 = -1; float NT = 0.f; if (F) { F->BossAoe.Empty(); F->ArenaEvent(1); A1 = F->BossAoe.Num(); F->ArenaEvent(2); A2 = F->BossAoe.Num() - A1; NT = F->ArenaNarrowT; F->BossAoe.Empty(); F->ArenaNarrowT = 0.f; }
			Res(TEXT("Eventi della tana"), A1 >= 12 && A2 == 29 && NT > 11.f, FString::Printf(TEXT("anello %d, croce %d, stretta tra %.0f s"), A1, A2, NT)); Next(); } break;
	// --- bestiario: le combo viste restano annotate (senza doppioni) ---
	case 61: if (Once(0, 0.f) && GM) { const FString B = TEXT("ProvaBoss"); GM->BestiaryInfo.Add(B, TEXT("1|")); GM->BestiaryKills.Add(B, 1);
			GM->NoteCombo(B, TEXT("Uno")); GM->NoteCombo(B, TEXT("Due")); GM->NoteCombo(B, TEXT("Uno")); const FString E = GM->BestiaryEntry(B); const FString C = GM->BestiaryCombos.FindRef(B);
			GM->BestiaryInfo.Remove(B); GM->BestiaryKills.Remove(B); GM->BestiaryCombos.Remove(B);
			Res(TEXT("Combo nel bestiario"), C == TEXT("Uno;Due") && E.Contains(TEXT("Uno · Due")), C); Next(); } break;
	// --- armi Dark Cloud: regole (non i numeri) ---
	case 62: if (Once(0, 0.f)) { FString Why; bool bOk = true; auto Chk = [&](bool b, const TCHAR* W) { if (!b) { bOk = false; Why += W; Why += TEXT(" "); } };
			FGolaArma A = FGolaGear::Nuova(TEXT("Lama del Discensore"), true); Chk(A.SlotN == 2 && A.WHP > 0, TEXT("nuova"));
			const FGolaAccessorio* Pf = FGolaGear::Accessorio(TEXT("Pietra di Fuoco")); Chk(Pf && FGolaGear::Incastona(A, *Pf) && FGolaGear::Incastona(A, *Pf) && !FGolaGear::Incastona(A, *Pf), TEXT("slot"));
			Chk(A.Totale().Elem[0] == 6.f && A.V.Elem[0] == 0.f, TEXT("totale"));
			Chk(FGolaGear::DaiABS(A, 1000.f) == 1 && A.Livello == 1 && A.V.Elem[0] == 6.f && A.SlotPieni() == 0 && A.Slot.Num() == A.SlotN && A.ABS == 0.f, TEXT("assorbe"));
			FGolaArma Ev = FGolaGear::Nuova(TEXT("Lama del Discensore")); Ev.V.Attacco = 30; Ev.V.Elem[0] = 12; Chk(FGolaGear::EvoluzioniPronte(Ev).Contains(TEXT("Lama di Brace")) && FGolaGear::Evolvi(Ev, TEXT("Lama di Brace")) && Ev.Def == TEXT("Lama di Brace") && Ev.Livello == 0, TEXT("evolvi"));
			FGolaArma Ro = FGolaGear::Nuova(TEXT("Pugnali del Vicolo")); bool bBroke = false; for (int32 i = 0; i < 500 && !bBroke; i++) bBroke = FGolaGear::Usura(Ro, 1.f); Chk(bBroke && Ro.WHP <= 0.f, TEXT("rottura"));
			FGolaAccessorio Sf; FGolaArma S5 = FGolaGear::Nuova(TEXT("Accetta del Boscaiolo")); Chk(!FGolaGear::Sciogli(S5, Sf), TEXT("sfera<5")); S5.Livello = 5; Chk(FGolaGear::Sciogli(S5, Sf) && Sf.bSfera && FMath::IsNearlyEqual(Sf.V.Anti[0], FMath::FloorToFloat(6 * 0.6f)), TEXT("sfera"));
			{ FGolaArma Z = FGolaGear::Nuova(TEXT("Accetta del Boscaiolo")); Z.X2Mask = 1; FGolaAccessorio S2 = Sf; S2.Nome = TEXT("Sfera B");
			  Chk(FGolaGear::Incastona(Z, Sf) && !FGolaGear::Incastona(Z, S2) && Z.SlotPieni() == 0, TEXT("una sfera, slot blu"));
			  Chk(Pf && FGolaGear::Incastona(Z, *Pf) && FMath::IsNearlyEqual(Z.Totale().Elem[0], 6.f + Sf.V.Elem[0]), TEXT("x2"));
			  Chk(Z.SlotN + 1 <= 6 && !FGolaGear::Incastona(Z, *Pf, 0), TEXT("slot occupato")); }
			FGolaBersaglio B; B.Fam = EGolaFam::Bestia; B.Debol[0] = 1.f; FGolaArmaValori V; V.Attacco = 10; V.Elem[0] = 4; FRandomStream Rs(7);
			const FGolaColpo C1 = FGolaGear::Danno(V, 1.f, 1.f, -1.f, 2.f, 0.f, B, &Rs); B.Debol[0] = 0.f; const FGolaColpo C0 = FGolaGear::Danno(V, 1.f, 1.f, -1.f, 2.f, 0.f, B, &Rs); B.Debol[0] = -1.f; const FGolaColpo C2 = FGolaGear::Danno(V, 1.f, 1.f, -1.f, 2.f, 0.f, B, &Rs);
			Chk(FMath::IsNearlyEqual(C1.Totale, 18.f, 0.01f) && FMath::IsNearlyEqual(C0.Totale, 14.f, 0.01f) && FMath::IsNearlyEqual(C2.Totale, 11.f, 0.01f) && !C1.bCritico, *FString::Printf(TEXT("debolezza: %.1f / %.1f / %.1f invece di 18 / 14 / 11"), C1.Totale, C0.Totale, C2.Totale));
			const FGolaColpo C3 = FGolaGear::Danno(V, 1.f, 1.f, 2.f, 2.f, 0.1f, B, &Rs); Chk(C3.bCritico && FMath::IsNearlyEqual(C3.Totale, C2.Totale * 2.f, 0.01f) && C3.Cura > 0.f, TEXT("critico/assorbi"));
			Res(TEXT("Armi Dark Cloud: regole"), bOk, bOk ? FString::Printf(TEXT("%d armi, %d accessori, %d armature"), FGolaGear::Armi().Num(), FGolaGear::Accessori().Num(), FGolaGear::Armature().Num()) : Why); Next(); } break;
	// --- città grande: edifici, 700 abitanti, 200 con routine precise, si possono ferire (e la Vigilanza se ne accorge) ---
	case 63: if (Once(0, 0.f) && GM) { GM->EnterCity(); }
		if (Once(1, 2.0f) && GM) { int32 Pre = 0; for (const FGolaCrowdAgent& A : GM->Crowd) if (A.bPrecise) Pre++;
			int32 Vis = 0; for (const FGolaCrowdBody& B : GM->CrowdPool) if (B.Agent >= 0) Vis++;
			int32 Gen = -1; for (int32 i = 0; i < GM->Crowd.Num(); i++) if (!GM->Crowd[i].bPrecise && !GM->Crowd[i].bDead) { Gen = i; break; }
			const int32 W0 = GM->World.Wanted; if (Gen >= 0) { GM->CrowdHurt(Gen, 999.f, this); }
			const bool bKill = Gen >= 0 && GM->Crowd[Gen].bDead && GM->World.Wanted >= 2;
			GM->World.Wanted = W0; GM->World.Taglia = 0; GM->World.Crimes.Empty();
			const bool bOk = GM->Crowd.Num() >= 700 && Pre >= 200 && GM->CityDoors.Contains(TEXT("castello")) && GM->CityDoors.Contains(TEXT("casa_mia")) && GM->CityHomes.Num() > 100 && bKill;
			Res(TEXT("Città grande e folla"), bOk, FString::Printf(TEXT("%d abitanti (%d precisi), %d case, %d corpi visibili, uccisione+guardie %d"), GM->Crowd.Num(), Pre, GM->CityHomes.Num(), Vis, bKill)); Next(); } break;
	// --- scuderie, Baba e ratti del sale: le regole funzionano ---
	case 64: if (Once(0, 0.f) && GM) { FString Why; bool bOk = true; auto Chk = [&](bool b, const TCHAR* W) { if (!b) { bOk = false; Why += W; Why += TEXT(" "); } };
			const int32 M0 = Monete; Monete = 5000; GM->Stalla.Empty(); GM->Puledri.Empty(); GM->StallaSel = -1;
			GM->ScuderiaAzione(TEXT("compra:0"), this); GM->ScuderiaAzione(TEXT("compra:1"), this); Chk(GM->Stalla.Num() == 2, TEXT("compra"));
			GM->StallaSel = 0; const float Fa = GM->Stalla[0].Fame = 60.f; GM->ScuderiaAzione(TEXT("nutri:3"), this); Chk(GM->Stalla[0].Fame == Fa, TEXT("carne-rifiutata")); GM->ScuderiaAzione(TEXT("nutri:1"), this); Chk(GM->Stalla[0].Fame < Fa, TEXT("avena"));
			const float V0 = GM->Stalla[0].Velocita; GM->ScuderiaAzione(TEXT("addestra:0"), this); GM->ScuderiaGiorno(); GM->ScuderiaGiorno(); Chk(GM->Stalla[0].Velocita > V0 || V0 >= 99.f, TEXT("addestra"));
			GM->Stalla[0].Eta = GM->Stalla[1].Eta = 10; GM->ScuderiaAzione(TEXT("alleva"), this); Chk(GM->Puledri.Num() == 1, TEXT("alleva")); for (int32 d = 0; d < 3; d++) GM->ScuderiaGiorno(); Chk(GM->Stalla.Num() == 3, TEXT("puledro"));
			const int32 Mb = Monete; GM->CorsaGiorno = -1; GM->ScuderiaAzione(TEXT("corsa"), this); Chk(Monete == Mb - 50 || Monete == Mb + 100, TEXT("corsa"));
			const int32 Mr = Monete; GM->RattiGiornoFatto = -1; GM->RattiScommessa(0, 20, this); Chk(Monete != Mr, TEXT("ratti"));
			const int32 Mf = Monete; GM->BabaBuy(0, this); Chk(Monete < Mf && Familiar != nullptr, TEXT("baba"));
			GM->Stalla.Empty(); GM->Puledri.Empty(); Monete = M0;
			Res(TEXT("Scuderie, Baba, ratti del sale"), bOk, bOk ? FString::Printf(TEXT("%d razze"), FGolaScuderia::Razze().Num()) : Why); Next(); } break;
	// --- borseggio: il ladro scappa con le monete, prenderlo le restituisce e alza il karma ---
	case 65: if (Once(0, 0.f) && GM) { GM->EnterCity(); }
		if (Once(1, 2.0f) && GM) { { extern float GolaTerrenoAltezza(float X, float Y); SetActorLocation(FVector(0, -200, 120.f + GolaTerrenoAltezza(0.f, -200.f))); } GM->ThiefAgent = -1; int32 L = -1; for (int32 i = 0; i < GM->Crowd.Num(); i++) if (GM->Crowd[i].Role == TEXT("Ladro") && !GM->Crowd[i].bDead) { L = i; break; }
			const int32 M0 = Monete; Monete = 1000; bool bStole = false, bBack = false; const float On0 = GM->World.Onore; const int32 Ch0 = GM->CityChaos; GM->CityChaos = 2;   // in piazza si scippa solo dopo la rivolta
			FVector DavCam(80, 0, 0); if (APlayerCameraManager* Cmz = UGameplayStatics::GetPlayerCameraManager(this, 0)) DavCam = Cmz->GetCameraRotation().Vector().GetSafeNormal2D() * 80.f;   /* (30 nov) alle spalle: dal 20 nov un corpo nuovo non compare mai nell inquadratura */
			if (L >= 0) { GM->Crowd[L].Pos = GetActorLocation() - DavCam * 10.f; GM->Crowd[L].bInside = false; GM->Crowd[L].FleeT = 0.f; GM->Crowd[L].Sched.Empty();   /* se era "in casa" non aveva un corpo e non poteva scippare (prova intermittente) */ GM->Crowd[L].Sched.Add({ 0.f, TEXT("strada") }); GM->Crowd[L].Home = GM->Crowd[L].Pos + FVector(0, 400, 0);
				GM->CrowdAssignT = 0.f; GM->CrowdTick(0.016f, this); GM->Crowd[L].Pos = GetActorLocation() - DavCam * 10.f; GM->PickT = 999.f; GM->bScippoMio = true; GM->World.Wanted = 0; for (int32 MzK = 0; MzK < 8 && GM->ThiefAgent < 0; MzK++) { GM->CrowdAssignT = 0.f; GM->Crowd[L].Pos = GetActorLocation() - DavCam * 10.f; GM->CrowdTick(0.016f, this); } UE_LOG(LogTemp, Warning, TEXT("[BORSEGGIO] corpo %d dentro %d ruolo %s dist %.0f caos %d ricercato %d mio %d monete %d pool %d"), GM->Crowd[L].Body, (int32)GM->Crowd[L].bInside, *GM->Crowd[L].Role, FVector::Dist2D(GM->Crowd[L].Pos, GetActorLocation()), GM->CityChaos, (int32)GM->World.Wanted, (int32)GM->bScippoMio, Monete, GM->CrowdPool.Num());   /* (30 nov) il corpo arriva in qualche giro, non al primo */
				bStole = GM->ThiefAgent >= 0 && Monete < 1000; const int32 Bd = bStole ? GM->Crowd[GM->ThiefAgent].Body : -1;   /* può scipparti un altro criminale lì vicino, non per forza quello scelto */ bBack = Bd >= 0 && GM->TryCatchThief(Bd, this) && Monete == 1000 && GM->World.Onore > On0; }
			Monete = M0; GM->World.Onore = On0; GM->CityChaos = Ch0;
			Res(TEXT("Borseggio e cattura del ladro"), bStole && bBack, FString::Printf(TEXT("ladro %d, rubato %d, ripreso %d"), L, bStole, bBack)); Next(); } break;
	// --- fogne: mappa fissa, ratti del sale, Re dei Ratti, prima missione ---
	case 66: if (Once(0, 0.f) && GM) { GM->EnterCity(); }
		if (Once(1, 1.5f) && GM) { GM->SewerQuest = 0; GM->SewerRats = 0; GM->Flags.Remove(TEXT("re_ratti_morto")); GM->EnterSewers(1); }
		if (Once(2, 2.5f) && GM) { int32 Rats = 0, King = 0; AGolaFoe* One = nullptr; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) { if (It->Def.Name == TEXT("Ratto del sale")) { Rats++; if (!One) One = *It; } if (It->Def.Name == TEXT("Re dei Ratti")) King++; }
			const int32 M0 = Monete; GM->SewerQuestTalk(this); const bool bStart = GM->SewerQuest == 1; GM->SewerRats = GM->SewerRatsNeed - 1; GM->SewerFoeDied(One); const bool bDone = GM->SewerQuest == 2; GM->SewerQuestTalk(this); const bool bPaid = Monete == M0 + 80 && GM->SewerQuest == 3;
			const bool bIn = GM->InteriorKind == TEXT("fogne"); GM->ExitInterior(); Monete = M0; GM->SewerQuest = 0; GM->SewerRats = 0;
			Res(TEXT("Fogne e caccia ai ratti del sale"), bIn && Rats >= 10 && King == 1 && bStart && bDone && bPaid, FString::Printf(TEXT("ratti %d, re %d, missione %d/%d/%d"), Rats, King, bStart, bDone, bPaid)); Next(); } break;
	// La visita varia con il genitore. Il solo tempo lontano non anticipa la notte.
	case 67: if (Once(0, 0.f) && GM)
		{
			const auto MzFlags = GM->Flags;
			const float MzOnore = GM->World.Onore, MzDegrado = GM->FamDegrado;
			const int32 MzPrima = GM->DeepestFloor, MzVia = GM->FamPath, MzStadio = GM->FamPositive;
			const bool MzFuori = GM->DaysAwayToday;
			GM->Flags.Empty();
			GM->FamDegrado = 0.f;
			GM->FamPath = GM->FamPositive = GM->DeepestFloor = 0;
			const bool MzVuota = GM->FamilyLine(TEXT("fam_neonato")).Contains(TEXT("vuota"));
			GM->DeepestFloor = 1;
			const bool MzAbel = GM->FamilyLine(TEXT("fam_neonato")).Contains(TEXT("Abel")) &&
				GM->FamilyLine(TEXT("fam_mamma")).Contains(TEXT("fratello"));
			Res(TEXT("Abel compare dopo la prima discesa"), MzVuota && MzAbel, FString::Printf(TEXT("prima %d dopo %d"), int32(MzVuota), int32(MzAbel)));
			GM->DeepestFloor = 49;
			GM->World.Onore = -30.f;
			for (int32 MzD = 0; MzD < 13; ++MzD) { GM->DaysAwayToday = true; GM->FamilyDay(); }
			const bool MzNienteStrage = GM->FamDegrado > 0.f && !GM->Flags.Contains(TEXT("fam_fatto")) &&
				!GM->Flags.Contains(TEXT("mira_morta")) && !GM->Flags.Contains(TEXT("fam_indagine"));
			GM->FamDegrado = 0.f;
			GM->FamPath = 0;
			GM->World.Onore = 30.f;
			GM->FamilyDay();
			const bool MzResta = GM->FamPath == 0 && GM->FamilyPresent(TEXT("fam_sorella"));
			GM->Flags.Add(TEXT("fam_morta_mamma"));
			GM->Flags.Add(TEXT("fam_sparito_papa"));
			GM->Flags.Add(TEXT("fam_fatto"));
			GolaDubbioInizio(GM);
			GolaDubbioInizio(GM);
			const bool MzRecupero = GM->Flags.Contains(TEXT("fam_dubbio_papa")) && !GM->Flags.Contains(TEXT("fam_dubbio_mamma")) &&
				GM->Flags.Contains(TEXT("fam_morto_mamma")) && !GM->FamilyPresent(TEXT("fam_papa"));
			GM->Flags = MzFlags;
			GM->DeepestFloor = MzPrima;
			GM->World.Onore = MzOnore;
			GM->FamDegrado = MzDegrado;
			GM->FamPath = MzVia;
			GM->FamPositive = MzStadio;
			GM->DaysAwayToday = MzFuori;
			Res(TEXT("Famiglia prima di Hafgufa e ripresa"), MzNienteStrage && MzResta && MzRecupero,
				FString::Printf(TEXT("nessuna strage %d Mira %d ripresa %d"), int32(MzNienteStrage), int32(MzResta), int32(MzRecupero)));
			Next();
		} break;
	// --- Mira: il minigioco della zuppa porta alla promessa; poi ti chiede sempre e tu sei sempre impegnato ---
	case 68: if (Once(0, 0.f) && GM) { const TSet<FString> F0 = GM->Flags; GM->Flags.Remove(TEXT("mira_cucina_fatta")); GM->Flags.Remove(TEXT("promessa_mira_ricetta")); GM->FamPath = 0; GM->FamDegrado = 0; GM->MiraChieste = 0;
			GM->MiraOpen(); const bool bMini = GM->MenuKind == 7; GM->CuocaPunti = 20; GM->CuocaFine(); const bool bPromChoice = GM->InDialogue() && GM->CurDlg.Nodes[GM->DlgNode].Choices.Num() == 2;
			GM->Choose(0); const bool bProm = GM->Flags.Contains(TEXT("promessa_mira_ricetta")); GM->DlgNode = -1;
			GM->MiraOpen(); GM->Choose(1); const bool bScusa = GM->MiraChieste == 1 && GM->InDialogue() && GM->CurDlg.Nodes[GM->DlgNode].Line.Contains(TEXT("prossima volta")); GM->DlgNode = -1;
			const bool bFinale = GM->MiraUltimeParole().Contains(TEXT("promesso"));
			GM->Flags = F0; GM->MiraChieste = 0; GM->CloseMenu();
			Res(TEXT("Mira: zuppa, promessa, 'la prossima volta'"), bMini && bPromChoice && bProm && bScusa && bFinale, FString::Printf(TEXT("minigioco %d, scelta %d, promessa %d, scusa %d, finale %d"), bMini, bPromChoice, bProm, bScusa, bFinale)); Next(); } break;
	// --- pesca stile Dark Cloud: lancio, abboccata, recupero, PP, registro, scambio ---
	case 69: if (Once(0, 0.f) && GM) { FString Why; bool bOk = true; auto Chk = [&](bool b, const TCHAR* W) { if (!b) { bOk = false; Why += W; Why += TEXT(" "); } };
			const int32 PP0 = GM->PuntiPesca; const TMap<FString, FString> R0 = GM->RegistroPesca; const TMap<FString, int32> E0 = GM->Esche; const TMap<FString, int32> M0 = GM->Materials; const int32 B0 = Borsa.Num();
			GM->Esche.Add(AGolaGameMode::PescaEscaNome(0), 3);
			Chk(GM->PescaLancia(0) && GM->PescaFase == 1 && GM->Esche.FindRef(AGolaGameMode::PescaEscaNome(0)) == 2, TEXT("lancio"));
			GM->PescaFinte = 0; GM->PescaProssimo = 0.f; GM->PescaTick(0.05f, false, false); Chk(GM->PescaMorso, TEXT("abbocca"));
			GM->PescaTick(0.05f, true, true); Chk(GM->PescaFase == 2, TEXT("ferra"));
			for (int32 i = 0; i < 2000 && GM->PescaFase == 2; i++) { GM->PescaColpo = 0.f; GM->PescaStrappo = 9.f; GM->PescaTick(0.05f, false, GM->PescaTensione < 0.6f); }
			Chk(GM->PescaFase == 3 && GM->PescaEsito == 1 && GM->PuntiPesca > PP0, TEXT("preso"));
			Chk(!GM->PescaRegistroRiga(GM->PescaPesce).Contains(TEXT("???")), TEXT("registro"));
			GM->PescaLancia(0); GM->PescaFinte = 0; GM->PescaProssimo = 0.f; GM->PescaTick(0.05f, false, false); GM->PescaTick(5.f, false, false); Chk(GM->PescaFase == 3 && GM->PescaEsito == 0, TEXT("scappa"));
			GM->PuntiPesca = 100; Chk(GM->PescaScambia(0, this) && Borsa.Num() == B0 + 1 && GM->PuntiPesca == 50, TEXT("scambio"));
			GM->PuntiPesca = PP0; GM->RegistroPesca = R0; GM->Esche = E0; GM->Materials = M0; Borsa.SetNum(B0); GM->PescaFase = -1;
			Res(TEXT("Pesca Dark Cloud"), bOk, bOk ? TEXT("lancio, abboccata, recupero, PP, registro, scambio") : Why); Next(); } break;
	// --- taverna: ordina, paga, effetto a tempo, il pesce pescato si cucina ---
	case 70: if (Once(0, 0.f) && GM) { const int32 M0 = Monete; const TMap<FString, int32> Ma0 = GM->Materials; Monete = 500;
			const bool bBirra = GM->TavernaOrdina(0, this) && GM->CiboEffetto == 3 && GM->Ebbrezza > 0.f && Monete == 495;
			const bool bNoPesce = !GM->TavernaOrdina(AGolaGameMode::TavernaNum() - 1, this);
			GM->Materials.Add(TEXT("Pesce: Carpa grigia"), 1); const bool bPesce = GM->TavernaOrdina(AGolaGameMode::TavernaNum() - 1, this) && GM->Materials.FindRef(TEXT("Pesce: Carpa grigia")) == 0;
			const float Mul = GM->CiboMulDanno(); GM->CiboT = 0.f; GM->Ebbrezza = 0.f; GM->CiboEffetto = -1; Monete = M0; GM->Materials = Ma0;
			Res(TEXT("Taverna del Mulo Zoppo"), bBirra && bNoPesce && bPesce && Mul >= 1.f, FString::Printf(TEXT("birra %d, senza pesce rifiuta %d, pesce cucinato %d"), bBirra, bNoPesce, bPesce)); Next(); } break;
	// --- abilità stile Skyrim: usare l'arma la fa salire, il livello del personaggio cresce, i talenti contano ---
	case 71: if (Once(0, 0.f)) { const FGolaPersonaggio P0 = Pg; Pg = FGolaPersonaggio(); Pg.Init();
			const float L0 = Pg.Ab[(int32)EGolaAbilita::UnaMano].Livello; for (int32 i = 0; i < 400; i++) UsaAbilita(EGolaAbilita::UnaMano, 10.f);
			const bool bSale = Pg.Ab[(int32)EGolaAbilita::UnaMano].Livello > L0 && Pg.Livello > 1;
			const float M0 = FGolaPerks::MulDanno(Pg, EGolaAbilita::UnaMano); Pg.PuntiTalento = FMath::Max(1, Pg.PuntiTalento); const bool bTal = FGolaPerks::Prendi(Pg, TEXT("um_armaiolo")) && FGolaPerks::MulDanno(Pg, EGolaAbilita::UnaMano) > M0;
			const int32 Sel0 = ArmaSel; for (int32 i = 0; i < Armi.Num(); i++) if (const FGolaArmaDef* Ds = FGolaGear::Arma(Armi[i].Def)) if (Ds->Tipo == EGolaArmaTipo::Spada) { ArmaSel = i; break; }   // il controllo vale con una spada in mano (i test prima lasciano mazza o arco)
			const bool bArma = AbilitaArma() == EGolaAbilita::UnaMano || ArmaSel < 0; ArmaSel = Sel0;
			Res(TEXT("Abilità stile Skyrim"), bSale && bTal && bArma, FString::Printf(TEXT("Una mano %.0f, livello %d, talento %d"), Pg.Ab[(int32)EGolaAbilita::UnaMano].Livello, Pg.Livello, bTal)); Pg = P0; Next(); } break;
	// --- negozi Dark Cloud: compra un'arma, un'armatura (si indossa), un accessorio (in borsa), vendi ---
	case 72: if (Once(0, 0.f) && GM) { const int32 M0 = Monete; const TArray<FGolaArma> A0 = Armi; const int32 S0 = ArmaSel; const TArray<FGolaArmatura> I0 = Indossa; const TArray<FGolaAccessorio> B0 = Borsa; Monete = 99999;
			GM->NegozioApri(TEXT("fabbri")); const int32 nA = Armi.Num(); const bool bArma = GM->NegozioVoci.Num() > 0 && GM->NegozioCompra(0, this) && Armi.Num() == nA + 1;
			GM->NegozioApri(TEXT("armaiolo")); const int32 nI = Indossa.Num(); const bool bArm = GM->NegozioVoci.Num() > 0 && GM->NegozioCompra(0, this) && Indossa.Num() >= nI;
			GM->NegozioApri(TEXT("accessori")); const int32 nB = Borsa.Num(); const bool bAcc = GM->NegozioVoci.Num() > 0 && GM->NegozioCompra(0, this) && Borsa.Num() == nB + 1;
			const int32 M1 = Monete; const TArray<FString> V = GM->NegozioVendibili(this); const bool bVendi = V.Num() > 0 && GM->NegozioVendi(V[0], this) && Monete > M1;
			GM->CloseMenu(); Monete = M0; Armi = A0; ArmaSel = S0; Indossa = I0; Borsa = B0;
			Res(TEXT("Negozi Dark Cloud"), bArma && bArm && bAcc && bVendi, FString::Printf(TEXT("arma %d, armatura %d, accessorio %d, vendita %d"), bArma, bArm, bAcc, bVendi)); Next(); } break;
	// --- PIANO COMPLETO: uccidi tutti, prendi la chiave, porta sigillata senza chiave, Interagisci con la chiave -> animazione della porta -> piano 2 ---
	case 73: if (Once(0, 0.f) && GM) { bGodMode = true; bHasFloorKey = false; GM->EnterFloor(1); GT.Acq = 0; GT.Pot = 0; }
		if (Once(1, 2.0f) && GM) { int32 Vivi = 0; for (TActorIterator<AGolaFoe> F(GetWorld()); F; ++F) if (!F->bDead) { SetActorLocation(F->GetActorLocation() + FVector(-140, 0, 40)); DealDamage(*F, 999999.f, false); Vivi++; }
			GT.Acq = Vivi; }
		if (Once(2, 3.5f) && GM) { for (TActorIterator<AGolaFoe> F(GetWorld()); F; ++F) if (!F->bDead) DealDamage(*F, 999999.f, false);   /* (23 nov) anche i rinforzi chiamati dall ultimo rimasto */
			int32 Vivi = 0; for (TActorIterator<AGolaFoe> F(GetWorld()); F; ++F) if (!F->bDead) Vivi++; GT.Pot = Vivi;   // tutti morti?
			if (AActor* K = GM->KeyDrop.Get()) SetActorLocation(K->GetActorLocation() + FVector(0, 0, 60)); }
		if (Once(3, 5.0f) && GM) { GT.HP = bHasFloorKey ? 1.f : 0.f;
			// vai davanti alla porta d'uscita, guardala, e prova prima SENZA chiave
			for (const FInteractable& I : GM->Interactables) if (I.Kind == TEXT("stairs_down") && I.Actor) { const FVector D = I.Actor->GetActorLocation(); APlayerController* PCc = Cast<APlayerController>(GetController()); bool MzTrovato = false; for (int32 MzLato = 0; MzLato < 8 && !MzTrovato; MzLato++) for (const float MzDist : { 160.f, 230.f, 120.f }) { const float MzYaw = MzLato * 45.f; const FVector MzDir = FRotator(0.f, MzYaw, 0.f).Vector(); const FVector MzP = D - MzDir * MzDist;
				const FIntPoint MzT(FMath::RoundToInt(MzP.X / GM->Tile) + GM->MapN / 2, FMath::RoundToInt(MzP.Y / GM->Tile) + GM->MapN / 2); if (!GM->Walk(MzT)) continue;   /* solo da una casella calpestabile */
				SetActorLocation(FVector(MzP.X, MzP.Y, D.Z + 60.f)); if (PCc) PCc->SetControlRotation(FRotator(0.f, MzYaw, 0.f)); const FInteractable* MzFi = GM->FocusInteractable(this); if (MzFi && MzFi->Kind == TEXT("stairs_down")) { MzTrovato = true; break; } }
			for (int32 MzLato = 0; MzLato < 8 && !MzTrovato; MzLato++) for (const float MzDist : { 160.f, 230.f, 120.f, 300.f }) { const float MzYaw = MzLato * 45.f; const FVector MzDir = FRotator(0.f, MzYaw, 0.f).Vector(); const FVector MzP = D - MzDir * MzDist;   /* ripiego: anche fuori dalle caselle (davanti alla nicchia) */
				SetActorLocation(FVector(MzP.X, MzP.Y, D.Z + 60.f)); if (PCc) PCc->SetControlRotation(FRotator(0.f, MzYaw, 0.f)); const FInteractable* MzFi = GM->FocusInteractable(this); if (MzFi && MzFi->Kind == TEXT("stairs_down")) { MzTrovato = true; break; } }
			UE_LOG(LogTemp, Warning, TEXT("[TEST] porta d uscita a %s: %s"), *D.ToString(), MzTrovato ? TEXT("a fuoco") : TEXT("MAI a fuoco")); break; }   /* (23 nov) con le sezioni la porta può guardare in ogni direzione: si prova da tutti e quattro i lati */
			GT.Stam = bHasFloorKey ? 1.f : 0.f; bHasFloorKey = false; Press(IA_Interact); }
		if (Once(4, 5.6f) && GM) { GT.Yaw = (GM->CurrentFloor == 1 && GM->PortaApreT <= 0.f) ? 1.f : 0.f;   // sigillata: niente porta, resta al piano 1
			GT.Z0 = GM->ExitLeaf.IsValid() ? GM->ExitLeaf->GetActorLocation().Z : 0.f; bHasFloorKey = true; GM->Interact(this); }   /* (23 nov) altezza dell anta presa prima del tasto */
		if (Once(5, 6.15f) && GM) { GT.Acq2 = ((GM->PortaApreT > 0.f || GM->bPortaAperta) && GM->CurrentFloor == 1) ? 1 : 0; }   // l'animazione è partita, non sei ancora sceso
		if (Once(6, 6.9f) && GM) { GT.Z1 = GM->ExitLeaf.IsValid() ? GM->ExitLeaf->GetActorLocation().Z : -9999.f; }   // l'anta sta scendendo
		if (Once(7, 8.0f) && GM) { GT.Acq2 += GM->bPortaAperta && GM->CurrentFloor == 1 ? 10 : 0;
			for (const FInteractable& I : GM->Interactables) if (I.Kind == TEXT("stairs_down") && I.Actor) { const FVector D = I.Actor->GetActorLocation(); APlayerController* PCc = Cast<APlayerController>(GetController()); bool MzTrovato = false; for (int32 MzLato = 0; MzLato < 8 && !MzTrovato; MzLato++) for (const float MzDist : { 160.f, 230.f, 120.f }) { const float MzYaw = MzLato * 45.f; const FVector MzDir = FRotator(0.f, MzYaw, 0.f).Vector(); const FVector MzP = D - MzDir * MzDist;
				const FIntPoint MzT(FMath::RoundToInt(MzP.X / GM->Tile) + GM->MapN / 2, FMath::RoundToInt(MzP.Y / GM->Tile) + GM->MapN / 2); if (!GM->Walk(MzT)) continue;   /* solo da una casella calpestabile */
				SetActorLocation(FVector(MzP.X, MzP.Y, D.Z + 60.f)); if (PCc) PCc->SetControlRotation(FRotator(0.f, MzYaw, 0.f)); const FInteractable* MzFi = GM->FocusInteractable(this); if (MzFi && MzFi->Kind == TEXT("stairs_down")) { MzTrovato = true; break; } }
			for (int32 MzLato = 0; MzLato < 8 && !MzTrovato; MzLato++) for (const float MzDist : { 160.f, 230.f, 120.f, 300.f }) { const float MzYaw = MzLato * 45.f; const FVector MzDir = FRotator(0.f, MzYaw, 0.f).Vector(); const FVector MzP = D - MzDir * MzDist;   /* ripiego: anche fuori dalle caselle (davanti alla nicchia) */
				SetActorLocation(FVector(MzP.X, MzP.Y, D.Z + 60.f)); if (PCc) PCc->SetControlRotation(FRotator(0.f, MzYaw, 0.f)); const FInteractable* MzFi = GM->FocusInteractable(this); if (MzFi && MzFi->Kind == TEXT("stairs_down")) { MzTrovato = true; break; } }
			UE_LOG(LogTemp, Warning, TEXT("[TEST] porta d uscita a %s: %s"), *D.ToString(), MzTrovato ? TEXT("a fuoco") : TEXT("MAI a fuoco")); break; }   /* (23 nov) con le sezioni la porta può guardare in ogni direzione: si prova da tutti e quattro i lati */   // di nuovo davanti alla porta, poi Interagisci
			GM->Interact(this); }   // la porta resta aperta (si sceglie): di nuovo Interagisci per scendere
		if (Once(8, 9.0f) && GM) { const bool bScesi = GM->CurrentFloor == 2; if (GT.Acq2 >= 10) GT.Acq2 -= 10;
			const bool bOk = GT.Acq > 0 && GT.Pot == 0 && GT.HP > 0.f && GT.Yaw > 0.f && GT.Acq2 == 1 && GT.Z1 < GT.Z0 && bScesi;
			Res(TEXT("Piano completo: chiave, porta, piano 2"), bOk, FString::Printf(TEXT("uccisi %d, vivi %d, chiave %d, sigillata senza chiave %d, animazione %d, anta %.0f->%.0f, piano %d"), GT.Acq, GT.Pot, GT.HP > 0.f, GT.Yaw > 0.f, GT.Acq2, GT.Z0, GT.Z1, GM->CurrentFloor));
			bGodMode = false; Next(); } break;
	// --- BOSS FIGHT: ogni padrone nella sua tana: appare, sta a terra, ti attacca, si fa male, muore e apre le scale ---
	case 74: { static int32 Bi = 0; static TArray<FString> Righe; static int32 Buoni = 0; static TArray<FBossBrain> Salva; static bool bSalvato = false;
		if (!bSalvato && Bi == 0 && GM) { Righe.Empty(); Buoni = 0; Salva = GM->Brains; bSalvato = true; }   // prima solo se il primo fotogramma arrivava entro 0,05 s: con un fotogramma lento salvava una lista vuota e alla fine cancellava tutti i padroni
		if (!GM || Bi >= GM->Bosses.Num()) { if (GM && Salva.Num() == GM->Bosses.Num()) GM->Brains = Salva; bSalvato = false; Res(TEXT("Boss fight (tutti i padroni)"), GM && Buoni == GM->Bosses.Num(), FString::Printf(TEXT("%d/%d ok%s%s"), Buoni, GM ? GM->Bosses.Num() : 0, Righe.Num() ? TEXT(" — ") : TEXT(""), *FString::Join(Righe, TEXT("; "))));
			Bi = 0; bGodMode = false; Next(); break; }
		FBossBrain& B = GM->Brains[Bi]; const FGolaBossDef& D = GM->Bosses[Bi];
		if (Once(0, 0.f)) { bGodMode = true; HP = MaxHP; B.bAlive = true; B.bTraveling = false; B.bRoaming = false; B.Floor = D.LairFloor; B.Restless = 0; B.CheckT = 999.f; GM->EnterFloor(D.LairFloor); GM->bLairOpen = true; }
		if (Once(1, 1.2f)) { if (!GM->ActiveBoss || GM->ActiveBoss->bDead) GM->SpawnBossActor(Bi); GT.Acq = 0; GT.Pot = 0; GT.HP = 0;
			for (TActorIterator<AGolaFoe> F(GetWorld()); F; ++F) if (!F->bDead && *F != GM->ActiveBoss && !F->bBoss && !F->bMini) F->Destroy();   // solo il padrone: così 'ti attacca' è merito suo
			if (AGolaFoe* Bo = GM->ActiveBoss) { SetActorLocation(Bo->GetActorLocation() + FreeDir(Bo->GetActorLocation(), 320.f, Bo) * 250.f + FVector(0, 0, 60)); GT.Z0 = Bo->GetActorLocation().Z; GT.Yaw = Bo->HP; bGodMode = false; HP = MaxHP * 50.f; GT.Stam = HP; } }
		B.Restless = 0; B.CheckT = FMath::Max(B.CheckT, 60.f); B.bTraveling = false; B.bRoaming = false;   // durante la prova il padrone non se ne va (prima spariva a caso: 'mai comparso')
		if (Ph == 2 && HP < GT.Stam && TestT < 11.f) TestT = 11.f;   // ha già colpito: non serve aspettare
		if (Once(2, 11.2f)) { AGolaFoe* Bo = GM->ActiveBoss; FString Why;
			// ActiveBoss può essere stato rimpiazzato nel frattempo da un sotto-padrone di passaggio (Surtr al 40 "mai comparso"): si cerca il padrone per nome
			auto EQuesto = [&D](const AGolaFoe* X) { return X && (X->BossName == D.Name || X->BossName == D.EvolvedName); };   // anche evoluto (Surtr Capovolto -> dalla Fiamma Nera)
			if (!Bo || Bo->bDead || !EQuesto(Bo)) { Bo = nullptr;
				for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && EQuesto(*It)) { Bo = *It; break; }
				if (!Bo) Bo = GM->ActiveBoss; else UE_LOG(LogTemp, Warning, TEXT("[TEST] %s ritrovato per nome (ActiveBoss era %s)"), *D.Name, GM->ActiveBoss ? *GM->ActiveBoss->BossName : TEXT("nessuno")); }
			const bool bC = Bo && !Bo->bDead; if (!bC) Why += Bo ? TEXT("morto da solo ") : TEXT("mai comparso ");
			const bool bMesh = bC && Bo->GetMesh() && Bo->GetMesh()->GetSkeletalMeshAsset(); if (bC && !bMesh) Why += TEXT("senza modello ");
			const bool bTerra = bC && (Bo->GetActorLocation().Z - GT.Z0) > -400.f;   /* (30 nov) solo sotto il pavimento: la discesa veloce di un balzo non e una caduta (padroni piu incalzanti) */   /* cade = finisce sotto il pavimento; in alto è un salto (Falag balza) */ if (bC && !bTerra) Why += TEXT("cade ");
			const bool bAtt = HP < GT.Stam; if (bC && !bAtt) Why += FString::Printf(TEXT("non attacca (a %.0f cm, stato %d, %s) "), FVector::Dist2D(Bo->GetActorLocation(), GetActorLocation()), (int32)Bo->Aware, *Bo->DebugStato());
			float H0 = bC ? Bo->HP : 0.f; if (bC) { SetActorLocation(Bo->GetActorLocation() + FVector(-160, 0, 40)); DealDamage(Bo, 50.f, false); }
			const bool bMale = bC && Bo->HP < H0; if (bC && !bMale) Why += TEXT("non si fa male ");
			if (bC) { DealDamage(Bo, 1e8f, false); if (!Bo->bDead && Bo->Barra == 2) { GM->BossFinisciEvoluzione(Bo); DealDamage(Bo, 1e8f, false); if (!Bo->bDead && Bo->bInEvoluzione) { GM->BossFinisciEvoluzione(Bo); DealDamage(Bo, 1e8f, false); } } }   // 2 barre (e la fase 3 a metà)
			const bool bMorto = bC && Bo->bDead && !B.bAlive; if (bC && !bMorto) Why += TEXT("non muore ");
			if (Why.IsEmpty()) Buoni++; else Righe.Add(FString::Printf(TEXT("%s: %s"), *D.Name, *Why.TrimEnd()));
			HP = MaxHP; bGodMode = true; Bi++; Ph = 0; TestT = 0.f; }
		break; }
	// --- AVAMPOSTI (20,5 · 40,5 · 60,5 · 80,5): si entra, c'è tutto, la sede della Gilda paga meglio, si scende al piano dopo ---
	case 75: if (Once(0, 0.f) && GM) { bGodMode = true; HP = MaxHP; GM->EnterAvamposto(1); }   // invulnerabile: tornava in città (morto?) appena sceso al 21
		if (Once(1, 1.0f) && GM) { const bool bIn = GM->InteriorKind == TEXT("avamposto") && GM->AvampostoN == 1; int32 Kinds = 0;
			for (const FString K : { TEXT("fire"), TEXT("negozio:avamposto1"), TEXT("avamposto_fabbro"), TEXT("taverna"), TEXT("baule"), TEXT("bacheca"), TEXT("avamposto_scendi"), TEXT("avamposto_ritorno") }) for (const FInteractable& I : GM->Interactables) if (I.Kind == K) { Kinds++; break; }
			GM->NegozioApri(TEXT("avamposto1")); const int32 NV1 = GM->NegozioVoci.Num(); int32 Max1 = 0; for (const auto& V : GM->NegozioVoci) Max1 = FMath::Max(Max1, V.Prezzo);
			GM->NegozioApri(TEXT("avamposto4")); int32 Max4 = 0; for (const auto& V : GM->NegozioVoci) Max4 = FMath::Max(Max4, V.Prezzo); GM->CloseMenu();
			GM->Board.Empty(); GM->RefreshBoard(this); int32 PaySede = 0, FloorSede = 0; for (const FGolaQuest& Q : GM->Board) if (Q.Type <= 3) { PaySede = FMath::Max(PaySede, Q.Pay); FloorSede = FMath::Max(FloorSede, Q.Floor); }
			GT.Acq = bIn && Kinds == 8 ? 1 : 0; GT.Pot = NV1 > 0 && Max4 > Max1 ? 1 : 0; GT.Acq2 = FloorSede > 20 ? 1 : 0; GT.HP = (float)PaySede;
			for (const FInteractable& I : GM->Interactables) if (I.Kind == TEXT("avamposto_scendi")) { SetActorLocation(I.Actor->GetActorLocation() + FVector(-110, 0, 60)); SetActorRotation(FRotator::ZeroRotator); if (Controller) Controller->SetControlRotation(FRotator::ZeroRotator); break; }   // davanti alla scala, guardandola
			GM->CloseMenu(); GM->FocusActor = nullptr; { FInteractable* Fi = GM->FocusInteractable(this); GT.Txt = Fi ? Fi->Kind : FString(TEXT("niente")); } GT.Txt += FString::Printf(TEXT(" menu %d"), (int32)GM->MenuKind);
			GM->Interact(this); }
		if (Once(2, 3.0f) && GM) { const bool bScesi = GM->CurrentFloor == 21 && !GM->InInterior(); GT.Txt += FString::Printf(TEXT("; dopo: piano %d, interno '%s'"), GM->CurrentFloor, *GM->InteriorKind); GM->Board.Empty();
			Res(TEXT("Avamposto 20,5"), GT.Acq == 1 && GT.Pot == 1 && GT.Acq2 == 1 && bScesi, FString::Printf(TEXT("tutto presente %d, merce più cara più in basso %d, missioni della sede ai piani >20 %d (paga max %.0f), sceso al 21 %d (davanti alla scala: %s)"), GT.Acq, GT.Pot, GT.Acq2, GT.HP, bScesi, *GT.Txt)); bGodMode = false; Next(); } break;
	// --- SETTA: campana -> base 50 (scontro, indizi) -> lapide -> covo (Badessa fugge) -> piano 75 cutscene -> Nyx ---
	case 76: if (Once(0, 0.f) && GM) { bGodMode = true; GM->Flags.Remove(TEXT("setta_base_fatta")); GM->Flags.Remove(TEXT("setta_covo_fatto")); GM->Flags.Remove(TEXT("nyx_evocata")); GM->Flags.Remove(TEXT("setta_lapide")); GM->Flags.Add(TEXT("campana_ossidiana")); GM->EnterFloor(50); }
		if (Once(1, 1.5f) && GM) { if (GM->CurrentFloor != 50) GM->EnterFloor(50);   // se un passaggio del test prima l'ha riportato in città
			GT.Acq = 0; GT.Txt = FString::Printf(TEXT("piano %d, oggetti %d, base già fatta %d"), GM->CurrentFloor, GM->Interactables.Num(), GM->Flags.Contains(TEXT("setta_base_fatta"))); for (const FInteractable& I : GM->Interactables) if (I.Kind == TEXT("setta_muro")) { GT.Acq = 1; SetActorLocation(I.Actor->GetActorLocation() + FVector(-150, 0, 40)); break; } GM->EnterSetta(1); GT.Pot = GM->SettaFoes.Num(); }
		if (Once(2, 2.5f) && GM) { for (const TWeakObjectPtr<AGolaFoe>& W : GM->SettaFoes) if (AGolaFoe* F = W.Get()) if (!F->bDead) DealDamage(F, 1e7f, false); }
		if (Once(3, 5.0f) && GM) { int32 Ind = 0; for (const FInteractable& I : GM->Interactables) if (I.Kind.StartsWith(TEXT("indizio:"))) Ind++; GT.Acq2 = (GM->Flags.Contains(TEXT("setta_base_fatta")) && Ind == 3 && GM->Flags.Contains(TEXT("setta_lapide"))) ? 1 : 0; GT.Txt += FString::Printf(TEXT("; indizi %d, base fatta %d, lapide %d"), Ind, GM->Flags.Contains(TEXT("setta_base_fatta")), GM->Flags.Contains(TEXT("setta_lapide")));
			GM->EnterSetta(2); }
		if (Once(4, 6.0f) && GM) { for (const TWeakObjectPtr<AGolaFoe>& W : GM->SettaFoes) if (AGolaFoe* F = W.Get()) if (!F->bDead) { if (F->Def.Name == TEXT("La Badessa Velata")) F->HP = F->MaxHP * 0.2f; else DealDamage(F, 1e7f, false); } }
		if (Once(5, 8.5f) && GM) { GT.HP = GM->Flags.Contains(TEXT("setta_covo_fatto")) ? 1.f : 0.f; GM->ExitInterior(); GM->EnterFloor(75); }
		if (Once(6, 11.1f) && GM) { GT.Yaw = GM->CutLine >= 0 ? 1.f : 0.f; }   // la cutscene è partita da sola arrivando al 75
		if (Once(7, 42.0f) && GM) { bool bNyx = false; AGolaFoe* NyxF = nullptr; int32 NyxMorte = 0, NyxTot = 0; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (It->BossName.StartsWith(TEXT("Rahu")) || It->Def.Name.StartsWith(TEXT("Rahu"))) { NyxTot++; if (It->bDead) NyxMorte++; else { bNyx = true; NyxF = *It; GT.Txt += FString::Printf(TEXT("; Rahu a %.0f cm, vita %.0f"), FVector::Dist(It->GetActorLocation(), GetActorLocation()), It->HP); } } GT.Txt += FString::Printf(TEXT("; Rahu trovati %d, morti %d, flag evocazione %d"), NyxTot, NyxMorte, GM->Flags.Contains(TEXT("nyx_evocata"))); bNyx = bNyx && GM->CutLine < 0;   // Nyx in campo, cutscene finita (il padrone del piano può essere l'ActiveBoss)
			GT.Txt += FString::Printf(TEXT("; dopo la cutscene: riga %d, padrone attivo %s"), GM->CutLine, GM->ActiveBoss ? *GM->ActiveBoss->Def.Name : TEXT("nessuno"));
			Res(TEXT("Setta: base, covo, evocazione di Rahu"), GT.Acq == 1 && GT.Pot >= 9 && GT.Acq2 == 1 && GT.HP > 0.f && GT.Yaw > 0.f && bNyx, FString::Printf(TEXT("muro %d [%s], nemici %d, indizi+lapide %d, covo %d, cutscene %d, Rahu %d"), GT.Acq, *GT.Txt, GT.Pot, GT.Acq2, GT.HP > 0.f, GT.Yaw > 0.f, bNyx));
			if (NyxF && NyxF != GM->ActiveBoss) NyxF->Destroy();
			if (GM->ActiveBoss) GM->ActiveBoss->Destroy(); GM->ActiveBoss = nullptr; bGodMode = false; Next(); } break;
	// --- TAGLIA SU UN PADRONE: morto resta morto, la taglia lo fa tornare ---
	case 77: if (Once(0, 0.f) && GM && GM->Brains.Num()) { const int32 b = 1; GM->Brains[b].bAlive = false; GM->DeepestFloor = FMath::Max(GM->DeepestFloor, GM->Bosses[b].LairFloor + 1);
			int32 Ix = -1; for (int32 t = 0; t < 30 && Ix < 0; t++) { GM->Board.Empty(); GM->BoardDay = -1; GM->RefreshBoard(this); for (int32 i = 0; i < GM->Board.Num(); i++) if (GM->Board[i].Type == 5) Ix = i; }
			FString Why; const bool bAcc = Ix >= 0 && GM->AcceptQuest(Ix, Why); const bool bVivo = GM->Brains[b].bAlive;
			GM->Quests.RemoveAll([](const FGolaQuest& Q) { return Q.Type == 5; });
			Res(TEXT("Taglia: il padrone torna"), Ix >= 0 && bAcc && bVivo, FString::Printf(TEXT("taglia in bacheca %d, accettata %d, padrone vivo %d"), Ix >= 0, bAcc, bVivo)); Next(); } break;
	// --- AREE STILE MONSTER HUNTER: 10+ aree numerate, accampamento con rifornimenti, punti di raccolta ---
	case 78: if (Once(0, 0.f) && GM) { GM->EnterFloor(3); }
		if (Once(1, 1.5f) && GM) { int32 Raccolta = 0, Rif = 0, Etich = 0; for (const FInteractable& I : GM->Interactables) { if (I.Kind.StartsWith(TEXT("raccolta:"))) Raccolta++; if (I.Kind == TEXT("rifornimenti")) Rif++; }
			TSet<int32> Z; for (uint8 v : GM->ZoneMap) if (v) Z.Add(v); Etich = Z.Num();
			int32 Walk = 0; for (uint8 v : GM->Map) if (v) Walk++;
			const bool bOk = GM->ZoneRects.Num() >= 5 && Etich >= 5 && Rif == 1 && Raccolta >= 8 && GM->MapN == 157;
			Res(TEXT("Aree stile Monster Hunter"), bOk, FString::Printf(TEXT("aree %d (etichettate %d), raccolta %d, rifornimenti %d, caselle camminabili %d su %d"), GM->ZoneRects.Num(), Etich, Raccolta, Rif, Walk, GM->MapN * GM->MapN)); Next(); } break;
	// --- SOGLIA GRIGIA: strade grigie, case a colori, fogne a colori, karma negativo: grigio tranne i posti loschi ---
	case 79: if (Once(0, 0.f) && GM) { GM->EnterCity(); }
		if (Once(1, 1.0f) && GM) { const float On0 = GM->World.Onore; auto Prova = [&]() { GM->bSogliaGrigia = !GM->bSogliaGrigia; GM->FiltroSoglia(this); return GM->bSogliaGrigia; };
			GM->World.Onore = 10.f; const bool bStrada = Prova();
			GM->InteriorKind = TEXT("emporio"); const bool bCasa = Prova(); GM->InteriorKind = TEXT("fogne"); const bool bFogne = Prova();
			GM->World.Onore = -10.f; GM->InteriorKind = TEXT("emporio"); const bool bCasaNeg = Prova(); GM->InteriorKind = TEXT("bisca"); const bool bBisca = Prova(); GM->InteriorKind.Empty();
			int32 Sv = -1; if (GetMesh()) Sv = GetMesh()->CustomDepthStencilValue;   // col karma negativo il protagonista è grigio (stencil 0)
			GM->World.Onore = On0; GM->FiltroSoglia(this);
			Res(TEXT("Soglia grigia"), bStrada && !bCasa && !bFogne && bCasaNeg && !bBisca && Sv == 0, FString::Printf(TEXT("strada %d, casa %d, fogne %d, casa con karma- %d, bisca con karma- %d, stencil tuo con karma- %d"), bStrada, bCasa, bFogne, bCasaNeg, bBisca, Sv)); Next(); } break;
	// --- BORGO: piazze, servizi, edicole, case private, campagna, botteghe ---
	case 80: if (Once(0, 0.f) && GM) { GM->EnterCity(); }
		if (Once(1, 1.5f) && GM) { int32 Ed = 0, Bt = 0, Pv = 0; for (const FInteractable& I : GM->Interactables) { if (I.Kind == TEXT("edicola")) Ed++; if (I.Kind == TEXT("luogo:bottega")) Bt++; if (I.Kind.StartsWith(TEXT("door:casa_privata_"))) Pv++; }
			Res(TEXT("Borgo di Soglia"), GM->PiazzePos.Num() >= 6 && Ed >= 8 && Bt >= 6 && Pv >= 4 && GM->CampiPos.Num() >= 20 && GM->FarmHomes.Num() >= 4 && GM->CityHomes.Num() >= 120,
				FString::Printf(TEXT("piazze %d, edicole %d, botteghe %d, case private %d, campi %d, fattorie %d, abitazioni %d"), GM->PiazzePos.Num(), Ed, Bt, Pv, GM->CampiPos.Num(), GM->FarmHomes.Num(), GM->CityHomes.Num())); Next(); } break;
	// --- RISSE: chi scappa, chi fa a pugni, l'arciere (frecce + pugnale) ---
	case 81: if (Once(0, 0.f) && GM) { GM->EnterCity(); }
		if (Once(1, 1.0f) && GM) { int32 Fifone = -1, Pugile = -1, Arciere = -1;
			for (int32 i = 0; i < GM->Crowd.Num(); i++) { const FGolaCrowdAgent& A = GM->Crowd[i]; if (A.bDead || A.bArmed) continue; if (A.Indole == 0 && Fifone < 0 && !A.Role.Contains(TEXT("Guardia"))) Fifone = i; if (A.Indole == 1 && Pugile < 0) Pugile = i; if (A.Indole == 4 && Arciere < 0) Arciere = i; }
			const int32 R0 = GM->Risse.Num(); bool bScappa = false, bPugni = false, bArco = false;
			if (Fifone >= 0) { GM->CrowdHurt(Fifone, 1.f, this); bScappa = GM->Crowd[Fifone].FleeT > 0.f && GM->Risse.Num() == R0; }
			if (Pugile >= 0) { GM->Crowd[Pugile].Pos = GetActorLocation() + FVector(600, 0, 0); GM->CrowdHurt(Pugile, 1.f, this); bPugni = GM->Risse.Num() > R0 && GM->Risse.Last().F.IsValid() && GM->Risse.Last().F->Def.Attacks.Num() >= 1; }
			if (Arciere >= 0) { GM->Crowd[Arciere].Pos = GetActorLocation() + FVector(-600, 0, 0); const int32 R1 = GM->Risse.Num(); GM->CrowdHurt(Arciere, 1.f, this);
				if (GM->Risse.Num() > R1 && GM->Risse.Last().F.IsValid()) { const auto& At = GM->Risse.Last().F->Def.Attacks; bArco = At.Num() == 2 && At[0].Kind == EGolaAtk::Proiettile && At[1].Kind == EGolaAtk::Normale && At[1].Range < 200.f; } }
			for (FGolaRissa& Rs : GM->Risse) Rs.T = 1000.f; GM->RissaTick(0.f, this); GM->World.Wanted = 0; GM->CityViolenceT = 0.f;
			Res(TEXT("Risse in città"), bScappa && bPugni && bArco, FString::Printf(TEXT("chi scappa %d, chi reagisce a pugni %d, arciere con frecce e pugnale %d"), bScappa, bPugni, bArco)); Next(); } break;
	// --- GIORNO DELLA FIAMMA: alle dieci la gente va a messa ---
	case 82:
		if (FParse::Param(FCommandLine::Get(), TEXT("collaudo")) && FParse::Param(FCommandLine::Get(), TEXT("provacustodia")))
		{
			extern bool GolaProvaCustodia(AGolaGameMode*, AGolaCharacter*);
			Res(TEXT("Sala della Custodia"), GolaProvaCustodia(GM,this), TEXT("Percorso assistito e ritorno"));
			TestStep = 10000;
			break;
		}
		if (Once(0, 0.f) && GM) { const int32 D0 = GM->World.Day; const float H0 = GM->World.Hour; GM->World.Day = 14; int32 Tempio = 0, Feriale = 0;
			for (const FGolaCrowdAgent& A : GM->Crowd) if (!A.bDead && GM->CrowdWhere(A, 10.f) == TEXT("temple")) Tempio++;
			GM->World.Day = 15; for (const FGolaCrowdAgent& A : GM->Crowd) if (!A.bDead && GM->CrowdWhere(A, 10.f) == TEXT("temple")) Feriale++;
			GM->World.Day = D0; GM->World.Hour = H0;
			Res(TEXT("Giorno della Fiamma"), Tempio > Feriale * 3 && Tempio > 60, FString::Printf(TEXT("a messa alle 10: festa %d, giorno feriale %d"), Tempio, Feriale)); Next(); } break;
	// --- FINALE: piano 101 con Abel -> il villaggio dei servi -> il gigante a tasti a tempo -> dentro il gigante -> Abel muore ---
	case 83:
	{
		extern void GolaFotoVarn(AGolaGameMode*);
		GolaFotoVarn(GM);
		FGolaProvaCuore83& Prova = GT.Cuore;
		if (Ph == 0)
		{
			if (!GM || FString(AGolaGameMode::SaveSlot()) != TEXT("LaGola_collaudo") ||
				!FParse::Param(FCommandLine::Get(), TEXT("collaudo")) || GM->InDialogue() || GM->FinFase != 0)
			{
				Res(TEXT("Finale assistito"), false, TEXT("Richiesta scena libera con slot di collaudo"));
				Next();
				if (FParse::Param(FCommandLine::Get(), TEXT("solofinale"))) TestStep = 10000;
				break;
			}
			GolaTracciaAiuto();
			Prova.Inizia(GM, this);
			Ph = 1;
		}
		if (!GM) { Res(TEXT("Finale assistito"), false, TEXT("Mondo assente")); bGodMode = Prova.Invulnerabile; Next(); break; }
		const bool bMzTerminata = Prova.Avanzamento(GM, this, Ph, TestT,
			[this](AGolaFoe* MzNemico, float MzDanno) { DealDamage(MzNemico, MzDanno, false); });
		if (bMzTerminata || TestT >= 86.f || !Prova.Errore.IsEmpty())
		{
			const bool bMzOk = bMzTerminata && Prova.Errore.IsEmpty();
			if (bMzOk) UE_LOG(LogTemp, Display, TEXT("[CUORE83] esito=%s"), Prova.Bevi ? TEXT("esito_tredicesimo") : TEXT("esito_promessa"));
			Res(TEXT("Finale: Abel, villaggio, gigante, cuore (assistito)"), bMzOk,
				FString::Printf(TEXT("fase %d, tasti %d/%d, vene %d, mappa %d, %s"), Ph, GM->QteOk, GM->QteN, Prova.Tagli,
					Prova.Mappa, bMzOk ? TEXT("epilogo verificato") : Prova.Errore.IsEmpty() ? TEXT("tempo esaurito") : *Prova.Errore));
			Prova.Chiudi(GM, this);
			Next();
			if (FParse::Param(FCommandLine::Get(), TEXT("solofinale"))) TestStep = 10000;
		}
		break;
	}
	// --- STATI ALTERATI: il veleno toglie vita, l'Antidoto lo toglie; luce e buio si ribaltano col karma ---
	case 84: if (Once(0, 0.f)) { bGodMode = false; for (float& V : Stato) V = 0.f; HP = MaxHP; GT.HP = HP; AccumulaStato(0, 70.f); GT.Txt = FString::Printf(TEXT("veleno %.0f"), Stato[0]); }
		if (Once(1, 2.5f) && GM) { const float Perso = GT.HP - HP; GM->Materials.FindOrAdd(TEXT("Antidoto")) += 1; const int32 Prima = GM->Materials.FindRef(TEXT("Antidoto")); const bool bUso = UsaOggetto(TEXT("Antidoto"));
			Res(TEXT("Veleno e Antidoto"), Perso > 0.5f && bUso && Stato[0] <= 0.f && GM->Materials.FindRef(TEXT("Antidoto")) == Prima - 1, FString::Printf(TEXT("%s, vita persa %.1f, antidoto usato %d, veleno dopo %.0f"), *GT.Txt, Perso, bUso ? 1 : 0, Stato[0]));
			const float K0 = GM->World.Onore; Stato[4] = 80.f; GM->World.Onore = 60.f; const float MBuono = StatiMulDanno(); const bool bNemBuono = LuceNemica();
			GM->World.Onore = -60.f; const float MCattivo = StatiMulDanno(); const bool bNemCattivo = LuceNemica(); GM->World.Onore = K0; Stato[4] = 0.f;
			Res(TEXT("Luccicanza e karma"), MBuono > 1.f && MCattivo < 1.f && !bNemBuono && bNemCattivo, FString::Printf(TEXT("danno x%.2f col karma buono, x%.2f col karma cattivo"), MBuono, MCattivo)); HP = MaxHP; Next(); } break;
	// --- POLVERI: la riparatrice rimette a nuovo l'arma in mano ---
	case 85: if (Once(0, 0.f) && GM) { FGolaArma* Ar = ArmaInMano(); if (!Ar) { Res(TEXT("Polvere riparatrice"), false, TEXT("nessuna arma in mano")); Next(); break; }
			Ar->WHP = 1.f; GM->Materials.FindOrAdd(TEXT("Polvere riparatrice")) += 1; const bool bUso = UsaOggetto(TEXT("Polvere riparatrice"));
			Res(TEXT("Polvere riparatrice"), bUso && FMath::IsNearlyEqual(Ar->WHP, Ar->WHPMax), FString::Printf(TEXT("WHP %.0f/%.0f"), Ar->WHP, Ar->WHPMax));
			OlioT = 0.f; GM->Materials.FindOrAdd(TEXT("Olio d'arma")) += 1; const bool bOlio = UsaOggetto(TEXT("Olio d'arma")); Res(TEXT("Olio d'arma"), bOlio && OlioT > 100.f, FString::Printf(TEXT("olio %.0fs"), OlioT)); OlioT = 0.f; Next(); } break;
	// --- PESCA: senza canna non si pesca, con la canna sì ---
	case 86: if (Once(0, 0.f) && GM) { const bool b1 = GM->Flags.Contains(TEXT("canna_1")), b2 = GM->Flags.Contains(TEXT("canna_2")), b3 = GM->Flags.Contains(TEXT("canna_3"));
			GM->Flags.Remove(TEXT("canna_1")); GM->Flags.Remove(TEXT("canna_2")); GM->Flags.Remove(TEXT("canna_3")); GM->CloseMenu(); GM->PescaApri(); const bool bSenza = GM->MenuKind == 8;
			GM->Flags.Add(TEXT("canna_1")); GM->PescaApri(); const bool bCon = GM->MenuKind == 8; GM->CloseMenu();
			if (!b1) GM->Flags.Remove(TEXT("canna_1")); if (b2) GM->Flags.Add(TEXT("canna_2")); if (b3) GM->Flags.Add(TEXT("canna_3"));
			Res(TEXT("Canna da pesca obbligatoria"), !bSenza && bCon, FString::Printf(TEXT("senza canna apre %d, con la canna apre %d"), bSenza ? 1 : 0, bCon ? 1 : 0)); Next(); } break;
	// --- SUCCUBI: non attaccano subito, sono immortali (a zero si arrendono) ---
	case 87: if (Once(0, 0.f) && GM) { const FGolaMobDef* D = GM->Mobs.FindByPredicate([](const FGolaMobDef& M) { return M.Name == TEXT("Succube"); });
			if (!D) { Res(TEXT("Succubi immortali"), false, TEXT("manca la definizione")); Next(); break; }
			const FVector At = GetActorLocation() + FreeDir(GetActorLocation(), 400.f, nullptr) * 350.f; const int32 R0 = GM->Rep.FindRef(TEXT("succubi_bordello"));
			AGolaFoe* F = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), FTransform(At + FVector(0, 0, 100)));
			if (!F) { Res(TEXT("Succubi immortali"), false, TEXT("spawn fallito")); Next(); break; }
			F->Init(*D, 69, false); F->FinishSpawning(FTransform(At + FVector(0, 0, 100))); const bool bPacifica = F->bSeduce && !F->bHostile;
			F->Hurt(F->HP + 1000.f, this); const bool bViva = !F->bDead && F->bArresa;
			Res(TEXT("Succubi immortali"), bPacifica && bViva, FString::Printf(TEXT("all'inizio pacifica %d, dopo il colpo mortale viva e arresa %d"), bPacifica ? 1 : 0, bViva ? 1 : 0));
			F->Destroy(); GM->Rep.Add(TEXT("succubi_bordello"), R0); Next(); } break;
	// --- IL VELLUTO: il piano 69 si costruisce con la reception e le nove regine, e le porte sono sbarrate finché non vinci ---
	case 88: if (Once(0, 0.f) && GM) { bGodMode = true; GM->EnterFloor(69); }
		if (Once(1, 3.f) && GM) { int32 Regine = 0, Pacifiche = 0, Succubi = 0; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead) { if (It->Def.Name == TEXT("Regina delle Succubi")) { Regine++; if (!It->bHostile) Pacifiche++; } else if (It->Def.Name.Contains(TEXT("Succub"))) Succubi++; }
			bool bReception = false; for (const FInteractable& I : GM->Interactables) if (I.Kind == TEXT("velluto_reception")) bReception = true;
			Res(TEXT("Piano 69: il Velluto"), GM->CurrentFloor == 69 && Regine == 9 && Pacifiche == 9 && bReception && Succubi > 30 && GM->VellutoBloccato(), FString::Printf(TEXT("regine %d (pacifiche %d), succubi %d, reception %d, porte sbarrate %d"), Regine, Pacifiche, Succubi, bReception ? 1 : 0, GM->VellutoBloccato() ? 1 : 0));
			GM->EnterCity(); bGodMode = false; Next(); } break;
	// --- CASA DEL PECCATO: con le succubi in città ogni notte qualcuno non torna; la moglie cerca il marito ---
	case 89: if (Once(0, 0.f) && GM) { const int32 R0 = GM->Rep.FindRef(TEXT("succubi_bordello")), M0 = GM->Rep.FindRef(TEXT("peccato_morti")); TArray<int32> Vivi; for (int32 i = 0; i < GM->Crowd.Num(); i++) if (!GM->Crowd[i].bDead) Vivi.Add(i);
			GM->Rep.Add(TEXT("succubi_bordello"), 6); GM->PeccatoGiorno(); int32 Morti = 0; for (int32 i : Vivi) if (GM->Crowd[i].bDead) { Morti++; GM->Crowd[i].bDead = false; }   // il collaudo li rimette in vita
			GM->Rep.Add(TEXT("succubi_bordello"), R0); GM->Rep.Add(TEXT("peccato_morti"), M0);
			Res(TEXT("Casa del Peccato: chi non torna"), GM->Crowd.Num() == 0 || Morti == 2, FString::Printf(TEXT("con 6 succubi stanotte non tornano %d cittadini"), Morti)); Next(); } break;
	// --- 7 novembre: i MATERIALI devono compilare (il gioco è rimasto grigio per giorni senza che il collaudo se ne accorgesse) ---
	case 90: if (Once(0, 0.f) && GM) { if (GM->CurrentFloor != 1) GM->EnterFloor(1); }
		if (Once(1, 3.0f)) { TSet<UMaterial*> Basi; int32 Comp = 0;
			auto Guarda = [&](UMeshComponent* C) { if (!C) return; Comp++; for (int32 i = 0; i < C->GetNumMaterials(); i++) if (UMaterialInterface* Mi = C->GetMaterial(i)) if (UMaterial* B = Mi->GetMaterial()) Basi.Add(B); };
			TArray<UMeshComponent*> Mc; GetComponents<UMeshComponent>(Mc); for (UMeshComponent* C : Mc) Guarda(C);
			int32 NF = 0; for (TActorIterator<AGolaFoe> It(GetWorld()); It && NF < 25; ++It, ++NF) { TArray<UMeshComponent*> Fc; It->GetComponents<UMeshComponent>(Fc); for (UMeshComponent* C : Fc) Guarda(C); }
			int32 NA = 0; for (TActorIterator<AActor> It(GetWorld()); It && NA < 400; ++It) { if (It->IsA<AGolaFoe>() || *It == this) continue; TArray<UMeshComponent*> Ac; It->GetComponents<UMeshComponent>(Ac); if (Ac.Num()) { NA++; for (UMeshComponent* C : Ac) Guarda(C); } }
			for (const TCHAR* Pth : { TEXT("/Game/LaGola/M_Gola.M_Gola"), TEXT("/Game/LaGola/Materials/M_GolaSkin4.M_GolaSkin4"), TEXT("/Game/LaGola/Materials/M_GolaTriplanar2.M_GolaTriplanar2"), TEXT("/Game/LaGola/Tex/M_Gola_Tex.M_Gola_Tex") }) if (UMaterial* B = LoadObject<UMaterial>(nullptr, Pth, nullptr, LOAD_NoWarn | LOAD_Quiet)) Basi.Add(B);
			FString Rotti; int32 Def = 0; UMaterial* Dm = UMaterial::GetDefaultMaterial(MD_Surface);
			for (UMaterial* B : Basi) if (B == Dm) Def++;
			{ GLog->Flush(); FString Lg; const FString Lp = FGenericPlatformOutputDevices::GetAbsoluteLogFilename();   // il registro di questa partita: Unreal ci scrive "Failed to compile Material" quando un materiale non compila
			  if (FFileHelper::LoadFileToString(Lg, *Lp, FFileHelper::EHashOptions::None, FILEREAD_AllowWrite)) { TArray<FString> Righe; Lg.ParseIntoArrayLines(Righe); for (const FString& Rg : Righe) if (Rg.Contains(TEXT("Failed to compile Material"))) { const int32 Ix = Rg.Find(TEXT("/Game/")); const FString Nm = Ix >= 0 ? Rg.Mid(Ix, 70) : Rg.Right(70); if (!Rotti.Contains(Nm)) Rotti += Nm + TEXT("; "); } } }
			Res(TEXT("Materiali che compilano"), Rotti.IsEmpty(), FString::Printf(TEXT("%d materiali base su %d oggetti%s%s"), Basi.Num(), Comp, Rotti.IsEmpty() ? TEXT("") : TEXT(" — NON COMPILANO: "), *Rotti));
			Res(TEXT("Niente materiale grigio di riserva"), Def == 0 || Def * 20 < Comp, FString::Printf(TEXT("%d oggetti col materiale di riserva"), Def)); Next(); } break;
	// --- armi nuove e mani: le due mani non si possono usare con le armi a due mani ---
	case 91: if (Once(0, 0.f)) { const int32 S0 = ArmaSel; const uint8 M0 = ManoSx; const int32 N0 = Armi.Num(); FString Why;
			auto Prendi = [&](const TCHAR* Nm) { Armi.Add(FGolaGear::Nuova(Nm)); ArmaSel = Armi.Num() - 1; AdeguaStileAllArma(); };
			Prendi(TEXT("Pistola del Ponte")); ManoSx = 2; AdeguaStileAllArma(); const bool bPist = Cls == EGolaClass::Pistolero && MaxAmmo >= 6 && ManoSx == 2; if (!bPist) Why += TEXT("pistola+magia no; ");
			Prendi(TEXT("Archibugio del Bastione")); const bool bPes = ManoSx == 0 && (MaxAmmo == 2 || MaxAmmo == 4); if (!bPes) Why += FString::Printf(TEXT("pistola pesante: mano %d colpi %d; "), ManoSx, MaxAmmo);
			Prendi(TEXT("Spada Corta del Guardiano")); ManoSx = 1; AdeguaStileAllArma(); const bool bScu = Cls == EGolaClass::Scudiero; if (!bScu) Why += TEXT("spada corta+scudo no; ");
			Prendi(TEXT("Lame Gemelle")); const bool bDue = ManoSx == 0 && Cls == EGolaClass::Spadaccino; if (!bDue) Why += TEXT("doppie lame tengono lo scudo; ");
			int32 Tipi = 0; for (const TCHAR* Nm : { TEXT("Pistola del Ponte"), TEXT("Archibugio del Bastione"), TEXT("Gemelle del Vicolo"), TEXT("Lama Lunga del Pellegrino"), TEXT("Spada Corta del Guardiano"), TEXT("Lame Gemelle") }) if (FGolaGear::Arma(Nm)) Tipi++;
			Armi.SetNum(N0); ArmaSel = S0; ManoSx = M0; AdeguaStileAllArma();
			Res(TEXT("Armi nuove e mani"), bPist && bPes && bScu && bDue && Tipi == 6, FString::Printf(TEXT("armi nuove %d/6%s%s"), Tipi, Why.IsEmpty() ? TEXT("") : TEXT(" — "), *Why)); Next(); } break;
	// --- mossa speciale (L1+R1) ---
	case 92: if (Once(0, 0.f)) { bGodMode = true; HP = MaxHP; BarraMossa = 40.f; MossaSpeciale(); const bool bNo = BarraMossa == 40.f;
			BarraMossa = 100.f; LastMsg.Empty(); MossaSpeciale(); const bool bSi = BarraMossa < 100.f && LastMsg.StartsWith(TEXT("MOSSA SPECIALE"));
			Res(TEXT("Mossa speciale"), bNo && bSi, FString::Printf(TEXT("non pronta: ferma %d; pronta: %s"), bNo, *LastMsg)); bGodMode = false; Next(); } break;
	// --- modalità (L3+R3) legate agli alberi, Patto e Tradimento secondo il karma ---
	case 93: if (Once(0, 0.f) && GM) { const int32 V0 = StatVita, S0 = StatStamina, F0 = StatForza, D0 = StatDestrezza, P0 = StatSpirito; const float K0 = GM->World.Onore; const int32 E0 = ElemMagia;
			StatVita = StatStamina = StatForza = StatDestrezza = StatSpirito = 3; const int32 Nessuna = ModalitaSbloccate().Num();
			StatVita = StatStamina = StatForza = StatDestrezza = StatSpirito = 20; const int32 Tutte = ModalitaSbloccate().Num();
			ModoCd.Init(0.f, 20); ModoScelto = 0; BarraModo = 100.f; AttivaModalita(); const bool bBers = ModoAtt == 0 && FMath::IsNearlyEqual(ModoMulDanno(), 1.8f); FineModalita(); const bool bCd = ModoAtt < 0 && ModoCd.IsValidIndex(0) && ModoCd[0] > 0.f;
			GM->World.Onore = 50.f; ElemMagia = 4; ModoCd.Init(0.f, 20); ModoScelto = 11; BarraModo = 100.f; AttivaModalita(); const uint32 VP = ModoVuln; FineModalita();
			ModoCd.Init(0.f, 20); ModoScelto = 12; BarraModo = 100.f; AttivaModalita(); const uint32 VT = ModoVuln; const int32 ET = ElemPatto(); FineModalita();
			const bool bPatto = VP == (1u << 5) && VT == (1u << 4) && ET == 5;   // karma buono: il Patto teme il Vuoto; il Tradimento colpisce col Vuoto e teme il Sacro
			StatVita = V0; StatStamina = S0; StatForza = F0; StatDestrezza = D0; StatSpirito = P0; GM->World.Onore = K0; ElemMagia = E0; ModoCd.Init(0.f, 20); BarraModo = 0.f;
			Res(TEXT("Modalità e alberi"), Tutte >= 16 && Nessuna <= 4 && bBers && bCd, FString::Printf(TEXT("a 3: %d, a 20: %d, Berserk %d, ricarica %d"), Nessuna, Tutte, bBers, bCd));
			Res(TEXT("Patto e Tradimento"), bPatto, FString::Printf(TEXT("patto teme %u, tradimento teme %u, colpisce con %d"), VP, VT, ET)); Next(); } break;
	// --- modalità RARE: si sbloccano con le imprese e fanno davvero quello che dicono (Tempesta trova la debolezza, Sangue Rubato cura, Eco colpisce due volte) ---
	case 94: { static float EcoH1 = 0.f; static bool bTemp = false, bSang = false, bSbl = false;
		if (Once(0, 0.f) && GM) { bGodMode = true; if (GM->CurrentFloor < 1) GM->EnterFloor(1); }
		if (Once(1, 1.5f) && GM) { AGolaFoe* F = nullptr; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && It->bHostile && !It->bBoss && !It->bMini && !It->bPhantom && !It->bArresa) { F = *It; break; }   // niente allucinazioni del Vuoto: spariscono al primo colpo
			GT.Foe = F; if (!F) { Res(TEXT("Modalità rare"), false, TEXT("nessun mostro per la prova")); bGodMode = false; Next(); break; }
			const bool bVv = GM->Flags.Contains(TEXT("velluto_vinto")); const float K0 = GM->World.Onore; const int32 B0 = GM->World.BossesDead, D0 = GM->DeepestFloor;
			GM->Flags.Add(TEXT("velluto_vinto")); GM->World.Onore = 60.f; GM->World.BossesDead = 3; GM->DeepestFloor = 50; const TArray<int32> L = ModalitaSbloccate();
			bSbl = L.Contains(16) && L.Contains(17) && L.Contains(18) && L.Contains(19);
			if (!bVv) GM->Flags.Remove(TEXT("velluto_vinto")); GM->World.Onore = K0; GM->World.BossesDead = B0; GM->DeepestFloor = D0;
			F->MaxHP = F->HP = 1e6f; F->CustomTimeDilation = 0.f; SetActorLocation(F->GetActorLocation() + FVector(-150, 0, 40));
			const FGolaBersaglio Bt = BersaglioDi(F); int32 Be = 0; for (int32 e = 1; e < GOLA_NELEM; e++) if (Bt.Debol[e] > Bt.Debol[Be]) Be = e;
			const float Wa = FMath::Max(1.f, Weapon.Attack);   // colpo "normale": danno pari all'attacco dell'arma
			ModoAtt = 16; ModoT = ModoDur = 10.f; DealDamage(F, Wa, false); bTemp = Pops.Num() > 0 && Pops.Last().Elem == Be;
			ModoAtt = 18; HP = MaxHP * 0.5f; const float H0 = HP; DealDamage(F, Wa, false); bSang = HP > H0;
			ModoAtt = 19; DealDamage(F, Wa, false); EcoH1 = F->HP; }
		if (Once(2, 2.3f)) { AGolaFoe* F = GT.Foe.Get(); const bool bEco = F && F->HP < EcoH1;
			ModoAtt = -1; ModoT = 0.f; HP = MaxHP; if (F) { F->CustomTimeDilation = 1.f; F->HP = F->MaxHP = 50.f; }
			Res(TEXT("Modalità rare"), bSbl && bTemp && bSang && bEco, FString::Printf(TEXT("sbloccate %d, Tempesta sull'elemento debole %d, Sangue Rubato cura %d, Eco colpisce di nuovo %d"), bSbl, bTemp, bSang, bEco));
			bGodMode = false; Next(); } } break;
	// --- PADRONI (regole dell'8 nov): sesto piano, lontano da te, caccia dopo la soglia, evoluzioni nella tana coi cristalli ---
	case 95: { static FBossBrain Salvo; static int32 Bb = -1; static bool bSesto = false, bCacciaNo = false, bCacciaSi = false; static float DistB = 0.f;
		if (Once(0, 0.f) && GM) { bGodMode = true; Bb = GM->MajorBrainOf(5); if (Bb < 0) { Res(TEXT("Padroni: regole dell'8 nov"), false, TEXT("nessun padrone per il blocco 1-10")); bGodMode = false; Next(); break; }
			Salvo = GM->Brains[Bb]; FBossBrain& B = GM->Brains[Bb]; B.bAlive = true; B.Sesto = 0; B.bInTana = B.bCaccia = B.bRoaming = B.bTraveling = false; B.Floor = B.LairFloor; B.KillsBlock = 0;
			GM->EnterFloor(B.SestoPiano()); }
		if (Once(1, 2.0f) && GM && Bb >= 0) { FBossBrain& B = GM->Brains[Bb]; bSesto = B.Sesto == 1 && B.Floor == B.SestoPiano() && GM->ActiveBoss && !GM->ActiveBoss->bDead;
			DistB = GM->ActiveBoss ? FVector::Dist2D(GM->ActiveBoss->GetActorLocation(), GetActorLocation()) : 0.f;
			UE_LOG(LogTemp, Warning, TEXT("[TEST] padrone attivo %s a %s, io a %s"), GM->ActiveBoss ? *GM->ActiveBoss->BossName : TEXT("-"), GM->ActiveBoss ? *GM->ActiveBoss->GetActorLocation().ToCompactString() : TEXT("-"), *GetActorLocation().ToCompactString());
			if (GM->ActiveBoss) { GM->ActiveBoss->Destroy(); GM->ActiveBoss = nullptr; } B.bRoaming = false; B.Floor = B.LairFloor;
			GM->EnterFloor(5); B.CheckT = 0.f; B.KillsBlock = 0; GM->WorldTick(0.1f, this); bCacciaNo = !B.bCaccia;   // sotto la soglia: resta nella tana
			B.CheckT = 0.f; B.KillsBlock = GM->SogliaCaccia(); GM->WorldTick(0.1f, this); bCacciaSi = B.bCaccia && B.bTraveling && B.Dest == 5; }
		if (Once(2, 2.5f) && GM && Bb >= 0) { FBossBrain& B = GM->Brains[Bb]; B.bCaccia = false; B.bTraveling = false; B.bInTana = true; B.Floor = B.LairFloor; B.Cristalli = 3;
			GM->EnterFloor(B.LairFloor); int32 Cr = 0; for (const FInteractable& I : GM->Interactables) if (I.Kind.StartsWith(TEXT("cristallo:"))) Cr++;
			GM->BossEvolviTana(Bb, false); GM->BossEvolviTana(Bb, true); const bool bStadi = B.bEvoMostri && B.bEvoMinerali && B.ElemMin >= 0 && B.ElemMin != 4 && B.ElemMin != 5;
			// (13 nov) le fasi: con un'evoluzione esistenziale a vita 0 la cutscene e la fase 2 (niente fase 3), poi muore; il VAGANTE parte evoluto e la sua fase 2 è l'Ascesa
			bool bBarre = false; FString Fasi; B.StadioVisto = 0;
			if (AGolaFoe* Bo = GM->ActiveBoss) { Bo->BrainIdx = Bb; Bo->Barra = 1; Bo->bMetaFatta = false; SetActorLocation(Bo->GetActorLocation() + FVector(-200, 0, 40));
				DealDamage(Bo, 1e8f, false); const bool b1 = !Bo->bDead && Bo->Barra == 2 && Bo->bInEvoluzione; GM->BossFinisciEvoluzione(Bo);
				Bo->Hurt(Bo->MaxHP * 0.6f, this); const bool b2 = !Bo->bDead && !Bo->bInEvoluzione;
				Bo->Hurt(1e9f, this); const bool b3 = Bo->bDead;
				bool bV1 = false, bV2 = false, bV3 = false, bRim = false; FString NomeV;
				B.bAlive = true; B.bVagante = true; B.Floor = -1; GM->RimescolaVaganti(); bRim = B.Floor >= B.BlockMin() && B.Floor <= B.BlockMax();
				B.Floor = GM->CurrentFloor; GM->ActiveBoss = nullptr; GM->SpawnBossActor(Bb);
				if (AGolaFoe* Bv = GM->ActiveBoss) { SetActorLocation(Bv->GetActorLocation() + FVector(-200, 0, 40)); bV1 = Bv->BossName == GM->Bosses[B.Index].EvolvedName;
					DealDamage(Bv, 1e8f, false); const bool bCut = !Bv->bDead && Bv->Barra == 2 && Bv->bInEvoluzione; GM->BossFinisciEvoluzione(Bv);
					bV2 = bCut && !Bv->bDead && Bv->BossTitolo.Contains(TEXT("Asceso")) && Bv->Def.Attacks.Num() == 5; NomeV = Bv->BossName + Bv->BossTitolo;
					Bv->Hurt(1e9f, this); bV3 = Bv->bDead; }
				bBarre = b1 && b2 && b3 && bRim && bV1 && bV2 && bV3;
				Fasi = FString::Printf(TEXT("barra1->cutscene %d, niente fase 3 %d, morto %d | vagante: piano nel blocco %d, fase 1 evoluto %d, fase 2 Ascesa %d, morto %d ('%s')"), b1, b2, b3, bRim, bV1, bV2, bV3, *NomeV); }
			const FString Tit = GM->BossTitolo(Bb); GM->Brains[Bb] = Salvo; if (GM->ActiveBoss) { GM->ActiveBoss->Destroy(); GM->ActiveBoss = nullptr; }
			Res(TEXT("Padroni: regole dell'8 nov"), bSesto && DistB > 3000.f && bCacciaNo && bCacciaSi && Cr >= 1 && bStadi && !Tit.IsEmpty(),
				FString::Printf(TEXT("sesto piano %d (a %.0f m), sotto soglia resta %d, sopra soglia caccia %d (soglia %d), cristalli %d, evoluzioni nella tana %d, titolo '%s'"), bSesto, DistB / 100.f, bCacciaNo, bCacciaSi, GM->SogliaCaccia(), Cr, bStadi, *Tit));
			Res(TEXT("Padroni: 2 barre e cutscene"), bBarre, Fasi);
			bGodMode = false; Next(); } } break;
	// --- BASSIFONDI E MEDICI, ALCOL (richieste 8-11 di Brendon, 8 nov) ---
	case 96: { static bool bTox = false, bStoria = false, bMed = false, bAlcol = false; static FString Det;
		if (Once(0, 0.f) && GM) { bGodMode = true; for (const TCHAR* Fl : { TEXT("lenzo_dato"), TEXT("lenzo_alterato"), TEXT("lenzo_medico"), TEXT("lenzo_morto") }) GM->Flags.Remove(Fl); GM->EnterCity(); }
		if (Once(1, 1.5f) && GM) { int32 Med = 0; for (const FInteractable& I : GM->Interactables) if (I.Kind == TEXT("medico_citta")) Med++;
			bTox = GM->Tossici.Num() >= 4 && GM->LenzoA.IsValid() && Med >= 1;
			const int32 M0 = Monete; Monete = FMath::Max(Monete, 50);
			GM->TossicoParla(0); const bool bChiede = GM->InDialogue() && GM->CurDlg.Nodes.Num() == 1 && GM->CurDlg.Nodes[0].Choices.Num() == 2;
			GM->TossicoScelta(TEXT("tossico_dai")); const bool bDato = GM->Flags.Contains(TEXT("lenzo_dato"));
			GM->EnterCity(); const bool bAlterato = GM->Flags.Contains(TEXT("lenzo_alterato"));
			GM->TossicoParla(0); const bool bTre = GM->InDialogue() && GM->CurDlg.Nodes.Num() == 3;
			GM->TossicoScelta(TEXT("tossico_medico")); GM->MedicoCitta(this); const bool bMorto = GM->Flags.Contains(TEXT("lenzo_morto")) && GM->LenzoA.IsValid();
			bStoria = bChiede && bDato && bAlterato && bTre && bMorto; Monete = M0;
			for (const TCHAR* Fl : { TEXT("lenzo_dato"), TEXT("lenzo_alterato"), TEXT("lenzo_medico"), TEXT("lenzo_morto") }) GM->Flags.Remove(Fl);
			// alcol: un bicchiere e la camera si storce
			GM->Ebbrezza = 0.f; Monete += 20; GM->TavernaOrdina(1, this); const float Eb = GM->Ebbrezza;
			Det = FString::Printf(TEXT("tossici %d, medici in città %d; Lenzo: chiede %d, dato %d, alterato %d, 3 battute %d, morto %d; ebbrezza %.1f"), GM->Tossici.Num(), Med, bChiede, bDato, bAlterato, bTre, bMorto, Eb); }
		if (Once(2, 2.0f) && GM) { bAlcol = GM->Ebbrezza > 0.f && Cam && Cam->PostProcessSettings.bOverride_SceneFringeIntensity && Cam->PostProcessSettings.SceneFringeIntensity > 0.f;
			GM->Ebbrezza = 0.f; GM->CiboT = 0.f; GM->CiboEffetto = -1;
			GM->EnterFloor(3); for (int32 k = 0; k < 80 && !GM->MedicoGola.IsValid(); k++) GM->MedicoGolaSpawn(3);
			int32 Pr = -1, Vendi = -1; if (GM->MedicoGola.IsValid()) { GM->NegozioApri(TEXT("medico_gola")); if (GM->NegozioVoci.Num()) Pr = GM->NegozioVoci[0].Prezzo; GM->Materials.FindOrAdd(TEXT("Sale nero")) += 1; Vendi = GM->NegozioPrezzoVendita(this, TEXT("m:Sale nero")); GM->CloseMenu(); }
			bMed = GM->MedicoGola.IsValid() && !GM->MedicoGola->bHostile && Pr == 75 && Vendi == 2;
			Det += FString::Printf(TEXT("; camera storta %d; medico nella Gola %d (erba curativa %d monete, compra il sale a %d)"), bAlcol, GM->MedicoGola.IsValid(), Pr, Vendi);
			Res(TEXT("Bassifondi, medici, alcol"), bTox && bStoria && bMed && bAlcol, Det); bGodMode = false; Next(); } } break;
	// --- (8 nov, sera) INDOLE, RINFORZI, PIANO ROTONDO E CORDE ---
	case 97: { static FString Det; static bool bInd = false, bRinf = false, bForma = false, bCorde = false;
		if (Once(0, 0.f) && GM) { bGodMode = true; GM->EnterFloor(12); }   // Bosco: si scende con la corda
		if (Once(1, 1.5f) && GM) {
			// indole: un neutrale non insegue finché non lo colpisci; un pauroso scappa se ti avvicini
			AGolaFoe* Fo = nullptr; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && It->bHostile && !It->bBoss && !It->bMini && !It->bCarriesKey && It->Def.Clan.IsEmpty()) { Fo = *It; break; }
			if (Fo) { Fo->MaxHP = Fo->HP = 100000.f; Fo->Indole = 1; Fo->bProvocato = false; SetActorLocation(Fo->GetActorLocation() + FVector(-250, 0, 40)); Fo->Hurt(1.f, this); const bool bProv = Fo->bProvocato;
				Fo->Indole = 2; Fo->bFleeing = false; Fo->Hurt(1.f, this); bInd = bProv && Fo->bFleeing; Fo->Indole = 0; Fo->bFleeing = false; }
			// rinforzi: una sola volta per piano
			int32 Prima = 0; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead) Prima++;
			AGolaFoe* Fr = nullptr; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && *It != Fo && It->bHostile && !It->bBoss && !It->bMini && !It->bPhantom) { Fr = *It; break; }   // un mostro intatto (quello dell'indole ha preso i colpi di prova)
			if (Fr) { GM->RinforziPiano = -1; GM->ChiamaRinforzi(Fr); } int32 Dopo1 = 0; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead) Dopo1++;
			if (Fr) GM->ChiamaRinforzi(Fr); int32 Dopo2 = 0; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead) Dopo2++;
			bRinf = Fr && Dopo1 >= Prima + 3 && Dopo2 == Dopo1;
			// piano rotondo: niente camminabile fuori dal cerchio, qualche affaccio
			int32 Fuori = 0; const int32 N = GM->MapN; const float Rg = N * 0.5f - 3.f; for (int32 y = 0; y < N; y++) for (int32 x = 0; x < N; x++) if (GM->Map[y * N + x] && FMath::Square(x - N / 2) + FMath::Square(y - N / 2) > FMath::Square(Rg + 1.f)) Fuori++;
			bForma = Fuori == 0 && GM->BuchiVuoto.Num() >= 3;
			// corde: al 12 si scende con la corda; la corda di risalita cala dopo 10 minuti di gioco
			const bool bCordaGiu = GM->bScendiCorda; GM->TimeOnFloor = 601.f; Det = FString::Printf(TEXT("indole %d; rinforzi %d->%d->%d; fuori dal cerchio %d, affacci %d; scendi con la corda %d"), bInd, Prima, Dopo1, Dopo2, Fuori, GM->BuchiVuoto.Num(), bCordaGiu);
			GT.Acq = bCordaGiu ? 1 : 0; }
		if (Once(2, 2.3f) && GM) { bCorde = GT.Acq == 1 && GM->CordaSuAttore.IsValid(); Det += FString::Printf(TEXT(", corda di risalita calata %d"), GM->CordaSuAttore.IsValid());
			GM->EnterFloor(1); const bool bPorta = !GM->bScendiCorda; Det += FString::Printf(TEXT(", piano 1 con la porta %d"), bPorta);
			Res(TEXT("Indole, rinforzi, piano rotondo, corde"), bInd && bRinf && bForma && bCorde && bPorta, Det); bGodMode = false; Next(); } } break;
	// --- IL RITO: un'arma maledetta del catalogo, benedetta dal prete -> diventa la versione benedetta; metà vita al piano scelto ---
	case 98: if (Once(0, 0.f) && GM) {
			const FGolaArmaDef* Dm = nullptr; for (const FGolaArmaDef& D : FGolaGear::Armi()) if (D.bCatalogo && D.Natura < 0 && D.Livello == 1 && D.Tipo == EGolaArmaTipo::Spada) { Dm = &D; break; }
			FString Det; bool bOk = false;
			if (Dm) { const int32 S0 = ArmaSel, M0 = Monete; Armi.Add(FGolaGear::Nuova(Dm->Nome)); ArmaSel = Armi.Num() - 1; Monete = 100000; const float Vu0 = Armi[ArmaSel].V.Elem[5];
				GM->DeepestFloor = FMath::Max(GM->DeepestFloor, 15); GM->EnterCity(); GM->RitoApri(true); const bool bDlg = GM->InDialogue();
				const bool bScelta = GM->RitoScelta(TEXT("rito_1_12")); const FGolaArmaDef* Dn = FGolaGear::Arma(Armi[ArmaSel].Def);
				bOk = bDlg && bScelta && Dn && Dn->Natura > 0 && GM->RitoPianoPenale == 12 && Monete < 100000 && Armi[ArmaSel].V.Elem[4] >= Vu0;
				Det = FString::Printf(TEXT("dialogo %d, ora %s (%s), piano penale %d, pagato %d"), bDlg, Dn ? *Dn->Nome : TEXT("-"), Dn ? *Dn->Etichetta : TEXT("-"), GM->RitoPianoPenale, 100000 - Monete);
				GM->EnterFloor(12); const float Mh = MaxHP; Det += FString::Printf(TEXT(", vita max al 12: %.0f"), Mh); GM->EnterCity(); bOk = bOk && Mh < MaxHP;
				Armi.RemoveAt(Armi.Num() - 1); ArmaSel = S0; Monete = M0; GM->RitoPianoPenale = -1; }
			else Det = TEXT("nessuna spada maledetta nel catalogo");
			Res(TEXT("Rito: benedire e maledire"), bOk, Det); Next(); } break;
	// --- (15 nov) Bosco Rovesciato: funghi-pedana, rampino e trappole a ganasce ---
	case 99: { static FVector Arr = FVector::ZeroVector; static bool bRamp = false; static FString DetT; static TWeakObjectPtr<AGolaFoe> MzPreso; static FVector MzTp = FVector::ZeroVector;
		extern bool GolaRampinoProva(AGolaCharacter* P, FVector& Arrivo); extern int32 GolaRampinoAncore(); extern void GolaTrappolaPosaProva(AGolaGameMode* GM, AGolaCharacter* P);
		extern int32 GolaTrappoleScattate(); extern bool GolaTrappolaUltima(FVector& Pos);
		if (Once(0, 0.f) && GM) { bGodMode = true; GM->NegozioApri(TEXT("fabbri")); bool bInVendita = false; for (const auto& V : GM->NegozioVoci) if (V.Nome == TEXT("Trappola a ganasce")) bInVendita = true; GM->CloseMenu();
			Res(TEXT("Trappole dal fabbro"), bInVendita, bInVendita ? TEXT("in vendita") : TEXT("non c'è nel catalogo")); GM->EnterFloor(17); }
		if (Once(1, 2.5f) && GM) { GM->Materials.FindOrAdd(TEXT("Trappola a ganasce")) = 2; GolaTrappolaPosaProva(GM, this); FVector Tp; DetT = TEXT("nessuna trappola posata");
			if (GolaTrappolaUltima(Tp)) { AGolaFoe* Best = nullptr; float Bd = 1e18f; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && !It->bPhantom && !It->bBoss) { const float D2 = FVector::DistSquared(It->GetActorLocation(), Tp); if (D2 < Bd) { Bd = D2; Best = *It; } }
				DetT = Best ? FString::Printf(TEXT("mostro %s portato sulla trappola"), *Best->Def.Name) : FString(TEXT("nessun mostro"));
				MzPreso = Best; MzTp = Tp; if (Best) Best->SetActorLocation(Tp + FVector(0, 0, 100.f), false, nullptr, ETeleportType::TeleportPhysics); } }
		if (Once(2, 3.6f) && GM) { const int32 Sc = GolaTrappoleScattate(); Res(TEXT("Trappola a ganasce"), Sc >= 1, FString::Printf(TEXT("%s, scattate %d, rimaste %d (ora a %.0f cm in piano, %.0f in altezza, vivo %d)"), *DetT, Sc, GM->Materials.FindRef(TEXT("Trappola a ganasce")), MzPreso.IsValid() ? FVector::Dist2D(MzPreso->GetActorLocation(), MzTp) : -1.f, MzPreso.IsValid() ? MzPreso->GetActorLocation().Z - MzTp.Z : -1.f, MzPreso.IsValid() && !MzPreso->bDead ? 1 : 0));
			bRamp = GolaRampinoProva(this, Arr); if (!bRamp) { Res(TEXT("Rampino"), false, FString::Printf(TEXT("nessun anello sul piano (%d)"), GolaRampinoAncore())); Next(); } }
		if (bRamp && Once(3, 7.f)) { const float D = FVector::Dist(GetActorLocation(), Arr); Res(TEXT("Rampino"), D < 300.f, FString::Printf(TEXT("arrivato a %.0f cm dal punto d'arrivo, anelli %d"), D, GolaRampinoAncore())); bGodMode = false; GM->EnterCity(); Next(); } } break;
	// --- (18 nov) POSTURA: si rompe, l'esecuzione uccide un mostro normale, se lo lasci respirare cala ---
	case 100: { static TWeakObjectPtr<AGolaFoe> Fp, Fq; static float Po0 = 0.f;
		extern void GolaPosturaColpo(AGolaFoe* F, float Q, AGolaCharacter* P); extern bool GolaPosturaRotta(AGolaFoe* F); extern float GolaPosturaFrazione(AGolaFoe* F);
		if (Once(0, 0.f) && GM) { bGodMode = true; GM->EnterFloor(3); }
		if (Once(1, 2.f) && GM) { Fp = nullptr; Fq = nullptr; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && !It->bPhantom && !It->bBoss && !It->bMini) { if (!Fp.IsValid()) Fp = *It; else if (!Fq.IsValid()) { Fq = *It; break; } }
			if (!Fp.IsValid() || !Fq.IsValid()) { Res(TEXT("Postura ed esecuzione"), false, TEXT("mostri non trovati")); bGodMode = false; GM->EnterCity(); Next(); break; }
			GolaPosturaColpo(Fp.Get(), 5000.f, this); const bool bRotta = GolaPosturaRotta(Fp.Get());
			SetActorLocation(Fp->GetActorLocation() + FVector(150.f, 0, 60.f), false, nullptr, ETeleportType::TeleportPhysics); DealDamage(Fp.Get(), 5.f, false);
			if (Fq.IsValid()) { GolaPosturaColpo(Fq.Get(), 50.f, this); Po0 = GolaPosturaFrazione(Fq.Get()); }
			GT.Acq = (bRotta ? 1 : 0) + ((!Fp.IsValid() || Fp->bDead) ? 2 : 0); }   /* il mostro giustiziato può essere già distrutto */
		if (Once(2, 6.f) && GM) { const float Po1 = Fq.IsValid() ? GolaPosturaFrazione(Fq.Get()) : 1.f;
			Res(TEXT("Postura ed esecuzione"), GT.Acq == 3 && Po1 < Po0, FString::Printf(TEXT("rotta %d, esecuzione uccide %d, postura che cala %.2f -> %.2f"), GT.Acq & 1, (GT.Acq >> 1) & 1, Po0, Po1));
			bGodMode = false; GM->EnterCity(); Next(); } } break;
	case 101: { static TWeakObjectPtr<AGolaFoe> Fs; static float D0 = 0.f, MzMin = 0.f;   // (18 nov) rampino in combattimento: lo strappo tira a sé un mostro piccolo
		extern bool GolaRampinoStrappoProva(AGolaCharacter* P, AGolaFoe* F);
		if (Once(0, 0.f) && GM) { bGodMode = true; GM->EnterFloor(2); }
		if (Once(1, 2.f) && GM) { Fs = nullptr; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && !It->bPhantom && !It->bBoss && !It->bMini && !It->bElite && It->Def.Scale <= 1.35f) { Fs = *It; break; }
			if (!Fs.IsValid()) { Res(TEXT("Rampino in combattimento"), false, TEXT("nessun mostro piccolo")); bGodMode = false; GM->EnterCity(); Next(); break; }
			const FVector Fl = Fs->GetActorLocation(); SetActorLocation(Fl + FreeDir(Fl, 950.f, Fs.Get()) * 900.f + FVector(0, 0, 60.f), false, nullptr, ETeleportType::TeleportPhysics);
			D0 = FVector::Dist2D(GetActorLocation(), Fl); GT.Acq = GolaRampinoStrappoProva(this, Fs.Get()) ? 1 : 0; MzMin = D0; }
		if (Ph == 2 && Fs.IsValid()) MzMin = FMath::Min(MzMin, FVector::Dist2D(GetActorLocation(), Fs->GetActorLocation()));   /* la distanza più corta raggiunta: dopo lo strappo il mostro può allontanarsi */
		if (Once(2, 3.2f) && GM) { const float D1 = Fs.IsValid() ? FVector::Dist2D(GetActorLocation(), Fs->GetActorLocation()) : D0;
			Res(TEXT("Rampino in combattimento"), GT.Acq == 1 && FMath::Min(D1, MzMin) < D0 - 250.f, FString::Printf(TEXT("strappo %d, distanza %.0f -> minima %.0f, finale %.0f cm"), GT.Acq, D0, MzMin, D1));
			bGodMode = false; GM->EnterCity(); Next(); } } break;
	// --- (19 nov) LEGGERO / PESANTE: la sequenza L-L-P fa lo Squarcio, P-P lo Spezzaguardia, i colpi riempiono la Fame ---
	case 102: { static TWeakObjectPtr<AGolaFoe> Fc; static int32 C1 = -1, C2 = -1; static float Fa = 0.f; static FString MzPassi;
		extern void GolaPesanteArma(); extern int32 GolaUltimaCombo(); extern float GolaFameVal(); extern void GolaFamePulisci(); extern void GolaColpoIstantaneo(bool);
		if (Once(0, 0.f) && GM) { bGodMode = true; SetClass(EGolaClass::Spadaccino); if (bFirstPerson) ToggleView(); GM->EnterFloor(3); }
		if (Once(1, 2.f) && GM) { Fc = nullptr; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && !It->bPhantom && !It->bBoss && !It->bMini) { Fc = *It; break; }
			if (!Fc.IsValid()) { Res(TEXT("Leggero e pesante"), false, TEXT("nessun mostro")); bGodMode = false; GM->EnterCity(); Next(); break; }
			Fc->MaxHP = Fc->HP = 1.0e6f;   // non deve morire durante la sequenza
			const FVector Fl = Fc->GetActorLocation(); const FVector MzLib = FreeDir(Fl, 300.f, Fc.Get()); SetActorLocation(Fl + MzLib * 140.f + FVector(0, 0, 60.f), false, nullptr, ETeleportType::TeleportPhysics); SetActorRotation(FRotator(0, (-MzLib).Rotation().Yaw, 0));
			GolaFamePulisci(); Stamina = MaxStamina; Combo = 0; LastRollEnd = -10.f; MoveInput = FVector2D::ZeroVector;
			MzPassi.Empty(); auto MzNota = [&]() { MzPassi += FString::Printf(TEXT("%.1f/%.0f "), GolaFameVal(), Fc.IsValid() ? 1.0e6f - Fc->HP : -1.f); };
			GolaColpoIstantaneo(true);   /* (27 nov) colpo a tempo: qui i tasti sono nello stesso fotogramma */
			AttackCd = 0.f; AttackPressed(); MzNota(); AttackCd = 0.f; AttackPressed(); MzNota(); AttackCd = 0.f; GolaPesanteArma(); AttackPressed(); MzNota(); C1 = GolaUltimaCombo();
			AttackCd = 0.f; GolaPesanteArma(); AttackPressed(); MzNota(); AttackCd = 0.f; GolaPesanteArma(); AttackPressed(); MzNota(); C2 = GolaUltimaCombo(); GolaColpoIstantaneo(false);
			Fa = GolaFameVal(); }
		if (Once(2, 3.f) && GM) { Res(TEXT("Leggero e pesante"), C1 == 2 && C2 == 4 && Fa > 3.f, FString::Printf(TEXT("L-L-P -> %d (2 = Squarcio), P-P -> %d (4 = Spezzaguardia), Fame %.1f; fame/danno dopo ogni colpo: %s; %s a %.0f cm"), C1, C2, Fa, *MzPassi, Fc.IsValid() ? *Fc->Def.Name : TEXT("?"), Fc.IsValid() ? FVector::Dist2D(Fc->GetActorLocation(), GetActorLocation()) : -1.f));
			bGodMode = false; GM->EnterCity(); Next(); } } break;
	// --- (19 nov) GESTI DEI PADRONI: Gashadokuro nella sua tana, lasciato stare, deve fare la Mano della fossa ---
	case 104: { static int32 Bi = -1, G0 = 0; static FBossBrain Salva;
		extern int32 GolaBossGesti();
		if (Once(0, 0.f) && GM) { Bi = -1; for (int32 i = 0; i < GM->Bosses.Num(); i++) if (GM->Bosses[i].Name.Contains(TEXT("Gashadokuro"))) { Bi = i; break; }
			if (Bi < 0) { Res(TEXT("Gesti dei padroni"), false, TEXT("Gashadokuro non trovato")); Next(); break; }
			FBossBrain& B = GM->Brains[Bi]; Salva = B; bGodMode = true; HP = MaxHP; B.bAlive = true; B.bTraveling = false; B.bRoaming = false; B.Floor = GM->Bosses[Bi].LairFloor; B.Restless = 0; B.CheckT = 999.f;
			if (bFirstPerson) ToggleView(); GM->EnterFloor(GM->Bosses[Bi].LairFloor); GM->bLairOpen = true; }
		if (Once(1, 1.5f) && GM) { if (!GM->ActiveBoss || GM->ActiveBoss->bDead) GM->SpawnBossActor(Bi); G0 = GolaBossGesti();
			if (GM->ActiveBoss) SetActorLocation(GM->ActiveBoss->GetActorLocation() + FVector(700.f, 0, 80.f), false, nullptr, ETeleportType::TeleportPhysics); }
		if (Once(2, 9.f) && GM) { const int32 G1 = GolaBossGesti();
			Res(TEXT("Gesti dei padroni"), G1 > G0, FString::Printf(TEXT("%s: %d gesti in 7,5 s"), GM->ActiveBoss ? *GM->ActiveBoss->Def.Name : TEXT("nessun padrone"), G1 - G0));
			if (Bi >= 0) GM->Brains[Bi] = Salva; bGodMode = false; GM->EnterCity(); Next(); } } break;
	// --- (19 nov) MOSSE FIRMA dei mostri: un mostro vicino deve farne almeno una ---
	case 103: { static int32 N0 = 0; static TWeakObjectPtr<AGolaFoe> Ff;
		extern void GolaFirmaSempre(bool b); extern int32 GolaFirmeFatte();
		if (Once(0, 0.f) && GM) { bGodMode = true; GM->EnterFloor(3); }
		if (Once(1, 2.f) && GM) { Ff = nullptr; for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && !It->bPhantom && !It->bBoss && !It->bMini) { Ff = *It; break; }
			if (!Ff.IsValid()) { Res(TEXT("Mosse firma dei mostri"), false, TEXT("nessun mostro")); bGodMode = false; GM->EnterCity(); Next(); break; }
			Ff->MaxHP = Ff->HP = 1.0e6f; SetActorLocation(Ff->GetActorLocation() + FreeDir(Ff->GetActorLocation(), 500.f, Ff.Get()) * 420.f + FVector(0, 0, 60.f), false, nullptr, ETeleportType::TeleportPhysics);
			Ff->Aware = EGolaAware::Allerta; Ff->Hurt(0.01f, this); GolaFirmaSempre(true); N0 = GolaFirmeFatte(); }   /* sveglio e provocato: deve attaccarti */
		if (Once(2, 12.f) && GM) { GolaFirmaSempre(false); const int32 N1 = GolaFirmeFatte();
			Res(TEXT("Mosse firma dei mostri"), N1 > N0, FString::Printf(TEXT("%s (famiglia %d): %d mosse firma"), Ff.IsValid() ? *Ff->Def.Name : TEXT("?"), Ff.IsValid() ? (int32)Ff->Def.Fam : -1, N1 - N0));
			bGodMode = false; GM->EnterCity(); Next(); } } break;
	default: {
		TestLog.Add(FString::Printf(TEXT("TOTALE: %d ok, %d ko"), GT.Ok, GT.Ko));
		FFileHelper::SaveStringArrayToFile(TestLog, *(FPaths::ProjectSavedDir() / TEXT("collaudo.txt")), FFileHelper::EEncodingOptions::ForceUTF8);
		UE_LOG(LogTemp, Warning, TEXT("[COLLAUDO] FINE %d ok %d ko"), GT.Ok, GT.Ko);
		TestStep = -1; IFrames = 0.f;
		if (FParse::Param(FCommandLine::Get(), TEXT("collaudo")) && PC) { PC->ConsoleCommand(TEXT("quit"));   // a volte Unreal non esce e il ciclo aspetta 15 minuti
			FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([](float) { UE_LOG(LogTemp, Warning, TEXT("[COLLAUDO] uscita forzata")); FPlatformMisc::RequestExit(true); return false; }), 25.f); }
	}
	}
}


// ============================================================================
//  PARTITA AUTOMATICA (-partita): gioca come un giocatore semplice per ~3 minuti di piano 1-3.
//  Combatte il nemico più vicino, beve se ha poca vita, raccoglie la chiave, scende. Annota blocchi e morti in Saved/partita.txt
//  e salva un fotogramma al secondo in Saved/Video/partita_NNN.png.
// ============================================================================
void AGolaCharacter::PartitaTick(float Dt) {
	static TArray<FString> Log; static FVector LastPos = FVector::ZeroVector; static float StuckT = 0.f, ShotT = 0.f, NoteT = 0.f; static int32 Shot = 0, Deaths = 0, Kills0 = 0, StuckN = 0; static bool bInit = false;
	APlayerController* PC = Cast<APlayerController>(GetController()); AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(this)); if (!PC || !GM) return;
	UEnhancedInputLocalPlayerSubsystem* Sub = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer());
	auto Inj = [&](UInputAction* A, FVector V) { if (Sub && A) Sub->InjectInputForAction(A, FInputActionValue(V), {}, {}); };
	auto Note = [&](const FString& L) { const FString T = FString::Printf(TEXT("[%5.1fs piano %d] %s"), PartitaT, GM->CurrentFloor, *L); Log.Add(T); UE_LOG(LogTemp, Warning, TEXT("[PARTITA] %s"), *T);
		FFileHelper::SaveStringArrayToFile(Log, *(FPaths::ProjectSavedDir() / TEXT("partita.txt")), FFileHelper::EEncodingOptions::ForceUTF8); };   // salvato a ogni nota: se crasha resta fin dove è arrivata
	PartitaT += Dt;
	if (FParse::Param(FCommandLine::Get(), TEXT("camminata"))) {   /* (13 nov) GIOCARE COME UN UMANO: a piedi, niente teletrasporti, dalla Gilda alla Gola e per il borgo; annota tempi, blocchi e percorsi impossibili in Saved\camminata.txt */
		static TArray<FString> CLog; static int32 Leg = -1, CShot = 0, CBlocchi = 0, MzSaltate = 0; static float LegT = 0.f, CStuckT = 0.f, CPathT = 0.f, CPosT = 0.f; static FVector CLast = FVector::ZeroVector, CWp = FVector::ZeroVector;
		struct FTappa { FString Nome; FVector Dove; }; static TArray<FTappa> Tappe;
		auto CNote = [&](const FString& L) { CLog.Add(FString::Printf(TEXT("[%6.1fs] %s"), PartitaT, *L)); UE_LOG(LogTemp, Warning, TEXT("[CAMMINATA] %s"), *L); FFileHelper::SaveStringArrayToFile(CLog, *(FPaths::ProjectSavedDir() / TEXT("camminata.txt")), FFileHelper::EEncodingOptions::ForceUTF8); };
		if (Leg < 0) { if (PartitaT < 4.f) return;
			CLog.Add(TEXT("CAMMINATA A PIEDI — ") + FDateTime::Now().ToString());
			for (auto& I : GM->Interactables) if (I.Actor && I.Kind == TEXT("guild")) { Tappe.Add({ TEXT("porta della Gilda"), I.Actor->GetActorLocation() + FVector(0, -380, 0) }); break; }
			Tappe.Add({ TEXT("orlo della Gola (dalla Gilda)"), GM->GolaVoragine + FVector(0, -(GM->GolaRaggio + 350.f), 0) });
			for (const TCHAR* Kc : { TEXT("piacere"), TEXT("emporio"), TEXT("porta_0"), TEXT("castello") }) if (const FVector* Dv = GM->CityDoors.Find(Kc)) Tappe.Add({ Kc, *Dv });
			Tappe.Add({ TEXT("di nuovo in piazza (falò)"), FVector(0, -750, 0) });
            // Tre raggi ad altezza del busto verificano i due raccordi e il passaggio centrale.
            extern FVector GolaMoloGabbia();
            const double MzQuotaMolo = GolaMoloGabbia().Z - 7.0;
            int32 MzRaccordi = 0;
            bool MzLibero = false;
            for (int32 MzX : {-340, 0, 340})
            {
                FHitResult MzHit;
                FCollisionQueryParams MzParam;
                MzParam.AddIgnoredActor(this);
                const bool MzBlocco = GetWorld()->LineTraceSingleByChannel(MzHit,
                    FVector(MzX, 4500, MzQuotaMolo), FVector(MzX, 4610, MzQuotaMolo), ECC_Pawn, MzParam);
                if (MzX == 0) MzLibero = !MzBlocco;
                else if (MzBlocco && FMath::Abs(MzHit.ImpactPoint.Y - 4555.0) < 14.0) ++MzRaccordi;
            }
            UE_LOG(LogTemp, Display, TEXT("[GOLA_MOLO] lati=%d centro=%d"), MzRaccordi, MzLibero ? 1 : 0);
			Leg = 0; CNote(FString::Printf(TEXT("%d tappe, parto da (%.0f,%.0f)"), Tappe.Num(), GetActorLocation().X, GetActorLocation().Y)); }
		if (GM->InDialogue()) { GM->Choose(0); return; }
        // Una prova a tempo si distingue dal completamento dell'itinerario.
        static const bool MzNoScatti = FParse::Param(FCommandLine::Get(), TEXT("senzafoto"));
        static const float MzLimite = []() {
            float MzSecondi = 1000.f;
            FParse::Value(FCommandLine::Get(), TEXT("camminatasec="), MzSecondi);
            return FMath::Clamp(MzSecondi, 30.f, 1000.f);
        }();
        static TArray<float> MzTempiMs;
        static double MzPrecedente = 0.0;
        if (MzNoScatti)
        {
            const double MzAdesso = FPlatformTime::Seconds();
            if (MzPrecedente > 0.0) MzTempiMs.Add(float((MzAdesso - MzPrecedente) * 1000.0));
            MzPrecedente = MzAdesso;
        }
        if (Leg >= Tappe.Num() || PartitaT > MzLimite)
        {
            if (MzTempiMs.Num())
            {
                MzTempiMs.Sort();
                double MzTotaleMs = 0.0;
                int32 MzLenti = 0;
                for (const float MzMs : MzTempiMs)
                {
                    MzTotaleMs += MzMs;
                    if (MzMs > 50.f) ++MzLenti;
                }
                const int32 MzN = MzTempiMs.Num();
                UE_LOG(LogTemp, Display, TEXT("[GOLA_MISURA] frame=%d durata=%.1fs fps=%.2f p50=%.2fms p95=%.2fms p99=%.2fms oltre50=%d"),
                    MzN, MzTotaleMs / 1000.0, 1000.0 * MzN / FMath::Max(MzTotaleMs, 1.0),
                    MzTempiMs[(MzN-1)/2], MzTempiMs[(MzN-1)*95/100], MzTempiMs[(MzN-1)*99/100], MzLenti);
            }
            if (Leg < Tappe.Num()) CNote(TEXT("Limite di tempo raggiunto, percorso parziale"));
            CNote(FString::Printf(TEXT("FINE: tappe raggiunte %d su %d, blocchi %d, saltate %d, pendenti %d"), Leg - MzSaltate, Tappe.Num(), CBlocchi, MzSaltate, Tappe.Num() - Leg));
            PartitaT = -1.f;
            PC->ConsoleCommand(TEXT("quit"));
            return;
        }
{ static float CVidT = 0.f; static int32 CVidN = 0; static const bool bNoVid = FParse::Param(FCommandLine::Get(), TEXT("novideo")); if (!MzNoScatti && !bNoVid && (CVidT -= Dt) <= 0.f && CVidN < 20000) {   /* -novideo: misura degli fps pulita */ CVidT = 1.0f; { extern int32 GOssFotoFrame; GOssFotoFrame = (int32)GFrameCounter; } FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Video") / TEXT("camminata") / FString::Printf(TEXT("f%05d_tappa%d.png"), CVidN++, Leg), true, false); } }   /* video della camminata: un fotogramma al secondo */
		const FVector CGoal = Tappe[Leg].Dove; const float CDist = FVector::Dist2D(CGoal, GetActorLocation()); LegT += Dt;
		auto Foto = [&](const FString& Pre) { if (MzNoScatti) return; FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Foto") / FString::Printf(TEXT("camminata_%02d_%s.png"), CShot++, *Pre), true, false); };
		if (CDist < 280.f) { CNote(FString::Printf(TEXT("ARRIVATO a %s in %.0f s"), *Tappe[Leg].Nome, LegT)); Foto(TEXT("arrivo")); Leg++; LegT = 0.f; CPathT = 0.f; return; }
		if (LegT > 150.f) { CNote(FString::Printf(TEXT("NON ARRIVO a %s: dopo 150 s sono a (%.0f,%.0f), mancano %.0f m"), *Tappe[Leg].Nome, GetActorLocation().X, GetActorLocation().Y, CDist / 100.f)); Foto(TEXT("non_arrivo")); ++MzSaltate; Leg++; LegT = 0.f; return; }
        // Memoria della sola tappa corrente. Stessi campioni del registro di camminata.
        struct FMzCampioneGiro
        {
            float Tempo;
            FVector Punto;
            FName Davanti; // NAME_None per le misure periodiche
            float Distanza;
        };
        static TArray<FMzCampioneGiro> MzGiro;
        static int32 MzTappaGiro = INDEX_NONE;
        static FVector MzNormaleGiro = FVector::ZeroVector;
        static TArray<FVector> MzVarco;
        static TArray<FVector> MzViaCorte;
        static float MzScadenzaVarco = 0.f;
        if (MzTappaGiro != Leg)
        {
            MzTappaGiro = Leg;
            MzGiro.Reset();
            MzNormaleGiro = FVector::ZeroVector;
            MzVarco.Reset();
            MzViaCorte.Reset();
            // Al ritorno il segmento verso la piazza taglia la cinta. Usa la porta
            // del borgo come guida, senza aggiungere tappe o cambiare CGoal.
            if (Leg > 0 && Leg == Tappe.Num() - 1 && Tappe[Leg - 1].Nome == TEXT("castello"))
            {
                if (const FVector* MzPorta = GM->CityDoors.Find(TEXT("porta_corte")))
                {
                    const FVector MzFuori = (GM->GolaVoragine - *MzPorta).GetSafeNormal2D();
                    const FVector MzAsse = FVector::CrossProduct(FVector::UpVector, MzFuori);
                    // GolaBorgo colloca la porta 3 m oltre il muro. Allineati 6 m prima
                    // fra le torri, tenendo 1 m a destra per il tratto di muro sporgente.
                    const FVector MzInvito = *MzPorta - MzFuori * 900.;
                    const FVector MzDalCastello = Tappe[Leg - 1].Dove - MzInvito;
                    if (FVector::Dist2D(GetActorLocation(), Tappe[Leg - 1].Dove) < 500. &&
                        FVector::DotProduct(CGoal - *MzPorta, MzFuori) > 0.)
                    {
                        // Pila in ordine inverso. Prima libera le torri del castello,
                        // poi affianca il varco e infine attraversalo a piedi.
                        MzViaCorte.Add(*MzPorta + MzAsse * 100.);
                        MzViaCorte.Add(MzInvito + MzAsse * 100.);
                        MzViaCorte.Add(MzInvito + MzAsse * FVector::DotProduct(MzDalCastello, MzAsse));
                        extern float GolaTerrenoAltezza(float X, float Y);
                        for (FVector& MzPuntoCorte : MzViaCorte)
                            MzPuntoCorte.Z = GolaTerrenoAltezza(MzPuntoCorte.X, MzPuntoCorte.Y);
                    }
                }
            }
        }
        auto MzRegistraGiro = [&](FName MzAttore) -> bool
        {
            MzGiro.RemoveAll([&](const FMzCampioneGiro& MzVecchio) { return PartitaT - MzVecchio.Tempo > 60.f; });
            const FVector MzQui = GetActorLocation();
            MzGiro.Add(FMzCampioneGiro{PartitaT, MzQui, MzAttore, CDist});
            if (MzAttore.IsNone()) return false;
            for (int32 MzI = 0; MzI + 4 < MzGiro.Num(); ++MzI)
            {
                const FMzCampioneGiro& MzBase = MzGiro[MzI];
                if (MzBase.Davanti != MzAttore || FVector::Dist2D(MzBase.Punto, MzQui) > 200.) continue;
                int32 MzUltimo = MzI;
                int32 MzRientri = 0, MzMisure = 0;
                float MzInizio = 0.f;
                for (int32 MzJ = MzI + 1; MzJ < MzGiro.Num(); ++MzJ)
                {
                    const FMzCampioneGiro& MzOra = MzGiro[MzJ];
                    if (MzOra.Davanti.IsNone())
                    {
                        if (++MzMisure == 1) MzInizio = MzOra.Distanza;
                        if (MzInizio - MzOra.Distanza >= 300.f) break;
                        continue;
                    }
                    if (MzOra.Davanti != MzAttore || FVector::Dist2D(MzBase.Punto, MzOra.Punto) > 200.) continue;
                    for (int32 MzK = MzUltimo + 1; MzK < MzJ; ++MzK)
                    {
                        const FVector& MzVia = MzGiro[MzK].Punto;
                        if (FVector::Dist2D(MzVia, MzGiro[MzUltimo].Punto) < 500. ||
                            FVector::Dist2D(MzVia, MzOra.Punto) < 500.) continue;
                        MzUltimo = MzJ;
                        ++MzRientri;
                        break;
                    }
                    if (MzJ == MzGiro.Num() - 1 && MzUltimo == MzJ && MzRientri >= 2 && MzMisure >= 2) return true;
                }
            }
            return false;
        };
        if ((CPosT -= Dt) <= 0.f)
        {
            CPosT = 10.f;
            MzRegistraGiro(NAME_None);
            CNote(FString::Printf(TEXT("  verso %s: sono a (%.0f,%.0f), mancano %.0f m"), *Tappe[Leg].Nome, GetActorLocation().X, GetActorLocation().Y, CDist / 100.f));
        }
        if (!MzVarco.IsEmpty())
        {
            if (PartitaT > MzScadenzaVarco || !GetCharacterMovement()->IsMovingOnGround()) MzVarco.Reset();
            else if (FVector::Dist2D(GetActorLocation(), MzVarco.Last()) < 50.) MzVarco.Pop();
            CPathT = 0.f;
        }
        if (!MzViaCorte.IsEmpty() && FVector::Dist2D(GetActorLocation(), MzViaCorte.Last()) < 70.)
        {
            MzViaCorte.Pop();
            CNote(FString::Printf(TEXT("Porta della Corte, passaggio %d/3 a (%.0f,%.0f)"), 3 - MzViaCorte.Num(), GetActorLocation().X, GetActorLocation().Y));
            CPathT = 0.f;
        }
        const FVector MzMetaPasso = MzViaCorte.IsEmpty() ? CGoal : MzViaCorte.Last();
		CPathT -= Dt;
        if (!MzVarco.IsEmpty()) CWp = MzVarco.Last();
        else if (CPathT <= 0.f || FVector::Dist2D(CWp, GetActorLocation()) < 90.f) { CPathT = 0.5f; CWp = MzMetaPasso;
			if (UNavigationSystemV1* CNav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld())) if (UNavigationPath* CPth = CNav->FindPathToLocationSynchronously(GetWorld(), GetActorLocation(), MzMetaPasso)) if (CPth->PathPoints.Num() > 1) {
				CWp = CPth->PathPoints[1]; static int32 AvvisoParz = -1; if (CPth->IsPartial() && AvvisoParz != Leg) { AvvisoParz = Leg; CNote(FString::Printf(TEXT("percorso PARZIALE verso %s (il navmesh non ci arriva)"), *Tappe[Leg].Nome)); } }
            // Se il tragitto diretto attraversa la Gola, segui la sponda più vicina.
            // La tappa sul molo e i percorsi interni alla piazza rimangono accessibili.
            const FVector MzDa = GetActorLocation() - GM->GolaVoragine;
            const FVector MzA = CWp - GM->GolaVoragine;
            const FVector MzDelta = MzA - MzDa;
            const double MzRaggio = GM->GolaRaggio + 240.0;
            if (MzA.SizeSquared2D() > MzRaggio * MzRaggio && MzDelta.SizeSquared2D() > 1.0)
            {
                const double MzT = FMath::Clamp(-(MzDa.X * MzDelta.X + MzDa.Y * MzDelta.Y) / MzDelta.SizeSquared2D(), 0.0, 1.0);
                if (MzT > 0.0 && (MzDa + MzT * MzDelta).SizeSquared2D() < MzRaggio * MzRaggio)
                {
                    const double MzSegno = (MzDa.X * MzA.Y - MzDa.Y * MzA.X) >= 0.0 ? 1.0 : -1.0;
                    CWp = GM->GolaVoragine + MzDa.GetSafeNormal2D().RotateAngleAxis(18.0 * MzSegno, FVector::UpVector) * (MzRaggio + 900.0);
                }
            }
        }
		{ /* (20 nov) come un umano: ogni ~9 s si ferma e si guarda intorno (le sparizioni si vedono girando la camera); arrivando alla Gola la guarda ad altezza d occhi */
		  static float CGuardaT = 6.f, CGiroT = 0.f; static float CGiroYaw = 0.f; static bool bFotoGola = false;
          static const bool bOssCompleto = FParse::Param(FCommandLine::Get(), TEXT("oss360"));
          static const bool bOssGiri = bOssCompleto || FParse::Param(FCommandLine::Get(), TEXT("ossgiri"));
          if (CGiroT > 0.f)
          {
              CGiroT = FMath::Max(0.f, CGiroT - Dt);
              const float Fz = 1.f - CGiroT / 2.6f;
              const float MzAngoloGiro = bOssCompleto ? Fz * 360.f : FMath::Sin(Fz * 2.f * PI) * 80.f;
              PC->SetControlRotation(FRotator(-6.f, CGiroYaw + MzAngoloGiro, 0.f));
              CLast = GetActorLocation();
              CStuckT = 0.f;
              return;
          }
          if ((CGuardaT -= Dt) <= 0.f)
          {
              CGuardaT = bOssGiri ? 9.f : FMath::FRandRange(7.f, 11.f);
              CGiroT = 2.6f;
              CGiroYaw = (CWp - GetActorLocation()).Rotation().Yaw;
              if (bOssGiri) UE_LOG(LogTemp, Display, TEXT("[OSS_GIRO] frame=%llu t=%.3f tappa=%d x=%.0f y=%.0f z=%.0f yaw=%.1f completo=%d"),
                  GFrameCounter, PartitaT, Leg, GetActorLocation().X, GetActorLocation().Y, GetActorLocation().Z, CGiroYaw, int32(bOssCompleto));
              return;
          }
		  if (!MzNoScatti && !bFotoGola && Tappe[Leg].Nome.StartsWith(TEXT("orlo della Gola")) && CDist < 3200.f) { bFotoGola = true; PC->SetControlRotation(FRotator(-4.f, (GM->GolaVoragine - GetActorLocation()).Rotation().Yaw, 0.f)); { extern int32 GOssFotoFrame; GOssFotoFrame = (int32)GFrameCounter; } Foto(TEXT("verso_la_gola")); CNote(TEXT("foto: la Gola vista arrivando a piedi")); return; } }
		const FVector CSteer = CWp - GetActorLocation(); PC->SetControlRotation(FRotator(-6.f, CSteer.Rotation().Yaw, 0.f));
		static float CDetT = 0.f; static int32 CDetSide = 1, CDetN = 0; static FVector CFotoPos = FVector(1e9f);   /* aggira gli ostacoli come farebbe un umano: di lato, poi avanti */
        static float MzIndietro = 0.f;
        static double MzDirezione = 0.0;
        static FVector MzOstacolo = FVector::ZeroVector;
        if (CDetT > 0.f)
        {
            // Evita di premere contro uno spigolo durante tutto l'aggiramento.
            // La direzione rimane fissa anche se il percorso viene ricalcolato.
            PC->SetControlRotation(FRotator(-6.f, MzDirezione, 0.f));
            CDetT -= Dt;
            if (MzIndietro > 0.f)
            {
                MzIndietro -= Dt;
                Inj(IA_Move, FVector(0, -1, 0));
                if (MzIndietro <= 0.f && !MzNormaleGiro.IsNearlyZero())
                {
                    // Dopo il passo indietro verifica entrambi i lati del muro e il tratto oltre il bordo.
                    const FVector MzVersoMuro = -MzNormaleGiro;
                    MzNormaleGiro = FVector::ZeroVector;
                    const FVector MzPartenza = GetActorLocation();
                    const FVector MzTangente = FVector::CrossProduct(FVector::UpVector, MzVersoMuro);
                    const float MzMezzaAltezza = GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
                    const float MzRaggioCorpo = GetCapsuleComponent()->GetScaledCapsuleRadius();
                    const FCollisionShape MzCorpo = FCollisionShape::MakeCapsule(MzRaggioCorpo, MzMezzaAltezza);
                    const double MzGradino = GetCharacterMovement()->MaxStepHeight;
                    FCollisionQueryParams MzFiltro;
                    MzFiltro.AddIgnoredActor(this);
                    auto MzPassoLibero = [&](FVector& MzCentro, const FVector& MzPasso) -> bool
                    {
                        const FVector MzPiede = MzCentro + MzPasso - FVector::UpVector * MzMezzaAltezza;
                        if (FVector::Dist2D(MzPiede, GM->GolaVoragine) <= GM->GolaRaggio + 240.) return false;
                        const FVector MzSonda = FVector::UpVector * (MzGradino + 5.);
                        FHitResult MzSuolo;
                        if (!GetWorld()->LineTraceSingleByChannel(MzSuolo, MzPiede + MzSonda, MzPiede - MzSonda, ECC_Pawn, MzFiltro)
                            || !GetCharacterMovement()->IsWalkable(MzSuolo)) return false;
                        const FVector MzProssimo = MzSuolo.ImpactPoint + FVector::UpVector * (MzMezzaAltezza + 2.);
                        if (FMath::Abs(MzProssimo.Z - MzCentro.Z) > MzGradino ||
                            GetWorld()->SweepTestByChannel(MzCentro, MzProssimo, FQuat::Identity, ECC_Pawn, MzCorpo, MzFiltro)) return false;
                        MzCentro = MzProssimo;
                        return true;
                    };
                    FVector MzMargini[2] = {MzPartenza, MzPartenza};
                    bool MzAperti[2] = {true, true};
                    const double MzProfondita = FVector::DotProduct(MzOstacolo - MzPartenza, MzVersoMuro) + 400.;
                    const int32 MzPassiOltre = static_cast<int32>(FMath::CeilToInt(MzProfondita / 80.));
                    for (int32 MzPassiLaterali = 1; MzPassiLaterali <= 25 && MzVarco.IsEmpty() && MzPassiOltre > 0 && MzPassiOltre <= 16
                         && GetCharacterMovement()->IsMovingOnGround(); ++MzPassiLaterali)
                    {
                        for (int32 MzLato = 0; MzLato < 2; ++MzLato)
                        {
                            if (!MzAperti[MzLato]) continue;
                            FVector& MzMargine = MzMargini[MzLato];
                            MzAperti[MzLato] = MzPassoLibero(MzMargine, MzTangente * (MzLato ? -80. : 80.));
                            if (!MzAperti[MzLato] || MzPassiLaterali < 3) continue;
                            // Escludi subito i tratti di parete ancora chiusi, prima delle prove con la capsula.
                            const FVector MzFineSonda = MzMargine + MzVersoMuro * (80. * MzPassiOltre);
                            if (FVector::Dist2D(MzFineSonda, CGoal) >= FVector::Dist2D(MzOstacolo, CGoal) ||
                                GetWorld()->LineTraceTestByChannel(MzMargine, MzFineSonda, ECC_Pawn, MzFiltro)) continue;
                            FVector MzUscita = MzMargine;
                            int32 MzPassiAvanti = 0;
                            while (MzPassiAvanti < MzPassiOltre && MzPassoLibero(MzUscita, MzVersoMuro * 80.)) ++MzPassiAvanti;
                            if (MzPassiAvanti != MzPassiOltre) continue;
                            // Prima il bordo, poi l'uscita, sempre con il normale comando di marcia.
                            MzVarco.Add(MzUscita);
                            MzVarco.Add(MzMargine);
                            MzScadenzaVarco = PartitaT + 14.f;
                            CDetT = 0.f;
                            CPathT = 0.f;
                            CNote(FString::Printf(TEXT("varco via (%.0f,%.0f) fino a (%.0f,%.0f)"), MzMargine.X, MzMargine.Y, MzUscita.X, MzUscita.Y));
                            break;
                        }
                    }
                    if (MzVarco.IsEmpty()) CNote(TEXT("nessun varco verificato, riprendo l'aggiramento normale"));
                }
            }
            else Inj(IA_Move, FVector((float)CDetSide, 0, 0));
            if (CDetT <= 0.f) CPathT = 0.f;
        }
        else Inj(IA_Move, FVector(0, 1, 0));
		if (FVector::Dist2D(CLast, GetActorLocation()) < 12.f && CDetT <= 0.f) { if ((CStuckT += Dt) > 1.2f) { CStuckT = 0.f; if (FVector::Dist2D(MzOstacolo, GetActorLocation()) > 600.f) CDetN = 0;
            MzVarco.Reset();
            MzOstacolo = GetActorLocation();
            ++CDetN;
            MzDirezione = CSteer.Rotation().Yaw;
            MzIndietro = 0.48f + 0.13f * CDetN;
            const FVector MzEsterno = (MzOstacolo - GM->GolaVoragine).GetSafeNormal2D();
            const FVector MzDestra = FVector::CrossProduct(FVector::UpVector, CSteer.GetSafeNormal2D());
            const int32 MzPrima = FVector::DotProduct(MzEsterno, MzDestra) >= 0.0 ? 1 : -1;
            CDetSide = (CDetN % 2) ? MzPrima : -MzPrima;
            CDetT = MzIndietro + 1.1f + 0.45f * CDetN;   /* ostacolo: aggiro, alternando i lati e allargando */
			if (CDetN >= 6) { CBlocchi++; CNote(FString::Printf(TEXT("BLOCCATO DAVVERO verso %s a (%.0f,%.0f,%.0f): %d tentativi di aggirare"), *Tappe[Leg].Nome, GetActorLocation().X, GetActorLocation().Y, GetActorLocation().Z, CDetN));
				if (FVector::Dist2D(CFotoPos, GetActorLocation()) > 300.f) { CFotoPos = GetActorLocation(); Foto(TEXT("bloccato")); } CDetN = 0; }
            else if (CDetN == 1)
            {
                FString MzCosa = TEXT("?");
                FHitResult MzH;
                FCollisionQueryParams MzQ;
                MzQ.AddIgnoredActor(this);
                const FVector MzS = GetActorLocation();
                const FVector MzE = MzS + (CWp - MzS).GetSafeNormal2D() * 250.f;
                if (GetWorld()->LineTraceSingleByChannel(MzH, MzS, MzE, ECC_Pawn, MzQ) && MzH.GetComponent())
                {
                    const UStaticMeshComponent* MzSm = Cast<UStaticMeshComponent>(MzH.GetComponent());
                    MzCosa = FString::Printf(TEXT("%s / %s / %s a %.0f cm"), *GetNameSafe(MzH.GetActor()), *MzH.GetComponent()->GetName(),
                        MzSm && MzSm->GetStaticMesh() ? *MzSm->GetStaticMesh()->GetName() : TEXT("-"), MzH.Distance);
                    if (MzH.GetActor() && MzRegistraGiro(MzH.GetActor()->GetFName()))
                    {
                        MzNormaleGiro = MzH.ImpactNormal.GetSafeNormal2D();
                        MzGiro.Reset();
                        CNote(FString::Printf(TEXT("ritorno ciclico verso %s davanti a %s"), *Tappe[Leg].Nome, *MzH.GetActor()->GetName()));
                    }
                }
                CNote(FString::Printf(TEXT("ostacolo verso %s a (%.0f,%.0f): lo aggiro — davanti: %s"), *Tappe[Leg].Nome, GetActorLocation().X, GetActorLocation().Y, *MzCosa));
            }
        } }
		else if (FVector::Dist2D(CLast, GetActorLocation()) >= 12.f) { CStuckT = 0.f; if (CDetT <= 0.f && FVector::Dist2D(MzOstacolo, GetActorLocation()) > 1000.f) CDetN = 0; }
		CLast = GetActorLocation(); return; }
	// -partitasec=1200 -partitapiani=30: partite lunghe per stanare i crash (8 nov: tre crash trovati così)
	// -partitainizio=21 -partitadio: si parte da un piano profondo, invulnerabili, e ogni 75 s si scende comunque: si attraversano i biomi in cerca di crash
	static float DurataSec = 180.f; static int32 PianoMax = 6, PianoInizio = 1; static bool bDio = false, bParam = false;
#if !UE_BUILD_SHIPPING
    // La gabbia ha già portato il personaggio sul piano. Non rigenerarlo.
    extern bool GolaDiscesaEstesaPronta(const AGolaCharacter*);
    if (!bInit && GolaDiscesaEstesaPronta(this))
    {
        bInit = true;
        bParam = true;
        Log.Empty();
        Kills0 = GM->Kills;
        LastPos = GetActorLocation();
        DurataSec = 310.f;
        Note(TEXT("proseguo sul piano esistente"));
        return;
    }
    // La prova termina alla prima morte, senza usare il rientro automatico della partita lunga.
    if (GolaDiscesaEstesaPronta(this) && (HP <= 0.f || DeathFx > 0.f || bGodMode || GM->CurrentFloor != 1))
        return;
#endif
#if !UE_BUILD_SHIPPING
    // Prova assistita isolata. La morte è indotta, il risveglio e la lettura sono quelli del gioco.
    if (FParse::Param(FCommandLine::Get(), TEXT("provarisveglio")))
    {
        PartitaT = -1.f; // non far ripartire il cammino né il salvataggio di fine partita
        const TCHAR* MzRigaRito = FCommandLine::Get();
        int32 MzIdRito = 0;
        const bool bMzLeggiRito = FParse::Param(MzRigaRito, TEXT("rileggipartita"));
        auto MzEsciRito = [&](const TCHAR* EsitoRito)
        {
            UE_LOG(LogTemp, Display, TEXT("[RITO_QA] id=%d fase=%s piano=%d vita=%.4f massimo=%.4f intero=%.4f monete=%d lacerazione=%.4f"),
                MzIdRito, EsitoRito, GM->CurrentFloor, HP, MaxHP, GM->RitoVitaSalvata, Monete, Lacer);
        };
        auto MzFermaRito = [&](const TCHAR* EsitoRito)
        {
            MzEsciRito(EsitoRito);
            FPlatformMisc::RequestExit(false);
        };
        if (!FParse::Param(MzRigaRito, TEXT("partita")) || !FParse::Param(MzRigaRito, TEXT("unattended")) ||
            !FParse::Param(MzRigaRito, TEXT("novideo")) || FParse::Param(MzRigaRito, TEXT("partitadio")) ||
            FParse::Param(MzRigaRito, TEXT("camminata")) || FParse::Param(MzRigaRito, TEXT("provadiscesa")) ||
            !FParse::Value(MzRigaRito, TEXT("provaripresa="), MzIdRito) || MzIdRito <= 0 ||
            bGodMode || GM->CurrentFloor != 0 || GM->FinFase || GM->InInterior() ||
            FString(AGolaGameMode::SaveSlot()) != FString::Printf(TEXT("LaGola_QA_%d"), MzIdRito))
            return MzFermaRito(TEXT("ko_profilo"));

        const FString MzSegnoRito = FString::Printf(TEXT("qa_dopo_rito_%d"), MzIdRito);
        auto MzRitoIntegro = [&]()
        {
            return GM->CurrentFloor == 0 && GM->DeepestFloor == 1 && GM->Flags.Contains(MzSegnoRito) &&
                GM->RitoVitaSalvata == 0.f && GM->RitoPianoPenale == -1 && Monete == 5 &&
                FMath::IsNearlyEqual(Lacer, 5.f) && FMath::IsNearlyEqual(MaxHP, 100.f) &&
                FMath::IsNearlyEqual(HP, 60.f, .001f);
        };
        if (bMzLeggiRito)
        {
            // Prima di EnterFloor o di un nuovo rito. Nessuna correzione dei valori letti.
            if (!GM->LoadGame() || !MzRitoIntegro()) return MzFermaRito(TEXT("ko_lettura"));
            GolaTracciaAiuto();
            return MzFermaRito(TEXT("letto"));
        }
        if (UGameplayStatics::DoesSaveGameExist(AGolaGameMode::SaveSlot(), 0))
            return MzFermaRito(TEXT("ko_slot_occupato"));
        GolaTracciaAiuto();
        Monete = 9;
        Lacer = 0.f;
        HP = MaxHP = 100.f;
        GM->RitoPianoPenale = 1;
        GM->EnterFloor(1);
        if (!GM->bArrivoVerificato || GM->CurrentFloor != 1 || GM->RitoPianoPenale != -1 ||
            MaxHP != 50.f || HP != 50.f || GM->RitoVitaSalvata != 100.f)
            return MzFermaRito(TEXT("ko_rito"));
        // Un salvataggio automatico all'ingresso non può avere questo segno.
        GM->Flags.Add(MzSegnoRito);
        MzEsciRito(TEXT("prima"));
        HP = 0.f;
        Die();
        if (!GM->bArrivoVerificato || DeathFx <= 0.f || !MzRitoIntegro())
            return MzFermaRito(TEXT("ko_ritorno"));
        const UGolaSaveGame* MzRitoDisco = Cast<UGolaSaveGame>(
            UGameplayStatics::LoadGameFromSlot(AGolaGameMode::SaveSlot(), 0));
        if (!IsValid(MzRitoDisco) || !MzRitoDisco->Flags.Contains(MzSegnoRito) ||
            MzRitoDisco->HP != HP || MzRitoDisco->MaxHP != MaxHP || MzRitoDisco->Monete != Monete ||
            MzRitoDisco->Lacer != Lacer)
            return MzFermaRito(TEXT("ko_scrittura"));
        return MzFermaRito(TEXT("salvato"));
    }
#endif
	if (!bParam) { bParam = true; FParse::Value(FCommandLine::Get(), TEXT("partitasec="), DurataSec); FParse::Value(FCommandLine::Get(), TEXT("partitapiani="), PianoMax); FParse::Value(FCommandLine::Get(), TEXT("partitainizio="), PianoInizio);
		PianoInizio = FMath::Clamp(PianoInizio, 1, 100); if (PianoMax < PianoInizio) PianoMax = 100; bDio = FParse::Param(FCommandLine::Get(), TEXT("partitadio")); UE_LOG(LogTemp, Warning, TEXT("[PARTITA] durata %.0f s, piani %d-%d%s"), DurataSec, PianoInizio, PianoMax, bDio ? TEXT(", invulnerabile") : TEXT("")); }
	#if !UE_BUILD_SHIPPING
    static int32 RipresaID = 0;
    // Memorizza la progressione nello slot QA, prima che EnterFloor possa
    // alzare DeepestFloor e nascondere una perdita di dati durante il carico.
    auto MzProgressoQA = [GM]() {
        return FString::Printf(TEXT("qa_progresso_%d_%d_%d_%d_%d"), GM->DeepestFloor, GM->Checkpoint,
            GM->World.BossesDead, GM->Flags.Contains(TEXT("velluto_vinto")) ? 1 : 0,
            GM->Flags.Contains(TEXT("coppia_morta")) ? 1 : 0);
    };
    if (!bInit && FParse::Value(FCommandLine::Get(), TEXT("provaripresa="), RipresaID) && RipresaID > 0 &&
        FParse::Param(FCommandLine::Get(), TEXT("rileggipartita")))
    {
        bInit = true;
        const FString Sigillo = FString::Printf(TEXT("qa_ripresa_%d_%d"), RipresaID, PianoInizio);
        const bool bLetto = GM->LoadGame();
        const bool bRipreso = bLetto && GM->Flags.Contains(Sigillo) &&
            GM->DeepestFloor >= PianoInizio && GM->Flags.Contains(MzProgressoQA()) &&
            GM->Flags.Contains(FString::Printf(TEXT("qa_monete_%d"), Monete)) &&
            GM->Flags.Contains(FString::Printf(TEXT("qa_livello_%d"), Level));
        UE_LOG(LogTemp, Display, TEXT("[RIPRESA] id=%d letto=%d monete=%d livello=%d profondo=%d checkpoint=%d verifica=%d"),
            RipresaID, bLetto, Monete, Level, GM->DeepestFloor, GM->Checkpoint, bRipreso);
        if (!bRipreso) { PartitaT = -1.f; PC->ConsoleCommand(TEXT("quit")); return; }
        Kills0 = GM->Kills;
        bGodMode = bDio;
        GM->EnterFloor(PianoInizio);
        Note(TEXT("ripresa verificata, rientro nel piano"));
        return;
    }
#endif
    if (!bInit) { bInit = true; Log.Empty(); Log.Add(TEXT("PARTITA AUTOMATICA — ") + FDateTime::Now().ToString()); bGodMode = bDio; Kills0 = GM->Kills; GM->EnterFloor(PianoInizio); Note(FString::Printf(TEXT("scendo al piano %d"), PianoInizio)); return; }
	if (bDio) { bGodMode = true; static int32 PianoVisto = -1; static float SulPianoT = 0.f; if (GM->CurrentFloor != PianoVisto) { PianoVisto = GM->CurrentFloor; SulPianoT = 0.f; }
		if ((SulPianoT += Dt) > 75.f && GM->CurrentFloor > 0 && GM->CurrentFloor < 100) { Note(FString::Printf(TEXT("salto al piano %d (giro dei biomi)"), GM->CurrentFloor + 1)); GM->EnterFloor(GM->CurrentFloor + 1); return; } }
	if (PartitaT > DurataSec || GM->CurrentFloor > PianoMax) {
#if !UE_BUILD_SHIPPING
        if (RipresaID > 0 && !FParse::Param(FCommandLine::Get(), TEXT("rileggipartita")))
        {
            GM->Flags.Add(FString::Printf(TEXT("qa_ripresa_%d_%d"), RipresaID, PianoInizio));
            GM->Flags.Add(FString::Printf(TEXT("qa_monete_%d"), Monete));
            GM->Flags.Add(FString::Printf(TEXT("qa_livello_%d"), Level));
            GM->Flags.Add(MzProgressoQA());
            GM->SaveGame(TEXT("verifica ripresa"));
            UE_LOG(LogTemp, Display, TEXT("[RIPRESA] id=%d scrittura monete=%d livello=%d profondo=%d checkpoint=%d"),
                RipresaID, Monete, Level, GM->DeepestFloor, GM->Checkpoint);
        }
#endif
		Note(FString::Printf(TEXT("FINE: piano raggiunto %d, nemici uccisi %d, morti %d, blocchi %d, monete %d"), GM->CurrentFloor, GM->Kills - Kills0, Deaths, StuckN, Monete));
		FFileHelper::SaveStringArrayToFile(Log, *(FPaths::ProjectSavedDir() / TEXT("partita.txt")), FFileHelper::EEncodingOptions::ForceUTF8); PartitaT = -1.f; PC->ConsoleCommand(TEXT("quit")); return; }
	// un fotogramma al secondo
	ShotT -= Dt; static const bool bMzNoVidP = FParse::Param(FCommandLine::Get(), TEXT("novideo")); if (ShotT <= 0.f && Shot < 180 && !bMzNoVidP) {   /* (24 nov) -novideo: le foto al secondo facevano scatti da 280 ms e falsavano gli fps */ ShotT = 1.f; FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Video") / FString::Printf(TEXT("partita_%03d.png"), Shot++), true, false); }
	if (GM->InDialogue()) { GM->Choose(0); return; }
	static float UltimaMorteT = -99.f;
	if (HP <= 0.f || DeathFx > 0.f) { if (DeathFx > 3.9f && PartitaT - UltimaMorteT > 2.f) { UltimaMorteT = PartitaT; Deaths++; Note(TEXT("MORTO")); }   /* una morte sola (prima la contava due volte, prima e dopo la risalita) */ if (GM->CurrentFloor == 0) { GM->EnterFloor(PianoInizio); Note(FString::Printf(TEXT("riscendo al piano %d"), PianoInizio)); } return; }
	if (HP < MaxHP * 0.4f && Potions > 0) { Inj(IA_Potion, FVector(1, 0, 0)); }
	{ static float BevutoT = -99.f; if (Sete < 25.f && AcquaBenedetta > 0 && PartitaT - BevutoT > 3.f) { BevutoT = PartitaT; Inj(IA_Drink, FVector(1, 0, 0)); Note(FString::Printf(TEXT("bevo l'acqua benedetta (sete %.0f, fiasche %d)"), Sete, AcquaBenedetta)); } }   // come un giocatore: prima il robot moriva anche di sete
	// Cerca la tana prima delle scale. Dopo la vittoria la chiave è già stata usata.
	FVector Goal = FVector::ZeroVector; AGolaFoe* Foe = nullptr; float BD = 1e9f;
	static TMap<TWeakObjectPtr<AGolaFoe>, float> Skip;   // nemici irraggiungibili (oltre un muro, fuori navmesh): li salto per 30 s
	for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (!It->bDead && It->bHostile && !It->bGuard) { if (const float* Sk = Skip.Find(*It)) if (PartitaT < *Sk) continue; const float D = FVector::Dist(It->GetActorLocation(), GetActorLocation()); if (D < BD) { BD = D; Foe = *It; } }
    const bool bMzAvamposto = GM->InteriorKind == TEXT("avamposto");
    const bool bMzPianoTana = GM->CurrentFloor > 0 && GM->CurrentFloor <= 100 && GM->CurrentFloor % 10 == 0;
    const int32 MzIndiceTana = bMzPianoTana ? GM->MajorBrainOf(GM->CurrentFloor) : -1;
    const bool bMzTanaAperta = bMzPianoTana && GM->bLairOpen;
    const bool bMzDuelloInCorso = bMzTanaAperta && GM->Brains.IsValidIndex(MzIndiceTana) && GM->Brains[MzIndiceTana].bAlive;
    bool bMzInterazione = false;
    if (!bMzAvamposto && !bMzTanaAperta && GM->KeyDrop.IsValid()) Goal = GM->KeyDrop->GetActorLocation();
    else if (bMzAvamposto || (!bMzDuelloInCorso && (bHasFloorKey || GM->bPortaAperta || bMzTanaAperta)))
    {
        const bool bMzCercaTana = bMzPianoTana && !bMzTanaAperta;
        double MzMinDistanza = 1.e30;
        for (const auto& MzPunto : GM->Interactables)
        {
            if (!MzPunto.Actor) continue;
            const bool bMzAdatto = bMzAvamposto ? MzPunto.Kind == TEXT("avamposto_scendi") :
                bMzCercaTana ? MzPunto.Kind == TEXT("lair_door") :
                (MzPunto.Kind == TEXT("stairs_down") || MzPunto.Kind == TEXT("bocca"));
            if (!bMzAdatto) continue;
            const FVector MzLuogo = MzPunto.Actor->GetActorLocation();
            const double MzDist = FVector::DistSquared(MzLuogo, GetActorLocation());
            if (MzDist < MzMinDistanza)
            {
                MzMinDistanza = MzDist;
                Goal = MzLuogo;
                bMzInterazione = true;
            }
        }
    }
	if (Goal.IsZero() && Foe) Goal = Foe->GetActorLocation();
	if (!bMzTanaAperta && !bMzAvamposto && !bHasFloorKey && !GM->KeyDrop.IsValid() && BD > 450.f) for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) if (It->bCarriesKey && !It->bDead) { if (const float* Sk = Skip.Find(*It)) if (PartitaT < *Sk) break; Foe = *It; BD = FVector::Dist(It->GetActorLocation(), GetActorLocation()); Goal = It->GetActorLocation(); static float CacciaT = -99.f; if (PartitaT - CacciaT > 30.f) { CacciaT = PartitaT; Note(FString::Printf(TEXT("caccio il portatore della chiave: %s a %.0f m"), *It->Def.Name, BD / 100.f)); } break; }   /* (25 nov) come un giocatore con le orme: si va dal portatore */
	if (Goal.IsZero()) return;
	{ static TWeakObjectPtr<AGolaFoe> Near; static float NearHP = 0.f, NearT = 0.f;   // nemico accanto che non perde vita da 8 s (dietro un muro?): lo salto
	  if (Foe && BD < 230.f) { if (Near.Get() != Foe || Foe->HP < NearHP - 0.5f) { Near = Foe; NearHP = Foe->HP; NearT = 0.f; } else if ((NearT += Dt) > 8.f) { Note(FString::Printf(TEXT("NON RIESCO A COLPIRE %s (vita %.0f) — lo salto"), *Foe->Def.Name, Foe->HP)); Skip.Add(Foe, PartitaT + 30.f); NearT = 0.f; } } }
	const FVector To = Goal - GetActorLocation(); const float Dist = To.Size2D();
	// segue il navmesh (come farebbe un giocatore che conosce la strada) invece di andare dritto contro i muri
	static float PathT = 0.f; static FVector Wp = FVector::ZeroVector; static FString PathInfo; PathT -= Dt;
    // Solo navigazione della partita automatica. La meta e il raggio d'interazione
    // restano quelli delle scale, anche mentre si supera un ostacolo.
    static TArray<FVector> MzAggiroScale;
    static FVector MzMetaScale = FVector::ZeroVector;
    static int32 MzPianoScale = INDEX_NONE;
    static float MzFineAggiro = 0.f;
    const bool bMzVersoScale = bMzInterazione && bHasFloorKey && !bMzPianoTana && !bMzAvamposto &&
        GM->CurrentFloor > 0 && GM->CurrentFloor < 100 && Dist >= 300.f;
    if (!MzAggiroScale.IsEmpty())
    {
        if (!bMzVersoScale || GM->CurrentFloor != MzPianoScale || !Goal.Equals(MzMetaScale, 1.) ||
            PartitaT >= MzFineAggiro || !GetCharacterMovement()->IsMovingOnGround())
        {
            MzAggiroScale.Reset();
            Note(TEXT("aggiramento scale interrotto, ricalcolo"));
        }
        else if (FVector::Dist2D(GetActorLocation(), MzAggiroScale.Last()) < 35.)
        {
            MzAggiroScale.Pop();
            if (MzAggiroScale.IsEmpty())
                Note(FString::Printf(TEXT("deviazione percorsa a (%.0f,%.0f), restano %.1f m"), GetActorLocation().X, GetActorLocation().Y, Dist / 100.f));
        }
        if (MzAggiroScale.IsEmpty()) PathT = 0.f;
    }
    if (!MzAggiroScale.IsEmpty()) Wp = MzAggiroScale.Last();
    else if (PathT <= 0.f || FVector::Dist2D(Wp, GetActorLocation()) < 90.f) { PathT = 0.5f; Wp = Goal; PathInfo = TEXT("nessun navmesh");
		if (UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld())) { if (UNavigationPath* Pth = Nav->FindPathToLocationSynchronously(GetWorld(), GetActorLocation(), Goal)) { PathInfo = FString::Printf(TEXT("percorso %d punti%s"), Pth->PathPoints.Num(), Pth->IsPartial() ? TEXT(" parziale") : TEXT("")); if (Pth->PathPoints.Num() > 1) { Wp = Pth->PathPoints[1]; for (int32 k = 1; k < Pth->PathPoints.Num(); k++) if (FVector::Dist2D(Pth->PathPoints[k], GetActorLocation()) > 90.f) { Wp = Pth->PathPoints[k]; break; } } } } }
		// navmesh non pronto o senza strada (mappe grandi: si costruisce mentre giochi): si va per caselle, col percorso più corto sulla griglia del piano
		if (GM->CurrentFloor > 0 && Wp == Goal && GM->Map.Num() == GM->MapN * GM->MapN) { const int32 N = GM->MapN; auto TileOf = [&](const FVector& L) { return FIntPoint(FMath::RoundToInt(L.X / GM->Tile) + N / 2, FMath::RoundToInt(L.Y / GM->Tile) + N / 2); };
			const FIntPoint S = TileOf(GetActorLocation()), G = TileOf(Goal);
			if (GM->Walk(S) && GM->Walk(G)) { TArray<int32> Prev; Prev.Init(-1, N * N); TArray<int32> Q; const int32 Si = S.Y * N + S.X, Gi = G.Y * N + G.X; Q.Add(Si); Prev[Si] = Si; int32 Hq = 0;
				while (Hq < Q.Num()) { const int32 C = Q[Hq++]; if (C == Gi) break; const int32 X = C % N, Y = C / N; const int32 Dx[4] = { 1, -1, 0, 0 }, Dy[4] = { 0, 0, 1, -1 };
					for (int32 k = 0; k < 4; k++) { const int32 Nx = X + Dx[k], Ny = Y + Dy[k]; if (Nx < 0 || Ny < 0 || Nx >= N || Ny >= N) continue; const int32 Ni = Ny * N + Nx; if (Prev[Ni] >= 0 || !GM->Walk(FIntPoint(Nx, Ny))) continue; Prev[Ni] = C; Q.Add(Ni); } }
                const int32 MzIndice = GolaPassoGriglia(Prev.GetData(), Prev.Num(), Si, Gi);
                if (MzIndice >= 0)
                {
                    Wp = FVector((MzIndice % N - N / 2) * GM->Tile, (MzIndice / N - N / 2) * GM->Tile, GetActorLocation().Z);
                    PathInfo += TEXT(" → griglia");
                }
            }
        }
	const FVector Steer = (Dist < 300.f ? Goal : Wp) - GetActorLocation();
	PC->SetControlRotation(FRotator(-12.f, Steer.Rotation().Yaw, 0.f));
	bool bQaMovimentoRichiesto = false;
	if (Foe && BD < 230.f && !(bHasFloorKey && !GM->KeyDrop.IsValid() && Goal != Foe->GetActorLocation())) { if (AttackCd <= 0.f && FMath::Fmod(PartitaT, 0.3f) < 0.15f) Inj(IA_Attack, FVector(1, 0, 0)); if (Foe->GetWindup() > 0.f && Foe->GetWindup() < 0.25f && Stamina > 30.f) Inj(IA_Roll, FVector(1, 0, 0)); }   // a impulsi: tenuto premuto sempre diventava un unico colpo caricato e poi più nulla
	else if (Dist > 120.f) { bQaMovimentoRichiesto = true; Inj(IA_Move, FVector(0, 1, 0)); }
	if (bMzInterazione && Dist < 260.f && FMath::Fmod(PartitaT, 0.8f) < 0.12f) { Inj(IA_Interact, FVector(1, 0, 0)); }   /* a impulsi: la porta si apre col primo E e si scende col secondo */
	// blocco: voglio muovermi ma resto fermo per 4 secondi
	NoteT -= Dt;
	/* Misura la distanza dal punto in cui è iniziata l'attesa, anche ad alti FPS. */
    if (bQaMovimentoRichiesto && Dist > 200.f && FVector::Dist2D(LastPos, GetActorLocation()) < 15.f)
    {
        StuckT += Dt;
        if (StuckT > 4.f)
        {
            StuckN++;
            Note(FString::Printf(TEXT("BLOCCATO a (%.0f,%.0f,%.0f) verso (%.0f,%.0f) — %s [%s]"), GetActorLocation().X, GetActorLocation().Y, GetActorLocation().Z, Goal.X, Goal.Y, GM->KeyDrop.IsValid() ? TEXT("chiave") : bHasFloorKey ? TEXT("scale") : TEXT("nemico"), *PathInfo));
            // Un solo sondaggio diagnostico per blocco, anche davanti a un nemico.
            // La guida effettiva puo' essere diversa dalla meta e da Wp.
            FHitResult MzUrto;
            {
                const UCapsuleComponent* QaCap = GetCapsuleComponent();
                const FVector QaQui = QaCap->GetComponentLocation();
                const FVector QaPasso = Dist < 300.f ? Goal : Wp;
                const double QaLungo = Steer.Size2D();
                const double QaSonda = FMath::Min(120., QaLungo);
                const ECollisionChannel QaCanale = QaCap->GetCollisionObjectType();
                const bool bQaDirezione = QaSonda > KINDA_SMALL_NUMBER && !Steer.ContainsNaN();
                FCollisionQueryParams QaFiltro;
                QaFiltro.AddIgnoredActor(this);
                const bool bQaHit = bQaDirezione && GetWorld()->SweepSingleByChannel(
                    MzUrto, QaQui, QaQui + Steer.GetSafeNormal2D() * QaSonda, QaCap->GetComponentQuat(),
                    QaCanale, FCollisionShape::MakeCapsule(QaCap->GetScaledCapsuleRadius(), QaCap->GetScaledCapsuleHalfHeight()),
                    QaFiltro, FCollisionResponseParams(QaCap->GetCollisionResponseToChannels()));
                const AActor* QaAttore = bQaHit ? MzUrto.GetActor() : nullptr;
                const UPrimitiveComponent* QaParte = bQaHit ? MzUrto.GetComponent() : nullptr;
                const UObject* QaMesh = nullptr;
                if (const UStaticMeshComponent* QaStatica = Cast<UStaticMeshComponent>(QaParte))
                    QaMesh = QaStatica->GetStaticMesh();
                else if (const USkeletalMeshComponent* QaCorpo = Cast<USkeletalMeshComponent>(QaParte))
                    QaMesh = QaCorpo->GetSkeletalMeshAsset();
                // Se e' stata colpita la capsula, distingui il modello del personaggio dalla superficie.
                const ACharacter* QaPersona = Cast<ACharacter>(QaAttore);
                const USkeletalMesh* QaModello = QaPersona && QaPersona->GetMesh() ? QaPersona->GetMesh()->GetSkeletalMeshAsset() : nullptr;
                auto QaCasella = [GM](const FVector& QaPunto) -> FString
                {
                    if (GM->CurrentFloor <= 0 || GM->InInterior() || GM->Tile <= 0.f || GM->MapN <= 0 ||
                        GM->Map.Num() != GM->MapN * GM->MapN || QaPunto.ContainsNaN()) return TEXT("nd");
                    const FIntPoint QaCella(int32(FMath::RoundToInt(QaPunto.X / GM->Tile)) + GM->MapN / 2,
                                            int32(FMath::RoundToInt(QaPunto.Y / GM->Tile)) + GM->MapN / 2);
                    return FString::Printf(TEXT("%d,%d,%d"), QaCella.X, QaCella.Y, int32(GM->Walk(QaCella)));
                };
                const TCHAR* QaEsito = !bQaDirezione ? TEXT("senza_direzione") : !bQaHit ? TEXT("nessuno") :
                    MzUrto.bStartPenetrating ? TEXT("sovrapposizione") : TEXT("bloccante");
                const TCHAR* QaGuida = Dist < 300.f ? TEXT("meta") : MzAggiroScale.IsEmpty() ? TEXT("wp") : TEXT("deviazione");
                UE_LOG(LogTemp, Display, TEXT("[INCAGLIO] id=%d t=%.1f piano=%d esito=%s canale=%d sonda_cm=%.2f urto_cm=%.2f ")
                    TEXT("guida=%s passo=(%.1f,%.1f) passo_cm=%.2f meta_cm=%.2f celle=%s/%s/%s nav=[%s] aggiorna_s=%.2f ")
                    TEXT("attore=%s uid=%u componente=%s item=%d mesh=%s modello=%s normale_z=%.2f"),
                    StuckN, PartitaT, GM->CurrentFloor, QaEsito, int32(QaCanale), QaSonda, bQaHit ? MzUrto.Distance : -1.f,
                    QaGuida, QaPasso.X, QaPasso.Y, QaLungo, Dist, *QaCasella(QaQui), *QaCasella(QaPasso), *QaCasella(Goal),
                    *PathInfo, PathT, *GetNameSafe(QaAttore), QaAttore ? uint32(QaAttore->GetUniqueID()) : 0u,
                    *GetNameSafe(QaParte), bQaHit ? MzUrto.Item : INDEX_NONE, *GetPathNameSafe(QaMesh),
                    *GetPathNameSafe(QaModello), bQaHit ? MzUrto.ImpactNormal.Z : 0.);
            }
            StuckT = 0.f;
            if (Foe && !GM->KeyDrop.IsValid() && !bHasFloorKey) Skip.Add(Foe, PartitaT + 30.f);
            MzAggiroScale.Reset();
            PathT = 0.f;
            if (!bMzVersoScale) Inj(IA_Roll, FVector(1, 0, 0));
            else if (GetCharacterMovement()->IsMovingOnGround())
            {
                const FVector MzPartenza = GetActorLocation();
                const FVector MzAvanti = Steer.GetSafeNormal2D();
                const FVector MzDestra = FVector::CrossProduct(FVector::UpVector, MzAvanti);
                const float MzAltezza = GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
                const FCollisionShape MzCapsula = FCollisionShape::MakeCapsule(GetCapsuleComponent()->GetScaledCapsuleRadius(), MzAltezza);
                FCollisionQueryParams MzFiltro;
                MzFiltro.AddIgnoredActor(this);
                // Walk indica solo che la casella appartiene al percorso. Controlla
                // anche appoggio, pendenza e ingombro reale ogni 40 cm.
                auto MzTratto = [&](FVector& MzDa, const FVector& MzDelta) -> bool
                {
                    const int32 MzN = FMath::Max(1, FMath::CeilToInt(float(MzDelta.Size2D() / 40.)));
                    const FVector MzPasso = MzDelta / double(MzN);
                    const double MzGradino = GetCharacterMovement()->MaxStepHeight;
                    const FVector MzSonda = FVector::UpVector * (MzGradino + 5.);
                    for (int32 MzI = 0; MzI < MzN; ++MzI)
                    {
                        const FVector MzPiede = MzDa + MzPasso - FVector::UpVector * MzAltezza;
                        FHitResult MzSuolo;
                        if (!GM->IsWalkableWorld(MzPiede) ||
                            !GetWorld()->LineTraceSingleByChannel(MzSuolo, MzPiede + MzSonda, MzPiede - MzSonda, ECC_Pawn, MzFiltro) ||
                            !GetCharacterMovement()->IsWalkable(MzSuolo)) return false;
                        const FVector MzA = MzSuolo.ImpactPoint + FVector::UpVector * (MzAltezza + 2.);
                        if (FMath::Abs(MzA.Z - MzDa.Z) > MzGradino ||
                            GetWorld()->SweepTestByChannel(MzDa, MzA, FQuat::Identity, ECC_Pawn, MzCapsula, MzFiltro)) return false;
                        MzDa = MzA;
                    }
                    return true;
                };
                // Prova entrambi i lati, anche dopo un passo indietro. Nessun
                // movimento diretto dell'attore. Si segue la pila con IA_Move.
                const double MzOltre = FMath::Min(260., Steer.Size2D());
                for (double MzArretra : {0., 100.})
                {
                    if (!MzAggiroScale.IsEmpty() || MzOltre < 80.) break;
                    FVector MzBase = MzPartenza;
                    if (MzArretra > 0. && !MzTratto(MzBase, -MzAvanti * MzArretra)) continue;
                    for (double MzScarto : {100., -100., 180., -180., 260., -260.})
                    {
                        FVector MzFianco = MzBase;
                        if (!MzTratto(MzFianco, MzDestra * MzScarto)) continue;
                        FVector MzUscita = MzFianco;
                        if (!MzTratto(MzUscita, MzAvanti * (MzArretra + MzOltre))) continue;
                        MzAggiroScale.Add(MzUscita);
                        MzAggiroScale.Add(MzFianco);
                        if (MzArretra > 0.) MzAggiroScale.Add(MzBase);
                        MzPianoScale = GM->CurrentFloor;
                        MzMetaScale = Goal;
                        MzFineAggiro = PartitaT + 4.f;
                        break;
                    }
                }
                Note(FString::Printf(TEXT("scale: guida (%.0f,%.0f), davanti %s / %s, punti deviazione %d"),
                    Wp.X, Wp.Y, *GetNameSafe(MzUrto.GetActor()), *GetNameSafe(MzUrto.GetComponent()), MzAggiroScale.Num()));
            }
        }
    }
	else StuckT = 0.f;
	if (StuckT == 0.f) LastPos = GetActorLocation();
	if (NoteT <= 0.f) { NoteT = 15.f; Note(FString::Printf(TEXT("vita %.0f/%.0f, chiave %d, uccisi %d, nemico più vicino %s a %.0f m"), HP, MaxHP, bHasFloorKey ? 1 : 0, GM->Kills - Kills0, Foe ? *Foe->Def.Name : TEXT("-"), BD / 100.f)); }
}
