// -salta -provadiscesa. "salta" attiva StartPlay in citta e lo slot di collaudo.
// Un processo nuovo per prova. Il PM passa dal Tick del personaggio, dopo Super,
// l'Id della traccia attiva (vuoto se interrotta) e il suo contatore degli aiuti.
// Occorre il normale HUD di gioco per la cucina. Nessun input inviato al sistema.
#include "GolaCharacter.h"
#include "GolaGameMode.h"
#include "GolaTraccia.h"
#include "EnhancedPlayerInput.h"
#include "InputAction.h"
#include "InputKeyEventArgs.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformTime.h"
#include "HAL/PlatformMisc.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "NavigationPath.h"
#include "NavigationSystem.h"

#if !UE_BUILD_SHIPPING
namespace GolaBancoDiscesa
{
    enum class EFase : uint8
    {
        PortaGilda, DentroGilda, Banco, Dialogo, UscitaGilda, FuoriGilda,
        PortaCasa, DentroCasa, Cucina, UscitaCasa, FuoriCasa, Molo, Gabbia, Arrivo, Stabilita
    };

    static TWeakObjectPtr<AGolaCharacter> GEstesa;
    struct FProva
    {
        FString Id;
        TWeakObjectPtr<AGolaCharacter> Persona;
        EFase Fase = EFase::PortaGilda;
        bool Fine = false;
        bool Estesa = false;
        float TempoPiano = 0.f;
        float Assestamento = 0.f;
        int32 Numero = 0, Mosse = 0, Tasti = 0, Interazioni = 0, Cucina = -1, Tappa = 0;
        float Tempo = 0.f, Attesa = 0.f, Pausa = 0.f, NavT = 0.f, Fermo = 0.f, Stabile = 0.f;
        double Cammino = 0.0;
        FVector Ultima = FVector::ZeroVector, Riferimento = FVector::ZeroVector;
        FVector Atteso = FVector::ZeroVector;
        FVector Via = FVector::ZeroVector;
        bool Azione = false, MovimentoRichiesto = false;
        int32 Deviazioni = 0;

        void Nota(const TCHAR* Evento, const FVector& Pos, int32 Piano, double Distanza = 0)
        {
            ++Numero;
            UE_LOG(LogTemp, Display, TEXT("[DISCESA] id=%s n=%d ms=%d evento=%s p=%d x=%d y=%d z=%d mosse=%d cm=%d tasti=%d usi=%d d=%d"),
                *Id, Numero, FMath::RoundToInt(Tempo * 1000.f), Evento, Piano,
                int32(FMath::RoundToInt(Pos.X)), int32(FMath::RoundToInt(Pos.Y)), int32(FMath::RoundToInt(Pos.Z)),
                Mosse, int32(FMath::RoundToInt(Cammino)), Tasti, Interazioni, int32(FMath::CeilToInt(Distanza)));
        }

        void Cambia(EFase Nuova, const FVector& Pos)
        {
            Fase = Nuova;
            Attesa = Fermo = NavT = 0.f;
            Riferimento = Pos;
            Deviazioni = 0;
            Azione = false;
        }

        void Tasto(UEnhancedPlayerInput* Input, const FKey& T)
        {
            // Il menu legge WasInputKeyJustPressed anche per un tocco breve.
            for (const EInputEvent Evento : { IE_Pressed, IE_Released })
            {
                Input->InputKey(FInputKeyEventArgs(nullptr, FInputDeviceId::CreateFromInternalId(0),
                    T, Evento, Evento == IE_Pressed ? 1.f : 0.f, false, FPlatformTime::Cycles64()));
            }
            ++Tasti;
            Pausa = 0.22f;
        }

