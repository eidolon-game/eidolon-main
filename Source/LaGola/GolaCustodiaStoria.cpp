#include "GolaGameMode.h"
#include "GolaCustodia.h"
#include "GolaCharacter.h"
#include "GolaNPC.h"
#include "Kismet/GameplayStatics.h"

// Il PM collega Parla a TalkToNpc, all'altare e a Dorn nella Gilda, Scegli a Choose.
// Accesso alla sala, registro, guardie e paghe sono gestiti dai rispettivi chiamanti.
namespace GolaCustodiaStoria
{
    static bool OltreSessanta(const AGolaGameMode* GM)
    {
        // Il Mercato dei Muti è il terzo avamposto. Arrivare al 60 non basta.
        if (GM->DeepestFloor >= 61 || GM->Flags.Contains(TEXT("avamposto_3"))) return true;
        if (GM->DeepestFloor < 60) return false;
        const int32 Padrone = GM->MajorBrainOf(60);
        return GM->Brains.IsValidIndex(Padrone) && !GM->Brains[Padrone].bAlive;
    }

    static bool Disponibile(AGolaGameMode* GM, bool bAldo)
    {
        if (GM->CurrentFloor != 0 || GM->FinFase != 0 || GM->bInPrison || GM->MenuKind != 0
            || !OltreSessanta(GM)) return false;
        if (GM->InInterior() && GM->InteriorKind != (bAldo ? TEXT("temple") : TEXT("guild"))) return false;
        const FGolaNpcState* Stato = GM->NpcById(bAldo ? TEXT("padre_aldo") : TEXT("dorn"));
        if (Stato && (!Stato->bAlive || Stato->bLeftTown)) return false;
        if (bAldo) return !GM->Flags.Contains(TEXT("cust_accesso"))
            && !GM->Flags.Contains(TEXT("cust_registro")) && !GM->Flags.Contains(TEXT("cust_aldo_morto"));
        return GM->Flags.Contains(TEXT("cust_registro")) && !GM->Flags.Contains(TEXT("cust_dorn_morto"))
            && !GM->Flags.Contains(TEXT("cust_dorn_patto"));
    }

    static void Chiudi(AGolaGameMode* GM)
    {
        GM->DlgNode = -1;
        GM->DlgNpc.Empty();
        GM->CurDlg = FGolaDialogue();
    }

