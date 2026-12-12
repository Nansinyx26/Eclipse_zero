// Eclipse Zero · Onda arcana: o corte de energia que sai da espada (Corte Arcano: curta; Lâmina Dimensional: longa, 3
// em leque). É o "projétil do Volt" do original (Projectile 'volt' na DT_Attacks), que a Unreal ainda não tinha.
// Atravessa inimigos (cada um leva um acerto), pára numa parede com um clarão. Duas faces: uma de pé (vista de trás,
// 3ª pessoa) e uma deitada (vista de cima, isométrica). Material M_EZ_OndaArcana (Tools/Poderes).

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EZArcaneWave.generated.h"

class UStaticMeshComponent;
class UPointLightComponent;
class UMaterialInstanceDynamic;
class USoundBase;
class UNiagaraComponent;

UCLASS()
class ECLIPSEZERO_API AEZArcaneWave : public AActor
{
	GENERATED_BODY()

public:
	AEZArcaneWave();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

	void Init(AActor* InInstigator, const FVector& InDir, float InSpeed, float InRange, float InWidth, float InDamage,
		float InKnockback, const FLinearColor& InColor, FName InAttackId, USoundBase* InImpactSound);

	/** Quantos inimigos esta onda já acertou (testes). */
	UFUNCTION(BlueprintPure, Category = "EZ|Abilities")
	int32 GetHitCount() const { return Hit.Num(); }

private:
	void Impact(const FVector& Where);
	void Apply(float Fade);

	UPROPERTY(VisibleAnywhere) TObjectPtr<USceneComponent> Root;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Upright;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Flat;
	/** Dois crescentes a mais, girados ±25° em torno da direção (volume 3D: não é uma imagem plana). */
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> UprightA;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> UprightB;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UPointLightComponent> Light;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Dynamics;
	UPROPERTY(Transient) TObjectPtr<USoundBase> ImpactSound;

	TWeakObjectPtr<AActor> Owner;
	TSet<TWeakObjectPtr<AActor>> Hit;
	/** Fitas de luz soltas no mundo que seguem as pontas e o centro (somem devagar quando a onda acaba). */
	TArray<TWeakObjectPtr<UNiagaraComponent>> Trails;
	TArray<FVector> TrailOffsets;
	void UpdateTrails();
	void EndWave(const FVector& Where, bool bWall);
	FVector Dir = FVector::ForwardVector;
	FLinearColor Color = FLinearColor::Red;
	FName AttackId;
	float Speed = 2600.f;
	float Range = 700.f;
	float Width = 260.f;
	float Damage = 30.f;
	float Knockback = 400.f;
	float Travelled = 0.f;
	float Age = 0.f;
};
