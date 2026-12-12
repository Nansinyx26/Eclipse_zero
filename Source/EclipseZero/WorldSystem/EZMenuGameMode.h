// Eclipse Zero · Modo de jogo do menu principal (mapa L_MenuPrincipal): sem herói, só o menu com cursor.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/PlayerController.h"
#include "EZMenuGameMode.generated.h"

class UEZMainMenuWidget;

UCLASS()
class ECLIPSEZERO_API AEZMenuPlayerController : public APlayerController
{
	GENERATED_BODY()

public:
	UFUNCTION(BlueprintPure, Category = "EZ|Menu")
	UEZMainMenuWidget* GetMenuWidget() const { return MenuWidget; }

protected:
	virtual void BeginPlay() override;

private:
	UPROPERTY(Transient) TObjectPtr<UEZMainMenuWidget> MenuWidget;
};

UCLASS()
class ECLIPSEZERO_API AEZMenuGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	AEZMenuGameMode();
};
