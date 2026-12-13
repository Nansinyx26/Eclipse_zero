// Copyright Epic Games, Inc. All Rights Reserved.

using UnrealBuildTool;

public class EclipseZero : ModuleRules
{
	public EclipseZero(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
	
		// Includes relativos à raiz do módulo (ex.: "Characters/EZHeroCharacter.h"): o código fica em pastas por sistema
		PublicIncludePaths.Add(ModuleDirectory);

		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "InputCore", "EnhancedInput", "AIModule", "UMG" });

		PrivateDependencyModuleNames.AddRange(new string[] { "Slate", "SlateCore", "HairStrandsCore", "MeshDescription", "SkeletalMeshDescription", "ProceduralMeshComponent", "Niagara", "Landscape", "DynamicWind", "ChaosCloth", "ClothingSystemRuntimeInterface" });

		// Ferramentas de construção do mundo (só no editor): criação de paisagem (WorldSystem/EZWorldLibrary)
		if (Target.bBuildEditor)
		{
			PrivateDependencyModuleNames.AddRange(new string[] { "UnrealEd" });
			// Tecido nas peças de armadura (Armor/EZClothLibrary): criar roupa a partir da seção, mapas de peso
			PrivateDependencyModuleNames.AddRange(new string[] { "ClothingSystemEditorInterface", "ClothingSystemRuntimeCommon", "ClothingSystemRuntimeInterface", "SkeletalMeshEditor", "ChaosCloth" });
		// Fase 1 (2026-12-12): UEZWorldExpansionSettings (WorldExpansion/) herda de UDeveloperSettings
		PrivateDependencyModuleNames.Add("DeveloperSettings");

		}

		// Uncomment if you are using Slate UI
		// PrivateDependencyModuleNames.AddRange(new string[] { "Slate", "SlateCore" });
		
		// Uncomment if you are using online features
		// PrivateDependencyModuleNames.Add("OnlineSubsystem");

		// To include OnlineSubsystemSteam, add it to the plugins section in your uproject file with the Enabled attribute set to true
	}
}
