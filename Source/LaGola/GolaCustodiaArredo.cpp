// Il sotterraneo del Tempio. Le azioni e le conseguenze dipendono solo
// dai tipi cust_*. Il registro non altera mai le scelte del giocatore.
#include "GolaGameMode.h"
#include "Components/BoxComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "Materials/Material.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "TimerManager.h"

extern UStaticMesh* GolaNuovoModello(const TCHAR*, const TCHAR*);

namespace GCustodiaSala
{
    enum EPostoCustodia : int32 { Fila, Registro, Fornace, Macine, Sacchi, Ceri, NumeroPosti };
    struct FPostoCustodia
    {
        const TCHAR* Modello;
        const TCHAR* Tipo;
        const TCHAR* Invito;
        int32 X, Y, Gradi;
        int32 SX, SY, SZ, ScartoY;
    };

    // Perno a terra, quote in centimetri. ScartoY è nel riferimento del
    // mobile, per tenere il bersaglio sul lato utile della grata e dei sacchi.
    static constexpr FPostoCustodia Posti[] = {
        {TEXT("CustodiaFila"), TEXT("cust_fila"), TEXT("Leggi i numeri"), -610, -80, 90, 594, 62, 189, -5},
        {TEXT("CustodiaRegistro"), TEXT("cust_registro"), TEXT("Apri il Registro della Fiamma"), 410, -300, -38, 238, 118, 110, 0},
        {TEXT("CustodiaFornace"), TEXT("cust_fornace"), TEXT("Guarda oltre la grata"), 0, 660, 0, 514, 328, 548, 74},
        {TEXT("CustodiaMacine"), TEXT("cust_macine"), TEXT("Esamina le macine"), 835, 426, -53, 294, 228, 246, 0},
        {TEXT("CustodiaSacchi"), TEXT("cust_sacchi"), TEXT("Esamina i sacchi"), 800, 65, -38, 192, 168, 84, -34},
        {TEXT("CustodiaCeri"), TEXT("cust_ceri"), TEXT("Guarda negli stampi"), -730, 546, 52, 273, 113, 215, 0}
    };
    static_assert(UE_ARRAY_COUNT(Posti) == NumeroPosti);

    static const FName TagArredo(TEXT("GolaCustodiaSala"));
    static const FName TagSacchi(TEXT("GolaCustodiaSacchi"));
    static const FName TagGrata(TEXT("GolaCustodiaGrata"));
    static const FName TagFuoco(TEXT("GolaCustodiaFiamma"));

    static UStaticMesh* Carica(const TCHAR* Nome)
    {
        UStaticMesh* M = GolaNuovoModello(TEXT("Oggetti"), Nome);
        if (!IsValid(M) || M->GetStaticMaterials().IsEmpty()) return nullptr;
        for (const FStaticMaterial& Parte : M->GetStaticMaterials())
            if (!Parte.MaterialInterface) return nullptr;
        // Un import a origine ricentrata sposterebbe la mano e le stazioni.
        struct FQuota { const TCHAR* NomeFile; FVector Basso; FVector Alto; };
        static const FQuota Quote[] = {
            {TEXT("CustodiaFornace"), {-257.0,-90.2,0.0}, {257.0,238.2,547.5}},
            {TEXT("CustodiaBraci"), {-151.3,-33.5,28.3}, {162.4,123.5,391.8}},
            {TEXT("CustodiaDita"), {-7.8,-7.4,-0.5}, {7.3,1.5,12.2}},
            {TEXT("CustodiaFila"), {-297.3,-36.5,0.0}, {296.1,25.7,191.2}},
            {TEXT("CustodiaRegistro"), {-119.0,-69.3,-0.7}, {119.0,61.8,164.1}},
            {TEXT("CustodiaMacine"), {-159.0,-194.1,-3.8}, {159.0,115.3,250.2}},
            {TEXT("CustodiaSacchi"), {-97.6,-122.6,0.0}, {94.4,53.4,85.5}},
            {TEXT("CustodiaCeri"), {-136.7,-58.9,-0.8}, {136.7,58.9,221.6}},
            {TEXT("CustodiaArcata"), {-215.5,-41.5,0.0}, {215.5,7.3,549.9}},
            {TEXT("CustodiaVeglia"), {-81.8,-84.8,-195.3}, {87.1,84.6,0.4}},
        };
        const FBox Limiti = M->GetBoundingBox();
        for (const FQuota& Q : Quote)
        {
            if (FCString::Strcmp(Q.NomeFile, Nome) != 0) continue;
            if (Limiti.IsValid && Limiti.Min.Equals(Q.Basso, 2.) && Limiti.Max.Equals(Q.Alto, 2.)) return M;
            UE_LOG(LogTemp, Warning, TEXT("[CUSTODIA_ARTE] %s fuori quota min=%s max=%s"),
                Nome, *Limiti.Min.ToString(), *Limiti.Max.ToString());
            return nullptr;
        }
        return nullptr;
    }

