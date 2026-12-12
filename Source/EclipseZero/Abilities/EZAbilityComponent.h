// Eclipse Zero · Poderes do Kael (teclas 1–4): Corte Arcano, Lâmina Dimensional, Explosão Arcana e Avanço Dimensional.
// Nomes novos pedidos pelo usuário (2026-11-29) SOBRE a mecânica, a energia e a recarga das habilidades equivalentes
// do original (js/progression.js SKILLS): Arco Voltaico 18/3,2 s, Tempestade de Lâminas 28/9 s, Ruptura de Plasma
// 42/11 s, Salto Dimensional 20/6 s. O Retorno à Aurora (T) fica no UEZTravelSubsystem.
// Refinamento AAA (2026-11-29): magia AZUL e 4 FASES por poder — preparação, carregamento, lançamento, pós-efeito —
// com animação própria (A_Kael_poder_*, Tools/Animacao/golpes_kael.py) e efeitos em camadas (AEZPowerFx, Niagara
// NS_EZ_Poder_*). O dano sai no início do lançamento; a recarga conta dali; esquiva cancela preparação/carga.
// Docs/sistemas/DOCUMENTACAO_PODERES_MAGICOS_KAEL.md e DOCUMENTACAO_REFINAMENTO_VISUAL_AAA.md

#pragma once

#include "CoreMinimal.h"
#include "Combat/EZPowerFx.h"
#include "Components/ActorComponent.h"
#include "EZAbilityComponent.generated.h"

class UAnimSequence;
class UNiagaraComponent;
class USoundBase;
class UTexture2D;

UENUM(BlueprintType)
enum class EEZAbilityKind : uint8
{
	ArcaneSlash,       // corte de espada + onda curta
	DimensionalBlade,  // 3 lâminas de energia que viajam
	ArcaneBurst,       // círculo no chão, carga e onda de choque
	DimensionalStep    // some e reaparece alguns metros à frente
};

USTRUCT(BlueprintType)
struct FEZAbilityDef
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName Id;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FText DisplayName;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FText KeyLabel;
	/** Sigla mostrada no HUD. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FText Emblem;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) EEZAbilityKind Kind = EEZAbilityKind::ArcaneSlash;
	/** Habilidade da árvore do original que libera este poder. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName SkillId;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float EnergyCost = 20.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Cooldown = 5.f;
	/** Dano de cada onda (Corte e Lâmina) ou da explosão (raio de 5 m). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Damage = 30.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FLinearColor Color = FLinearColor(0.2f, 0.55f, 1.f);
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TSoftObjectPtr<USoundBase> CastSound;
	/** Ícone do quadrinho na barra da HUD (/Game/EclipseZero/UI/Poderes, Tools/UI/gerar_icones_poderes.py). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TSoftObjectPtr<UTexture2D> Icon;
	/** Fases (s): preparação, carregamento, lançamento e pós-efeito. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float PrepTime = 0.3f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float ChargeTime = 0.4f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float ReleaseTime = 0.3f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float AfterTime = 0.9f;
	/** Fração da velocidade de corrida durante preparação e carga (o herói pode se ajustar, devagar). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float CastMoveScale = 0.25f;
	/** Animação de conjuração com o comprimento das 4 fases. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TSoftObjectPtr<UAnimSequence> CastAnim;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FEZPowerFxStyle Fx;
};

UCLASS(ClassGroup = (EZ), meta = (BlueprintSpawnableComponent))
class ECLIPSEZERO_API UEZAbilityComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UEZAbilityComponent();

	UFUNCTION(BlueprintCallable, Category = "EZ|Abilities")
	bool TryActivate(int32 Index);

	/** Vazio = pode usar agora; senão o motivo (mostrado no aviso). */
	UFUNCTION(BlueprintPure, Category = "EZ|Abilities")
	FText GetBlockReason(int32 Index) const;

	UFUNCTION(BlueprintPure, Category = "EZ|Abilities")
	float GetCooldownRemaining(int32 Index) const;

	UFUNCTION(BlueprintPure, Category = "EZ|Abilities")
	bool IsUnlocked(int32 Index) const;

	UFUNCTION(BlueprintPure, Category = "EZ|Abilities")
	int32 GetAbilityCount() const { return Abilities.Num(); }

	UFUNCTION(BlueprintPure, Category = "EZ|Abilities")
	FEZAbilityDef GetAbility(int32 Index) const { return Abilities.IsValidIndex(Index) ? Abilities[Index] : FEZAbilityDef(); }

	UFUNCTION(BlueprintCallable, Category = "EZ|Abilities")
	void ResetCooldowns();

	/** Conjuração em andamento (testes e HUD). */
	UFUNCTION(BlueprintPure, Category = "EZ|Abilities") EEZCastPhase GetCastPhase() const { return Phase; }
	UFUNCTION(BlueprintPure, Category = "EZ|Abilities") int32 GetCastIndex() const { return CastIndex; }
	UFUNCTION(BlueprintPure, Category = "EZ|Abilities") float GetCastPhaseAlpha() const;
	/** Preparação, carga ou lançamento: o herói não ataca nem usa outro poder. */
	UFUNCTION(BlueprintPure, Category = "EZ|Abilities") bool IsCastBlocking() const
	{
		return Phase == EEZCastPhase::Prep || Phase == EEZCastPhase::Charge || Phase == EEZCastPhase::Release;
	}
	/** Esquiva/dano forte: cancela na preparação ou carga (devolve metade da energia). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Abilities") bool CancelCast();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Abilities")
	TArray<FEZAbilityDef> Abilities;

	/** Enquanto não houver a tela da árvore de habilidades, os 4 poderes vêm liberados (a regra "aprendeu a habilidade
	 *  do original" já está em IsUnlocked: basta desligar isto). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Abilities")
	bool bUnlockAll = true;

	/** Avanço Dimensional: distância máxima (cm) e invencibilidade (s). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Abilities") float StepDistance = 750.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Abilities") float StepInvulnerability = 0.35f;

	/** Última posição de partida e chegada do Avanço (testes). */
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "EZ|Abilities") FVector LastStepFrom = FVector::ZeroVector;
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "EZ|Abilities") FVector LastStepTo = FVector::ZeroVector;

protected:
	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	float PhaseDuration(EEZCastPhase P) const;
	void EnterPhase(EEZCastPhase P);
	void ExecuteRelease();
	void EndCast();
	void DoSlash(const FEZAbilityDef& A);
	void DoBlade(const FEZAbilityDef& A);
	void DoBurst(const FEZAbilityDef& A);
	void BeginStep(const FEZAbilityDef& A);
	void FinishStep();
	void SpawnWave(const FEZAbilityDef& A, const FVector& Dir, float Range, float Speed, float Width);
	void PlaySoundAt(const TSoftObjectPtr<USoundBase>& Sound, const FVector& Where, float Volume = 1.f) const;

	TArray<double> ReadyAt;
	int32 CastIndex = INDEX_NONE;
	EEZCastPhase Phase = EEZCastPhase::None;
	float PhaseT = 0.f;
	UPROPERTY(Transient) TObjectPtr<AEZPowerFx> CastFx;
	/** Avanço: rastro de luz que viaja da partida à chegada enquanto o Kael está "fora". */
	UPROPERTY(Transient) TObjectPtr<UNiagaraComponent> StepTrail;
	FVector StepFrom = FVector::ZeroVector;
	FVector StepTo = FVector::ZeroVector;
	FVector StepDir = FVector::ForwardVector;
};
