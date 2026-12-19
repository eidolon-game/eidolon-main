#include "GolaCharacter.h"
#if !UE_BUILD_SHIPPING
#include "GolaAtelier.h"
#include "GolaSave.h"
#include "GolaGameMode.h"
#include "Animation/MorphTarget.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Kismet/GameplayStatics.h"
#include "UnrealClient.h"

void GolaPgPezziDi(AGolaCharacter*, TArray<USkeletalMeshComponent*>&);
bool GolaPgAttivo();
bool GolaPgInPreparazione(AGolaCharacter*);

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
