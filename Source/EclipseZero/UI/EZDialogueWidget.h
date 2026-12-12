// Eclipse Zero · Conversa com um morador (js/mundo/dialogo.js): saudação, temas (pergunta → resposta), rumores, sair.

#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "EZDialogueWidget.generated.h"

class AEZNpcCharacter;
class UTextBlock;
class UVerticalBox;

UCLASS()
class ECLIPSEZERO_API UEZDialogueWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	void SetNpc(AEZNpcCharacter* InNpc);

	/** tema_<n>, rumor_<n> ou sair (também usado pelos testes). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Dialogue")
	void HandleButton(FName Payload);

	UFUNCTION(BlueprintPure, Category = "EZ|Dialogue")
	FText GetCurrentText() const;

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;

private:
	void RebuildOptions();

	UPROPERTY(Transient) TObjectPtr<AEZNpcCharacter> Npc;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> NameText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> BodyText;
	UPROPERTY(Transient) TObjectPtr<UVerticalBox> Options;
};
