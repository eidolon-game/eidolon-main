#include "GolaGameMode.h"
#include "GolaCharacter.h"
#include "GolaNPC.h"
#include "GolaAnimInstance.h"
#include "Animation/AnimSequence.h"
#include "Animation/SkeletalMeshActor.h"
#include "Animation/Skeleton.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"

void GolaGroundRig(ASkeletalMeshActor* SA, float GroundZ);

namespace GolaNerys
{
    // Importo di bilanciamento. Il Concilio paga direttamente, fuori dalle missioni della Gilda.
    constexpr int32 Taglia = 1000;

    static bool AlCampo(const AGolaGameMode* GM)
    {
        return GM && GM->InteriorKind == TEXT("avamposto") && GM->AvampostoN == 4
            && GM->CurrentFloor == 80 && GM->FinFase == 0;
    }

    static bool Decisa(const AGolaGameMode* GM)
    {
        return GM->Flags.Contains(TEXT("nerys_libera"))
            || GM->Flags.Contains(TEXT("nerys_denunciata"))
            || GM->Flags.Contains(TEXT("nerys_uccisa"));
    }

    static void FuoriSoglia(AGolaGameMode* GM, FGolaNpcState& Fata)
    {
        Fata.bLeftTown = true;
        Fata.Place = TEXT("assente");
        Fata.Doing = !Fata.bAlive ? TEXT("morta") : GM->Flags.Contains(TEXT("nerys_libera"))
            ? TEXT("ha lasciato il campo") : TEXT("all'Ultima Lanterna");
        // SlowTick ricalcola Place dalla routine anche per chi ha lasciato la città.
        Fata.Routine.Reset();
        if (Fata.bAlive)
        {
            FNpcRoutineStep& Via = Fata.Routine.AddDefaulted_GetRef();
            Via.H0 = 0.f;
            Via.H1 = 24.f;
            Via.Place = Fata.Place;
            Via.Doing = Fata.Doing;
        }
        // L'Argano può aver lasciato in memoria sia il corpo sia il bersaglio di Soglia.
        for (AActor* Vecchia : { GM->NpcActors.FindRef(Fata.Id), GM->NpcRigs.FindRef(Fata.Id) })
        {
            if (!IsValid(Vecchia)) continue;
            Vecchia->SetActorHiddenInGame(true);
            Vecchia->SetActorEnableCollision(false);
        }
    }

    static ASkeletalMeshActor* Figura(AGolaGameMode* GM)
    {
        // Stessa fata di BuildNpcFigures. Se manca il corpo cittadino, usa il rig dedicato.
        USkeletalMesh* Corpo = LoadObject<USkeletalMesh>(nullptr,
            TEXT("/Game/LaGola/NPC/Umani/SK_Umano_06_Ragazza.SK_Umano_06_Ragazza"), nullptr, LOAD_NoWarn | LOAD_Quiet);
        const bool bCittadina = Corpo != nullptr;
        if (!Corpo) Corpo = LoadObject<USkeletalMesh>(nullptr,
            TEXT("/Game/LaGola/Creatures/NPC_Nerys/SK_NPC_Nerys.SK_NPC_Nerys"));
        if (!Corpo) return nullptr;

        // Cella (9,10), accanto alla luce a ovest dell'arrivo. Il laghetto occupa (13,11).
        const FVector Piedi = GM->InteriorReturn + FVector(-800, 400, 0);
        ASkeletalMeshActor* CorpoCampo = GM->GetWorld()->SpawnActor<ASkeletalMeshActor>(Piedi, FRotator(0, -63.435f, 0));
        if (!CorpoCampo) return nullptr;
        USkeletalMeshComponent* Rig = CorpoCampo->GetSkeletalMeshComponent();
        Rig->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Rig->SetSkeletalMesh(Corpo);
        if (bCittadina)
        {
            CorpoCampo->SetActorScale3D(FVector(0.86f));
            if (USkeleton* Scheletro = Corpo->GetSkeleton())
                for (int32 Osso = 0; Osso < Scheletro->GetReferenceSkeleton().GetNum(); ++Osso)
                    Scheletro->SetBoneTranslationRetargetingMode(Osso, EBoneTranslationRetargetingMode::Skeleton);
            Rig->SetAnimationMode(EAnimationMode::AnimationBlueprint);
            Rig->SetAnimInstanceClass(UGolaAnimInstance::StaticClass());
        }
        GolaGroundRig(CorpoCampo, Piedi.Z);
        UAnimSequence* Attesa = LoadObject<UAnimSequence>(nullptr, bCittadina
            ? TEXT("/Game/LaGola/NPC/Umani/Anim2/A_Umano_CivIdle.A_Umano_CivIdle")
            : TEXT("/Game/LaGola/Creatures/NPC_Nerys/A_NPC_Nerys_Idle.A_NPC_Nerys_Idle"), nullptr, LOAD_NoWarn | LOAD_Quiet);
        if (Attesa && Corpo->GetSkeleton() && Attesa->GetSkeleton() == Corpo->GetSkeleton())
        {
#if WITH_EDITOR
            Attesa->WaitOnExistingCompression(true);
            if (!Attesa->IsCompressedDataValid()) return CorpoCampo;
#endif
            if (!Attesa->IsRooted()) Attesa->AddToRoot();
            if (bCittadina) GolaAnimGioca(Rig, Attesa, true, 0.f);
            else Rig->PlayAnimation(Attesa, true);
        }
        return CorpoCampo;
    }

    static AActor* Vicina(AGolaGameMode* GM, AGolaCharacter* P)
    {
        if (!AlCampo(GM) || Decisa(GM) || !IsValid(P) || P->HP <= 0.f || GM->bInPrison) return nullptr;
        FInteractable* Bersaglio = GM->FocusInteractable(P);
        if (!Bersaglio || Bersaglio->Kind != TEXT("nerys:lanterna") || !IsValid(Bersaglio->Actor)
            || !GM->InteriorActors.Contains(Bersaglio->Actor)) return nullptr;
        return Bersaglio->Actor;
    }
}

