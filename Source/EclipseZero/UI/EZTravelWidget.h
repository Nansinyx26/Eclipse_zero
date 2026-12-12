// Eclipse Zero · Painel de VIAGEM RÁPIDA (o mapa em modo viagem do original, js/world.js: lista os portais ativados e
// a cidade principal; Enter viaja). Aberto pelo portal ([E] Viajar). Mostra nome, região e nível de cada destino e
// pede confirmação antes de partir.

#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "EZTravelWidget.generated.h"

class AEZPortal;
class UTextBlock;
class UVerticalBox;

UCLASS()
class ECLIPSEZERO_API UEZTravelWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	void SetOrigin(AEZPortal* InOrigin);

	/** dest_<zona>, confirmar, voltar, sair (também usado pelos testes). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Travel")
	void HandleButton(FName Payload);

	UFUNCTION(BlueprintCallable, Category = "EZ|Travel")
	void Refresh();

	/** Ids dos destinos listados (testes). */
	UFUNCTION(BlueprintPure, Category = "EZ|Travel")
	TArray<FName> GetListedDestinations() const { return Listed; }

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;

private:
	UPROPERTY(Transient) TObjectPtr<AEZPortal> Origin;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> Header;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> Info;
	UPROPERTY(Transient) TObjectPtr<UVerticalBox> List;
	FName Pending;
	TArray<FName> Listed;
};
