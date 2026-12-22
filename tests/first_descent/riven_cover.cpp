// Stand-ins for one C7 encounter. Enemy timing, reach, damage and player
// eligibility are compiled from the checkout by test_riven_cover.py.
#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <iostream>
#include <string>

#define CHECK(test) do { if (!(test)) { std::cerr << __LINE__ << ": " #test "\n"; std::exit(1); } } while (false)
#define UCLASS()
#define GENERATED_BODY() using Super = AActor;
#define UPROPERTY(...)
#define EIDOLON_API
#define TEXT(s) s
#define DECLARE_MULTICAST_DELEGATE_OneParam(name, type) using name = DefeatSignal
using int32 = int;
using FName = std::string;
template<class T> using TObjectPtr = T*;

struct FVector
{
    double X, Z;
    explicit FVector(double x = 0, double z = 0) : X(x), Z(z) {}
    double SizeSquared2D() const { return X * X; }
    double Size2D() const { return std::abs(X); }
    FVector GetSafeNormal2D() const { return FVector((X > 0) - (X < 0)); }
    FVector operator*(double n) const { return FVector(X*n, Z*n); }
    FVector operator-(FVector v) const { return FVector(X-v.X, Z-v.Z); }
};
namespace FMath
{
    template<class T> T Min(T a, T b) { return std::min(a,b); }
    template<class T> T Max(T a, T b) { return std::max(a,b); }
    template<class T> T Clamp(T x, T a, T b) { return std::clamp(x,a,b); }
    double Abs(double x) { return std::abs(x); }
    float Square(float x) { return x*x; }
    bool IsFinite(float x) { return std::isfinite(x); }
}
#include "EidolonMeleeReach.h"

struct AEidolonArenaEnemy;
struct AEidolonAbyssFloorGameMode;
struct AEidolonFirstDescentCrawler;
struct AEidolonCharacter;
struct AActor;
struct FDamageEvent {};
struct AController {};
struct APlayerController : AController
{
    AActor* Pawn = nullptr;
    AActor* GetPawn() const { return Pawn; }
};
struct DefeatSignal { void Broadcast(AEidolonArenaEnemy&); };
struct FCollisionQueryParams { void AddIgnoredActor(const AActor*) {} };
struct FHitResult { AActor* GetActor() const { return nullptr; } };
constexpr int ECC_Visibility = 0;
struct UWorld
{
    APlayerController Controller;
    bool Blocked = false;
    AEidolonAbyssFloorGameMode* Mode = nullptr;
    template<class T> T* GetAuthGameMode() { return Mode; }
    const APlayerController* GetFirstPlayerController() const { return &Controller; }
    bool LineTraceSingleByChannel(FHitResult&, FVector, FVector, int, FCollisionQueryParams)
    {
        return Blocked;
    }
};
static UWorld World;
struct UEidolonCampaignSubsystem
{
    struct Chapter { int Id = 3; };
    Chapter CurrentChapter() const { return {}; }
};
struct Instance { template<class T> T* GetSubsystem() { return nullptr; } };
struct AActor
{
    FVector Location;
    bool Destroyed = false;
    virtual ~AActor() = default;
    virtual void Tick(float) {}
    virtual float TakeDamage(float, const FDamageEvent&, AController*, AActor*) { return 0; }
    UWorld* GetWorld() const { return &World; }
    Instance* GetGameInstance() { return nullptr; }
    FVector GetActorLocation() const { return Location; }
    void AddActorWorldOffset(FVector v, bool) { Location.X += v.X; }
    void SetActorScale3D(FVector) {}
    void Destroy() { Destroyed = true; }
};
struct AEidolonCharacter : AActor
{
    bool Out = false;
    bool IsDefeated() const { return Out; }
    AController* GetController() const { return &World.Controller; }
};
template<class T> T* Cast(AActor* actor) { return dynamic_cast<T*>(actor); }
bool IsValid(const AActor* actor) { return actor && !actor->Destroyed; }

#include "EidolonArenaEnemy.h"
AEidolonArenaEnemy::AEidolonArenaEnemy() = default;
void AEidolonArenaEnemy::OnLethalDamage() { CHECK(false); } // no objective credit at C7
struct AEidolonFirstDescentCrawler : AEidolonArenaEnemy
{
    using Super = AEidolonArenaEnemy;
    float TakeDamage(float, const FDamageEvent&, AController*, AActor*) override;
    bool WindupActive() const { return IsInWindup(); }
    float Cooldown() const { return RecoveryRemaining(); }
};

