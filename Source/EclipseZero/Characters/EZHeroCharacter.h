// Eclipse Zero · Personagem jogável base (Kael, Lyra, Drakos, Sera, Orion).
// Movimentação (caminhar, correr, pulo, esquiva com invencibilidade, dash) e as duas câmeras do
// jogo web: isométrica (padrão do jogo original) e 3ª pessoa atrás do ombro (tecla V).
// Combate e habilidades entram na Fase 9 em componentes próprios (Source/EclipseZero/Combat, Abilities).

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "Combat/EZHittable.h"
#include "EZHeroCharacter.generated.h"

struct FEZAttackDef;

class UCameraComponent;
class UEZAttributeComponent;
class UEZCombatComponent;
class UEZInventoryComponent;
class UEZProgressionComponent;
class UEZHeroDefinition;
class USpringArmComponent;
class UStaticMeshComponent;
struct FInputActionValue;

UENUM(BlueprintType)
enum class EEZCameraMode : uint8
{
	Isometric   UMETA(DisplayName = "Isométrica"),
	ThirdPerson UMETA(DisplayName = "3ª pessoa"),
};

UCLASS()
class ECLIPSEZERO_API AEZHeroCharacter : public ACharacter, public IEZHittable
{
	GENERATED_BODY()

public:
	AEZHeroCharacter();

	virtual void ReceiveCombatHit_Implementation(const FEZHitReaction& Reaction) override;

	UFUNCTION(BlueprintPure, Category = "EZ|Hero")
	UEZAttributeComponent* GetAttributes() const { return Attributes; }

	UFUNCTION(BlueprintPure, Category = "EZ|Abilities")
	class UEZAbilityComponent* GetAbilities() const { return Abilities; }

	UFUNCTION(BlueprintPure, Category = "EZ|Hero")
	UEZCombatComponent* GetCombat() const { return Combat; }

	UFUNCTION(BlueprintPure, Category = "EZ|Hero")
	UEZProgressionComponent* GetProgression() const { return Progression; }

	UFUNCTION(BlueprintPure, Category = "EZ|Hero")
	UEZInventoryComponent* GetInventory() const { return Inventory; }

	/** Morador, baú ou terminal mais próximo dentro do alcance (para o aviso e a tecla E/F). */
	UFUNCTION(BlueprintPure, Category = "EZ|Interaction")
	AActor* FindBestInteractable() const;

	UFUNCTION(BlueprintCallable, Category = "EZ|Interaction")
	bool InteractWithBest();

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Interaction")
	float InteractRange = 300.f;

	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;
	virtual float TakeDamage(float DamageAmount, struct FDamageEvent const& DamageEvent, AController* EventInstigator, AActor* DamageCauser) override;

	UFUNCTION(BlueprintCallable, Category = "EZ|Camera")
	void SetCameraMode(EEZCameraMode NewMode);

	UFUNCTION(BlueprintCallable, Category = "EZ|Camera")
	void ToggleCameraMode();

	UFUNCTION(BlueprintPure, Category = "EZ|Camera")
	EEZCameraMode GetCameraMode() const { return CameraMode; }

	/** Esquiva curta com invencibilidade (L / Espaço no jogo web). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Movement")
	bool TryDodge();

	/** Recarga da esquiva (0 = acabou de esquivar, 1 = pronta). HUD. */
	UFUNCTION(BlueprintPure, Category = "EZ|Movement|Dodge")
	float GetDodgeReadyFraction() const;

	/** Arrancada rápida e longa, sem invencibilidade. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Movement")
	bool TryDash();

	UFUNCTION(BlueprintPure, Category = "EZ|Combat")
	bool IsInvulnerable() const;

	/** Aplica identidade, atributos e visual de um herói. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Hero")
	void ApplyHeroDefinition(UEZHeroDefinition* Definition);

	UFUNCTION(BlueprintPure, Category = "EZ|Hero")
	UEZHeroDefinition* GetHeroDefinition() const { return HeroDefinition; }

	/** Malha que recebe as animações: o corpo do MetaHuman quando a ficha tem um, senão a malha do personagem. */
	UFUNCTION(BlueprintPure, Category = "EZ|Hero")
	USkeletalMeshComponent* GetAnimMesh() const;