    static FGolaNode& Battuta(AGolaGameMode* GM, const TCHAR* Id, const TCHAR* Nome, const FString& Testo)
    {
        Chiudi(GM);
        if (AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(GM, 0))) P->DlgSel = 0;
        GM->CurDlg.Id = Id;
        FGolaNode& Nodo = GM->CurDlg.Nodes.AddDefaulted_GetRef();
        Nodo.Speaker = Nome;
        Nodo.Line = Testo;
        GM->DlgNode = 0;
        return Nodo;
    }

    static void Altro(AGolaGameMode* GM, bool bAldo)
    {
        if (bAldo && GM->InteriorKind == TEXT("temple"))
        {
            GM->StartDialogue(TEXT("concilio"));
            return;
        }
        // TalkToNpc ripassa da Parla. Il marcatore dura solo questa chiamata, mai nel salvataggio.
        GM->CurDlg.Id = TEXT("cust_ordinario");
        GM->TalkToNpc(bAldo ? TEXT("padre_aldo") : TEXT("dorn"));
        if (GM->CurDlg.Id == TEXT("cust_ordinario")) GM->CurDlg.Id.Empty();
    }

    static void Invito(AGolaGameMode* GM)
    {
        FString Riga = GM->Flags.Contains(TEXT("quaderno_aldo"))
            ? TEXT("«Ricordi il quaderno sotto la terza lastra? Ho contato ancora. Due tacche per ogni cerchio. ")
            : TEXT("«Tengo il conto di nascosto. Per ogni grigio che entra faccio una tacca. Per ogni nome nel Registro della Fiamma, un cerchio. Le tacche sono il doppio. ");
        if (GM->Flags.Contains(TEXT("lenzo_morto")) && GM->Flags.Contains(TEXT("lenzo_medico")))
            Riga += TEXT("Anche il carro che ha preso Lenzo è venuto al Tempio. ");
        else if (GM->Flags.Contains(TEXT("lenzo_dato")))
            Riga += TEXT("Il sole bianco sul muro di Lenzo è lo stemma del Tempio. ");
        Riga += TEXT("Vieni in sacrestia. Ti mostro dove portano gli altri.»");
        FGolaNode& Nodo = Battuta(GM, TEXT("cust_aldo"), TEXT("Padre Aldo"), Riga);
        Nodo.Choices.AddDefaulted_GetRef().Text = TEXT("Segui Aldo sotto il Tempio.");
        Nodo.Choices.AddDefaulted_GetRef().Text = TEXT("Non ora.");
        Nodo.Choices.AddDefaulted_GetRef().Text = GM->InteriorKind == TEXT("temple")
            ? TEXT("Rivolgiti al Concilio.") : TEXT("Parla d’altro.");
    }

    static void Registro(AGolaGameMode* GM)
    {
        FString Riga = GM->Flags.Contains(TEXT("dorn_bianca"))
            ? TEXT("«Bianca? I novizi mi scrivono ancora che sta bene. ")
            : TEXT("«Mia figlia si chiama Bianca. È grigia. ");
        Riga += TEXT("Con i soldi della cenere pago il Tempio perché la tenga al caldo. ");
        if (GM->World.Onore < 0.f && GM->Flags.Contains(TEXT("mira_morta")))
            Riga += TEXT("Sì, la cenere a Mira la vendevo io. ");
        Riga += TEXT("Dici che hanno bruciato Bianca il primo inverno? Fammi vedere il registro.»");
        FGolaNode& Nodo = Battuta(GM, TEXT("cust_dorn"), TEXT("Capitano Dorn"), Riga);
        Nodo.Choices.AddDefaulted_GetRef().Text = TEXT("Mostragli la pagina di Bianca.");
        Nodo.Choices.AddDefaulted_GetRef().Text = TEXT("Ricattalo. Pretendi una parte dei soldi della cenere ogni settimana.");
        Nodo.Choices.AddDefaulted_GetRef().Text = TEXT("Non ora.");
        Nodo.Choices.AddDefaulted_GetRef().Text = TEXT("Parla d’altro.");
    }
}

bool GolaCustodiaParla(AGolaGameMode* GM, const FString& Id)
{
    if (!GM || GM->InDialogue() || GM->CurDlg.Id == TEXT("cust_ordinario")) return false;
    const bool bAldo = Id == TEXT("aldo") || Id == TEXT("padre_aldo");
    if (!bAldo && Id != TEXT("dorn")) return false;
    if (!GolaCustodiaStoria::Disponibile(GM, bAldo)) return false;
    if (bAldo) GolaCustodiaStoria::Invito(GM);
    else GolaCustodiaStoria::Registro(GM);
    return true;
}

