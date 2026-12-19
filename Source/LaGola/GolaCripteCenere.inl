// Posizionamento indipendente da Unreal, condiviso con la prova sulle piante delle Cripte.
#pragma once

namespace GolaCripteCenere
{
enum class ECella : unsigned char { Roccia, Libera, Vena, Riservata };
struct FSpalla { int X = 0, Y = 0; bool bVena = false; };
struct FPassaggio { bool bVolta = false, bArco = false; };

constexpr bool Pavimento(ECella Cella)
{
	return Cella == ECella::Libera || Cella == ECella::Vena;
}

// Una campata copre entrambe le corsie. Occorrono pareti vere sui due fianchi e
// continuità in entrambe le direzioni, senza scavalcare scale, affacci o incroci.
template <typename TLettura>
FPassaggio Passaggio(const TLettura& Leggi, int X, int Y, bool bLarghezzaX)
{
	auto Stato = [&](int Lato, int Passo) {
		return Leggi(X + (bLarghezzaX ? Lato : Passo), Y + (bLarghezzaX ? Passo : Lato));
	};
	auto Aperto = [&](int Passo) {
		return Stato(0, Passo) == ECella::Libera && Stato(1, Passo) == ECella::Libera;
	};
	auto Muri = [&](int Passo) {
		return Stato(-1, Passo) == ECella::Roccia && Stato(2, Passo) == ECella::Roccia;
	};
	if (!Muri(0) || !Aperto(0) || !Aperto(-1) || !Aperto(1)) return {};
	const bool bInizio = !Muri(-1) || !Aperto(-2);
	// Il secondo arco richiede almeno quattro campate. Non ingombrare i passaggi corti.
	const bool bFine = (!Muri(1) || !Aperto(2)) && Muri(-1) && Muri(-2) && Muri(-3)
		&& Aperto(-2) && Aperto(-3) && Aperto(-4);
	return {true, bInizio || bFine};
}

// Un filone disegnato a mano può occupare un incrocio di quattro mattonelle.
// Negli altri casi le concrezioni seguono solo i lati esterni delle sale larghe.
template <typename TLettura>
FSpalla Spalla(const TLettura& Leggi, int X, int Y)
{
	bool bVena = false;
	for (int Dx = 0; Dx < 2; ++Dx) for (int Dy = 0; Dy < 2; ++Dy)
	{
		const ECella Tipo = Leggi(X + Dx, Y + Dy);
		if (!Pavimento(Tipo)) return {};
		bVena |= Tipo == ECella::Vena;
	}
	auto Parete = [&](int Dx, int Dy) {
		const int U = Dx < 0 ? -1 : (Dx > 0 ? 2 : 0);
		const int V = Dy < 0 ? -1 : (Dy > 0 ? 2 : 0);
		return Leggi(X + U, Y + V) == ECella::Roccia
			&& Leggi(X + U + (Dx == 0), Y + V + (Dy == 0)) == ECella::Roccia;
	};
	auto Spazio = [&](int Dx, int Dy) {
		const int U = Dx < 0 ? -1 : (Dx > 0 ? 2 : 0);
		const int V = Dy < 0 ? -1 : (Dy > 0 ? 2 : 0);
		return Pavimento(Leggi(X + U, Y + V)) && Pavimento(Leggi(X + U + (Dx == 0), Y + V + (Dy == 0)));
	};
	if ((!Spazio(1, 0) && !Spazio(-1, 0)) || (!Spazio(0, 1) && !Spazio(0, -1))) return {};
	if (bVena) return {0, 0, true};
	if (Parete(-1, 0)) return {-1, 0, false};
	if (Parete(1, 0)) return {1, 0, false};
	if (Parete(0, -1)) return {0, -1, false};
	if (Parete(0, 1)) return {0, 1, false};
	return {};
}
}
