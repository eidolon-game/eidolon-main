// (22 nov) IL DUNGEON A SEZIONI — Brendon (21 nov): "tante sezioni diverse disegnate prima e incollate tra loro, compatibili o con intermezzi naturali".
// Progetto in Docs\DUNGEON_SEZIONI.md, sezioni in Content_Raw\Dati\sezioni_<bioma>.txt.
// Il piano diventa una griglia 5x5 (senza gli angoli: 21 posti) di sezioni da 20x20 caselle disegnate a mano:
//  - in alto al centro l'accampamento, in basso al centro l'uscita, due affacci, il resto aree; ogni sezione in una delle 8 varianti (rotazione x specchio);
//  - le porte stanno in posizioni fisse sui bordi (caselle 8-11): si sceglie la variante con più porte che combaciano con i vicini;
//  - dove due vicini non si parlano e servono per raggiungere tutto, si apre una strettoia nella fascia di roccia del bordo (l'intermezzo più semplice);
//  - restituisce mappa, aree e stanze nello stesso formato del generatore di prima (Rooms[0] = accampamento, ultima = uscita), più gli arredi.
// -nosezioni = generatore di prima.
#include "CoreMinimal.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "HAL/IConsoleManager.h"
#include "GolaPianiAutore.h"

void GolaStanzeArredoAggiungi(FIntPoint T, TCHAR C);   // GolaStanze.cpp

namespace {
constexpr int32 GszL = 20;
TMap<TCHAR, TArray<FVector2D>> GszPunti;   // caselle speciali dell ultimo piano a sezioni, in coordinate del mondo (x,y)
struct FGszSez { FString Nome, Ruolo; TArray<FString> R; bool bMano = false; };   /* bMano: disegnata a mano (sezioni_ e mano_), non dal generatore del catalogo */
TMap<int32, TArray<FGszSez>> GszPerBlocco; TSet<int32> GszLetti;
const TCHAR* GszFile(int32 Blocco) { return Blocco == 0 ? TEXT("sezioni_cripte.txt") : Blocco == 1 ? TEXT("sezioni_bosco.txt") : Blocco == 2 ? TEXT("sezioni_lago.txt") : Blocco == 3 ? TEXT("sezioni_caldera.txt") : Blocco == 4 ? TEXT("sezioni_mare.txt") : Blocco == 5 ? TEXT("sezioni_pietra.txt") : Blocco == 6 ? TEXT("sezioni_sole.txt") : Blocco == 7 ? TEXT("sezioni_tempo.txt") : Blocco == 8 ? TEXT("sezioni_ventre.txt") : Blocco == 9 ? TEXT("sezioni_bocca.txt") : nullptr; }   /* il lago (21-30) e pronto ma non ancora attivo in GolaGameMode */
void GszLeggi(int32 Blocco)
{
	if (GszLetti.Contains(Blocco)) return; GszLetti.Add(Blocco);
	const TCHAR* Fn = GszFile(Blocco); if (!Fn) return;
	TArray<FString> L; if (!FFileHelper::LoadFileToStringArray(L, *(FPaths::ProjectDir() / TEXT("Content_Raw/Dati") / Fn))) { UE_LOG(LogTemp, Warning, TEXT("[SEZIONI] manca %s"), Fn); return; }
	{ TArray<FString> L3; if (FFileHelper::LoadFileToStringArray(L3, *(FPaths::ProjectDir() / TEXT("Content_Raw/Dati") / FString(Fn).Replace(TEXT("sezioni_"), TEXT("mano_"))))) { L.Add(TEXT("")); L.Append(L3); } }   /* (26 nov) le stanze disegnate a mano del 25 nov (mano_cripte.txt): il gioco non le leggeva */
	const int32 GszInizioCatalogo = L.Num();
	{ TArray<FString> L2; if (FFileHelper::LoadFileToStringArray(L2, *(FPaths::ProjectDir() / TEXT("Content_Raw/Dati") / FString(Fn).Replace(TEXT("sezioni_"), TEXT("catalogo_"))))) { L.Add(TEXT("")); L.Append(L2); } }   /* (25 nov) il catalogo delle stanze pronte (Tools/genera_sezioni.pl) */
	TArray<FGszSez>& Out = GszPerBlocco.FindOrAdd(Blocco); FGszSez Cur; bool bIn = false;
	auto Chiudi = [&]() { if (bIn && Cur.R.Num() >= GszL - 2) { while (Cur.R.Num() < GszL) Cur.R.Add(FString::ChrN(GszL, TEXT('#'))); for (FString& X : Cur.R) { while (X.Len() < GszL) X += TEXT("#"); X = X.Left(GszL); } Out.Add(Cur); } Cur = FGszSez(); bIn = false; };
	for (int32 GszI = 0; GszI < L.Num(); GszI++) { FString Ln = L[GszI]; Ln.ReplaceInline(TEXT("\r"), TEXT(""));
		if (Ln.StartsWith(TEXT("@"))) { Chiudi(); if (!Ln.StartsWith(TEXT("@sezione"))) continue;   // gli intermezzi si usano a parte
			TArray<FString> P; Ln.Mid(9).ParseIntoArray(P, TEXT("|")); if (P.Num() < 2) continue; Cur.Nome = P[0].TrimStartAndEnd(); Cur.Ruolo = P[1].TrimStartAndEnd(); Cur.bMano = GszI < GszInizioCatalogo; bIn = true; continue; }
		if (!bIn) continue;
		if (Ln.TrimStartAndEnd().IsEmpty()) { if (Cur.R.Num() >= GszL - 2) Chiudi(); continue; }
		if (Cur.R.Num() < GszL && Ln.Len() >= GszL - 1 && !Ln.Contains(TEXT(" "))) Cur.R.Add(Ln.Left(GszL)); }
	Chiudi();
	{ int32 GszNm = 0; for (const FGszSez& GszS : Out) GszNm += GszS.bMano ? 1 : 0; UE_LOG(LogTemp, Log, TEXT("[SEZIONI] blocco %d: %d sezioni (%d a mano)"), Blocco, Out.Num(), GszNm); }
}
// variante: rotazione (0-3, oraria) e specchio orizzontale
TCHAR GszCella(const FGszSez& S, int32 Rot, bool bSpec, int32 x, int32 y)
{
	int32 sx, sy; switch (Rot) { case 0: sx = x; sy = y; break; case 1: sx = y; sy = GszL - 1 - x; break; case 2: sx = GszL - 1 - x; sy = GszL - 1 - y; break; default: sx = GszL - 1 - y; sy = x; break; }
	if (bSpec) sx = GszL - 1 - sx;
	return S.R[sy][sx];
}
bool GszPieno(TCHAR C) { return C == TEXT('#') || C == TEXT('o') || C == TEXT('V') || C == TEXT('l') || C == TEXT('N') || C == TEXT('O') || C == TEXT('Z') || C == TEXT('u') || C == TEXT('X') || C == TEXT('Q') || C == TEXT('I') || C == TEXT('W') || C == TEXT(' '); }   /* lava, relitti e ossa di leviatano: ostacoli *   /* la colonna di sale C e un oggetto (GolaSezioniPunti), non un blocco di muri */
// porte della variante, dai bordi: 0 N (y=0), 1 E (x=19), 2 S (y=19), 3 O (x=0)
uint8 GszPorte(const FGszSez& S, int32 Rot, bool bSpec)
{
	uint8 M = 0;
	for (int32 k = 8; k <= 11; k++) {
		if (!GszPieno(GszCella(S, Rot, bSpec, k, 0))) M |= 1; if (!GszPieno(GszCella(S, Rot, bSpec, GszL - 1, k))) M |= 2;
		if (!GszPieno(GszCella(S, Rot, bSpec, k, GszL - 1))) M |= 4; if (!GszPieno(GszCella(S, Rot, bSpec, 0, k))) M |= 8; }
	return M;
}
}

