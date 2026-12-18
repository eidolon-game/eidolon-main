// Prova del pezzo che posa i piani nel gioco (GolaPianiAutore.inl), con finti tipi Unreal. Da lanciare dalla cartella del progetto.
#include "../../Source/LaGola/GolaPianiAutore.h"
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <map>
#include <fstream>
#include <iterator>
#define TEXT(x) x
#define UTF8_TO_TCHAR(x) x
#define UE_LOG(a,b,...) std::printf(__VA_ARGS__),std::printf("\n")
#define ECVF_Default 0
typedef int32_t int32; typedef uint8_t uint8; typedef char TCHAR;
struct FString { std::string s; FString(){} FString(const char* c):s(c){} const char* operator*() const { return s.c_str(); } FString operator/(const char* c) const { return FString((s+"/"+c).c_str()); } };
template<class T> struct TArray { std::vector<T> v; int32 Num() const { return (int32)v.size(); } void Add(const T& t){ v.push_back(t);} T& operator[](int32 i){ return v.at(i);} const T& operator[](int32 i) const { return v.at(i);} T* GetData(){ return v.data(); } };
struct FVector2D { double X,Y; FVector2D(double a=0,double b=0):X(a),Y(b){} };
struct FIntPoint { int32 X,Y; FIntPoint(int32 a=0,int32 b=0):X(a),Y(b){} FIntPoint& operator-=(const FIntPoint& o){X-=o.X;Y-=o.Y;return *this;} };
struct FIntRect { FIntPoint Min,Max; FIntRect(FIntPoint a,FIntPoint b):Min(a),Max(b){} };
struct FPaths { static FString ProjectDir(){ return "."; } };
struct FFileHelper { static bool LoadFileToArray(TArray<uint8>& B,const char* f){ std::ifstream i(f,std::ios::binary); B.v.assign((std::istreambuf_iterator<char>(i)),{}); return !B.v.empty(); } };
struct IConsoleVariable { int valore; int GetInt(){return valore;} } TestPiani{};
struct IConsoleManager { static IConsoleManager& Get(){ static IConsoleManager m; return m;} IConsoleVariable* RegisterConsoleVariable(const char*,int iniziale,const char*,int){ TestPiani.valore=iniziale; return &TestPiani;} };
struct FMath { static int32 RandRange(int32 a,int32 b){ return a+std::rand()%(b-a+1);} static bool RandBool(){return std::rand()&1;} static float FRand(){ return std::rand()/(float)RAND_MAX; } };
struct FCString { static const char* Strchr(const char* a,char c){ return std::strchr(a,c);} };
struct FMappa { std::map<char,TArray<FVector2D>> m; TArray<FVector2D>& FindOrAdd(char c){return m[c];} } GszPunti;
constexpr int32 GszL=20; struct FGszSez { int q=0; };
// sezione finta: stanza con muro spesso 4, nessuna porta (il caso peggiore: la porta va scavata)
char GszCella(const FGszSez&,int32,bool,int32 x,int32 y){ return x<4||y<4||x>15||y>15?'#':'.'; } bool GszPieno(char c){return c=='#';} uint8 GszPorte(const FGszSez&,int32,bool){return 0;}
int NArredi=0; void GolaStanzeArredoAggiungi(FIntPoint,char){NArredi++;}
#include "../../Source/LaGola/GolaPianiAutore.inl"

int main(){
 // La pianta fissa deve essere disattivata finche non la si richiede per confronto.
 for (int piano=1;piano<=21;++piano) if(GszAutorePiano(piano)) return 1;
 TestPiani.valore=1;
 int Ko=0; for(int F=1;F<=22;F++){ const int N=157; TArray<uint8> M,Z; M.v.assign(N*N,0); Z=M; TArray<FIntRect> R,ZR; TArray<FGszSez> T; T.Add({}); TArray<int32> A; A.Add(0);
 const bool b=GszPosaAutore(T,A,A,M,Z,R,ZR,N,F); if(F==22){ if(b) Ko++; continue; } if(!b||R.Num()<5||GolaPianoAutoreNome(F).s.empty()){ std::printf("KO %d\n",F);Ko++;continue; }
 std::vector<int> q{(R[0].Min.Y+10)*N+R[0].Min.X+10}; std::vector<char> v(N*N,0); v[q[0]]=1; for(size_t h=0;h<q.size();h++) for(int d:{1,-1,N,-N}){int k=q[h]+d; if(!v[k]&&M[k]){v[k]=1;q.push_back(k);} }
 int nm=0; for(uint8 c:M.v) nm+=c; if((int)q.size()!=nm){ std::printf("KO %d caselle staccate %d\n",F,nm-(int)q.size()); Ko++; }
 int mz=0; for(uint8 c:Z.v) mz=std::max(mz,(int)c); if(mz!=ZR.Num()){ std::printf("KO aree\n"); Ko++; } }
 std::printf("arredi %d, errori %d\n",NArredi,Ko); return Ko; }
