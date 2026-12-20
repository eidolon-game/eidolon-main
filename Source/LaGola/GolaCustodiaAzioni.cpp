// Sala della Custodia. Il PM registra i punti in Interactables e InteriorActors.
// Chiamare Usa dopo FocusInteractable, Conferma prima degli effetti generici di Choose.
#include "GolaGameMode.h"
#include "GolaCharacter.h"
#include "Kismet/GameplayStatics.h"

namespace GolaCustodiaAzioni
{
    // Valori di bilanciamento. Il ricavo è corrisposto soltanto nella bisca.
    constexpr int32 PrezzoSacchi = 1500;
    constexpr float OnorePieta = 6.f;

    static bool ConScelta(const FString& K)
    {
        return K == TEXT("cust_registro") || K == TEXT("cust_fornace")
            || K == TEXT("cust_sacchi") || K == TEXT("cust_garin");
    }

    static bool Vicino(AGolaGameMode* GM, AGolaCharacter* P, const FString& K)
    {
        if (!IsValid(GM) || !IsValid(P) || !GM->GetWorld() || P->GetWorld() != GM->GetWorld()
            || UGameplayStatics::GetPlayerPawn(GM, 0) != P || !FMath::IsFinite(P->HP) || P->HP <= 0.f
            || GM->CurrentFloor != 0 || GM->FinFase != 0 || GM->bInPrison || GM->bPaused
            || GM->MenuKind != 0 || P->bSkillsOpen || GM->QteAttivo()) return false;
        if (K == TEXT("cust_garin"))
        {
            if (GM->InteriorKind != TEXT("bisca")) return false;
            const FGolaNpcState* Oste = GM->NpcById(TEXT("oste"));
            if (!Oste || !Oste->bAlive || Oste->bLeftTown) return false;
        }
        else if (GM->InteriorKind != TEXT("custodia") || !GM->Flags.Contains(TEXT("cust_accesso")))
            return false;

        // Sia all'apertura sia alla risposta serve ancora il punto selezionato,
        // appartenente all'interno corrente. Non basta conoscere la stringa K.
        AActor* Punto = GM->FocusActor.Get();
        if (!IsValid(Punto) || Punto->IsHidden() || Punto->GetWorld() != GM->GetWorld()
            || !GM->InteriorActors.Contains(Punto)) return false;
        const FVector Delta = Punto->GetActorLocation() - P->GetActorLocation();
        if (Delta.ContainsNaN() || Delta.Size2D() > 340.f || FMath::Abs(Delta.Z) > 300.f) return false;
        const FInteractable* Scelto = GM->FocusInteractable(P);
        return Scelto && Scelto->Actor == Punto && Scelto->Kind == K;
    }

    static void Mostra(AGolaGameMode* GM, AGolaCharacter* P, const FString& Titolo,
                       const FString& Riga, const FString& Id = TEXT("cust_lettura"),
                       const FString& Si = FString(), const FString& No = FString())
    {
        P->DlgSel = 0;
        GM->DlgNpc.Empty();
        GM->CurDlg = FGolaDialogue();
        GM->CurDlg.Id = Id;
        FGolaNode& Nodo = GM->CurDlg.Nodes.AddDefaulted_GetRef();
        Nodo.Speaker = Titolo;
        Nodo.Line = Riga;
        if (!Si.IsEmpty() && !No.IsEmpty())
        {
            Nodo.Choices.AddDefaulted_GetRef().Text = Si;
            Nodo.Choices.AddDefaulted_GetRef().Text = No;
        }
        GM->DlgNode = 0;
    }

    static void Registro(AGolaGameMode* GM, AGolaCharacter* P)
    {
        // Bianca è nominata nella confidenza di Dorn in storie.txt.
        Mostra(GM, P, TEXT("Registro della Fiamma"),
            TEXT("Riconosci il nome di tua nonna. «Lume. Bruciato in nove giorni.» Mira ricordava i suoi occhi verdi.\n")
            TEXT("Bianca, figlia del capitano Dorn. «Bruciata il primo inverno.» Il padre paga ancora ogni mese."));
    }

    static bool Disponibile(const AGolaGameMode* GM, const FString& K)
    {
        const bool bSpenta = GM->Flags.Contains(TEXT("cust_spenta"));
        const bool bFurto = GM->Flags.Contains(TEXT("cust_furto"));
        const bool bVenduta = GM->Flags.Contains(TEXT("cust_vendita"));
        if (K == TEXT("cust_registro")) return !GM->Flags.Contains(TEXT("cust_registro"));
        // Un cambio di karma dopo il furto non cancella la provenienza dei sacchi.
        if (K == TEXT("cust_garin")) return bFurto && !bVenduta && !bSpenta;
        if (bSpenta || bFurto || bVenduta) return false;
        if (K == TEXT("cust_fornace")) return GM->World.Onore >= 0.f;
        if (K == TEXT("cust_sacchi")) return GM->World.Onore < 0.f;
        return false;
    }
}