#include "GolaPianiAutore.inl"   /* (17 dic) piani 1-21 di Simone */

bool GolaSezioniPiano(TArray<uint8>& Map, TArray<uint8>& ZoneMap, TArray<FIntRect>& Rooms, TArray<FIntRect>& ZoneRects, int32 MapN, int32 F)
{
	GszPunti.Reset();
	const int32 Blocco = FMath::Clamp((F - 1) / 10, 0, 9); GszLeggi(Blocco);
	const TArray<FGszSez>* Tutte = GszPerBlocco.Find(Blocco); if (!Tutte || Tutte->Num() < 4) return false;
	TArray<int32> Acc, Are, Aff, Usc; for (int32 i = 0; i < Tutte->Num(); i++) { const FString& Ru = (*Tutte)[i].Ruolo; (Ru == TEXT("accampamento") ? Acc : Ru == TEXT("uscita") ? Usc : Ru == TEXT("affaccio") ? Aff : Are).Add(i); }
	if (!Acc.Num() || !Usc.Num() || !Are.Num()) return false;
	if (GszPosaAutore(*Tutte, Acc, Usc, Map, ZoneMap, Rooms, ZoneRects, MapN, F)) return true;   /* Solo con gola.PianiAutore 1 per confronto. */
	const int32 G = 5; const FIntPoint O(MapN / 2 - G * GszL / 2, MapN / 2 - G * GszL / 2);
	auto ValidoBase = [&](int32 gx, int32 gy) { return gx >= 0 && gy >= 0 && gx < G && gy < G && !((gx == 0 || gx == G - 1) && (gy == 0 || gy == G - 1)); };
	/* (24 nov) Brendon: "per un piano ne servono ad esempio 5, sembrano random ma sono combinazioni delle 100". Si accendono solo gola.SezioniPiano posti (7 =
	   accampamento, cinque aree, uscita): una via a caso dall alto al basso piu qualche ramo. Il resto del cerchio e roccia piena. Prima erano 21. */
	static IConsoleVariable* GszCv = IConsoleManager::Get().RegisterConsoleVariable(TEXT("gola.SezioniPiano"), 7, TEXT("Quante sezioni pronte compongono un piano (5-21)"), ECVF_Default);
	TSet<FIntPoint> Attivi; { const int32 Nvol = FMath::Clamp(GszCv->GetInt(), 5, 21); FIntPoint C(2, 0); Attivi.Add(C);
		for (int32 n = 0; n < 200 && C != FIntPoint(2, G - 1); n++) { FIntPoint N = C; const int32 R = FMath::RandRange(0, 9);
			if (R < 3 && C.Y > 0 && C.Y < G - 1) N.X += FMath::RandBool() ? 1 : -1; else N.Y += 1;
			if (N.Y == G - 1 && N.X != 2) N = FIntPoint(C.X + (C.X < 2 ? 1 : -1), C.Y);   /* l uscita e sempre in basso al centro */
			if (!ValidoBase(N.X, N.Y)) continue; if (!Attivi.Contains(N) && Attivi.Num() + (G - 1 - N.Y) + FMath::Abs(2 - N.X) > Nvol) N = FIntPoint(C.X + FMath::Sign(2 - C.X) * (C.X != 2 ? 1 : 0), C.X != 2 ? C.Y : C.Y + 1);
			if (!ValidoBase(N.X, N.Y)) continue; C = N; Attivi.Add(C); }
		for (int32 n = 0; n < 400 && Attivi.Num() < Nvol; n++) { const TArray<FIntPoint> Ar = Attivi.Array(); const FIntPoint A = Ar[FMath::RandRange(0, Ar.Num() - 1)]; static const FIntPoint Dq[4] = { {0,-1},{1,0},{0,1},{-1,0} }; const FIntPoint N = A + Dq[FMath::RandRange(0, 3)];
			if (ValidoBase(N.X, N.Y) && A.Y != G - 1) Attivi.Add(N); } }
	auto Valido = [&](int32 gx, int32 gy) { return ValidoBase(gx, gy) && Attivi.Contains(FIntPoint(gx, gy)); };

	// ruoli dei posti
	TMap<FIntPoint, int32> Ruolo;   // 0 area, 1 accampamento, 2 uscita, 3 affaccio
	const FIntPoint Start(2, 0), Fine(2, G - 1); Ruolo.Add(Start, 1); Ruolo.Add(Fine, 2);
	TArray<FIntPoint> Liberi; for (int32 y = 0; y < G; y++) for (int32 x = 0; x < G; x++) if (Valido(x, y) && !Ruolo.Contains(FIntPoint(x, y))) Liberi.Add(FIntPoint(x, y));
	for (int32 a = 0; a < 1 && Aff.Num() && Liberi.Num(); a++) { const int32 k = FMath::RandRange(0, Liberi.Num() - 1); Ruolo.Add(Liberi[k], 3); Liberi.RemoveAt(k); }
	for (const FIntPoint& Q : Liberi) Ruolo.Add(Q, 0);
	// ordine di posa: dall'accampamento a onde
	TArray<FIntPoint> Ordine; Ordine.Add(Start); for (int32 i = 0; i < Ordine.Num(); i++) { static const FIntPoint Dd[4] = { {0,-1},{1,0},{0,1},{-1,0} };
		for (const FIntPoint& D : Dd) { const FIntPoint N = Ordine[i] + D; if (Valido(N.X, N.Y) && !Ordine.Contains(N)) Ordine.Add(N); } }
	if (!Ordine.Contains(Fine)) return false;   /* Nessuna scrittura parziale se il percorso non arriva in fondo. */
	struct FPosto { int32 S = -1, Rot = 0; bool bSpec = false; uint8 Porte = 0; };
	TMap<FIntPoint, FPosto> Posti; TMap<int32, int32> Usate;
	static const FIntPoint DirV[4] = { {0,-1},{1,0},{0,1},{-1,0} };
	/* (22 nov) le sezioni non stanno piu bordo a bordo: passo di 23 caselle e sfalsamento a caso (0-3), cosi tra una sezione e l altra resta una fascia di roccia
	   di spessore diverso, attraversata da passaggi scavati da porta a porta: la griglia non si legge piu come una scacchiera */
	const int32 Passo = 23; const FIntPoint O2(MapN / 2 - G * Passo / 2, MapN / 2 - G * Passo / 2); TMap<FIntPoint, FIntPoint> Orig; (void)O;
	for (const FIntPoint& Q : Ordine) Orig.Add(Q, O2 + Q * Passo + FIntPoint(FMath::RandRange(0, Passo - GszL), FMath::RandRange(0, Passo - GszL)));
	for (const FIntPoint& Q : Ordine) {
		const int32 Ru = Ruolo[Q]; const TArray<int32>& Pool = Ru == 1 ? Acc : Ru == 2 ? Usc : Ru == 3 ? (Aff.Num() ? Aff : Are) : Are;
		FPosto Best; int32 BestP = -1000;
		for (int32 t = 0; t < 40; t++) {
			FPosto C; C.S = Pool[FMath::RandRange(0, Pool.Num() - 1)]; C.Rot = FMath::RandRange(0, 3); C.bSpec = FMath::RandBool(); C.Porte = GszPorte((*Tutte)[C.S], C.Rot, C.bSpec);
			int32 Punti = -3 * Usate.FindRef(C.S) + FMath::RandRange(0, 1) + ((*Tutte)[C.S].bMano ? 2 : 0);   /* (26 nov) le stanze disegnate a mano passano davanti a quelle del generatore */
			for (int32 d = 0; d < 4; d++) { const FIntPoint N = Q + DirV[d]; const bool bMia = (C.Porte >> d) & 1;
				if (!Valido(N.X, N.Y)) { if (bMia) Punti -= 1; continue; }   // porta verso la roccia esterna: un vicolo, meglio di no
				if (const FPosto* P = Posti.Find(N)) { const bool bSua = (P->Porte >> ((d + 2) % 4)) & 1; Punti += (bMia && bSua) ? 4 : (bMia != bSua ? -2 : 0); }
				else if (bMia) Punti += 1; }
			if (Punti > BestP) { BestP = Punti; Best = C; } }
		Posti.Add(Q, Best); Usate.FindOrAdd(Best.S)++; }
	// scrittura della mappa
	auto Ix = [&](int32 x, int32 y) { return y * MapN + x; };
	TArray<FIntPoint> Seq;   // ordine delle stanze: accampamento, poi aree, uscita per ultima
	Seq.Add(Start); for (const FIntPoint& Q : Ordine) if (Q != Start && Q != Fine) Seq.Add(Q); Seq.Add(Fine);
	for (int32 z = 0; z < Seq.Num(); z++) { const FIntPoint Q = Seq[z]; const FPosto& P = Posti[Q]; const FGszSez& S = (*Tutte)[P.S]; const FIntPoint B = Orig[Q];
		for (int32 y = 0; y < GszL; y++) for (int32 x = 0; x < GszL; x++) { const int32 gx = B.X + x, gy = B.Y + y; if (gx < 1 || gy < 1 || gx >= MapN - 1 || gy >= MapN - 1) continue;
			const TCHAR Ch = GszCella(S, P.Rot, P.bSpec, x, y); if (Ch == TEXT('l')) GszPunti.FindOrAdd(Ch).Add(FVector2D((gx - MapN / 2) * 260.f, (gy - MapN / 2) * 260.f)); if (GszPieno(Ch)) continue;
			Map[Ix(gx, gy)] = 1; ZoneMap[Ix(gx, gy)] = (uint8)(z + 1);
			if (Ch == TEXT('T') || Ch == TEXT('B') || Ch == TEXT('L') || Ch == TEXT('A') || Ch == TEXT('S')) GolaStanzeArredoAggiungi(FIntPoint(gx, gy), Ch);
			// A e L servono alle foto. Le radici rispettano anche casse, tombe, statue, ponti, branchi e portatori.
			if (FCString::Strchr(TEXT("~*CRYrfwgnPHbqciGFJxkavsALTBS=KM"), Ch)) GszPunti.FindOrAdd(Ch).Add(FVector2D((gx - MapN / 2) * 260.f, (gy - MapN / 2) * 260.f)); }
		const FIntRect R(B, B + FIntPoint(GszL, GszL)); Rooms.Add(R); ZoneRects.Add(R); }
	// collegamenti: chi non e raggiungibile dall'accampamento viene unito al vicino gia raggiunto con una strettoia attraverso i bordi
	TSet<FIntPoint> Visti; TArray<FIntPoint> Coda; Coda.Add(Start); Visti.Add(Start);
	auto Aperto = [&](const FIntPoint& A, int32 d) { const FIntPoint N = A + DirV[d]; const FPosto* Pa = Posti.Find(A); const FPosto* Pn = Posti.Find(N); return Pa && Pn && ((Pa->Porte >> d) & 1) && ((Pn->Porte >> ((d + 2) % 4)) & 1); };
	auto Porta = [&](const FIntPoint& Q, int32 d) -> FIntPoint { const FIntPoint Bo = Orig[Q]; switch (d) { case 0: return Bo + FIntPoint(9, 0); case 1: return Bo + FIntPoint(GszL - 1, 9); case 2: return Bo + FIntPoint(9, GszL - 1); default: return Bo + FIntPoint(0, 9); } };
	auto Pen = [&](const FIntPoint& C) { for (int32 a = 0; a < 2; a++) for (int32 b = 0; b < 2; b++) { const int32 x = C.X + a, y = C.Y + b; if (x > 0 && y > 0 && x < MapN - 1 && y < MapN - 1) Map[Ix(x, y)] = 1; } };
	auto Dentro = [&](const FIntPoint& Q, int32 d) { FIntPoint C = Porta(Q, d); for (int32 s = 0; s < GszL / 2; s++) { if (s > 1 && ZoneMap[Ix(C.X, C.Y)] != 0) break; Pen(C); C -= DirV[d]; } };   // ZoneMap distingue il pavimento della stanza dal passaggio appena scavato
	auto Scava = [&](const FIntPoint& A, int32 d) {   // un passaggio largo 2 da porta a porta, attraverso la fascia di roccia tra le due sezioni
		const FIntPoint N = A + DirV[d]; Dentro(A, d); Dentro(N, (d + 2) % 4); FIntPoint C = Porta(A, d); const FIntPoint Pb = Porta(N, (d + 2) % 4);
		for (int32 n = 0; n < 200 && C != Pb; n++) { const bool bAsseX = (d == 1 || d == 3);
			if (bAsseX) { if (C.X != Pb.X) C.X += Pb.X > C.X ? 1 : -1; else C.Y += Pb.Y > C.Y ? 1 : -1; } else { if (C.Y != Pb.Y) C.Y += Pb.Y > C.Y ? 1 : -1; else C.X += Pb.X > C.X ? 1 : -1; }
			Pen(C); } };
	for (const FIntPoint& A : Ordine) for (int32 d = 1; d <= 2; d++) if (Aperto(A, d)) Scava(A, d);   // le porte che combaciano: il passaggio nella fascia di roccia
	int32 Scavati = 0;
	for (int32 giro = 0; giro < 40; giro++) {
		while (Coda.Num()) { const FIntPoint A = Coda.Pop(); for (int32 d = 0; d < 4; d++) { const FIntPoint N = A + DirV[d]; if (Valido(N.X, N.Y) && !Visti.Contains(N) && Aperto(A, d)) { Visti.Add(N); Coda.Add(N); } } }
		bool bFatto = false;
		for (const FIntPoint& A : Ordine) { if (!Visti.Contains(A)) continue; for (int32 d = 0; d < 4 && !bFatto; d++) { const FIntPoint N = A + DirV[d]; if (!Valido(N.X, N.Y) || Visti.Contains(N)) continue;
			Scava(A, d); Posti[A].Porte |= (1 << d); Posti[N].Porte |= (1 << ((d + 2) % 4)); Visti.Add(N); Coda.Add(N); Scavati++; bFatto = true; } if (bFatto) break; }
		if (!bFatto) break; }
	// anelli: qualche strettoia in piu tra vicini gia raggiungibili ma non collegati, per non avere un percorso unico
	for (int32 k = 0; k < 2; k++) { const FIntPoint A = Ordine[FMath::RandRange(0, Ordine.Num() - 1)]; const int32 d = FMath::RandRange(0, 3); const FIntPoint N = A + DirV[d];
		if (Valido(N.X, N.Y) && !Aperto(A, d)) { Scava(A, d); Posti[A].Porte |= (1 << d); Posti[N].Porte |= (1 << ((d + 2) % 4)); Scavati++; } }
	FString Nomi; for (const FIntPoint& Q : Seq) Nomi += FString::Printf(TEXT("%s (%d,%d) / "), *(*Tutte)[Posti[Q].S].Nome, Orig[Q].X, Orig[Q].Y);
	UE_LOG(LogTemp, Log, TEXT("[SEZIONI] piano %d: %d sezioni, %d strettoie scavate: %s"), F, Seq.Num(), Scavati, *Nomi);
	return true;
}

