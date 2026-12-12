// Eclipse Zero · Barra dos poderes do Kael no HUD (embaixo, no centro): 1–4 (UEZAbilityComponent) e T (Retorno à
// Aurora, UEZTravelSubsystem). Cada quadrinho é o ÍCONE azul do poder (direção de arte do usuário, 2026-11-29) com a
// tecla num canto, o custo de energia no outro, a sigla e o nome embaixo; na recarga o ícone escurece e mostra os
// segundos, sem energia fica azulado com o custo em vermelho, bloqueado fica cinza. O Retorno fica separado dos
// poderes de combate. Montada em C++ como os outros painéis.

#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "EZAbilityBarWidget.generated.h"

class UBorder;
class UImage;
class UTextBlock;

UCLASS()
class ECLIPSEZERO_API UEZAbilityBarWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Texto do estado de cada espaço (testes): "pronto", "recarga 3", "sem energia", "bloqueado", "canalizando". */
	UFUNCTION(BlueprintPure, Category = "EZ|UI")
	TArray<FString> GetSlotStates() const { return States; }

	/** Quantos quadrinhos já mostram o ícone (testes). */
	UFUNCTION(BlueprintPure, Category = "EZ|UI")
	int32 GetIconCount() const;

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

private:
	struct FSlotUI
	{
		UBorder* Frame = nullptr;
		UImage* Icon = nullptr;
		UBorder* Shade = nullptr;
		UTextBlock* Key = nullptr;
		UTextBlock* Cost = nullptr;
		UTextBlock* Center = nullptr;
		UTextBlock* Emblem = nullptr;
		UTextBlock* Name = nullptr;
		bool bIcon = false;
	};
	TArray<FSlotUI> Slots;
	TArray<FString> States;
	float Accum = 1.f;
};