	/** O ator do MetaHuman montado (filho do herói), ou nulo. */
	UFUNCTION(BlueprintPure, Category = "EZ|Hero")
	AActor* GetMetaHumanActor() const;

	UFUNCTION(BlueprintPure, Category = "EZ|Hero")
	bool IsWeaponDrawn() const { return bWeaponDrawn; }

	/** Estado de idle/arma para testes: 0 exploração, 1 variação de exploração, 2 combate, 3 variação de combate,
	 *  4 guardando a arma, 5 em movimento/ação. */
	UFUNCTION(BlueprintPure, Category = "EZ|Hero")
	int32 GetIdleState() const;

	/** Nome da animação tocando agora (testes). */
	UFUNCTION(BlueprintPure, Category = "EZ|Hero")
	FString GetCurrentAnimName() const;

	/** Poderes (UEZAbilityComponent): toca a conjuração inteira em tempo real (sem acelerar) e segura até o fim. */
	void PlayPowerAnim(class UAnimSequence* Sequence);
	void StopPowerAnim();
	/** Preparação/carga de um poder: anda devagar (fração da corrida) e a conjuração não é cortada pelo movimento. */
	void SetPowerCasting(bool bCasting, float MoveScale);
	UFUNCTION(BlueprintPure, Category = "EZ|Hero")
	bool IsPowerCasting() const { return bPowerCasting; }
	/** Poder com a espada nas costas: passa direto para a mão (sem o gesto de sacar). */
	void EnsureWeaponInHand();

	/** Elmo (ficha HelmetMesh): tecla H. Toca a HelmetAnim e troca no meio (mãos na cabeça); sem animação, troca na hora. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Hero")
	void ToggleHelmet();

	/** Tecla R / direcional ↑: saca (fica na mão até apertar de novo) ou guarda no coldre (mesmo com inimigo perto, até o
	 *  próximo golpe). No meio de golpe, carga ou poder não faz nada. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Hero")
	void ToggleSword();
	/** Coloca/tira o elmo na hora (sem animação): malha visível e cabelo escondido/mostrado. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Hero")
	void SetHelmetOn(bool bOn);
	UFUNCTION(BlueprintPure, Category = "EZ|Hero")
	bool IsHelmetOn() const { return bHelmetOn; }
	/** Troca do elmo em andamento (animação tocando). */
	UFUNCTION(BlueprintPure, Category = "EZ|Hero")
	bool IsHelmetSwapping() const { return HelmetSwapTimeLeft > 0.f || HelmetAnimTimeLeft > 0.f || HelmetFormDir != 0; }
	/** Peças de armadura criadas pela ficha (testes). */
	UFUNCTION(BlueprintPure, Category = "EZ|Hero")
	int32 GetArmorPieceCount() const { return ArmorPieceVisuals.Num(); }

	// ---- Inventário: tirar/vestir peças da armadura (ArmorPieces da ficha). Id = nome da malha. ----------------------
	UFUNCTION(BlueprintPure, Category = "EZ|Armor")
	TArray<FName> GetArmorPieceIds() const { return ArmorPieceIds; }
	UFUNCTION(BlueprintPure, Category = "EZ|Armor")
	bool IsArmorPieceWorn(FName PieceId) const { return ArmorPieceIds.Contains(PieceId) && !RemovedArmorPieces.Contains(PieceId); }
	/** Tira ou veste a peça (some/aparece; o manto pausa o tecido enquanto está tirado). Mostra o corpo do MetaHuman
	 *  quando sai uma peça que cobre a pele (SkinLayerArmorPieces). Fica salvo no save do herói. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Armor")
	bool SetArmorPieceWorn(FName PieceId, bool bWorn);
	/** Nome para a tela: SKM_Kael_Botas_Alta_Fenda -> "Botas Alta Fenda". */
	UFUNCTION(BlueprintPure, Category = "EZ|Armor")
	static FText GetArmorPieceDisplayName(FName PieceId);
	UFUNCTION(BlueprintPure, Category = "EZ|Armor")
	bool HasHelmet() const { return HelmetVisual != nullptr; }
	/** Nome da malha do elmo (ícone e nome no inventário). */
	FName GetHelmetPieceId() const;
	/** Salvamento: peças tiradas (vale também antes de o MetaHuman montar as peças). */
	const TArray<FName>& GetRemovedArmorPieces() const { return RemovedArmorPieces; }
	void RestoreRemovedArmorPieces(const TArray<FName>& Ids);

