// Eclipse Zero · Combate corpo a corpo do herói (porta de ComboSystem de js/combat.js e do ciclo de
// golpe de js/player.js): leve/pesado, combos por personagem, buffer de entrada (380 ms), encadeamento
// a partir de ativo + recuperação × chainFrac, avanço (lunge), carga do pesado (0,4 s / 0,95 s),
// janela da estocada depois da esquiva (0,32 s), crítico ×2, energia por acerto (fury + dano × 0,06).

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Combat/EZCombatTypes.h"
#include "EZCombatComponent.generated.h"

class UDataTable;
class UEZAttributeComponent;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FEZOnAttackStarted, FName, AttackId, FText, DisplayName);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FEZOnHitLanded, const FEZHitResult&, Hit);

UCLASS(ClassGroup = (EclipseZero), meta = (BlueprintSpawnableComponent))
class ECLIPSEZERO_API UEZCombatComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UEZCombatComponent();

	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	UFUNCTION(BlueprintCallable, Category = "EZ|Combat")
	void InputLight();

	UFUNCTION(BlueprintCallable, Category = "EZ|Combat")
	void InputHeavyPressed();

	UFUNCTION(BlueprintCallable, Category = "EZ|Combat")
	void InputHeavyReleased();

	/** Começa um golpe pelo id de ATTACKS (testes e habilidades). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Combat")
	bool StartAttackById(FName AttackId);

	/** A esquiva só cancela a preparação e a recuperação, nunca a fase ativa. */
	UFUNCTION(BlueprintPure, Category = "EZ|Combat")
	bool CanDodgeNow() const;

	/** Chamado pelo herói ao esquivar: cancela o golpe e abre a janela da estocada. */
	void NotifyDodge();

	UFUNCTION(BlueprintCallable, Category = "EZ|Combat")
	void CancelAttack();

	UFUNCTION(BlueprintPure, Category = "EZ|Combat")
	bool IsAttacking() const { return !CurrentId.IsNone(); }

	UFUNCTION(BlueprintPure, Category = "EZ|Combat")
	bool IsCharging() const { return bCharging; }

	/** Durante o golpe o movimento fica preso, exceto no fim da recuperação (andar já sai do golpe). */
	bool BlocksMovement() const { return IsAttacking(); }
	bool CanExitByMoving() const;

	UFUNCTION(BlueprintPure, Category = "EZ|Combat")
	FName GetCurrentAttackId() const { return CurrentId; }

	UFUNCTION(BlueprintPure, Category = "EZ|Combat")
	FString GetComboSequence() const { return Sequence; }

	UFUNCTION(BlueprintPure, Category = "EZ|Combat")
	int32 GetChargeLevel() const { return ChargeLevel; }

	const FEZAttackDef* FindAttack(FName AttackId) const;

	/** kael, lyra, drakos, sera, orion, orion_pistol. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Combat")
	FName CombatStyle = TEXT("kael");

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Combat")
	TSoftObjectPtr<UDataTable> AttackTable;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Combat")
	TSoftObjectPtr<UDataTable> ComboTable;

	/** Habilidades aprendidas e evoluções (liberam golpes do combo). Atualizado pela progressão. */
	UPROPERTY(VisibleInstanceOnly, BlueprintReadWrite, Category = "EZ|Combat")
	TSet<FName> Unlocked;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Combat|Stats") float DamageMult = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Combat|Stats") float PowerMult = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Combat|Stats") float HeavyMult = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Combat|Stats") float LightMult = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Combat|Stats") float CritChance = 0.05f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Combat|Stats") float FuryMult = 1.f;

	/** Lâmina da arma na mão: golpes de arco e de estocada (Shape Arc/Capsule) acertam pelo traço da lâmina entre
	 *  quadros, e não pela área do jogo original. Base e ponta no espaço local do componente. nullptr = sem lâmina
	 *  (arma nas costas, inimigos): volta à área do original. Os golpes circulares (Circle) sempre usam a área. */
	void SetBlade(USceneComponent* InComponent, const FVector& InBaseLocal, const FVector& InTipLocal);

	/** Amostrador da lâmina pelo TEMPO DO GOLPE (s desde o início): devolve base -> ponta no espaço do componente
	 *  Space (a malha animada). Com ele o acerto não depende da taxa de quadros: entre um quadro e outro a animação é
	 *  avaliada a cada 1/120 s dentro da fase ativa (um engasgo de 0,1 s não pula mais o corte). nullptr = só os
	 *  pontos de cada quadro. O herói instala um a cada golpe (a animação, o início e a velocidade mudam). */
	void SetBladeSampler(TFunction<bool(float AttackTime, TArray<FVector>& OutPoints)> InSampler, USceneComponent* InSpace);

	/** Pontos da lâmina no mundo (base -> ponta); vazio sem lâmina. Para testes e depuração. */
	UFUNCTION(BlueprintPure, Category = "EZ|Combat|Blade")
	TArray<FVector> GetBladePoints() const;

	UFUNCTION(BlueprintPure, Category = "EZ|Combat|Blade")
	bool IsUsingBlade() const;

	/** Tempo desde o início do golpe atual (s). */
	UFUNCTION(BlueprintPure, Category = "EZ|Combat")
	float GetAttackTime() const { return T; }

	/** Lâmina (mundo) pelo amostrador no instante AttackTime do golpe, com a malha onde está agora. Teste do amostrador:
	 *  no tempo atual deve coincidir com GetBladePoints. Vazio sem amostrador. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Combat|Blade")
	TArray<FVector> SampleBladeAt(float AttackTime) const;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Combat|Blade") bool bBladeHits = true;

	/** Folga em volta da lâmina (cm) somada ao raio da cápsula do alvo. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Combat|Blade") float BladeHitRadius = 30.f;

	/** O corte só vale até este ângulo da direção do golpe (graus). As guardas das capturas seguram a espada para
	 *  trás e o 1º quadro ativo varre desde a preparação: sem isso o golpe para a frente acertava quem está atrás. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Combat|Blade") float BladeMaxAngle = 100.f;

	/** Quanto a lâmina pode passar ACIMA do topo do alvo e ainda acertar (cm): inimigos baixos (lobos). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Combat|Blade") float BladeVerticalReach = 80.f;

	UPROPERTY(BlueprintAssignable, Category = "EZ|Combat")
	FEZOnAttackStarted OnAttackStarted;

	UPROPERTY(BlueprintAssignable, Category = "EZ|Combat")
	FEZOnHitLanded OnHitLanded;

private:
	FName ResolveInput(TCHAR Type);
	const FEZComboRow* FindCombo(const FString& Seq, bool bTech) const;
	bool IsUnlocked(const FEZComboRow& Row) const;
	void HandleInput(TCHAR Type);
	bool StartAttack(FName AttackId, float ChargeFactor);
	void EndAttack();
	void ProcessHits();
	bool BladeTouches(const AActor* Target) const;
	void BuildBladeSweep(float FromT, float ToT);
	void ApplyLunge(float DeltaTime);
	void SetLungeFriction(bool bLunging);
	FName ChargedAttackId() const;

	UPROPERTY(Transient) TObjectPtr<UDataTable> LoadedAttacks;
	TMap<FString, FEZComboRow> Combos;     // "style|seq"
	TMap<FString, FEZComboRow> TechCombos; // "style|seq"

	FName CurrentId;
	FEZAttackDef Current;
	float T = 0.f;
	float ChargeFactor = 0.f;
	FVector AttackDir = FVector::ForwardVector;
	bool bActiveStarted = false;
	TMap<TWeakObjectPtr<AActor>, float> LastHitTime;
	TMap<TWeakObjectPtr<AActor>, int32> HitCount;

	TWeakObjectPtr<USceneComponent> BladeComponent;
	FVector BladeBaseLocal = FVector::ZeroVector;
	FVector BladeTipLocal = FVector::ZeroVector;
	TArray<FVector> PrevBlade;   // pontos da lâmina no quadro anterior
	TArray<FVector> CurBlade;    // e neste quadro
	TFunction<bool(float, TArray<FVector>&)> BladeSampler;
	TWeakObjectPtr<USceneComponent> BladeSpace;
	FTransform PrevSpaceTM;
	bool bHavePrevSpace = false;
	TArray<TArray<FVector>> BladeSweep;   // posições da lâmina (mundo) em ordem de tempo, dentro da fase ativa

	FString Sequence;
	float Grace = 0.f;
	float DashWindow = 0.f;
	TCHAR BufferedInput = 0;
	double BufferTime = 0.0;

	bool bHeavyHeld = false;
	bool bCharging = false;
	float ChargeTime = 0.f;
	int32 ChargeLevel = 0;

	bool bFrictionSaved = false;
	float SavedGroundFriction = 8.f;
	float SavedBrakingDecel = 2000.f;
};
