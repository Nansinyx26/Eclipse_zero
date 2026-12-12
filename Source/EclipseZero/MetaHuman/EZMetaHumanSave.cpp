#include "MetaHuman/EZMetaHumanSave.h"

#include "EclipseZero.h"
#include "Kismet/GameplayStatics.h"

const TCHAR* UEZMetaHumanSave::SlotName = TEXT("EZ_PerfilMetaHuman");

bool UEZMetaHumanSave::SaveProfile(const FEZMetaHumanProfile& InProfile)
{
	UEZMetaHumanSave* Save = Cast<UEZMetaHumanSave>(UGameplayStatics::CreateSaveGameObject(UEZMetaHumanSave::StaticClass()));
	Save->SavedAt = FDateTime::Now();
	Save->Profile = InProfile;
	const bool bOk = UGameplayStatics::SaveGameToSlot(Save, SlotName, 0);
	UE_LOG(LogEclipseZero, Log, TEXT("Perfil MetaHuman '%s' salvo: %s"), *InProfile.Name, bOk ? TEXT("ok") : TEXT("FALHOU"));
	return bOk;
}

bool UEZMetaHumanSave::LoadProfile(FEZMetaHumanProfile& OutProfile)
{
	const UEZMetaHumanSave* Save = Cast<UEZMetaHumanSave>(UGameplayStatics::LoadGameFromSlot(SlotName, 0));
	if (!Save)
	{
		return false;
	}
	OutProfile = Save->Profile;
	return OutProfile.IsValid();
}
