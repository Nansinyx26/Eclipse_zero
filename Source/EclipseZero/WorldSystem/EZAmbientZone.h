#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EZAmbientZone.generated.h"

class UBoxComponent;

/**
 * Zona de ambiente fechado (cidades subterrâneas, cavernas, masmorras). Enquanto a câmera do jogador está dentro da
 * caixa, desliga a neblina de altura do mundo aberto (que cresce exponencialmente abaixo do nível do mar e vira uma
 * parede cinza a −250 m) e marca o lugar como abrigado (o clima não chove/neva aqui: IsPlayerSheltered).
 * Original (docs/ESTRUTURAS_E_MUNDO.md §4): "a luz não segue o sol; não chove; a neblina vira o vapor dos dutos".
 */
UCLASS()
class ECLIPSEZERO_API AEZAmbientZone : public AActor
{
	GENERATED_BODY()

public:
	AEZAmbientZone();

	virtual void Tick(float DeltaSeconds) override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|Ambiente")
	TObjectPtr<UBoxComponent> Zone;

	/** Desliga a neblina de altura global dentro da zona. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Ambiente")
	bool bDisableHeightFog = true;

	/** Nome do lugar (testes, HUD). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Ambiente")
	FText PlaceName;

	UFUNCTION(BlueprintPure, Category = "EZ|Ambiente")
	bool IsPlayerInside() const { return bInside; }

	/** Algum AEZAmbientZone abriga o jogador agora (para o clima: sem chuva/neve). */
	UFUNCTION(BlueprintPure, Category = "EZ|Ambiente", meta = (WorldContext = "WorldContextObject"))
	static bool IsPlayerSheltered(const UObject* WorldContextObject);

private:
	void Apply(bool bEnter);
	bool bInside = false;
	TArray<TWeakObjectPtr<class UExponentialHeightFogComponent>> HiddenFogs;
};