bool GolaCustodiaUsa(AGolaGameMode* GM, AGolaCharacter* P, const FString& K)
{
    using namespace GolaCustodiaAzioni;
    if (!ConScelta(K) && K != TEXT("cust_ceri") && K != TEXT("cust_fila") && K != TEXT("cust_macine"))
        return false;
    if (!IsValid(GM) || GM->InDialogue() || !Vicino(GM, P, K)) return true;

    if (K == TEXT("cust_fila"))
        Mostra(GM, P, TEXT("La fila"),
            TEXT("Hanno tutti un numero al collo. Passi davanti all’ultimo. Gli occhi ti seguono. Torni indietro. Ti seguono ancora."));
    else if (K == TEXT("cust_macine"))
        Mostra(GM, P, TEXT("Le macine"),
            TEXT("Tra i denti della mola è rimasto un pezzo d’osso. Sotto, in una conca, cade la stessa polvere bianca che vendono nel vicolo."));
    else if (K == TEXT("cust_ceri"))
        Mostra(GM, P, TEXT("Gli stampi"),
            TEXT("Il grasso del braciere scende negli stampi. Riconosci l’odore dolce della Notte dei Ceri. Da bambino ti chiedevi perché non colassero mai."));
    else if (K == TEXT("cust_registro"))
    {
        if (Disponibile(GM, K))
            Mostra(GM, P, TEXT("Registro della Fiamma"),
                TEXT("Una pagina è piegata all’angolo. Due righe sono segnate a matita."),
                K, TEXT("Leggi i due nomi."), TEXT("Richiudi il registro."));
        else Registro(GM, P);
    }
    else if (K == TEXT("cust_fornace"))
    {
        if (GM->Flags.Contains(TEXT("cust_spenta")))
            Mostra(GM, P, TEXT("Il braciere"), TEXT("Le dita sono distese. Sulla pietra resta il segno della sua mano."));
        else if (Disponibile(GM, K))
            Mostra(GM, P, TEXT("Il braciere"),
                TEXT("Il cartellino porta la data di tre giorni fa. Mentre leggi, il grigio piega le dita. Una alla volta."),
                K, TEXT("Spegni il fuoco sotto di lui."), TEXT("Fai un passo indietro."));
        else Mostra(GM, P, TEXT("Il braciere"),
            TEXT("È qui da tre giorni. Piega ancora le dita. In piazza hai teso le mani a questo stesso fuoco."));
    }
    else if (K == TEXT("cust_sacchi"))
    {
        if (GM->Flags.Contains(TEXT("cust_furto")))
            Mostra(GM, P, TEXT("Il deposito"), TEXT("Sul pavimento restano le impronte dei sacchi che hai portato via."));
        else if (Disponibile(GM, K))
            Mostra(GM, P, TEXT("Cenere bianca"),
                TEXT("Sui sacchi c’è il sole bianco del Tempio. Garin li pagherebbe bene, nella bisca."),
                K, TEXT("Ruba i sacchi."), TEXT("Lasciali qui."));
        else Mostra(GM, P, TEXT("Cenere bianca"),
            TEXT("La polvere delle macine passa attraverso la tela. Riconosci il marchio sui sacchetti del vicolo."));
    }
    else if (Disponibile(GM, K))
        Mostra(GM, P, TEXT("Garin"), FString::Printf(
            TEXT("«Il sole bianco. So da dove vengono. Ti do %d monete per tutti i sacchi.»"), PrezzoSacchi),
            K, TEXT("Vendi la cenere."), TEXT("Rifiuta l’offerta."));
    else if (GM->Flags.Contains(TEXT("cust_vendita")))
        Mostra(GM, P, TEXT("Garin"), TEXT("«Quella partita l’ho già pagata.»"));
    else Mostra(GM, P, TEXT("Garin"), TEXT("«Qui dietro si gioca. Hai qualcosa da puntare?»"));
    return true;
}

bool GolaCustodiaConferma(AGolaGameMode* GM, int32 Indice)
{
    using namespace GolaCustodiaAzioni;
    if (!IsValid(GM) || !GM->InDialogue() || !ConScelta(GM->CurDlg.Id)) return false;
    if (GM->DlgNode != 0 || GM->CurDlg.Nodes.Num() != 1 || GM->CurDlg.Nodes[0].Choices.Num() != 2
        || !GM->CurDlg.Nodes[0].Choices.IsValidIndex(Indice)) return true;

    const FString K = GM->CurDlg.Id;
    GM->DlgNode = -1;
    GM->DlgNpc.Empty();
    GM->CurDlg = FGolaDialogue();
    if (Indice == 1 || !GM->GetWorld()) return true;
    AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(GM, 0));
    if (!Vicino(GM, P, K) || !Disponibile(GM, K)) return true;

    if (K == TEXT("cust_registro"))
    {
        GM->Flags.Add(TEXT("cust_registro"));
        Registro(GM, P);
    }
    else if (K == TEXT("cust_fornace"))
    {
        GM->Flags.Add(TEXT("cust_spenta"));
        GM->AddOnore(OnorePieta, TEXT("Pietà nella Sala della Custodia"));
        Mostra(GM, P, TEXT("Il braciere"),
            TEXT("Chiudi la presa d’aria. Il rosso si spegne piano. Quando rialzi gli occhi, la mano è aperta."));
    }
    else if (K == TEXT("cust_sacchi"))
    {
        GM->Flags.Add(TEXT("cust_furto"));
        Mostra(GM, P, TEXT("Cenere bianca"),
            TEXT("Ti carichi i sacchi in spalla. La polvere ti resta sulle mani. Garin compra nella bisca."));
    }
    else if (K == TEXT("cust_garin"))
    {
        if (P->Monete > MAX_int32 - PrezzoSacchi)
        {
            GM->Msg(TEXT("Non puoi ricevere tutta la somma. I sacchi restano a te."));
            return true;
        }
        GM->Flags.Add(TEXT("cust_vendita"));
        P->Monete += PrezzoSacchi;
        Mostra(GM, P, TEXT("Garin"), FString::Printf(
            TEXT("Garin fa sparire i sacchi sotto il tavolo. Ricevi %d monete."), PrezzoSacchi));
    }
    GM->SaveGame(K);
    return true;
}
