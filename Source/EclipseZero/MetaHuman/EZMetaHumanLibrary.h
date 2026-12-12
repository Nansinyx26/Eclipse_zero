// Eclipse Zero · Aplica a aparência escolhida num MetaHuman montado (runtime) e grava as variações do rosto como
// morph targets (editor). Ver EZMetaHumanTypes.h e Docs/sistemas/METAHUMAN_SISTEMA.md.

#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "MetaHuman/EZMetaHumanTypes.h"
#include "EZMetaHumanLibrary.generated.h"

class USkeletalMesh;
class USkeletalMeshComponent;

UCLASS()
class ECLIPSEZERO_API UEZMetaHumanLibrary : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	/** Aplica tudo de uma vez no ator montado (BP_MH_*): pele, olhos, cabelos e pelos (groom + cor), roupa, traços do
	 *  rosto (morph targets) e corpo (escala). Mudanças aparecem no mesmo quadro. */
	UFUNCTION(BlueprintCallable, Category = "EZ|MetaHuman")
	static void ApplyLook(AActor* MetaHuman, const FEZMetaHumanLook& Look);

	/** "vaga:groom" e os pesos dos traços (testes). */
	UFUNCTION(BlueprintPure, Category = "EZ|MetaHuman")
	static TArray<FString> DescribeLook(AActor* MetaHuman);

	/** Componente de malha do ator pelo nome (Body, Face...). */
	UFUNCTION(BlueprintPure, Category = "EZ|MetaHuman")
	static USkeletalMeshComponent* FindMeshComponent(AActor* MetaHuman, FName Name);

	/** EDITOR: grava em Target um morph que recolhe os vértices abaixo da junta Bone (+OffsetCm) para perto do eixo
	 *  dela (Keep = fração da distância ao eixo que fica) numa faixa de BlendCm. Uso: esconder o colo/peito do rosto do
	 *  MetaHuman dentro da gola quando só a cabeça vai no corpo original. Não apaga vértices (o rig facial fica intacto). */
	UFUNCTION(BlueprintCallable, Category = "EZ|MetaHuman|Editor")
	static int32 BakeCollapseBelowBone(USkeletalMesh* Target, FName Morph, FName Bone, float OffsetCm = 0.f, float BlendCm = 4.f,
		float Keep = 0.3f);

	/** EDITOR: grava em Target (o rosto montado) o morph Morph = Variant − Base (cabeças exportadas pelo Creator, mesma
	 *  topologia entre si). Cada vértice de cada LOD de Target pega a diferença do vértice mais próximo da Base.
	 *  Devolve quantos vértices receberam deslocamento (0 fora do editor). */
	UFUNCTION(BlueprintCallable, Category = "EZ|MetaHuman|Editor")
	static int32 BakeMorphFromVariant(USkeletalMesh* Target, USkeletalMesh* BaseExport, USkeletalMesh* VariantExport, FName Morph,
		float MaxDistance = 1.5f);
};
