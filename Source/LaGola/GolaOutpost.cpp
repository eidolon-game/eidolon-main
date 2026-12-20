// AVAMPOSTI: piani "mezzi" dopo i padroni dei piani 20, 40, 60 e 80 (20,5 · 40,5 · 60,5 · 80,5).
// Ognuno ha la sua scusa per esistere laggiù, un fuoco (riposa e salva), un mercante con oggetti di valore più alto a ogni avamposto,
// un fabbro che ripara, la cucina, un baule, la bacheca, avventurieri con cui parlare, e due uscite: scendi al piano dopo o torna a Soglia.
// Si raggiungono dalla porta d'uscita del piano del padrone, e dall'Argano (scegliendo il piano 21, 41, 61, 81) una volta scoperti.
#include "GolaTraccia.h"
#include "GolaDubbio.h"
#include "GolaGameMode.h"
#include "GolaBakunawa.h"
#include "GolaCharacter.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/PointLight.h"
#include "Components/PointLightComponent.h"
#include "GolaAudio.h"

namespace {
	struct FAvamposto { const TCHAR* Nome; const TCHAR* Sotto; const TCHAR* Ciao; FLinearColor Terra, Muro, Luce; const TCHAR* Voci[4]; };
	const FAvamposto GAv[4] = {
		{ TEXT("AVAMPOSTO DEGLI AVVENTURIERI"), TEXT("piano 20,5 — una palizzata, un fuoco, gente che non è ancora morta"),
		  TEXT("«Hai battuto la Chimera? Allora siediti. Qui la Gola non entra: la palizzata è fatta con le sue ossa, e le ossa si ricordano.»"),
		  FLinearColor(0.3f, 0.24f, 0.16f), FLinearColor(0.38f, 0.28f, 0.16f), FLinearColor(1.f, 0.65f, 0.35f),
		  { TEXT("«Il Bosco sopra si ricorda la strada. Io no. Sono tre mesi che non salgo.»"), TEXT("«Al Lago le campane suonano da sole. Se le senti, conta i rintocchi: se sono pari, torna indietro.»"),
		    TEXT("«Il mercante qui vende roba che sopra costa il doppio. Perché sopra nessuno la porta.»"), TEXT("«Dicono che più giù ci siano altri campi come questo. Dicono.»") } },
		{ TEXT("IL RIFUGIO DEI FONDITORI"), TEXT("piano 40,5 — una colonia che forgia col fuoco freddo della Caldera"),
		  TEXT("«Il fuoco qui gela e il ghiaccio brucia. Per noi è perfetto: le lame temprate al contrario non si spezzano mai. Quasi mai.»"),
		  FLinearColor(0.32f, 0.36f, 0.4f), FLinearColor(0.45f, 0.5f, 0.56f), FLinearColor(0.55f, 0.8f, 1.f),
		  { TEXT("«Siamo scesi per il metallo della Caldera. Siamo rimasti perché sopra non ci aspettava nessuno.»"), TEXT("«Il Mare Sepolto è sotto di noi. Senti? Le onde battono sul soffitto del piano 41.»"),
		    TEXT("«Il fabbro ripara tutto. Tranne le persone.»"), TEXT("«Se vedi un Discensore congelato in piedi, non toccarlo. A volte si sveglia.»") } },
		{ TEXT("IL MERCATO DEI MUTI"), TEXT("piano 60,5 — mercanti che hanno smesso di scendere, e di parlare"),
		  TEXT("Il mercante scrive su una lavagna di pietra: «Qui non si parla. La Pietra che Respira ascolta. Indica, paga, vai.»"),
		  FLinearColor(0.34f, 0.32f, 0.3f), FLinearColor(0.42f, 0.4f, 0.37f), FLinearColor(0.9f, 0.85f, 0.7f),
		  { TEXT("Un uomo ti mostra una tavoletta: «HO VISTO IL SOLE NERO. NON GUARDARLO.»"), TEXT("Una donna incide sul muro un segno ogni volta che qualcuno scende. Il muro è pieno."),
		    TEXT("Qualcuno ha scritto col gesso: «LA MADRE DI PIETRA AVEVA MILLE FIGLI. NE MANCANO DUE.»"), TEXT("Un vecchio ti stringe la mano e non la lascia per un po'. Poi indica il basso e scuote la testa.") } },
		{ TEXT("L'ULTIMA LANTERNA"), TEXT("piano 80,5 — l'ultimo campo dei Discensori di rango S"),
		  TEXT("«Siamo in sei. Eravamo quaranta. Prendi quello che ti serve: chi scende da qui non torna a riportare il resto.»"),
		  FLinearColor(0.22f, 0.16f, 0.16f), FLinearColor(0.3f, 0.2f, 0.18f), FLinearColor(1.f, 0.45f, 0.3f),
		  { TEXT("«Il Ventre è vivo. Lo senti respirare sotto i piedi? Quella non è la tua paura.»"), TEXT("«Oltre il 90 c'è la Bocca. Dalla Bocca non si risale: solo la Pietra del Ritorno.»"),
		    TEXT("«Se incontri Erebo, non guardare dove non c'è luce. Se incontri Nyx, non guardare dove c'è.»"), TEXT("«La lanterna non si spegne finché uno di noi è vivo. Tienila accesa anche tu, per un po'.»") } },
	};
	const FVector GOA(120000.f, 0.f, 0.f);   // lontano da tutto il resto
}

