using UnrealBuildTool;
public class LaGolaEditorTarget : TargetRules {
	public LaGolaEditorTarget(TargetInfo Target) : base(Target) {
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.V7;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.AddRange(new[] { "LaGola", "Eidolon" });
	}
}
