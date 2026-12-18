using UnrealBuildTool;
public class LaGola : ModuleRules {
	public LaGola(ReadOnlyTargetRules Target) : base(Target) {
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		bUseUnity = false;   // helper statici di una lettera (P, C, N, R, W) in più .cpp: senza unity build non si scontrano
		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "InputCore", "EnhancedInput", "UMG", "Slate", "SlateCore", "NavigationSystem", "AIModule", "ProceduralMeshComponent", "RenderCore", "RHI", "Json", "HairStrandsCore", "CascadeRuntime" });   // (20 nov) capelli e sopracciglia MetaHuman (UGroomComponent)
	}
}
