#include "GolaBakunawa.h"
#include "GolaGameMode.h"
#include "GolaCharacter.h"
#include "GolaFoe.h"
#include "GolaGear.h"
#include "GolaNinna.h"
#include "Animation/SkeletalMeshActor.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/World.h"
#include "TimerManager.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"

extern void GolaGroundRig(ASkeletalMeshActor* SA, float GroundZ);
extern bool GolaArenaAttiva();
extern bool GolaStanzaBossDentro(const FVector& L);
extern FVector GolaStanzaBoss(AGolaGameMode* GM, const FString& Nome, int32 Piano);

extern bool GolaRestiElia(AGolaGameMode*, const FVector&);
extern AActor* GolaLunaBakunawa(AGolaGameMode*, const FVector&);

namespace GolaBakunawa
{
    constexpr int32 Numero = 4;
    static constexpr float QuotaAsse = 5.f;
    static const TCHAR* const Nomi[Numero] = { TEXT("Ada"), TEXT("Nilo"), TEXT("Vera"), TEXT("Ivo") };
    static const FName Incontro(TEXT("Bakunawa.Incontro"));
    static const FName Attesa(TEXT("Bakunawa.Attesa"));
    static const FName Filo(TEXT("Bakunawa.Filo"));
    static const FName Luna(TEXT("Bakunawa.Luna"));

    static FString Segno(int32 I, const TCHAR* Stato)
    {
        return FString::Printf(TEXT("bak_%d_%s"), I, Stato);
    }

    static bool Ha(const AGolaGameMode* GM, int32 I, const TCHAR* Stato)
    {
        return GM->Flags.Contains(Segno(I, Stato));
    }

    bool Fissa(FBossBrain& B)
    {
        if (B.LairFloor != 70) return false;
        // bInTana esclude già sia il sesto piano del blocco sia la caccia.
        B.Floor = B.Dest = 70;
        B.bInTana = true;
        B.bVagante = B.bTraveling = B.bRoaming = B.bCaccia = false;
        B.TravelT = B.RoamT = 0.f;
        return true;
    }

    static bool PianoVero(const AGolaGameMode* GM)
    {
        return GM && GM->CurrentFloor == 70 && !GM->InInterior() && GM->FinFase == 0 && !GolaArenaAttiva();
    }

    static bool Drago(const AGolaGameMode* GM, const AGolaFoe* F)
    {
        return PianoVero(GM) && IsValid(F) && F->bBoss && F->Floor == 70 &&
            GM->Brains.IsValidIndex(F->BrainIdx) && F->BrainIdx == GM->MajorBrainOf(70);
    }

    static FVector CentroTana(AGolaGameMode* GM)
    {
        return GolaStanzaBoss(GM, TEXT("Bakunawa"), 70);
    }

    static FVector Bordo(const FVector& Centro, int32 I)
    {
        return Centro + FRotator(0.f, 45.f + 90.f * I, 0.f).Vector() * 1780.f;
    }

    static void Luce(AActor* Supporto, float Intensita, float Raggio)
    {
        if (!IsValid(Supporto)) return;
        UPointLightComponent* L = NewObject<UPointLightComponent>(Supporto);
        L->SetupAttachment(Supporto->GetRootComponent());
        L->SetAbsolute(false, false, true);
        L->SetCastShadows(false);
        L->SetLightColor(FLinearColor(0.65f, 0.8f, 1.f));
        L->SetIntensity(Intensita);
        L->SetAttenuationRadius(Raggio);
        L->RegisterComponent();
        L->SetWorldLocation(Supporto->GetActorLocation() + FVector(0,0,85));
    }

    static AActor* Figura(AGolaGameMode* GM, int32 I, const FVector& Piedi, float Yaw, bool Statua, bool InPiedi)
    {
        AActor* A = GM->FiguraCitta(FString::Printf(TEXT("Cittadino_%d"), I + 1), Piedi, Yaw,
            InPiedi ? TEXT("Idle") : TEXT("Sit"), true,
            Statua ? FLinearColor(0.19f,0.19f,0.19f) : FLinearColor(0.19f,0.24f,0.32f), 7070 + I);
        if (!A && GM->SphereMesh)
            A = GM->Prop(GM->SphereMesh, Piedi + FVector(0,0,55), FVector(.38f,.38f,1.1f), FLinearColor(.24f,.24f,.24f), false);
        if (!A) return nullptr;
        A->Tags.AddUnique(FName(*Segno(I, TEXT("corpo"))));
        if (Statua)
            if (ASkeletalMeshActor* Rig = Cast<ASkeletalMeshActor>(A))
                Rig->GetSkeletalMeshComponent()->SetPlayRate(0.f);
        return A;
    }

