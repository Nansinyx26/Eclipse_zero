// Eclipse Zero · Modo de jogo do mundo: herói e controlador do Eclipse Zero.
// Opções de viagem do menu: ?Hero=<id> escolhe a ficha (DA_Hero_<Id>); "Continuar" aplica o salvamento.
// O Blueprint BP_EZGameMode (Content/EclipseZero/Blueprints/Core) define o herói padrão.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "EZGameMode.generated.h"

UCLASS()
class ECLIPSEZERO_API AEZGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	AEZGameMode();

	virtual void InitGame(const FString& MapName, const FString& Options, FString& ErrorMessage) override;
	virtual APawn* SpawnDefaultPawnFor_Implementation(AController* NewPlayer, AActor* StartSpot) override;

private:
	FString HeroOption;
};
