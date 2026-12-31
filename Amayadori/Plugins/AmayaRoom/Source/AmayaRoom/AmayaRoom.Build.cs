using UnrealBuildTool;
public class AmayaRoom : ModuleRules
{
    public AmayaRoom(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PrivateDependencyModuleNames.AddRange(new[] { "UMG", "Slate", "SlateCore", "AudioMixer", "AudioMixerCore", "RHI" });
        PublicDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "InputCore", "EnhancedInput", "HeadMountedDisplay", "PhysicsCore" });
    }
}
