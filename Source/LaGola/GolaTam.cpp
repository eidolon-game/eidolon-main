#include "GolaTam.h"
#include "GolaTamRegole.h"
#include "GolaFoe.h"
#include "GolaGameMode.h"
#include "GolaNPC.h"
#include "TimerManager.h"

extern bool GolaArenaAttiva();

namespace GolaTam
{
    static bool Risolto(const AGolaGameMode& GM)
    {
        if (GM.Flags.Contains(TEXT("tam_cronomante_fine")) || GM.Flags.Contains(TEXT("ucciso_Cronomante")))
            return true;
        // I salvataggi più vecchi possono avere solo BossAlive.
        for (const FBossBrain& B : GM.Brains)
            if (!B.bAlive && GM.Bosses.IsValidIndex(B.Index) &&
                GM.Bosses[B.Index].Name == TEXT("Cronomante Cieco"))
                return true;
        return false;
    }

    static void Ritira(AGolaGameMode& GM, FGolaNpcState* Tam, bool Fine)
    {
        // Anche la routine serale di Sela è salvata nella partita.
        if (FGolaNpcState* Sela = GM.NpcById(TEXT("sela")))
        {
            auto Correggi = [Fine](FString& Azione)
            {
                if (Azione == TEXT("parla con Tam") || (Fine && Azione == TEXT("aspetta Tam")))
                    Azione = Fine ? TEXT("siede sulla soglia di casa") : TEXT("aspetta Tam");
            };
            Correggi(Sela->Doing);
            for (FNpcRoutineStep& Passo : Sela->Routine) Correggi(Passo.Doing);
        }
        if (Tam)
        {
            Tam->bLeftTown = true;
            if (Fine) Tam->bAlive = false;
            Tam->Place = TEXT("assente");
            Tam->Doing = Fine ? TEXT("Nel Tempo Rotto ha trovato la strada.") : TEXT("Non è tornato.");
            if (Tam->Routine.Num() != 1 || Tam->Routine[0].Place != Tam->Place ||
                Tam->Routine[0].Doing != Tam->Doing)
            {
                Tam->Routine.Reset();
                FNpcRoutineStep& Via = Tam->Routine.AddDefaulted_GetRef();
                Via.H0 = 0.f;
                Via.H1 = 24.f;
                Via.Place = Tam->Place;
                Via.Doing = Tam->Doing;
            }
        }
        for (AActor* Corpo : { GM.NpcActors.FindRef(TEXT("tam")), GM.NpcRigs.FindRef(TEXT("tam")) })
        {
            if (!IsValid(Corpo)) continue;
            Corpo->SetActorHiddenInGame(true);
            Corpo->SetActorEnableCollision(false);
        }

        // Chiude l'eventuale ricerca sui muri senza inventare esiti né ricompense.
        if (!GM.Flags.Contains(TEXT("tam_muri_fine")))
        {
            for (auto It = GM.Flags.CreateIterator(); It; ++It)
                if (It->StartsWith(TEXT("stof:tam_muri="))) It.RemoveCurrent();
            GM.Flags.Add(TEXT("tam_muri_fine"));
        }
        if (GM.CurrentFloor != 0) return;
        GM.Interactables.RemoveAll([](const FInteractable& It)
        {
            if (It.Kind == TEXT("npc_tam")) return true;
            if (It.Kind != TEXT("sto_npc:tam_muri:tam_notte")) return false;
            if (IsValid(It.Actor)) It.Actor->Destroy();
            return true;
        });
    }

    void Aggiorna(AGolaGameMode* GM, bool bNotteTrascorsa)
    {
        if (!IsValid(GM)) return;
        FGolaNpcState* Tam = GM->NpcById(TEXT("tam"));
        auto& Segni = GM->Flags;
        const FString Decisione = GM->World.Decisions.FindRef(TEXT("tam"));
        const bool Stalla = Decisione == TEXT("A") || (Decisione.IsEmpty() && Segni.Contains(TEXT("dec_tam_A")));
        const bool Accompagnato = Decisione == TEXT("B") || (Decisione.IsEmpty() && Segni.Contains(TEXT("dec_tam_B")));
        const bool Perso = Segni.Contains(TEXT("tam_morto"));
        const bool Fine = Risolto(*GM);
        const bool Via = Segni.Contains(TEXT("tam_sceso_notte"));

        // npc_quest veniva impostato anche annullando la decisione con "Non ora".
        if (Stalla || Accompagnato || Perso || Fine || Via) Segni.Add(TEXT("tam_quest"));
        else if (!GM->InDialogue()) Segni.Remove(TEXT("tam_quest"));

        if (Fine || Perso || Via)
        {
            Ritira(*GM, Tam, Fine);
            return;
        }
        if (GM->InDialogue() && !bNotteTrascorsa) return;
        if (Regole::Parte(Regole::Salvato(Stalla, Accompagnato, Tam && Tam->bAlive, Perso),
                          Via, GM->DeepestFloor, GM->World.Hour, bNotteTrascorsa))
        {
            Segni.Add(TEXT("tam_sceso_notte"));
            Ritira(*GM, Tam, false);
        }
    }

