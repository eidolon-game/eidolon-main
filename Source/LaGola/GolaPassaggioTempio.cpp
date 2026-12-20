// Il Tempio resta caricato. Solo il normale comando di uscita dalla chiesa usa InteriorReturn.
#include "GolaGameMode.h"
#include "GolaCustodia.h"
#include "GolaNPC.h"
#include "GolaCharacter.h"
#include "Engine/StaticMeshActor.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"

extern void GolaCustodiaArredo(AGolaGameMode*, const FVector&);
extern bool GolaDepositaPosta(AGolaGameMode*, bool);
extern bool GolaCustodiaUsa(AGolaGameMode*, AGolaCharacter*, const FString&);

namespace GolaPassaggioTempio
{
    static const FVector Sala(205000., 0., 0.);
    static const FVector Chiesa(200000., 0., 0.);

    static AActor* Pietra(AGolaGameMode* GM, const FVector& Punto, const FVector& Misure, int32 Trama,
                          bool Solida = true)
    {
        const FLinearColor Tinta = Trama == 5 ? FLinearColor(.25f,.14f,.08f) : FLinearColor(.40f,.38f,.34f);
        const FVector Scala = Misure / 100.;
        AActor* Parte = GM->Prop(GM->CubeMesh, Punto, Scala, Tinta, Solida);
        if (!IsValid(Parte)) return nullptr;
        GM->InteriorActors.AddUnique(Parte);
        if (auto* S = Cast<AStaticMeshActor>(Parte))
            if (auto* M = GM->TexMatFor(S, Tinta, Scala, Trama))
                S->GetStaticMeshComponent()->SetMaterial(0, M);
        return Parte;
    }

    static AActor* Porta(AGolaGameMode* GM, const FVector& Centro, double Verso)
    {
        AActor* Legno = Pietra(GM, Centro + FVector(0,0,119), FVector(154,12,238), 5, false);
        if (!Legno) return nullptr;
        for (int32 Lato : {-1,1})
        {
            Pietra(GM, Centro + FVector(87*Lato,0,123), FVector(20,24,246), 7, false);
            for (int32 Z : {48,182})
                Pietra(GM, Centro + FVector(39*Lato,Verso*8,Z), FVector(71,5,8), 4, false);
        }
        Pietra(GM, Centro + FVector(0,0,253), FVector(204,30,26), 7, false);
        return Legno;
    }

    static bool Prepara(AGolaGameMode* GM)
    {
        for (const auto& I : GM->Interactables)
            if (I.Kind == TEXT("cust_risali") && IsValid(I.Actor)) return true;
        if (!GM->CubeMesh) return false;
        const int32 Inizio = GM->InteriorActors.Num();
        auto Annulla = [GM, Inizio]()
        {
            while (GM->InteriorActors.Num() > Inizio)
            {
                AActor* A = GM->InteriorActors.Pop();
                GM->FloorActors.Remove(A);
                if (IsValid(A)) A->Destroy();
            }
            return false;
        };
        if (!Pietra(GM, Sala + FVector(0,0,-12), FVector(2600,1800,24), 4) ||
            !Pietra(GM, Sala + FVector(0,0,562), FVector(2600,1800,24), 7)) return Annulla();
        for (int32 Segno : {-1,1})
        {
            if (!Pietra(GM, Sala + FVector(1310*Segno,0,275), FVector(20,1840,550), 7) ||
                !Pietra(GM, Sala + FVector(0,910*Segno,275), FVector(2600,20,550), 7)) return Annulla();
        }
        AActor* Uscita = Porta(GM, Sala + FVector(0,-845,0), 1.);
        if (!Uscita) return Annulla();
        GM->Interactables.Add({Uscita, TEXT("cust_risali"), TEXT("Risali in sacrestia")});
        GolaCustodiaArredo(GM, Sala);
        return true;
    }

    static bool Passo(AGolaGameMode* GM, AGolaCharacter* P, bool Scendi)
    {
        const FString Prima = GM->InteriorKind;
        GM->InteriorKind = Scendi ? TEXT("custodia") : TEXT("temple");
        if (Scendi && !Prepara(GM))
        {
            GM->InteriorKind = Prima;
            GM->Msg(TEXT("La porta è bloccata."));
            return true;
        }
        const FVector Meta = Scendi ? Sala + FVector(0,-645,105) : Chiesa + FVector(535,1000,105);
        const FRotator Direzione(0.,Scendi ? 90. : -90.,0.);
        if (!P->TeleportTo(Meta, Direzione, false, false))
        {
            GM->InteriorKind = Prima;
            GM->Msg(TEXT("Il passaggio è occupato. Riprova."));
            return true;
        }
        if (auto* Moto = P->GetCharacterMovement()) Moto->StopMovementImmediately();
        if (auto* PC = Cast<APlayerController>(P->GetController()))
            PC->SetControlRotation(FRotator(-10., Direzione.Yaw, 0.));
        GM->FocusActor.Reset();
        GM->ShowArea(Scendi ? TEXT("SALA DELLA CUSTODIA") : TEXT("SACRESTIA"),
                     Scendi ? TEXT("Sotto il Tempio") : TEXT("Chiesa della Fiamma Vigile"));
        UE_LOG(LogTemp, Display, TEXT("[CUSTODIA] passaggio=%s x=%.0f y=%.0f"),
               *GM->InteriorKind, P->GetActorLocation().X, P->GetActorLocation().Y);
        return true;
    }
}

