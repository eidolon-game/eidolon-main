// Fotogrammi del passo 83. Il collaudo guida il personaggio, qui si osserva soltanto.
#include "GolaGameMode.h"

#if !UE_BUILD_SHIPPING
#include "GolaFoe.h"
#include "Camera/CameraActor.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/Guid.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"

namespace GolaFotogrammiVarn
{
    static const TCHAR* const Nomi[] = {
        TEXT("Abel"), TEXT("Soglia"), TEXT("Risveglio"), TEXT("Varn"),
        TEXT("Mano"), TEXT("Bocca"), TEXT("AbelSpalla"), TEXT("Presa"),
        TEXT("Costola"), TEXT("Salita"), TEXT("Occhio"), TEXT("Caduta"),
        TEXT("Nerys"), TEXT("Camera"), TEXT("Cuore"), TEXT("Ritorno"), TEXT("Epilogo")
    };

    struct FSerie
    {
        TWeakObjectPtr<AGolaGameMode> Regole;
        FString Id;
        uint32 Richieste = 0;
        int32 UltimaFase = 0;
        int32 UltimoPasso = -1;
        double InizioPasso = 0.;
    };

    static int32 Scegli(AGolaGameMode* GM, double Trascorso)
    {
        switch (GM->FinFase)
        {
        case 1:
            if (GM->FinT >= .68f && GM->FinPasso == 0 && GM->FinAbel.IsValid()) return 0;
            break;
        case 2:
            if (GM->FinT >= .65f && GM->FinServi.Num() > 0) return 1;
            break;
        case 3:
            if (GM->FinPasso == 8)
                return Trascorso >= .36 && GM->InDialogue() && GM->CurDlg.Id == TEXT("fin_nerys_mappa") ? 12 : -1;
            if (GM->QteOk == 7 && GM->QteN == 7)
                return GM->FinT - GM->FinCadeT >= 1.72f ? 11 : -1;
            if (GM->QteKind >= 0 && GM->QteOk >= 0 && GM->QteOk < 7)
                return GM->QteT > 0.f && GM->QteMax - GM->QteT >= .40f ? 4 + GM->QteOk : -1;
            if (GM->QteOk == 0 && GM->FinT >= 3.f && GM->FinT < 8.5f)
                return GM->FinT < 7.6f ? 2 : 3;
            break;
        case 4:
            if (GM->FinPasso == 0 && GM->FinT >= .78f && GM->FinSquarci <= 1) return 13;
            if (GM->FinPasso == 1 && GM->FinT >= .62f) return 14;
            if (GM->FinPasso == 2 && Trascorso >= .36 && GM->FinAbel.IsValid() && !GM->FinAbel->bDead) return 15;
            break;
        case 5:
            if (GM->InDialogue() && GM->CurDlg.Id == TEXT("fin_epilogo")) return 16;
            break;
        default: break;
        }
        return -1;
    }
}
#endif

void GolaFotoVarn(AGolaGameMode* GM)
{
#if !UE_BUILD_SHIPPING
    static const bool bAbilitata =
        FParse::Param(FCommandLine::Get(), TEXT("collaudo")) &&
        FParse::Param(FCommandLine::Get(), TEXT("fotovarn"));
    if (!bAbilitata || !IsValid(GM) || !GM->GetWorld()) return;
    static GolaFotogrammiVarn::FSerie Serie;
    const double Ora = GM->GetWorld()->GetRealTimeSeconds();
    if (Serie.Regole.Get() != GM || (GM->FinFase == 1 && Serie.UltimaFase != 1))
    {
        if (GM->FinFase != 1) return;
        Serie = GolaFotogrammiVarn::FSerie{};
        Serie.Regole = GM;
        Serie.Id = FGuid::NewGuid().ToString(EGuidFormats::Digits);
        UE_LOG(LogTemp, Display, TEXT("[FOTOVARN] inizio=%s passo=83 assistito=1"), *Serie.Id);
    }
    if (Serie.UltimaFase != GM->FinFase || Serie.UltimoPasso != GM->FinPasso)
    {
        Serie.InizioPasso = Ora;
        Serie.UltimaFase = GM->FinFase;
        Serie.UltimoPasso = GM->FinPasso;
    }
    const int32 Indice = GolaFotogrammiVarn::Scegli(GM, Ora - Serie.InizioPasso);
    if (Indice < 0 || (Serie.Richieste & (1u << Indice)) || FScreenshotRequest::IsScreenshotRequested()) return;
    const FString Cartella = FPaths::ProjectSavedDir() / TEXT("Foto");
    const FString File = FString::Printf(TEXT("varn_%s_%02d_%s.png"), *Serie.Id, Indice, GolaFotogrammiVarn::Nomi[Indice]);
    Serie.Richieste |= 1u << Indice;
    IFileManager& Archivio = IFileManager::Get();
    if ((!Archivio.DirectoryExists(*Cartella) && !Archivio.MakeDirectory(*Cartella, true)) ||
        Archivio.FileExists(*(Cartella / File)))
    {
        UE_LOG(LogTemp, Error, TEXT("[FOTOVARN] destinazione non disponibile %s"), *File);
        return;
    }
    APlayerController* PC = UGameplayStatics::GetPlayerController(GM, 0);
    AActor* Vista = PC ? PC->GetViewTarget() : nullptr;
    const bool bRegia = IsValid(Vista) && Vista->IsA<ACameraActor>();
    int32 Pezzi = 0;
    for (const TWeakObjectPtr<AActor>& Parte : GM->FinGigante)
        if (Parte.IsValid()) ++Pezzi;
    FScreenshotRequest::RequestScreenshot(Cartella / File, true, false);
    UE_LOG(LogTemp, Display, TEXT("[FOTOVARN] richiesta=%s fase=%d passo=%d t=%.3f qte=%d regia=%d pezzi=%d vene=%d mappa=%d"),
        *File, GM->FinFase, GM->FinPasso, GM->FinT, GM->QteOk, bRegia ? 1 : 0, Pezzi, GM->FinSquarci,
        GM->Flags.Contains(TEXT("nerys_mappa")) ? 1 : 0);
#endif
}
