using UnrealBuildTool;
public class LaGolaTarget : TargetRules {
	public LaGolaTarget(TargetInfo Target) : base(Target) {
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.V8;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.AddRange(new[] { "LaGola", "Eidolon" });
	}
}
