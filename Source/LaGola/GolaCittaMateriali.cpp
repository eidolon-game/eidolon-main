// MATERIALI FOTOGRAFICI SULLE CASE DI SOGLIA (14 nov) — le case del vecchio kit di Blender avevano intonaco bianco piatto e tegole arancioni lisce.
// A città costruita, ogni materiale dei modelli viene riconosciuto dal nome e sostituito con un PBR Poly Haven (già importato in /Game/LaGola/Tex/PH2)
// sul materiale proiettato nel mondo M_Gola_PBR: intonaco rovinato, tegole, legno scrostato, pietra. Nessun .h: void GolaCittaMateriali(TArray<AActor*>&, UObject*);
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "Materials/Material.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/Texture.h"

// Solo sostituzioni compatibili. Il selciato e il terreno hanno gia' materiali locali dedicati.
static UMaterialInterface* GcmRiservaLocale(UObject* Outer, const TCHAR* Id, float Scala, FLinearColor Tinta)
{
    static const TMap<FString, const TCHAR*> Superfici = {
        {TEXT("old_planks_02"), TEXT("Legno_Marcio")},
        {TEXT("weathered_peeling_timber"), TEXT("Legno_Marcio")},
        {TEXT("medieval_wood"), TEXT("Legno_Case")},
        {TEXT("raw_plank_wall"), TEXT("Legno_Case")},
        {TEXT("roof_planks"), TEXT("Legno_Case")},
        {TEXT("wood_shutter"), TEXT("Legno_Case")},
        {TEXT("wooden_gate"), TEXT("Legno_Case")},
        {TEXT("old_stone_wall"), TEXT("Pietra_Soglia")},
        {TEXT("stacked_stone_wall"), TEXT("Pietra_Soglia")},
        {TEXT("mossy_stone_wall"), TEXT("Pietra_Soglia")},
        {TEXT("castle_wall_slates"), TEXT("Pietra_Soglia")},
        {TEXT("medieval_blocks_05"), TEXT("Pietra_Soglia")},
        {TEXT("rock_wall_10"), TEXT("Roccia_Bagnata")},
        {TEXT("rock_wall_13"), TEXT("Roccia_Bagnata")},
        {TEXT("ferro_battuto"), TEXT("Ferro_Battuto")}
    };
    const TCHAR* const* Nome = Superfici.Find(Id);
    if (!Nome || Scala <= 0.f) return nullptr;

    static TWeakObjectPtr<UMaterial> Base;
    if (!Base.IsValid()) Base = LoadObject<UMaterial>(nullptr,
        TEXT("/Game/LaGola/Materials/M_GolaTriplanar2.M_GolaTriplanar2"), nullptr, LOAD_NoWarn | LOAD_Quiet);
    if (!Base.IsValid() || !Base->GetUsageByFlag(MATUSAGE_InstancedStaticMeshes)) return nullptr;

    // Il master locale usa tre texture distinte e ripetizioni per metro (Scala e' in cm).
    auto Carica = [Nome](const TCHAR* Suffisso) {
        const FString Percorso = FString::Printf(TEXT("/Game/LaGola/Textures/T_%s_%s.T_%s_%s"),
            *Nome, Suffisso, *Nome, Suffisso);
        return LoadObject<UTexture>(nullptr, *Percorso, nullptr, LOAD_NoWarn | LOAD_Quiet);
    };
    UTexture* Colore = Carica(TEXT("D"));
    UTexture* Normale = Carica(TEXT("N"));
    UTexture* Rugosita = Carica(TEXT("R"));
    if (!Colore || !Normale || !Rugosita) return nullptr;
    UMaterialInstanceDynamic* Locale = UMaterialInstanceDynamic::Create(Base.Get(), Outer);
    if (!Locale) return nullptr;
    Locale->SetTextureParameterValue(TEXT("Albedo"), Colore);
    Locale->SetTextureParameterValue(TEXT("Normal"), Normale);
    Locale->SetTextureParameterValue(TEXT("Rough"), Rugosita);
    Locale->SetScalarParameterValue(TEXT("Tiling"), 100.f / Scala);
    Locale->SetVectorParameterValue(TEXT("Tint"), Tinta);
    return Locale;
}