struct AEidolonAbyssFloorGameMode
{
    struct
    {
        AEidolonFirstDescentCrawler* Actor = nullptr;
        AEidolonFirstDescentCrawler* Get() const { return Actor; }
    } ActiveCrawler;
    UWorld* GetWorld() const { return &World; }
    bool IsActivePlayer(const AEidolonCharacter*) const;
    bool InPosition = true;
    int Deflected = 0, Hits = 0, Victories = 0;
};

// Proposed interception point. The real Tick has already checked the target,
// range and obstruction and started normal recovery. Never injure the attacker.
struct UGameplayStatics
{
    static AActor* GetPlayerCharacter(AActor*, int) { return World.Controller.Pawn; }
    static void ApplyDamage(AEidolonCharacter* target, float damage, AController*,
                            AEidolonArenaEnemy* source, void*)
    {
        auto& encounter = *World.Mode;
        CHECK(damage > 0);
        if (encounter.InPosition && !encounter.Deflected && encounter.IsActivePlayer(target)
            && source == encounter.ActiveCrawler.Get())
            ++encounter.Deflected;
        else
            ++encounter.Hits;
    }
};
void DefeatSignal::Broadcast(AEidolonArenaEnemy& source)
{
    auto& encounter = *World.Mode;
    if (&source != encounter.ActiveCrawler.Get()) return;
    CHECK(!source.Destroyed && source.GetHealth() == 0.f);
    ++encounter.Victories;
    encounter.ActiveCrawler.Actor = nullptr;
}
// The base TakeDamage override leaves three UE parameters unused.
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wunused-parameter"
#include "enemy.inc"
#pragma GCC diagnostic pop

int main(int argc, char** argv)
{
    CHECK(argc == 2);
    const std::string mode(argv[1]);
    AEidolonAbyssFloorGameMode encounter;
    AEidolonCharacter kael;
    AActor riven;
    AEidolonFirstDescentCrawler active, other;
    World.Mode = &encounter;
    World.Controller.Pawn = &kael;
    encounter.ActiveCrawler.Actor = &active;
    active.Configure("first_descent_crawler", 1, false);
    kael.Location = FVector(100);
    const float hp = active.GetHealth();
    const auto hit = [&](AActor* actor, AController* controller, AEidolonFirstDescentCrawler& enemy)
    {
        return enemy.TakeDamage(hp, {}, controller, actor);
    };
    AController stranger;
    auto* player = kael.GetController();
    kael.Out = true;
    CHECK(hit(&kael, player, active) == 0);
    kael.Out = false;
    CHECK(hit(&kael, player, other) == 0);
    CHECK(hit(&kael, &stranger, active) == 0);
    CHECK(hit(&riven, player, active) == 0);
    CHECK(active.GetHealth() == hp && encounter.Victories == 0);

    if (mode == "guard")
    {
        const auto bite = [&](double distance, double height, bool blocked)
        {
            constexpr float dt = 1.f / 60.f;
            kael.Location = FVector(100);
            int frames = 0;
            while (!active.WindupActive()) { active.Tick(dt); CHECK(++frames < 120); }
            const int contacts = encounter.Hits + encounter.Deflected;
            World.Blocked = blocked;
            kael.Location = FVector(distance, height);
            frames = 0;
            while (active.WindupActive())
            {
                CHECK(encounter.Hits + encounter.Deflected == contacts);
                active.Tick(dt);
                CHECK(++frames < 60);
            }
            CHECK(frames > 1 && active.Cooldown() > 0);
            CHECK(active.GetHealth() == hp && encounter.Victories == 0);
            return active.Cooldown();
        };
        bite(141, 0, false);
        bite(100, 180, false);
        bite(100, 0, true);
        CHECK(encounter.Deflected == 0 && encounter.Hits == 0);
        encounter.InPosition = false;
        const float recovery = bite(100, 0, false);
        CHECK(encounter.Hits == 1 && encounter.Deflected == 0);
        encounter.InPosition = true;
        CHECK(bite(140, 0, false) == recovery);
        CHECK(encounter.Deflected == 1 && encounter.Hits == 1);
        CHECK(bite(100, 0, false) == recovery);
        CHECK(encounter.Deflected == 1 && encounter.Hits == 2);
        std::cerr << "6 attacks, 1 deflection, recovery " << recovery << " s, enemy HP " << hp << '\n';
    }
    else CHECK(mode == "early");
    CHECK(hit(&kael, player, active) == hp);
    CHECK(active.Destroyed && !encounter.ActiveCrawler.Get());
    CHECK(hit(&kael, player, active) == 0);
    CHECK(encounter.Victories == 1);
    std::cout << "kael_defeated_active\n";
}
