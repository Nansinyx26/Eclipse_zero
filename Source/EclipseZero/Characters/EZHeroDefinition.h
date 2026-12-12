// Eclipse Zero · Definição de herói jogável.
// Espelha CHARACTER_DEFS de js/data/characters.js do projeto web original: tudo que o jogo sabe
// de um herói (identidade, atributos, equipamento, desbloqueio e visual) vem de um destes assets.

#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "EZHeroDefinition.generated.h"

class UAnimSequence;
class UBlendSpace;
class USkeletalMesh;
class UStaticMesh;
class UNiagaraSystem;

UCLASS(BlueprintType)
class ECLIPSEZERO_API UEZHeroDefinition : public UPrimaryDataAsset
{
	GENERATED_BODY()

public:
	/** Id do herói no jogo web (kael, lyra, drakos, sera, orion). Também é o id do salvamento. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Identidade")
	FName HeroId;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Identidade")
	FText DisplayName;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Identidade")
	FText Title;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Identidade")
	FText Role;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Identidade", meta = (MultiLine = true))
	FText Lore;

	/** Cor-tema do herói (HUD, rádio, cartões de aliado). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Identidade")
	FLinearColor ThemeColor = FLinearColor::White;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Atributos", meta = (ClampMin = "1"))
	float MaxHealth = 100.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Atributos", meta = (ClampMin = "0"))
	float MaxEnergy = 100.f;

	/** Velocidade original do jogo web (pixels/s). O personagem converte para cm/s. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Atributos", meta = (ClampMin = "1"))
	float WebMoveSpeed = 235.f;

	/** Raio do corpo no jogo web (pixels). Referência para colisão e alcance. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Atributos")
	float WebBodyRadius = 14.f;

	/** Ids de ABILITY_DEFS do jogo web (implementados na Fase 9). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Equipamento")
	TArray<FName> AbilityIds;

	/** Ids de ARMOR_DEFS do jogo web. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Equipamento")
	TArray<FName> ArmorIds;

	/** Ids de WEAPON_DEFS do jogo web. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Equipamento")
	TArray<FName> WeaponIds;

	/** always | chapter_complete | quest_complete | boss_defeated | flag (como no jogo web). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Desbloqueio")
	FName UnlockType = TEXT("always");

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Desbloqueio")
	int32 UnlockValue = 0;

	/** Malha com esqueleto (depois do rigging). Quando definida, substitui a malha sem esqueleto. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual")
	TSoftObjectPtr<USkeletalMesh> SkeletalMesh;

	/** Malha original do GLB, ainda sem esqueleto: usada enquanto o rigging não existe. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual")
	TSoftObjectPtr<UStaticMesh> UnriggedMesh;

	/** Ajuste da malha sem esqueleto em relação à cápsula (posição, giro e escala). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual")
	FTransform UnriggedMeshTransform;

	/** Ajuste da malha com esqueleto em relação à cápsula. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual")
	FTransform SkeletalMeshTransform;

	// ---- MetaHuman (Docs/sistemas/KAEL_METAHUMAN.md) ------------------------------------------------
	/** Blueprint montado pelo MetaHuman Creator (BP_MHC_...). Quando definido, é o visual do herói: o corpo
	 *  (componente "Body", esqueleto metahuman_base_skel) recebe as animações; rosto, grooms e roupa seguem o corpo. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|MetaHuman")
	TSoftClassPtr<AActor> MetaHumanBlueprint;

	/** O MetaHuman olha para +Y e tem os pés na origem: giro −90 e a meia altura da cápsula para baixo. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|MetaHuman")
	FTransform MetaHumanTransform = FTransform(FRotator(0.f, -90.f, 0.f), FVector(0.f, 0.f, -95.f));

	/** Só a cabeça do MetaHuman (rosto + cabelo/pelos) no corpo original do herói (SkeletalMesh + animações da ficha):
	 *  a cabeça original some (HideBoneByName) e a do MetaHuman vai presa ao osso da cabeça. O corpo do MetaHuman
	 *  não aparece. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|MetaHuman")
	bool bMetaHumanHeadOnly = false;

	/** Osso da cabeça no corpo original (some e recebe a cabeça do MetaHuman). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|MetaHuman")
	FName MetaHumanHeadBone = TEXT("head");

	/** Osso do corpo original que CARREGA a cabeça do MetaHuman. Não pode ser o osso escondido: um osso escondido por
	 *  HideBoneByName não passa a animação ao que está preso nele (a cabeça ficava parada no ar nos golpes). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|MetaHuman")
	FName MetaHumanAttachBone = TEXT("neck_01");

	/** Ajuste fino da cabeça (cm, no espaço do herói: X frente, Y direita, Z cima). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|MetaHuman")
	FVector MetaHumanHeadOffset = FVector::ZeroVector;

	/** Escala da cabeça; 0 = automática (altura da junta da cabeça do corpo original / a do MetaHuman). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|MetaHuman")
	float MetaHumanHeadScale = 0.f;

	/** Armadura com o esqueleto do corpo do MetaHuman: segue o corpo (leader pose). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|MetaHuman")
	TSoftObjectPtr<USkeletalMesh> ArmorMesh;

	/** Com armadura: esconde o corpo do MetaHuman (continua animando e guiando rosto, armadura e arma) e a roupa
	 *  padrão do Creator, que atravessariam a armadura. O pescoço é da malha do rosto; mãos e pés, da armadura. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|MetaHuman")
	bool bHideBodyUnderArmor = true;

	/** Peças de armadura no esqueleto do corpo do MetaHuman (Kael v2: camisa, peitoral, calça, botas, manoplas, Tassete,
	 *  manto). Cada uma vira um componente que segue o corpo (leader pose); o tecido do manto simula normalmente.
	 *  Com peças, o corpo do MetaHuman fica escondido se bHideBodyUnderArmor (continua animando). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|MetaHuman")
	TArray<TSoftObjectPtr<USkeletalMesh>> ArmorPieces;

	/** Peças de ArmorPieces que ficam direto sobre a pele (camisa de baixo, calça, botas, luvas). Tirar uma delas no
	 *  inventário mostra o corpo do MetaHuman (a pele aparece onde ela cobria); tirar as de cima (peitoral, Tassete,
	 *  manto) não mostra o corpo. Vazio: qualquer peça tirada mostra o corpo. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|MetaHuman")
	TArray<TSoftObjectPtr<USkeletalMesh>> SkinLayerArmorPieces;

	/** Elmo (malha presa ao osso da cabeça do corpo). A tecla H coloca e tira, tocando HelmetAnim. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|MetaHuman")
	TSoftObjectPtr<USkeletalMesh> HelmetMesh;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|MetaHuman")
	bool bHelmetStartsOn = false;

	/** Animação de levar as mãos à cabeça (a mesma para colocar e tirar). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|MetaHuman")
	TSoftObjectPtr<UAnimSequence> HelmetAnim;

	/** Fração da HelmetAnim em que o elmo aparece/some (mãos na cabeça). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|MetaHuman", meta = (ClampMin = "0", ClampMax = "1"))
	float HelmetSwapFraction = 0.45f;

	/** Segundos em que o elmo se forma (colocar: do pescoço para cima) ou evapora (tirar: de cima para baixo), começando
	 *  na troca. Parâmetro de material "Formacao" (0 = sem elmo, 1 = inteiro). 0 = troca na hora. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|MetaHuman", meta = (ClampMin = "0"))
	float HelmetFormSeconds = 0.8f;

	/** Efeitos (Niagara) presos à cabeça ao formar e ao evaporar o elmo. Parâmetros de usuário: "Malha" (componente
	 *  do elmo, para nascer partículas na superfície) e "Duracao" (HelmetFormSeconds). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|MetaHuman")
	TSoftObjectPtr<UNiagaraSystem> HelmetFormFx;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|MetaHuman")
	TSoftObjectPtr<UNiagaraSystem> HelmetEvaporateFx;

	/** Grooms do MetaHuman escondidos com o elmo (nomes dos componentes). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|MetaHuman")
	TArray<FName> HelmetHidesGrooms = { TEXT("Hair"), TEXT("Fuzz") };

	// ---- Arma visível ------------------------------------------------------------------------------
	/** Malha da arma principal (ex.: Tempestade Nula do Kael). Vai na mão durante o combate e nas costas fora dele. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|Arma")
	TSoftObjectPtr<UStaticMesh> WeaponMesh;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|Arma")
	FName WeaponHandBone = TEXT("hand_r");

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|Arma")
	FTransform WeaponHandTransform;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|Arma")
	FName WeaponBackBone = TEXT("spine_05");

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|Arma")
	FTransform WeaponBackTransform;

	/** Segundos depois do último golpe (ou dano) em que a arma continua na mão. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|Arma", meta = (ClampMin = "0"))
	float WeaponDrawnSeconds = 6.f;

	/** Partículas em volta da arma (ator do Spline VFX: a spline vai da empunhadura à ponta e segue a arma, na mão
	 *  e nas costas). Vazio = sem partículas. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|Arma")
	TSoftClassPtr<AActor> WeaponAuraFx;

	/** Parâmetros float do Niagara da aura (sem "User."), ex.: _ColorHue, _Width, _Brightness. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|Arma")
	TMap<FName, float> WeaponAuraParams;

	/** Multiplica _Brightness da aura com a arma na mão (combate); nas costas fica o valor base. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|Arma", meta = (ClampMin = "0"))
	float WeaponAuraCombatBoost = 1.8f;

	/** Inimigo vivo a menos desta distância (cm) mantém a arma na mão (não guarda no meio da luta). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|Arma", meta = (ClampMin = "0"))
	float WeaponKeepDrawnEnemyRadius = 1500.f;

	/** Animação de guardar a arma (opcional). Sem ela a arma vai para as costas na hora. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|Arma")
	TSoftObjectPtr<UAnimSequence> SheatheAnim;

	/** Segundos dentro de SheatheAnim em que a arma passa da mão para as costas. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Visual|Arma", meta = (ClampMin = "0"))
	float SheatheAttachTime = 0.5f;

	/** Sacar a arma das costas (mão vai ao cabo, pega e traz à guarda). Toca quando o herói vai lutar com a arma
	 *  guardada; o golpe pedido espera a pega. A arma passa para a mão em DrawAttachTime (s). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animacao|Idle")
	TSoftObjectPtr<UAnimSequence> DrawAnim;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animacao|Idle", meta = (ClampMin = "0"))
	float DrawAttachTime = 0.4f;

	// ---- Idles (T-040, P-29/P-39) ---------------------------------------------------------------------
	/** Variações tocadas de vez em quando parado em exploração (olhar em volta, ajustar postura…). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animacao|Idle")
	TArray<TSoftObjectPtr<UAnimSequence>> IdleVariations;

	/** Variações parado com a arma na mão (guarda de combate). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animacao|Idle")
	TArray<TSoftObjectPtr<UAnimSequence>> CombatIdleVariations;

	/** Intervalo (s, mínimo e máximo) parado antes de tocar uma variação; sorteado a cada vez. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animacao|Idle")
	FVector2D IdleVariationInterval = FVector2D(7.f, 14.f);

	// ---- Animações (modo Single Node: blend space de locomoção + animações por estado) --------------
	// Hoje são as animações-base do manequim UE5 redirecionadas (substituição temporária, ver
	// Docs/sistemas/HEROI_CAMERA_MOVIMENTO.md); as de cada classe entram na Fase 9 sem mudar o código.

	/** Parado/andar/correr; eixo horizontal = velocidade (cm/s). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animacao")
	TSoftObjectPtr<UBlendSpace> LocomotionBlendSpace;

	/** Parado/andar/correr com a arma GUARDADA (exploração). Vazio = usa LocomotionBlendSpace. O conjunto Paragon do
	 *  Kael (Kwang) anda e fica parado com o braço de quem segura a espada, mesmo com ela nas costas. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animacao")
	TSoftObjectPtr<UBlendSpace> StowedLocomotionBlendSpace;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animacao") TSoftObjectPtr<UAnimSequence> JumpAnim;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animacao") TSoftObjectPtr<UAnimSequence> FallAnim;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animacao") TSoftObjectPtr<UAnimSequence> DodgeAnim;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animacao") TSoftObjectPtr<UAnimSequence> HitAnim;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animacao") TSoftObjectPtr<UAnimSequence> DeathAnim;

	/** Golpes leves em sequência do combo (1º, 2º, 3º…). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animacao") TArray<TSoftObjectPtr<UAnimSequence>> LightAttackAnims;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animacao") TSoftObjectPtr<UAnimSequence> HeavyAttackAnim;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animacao") TSoftObjectPtr<UAnimSequence> ChargedAttackAnim;

	/** Animação própria de cada golpe (id da DT_Attacks: light1, thrust, slam…); tem prioridade sobre as listas acima.
	 *  Kael: golpes de espada criados no projeto (Tools/Animacao/golpes_kael.py). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animacao") TMap<FName, TSoftObjectPtr<UAnimSequence>> AttackAnims;

	/** Janela do corte de cada golpe em AttackAnims: segundos na animação em que a ponta da espada passa rápido
	 *  (X início, Y fim), medidos por Tools/Animacao/janela_corte.py. O herói começa a animação num ponto e numa
	 *  velocidade que fazem essa janela coincidir com a fase ativa do golpe (DT_Attacks). Sem janela: duração inteira. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animacao") TMap<FName, FVector2D> AttackHitWindows;

	/** Retrato circular da HUD (rosto do herói; Kael: T_Kael_RetratoHUD, do MetaHuman definitivo). Vazio = silhueta. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Apresentacao") TSoftObjectPtr<class UTexture2D> HudPortrait;

	/** Efeitos dos poderes (atores de efeito em spline do Free Spline VFX: um SplineComponent + Niagara que segue a
	 *  spline). Raio: na lâmina durante os golpes e do fio até cada alvo atingido. Anel: no chão em volta do herói nos
	 *  golpes de área (Shape Circle) e nos poderes (bAbility). Vazio = sem o efeito. Kael: ElectricLightning e EnergyLoop. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Efeitos") TSoftClassPtr<AActor> PowerLightningFx;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Efeitos") TSoftClassPtr<AActor> PowerRingFx;

	/** Parâmetros de usuário do Niagara aplicados aos efeitos (nome sem "User.", ex.: _ColorHue, _Width, _Brightness). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Efeitos") TMap<FName, float> PowerFxParams;

	/** Parado com a arma na mão (guarda de combate, em laço). Vazio = usa o parado do blend space. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animacao") TSoftObjectPtr<UAnimSequence> CombatIdleAnim;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animacao") TSoftObjectPtr<UAnimSequence> DashAnim;

	virtual FPrimaryAssetId GetPrimaryAssetId() const override
	{
		return FPrimaryAssetId(TEXT("EZHero"), HeroId.IsNone() ? GetFName() : HeroId);
	}
};
