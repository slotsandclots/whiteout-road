using UnrealBuildTool;

public class WhiteoutRoadTarget : TargetRules
{
	public WhiteoutRoadTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.V8;
		IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_9;
		ExtraModuleNames.Add("WhiteoutRoad");
	}
}
