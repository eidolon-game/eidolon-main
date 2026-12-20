// STORIE E COSE CHE SUCCEDONO (21 nov) — Brendon: "voglio un mondo vivo con quest varie tipo Skyrim o Red Dead Redemption... evita quest ripetitive".
// Legge Content_Raw\Dati\storie.txt (formato in Docs\QUEST_SECONDARIE.md) e lo collega al gioco:
//  - avvio delle storie e degli eventi (condizioni su piano, giorno, ora, segni, karma, rango);
//  - comparse: persone in più in città, con un corpo MakeHuman, in un luogo e in certe ore, finché la storia le usa;
//  - dialoghi a scelte sui personaggi con un nome e sulle comparse (si sostituiscono al menu del personaggio nella fase giusta);
//  - azioni delle scelte (fase, segni, monete, materiali, affinità, reputazione, onore, Gola, voci, partenze e morti, reati);
//  - eventi "quando": inizio, piano N, luogo X (con ore), giorni N, uccidi <nome>, timer, vicino a una comparsa.
// Lo stato sta tutto nei segni (Flags) della partita, quindi si salva da solo: "stof:<storia>=<fase>", "<storia>_fine", "stoesito:<storia>=<esito>".
// Meccaniche non ancora scritte (orme, pedinamento, furtività, duello, segni di gesso, oggetti nascosti nei piani, folla, regia):
// per ora hanno un ripiego che lascia la storia completabile (vedi GsMeccanica) e un avviso [STORIE] nel registro.
#include "GolaGameMode.h"
#include "GolaCharacter.h"
#include "GolaAnimInstance.h"
#include "Animation/SkeletalMeshActor.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Animation/AnimSequence.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/PackageName.h"
#include "Misc/CommandLine.h"

void GolaGroundRig(ASkeletalMeshActor* SA, float GroundZ);
extern float GolaTerrenoAltezza(float X, float Y);

namespace {
struct FGsScelta { FString Testo, Cond, Azioni; int32 Next = -1; };
struct FGsNodo { int32 Num = 0; FString Chi, Battuta; TArray<FGsScelta> Scelte; };
struct FGsDialogo { FString Chi, Cond; TArray<FGsNodo> Nodi; };
struct FGsQuando { FString Evento, Azioni; };
struct FGsFase { int32 N = 0; FString Obiettivo; TArray<FGsDialogo> Dialoghi; TArray<FGsQuando> Quando; };
struct FGsComparsa { FString Id, Nome, Corpo, Luogo; int32 Ora0 = 0, Ora1 = 24; };
struct FGsStoria { FString Id, Titolo, Avvio; bool bEvento = false; FString EvLuogo; int32 EvOra0 = 0, EvOra1 = 24; float EvProb = 0.f;
	TArray<FGsComparsa> Comparse; TArray<FGsFase> Fasi; };
TArray<FGsStoria> GsStorie; bool GsLette = false;
struct FGsAttore { TWeakObjectPtr<ASkeletalMeshActor> A; FString Storia, Id, Luogo; bool bVia = false; };
TArray<FGsAttore> GsAttori;
struct FGsTimer { FString Storia, Id; double Fine = 0.0; };
TArray<FGsTimer> GsTimer;
TMap<FString, double> GsInizioFase;   /* storia -> secondi di gioco all'inizio della fase (per "giorni N" e i ripieghi) */
TMap<FString, int32> GsUltimoGiorno;   /* evento -> giorno dell'ultimo tiro di dado */
FString GsParlaStoria; int32 GsParlaFase = 0, GsParlaDialogo = 0;
TArray<FString> GsVoci;                /* voci nate dalle storie: le racconta l'oste */

FString GsTrim(const FString& S) { return S.TrimStartAndEnd(); }

void GsLeggi()
{
	if (GsLette) return; GsLette = true;
	TArray<FString> L; if (!FFileHelper::LoadFileToStringArray(L, *(FPaths::ProjectDir() / TEXT("Content_Raw/Dati/storie.txt")))) { UE_LOG(LogTemp, Warning, TEXT("[STORIE] storie.txt non trovato")); return; }
	FGsStoria* S = nullptr; FGsFase* F = nullptr; FGsDialogo* D = nullptr; FGsNodo* Nd = nullptr;
	auto Ore = [](const FString& T, int32& A, int32& B) { FString X, Y; if (T.Split(TEXT("-"), &X, &Y)) { A = FCString::Atoi(*X); B = FCString::Atoi(*Y); } };
	for (FString Ln : L) {
		Ln.ReplaceInline(TEXT("\r"), TEXT("")); const FString T = GsTrim(Ln);
		if (T.IsEmpty() || T.StartsWith(TEXT("#"))) continue;
		if (T.StartsWith(TEXT("@storia")) || T.StartsWith(TEXT("@evento"))) {
			FGsStoria N; N.bEvento = T.StartsWith(TEXT("@evento")); TArray<FString> P; T.Mid(7).ParseIntoArray(P, TEXT("|"), false);
			N.Id = P.Num() > 0 ? GsTrim(P[0]) : FString();
			if (!N.bEvento) N.Titolo = P.Num() > 1 ? GsTrim(P[1]) : N.Id;
			else { N.Titolo = N.Id; N.EvLuogo = P.Num() > 1 ? GsTrim(P[1]) : FString(); if (P.Num() > 2) Ore(GsTrim(P[2]), N.EvOra0, N.EvOra1); N.EvProb = P.Num() > 3 ? FCString::Atof(*GsTrim(P[3])) : 0.f; N.Avvio = P.Num() > 4 ? GsTrim(P[4]) : FString();
				FGsFase F1; F1.N = 1; N.Fasi.Add(F1); }
			GsStorie.Add(N); S = &GsStorie.Last(); F = S->bEvento ? &S->Fasi[0] : nullptr; D = nullptr; Nd = nullptr; continue; }
		if (T.StartsWith(TEXT("@battute"))) { S = nullptr; F = nullptr; D = nullptr; Nd = nullptr; continue; }   /* le battute le legge GsLeggiBattute */
		if (!S) continue;
		if (T.StartsWith(TEXT("avvio "))) { S->Avvio = GsTrim(T.Mid(6)); continue; }
		if (T.StartsWith(TEXT("comparsa ")) && T.Contains(TEXT("|"))) { TArray<FString> P; T.Mid(9).ParseIntoArray(P, TEXT("|"), false); FGsComparsa C;
			C.Id = P.Num() > 0 ? GsTrim(P[0]) : FString(); C.Nome = P.Num() > 1 ? GsTrim(P[1]) : C.Id; C.Corpo = P.Num() > 2 ? GsTrim(P[2]) : TEXT("Umano_01_UomoAdulto");
			C.Luogo = P.Num() > 3 ? GsTrim(P[3]) : TEXT("piazza"); if (P.Num() > 4) Ore(GsTrim(P[4]), C.Ora0, C.Ora1); S->Comparse.Add(C); continue; }
		if (T.StartsWith(TEXT("@fase"))) { TArray<FString> P; T.Mid(5).ParseIntoArray(P, TEXT("|"), false); FGsFase N; N.N = P.Num() ? FCString::Atoi(*GsTrim(P[0])) : 1; N.Obiettivo = P.Num() > 1 ? GsTrim(P[1]) : FString();
			S->Fasi.Add(N); F = &S->Fasi.Last(); D = nullptr; Nd = nullptr; continue; }
		if (!F) continue;
		if (T.StartsWith(TEXT("dialogo "))) { FGsDialogo N; FString R = GsTrim(T.Mid(8)); int32 Q = INDEX_NONE;
			if (R.FindChar(TEXT('['), Q)) { N.Cond = R.Mid(Q + 1).Replace(TEXT("]"), TEXT("")); R = GsTrim(R.Left(Q)); } N.Chi = R; F->Dialoghi.Add(N); D = &F->Dialoghi.Last(); Nd = nullptr; continue; }
		if (T.StartsWith(TEXT("quando "))) { FGsQuando Q; int32 B = INDEX_NONE; if (T.FindChar(TEXT('{'), B)) { Q.Evento = GsTrim(T.Mid(7, B - 7)); Q.Azioni = T.Mid(B + 1).Replace(TEXT("}"), TEXT("")); } else Q.Evento = GsTrim(T.Mid(7));
			F->Quando.Add(Q); continue; }
		if (D && T.StartsWith(TEXT("- "))) { if (!Nd) continue; FGsScelta C; FString R = GsTrim(T.Mid(2)); int32 B = INDEX_NONE;
			if (R.FindChar(TEXT('{'), B)) { C.Azioni = R.Mid(B + 1).Replace(TEXT("}"), TEXT("")); R = GsTrim(R.Left(B)); }
			if (R.StartsWith(TEXT("["))) { int32 E = INDEX_NONE; if (R.FindChar(TEXT(']'), E)) { C.Cond = R.Mid(1, E - 1); R = GsTrim(R.Mid(E + 1)); } }
			FString Testo, Dest; if (R.Split(TEXT("->"), &Testo, &Dest)) { C.Testo = GsTrim(Testo); Dest = GsTrim(Dest); C.Next = Dest.IsNumeric() ? FCString::Atoi(*Dest) : -1; if (Dest == TEXT("fine_rimanda")) C.Azioni += TEXT(" rimanda"); }
			else C.Testo = R;
			Nd->Scelte.Add(C); continue; }
		if (D && T.Len() > 2 && FChar::IsDigit(T[0])) { int32 Pt = INDEX_NONE; if (!T.FindChar(TEXT('.'), Pt)) continue; FGsNodo N; N.Num = FCString::Atoi(*T.Left(Pt)); FString R = GsTrim(T.Mid(Pt + 1));
			FString Chi, Bat; if (R.Split(TEXT(":"), &Chi, &Bat)) { N.Chi = GsTrim(Chi); N.Battuta = GsTrim(Bat); } else N.Battuta = R;
			D->Nodi.Add(N); Nd = &D->Nodi.Last(); continue; }
	}
	int32 Ne = 0; for (const FGsStoria& X : GsStorie) if (X.bEvento) Ne++;
	UE_LOG(LogTemp, Warning, TEXT("[STORIE] %d storie e %d cose che succedono lette da storie.txt"), GsStorie.Num() - Ne, Ne);
}

// ---- stato nei segni della partita
int32 GsFase(AGolaGameMode* GM, const FString& Id) { const FString P = FString::Printf(TEXT("stof:%s="), *Id); for (const FString& F : GM->Flags) if (F.StartsWith(P)) return FCString::Atoi(*F.Mid(P.Len())); return 0; }
void GsSetFase(AGolaGameMode* GM, const FString& Id, int32 N) { const FString P = FString::Printf(TEXT("stof:%s="), *Id); TArray<FString> Via; for (const FString& F : GM->Flags) if (F.StartsWith(P)) Via.Add(F); for (const FString& F : Via) GM->Flags.Remove(F);
	if (N > 0) GM->Flags.Add(P + FString::FromInt(N)); GsInizioFase.Add(Id, GM->GetWorld() ? GM->GetWorld()->GetTimeSeconds() : 0.0); }
FGsStoria* GsTrova(const FString& Id) { for (FGsStoria& S : GsStorie) if (S.Id == Id) return &S; return nullptr; }
FGsFase* GsFaseDi(FGsStoria& S, int32 N) { for (FGsFase& F : S.Fasi) if (F.N == N) return &F; return nullptr; }
AGolaCharacter* GsPg(AGolaGameMode* GM) { return Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(GM, 0)); }
bool GsOra(AGolaGameMode* GM, int32 A, int32 B) { const int32 H = (int32)GM->World.Hour % 24; return A <= B ? (H >= A && H < B) : (H >= A || H < B); }

