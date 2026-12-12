// Eclipse Zero · Bloco de cidade montado por caixas, como o original monta em 3D os distritos da praça da Aurora
// (js/mundo/cidade.js, Cidade.modelo3D: caixa da parede, laje do telhado, porta escura, luz da porta, janelas acesas
// e o letreiro) e as salas dos interiores (piso, paredes). Cada caixa tem cor e brilho (dados primitivos do
// material M_EZCor: cor nos índices 0–3, brilho no 4). Também guarda luzes pontuais e letreiros de texto.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EZCityBlock.generated.h"

class UMaterialInterface;
class UStaticMesh;

USTRUCT(BlueprintType)
struct ECLIPSEZERO_API FEZCityBox
{
	GENERATED_BODY()

	/** Centro da caixa (local, cm). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FVector Center = FVector::ZeroVector;
	/** Tamanho total (cm). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FVector Size = FVector(100.f);
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Yaw = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FLinearColor Color = FLinearColor(0.3f, 0.3f, 0.3f);
	/** Emissivo (0 = sem brilho): janelas, portas e letreiros acesos. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Glow = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bCollision = true;
	/** Cilindro (anéis da praça, monumento) em vez de caixa. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bCylinder = false;
	/** Só a face de baixo aparece (teto dos interiores: invisível para a câmera isométrica, que vê de cima). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bCeiling = false;
	/** Tecido (bandeiras): usa o ClothMaterial do bloco, que tremula com o vento (Tools/Clima/clima_bandeiras.py). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bCloth = false;
	/** Só colisão: a caixa segura o jogador mas não é desenhada (o piso visual é outro: M_EZ_Piso com relevo,
	 *  Tools/Pisos/aplicar_pisos_aurora.py). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bCollisionOnly = false;
};

USTRUCT(BlueprintType)
struct ECLIPSEZERO_API FEZCityLight
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) FVector Location = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FLinearColor Color = FLinearColor(1.f, 0.75f, 0.45f);
	/** Candelas. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Intensity = 40.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Radius = 900.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bShadows = false;
};

USTRUCT(BlueprintType)
struct ECLIPSEZERO_API FEZCitySign
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) FText Text;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FVector Location = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Yaw = 0.f;
	/** Altura das letras (cm). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Size = 40.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FLinearColor Color = FLinearColor(1.f, 0.85f, 0.55f);
};

UCLASS()
class ECLIPSEZERO_API AEZCityBlock : public AActor
{
	GENERATED_BODY()

public:
	AEZCityBlock();

	virtual void OnConstruction(const FTransform& Transform) override;

	/** Refaz os componentes a partir de Boxes, Lights e Signs. */
	UFUNCTION(CallInEditor, BlueprintCallable, Category = "EZ|City")
	void Rebuild();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|City") TArray<FEZCityBox> Boxes;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|City") TArray<FEZCityLight> Lights;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|City") TArray<FEZCitySign> Signs;

	/** Material com cor/brilho por dados primitivos (/Game/EclipseZero/Materials/M_EZCor). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|City") TObjectPtr<UMaterialInterface> BaseMaterial;
	/** Material das caixas de tecido (bCloth): /Game/EclipseZero/Clima/MI_EZCor_Tecido (M_EZCor com a chave Tecido). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|City") TObjectPtr<UMaterialInterface> ClothMaterial;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|City") TObjectPtr<UStaticMesh> BoxMesh;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|City") TObjectPtr<UStaticMesh> CylinderMesh;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|City") TObjectPtr<UStaticMesh> PlaneMesh;
};