        void Cammina(AGolaCharacter* P, UEnhancedPlayerInput* Input, const FVector& Meta,
                     bool bStrada, float Dt)
        {
            const FVector Qui = P->GetActorLocation();
            const double D = FVector::Dist2D(Qui, Meta);
            if (FVector::Dist2D(Qui, Riferimento) > 60.)
            {
                Riferimento = Qui;
                Fermo = 0.f;
            }
            Fermo += Dt;
            NavT -= Dt;
            if (NavT <= 0.f || FVector::Dist2D(Qui, Via) < 70.)
            {
                Via = Meta;
                NavT = 0.8f;
                // La rete suggerisce solo una direzione. Non muove il personaggio.
                if (bStrada && D > 520.)
                {
                    UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(P->GetWorld());
                    if (Nav && Nav->GetDefaultNavDataInstance(FNavigationSystem::DontCreate))
                    {
                        // L'invocatore genera solo entro 4000 cm dal giocatore.
                        const FVector LocaleNav = FMath::Lerp(Qui, Meta, FMath::Min(1., 2300. / D));
                        FNavLocation Proiezione;
                        UNavigationPath* Percorso = nullptr;
                        if (Nav->ProjectPointToNavigation(LocaleNav, Proiezione, FVector(270, 270, 600)))
                            Percorso = UNavigationSystemV1::FindPathToLocationSynchronously(
                                P->GetWorld(), Qui - FVector(0, 0, 85), Proiezione.Location, P);
                        if (Percorso && !Percorso->IsPartial())
                        {
                            for (const FVector& Punto : Percorso->PathPoints)
                                if (FVector::Dist2D(Qui, Punto) > 95.) { Via = Punto; break; }
                        }
                    }
                }
            }
            FVector Direzione = (Via - Qui).GetSafeNormal2D();
            // Fuori dal pontile, aggiramento locale anche quando manca la rete.
            if (bStrada && Fermo > 0.65f)
            {
                ++Deviazioni;
                Fermo = 0.f;
                const double Lato = ((Deviazioni - 1) / 2) % 2 ? -1. : 1.;
                Via = Qui + (Meta - Qui).GetSafeNormal2D().RotateAngleAxis(
                    Lato * (Deviazioni % 2 ? 85. : 115.), FVector::UpVector) * 260.;
                NavT = 0.75f;
                Direzione = (Via - Qui).GetSafeNormal2D();
            }
            const FVector Locale = FRotator(0, P->GetControlRotation().Yaw, 0).UnrotateVector(Direzione);
            const double Forza = FMath::Clamp(D / 230., 0.16, 1.);
            Input->InjectInputForAction(P->IA_Move, FInputActionValue(FVector2D(Locale.Y, Locale.X) * Forza));
            MovimentoRichiesto = true;
        }
    };
}

extern int32 GolaPassiDiscesaEstesa();

bool GolaDiscesaEstesaPronta(const AGolaCharacter* P)
{
    return P && GolaBancoDiscesa::GEstesa.Get() == P;
}