    static FGolaNode& Dialogo(AGolaGameMode* GM, AGolaCharacter* P, const FString& Id,
        const FString& Chi, const FString& Riga)
    {
        GM->CurDlg = FGolaDialogue();
        GM->CurDlg.Id = Id;
        GM->DlgNpc.Empty();
        P->DlgSel = 0;
        GM->DlgNode = 0;
        FGolaNode& N = GM->CurDlg.Nodes.AddDefaulted_GetRef();
        N.Speaker = Chi;
        N.Line = Riga;
        return N;
    }

    static void Opzione(FGolaNode& N, const TCHAR* Azione, const TCHAR* Testo)
    {
        FGolaChoice& C = N.Choices.AddDefaulted_GetRef();
        C.Text = Testo;
        C.Flag = Azione;
    }

    void Ingresso(AGolaGameMode* GM, AGolaCharacter* P, const FVector& Centro)
    {
        if (!PianoVero(GM) || !IsValid(P) || P->HP <= 0.f || !GM->bLairOpen ||
            !GolaStanzaBossDentro(P->GetActorLocation()) || GM->InDialogue()) return;
        AGolaFoe* F = GM->ActiveBoss;
        if (!Drago(GM, F) || F->bDead || F->Tags.Contains(Incontro) || !GM->Brains[F->BrainIdx].bAlive) return;
        F->Tags.Add(Incontro);
        // Il bonus di OnFoeDied non deve cambiare il segno con cui si entra.
        if (GM->World.Onore < 0.f) F->Tags.Add(TEXT("Bakunawa.Duro"));
        F->Tags.Add(Attesa);
        F->bInEvoluzione = true;
        F->GetCharacterMovement()->StopMovementImmediately();
        const FVector Cielo = Centro + FVector(0, 670, 590);
        AActor* Disco = GolaLunaBakunawa(GM, Cielo);
        if (!Disco) Disco = GM->Prop(GM->SphereMesh, Cielo, FVector(3.8f), FLinearColor(.75f,.84f,1.f), false);
        if (Disco)
        {
            Disco->Tags.Add(Luna);
            Luce(Disco, 1800.f, 750.f);
        }
        TArray<TWeakObjectPtr<AActor>> Raggi;
        for (int32 I = 0; I < Numero; ++I)
        {
            // A sinistra i due diretti a ovest, a destra quelli diretti a est.
            // Le identità e i bersagli di Bordo (anche per Onda) restano gli stessi.
            const int32 PostoAsse = (I + Numero - 1) % Numero;
            const FVector AiPiedi = Centro + FVector((PostoAsse - 1.5f) * 235.f, 50, QuotaAsse);
            Figura(GM, I, AiPiedi, -90.f, false, false);
            const FVector Da = AiPiedi + FVector(0,0,105);
            const FVector D = Cielo - Da;
            if (AActor* Raggio = GM->Prop(GM->CylMesh, Da + D * .5, FVector(.022,.022,D.Size() / 100.),
                                          FLinearColor(.7f,.85f,1.f), false))
            {
                Raggio->SetActorRotation(FRotationMatrix::MakeFromZ(D).Rotator());
                Raggio->Tags.Add(Filo);
                Raggio->SetActorHiddenInGame(!Raggi.IsEmpty());
                Raggi.Emplace(Raggio);
            }
        }
        if (!Raggi.IsEmpty())
        {
            // Un solo filo alla volta. Un cambio piano o la chiusura dell'introduzione spegne il giro.
            TWeakObjectPtr<AGolaFoe> Debole = F;
            for (int32 Passo = 1; Passo <= Raggi.Num(); ++Passo)
            {
                FTimerHandle Cambio;
                GM->GetWorldTimerManager().SetTimer(Cambio, [Debole, Raggi, Passo]()
                {
                    if (!Debole.IsValid() || !Debole->Tags.Contains(Attesa)) return;
                    if (Raggi[Passo-1].IsValid()) Raggi[Passo-1]->SetActorHiddenInGame(true);
                    if (Raggi.IsValidIndex(Passo) && Raggi[Passo].IsValid()) Raggi[Passo]->SetActorHiddenInGame(false);
                }, .85f * Passo, false);
            }
        }
        FGolaNode& N = Dialogo(GM, P, TEXT("bak_ingresso"), TEXT("La luna prigioniera"),
            TEXT("Da giorni Bakunawa ruba la luce dagli occhi di quattro Discensori. Uno sviene. Le spire si allentano."));
        Opzione(N, TEXT("ascolta"), TEXT("Avvicinati"));
    }

