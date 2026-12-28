using UnrealBuildTool;
public class SolenneRoom : ModuleRules
{
    public SolenneRoom(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PrivateDependencyModuleNames.AddRange(new[] { "UMG", "Slate", "SlateCore", "AudioMixer", "AudioMixerCore" });
        PublicDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "InputCore", "EnhancedInput", "HeadMountedDisplay", "PhysicsCore" });
    }
}