    static void Prepara(UStaticMeshComponent* Pezzo)
    {
        Pezzo->SetMobility(EComponentMobility::Movable);
        Pezzo->SetCanEverAffectNavigation(false);
        Pezzo->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Pezzo->SetGenerateOverlapEvents(false);
        Pezzo->bNeverDistanceCull = true;
        Pezzo->SetCastShadow(false);
    }

    static AStaticMeshActor* Crea(AGolaGameMode* GM, const FVector& Punto, int32 Angolo)
    {
        auto* A = GM->GetWorld()->SpawnActor<AStaticMeshActor>(Punto, FRotator(0., Angolo, 0.));
        if (!IsValid(A)) return nullptr;
        Prepara(A->GetStaticMeshComponent());
        A->Tags.Add(TagArredo);
        GM->InteriorActors.Add(A);
        return A;
    }

    static UStaticMeshComponent* Parte(AStaticMeshActor* A, UStaticMesh* M, const FTransform& Posa)
    {
        if (!M) return nullptr;
        auto* C = NewObject<UStaticMeshComponent>(A);
        if (!C) return nullptr;
        Prepara(C);
        C->SetupAttachment(A->GetRootComponent());
        C->SetRelativeTransform(Posa);
        C->SetStaticMesh(M);
        C->RegisterComponent();
        return C->IsRegistered() ? C : nullptr;
    }

    static void Ostacolo(AStaticMeshActor* A, const FVector& Centro, const FVector& Misura)
    {
        auto* C = NewObject<UBoxComponent>(A);
        if (!C) return;
        C->SetupAttachment(A->GetRootComponent());
        C->SetRelativeLocation(Centro);
        C->InitBoxExtent(Misura*.5);
        C->SetCanEverAffectNavigation(false);
        C->SetGenerateOverlapEvents(false);
        C->SetCollisionObjectType(ECC_WorldDynamic);
        C->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        C->SetCollisionResponseToAllChannels(ECR_Ignore);
        C->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
        C->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
        C->SetCollisionResponseToChannel(ECC_Camera, ECR_Block);
        C->SetHiddenInGame(true);
        C->RegisterComponent();
    }

    static UPointLightComponent* Luce(AStaticMeshActor* A, FVector Centro, FLinearColor Tinta,
                                      float Potenza, float Raggio)
    {
        auto* Lampada = NewObject<UPointLightComponent>(A);
        if (!Lampada) return nullptr;
        Lampada->SetMobility(EComponentMobility::Movable);
        Lampada->SetupAttachment(A->GetRootComponent());
        Lampada->SetRelativeLocation(Centro);
        Lampada->SetCastShadows(false);
        Lampada->SetIntensity(Potenza);
        Lampada->SetLightColor(Tinta);
        Lampada->SetAttenuationRadius(Raggio);
        Lampada->RegisterComponent();
        return Lampada->IsRegistered() ? Lampada : nullptr;
    }