    bool Recupera(AGolaFoe* F)
    {
        AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(F));
        if (!Drago(GM, F) || F->bDead) return false;
        const FVector Posto = CentroTana(GM) + FVector(0,650,F->GetSimpleCollisionHalfHeight() + 15.f);
        F->SetActorLocation(Posto, false, nullptr, ETeleportType::TeleportPhysics);
        F->GetCharacterMovement()->StopMovementImmediately();
        return true;
    }

    struct FTrattoSpire
    {
        TWeakObjectPtr<AActor> Corpo;
        FVector Da = FVector::ZeroVector;
        FVector A = FVector::ZeroVector;
        FQuat Inizio = FQuat::Identity;
        FQuat Fine = FQuat::Identity;
    };

    struct FUscitaSpire
    {
        FTrattoSpire Tratti[Numero];
        float Tempo = 0.f;
    };

    // Nessun timer di risveglio. Solo il Tick di questo specifico padrone può concludere il movimento.
    static TMap<TWeakObjectPtr<AGolaFoe>, FUscitaSpire> UsciteSpire;
    static constexpr float DurataSpire = 2.4f;

    static void Libera(AGolaGameMode* GM, AGolaFoe* F);

    static void AvanzaSpire(AGolaGameMode* GM, AGolaFoe* F, FUscitaSpire& Uscita)
    {
        if (GM->ActiveBoss != F || F->bDead || !GM->Brains[F->BrainIdx].bAlive ||
            !GM->bLairOpen || GM->InDialogue() || GM->MenuKind > 0 || !F->Tags.Contains(Incontro)) return;
        const AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(GM, 0));
        if (!IsValid(P) || P->HP <= 0.f || P->UIState != 3 || !GolaStanzaBossDentro(P->GetActorLocation())) return;

        // Un fotogramma molto lungo non deve trasformare la liberazione in un salto.
        const float DtSpire = FMath::Clamp(GM->GetWorld()->GetDeltaSeconds(), 0.f, .05f);
        Uscita.Tempo = FMath::Min(DurataSpire, Uscita.Tempo + DtSpire);
        const float T = Uscita.Tempo / DurataSpire;
        const float U = T * T * (3.f - 2.f * T);
        const float Arco = 4.f * U * (1.f - U);
        for (const FTrattoSpire& Tratto : Uscita.Tratti)
        {
            AActor* Corpo = Tratto.Corpo.Get();
            if (!Corpo || Corpo->Tags.Contains(TEXT("Bakunawa.Rientro"))) continue;
            // Una curva verso l'esterno evita il drago. Il breve sollevamento supera la pedana.
            const float Lato = Tratto.A.X < Tratto.Da.X ? -1.f : 1.f;
            const FVector Pos = FMath::Lerp(Tratto.Da, Tratto.A, U) + FVector(Lato * 135.f, 0.f, 38.f) * Arco;
            const FQuat Rot = FQuat::Slerp(Tratto.Inizio, Tratto.Fine, U);
            Corpo->SetActorLocationAndRotation(Pos, Rot);
        }
        if (Uscita.Tempo < DurataSpire) return;
        UsciteSpire.Remove(TWeakObjectPtr<AGolaFoe>(F));
        F->bInEvoluzione = false;
        F->Freeze(.8f);
    }

    bool Attendi(AGolaFoe* F)
    {
        AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(F));
        FUscitaSpire* Uscita = UsciteSpire.Find(TWeakObjectPtr<AGolaFoe>(F));
        if (!Drago(GM, F)) return Uscita != nullptr;
        if (!GolaStanzaBossDentro(F->GetActorLocation()) || F->GetActorLocation().Z < CentroTana(GM).Z - 450.f)
            Recupera(F);
        if (Uscita)
        {
            AvanzaSpire(GM, F, *Uscita);
            return true;
        }
        if (F->Tags.Contains(Attesa))
        {
            if (GM->InDialogue() && (GM->CurDlg.Id == TEXT("bak_ingresso") || GM->CurDlg.Id == TEXT("bak_lanterna"))) return true;
            // Una chiusura esterna del dialogo non deve lasciare il padrone invulnerabile.
            Libera(GM, F);
            return true;
        }
        return !GM->bLairOpen;
    }

    void Onda(AGolaFoe* F, float Raggio)
    {
        if (!F->Tags.Contains(Incontro) || F->Tags.Contains(Attesa) ||
            UsciteSpire.Contains(TWeakObjectPtr<AGolaFoe>(F))) return;
        AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(F));
        if (!Drago(GM, F) || F->bDead) return;
        const FVector Centro = CentroTana(GM);
        for (int32 I = 0; I < Numero; ++I)
        {
            const FName Ferito(*Segno(I, TEXT("ferito")));
            if (F->Tags.Contains(Ferito) || FVector::Dist(Bordo(Centro,I) + FVector(0,0,65), F->GetActorLocation()) > Raggio) continue;
            F->Tags.Add(Ferito);
            GM->Msg(FString::Printf(TEXT("L'onda raggiunge %s. Allontana Bakunawa dai Discensori."), Nomi[I]));
        }
    }

    static void Libera(AGolaGameMode* GM, AGolaFoe* F)
    {
        if (!Drago(GM, F) || F->bDead || GM->ActiveBoss != F || !F->Tags.Contains(Attesa)) return;
        const TWeakObjectPtr<AGolaFoe> Chiave(F);
        if (UsciteSpire.Contains(Chiave)) return;
        const FVector C = CentroTana(GM);
        FUscitaSpire& Uscita = UsciteSpire.Add(Chiave);
        FName Segni[Numero];
        for (int32 I = 0; I < Numero; ++I) Segni[I] = FName(*Segno(I, TEXT("corpo")));
        for (AActor* A : GM->FloorActors)
        {
            if (!IsValid(A) || A->Tags.Contains(TEXT("Bakunawa.Rientro"))) continue;
            if (A->Tags.Contains(Filo)) { A->SetActorHiddenInGame(true); continue; }
            for (int32 I = 0; I < Numero; ++I)
            {
                if (!A->Tags.Contains(Segni[I])) continue;
                FTrattoSpire& Tratto = Uscita.Tratti[I];
                if (Tratto.Corpo.IsValid()) break;
                const FVector Posto = Bordo(C, I);
                Tratto.Corpo = A;
                Tratto.Da = A->GetActorLocation();
                Tratto.Inizio = A->GetActorQuat();
                // L'asse è 5 cm sopra il suolo, il bordo è a quota C.Z.
                // Conserva l'offset del rig o quello del modello di riserva.
                Tratto.A = FVector(Posto.X, Posto.Y, Tratto.Da.Z - QuotaAsse);
                Tratto.Fine = (C - Posto).Rotation().Quaternion();
                A->Tags.AddUnique(FName(TEXT("Bakunawa.Spire")));
                break;
            }
        }
        // Spegne subito i richiami dei fili anche se il giocatore ha saltato il dialogo.
        F->Tags.Remove(Attesa);
    }

    static void Resti(AGolaGameMode* GM, const FVector& Suolo)
    {
        // Il foglio e la sua luce sono di GolaNinna. Qui solo Elia e il manico.
        if (AActor* Elia = GM->FiguraCitta(TEXT("Scheletro_Sale"), Suolo, -90.f, TEXT("Sit"), false,
                                         FLinearColor(.28f,.22f,.13f), 7065))
        {
            if (ASkeletalMeshActor* Rig = Cast<ASkeletalMeshActor>(Elia))
            {
                USkeletalMeshComponent* Parte = Rig->GetSkeletalMeshComponent();
                if (UAnimSingleNodeInstance* Posa = Parte->GetSingleNodeInstance())
                {
                    Parte->SetPosition(FMath::Max(0.f, Posa->GetLength() - .02f), false);
                    Parte->SetPlayRate(0.f);
                }
            }
        }
        if (GolaRestiElia(GM, Suolo)) return;
        GM->Prop(GM->CubeMesh, Suolo + FVector(16,-35,7), FVector(.15,.09,.015), FLinearColor(.95f,.77f,.3f), false);
        for (int32 I : {-1, 1})
            GM->Prop(GM->CylMesh, Suolo + FVector(42 + 8*I,-30,6), FVector(.02,.02,.12), FLinearColor(.4f,.24f,.1f), false);
        if (AActor* Manico = GM->Prop(GM->CylMesh, Suolo + FVector(42,-30,12),
                                     FVector(.02,.02,.18), FLinearColor(.4f,.24f,.1f), false))
            Manico->SetActorRotation(FRotator(90,0,0));
    }

    static bool Dopo(const AGolaGameMode* GM)
    {
        if (!PianoVero(GM) || !GM->Flags.Contains(TEXT("bak_vinto"))) return false;
        const int32 B = GM->MajorBrainOf(70);
        return GM->Brains.IsValidIndex(B) && !GM->Brains[B].bAlive;
    }

    static void Soccorso(AGolaGameMode* GM)
    {
        if (!GM->Flags.Contains(TEXT("pagina_19"))) return;
        for (AActor* A : GM->FloorActors)
        {
            if (!IsValid(A) || !A->Tags.Contains(TEXT("Bakunawa.Rientro")) || A->Tags.Contains(TEXT("Bakunawa.Aiuto"))) continue;
            for (int32 I = 0; I < Numero; ++I)
            {
                if (Ha(GM,I,TEXT("deciso")) || !A->Tags.Contains(FName(*Segno(I,TEXT("corpo"))))) continue;
                A->Tags.Add(TEXT("Bakunawa.Aiuto"));
                GM->Interactables.Add({A, Segno(I, TEXT("aiuto")), FString::Printf(TEXT("%s — Soccorri"), Nomi[I])});
                break;
            }
        }
    }

    void Piano(AGolaGameMode* GM)
    {
        // ClearFloor distrugge il vecchio padrone prima del nuovo Piano, anche tornando al 70.
        for (auto ItSpire = UsciteSpire.CreateIterator(); ItSpire; ++ItSpire)
            if (!ItSpire.Key().IsValid()) ItSpire.RemoveCurrent();
        if (!GM || GM->InInterior() || GolaArenaAttiva()) return;
        if (GM->CurrentFloor >= 81 && GM->CurrentFloor <= 90 && GM->Flags.Contains(TEXT("bak_ventre")))
        {
            GM->bMappaPiano = true;
            for (uint8& Casella : GM->Seen) Casella = 1;
        }
        if (!Dopo(GM) || !GM->Walk(GM->Lair)) return;
        for (AActor* A : GM->FloorActors)
            if (IsValid(A) && A->Tags.Contains(TEXT("Bakunawa.Rientro"))) return;

        const FVector C = GM->TileToWorld(GM->Lair);
        // Il rientro di OnFoeDied porta sulla casella Lair, fuori dalla stanza separata.
        // Il diario può avere già registrato il foglio in un salvataggio precedente.
        for (const FInteractable& It : GM->Interactables)
        {
            if (It.Kind != TEXT("pagina:19") || !IsValid(It.Actor)) continue;
            Resti(GM, It.Actor->GetActorLocation() + FVector(0,55,-8));
            break;
        }
        for (int32 I = 0; I < Numero; ++I)
        {
            const bool Grigio = Ha(GM, I, TEXT("abbandono"));
            if (Ha(GM, I, TEXT("deciso")) && !Grigio) continue;
            const FVector Piedi = C + FRotator(0, I * 90.f + 45.f, 0).Vector() * FMath::Min(130.f, GM->Tile * .42f);
            AActor* A = nullptr;
            for (AActor* Corpo : GM->FloorActors)
            {
                if (!IsValid(Corpo) || !Corpo->Tags.Contains(TEXT("Bakunawa.Spire")) ||
                    !Corpo->Tags.Contains(FName(*Segno(I, TEXT("corpo"))))) continue;
                A = Corpo;
                A->SetActorLocationAndRotation(Piedi, FRotator(0, I * 90.f + 225.f, 0));
                if (ASkeletalMeshActor* Rig = Cast<ASkeletalMeshActor>(A)) GolaGroundRig(Rig, Piedi.Z);
                else A->SetActorLocation(Piedi + FVector(0,0,55));
                break;
            }
            if (!A) A = Figura(GM, I, Piedi, I * 90.f + 225.f, Grigio, Grigio);
            if (!A) continue;
            A->Tags.Add(TEXT("Bakunawa.Rientro"));
        }
        Soccorso(GM);
    }

    void Vittoria(AGolaGameMode* GM, AGolaFoe* F)
    {
        if (!Drago(GM, F) || !F->bDead || !F->Tags.Contains(Incontro) || !GM->bLairOpen ||
            !GolaStanzaBossDentro(F->GetActorLocation()) || GM->Flags.Contains(TEXT("bak_vinto"))) return;
        // La morte ordinaria aggiorna il brain e posa il foglio. Recupero solo per nomi evoluti non riconosciuti.
        if (GM->Brains[F->BrainIdx].bAlive)
        {
            GM->Brains[F->BrainIdx].bAlive = false;
            GolaIndiziPiano(GM);
        }
        GM->Flags.Add(TEXT("bak_vinto"));
        // Fissa la diramazione una volta sola. Cambiare piano non cambia le offerte.
        if (F->Tags.Contains(TEXT("Bakunawa.Duro"))) GM->Flags.Add(TEXT("bak_duro"));
        for (int32 I = 0; I < Numero; ++I)
            if (F->Tags.Contains(FName(*Segno(I, TEXT("ferito"))))) GM->Flags.Add(Segno(I, TEXT("ferito")));
        for (AActor* A : GM->FloorActors)
        {
            if (!IsValid(A) || !A->Tags.Contains(Luna)) continue;
            A->SetActorLocation(CentroTana(GM) + FVector(0,0,850));
            if (UPointLightComponent* L = A->FindComponentByClass<UPointLightComponent>())
            {
                L->SetAttenuationRadius(3400.f);
                L->SetIntensity(26000.f);
            }
            break;
        }
        GM->ShowArea(TEXT("Bakunawa"), TEXT("Riprenditela. E prenditi anche lui: pesa troppo."));
        Piano(GM);
        GM->SaveGame(TEXT("bak_vinto"));
        GM->Msg(TEXT("Da qualche parte, in basso, qualcosa si gira nel sonno. La luna rivela le ossa di un Discensore di rango S. Cerca il foglio vicino alla tana."));
    }

    static void Offri(AGolaGameMode* GM, AGolaCharacter* P, int32 I)
    {
        const bool Duro = GM->Flags.Contains(TEXT("bak_duro"));
        const bool Acqua = P->AcquaBenedetta > 0;
        const FString Riga = Ha(GM,I,TEXT("ferito")) ? TEXT("L'onda mi ha raggiunto. ") : TEXT("");
        const bool Placca = !GM->Flags.Contains(TEXT("bak_placca"));
        const TCHAR* Richiesta = Placca ? TEXT("Hai finito l’acqua. Dammi il colpo di grazia. La placca è per mia madre.")
                                         : TEXT("Non hai più acqua. Ti prego, dammi il colpo di grazia.");
        FGolaNode& N = Dialogo(GM, P, Segno(I, TEXT("scelta")), Nomi[I],
            Riga + (!Duro && !Acqua ? Richiesta
                 : TEXT("Non vedo più. Una fiasca d’acqua benedetta impedirà il Grigiore.")));
        if (!Duro)
        {
            if (Acqua) Opzione(N, TEXT("dono"), TEXT("Dai una fiasca senza chiedere nulla"));
            else Opzione(N, TEXT("grazia"), Placca ? TEXT("Accogli la richiesta e prendi la placca") : TEXT("Accogli la richiesta"));
        }
        else
        {
            if (Acqua) Opzione(N, TEXT("prezzo"), TEXT("Chiedi tutto in cambio di una fiasca"));
            Opzione(N, TEXT("tempio"), TEXT("Affida al Tempio con la Pietra del Ritorno"));
            Opzione(N, TEXT("abbandono"), TEXT("Prendi gli averi e vai via"));
        }
        Opzione(N, TEXT("attendi"), TEXT("Decidi più tardi"));
    }

    static void Bottino(AGolaGameMode* GM, AGolaCharacter* P, int32 I)
    {
        // Le armi non hanno un campo rango. Usa la fascia di piani della Gilda.
        TArray<const FGolaArmaDef*> ArmiB;
        for (const FGolaArmaDef& D : FGolaGear::Armi())
            if (D.bCatalogo && D.PianoMin > GM->RankMaxFloor(EGuildRank::C) && D.PianoMin <= GM->RankMaxFloor(EGuildRank::B))
                ArmiB.Add(&D);
        const FString Nome = ArmiB.Num() ? ArmiB[I % ArmiB.Num()]->Nome :
            FString(I % 2 ? TEXT("Arco del Vento") : TEXT("Lama Sacrata"));
        (P->Armi.Num() < 30 ? P->Armi : GM->BauleArmi).Add(FGolaGear::Nuova(Nome));
        if (const FGolaAccessorio* Pietra = FGolaGear::Accessorio(I % 2 ? TEXT("Rubino") : TEXT("Zaffiro")))
            P->Borsa.Add(*Pietra);
        P->Monete += 250;
        GM->Flags.Add(TEXT("bak_ventre"));
    }

    static bool Decidi(AGolaGameMode* GM, AGolaCharacter* P, int32 I, const FString& Azione)
    {
        if (!Dopo(GM) || !GM->Flags.Contains(TEXT("pagina_19")) || Ha(GM,I,TEXT("deciso"))) return false;
        const bool Duro = GM->Flags.Contains(TEXT("bak_duro"));
        const bool Acqua = Azione == TEXT("dono") || Azione == TEXT("prezzo");
        const bool Preda = Azione == TEXT("prezzo") || Azione == TEXT("abbandono");
        if (Duro ? !(Preda || Azione == TEXT("tempio")) :
            !(Azione == TEXT("dono") || (Azione == TEXT("grazia") && P->AcquaBenedetta == 0))) return false;
        if ((Acqua && P->AcquaBenedetta < 1) || (Preda && P->Monete > MAX_int32 - 250)) return false;
        GM->Flags.Add(Segno(I, TEXT("deciso")));
        GM->Flags.Add(Segno(I, *Azione));
        if (Acqua) --P->AcquaBenedetta;
        if (Preda) Bottino(GM, P, I);
        FString Risposta;
        if (Azione == TEXT("dono"))
        {
            GM->Flags.Add(TEXT("bak_benedizione"));
            Risposta = TEXT("«Non riportarci su, ci metterebbero in custodia. Scendiamo all'Ultima Lanterna.» La benedizione attenua il Vuoto fino all'ottantesimo piano.");
        }
        else if (Azione == TEXT("prezzo"))
        {
            if (!GM->Flags.Contains(TEXT("bak_voce"))) GM->SpreadRumor(TEXT("gilda"), TEXT("Quello che si fa pagare l'acqua"));
            GM->Flags.Add(TEXT("bak_voce"));
            Risposta = TEXT("Ricevi monete, arma, gemma e mappa del Ventre. Nessuno ti ringrazia.");
        }
        else if (Azione == TEXT("grazia"))
        {
            if (!GM->Flags.Contains(TEXT("bak_placca")))
            {
                GM->Flags.Add(TEXT("bak_placca"));
                GM->Materials.FindOrAdd(TEXT("Placca per la madre"))++;
                GM->FadeNero(2.f, TEXT("Una placca nella tua mano. Il silenzio."));
            }
            else GM->FadeNero(2.f, TEXT("Il silenzio."));
        }
        else if (Azione == TEXT("tempio"))
            Risposta = TEXT("Alla Pietra del Ritorno potrai portarli a Soglia come lumi.");
        else Risposta = TEXT("Prendi gli averi. La luce negli occhi si fa grigia.");
        GM->SaveGame(TEXT("bak_scelta"));
        if (!Risposta.IsEmpty()) GM->Msg(Risposta);
        return true;
    }


    static AActor* Vicino(AGolaGameMode* GM, AGolaCharacter* P, const FString& K)
    {
        AActor* A = GM->FocusActor.Get();
        if (!IsValid(A) || A->IsHidden()) return nullptr;
        const FVector Delta = A->GetActorLocation() - P->GetActorLocation();
        if (Delta.Size2D() > 340.f || FMath::Abs(Delta.Z) > 300.f) return nullptr;
        for (const FInteractable& It : GM->Interactables)
            if (It.Actor == A && It.Kind == K) return A;
        return nullptr;
    }

    static bool UltimaLanterna(const AGolaGameMode* GM)
    {
        return GM && GM->CurrentFloor == 80 && GM->AvampostoN == 4 && GM->InteriorKind == TEXT("avamposto") &&
            GM->Flags.Contains(TEXT("bak_vinto")) && !GolaArenaAttiva();
    }

    void Campo(AGolaGameMode* GM)
    {
        if (!UltimaLanterna(GM)) return;
        for (int32 I = 0; I < Numero; ++I)
        {
            if (!Ha(GM,I,TEXT("dono")) && !Ha(GM,I,TEXT("prezzo"))) continue;
            const FString K = Segno(I, TEXT("campo"));
            if (GM->Interactables.ContainsByPredicate([&K](const FInteractable& It)
                { return It.Kind == K && IsValid(It.Actor); })) continue;
            const FVector Piedi = GM->InteriorReturn + FVector((I + 2) * 200,600,0);
            if (AActor* A = Figura(GM, I, Piedi, -90.f, false, true))
            {
                GM->InteriorActors.AddUnique(A);
                GM->Interactables.Add({A, K, FString::Printf(TEXT("%s — Parla"), Nomi[I])});
            }
        }
    }

    float Vuoto(const AGolaCharacter* P, float Quantita)
    {
        if (!IsValid(P) || Quantita <= 0.f) return Quantita;
        const AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(P));
        return GM && GM->CurrentFloor >= 70 && GM->CurrentFloor <= 80 && !GM->InInterior() && !GolaArenaAttiva() &&
            GM->Flags.Contains(TEXT("bak_benedizione")) ? Quantita * .9f : Quantita;
    }

    bool Usa(AGolaGameMode* GM, const FString& K, AGolaCharacter* P)
    {
        if (!GM || !IsValid(P) || P->HP <= 0.f || GM->InDialogue() || GM->FinFase != 0 ||
            !GM->Flags.Contains(TEXT("bak_vinto")) || GolaArenaAttiva()) return false;
        if (K == TEXT("pagina:19") && Dopo(GM))
        {
            // GolaNinna verifica il bersaglio, nasconde il foglio e assegna l'esperienza una volta.
            const bool Nuova = !GM->Flags.Contains(TEXT("pagina_19"));
            if (!Vicino(GM,P,K)) return true;
            const bool Letta = GolaIndizioUsa(GM,K,P);
            if (Nuova && Letta && GM->Flags.Contains(TEXT("pagina_19")))
            {
                Soccorso(GM);
                GM->SaveGame(TEXT("bak_foglio"));
                GM->Msg(TEXT("I quattro Discensori respirano ancora. Puoi soccorrerli alla tana."));
            }
            return true;
        }
        if (K.StartsWith(TEXT("bak_")))
        {
            if (!Vicino(GM,P,K)) return true;
            for (int32 I = 0; I < Numero; ++I)
            {
                if (K == Segno(I,TEXT("aiuto")) && Dopo(GM) && GM->Flags.Contains(TEXT("pagina_19")) &&
                    !Ha(GM,I,TEXT("deciso")))
                {
                    Offri(GM,P,I);
                    return true;
                }
                if (K == Segno(I,TEXT("campo")) && UltimaLanterna(GM))
                {
                    if (Ha(GM,I,TEXT("dono")))
                    {
                        FGolaNode& N = Dialogo(GM,P,TEXT("bak_grazie"),Nomi[I],
                            TEXT("Grazie per l’acqua. Nel Ventre i graffi di pugnale sono sempre più in alto. Qualcuno sta crescendo."));
                        Opzione(N,TEXT("chiudi"),TEXT("Saluta"));
                    }
                    else if (Ha(GM,I,TEXT("prezzo"))) GM->Msg(TEXT("Ti riconosce e si volta. Non ti rivolge la parola."));
                    return true;
                }
            }
            return true;
        }
        if (K == TEXT("return") && Dopo(GM) && Vicino(GM,P,K))
        {
            int32 Consegnati = 0;
            for (int32 I = 0; I < Numero; ++I)
            {
                if (!Ha(GM,I,TEXT("tempio")) || Ha(GM,I,TEXT("lume"))) continue;
                GM->Flags.Add(Segno(I,TEXT("lume")));
                ++Consegnati;
            }
            if (Consegnati)
            {
                P->Monete += FMath::Min(150 * Consegnati, MAX_int32 - FMath::Max(0, P->Monete));
                GM->Msg(TEXT("Il medico della peste prende in consegna i lumi. Ti lascia un sacchetto d'oro."));
            }
            // La Pietra mantiene il suo salvataggio e il trasferimento ordinario a Soglia.
        }
        if (GM->CurrentFloor == 0 && !GM->InInterior())
        {
            if (K == TEXT("temple") || K == TEXT("door:temple"))
            {
                FString Elenco;
                for (int32 I = 0; I < Numero; ++I)
                    if (Ha(GM,I,TEXT("lume")))
                    {
                        if (!Elenco.IsEmpty()) Elenco += TEXT(", ");
                        Elenco += Nomi[I];
                    }
                if (!Elenco.IsEmpty()) GM->Msg(TEXT("Registro della Fiamma — ") + Elenco);
            }
            if ((K == TEXT("guild") || K == TEXT("door:guild")) && GM->Flags.Contains(TEXT("bak_voce")))
                GM->Msg(TEXT("Alla Gilda sussurrano «Quello che si fa pagare l'acqua»."));
        }
        return false;
    }

    bool Scelta(AGolaGameMode* GM, int32 Indice)
    {
        if (!GM || !GM->InDialogue() || !GM->CurDlg.Id.StartsWith(TEXT("bak_"))) return false;
        if (!GM->CurDlg.Nodes.IsValidIndex(GM->DlgNode)) return true;
        const auto& Voci = GM->CurDlg.Nodes[GM->DlgNode].Choices;
        if (!Voci.IsValidIndex(Indice)) return true;
        const FString Id = GM->CurDlg.Id;
        const FString Azione = Voci[Indice].Flag;
        GM->DlgNode = -1;
        AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(GM,0));
        if (!IsValid(P) || P->HP <= 0.f || !PianoVero(GM)) return true;
        if (Id == TEXT("bak_ingresso") || Id == TEXT("bak_lanterna"))
        {
            AGolaFoe* F = GM->ActiveBoss;
            if (!Drago(GM,F) || F->bDead || !F->Tags.Contains(Attesa) || !GM->bLairOpen ||
                !GolaStanzaBossDentro(P->GetActorLocation())) return true;
            if (Id == TEXT("bak_ingresso") && Azione == TEXT("ascolta"))
            {
                FGolaNode& N = Dialogo(GM,P,TEXT("bak_lanterna"),Nomi[0],
                    TEXT("Le labbra si muovono senza voce. «La lanterna…» Bakunawa si volta verso di te."));
                Opzione(N,TEXT("combatti"),TEXT("Affronta Bakunawa"));
            }
            else if (Id == TEXT("bak_lanterna") && Azione == TEXT("combatti"))
            {
                Libera(GM,F);
                P->IFrames = FMath::Max(P->IFrames, .8f);
            }
            return true;
        }
        if (Azione == TEXT("attendi")) { GM->FocusActor.Reset(); return true; }
        for (int32 I = 0; I < Numero; ++I)
        {
            if (Id != Segno(I,TEXT("scelta"))) continue;
            AActor* A = Vicino(GM,P,Segno(I,TEXT("aiuto")));
            if (!A || !Decidi(GM,P,I,Azione)) return true;
            A->SetActorHiddenInGame(true);
            A->SetActorEnableCollision(false);
            GM->FocusActor.Reset();
            break;
        }
        return true;
    }
}
