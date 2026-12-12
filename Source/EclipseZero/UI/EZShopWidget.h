// Eclipse Zero · Loja do mercador (aba LOJA do WorldInv do original): compra as 4 relíquias do dia e cápsulas de
// reparo; vende as relíquias do herói por 40% do valor. Moeda: células.

#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "EZShopWidget.generated.h"

class AEZNpcCharacter;
class UTextBlock;
class UVerticalBox;

UCLASS()
class ECLIPSEZERO_API UEZShopWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	void SetMerchant(AEZNpcCharacter* InMerchant);

	/** comprar_<i>, capsula, vender_<uid>, sair (também usado pelos testes). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Shop")
	void HandleButton(FName Payload);

	UFUNCTION(BlueprintPure, Category = "EZ|Shop")
	int32 CapsulePrice() const;

	UFUNCTION(BlueprintCallable, Category = "EZ|Shop")
	void Refresh();

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;

private:
	UPROPERTY(Transient) TObjectPtr<AEZNpcCharacter> Merchant;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> Header;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> Info;
	UPROPERTY(Transient) TObjectPtr<UVerticalBox> List;
};
