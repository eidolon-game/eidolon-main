#include "GolaGameMode.h"
#include "GolaCharacter.h"
#include "GolaNinna.h"
#include "GolaAnimInstance.h"
#include "Animation/AnimSequence.h"
#include "Animation/SkeletalMeshActor.h"
#include "Animation/Skeleton.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "CollisionShape.h"

float GolaTerrenoAltezza(float X, float Y);
bool GolaCasaLibera(const FVector& P, float Yaw, float Larg, float Prof, float Margine);
void GolaGroundRig(ASkeletalMeshActor* SA, float GroundZ);

namespace GolaYsmera
{
    static bool Prigioniera(const AGolaGameMode* GM)
    {
        return GM && GM->CurrentFloor == 0 && !GM->InInterior() && GM->FinFase == 0
            && GM->CityChaos >= 2 && GM->Flags.Contains(TEXT("regina_prigioniera"))
            && !GM->Flags.Contains(TEXT("ysmera_liberata"))
            && !GM->Flags.Contains(TEXT("morto_Regina Ysmera"));
    }

    // Il covo è sull'anello dei vicoli bassi. Lasciamo libera la porta e uno spazio
    // davanti alla grata per avvicinarsi anche quando cambiano le case del borgo.
    static bool Cortile(AGolaGameMode* GM, FVector& Centro)
    {
        const FVector* Porta = GM->CityDoors.Find(TEXT("covo"));
        if (!Porta) return false;
        for (int32 Riga = 0; Riga < 5; ++Riga)
        {
            for (float Lato : { 480.f, -480.f, 800.f, -800.f, 0.f, 1120.f, -1120.f })
            {
                if (Lato == 0.f && Riga < 2) continue;
                FVector Punto = *Porta + FVector(Lato, -470.f - Riga * 230.f, 0.f);
                const double Raggio = FVector::Dist2D(Punto, GM->GolaVoragine);
                if (Raggio < GM->GolaRaggio + 500.f || Raggio > GM->SogliaMura - 400.f) continue;
                if (!GolaCasaLibera(Punto - FVector(0, 100, 0), 0.f, 210.f, 380.f, 25.f)) continue;
                Punto.Z = GolaTerrenoAltezza(Punto.X, Punto.Y);
                const float Suolo = GolaTerrenoAltezza(Punto.X, Punto.Y - 200.f);
                if (FMath::Abs(Punto.Z - Suolo) > 40.f
                    || FMath::Abs(Punto.Z - GolaTerrenoAltezza(Punto.X - 80.f, Punto.Y)) > 22.f
                    || FMath::Abs(Punto.Z - GolaTerrenoAltezza(Punto.X + 80.f, Punto.Y)) > 22.f) continue;
                if (GM->GetWorld()->OverlapBlockingTestByChannel(Punto + FVector(0, -100, 135),
                    FQuat::Identity, ECC_Pawn, FCollisionShape::MakeBox(FVector(95, 180, 90)))) continue;
                Centro = Punto;
                return true;
            }
        }
        return false;
    }

    static void Cella(AGolaGameMode* GM, const FVector& Centro)
    {
        const FLinearColor Legno(0.20f, 0.12f, 0.065f);
        const FLinearColor Ferro(0.065f, 0.064f, 0.063f);
        // I montanti affondano nella pendenza. Solo grata e chiavistello si aprono.
        auto Montante = [&](float X, float Y, float Larg, float Prof, bool bGrata)
        {
            FVector Piede = Centro + FVector(X, Y, 0);
            Piede.Z = GolaTerrenoAltezza(Piede.X, Piede.Y) - 25.f;
            const double Altezza = Centro.Z + 215.f - Piede.Z;
            GM->Prop(GM->CubeMesh, Piede + FVector(0, 0, Altezza * 0.5),
                FVector(Larg, Prof, Altezza) / 100.f, bGrata ? Ferro : Legno, true, false,
                bGrata ? TEXT("YsmeraGrata") : TEXT("GolaNoTerreno"));
        };
        Montante(0, 75, 170, 10, false);
        for (float X : { -80.f, 80.f }) Montante(X, 0, 10, 150, false);
        GM->Prop(GM->CubeMesh, Centro + FVector(0, 0, 220), FVector(1.82, 1.74, 0.1), Legno, true);
        for (int32 X = -60; X <= 60; X += 30) Montante(X, -75, 4, 4, true);
        GM->Prop(GM->CubeMesh, Centro + FVector(0, -80, 95), FVector(1.58, 0.06, 0.09),
            Ferro, true, false, TEXT("YsmeraGrata"));
        GM->Prop(GM->CubeMesh, Centro + FVector(66, -86, 95), FVector(0.33, 0.07, 0.15),
            FLinearColor(0.63f, 0.36f, 0.08f), false, false, TEXT("YsmeraGrata"));
    }

    static void Parole(AGolaGameMode* GM, const FString& Battuta)
    {
        GM->CurDlg = FGolaDialogue();
        GM->CurDlg.Id = TEXT("ysmera");
        GM->DlgNpc.Empty();
        FGolaNode& Nodo = GM->CurDlg.Nodes.AddDefaulted_GetRef();
        Nodo.Speaker = TEXT("Regina Ysmera");
        Nodo.Line = Battuta;
        FGolaChoice& Chiudi = Nodo.Choices.AddDefaulted_GetRef();
        Chiudi.Text = TEXT("Chiudi");
        Chiudi.Next = -1;
        GM->DlgNode = 0;
    }
}

