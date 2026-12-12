// Eclipse Zero · Instanciador de peças modulares (meio-fio, canaleta, tampas, módulos de muralha...): uma malha e uma
// lista de transformações desenhadas como instâncias hierárquicas (HISM) — milhares de peças sem um ator por peça.
// Preenchido por scripts (Tools/Pisos/aplicar_pecas_metropole.py). Docs/sistemas/PAVIMENTACAO_CIDADES.md, etapa P4.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EZPieceInstancer.generated.h"

class UHierarchicalInstancedStaticMeshComponent;
class UStaticMesh;
class UMaterialInterface;

UCLASS()
class ECLIPSEZERO_API AEZPieceInstancer : public AActor
{
	GENERATED_BODY()

public:
	AEZPieceInstancer();

	virtual void OnConstruction(const FTransform& Transform) override;

	/** Refaz as instâncias a partir de Mesh e Transforms. */
	UFUNCTION(CallInEditor, BlueprintCallable, Category = "EZ|Pieces")
	void Rebuild();

	/** Malha de cada instância. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Pieces") TObjectPtr<UStaticMesh> Mesh;
	/** Materiais por slot no lugar dos da malha (vazio ou nulo = o da malha). Ex.: concreto mais escuro na Metrópole. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Pieces") TArray<TObjectPtr<UMaterialInterface>> Materials;
	/** Transformações relativas ao ator. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Pieces") TArray<FTransform> Transforms;
	/** Colisão das peças (a da malha: caixa simples ou complexa). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Pieces") bool bCollision = true;
	/** Distância (cm) em que as peças somem; 0 = não somem. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Pieces") float CullDistance = 0.f;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|Pieces")
	TObjectPtr<UHierarchicalInstancedStaticMeshComponent> Instances;

	UFUNCTION(BlueprintPure, Category = "EZ|Pieces")
	int32 GetInstanceCount() const;
};
