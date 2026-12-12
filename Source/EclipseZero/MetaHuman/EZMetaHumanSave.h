// Eclipse Zero · Salvamento do personagem MetaHuman criado pelo jogador (espaço próprio: EZ_PerfilMetaHuman).

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "MetaHuman/EZMetaHumanTypes.h"
#include "EZMetaHumanSave.generated.h"

UCLASS()
class ECLIPSEZERO_API UEZMetaHumanSave : public USaveGame
{
	GENERATED_BODY()

public:
	UPROPERTY() int32 Version = 1;
	UPROPERTY() FDateTime SavedAt;
	UPROPERTY() FEZMetaHumanProfile Profile;

	UFUNCTION(BlueprintCallable, Category = "EZ|MetaHuman")
	static bool SaveProfile(const FEZMetaHumanProfile& InProfile);

	/** Falso se não há perfil salvo. */
	UFUNCTION(BlueprintCallable, Category = "EZ|MetaHuman")
	static bool LoadProfile(FEZMetaHumanProfile& OutProfile);

	static const TCHAR* SlotName;
};