// (24 nov) "ripeti N" negli eventi: dopo N giorni dalla fine l evento puo tornare (prima la parola veniva ignorata e ogni evento accadeva una volta sola per partita)
void GsTogliFlag(AGolaGameMode* GM, const FString& Prefisso)
{
	TArray<FString> Via; for (const FString& Fl : GM->Flags) if (Fl.StartsWith(Prefisso)) Via.Add(Fl);
	for (const FString& Fl : Via) GM->Flags.Remove(Fl);
}
bool GsRipeti(AGolaGameMode* GM, const FGsStoria& S)
{
	if (!S.bEvento) return false;
	TArray<FString> Pz; S.Avvio.ParseIntoArrayWS(Pz); const int32 Ir = Pz.IndexOfByKey(FString(TEXT("ripeti"))); if (Ir == INDEX_NONE || Ir + 1 >= Pz.Num()) return false;
	const int32 Giorni = FMath::Max(1, FCString::Atoi(*Pz[Ir + 1])); const FString Pr = TEXT("stofinita:") + S.Id + TEXT("="); int32 Fine = -1;
	for (const FString& Fl : GM->Flags) if (Fl.StartsWith(Pr)) Fine = FCString::Atoi(*Fl.Mid(Pr.Len()));
	if (Fine < 0) { GM->Flags.Add(Pr + FString::FromInt(GM->World.Day)); return false; }   /* salvataggi vecchi: il conto parte da oggi */
	if (GM->World.Day - Fine < Giorni) return false;
	GM->Flags.Remove(S.Id + TEXT("_fine")); GsTogliFlag(GM, Pr); GsTogliFlag(GM, TEXT("stoesito:") + S.Id + TEXT("=")); GsTogliFlag(GM, TEXT("stodone:") + S.Id + TEXT(":")); GsTogliFlag(GM, TEXT("stogiorno:") + S.Id + TEXT(":")); GsTogliFlag(GM, TEXT("stopiano:") + S.Id + TEXT("="));
	for (const FGsComparsa& C : S.Comparse) { GM->Flags.Remove(TEXT("sto_partito_") + C.Id); GM->Flags.Remove(TEXT("sto_morto_") + C.Id); }
	return true;
}
// ---- condizioni: "piano>=2 giorno>=2 !flag x flag y ore 22-3 karma>0 rango>=C spirito>=9 forza>=9 monete>=300 materiale "Nome">=1"
bool GsCond(AGolaGameMode* GM, const FString& C)
{
	if (GsTrim(C).IsEmpty()) return true; AGolaCharacter* P = GsPg(GM);
	TArray<FString> T; { FString Cur; bool bQ = false; for (TCHAR Ch : C) { if (Ch == TEXT('"')) { bQ = !bQ; Cur.AppendChar(Ch); } else if (Ch == TEXT(' ') && !bQ) { if (!Cur.IsEmpty()) T.Add(Cur); Cur.Empty(); } else Cur.AppendChar(Ch); } if (!Cur.IsEmpty()) T.Add(Cur); }
	for (int32 i = 0; i < T.Num(); i++) { FString K = T[i];
		if (K == TEXT("materiale") && i + 1 < T.Num()) K = TEXT("materiale ") + T[++i];   /* materiale "Nome">=N: il nome tra virgolette è un pezzo a parte */
		if (K == TEXT("flag") && i + 1 < T.Num()) { if (!GM->Flags.Contains(T[++i])) return false; continue; }
		if (K == TEXT("vivo") && i + 1 < T.Num()) { const FGolaNpcState* MzV = GM->NpcById(T[++i]); if (!MzV || !MzV->bAlive || MzV->bLeftTown) return false; continue; }   /* vivo tam: il personaggio è vivo e a Soglia */
		if (K == TEXT("esito") && i + 1 < T.Num()) { if (!GM->Flags.Contains(TEXT("stoesito:") + T[++i])) return false; continue; }   /* esito cani=cani_salva */
		if (K == TEXT("!flag") && i + 1 < T.Num()) { if (GM->Flags.Contains(T[++i])) return false; continue; }
		if (K == TEXT("ore") && i + 1 < T.Num()) { FString A, B; if (T[++i].Split(TEXT("-"), &A, &B) && !GsOra(GM, FCString::Atoi(*A), FCString::Atoi(*B))) return false; continue; }
		FString Nome, Val; bool bGe = K.Split(TEXT(">="), &Nome, &Val); bool bLe = !bGe && K.Split(TEXT("<="), &Nome, &Val); bool bGt = !bGe && !bLe && K.Split(TEXT(">"), &Nome, &Val); bool bLt = !bGe && !bLe && !bGt && K.Split(TEXT("<"), &Nome, &Val);
		if (!(bGe || bLe || bGt || bLt)) continue;
		float X = 0.f; const float V = FCString::Atof(*Val);
		if (Nome == TEXT("piano")) X = GM->DeepestFloor; else if (Nome == TEXT("qui")) X = GM->CurrentFloor; else if (Nome == TEXT("giorno")) X = GM->World.Day;   /* qui = il piano dove sei adesso */
		else if (Nome == TEXT("karma")) X = P ? P->KarmaOra() : 0.f; else if (Nome == TEXT("spirito")) X = P ? P->StatSpirito : 0; else if (Nome == TEXT("forza")) X = P ? P->StatForza : 0;
		else if (Nome == TEXT("monete")) X = P ? P->Monete : 0;
		else if (Nome.StartsWith(TEXT("affinita:"))) { const FGolaNpcState* MzN = GM->NpcById(Nome.Mid(9)); X = MzN ? MzN->Affinita : 0.f; }   /* affinita:maud>=20 */
		else if (Nome == TEXT("rango")) { static const FString R = TEXT("FEDCBAS"); int32 Ri = INDEX_NONE; R.FindChar(Val.Len() ? Val[0] : TEXT('F'), Ri); X = P ? (int32)P->Rank : 0; if (Ri == INDEX_NONE) continue; if (!(bGe ? X >= Ri : bLe ? X <= Ri : bGt ? X > Ri : X < Ri)) return false; continue; }
		else if (Nome.StartsWith(TEXT("materiale"))) { const FString M = GsTrim(Nome.Mid(9)).Replace(TEXT("\""), TEXT("")); const int32* Q = GM->Materials.Find(M); X = Q ? *Q : 0; }
		else continue;
		if (!(bGe ? X >= V : bLe ? X <= V : bGt ? X > V : X < V)) return false; }
	return true;
}

// ---- comparse: persone MakeHuman in città
FString GsLuogo(const FString& L)
{
	static const TMap<FString, FString> Al = { { TEXT("casa_varro"), TEXT("casa") }, { TEXT("lavatoio"), TEXT("esuli") }, { TEXT("orlo_nord"), TEXT("argano") }, { TEXT("strada_cimitero"), TEXT("cimitero") },
		{ TEXT("magazzino_sale"), TEXT("mercato") }, { TEXT("strada"), TEXT("piazza") }, { TEXT("casa_tua"), TEXT("casa") }, { TEXT("pozzo_vecchio"), TEXT("cimitero") }, { TEXT("bassifondi"), TEXT("esuli") }, { TEXT("fogne"), TEXT("esuli") } };   /* le fogne sono un interno: per ora Lio sta dietro il quartiere degli esuli */
	if (const FString* X = Al.Find(L)) return *X; return L;
}
FVector GsPos(AGolaGameMode* GM, const FString& L)   /* posto con nome: quelli dei personaggi (PlaceLoc), poi i luoghi della città (luogo:<nome>), poi la piazza */
{
	const FVector P = GM->PlaceLoc(GsLuogo(L)); if (P.Z > -4000.f) return P;
	if (L.StartsWith(TEXT("campagna_")) || L.StartsWith(TEXT("bosco_"))) {   /* (21 nov) fuori dalle mura: campagna a 225 m dal centro della Gola, bosco a 245 m */
		const FString Lato = L.Mid(L.Find(TEXT("_")) + 1); const FVector2D Dv = Lato == TEXT("nord") ? FVector2D(0, -1) : Lato == TEXT("sud") ? FVector2D(0, 1) : Lato == TEXT("est") ? FVector2D(1, 0) : FVector2D(-1, 0);
		const FVector2D Q = FVector2D(0.f, 10500.f) + Dv * (L.StartsWith(TEXT("bosco_")) ? 24500.f : 22500.f) + FVector2D(Dv.Y, -Dv.X) * 900.f;   /* un po di lato: le quattro strade escono dritte dalle porte */
		return FVector(Q.X, Q.Y, GolaTerrenoAltezza(Q.X, Q.Y)); }
	for (const FInteractable& I : GM->Interactables) if (I.Actor && I.Kind == FString(TEXT("luogo:")) + L) return I.Actor->GetActorLocation();
	static TSet<FString> MzDetti; if (!MzDetti.Contains(L)) { MzDetti.Add(L); UE_LOG(LogTemp, Warning, TEXT("[STORIE] luogo sconosciuto: %s (uso la piazza)"), *L); } return GM->PlaceLoc(TEXT("piazza"));
}
void GsAnima(USkeletalMeshComponent* M, const TCHAR* Nm)
{
	UAnimSequence* S = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/LaGola/NPC/Umani/Anim2/A_Umano_%s.A_Umano_%s"), Nm, Nm)); if (!S) return;
#if WITH_EDITOR
	S->WaitOnExistingCompression(true); if (!S->IsCompressedDataValid()) return;
#endif
	S->AddToRoot(); GolaAnimGioca(M, S, true, 0.3f);
}
/* Una consegna privata incompleta non deve causare un caricamento sincrono per ogni
   comparsa a ogni aggiornamento delle storie. Riprovare dopo 30 s o al cambio mappa. */