	UStaticMeshComponent* GetWeaponVisual() const { return WeaponVisual; }

protected:
	/** Visual MetaHuman (Blueprint do Creator) quando a ficha tem MetaHumanBlueprint. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|Hero")
	TObjectPtr<class UChildActorComponent> MetaHumanVisual;

	/** Velocidade do ar no cabelo por unidade de intensidade do vento (cm/s). 0 desliga o vento no cabelo. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|MetaHuman")
	float HairWindSpeed = 220.f;
	/** Vento no tecido das peças (manto): velocidade do ar (cm/s) com intensidade 1 do EZWindSubsystem; o clima manda a
	 *  intensidade (brisa ~0,3, moderado 1, forte 2, tempestade 3+ com rajadas). Atualizado 4×/s, não a cada quadro. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Vento")
	float ClothWindSpeed = 500.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Vento")
	float ClothWindDrag = 0.07f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Vento")
	float ClothWindLift = 0.04f;
	/** Último vento mandado ao tecido (cm/s, mundo) — testes. */
	UFUNCTION(BlueprintPure, Category = "EZ|Vento")
	FVector GetClothWind() const { return LastClothWind; }

	/** Arma principal visível: na mão em combate, nas costas fora dele. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|Hero")
	TObjectPtr<UStaticMeshComponent> WeaponVisual;

	/** Rastro da lâmina: faixa entre a base e a ponta da espada, montada da varredura da animação (120 amostras/s)
	 *  no fim da preparação, na fase ativa e um pouco depois. Coordenadas no mundo (não segue o herói). Cor:
	 *  CoreColor -> Color do golpe (DT_Attacks), esmaecendo em BladeTrailLife. Substitui um ribbon Niagara (o
	 *  Python não edita emissores Niagara; ver SISTEMA_COMBATE.md). */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<class UProceduralMeshComponent> BladeTrail;

	/** Efeito dos golpes de área (Shape Circle: giro, slam, finalização, Ruptura de Plasma): anel no chão que se
	 *  expande até o raio do golpe (DT_Attacks Radius, deslocado Offset para a frente) + parede de choque na borda.
	 *  Mesmo material do rastro. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<class UProceduralMeshComponent> AreaFx;

	/** Armadura no esqueleto do MetaHuman (segue o corpo). */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|Hero")
	TObjectPtr<class USkeletalMeshComponent> ArmorVisual;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|Camera")
	TObjectPtr<USpringArmComponent> CameraBoom;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|Camera")
	TObjectPtr<UCameraComponent> FollowCamera;

	/** Malha do GLB original sem esqueleto. Temporária: some quando o herói ganhar SkeletalMesh. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|Hero")
	TObjectPtr<UStaticMeshComponent> UnriggedVisual;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Hero")
	TObjectPtr<UEZHeroDefinition> HeroDefinition;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|Hero")
	TObjectPtr<UEZAttributeComponent> Attributes;

	/** Poderes do Kael (teclas 1–4). */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|Abilities")
	TObjectPtr<class UEZAbilityComponent> Abilities;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|Hero")
	TObjectPtr<UEZCombatComponent> Combat;

	/** Proteção contra cair do mapa (segura até o chão carregar; resgata ao atravessar o chão). */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|Hero")
	TObjectPtr<class UEZFallGuardComponent> FallGuard;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|Hero")
	TObjectPtr<UEZProgressionComponent> Progression;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|Hero")
	TObjectPtr<UEZInventoryComponent> Inventory;

	/** Segundos até voltar depois de cair (o original volta ao início do setor). */
	UPROPERTY(EditAnywhere, Category = "EZ|Hero")
	float RespawnDelay = 3.f;

	// ---- Câmera -------------------------------------------------------------------------------
	/** Câmera inicial: 3ª pessoa (atrás do herói). V alterna com a isométrica do jogo original. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Camera")
	EEZCameraMode StartCameraMode = EEZCameraMode::ThirdPerson;

	/** Isométrica mais baixa que a do protótipo (−50°): mostra o cenário e o herói, não só o chão. */
	UPROPERTY(EditAnywhere, Category = "EZ|Camera|Isometric")
	float IsoPitch = -40.f;

