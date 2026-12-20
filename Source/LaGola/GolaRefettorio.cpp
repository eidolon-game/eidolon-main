// L'accampamento, le sue interazioni e l'ingresso hanno la precedenza.
// Le quattro file di '=' sono mensa solo qui. Altrove indicano anche ponti.
#include "GolaGameMode.h"
#include "GolaRefettorio.inl"
#include "CollisionQueryParams.h"
#include "CollisionShape.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "Materials/MaterialInterface.h"

extern UStaticMesh* GolaNuovoModello(const TCHAR*,const TCHAR*);
extern const TArray<FVector2D>* GolaSezioniPunti(TCHAR);

namespace GolaRefettorioPiano
{
    struct FArredo
    {
        const TCHAR* Nome;
        FVector Basso;
        FVector Alto;
    };
    static const FArredo Modelli[] = {
        {TEXT("RefettorioMensa"), {-241.87,-74.9,-7.6}, {239.,74.9,126.4}},
        {TEXT("RefettorioCamino"), {-177.,-38.2,-7.4}, {177.,38.2,333.1}}
    };

    static UStaticMesh* Leggi(int32 I)
    {
        const FArredo& Modello = Modelli[I];
        UStaticMesh* M = GolaNuovoModello(TEXT("Oggetti"),Modello.Nome);
        if (!IsValid(M) || M->GetStaticMaterials().IsEmpty()) return nullptr;
        const FBox B = M->GetBoundingBox();
        if (!B.IsValid || !B.Min.Equals(Modello.Basso,.5) || !B.Max.Equals(Modello.Alto,.5)) return nullptr;
        for (const FStaticMaterial& Voce : M->GetStaticMaterials())
            if (!Voce.MaterialInterface) return nullptr;
        return M;
    }

    static bool Monta(AGolaGameMode* GM, UStaticMesh* Modello, const FPosto& R, const FVector& Zero)
    {
        UWorld* W = GM->GetWorld();
        const double X = Zero.X+R.P.X, Y = Zero.Y+R.P.Y;
        const double Centro = GolaRilievoQuota(float(X),float(Y));
        double MinZ = Centro, MaxZ = Centro;
        const double H = R.Camino ? 333. : 86.;
        for (int32 J=-2; J<=2; ++J)
        for (int32 I=-2; I<=2; ++I)
        {
            // La faccia posteriore della cornice penetra di due cm nella roccia.
            const float Xp = float(X+I*.5*(R.Camino && R.Rx==39 ? 32 : R.Rx));
            const float Yp = float(Y+J*.5*(R.Camino && R.Ry==39 ? 32 : R.Ry));
            const double Zp = GolaRilievoQuota(Xp,Yp);
            if (!FMath::IsFinite(Zp) || GolaRilievoSoffitto(Xp,Yp) < (R.Camino?353.f:155.f)) return false;
            MinZ = FMath::Min(MinZ,Zp);
            MaxZ = FMath::Max(MaxZ,Zp);
            if (MaxZ-MinZ>6.) return false;
        }
        // Esclude pareti e ingombri reali non descritti dai marcatori.
        const FVector Meta(R.Camino ? 177. : 243.,R.Camino ? 39. : 75.,(H+6.)*.5);
        const FRotator Rot(0.,double(R.Yaw),0.);
        const FVector Base(X,Y,MaxZ);
        const FVector Impronta = R.Camino ? FVector(172.,18.,150.) : FVector(241.,73.,35.);
        const FVector Sonda = Base+Rot.RotateVector(R.Camino ? FVector(0.,-15.,163.) : FVector(0.,0.,48.));
        FCollisionQueryParams Filtro(SCENE_QUERY_STAT(GolaRefettorio),false,GM);
        if (W->OverlapBlockingTestByChannel(Sonda,Rot.Quaternion(),ECC_Pawn,
                                           FCollisionShape::MakeBox(Impronta),Filtro)) return false;
        FActorSpawnParameters Opzioni;
        Opzioni.Owner = GM;
        Opzioni.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        AStaticMeshActor* A = W->SpawnActor<AStaticMeshActor>(Base,Rot,Opzioni);
        if (!IsValid(A)) return false;
        UStaticMeshComponent* Vista = A->GetStaticMeshComponent();
        Vista->SetMobility(EComponentMobility::Movable);
        Vista->SetCanEverAffectNavigation(false);
        Vista->SetGenerateOverlapEvents(false);
        Vista->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Vista->bNeverDistanceCull = true;
        if (!Vista->SetStaticMesh(Modello)) { A->Destroy(); return false; }
        // Lo stesso attore porta la collisione e la geometria. Il bordo basso
        // delle panche non è un gradino che possa lanciare il personaggio.
        UBoxComponent* Corpo = NewObject<UBoxComponent>(A);
        Corpo->SetMobility(EComponentMobility::Movable);
        Corpo->SetupAttachment(Vista);
        Corpo->BodyInstance.bAutoWeld = false;
        Corpo->InitBoxExtent(Meta);
        Corpo->SetRelativeLocation(FVector(0.,0.,Meta.Z-6.));
        Corpo->SetCollisionProfileName(TEXT("BlockAllDynamic"));
        Corpo->SetGenerateOverlapEvents(false);
        Corpo->SetCanEverAffectNavigation(true);
        Corpo->CanCharacterStepUpOn = ECB_No;
        Corpo->RegisterComponent();
        if (!Corpo->IsRegistered()) { A->Destroy(); return false; }
        A->Tags.Add(R.Camino ? FName(TEXT("GolaCaminoSpento")) : FName(TEXT("GolaMensa")));
        GM->FloorActors.Add(A);
        UE_LOG(LogTemp,Log,TEXT("[REFETTORIO] nome=%s xyz=%s yaw=%d"),*Modello->GetName(),*Base.ToCompactString(),R.Yaw);
        return true;
    }