USkeletalMesh* GsCorpoComparsa(UWorld* Mondo, const FString& Corpo)
{
    static TWeakObjectPtr<UWorld> UltimoMondo;
    static TMap<FString, double> RiprovaDopo;
    if (UltimoMondo.Get() != Mondo)
    {
        RiprovaDopo.Reset();
        UltimoMondo = Mondo;
    }
    const double OraReale = FPlatformTime::Seconds();
    const double* Attesa = RiprovaDopo.Find(Corpo);
    if (Attesa && OraReale < *Attesa) return nullptr;

    const FString Pacchetto = FString::Printf(TEXT("/Game/LaGola/NPC/Umani/SK_%s"), *Corpo);
    USkeletalMesh* Modello = FPackageName::DoesPackageExist(Pacchetto)
        ? LoadObject<USkeletalMesh>(nullptr, *(Pacchetto + TEXT(".SK_") + Corpo))
        : nullptr;
    if (Modello)
    {
        if (RiprovaDopo.Remove(Corpo))
            UE_LOG(LogTemp, Display, TEXT("[STORIE] corpo %s disponibile"), *Corpo);
    }
    else
    {
        if (!Attesa)
            UE_LOG(LogTemp, Warning, TEXT("[STORIE] corpo %s mancante, nuovo controllo tra 30 s"), *Corpo);
        RiprovaDopo.Add(Corpo, OraReale + 30.0);
    }
    return Modello;
}
void GsComparsa(AGolaGameMode* GM, const FGsStoria& S, const FGsComparsa& C, const FString& LuogoForzato = FString())
{
	for (FGsAttore& X : GsAttori) if (X.Storia == S.Id && X.Id == C.Id && X.A.IsValid()) { if (!LuogoForzato.IsEmpty()) X.Luogo = LuogoForzato; return; }
	UWorld* W = GM->GetWorld(); if (!W) return;
	USkeletalMesh* SK = GsCorpoComparsa(W, C.Corpo); if (!SK) return;
	const FString Lg = LuogoForzato.IsEmpty() ? C.Luogo : LuogoForzato; FVector P = GsPos(GM, Lg);
	if (Lg.StartsWith(TEXT("piano"))) { if (GM->CurrentFloor <= 0) return; if (AGolaCharacter* Pg = GsPg(GM)) { const FVector Av = Pg->GetActorForwardVector().GetSafeNormal2D(); P = Pg->GetActorLocation() + Av * 1500.f - FVector(0, 0, 90.f); } }   /* nei piani: per ora davanti al giocatore (poi: in una stanza lontana) */
	FActorSpawnParameters Sp; Sp.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	ASkeletalMeshActor* SA = W->SpawnActor<ASkeletalMeshActor>(P + FVector(FMath::FRandRange(-250.f, 250.f), FMath::FRandRange(-250.f, 250.f), 0.f), FRotator(0.f, FMath::FRandRange(0.f, 360.f), 0.f), Sp); if (!SA) return;
	USkeletalMeshComponent* M = SA->GetSkeletalMeshComponent(); M->SetSkeletalMesh(SK); M->SetAnimationMode(EAnimationMode::AnimationBlueprint); M->SetAnimInstanceClass(UGolaAnimInstance::StaticClass());
	M->SetCollisionEnabled(ECollisionEnabled::QueryOnly); M->SetCollisionResponseToAllChannels(ECR_Ignore); M->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
	GolaGroundRig(SA, SA->GetActorLocation().Z); GsAnima(M, TEXT("CivIdle"));
	GM->Interactables.Add({ SA, FString(TEXT("sto_npc:")) + S.Id + TEXT(":") + C.Id, C.Nome });
	FGsAttore A; A.A = SA; A.Storia = S.Id; A.Id = C.Id; A.Luogo = Lg; GsAttori.Add(A);
}
void GsTogliComparse(AGolaGameMode* GM, const FString& Storia, const FString& Id = FString())
{
	for (int32 i = GsAttori.Num() - 1; i >= 0; i--) { FGsAttore& X = GsAttori[i]; if (X.Storia != Storia || (!Id.IsEmpty() && X.Id != Id)) continue;
		if (ASkeletalMeshActor* A = X.A.Get()) { GM->Interactables.RemoveAll([A](const FInteractable& I) { return I.Actor == A; }); A->Destroy(); } GsAttori.RemoveAt(i); }
}

void GsAzioni(AGolaGameMode* GM, FGsStoria& S, const FString& Az);
void GsEvento(AGolaGameMode* GM, FGsStoria& S, const FString& Ev)
{
	const int32 Fz = GsFase(GM, S.Id); FGsFase* F = GsFaseDi(S, Fz); if (!F) return;
	for (FGsQuando& Q : F->Quando) if (Q.Evento == Ev) { UE_LOG(LogTemp, Log, TEXT("[STORIE] %s fase %d: %s"), *S.Id, Fz, *Ev); GsAzioni(GM, S, Q.Azioni); return; }
}
void GsEntraFase(AGolaGameMode* GM, FGsStoria& S, int32 N)
{
	GsSetFase(GM, S.Id, N); FGsFase* F = GsFaseDi(S, N); if (!F) return; UE_LOG(LogTemp, Warning, TEXT("[STORIE] %s: fase %d — %s"), *S.Id, N, *F->Obiettivo);
	if (!S.bEvento && !F->Obiettivo.IsEmpty()) { GM->Msg(FString::Printf(TEXT("Storia: %s — %s"), *S.Titolo, *F->Obiettivo)); }   /* (29 nov) Msg la mette gia nel registro: prima compariva due volte */
	for (FGsQuando& Q : F->Quando) if (Q.Evento.StartsWith(TEXT("giorni "))) GM->Flags.Add(FString::Printf(TEXT("stogiorno:%s:%d=%d"), *S.Id, N, GM->World.Day));
	GsEvento(GM, S, TEXT("inizio"));
}
// ripiego delle meccaniche non ancora scritte: la storia resta completabile
void GsMeccanica(AGolaGameMode* GM, FGsStoria& S, const FString& Nome, const TArray<FString>& A)
{
	UE_LOG(LogTemp, Warning, TEXT("[STORIE] meccanica '%s' non ancora pronta in %s: ripiego"), *Nome, *S.Id);
	auto Dopo = [&](const FString& Ev, float Sec) { FGsTimer T; T.Storia = S.Id; T.Id = TEXT("§") + Ev; T.Fine = GM->GetWorld()->GetTimeSeconds() + Sec; GsTimer.Add(T); };
	if (Nome == TEXT("segno") && A.Num()) Dopo(TEXT("segno ") + A[0] + TEXT(" finito"), 90.f);
	else if (Nome == TEXT("nascondi") && A.Num()) Dopo(TEXT("trovato ") + A[0], 120.f);
	else if (Nome == TEXT("pedina") && A.Num()) Dopo(TEXT("pedina ") + FString::Join(A, TEXT(" ")), 20.f);
	else if (Nome == TEXT("furtivo")) Dopo(TEXT("furtivo riuscito"), 30.f);
	else if (Nome == TEXT("duello") && A.Num() > 1) Dopo(TEXT("duello vinto ") + A[1], 5.f);
	else if (Nome == TEXT("salva_persona") && A.Num()) Dopo(TEXT("salvato ") + A[0], 10.f);
}

// (21 nov) "nascondi <oggetto> vicino <cosa>": un oggetto vero da trovare nel piano, vicino alla fonte / all'acqua / a una lapide se ci sono,
// altrimenti vicino a un punto di raccolta lontano dall'arrivo. Si raccoglie con E: "quando trovato <oggetto>".
bool GsNascondi(AGolaGameMode* GM, FGsStoria& S, const FString& Ogg, const FString& Vicino)
{
	if (!GM || GM->CurrentFloor <= 0) return false; AGolaCharacter* Pg = GsPg(GM); const FVector Da = Pg ? Pg->GetActorLocation() : FVector::ZeroVector;
	TArray<FVector> Cand; for (const FInteractable& I : GM->Interactables) if (I.Actor && !Vicino.IsEmpty() && I.Kind.Contains(Vicino)) Cand.Add(I.Actor->GetActorLocation());
	if (Cand.Num() == 0) for (const FInteractable& I : GM->Interactables) if (I.Actor && I.Kind.StartsWith(TEXT("raccolta:")) && FVector::Dist2D(I.Actor->GetActorLocation(), Da) > 3000.f) Cand.Add(I.Actor->GetActorLocation());
	if (Cand.Num() == 0) return false;
	const FVector C = Cand[FMath::RandRange(0, Cand.Num() - 1)]; const FVector P = C + FVector(FMath::FRandRange(-180.f, 180.f), FMath::FRandRange(-180.f, 180.f), 0.f);
	AActor* A = GM->Prop(GM->CubeMesh, P + FVector(0, 0, 12.f), FVector(0.35f, 0.25f, 0.18f), FLinearColor(0.32f, 0.26f, 0.18f), false); if (!A) return false;
	GM->FloorActors.Add(A); GM->Interactables.Add({ A, FString::Printf(TEXT("sto_ogg:%s:%s"), *S.Id, *Ogg), TEXT("Qualcosa tra le pietre") });
	UE_LOG(LogTemp, Warning, TEXT("[STORIE] %s: '%s' nascosto vicino a %s (%s)"), *S.Id, *Ogg, Vicino.IsEmpty() ? TEXT("-") : *Vicino, *P.ToCompactString()); return true;
}

