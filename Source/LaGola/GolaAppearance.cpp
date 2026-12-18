#include "GolaAppearance.h"

FVector FGolaAppearance::BoneScale(const FName& B) const {
	const FString S = B.ToString().ToLower();
	const float Build = Mid(Corporatura) * (0.85f + Muscoli * 0.5f) * (0.9f + Grasso * 0.4f);
	if (S.Contains("spine_03") || S.Contains("chest")) return FVector(Mid(Torace) * Build, Mid(Spalle), 1.f);
	if (S.Contains("breast") || S.Contains("seno")) return Sesso == EGolaSesso::Maschile ? FVector(1.f) : FVector(Wide(Seno));   // un corpo maschile non ha seno, qualunque sia il cursore
	if (S.Contains("pelvis")) return FVector(Mid(Fianchi), Wide(Glutei), 1.f);
	if (S.Contains("spine_01") || S.Contains("waist")) return FVector(Mid(Vita) * (0.8f + Grasso * 0.6f), Mid(Vita), 1.f);
	if (S.Contains("clavicle")) return FVector(Mid(Spalle), 1.f, 1.f);
	if (S.Contains("upperarm") || S.Contains("lowerarm")) return FVector(Wide(Muscoli) * 0.6f + 0.4f, Mid(Braccia), Mid(Braccia));
	if (S.Contains("hand")) return FVector(Mid(Mani));
	if (S.Contains("thigh")) return FVector(Mid(Gambe), Wide(Cosce) * 0.5f + 0.5f, Wide(Cosce) * 0.5f + 0.5f);
	if (S.Contains("calf")) return FVector(Mid(Gambe), Mid(Polpacci), Mid(Polpacci));
	if (S.Contains("foot")) return FVector(Mid(Piedi));
	if (S.Contains("neck")) return FVector(1.f, Mid(Collo), Mid(Collo));
	if (S.Contains("head")) return FVector(Mid(Testa));
	if (S.Contains("horn") || S.Contains("corn")) return FVector(Corna == 0 ? 0.001f : 0.5f + CornaLung * 1.5f, 0.6f + CornaCurva * 0.8f, 0.5f + CornaLung * 1.5f);
	if (S.Contains("genit")) return FVector(0.001f);   // nascosti per ora
	return FVector(1.f);
}

FString FGolaAppearance::Describe() const {
	return FString::Printf(TEXT("%s — %s %s, %.0f cm, %s"), *Nome, *FGolaNpcDB::SpecieName(Specie), Sesso == EGolaSesso::Femminile ? TEXT("corpo femminile") : Sesso == EGolaSesso::Maschile ? TEXT("corpo maschile") : TEXT("corpo neutro"), HeightCm(),
		Muscoli > .75f ? TEXT("molto muscoloso") : Grasso > .7f ? TEXT("robusto") : Corporatura < .3f ? TEXT("esile") : TEXT("corporatura media"));
}

const TArray<FString>& GolaPgTratti();   /* GolaProtagonista.cpp */
static TArray<FString> GaCampi() {
	TArray<FString> F = {
		// pagina CORPO
		TEXT("Altezza"), TEXT("Corporatura"), TEXT("Muscoli"), TEXT("Grasso"), TEXT("Spalle"), TEXT("Torace"), TEXT("Seno"), TEXT("Vita"), TEXT("Fianchi"), TEXT("Glutei"), TEXT("Braccia"), TEXT("Mani"), TEXT("Gambe"), TEXT("Cosce"), TEXT("Polpacci"), TEXT("Piedi"), TEXT("Collo"), TEXT("Testa"),
		// pagina VOLTO
		TEXT("VoltoBase"), TEXT("Mascella"), TEXT("Zigomi"), TEXT("Mento"), TEXT("Naso"), TEXT("NasoLargo"), TEXT("Occhi"), TEXT("OcchiDist"), TEXT("Bocca"), TEXT("Labbra"), TEXT("Orecchie"), TEXT("Fronte"), TEXT("Eta"), TEXT("ColoreOcchi"),
		// pagina STILE
		TEXT("Capelli"), TEXT("Barba"), TEXT("Sopracciglia"), TEXT("Cicatrici"), TEXT("Tatuaggi"), TEXT("Trucco"), TEXT("Piercing"), TEXT("TrattoSpecie"), TEXT("ColorePelle"), TEXT("ColoreCapelli"), TEXT("Corna"), TEXT("CornaLung"), TEXT("CornaCurva"),
		// pagina IDENTITÀ
		TEXT("Specie"), TEXT("Sesso"), TEXT("Voce") };   // genitali nascosti per ora (restano a 0)
	const int32 Ie = F.IndexOfByKey(FString(TEXT("Eta"))); TArray<FString> Nu = GolaPgTratti(); Nu.Insert(TEXT("TipoPelle"), 0); if (Ie != INDEX_NONE) F.Insert(Nu, Ie); { const int32 Is = F.IndexOfByKey(FString(TEXT("Cicatrici"))); if (Is != INDEX_NONE) F.Insert(TEXT("MostraElmo"), Is); }   /* (24 nov) i tratti in piu nella scheda VOLTO */
	return F;
}