    // Mantiene lo stesso percorso di GolaPosaTendaCampo20 anche davanti alla
    // nicchia, senza cambiare le caselle o interrogare la navigazione asincrona.
    template<class TLibera>
    static bool Rotta(const AGolaGameMode* GM, TLibera Libera, TArray<FVector>& Centri)
    {
        const int32 N = GM->MapN;
        const FIntPoint Su = GM->StairsUp, Giu = GM->StairsDown;
        const bool bNicchia = GM->NicchiaUscita.X>=0;
        const FIntPoint Meta = bNicchia ? Giu-GM->NicchiaDir : Giu;
        if (Su == Giu || !Libera(Su) || !Libera(Giu) || !Libera(Meta)) return false;
        auto Id = [N](FIntPoint Q){ return Q.Y*N+Q.X; };
        const FIntPoint Dir[]={{1,0},{-1,0},{0,1},{0,-1}};
        TArray<int32> Padre;
        Padre.Init(INDEX_NONE,N*N);
        TArray<FIntPoint> Fila;
        Fila.Reserve(N*N);
        Padre[Id(Su)]=Id(Su);
        Fila.Add(Su);
        for (int32 I=0; I<Fila.Num() && Padre[Id(Meta)]==INDEX_NONE; ++I)
        {
            const FIntPoint Da = Fila[I];
            if (bNicchia && Da==Giu) continue;
            for (const FIntPoint& D : Dir)
            {
                const FIntPoint A = Da+D;
                if (!Libera(A) || Padre[Id(A)]!=INDEX_NONE) continue;
                Padre[Id(A)] = Id(Da);
                Fila.Add(A);
            }
        }
        if (Padre[Id(Meta)]==INDEX_NONE) return false;
        for (int32 I=Id(Meta); I!=Id(Su); I=Padre[I])
        {
            const FIntPoint Q(I%N,I/N);
            const int32 Prec = Padre[I];
            const FVector A = GM->TileToWorld(Q);
            const FVector B = GM->TileToWorld(FIntPoint(Prec%N,Prec/N));
            if (GM->ZoneMap[I] == 1 || GM->ZoneMap[Prec] == 1)
            {
                Centri.Add(A);
                Centri.Add((A+B)*.5);
                Centri.Add(B);
            }
        }
        return true;
    }
}