	UPROPERTY(EditAnywhere, Category = "EZ|Camera|Isometric")
	float IsoYaw = 45.f;

	UPROPERTY(EditAnywhere, Category = "EZ|Camera|Isometric")
	float IsoArmLength = 1150.f;

	UPROPERTY(EditAnywhere, Category = "EZ|Camera|Isometric")
	FVector2D IsoArmRange = FVector2D(650.f, 2200.f);

	UPROPERTY(EditAnywhere, Category = "EZ|Camera|ThirdPerson")
	float TpsArmLength = 340.f;

	/** Zoom da 3ª pessoa: 120 cm chega perto do rosto e do cabelo; 750 cm mostra o corpo e o entorno. */
	UPROPERTY(EditAnywhere, Category = "EZ|Camera|ThirdPerson")
	FVector2D TpsArmRange = FVector2D(120.f, 750.f);

	/** Câmera de combate (espada na mão): distância máxima e posição em relação ao ombro. */
	UPROPERTY(EditAnywhere, Category = "EZ|Camera|ThirdPerson")
	float TpsCombatArmLength = 290.f;

	UPROPERTY(EditAnywhere, Category = "EZ|Camera|ThirdPerson")
	FVector TpsCombatSocketOffset = FVector(0.f, 45.f, 80.f);

	/** Atrás do ombro direito, como a 3ª pessoa do jogo web. */
	UPROPERTY(EditAnywhere, Category = "EZ|Camera|ThirdPerson")
	FVector TpsSocketOffset = FVector(0.f, 55.f, 65.f);

	UPROPERTY(EditAnywhere, Category = "EZ|Camera")
	float CameraBlendSpeed = 7.f;

	/** Graus por segundo ao segurar Z / C. */
	UPROPERTY(EditAnywhere, Category = "EZ|Camera")
	float CameraRotateSpeed = 110.f;

	UPROPERTY(EditAnywhere, Category = "EZ|Camera")
	float ZoomStep = 110.f;

	UPROPERTY(EditAnywhere, Category = "EZ|Camera")
	float MouseSensitivity = 0.6f;

	/** Analógico direito no máximo: graus por segundo REAIS de giro horizontal e vertical (a escala antiga da Unreal,
	 *  bEnableLegacyInputScales = ±2,5, é descontada; antes o giro passava de 370°/s). */
	UPROPERTY(EditAnywhere, Category = "EZ|Camera")
	float GamepadLookRate = 120.f;

	UPROPERTY(EditAnywhere, Category = "EZ|Camera")
	float GamepadPitchRate = 70.f;

	/** Curva do analógico: 1 = linear; 2 = toques pequenos giram bem devagar (mira fina), o máximo continua igual. */
	UPROPERTY(EditAnywhere, Category = "EZ|Camera", meta = (ClampMin = "1", ClampMax = "4"))
	float GamepadLookExponent = 2.f;

	/** Aceleração/frenagem do giro pelo analógico (1/s): menor = mais suave; 0 = sem suavização. */
	UPROPERTY(EditAnywhere, Category = "EZ|Camera", meta = (ClampMin = "0"))
	float GamepadLookSmoothing = 10.f;

	// ---- Movimento ----------------------------------------------------------------------------
	/** Unidades do jogo web → cm. O original usa 34 unidades por metro (tools/importar_prop.py):
	 *  Kael 235 u/s = 6,9 m/s = 691 cm/s de corrida. */
	UPROPERTY(EditAnywhere, Category = "EZ|Movement")
	float WebToUnrealSpeed = 100.f / 34.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Movement")
	float RunSpeed = 691.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Movement")
	float WalkSpeed = 220.f;

	UPROPERTY(EditAnywhere, Category = "EZ|Movement|Dodge")
	float DodgeSpeed = 1100.f;

	UPROPERTY(EditAnywhere, Category = "EZ|Movement|Dodge")
	float DodgeDuration = 0.3f;

	/** Janela de invencibilidade da esquiva (s): 0,22 em js/player.js (startDash). */
	UPROPERTY(EditAnywhere, Category = "EZ|Movement|Dodge")
	float DodgeInvulnerability = 0.22f;