// le caselle speciali dell'ultimo piano a sezioni (salamoia ~, alberi di sale *, colonna di sale C, raccolta R), in coordinate del mondo
const TArray<FVector2D>* GolaSezioniPunti(TCHAR C) { return GszPunti.Find(C); }
void GolaSezioniAzzera() { GszPunti.Reset(); }
// gruppi di caselle vicine (entro Dist): centro e raggio di ognuno
void GolaSezioniGruppi(TCHAR C, float Dist, TArray<FVector2D>& Centri, TArray<float>& Raggi)
{
	Centri.Reset(); Raggi.Reset(); const TArray<FVector2D>* P = GszPunti.Find(C); if (!P) return;
	TArray<int32> Gr; Gr.Init(-1, P->Num()); int32 Ng = 0;
	for (int32 i = 0; i < P->Num(); i++) { if (Gr[i] >= 0) continue; Gr[i] = Ng; TArray<int32> Coda; Coda.Add(i);
		while (Coda.Num()) { const int32 a = Coda.Pop(); for (int32 j = 0; j < P->Num(); j++) if (Gr[j] < 0 && FVector2D::Distance((*P)[a], (*P)[j]) <= Dist) { Gr[j] = Ng; Coda.Add(j); } } Ng++; }
	for (int32 g = 0; g < Ng; g++) { FVector2D S(0, 0); int32 N = 0; for (int32 i = 0; i < P->Num(); i++) if (Gr[i] == g) { S += (*P)[i]; N++; } S /= FMath::Max(1, N);
		float R = 0.f; for (int32 i = 0; i < P->Num(); i++) if (Gr[i] == g) R = FMath::Max(R, (float)FVector2D::Distance(S, (*P)[i])); Centri.Add(S); Raggi.Add(R + 150.f); }
}