void GolaRefettorio(AGolaGameMode* GM, int32 Piano, FIntPoint Cassa, FIntPoint Fuoco, const FVector* Tenda)
{
    using namespace GolaRefettorioPiano;
    if (!IsValid(GM) || !GM->GetWorld() || Piano<1 || Piano>10 ||
        !FMath::IsNearlyEqual(GM->Tile,260.f,.01f) || GM->MapN < Lato ||
        GM->Map.Num()!=GM->MapN*GM->MapN || GM->ZoneMap.Num()!=GM->Map.Num() ||
        GM->ZoneRects.IsEmpty()) return;
    const FIntRect& Sala = GM->ZoneRects[0];
    const TArray<FVector2D>* Tavole = GolaSezioniPunti(TEXT('='));
    if (!Tavole || Sala.Width()!=Lato || Sala.Height()!=Lato ||
        Sala.Min.X < 0 || Sala.Min.Y < 0 || Sala.Max.X > GM->MapN || Sala.Max.Y > GM->MapN) return;
    const FVector Zero = GM->TileToWorld(Sala.Min);
    bool Segni[Lato*Lato]{};
    for (const FVector2D& D : *Tavole)
    {
        const int32 X=FMath::RoundToInt32((D.X-Zero.X)/Passo);
        const int32 Y=FMath::RoundToInt32((D.Y-Zero.Y)/Passo);
        if (X>=0 && X<Lato && Y>=0 && Y<Lato) Segni[Y*Lato+X]=true;
    }
    const int32 Giro=Orientamento(Segni);
    if (Giro<0) return;
    const bool bBivacco=Piano%5==0;
    FIntPoint TendaQ(-1,-1);
    if (Tenda) TendaQ=FIntPoint(FMath::RoundToInt32(Tenda->X/GM->Tile)+GM->MapN/2,
                              FMath::RoundToInt32(Tenda->Y/GM->Tile)+GM->MapN/2);
    auto Percorribile = [&](FIntPoint Q)
    {
        return GM->Walk(Q) && !GM->IsVoid(Q) && !GM->IsNicchia(Q) && Q!=Cassa &&
               Q!=TendaQ && (!bBivacco || Q!=Fuoco);
    };
    TArray<FVector> Percorso;
    if (!Rotta(GM,Percorribile,Percorso))
    {
        UE_LOG(LogTemp,Warning,TEXT("[REFETTORIO] rinuncia percorso non confermato"));
        return;
    }
    // Come nell'ingresso, otto raggi e un passo in più per il controllo
    // del giocatore. Tratto campionato ogni 19,5 cm al massimo.
    const FVector Origine = GM->TileToWorld(GM->StairsUp);
    FVector Verso = FVector::ZeroVector;
    int32 Tratto = -1;
    for (int32 D=0; D<8; ++D)
    {
        const FVector Asse = FRotator(0.,D*45.,0.).Vector();
        int32 Passi=0;
        for (int32 K=1; K<=8 && GM->IsWalkableWorld(Origine+Asse*GM->Tile*K); ++K) ++Passi;
        if (Passi>Tratto) { Tratto=Passi; Verso=Asse; }
    }
    const double Avanzo = Tratto>=2 ? GM->Tile*FMath::Min(2.f,Tratto-.5f) : 0.;
    TArray<FVector2D> Segnali;
    for (TCHAR S : {TEXT('A'),TEXT('T'),TEXT('L'),TEXT('B'),TEXT('R'),TEXT('S')})
        if (const TArray<FVector2D>* Elenco=GolaSezioniPunti(S))
            for (const FVector2D& V : *Elenco)
                if (V.X>=Zero.X && V.X<=Zero.X+Fondo && V.Y>=Zero.Y && V.Y<=Zero.Y+Fondo)
                    Segnali.Add(V);
    auto Aperta = [&](int X,int Y)
    {
        const FIntPoint Q = Sala.Min+FIntPoint(X,Y);
        return Percorribile(Q) && GM->ZoneMap[Q.Y*GM->MapN+Q.X]==1;
    };
    auto Parete = [&](int X,int Y)
    {
        const FIntPoint Q = Sala.Min+FIntPoint(X,Y);
        return !GM->Walk(Q) && !GM->IsVoid(Q) && !GM->IsNicchia(Q);
    };
    UStaticMesh* Mensa = Leggi(0);
    UStaticMesh* Camino = Leggi(1);
    bool bFocolare = false;
    auto Posiziona = [&](const FPosto& R)
    {
        UStaticMesh* Forma = R.Camino ? Camino : Mensa;
        if (!Forma) return false;
        auto Sfiora = [&](const FVector& P,double Margine)
        {
            return R.Riserva(P.X-Zero.X,P.Y-Zero.Y,Margine);
        };
        for (const FIntPoint& Q : {GM->StairsUp,GM->StairsDown,GM->StairsUp-GM->IngressoDir,
                                  GM->StairsDown-GM->NicchiaDir,GM->NicchiaUscita,GM->CordaSu})
            if (Q.X>=0 && Q.Y>=0 && Sfiora(GM->TileToWorld(Q),310.)) return false;
        if (Sfiora(GM->TileToWorld(Cassa),170.) || (Tenda && Sfiora(*Tenda,230.)) ||
            (bBivacco && Sfiora(GM->TileToWorld(Fuoco),240.))) return false;
        for (int32 I=0; I<=40; ++I)
            if (Sfiora(Origine+Verso*((Avanzo+GM->Tile)*I/40.),80.)) return false;
        for (const FVector& P : Percorso) if (Sfiora(P,50.)) return false;
        for (const FVector2D& M : Segnali)
            if (R.Riserva(M.X-Zero.X,M.Y-Zero.Y,136.)) return false;
        for (const FInteractable& It : GM->Interactables)
            if (IsValid(It.Actor) && Sfiora(It.Actor->GetActorLocation(),146.)) return false;
        if (!Monta(GM,Forma,R,Zero)) return false;
        if (R.Camino) bFocolare=true;
        return true;
    };
    const int32 Totale = Arreda(Giro,Aperta,Parete,Posiziona);
    UE_LOG(LogTemp,Display,TEXT("[REFETTORIO] piano=%d giro=%d mense=%d camino=%d disponibili=%d,%d"),
           Piano,Giro,Totale-int32(bFocolare),int32(bFocolare),int32(Mensa!=nullptr),int32(Camino!=nullptr));
}
