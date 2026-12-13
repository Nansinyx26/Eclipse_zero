// Eclipse Zero · Expansão do mundo: ver EZWorldExpansionSettings.h.

#include "WorldExpansion/EZWorldExpansionSettings.h"

#include "EclipseZero.h"
#include "Misc/PackageName.h"

UEZWorldExpansionSettings::UEZWorldExpansionSettings()
{
	// valores padrão; o DefaultGame.ini ([/Script/EclipseZero.EZWorldExpansionSettings]) pode trocar qualquer um
	ExpandedWorldMap = FSoftObjectPath(TEXT("/Game/EclipseZero/Maps/L_Eclipse_Mundo_30k.L_Eclipse_Mundo_30k"));
	ClassicWorldMap = FSoftObjectPath(TEXT("/Game/EclipseZero/Maps/L_Eclipse_Mundo.L_Eclipse_Mundo"));
}

FString UEZWorldExpansionSettings::GetGameMapPackage()
{
	const UEZWorldExpansionSettings* Settings = GetDefault<UEZWorldExpansionSettings>();
	const FString Classic = Settings->ClassicWorldMap.GetLongPackageName();
	if (!Settings->bEnableWorldExpansion)
	{
		return Classic;
	}
	const FString Expanded = Settings->ExpandedWorldMap.GetLongPackageName();
	// mapa expandido ainda não criado (ou fora da build): volta ao clássico em vez de abrir um mapa que não existe
	if (Expanded.IsEmpty() || !FPackageName::DoesPackageExist(Expanded))
	{
		UE_LOG(LogEclipseZero, Warning, TEXT("Expansão do mundo ligada, mas o mapa '%s' não existe: abrindo '%s'."),
			*Expanded, *Classic);
		return Classic;
	}
	return Expanded;
}