void GolaProvaDiscesaTick(AGolaCharacter* P, float Dt, const FString& IdTraccia, int32 Aiuti)
{
    using namespace GolaBancoDiscesa;
    const TCHAR* Riga = FCommandLine::Get();
    if (!FParse::Param(Riga, TEXT("provadiscesa"))) return;
    static FProva S;
    if (S.Fine || !IsValid(P)) return;
    APlayerController* PC = Cast<APlayerController>(P->GetController());
    AGolaGameMode* GM = P->GetWorld() ? P->GetWorld()->GetAuthGameMode<AGolaGameMode>() : nullptr;
    UEnhancedPlayerInput* Input = PC ? Cast<UEnhancedPlayerInput>(PC->PlayerInput) : nullptr;
    const FVector Pos = P->GetActorLocation();
    const int32 Piano = GM ? GM->CurrentFloor : -1;
    const bool bProsegui = FParse::Param(Riga, TEXT("discesaestesa"));
    auto Rapporto = [&](const TCHAR* Esito)
    {
        UE_LOG(LogTemp, Display, TEXT("[DISCESA_ESTESA] id=%s evento=%s piano=%d aiuti=%d"),
            *S.Id, Esito, Piano, Aiuti);
    };
    auto Stop = [&](const TCHAR* Motivo)
    {
        S.Fine = true;
        // Anche un profilo misto rifiutato non deve avviare il bot nello stesso Tick.
        if (bProsegui) P->PartitaT = -1.f;
        if (S.Estesa)
        {
            GEstesa.Reset();
            Rapporto(Motivo);
        }
        else S.Nota(Motivo, Pos.ContainsNaN() ? FVector::ZeroVector : Pos, Piano);
        if (FParse::Param(Riga, TEXT("salta")) && FParse::Param(Riga, TEXT("unattended")) && FParse::Param(Riga, TEXT("chiudidiscesa"))
            && FString(AGolaGameMode::SaveSlot()) == TEXT("LaGola_collaudo"))
            FPlatformMisc::RequestExit(false);
    };
    if (S.Id.IsEmpty()) S.Id = IdTraccia;
    if (!FParse::Param(Riga, TEXT("salta")) || FString(AGolaGameMode::SaveSlot()) != TEXT("LaGola_collaudo")
        || IdTraccia.Len() != 32 || IdTraccia != S.Id)
        return Stop(TEXT("ko_slot_o_traccia"));
    if (!GM || !Input || !PC->IsLocalController() || PC->GetPawn() != P || P->UIState != 3 || P->TestStep >= 0
        || (!S.Estesa && P->PartitaT >= 0.f) || !P->IA_Move || !P->IA_Interact || Pos.ContainsNaN()
        || !FMath::IsFinite(Dt) || Dt < 0.f || P->HP <= 0.f || P->bSkillsOpen
        || P->IA_Move->ValueType != EInputActionValueType::Axis2D
        || P->IA_Interact->ValueType != EInputActionValueType::Boolean)
        return Stop(TEXT("ko_controllo"));
    if (bProsegui && (!FParse::Param(Riga, TEXT("unattended")) || !FParse::Param(Riga, TEXT("chiudidiscesa"))
        || !FParse::Param(Riga, TEXT("novideo")) || P->bGodMode || P->DeathFx > 0.f))
        return Stop(TEXT("ko_vincoli"));
    if (!S.Numero)
    {
        if (bProsegui)
        {
            for (const TCHAR* Chiave : {TEXT("provaripresa="), TEXT("partitadio="), TEXT("partitainizio="),
                TEXT("partitapiani="), TEXT("partitasec="), TEXT("girostrati="), TEXT("arena="), TEXT("provastoria=")})
                if (FCString::Strifind(Riga, Chiave)) return Stop(TEXT("ko_parametri"));
            for (const TCHAR* ModoExtra : {TEXT("girodecine"), TEXT("provaripresa"), TEXT("provarisveglio"), TEXT("annotastrati")})
                if (FParse::Param(Riga, ModoExtra)) return Stop(TEXT("ko_parametri"));
        }
        for (const TCHAR* Modo : {TEXT("collaudo"), TEXT("partita"), TEXT("camminata"), TEXT("foto"),
             TEXT("rileggipartita"), TEXT("partitadio"), TEXT("guidata"), TEXT("provaatelier"),
             TEXT("arena"), TEXT("nomostri"), TEXT("provastoria"), TEXT("atelier")})
            if (FParse::Param(Riga, Modo)) return Stop(TEXT("ko_modalita"));
        if (Aiuti || Piano || GM->DeepestFloor || GM->InInterior() || GM->InDialogue() || GM->MenuKind
            || !GM->Flags.Contains(TEXT("visita_casa_dovuta")) || GM->Flags.Contains(TEXT("mira_cucina_fatta"))
            || GM->Flags.Contains(TEXT("obj_gilda")) || FVector::Dist2D(Pos, FVector(0,-200,0)) > 150.)
            return Stop(TEXT("ko_partenza"));
        S.Persona = P;
        S.Ultima = S.Riferimento = Pos;
        GolaTracciaAiuto();
        S.Nota(TEXT("soglia_assistita"), Pos, Piano);
        return;
    }
    if (S.Persona.Get() != P || Aiuti != 1) return Stop(TEXT("ko_sessione_o_aiuti"));
    if (S.Estesa)
    {
        const int32 Passi = GolaPassiDiscesaEstesa();
        S.TempoPiano += Dt;
        if (S.TempoPiano > 300.f) return Stop(TEXT("ko_tempo"));
        if (Piano == 1)
        {
            if ((Passi != 1 && Passi != 2) || S.Assestamento > 0.f || P->PartitaT < 0.f ||
                GM->InInterior() || GM->DeepestFloor != 1 || !GM->bArrivoVerificato)
                return Stop(TEXT("ko_percorso"));
            return; // il normale PartitaTick sceglie i comandi
        }
        P->PartitaT = -1.f;
        if (Piano != 2 || Passi != 3 || GM->DeepestFloor != 2 || !GM->bArrivoVerificato ||
            GM->InInterior() || GM->InDialogue() || GM->MenuKind || P->bHasFloorKey ||
            !GM->IsWalkableWorld(Pos) || GM->AppoggioScelto.ContainsNaN() ||
            FVector::Dist2D(Pos, GM->AppoggioScelto) > 100.)
            return Stop(TEXT("ko_secondo"));
        S.Assestamento += Dt;
        const double Altezza = Pos.Z - GolaRilievoQuota(float(Pos.X), float(Pos.Y));
        const bool bFermo = P->GetCharacterMovement()->IsMovingOnGround() && Altezza > 20. && Altezza < 200.;
        S.Stabile = bFermo ? S.Stabile + FMath::Min(Dt, .2f) : 0.f;
        if (S.Assestamento > 8.f) return Stop(TEXT("ko_appoggio_due"));
        if (S.Stabile >= 1.f) return Stop(TEXT("arrivo"));
        return;
    }
    S.Tempo += Dt;
    S.Attesa += Dt;
    S.Pausa -= Dt;
    if (S.Tempo > 240.f || S.Attesa > 65.f || S.Tasti > 120 || S.Deviazioni > 10)
        return Stop(TEXT("ko_tempo_o_blocco"));

    // Solo i cambi ambiente richiesti dal giocatore ammettono uno stacco spaziale.
    const bool bDentro = GM->InInterior();
    const bool bCambio = ((S.Fase == EFase::DentroGilda || S.Fase == EFase::DentroCasa) && bDentro)
        || ((S.Fase == EFase::FuoriGilda || S.Fase == EFase::FuoriCasa) && !bDentro)
        || (S.Fase == EFase::Arrivo && Piano == 1);
    if (!bCambio)
    {
        const double Passo = FVector::Dist2D(Pos, S.Ultima);
        if (Passo > 40. + 800. * FMath::Min(Dt, 0.3f)) return Stop(TEXT("ko_salto"));
        if (S.MovimentoRichiesto && !P->MoveInput.IsNearlyZero()) { ++S.Mosse; S.Cammino += Passo; }
    }
    S.MovimentoRichiesto = false;
    S.Ultima = Pos;
    if (S.Fase != EFase::Arrivo && S.Fase != EFase::Stabilita && (Piano || GM->DeepestFloor))
        return Stop(TEXT("ko_piano_anticipato"));
    if (S.Fase == EFase::DentroGilda || S.Fase == EFase::DentroCasa || S.Fase == EFase::FuoriGilda
        || S.Fase == EFase::FuoriCasa || S.Fase == EFase::Dialogo || S.Fase == EFase::Arrivo)
    {
        S.Azione |= Input->GetActionValue(P->IA_Interact).Get<bool>();
        if (S.Attesa > 3.f) return Stop(TEXT("ko_interazione"));
    }
    if (bCambio && !S.Azione) return Stop(TEXT("ko_input_assente"));
    if (S.Fase == EFase::Arrivo || S.Fase == EFase::Stabilita)
    {
        if (Piano == 0 && S.Fase == EFase::Arrivo && !bDentro) return;
        const FVector Scala = GM->TileToWorld(GM->StairsUp);
        if (S.Fase == EFase::Arrivo)
        {
            // Riproduce il criterio di EnterFloor dalla griglia, senza usare Pos come bersaglio.
            S.Atteso = Scala;
            int32 Migliore = -1;
            int32 Preferito = INDEX_NONE;
            for (int32 Raggio = 0; Raggio < 8; ++Raggio)
            {
                const FVector Asse = FRotator(0., Raggio * 45., 0.).Vector();
                int32 Tratto = 0;
                for (int32 Passo = 1; Passo <= 8 && GM->IsWalkableWorld(Scala + Asse * GM->Tile * Passo); ++Passo) ++Tratto;
                if (Tratto <= Migliore) continue;
                Migliore = Tratto;
                Preferito = Raggio;
                S.Atteso = Tratto < 2 ? Scala : Scala + Asse * GM->Tile * FMath::Min(2.f, Tratto - .5f);
            }
            // Se il tragitto principale era ostruito, verifica soltanto le alternative di EnterFloor.
            // AppoggioScelto è il risultato dello sweep prima di muovere la capsula.
            const FVector Scelta = GM->AppoggioScelto;
            bool bAmmessa = FVector::Dist2D(Scelta, S.Atteso) < 1. || FVector::Dist2D(Scelta, Scala) < 1.;
            for (int32 I = 0; I < 8 && !bAmmessa; ++I)
            {
                const FVector Asse = FRotator(0., I * 45., 0.).Vector();
                if (I % 2 == 0 || (Migliore >= 1 && I == Preferito))
                    bAmmessa = FVector::Dist2D(Scelta, Scala + Asse * GM->Tile) < 1.;
            }
            if (!GM->bArrivoVerificato || !bAmmessa || Scelta.ContainsNaN() || !GM->IsWalkableWorld(Scelta))
            {
                UE_LOG(LogTemp, Warning, TEXT("[ESITO_ARRIVO] verificato=%d ammesso=%d scelta=%s previsto=%s"),
                    int32(GM->bArrivoVerificato), int32(bAmmessa), *Scelta.ToString(), *S.Atteso.ToString());
                return Stop(TEXT("ko_appoggio"));
            }
            if (FVector::Dist2D(Scelta, S.Atteso) >= 1.)
            {
                UE_LOG(LogTemp, Display, TEXT("[ESITO_ARRIVO] alternativo=%s previsto=%s"), *Scelta.ToString(), *S.Atteso.ToString());
            }
            S.Atteso = Scelta;
        }
        const double Scarto = FVector::Dist2D(Pos, S.Atteso);
        const bool bCalpestabile = GM->IsWalkableWorld(Pos);
        const bool bErrore = Piano != 1 || GM->DeepestFloor != 1 || bDentro || GM->MenuKind || GM->InDialogue()
            || !bCalpestabile || S.Atteso.ContainsNaN() || Scarto > 100.;
        if (S.Fase == EFase::Arrivo || bErrore)
        {
            UE_LOG(LogTemp, Display, TEXT("[ESITO_ARRIVO] piano=%d profondo=%d dentro=%d menu=%d dialogo=%d cammino=%d scala=%s atteso=%s reale=%s dallaScala=%.1f scarto=%.1f"),
                Piano, GM->DeepestFloor, int32(bDentro), int32(GM->MenuKind), int32(GM->InDialogue()), int32(bCalpestabile),
                *Scala.ToString(), *S.Atteso.ToString(), *Pos.ToString(), FVector::Dist2D(Pos, Scala), Scarto);
        }
        if (bErrore) return Stop(TEXT("ko_arrivo"));
        if (S.Fase == EFase::Arrivo)
        {
            S.Nota(TEXT("piano1"), Pos, Piano);
            S.Cambia(EFase::Stabilita, Pos);
            return;
        }
        // Un solo frame lungo dopo il caricamento non basta per attestare l'appoggio.
        const double Quota = Pos.Z - GolaRilievoQuota(float(Pos.X), float(Pos.Y));
        const bool bAppoggio = P->GetCharacterMovement()->IsMovingOnGround() && Quota > 20. && Quota < 200.;
        S.Stabile = bAppoggio ? S.Stabile + FMath::Min(Dt, 0.2f) : 0.f;
        if (S.Stabile >= 1.f)
        {
            if (!bProsegui) return Stop(TEXT("stabile"));
            if (P->bHasFloorKey || GolaPassiDiscesaEstesa() != 1) return Stop(TEXT("ko_passaggio"));
            S.Nota(TEXT("stabile"), Pos, Piano);
            S.Stabile = 0.f;
            S.Estesa = true;
            GEstesa = P;
            Rapporto(TEXT("avvio"));
            P->PartitaT = 0.f;
            return;
        }
        if (S.Attesa > 8.f)
        {
            UE_LOG(LogTemp, Warning, TEXT("[ESITO_ARRIVO] quota=%.1f aTerra=%d stabile=%.3f"), Quota,
                int32(P->GetCharacterMovement()->IsMovingOnGround()), S.Stabile);
            return Stop(TEXT("ko_appoggio"));
        }
        return;
    }

    auto Avanza = [&](const TCHAR* Evento, EFase Prossima)
    {
        S.Nota(Evento, Pos, Piano);
        S.Cambia(Prossima, Pos);
    };
    const bool bCasa = GM->InteriorKind == TEXT("casa_mia");
    const bool bGilda = GM->InteriorKind == TEXT("guild");
    if (S.Fase == EFase::DentroGilda || S.Fase == EFase::DentroCasa)
    {
        if (!bDentro) return;
        if (S.Fase == EFase::DentroGilda && bGilda) return Avanza(TEXT("gilda"), EFase::Banco);
        if (S.Fase == EFase::DentroCasa && bCasa) return Avanza(TEXT("casa"), EFase::Cucina);
        return Stop(TEXT("ko_interno"));
    }
    if (S.Fase == EFase::FuoriGilda || S.Fase == EFase::FuoriCasa)
    {
        if (bDentro) return;
        if (S.Fase == EFase::FuoriGilda) return Avanza(TEXT("piazza"), EFase::PortaCasa);
        if (GM->Flags.Contains(TEXT("visita_casa_dovuta"))) return Stop(TEXT("ko_visita"));
        return Avanza(TEXT("ritorno"), EFase::Molo);
    }
    if (bGilda != (S.Fase == EFase::Banco || S.Fase == EFase::Dialogo || S.Fase == EFase::UscitaGilda)
        || bCasa != (S.Fase == EFase::Cucina || S.Fase == EFase::UscitaCasa)
        || (bDentro && !bGilda && !bCasa)) return Stop(TEXT("ko_luogo"));
    if (S.Fase == EFase::Dialogo)
    {
        if (!S.Azione || !GM->Flags.Contains(TEXT("obj_gilda"))) return;
        if (!GM->InDialogue()) return Avanza(TEXT("iscritto"), EFase::UscitaGilda);
        if (GM->CurDlg.Id != TEXT("gilda")) return Stop(TEXT("ko_orwen"));
        if (S.Pausa <= 0.f) S.Tasto(Input, P->DlgSel == 2 ? EKeys::Enter : EKeys::Up);
        return;
    }
    if (S.Fase == EFase::Cucina)
    {
        if (GM->MenuKind == 7)
        {
            const int32 F = GM->CuocaFase;
            if (F != S.Cucina)
            {
                if (F != S.Cucina + 1 || F > 2) return Stop(TEXT("ko_cucina"));
                S.Cucina = F;
                S.Nota(F == 0 ? TEXT("taglio") : F == 1 ? TEXT("mescola") : TEXT("fuoco"), Pos, Piano);
            }
            if (S.Pausa <= 0.f)
            {
                if (F == 1) S.Tasto(Input, GM->CuocaAttesa == 0 ? EKeys::Left : EKeys::Right);
                else if ((F == 0 && ((GM->CuocaAgo > 0.4f && GM->CuocaAgo < 0.6f) || GM->CuocaT > 1.8f))
                         || (F == 2 && GM->CuocaFuoco < 0.61f)) S.Tasto(Input, EKeys::Enter);
            }
            return;
        }
        if (GM->InDialogue())
        {
            if (GM->CurDlg.Id != TEXT("mira")) return Stop(TEXT("ko_mira"));
            if (S.Pausa <= 0.f) S.Tasto(Input, EKeys::Enter);
            return;
        }
        if (S.Cucina == 2 && GM->Flags.Contains(TEXT("mira_cucina_fatta"))
            && GM->Flags.Contains(TEXT("promessa_mira_ricetta")))
            return Avanza(TEXT("promessa"), EFase::UscitaCasa);
        if (S.Cucina < 0 && S.Attesa > 6.f) return Stop(TEXT("ko_avvio_cucina"));
        return;
    }
    if (GM->InDialogue() || GM->MenuKind) return Stop(TEXT("ko_interruzione"));

    const TCHAR* Tipo = TEXT("stairs_down");
    const TCHAR* Evento = TEXT("gabbia");
    EFase Dopo = EFase::Arrivo;
    switch (S.Fase)
    {
        case EFase::PortaGilda:
            Tipo = TEXT("door:guild"); Evento = TEXT("porta_gilda"); Dopo = EFase::DentroGilda; break;
        case EFase::Banco:
            Tipo = TEXT("guild"); Evento = TEXT("orwen"); Dopo = EFase::Dialogo; break;
        case EFase::UscitaGilda:
            Tipo = TEXT("exit"); Evento = TEXT("esci_gilda"); Dopo = EFase::FuoriGilda; break;
        case EFase::PortaCasa:
            Tipo = TEXT("door:casa_mia"); Evento = TEXT("porta_casa"); Dopo = EFase::DentroCasa; break;
        case EFase::UscitaCasa:
            Tipo = TEXT("exit"); Evento = TEXT("esci_casa"); Dopo = EFase::FuoriCasa; break;
        default: break;
    }
    AActor* Bersaglio = nullptr;
    for (const FInteractable& I : GM->Interactables)
    {
        if (I.Kind != Tipo || !IsValid(I.Actor) || I.Actor->IsHidden()) continue;
        if (!Bersaglio || FVector::DistSquared(Pos, I.Actor->GetActorLocation())
                          < FVector::DistSquared(Pos, Bersaglio->GetActorLocation())) Bersaglio = I.Actor;
    }
    if (!Bersaglio) return Stop(TEXT("ko_bersaglio"));
    const FVector Centro = Bersaglio->GetActorLocation();
    const double D = FVector::Dist2D(Centro, Pos);
    const bool bScala = Dopo == EFase::Arrivo;
    const bool bGabbia = bScala && FVector::Dist2D(Centro, FVector(0,7360,0)) < 30.;
    if (bScala && !bGabbia)
    {
        if (FVector::Dist2D(Centro, FVector(0,4100,0)) > 30.) return Stop(TEXT("ko_argano"));
        Evento = TEXT("argano");
    }
    if (bGabbia && S.Fase == EFase::Molo)
    {
        // Il verricello a (0,6820) ha collisione. Passare alla sua destra fra
        // il montante a x=95 e la saetta a x=230 prima di tornare verso il centro.
        const FVector Percorso[] = { FVector(0,3950,Centro.Z), FVector(0,4750,Centro.Z),
            FVector(0,6220,Centro.Z), FVector(158,6600,Centro.Z), FVector(158,6960,Centro.Z) };
        const FVector& Punto = Percorso[S.Tappa];
        const double Tolleranza = S.Tappa >= 3 ? 14. : 85.;
        if (FVector::Dist2D(Pos, Punto) > Tolleranza)
        {
            S.Cammina(P, Input, Punto, S.Tappa == 0, Dt);
            return;
        }
        if (S.Tappa == 1) S.Nota(TEXT("pontile"), Pos, Piano);
        if (++S.Tappa == int32(UE_ARRAY_COUNT(Percorso))) return Avanza(TEXT("verricello"), EFase::Gabbia);
        S.NavT = 0.f;
        return;
    }
    if (D <= 327. && FMath::Abs(Centro.Z - Pos.Z) <= 300. && GM->FocusActor.Get() == Bersaglio)
    {
        // Prima fermarsi e ricontrollare il focus mostrato dal gioco.
        if (P->GetVelocity().Size2D() > 25. || !P->MoveInput.IsNearlyZero() || S.Pausa > 0.f) return;
        Input->InjectInputForAction(P->IA_Interact, FInputActionValue(true));
        ++S.Interazioni;
        S.Nota(Evento, Pos, Piano, D);
        S.Cambia(Dopo, Pos);
        return;
    }
    FVector Meta = Centro;
    if (bGabbia) Meta = FVector(45, 7090, Centro.Z);
    else if (!bDentro && D > 360.) Meta.Y -= 180.;
    S.Cammina(P, Input, Meta, !bGabbia, Dt);
}
#endif
