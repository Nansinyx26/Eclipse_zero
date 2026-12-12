// Eclipse Zero · Tipos de dados do combate.
// As linhas vêm das tabelas do jogo web, extraídas por Tools/Extracao/extrair_dados_web.mjs e importadas por
// Tools/Import/importar_dados_combate.py. Distâncias e velocidades já chegam em cm (34 unidades web = 1 m).

#pragma once

#include "CoreMinimal.h"
#include "Engine/DataTable.h"
#include "EZCombatTypes.generated.h"

class UAnimSequence;
class USkeletalMesh;

UENUM(BlueprintType)
enum class EEZHitShape : uint8
{
	Arc,      // cone: Range e meio-ângulo ArcHalfAngle (rad), com tolerância pelo raio do alvo
	Circle,   // círculo de Radius, deslocado Offset para a frente
	Capsule,  // segmento de Length para a frente, com meia-largura Width
};

UENUM(BlueprintType)
enum class EEZTeam : uint8
{
	Heroes,
	Enemies,
	Neutral,
};

/** Um golpe de ATTACKS (js/combat.js). */
USTRUCT(BlueprintType)
struct ECLIPSEZERO_API FEZAttackDef : public FTableRowBase
{
	GENERATED_BODY()

	/** Nome mostrado na tela (golpes sem nome no original ficam vazios). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FText DisplayName;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Windup = 0.06f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Active = 0.09f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Recovery = 0.2f;
	/** Fração da recuperação a partir da qual o próximo golpe pode encadear. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float ChainFrac = 0.12f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) EEZHitShape Shape = EEZHitShape::Arc;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Range = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float ArcHalfAngle = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Radius = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Offset = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Length = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Width = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Damage = 10.f;
	/** Empurrão (cm/s), elevação (cm/s) e atordoamento (s). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Knockback = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Launch = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Stun = 0.f;
	/** Avanço do atacante durante a preparação e a fase ativa (cm/s). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Lunge = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Hitstop = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Shake = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 MultiHit = 1;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Rehit = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Fury = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bHeavy = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bHeavyType = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bLight = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bChargeable = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bThrust = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bRadialKnockback = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bNoHit = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bAbility = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bBreaksShield = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bAlwaysCrit = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bCounter = false;
	/** Projétil disparado (arrow, bolt...) — vazio = golpe corpo a corpo. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName Projectile;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FLinearColor Color = FLinearColor::White;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FLinearColor CoreColor = FLinearColor::White;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName Sound;
};

/** Uma sequência de CHARACTER_COMBOS / TECH_UPGRADES / janela da esquiva (sequência começando com D). */
USTRUCT(BlueprintType)
struct ECLIPSEZERO_API FEZComboRow : public FTableRowBase
{
	GENERATED_BODY()

	/** kael, lyra, drakos, sera, orion, orion_pistol. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName Style;
	/** L = leve, H = pesado, D = logo depois da esquiva (ex.: "LLH", "DL"). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FString Sequence;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName AttackId;
	/** Habilidade (nível > 0) ou evolução exigida; vazio = sempre liberado. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName RequiredUnlock;
	/** Linha de TECH_UPGRADES: tem prioridade sobre o golpe da tabela quando liberada. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bTechUpgrade = false;
};

/** Um inimigo: ENEMY_TYPES (js/enemies.js) ou uma variante de js/mundo/variantes.js. */
USTRUCT(BlueprintType)
struct ECLIPSEZERO_API FEZEnemyDef : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly) FText DisplayName;
	/** Tipo base do comportamento: rastejador, legionario, drone, sacerdote, cacador. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName BaseType;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float MaxHealth = 32.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Radius = 38.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Speed = 300.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Mass = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Damage = 8.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 Score = 50;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 SoulsMin = 1;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 SoulsMax = 2;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float OrbChance = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Height = 88.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float StunMult = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bMech = false;
	/** Experiência ao derrotar (XP_ENEMY de js/progression.js). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 XP = 14;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<FName> Traits;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FLinearColor GlowColor = FLinearColor::Red;
};

/** Resultado de um golpe aplicado num alvo. */
USTRUCT(BlueprintType)
struct ECLIPSEZERO_API FEZHitResult
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly) TObjectPtr<AActor> Target = nullptr;
	UPROPERTY(BlueprintReadOnly) float Damage = 0.f;
	UPROPERTY(BlueprintReadOnly) bool bCritical = false;
	UPROPERTY(BlueprintReadOnly) bool bKilled = false;
	UPROPERTY(BlueprintReadOnly) FName AttackId;
};
