// Eclipse Zero · Fauna ambiente: animais do original (assets/Creatures, GLB com esqueleto e animações) vivendo no mundo.
// Vagam perto de casa, param para comer/sentar/dormir e (presas) fogem do jogador. Animação em nó único escolhida pela
// velocidade, com os nomes das animações do GLB (idle, andar, trotar, correr, comer, sentar, dormir…).

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "EZFaunaCharacter.generated.h"

class UAnimSequence;

UCLASS()
class ECLIPSEZERO_API AEZFaunaCharacter : public ACharacter
{
	GENERATED_BODY()

public:
	AEZFaunaCharacter();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

	/** Animações por nome do GLB: idle, andar, trotar, correr, e variações de parado (comer, sentar, dormir, uivar…). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Fauna")
	TMap<FName, TObjectPtr<UAnimSequence>> Animations;

	/** Variações tocadas quando parado (sorteadas). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Fauna")
	TArray<FName> IdleVariants = { TEXT("comer"), TEXT("sentar") };

	/** Raio (cm) em volta do ponto de nascimento em que o animal vaga. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Fauna")
	float HomeRadius = 2500.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Fauna")
	float WalkSpeed = 120.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Fauna")
	float RunSpeed = 650.f;

	/** Foge do jogador que chega a menos desta distância (cm); 0 = não foge. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Fauna")
	float FleeRadius = 900.f;

	/** Giro da malha (graus) para o GLB olhar para a frente do ator. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Fauna")
	float MeshYawOffset = -90.f;

	/** Até esta distância do jogador (cm) a simulação é completa. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Fauna|Desempenho")
	float FullSimDistance = 15000.f;

	/** Além desta distância (cm) o animal dorme: sem movimento, IA a 1 Hz, animação parada. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Fauna|Desempenho")
	float SleepDistance = 50000.f;

	/** Nível atual: 0 completo, 1 reduzido, 2 dormindo (testes). */
	UFUNCTION(BlueprintPure, Category = "EZ|Fauna|Desempenho")
	int32 GetSimulationLevel() const { return SimLevel; }

private:
	void PlayAnim(FName Name, bool bLoop);
	void ChooseNext();
	void UpdateSimulationLevel();
	int32 SimLevel = -1;
	FTimerHandle SimLevelTimer;

	FVector Home = FVector::ZeroVector;
	FVector Target = FVector::ZeroVector;
	float StateTime = 0.f;
	bool bMoving = false;
	bool bFleeing = false;
	FName IdleAnim = TEXT("idle");
	FName CurrentAnim;
};