// (22 nov) ARREDI DEL BOSCO ROVESCIATO dalle piante delle sezioni (piani 11-20):
//  f  felci fitte (Poly Haven fern_02, a ciuffi) | r  grovigli di radici che escono dal terreno (root_cluster_01, pine_roots)
//  Y  ALBERI A TESTA IN GIU: l'abete girato, con la chioma a terra e il tronco che sale verso il cielo, le radici aperte in cima (ostacolo)
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
UStaticMesh* GolaMeshPH(const FString& Id);   // GolaAssetReali.cpp
float GolaRilievoQuota(float X, float Y);     // GolaPavimento.cpp
void GolaSezioniArredaBosco(UWorld* W, TArray<AActor*>& FA, int32 F)
{
	if (!W || F < 11 || F > 20 || GszPunti.Num() == 0) return;
	AActor* Host = W->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator); if (!Host) return;
	USceneComponent* Rt = NewObject<USceneComponent>(Host, TEXT("BoscoRoot")); Host->SetRootComponent(Rt); Rt->RegisterComponent(); FA.Add(Host);
	auto Gruppo = [&](UStaticMesh* M, bool bCol, float Cull, int32 MinLod) -> UHierarchicalInstancedStaticMeshComponent* { if (!M) return nullptr;
		UHierarchicalInstancedStaticMeshComponent* G = NewObject<UHierarchicalInstancedStaticMeshComponent>(Host); G->SetStaticMesh(M); G->SetupAttachment(Rt); G->SetMobility(EComponentMobility::Movable);
		G->SetCollisionEnabled(bCol ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision); G->SetCanEverAffectNavigation(bCol); G->SetCullDistances(0, Cull); G->MinLOD = MinLod; G->SetCastShadow(Cull > 8000.f); G->RegisterComponent(); return G; };
	FRandomStream R(F * 3331 + 7); int32 N = 0;
	// felci: 3-5 ciuffi per casella
	if (const TArray<FVector2D>* P = GszPunti.Find(TEXT('f'))) if (UHierarchicalInstancedStaticMeshComponent* G = Gruppo(GolaMeshPH(TEXT("fern_02")), false, 6000.f, 0))
		for (const FVector2D& Q : *P) for (int32 k = 0, Nk = R.RandRange(3, 5); k < Nk; k++) { const float X = Q.X + R.FRandRange(-120.f, 120.f), Y = Q.Y + R.FRandRange(-120.f, 120.f);
			G->AddInstance(FTransform(FRotator(0.f, R.FRandRange(0.f, 360.f), 0.f), FVector(X, Y, GolaRilievoQuota(X, Y) - 4.f), FVector(R.FRandRange(1.1f, 1.9f))), true); N++; }
	// radici: grovigli grandi, inclinati
	if (const TArray<FVector2D>* P = GszPunti.Find(TEXT('r'))) { UHierarchicalInstancedStaticMeshComponent* Ga = Gruppo(GolaMeshPH(TEXT("root_cluster_01")), true, 9000.f, 0); UHierarchicalInstancedStaticMeshComponent* Gb = Gruppo(GolaMeshPH(TEXT("pine_roots")), true, 9000.f, 0);
		for (const FVector2D& Q : *P) { UHierarchicalInstancedStaticMeshComponent* G = (R.FRand() < 0.5f && Gb) ? Gb : Ga; if (!G) continue; const float X = Q.X + R.FRandRange(-60.f, 60.f), Y = Q.Y + R.FRandRange(-60.f, 60.f);
			G->AddInstance(FTransform(FRotator(R.FRandRange(-12.f, 12.f), R.FRandRange(0.f, 360.f), R.FRandRange(-12.f, 12.f)), FVector(X, Y, GolaRilievoQuota(X, Y) - 20.f), FVector(R.FRandRange(1.6f, 2.8f))), true); N++; } }
	// alberi a testa in giu: un albero ogni gruppo di Y (le caselle Y vicine sono lo stesso tronco)
	{ TArray<FVector2D> C; TArray<float> Rg; GolaSezioniGruppi(TEXT('Y'), 300.f, C, Rg);
	  UStaticMesh* Ab = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/LaGola/Natura/SM_Abete_C_LOD.SM_Abete_C_LOD"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	  UHierarchicalInstancedStaticMeshComponent* Ga = Gruppo(Ab, true, 20000.f, 1); if (Ga) Ga->MinLOD = 2;   /* (24 nov) 100 abeti da 505.000 triangoli con le ombre: meta del fotogramma del Bosco */ UHierarchicalInstancedStaticMeshComponent* Gr = Gruppo(GolaMeshPH(TEXT("root_cluster_01")), false, 15000.f, 0);
	  if (Ga) { const FBox Bb = Ab->GetBoundingBox(); const float H = FMath::Max(1.f, (float)Bb.GetSize().Z);
		for (int32 k = 0; k < C.Num(); k++) { const float S = R.FRandRange(900.f, 1300.f) / H; const float Z = GolaRilievoQuota(C[k].X, C[k].Y);
			// girato di 180 gradi: la cima (Bb.Max.Z) va a terra, la base sale a quota H*S
			Ga->AddInstance(FTransform(FRotator(180.f, R.FRandRange(0.f, 360.f), R.FRandRange(-4.f, 4.f)), FVector(C[k].X, C[k].Y, Z + Bb.Max.Z * S - 30.f), FVector(S)), true);
			if (Gr) Gr->AddInstance(FTransform(FRotator(180.f, R.FRandRange(0.f, 360.f), 0.f), FVector(C[k].X, C[k].Y, Z + (Bb.Max.Z - Bb.Min.Z) * S - 10.f), FVector(R.FRandRange(2.5f, 3.5f))), true); N++; } } }
	UE_LOG(LogTemp, Log, TEXT("[SEZIONI] arredi del bosco, piano %d: %d pezzi"), F, N);
}