void GolaYsmeraCrea(AGolaGameMode* GM)
{
    if (!GolaYsmera::Prigioniera(GM) || !GM->GetWorld() || !GM->CubeMesh) return;
    for (const FInteractable& It : GM->Interactables)
        if (It.Kind.StartsWith(TEXT("ysmera:")) && IsValid(It.Actor)) return;

    FVector Centro;
    if (!GolaYsmera::Cortile(GM, Centro))
    {
        UE_LOG(LogTemp, Warning, TEXT("[Ysmera] Nessun cortile libero accanto al covo"));
        return;
    }
    USkeletalMesh* Corpo = LoadObject<USkeletalMesh>(nullptr,
        TEXT("/Game/LaGola/NPC/Umani/SK_Umano_02_DonnaAdulta.SK_Umano_02_DonnaAdulta"), nullptr, LOAD_NoWarn | LOAD_Quiet);
    if (!Corpo) Corpo = LoadObject<USkeletalMesh>(nullptr,
        TEXT("/Game/LaGola/NPC/Umani/SK_Umano_04_DonnaAnziana.SK_Umano_04_DonnaAnziana"));
    if (!Corpo) return;
    ASkeletalMeshActor* Regina = GM->GetWorld()->SpawnActor<ASkeletalMeshActor>(Centro, FRotator(0, 180, 0));
    if (!Regina) return;
    Regina->Tags.Add(TEXT("GolaNoTerreno"));
    GM->FloorActors.Add(Regina);
    USkeletalMeshComponent* Figura = Regina->GetSkeletalMeshComponent();
    Figura->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Figura->SetSkeletalMesh(Corpo);
    if (USkeleton* Scheletro = Corpo->GetSkeleton())
        for (int32 Osso = 0; Osso < Scheletro->GetReferenceSkeleton().GetNum(); ++Osso)
            Scheletro->SetBoneTranslationRetargetingMode(Osso, EBoneTranslationRetargetingMode::Skeleton);
    Figura->SetAnimationMode(EAnimationMode::AnimationBlueprint);
    Figura->SetAnimInstanceClass(UGolaAnimInstance::StaticClass());
    Figura->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
    GolaGroundRig(Regina, Centro.Z);
    if (UAnimSequence* Attesa = LoadObject<UAnimSequence>(nullptr,
        TEXT("/Game/LaGola/NPC/Umani/Anim2/A_Umano_CivIdle.A_Umano_CivIdle"), nullptr, LOAD_NoWarn | LOAD_Quiet))
    {
#if WITH_EDITOR
        Attesa->WaitOnExistingCompression(true);
        if (Attesa->IsCompressedDataValid())
#endif
        {
            if (!Attesa->IsRooted()) Attesa->AddToRoot();
            GolaAnimGioca(Figura, Attesa, true, 0.f);
        }
    }
    GolaYsmera::Cella(GM, Centro);
    GM->Interactables.Add({ Regina, TEXT("ysmera:parla"), TEXT("Parla con Ysmera") });
    GM->Msg(TEXT("Nei Bassifondi tengono la regina Ysmera in una cella accanto al Covo dei Ladri."));
}

bool GolaYsmeraUsa(AGolaGameMode* GM, const FString& K, AGolaCharacter* P)
{
    if (K != TEXT("ysmera:parla") && K != TEXT("ysmera:libera")) return false;
    if (!GolaYsmera::Prigioniera(GM) || !IsValid(P) || P->HP <= 0.f || GM->bInPrison || GM->InDialogue()) return true;
    FInteractable* Incontro = GM->FocusInteractable(P);
    if (!Incontro || Incontro->Kind != K || !IsValid(Incontro->Actor)) return true;
    const FVector Distanza = P->GetActorLocation() - Incontro->Actor->GetActorLocation();
    if (Distanza.Y > -65.f || FMath::Abs(Distanza.X) > 170.f)
    {
        GM->Msg(TEXT("Avvicinati alla grata sul davanti della cella."));
        return true;
    }

    // Il primo scambio cambia solo il comando locale. Si può andare via senza aprire.
    if (K == TEXT("ysmera:parla"))
    {
        Incontro->Kind = TEXT("ysmera:libera");
        Incontro->Label = TEXT("Apri il chiavistello e libera Ysmera");
        GolaYsmera::Parole(GM, TEXT("Quando hanno preso il palazzo, il Re dei Banditi mi ha fatta portare qui. ")
            TEXT("Vedi quel chiavistello? Da qui non ci arrivo. Apri, ti prego."));
        return true;
    }

    GM->Flags.Add(TEXT("ysmera_liberata"));
    GM->Flags.Remove(TEXT("regina_prigioniera"));
    const bool bConosceva = GM->Flags.Contains(TEXT("verso_6"));
    GolaIndizioDialogo(GM, TEXT("ysmera_liberata"), P);
    GM->SaveGame(TEXT("Ysmera libera"));

    for (AActor* Parte : GM->FloorActors)
    {
        if (!IsValid(Parte) || !Parte->ActorHasTag(TEXT("YsmeraGrata"))) continue;
        Parte->SetActorEnableCollision(false);
        Parte->SetActorHiddenInGame(true);
    }
    GM->Interactables.RemoveAll([](const FInteractable& It) { return It.Kind == TEXT("ysmera:libera"); });
    GM->FocusActor.Reset();
    FString Risposta = TEXT("Grazie. Per la prima volta da quella notte posso scegliere dove andare.");
    if (!bConosceva && GM->Flags.Contains(TEXT("verso_6")))
        Risposta = FString(TEXT("Mia madre me la cantava così. ")) + GolaVerso(6)
            + TEXT(" Il settimo non lo canta nessuno da mille anni.");
    GolaYsmera::Parole(GM, Risposta);
    return true;
}
