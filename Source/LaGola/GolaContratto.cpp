#include "GolaContratto.h"
#include "GolaGameMode.h"
#include "GolaCharacter.h"
#include "GolaNPC.h"
#include "Kismet/GameplayStatics.h"

namespace GolaContratto
{
    static bool Presente(AGolaGameMode* GM)
    {
        if (!GM || GM->CurrentFloor != 0 || GM->FinFase != 0 || GM->bInPrison || GM->MenuKind != 0
            || !GolaContrattoRitorno(GM->Flags, GM->DeepestFloor)) return false;
        const FGolaNpcState* Fabbro = GM->NpcById(TEXT("brannoc"));
        if (!Fabbro || !Fabbro->bAlive || Fabbro->bLeftTown || Fabbro->Place == TEXT("assente")
            || Fabbro->Doing == TEXT("dorme")) return false;
        if (GM->InInterior() && (GM->InteriorKind != TEXT("smith") || Fabbro->Place != TEXT("fucina"))) return false;

        // anniversario: l'esito anniv_partito lascia sette giorni per salutare il fabbro.
        const FString Partenza = TEXT("stodopo:brannoc_parte=");
        for (const FString& Chiave : GM->Flags)
        {
            if (!Chiave.StartsWith(Partenza)) continue;
            const int32 Giorno = FCString::Atoi(*Chiave.Mid(Partenza.Len()));
            if (Giorno > 0 && GM->World.Day >= Giorno) return false;
        }
        return true;
    }

    static bool Menu(const AGolaGameMode* GM)
    {
        if (GM->CurDlg.Id == TEXT("npc_brannoc"))
            return GM->DlgNpc == TEXT("brannoc") && !GM->InInterior();
        return GM->InteriorKind == TEXT("smith")
            && (GM->CurDlg.Id == TEXT("brannoc") || GM->CurDlg.Id == TEXT("brannoc_banco"));
    }

    static void Chiudi(AGolaGameMode* GM)
    {
        GM->DlgNode = -1;
        GM->DlgNpc.Empty();
        GM->CurDlg = FGolaDialogue();
    }

    static void Inizio(AGolaGameMode* GM)
    {
        if (AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(GM, 0))) P->DlgSel = 0;
    }
}

void GolaContrattoVoce(AGolaGameMode* GM)
{
    if (!GM || GM->CurDlg.Nodes.IsEmpty()) return;
    if (!GolaContratto::Menu(GM) || !GolaContratto::Presente(GM)) return;
    TArray<FGolaChoice>& Voci = GM->CurDlg.Nodes[0].Choices;
    if (Voci.ContainsByPredicate([](const FGolaChoice& Voce) { return Voce.Flag == TEXT("t4_apri"); })) return;
    FGolaChoice Leggi;
    Leggi.Text = GM->Flags.Contains(TEXT("patto_contratto"))
        ? TEXT("Rileggiamo il contratto di Vorrmund.") : TEXT("Mi mostri il contratto di Vorrmund?");
    Leggi.Flag = TEXT("t4_apri");
    // Tieni al loro posto riparazione ed evoluzione. In città lascia in coda il saluto.
    Voci.Insert(Leggi, GM->CurDlg.Id == TEXT("brannoc") ? Voci.Num() : FMath::Max(0, Voci.Num() - 1));
}

bool GolaContrattoUsa(AGolaGameMode* GM, const FString& K)
{
    if (!GM || GM->InDialogue() || GM->MenuKind != 0 || GM->FinFase != 0 || GM->bInPrison) return false;
    if (K == TEXT("avv:0") && GM->InteriorKind == TEXT("avamposto") && GM->AvampostoN == 2
        && GM->CurrentFloor == 40)
    {
        // La voce del campo rimane. Ascoltarla non è un requisito e non segna il contratto come letto.
        GM->Msg(GM->AvampostoVoce(0) + TEXT(" Un nano abbassa la voce. «Il bisnonno di Brannock fuse una campana ")
            TEXT("senza batacchio per un re umano. Da quando ha sposato Ysolde, a Vorrmund il suo nome non si dice più.»"));
        return true;
    }
    if (K != TEXT("smith") || GM->InteriorKind != TEXT("smith")
        || GM->Flags.Contains(TEXT("act_repair")) || GM->Flags.Contains(TEXT("act_evolve"))
        || !GolaContratto::Presente(GM)) return false;

    const bool bPrima = !GM->Flags.Contains(TEXT("brannoc_seen"));
    GM->StartDialogue(bPrima ? TEXT("brannoc") : TEXT("brannoc_banco"));
    if (!GM->InDialogue()) return false;
    if (bPrima) GM->Flags.Add(TEXT("brannoc_seen"));
    GM->DlgNpc.Empty();
    GolaContrattoVoce(GM);
    GolaContratto::Inizio(GM);
    return true;
}

bool GolaContrattoScelta(AGolaGameMode* GM, int32 Indice)
{
    if (!GM || !GM->CurDlg.Nodes.IsValidIndex(GM->DlgNode)) return false;
    const FGolaNode& Nodo = GM->CurDlg.Nodes[GM->DlgNode];
    if (!Nodo.Choices.IsValidIndex(Indice)) return false;
    const FString Azione = Nodo.Choices[Indice].Flag;
    if (Azione != TEXT("t4_apri") && Azione != TEXT("t4_banco") && Azione != TEXT("t4_leggi") && Azione != TEXT("t4_letto")) return false;

    if (Azione == TEXT("t4_banco"))
    {
        if (GM->CurDlg.Id != TEXT("brannoc_banco") || GM->DlgNode != 0) return true;
        GolaContratto::Chiudi(GM);
        if (GM->CurrentFloor == 0 && GM->InteriorKind == TEXT("smith") && GM->MenuKind == 0) GM->OpenMenu(4);
        return true;
    }
    if (!GolaContratto::Presente(GM))
    {
        GolaContratto::Chiudi(GM);
        return true;
    }
    if (Azione == TEXT("t4_apri"))
    {
        if (GM->DlgNode != 0 || !GolaContratto::Menu(GM)) return true;
        GM->DlgNpc = TEXT("brannoc");
        GM->StartDialogue(TEXT("brannoc_contratto"));
        GolaContratto::Inizio(GM);
        return true;
    }

    if (GM->CurDlg.Id != TEXT("brannoc_contratto") || GM->DlgNpc != TEXT("brannoc")) return true;
    if (Azione == TEXT("t4_leggi"))
    {
        if (GM->DlgNode != 0 || !GM->CurDlg.Nodes.IsValidIndex(1)) return true;
        GM->DlgNode = 1;
        GolaContratto::Inizio(GM);
        return true;
    }
    // Solo la conferma in fondo alla traduzione registra la lettura.
    if (Azione != TEXT("t4_letto") || GM->DlgNode != 1) return true;
    GolaContratto::Chiudi(GM);
    if (!GM->Flags.Contains(TEXT("patto_contratto")))
    {
        GM->Flags.Add(TEXT("patto_contratto"));
        GM->SaveGame(TEXT("Il contratto di Vorrmund"));
    }
    return true;
}
