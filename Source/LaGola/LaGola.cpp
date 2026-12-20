#include "Modules/ModuleManager.h"

#if PLATFORM_WINDOWS && WITH_EDITOR && !UE_BUILD_SHIPPING
namespace GolaCarichi { void Avvia(); void Ferma(); }

class FLaGolaModulo : public FDefaultGameModuleImpl
{
public:
    virtual void StartupModule() override
    {
        FDefaultGameModuleImpl::StartupModule();
        GolaCarichi::Avvia();
    }
    virtual void ShutdownModule() override
    {
        GolaCarichi::Ferma();
        FDefaultGameModuleImpl::ShutdownModule();
    }
};
#else
using FLaGolaModulo = FDefaultGameModuleImpl;
#endif
IMPLEMENT_PRIMARY_GAME_MODULE(FLaGolaModulo, LaGola, "LaGola");