UMaterialInterface* GcmPBR(UObject* Outer, const TCHAR* Id, float Scala, FLinearColor Tinta)   /* usata anche dai piani (GolaGameMode) */
{
	static UMaterialInterface* MP = nullptr; static bool bT = false; static TMap<FString, TArray<UTexture*>> Px;
	if (!bT) { bT = true; MP = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/Tex/M_Gola_PBR.M_Gola_PBR"), nullptr, LOAD_NoWarn | LOAD_Quiet); if (MP) MP->AddToRoot(); }
	if (!MP) return GcmRiservaLocale(Outer, Id, Scala, Tinta);
	TArray<UTexture*>* S = Px.Find(Id);
	if (!S) { TArray<UTexture*> V; for (const TCHAR* Sf : { TEXT("_C"), TEXT("_N"), TEXT("_ARM") }) { const FString Nm = FString::Printf(TEXT("T_PH2_%s%s"), Id, Sf);
			UTexture* T = LoadObject<UTexture>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Tex/PH2/%s.%s"), *Nm, *Nm), nullptr, LOAD_NoWarn | LOAD_Quiet); if (T) T->AddToRoot(); V.Add(T); }
		S = &Px.Add(Id, V); }
	if (!(*S)[0] || !(*S)[1] || !(*S)[2]) return GcmRiservaLocale(Outer, Id, Scala, Tinta);
	UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(MP, Outer);
	D->SetTextureParameterValue("Tex", (*S)[0]); D->SetTextureParameterValue("Nor", (*S)[1]); D->SetTextureParameterValue("Arm", (*S)[2]);
	D->SetScalarParameterValue("Scala", Scala); D->SetVectorParameterValue("Color", Tinta * 0.5f);   /* (14 nov) M_Gola_PBR moltiplica per 2: 0,5 = neutro. Prima tutto schiarito fino al doppio (suolo verde-lime, case slavate) */
	return D;
}

// (21 nov) prato dove il terreno è dolce, roccia dove è ripido (M_Gola_Pendio, Content\Python\gola_pendio.py). nullptr se manca: si usa GcmPBR.
UMaterialInterface* GcmPendio(UObject* Outer, const TCHAR* IdA, float ScA, FLinearColor TintA, const TCHAR* IdB, float ScB, FLinearColor TintB, float Soglia)
{
	static UMaterialInterface* MP = nullptr; static bool bT = false;
	if (!bT) { bT = true; MP = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/Tex/M_Gola_Pendio.M_Gola_Pendio"), nullptr, LOAD_NoWarn | LOAD_Quiet); if (MP) MP->AddToRoot(); }
	if (!MP) return nullptr;
	UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(MP, Outer);
	for (int32 k = 0; k < 2; k++) { const TCHAR* Id = k ? IdB : IdA; const TCHAR* Suf = k ? TEXT("B") : TEXT("A");
		static const TCHAR* Tipi[3][2] = { { TEXT("_C"), TEXT("Tex") }, { TEXT("_N"), TEXT("Nor") }, { TEXT("_ARM"), TEXT("Arm") } };
		for (int32 t = 0; t < 3; t++) { const FString Nm = FString::Printf(TEXT("T_PH2_%s%s"), Id, Tipi[t][0]);
			UTexture* Tx = LoadObject<UTexture>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Tex/PH2/%s.%s"), *Nm, *Nm), nullptr, LOAD_NoWarn | LOAD_Quiet);
			if (!Tx) { UE_LOG(LogTemp, Warning, TEXT("[Gola] GcmPendio: manca %s"), *Nm); return nullptr; }
			Tx->AddToRoot(); D->SetTextureParameterValue(FName(FString(Tipi[t][1]) + Suf), Tx); }
		D->SetScalarParameterValue(FName(FString(TEXT("Scala")) + Suf), k ? ScB : ScA); D->SetVectorParameterValue(FName(FString(TEXT("Color")) + Suf), k ? TintB : TintA); }
	D->SetScalarParameterValue(TEXT("Soglia"), Soglia);
	return D;
}

void GolaCittaMateriali(TArray<AActor*>& FloorActors, UObject* Outer)
{
	struct FRegola { TArray<const TCHAR*> Chiavi; const TCHAR* Id; float Scala; FLinearColor Tinta; };
	static const FRegola Regole[] = {
		{ { TEXT("tegol"), TEXT("tetto"), TEXT("roof"), TEXT("coppi"), TEXT("tile") }, TEXT("clay_roof_tiles_02"), 260.f, FLinearColor(0.8f, 0.72f, 0.66f) },
		{ { TEXT("paglia"), TEXT("thatch"), TEXT("fieno") }, TEXT("thatch_roof_angled"), 300.f, FLinearColor::White },
		{ { TEXT("intonac"), TEXT("plaster"), TEXT("muro"), TEXT("wall"), TEXT("bianco"), TEXT("white"), TEXT("calce") }, TEXT("worn_mossy_plasterwall"), 340.f, FLinearColor(0.78f, 0.74f, 0.68f) },
		{ { TEXT("slot:m_soglia_ferro"), TEXT("slot:m_argano_ferro") }, TEXT("ferro_battuto"), 90.f, FLinearColor::White },
        { { TEXT("legn"), TEXT("wood"), TEXT("trave"), TEXT("plank"), TEXT("asse"), TEXT("timber"), TEXT("porta"), TEXT("door") }, TEXT("weathered_peeling_timber"), 180.f, FLinearColor(0.7f, 0.62f, 0.55f) },
		{ { TEXT("pietr"), TEXT("stone"), TEXT("sasso"), TEXT("roccia"), TEXT("base"), TEXT("zoccolo") }, TEXT("old_stone_wall"), 260.f, FLinearColor::White },
		{ { TEXT("marmo"), TEXT("marble") }, TEXT("medieval_blocks_05"), 300.f, FLinearColor(0.85f, 0.83f, 0.8f) },   /* il tempio: pietra squadrata vecchia, non marmo bianco liscio */
		{ { TEXT("coccio"), TEXT("terracott") }, TEXT("terracotta_floor_tiles"), 200.f, FLinearColor::White },
	};
	TMap<FString, UMaterialInterface*> Fatti; TSet<FString> Ignoti; int32 Cambiati = 0;
	for (AActor* A : FloorActors) { if (!A) continue;
		TArray<UStaticMeshComponent*> Cs; A->GetComponents(Cs);
		for (UStaticMeshComponent* C : Cs) { const UStaticMesh* SM = C->GetStaticMesh(); if (!SM) continue;
			if (A->ActorHasTag(TEXT("GolaEsternoCenere"))) continue;
			const FString Mn = SM->GetName(); if (!Mn.StartsWith(TEXT("SM_Soglia")) && !Mn.StartsWith(TEXT("SM_Borgo")) && !Mn.Contains(TEXT("Casa")) && Mn != TEXT("SM_Argano_Marcio")) continue;   // solo i modelli del vecchio kit della città
			for (int32 i = 0; i < C->GetNumMaterials(); i++) { UMaterialInterface* M = C->GetMaterial(i); if (!M) continue; FString N = M->GetName().ToLower();
                // Carro e argano conservano il nome dello slot anche quando il materiale e' WorldGrid.
                if (N.Contains(TEXT("worldgrid")) && SM->GetStaticMaterials().IsValidIndex(i))
                    N = FString(TEXT("slot:")) + SM->GetStaticMaterials()[i].MaterialSlotName.ToString().ToLower();
                else if (Mn == TEXT("SM_Argano_Marcio")) continue;
				if (N.StartsWith(TEXT("materialinstancedynamic"))) continue;   // già sostituito / colorato dal codice
				if (Mn.Contains(TEXT("Torre")) || Mn.Contains(TEXT("Chiesa")) || Mn.Contains(TEXT("Castell")) || Mn.Contains(TEXT("Mura"))) {   /* (22 nov) torri, chiesa, castello: pietra squadrata scura e ardesia (con l intonaco chiaro sembravano di plastica accanto alle case vere) */
					const bool bTetto = N.Contains(TEXT("tett")) || N.Contains(TEXT("roof")) || N.Contains(TEXT("tegol")) || N.Contains(TEXT("coppi")) || N.Contains(TEXT("tile")); const bool bMuro = !bTetto && (N.Contains(TEXT("intonac")) || N.Contains(TEXT("plaster")) || N.Contains(TEXT("muro")) || N.Contains(TEXT("wall")) || N.Contains(TEXT("pietr")) || N.Contains(TEXT("stone")) || N.Contains(TEXT("marmo")) || N.Contains(TEXT("bianco")) || N.Contains(TEXT("calce")));
					if (bTetto || bMuro) { const FString Kt = (bTetto ? TEXT("#tetto_torre") : TEXT("#muro_torre")); UMaterialInterface** Gt = Fatti.Find(Kt); UMaterialInterface* Mt = Gt ? *Gt : (bTetto ? GcmPBR(Outer, TEXT("roof_slates_02"), 220.f, FLinearColor(0.5f, 0.5f, 0.52f)) : GcmPBR(Outer, TEXT("castle_wall_slates"), 260.f, FLinearColor(0.6f, 0.6f, 0.58f)));
						if (!Gt) Fatti.Add(Kt, Mt); if (Mt) { C->SetMaterial(i, Mt); Cambiati++; continue; } } }
				UMaterialInterface** Gia = Fatti.Find(N); if (Gia) { if (*Gia) { C->SetMaterial(i, *Gia); Cambiati++; } continue; }
				UMaterialInterface* Nuovo = nullptr;
				for (const FRegola& R : Regole) { bool bOk = false; for (const TCHAR* K : R.Chiavi) if (N.Contains(K)) { bOk = true; break; } if (bOk) { Nuovo = GcmPBR(Outer, R.Id, R.Scala, R.Tinta); break; } }
				Fatti.Add(N, Nuovo); if (Nuovo) { C->SetMaterial(i, Nuovo); Cambiati++; } else Ignoti.Add(N); } } }
	UE_LOG(LogTemp, Log, TEXT("[Gola] materiali fotografici sulle case: %d slot cambiati; materiali non riconosciuti: %s"), Cambiati, *FString::Join(Ignoti.Array(), TEXT(", ")));
	{ /* (21 nov) DIAGNOSI dei pezzi a scacchi grigi (materiale mancante = WorldGridMaterial del motore): nome del modello e posizione nel registro, [SCACCHI] */
	  int32 MzN = 0; for (AActor* A : FloorActors) { if (!A) continue; TArray<UStaticMeshComponent*> MzCs; A->GetComponents<UStaticMeshComponent>(MzCs);
		for (UStaticMeshComponent* C : MzCs) for (int32 i = 0; i < C->GetNumMaterials() && MzN < 40; i++) { UMaterialInterface* M = C->GetMaterial(i);
		  if (!M || M->GetName().Contains(TEXT("WorldGrid")) || (M->GetMaterial() && M->GetMaterial()->GetName().Contains(TEXT("WorldGrid")))) { MzN++;
			UE_LOG(LogTemp, Warning, TEXT("[SCACCHI] %s slot %d (%s) in %s a %s"), C->GetStaticMesh() ? *C->GetStaticMesh()->GetName() : TEXT("?"), i, M ? *M->GetName() : TEXT("nessuno"), *A->GetName(), *C->GetComponentLocation().ToCompactString()); } } }
	  UE_LOG(LogTemp, Log, TEXT("[Gola] pezzi con materiale a scacchi: %d"), MzN); }
}