    // Con gli asset opzionali assenti il punto di gioco resta identificabile e
    // l'interazione non dipende dal nome di una mesh o dall'esistenza dei GLB.
    static void Riserva(AGolaGameMode* GM, AStaticMeshActor* A, int32 Indice)
    {
        auto Sagoma = [GM,A](UStaticMesh* Forma, FVector Punto, FVector Misura, const FLinearColor& Colore)
        {
            auto* P = Parte(A, Forma, FTransform(FRotator::ZeroRotator, Punto, Misura/100.));
            if (P && GM->BaseMat)
            {
                if (auto* Mat = UMaterialInstanceDynamic::Create(GM->BaseMat, A))
                {
                    Mat->SetVectorParameterValue(TEXT("Color"), Colore);
                    P->SetMaterial(0, Mat);
                }
            }
        };
        const FLinearColor Pietra(.25f,.28f,.31f), Legno(.18f,.084f,.036f), Cera(.74f,.64f,.52f);
        switch (Indice)
        {
        case Fila:
            for (int32 K = 0; K < 6; ++K)
            {
                const double X = (K-2.5)*103.8;
                Sagoma(GM->CylMesh, {X,0.,72.}, {48.,41.,144.}, Pietra);
                Sagoma(GM->SphereMesh, {X,0.,155.}, {28.,26.,37.}, Pietra);
                Sagoma(GM->CubeMesh, {X,-23.,123.}, {22.,4.,14.}, Cera);
            }
            break;
        case Fornace:
            Sagoma(GM->CubeMesh, {0.,70.,27.}, {514.,320.,54.}, Pietra);
            Sagoma(GM->CubeMesh, {0.,191.,204.}, {502.,67.,344.}, Pietra);
            for (int32 K = -7; K <= 7; ++K)
            {
                Sagoma(GM->CylMesh, {20.3*K,-52.,168.}, {7.,7.,251.}, Legno);
            }
            break;
        case Macine:
            Sagoma(GM->CylMesh, {0.,0.,48.}, {221.,221.,96.}, Pietra);
            Sagoma(GM->CylMesh, {0.,0.,108.}, {185.,185.,23.}, Cera);
            break;
        case Sacchi:
            for (int32 K = 0; K < 6; ++K)
                Sagoma(GM->SphereMesh, {(K%3-1)*60.,(K/3-.5)*53.,33.}, {55.,53.,72.}, Cera);
            break;
        default:
            Sagoma(GM->CubeMesh, {0.,0.,94.}, {231.,114.,12.}, Legno);
            for (int32 S : {-1,1})
                Sagoma(GM->CubeMesh, {98.*S,0.,45.}, {13.,96.,90.}, Legno);
            if (Indice == Ceri)
            {
                for (int32 K = -3; K <= 3; ++K)
                    Sagoma(GM->CylMesh, {27.*K,0.,125.}, {12.,12.,50.}, Cera);
            }
            else Sagoma(GM->CubeMesh, {0.,0.,105.}, {103.,84.,10.}, Cera);
            break;
        }
    }

    static int32 Grata(AStaticMeshActor* A, UStaticMesh* Brace, UStaticMesh* Mano)
    {
        A->Tags.Add(TagGrata);
        auto* Fuoco = Parte(A, Brace, FTransform::Identity);
        auto* Dita = Parte(A, Mano, FTransform(FVector(50.9,-35.8,144.5)));
        auto* Bagliore = Luce(A, {0.,-163.,192.}, FLinearColor(1.f,.246f,.051f), 7400.f, 783.f);
        if (Fuoco) Fuoco->ComponentTags.Add(TagFuoco);
        if (Bagliore) Bagliore->ComponentTags.Add(TagFuoco);
        // Il timer è legato alla grata. Dopo ExitInterior il suo delegato
        // debole scade insieme all'attore. Nessun puntatore resta fra partite.
        FTimerHandle Pulsazione;
        TWeakObjectPtr<UStaticMeshComponent> DeboleFuoco(Fuoco), DeboleDita(Dita);
        TWeakObjectPtr<UPointLightComponent> DeboleLuce(Bagliore);
        A->GetWorldTimerManager().SetTimer(Pulsazione, FTimerDelegate::CreateWeakLambda(A,
            [DeboleFuoco, DeboleDita, DeboleLuce]()
            {
                auto* LuceViva = DeboleLuce.Get();
                if (!LuceViva || !LuceViva->IsVisible()) return;
                const double T = LuceViva->GetWorld()->GetTimeSeconds();
                const double Respiro = .53*FMath::Sin(4.7*T)+.31*FMath::Sin(7.33*T)+.16*FMath::Sin(12.37*T);
                LuceViva->SetIntensity(static_cast<float>(7400.+560.*Respiro));
                if (auto* Vampa = DeboleFuoco.Get())
                    Vampa->SetRelativeScale3D(FVector(1.,1.,1.+.022*Respiro));
                if (auto* ManoViva = DeboleDita.Get())
                {
                    const double Fase = FMath::Max(0., FMath::Sin(1.34*T-.34));
                    ManoViva->SetRelativeRotation(FRotator(0.,0.,-17.*Fase*Fase));
                }
            }), .05f, true);
        return int32(Fuoco != nullptr) + int32(Dita != nullptr);
    }

