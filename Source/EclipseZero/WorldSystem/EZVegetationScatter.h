// Eclipse Zero · Vegetação de uma zona (kit de natureza do original, js/mundo/natureza3d.js): árvores, borda da mata,
// obstáculos baixos e enfeites do chão, com as proporções de cada tipo do original. Instâncias em lote (HISM),
// determinísticas pela semente; apoiadas no terreno por traço vertical (só pousa no Landscape).

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EZVegetationScatter.generated.h"

class USkeletalMesh;

class UHierarchicalInstancedStaticMeshComponent;
class UStaticMesh;

USTRUCT(BlueprintType)
struct ECLIPSEZERO_API FEZScatterLayer
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<TSoftObjectPtr<UStaticMesh>> Meshes;
	/** Malhas com esqueleto (árvores Megaplants/PVE da 5.8: Nanite com vento dinâmico), instanciadas por um
	 *  UInstancedSkinnedMeshComponent por malha. Entram no mesmo sorteio ponderado, depois de Meshes: os pesos de
	 *  Weights seguem a ordem Meshes e depois SkinnedMeshes. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<TSoftObjectPtr<USkeletalMesh>> SkinnedMeshes;
	/** Peso de cada malha (mesma ordem). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<float> Weights;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Count = 20;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FVector2D ScaleRange = FVector2D(0.85f, 1.2f);
	/** Só na faixa da borda da zona (a mata em volta). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bBorderOnly = false;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bCollision = true;
};

UCLASS()
class ECLIPSEZERO_API AEZVegetationScatter : public AActor
{
	GENERATED_BODY()

public:
	AEZVegetationScatter();

	virtual void OnConstruction(const FTransform& Transform) override;

	/** Gera de novo as instâncias (o construtor de regiões chama depois de preencher as camadas). */
	UFUNCTION(CallInEditor, BlueprintCallable, Category = "EZ|Vegetation")
	void Rebuild();

	/** Tamanho da zona (cm), com origem no canto. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Vegetation") FVector2D Area = FVector2D(7500.f, 7500.f);
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Vegetation") int32 Seed = 1;
	/** Largura da borda (fração do lado da zona). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Vegetation") float BorderWidth = 0.12f;
	/** Raio (cm) livre em volta das estruturas da zona (não planta árvore dentro de casa). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Vegetation") float StructureClearance = 600.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Vegetation") TArray<FEZScatterLayer> ScatterLayers;
	/** Pontos a evitar (centros das estruturas, caminhos), em coordenadas do mundo. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Vegetation") TArray<FVector> AvoidPoints;

	/** Altura mínima do chão (cm) para plantar (acima da praia/nível do mar). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Vegetation") float MinHeight = -1.0e9f;
	/** Inclinação máxima do chão (graus) para plantar (fora dos penhascos). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Vegetation") float MaxSlopeDegrees = 90.f;

	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "EZ|Vegetation") int32 PlacedInstances = 0;

	/** Provedor de transformação das malhas com esqueleto (Dynamic Wind: as Megaplants balançam com o vento). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Vegetation")
	TSoftObjectPtr<class UTransformProviderData> WindProvider;

protected:
	virtual void BeginPlay() override;

private:
	void ApplyWindProvider();
};
