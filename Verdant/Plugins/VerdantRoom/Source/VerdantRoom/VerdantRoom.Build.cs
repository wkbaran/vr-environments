using UnrealBuildTool;
public class VerdantRoom : ModuleRules
{
    public VerdantRoom(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PrivateDependencyModuleNames.AddRange(new[] { "UMG", "Slate", "SlateCore", "AudioMixer", "AudioMixerCore" });
        PublicDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "InputCore", "EnhancedInput", "HeadMountedDisplay", "PhysicsCore" });
    }
}
