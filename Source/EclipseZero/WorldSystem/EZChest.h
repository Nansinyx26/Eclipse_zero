// Eclipse Zero · Baú das zonas (WORLD_ZONES[].chests do original): células, experiência e, em alguns, cura.
// Abre uma vez por personagem; o salvamento guarda os baús abertos pelo ChestId (zona + índice).

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WorldSystem/EZInteractable.h"
#include "EZChest.generated.h"

class UStaticMeshComponent;

UCLASS()
class ECLIPSEZERO_API AEZChest : public AActor, public IEZInteractable
{
	GENERATED_BODY()

public:
	AEZChest();

	virtual void BeginPlay() override;
	virtual void Interact_Implementation(APawn* InstigatorPawn) override;
	virtual FText GetInteractPrompt_Implementation() const override;

	UFUNCTION(BlueprintCallable, Category = "EZ|Chest")
	void SetOpenedVisual(bool bOpened);

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|Chest") TObjectPtr<UStaticMeshComponent> Mesh;
	/** Identificador estável (ex.: velmora_clareira_0) para o salvamento. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Chest") FName ChestId;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Chest") int32 Cells = 10;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Chest") int32 XP = 20;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Chest") bool bHeal = false;
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "EZ|Chest") bool bOpened = false;
};
