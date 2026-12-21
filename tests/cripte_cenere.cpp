// C++17, da eseguire nella radice di progetto. Non avvia il motore.
#include "../Source/LaGola/GolaCripteCenere.inl"
#include <algorithm>
#include <array>
#include <cmath>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using namespace GolaCripteCenere;
namespace
{
constexpr int N = 20;
using Pianta = std::array<std::string, N>;

void Esigi(bool ok, const char* nota)
{
	if (!ok) throw std::runtime_error(nota);
}

void CasiLimite()
{
	for (int n = 1; n <= 14; ++n)
	{
		for (bool lungoX : {false, true})
		{
			auto mappa = [&](int x, int y) {
				const int c = lungoX ? y : x, r = lungoX ? x : y;
				return (r < 0 || r >= n || c == 0 || c == 1) ? ECella::Libera : ECella::Roccia;
			};
			int archi = 0;
			for (int i = 0; i < n; ++i)
			{
				const int x = lungoX ? i : 0, y = lungoX ? 0 : i;
				const auto p = Passaggio(mappa, x, y, !lungoX);
				Esigi(p.bVolta, "campata assente");
				archi += p.bArco;
				Esigi(!Passaggio(mappa, x, y, lungoX).bVolta, "doppia orientazione");
				const auto b = Spalla(mappa, x, y);
				Esigi(!b.X && !b.Y && !b.bVena, "cespo in corridoio");
				auto scala = [&](int sx, int sy) {
					return sx == x && sy == y ? ECella::Riservata : mappa(sx, sy);
				};
				Esigi(!Passaggio(scala, x, y, !lungoX).bVolta, "volta sulle scale");
				auto buco = [&](int sx, int sy) {
					return sx == x - !lungoX && sy == y - lungoX ? ECella::Riservata : mappa(sx, sy);
				};
				Esigi(!Passaggio(buco, x, y, !lungoX).bVolta, "volta sul vuoto");
			}
			Esigi(archi == (n >= 4 ? 2 : 1), "archi di testata errati");
		}
	}
	auto sala = [](int, int) { return ECella::Libera; };
	const auto vuoto = Spalla(sala, 0, 0);
	Esigi(!vuoto.X && !vuoto.Y && !vuoto.bVena, "arredo casuale al centro sala");
	auto vena = [](int x, int y) { return x == 0 && y == 0 ? ECella::Vena : ECella::Libera; };
	Esigi(Spalla(vena, 0, 0).bVena, "filone ignorato");
}

int piante = 0, campate = 0, archi = 0, posti = 0, massimo = 0;
void Esamina(const Pianta& righe)
{
	ECella stati[N][N] = {};
	int occupati[N][N] = {};
	auto dentro = [](int x, int y) { return x >= 0 && x < N && y >= 0 && y < N; };
	for (int y = 0; y < N; ++y) for (int x = 0; x < N; ++x)
	{
		const char c = righe[y][x];
		if (std::string("#oVlNOZuXQIW ").find(c) == std::string::npos)
			stati[y][x] = c == '*' ? ECella::Vena : ECella::Libera;
	}
	for (int y = 0; y < N; ++y) for (int x = 0; x < N; ++x)
	{
		const char c = righe[y][x];
		if (std::string("ALC~R").find(c) == std::string::npos) continue;
		const int r = (c == 'A' || c == 'C') ? 1 : 0;
		for (int j = y - r; j <= y + r; ++j) for (int i = x - r; i <= x + r; ++i)
			if (dentro(i, j)) stati[j][i] = ECella::Riservata;
	}
	auto mappa = [&](int x, int y) { return dentro(x,y) ? stati[y][x] : ECella::Riservata; };
	struct Disco { double x, y, r; int sito; };
	std::vector<Disco> ingombri;
	int tot = 0;
	for (int y = 0; y < N; ++y) for (int x = 0; x < N; ++x)
	{
		for (bool asseX : {true,false})
		{
			const auto p = Passaggio(mappa, x, y, asseX);
			if (!p.bVolta) continue;
			for (int k = 0; k < 2; ++k)
			{
				const int u = x + k * asseX, v = y + k * !asseX;
				Esigi(mappa(u,v) == ECella::Libera, "ingombro riservato");
				Esigi(++occupati[v][u] == 1, "campate compenetrate");
			}
			++campate;
			++tot;
			archi += p.bArco;
		}
		const auto b = Spalla(mappa, x, y);
		if (!b.X && !b.Y && !b.bVena) continue;
		++posti;
		const double cx = 260 * x + 130, cy = 260 * y + 130;
		ingombri.push_back({cx, cy, 52., posti});
		if (!b.bVena) ingombri.push_back({cx + 216 * b.X, cy + 216 * b.Y, 25., posti});
	}
	for (const auto& a : ingombri)
	{
		for (const auto& b : ingombri) if (b.sito > a.sito)
			Esigi(std::hypot(a.x-b.x, a.y-b.y) >= a.r+b.r, "due arredi sovrapposti");
		const double dx = std::abs(std::remainder(a.x, 260.0)), dy = std::abs(std::remainder(a.y, 260.0));
		Esigi(std::min(dx, dy) - a.r >= 60., "corsia ridotta");
		Esigi(std::hypot(dx,dy) - a.r >= 130., "arredo troppo vicino a un punto di interazione");
	}
	massimo = std::max(massimo, tot);
	++piante;
}

void Varianti(Pianta righe)
{
	for (int t = 0; t < 4; ++t)
	{
		Esamina(righe);
		Pianta specchio = righe;
		for (auto& riga : specchio) std::reverse(riga.begin(), riga.end());
		Esamina(specchio);
		Pianta prec = righe;
		for (int y = 0; y < N; ++y) for (int x = 0; x < N; ++x) righe[y][x] = prec[N-1-x][y];
	}
}

void Leggi(const std::string& nome)
{
	std::ifstream f("Content_Raw/Dati/" + nome + "_cripte.txt");
	Esigi(bool(f), "file delle sezioni assente");
	const int prima = piante;
	std::string linea;
	while (std::getline(f, linea))
	{
		if (linea.find("@sezione ") != 0) continue;
		Pianta righe;
		for (auto& riga : righe)
		{
			Esigi(bool(std::getline(f, riga)), "sezione incompleta");
			if (!riga.empty() && riga.back() == '\r') riga.pop_back();
			Esigi(riga.size() == N, "larghezza della sezione");
		}
		Varianti(righe);
	}
	Esigi(piante > prima, "nessuna sezione letta");
}
}

int main()
{
	try
	{
		CasiLimite();
		Leggi("sezioni");
		Leggi("mano");
		Leggi("catalogo");
		Esigi(campate && archi && posti, "prova vacua");
		std::cout << "Piante orientate " << piante << ", campate " << campate << ", archi " << archi
			<< ", sedi arredi " << posti << ", massimo campate per pianta " << massimo << '\n';
	}
	catch (const std::exception& e) { std::cerr << e.what() << '\n'; return 1; }
	return 0;
}