// (22 nov) ARREDI DEL LAGO DEGLI ANNEGATI dalle piante delle sezioni (piani 21-30). Scritto con la RAM occupata: da compilare e provare.
//  q  canneto (ciuffi d'erba stirati in alto, come i giunchi dello stagno di Soglia) | P  pontile di assi vecchie, una per una, sopra l'acqua
//  H  tetti delle case sommerse (i tetti veri del Medieval Village, inclinati e affondati fino alla gronda) | b  campane sommerse che affiorano
UMaterialInterface* GcmPBR(UObject* Outer, const TCHAR* Id, float Scala, FLinearColor Tinta);   // GolaCittaMateriali.cpp
void GolaSezioniArredaLago(UWorld* W, TArray<AActor*>& FA, int32 F)
{
	if (!W || F < 21 || F > 30 || GszPunti.Num() == 0) return;
	AActor* Host = W->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator); if (!Host) return;
	USceneComponent* Rt = NewObject<USceneComponent>(Host, TEXT("LagoRoot")); Host->SetRootComponent(Rt); Rt->RegisterComponent(); FA.Add(Host);
	auto Gruppo = [&](UStaticMesh* M, UMaterialInterface* Mat, bool bCol, float Cull) -> UHierarchicalInstancedStaticMeshComponent* { if (!M) return nullptr;
		UHierarchicalInstancedStaticMeshComponent* G = NewObject<UHierarchicalInstancedStaticMeshComponent>(Host); G->SetStaticMesh(M); G->SetupAttachment(Rt); G->SetMobility(EComponentMobility::Movable);
		if (Mat) G->SetMaterial(0, Mat); G->SetCollisionEnabled(bCol ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision); G->SetCanEverAffectNavigation(bCol); G->SetCullDistances(0, Cull); G->RegisterComponent(); return G; };
	FRandomStream R(F * 4241 + 11); int32 N = 0;
	// canneto
	if (const TArray<FVector2D>* P = GszPunti.Find(TEXT('q'))) if (UHierarchicalInstancedStaticMeshComponent* G = Gruppo(GolaMeshPH(TEXT("grass_medium_01")), nullptr, false, 6000.f))
		for (const FVector2D& Q : *P) for (int32 k = 0; k < 4; k++) { const float X = Q.X + R.FRandRange(-120.f, 120.f), Y = Q.Y + R.FRandRange(-120.f, 120.f);
			G->AddInstance(FTransform(FRotator(0.f, R.FRandRange(0.f, 360.f), 0.f), FVector(X, Y, GolaRilievoQuota(X, Y) - 6.f), FVector(R.FRandRange(1.f, 1.4f), R.FRandRange(1.f, 1.4f), R.FRandRange(2.2f, 3.2f))), true); N++; }
	// pontile: per ogni casella P, 10 assi trasversali larghe 24 cm a 40 cm sopra il suolo (l'acqua bassa è sotto)
	if (const TArray<FVector2D>* P = GszPunti.Find(TEXT('P'))) {
		UStaticMesh* Cubo = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
		if (UHierarchicalInstancedStaticMeshComponent* G = Gruppo(Cubo, GcmPBR(Host, TEXT("old_planks_02"), 160.f, FLinearColor(0.62f, 0.56f, 0.48f)), true, 9000.f))
			for (const FVector2D& Q : *P) { const float Z = GolaRilievoQuota(Q.X, Q.Y) + 40.f;
				for (int32 k = 0; k < 10; k++) { if (R.FRand() < 0.06f) continue; const float Off = -117.f + k * 26.f;
					G->AddInstance(FTransform(FRotator(R.FRandRange(-1.f, 1.f), R.FRandRange(-1.5f, 1.5f), R.FRandRange(-1.f, 1.f)), FVector(Q.X, Q.Y + Off, Z + R.FRandRange(-2.f, 2.f)), FVector(2.55f, 0.24f, 0.05f)), true); N++; } } }
	// tetti sommersi: un tetto per gruppo di caselle H
	{ TArray<FVector2D> C; TArray<float> Rg; GolaSezioniGruppi(TEXT('H'), 300.f, C, Rg);
	  static const TCHAR* Tetti[] = { TEXT("/Game/Meshes/Houses/Roofs/House02_Roof/SM_House02_Roof.SM_House02_Roof"), TEXT("/Game/Meshes/Houses/Roofs/House04_Roof/SM_House04.SM_House04"), TEXT("/Game/Meshes/Houses/Roofs/House08_Roof/SM_House08_Roof.SM_House08_Roof") };
	  TArray<UHierarchicalInstancedStaticMeshComponent*> Gt; for (const TCHAR* Pt : Tetti) if (UHierarchicalInstancedStaticMeshComponent* G = Gruppo(LoadObject<UStaticMesh>(nullptr, Pt, nullptr, LOAD_NoWarn | LOAD_Quiet), nullptr, true, 15000.f)) Gt.Add(G);
	  if (Gt.Num()) for (int32 k = 0; k < C.Num(); k++) { UHierarchicalInstancedStaticMeshComponent* G = Gt[R.RandRange(0, Gt.Num() - 1)]; const FBox Bb = G->GetStaticMesh()->GetBoundingBox();
		const float S = FMath::Clamp(Rg[k] * 2.2f / FMath::Max(1.f, (float)FMath::Max(Bb.GetSize().X, Bb.GetSize().Y)), 0.4f, 1.2f);
		const float Z = GolaRilievoQuota(C[k].X, C[k].Y) - Bb.GetSize().Z * S * 0.55f;   // affondato oltre la metà: spunta solo il colmo
		G->AddInstance(FTransform(FRotator(R.FRandRange(-9.f, 9.f), R.FRandRange(0.f, 360.f), R.FRandRange(-9.f, 9.f)), FVector(C[k].X, C[k].Y, Z - Bb.Min.Z * S), FVector(S)), true); N++; } }
	// campane sommerse: un paiolo d'ottone rovesciato e inclinato, mezzo affondato
	if (const TArray<FVector2D>* P = GszPunti.Find(TEXT('b'))) if (UHierarchicalInstancedStaticMeshComponent* G = Gruppo(GolaMeshPH(TEXT("brass_pot_01")), nullptr, true, 9000.f))
		for (const FVector2D& Q : *P) G->AddInstance(FTransform(FRotator(180.f + R.FRandRange(-25.f, 25.f), R.FRandRange(0.f, 360.f), R.FRandRange(-20.f, 20.f)), FVector(Q.X, Q.Y, GolaRilievoQuota(Q.X, Q.Y) + 20.f), FVector(2.4f)), true), N++;
	UE_LOG(LogTemp, Log, TEXT("[SEZIONI] arredi del lago, piano %d: %d pezzi"), F, N);
}