// (21 nov) "segno <id> <N>": N frecce di gesso a terra, da vicino al giocatore fino a un punto lontano del piano, passando per punti
// calpestabili già noti (raccolta, casse, fonti): niente frecce dentro i muri. Arrivato all'ultima (meno di 4 m) scatta "segno <id> finito".
struct FGsSegno { FString Storia, Id; FVector Ultimo = FVector::ZeroVector; int32 Piano = 0; };
TArray<FGsSegno> GsSegni;
bool GsSegnoMetti(AGolaGameMode* GM, FGsStoria& S, const FString& Id, int32 N)
{
	if (!GM || GM->CurrentFloor <= 0) return false; AGolaCharacter* Pg = GsPg(GM); if (!Pg) return false; const FVector Da = Pg->GetActorLocation();
	TArray<FVector> Punti; for (const FInteractable& I : GM->Interactables) if (I.Actor && (I.Kind.StartsWith(TEXT("raccolta:")) || I.Kind == TEXT("fonte") || I.Kind.StartsWith(TEXT("chest")) || I.Kind == TEXT("baule"))) Punti.Add(I.Actor->GetActorLocation());
	if (Punti.Num() < 2) return false;
	Punti.Sort([&](const FVector& A, const FVector& B) { return FVector::DistSquared2D(A, Da) < FVector::DistSquared2D(B, Da); });
	N = FMath::Clamp(N, 2, Punti.Num()); const int32 Passo = FMath::Max(1, Punti.Num() / N);   /* punti sempre più lontani, distribuiti */
	FVector Prima = Da; int32 Messi = 0;
	for (int32 k = 0; k < N; k++) { const FVector P = Punti[FMath::Min(Punti.Num() - 1, k * Passo + Passo - 1)];
		const FVector Dir = (P - Prima).GetSafeNormal2D(); const FRotator Rot = Dir.IsNearlyZero() ? FRotator::ZeroRotator : Dir.Rotation();
		AActor* A = GM->Prop(GM->CubeMesh, P + FVector(0, 0, 3.f) - Dir * 120.f, FVector(0.6f, 0.12f, 0.02f), FLinearColor(0.9f, 0.9f, 0.86f), false);   /* il segno: una striscia di gesso orientata verso il punto dopo */
		if (A) { A->SetActorRotation(FRotator(0.f, Rot.Yaw, 0.f)); GM->FloorActors.Add(A); Messi++; }
		Prima = P; }
	if (!Messi) return false;
	FGsSegno G; G.Storia = S.Id; G.Id = Id; G.Ultimo = Prima; G.Piano = GM->CurrentFloor; GsSegni.Add(G);
	UE_LOG(LogTemp, Warning, TEXT("[STORIE] %s: %d segni di gesso fino a %s"), *S.Id, Messi, *Prima.ToCompactString()); return true;
}

// (21 nov) "orme <comparsa> <luogo>": impronte a terra dal giocatore fino alla comparsa (che viene messa nel luogo se non c'è ancora),
// alternate sinistra/destra, ogni 90 cm, al massimo 60. Le impronte seguono il terreno della città e svaniscono a fine storia.
TMap<FString, TArray<TWeakObjectPtr<AActor>>> GsOrme;
void GsOrmeMetti(AGolaGameMode* GM, FGsStoria& S, const FString& Chi, const FString& Luogo)
{
	AGolaCharacter* Pg = GsPg(GM); if (!Pg) return;
	FVector Meta = FVector::ZeroVector; for (const FGsAttore& X : GsAttori) if (X.Storia == S.Id && X.Id == Chi && X.A.IsValid()) Meta = X.A->GetActorLocation();
	if (Meta.IsZero()) { for (const FGsComparsa& C : S.Comparse) if (C.Id == Chi) GsComparsa(GM, S, C, Luogo); for (const FGsAttore& X : GsAttori) if (X.Storia == S.Id && X.Id == Chi && X.A.IsValid()) Meta = X.A->GetActorLocation(); }
	if (Meta.IsZero()) Meta = GsPos(GM, Luogo);
	const FVector Da = Pg->GetActorLocation(); const FVector Dir = (Meta - Da).GetSafeNormal2D(); const FVector Lato = FVector(-Dir.Y, Dir.X, 0.f);
	const float L = FVector::Dist2D(Da, Meta); const int32 N = FMath::Min(60, FMath::FloorToInt(L / 90.f)); TArray<TWeakObjectPtr<AActor>>& Lista = GsOrme.FindOrAdd(S.Id);
	for (int32 k = 2; k < N; k++) { FVector P = Da + Dir * (k * 90.f) + Lato * ((k % 2) ? 12.f : -12.f); P.Z = GolaTerrenoAltezza(P.X, P.Y) + 2.f;
		if (AActor* A = GM->Prop(GM->CubeMesh, P, FVector(0.11f, 0.26f, 0.01f), FLinearColor(0.025f, 0.022f, 0.02f), false)) { A->SetActorRotation(FRotator(0.f, Dir.Rotation().Yaw, 0.f)); Lista.Add(A); } }
	UE_LOG(LogTemp, Warning, TEXT("[STORIE] %s: %d impronte verso %s"), *S.Id, Lista.Num(), *Chi);
}

// (21 nov) "pedina <comparsa> <luogo> <cm>": la comparsa corre verso il luogo; se resti entro <cm> fino all'arrivo scatta
// "pedina <comparsa> <luogo> <cm>", se la perdi per più di 6 secondi "perso <comparsa>" (e lei torna al suo posto).
struct FGsPedina { FString Storia, Chi, Evento; FVector Meta = FVector::ZeroVector; float Limite = 900.f, Lontano = 0.f; };
TArray<FGsPedina> GsPedine;
bool GsPedinaInizia(AGolaGameMode* GM, FGsStoria& S, const FString& Chi, const FString& Luogo, int32 Cm)
{
	for (const FGsAttore& X : GsAttori) if (X.Storia == S.Id && X.Id == Chi && X.A.IsValid()) {
		FGsPedina P; P.Storia = S.Id; P.Chi = Chi; P.Meta = GsPos(GM, Luogo); P.Limite = Cm > 0 ? Cm : 900.f; P.Evento = FString::Printf(TEXT("pedina %s %s %d"), *Chi, *Luogo, Cm);
		GsPedine.Add(P); GsAnima(X.A->GetSkeletalMeshComponent(), TEXT("CivRun")); return true; }
	return false;
}

// (21 nov) "furtivo <luogo> <guardie>": N guardie girano in tondo attorno al luogo; l'obiettivo è un punto al centro (segnato da una lanterna a terra).
// Se arrivi al centro senza farti vedere: "furtivo riuscito". Se una guardia ti ha davanti (cono di 70 gradi) entro 7 m per 0,8 s: "furtivo scoperto".
// Di notte si vede meno (5 m); accovacciato/al buio non c'è ancora: per ora conta solo stare alle spalle delle guardie.
struct FGsGuardia { TWeakObjectPtr<ASkeletalMeshActor> A; float Ang = 0.f, R = 600.f, Vel = 0.35f; };
struct FGsFurtivo { FString Storia; FVector Centro = FVector::ZeroVector; TArray<FGsGuardia> G; float Visto = 0.f; TWeakObjectPtr<AActor> Lanterna; };
TArray<FGsFurtivo> GsFurtivi;
bool GsFurtivoInizia(AGolaGameMode* GM, FGsStoria& S, const FString& Luogo, int32 N)
{
	UWorld* W = GM->GetWorld(); if (!W) return false; USkeletalMesh* SK = LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/LaGola/NPC/Umani/SK_Umano_01_UomoAdulto.SK_Umano_01_UomoAdulto")); if (!SK) return false;
	FGsFurtivo F; F.Storia = S.Id; F.Centro = GsPos(GM, Luogo);
	for (int32 k = 0; k < FMath::Clamp(N, 1, 4); k++) { FActorSpawnParameters Sp; Sp.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		ASkeletalMeshActor* A = W->SpawnActor<ASkeletalMeshActor>(F.Centro, FRotator::ZeroRotator, Sp); if (!A) continue;
		USkeletalMeshComponent* M = A->GetSkeletalMeshComponent(); M->SetSkeletalMesh(SK); M->SetAnimationMode(EAnimationMode::AnimationBlueprint); M->SetAnimInstanceClass(UGolaAnimInstance::StaticClass());
		M->SetCollisionEnabled(ECollisionEnabled::NoCollision); GsAnima(M, TEXT("CivWalk"));
		FGsGuardia G; G.A = A; G.Ang = k * 2.f * PI / FMath::Max(1, N); G.R = 450.f + 250.f * k; G.Vel = (k % 2 ? -1.f : 1.f) * (0.3f + 0.05f * k); F.G.Add(G); }
	F.Lanterna = GM->Prop(GM->CubeMesh, F.Centro + FVector(0, 0, 20.f), FVector(0.2f, 0.2f, 0.35f), FLinearColor(1.f, 0.7f, 0.3f), false);
	GsFurtivi.Add(F); GM->Msg(TEXT("Guardie in giro. Arriva alla lanterna a terra senza che nessuno ti veda in faccia: stai alle loro spalle."));
	return F.G.Num() > 0;
}

// (21 nov) "duello <comparsa> <id>": scontro non mortale con una comparsa. Lei si avvicina e attacca ogni 2 s (parata o capriola annullano il colpo);
// i tuoi fendenti le contano come colpi se le sei davanti entro 2,2 m. A cinque colpi vince chi li ha dati; sotto il 30% di vita perdi (e la vita torna).
// Eventi: "duello vinto <id>", "duello perso <id>".
struct FGsDuello { FString Storia, Chi, Id; int32 MieiColpi = 0, SuoiColpi = 0; float Prossimo = 2.f, HPInizio = 100.f; bool bPrimaAttaccavo = false; };
TArray<FGsDuello> GsDuelli;
bool GsDuelloInizia(AGolaGameMode* GM, FGsStoria& S, const FString& Chi, const FString& Id)
{
	AGolaCharacter* Pg = GsPg(GM); if (!Pg) return false; bool bC = false;
	for (const FGsAttore& X : GsAttori) if (X.Storia == S.Id && X.Id == Chi && X.A.IsValid()) bC = true;
	if (!bC) for (const FGsComparsa& C : S.Comparse) if (C.Id == Chi) { GsComparsa(GM, S, C, C.Luogo == TEXT("assente") ? TEXT("piazza") : C.Luogo); bC = true; }
	if (!bC) return false;
	FGsDuello D; D.Storia = S.Id; D.Chi = Chi; D.Id = Id; D.HPInizio = Pg->HP; GsDuelli.Add(D);
	GM->Msg(TEXT("Duello. Non si muore: si cade. Para o schiva i suoi colpi, colpisci quando si scopre. A cinque colpi è finita.")); return true;
}

