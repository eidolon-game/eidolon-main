// Carriole e tiri rimangono al proprio posto nel mercato. I soli carri
// di Soglia ricevono un cassone e due assali adeguati al terreno reale.
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Actor.h"
#include "Math/RotationMatrix.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "ProceduralMeshComponent.h"
#include "GolaAssaliCenere.inl"

extern UStaticMesh* GolaNuovoModello(const TCHAR*, const TCHAR*);
extern float GolaTerrenoAltezza(float X, float Y);

namespace GCarri
{
    static FVector Vettore(GCarroPosa::V P) { return FVector(P.x,P.y,P.z); }

    struct FFaccia
    {
        FVector A, U, V;
        double Inv;
    };

    // Le strade non hanno collisione. Campioniamo gli stessi triangoli
    // disegnati da GolaStrade, compresi i quattro vertici della sezione.
    struct FFondo
    {
        FVector Centro;
        FQuat Verso;
        double Scala;
        TArray<FFaccia> Area;

        FVector Posizione(double X, double Y) const
        {
            return Centro+Verso.RotateVector(FVector(X*Scala,Y*Scala,0.));
        }
        void Raccogli(UProceduralMeshComponent* PM)
        {
            if (!PM) return;
            const FTransform T = PM->GetComponentTransform();
            const FVector P = T.InverseTransformPosition(Centro);
            const double R = 420.*Scala;
            for (int32 I=0; I<PM->GetNumSections(); ++I)
            {
                const FProcMeshSection* Blocco = PM->GetProcMeshSection(I);
                if (!Blocco || !Blocco->bSectionVisible) continue;
                const auto& D = Blocco->ProcIndexBuffer;
                const auto& W = Blocco->ProcVertexBuffer;
                for (int32 K=0; K+2<D.Num(); K+=3)
                {
                    const FVector& A=W[D[K]].Position;
                    const FVector& B=W[D[K+1]].Position;
                    const FVector& C=W[D[K+2]].Position;
                    if (FMath::Max3(A.X,B.X,C.X)<P.X-R || FMath::Min3(A.X,B.X,C.X)>P.X+R ||
                        FMath::Max3(A.Y,B.Y,C.Y)<P.Y-R || FMath::Min3(A.Y,B.Y,C.Y)>P.Y+R) continue;
                    const FVector U=T.TransformVector(B-A), V=T.TransformVector(C-A);
                    const double DoppiaArea=U.X*V.Y-U.Y*V.X;
                    if (FMath::Abs(DoppiaArea)>1.e-5)
                        Area.Add({T.TransformPosition(A),U,V,1./DoppiaArea});
                }
            }
        }
        double operator()(double X, double Y) const
        {
            const FVector P=Posizione(X,Y);
            double H=-1.e9;
            for (const FFaccia& F : Area)
            {
                const double U=(P.X-F.A.X)*F.V.Y-(P.Y-F.A.Y)*F.V.X;
                const double A=U*F.Inv;
                if (A < -1.e-6 || A > 1.000001) continue;
                const double B=((P.Y-F.A.Y)*F.U.X-(P.X-F.A.X)*F.U.Y)*F.Inv;
                if (B>=-1.e-6 && A+B<=1.000001)
                    H=FMath::Max(H,F.A.Z+A*F.U.Z+B*F.V.Z);
            }
            if (H<-1.e8) H=GolaTerrenoAltezza(static_cast<float>(P.X),static_cast<float>(P.Y))-2.;
            return (H-Centro.Z)/Scala;
        }
    };

    static UStaticMeshComponent* Monta(UStaticMeshComponent* Radice, UStaticMesh* Mesh,
                                        const FFondo& Fondo, const GCarroPosa::Posa& Posa)
    {
        const FQuat Q=Fondo.Verso*FRotationMatrix::MakeFromXY(Vettore(Posa.X),Vettore(Posa.Y)).ToQuat();
        const FVector P=Fondo.Centro+Fondo.Verso.RotateVector(Vettore(Posa.Centro)*Fondo.Scala);
        const FVector Relativa=Radice->GetComponentTransform().InverseTransformPosition(P);
        auto* Pezzo=NewObject<UStaticMeshComponent>(Radice->GetOwner());
        if (!Pezzo) return nullptr;
        Pezzo->SetupAttachment(Radice);
        Pezzo->SetMobility(EComponentMobility::Movable);
        Pezzo->SetAbsolute(false,true,true);
        Pezzo->SetRelativeTransform(FTransform(Q,Relativa,FVector(Fondo.Scala)));
        Pezzo->SetCanEverAffectNavigation(false);
        Pezzo->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Pezzo->SetGenerateOverlapEvents(false);
        Pezzo->SetCullDistance(15000.f);
        Pezzo->SetReceivesDecals(false);
        if (!Pezzo->SetStaticMesh(Mesh)) { Pezzo->DestroyComponent(); return nullptr; }
        Pezzo->RegisterComponent();
        if (!Pezzo->IsRegistered()) { Pezzo->DestroyComponent(); return nullptr; }
        return Pezzo;
    }

