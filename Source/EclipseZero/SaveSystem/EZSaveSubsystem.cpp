#include "SaveSystem/EZSaveSubsystem.h"
#include "WorldSystem/EZTravelSubsystem.h"
#include "WorldSystem/EZWorldClock.h"

#include "Abilities/EZProgressionComponent.h"
#include "Characters/EZHeroCharacter.h"
#include "Characters/EZHeroDefinition.h"
#include "Combat/EZAttributeComponent.h"
#include "EclipseZero.h"
#include "Inventory/EZInventoryComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/PackageName.h"
#include "SaveSystem/EZSaveGame.h"
#include "WorldExpansion/EZWorldExpansionSettings.h"

bool UEZSaveSubsystem::SaveHero(AEZHeroCharacter* Hero, int32 Slot)
{
	if (!Hero || Slot < 0 || Slot >= NumSlots)
	{
		return false;
	}
	UEZSaveGame* Save = Cast<UEZSaveGame>(UGameplayStatics::CreateSaveGameObject(UEZSaveGame::StaticClass()));
	Save->SavedAt = FDateTime::Now();
	Save->HeroId = Hero->GetHeroDefinition() ? Hero->GetHeroDefinition()->HeroId : NAME_None;
	if (const UEZProgressionComponent* Prog = Hero->FindComponentByClass<UEZProgressionComponent>())
	{
		Save->Level = Prog->Level;
		Save->XP = Prog->XP;
		Save->SkillPoints = Prog->SkillPoints;
		Save->SkillLevels = Prog->SkillLevels;
	}
	if (const UEZAttributeComponent* Attr = Hero->FindComponentByClass<UEZAttributeComponent>())
	{
		Save->Health = Attr->Health;
		Save->Energy = Attr->Energy;
	}
	Save->MapPath = UGameplayStatics::GetCurrentLevelName(Hero, true);
	Save->Location = Hero->GetActorLocation();
	Save->Rotation = Hero->GetActorRotation();
	Save->CameraMode = static_cast<uint8>(Hero->GetCameraMode());
	Save->RemovedArmorPieces = Hero->GetRemovedArmorPieces();
	if (const UEZInventoryComponent* Inv = Hero->FindComponentByClass<UEZInventoryComponent>())
	{
		Save->Souls = Inv->Souls;
		Save->Items = Inv->Items;
		Save->Weapons = Inv->OwnedWeapons;
		Save->EquippedWeapon = Inv->EquippedWeapon;
		Save->Cells = Inv->Cells;
		Save->OpenedChests = Inv->OpenedChests;
		Save->Relics = Inv->Relics;
		Save->EquippedRelics = Inv->EquippedRelics;
		Save->Capsules = Inv->Capsules;
		Save->NextRelicUid = Inv->NextRelicUid;
		Save->WorldDay = Inv->WorldDay;
		Save->MerchantBought = Inv->MerchantBought;
		Save->Souls = 0;   // almas e células são a mesma moeda (Cells)
	}
	if (const UEZWorldClockSubsystem* Clock = Hero->GetWorld()->GetSubsystem<UEZWorldClockSubsystem>())
	{
		Save->WorldHour = Clock->GetHour();
	}
	if (const UEZTravelSubsystem* Travel = Hero->GetWorld()->GetSubsystem<UEZTravelSubsystem>())
	{
		Save->ActivatedPortals = Travel->ActivatedPortals;
	}

	// Reserva do salvamento anterior
	if (USaveGame* Previous = UGameplayStatics::LoadGameFromSlot(SlotName(Slot), 0))
	{
		UGameplayStatics::SaveGameToSlot(Previous, SlotName(Slot) + TEXT("_reserva"), 0);
	}
	const bool bOk = UGameplayStatics::SaveGameToSlot(Save, SlotName(Slot), 0);
	UE_LOG(LogEclipseZero, Log, TEXT("Salvamento %s: %s (nível %d, %d XP)."), *SlotName(Slot), bOk ? TEXT("ok") : TEXT("FALHOU"), Save->Level, Save->XP);
	return bOk;
}

