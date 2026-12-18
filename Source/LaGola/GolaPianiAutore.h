// (17 dic) UNIONE CON EIDOLON: i piani 1-21 disegnati da Simone dentro la Gola.
// Solo C++ standard (niente Unreal), cosi si prova da solo: Eidolon/Prove/prova_piani.cpp.
// Il piano finito e: accampamento della Gola -> pianta di Simone ingrandita -> uscita della Gola (e la tana ai piani 10 e 20).
// Chi lo usa: GolaSezioni.cpp. Dati: Eidolon/piani_autore.txt (generato da Eidolon/Strumenti/importa_eidolon.py).
#pragma once
#include <algorithm>
#include <cstdlib>
#include <string>
#include <utility>
#include <vector>

namespace GolaAutore
{
struct FCella { int x = 0, y = 0; };
struct FPiano { int Numero = 0; std::string Nome; std::vector<std::string> Righe; };   // Nome in UTF-8
struct FZona { int X0 = 0, Y0 = 0, X1 = 0, Y1 = 0; };                                    // estremi alti esclusi, centro sempre calpestabile
struct FPosa
{
	bool bOk = false; int Scala = 0, Giro = 0;
	FCella Campo, Uscita;               // angolo in alto a sinistra delle due sezioni da 20x20
	int LatoCampo = 0, LatoUscita = 0;  // da che lato si apre la porta: 0 N, 1 E, 2 S, 3 O
	FCella Arrivo, Fondo;               // entrata e uscita del disegno di Simone, sulla griglia della Gola
	std::vector<unsigned char> Terra;   // MapN*MapN: 0 roccia, 1 corridoio, 2+z = zona z del disegno
	std::vector<FZona> Zone;
	std::vector<std::pair<FCella, char>> Segni;   // L luce, T forziere
};
constexpr int Lato = 20, PortaPos = 9;
inline const FCella* Dir() { static const FCella D[4] = { {0,-1},{1,0},{0,1},{-1,0} }; return D; }

inline std::vector<FPiano> Leggi(const std::string& Testo)
{
	std::vector<FPiano> Out; size_t i = 0;
	while (i < Testo.size())
	{
		size_t f = Testo.find('\n', i); if (f == std::string::npos) f = Testo.size();
		std::string R = Testo.substr(i, f - i); i = f + 1; while (!R.empty() && (R.back() == '\r' || R.back() == ' ')) R.pop_back();
		if (R.rfind("@piano ", 0) == 0) { FPiano P; P.Numero = std::atoi(R.c_str() + 7); const size_t b = R.find("| "); if (b != std::string::npos) P.Nome = R.substr(b + 2); Out.push_back(P); continue; }
		if (R.empty() || Out.empty() || R.rfind("# ", 0) == 0) continue;
		Out.back().Righe.push_back(R);
	}
	return Out;
}

// Posa la pianta. bTana: in basso al centro c'e l'arena del padrone, da lasciare libera e da avere davanti all'uscita.
inline FPosa Posa(const FPiano& P, int MapN, bool bTana)
{
	const int Centro = MapN / 2, Raggio = Centro - 4;   // dentro la parete della Gola, che taglia a MapN/2 - 3
	auto Ix = [&](int x, int y) { return y * MapN + x; };
	auto Cerchio = [&](int x, int y) { return x > 1 && y > 1 && x < MapN - 2 && y < MapN - 2 && (x - Centro) * (x - Centro) + (y - Centro) * (y - Centro) <= Raggio * Raggio; };
	auto Arena = [&](int x, int y, int m) { return bTana && x >= Centro - 8 - m && x < Centro + 8 + m && y >= MapN - 18 - m; };
	std::vector<FCella> Celle; std::vector<char> Segno; FCella E{ -1, -1 }, U{ -1, -1 }; const int H = (int)P.Righe.size(); int W = 0;
	for (int y = 0; y < H; y++) for (int x = 0; x < (int)P.Righe[y].size(); x++) { const char C = P.Righe[y][x]; W = std::max(W, x + 1); if (C == '#') continue;
		Celle.push_back({ x, y }); Segno.push_back(C); if (C == 'E') E = { x, y }; if (C == 'U') U = { x, y }; }
	FPosa Vuota; if (Celle.empty() || E.x < 0 || U.x < 0) return Vuota;

	// onda di distanze; Libero decide dove si passa
	auto Onda = [&](const std::vector<FCella>& Semi, auto Libero, std::vector<int>& Da) { std::vector<int> D(MapN * MapN, -1); Da.assign(MapN * MapN, -1); std::vector<int> Q;
		for (const FCella& S : Semi) { D[Ix(S.x, S.y)] = 0; Q.push_back(Ix(S.x, S.y)); }
		for (size_t h = 0; h < Q.size(); h++) { const int c = Q[h], x = c % MapN, y = c / MapN; for (int k = 0; k < 4; k++) { const int a = x + Dir()[k].x, b = y + Dir()[k].y;
			if (a < 1 || b < 1 || a >= MapN - 1 || b >= MapN - 1 || D[Ix(a, b)] >= 0 || !Libero(a, b)) continue; D[Ix(a, b)] = D[c] + 1; Da[Ix(a, b)] = c; Q.push_back(Ix(a, b)); } }
		return D; };

	for (int k = 4; k >= 2; k--)
	{
		FPosa Best; int BestP = 1 << 30;
		for (int Giro = 0; Giro < 4 && BestP > 24; Giro++)
		{
			const int Wg = (Giro & 1) ? H : W, Hg = (Giro & 1) ? W : H;
			auto Gira = [&](FCella C) -> FCella { switch (Giro) { case 0: return C; case 1: return { H - 1 - C.y, C.x }; case 2: return { W - 1 - C.x, H - 1 - C.y }; default: return { C.y, W - 1 - C.x }; } };
			const FCella Eg = Gira(E), Ug = Gira(U);
			if (bTana && Ug.y < Eg.y) continue;   // verso la tana si scende
			for (int Sy = -16; Sy <= 16 && BestP > 24; Sy += 8) for (int Sx = -16; Sx <= 16 && BestP > 24; Sx += 8)
			{
				const FCella O{ Centro - Wg * k / 2 + Sx, Centro - Hg * k / 2 + Sy };
				FPosa T; T.Scala = k; T.Giro = Giro; T.Terra.assign(MapN * MapN, 0); bool bDentro = true;
				for (const FCella& C : Celle) { const FCella G = Gira(C); for (int a = 0; a < k && bDentro; a++) for (int b = 0; b < k; b++) { const int x = O.x + G.x * k + b, y = O.y + G.y * k + a;
					if (!Cerchio(x, y) || Arena(x, y, 3)) { bDentro = false; break; } T.Terra[Ix(x, y)] = 2; } if (!bDentro) break; }
				if (!bDentro) continue;
				auto Mezzo = [&](FCella G) -> FCella { return { O.x + G.x * k + k / 2, O.y + G.y * k + k / 2 }; };
				T.Arrivo = Mezzo(Eg); T.Fondo = Mezzo(Ug);
				// una sezione da 20x20 vicina a Da: la porta guarda il disegno, il corridoio (largo 2) passa solo nella roccia
				auto Attacca = [&](FCella Da, FCella& Org, int& LatoP, bool bUscita) -> int
				{
					// la porta si apre nella parte di disegno entro 3 celle da Da (entrata o uscita possono stare in mezzo a una stanza)
					std::vector<int> Pre; const std::vector<int> Dd = Onda({ Da }, [&](int x, int y) { return T.Terra[Ix(x, y)] >= 2; }, Pre);
					std::vector<FCella> Semi; std::vector<unsigned char> Occ(MapN * MapN, 0), Stretto(MapN * MapN, 0);   // Occ: attorno a tutto (per la sezione); Stretto: attorno al resto del disegno (per il corridoio: niente scorciatoie)
					for (int y = 0; y < MapN; y++) for (int x = 0; x < MapN; x++) { if (!T.Terra[Ix(x, y)]) continue; const int d = Dd[Ix(x, y)]; const bool bSeme = d >= 0 && d <= 3 * k; if (bSeme) Semi.push_back({ x, y });
						for (int a = -2; a <= 2; a++) for (int b = -2; b <= 2; b++) { const int X = x + b, Y = y + a; if (X < 0 || Y < 0 || X >= MapN || Y >= MapN) continue; Occ[Ix(X, Y)] = 1; if (!bSeme && a < 2 && b < 2) Stretto[Ix(X, Y)] = 1;   /* il corridoio e 2x2 verso destra e in basso: resta almeno una casella di roccia per lato */ } }
					const std::vector<int> D = Onda(Semi, [&](int x, int y) { return Cerchio(x, y) && Cerchio(x + 1, y + 1) && !Arena(x, y, 3) && !T.Terra[Ix(x, y)] && !Stretto[Ix(x, y)]; }, Pre);
					struct FCand { int P; FCella O; int L; }; std::vector<FCand> Ca;
					for (int y = 2; y + Lato < MapN - 2; y++) for (int x = 2; x + Lato < MapN - 2; x++)
					{
						if (!Cerchio(x, y) || !Cerchio(x + Lato - 1, y) || !Cerchio(x, y + Lato - 1) || !Cerchio(x + Lato - 1, y + Lato - 1)) continue;
						if (Arena(x, y, 2) || Arena(x + Lato - 1, y + Lato - 1, 2) || Arena(x, y + Lato - 1, 2) || Arena(x + Lato - 1, y, 2) || Arena(x + Lato / 2, y + Lato - 1, 2)) continue;
						bool bLibero = true; for (int a = 0; a < Lato && bLibero; a++) for (int b = 0; b < Lato; b++) if (Occ[Ix(x + b, y + a)]) { bLibero = false; break; } if (!bLibero) continue;
						for (int L = 0; L < 4; L++) { const FCella Pt = L == 0 ? FCella{ x + PortaPos, y - 1 } : L == 1 ? FCella{ x + Lato, y + PortaPos } : L == 2 ? FCella{ x + PortaPos, y + Lato } : FCella{ x - 1, y + PortaPos };
							if (Pt.x < 1 || Pt.y < 1 || Pt.x >= MapN - 1 || Pt.y >= MapN - 1 || D[Ix(Pt.x, Pt.y)] < 1) continue;
							int Pu = D[Ix(Pt.x, Pt.y)];
							if (bUscita && bTana) { // il gioco scava dal centro dell uscita giu fino alla tana e poi di lato: quel tratto non deve bucare il disegno
								const int Cx = x + Lato / 2, Ly = MapN - 10; bool bTaglia = false; for (int yy = y + Lato; yy <= Ly && !bTaglia; yy++) bTaglia = T.Terra[Ix(Cx, yy)] != 0; for (int xx = std::min(Cx, Centro); xx <= std::max(Cx, Centro) && !bTaglia; xx++) bTaglia = T.Terra[Ix(xx, Ly)] != 0;
								if (bTaglia) continue; Pu += (Ly - y) / 4; }
							Ca.push_back({ Pu, { x, y }, L }); }
					}
					std::sort(Ca.begin(), Ca.end(), [](const FCand& A, const FCand& B) { return A.P < B.P; });
					for (const FCand& C : Ca)
					{
						const FCella Pt = C.L == 0 ? FCella{ C.O.x + PortaPos, C.O.y - 1 } : C.L == 1 ? FCella{ C.O.x + Lato, C.O.y + PortaPos } : C.L == 2 ? FCella{ C.O.x + PortaPos, C.O.y + Lato } : FCella{ C.O.x - 1, C.O.y + PortaPos };
						std::vector<int> Via; bool bBuono = true;
						for (int q = Ix(Pt.x, Pt.y); q >= 0 && D[q] > 0; q = Pre[q]) { const int x = q % MapN, y = q / MapN; if (x + 1 >= C.O.x && x < C.O.x + Lato && y + 1 >= C.O.y && y < C.O.y + Lato && q != Ix(Pt.x, Pt.y) && std::abs(x - Pt.x) + std::abs(y - Pt.y) > 2) { bBuono = false; break; } Via.push_back(q); }
						if (!bBuono) continue;
						for (int y = 0; y < Lato; y++) for (int x = 0; x < Lato; x++) T.Terra[Ix(C.O.x + x, C.O.y + y)] = 1;   // prenotata: chi posa la sezione vera la ridisegna
						for (int q : Via) for (int a = 0; a < 2; a++) for (int b = 0; b < 2; b++) { const int x = q % MapN + b, y = q / MapN + a; if (!T.Terra[Ix(x, y)]) T.Terra[Ix(x, y)] = 1; }
						Org = C.O; LatoP = C.L; return C.P;
					}
					return -1;
				};
				const int Pa = Attacca(T.Arrivo, T.Campo, T.LatoCampo, false); if (Pa < 0) continue;
				const int Pb = Attacca(T.Fondo, T.Uscita, T.LatoUscita, true); if (Pb < 0) continue;
				const int Pt = Pa + Pb + (std::abs(Sx) + std::abs(Sy)) / 4;
				if (Pt < BestP) { BestP = Pt; Best = T; Best.bOk = true; for (size_t i = 0; i < Celle.size(); i++) if (Segno[i] == 'L' || Segno[i] == 'T') Best.Segni.push_back({ Mezzo(Gira(Celle[i])), Segno[i] }); }
			}
		}
		if (!Best.bOk) continue;
		// le prenotazioni da 20x20 tornano roccia
		for (const FCella& O : { Best.Campo, Best.Uscita }) for (int y = 0; y < Lato; y++) for (int x = 0; x < Lato; x++) Best.Terra[Ix(O.x + x, O.y + y)] = 0;
		// AREE: da 3 a 6, con centri il piu lontani possibile tra loro lungo il cammino; ordinate dall'arrivo
		auto Pianta = [&](int x, int y) { return Best.Terra[Ix(x, y)] >= 2; }; std::vector<int> Pre;
		const std::vector<int> DaE = Onda({ Best.Arrivo }, Pianta, Pre); const int Nz = std::max(3, std::min(6, (int)Celle.size() / 25));
		std::vector<FCella> Semi; { int m = -1; FCella L{}; for (int y = 0; y < MapN; y++) for (int x = 0; x < MapN; x++) if (Pianta(x, y) && DaE[Ix(x, y)] > m) { m = DaE[Ix(x, y)]; L = { x, y }; } Semi.push_back(L); }
		while ((int)Semi.size() < Nz) { const std::vector<int> D = Onda(Semi, Pianta, Pre); int m = 0; FCella L{}; for (int y = 0; y < MapN; y++) for (int x = 0; x < MapN; x++) if (Pianta(x, y) && D[Ix(x, y)] > m) { m = D[Ix(x, y)]; L = { x, y }; } if (!m) break; Semi.push_back(L); }
		std::sort(Semi.begin(), Semi.end(), [&](const FCella& A, const FCella& B) { return DaE[Ix(A.x, A.y)] < DaE[Ix(B.x, B.y)]; });
		std::vector<std::vector<int>> Dz; for (const FCella& S : Semi) Dz.push_back(Onda({ S }, Pianta, Pre));
		std::vector<std::vector<FCella>> Chi(Semi.size());
		for (int y = 0; y < MapN; y++) for (int x = 0; x < MapN; x++) if (Pianta(x, y)) { size_t b = 0; for (size_t z = 1; z < Dz.size(); z++) if (Dz[z][Ix(x, y)] < Dz[b][Ix(x, y)]) b = z; Best.Terra[Ix(x, y)] = (unsigned char)(2 + b); Chi[b].push_back({ x, y }); }
		for (const std::vector<FCella>& Z : Chi) { double mx = 0, my = 0; for (const FCella& C : Z) { mx += C.x; my += C.y; } mx /= Z.size(); my /= Z.size();
			FCella M = Z[0]; double md = 1e18; for (const FCella& C : Z) { const double d = (C.x - mx) * (C.x - mx) + (C.y - my) * (C.y - my); if (d < md) { md = d; M = C; } }
			int R = 3; for (const FCella& C : Z) R = std::max(R, std::min(12, std::max(std::abs(C.x - M.x), std::abs(C.y - M.y)))); 
			R = std::min({ R, M.x - 1, M.y - 1, MapN - 2 - M.x, MapN - 2 - M.y }); Best.Zone.push_back({ M.x - R, M.y - R, M.x + R + 1, M.y + R + 1 }); }   // quadrato attorno a una casella calpestabile: il gioco mette luci e incontri al centro
		return Best;
	}
	return Vuota;
}
}
