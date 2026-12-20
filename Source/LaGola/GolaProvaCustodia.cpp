// Collaudo assistito. Misura corridoi fisici e interazioni, senza scrivere la partita.
#include "GolaGameMode.h"
#include "GolaCharacter.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "GameFramework/Controller.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

namespace GolaCollaudoCustodia
{
    // Griglia con archi percorribili dalla capsula. Nel Tempio e nella sala il pavimento è piano.
    static bool Raggiungi(AGolaGameMode* GM, AGolaCharacter* P, const FString& Tipo)
    {
        AActor* Punto = nullptr;
        for (const FInteractable& It : GM->Interactables)
            if (It.Kind == Tipo && IsValid(It.Actor) && !It.Actor->IsHidden() && GM->InteriorActors.Contains(It.Actor))
            {
                if (Punto) return false;
                Punto = It.Actor;
            }
        if (!Punto || !P->GetController()) return false;
        const FVector Meta = Punto->GetActorLocation();
        const FVector Partenza = P->GetActorLocation();
        const UCapsuleComponent* Corpo = P->GetCapsuleComponent();
        const FCollisionShape Forma = FCollisionShape::MakeCapsule(Corpo->GetScaledCapsuleRadius(), Corpo->GetScaledCapsuleHalfHeight());
        FCollisionQueryParams Parametri(SCENE_QUERY_STAT(CustodiaPercorso), false, P);
        const bool Sala = GM->InteriorKind == TEXT("custodia");
        const FVector Centro(Sala ? 205000. : 200000., 0., 0.);
        const FVector Limite = Sala ? FVector(1300,900,0) : FVector(700,1400,0);
        const auto Pos = [Partenza](FIntPoint Q) { return Partenza + FVector(50*Q.X,50*Q.Y,0); };
        const FIntPoint Origine(0,0);
        const FIntPoint Passi[] = {{1,0},{-1,0},{0,1},{0,-1}};
        TArray<FIntPoint> Coda;
        TMap<FIntPoint,FIntPoint> Da;
        Coda.Add(Origine);
        Da.Add(Origine, Origine);
        double Migliore = 240.;
        FIntPoint Fine = Origine;
        bool Trovato = false;
        for (int32 I = 0; I < Coda.Num(); ++I)
        {
            const FIntPoint Qui = Coda[I];
            const FVector A = Pos(Qui);
            const double Distanza = FVector::Dist2D(A,Meta);
            if (Distanza < Migliore)
            {
                Trovato = true;
                Migliore = Distanza;
                Fine = Qui;
                if (Distanza < 100.) break;
            }
            for (const FIntPoint& D : Passi)
            {
                const FIntPoint Prossimo = Qui + D;
                if (Da.Contains(Prossimo)) continue;
                const FVector B = Pos(Prossimo);
                if (FMath::Abs(B.X-Centro.X) >= Limite.X || FMath::Abs(B.Y) >= Limite.Y ||
                    GM->GetWorld()->SweepTestByChannel(A,B,FQuat::Identity,ECC_Pawn,Forma,Parametri)) continue;
                Coda.Add(Prossimo);
                Da.Add(Prossimo,Qui);
            }
        }
        if (!Trovato) return false;
        TArray<FVector> Via;
        while (Fine != Origine)
        {
            Via.Add(Pos(Fine));
            Fine = Da.FindChecked(Fine);
        }
        for (int32 I = Via.Num()-1; I >= 0; --I)
        {
            P->SetActorLocation(Via[I],true);
            if (!P->GetActorLocation().Equals(Via[I], 1.)) return false;
        }
        P->GetController()->SetControlRotation((Meta-P->GetActorLocation()).Rotation());
        GM->FocusActor.Reset();
        const FInteractable* Vista = GM->FocusInteractable(P);
        if (!Vista || Vista->Actor != Punto || Vista->Kind != Tipo) return false;
        UE_LOG(LogTemp, Display, TEXT("[CUSTODIA_QA] focus=%s passi=%d distanza=%.1f"), *Tipo, Via.Num(), Migliore);
        GM->Interact(P);
        return true;
    }