    static bool Valido(UStaticMesh* Modello, FVector Minimo, FVector Massimo)
    {
        if (!IsValid(Modello) || Modello->GetStaticMaterials().IsEmpty()) return false;
        const FBox B=Modello->GetBoundingBox();
        if (!B.IsValid || !B.Min.Equals(Minimo,1.) || !B.Max.Equals(Massimo,1.)) return false;
        for (const FStaticMaterial& Parte : Modello->GetStaticMaterials()) if (!Parte.MaterialInterface) return false;
        return true;
    }
}

void GolaCarriCenere(const TArray<AActor*>& Attori, UProceduralMeshComponent* Terreno)
{
    if (!Terreno || FParse::Param(FCommandLine::Get(),TEXT("nocarrosale"))) return;
    static const FName Marchio(TEXT("GolaCarroSale"));
    static const FName Vecchio(TEXT("SM_Soglia_Carro"));
    static const FName Strade(TEXT("Strade"));
    UProceduralMeshComponent* Vie=nullptr;
    TArray<UStaticMeshComponent*> Carri;
    for (AActor* A : Attori)
    {
        if (!IsValid(A) || A->IsHidden()) continue;
        USceneComponent* Radice=A->GetRootComponent();
        if (!Radice) continue;
        if (Radice->GetFName()==Strade) Vie=Cast<UProceduralMeshComponent>(Radice);
        auto* M=Cast<UStaticMeshComponent>(Radice);
        if (M && M->IsVisible() && M->GetStaticMesh() && M->GetStaticMesh()->GetFName()==Vecchio &&
            !A->Tags.Contains(Marchio)) Carri.Add(M);
    }
    if (Carri.IsEmpty()) return;
    UStaticMesh* Cassa=GolaNuovoModello(TEXT("Oggetti"),TEXT("CarroDelSale"));
    UStaticMesh* Asse=GolaNuovoModello(TEXT("Oggetti"),TEXT("AsseDelSale"));
    if (!GCarri::Valido(Cassa,{-73.7,-307.35,57.22},{73.7,136.,177.78}) ||
        !GCarri::Valido(Asse,{-96.2,-60.,-60.},{96.2,60.,60.}))
    {
        UE_LOG(LogTemp, Warning,TEXT("[CARRI] Verificare assali, cassa, assi e materiali. Conservati %d carri"),Carri.Num());
        return;
    }
    int32 Montati=0;
    double Errore=0.;
    for (UStaticMeshComponent* Radice : Carri)
    {
        const FBox B=Radice->GetStaticMesh()->GetBoundingBox();
        if (!B.IsValid) continue;
        const FVector Est=B.GetSize(), Med=B.GetCenter();
        const bool bLungoX=Est.X>Est.Y;
        const FVector AsseLungo=bLungoX ? FVector::ForwardVector : FVector::RightVector;
        // Il timone sposta il centro del limite di circa 79,5 cm verso il tiro.
        // Si conserva il verso anche con un FBX importato ad assi scambiati.
        const FVector Coda=FVector::DotProduct(Med,AsseLungo)>0. ? -AsseLungo : AsseLungo;
        const FTransform Origine=Radice->GetComponentTransform();
        const FVector Delta=Origine.TransformVector(Coda*FMath::Max(Est.X,Est.Y));
        const double Misura=Delta.Size2D()/442.95;
        if (Misura<.4 || Misura>2.5) continue;
        FVector Centro=Origine.TransformPosition(Med);
        Centro+=Delta.GetSafeNormal2D()*(79.475*Misura);
        Centro.Z=GolaTerrenoAltezza(static_cast<float>(Centro.X),static_cast<float>(Centro.Y));
        GCarri::FFondo Fondo;
        Fondo.Scala=Misura;
        Fondo.Centro=Centro;
        Fondo.Verso=FRotator(0.,Delta.Rotation().Yaw-90.,0.).Quaternion();
        Fondo.Raccogli(Terreno);
        Fondo.Raccogli(Vie);
        if (Fondo.Area.IsEmpty()) continue;
        const auto Posa=GCarroPosa::PosaSulPiano(Fondo);
        if (!Posa.Pronto)
        {
            UE_LOG(LogTemp,Warning,TEXT("[CARRI] Pendenza irregolare a %.0f %.0f, conservato il carro originale"),Centro.X,Centro.Y);
            continue;
        }
        UStaticMeshComponent* Tavole=GCarri::Monta(Radice,Cassa,Fondo,Posa.Cassa);
        UStaticMeshComponent* Davanti=Tavole ? GCarri::Monta(Radice,Asse,Fondo,Posa.Assali[0]) : nullptr;
        UStaticMeshComponent* Dietro=Davanti ? GCarri::Monta(Radice,Asse,Fondo,Posa.Assali[1]) : nullptr;
        if (!Dietro)
        {
            if (Davanti) Davanti->DestroyComponent();
            if (Tavole) Tavole->DestroyComponent();
            continue;
        }
        // Mantiene l'attore, il blocco di collisione e ogni interazione.
        // La visibilità del vecchio disegno non si propaga ai tre figli.
        Radice->SetVisibility(false,false);
        Radice->SetCastShadow(false);
        Radice->GetOwner()->Tags.Add(Marchio);
        Errore=FMath::Max(Errore,Posa.Scarto*Misura);
        ++Montati;
    }
    UE_LOG(LogTemp, Display, TEXT("[CARRI] modelli=%d/%d ruote=%d scartoMaxCm=%.3f strade=%d"),
           Montati,Carri.Num(),Montati*4,Errore,Vie?1:0);
}
