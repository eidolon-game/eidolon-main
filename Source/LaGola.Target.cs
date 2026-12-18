using UnrealBuildTool;
public class LaGolaTarget : TargetRules {
	public LaGolaTarget(TargetInfo Target) : base(Target) {
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.V7;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.AddRange(new[] { "LaGola", "Eidolon" });
	}
}
