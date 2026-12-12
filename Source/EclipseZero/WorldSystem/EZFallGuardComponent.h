#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "EZFallGuardComponent.generated.h"

class ACharacter;

/**
 * Proteção contra cair do mapa (mundo com World Partition).
 *
 * 1. Ao nascer e depois de qualquer teleporte (save, porta, renascer: detectado como salto grande num quadro), segura o
 *    personagem parado até a célula do chão carregar e um traço achar o piso; então pousa no chão.
 * 2. Caindo sem nada embaixo porque a área ainda não carregou: congela no ar até carregar.
 * 3. Atravessou o chão (terreno acima, nada abaixo), queda longa demais ou afundou fundo na água: resgata para o último
 *    ponto seguro em que esteve andando no chão.
 */
UCLASS(ClassGroup = (EclipseZero), meta = (BlueprintSpawnableComponent))
class ECLIPSEZERO_API UEZFallGuardComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UEZFallGuardComponent();

	/** Segura o personagem até o chão carregar (chame depois de um teleporte; teleportes longos já são detectados). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Queda")
	void HoldUntilGrounded();

	/** Leva ao último ponto seguro e segura até pousar. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Queda")
	void RescueToSafeLocation(const FString& Reason);

	UFUNCTION(BlueprintPure, Category = "EZ|Queda")
	bool IsHolding() const { return bHolding; }

	UFUNCTION(BlueprintPure, Category = "EZ|Queda")
	FVector GetLastSafeLocation() const { return LastSafeLocation; }

	UFUNCTION(BlueprintPure, Category = "EZ|Queda")
	int32 GetRescueCount() const { return RescueCount; }

	/** Distância percorrida num quadro que conta como teleporte (cm). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Queda")
	float TeleportDistance = 2000.f;

	/** Raio da área que precisa estar carregada em volta do personagem antes de soltar (cm). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Queda")
	float StreamingRadius = 5000.f;

	/** Queda livre mais longa aceita antes do resgate (s). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Queda")
	float MaxFallSeconds = 8.f;

	/** Quanto abaixo do último ponto seguro, nadando, conta como afundando (cm). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Queda")
	float MaxSinkDepth = 2500.f;

	/** Segurando por mais que isto sem achar chão (com a área carregada): resgata (s). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Queda")
	float MaxHoldSeconds = 8.f;

protected:
	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	ACharacter* GetCharacter() const;
	bool IsAreaStreamed(const FVector& Location) const;
	bool TraceGround(const FVector& From, float Up, float Down, FVector& OutGround) const;
	void Freeze();
	void Release(const FVector& Ground);

	bool bHolding = false;
	bool bHasSafe = false;
	float HoldTime = 0.f;
	float FallTime = 0.f;
	float SafeTimer = 0.f;
	int32 RescueCount = 0;
	FVector LastLocation = FVector::ZeroVector;
	FVector LastSafeLocation = FVector::ZeroVector;
	FRotator LastSafeRotation = FRotator::ZeroRotator;
};
