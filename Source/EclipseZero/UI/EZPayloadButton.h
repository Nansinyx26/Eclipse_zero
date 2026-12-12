// Eclipse Zero · Botão UMG que avisa com um identificador (menus montados em C++).

#pragma once

#include "CoreMinimal.h"
#include "Components/Button.h"
#include "EZPayloadButton.generated.h"

class UTextBlock;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FEZPayloadClicked, FName, Payload);

UCLASS()
class ECLIPSEZERO_API UEZPayloadButton : public UButton
{
	GENERATED_BODY()

public:
	UEZPayloadButton();

	/** Cria o texto do botão e guarda o identificador. Estilo do original (index.html): cantos arredondados,
	 *  contorno na cor do botão, fundo translúcido (bFilled = cheio, como o botão principal carmesim), texto em
	 *  maiúsculas espaçadas e realce ao passar o mouse. */
	void Setup(FName InPayload, const FText& Label, const FLinearColor& Color, int32 FontSize = 20, bool bFilled = false);

	UPROPERTY(BlueprintReadOnly, Category = "EZ|UI") FName Payload;
	UPROPERTY(BlueprintAssignable, Category = "EZ|UI") FEZPayloadClicked OnPayloadClicked;

private:
	UFUNCTION() void HandleClicked();
};
