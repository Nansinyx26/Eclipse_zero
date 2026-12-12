// Eclipse Zero · Salvar e carregar o herói (5 espaços como no original; espaço 0 = salvamento rápido).
// Antes de gravar, o arquivo anterior vira a reserva "<espaço>_reserva" (como eclipse_zero_*_reserva).

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "EZSaveSubsystem.generated.h"

class AEZHeroCharacter;
class UEZSaveGame;

UCLASS()
class ECLIPSEZERO_API UEZSaveSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	static constexpr int32 NumSlots = 5;

	UFUNCTION(BlueprintPure, Category = "EZ|Save")
	static FString SlotName(int32 Slot) { return FString::Printf(TEXT("EZ_Espaco_%d"), Slot); }

	UFUNCTION(BlueprintCallable, Category = "EZ|Save")
	bool SaveHero(AEZHeroCharacter* Hero, int32 Slot = 0);

	/** Aplica o salvamento no herói (mesmo mapa). Retorna false se não houver ou estiver danificado. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Save")
	bool LoadIntoHero(AEZHeroCharacter* Hero, int32 Slot = 0);

	UFUNCTION(BlueprintPure, Category = "EZ|Save")
	bool HasSave(int32 Slot = 0) const;

	UFUNCTION(BlueprintCallable, Category = "EZ|Save")
	UEZSaveGame* ReadSlot(int32 Slot) const;

	/** Pedido do menu (Continuar): o herói aplica o salvamento ao entrar no mundo. */
	UPROPERTY(BlueprintReadWrite, Category = "EZ|Save")
	int32 PendingLoadSlot = -1;
};
