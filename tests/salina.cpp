// Il programma riceve da test_salina.py --casi le piante e le pose attese.
// Nessun file di gioco viene modificato.
#include "../Source/LaGola/GolaSalina.inl"
#include <iostream>
#include <string>

int main()
{
    using namespace GolaSalina;
    int casi = 0, alberi = 0, n = 0;
    while (std::cin >> n)
    {
        if (n < 0 || n > 10) return 1;
        std::string r[20];
        for (auto& s : r) if (!(std::cin >> s) || s.size() != 20) return 2;
        auto Aperto = [&](int x, int y, bool centrale) {
            if (x < 0 || y < 0 || x >= 20 || y >= 20) return false;
            const char c = r[y][x];
            for (char v : std::string("#oVlNOZuXQIWCATSBL=~ ")) if (v == c) return false;
            return !centrale || (c != 'R' && c != 'M' && c != 'K');
        };
        FRadice pozzi[10];
        int quanti = 0;
        auto Centro = [&](int x, int y) {
            for (int j=0; j<quanti; ++j)
            {
                const double u = (x-pozzi[j].X)*260., v = (y-pozzi[j].Y)*260.;
                if (u*u+v*v < SpazioChioma*SpazioChioma) return false;
            }
            return true;
        };
        for (int i=0; i<n; ++i)
        {
            double x,y;
            if (!(std::cin >> x >> y)) return 3;
            const FRadice q = Trova(x,y,Aperto,Centro);
            if (q.bValida) pozzi[quanti++] = q;
        }
        int previsti;
        if (!(std::cin >> previsti) || previsti != quanti) return 4;
        for (int i=0; i<quanti; ++i)
        {
            int x,y;
            if (!(std::cin >> x >> y) || x != pozzi[i].X || y != pozzi[i].Y) return 5;
        }
        ++casi;
        alberi += quanti;
    }
    std::cout << "sezioni=" << casi << " alberi=" << alberi << "\n";
    return std::cin.eof() && casi >= 912 && alberi > 0 ? 0 : 6;
}