    static bool Ripeti(AStaticMeshActor* A, UStaticMesh* M, const TArray<FTransform>& Pose)
    {
        if (!M) return false;
        // I materiali GLB non sono sempre preparati per le istanze. Nel dubbio
        // riutilizziamo la mesh normale, evitando la scacchiera di riserva.
        bool bIstanze = true;
        for (const FStaticMaterial& Voce : M->GetStaticMaterials())
        {
            const UMaterial* Base = Voce.MaterialInterface ? Voce.MaterialInterface->GetMaterial() : nullptr;
            if (!Base || !Base->GetUsageByFlag(MATUSAGE_InstancedStaticMeshes))
            {
                bIstanze = false;
                break;
            }
        }
        if (bIstanze)
        {
            auto* Gruppo = NewObject<UInstancedStaticMeshComponent>(A);
            if (Gruppo)
            {
                Prepara(Gruppo);
                Gruppo->SetupAttachment(A->GetRootComponent());
                Gruppo->SetStaticMesh(M);
                Gruppo->AddInstances(Pose, false, false, false);
                Gruppo->RegisterComponent();
                if (Gruppo->IsRegistered() && Gruppo->GetInstanceCount() == Pose.Num()) return true;
                Gruppo->DestroyComponent();
            }
        }
        int32 Montate = 0;
        for (const FTransform& Posa : Pose)
            if (Parte(A, M, Posa)) ++Montate;
        return Montate == Pose.Num();
    }

    static int32 Architettura(AStaticMeshActor* A, UStaticMesh* Arco, UStaticMesh* Corona)
    {
        TArray<FTransform> Pareti, Lumi;
        for (const int32 S : {-1,1})
        {
            for (const int32 K : {-2,-1,1,2})
            {
                const double Y = (K-(K>0 ? .5 : -.5))*429.5;
                Pareti.Emplace(FRotator(0.,-90.*S,0.), FVector(1297.4*S,Y,0.));
            }
            // I quattro metri al centro del muro sud sono sempre liberi.
            for (const int32 K : {-3,-2,2,3})
            {
                const double X = (K-(K>0 ? .5 : -.5))*429.5;
                Pareti.Emplace(FRotator(0.,S>0 ? 0. : 180.,0.), FVector(X,898.5*S,0.));
            }
            for (const int32 Lato : {-1,1})
                Lumi.Emplace(FRotator::ZeroRotator, FVector(525.*S,360.*Lato,546.5));

        }
        const bool bPareti = Ripeti(A, Arco, Pareti);
        const bool bLumi = Ripeti(A, Corona, Lumi);
        if (bPareti)
        {
            for (const int32 S : {-1,1})
            {
                Ostacolo(A, {1279.*S,0.,239.}, {39.,1732.,478.});
                for (const int32 Lato : {-1,1})
                    Ostacolo(A, {854.*S,879.*Lato,239.}, {846.,40.,478.});
            }
        }
        // Il corridoio davanti alla fila e il leggio restano riconoscibili
        // anche quando il giocatore spegne la sorgente calda a nord.
        Luce(A, {-435.,-166.,324.}, FLinearColor(.56f,.71f,1.f), 4300.f, 927.f);
        Luce(A, {565.,259.,352.}, FLinearColor(.66f,.74f,1.f), 3910.f, 826.f);
        Luce(A, {347.,-396.,189.}, FLinearColor(1.f,.573f,.281f), 1270.f, 411.f);
        Luce(A, {-623.,466.,253.}, FLinearColor(1.f,.662f,.331f), 1550.f, 498.f);
        return int32(bPareti) + int32(bLumi);
    }
}