void GsAzioni(AGolaGameMode* GM, FGsStoria& S, const FString& Az)
{
	AGolaCharacter* P = GsPg(GM);
	TArray<FString> T; { FString Cur; bool bQ = false; for (TCHAR Ch : Az) { if (Ch == TEXT('"')) { bQ = !bQ; continue; } if (Ch == TEXT(' ') && !bQ) { if (!Cur.IsEmpty()) T.Add(Cur); Cur.Empty(); } else Cur.AppendChar(Ch); } if (!Cur.IsEmpty()) T.Add(Cur); }
	auto Num = [](const FString& X) { return FCString::Atoi(*X.Replace(TEXT("+"), TEXT("")).Replace(TEXT("%"), TEXT(""))); };
	for (int32 i = 0; i < T.Num(); i++) { const FString K = T[i]; auto Arg = [&](int32 o) -> FString { return i + o < T.Num() ? T[i + o] : FString(); };
		if (K == TEXT("fase")) { GsEntraFase(GM, S, Num(Arg(1))); i++; }
		else if (K == TEXT("flag")) { GM->Flags.Add(Arg(1)); i++; }
		else if (K == TEXT("togli")) { GM->Flags.Remove(Arg(1)); i++; }
		else if (K == TEXT("monete")) { if (P) { P->Monete = FMath::Max(0, P->Monete + Num(Arg(1))); } i++; }
		else if (K == TEXT("materiale")) { int32& Q = GM->Materials.FindOrAdd(Arg(1)); Q = FMath::Max(0, Q + Num(Arg(2))); i += 2; }
		else if (K == TEXT("affinita")) { if (FGolaNpcState* N = GM->NpcById(Arg(1))) N->Affinita = FMath::Clamp(N->Affinita + Num(Arg(2)), -100.f, 100.f); i += 2; }
		else if (K == TEXT("rep")) { GM->Rep.FindOrAdd(Arg(1)) += Num(Arg(2)); i += 2; }
		else if (K == TEXT("onore")) { GM->AddOnore(Num(Arg(1)), S.Titolo); i++; }
		else if (K == TEXT("gola")) { GM->AddGola(Num(Arg(1)), S.Titolo); i++; }
		else if (K == TEXT("voce")) { GsVoci.Insert(Arg(1), 0); if (GsVoci.Num() > 20) GsVoci.SetNum(20); i++; }
		else if (K == TEXT("messaggio")) { GM->Msg(Arg(1)); i++; }
		else if (K == TEXT("oggetto")) { GM->Materials.FindOrAdd(Arg(1)) += 1; GM->Msg(FString::Printf(TEXT("Ricevi: %s"), *Arg(1))); i++; }
		else if (K == TEXT("crimine")) { GM->AddCrime(Arg(1), Num(Arg(2)), true, P ? P->GetActorLocation() : FVector::ZeroVector); i += 2; }
		else if (K == TEXT("parte") || K == TEXT("muore")) { const FString Id = Arg(1); i++;
			if (FGolaNpcState* N = GM->NpcById(Id)) { if (K == TEXT("muore")) N->bAlive = false; else { N->bLeftTown = true; N->Place = TEXT("assente"); } }
			else GsTogliComparse(GM, S.Id, Id);
			GM->Flags.Add(FString::Printf(TEXT("sto_%s_%s"), K == TEXT("muore") ? TEXT("morto") : TEXT("partito"), *Id)); }
		else if (K == TEXT("luogo") || K == TEXT("comparsa")) { const FString Id = Arg(1), Lg = Arg(2); i += 2;
			if (FGolaNpcState* N = GM->NpcById(Id)) N->Place = Lg; else for (const FGsComparsa& C : S.Comparse) if (C.Id == Id) { GsTogliComparse(GM, S.Id, Id); if (Lg != TEXT("assente")) GsComparsa(GM, S, C, Lg); } }
		else if (K == TEXT("prezzi")) { GM->Flags.Add(FString::Printf(TEXT("stoprezzi:%s=%d"), *Arg(1), Num(Arg(2)))); i += 2; }   /* le botteghe lo leggono in GolaStoriePrezzi */
		else if (K == TEXT("dopo")) { GM->Flags.Add(FString::Printf(TEXT("stodopo:%s=%d"), *Arg(2), GM->World.Day + Num(Arg(1)))); i += 2; }
		else if (K == TEXT("timer")) { FGsTimer Tm; Tm.Storia = S.Id; Tm.Id = Arg(1); Tm.Fine = GM->GetWorld()->GetTimeSeconds() + Num(Arg(2)); GsTimer.Add(Tm); i += 2; }
		else if (K == TEXT("rimanda")) { GM->Flags.Add(FString::Printf(TEXT("storimanda:%s=%d"), *S.Id, GM->World.Day)); }
		else if (K == TEXT("fine")) { const FString Es = Arg(1); i++; if (S.bEvento) { GsTogliFlag(GM, TEXT("stofinita:") + S.Id + TEXT("=")); GM->Flags.Add(FString::Printf(TEXT("stofinita:%s=%d"), *S.Id, GM->World.Day)); } GM->Flags.Add(S.Id + TEXT("_fine")); GM->Flags.Add(FString::Printf(TEXT("stoesito:%s=%s"), *S.Id, *Es)); GsSetFase(GM, S.Id, 0);
			GM->Log.Insert(FString::Printf(TEXT("Storia conclusa: %s"), *S.Titolo), 0); GsTogliComparse(GM, S.Id); if (TArray<TWeakObjectPtr<AActor>>* MzOr = GsOrme.Find(S.Id)) { for (auto& W : *MzOr) if (W.IsValid()) W->Destroy(); GsOrme.Remove(S.Id); } UE_LOG(LogTemp, Warning, TEXT("[STORIE] %s finita: %s"), *S.Id, *Es); return; }
		else if (K == TEXT("duello") && GsDuelloInizia(GM, S, Arg(1), Arg(2))) { i += 2; }
		else if (K == TEXT("furtivo") && GsFurtivoInizia(GM, S, Arg(1), Num(Arg(2)))) { i += 2; }
		else if (K == TEXT("pedina") && GsPedinaInizia(GM, S, Arg(1), Arg(2), Num(Arg(3)))) { i += 3; }
		else if (K == TEXT("orme")) { GsOrmeMetti(GM, S, Arg(1), Arg(2)); i += 2; }
		else if (K == TEXT("segno") && GsSegnoMetti(GM, S, Arg(1), Num(Arg(2)))) { i += 2; }
		else if (K == TEXT("nascondi_piano")) { GM->Flags.Add(FString::Printf(TEXT("stonasc:%s:%s=%d"), *S.Id, *Arg(2), Num(Arg(1)))); i += 2; }   /* l oggetto compare quando arrivi a quel piano */
		else if (K == TEXT("nascondi") && GsNascondi(GM, S, Arg(1), Arg(2) == TEXT("vicino") ? Arg(3) : FString())) { i += Arg(2) == TEXT("vicino") ? 3 : 1; }
		else if (K == TEXT("segno") || K == TEXT("nascondi") || K == TEXT("pedina") || K == TEXT("furtivo") || K == TEXT("duello") || K == TEXT("salva_persona")) {
			TArray<FString> A; for (int32 j = i + 1; j < T.Num() && j <= i + 3; j++) { if (T[j] == TEXT("vicino")) continue; A.Add(T[j]); } GsMeccanica(GM, S, K, A);
			i += (K == TEXT("furtivo") || K == TEXT("segno") || K == TEXT("duello")) ? 2 : (K == TEXT("salva_persona") ? 1 : 3); }
		else if (K == TEXT("folla") || K == TEXT("scena") || K == TEXT("fuoco") || K == TEXT("corteo") || K == TEXT("carro") || K == TEXT("suono") || K == TEXT("rovina") || K == TEXT("segui")
			|| K == TEXT("variante") || K == TEXT("dimentica") || K == TEXT("indizio_piano")) {
			UE_LOG(LogTemp, Log, TEXT("[STORIE] regia '%s' in %s: da scrivere (per ora niente)"), *K, *S.Id); }   /* la storia va avanti lo stesso */
	}
}
bool GsAttiva(AGolaGameMode* GM, const FGsStoria& S) { return GsFase(GM, S.Id) > 0; }
}

