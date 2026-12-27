using UnrealBuildTool;

public class WhiteoutRoad : ModuleRules
{
	public WhiteoutRoad(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "InputCore", "CinematicCamera", "AssetRegistry", "HairStrandsCore", "MeshDescription", "StaticMeshDescription" });
		PrivateDependencyModuleNames.AddRange(new string[] { "ApplicationCore", "Slate", "SlateCore", "RHI", "ImageCore" });
	}
}
