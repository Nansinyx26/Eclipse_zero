// Eclipse Zero · Porta de prédio e passagem (PortaBairro e os 'gate' do original, js/mundo/bairro.js):
// "[E] Entrar · TAVERNA DO JAVALI DOURADO" leva o herói ao interior (escurece, muda de lugar, clareia);
// a saída do interior volta para a frente da porta. Casas fechadas respondem com a fala do morador.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WorldSystem/EZInteractable.h"
#include "EZDoor.generated.h"

UCLASS()
class ECLIPSEZERO_API AEZDoor : public AActor, public IEZInteractable
{
	GENERATED_BODY()

public:
	AEZDoor();

	virtual void Interact_Implementation(APawn* InstigatorPawn) override;
	virtual FText GetInteractPrompt_Implementation() const override;

	/** Nome do lugar (ex.: TAVERNA DO JAVALI DOURADO). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Door") FText Label;
	/** Verbo do aviso: Entrar, Sair... */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Door") FText Verb;
	/** Para onde vai (mundo) e para onde olha ao chegar. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Door") FVector Destination = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Door") float DestinationYaw = 0.f;
	/** Casa fechada: em vez de entrar, mostra esta fala. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Door", meta = (MultiLine = true)) FText LockedLine;
	/** Identificador do lugar de destino (aurora_taverna...), para testes e para a rotina. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Door") FName DestinationId;

	/** Leva um peão ao destino (sem o escurecimento: usado nos testes). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Door")
	void TravelNow(APawn* Pawn) const;
};