// ---------------- interfaccia col GameMode ----------------
// Ogni secondo, dal Tick del GameMode: avvio, comparse nelle loro ore, timer, giorni, piani raggiunti, luoghi.
void GolaStorieTick(AGolaGameMode* GM)
{
	if (!GM || !GM->GetWorld()) return; GsLeggi(); AGolaCharacter* P = GsPg(GM); const double Ora = GM->GetWorld()->GetTimeSeconds();
	const bool bCitta = GM->CurrentFloor <= 0 && !GM->InInterior();
	{ static bool MzForzata = false; FString MzSt; if (!MzForzata && bCitta && GM->GetWorld()->GetTimeSeconds() > 8.0 && FParse::Value(FCommandLine::Get(), TEXT("storia="), MzSt)) { MzForzata = true;   /* prova: -storia=<id> fa partire subito una storia */
		if (FGsStoria* MzS = GsTrova(MzSt)) { UE_LOG(LogTemp, Warning, TEXT("[STORIE] prova: parte %s per comando"), *MzSt); for (const FGsComparsa& C : MzS->Comparse) if (C.Luogo != TEXT("assente")) GsComparsa(GM, *MzS, C); GsEntraFase(GM, *MzS, 1); } else UE_LOG(LogTemp, Warning, TEXT("[STORIE] prova: storia %s inesistente"), *MzSt);
		{ FString MzAp; if (FParse::Value(FCommandLine::Get(), TEXT("storiaprova="), MzAp, false)) { TArray<FString> MzLista; MzAp.ParseIntoArray(MzLista, TEXT(","), true);   /* prova automatica: anche più storie, separate da virgole */
		  for (const FString& MzVoce : MzLista) { FString MzId = MzVoce, MzSc; MzVoce.Split(TEXT(":"), &MzId, &MzSc); if (FGsStoria* MzP = GsTrova(MzId)) { if (GsFase(GM, MzId) == 0) { for (const FGsComparsa& C : MzP->Comparse) if (C.Luogo != TEXT("assente")) GsComparsa(GM, *MzP, C); GsEntraFase(GM, *MzP, 1); } extern void GsAutoGiocaEsterna(AGolaGameMode*, const FString&, int32); GsAutoGiocaEsterna(GM, MzId, FCString::Atoi(*MzSc)); } else UE_LOG(LogTemp, Warning, TEXT("[PROVASTORIA] %s: storia inesistente"), *MzId); } } } } }
	for (FGsStoria& S : GsStorie) {
		const int32 Fz = GsFase(GM, S.Id);
		if (Fz == 0) {
			if (GM->Flags.Contains(S.Id + TEXT("_fine"))) { if (!GsRipeti(GM, S)) continue; }
			{ const FString Pr = FString::Printf(TEXT("storimanda:%s="), *S.Id); bool bOggi = false; for (const FString& F : GM->Flags) if (F.StartsWith(Pr) && FCString::Atoi(*F.Mid(Pr.Len())) >= GM->World.Day) bOggi = true; if (bOggi) continue; }
			const bool bNelPiano = S.bEvento && S.EvLuogo.StartsWith(TEXT("piano"));   /* (21 nov) gli incontri nei piani partono nel dungeon */
			if (!(bNelPiano ? (GM->CurrentFloor > 0 && !GM->InInterior()) : bCitta) || !GsCond(GM, S.Avvio)) continue;
			if (S.bEvento) { if (!GsOra(GM, S.EvOra0, S.EvOra1)) continue; int32& Ug = GsUltimoGiorno.FindOrAdd(S.Id, -1); if (Ug == GM->World.Day) continue; Ug = GM->World.Day; if (FMath::FRand() > S.EvProb) continue; }
			UE_LOG(LogTemp, Warning, TEXT("[STORIE] parte %s"), *S.Id);
			if (bNelPiano) GM->Flags.Add(FString::Printf(TEXT("stopiano:%s=%d"), *S.Id, GM->CurrentFloor));
			for (const FGsComparsa& C : S.Comparse) if (C.Luogo != TEXT("assente")) GsComparsa(GM, S, C);
			GsEntraFase(GM, S, 1); continue; }
		if (S.bEvento && S.EvLuogo.StartsWith(TEXT("piano"))) { const FString MzPr = FString::Printf(TEXT("stopiano:%s="), *S.Id); int32 MzPf = -1; for (const FString& Fl : GM->Flags) if (Fl.StartsWith(MzPr)) MzPf = FCString::Atoi(*Fl.Mid(MzPr.Len()));
			if (MzPf >= 0 && GM->CurrentFloor != MzPf) { GsAzioni(GM, S, TEXT("fine lasciato")); continue; } }   /* hai lasciato il piano: l incontro resta laggiu */
		for (const FGsComparsa& C : S.Comparse) { if (C.Luogo == TEXT("assente") || GM->Flags.Contains(FString::Printf(TEXT("sto_partito_%s"), *C.Id)) || GM->Flags.Contains(FString::Printf(TEXT("sto_morto_%s"), *C.Id))) continue;
			if (!GsAttori.ContainsByPredicate([&](const FGsAttore& X) { return X.Storia == S.Id && X.Id == C.Id && X.A.IsValid(); }) && bCitta) GsComparsa(GM, S, C); }   /* dopo un caricamento */
		// comparse visibili solo nelle loro ore e in città
		for (FGsAttore& X : GsAttori) if (X.Storia == S.Id && X.A.IsValid()) { const FGsComparsa* C = S.Comparse.FindByPredicate([&](const FGsComparsa& Q) { return Q.Id == X.Id; });
			const bool bVis = X.Luogo.StartsWith(TEXT("piano")) ? GM->CurrentFloor > 0 : (bCitta && C && GsOra(GM, C->Ora0, C->Ora1)); X.A->SetActorHiddenInGame(!bVis); X.A->SetActorEnableCollision(bVis); }
		{ const FString MzNp = FString::Printf(TEXT("stonasc:%s:"), *S.Id); TArray<FString> MzFatti;   /* oggetti da mettere in un piano preciso */
		  for (const FString& Fl : GM->Flags) if (Fl.StartsWith(MzNp)) { FString MzOg, MzPi; if (Fl.Mid(MzNp.Len()).Split(TEXT("="), &MzOg, &MzPi) && GM->CurrentFloor == FCString::Atoi(*MzPi) && GsNascondi(GM, S, MzOg, FString())) MzFatti.Add(Fl); }
		  for (const FString& Fl : MzFatti) GM->Flags.Remove(Fl); }
		// eventi della fase
		FGsFase* F = GsFaseDi(S, Fz); if (!F) continue;
		for (const FGsQuando& Q : F->Quando) {
			if (Q.Evento.StartsWith(TEXT("piano "))) { const FString K = FString::Printf(TEXT("stodone:%s:%d:%s"), *S.Id, Fz, *Q.Evento); if (!GM->Flags.Contains(K) && GM->CurrentFloor == FCString::Atoi(*Q.Evento.Mid(6))) { GM->Flags.Add(K); GsAzioni(GM, S, Q.Azioni); break; } }
			else if (Q.Evento.StartsWith(TEXT("luogo ")) && P && bCitta) { TArray<FString> W; Q.Evento.ParseIntoArray(W, TEXT(" "), true); if (W.Num() < 2) continue;
				if (W.Num() >= 4 && W[2] == TEXT("ore")) { FString A, B; if (W[3].Split(TEXT("-"), &A, &B) && !GsOra(GM, FCString::Atoi(*A), FCString::Atoi(*B))) continue; }
				if (FVector::Dist2D(P->GetActorLocation(), GsPos(GM, W[1])) < 900.f) { const FString K = FString::Printf(TEXT("stodone:%s:%d:%s"), *S.Id, Fz, *Q.Evento); if (!GM->Flags.Contains(K)) { GM->Flags.Add(K); GsAzioni(GM, S, Q.Azioni); break; } } }
			else if (Q.Evento.StartsWith(TEXT("giorni "))) { const FString Pr = FString::Printf(TEXT("stogiorno:%s:%d="), *S.Id, Fz); for (const FString& Fl : GM->Flags) if (Fl.StartsWith(Pr) && GM->World.Day - FCString::Atoi(*Fl.Mid(Pr.Len())) >= FCString::Atoi(*Q.Evento.Mid(7))) { GsAzioni(GM, S, Q.Azioni); goto ProssimaStoria; } }
			else if (Q.Evento.StartsWith(TEXT("vicino ")) && P) { TArray<FString> W; Q.Evento.ParseIntoArray(W, TEXT(" "), true); if (W.Num() < 3) continue;
				for (FGsAttore& X : GsAttori) if (X.Storia == S.Id && X.Id == W[1] && X.A.IsValid() && !X.A->IsHidden() && FVector::Dist(P->GetActorLocation(), X.A->GetActorLocation()) < FCString::Atof(*W[2]) * 100.f) { GsAzioni(GM, S, Q.Azioni); goto ProssimaStoria; } }
		}
		ProssimaStoria: ;
	}
	// segni di gesso: arrivato all'ultimo
	if (AGolaCharacter* MzPg = GsPg(GM)) for (int32 i = GsSegni.Num() - 1; i >= 0; i--) { const FGsSegno G = GsSegni[i];
		if (GM->CurrentFloor != G.Piano) { GsSegni.RemoveAt(i); continue; }
		if (FVector::Dist2D(MzPg->GetActorLocation(), G.Ultimo) < 400.f) { GsSegni.RemoveAt(i); if (FGsStoria* S = GsTrova(G.Storia)) GsEvento(GM, *S, FString::Printf(TEXT("segno %s finito"), *G.Id)); } }
	// timer (anche quelli dei ripieghi delle meccaniche)
	for (int32 i = GsTimer.Num() - 1; i >= 0; i--) if (Ora >= GsTimer[i].Fine) { const FGsTimer T = GsTimer[i]; GsTimer.RemoveAt(i); if (FGsStoria* S = GsTrova(T.Storia)) GsEvento(GM, *S, T.Id.StartsWith(TEXT("§")) ? T.Id.Mid(1) : FString::Printf(TEXT("timer %s finito"), *T.Id)); }
}

// Parlando con un personaggio con un nome (TalkToNpc) o con una comparsa (sto_npc:<storia>:<id>): se una storia attiva ha un dialogo per lui
// in questa fase, il dialogo della storia prende il posto del menu. Restituisce true se l'ha aperto.
bool GolaStorieParla(AGolaGameMode* GM, const FString& Chi)
{
	if (!GM) return false; GsLeggi(); FString Storia, Id = Chi; { FString A, B; if (Chi.Split(TEXT(":"), &A, &B)) { Storia = A; Id = B; } }
	for (FGsStoria& S : GsStorie) { if (!Storia.IsEmpty() && S.Id != Storia) continue; const int32 Fz = GsFase(GM, S.Id); FGsFase* F = GsFaseDi(S, Fz); if (!F) continue;
		for (int32 d = 0; d < F->Dialoghi.Num(); d++) { const FGsDialogo& D = F->Dialoghi[d]; if (D.Chi != Id || !GsCond(GM, D.Cond) || D.Nodi.Num() == 0) continue;
			FGolaDialogue Dl; Dl.Id = TEXT("sto_") + S.Id; TMap<int32, int32> Indice; for (int32 n = 0; n < D.Nodi.Num(); n++) Indice.Add(D.Nodi[n].Num, n);
			for (int32 n = 0; n < D.Nodi.Num(); n++) { const FGsNodo& Nd = D.Nodi[n]; FGolaNode G; G.Speaker = Nd.Chi; G.Line = Nd.Battuta;
				for (int32 c = 0; c < Nd.Scelte.Num(); c++) { const FGsScelta& Sc = Nd.Scelte[c]; if (!GsCond(GM, Sc.Cond)) continue; FGolaChoice Ch; Ch.Text = Sc.Testo;
					const int32* Nx = Indice.Find(Sc.Next); Ch.Next = Nx ? *Nx : -1; Ch.Flag = FString::Printf(TEXT("sto:%s:%d:%d:%d:%d"), *S.Id, Fz, d, n, c); G.Choices.Add(Ch); }
				Dl.Nodes.Add(G); }
			GM->CurDlg = Dl; GM->DlgNode = 0; GM->DlgNpc.Empty(); return true; } }
	return false;
}

