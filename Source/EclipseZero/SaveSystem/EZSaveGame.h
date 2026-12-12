// Eclipse Zero · Salvamento (equivalente ao SaveSys de js/save.js: espaços, versão e reserva).
// Guarda herói, progressão, vida/energia, mapa, posição e câmera. Inventário e missões entram nas
// fases deles com campos novos e versão maior (os antigos continuam carregando).
// Formato pensado para sincronizar PC ↔ Android no futuro: só dados, sem referências a assets.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "Inventory/EZRelics.h"
#include "EZSaveGame.generated.h"

UCLASS()
class ECLIPSEZERO_API UEZSaveGame : public USaveGame
{
	GENERATED_BODY()

public:
	/** 1: herói, progressão, posição · 2: + inventário (almas, itens, armas, arma equipada) · 3: + células, baús abertos. */
	static constexpr int32 CurrentVersion = 7;   // 4: + relíquias, cápsulas, dia do mundo, estoque comprado · 5: + hora do mundo · 6: + portais · 7: + peças de armadura tiradas

	UPROPERTY() int32 SaveVersion = CurrentVersion;
	UPROPERTY() FDateTime SavedAt;
	UPROPERTY() FName HeroId;
	UPROPERTY() int32 Level = 1;
	UPROPERTY() int32 XP = 0;
	UPROPERTY() int32 SkillPoints = 0;
	UPROPERTY() TMap<FName, int32> SkillLevels;
	UPROPERTY() float Health = 100.f;
	UPROPERTY() float Energy = 100.f;
	UPROPERTY() FString MapPath;
	UPROPERTY() FVector Location = FVector::ZeroVector;
	UPROPERTY() FRotator Rotation = FRotator::ZeroRotator;
	UPROPERTY() uint8 CameraMode = 0;
	UPROPERTY() int32 Souls = 0;
	UPROPERTY() TMap<FName, int32> Items;
	UPROPERTY() TArray<FName> Weapons;
	UPROPERTY() FName EquippedWeapon;
	UPROPERTY() int32 Cells = 0;
	UPROPERTY() TArray<FName> OpenedChests;
	UPROPERTY() TArray<FEZRelic> Relics;
	UPROPERTY() TArray<int32> EquippedRelics;
	UPROPERTY() int32 Capsules = 1;
	UPROPERTY() int32 NextRelicUid = 1;
	UPROPERTY() int32 WorldDay = 1;
	UPROPERTY() TArray<FName> MerchantBought;
	UPROPERTY() float WorldHour = 9.f;
	UPROPERTY() TArray<FName> ActivatedPortals;
	/** Peças da armadura tiradas no inventário (nome da malha). */
	UPROPERTY() TArray<FName> RemovedArmorPieces;
};
