// Eclipse Zero · Inimigo. Atributos de DT_Enemies (ENEMY_TYPES + variantes do jogo web), escalados pelo
// nível como no original (vida +16%, dano +10%, velocidade +3%, agressividade +6% por nível).
// Comportamento "rastejador" (Crawler de js/enemies.js, usado pelos lobos): cerca o herói, pede ficha
// ao diretor, avisa (0,42 s), dá o bote (300 u/s por 0,12 s), recupera (0,42 s) e às vezes recua.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "Combat/EZCombatTypes.h"
#include "Combat/EZHittable.h"
#include "EZEnemyCharacter.generated.h"

class UAnimSequence;
class UDataTable;
class UEZAttributeComponent;

UENUM(BlueprintType)
enum class EEZEnemyState : uint8
{
	Spawn, Idle, Windup, Attack, Recover, Retreat, Stunned, Dead
};

UCLASS()
class ECLIPSEZERO_API AEZEnemyCharacter : public ACharacter, public IEZHittable
{
	GENERATED_BODY()

public:
	AEZEnemyCharacter();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void ReceiveCombatHit_Implementation(const FEZHitReaction& Reaction) override;

	UFUNCTION(BlueprintPure, Category = "EZ|Enemy")
	EEZEnemyState GetEnemyState() const { return State; }

	UFUNCTION(BlueprintPure, Category = "EZ|Enemy")
	FEZEnemyDef GetDefinition() const { return Def; }

	/** Id da linha em DT_Enemies (ex.: lobo_raiz). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Enemy")
	FName EnemyId = TEXT("lobo_raiz");

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Enemy", meta = (ClampMin = "0"))
	int32 EnemyLevel = 0;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Enemy")
	TSoftObjectPtr<UDataTable> EnemyTable;

	/** Animações por estado: idle, andar, trotar, correr, atacar, dano, atordoado, morte (nomes do GLB). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Enemy")
	TMap<FName, TObjectPtr<UAnimSequence>> Animations;

	/** Distância (cm) em que o inimigo percebe o herói (mundo aberto). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Enemy")
	float AggroRange = 2200.f;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|Enemy")
	TObjectPtr<UEZAttributeComponent> Attributes;

private:
	UFUNCTION()
	void HandleDeath(UEZAttributeComponent* InAttributes, AActor* Killer);

	void SetState(EEZEnemyState NewState);
	void ThinkCrawler(float DeltaSeconds, APawn* Hero);
	void MoveTowardPoint(const FVector& Point, float Speed);
	void FaceToward(const FVector& Point, float DeltaSeconds, float Rate);
	void Brake(float DeltaSeconds, float Rate);
	void StrikeHero(APawn* Hero);
	void UpdateAnimation();
	void PlayAnim(FName Name, bool bLoop);

	FEZEnemyDef Def;
	EEZEnemyState State = EEZEnemyState::Spawn;
	float StateTime = 0.f;
	float AttackCooldown = 1.f;
	float Aggro = 1.f;
	float ScaledDamage = 8.f;
	float ScaledSpeed = 300.f;
	float StunTime = 0.f;
	float Ring = 250.f;
	FVector AttackDir = FVector::ForwardVector;
	bool bHitThisAttack = false;
	FName CurrentAnim;
};