// Una scelta di un dialogo di storia (Choose del GameMode, segno "sto:storia:fase:dialogo:nodo:scelta"): esegue le azioni.
void GolaStorieScelta(AGolaGameMode* GM, const FString& Segno)
{
	TArray<FString> P; Segno.ParseIntoArray(P, TEXT(":"), true); if (P.Num() < 6) return;
	FGsStoria* S = GsTrova(P[1]); if (!S) return; FGsFase* F = GsFaseDi(*S, FCString::Atoi(*P[2])); if (!F) return;
	const int32 d = FCString::Atoi(*P[3]), n = FCString::Atoi(*P[4]), c = FCString::Atoi(*P[5]);
	if (!F->Dialoghi.IsValidIndex(d) || !F->Dialoghi[d].Nodi.IsValidIndex(n) || !F->Dialoghi[d].Nodi[n].Scelte.IsValidIndex(c)) return;
	const FGsScelta& Sc = F->Dialoghi[d].Nodi[n].Scelte[c]; FString Az = Sc.Azioni;
	/* (21 nov) un evento breve finisce con l ultima battuta, se non lascia niente in sospeso (oggetto da trovare, timer, qualcuno da seguire, una fase nuova) */
	if (S->bEvento && Sc.Next < 0 && !Az.Contains(TEXT("fine")) && !Az.Contains(TEXT("nascondi")) && !Az.Contains(TEXT("timer")) && !Az.Contains(TEXT("segui")) && !Az.Contains(TEXT("fase"))) Az += TEXT(" fine scelta");
	GsAzioni(GM, *S, Az);
}

// Eventi dal resto del gioco: "uccidi <nome>" alla morte di un padrone o di un mostro con nome.
void GolaStorieUccisione(AGolaGameMode* GM, const FString& Nome)
{
	if (!GM) return; GsLeggi(); for (FGsStoria& S : GsStorie) if (GsAttiva(GM, S)) GsEvento(GM, S, TEXT("uccidi ") + Nome);
}

// Le voci nate dalle storie (le racconta l'oste prima di quelle di repertorio).
FString GolaStorieVoce() { return GsVoci.Num() ? GsVoci[FMath::RandRange(0, FMath::Min(4, GsVoci.Num() - 1))] : FString(); }

// Nuova partita o caricamento: via le comparse (le ricrea il Tick dalle fasi salvate nei segni).
void GolaStorieAzzera(AGolaGameMode* GM) { if (!GM) return; for (FGsStoria& S : GsStorie) GsTogliComparse(GM, S.Id); GsTimer.Reset(); }

// ---------------- BATTUTE: i personaggi commentano quello che è successo ----------------
// In storie.txt:  @battute <npc>  poi righe  [condizioni] testo  (condizioni come nell'avvio; flag stoesito:<storia>=<esito> per gli esiti).
// Una battuta già detta non si ripete finché non le ha dette tutte.
namespace { struct FGsBattuta { FString Npc, Cond, Testo; }; TArray<FGsBattuta> GsBattute; bool GsBattuteLette = false; TSet<int32> GsDette;
void GsLeggiBattute() {
	if (GsBattuteLette) return; GsBattuteLette = true; TArray<FString> L; if (!FFileHelper::LoadFileToStringArray(L, *(FPaths::ProjectDir() / TEXT("Content_Raw/Dati/storie.txt")))) return;
	FString Npc; for (FString Ln : L) { Ln.ReplaceInline(TEXT("\r"), TEXT("")); const FString T = Ln.TrimStartAndEnd();
		if (T.StartsWith(TEXT("@"))) { Npc = T.StartsWith(TEXT("@battute")) ? T.Mid(8).TrimStartAndEnd() : FString(); continue; }
		if (Npc.IsEmpty() || T.IsEmpty() || T.StartsWith(TEXT("#"))) continue;
		FGsBattuta B; B.Npc = Npc; FString R = T; if (R.StartsWith(TEXT("["))) { int32 E = INDEX_NONE; if (R.FindChar(TEXT(']'), E)) { B.Cond = R.Mid(1, E - 1); R = R.Mid(E + 1).TrimStartAndEnd(); } }
		B.Testo = R; GsBattute.Add(B); }
	UE_LOG(LogTemp, Log, TEXT("[STORIE] %d battute dei personaggi"), GsBattute.Num()); }
}
FString GolaStorieBattuta(AGolaGameMode* GM, const FString& Npc)
{
	if (!GM) return FString(); GsLeggiBattute(); TArray<int32> Ok, Nuove;
	for (int32 i = 0; i < GsBattute.Num(); i++) if (GsBattute[i].Npc == Npc && GsCond(GM, GsBattute[i].Cond.Replace(TEXT("esito "), TEXT("flag stoesito:")))) { Ok.Add(i); if (!GsDette.Contains(i)) Nuove.Add(i); }
	if (Ok.Num() == 0) return FString(); if (Nuove.Num() == 0) { for (int32 i : Ok) GsDette.Remove(i); Nuove = Ok; }
	const int32 k = Nuove[FMath::RandRange(0, Nuove.Num() - 1)]; GsDette.Add(k); return FString(TEXT("«")) + GsBattute[k].Testo + TEXT("»");
}

// La voce del menu di un personaggio con un nome quando una storia in corso ha un dialogo per lui: "(La lanterna dei Varro) Riguardo a..."
FString GolaStorieVoceMenu(AGolaGameMode* GM, const FString& Npc)
{
	if (!GM) return FString(); GsLeggi();
	for (FGsStoria& S : GsStorie) { const int32 Fz = GsFase(GM, S.Id); FGsFase* F = GsFaseDi(S, Fz); if (!F) continue;
		for (const FGsDialogo& D : F->Dialoghi) if (D.Chi == Npc && D.Nodi.Num() && GsCond(GM, D.Cond)) {
			return FString::Printf(TEXT("(%s) Devo parlarti."), *S.Titolo); } }
	return FString();
}

// Raccolto un oggetto nascosto (Interact del GameMode, "sto_ogg:<storia>:<oggetto>").
void GolaStorieOggetto(AGolaGameMode* GM, const FString& Kind)
{
	TArray<FString> P; Kind.ParseIntoArray(P, TEXT(":"), true); if (P.Num() < 3 || !GM) return;
	for (int32 i = GM->Interactables.Num() - 1; i >= 0; i--) if (GM->Interactables[i].Kind == Kind) { if (AActor* A = GM->Interactables[i].Actor) A->SetActorHiddenInGame(true); GM->Interactables.RemoveAt(i); }
	if (FGsStoria* S = GsTrova(P[1])) GsEvento(GM, *S, TEXT("trovato ") + P[2]);
}

// Prezzi delle botteghe cambiati dalle storie: segni "stoprezzi:<cosa>=<percento>" (azione "prezzi <cosa> +-N%").
// <cosa> è il tipo di bottega (fabbri, armaiolo...) o una parola nel nome della merce (sale, lanterna...). Si sommano.
void GolaStoriePrezzi(AGolaGameMode* GM)
{
	if (!GM) return; TMap<FString, int32> Pc; const FString Pr = TEXT("stoprezzi:");
	for (const FString& F : GM->Flags) if (F.StartsWith(Pr)) { FString K, V; if (F.Mid(Pr.Len()).Split(TEXT("="), &K, &V)) Pc.FindOrAdd(K.ToLower()) += FCString::Atoi(*V); }
	if (Pc.Num() == 0) return; const FString Kind = GM->NegozioKind.ToLower();
	static const TMap<FString, TArray<FString>> Alias = { { TEXT("fucina"), { TEXT("fabbri"), TEXT("frecciaio"), TEXT("armaiolo") } }, { TEXT("lanterne"), { TEXT("lanterna") } } };
	for (FGolaVoceNegozio& V : GM->NegozioVoci) { int32 Tot = 0; const FString Nm = V.Nome.ToLower();
		for (const auto& Kv : Pc) { bool bOk = Kind == Kv.Key || Nm.Contains(Kv.Key);
			if (const TArray<FString>* Al = Alias.Find(Kv.Key)) for (const FString& A : *Al) if (Kind == A || Nm.Contains(A)) bOk = true;
			if (bOk) Tot += Kv.Value; }
		if (Tot) V.Prezzo = FMath::Max(1, FMath::RoundToInt(V.Prezzo * (1.f + Tot / 100.f))); }
}

// Righe per l'interfaccia (sotto l'OBIETTIVO): le storie in corso con l'obiettivo della fase. Al massimo tre, accorciate.
TArray<FString> GolaStorieObiettivi(AGolaGameMode* GM)
{
	TArray<FString> Out; if (!GM) return Out; GsLeggi();
	for (FGsStoria& S : GsStorie) { if (S.bEvento) continue; const int32 Fz = GsFase(GM, S.Id); FGsFase* F = GsFaseDi(S, Fz); if (!F || F->Obiettivo.IsEmpty()) continue;
		FString L = FString::Printf(TEXT("%s — %s"), *S.Titolo, *F->Obiettivo); if (L.Len() > 78) L = L.Left(75) + TEXT("...");
		Out.Add(L); if (Out.Num() >= 3) break; }
	return Out;
}