void GolaCustodiaAggiorna(AGolaGameMode* GM)
{
    using namespace GCustodiaSala;
    if (!IsValid(GM) || GM->InteriorKind != TEXT("custodia")) return;
    const bool bSpenta = GM->Flags.Contains(TEXT("cust_spenta"));
    const bool bFurto = GM->Flags.Contains(TEXT("cust_furto"));
    for (AActor* A : GM->InteriorActors)
    {
        if (!IsValid(A)) continue;
        if (A->ActorHasTag(TagSacchi))
        {
            A->SetActorHiddenInGame(bFurto);
            A->SetActorEnableCollision(!bFurto);
            if (bFurto && GM->FocusActor.Get() == A) GM->FocusActor.Reset();
        }
        if (A->ActorHasTag(TagGrata))
        {
            TInlineComponentArray<USceneComponent*> Componenti;
            A->GetComponents(Componenti);
            for (USceneComponent* C : Componenti)
                if (IsValid(C) && C->ComponentHasTag(TagFuoco)) C->SetVisibility(!bSpenta);
        }
    }
    UE_LOG(LogTemp, Display, TEXT("[CUSTODIA_ARTE] accesa=%d sacchi=%d"), !bSpenta, !bFurto);
}

void GolaCustodiaArredo(AGolaGameMode* GM, const FVector& O)
{
    using namespace GCustodiaSala;
    if (!IsValid(GM) || !GM->GetWorld() || GM->InteriorKind != TEXT("custodia")) return;
    for (AActor* Gia : GM->InteriorActors)
    {
        if (IsValid(Gia) && Gia->ActorHasTag(TagArredo))
        {
            GolaCustodiaAggiorna(GM);
            return;
        }
    }
    int32 Modelli = 0, Punti = 0;
    for (int32 I = 0; I < NumeroPosti; ++I)
    {
        const FPostoCustodia& P = Posti[I];
        auto* A = Crea(GM, O + FVector(P.X,P.Y,0.), P.Gradi);
        if (!A) continue;
        UStaticMesh* M = Carica(P.Modello);
        if (M && A->GetStaticMeshComponent()->SetStaticMesh(M)) ++Modelli;
        else Riserva(GM, A, I);
        Ostacolo(A, FVector(0.,P.ScartoY,P.SZ*.5), FVector(P.SX,P.SY,P.SZ));
        if (I == Macine) Ostacolo(A, {0.,-141.,34.}, {49.,61.,68.});
        if (I == Sacchi) A->Tags.Add(TagSacchi);
        if (I == Fornace)
        {
            auto* Brace = Carica(TEXT("CustodiaBraci"));
            auto* Mano = Carica(TEXT("CustodiaDita"));
            Modelli += Grata(A, Brace, A->GetStaticMeshComponent()->GetStaticMesh() ? Mano : nullptr);
        }
        GM->Interactables.Add({A, P.Tipo, P.Invito});
        ++Punti;
    }
    if (auto* Sala = Crea(GM, O, 0))
    {
        auto* Arco = Carica(TEXT("CustodiaArcata"));
        auto* Corona = Carica(TEXT("CustodiaVeglia"));
        Modelli += Architettura(Sala, Arco, Corona);
    }
    GolaCustodiaAggiorna(GM);
    UE_LOG(LogTemp, Display, TEXT("[CUSTODIA_ARTE] modelli=%d/10 punti=%d/6"), Modelli, Punti);
}
