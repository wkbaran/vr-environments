#include "Modules/ModuleManager.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

// Opt-in at process launch. Never change the normal VR baseline or user settings.
class FSiderealRoomModule final : public FDefaultModuleImpl
{
public:
    virtual void StartupModule() override
    {
        if (!FParse::Param(FCommandLine::Get(), TEXT("SiderealQuiet"))) return;
        auto Apply = [](const TCHAR* Key, int32 Value)
        {
            if (IConsoleVariable* C = IConsoleManager::Get().FindConsoleVariable(Key))
            {
                C->Set(Value, ECVF_SetByCode);
                UE_LOG(LogTemp, Display, TEXT("Sidereal Quiet %s = %d"), Key, C->GetInt());
            }
            else { UE_LOG(LogTemp, Warning, TEXT("Sidereal missing %s"), Key); }
        };
        Apply(TEXT("r.VRS.Enable"),1);
        Apply(TEXT("xr.VRS.FoveationLevel"),3);
        Apply(TEXT("xr.VRS.DynamicFoveation"),0);
        Apply(TEXT("r.VRS.ContrastAdaptiveShading"),0);
        Apply(TEXT("r.SceneColorFormat"),3);
        Apply(TEXT("r.ShadowQuality"),0);
        Apply(TEXT("r.BloomQuality"),0);
        Apply(TEXT("r.SeparateTranslucency"),0);
        Apply(TEXT("r.Tonemapper.Quality"),0);
        Apply(TEXT("r.TranslucencyLightingVolume"),0);
    }
};
IMPLEMENT_MODULE(FSiderealRoomModule, SiderealRoom)