// Ogni fotogramma (dal Tick del GameMode): chi corre nelle storie si muove davvero.
void GolaStorieTickVeloce(AGolaGameMode* GM, float Dt)
{
	if (!GM || (GsPedine.Num() == 0 && GsFurtivi.Num() == 0 && GsDuelli.Num() == 0)) return; AGolaCharacter* Pg = GsPg(GM);
	// duelli non mortali
	for (int32 i = GsDuelli.Num() - 1; i >= 0; i--) { FGsDuello& D = GsDuelli[i]; FGsStoria* S = GsTrova(D.Storia); ASkeletalMeshActor* A = nullptr;
		for (const FGsAttore& X : GsAttori) if (X.Storia == D.Storia && X.Id == D.Chi && X.A.IsValid()) A = X.A.Get();
		if (!S || !A || !Pg) { GsDuelli.RemoveAt(i); continue; }
		FVector L = A->GetActorLocation(); const FVector V = Pg->GetActorLocation() - L; const float Dg = V.Size2D(); const FVector Dir = V.GetSafeNormal2D();
		if (Dg > 170.f) { L += Dir * 260.f * Dt; L.Z = GolaTerrenoAltezza(L.X, L.Y); A->SetActorLocation(L); GolaGroundRig(A, L.Z); }
		if (!Dir.IsNearlyZero()) A->SetActorRotation(FRotator(0.f, Dir.Rotation().Yaw - 90.f, 0.f));
		D.Prossimo -= Dt;
		if (D.Prossimo <= 0.f) { D.Prossimo = FMath::FRandRange(1.6f, 2.4f); GsAnima(A->GetSkeletalMeshComponent(), FMath::RandBool() ? TEXT("Attack") : TEXT("Attack2"));
			if (Dg < 220.f && !Pg->bBlocking && !Pg->bRolling) { D.SuoiColpi++; Pg->HP = FMath::Max(1.f, Pg->HP - Pg->MaxHP * 0.08f); GM->Msg(FString::Printf(TEXT("Colpito. %d a %d."), D.MieiColpi, D.SuoiColpi)); }
			else if (Dg < 220.f) GM->Msg(TEXT("Parato.")); }
		const bool bAttacco = Pg->bAttacking && !D.bPrimaAttaccavo; D.bPrimaAttaccavo = Pg->bAttacking;
		if (bAttacco && Dg < 220.f && FVector::DotProduct(Pg->GetActorForwardVector().GetSafeNormal2D(), -Dir) > 0.5f) { D.MieiColpi++; GM->Msg(FString::Printf(TEXT("A segno. %d a %d."), D.MieiColpi, D.SuoiColpi)); }
		const bool bVinto = D.MieiColpi >= 5, bPerso = D.SuoiColpi >= 5 || Pg->HP < Pg->MaxHP * 0.3f;
		if (bVinto || bPerso) { const FString Ev = FString::Printf(TEXT("duello %s %s"), bVinto ? TEXT("vinto") : TEXT("perso"), *D.Id); Pg->HP = FMath::Max(Pg->HP, D.HPInizio * 0.6f);
			GsAnima(A->GetSkeletalMeshComponent(), TEXT("CivIdle")); GsDuelli.RemoveAt(i); GsEvento(GM, *S, Ev); } }
	// furtività: guardie in giro e cono di vista
	for (int32 i = GsFurtivi.Num() - 1; i >= 0; i--) { FGsFurtivo& F = GsFurtivi[i]; FGsStoria* S = GsTrova(F.Storia); bool bFine = !S || !Pg; FString Esito;
		const bool bNotte = GM->World.Hour >= 21.f || GM->World.Hour < 5.f; const float Vista = bNotte ? 500.f : 700.f; bool bVisto = false;
		for (FGsGuardia& G : F.G) { ASkeletalMeshActor* A = G.A.Get(); if (!A) continue; G.Ang += G.Vel * Dt;
			FVector L = F.Centro + FVector(FMath::Cos(G.Ang), FMath::Sin(G.Ang), 0.f) * G.R; L.Z = GolaTerrenoAltezza(L.X, L.Y); A->SetActorLocation(L);
			const FVector Avanti = FVector(-FMath::Sin(G.Ang), FMath::Cos(G.Ang), 0.f) * FMath::Sign(G.Vel); A->SetActorRotation(FRotator(0.f, Avanti.Rotation().Yaw - 90.f, 0.f)); GolaGroundRig(A, L.Z);
			if (Pg) { const FVector V = Pg->GetActorLocation() - L; if (V.Size2D() < Vista && FVector::DotProduct(V.GetSafeNormal2D(), Avanti) > FMath::Cos(FMath::DegreesToRadians(35.f))) bVisto = true; } }
		F.Visto = bVisto ? F.Visto + Dt : FMath::Max(0.f, F.Visto - Dt);
		if (!bFine && F.Visto > 0.8f) { bFine = true; Esito = TEXT("furtivo scoperto"); }
		else if (!bFine && FVector::Dist2D(Pg->GetActorLocation(), F.Centro) < 150.f) { bFine = true; Esito = TEXT("furtivo riuscito"); }
		if (bFine) { for (FGsGuardia& G : F.G) if (G.A.IsValid()) G.A->Destroy(); if (F.Lanterna.IsValid()) F.Lanterna->Destroy(); GsFurtivi.RemoveAt(i);
			if (S && !Esito.IsEmpty()) GsEvento(GM, *S, Esito); } }
	for (int32 i = GsPedine.Num() - 1; i >= 0; i--) { FGsPedina& P = GsPedine[i]; ASkeletalMeshActor* A = nullptr;
		for (const FGsAttore& X : GsAttori) if (X.Storia == P.Storia && X.Id == P.Chi && X.A.IsValid()) A = X.A.Get();
		FGsStoria* S = GsTrova(P.Storia); if (!A || !S) { GsPedine.RemoveAt(i); continue; }
		FVector L = A->GetActorLocation(); const FVector D = (P.Meta - L).GetSafeNormal2D();
		L += D * 380.f * Dt; L.Z = GolaTerrenoAltezza(L.X, L.Y); A->SetActorLocation(L); if (!D.IsNearlyZero()) A->SetActorRotation(FRotator(0.f, D.Rotation().Yaw - 90.f, 0.f));   /* i corpi MakeHuman guardano lungo +Y */
		GolaGroundRig(A, L.Z);
		const float Dg = Pg ? FVector::Dist2D(Pg->GetActorLocation(), L) : 0.f; P.Lontano = Dg > P.Limite ? P.Lontano + Dt : 0.f;
		if (FVector::Dist2D(L, P.Meta) < 200.f) { const FString Ev = P.Evento; GsAnima(A->GetSkeletalMeshComponent(), TEXT("CivIdle")); GsPedine.RemoveAt(i); GsEvento(GM, *S, Ev); }
		else if (P.Lontano > 6.f) { const FString Chi = P.Chi; GsAnima(A->GetSkeletalMeshComponent(), TEXT("CivIdle")); GsPedine.RemoveAt(i); GsEvento(GM, *S, TEXT("perso ") + Chi); } }
}

// (22 nov) PROVA AUTOMATICA di una storia: -storiaprova=<id>[:<scelta>] la avvia e la "gioca" da sola: in ogni fase apre il primo dialogo
// disponibile (personaggio o comparsa) e sceglie sempre la risposta numero <scelta> (0 di base; se non c'è, l'ultima), finché la storia finisce
// o non ci sono più dialoghi (restano eventi da giocare a mano: piani, luoghi, timer). Nel registro: [PROVASTORIA] nodo per nodo.
void GsAutoGioca(AGolaGameMode* GM, FGsStoria& S, int32 Scelta)
{
	for (int32 Giro = 0; Giro < 12; Giro++) {
		const int32 Fz = GsFase(GM, S.Id); FGsFase* F = GsFaseDi(S, Fz);
		if (!F) { UE_LOG(LogTemp, Warning, TEXT("[PROVASTORIA] %s: finita (%s)"), *S.Id, GM->Flags.Contains(S.Id + TEXT("_fine")) ? TEXT("con esito") : TEXT("senza fase")); return; }
		const FGsDialogo* D = nullptr; for (const FGsDialogo& X : F->Dialoghi) if (GsCond(GM, X.Cond) && X.Nodi.Num()) { D = &X; break; }
		if (!D) { FString Ev; for (const FGsQuando& Q : F->Quando) Ev += Q.Evento + TEXT(" | "); UE_LOG(LogTemp, Warning, TEXT("[PROVASTORIA] %s fase %d: nessun dialogo, aspetta: %s"), *S.Id, Fz, *Ev); return; }
		const bool bNpc = GM->NpcById(D->Chi) != nullptr; const FString Chi = bNpc ? D->Chi : S.Id + TEXT(":") + D->Chi;
		if (!GolaStorieParla(GM, Chi)) { UE_LOG(LogTemp, Warning, TEXT("[PROVASTORIA] %s fase %d: il dialogo con %s non si apre"), *S.Id, Fz, *D->Chi); return; }
		for (int32 k = 0; k < 20 && GM->InDialogue(); k++) { const FGolaNode& Nd = GM->CurDlg.Nodes[GM->DlgNode];
			UE_LOG(LogTemp, Warning, TEXT("[PROVASTORIA] %s fase %d | %s: %s"), *S.Id, Fz, *Nd.Speaker, *Nd.Line.Left(90));
			if (Nd.Choices.Num() == 0) { GM->DlgNode = -1; break; }
			const int32 c = FMath::Min(Scelta, Nd.Choices.Num() - 1); UE_LOG(LogTemp, Warning, TEXT("[PROVASTORIA]     -> %s"), *Nd.Choices[c].Text.Left(90)); GM->Choose(c); }
		if (GsFase(GM, S.Id) == Fz && !GM->Flags.Contains(S.Id + TEXT("_fine"))) { UE_LOG(LogTemp, Warning, TEXT("[PROVASTORIA] %s: la fase %d non cambia dopo il dialogo (scelta %d)"), *S.Id, Fz, Scelta); return; } }
}
void GsAutoGiocaEsterna(AGolaGameMode* GM, const FString& Id, int32 Scelta) { if (FGsStoria* S = GsTrova(Id)) GsAutoGioca(GM, *S, Scelta); }

// La lettera attiva puo arrivare anche dopo la morte di Dorn.
// La Gilda custodisce il plico, senza decidere il destino del disertore.
bool GolaDepositaPosta(AGolaGameMode* GM, bool bConferma)
{
    if (!IsValid(GM) || GM->InteriorKind != TEXT("guild") || GM->CurrentFloor != 0 || GM->FinFase ||
        !GM->Flags.Contains(TEXT("cust_dorn_morto")) || GM->Flags.Contains(TEXT("posta_4_fine")) ||
        GsFase(GM, TEXT("posta_4")) != 1 || GM->Materials.FindRef(TEXT("Lettera per Dorn")) < 1) return false;
    FGsStoria* Storia = GsTrova(TEXT("posta_4"));
    AGolaCharacter* Protagonista = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(GM, 0));
    if (!Storia || !IsValid(Protagonista) || Protagonista->HP <= 0.f) return false;
    const FInteractable* Banco = GM->FocusInteractable(Protagonista);
    if (!Banco || Banco->Kind != TEXT("guild") || !GM->InteriorActors.Contains(Banco->Actor)) return false;
    if (bConferma)
    {
        GsAzioni(GM, *Storia, TEXT("materiale \"Lettera per Dorn\" -1 fine posta_4_deposito"));
        GM->SaveGame(TEXT("La lettera del disertore"));
        GM->Msg(TEXT("Orwen ripone la lettera sigillata tra le carte del capitano."));
        return true;
    }
    GM->DlgNpc.Empty();
    GM->CurDlg = FGolaDialogue();
    GM->CurDlg.Id = TEXT("cust_posta");
    FGolaNode& Nodo = GM->CurDlg.Nodes.AddDefaulted_GetRef();
    Nodo.Speaker = TEXT("Orwen");
    Nodo.Line = TEXT("Il capitano non tornerà. Posso conservare la lettera per lui.");
    Nodo.Choices.AddDefaulted_GetRef().Text = TEXT("Affida la lettera alla Gilda.");
    Nodo.Choices.AddDefaulted_GetRef().Text = TEXT("Parla della Gilda.");
    Nodo.Choices.AddDefaulted_GetRef().Text = TEXT("Tienila ancora.");
    GM->DlgNode = 0;
    Protagonista->DlgSel = 0;
    return true;
}