    static bool Giro(AGolaGameMode* GM, AGolaCharacter* P, bool Furto)
    {
        AActor* Porta = nullptr;
        for (const FInteractable& I : GM->Interactables)
            if (I.Kind == TEXT("door:temple") && IsValid(I.Actor)) { Porta = I.Actor; break; }
        if (!Porta) return false;
        GM->EnterInterior(TEXT("temple"), TEXT("Tempio"), Porta);
        const FVector Rientro = GM->InteriorReturn;
        if (!Raggiungi(GM,P,TEXT("temple")) || GM->CurDlg.Id != TEXT("cust_aldo")) return false;
        GM->Choose(1);
        if (GM->Flags.Contains(TEXT("cust_accesso")) || GM->InDialogue()) return false;
        if (!Raggiungi(GM,P,TEXT("cust_scendi")) || GM->CurDlg.Id != TEXT("cust_aldo")) return false;
        GM->Choose(0);
        if (!GM->Flags.Contains(TEXT("cust_accesso")) || GM->CurDlg.Id != TEXT("cust_risposta")) return false;
        GM->Choose(0);
        if (!Raggiungi(GM,P,TEXT("cust_scendi")) || GM->InteriorKind != TEXT("custodia")) return false;
        if (!Raggiungi(GM,P,TEXT("cust_registro")) || GM->CurDlg.Id != TEXT("cust_registro")) return false;
        GM->Choose(0);
        if (!GM->Flags.Contains(TEXT("cust_registro"))) return false;
        GM->Choose(0);
        const FString Decisione = Furto ? TEXT("cust_sacchi") : TEXT("cust_fornace");
        for (const TCHAR* Luogo : {TEXT("cust_fila"),TEXT("cust_ceri"),TEXT("cust_macine"),
                                    Furto ? TEXT("cust_fornace") : TEXT("cust_sacchi")})
        {
            if (!Raggiungi(GM,P,Luogo) || !GM->InDialogue() || GM->CurDlg.Nodes[GM->DlgNode].Choices.Num()) return false;
            GM->Choose(0);
        }
        if (!Raggiungi(GM,P,Decisione) || GM->CurDlg.Id != Decisione) return false;
        GM->Choose(0);
        if (GM->Flags.Contains(TEXT("cust_furto")) != Furto || GM->Flags.Contains(TEXT("cust_spenta")) == Furto) return false;
        GM->Choose(0);
        if (Furto)
            for (const FInteractable& Punto : GM->Interactables)
                if (Punto.Kind == TEXT("cust_sacchi") && IsValid(Punto.Actor) &&
                    (!Punto.Actor->IsHidden() || Punto.Actor->GetActorEnableCollision())) return false;
        if (!Raggiungi(GM,P,TEXT("cust_risali")) || GM->InteriorKind != TEXT("temple") ||
            !GM->InteriorReturn.Equals(Rientro) || !Raggiungi(GM,P,TEXT("exit"))) return false;
        return !GM->InInterior() && P->GetActorLocation().Equals(Rientro,1.);
    }
}

bool GolaProvaCustodia(AGolaGameMode* GM, AGolaCharacter* P)
{
    if (!IsValid(GM) || !IsValid(P) || !FParse::Param(FCommandLine::Get(),TEXT("collaudo")) ||
        !FParse::Param(FCommandLine::Get(),TEXT("provacustodia")) || GM->InDialogue() || GM->FinFase != 0) return false;
    const bool Furto = FParse::Param(FCommandLine::Get(),TEXT("provafurto"));
    GM->EnterCity();
    const auto Memoria = GM->Flags;
    const auto Stato = GM->World;
    const int32 Prima = GM->DeepestFloor;
    for (auto It = GM->Flags.CreateIterator(); It; ++It)
        if (It->StartsWith(TEXT("cust_"))) It.RemoveCurrent();
    GM->DeepestFloor = 61;
    GM->World.Onore = Furto ? -25.f : 25.f;
    const bool Ok = GolaCollaudoCustodia::Giro(GM,P,Furto);
    GM->DlgNode = -1;
    GM->DlgNpc.Empty();
    if (GM->InInterior()) GM->ExitInterior();
    GM->Flags = Memoria;
    GM->World = Stato;
    GM->DeepestFloor = Prima;
    UE_LOG(LogTemp, Display, TEXT("[CUSTODIA_QA] assistita=1 furto=%d esito=%s"), int32(Furto), Ok ? TEXT("PASS") : TEXT("KO"));
    return Ok;
}
