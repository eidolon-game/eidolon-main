// Le Cripte di Sale hanno quattro lastre per lato. L'orientamento casuale
// del modulo non sposta le venature, proiettate nello spazio della stanza.
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"

bool GolaRivestiLastre(UHierarchicalInstancedStaticMeshComponent* Pezzi, int32 Piano, float LatoCasella)
{
    if (!IsValid(Pezzi) || Piano < 1 || Piano > 10 || !FMath::IsFinite(LatoCasella) || LatoCasella <= 0.f)
        return false;
    const UStaticMesh* Modulo = Pezzi->GetStaticMesh();
    if (!IsValid(Modulo) || Modulo->GetPathName() != TEXT("/Game/Eidolon/Kit/SM_B01_04_A.SM_B01_04_A"))
        return false;
    UMaterialInterface* Pietra = LoadObject<UMaterialInterface>(nullptr,
        TEXT("/Game/LaGola/Materiali/M_LastreDiSale.M_LastreDiSale"),nullptr,LOAD_NoWarn | LOAD_Quiet);
    const int32 Voci = Pezzi->GetNumMaterials();
    if (!Pietra || Voci < 1)
    {
        UE_LOG(LogTemp, Display, TEXT("[LASTRE] piano=%d kit di riserva"), Piano);
        return false;
    }
    UMaterialInstanceDynamic* Rivestimento = UMaterialInstanceDynamic::Create(Pietra,Pezzi);
    if (!Rivestimento) return false;
    Rivestimento->SetScalarParameterValue(TEXT("LatoLastraCm"),LatoCasella*.25f);
    for (int32 I=0; I<Voci; ++I) Pezzi->SetMaterial(I,Rivestimento);
    UE_LOG(LogTemp, Display, TEXT("[LASTRE] piano=%d kit=SM_B01_04_A voci=%d lato_cm=%.2f materiale=%s"),
        Piano,Voci,LatoCasella*.25f,*Pietra->GetName());
    return true;
}