// (22 nov) ARREDI DELLA CALDERA BIANCA (piani 31-40). Scritto con la RAM occupata: da compilare e provare.
//  l  lava (le caselle restano piene di roccia: per ogni gruppo una luce arancio bassa che pulsa dal basso, come lava dietro le rocce)
//  c  crosta (lastre di basalto scuro spezzate, con il bagliore che filtra dalle fessure) | i  ghiaccio (lastre lisce azzurre, leggermente rialzate)
//  G/F geyser e fumarole (un anello di massi chiari attorno allo sfiato) | J  ossa di gigante (archi di tronchi morti sbiancati: una cassa toracica)
#include "Components/PointLightComponent.h"
void GolaSezioniArredaCaldera(UWorld* W, TArray<AActor*>& FA, int32 F)
{
	if (!W || F < 31 || F > 40 || GszPunti.Num() == 0) return;
	AActor* Host = W->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator); if (!Host) return;
	USceneComponent* Rt = NewObject<USceneComponent>(Host, TEXT("CalderaRoot")); Host->SetRootComponent(Rt); Rt->RegisterComponent(); FA.Add(Host);
	auto Gruppo = [&](UStaticMesh* M, UMaterialInterface* Mat, bool bCol, float Cull) -> UHierarchicalInstancedStaticMeshComponent* { if (!M) return nullptr;
		UHierarchicalInstancedStaticMeshComponent* G = NewObject<UHierarchicalInstancedStaticMeshComponent>(Host); G->SetStaticMesh(M); G->SetupAttachment(Rt); G->SetMobility(EComponentMobility::Movable);
		if (Mat) for (int32 s = 0; s < M->GetStaticMaterials().Num(); s++) G->SetMaterial(s, Mat);
		G->SetCollisionEnabled(bCol ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision); G->SetCanEverAffectNavigation(bCol); G->SetCullDistances(0, Cull); G->RegisterComponent(); return G; };
	FRandomStream R(F * 7717 + 3); int32 N = 0;
	UStaticMesh* Cubo = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
	// lava: luci basse arancio, al massimo 6 per piano (le ombre le gestisce il gestore delle luci puntiformi)
	{ TArray<FVector2D> C; TArray<float> Rg; GolaSezioniGruppi(TEXT('l'), 300.f, C, Rg); int32 Nl = 0;
	  for (int32 k = 0; k < C.Num() && Nl < 6; k++) { if (Rg[k] < 200.f) continue;
		UPointLightComponent* L = NewObject<UPointLightComponent>(Host); L->SetupAttachment(Rt); L->SetMobility(EComponentMobility::Movable);
		L->SetWorldLocation(FVector(C[k].X, C[k].Y, GolaRilievoQuota(C[k].X, C[k].Y) + 60.f)); L->SetLightColor(FLinearColor(1.f, 0.32f, 0.06f));
		L->SetIntensity(9000.f); L->SetAttenuationRadius(FMath::Clamp(Rg[k] * 2.f + 900.f, 900.f, 2400.f)); L->SetCastShadows(false); L->RegisterComponent(); Nl++; N++; } }
	// crosta: lastre di basalto inclinate, con fessure larghe 6-14 cm fra l'una e l'altra
	/* (23 nov) crosta: lastre irregolari (girate a caso, misure diverse) di roccia scura; sotto, il bagliore della lava che filtra */
	UMaterialInterface* Bagliore = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/VFX/M_VFX_Additivo.M_VFX_Additivo"));
	UMaterialInstanceDynamic* MLava = Bagliore ? UMaterialInstanceDynamic::Create(Bagliore, Host) : nullptr; if (MLava) { MLava->SetVectorParameterValue(TEXT("Colore"), FLinearColor(0.85f, 0.16f, 0.02f)); MLava->SetScalarParameterValue(TEXT("Forza"), 0.55f); }
	MLava = nullptr;   /* (23 nov) le chiazze additive sembravano schegge arancioni: la lava ora e un disco in GolaAcqua.cpp */
	if (UHierarchicalInstancedStaticMeshComponent* Gl = MLava ? Gruppo(Cubo, MLava, false, 12000.f) : nullptr) { Gl->SetCastShadow(false);
		if (const TArray<FVector2D>* P = GszPunti.Find(TEXT('l'))) for (const FVector2D& Q : *P) for (int32 k = 0, Nk = R.RandRange(2, 4); k < Nk; k++)   /* chiazze di lava girate a caso: tra l una e l altra resta il buio della roccia */
			Gl->AddInstance(FTransform(FRotator(0.f, R.FRandRange(0.f, 360.f), 0.f), FVector(Q.X + R.FRandRange(-70.f, 70.f), Q.Y + R.FRandRange(-70.f, 70.f), GolaRilievoQuota(Q.X, Q.Y) - 15.f + k), FVector(R.FRandRange(0.8f, 1.6f), R.FRandRange(0.5f, 1.2f), 0.02f)), true); }
	if (const TArray<FVector2D>* P = GszPunti.Find(TEXT('c'))) if (UHierarchicalInstancedStaticMeshComponent* G = Gruppo(Cubo, GcmPBR(Host, TEXT("dry_ground_rocks"), 160.f, FLinearColor(0.26f, 0.24f, 0.23f)), false, 9000.f))
		for (const FVector2D& Q : *P) for (int32 k = 0, Nk = R.RandRange(3, 5); k < Nk; k++) { const float X = Q.X + R.FRandRange(-80.f, 80.f), Y = Q.Y + R.FRandRange(-80.f, 80.f);
			G->AddInstance(FTransform(FRotator(R.FRandRange(-4.f, 4.f), R.FRandRange(0.f, 360.f), R.FRandRange(-4.f, 4.f)), FVector(X, Y, GolaRilievoQuota(X, Y) + 2.f), FVector(R.FRandRange(0.7f, 1.3f), R.FRandRange(0.5f, 1.1f), R.FRandRange(0.05f, 0.12f))), true); N++; }
	// ghiaccio: lastre azzurre sottili
	if (const TArray<FVector2D>* P = GszPunti.Find(TEXT('i'))) if (UHierarchicalInstancedStaticMeshComponent* G = Gruppo(Cubo, GcmPBR(Host, TEXT("slate_floor_02"), 300.f, FLinearColor(1.15f, 1.30f, 1.45f)), false, 9000.f))
		for (const FVector2D& Q : *P) { G->AddInstance(FTransform(FRotator(R.FRandRange(-1.5f, 1.5f), R.FRandRange(0.f, 90.f), R.FRandRange(-1.5f, 1.5f)), FVector(Q.X, Q.Y, GolaRilievoQuota(Q.X, Q.Y) + 2.f), FVector(2.5f, 2.5f, 0.04f)), true); N++; }
	// geyser e fumarole: anello di 6 sassi chiari attorno allo sfiato
	if (UHierarchicalInstancedStaticMeshComponent* G = Gruppo(GolaMeshPH(TEXT("namaqualand_boulder_03")), GcmPBR(Host, TEXT("dry_ground_rocks"), 160.f, FLinearColor(0.78f, 0.76f, 0.72f)), true, 9000.f))
		for (const TCHAR Sym : { TEXT('G'), TEXT('F') }) if (const TArray<FVector2D>* P = GszPunti.Find(Sym))
			for (const FVector2D& Q : *P) for (int32 k = 0; k < 6; k++) { const float A = k * 60.f + R.FRandRange(-12.f, 12.f), Rr = R.FRandRange(70.f, 95.f);
				const float X = Q.X + Rr * FMath::Cos(FMath::DegreesToRadians(A)), Y = Q.Y + Rr * FMath::Sin(FMath::DegreesToRadians(A));
				G->AddInstance(FTransform(FRotator(R.FRandRange(-20.f, 20.f), R.FRandRange(0.f, 360.f), R.FRandRange(-20.f, 20.f)), FVector(X, Y, GolaRilievoQuota(X, Y) - 8.f), FVector(R.FRandRange(0.35f, 0.6f))), true); N++; }
	// ossa di gigante: per ogni gruppo J, 5 coppie di costole (tronchi morti sbiancati, piegati verso il centro) lungo l'asse più lungo
	{ TArray<FVector2D> C; TArray<float> Rg; GolaSezioniGruppi(TEXT('J'), 300.f, C, Rg);
	  if (UHierarchicalInstancedStaticMeshComponent* G = Gruppo(GolaMeshPH(TEXT("dead_tree_trunk_02")), GcmPBR(Host, TEXT("white_rough_plaster"), 140.f, FLinearColor(0.86f, 0.83f, 0.74f)), true, 15000.f)) {
		const FBox Bb = G->GetStaticMesh()->GetBoundingBox(); const float H = FMath::Max(1.f, (float)Bb.GetSize().GetMax());
		for (int32 k = 0; k < C.Num(); k++) { const float Yaw = R.FRandRange(0.f, 180.f); const FVector Ax = FRotator(0.f, Yaw, 0.f).Vector(), Lat = FRotator(0.f, Yaw + 90.f, 0.f).Vector();
			for (int32 j = 0; j < 5; j++) { const float Off = (j - 2) * FMath::Max(90.f, Rg[k] * 0.45f), Lun = (520.f - FMath::Abs(j - 2) * 90.f) / H;
				for (int32 s = -1; s <= 1; s += 2) { const FVector2D Pb(C[k].X + Ax.X * Off + Lat.X * s * 170.f, C[k].Y + Ax.Y * Off + Lat.Y * s * 170.f);
					G->AddInstance(FTransform(FRotator(s * 28.f, Yaw + 90.f * s, R.FRandRange(-6.f, 6.f)), FVector(Pb.X, Pb.Y, GolaRilievoQuota(Pb.X, Pb.Y) - 30.f), FVector(Lun)), true); N++; } } } } }
	UE_LOG(LogTemp, Log, TEXT("[SEZIONI] arredi della caldera, piano %d: %d pezzi"), F, N);
}