void GolaCustodiaLuoghi(AGolaGameMode* GM, const FVector& O)
{
    using namespace GolaPassaggioTempio;
    if (!IsValid(GM) || GM->CurrentFloor != 0 || GM->FinFase != 0) return;
    if (GM->InteriorKind.StartsWith(TEXT("casa_privata_")))
    {
        const FString Chiave = TEXT("cust_casa:") + GM->InteriorKind + TEXT(":");
        const FString Oggi = Chiave + FString::FromInt(GM->World.Day);
        for (const FString& Segno : GM->Flags)
            if (Segno.StartsWith(Chiave) && Segno != Oggi)
            {
                GM->Msg(TEXT("Nell’angolo resta un’impronta chiara. «Sono venuti dal Tempio. L’hanno portato in custodia.»"));
                return;
            }
        const int32 Casa = FCString::Atoi(*GM->InteriorKind.RightChop(13));
        const FString Abito = FString::Printf(TEXT("Cittadino_%d"), 1 + FMath::Abs(Casa % 6));
        if (AActor* A = GM->FiguraCitta(Abito, O+FVector(410,385,0), 145.f,
                TEXT("Idle"),true,FLinearColor(.29f,.30f,.31f),305+Casa))
        {
            GM->InteriorActors.AddUnique(A);
            GM->Flags.Add(Oggi);
            GM->Interactables.Add({A,TEXT("cust_grigio"),TEXT("Avvicinati alla figura grigia")});
        }
    }
    else if (GM->InteriorKind == TEXT("temple"))
    {
        if (AActor* A = Porta(GM,O+FVector(535,1375,0),-1.))
            GM->Interactables.Add({A, TEXT("cust_scendi"), TEXT("Porta della sacrestia")});
    }
    else if (GM->InteriorKind == TEXT("bisca") && GM->Flags.Contains(TEXT("cust_furto")) &&
             !GM->Flags.Contains(TEXT("cust_vendita")))
    {
        const FGolaNpcState* Oste = GM->NpcById(TEXT("oste"));
        if (!Oste || !Oste->bAlive || Oste->bLeftTown) return;
        if (AActor* A = GM->FiguraCitta(TEXT("NPC_Garin_Oste"), O+FVector(-435,260,0), -25.f,
                TEXT("Idle"),true,FLinearColor(.45f,.28f,.17f),415))
        {
            GM->InteriorActors.AddUnique(A);
            GM->Interactables.Add({A,TEXT("cust_garin"),TEXT("Parla a Garin della cenere")});
        }
    }
}

bool GolaCustodiaPassaggio(AGolaGameMode* GM, AGolaCharacter* P, const FString& K)
{
    using namespace GolaPassaggioTempio;
    if (!IsValid(GM) || !IsValid(P) || GM->CurrentFloor || GM->FinFase || GM->InDialogue()) return false;
    if (K == TEXT("guild") && GolaDepositaPosta(GM, false)) return true;
    if (K == TEXT("cust_grigio") && GM->InteriorKind.StartsWith(TEXT("casa_privata_")))
    {
        GM->Msg(TEXT("La veste è fredda. Un respiro lieve solleva la stoffa."));
        return true;
    }
    if (K == TEXT("temple") && GM->InteriorKind == TEXT("temple") && !GM->Flags.Contains(TEXT("cust_accesso")))
        return GolaCustodiaParla(GM, TEXT("aldo"));
    if (K == TEXT("avventore:Capitano Dorn") && GM->InteriorKind == TEXT("guild"))
        return GolaCustodiaParla(GM, TEXT("dorn"));
    if (!K.StartsWith(TEXT("cust_"))) return false;
    if (K == TEXT("cust_scendi"))
    {
        if (GM->InteriorKind != TEXT("temple")) return true;
        if (GM->Flags.Contains(TEXT("cust_accesso"))) return Passo(GM,P,true);
        if (!GolaCustodiaParla(GM, TEXT("aldo"))) GM->Msg(TEXT("La sacrestia è chiusa."));
        return true;
    }
    if (K == TEXT("cust_risali"))
        return GM->InteriorKind == TEXT("custodia") ? Passo(GM,P,false) : true;
    return GolaCustodiaUsa(GM,P,K);
}
