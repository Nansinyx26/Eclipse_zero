// Eclipse Zero · Viagem rápida e Retorno à Aurora.
// Portais: o original (js/world.js) ativa o portal da zona na primeira visita (state.portais) e o mapa de viagem
// lista os portais ativados + a cidade principal (sempre). Aqui: portais AEZPortal (sempre carregados no World
// Partition), lista salva no UEZSaveGame, viagem com escurecer azul e a proteção de queda segurando o herói até o chão
// carregar. Retorno à Aurora (js/mundo/cidade.js teleportar, tecla T): só fora de combate, canalização de 1,2 s que
// cancela ao andar, apanhar ou um inimigo chegar; clarão; chegada por uma coluna de luz. Custo e recarga pedidos pelo
// usuário (2026-11-29): 25 de energia, 90 s. Docs/sistemas/DOCUMENTACAO_PORTAIS_E_TELETRANSPORTE.md

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "EZTravelSubsystem.generated.h"

class AEZPortal;
class AEZLightColumn;

UCLASS()
class ECLIPSEZERO_API UEZTravelSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	// ---------------------------------------------------------------- portais
	UFUNCTION(BlueprintCallable, Category = "EZ|Travel")
	bool ActivatePortal(AEZPortal* Portal, bool bAnnounce = true);

	UFUNCTION(BlueprintPure, Category = "EZ|Travel")
	bool IsPortalActivated(FName ZoneId) const { return ActivatedPortals.Contains(ZoneId); }

	UFUNCTION(BlueprintPure, Category = "EZ|Travel")
	TArray<AEZPortal*> GetPortals() const;

	UFUNCTION(BlueprintPure, Category = "EZ|Travel")
	AEZPortal* FindPortal(FName ZoneId) const;

	UFUNCTION(BlueprintPure, Category = "EZ|Travel")
	AEZPortal* GetMainCityPortal() const;

	/** Destinos a partir de um portal: os ativados + a cidade principal (sempre), menos o de origem. */
	UFUNCTION(BlueprintPure, Category = "EZ|Travel")
	TArray<AEZPortal*> GetDestinations(const AEZPortal* From) const;

	/** Viaja até o portal do destino (escurece, leva, segura até o chão carregar, clareia). bInstant: sem escurecer. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Travel")
	bool TravelTo(APawn* Pawn, FName DestinationId, bool bInstant = false);

	UFUNCTION(BlueprintPure, Category = "EZ|Travel")
	bool IsTraveling() const { return bTraveling; }

	// ---------------------------------------------------------------- Retorno à Aurora
	/** Vazio = pode; senão, o motivo (mostrado ao jogador). */
	UFUNCTION(BlueprintPure, Category = "EZ|Travel")
	FText CanReturnToAurora(APawn* Pawn) const;

	UFUNCTION(BlueprintCallable, Category = "EZ|Travel")
	bool StartReturnToAurora(APawn* Pawn);

	UFUNCTION(BlueprintCallable, Category = "EZ|Travel")
	void CancelReturn(const FText& Reason);

	/** Fração da canalização (0–1); -1 = não está canalizando. */
	UFUNCTION(BlueprintPure, Category = "EZ|Travel")
	float GetReturnChannelFraction() const;

	UFUNCTION(BlueprintPure, Category = "EZ|Travel")
	float GetReturnCooldownRemaining() const;

	/** Zera a recarga (testes). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Travel")
	void ResetReturnCooldown() { NextReturnTime = 0.0; }

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Travel") float ReturnEnergyCost = 25.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Travel") float ReturnCooldown = 90.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Travel") float ReturnChannelTime = 3.0f;   // 0,8 preparação + 1,6 carga + 0,6 portal (refinamento AAA)
	/** Inimigo vivo a menos desta distância (cm) = em combate (o original: inimigo acordado por perto). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Travel") float CombatRadius = 1500.f;

	/** Portais ativados (ids das zonas), salvos no UEZSaveGame. */
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "EZ|Travel") TArray<FName> ActivatedPortals;

	UFUNCTION(BlueprintCallable, Category = "EZ|Travel")
	void RestoreActivated(const TArray<FName>& Ids) { ActivatedPortals = Ids; }

private:
	bool EnemiesNear(const APawn* Pawn) const;
	void FinishReturn();
	void Message(APawn* Pawn, const FText& Text, const FLinearColor& Color, float Seconds = 2.5f) const;

	bool bTraveling = false;
	TWeakObjectPtr<APawn> ChannelPawn;
	float ChannelTime = -1.f;
	float ChannelHealth = 0.f;
	FVector ChannelStart = FVector::ZeroVector;
	double NextReturnTime = 0.0;
	UPROPERTY(Transient) TObjectPtr<AEZLightColumn> ChannelFx;
	/** Camadas azuis da conjuração (runas, cristais, energia atraída) — AEZPowerFx. */
	UPROPERTY(Transient) TObjectPtr<class AEZPowerFx> ChannelPowerFx;
};