// (22 nov) ARREDI DEL MARE SEPOLTO (piani 41-50). Scritto con la RAM occupata: da compilare e provare.
//  x  corallo fossile (grappoli di sassi chiari e spigolosi, bassi) | k  conchiglia gigante (masso liscio color madreperla, mezzo sepolto, con un riflesso)
//  a  alghe (ciuffi alti verde scuro, piegati come se ci fosse ancora corrente)
void GolaSezioniArredaMare(UWorld* W, TArray<AActor*>& FA, int32 F)
{
	if (!W || F < 41 || F > 50 || GszPunti.Num() == 0) return;
	AActor* Host = W->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator); if (!Host) return;
	USceneComponent* Rt = NewObject<USceneComponent>(Host, TEXT("MareRoot")); Host->SetRootComponent(Rt); Rt->RegisterComponent(); FA.Add(Host);
	auto Gruppo = [&](UStaticMesh* M, UMaterialInterface* Mat, bool bCol, float Cull) -> UHierarchicalInstancedStaticMeshComponent* { if (!M) return nullptr;
		UHierarchicalInstancedStaticMeshComponent* G = NewObject<UHierarchicalInstancedStaticMeshComponent>(Host); G->SetStaticMesh(M); G->SetupAttachment(Rt); G->SetMobility(EComponentMobility::Movable);
		if (Mat) for (int32 s = 0; s < M->GetStaticMaterials().Num(); s++) G->SetMaterial(s, Mat);
		G->SetCollisionEnabled(bCol ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision); G->SetCanEverAffectNavigation(bCol); G->SetCullDistances(0, Cull); G->RegisterComponent(); return G; };
	FRandomStream R(F * 3301 + 7); int32 N = 0;
	if (const TArray<FVector2D>* P = GszPunti.Find(TEXT('x'))) if (UHierarchicalInstancedStaticMeshComponent* G = Gruppo(GolaMeshPH(TEXT("rock_07")), GcmPBR(Host, TEXT("white_rough_plaster"), 60.f, FLinearColor(0.92f, 0.80f, 0.74f)), false, 7000.f))
		for (const FVector2D& Q : *P) for (int32 k = 0; k < 5; k++) { const float X = Q.X + R.FRandRange(-100.f, 100.f), Y = Q.Y + R.FRandRange(-100.f, 100.f);
			G->AddInstance(FTransform(FRotator(R.FRandRange(-40.f, 40.f), R.FRandRange(0.f, 360.f), R.FRandRange(-40.f, 40.f)), FVector(X, Y, GolaRilievoQuota(X, Y) - 4.f), FVector(R.FRandRange(0.15f, 0.32f), R.FRandRange(0.15f, 0.32f), R.FRandRange(0.3f, 0.6f))), true); N++; }
	if (const TArray<FVector2D>* P = GszPunti.Find(TEXT('k'))) if (UHierarchicalInstancedStaticMeshComponent* G = Gruppo(GolaMeshPH(TEXT("boulder_01")), GcmPBR(Host, TEXT("white_rough_plaster"), 90.f, FLinearColor(0.95f, 0.88f, 0.86f)), true, 9000.f))
		for (const FVector2D& Q : *P) { G->AddInstance(FTransform(FRotator(R.FRandRange(-15.f, 15.f), R.FRandRange(0.f, 360.f), R.FRandRange(-15.f, 15.f)), FVector(Q.X, Q.Y, GolaRilievoQuota(Q.X, Q.Y) - 25.f), FVector(0.55f, 0.75f, 0.35f)), true); N++; }
	if (const TArray<FVector2D>* P = GszPunti.Find(TEXT('a'))) if (UHierarchicalInstancedStaticMeshComponent* G = Gruppo(GolaMeshPH(TEXT("grass_medium_02")), nullptr, false, 6000.f))
		for (const FVector2D& Q : *P) for (int32 k = 0; k < 3; k++) { const float X = Q.X + R.FRandRange(-110.f, 110.f), Y = Q.Y + R.FRandRange(-110.f, 110.f);
			G->AddInstance(FTransform(FRotator(R.FRandRange(8.f, 16.f), 35.f + R.FRandRange(-10.f, 10.f), 0.f), FVector(X, Y, GolaRilievoQuota(X, Y) - 6.f), FVector(1.3f, 1.3f, R.FRandRange(2.6f, 3.6f))), true); N++; }
	UE_LOG(LogTemp, Log, TEXT("[SEZIONI] arredi del mare, piano %d: %d pezzi"), F, N);
}

