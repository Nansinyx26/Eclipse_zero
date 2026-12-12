// Eclipse Zero · Personalização de MetaHumans em runtime: a aparência escolhida pelo jogador e o catálogo de opções.
// Criação no EDITOR (MetaHuman Creator, Tools/MetaHuman): personagens-base montados no pipeline otimizado, variações do
// rosto gravadas como morph targets e bindings de groom para cada rosto. Personalização no JOGO (este código):
// parâmetros de material (pele, olhos, cabelo, roupa), morph targets do rosto, troca de groom e escala do corpo.

#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "EZMetaHumanTypes.generated.h"

class UAnimSequence;
class UGroomAsset;
class UGroomBindingAsset;
class UTexture2D;

/** Aparência escolhida no criador (salva com o perfil). Controles −1…+1; índices nas listas do catálogo. */
USTRUCT(BlueprintType)
struct ECLIPSEZERO_API FEZMetaHumanLook
{
	GENERATED_BODY()

	/** Personagem-base (corpo + rosto montados): 0 masculino, 1 feminino. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Base = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Height = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Build = 0.f;
	/** Traços do rosto (id do traço → −1…+1): nariz, boca, olhos, sobrancelhas, mandibula, queixo, largura. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TMap<FName, float> Face;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 SkinTone = 2;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 EyeColor = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Hair = 1;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 HairColor = 1;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Eyebrows = 1;
	/** 0 = sem barba/bigode. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Beard = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Mustache = 0;
	/** −1 = a cor do cabelo. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 BeardColor = -1;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 ClothColor = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 ClothDetail = 1;
};

/** Personagem MetaHuman criado pelo jogador. */
USTRUCT(BlueprintType)
struct ECLIPSEZERO_API FEZMetaHumanProfile
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) FString Name;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName ClassId;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FEZMetaHumanLook Look;

	bool IsValid() const { return !Name.IsEmpty(); }
};

/** Personagem-base: o Blueprint montado pelo MetaHuman Creator. */
USTRUCT(BlueprintType)
struct ECLIPSEZERO_API FEZMHBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName Id;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FText Name;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TSoftClassPtr<AActor> Blueprint;
};

/** Um groom do guarda-roupa (cabelo, sobrancelhas, barba, bigode) com o binding para o rosto de cada base. */
USTRUCT(BlueprintType)
struct ECLIPSEZERO_API FEZMHGroom
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly) FText Name;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TSoftObjectPtr<UGroomAsset> Groom;
	/** Um por base (mesma ordem de Bases). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<TSoftObjectPtr<UGroomBindingAsset>> Bindings;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TSoftObjectPtr<UTexture2D> Thumbnail;
};

/** Uma cor da paleta: multiplicador (pele, olhos, roupa) ou melanina/vermelhidão (cabelo). */
USTRUCT(BlueprintType)
struct ECLIPSEZERO_API FEZMHColor
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly) FText Name;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FLinearColor Color = FLinearColor::White;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Melanin = 0.5f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Redness = 0.2f;
};

/** Um traço do rosto: o morph target gravado no rosto de cada base. */
USTRUCT(BlueprintType)
struct ECLIPSEZERO_API FEZMHFeature
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName Id;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FText Name;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName Morph;
};

UCLASS(BlueprintType)
class ECLIPSEZERO_API UEZMetaHumanCatalog : public UPrimaryDataAsset
{
	GENERATED_BODY()

public:
	/** /Game/EclipseZero/Characters/MetaHumans/Presets/DA_MetaHumanCatalogo (gerado por Tools/MetaHuman/mh_catalogo.py). */
	UFUNCTION(BlueprintPure, Category = "EZ|MetaHuman")
	static UEZMetaHumanCatalog* Get();

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|MetaHuman") TArray<FEZMHBase> Bases;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|MetaHuman") TArray<FEZMHGroom> Hairs;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|MetaHuman") TArray<FEZMHGroom> Eyebrows;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|MetaHuman") TArray<FEZMHGroom> Beards;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|MetaHuman") TArray<FEZMHGroom> Mustaches;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|MetaHuman") TArray<FEZMHColor> SkinTones;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|MetaHuman") TArray<FEZMHColor> EyeColors;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|MetaHuman") TArray<FEZMHColor> HairColors;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|MetaHuman") TArray<FEZMHColor> ClothColors;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|MetaHuman") TArray<FEZMHFeature> Features;
	/** Poses da prévia: parado, andando, correndo, golpe, golpe carregado (animações do jogo no esqueleto do MetaHuman). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "EZ|MetaHuman") TArray<TSoftObjectPtr<UAnimSequence>> PreviewAnims;
};