	UPROPERTY(EditAnywhere, Category = "EZ|Movement|Dodge")
	float DodgeCooldown = 0.55f;

	UPROPERTY(EditAnywhere, Category = "EZ|Movement|Dash")
	float DashSpeed = 2400.f;

	UPROPERTY(EditAnywhere, Category = "EZ|Movement|Dash")
	float DashDuration = 0.18f;

	UPROPERTY(EditAnywhere, Category = "EZ|Movement|Dash")
	float DashCooldown = 1.2f;

private:
	UFUNCTION() void HandleDeath(UEZAttributeComponent* InAttributes, AActor* Killer);
	UFUNCTION() void HandleLevelUp(int32 NewLevel, int32 PointsGained);
	UFUNCTION() void HandleXPGained(int32 Amount, int32 TotalXP);
	UFUNCTION() void HandleAttackStarted(FName AttackId, FText DisplayName);
	void Respawn();
	void Input_LightAttack(const FInputActionValue& Value);
	void Input_HeavyStart(const FInputActionValue& Value);
	void Input_HeavyStop(const FInputActionValue& Value);
	void Input_Interact(const FInputActionValue& Value);
	void Input_ReturnHome(const FInputActionValue& Value);
	void Input_ToggleHelmet(const FInputActionValue& Value);
	void Input_Ability(int32 Index);
	FTimerHandle RespawnTimer;

	/** Animação no modo Single Node: locomoção por blend space, golpes/esquiva/dano/morte como animação única. */
	void UpdateAnimation(float DeltaSeconds);
	void PlayOneShot(class UAnimSequence* Sequence, float Duration);
	/** A animação é do esqueleto da malha que anima (ou compatível)? Outras desmontariam o corpo. */
	bool IsAnimCompatible(const class UAnimationAsset* Anim) const;
	/** Golpe: alinha a janela do corte da animação (AttackHitWindows) com a fase ativa. */
	void PlayAttackAnim(FName AttackId, const FEZAttackDef& Def);
	void UpdateBladeTrail(float DeltaSeconds);
	struct FTrailSample
	{
		FVector Base;
		FVector Tip;
		double Time;
		FLinearColor Core;
		FLinearColor Edge;
		int32 Swing;
	};
	TArray<FTrailSample> TrailSamples;
	struct FAreaRing
	{
		FVector Center;
		float Radius;
		double Start;
		float Grow;      // tempo até o raio máximo (fase ativa)
		float Life;
		FLinearColor Core;
		FLinearColor Edge;
	};
	TArray<FAreaRing> AreaRings;
	bool bAreaSpawned = false;
	void UpdateAreaFx();

	// Efeitos dos poderes (UEZHeroDefinition::PowerLightningFx / PowerRingFx)
	void UpdatePowerFx();
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	AActor* SpawnSplineFx(const TSoftClassPtr<AActor>& Class, const TArray<FVector>& Points, bool bLoop);
	static void SetSplineFxPoints(AActor* Fx, const TArray<FVector>& Points, bool bLoop);
	UFUNCTION()
	void HandleHitFx(const struct FEZHitResult& Hit);
	UPROPERTY(Transient) TObjectPtr<AActor> BladeLightning;
	/** Partículas em volta da arma (T-024). */
	UPROPERTY(Transient) TObjectPtr<AActor> WeaponAura;