// (23 nov) ARREDI DELLA PIETRA CHE RESPIRA (piani 51-60): le vene luminose "v" sono l'unica luce della caverna (strisce di minerale che brillano
// d'ambra, a volte azzurre, più qualche luce puntiforme bassa); gli sfiati "s" sono anelli di sassi chiari con una luce fioca calda dentro.
void GolaSezioniArredaPietra(UWorld* W, TArray<AActor*>& FA, int32 F)
{
	if (!W || F < 51 || F > 60 || GszPunti.Num() == 0) return;
	AActor* Host = W->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator); if (!Host) return;
	USceneComponent* Rt = NewObject<USceneComponent>(Host, TEXT("PietraRoot")); Host->SetRootComponent(Rt); Rt->RegisterComponent(); FA.Add(Host);
	UStaticMesh* Cubo = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
	UMaterialInterface* Bagliore = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/VFX/M_VFX_Additivo.M_VFX_Additivo"));
	FRandomStream R(F * 9133 + 5); int32 N = 0, Nl = 0;
	auto Luce = [&](const FVector& P, const FLinearColor& C, float I, float Rad) { if (Nl >= 10) return; UPointLightComponent* L = NewObject<UPointLightComponent>(Host); L->SetupAttachment(Rt); L->SetMobility(EComponentMobility::Movable);
		L->SetWorldLocation(P); L->SetLightColor(C); L->SetIntensity(I); L->SetAttenuationRadius(Rad); L->SetCastShadows(false); L->RegisterComponent(); Nl++; };
	if (Bagliore && Cubo) { UMaterialInstanceDynamic* M = UMaterialInstanceDynamic::Create(Bagliore, Host); M->SetVectorParameterValue(TEXT("Colore"), FLinearColor(1.f, 0.45f, 0.1f)); M->SetScalarParameterValue(TEXT("Forza"), 1.6f);
		UHierarchicalInstancedStaticMeshComponent* G = NewObject<UHierarchicalInstancedStaticMeshComponent>(Host); G->SetStaticMesh(Cubo); G->SetupAttachment(Rt); G->SetMaterial(0, M);
		G->SetCollisionEnabled(ECollisionEnabled::NoCollision); G->SetCastShadow(false); G->SetCullDistances(0, 12000.f); G->RegisterComponent();
		if (const TArray<FVector2D>* P = GszPunti.Find(TEXT('v'))) for (const FVector2D& Q : *P) {
			{ FVector2D Pc(Q.X + R.FRandRange(-100.f, 100.f), Q.Y + R.FRandRange(-100.f, 100.f)); float Yaw = R.FRandRange(0.f, 360.f);   /* (23 nov) una crepa a zigzag: 7 tratti corti concatenati, larghi 3-7 cm */
			  for (int32 k = 0; k < 7; k++) { const float Lu = R.FRandRange(25.f, 55.f); Yaw += R.FRandRange(-40.f, 40.f); const FVector2D Dv(FMath::Cos(FMath::DegreesToRadians(Yaw)), FMath::Sin(FMath::DegreesToRadians(Yaw))); const FVector2D Mc = Pc + Dv * Lu * 0.5f;
				G->AddInstance(FTransform(FRotator(0.f, Yaw, 0.f), FVector(Mc.X, Mc.Y, GolaRilievoQuota(Mc.X, Mc.Y) + 3.f), FVector(Lu / 100.f, R.FRandRange(0.03f, 0.07f), 0.01f)), true); Pc += Dv * Lu; N++; } }
			if (R.FRand() < 0.18f) Luce(FVector(Q.X, Q.Y, GolaRilievoQuota(Q.X, Q.Y) + 40.f), FLinearColor(1.f, 0.6f, 0.25f), 2500.f, 900.f); } }
	if (const TArray<FVector2D>* P = GszPunti.Find(TEXT('s'))) if (UStaticMesh* Ms = GolaMeshPH(TEXT("namaqualand_boulder_03"))) {
		UHierarchicalInstancedStaticMeshComponent* G = NewObject<UHierarchicalInstancedStaticMeshComponent>(Host); G->SetStaticMesh(Ms); G->SetupAttachment(Rt);
		G->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); G->SetCullDistances(0, 9000.f); G->RegisterComponent();
		for (const FVector2D& Q : *P) { for (int32 k = 0; k < 7; k++) { const float A = FMath::DegreesToRadians(k * 51.4f + R.FRandRange(-10.f, 10.f)), Rr = R.FRandRange(60.f, 85.f); const float X = Q.X + Rr * FMath::Cos(A), Y = Q.Y + Rr * FMath::Sin(A);
				G->AddInstance(FTransform(FRotator(R.FRandRange(-20.f, 20.f), R.FRandRange(0.f, 360.f), R.FRandRange(-20.f, 20.f)), FVector(X, Y, GolaRilievoQuota(X, Y) - 6.f), FVector(R.FRandRange(0.3f, 0.5f))), true); N++; }
			Luce(FVector(Q.X, Q.Y, GolaRilievoQuota(Q.X, Q.Y) + 30.f), FLinearColor(1.f, 0.45f, 0.2f), 1800.f, 700.f); } }
	UE_LOG(LogTemp, Log, TEXT("[SEZIONI] arredi della pietra, piano %d: %d pezzi, %d luci"), F, N, Nl);
}
