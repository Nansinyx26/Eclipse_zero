// Eclipse Zero · Algo com que o herói interage (E / F, como "Conversar com NPCs" do original): NPCs, baús, terminais.

#pragma once

#include "CoreMinimal.h"
#include "UObject/Interface.h"
#include "EZInteractable.generated.h"

UINTERFACE(MinimalAPI, BlueprintType)
class UEZInteractable : public UInterface
{
	GENERATED_BODY()
};

class ECLIPSEZERO_API IEZInteractable
{
	GENERATED_BODY()

public:
	UFUNCTION(BlueprintNativeEvent, Category = "EZ|Interaction")
	void Interact(APawn* Instigator);

	/** Texto do aviso perto do objeto (ex.: "[E] Conversar com BENTO"). */
	UFUNCTION(BlueprintNativeEvent, Category = "EZ|Interaction")
	FText GetInteractPrompt() const;
};