	/** Peças de armadura da ficha (ArmorPieces), criadas no corpo do MetaHuman e seguindo-o (leader pose). */
	UPROPERTY(Transient) TArray<TObjectPtr<USkeletalMeshComponent>> ArmorPieceVisuals;
	/** Nome da malha de cada peça de ArmorPieceVisuals (mesma ordem). */
	TArray<FName> ArmorPieceIds;
	/** Peças tiradas no inventário (sobrevive à troca de ficha/MetaHuman; vai para o save). */
	TArray<FName> RemovedArmorPieces;
	/** Esconde o corpo do MetaHuman sob a armadura, a não ser que uma peça sobre a pele esteja tirada. */
	void UpdateBodyUnderArmor();
	/** Elmo (ficha HelmetMesh), preso ao corpo e seguindo-o (pesado no osso da cabeça). */
	UPROPERTY(Transient) TObjectPtr<USkeletalMeshComponent> HelmetVisual;
	bool bHelmetOn = false;
	/** Tempo até trocar o elmo (meio da animação) e até a animação acabar (não aceita outra troca antes). */
	float HelmetSwapTimeLeft = 0.f;
	float HelmetAnimTimeLeft = 0.f;
	/** Cria as peças e o elmo da ficha no corpo do MetaHuman (e apaga as anteriores). */
	void SetupArmorPieces(USkeletalMeshComponent* Body);
	void ClearArmorPieces();
	void UpdateHelmet(float DeltaSeconds);
	/** Começa a formar (bOn) ou evaporar o elmo (Formacao 0..1 em HelmetFormSeconds, efeito Niagara da ficha). */
	void BeginHelmetForm(bool bOn);
	void SetHelmetFormParam(float Form);
	void HideHelmetGrooms(bool bHide);
	float HelmetForm = 1.f;
	int8 HelmetFormDir = 0;   // +1 formando, -1 evaporando
	/** Giro da câmera pelo analógico direito (curva + suavização), em tempo real. */
	void UpdateGamepadLook(float DeltaSeconds);
	FVector2D GamepadLookStick = FVector2D::ZeroVector;
	FVector2D GamepadLookVelocity = FVector2D::ZeroVector;
	double GamepadLookStickTime = -1.0;
	void UpdateClothWind(float DeltaSeconds);
	float ClothWindTimer = 0.f;
	FVector LastClothWind = FVector::ZeroVector;
	void UpdateWeaponAura();
	float WeaponAuraBrightness = -1.f;
	FVector AuraBaseLocal = FVector::ZeroVector;
	FVector AuraTipLocal = FVector::ZeroVector;

public:
	/** Aura da arma ativa (para testes). */
	UFUNCTION(BlueprintPure, Category = "EZ|Combat|Trail")
	bool HasWeaponAura() const;

private:
	struct FTempFx
	{
		TWeakObjectPtr<AActor> Actor;
		double End;
		TWeakObjectPtr<AActor> Target;   // arco até o alvo: a ponta segue o alvo
		FVector Jitter;
	};
	TArray<FTempFx> TempFx;
	FName PowerFxAttack;
	float PowerFxLastT = -1.f;
	float TrailLastT = -1.f;
	FName TrailAttack;
	int32 TrailSwing = 0;

public:
	/** Material do rastro (aditivo; usa a cor e o alfa do vértice). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Combat|Trail")
	TSoftObjectPtr<class UMaterialInterface> BladeTrailMaterial;

	/** Quanto tempo cada pedaço do rastro dura (s). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Combat|Trail")
	float BladeTrailLife = 0.18f;

	/** Quantos pedaços o rastro tem agora (testes). */
	UFUNCTION(BlueprintPure, Category = "EZ|Combat|Trail")
	int32 GetBladeTrailSampleCount() const { return TrailSamples.Num(); }

	/** Anéis de área visíveis agora (testes). */
	UFUNCTION(BlueprintPure, Category = "EZ|Combat|Trail")
	int32 GetAreaFxCount() const { return AreaRings.Num(); }

	/** Efeitos de poder vivos agora: [raio da lâmina ativo (0/1), efeitos temporários (arcos, anéis)]. Testes. */
	UFUNCTION(BlueprintPure, Category = "EZ|Combat|Trail")
	TArray<int32> GetPowerFxCounts() const;

private:
	/** Instala no combate o amostrador da lâmina para esta animação (tempo da animação = Start + Rate * t). */
	void SetupBladeSampler(class UAnimSequence* Sequence, float Start, float Rate);
	FVector BladeBaseLocal = FVector::ZeroVector;
	FVector BladeTipLocal = FVector::ZeroVector;
	bool UsesSkeletalMesh() const;
	class UAnimSequence* PickAttackAnim(FName AttackId) const;

