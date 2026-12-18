// Incluso da GolaSezioni.cpp (dopo GszCella/GszPorte) e, con finti tipi Unreal, da Eidolon/Prove/prova_innesto.cpp.
// (17 dic) UNIONE CON EIDOLON: solo per confronto, ai piani 1-21 la pianta e quella disegnata da Simone (Eidolon/piani_autore.txt), tra l accampamento e l uscita della Gola.
// Mostri, chiave, padroni e combattimento restano quelli della Gola. gola.PianiAutore 0 = solo le sezioni della Gola. Spiegazione in Docs/UNIONE_EIDOLON.md.
static const std::vector<GolaAutore::FPiano>& GszAutore()
{
	static std::vector<GolaAutore::FPiano> Piani; static bool bLetti = false; if (bLetti) return Piani; bLetti = true;
	TArray<uint8> B; const FString Via = FPaths::ProjectDir() / TEXT("Eidolon/piani_autore.txt");
	if (FFileHelper::LoadFileToArray(B, *Via) && B.Num()) Piani = GolaAutore::Leggi(std::string((const char*)B.GetData(), (size_t)B.Num())); else UE_LOG(LogTemp, Warning, TEXT("[SEZIONI] manca %s"), *Via);
	return Piani;
}
static const GolaAutore::FPiano* GszAutorePiano(int32 F)
{
	static IConsoleVariable* GszAutCv = IConsoleManager::Get().RegisterConsoleVariable(TEXT("gola.PianiAutore"), 0, TEXT("0 = ricombina le sezioni della Gola a ogni ingresso, 1 = confronta le vecchie piante fisse 1-21"), ECVF_Default);
	if (!GszAutCv->GetInt()) return nullptr;
	for (const GolaAutore::FPiano& P : GszAutore()) if (P.Numero == F) return &P;
	return nullptr;
}
// il nome del piano di Simone, vuoto se quel piano non e suo (lo usa GolaGameMode per la scritta all arrivo)
FString GolaPianoAutoreNome(int32 F) { const GolaAutore::FPiano* P = GszAutorePiano(F); return P ? FString(UTF8_TO_TCHAR(P->Nome.c_str())) : FString(); }

