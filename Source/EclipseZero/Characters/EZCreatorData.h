// Eclipse Zero · Dados da criação de personagem (js/criacao/dados.js do original, lidos em tempo de execução:
// PERS_APAR, PERS_CLASSES, PERS_GLB, cores) e os ativos de cada corpo (malha, animações redirecionadas).
// O asset DA_Criacao é gerado por Tools/Criacao/gerar_dados_criacao.py; não edite à mão.

#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "EZCreatorData.generated.h"

class UAnimSequence;
class UBlendSpace;
class USkeletalMesh;
class UMaterialInterface;

/** Um campo da aparência (PERS_APAR): nome, opções (e cores, quando é de cor) e a aba onde aparece. */
USTRUCT(BlueprintType)
struct ECLIPSEZERO_API FEZCreatorField
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName Key;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FText Name;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<FText> Options;
	/** Rótulos curtos (−−, −, •, +, ++) dos controles de 5 passos. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<FText> Short;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<FLinearColor> Colors;
	/** Aba do estilo Realista (CRIA_CATS: corpo, rosto, forma, cabelo, barba, fios, olhos, cores) ou "estilizado". */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName Category;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 Default = 0;
};

/** Uma classe (PERS_CLASSES): luta como o herói-base, com os próprios atributos. */
USTRUCT(BlueprintType)
struct ECLIPSEZERO_API FEZCreatorClass
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName Id;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FText Name;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName BaseHero;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FText Role;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, meta = (MultiLine = true)) FText Description;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FLinearColor Color = FLinearColor::White;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Health = 100.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Energy = 100.f;
	/** Velocidade do original (pixels/s). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float WebSpeed = 230.f;
	/** Atributos (Força, Agilidade…) e notas de 0 a 1 (vida, energia, ataque, defesa, velocidade). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TMap<FString, int32> Attributes;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TMap<FString, float> Ratings;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<FText> Lines;
	/** Aparência inicial da classe (persAparenciaPadrao). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TMap<FName, int32> DefaultAppearance;
	/** Peitoral do conjunto do Iniciado: gibão leve (ini_peitoral) ou couraça (ini_armadura). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName StarterChest = TEXT("ini_peitoral");
};

/** Um corpo (corpoG): a malha com esqueleto e as animações redirecionadas do manequim. */
USTRUCT(BlueprintType)
struct ECLIPSEZERO_API FEZBodyAssets
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName Id;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TSoftObjectPtr<USkeletalMesh> Mesh;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TSoftObjectPtr<UBlendSpace> Locomotion;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TSoftObjectPtr<UAnimSequence> Idle;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TSoftObjectPtr<UAnimSequence> Walk;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TSoftObjectPtr<UAnimSequence> Jog;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TSoftObjectPtr<UAnimSequence> Jump;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TSoftObjectPtr<UAnimSequence> Fall;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TSoftObjectPtr<UAnimSequence> Dodge;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TSoftObjectPtr<UAnimSequence> Hit;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TSoftObjectPtr<UAnimSequence> Death;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<TSoftObjectPtr<UAnimSequence>> LightAttacks;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TSoftObjectPtr<UAnimSequence> HeavyAttack;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TSoftObjectPtr<UAnimSequence> ChargedAttack;
};

/** Personagem criado (Perfis do original): nome, classe e as escolhas da aparência. */
USTRUCT(BlueprintType)
struct ECLIPSEZERO_API FEZCharacterProfile
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString Name;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName ClassId;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TMap<FName, int32> Appearance;
	/** Peitoral escolhido no EQUIPAMENTO (vazio = o da classe). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName StarterChest;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bHideHood = false;

	bool IsValid() const { return !Name.IsEmpty() && !ClassId.IsNone(); }
};

UCLASS(BlueprintType)
class ECLIPSEZERO_API UEZCreatorData : public UPrimaryDataAsset
{
	GENERATED_BODY()

public:
	/** /Game/EclipseZero/Data/Creator/DA_Criacao (carregado na primeira chamada). */
	UFUNCTION(BlueprintPure, Category = "EZ|Creator")
	static UEZCreatorData* Get();

	/** Os 33 campos, na ordem do original. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Creator") TArray<FEZCreatorField> Fields;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Creator") TArray<FEZCreatorClass> Classes;
	/** corpoG: Masculino, Feminino, Atlético, Atlética. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Creator") TArray<FEZBodyAssets> Bodies;
	/** Peças por opção (índice do campo; None = sem). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Creator") TArray<FName> Faces;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Creator") TArray<FName> Hairs;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Creator") TArray<FName> Beards;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Creator") TArray<FName> Mustaches;
	/** Conjunto do Iniciado (capuz, luvas, calças, botas, capa; o peitoral vem da classe ou da escolha). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Creator") TArray<FName> StarterSet;
	/** Regiões do corpo que cada peça vestida esconde (botas → pes...). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Creator") TMap<FName, FString> Hides;
	/** Pasta das malhas: <PiecesRoot>/<corpo>/<peça>. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Creator") FString PiecesRoot = TEXT("/Game/EclipseZero/Characters/Criacao");
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|Creator") FString MaterialsRoot = TEXT("/Game/EclipseZero/Characters/Criacao/Materiais");

	const FEZCreatorField* FindField(FName Key) const;
	const FEZCreatorClass* FindClass(FName Id) const;
	/** Aparência inicial da classe com todos os campos preenchidos. */
	TMap<FName, int32> DefaultAppearance(FName ClassId) const;
};