void GolaNerysCampo(AGolaGameMode* GM)
{
    if (!GolaNerys::AlCampo(GM) || !GM->GetWorld()) return;
    FGolaNpcState* Fata = GM->NpcById(TEXT("nerys"));
    if (!Fata) return;
    if (GolaNerys::Decisa(GM))
    {
        // Rientro con esito già scritto. Non rieseguire la scelta né il pagamento.
        if (GM->Flags.Contains(TEXT("nerys_denunciata")) || GM->Flags.Contains(TEXT("nerys_uccisa")))
            Fata->bAlive = false;
        GolaNerys::FuoriSoglia(GM, *Fata);
        return;
    }
    if (!Fata->bAlive) return;
    for (const FInteractable& It : GM->Interactables)
        if (It.Kind == TEXT("nerys:lanterna") && IsValid(It.Actor)) return;

    ASkeletalMeshActor* Nerys = GolaNerys::Figura(GM);
    if (!Nerys) return;
    GM->InteriorActors.Add(Nerys);
    GM->FloorActors.Add(Nerys);
    GM->Interactables.Add({ Nerys, TEXT("nerys:lanterna"), TEXT("Nerys — Chiedi della trappola") });
    GolaNerys::FuoriSoglia(GM, *Fata);
}

bool GolaNerysUsa(AGolaGameMode* GM, const FString& K, AGolaCharacter* P)
{
    if (K != TEXT("nerys:lanterna")) return false;
    if (!GolaNerys::Vicina(GM, P) || GM->InDialogue()) return true;
    FGolaNpcState* Fata = GM->NpcById(TEXT("nerys"));
    if (!Fata || !Fata->bAlive) return true;
    Fata->bMet = true;
    P->DlgSel = 0;
    GM->DlgNpc.Empty();
    GM->CurDlg = FGolaDialogue();
    GM->CurDlg.Id = TEXT("nerys_80");
    FGolaNode& Nodo = GM->CurDlg.Nodes.AddDefaulted_GetRef();
    Nodo.Speaker = TEXT("Nerys");
    if (GM->Flags.Contains(TEXT("indizio_nerys"))) Nodo.Line = TEXT("Lo sapevi dal piano otto. ");
    Nodo.Line += TEXT("Le mappe della setta le disegno io. Ho guidato la squadra di Orwen nella trappola dell’ottantesimo. ")
        TEXT("Ci rubano gli anni. Noi fate moriamo giovani. Speravo che il Patto si spezzasse.");
    Nodo.Choices.AddDefaulted_GetRef().Text = TEXT("Lasciala andare.");
    Nodo.Choices.AddDefaulted_GetRef().Text = FString::Printf(
        TEXT("Denunciala al Concilio. La bruceranno. Taglia di %d monete."), GolaNerys::Taglia);
    Nodo.Choices.AddDefaulted_GetRef().Text = TEXT("Uccidila qui. Nessuna taglia.");
    Nodo.Choices.AddDefaulted_GetRef().Text = TEXT("Non ora.");
    GM->DlgNode = 0;
    return true;
}

bool GolaNerysScelta(AGolaGameMode* GM, int32 Idx)
{
    if (!GM || GM->CurDlg.Id != TEXT("nerys_80") || !GM->InDialogue()) return false;
    if (GM->DlgNode != 0 || !GM->CurDlg.Nodes.IsValidIndex(0)
        || !GM->CurDlg.Nodes[0].Choices.IsValidIndex(Idx) || Idx > 3) return true;
    GM->DlgNode = -1;
    GM->DlgNpc.Empty();
    GM->CurDlg = FGolaDialogue();
    if (Idx == 3 || !GolaNerys::AlCampo(GM) || GolaNerys::Decisa(GM)) return true;

    AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(GM, 0));
    AActor* Figura = GolaNerys::Vicina(GM, P);
    FGolaNpcState* Fata = GM->NpcById(TEXT("nerys"));
    if (!Figura || !Fata || !Fata->bAlive) return true;
    FString Esito;
    switch (Idx)
    {
    case 0:
        GM->Flags.Add(TEXT("nerys_libera"));
        Esito = TEXT("Nerys ripiega le mappe. «Quando sarai sull’orlo, cercami.»");
        break;
    case 1:
        if (P->Monete > MAX_int32 - GolaNerys::Taglia)
        {
            GM->Msg(TEXT("Non puoi ricevere tutta la taglia. La scelta resta aperta."));
            return true;
        }
        GM->Flags.Add(TEXT("nerys_denunciata"));
        Fata->bAlive = false;
        P->Monete += GolaNerys::Taglia;
        Esito = FString::Printf(TEXT("Il Concilio fa bruciare Nerys. Ricevi %d monete di taglia."), GolaNerys::Taglia);
        break;
    case 2:
        GM->Flags.Add(TEXT("nerys_uccisa"));
        Fata->bAlive = false;
        Esito = TEXT("Uccidi Nerys. Le sue mappe restano nella polvere.");
        break;
    default:
        return true;
    }

    GolaNerys::FuoriSoglia(GM, *Fata);
    Figura->SetActorHiddenInGame(true);
    GM->Interactables.RemoveAll([Figura](const FInteractable& It) { return It.Actor == Figura; });
    GM->FocusActor.Reset();
    GM->Msg(Esito);
    GM->ShowArea(TEXT("L'ULTIMA LANTERNA"), Esito);
    GM->SaveGame(TEXT("Nerys all'Ultima Lanterna"));
    return true;
}
