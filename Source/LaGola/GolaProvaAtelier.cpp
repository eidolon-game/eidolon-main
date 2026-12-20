#include "GolaCharacter.h"
#if !UE_BUILD_SHIPPING
#include "GolaAtelier.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/PlayerController.h"
#include "Engine/World.h"
#include "GolaSave.h"
#include "GolaGameMode.h"
#include "Animation/MorphTarget.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Components/StaticMeshComponent.h"
#include "Kismet/GameplayStatics.h"
#include "UnrealClient.h"

void GolaPgPezziDi(AGolaCharacter*, TArray<USkeletalMeshComponent*>&);
bool GolaPgAttivo();
bool GolaPgInPreparazione(AGolaCharacter*);

// Fotografa le prese di lato, dopo che i componenti hanno seguito le ossa.
// La camera di gioco resta immutata. Ripristina la vista prima di cambiare arma.
struct FGolaVistaPresaAtelier
{
    TWeakObjectPtr<ACameraActor> Camera;
    TWeakObjectPtr<AActor> Ritorno;

    bool Apri(AGolaCharacter* P, int32 Indice, bool bCoppia, bool bScudo)
    {
        APlayerController* PC = Cast<APlayerController>(P->GetController());
        if (!PC || !P->GetWorld()) return false;
        const FVector Destra = P->WeaponMesh->GetComponentLocation();
        const FVector Sinistra = P->ShieldMesh->GetComponentLocation();
        const FVector Mira = bCoppia ? (Destra + Sinistra) * .5 : (bScudo ? Sinistra : Destra);
        const bool bCorta = Indice == 7 || Indice == 8 || Indice == 18;
        const double Distanza = bCorta ? (bCoppia ? 152. : 120.) : (bScudo ? 170. : 235.);
        const FVector Lato = P->GetActorRightVector() * (bScudo ? -1. : 1.);
        const FVector Direzione = (Lato + P->GetActorForwardVector() * (bCoppia ? 1.65 : .55)
            + FVector::UpVector * .24).GetSafeNormal();
        const FVector Punto = Mira + Direzione * Distanza;
        FActorSpawnParameters Opzioni;
        Opzioni.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        ACameraActor* Vista = P->GetWorld()->SpawnActor<ACameraActor>(Punto, (Mira - Punto).Rotation(), Opzioni);
        if (!Vista) return false;
        Camera = Vista;
        Ritorno = PC->GetViewTarget();
        Vista->GetCameraComponent()->bConstrainAspectRatio = false;
        Vista->GetCameraComponent()->SetFieldOfView(65.f);
        PC->SetViewTarget(Vista);
        UE_LOG(LogTemp, Log, TEXT("[VISTA_PRESE] %02d distanza=%.0f cm coppia=%d scudo=%d"), Indice, Distanza, bCoppia, bScudo);
        return true;
    }

    bool Attiva(AGolaCharacter* P) const
    {
        APlayerController* PC = Cast<APlayerController>(P->GetController());
        return Camera.IsValid() && PC && PC->GetViewTarget() == Camera.Get();
    }

    void Chiudi(AGolaCharacter* P)
    {
        if (Attiva(P))
        {
            APlayerController* PC = CastChecked<APlayerController>(P->GetController());
            PC->SetViewTarget(Ritorno.IsValid() ? Ritorno.Get() : static_cast<AActor*>(P));
        }
        if (Camera.IsValid()) Camera->Destroy();
        Camera.Reset();
        Ritorno.Reset();
    }
};