UEZSaveGame* UEZSaveSubsystem::ReadSlot(int32 Slot) const
{
	UEZSaveGame* Save = Cast<UEZSaveGame>(UGameplayStatics::LoadGameFromSlot(SlotName(Slot), 0));
	if (!Save || Save->SaveVersion > UEZSaveGame::CurrentVersion)
	{
		// Arquivo danificado ou de versão futura: tenta a reserva
		Save = Cast<UEZSaveGame>(UGameplayStatics::LoadGameFromSlot(SlotName(Slot) + TEXT("_reserva"), 0));
		if (Save)
		{
			UE_LOG(LogEclipseZero, Warning, TEXT("Salvamento %s danificado: usando a reserva."), *SlotName(Slot));
		}
	}
	return Save;
}

bool UEZSaveSubsystem::HasSave(int32 Slot) const
{
	return UGameplayStatics::DoesSaveGameExist(SlotName(Slot), 0);
}

bool UEZSaveSubsystem::LoadIntoHero(AEZHeroCharacter* Hero, int32 Slot)
{
	UEZSaveGame* Save = Hero ? ReadSlot(Slot) : nullptr;
	if (!Save)
	{
		return false;
	}
	if (UEZProgressionComponent* Prog = Hero->FindComponentByClass<UEZProgressionComponent>())
	{
		Prog->RestoreState(Save->Level, Save->XP, Save->SkillPoints, Save->SkillLevels);
	}
	if (UEZAttributeComponent* Attr = Hero->FindComponentByClass<UEZAttributeComponent>())
	{
		Attr->Revive(1.f);
		Attr->Health = FMath::Clamp(Save->Health, 1.f, Attr->MaxHealth);
		Attr->Energy = FMath::Clamp(Save->Energy, 0.f, Attr->MaxEnergy);
	}
	if (UEZInventoryComponent* Inv = Hero->FindComponentByClass<UEZInventoryComponent>())
	{
		Inv->RestoreState(Save->Souls, Save->Items, Save->Weapons, Save->EquippedWeapon);   // v1: campos vazios
		Inv->Cells = Save->Cells + Save->Souls;   // salvamentos v2/v3 guardavam as almas à parte
		Inv->Souls = 0;
		Inv->OpenedChests = Save->OpenedChests;
		if (Save->SaveVersion >= 4)
		{
			Inv->Relics = Save->Relics;
			Inv->EquippedRelics = Save->EquippedRelics;
			Inv->Capsules = Save->Capsules;
			Inv->NextRelicUid = Save->NextRelicUid;
			Inv->WorldDay = Save->WorldDay;
			Inv->MerchantBought = Save->MerchantBought;
		}
		Inv->ApplyEquipmentStats();
	}
	if (UEZWorldClockSubsystem* Clock = Hero->GetWorld()->GetSubsystem<UEZWorldClockSubsystem>(); Clock && Save->SaveVersion >= 5)
	{
		Clock->SetHour(Save->WorldHour);
	}
	if (UEZTravelSubsystem* Travel = Hero->GetWorld()->GetSubsystem<UEZTravelSubsystem>(); Travel && Save->SaveVersion >= 6)
	{
		Travel->RestoreActivated(Save->ActivatedPortals);
	}
	if (Save->SaveVersion >= 7)
	{
		Hero->RestoreRemovedArmorPieces(Save->RemovedArmorPieces);
	}
	// Expansão do mundo (Fase 1): um salvamento feito em outro mapa (ex.: o clássico de 2 km, agora que o jogo abre o
	// mundo expandido de ~30 km) guarda uma posição que não vale aqui. Progresso, inventário e o resto continuam valendo; o herói
	// fica onde nasceu (PlayerStart). Salvamentos sem mapa (antigos) contam como do mapa clássico (Config).
	const FString SavedMap = Save->MapPath.IsEmpty()
		? FPackageName::GetShortName(GetDefault<UEZWorldExpansionSettings>()->ClassicWorldMap.GetLongPackageName())
		: Save->MapPath;
	const FString CurrentMap = UGameplayStatics::GetCurrentLevelName(Hero, true);
	if (SavedMap.Equals(CurrentMap, ESearchCase::IgnoreCase))
	{
		Hero->TeleportTo(Save->Location, Save->Rotation);
	}
	else
	{
		UE_LOG(LogEclipseZero, Log, TEXT("Salvamento do mapa %s carregado em %s: posição mantida no início."),
			*SavedMap, *CurrentMap);
	}
	Hero->SetCameraMode(static_cast<EEZCameraMode>(FMath::Min<uint8>(Save->CameraMode, 1)));
	UE_LOG(LogEclipseZero, Log, TEXT("Carregado %s: nível %d, %d XP."), *SlotName(Slot), Save->Level, Save->XP);
	return true;
}
