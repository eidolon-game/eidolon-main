#include "GolaGameMode.h"
#include "GolaCharacter.h"
#include "GolaFoe.h"
#include "AIController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"

// La scelta e la presenza di Dorn sono di competenza della Custodia.
// La Vigilanza conserva denunce e taglia. Il patto copre solo i livelli 0, 1 e 2.
bool GolaCustodiaTregua(const AGolaGameMode* GM)
{
    if (!IsValid(GM)) return false;
    return GM->Flags.Contains(TEXT("cust_dorn_morto")) ||
        (GM->Flags.Contains(TEXT("cust_dorn_patto")) && GM->World.Wanted < 3);
}

namespace GolaDorn
{
    constexpr int64 Giorni = 7;
    constexpr int64 Quota = 100;
    static const FString Prefisso(TEXT("cust_dorn_saldo_"));
    static const FName InRonda(TEXT("Custodia.Dorn.Ronda"));

    // Una sola data per partita, nello stesso salvataggio di World.Day e Monete.
    // Una data incoerente non autorizza un altro pagamento.
    static bool LeggiGiorno(const FString& Voce, int32& Giorno)
    {
        const int32 Inizio = Prefisso.Len();
        if (Voce.Len() <= Inizio || Voce.Len() - Inizio > 10 || Voce[Inizio] == '0') return false;
        int64 Numero = 0;
        for (int32 I = Inizio; I < Voce.Len(); ++I)
        {
            const TCHAR Cifra = Voce[I];
            if (Cifra < '0' || Cifra > '9') return false;
            Numero = Numero * 10 + (Cifra - '0');
            if (Numero > MAX_int32) return false;
        }
        Giorno = static_cast<int32>(Numero);
        return true;
    }

    static void Salda(AGolaGameMode* GM)
    {
        const int32 Oggi = GM->World.Day;
        if (Oggi < 1) return;
        int32 Ultimo = 0;
        for (const FString& Voce : GM->Flags)
        {
            if (!Voce.StartsWith(Prefisso, ESearchCase::CaseSensitive)) continue;
            if (Ultimo != 0 || !LeggiGiorno(Voce, Ultimo)) return;
        }
        // Il primo richiamo avviene quando viene stretto il patto. Nessun arretrato anteriore.
        if (Ultimo == 0)
        {
            GM->Flags.Add(Prefisso + FString::FromInt(Oggi));
            return;
        }
        if (Oggi <= Ultimo) return;
        const int64 Maturate = (int64(Oggi) - Ultimo) / Giorni;
        if (!Maturate) return;
        AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(GM, 0));
        if (!IsValid(P) || P->HP <= 0.f || P->Monete < 0) return;
        // Settimane intere, anche dopo più riposi. La parte non accreditabile rimane dovuta.
        const int64 Capienza = (int64(MAX_int32) - P->Monete) / Quota;
        const int64 Rate = FMath::Min(Maturate, Capienza);
        if (!Rate) return;
        const int32 Nuovo = static_cast<int32>(Ultimo + Rate * Giorni);
        const int32 Accredito = static_cast<int32>(Rate * Quota);
        GM->Flags.Remove(Prefisso + FString::FromInt(Ultimo));
        GM->Flags.Add(Prefisso + FString::FromInt(Nuovo));
        P->Monete += Accredito;
        GM->Msg(FString::Printf(TEXT("Dorn ti ha lasciato la tua parte della cenere. +%d monete."), Accredito));
    }

    static void Ronda(AGolaGameMode* GM, bool Tregua)
    {
        if (Tregua && GM->InDialogue() && GM->CurDlg.Id == TEXT("guardia") && GM->DlgNpc == TEXT("guardia"))
        {
            GM->DlgNode = -1;
            GM->DlgNpc.Empty();
        }
        for (AGolaFoe* Guardia : GM->Guards)
        {
            if (!IsValid(Guardia) || !Guardia->bGuard || Guardia->bDead) continue;
            if (!Tregua)
            {
                Guardia->Tags.Remove(InRonda);
                continue;
            }
            // Annulla anche un MoveToActor già impartito. Non fermare la ronda a ogni controllo.
            if (Guardia->Tags.Contains(InRonda) && !Guardia->bHostile && Guardia->GetWindup() <= 0.f) continue;
            Guardia->Tags.AddUnique(InRonda);
            if (AAIController* Mente = Cast<AAIController>(Guardia->GetController())) Mente->StopMovement();
            if (UCharacterMovementComponent* Movimento = Guardia->GetCharacterMovement()) Movimento->StopMovementImmediately();
            if (Guardia->bHostile || Guardia->GetWindup() > 0.f) Guardia->Stagger(0.f);
            Guardia->bHostile = false;
            Guardia->PatrolT = 0.f;
        }
    }
}

void GolaCustodiaGuardie(AGolaGameMode* GM)
{
    if (!IsValid(GM)) return;
    const bool Morto = GM->Flags.Contains(TEXT("cust_dorn_morto"));
    const bool Patto = GM->Flags.Contains(TEXT("cust_dorn_patto"));
    if (!Morto && !Patto) return;
    if (GM->CurrentFloor == 0) GolaDorn::Ronda(GM, GolaCustodiaTregua(GM));
    if (Patto && !Morto) GolaDorn::Salda(GM);
}
