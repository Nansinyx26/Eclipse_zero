// Eclipse Zero · Menu principal (UMG em C++): NOVO JOGO (escolha do herói), CONTINUAR (último salvamento), SAIR.
// Os heróis seguem o desbloqueio do original (characters.js): Kael e Orion desde o início; Lyra, Drakos e Sera
// pelos capítulos da campanha (Fase 11 grava esse progresso).

#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "EZMainMenuWidget.generated.h"

class UPanelWidget;
class UTextBlock;
class UEZPayloadButton;

UCLASS()
class ECLIPSEZERO_API UEZMainMenuWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	static const TCHAR* GameMapPath;

	/** Ação de um botão (também usada pelos testes): novo, continuar, metahuman, sair, voltar ou heroi_<id>. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Menu")
	void HandleButton(FName Payload);

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	/** Testes automáticos da build: -EZHero=<id> inicia com o herói; -EZContinue usa o Continuar. */
	virtual void NativeConstruct() override;

private:
	UEZPayloadButton* AddButton(UPanelWidget* Parent, FName Payload, const FText& Label, const FLinearColor& Color, int32 FontSize = 22, bool bFilled = false);
	void StartGame(FName HeroId, int32 LoadSlot);

	UPROPERTY(Transient) TObjectPtr<UPanelWidget> MainBox;
	UPROPERTY(Transient) TObjectPtr<UPanelWidget> HeroBox;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> InfoText;
};