bool GolaCustodiaScegli(AGolaGameMode* GM, int32 Indice)
{
    if (!GM || !GM->InDialogue()) return false;
    const bool bAldo = GM->CurDlg.Id == TEXT("cust_aldo");
    if (!bAldo && GM->CurDlg.Id != TEXT("cust_dorn")) return false;
    if (GM->DlgNode != 0 || !GM->CurDlg.Nodes.IsValidIndex(0)
        || !GM->CurDlg.Nodes[0].Choices.IsValidIndex(Indice)) return true;

    GolaCustodiaStoria::Chiudi(GM);
    if (!GolaCustodiaStoria::Disponibile(GM, bAldo)) return true;
    if (Indice == (bAldo ? 2 : 3))
    {
        GolaCustodiaStoria::Altro(GM, bAldo);
        return true;
    }
    if (Indice == (bAldo ? 1 : 2)) return true;

    FString Esito;
    if (bAldo && Indice == 0)
    {
        GM->Flags.Add(TEXT("cust_accesso"));
        if (GM->World.Onore < 0.f) GM->Flags.Add(TEXT("cust_aldo_rogo"));
        Esito = TEXT("«Passa dalla sacrestia del Tempio. Scendi fino alla Sala della Custodia. ")
            TEXT("Cerca il Registro della Fiamma. Leggi i nomi, non i numeri.»");
    }
    else if (!bAldo && Indice == 0)
    {
        GM->Flags.Add(TEXT("cust_dorn_morto"));
        Esito = TEXT("Dorn accosta l’ultima ricevuta alla data della morte di Bianca. ")
            TEXT("Prende la spada e va da solo al Tempio. Non torna vivo. La Vigilanza smette di cercarti.");
    }
    else if (!bAldo && Indice == 1)
    {
        GM->Flags.Add(TEXT("cust_dorn_patto"));
        Esito = TEXT("«Ogni settimana avrai la tua parte. Se i miei uomini ti vedono, guarderanno altrove. ")
            TEXT("Adesso chiudi quel libro.»");
    }
    else return true;

    if (!bAldo)
    {
        if (GM->Flags.Contains(TEXT("cust_dorn_morto")))
        {
            if (FGolaNpcState* Dorn = GM->NpcById(TEXT("dorn")))
            {
                Dorn->bAlive = false;
                Dorn->Place = TEXT("assente");
                Dorn->Doing = TEXT("morto al Tempio");
            }
            auto Ritira = [](AActor* Corpo)
            {
                if (!IsValid(Corpo)) return;
                Corpo->SetActorHiddenInGame(true);
                Corpo->SetActorEnableCollision(false);
            };
            Ritira(GM->NpcActors.FindRef(TEXT("dorn")));
            Ritira(GM->NpcRigs.FindRef(TEXT("dorn")));
            for (const FInteractable& Punto : GM->Interactables)
                if (Punto.Kind == TEXT("avventore:Capitano Dorn")) Ritira(Punto.Actor);
        }
        GolaCustodiaGuardie(GM);
    }
    GM->SaveGame(bAldo ? TEXT("La sacrestia") : TEXT("Il Registro della Fiamma"));
    FGolaNode& Risposta = GolaCustodiaStoria::Battuta(GM, TEXT("cust_risposta"),
        bAldo ? TEXT("Padre Aldo") : Indice == 0 ? TEXT("Soglia") : TEXT("Capitano Dorn"), Esito);
    Risposta.Choices.AddDefaulted_GetRef().Text = TEXT("Prosegui");
    return true;
}

// EsecuzioneTick: false alla preparazione del palo, true all'accensione.
// Un rogo già in corso quando Aldo aiuta il giocatore conserva la propria vittima.
bool GolaCustodiaRogo(AGolaGameMode* GM, bool bFuoco)
{
    if (!GM || GM->CurrentFloor != 0 || GM->InInterior() || GM->EsecT >= 0.f
        || !GM->Flags.Contains(TEXT("cust_accesso")) || !GM->Flags.Contains(TEXT("cust_aldo_rogo"))
        || GM->Flags.Contains(TEXT("cust_aldo_morto"))) return false;
    if (!bFuoco)
    {
        if (GM->EsecPasso != 0) return false;
        GM->Flags.Add(TEXT("cust_aldo_in_piazza"));
        return true;
    }
    if (!GM->Flags.Contains(TEXT("cust_aldo_in_piazza")) || GM->EsecFase < 16.f
        || (GM->EsecPasso != 4 && GM->EsecPasso != 5)) return false;

    GM->Flags.Remove(TEXT("cust_aldo_rogo"));
    GM->Flags.Remove(TEXT("cust_aldo_in_piazza"));
    GM->Flags.Add(TEXT("cust_aldo_morto"));
    if (FGolaNpcState* Aldo = GM->NpcById(TEXT("padre_aldo")))
    {
        Aldo->bAlive = false;
        Aldo->Place = TEXT("assente");
        Aldo->Doing = TEXT("morto sul rogo");
    }
    for (AActor* Corpo : { GM->NpcActors.FindRef(TEXT("padre_aldo")), GM->NpcRigs.FindRef(TEXT("padre_aldo")) })
    {
        if (!IsValid(Corpo)) continue;
        Corpo->SetActorHiddenInGame(true);
        Corpo->SetActorEnableCollision(false);
    }
    GM->ShowArea(TEXT("PADRE ALDO"), TEXT("Quando il boia ha acceso il rogo, Aldo era vivo. Non era grigio. Il Concilio ne ha fatto un esempio."));
    GM->SaveGame(TEXT("Il rogo di Padre Aldo"));
    return true;
}