const TArray<FString>& FGolaCreator::Fields() { static const TArray<FString> F = GaCampi(); return F; }

// tavolozze del creatore (scelta a frecce): pelle, capelli, iride
const TArray<FLinearColor>& FGolaCreator::Palette(const FString& F) {
	static const TArray<FLinearColor> Pel = { {0.95f,0.80f,0.70f},{0.88f,0.68f,0.55f},{0.75f,0.58f,0.48f},{0.62f,0.45f,0.33f},{0.45f,0.31f,0.22f},{0.30f,0.20f,0.14f},{0.18f,0.12f,0.09f},{0.55f,0.58f,0.62f},{0.30f,0.42f,0.30f},{0.45f,0.12f,0.15f},{0.25f,0.22f,0.35f},{0.85f,0.80f,0.95f} };
	static const TArray<FLinearColor> Cap = { {0.03f,0.025f,0.02f},{0.10f,0.08f,0.06f},{0.25f,0.15f,0.08f},{0.45f,0.30f,0.15f},{0.75f,0.60f,0.35f},{0.90f,0.85f,0.70f},{0.55f,0.18f,0.08f},{0.85f,0.85f,0.88f},{0.45f,0.45f,0.48f},{0.15f,0.25f,0.60f},{0.50f,0.10f,0.45f},{0.15f,0.45f,0.20f} };
	static const TArray<FLinearColor> Occ = { {0.18f,0.10f,0.05f},{0.35f,0.22f,0.10f},{0.60f,0.40f,0.10f},{0.25f,0.45f,0.15f},{0.15f,0.50f,0.45f},{0.25f,0.45f,0.80f},{0.65f,0.80f,0.95f},{0.45f,0.47f,0.50f},{0.45f,0.20f,0.70f},{0.75f,0.08f,0.08f},{0.95f,0.75f,0.15f},{0.03f,0.03f,0.03f} };
	return F == "ColorePelle" ? Pel : F == "ColoreCapelli" ? Cap : Occ;
}
FLinearColor* FGolaCreator::ColorRef(FGolaAppearance& A, const FString& F) { return F == "ColorePelle" ? &A.Pelle : F == "ColoreCapelli" ? &A.CapelliColore : F == "ColoreOcchi" ? &A.OcchiColore : nullptr; }
int32 FGolaCreator::NearestPal(const FGolaAppearance& A, const FString& F) {
	const FLinearColor C = F == "ColorePelle" ? A.Pelle : F == "ColoreCapelli" ? A.CapelliColore : A.OcchiColore; const auto& P = Palette(F);
	int32 B = 0; float BD = 1e9f; for (int32 i = 0; i < P.Num(); i++) { const float D = FMath::Square(P[i].R - C.R) + FMath::Square(P[i].G - C.G) + FMath::Square(P[i].B - C.B); if (D < BD) { BD = D; B = i; } } return B;
}
#define GF(n) if (F == TEXT(#n)) return A.n;
#define SF(n) if (F == TEXT(#n)) { A.n = FMath::Clamp(V, 0.f, 1.f); return; }
#define SI(n, mx) if (F == TEXT(#n)) { A.n = FMath::Clamp((int32)V, 0, mx); return; }
float FGolaCreator::Get(const FGolaAppearance& A, const FString& F) {
	if (F == "TipoPelle" || F == "MostraElmo" || GolaPgTratti().Contains(F)) { const float* Tv = A.Tratti.Find(F); return Tv ? *Tv : GolaPgTratti().Contains(F) ? 0.5f : 0.f; }
	GF(Altezza) GF(Corporatura) GF(Muscoli) GF(Grasso) GF(Spalle) GF(Torace) GF(Seno) GF(Vita) GF(Fianchi) GF(Glutei) GF(Braccia) GF(Mani) GF(Gambe) GF(Cosce) GF(Polpacci) GF(Piedi) GF(Collo) GF(Testa) GF(GenitaliDim)
	GF(Mascella) GF(Zigomi) GF(Mento) GF(Naso) GF(NasoLargo) GF(Occhi) GF(OcchiDist) GF(Bocca) GF(Labbra) GF(Orecchie) GF(Fronte) GF(Eta)
	if (F == "VoltoBase") return A.VoltoBase; if (F == "Capelli") return A.Capelli; if (F == "Barba") return A.Barba; if (F == "Sopracciglia") return A.Sopracciglia; if (F == "Cicatrici") return A.Cicatrici; if (F == "Tatuaggi") return A.Tatuaggi; if (F == "Trucco") return A.Trucco; if (F == "Piercing") return A.Piercing; if (F == "TrattoSpecie") return A.TrattoSpecie; if (F == "Corna") return A.Corna; if (F == "CornaLung") return A.CornaLung; if (F == "CornaCurva") return A.CornaCurva;
	if (F.StartsWith(TEXT("Colore"))) return (float)NearestPal(A, F);
	if (F == "Specie") return (float)A.Specie; if (F == "Sesso") return (float)A.Sesso; if (F == "Voce") return A.Voce; if (F == "Genitali") return A.Genitali;
	return 0.f;
}
void FGolaCreator::Set(FGolaAppearance& A, const FString& F, float V) {
	if (F == "MostraElmo") { A.Tratti.Add(F, V >= 0.5f ? 1.f : 0.f); return; }
	if (F == "TipoPelle") { A.Tratti.Add(F, (float)FMath::Clamp((int32)V, 0, 8)); return; } if (GolaPgTratti().Contains(F)) { A.Tratti.Add(F, FMath::Clamp(V, 0.f, 1.f)); return; }
	SF(Altezza) SF(Corporatura) SF(Muscoli) SF(Grasso) SF(Spalle) SF(Torace) SF(Seno) SF(Vita) SF(Fianchi) SF(Glutei) SF(Braccia) SF(Mani) SF(Gambe) SF(Cosce) SF(Polpacci) SF(Piedi) SF(Collo) SF(Testa) SF(GenitaliDim)
	SF(Mascella) SF(Zigomi) SF(Mento) SF(Naso) SF(NasoLargo) SF(Occhi) SF(OcchiDist) SF(Bocca) SF(Labbra) SF(Orecchie) SF(Fronte) SF(Eta)
	SI(VoltoBase, 9) SI(Capelli, 14) SI(Barba, 4) SI(Sopracciglia, 4) SI(Cicatrici, 8) SI(Tatuaggi, 8) SI(Trucco, 6) SI(Piercing, 5) SI(TrattoSpecie, 3) SI(Voce, 3) SI(Genitali, 2) SI(Corna, 7) SF(CornaLung) SF(CornaCurva)
	if (F.StartsWith(TEXT("Colore"))) { const auto& P = Palette(F); if (FLinearColor* R = ColorRef(A, F)) *R = P[((int32)V % P.Num() + P.Num()) % P.Num()]; return; }
	if (F == "Specie") { A.Specie = (EGolaSpecie)FMath::Clamp((int32)V, 0, 6); if (A.Specie == EGolaSpecie::Fata) A.Specie = EGolaSpecie::ElfoScuro; return; }   // le Fate non sono giocabili (solo NPC / lore)
	if (F == "Sesso") { A.Sesso = (EGolaSesso)FMath::Clamp((int32)V, 0, 1); return; }   // solo maschile / femminile
}
void FGolaCreator::Randomize(FGolaAppearance& A) {
	A.Genitali = 0;
	for (const FString& F : Fields()) {
		if (F == "MostraElmo") continue;
		if (F == "Specie") { int32 r = FMath::RandRange(0, 5); Set(A, F, r == 4 ? 6 : r); } else if (F == "Sesso") Set(A, F, FMath::RandRange(0, 1)); else if (F.StartsWith(TEXT("Colore"))) Set(A, F, FMath::RandRange(0, Palette(F).Num() - 1));
		else if (F == "TipoPelle" || F == "VoltoBase" || F == "Capelli" || F == "Barba" || F == "Sopracciglia" || F == "Cicatrici" || F == "Tatuaggi" || F == "Trucco" || F == "Piercing" || F == "TrattoSpecie" || F == "Voce") Set(A, F, FMath::RandRange(0, 6));
		else Set(A, F, FMath::FRandRange(0.2f, 0.8f));
	}
	if (A.Specie == EGolaSpecie::Demone) { A.Pelle = FLinearColor(0.45f, 0.12f, 0.15f); A.Corna = FMath::RandRange(1, 7); } if (A.Specie == EGolaSpecie::Fata) A.Pelle = FLinearColor(0.85f, 0.8f, 0.95f); if (A.Specie == EGolaSpecie::ElfoScuro) { A.Pelle = FLinearColor(0.25f, 0.22f, 0.35f); A.CapelliColore = FLinearColor(0.9f, 0.9f, 0.95f); }
}