    bool Parla(AGolaGameMode* GM, const FString& Id)
    {
        if (!IsValid(GM) || GM->CurrentFloor != 0 || GM->InDialogue() || Id != TEXT("sela")) return false;
        const FGolaNpcState* Sela = GM->NpcById(Id);
        if (!Sela || !Sela->bAlive || Sela->bLeftTown || Sela->Place == TEXT("assente")) return false;
        Aggiorna(GM);
        const auto& Segni = GM->Flags;
        const bool Consegna = Segni.Contains(TEXT("tam_ciondolo")) && !Segni.Contains(TEXT("tam_ciondolo_reso"));
        if (!Consegna && !Regole::Letto(Segni.Contains(TEXT("tam_sceso_notte")),
                                        Segni.Contains(TEXT("tam_sela_letto")), Risolto(*GM))) return false;

        FGolaDialogue Scena;
        Scena.Id = TEXT("tam_sela");
        FGolaNode& Nodo = Scena.Nodes.AddDefaulted_GetRef();
        Nodo.Speaker = TEXT("Sela");
        FGolaChoice& Scelta = Nodo.Choices.AddDefaulted_GetRef();
        if (Consegna)
        {
            Nodo.Line = TEXT("Quel ciondolo… Gliel'ho legato io al collo. Ti ha detto qualcosa?");
            Scelta.Text = TEXT("«L'ho trovata, la strada.» (Le restituisci il ciondolo.)");
            Scelta.Flag = TEXT("tam_ciondolo_reso");
            Scelta.Next = 1;
            FGolaNode& Risposta = Scena.Nodes.AddDefaulted_GetRef();
            Risposta.Speaker = TEXT("Sela");
            Risposta.Line = TEXT("(Chiude il pugno sul ciondolo.) Da piccolo mi faceva lasciare il lume alla finestra. Per trovare la strada. Ora posso spegnerlo.");
            FGolaChoice& Fine = Risposta.Choices.AddDefaulted_GetRef();
            Fine.Text = TEXT("(Le siedi accanto.)");
            Fine.Next = -1;
        }
        else
        {
            Nodo.Line = TEXT("Il letto di Tam è vuoto. È sceso nella Gola di notte, senza svegliarmi.");
            if (Segni.Contains(TEXT("tam_amico"))) Nodo.Line += TEXT(" Sotto la tua porta ha lasciato un disegno. Una culla, dentro tanti cerchi.");
            Scelta.Text = TEXT("Se lo trovo, gli dico che lo aspetti.");
            Scelta.Flag = TEXT("tam_sela_letto");
            Scelta.Next = -1;
        }
        GM->CurDlg = MoveTemp(Scena);
        GM->DlgNpc = Id;
        GM->DlgNode = 0;
        GM->NpcPlay(Id, TEXT("Talk"));
        return true;
    }

    static bool Cronomante(const AGolaGameMode* GM, const AGolaFoe* F)
    {
        if (!IsValid(GM) || !IsValid(F) || !F->bMini || F->bPhantom) return false;
        return Regole::Incontro(GM->CurrentFloor, F->Floor, F->bMini, F->bDead, GolaArenaAttiva(),
            F->BossName == TEXT("Cronomante Cieco") || F->BossName == TEXT("Cronomante che Vede") ||
            F->BossName == TEXT("Cronomante che Ricorda"));
    }

    bool GiaCaduto(const AGolaGameMode* GM, const AGolaFoe* F)
    {
        return Cronomante(GM, F) && Risolto(*GM);
    }

    static void Battuta(AGolaGameMode* GM, float Ritardo, FString Riga)
    {
        if (Ritardo == 0.f)
        {
            GM->ShowArea(TEXT("Tam"), Riga);
            return;
        }
        FTimerHandle Timer;
        TWeakObjectPtr<AGolaGameMode> Debole = GM;
        GM->GetWorldTimerManager().SetTimer(Timer, [Debole, Riga = MoveTemp(Riga)]()
        {
            AGolaGameMode* Mondo = Debole.Get();
            if (Mondo && Mondo->CurrentFloor == 75 && Mondo->AreaTitle == TEXT("Tam") &&
                Mondo->Flags.Contains(TEXT("tam_cronomante_fine")) && !GolaArenaAttiva())
                Mondo->ShowArea(TEXT("Tam"), Riga);
        }, Ritardo, false);
    }

    bool Caduta(AGolaGameMode* GM, const AGolaFoe* F)
    {
        if (!Cronomante(GM, F)) return false;
        if (Risolto(*GM)) return true;
        Aggiorna(GM, true);
        auto& Segni = GM->Flags;
        const bool Riconosce = Segni.Contains(TEXT("tam_sceso_notte")) && !Segni.Contains(TEXT("tam_morto"));
        Segni.Add(TEXT("tam_cronomante_fine"));
        Segni.Add(TEXT("tam_ciondolo"));
        if (Riconosce) Segni.Add(TEXT("tam_clessidra"));
        Ritira(*GM, GM->NpcById(TEXT("tam")), true);
        Segni.Add(TEXT("tam_quest"));

        // Il bottino è già in borsa anche se il giocatore lascia il piano durante la scena.
        float Attesa = 0.f;
        if (Riconosce)
        {
            Battuta(GM, 0.f, TEXT("Sei tu. Mi hai tenuto fuori una volta."));
            Battuta(GM, 3.5f, TEXT("Adesso mi hai fatto uscire."));
            Battuta(GM, 6.5f, TEXT("Grazie: qui non finisce mai, e fa male."));
            Attesa = 10.f;
        }
        Battuta(GM, Attesa, TEXT("In questa porti la luce fino in fondo."));
        Battuta(GM, Attesa + 3.5f, TEXT("Diglielo a Sela… che l'ho trovata, la strada."));
        const FString Bottino = Riconosce ? TEXT("Ciondolo di Sela e Clessidra di Tam") : TEXT("Ciondolo di Sela");
        GM->Msg(Riconosce ? TEXT("Hai raccolto il ciondolo di Sela e la Clessidra di Tam.")
                          : TEXT("Hai raccolto il ciondolo di Sela."));
        Battuta(GM, Attesa + 7.5f, Bottino);
        return true;
    }
}