static bool GszPosaAutore(const TArray<FGszSez>& Tutte, const TArray<int32>& Acc, const TArray<int32>& Usc, TArray<uint8>& Map, TArray<uint8>& ZoneMap, TArray<FIntRect>& Rooms, TArray<FIntRect>& ZoneRects, int32 MapN, int32 F)
{
	const GolaAutore::FPiano* Pia = GszAutorePiano(F); if (!Pia) return false;
	const GolaAutore::FPosa Po = GolaAutore::Posa(*Pia, MapN, F % 10 == 0);
	if (!Po.bOk) { UE_LOG(LogTemp, Warning, TEXT("[SEZIONI] piano %d: la pianta di Simone non ci sta, uso le sezioni della Gola"), F); return false; }
	auto Ia = [&](int32 x, int32 y) { return y * MapN + x; };
	auto Mondo = [&](int32 x, int32 y) { return FVector2D((x - MapN / 2) * 260.f, (y - MapN / 2) * 260.f); };
	static const FIntPoint Da[4] = { {0,-1},{1,0},{0,1},{-1,0} };
	// una sezione della Gola (accampamento o uscita) con una porta dal lato giusto; se nessuna ce l ha, la porta si scava
	auto Sezione = [&](const TArray<int32>& Pool, const GolaAutore::FCella& Org, int32 LatoP, int32 Zona) {
		int32 Sc = Pool[0], Ro = 0; bool bSp = false; for (int32 t = 0; t < 60; t++) { Sc = Pool[FMath::RandRange(0, Pool.Num() - 1)]; Ro = FMath::RandRange(0, 3); bSp = FMath::RandBool(); if ((GszPorte(Tutte[Sc], Ro, bSp) >> LatoP) & 1) break; }
		for (int32 y = 0; y < GszL; y++) for (int32 x = 0; x < GszL; x++) { const int32 gx = Org.x + x, gy = Org.y + y; const TCHAR Ch = GszCella(Tutte[Sc], Ro, bSp, x, y); if (Ch == TEXT('l')) GszPunti.FindOrAdd(Ch).Add(Mondo(gx, gy)); if (GszPieno(Ch)) continue;
			Map[Ia(gx, gy)] = 1; ZoneMap[Ia(gx, gy)] = (uint8)Zona;
			if (Ch == TEXT('T') || Ch == TEXT('B') || Ch == TEXT('L') || Ch == TEXT('A') || Ch == TEXT('S')) GolaStanzeArredoAggiungi(FIntPoint(gx, gy), Ch);
			if (FCString::Strchr(TEXT("~*CRYrfwgnPHbqciGFJxkavs"), Ch)) GszPunti.FindOrAdd(Ch).Add(Mondo(gx, gy)); }
		FIntPoint C = LatoP == 0 ? FIntPoint(Org.x + 9, Org.y) : LatoP == 1 ? FIntPoint(Org.x + GszL - 1, Org.y + 9) : LatoP == 2 ? FIntPoint(Org.x + 9, Org.y + GszL - 1) : FIntPoint(Org.x, Org.y + 9);
		for (int32 s = 0; s < GszL / 2; s++) { if (s > 1 && !GszPieno(GszCella(Tutte[Sc], Ro, bSp, C.X - Org.x, C.Y - Org.y))) break;   /* pavimento della sezione, non quello appena scavato */
			 for (int32 a = 0; a < 2; a++) for (int32 b = 0; b < 2; b++) { const int32 x = C.X + a, y = C.Y + b; if (x < Org.x + GszL && y < Org.y + GszL) { Map[Ia(x, y)] = 1; ZoneMap[Ia(x, y)] = (uint8)Zona; } } C -= Da[LatoP]; }
		const FIntRect R(FIntPoint(Org.x, Org.y), FIntPoint(Org.x + GszL, Org.y + GszL)); Rooms.Add(R); ZoneRects.Add(R); };
	Sezione(Acc, Po.Campo, Po.LatoCampo, 1);
	for (int32 y = 1; y < MapN - 1; y++) for (int32 x = 1; x < MapN - 1; x++) { const uint8 V = Po.Terra[Ia(x, y)]; if (!V) continue; Map[Ia(x, y)] = 1; if (V < 2) continue; ZoneMap[Ia(x, y)] = V;   /* zona z del disegno = area z + 2 */
		const bool bMuro = !Po.Terra[Ia(x - 1, y)] || !Po.Terra[Ia(x + 1, y)] || !Po.Terra[Ia(x, y - 1)] || !Po.Terra[Ia(x, y + 1)];   /* un po di verde lungo le pareti: felci nel Bosco, erba al Lago */
		if (bMuro && F > 10 && FMath::FRand() < 0.35f) GszPunti.FindOrAdd(F <= 20 ? TEXT('f') : TEXT('q')).Add(Mondo(x, y)); }
	for (const GolaAutore::FZona& Z : Po.Zone) { const FIntRect R(FIntPoint(Z.X0, Z.Y0), FIntPoint(Z.X1, Z.Y1)); Rooms.Add(R); ZoneRects.Add(R); }
	for (const std::pair<GolaAutore::FCella, char>& S : Po.Segni) GolaStanzeArredoAggiungi(FIntPoint(S.first.x, S.first.y), S.second == 'T' ? TEXT('T') : TEXT('L'));
	Sezione(Usc, Po.Uscita, Po.LatoUscita, (int32)Po.Zone.size() + 2);
	UE_LOG(LogTemp, Log, TEXT("[SEZIONI] piano %d: pianta di Simone \"%s\", scala %d, %d aree"), F, UTF8_TO_TCHAR(Pia->Nome.c_str()), Po.Scala, (int32)Po.Zone.size() + 2);
	return true;
}