int32 AGolaGameMode::AvampostoDi(int32 PianoDopo) { return PianoDopo == 21 ? 1 : PianoDopo == 41 ? 2 : PianoDopo == 61 ? 3 : PianoDopo == 81 ? 4 : 0; }

extern void GolaNerysCampo(AGolaGameMode* GM);
void AGolaGameMode::EnterAvamposto(int32 N) {
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); if (!P || N < 1 || N > 4) return;
	if (InInterior()) ExitInterior();
	const FAvamposto& A = GAv[N - 1]; AvampostoN = N;
	CurrentFloor = N * 20; DeepestFloor = FMath::Max(DeepestFloor, N * 20 + 1);   // sei "sotto" il padrone: il piano dopo è conquistato
	Flags.Add(FString::Printf(TEXT("avamposto_%d"), N));
	InteriorKind = TEXT("avamposto"); InteriorReturn = GOA;
	auto Add = [&](AActor* X) { if (X) InteriorActors.Add(X); return X; };
	auto Punto = [&](const FVector& Off, const FString& Kind, const FString& Label, FVector Sc, FLinearColor C) { AActor* X = Add(Prop(CubeMesh, GOA + Off, Sc, C)); if (X) Interactables.Add({X, Kind, Label}); return X; };
	// MAPPA FISSA PROPRIA (come le fogne): ogni avamposto ha la sua pianta disegnata a mano. 1 casella = 2 m.
	// # muro/palizzata  . terra  P arrivo  F fuoco  M mercante  B fabbro  T pentola  C baule  G sede della Gilda  1-4 avventurieri
	// S scendi  R pietra del ritorno  t tenda  o colonna  f forgia  s statua  L torre-lanterna  b stendardo  ~ acqua/metallo fuso  l luce
	static const TCHAR* Mappe[4][16] = {
	{ TEXT("##########################"), TEXT("#t...t....#####....t...t.#"), TEXT("#..........#G#...........#"), TEXT("#...1......#.#......2....#"),
	  TEXT("#.....M.............B....#"), TEXT("#..t.........l.......t...#"), TEXT("#........#.......#.......#"), TEXT("#.C....T....F..........R.#"),
	  TEXT("#........#.......#.......#"), TEXT("#..t...........3.....t...#"), TEXT("#.........l..........4...#"), TEXT("##.........P............##"),
	  TEXT("#t......###.....###.....t#"), TEXT("#........#...S...#.......#"), TEXT("#........#########.......#"), TEXT("##########################") },
	{ TEXT("##########################"), TEXT("#f..f..f..#~~~~#..f..f..f#"), TEXT("#.........#~~~~#.........#"), TEXT("#..1......##..##.....2...#"),
	  TEXT("#....B.........l.....M...#"), TEXT("#.........o....o.........#"), TEXT("#..G...............C.....#"), TEXT("#........o..F...o......R.#"),
	  TEXT("#...............T........#"), TEXT("#.........o....o.........#"), TEXT("#..3......l......l...4...#"), TEXT("#.....f.........f........#"),
	  TEXT("###.........P..........###"), TEXT("#~~#........S.........#~~#"), TEXT("#~~##.................##~#"), TEXT("##########################") },
	{ TEXT("##########################"), TEXT("#o.o.o.o.o.o.o.o.o.o.o.o.#"), TEXT("#.s......s......s......s.#"), TEXT("#o...M........B........G.#"),
	  TEXT("#.......l.........l......#"), TEXT("#o..1....oooooooo....2..o#"), TEXT("#........o......o........#"), TEXT("#o..T....o..F...o....C..o#"),
	  TEXT("#........o......o........#"), TEXT("#o..3....oooo.ooo....4..o#"), TEXT("#.......l.........l....R.#"), TEXT("#o.s......s...P..s......s#"),
	  TEXT("#........................#"), TEXT("#o.o.o.o.o.o.So.o.o.o.o.o#"), TEXT("#........................#"), TEXT("##########################") },
	{ TEXT("##########################"), TEXT("#b..b..b..b..b..b..b..b..#"), TEXT("#.t......t.......t.....t.#"), TEXT("#b...1.................b.#"),
	  TEXT("#......M.....l......B....#"), TEXT("#b........#####.......2..#"), TEXT("#.........#.L.#.......b..#"), TEXT("#b.G......#.F.#....C.....#"),
	  TEXT("#.........#...#..........#"), TEXT("#b..T.....##.##.....3..b.#"), TEXT("#.......l........l.......#"), TEXT("#b...4.....P...........R.#"),
	  TEXT("#.t......t.......t.....t.#"), TEXT("#b..b..b..b.S.b..b..b..b.#"), TEXT("#........................#"), TEXT("##########################") },
	};
	const float AT = 200.f; const int32 HN = 16, WN = 26;
	auto AW = [&](int32 x, int32 y, float z) { return GOA + FVector((x - WN / 2) * AT, (y - HN / 2) * AT, z); };
	auto Luce = [&](const FVector& At, float I, FLinearColor C, float R) { APointLight* L = GetWorld()->SpawnActor<APointLight>(At, FRotator::ZeroRotator); if (L) { L->PointLightComponent->SetIntensity(I); L->PointLightComponent->SetAttenuationRadius(R); L->PointLightComponent->SetLightColor(C); InteriorActors.Add(L); } };
	FVector Arrivo = GOA;
	for (int32 y = 0; y < HN; y++) { const FString Row = Mappe[N - 1][y];
		for (int32 x = 0; x < Row.Len() && x < WN; x++) { const TCHAR Ch = Row[x]; const FVector Pz = AW(x, y, 0);
			if (Ch == '#') { Add(Prop(CubeMesh, Pz + FVector(0, 0, 220), FVector(AT / 100.f, AT / 100.f, 4.4f), A.Muro)); continue; }
			Add(Prop(CubeMesh, Pz + FVector(0, 0, Ch == '~' ? -50.f : -20.f), FVector(AT / 100.f, AT / 100.f, 0.4f), Ch == '~' ? (N == 2 ? FLinearColor(0.3f, 0.6f, 1.f) : FLinearColor(0.08f, 0.14f, 0.2f)) : A.Terra));
			if (N >= 3) Add(Prop(CubeMesh, Pz + FVector(0, 0, 1000), FVector(AT / 100.f, AT / 100.f, 0.3f), A.Muro * 0.8f));   // volta di pietra dal Mercato in giù
			switch (Ch) {
				case 'P': Arrivo = Pz + FVector(0, 0, 120); break;
				case 'F': Punto(Pz - GOA + FVector(0, 0, 30), TEXT("fire"), TEXT("Fuoco dell'avamposto — Riposa e salva"), FVector(1.2f, 1.2f, 0.5f), FLinearColor(0.9f, 0.4f, 0.1f)); Luce(Pz + FVector(0, 0, 260), 9000, A.Luce, 4000); break;
				case 'M': Punto(Pz - GOA + FVector(0, 0, 60), FString::Printf(TEXT("negozio:avamposto%d"), N), TEXT("Mercante dell'avamposto — merce rara"), FVector(3.2f, 1.f, 1.2f), FLinearColor(0.5f, 0.35f, 0.18f)); break;
				case 'B': Punto(Pz - GOA + FVector(0, 0, 60), TEXT("avamposto_fabbro"), TEXT("Fabbro — ripara tutte le armi"), FVector(1.4f, 1.4f, 1.2f), FLinearColor(0.25f, 0.25f, 0.27f)); break;
				case 'T': Punto(Pz - GOA + FVector(0, 0, 60), TEXT("taverna"), TEXT("Pentola comune — mangia e bevi"), FVector(1.6f, 1.6f, 0.9f), FLinearColor(0.35f, 0.25f, 0.18f)); break;
				case 'C': Punto(Pz - GOA + FVector(0, 0, 40), TEXT("baule"), TEXT("Baule comune — deposito"), FVector(1.4f, 0.9f, 0.8f), FLinearColor(0.42f, 0.3f, 0.16f)); break;
				case 'G': Punto(Pz - GOA + FVector(0, 0, 120), TEXT("bacheca"), TEXT("Sede della Gilda — missioni dell'avamposto"), FVector(2.f, 0.3f, 1.8f), FLinearColor(0.45f, 0.34f, 0.2f)); break;
				case '1': case '2': case '3': case '4': Punto(Pz - GOA + FVector(0, 0, 90), FString::Printf(TEXT("avv:%d"), Ch - '1'), TEXT("Avventuriero — Parla"), FVector(0.45f, 0.45f, 1.8f), FLinearColor::MakeFromHSV8((uint8)(40 * (Ch - '1') + 20 * N), 120, 150)); break;
				case 'S': Punto(Pz - GOA + FVector(0, 0, 60), TEXT("avamposto_scendi"), FString::Printf(TEXT("Scendi al piano %d"), N * 20 + 1), FVector(2.2f, 0.4f, 1.2f), FLinearColor(0.1f, 0.1f, 0.12f)); break;
				case 'R': Punto(Pz - GOA + FVector(0, 0, 60), TEXT("avamposto_ritorno"), TEXT("Pietra del Ritorno — Torna a Soglia"), FVector(0.8f, 0.8f, 1.4f), FLinearColor(0.5f, 0.6f, 0.75f)); break;
				case 't': Add(Prop(CubeMesh, Pz + FVector(0, 0, 120), FVector(2.f, 1.6f, 2.4f), FLinearColor(0.5f, 0.45f, 0.35f))); break;
				case 'o': Add(Prop(CylMesh, Pz + FVector(0, 0, 500), FVector(0.8f, 0.8f, 10.f), A.Muro)); break;
				case 's': Add(Prop(CylMesh, Pz + FVector(0, 0, 100), FVector(0.5f, 0.5f, 2.f), FLinearColor(0.55f, 0.53f, 0.5f))); break;
				case 'f': Add(Prop(CylMesh, Pz + FVector(0, 0, 90), FVector(1.1f, 1.1f, 1.8f), FLinearColor(0.2f, 0.22f, 0.25f))); Luce(Pz + FVector(0, 0, 260), 5000, FLinearColor(0.5f, 0.8f, 1.f), 2200); break;
				case 'L': Add(Prop(CylMesh, Pz + FVector(0, 0, 900), FVector(1.6f, 1.6f, 16.f), FLinearColor(0.15f, 0.1f, 0.1f))); Add(Prop(CubeMesh, Pz + FVector(0, 0, 1750), FVector(3.f, 3.f, 2.f), FLinearColor(1.f, 0.6f, 0.3f), false)); Luce(Pz + FVector(0, 0, 1750), 40000, FLinearColor(1.f, 0.55f, 0.3f), 6000); break;
				case 'b': Add(Prop(CubeMesh, Pz + FVector(0, 0, 220), FVector(0.1f, 0.9f, 3.2f), FLinearColor(0.45f, 0.08f, 0.06f))); break;
				case 'l': Luce(Pz + FVector(0, 0, 300), 6000, A.Luce, 3000); break;
				default: break;
			} } }
	// IL LAGHETTO DELL'AVAMPOSTO: il primo spazio libero 3x3 (dal fondo); pesci rari che allo Stagno di Soglia non ci sono
	{ int32 LX = -1, LY = -1; auto Lib = [&](int32 x, int32 y) { if (y < 0 || y >= HN) return false; const FString Rw = Mappe[N - 1][y]; return x >= 0 && x < Rw.Len() && Rw[x] == '.'; };
	  for (int32 y = HN - 3; y >= 1 && LX < 0; y--) for (int32 x = 1; x < WN - 3 && LX < 0; x++) { bool bOk = true; for (int32 dy = -1; dy <= 1 && bOk; dy++) for (int32 dx = -1; dx <= 1 && bOk; dx++) bOk = Lib(x + dx, y + dy); if (bOk) { LX = x; LY = y; } }
	  if (LX >= 0) { const FVector Lc = AW(LX, LY, 0); const FLinearColor Acqua = N == 2 ? FLinearColor(0.12f, 0.3f, 0.45f) : N == 3 ? FLinearColor(0.05f, 0.08f, 0.12f) : N == 4 ? FLinearColor(0.08f, 0.05f, 0.12f) : FLinearColor(0.07f, 0.16f, 0.22f);
		Add(Prop(CylMesh, Lc + FVector(0, 0, -8), FVector(5.2f, 5.2f, 0.06f), FLinearColor(0.25f, 0.22f, 0.18f), false));   // riva
		Add(Prop(CylMesh, Lc + FVector(0, 0, -4), FVector(4.6f, 4.6f, 0.06f), Acqua, false));                               // acqua
		Add(Prop(CubeMesh, Lc + FVector(0, -260, 10), FVector(0.9f, 2.6f, 0.15f), FLinearColor(0.35f, 0.24f, 0.14f)));      // pontile
		Luce(Lc + FVector(0, 0, 320), 3500, FLinearColor(0.5f, 0.75f, 1.f), 1400);
		Punto(Lc - GOA + FVector(0, -380, 40), TEXT("luogo:pesca_av"), TEXT("Laghetto dell'avamposto — pesca (pesci rari)"), FVector(0.4f, 0.4f, 0.8f), FLinearColor(0.4f, 0.3f, 0.2f)); } }
	if (P->SetActorLocation(Arrivo))
	{
		if (TracciaDa == CurrentFloor) GolaTraccia(FString::Printf(TEXT("uscita_giocata %d"), CurrentFloor));
		GolaTraccia(FString::Printf(TEXT("avamposto %d"), CurrentFloor));
		if (N == 4) GolaNerysCampo(this);
		if (N == 4) GolaBakunawa::Campo(this);
	}
	TracciaDa = 0;
	ShowArea(A.Nome, A.Sotto); Msg(A.Ciao); GolaSfx2D(this, TEXT("Porta"), 0.8f, 0.7f);
	GolaDubbioPiano(this);
	SaveGame(TEXT("avamposto"));
}

FString AGolaGameMode::AvampostoVoce(int32 k) const { const int32 N = FMath::Clamp(AvampostoN, 1, 4); return GAv[N - 1].Voci[FMath::Clamp(k, 0, 3)]; }

void AGolaGameMode::AvampostoRipara(AGolaCharacter* P) {
	if (!P) return; int32 Costo = 0; for (const FGolaArma& A : P->Armi) Costo += FMath::CeilToInt((A.WHPMax - A.WHP) * 2.f);
	if (Costo <= 0) { Msg(TEXT("Fabbro: «Sono già a posto. Torna quando le hai rovinate.»")); return; }
	if (P->Monete < Costo) { Msg(FString::Printf(TEXT("Fabbro: «%d monete per sistemarle tutte. Ne hai %d.»"), Costo, P->Monete)); return; }
	P->Monete -= Costo; for (FGolaArma& A : P->Armi) FGolaGear::Ripara(A, 1.f); P->WeaponWHP = 100.f; GolaSfx2D(this, TEXT("Colpo_Metallo"), 0.8f, 0.9f);
	Msg(FString::Printf(TEXT("Fabbro: «Fatto. %d monete.» Tutte le armi sono come nuove."), Costo));
}