// Dopo aver chiuso il creatore, far passare il normale Tick del personaggio
// tra selezione, controllo e foto. Si usa solo uno slot aggiunto in fondo.
static bool GolaProvaPreseAtelier(AGolaCharacter* P, int32& Errori)
{
    struct FCasoPresa { const TCHAR* Nome; const TCHAR* Modello; uint8 Richiesta; uint8 Mano; bool Coppia; };
    static const FCasoPresa Casi[] = {
        {TEXT("Lama del Discensore"), TEXT("SM_valdris_recruit_sword"), 0, 0, false},
        {TEXT("Lama di Brace"), TEXT("SM_W_Lama_di_Brace"), 1, 1, false},
        {TEXT("Lama Sacrata"), TEXT("SM_W_Lama_del_Sale"), 2, 2, false},
        {TEXT("Spadone di Cava"), TEXT("SM_W_Giudizio_delle_Bestie"), 1, 0, false},
        {TEXT("Accetta del Boscaiolo"), TEXT("SM_AsciaCenere"), 2, 0, false},
        {TEXT("Mazza dell'Ossario"), TEXT("SM_W_Mazza_di_Ferro"), 1, 1, false},
        {TEXT("Lancia del Guado"), TEXT("SM_LanciaCenere"), 1, 0, false},
        {TEXT("Pugnali del Vicolo"), TEXT("SM_PugnaleCenere"), 0, 0, true},
        {TEXT("Pugnali del Vicolo"), TEXT("SM_PugnaleCenere"), 2, 2, false},
        {TEXT("Arco di Frassino"), TEXT("SM_W_Arco_Corto"), 2, 0, false},
        {TEXT("Balestra della Vigilanza"), TEXT("SM_BalestraCenere"), 0, 0, false},
        {TEXT("Bastone dell'Erborista"), TEXT("SM_BastoneCenere"), 1, 0, false},
        {TEXT("Pistola del Ponte"), TEXT("SM_W_Rosa_di_Fata"), 0, 0, false},
        {TEXT("Archibugio del Bastione"), TEXT("SM_W_Archibugio_Runico"), 0, 0, false},
        {TEXT("Gemelle del Vicolo"), TEXT("SM_W_Rosa_di_Fata"), 1, 0, true},
        {TEXT("Gemelle del Vicolo"), TEXT("SM_W_Rosa_di_Fata"), 3, 3, false},
        {TEXT("Lama Lunga del Pellegrino"), TEXT("SM_W_Spada_dei_Nomi"), 1, 1, false},
        {TEXT("Spada Corta del Guardiano"), TEXT("SM_W_Spada_Corta"), 0, 0, false},
        {TEXT("Lame Gemelle"), TEXT("SM_LamaGemellaCenere"), 2, 0, true},
        {TEXT("Lama del Discensore"), TEXT("SM_valdris_recruit_sword"), 1, 1, false}
    };
    static int32 Caso = -1;
    constexpr int32 Numero = UE_ARRAY_COUNT(Casi);
    if (Caso >= Numero) return false;
    static const int32 Prima = P->ArmaSel, Slot = P->Armi.Num(), Colpi = P->Ammo, Capienza = P->MaxAmmo;
    static const uint8 ManoPrima = P->ManoSx;
    static bool bScattata = false;
    static bool bInquadrata = false;
    static FGolaVistaPresaAtelier Dettaglio;
    if (bInquadrata)
    {
        bInquadrata = false;
        if (!Dettaglio.Attiva(P))
        {
            ++Errori;
            UE_LOG(LogTemp, Error, TEXT("[VISTA_PRESE] %02d camera assente"), Caso);
        }
        else
        {
            const FString NomeFoto = FString::Printf(TEXT("presa_%02d.png"), Caso);
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Foto") / NomeFoto, false, false);
            bScattata = true;
            return true;
        }
        bScattata = true;
    }
    if (Caso < 0)
    {
        P->Armi.AddDefaulted();
    }
    else if (!bScattata)
    {
        const FCasoPresa& Riga = Casi[Caso];
        const UStaticMeshComponent* Dx = P->WeaponMesh;
        const UStaticMeshComponent* Sx = P->ShieldMesh;
        const bool bDx = Dx->IsVisible() && !Dx->bHiddenInGame;
        const bool bSx = Sx->IsVisible() && !Sx->bHiddenInGame;
        const bool bOk = P->ArmaSel == Slot && P->ManoSx == Riga.Mano
            && Dx->GetAttachParent() == P->GetMesh() && Sx->GetAttachParent() == P->GetMesh()
            && Dx->GetAttachSocketName() == FName(TEXT("hand_r")) && Sx->GetAttachSocketName() == FName(TEXT("hand_l"))
            && P->GetMesh()->DoesSocketExist(Dx->GetAttachSocketName())
            && P->GetMesh()->DoesSocketExist(Sx->GetAttachSocketName())
            && GetNameSafe(Dx->GetStaticMesh()) == Riga.Modello && bDx == (Riga.Mano != 3)
            && bSx == (Riga.Coppia || Riga.Mano == 1)
            && (!Riga.Coppia || Sx->GetStaticMesh() == Dx->GetStaticMesh())
            && (Riga.Mano != 1 || GetNameSafe(Sx->GetStaticMesh()) == TEXT("SM_W_Scudo"));
        if (!bOk) ++Errori;
        UE_LOG(LogTemp, Log, TEXT("[QA_PRESE] %02d %s dx=%s/%d sx=%s/%d mano=%d %s"), Caso, Riga.Nome,
            *GetNameSafe(Dx->GetStaticMesh()), bDx, *GetNameSafe(Sx->GetStaticMesh()), bSx, P->ManoSx, bOk ? TEXT("OK") : TEXT("KO"));
        if (FParse::Param(FCommandLine::Get(), TEXT("fotoprese")))
        {
            bInquadrata = Dettaglio.Apri(P, Caso, Riga.Coppia, Riga.Mano == 1);
            if (bInquadrata) return true;
            ++Errori;
            UE_LOG(LogTemp, Error, TEXT("[VISTA_PRESE] %02d creazione fallita"), Caso);
        }
    }
    Dettaglio.Chiudi(P);
    bScattata = false;
    ++Caso;
    if (Caso == Numero || !P->Armi.IsValidIndex(Slot))
    {
        if (P->Armi.IsValidIndex(Slot)) P->Armi.RemoveAt(Slot);
        else ++Errori;
        Caso = Numero;
        P->ArmaSel = Prima;
        P->ManoSx = ManoPrima;
        P->MaxAmmo = Capienza;
        P->Ammo = Colpi;
        return true;
    }
    P->Armi[Slot] = FGolaGear::Nuova(Casi[Caso].Nome, true);
    P->ArmaSel = Slot;
    P->ManoSx = Casi[Caso].Richiesta;
    return true;
}

