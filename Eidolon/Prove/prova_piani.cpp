// Prova dei 21 piani di Simone sulla griglia della Gola (157x157). Non serve Unreal.
#include "../../Source/LaGola/GolaPianiAutore.h"
#include <fstream>
#include <iostream>
#include <iterator>
using namespace GolaAutore;

int main(int argc, char** argv)
{
	std::ifstream F(argc > 1 ? argv[1] : "Eidolon/piani_autore.txt", std::ios::binary);
	const std::string T((std::istreambuf_iterator<char>(F)), {});
	const std::vector<FPiano> Ps = Leggi(T); const int N = 157; int Ko = 0;
	std::ofstream Dis(argc > 2 ? argv[2] : "piani_posati.txt", std::ios::binary);
	auto Male = [&](const FPiano& P, const char* M) { std::cout << "KO piano " << P.Numero << ": " << M << "\n"; Ko++; };
	if (Ps.size() != 21) { std::cout << "KO: piani letti " << Ps.size() << "\n"; Ko++; }
	for (size_t i = 0; i < Ps.size(); i++)
	{
		const FPiano& P = Ps[i]; if (P.Numero != (int)i + 1) Male(P, "numero fuori ordine"); if (P.Nome.empty()) Male(P, "senza nome");
		const FPosa R = Posa(P, N, P.Numero % 10 == 0); if (!R.bOk) { Male(P, "non ci sta"); continue; }
		// il disegno: tutte le caselle, niente altro
		int Attese = 0; for (const std::string& S : P.Righe) for (char C : S) Attese += C != '#';
		int Trovate = 0, Corr = 0; for (unsigned char V : R.Terra) { Trovate += V >= 2; Corr += V == 1; }
		if (Trovate != Attese * R.Scala * R.Scala) Male(P, "caselle del disegno perse");
		// accampamento -> uscita, e nessuna scorciatoia: il cammino non puo essere piu corto di quello di Simone (meno le 3 celle d'imbocco per parte)
		auto Passi = [&](const std::vector<unsigned char>& M, int Min, int Da, int A) { std::vector<int> D(N * N, -1), Q; D[Da] = 0; Q.push_back(Da);
			for (size_t h = 0; h < Q.size(); h++) for (int d : { 1, -1, N, -N }) { const int q = Q[h] + d; if (q < 0 || q >= N * N || D[q] >= 0 || M[q] < Min) continue; D[q] = D[Q[h]] + 1; Q.push_back(q); }
			return D[A]; };
		std::vector<unsigned char> M = R.Terra; bool bSopra = false;
		for (const FCella& O : { R.Campo, R.Uscita }) for (int y = 0; y < Lato; y++) for (int x = 0; x < Lato; x++) { unsigned char& C = M[(O.y + y) * N + O.x + x]; bSopra |= C != 0; C = 1; }
		const int Via = Passi(M, 1, (R.Campo.y + 10) * N + R.Campo.x + 10, (R.Uscita.y + 10) * N + R.Uscita.x + 10), Sua = Passi(R.Terra, 2, R.Arrivo.y * N + R.Arrivo.x, R.Fondo.y * N + R.Fondo.x);
		if (bSopra) Male(P, "sezioni sovrapposte"); if (Via < 0) Male(P, "uscita non raggiungibile"); if (Via < Sua - 6 * R.Scala) Male(P, "scorciatoia che salta il disegno");
		if (R.Zone.size() + 2 < 5) Male(P, "meno di 5 aree");
		for (const FZona& Z : R.Zone) { const int x = Z.X0 + (Z.X1 - Z.X0) / 2, y = Z.Y0 + (Z.Y1 - Z.Y0) / 2; if (Z.X0 < 1 || Z.Y0 < 1 || Z.X1 >= N || Z.Y1 >= N || R.Terra[y * N + x] < 2) Male(P, "centro di un'area nella roccia"); }
		for (const auto& S : R.Segni) if (R.Terra[S.first.y * N + S.first.x] < 2) Male(P, "luce o forziere nella roccia");
		bool bFuori = false; for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) if (R.Terra[y * N + x]) { const int a = x - N / 2, b = y - N / 2; bFuori |= a * a + b * b > 75 * 75; }
		if (bFuori) Male(P, "fuori dalla Gola");
		if (P.Numero % 10 == 0 && R.Fondo.y < R.Arrivo.y) Male(P, "la tana sta alle spalle");
		std::cout << "piano " << P.Numero << " | " << P.Nome << " | x" << R.Scala << " giro " << R.Giro << " | caselle " << Trovate << " corridoi " << Corr << " | cammino " << Via << " | aree " << R.Zone.size() + 2 << " (disegno " << Sua << ")" << "\n";
		Dis << "@piano " << P.Numero << " | " << P.Nome << "\n";
		for (int y = 0; y < N; y++) { std::string L; for (int x = 0; x < N; x++) {
			char C = " +123456789"[R.Terra[y * N + x]];
			if (x >= R.Campo.x && y >= R.Campo.y && x < R.Campo.x + Lato && y < R.Campo.y + Lato) C = 'A';
			if (x >= R.Uscita.x && y >= R.Uscita.y && x < R.Uscita.x + Lato && y < R.Uscita.y + Lato) C = 'U';
			L += C; } Dis << L << "\n"; }
		Dis << "\n";
	}
	std::cout << (Ko ? "FALLITA" : "OK") << ", errori " << Ko << "\n"; return Ko ? 1 : 0;
}