	UPROPERTY(Transient)
	TObjectPtr<class UAnimationAsset> CurrentAnimAsset;
	float OneShotTimeLeft = 0.f;
	// Idles (T-040) e guardar a arma (T-041)
	bool bIdleVariation = false;          // a one-shot atual é uma variação de idle (qualquer movimento corta)
	float StillTime = 0.f;                // segundos parado no chão
	float NextVariationAt = 0.f;          // StillTime em que toca a próxima variação
	int32 LastVariation = INDEX_NONE;
	bool bSheathing = false;              // tocando a animação de guardar
	bool bDrawing = false;                // tocando a animação de sacar
	double DrawAttachAt = 0.0;            // instante em que a arma vai para a mão
	double DrawReleaseAt = 0.0;           // instante em que o golpe pedido durante o sacar é executado
	uint8 PendingAttack = 0;              // 1 leve, 2 pesado apertado, 3 pesado apertado e solto
	/** Começa o sacar (arma nas costas). Falso se não há animação ou a arma já está na mão. */
	bool StartDraw();
	double SheatheAttachAt = 0.0;         // instante em que a arma vai para as costas
	double NextEnemyCheck = 0.0;
	bool bEnemyNear = false;
	bool TryPlayIdleVariation(bool bCombat);

	/** Prepara o MetaHuman filho: sem colisão, corpo em Single Node, armadura e arma presas ao corpo. */
	void SetupMetaHuman();
	/** Modo só cabeça: esconde a cabeça original e prende o rosto do MetaHuman (com os grooms) ao osso da cabeça. */
	void SetupMetaHumanHead(AActor* MH);
	bool bMetaHumanHeadOnly = false;
	FName HiddenHeadBone;
	void UpdateWeapon();
	/** Cabelo do MetaHuman com vento: liga a simulação só no groom do cabelo e manda a velocidade do ar do
	 *  UEZWindSubsystem (direção, intensidade e rajadas) 10×/s. Barba, sobrancelhas e cílios não simulam. */
	void UpdateHairWind(float DeltaSeconds);
	float HairWindTimer = 0.f;

	void AttachWeapon(bool bInHand);
	mutable TWeakObjectPtr<USkeletalMeshComponent> MetaHumanBody;
	bool bWeaponDrawn = false;
	bool bPowerCasting = false;
	float PowerMoveScale = 1.f;
	double LastCombatTime = -1000.0;

	void Input_Move(const FInputActionValue& Value);
	void Input_MoveStop(const FInputActionValue& Value);
	void Input_LookMouse(const FInputActionValue& Value);
	void Input_LookGamepad(const FInputActionValue& Value);
	void Input_LookGamepadStop(const FInputActionValue& Value);
	void Input_ToggleSword(const FInputActionValue& Value);
	bool bManualDrawn = false;    // sacada pela tecla R: não volta sozinha para as costas
	bool bForceSheathe = false;   // guardada pela tecla R: não saca sozinha com inimigo perto (até o próximo golpe)
	void Input_JumpStart(const FInputActionValue& Value);
	void Input_JumpStop(const FInputActionValue& Value);
	void Input_Dodge(const FInputActionValue& Value);
	void Input_Dash(const FInputActionValue& Value);
	void Input_WalkStart(const FInputActionValue& Value);
	void Input_WalkStop(const FInputActionValue& Value);
	void Input_ToggleCamera(const FInputActionValue& Value);
	void Input_RotateCamera(const FInputActionValue& Value);
	void Input_Zoom(const FInputActionValue& Value);

	/** Rotação (só yaw) usada como referência do movimento: a da câmera ativa. */
	FRotator GetMovementBasis() const;
	FVector GetDesiredMoveDirection() const;
	void ApplyCameraModeInstant();
	void UpdateCamera(float DeltaSeconds);
	void UpdateMoveSpeed();

	/** Esquiva e dash: velocidade fixa numa direção por um tempo, respeitando colisão e rampas. */
	void StartBurst(const FVector& Direction, float Speed, float Duration);
	void EndBurst();

	EEZCameraMode CameraMode = EEZCameraMode::Isometric;
	float DesiredIsoArm = 1500.f;
	float DesiredTpsArm = 380.f;
	FVector2D LastMoveInput = FVector2D::ZeroVector;
	bool bWalkHeld = false;
	bool bBursting = false;
	FVector BurstDirection = FVector::ForwardVector;
	float SavedMaxAcceleration = 2048.f;
	double NextDodgeTime = 0.0;
	double NextDashTime = 0.0;
	FTimerHandle BurstTimer;
};
