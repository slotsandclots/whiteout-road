using UnrealBuildTool;

public class WhiteoutRoadEditorTarget : TargetRules
{
	public WhiteoutRoadEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.V8;
		IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_9;
		ExtraModuleNames.Add("WhiteoutRoad");
	}
}