// Solo -provaatelier. Il test serializza in memoria e non apre lo slot del giocatore.
void GolaProvaAtelier(AGolaCharacter* P, float Dt)
{
    static int32 Passo = -1, Errori = 0;
    static float Attesa = 2.f;
    static bool bFoto = false;
    static const EGolaSpecie Origini[] = { EGolaSpecie::Umano, EGolaSpecie::Elfo, EGolaSpecie::ElfoScuro,
        EGolaSpecie::Orco, EGolaSpecie::Nano, EGolaSpecie::Demone };
    if (Passo > 32 || FScreenshotRequest::IsScreenshotRequested()) return;
    Attesa -= Dt;
    if (Attesa > 0) return;
    if (Passo < 0)
    {
        if (!P->bCreatorOpen) P->OpenCreator(false);
        Passo = 0;
        Attesa = 1.f;
        return;
    }
    if (bFoto)
    {
        // Solo i ritratti. Lascia disegnare almeno un frame dopo la compilazione.
        static double InizioShader = -1.;
        if (Passo < 30 && GolaPgInPreparazione(P))
        {
            const double Ora = FPlatformTime::Seconds();
            if (InizioShader < 0.) InizioShader = Ora;
            if (Ora - InizioShader < 120.) { Attesa = .15f; return; }
            UE_LOG(LogTemp, Error, TEXT("[PROVA_ATELIER] materiali ancora in compilazione al profilo %d"), Passo);
            ++Errori;
            InizioShader = -1.;
        }
        else if (InizioShader >= 0.)
        {
            UE_LOG(LogTemp, Log, TEXT("[PROVA_ATELIER] profilo=%d attesa materiali %.2f s"), Passo, FPlatformTime::Seconds() - InizioShader);
            InizioShader = -1.;
            Attesa = .35f;
            return;
        }
        if (Passo == 30 || Passo == 31)
        {
            const AGolaGameMode* Mondo = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(P));
            const int32 Piano = Mondo ? Mondo->CurrentFloor : -1;
            const bool bArrivato = Piano == Passo - 30 && !P->bCreatorOpen && GolaAtelier::Attivo(P->Look);
            if (!bArrivato) ++Errori;
            UE_LOG(LogTemp, Log, TEXT("[PROVA_ATELIER] arrivo=%s piano=%d %s"),
                Passo == 30 ? TEXT("Soglia") : TEXT("Cripte"), Piano, bArrivato ? TEXT("OK") : TEXT("KO"));
        }
        const FString Nome = FString::Printf(TEXT("atelier_%02d.png"), Passo);
        FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Foto") / Nome, false, false);
        bFoto = false;
        ++Passo;
        Attesa = 0.45f;
        return;
    }
    if (Passo == 31)
    {
        if (AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(P)))
        {
            GM->CloseMenu();
            if (FParse::Param(FCommandLine::Get(), TEXT("provaprese")) && GolaProvaPreseAtelier(P, Errori))
            {
                Attesa = .5f;
                return;
            }
            GM->EnterFloor(1);
            Attesa = 5.f;
            bFoto = true;
            return;
        }
        ++Errori;
        ++Passo;
    }
    if (Passo == 32)
    {
        UE_LOG(LogTemp, Warning, TEXT("[PROVA_ATELIER] %s profili=30 errori=%d"), Errori ? TEXT("KO") : TEXT("PASS"), Errori);
        ++Passo;
        FPlatformMisc::RequestExit(false);
        return;
    }
    if (Passo == 30)
    {
        P->CloseCreator(true);
        if (!GolaAtelier::Attivo(P->Look) || P->bCreatorOpen || !GolaPgAttivo()) ++Errori;
        Attesa = 3.f;
        bFoto = true;
        return;
    }
    P->Look.Specie = Origini[Passo / 5];
    GolaAtelier::Profilo(P->Look, Passo % 5);
    P->CreatorTab = Passo / 5;
    P->CreatorRow = 0;
    P->ApplyLook();
    TArray<USkeletalMeshComponent*> Parti;
    GolaPgPezziDi(P, Parti);
    bool bOk = P->bCreatorOpen && GolaPgAttivo() && Parti.Num() >= 2 && P->GearMesh;
    if (P->GearMesh) Parti.Add(P->GearMesh);
    const auto Pesi = GolaAtelier::Pesi(P->Look);
    int32 Attive = 0, PesiErrati = 0, MaterialiAssenti = 0;
    Parti.Add(P->GetMesh());
    int32 Forme = 0;
    for (USkeletalMeshComponent* Parte : Parti)
    {
        USkeletalMesh* Modello = Parte->GetSkeletalMeshAsset();
        if (!Modello || !Parte->IsVisible()) { bOk = false; continue; }
        for (int32 I = 0; I < Parte->GetNumMaterials(); ++I)
            if (!Parte->GetMaterial(I)) ++MaterialiAssenti;
        Forme += Modello->GetMorphTargets().Num();
        for (const UMorphTarget* Tratto : Modello->GetMorphTargets())
        {
            if (!Tratto) continue;
            const FName Nome = Tratto->GetFName();
            const float Atteso = GolaAtelier::PesoMorph(Nome, Pesi);
            if (!FMath::IsNearlyZero(Atteso)) ++Attive;
            if (!FMath::IsNearlyEqual(Parte->GetMorphTarget(Nome), Atteso, 0.001f)) ++PesiErrati;
        }
        if (Parte == P->GetMesh() && Modello->GetMorphTargets().Num() < 113) bOk = false;
    }
    UGolaSaveGame* Salva = NewObject<UGolaSaveGame>();
    Salva->Look = P->Look;
    TArray<uint8> Dati;
    const UGolaSaveGame* Letto = UGameplayStatics::SaveGameToMemory(Salva, Dati)
        ? Cast<UGolaSaveGame>(UGameplayStatics::LoadGameFromMemory(Dati)) : nullptr;
    const bool bSalvato = Letto && FGolaAppearance::StaticStruct()->CompareScriptStruct(&Salva->Look, &Letto->Look, 0);
    if (!bSalvato || !Attive || PesiErrati || MaterialiAssenti) bOk = false;
    if (!bOk) UE_LOG(LogTemp, Warning, TEXT("[CONTROLLO_PG] memoria=%d materialiAssenti=%d pesiErrati=%d"), bSalvato ? 1 : 0, MaterialiAssenti, PesiErrati);
    if (!bOk) ++Errori;
    UE_LOG(LogTemp, Warning, TEXT("[PROVA_ATELIER] %02d %s parti=%d forme=%d attive=%d"), Passo, bOk ? TEXT("OK") : TEXT("KO"), Parti.Num(), Forme, Attive);
    bFoto = (Passo % 5 == 0 || Passo == 27);
    Attesa = bFoto ? 2.8f : .32f;
    if (!bFoto) ++Passo;
}
#endif
