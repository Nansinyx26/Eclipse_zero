// Eclipse Zero · Tecido (Chaos Cloth) nas peças de armadura com esqueleto, ex.: o manto do Kael v2.
// Ferramenta de editor chamada pelo Python (Tools/ArmorPipeline/ue_tecido_manto.py).
// Ver Docs/sistemas/DOCUMENTACAO_FISICA_DAS_ROUPAS_CHAOS_CLOTH.md.

#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "EZClothLibrary.generated.h"

class USkeletalMesh;
class UPhysicsAsset;

/** Comportamento físico de um tipo de tecido (prompt FISICA_ROUPAS §8). Unidades do Chaos Cloth: densidade em kg/m²,
 *  distâncias em cm. Presets em Tools/ArmorPipeline/tecido/*.json. */
USTRUCT(BlueprintType)
struct FEZClothPreset
{
	GENERATED_BODY()

	/** Massa por área (kg/m²). Manto pesado ~0,6; tecido comum ~0,35; seda ~0,15. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tecido") float Density = 0.35f;
	/** Rigidez de estiramento (0–1). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tecido") float EdgeStiffness = 1.f;
	/** Rigidez de dobra (0–1): menor = cai e dobra mais. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tecido") float BendingStiffness = 1.f;
	/** Amortecimento global (0–1): tira tremor e oscilação sem fim. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tecido") float Damping = 0.01f;
	/** Amortecimento local (0–1): suaviza o movimento relativo entre vértices vizinhos. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tecido") float LocalDamping = 0.f;
	/** Espessura de colisão com o corpo (cm). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tecido") float CollisionThickness = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tecido") float Friction = 0.8f;
	/** Detecção contínua de colisão (golpes e corridas rápidas não atravessam as pernas). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tecido") bool bUseCCD = false;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tecido") bool bUseSelfCollisions = false;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tecido") float SelfCollisionThickness = 2.f;
	/** Quanto do movimento do personagem passa para o tecido (inércia): 1 = tudo, 0 = nada. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tecido") float LinearVelocityScale = 0.75f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tecido") float AngularVelocityScale = 0.75f;
	/** Arrasto e sustentação do ar (resposta ao vento). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tecido") float Drag = 0.035f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tecido") float Lift = 0.035f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tecido") float GravityScale = 1.f;
	/** Iterações do solver (estabilidade de peças longas). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tecido") int32 Iterations = 1;
};

UCLASS()
class ECLIPSEZERO_API UEZClothLibrary : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	/** EDITOR: transforma a seção SectionIndex do LOD LodIndex da malha em tecido (ferramenta de roupa da malha com
	 *  esqueleto, simulada pelo Chaos Cloth). Distância máxima pela altura do vértice (cm, espaço da malha): 0 acima de
	 *  PresoAcimaZ (segue o skinning, preso nos ombros), subindo suave até MaxDistanciaCm em SoltoAbaixoZ (barra solta).
	 *  Colisão: esferas e cápsulas de Colisao (o PhysicsAsset do corpo). Se a seção já tiver tecido, ele é refeito.
	 *  A ligação é gravada como no editor de malha (FSkeletalMeshClothingSystemUtilities), para sobreviver à reconstrução.
	 *  Devolve um resumo em texto. Fora do editor não faz nada. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Tecido|Editor")
	static FString CreateClothFromSection(USkeletalMesh* Mesh, int32 LodIndex, int32 SectionIndex, UPhysicsAsset* Colisao,
		float PresoAcimaZ = 150.f, float SoltoAbaixoZ = 100.f, float MaxDistanciaCm = 40.f);

	/** EDITOR: aplica o preset nas configurações Chaos de todos os tecidos da malha. Devolve um resumo em texto. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Tecido|Editor")
	static FString ApplyClothPreset(USkeletalMesh* Mesh, const FEZClothPreset& Preset);

	/** Se a seção usa tecido (ligação gravada). */
	UFUNCTION(BlueprintPure, Category = "EZ|Tecido")
	static bool IsSectionUsingCloth(USkeletalMesh* Mesh, int32 LodIndex, int32 SectionIndex);

	/** EDITOR: tira do PhysicsAsset os corpos cujo osso contém algum dos textos (ex.: "upperarm", "hand") e as restrições
	 *  ligadas a eles. Usar numa CÓPIA do PhysicsAsset do corpo, só para a colisão do tecido: o manto não pode enganchar
	 *  nos braços e nas mãos (subia junto ao levantar os braços). Devolve um resumo em texto. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Tecido|Editor")
	static FString RemovePhysicsBodies(UPhysicsAsset* Asset, const TArray<FString>& BoneNameContains);

	/** EDITOR: refaz a distância máxima dos tecidos "Tecido_*" da malha pela distância até um OSSO (pose de referência,
	 *  ex.: neck_01 = nuca), em vez da altura: 0 até RaioPresoCm (preso, segue o skinning), subindo suave (smoothstep) até
	 *  MaxDistanciaCm em RaioSoltoCm e além (solto). EscalaEixos deforma a esfera em elipsoide (eixos da malha; ex. X 2 =
	 *  zona presa mais estreita em X). Manto do Kael v2: preso só na nuca, ombros e barra livres.
	 *  BackstopRaioCm > 0 grava também o backstop (o tecido não passa para dentro da posição com skin além de
	 *  BackstopDistanciaCm; precisa de normais para fora). 0 desliga os mapas de backstop. Devolve um resumo em texto. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Tecido|Editor")
	static FString SetMaxDistanceFromBone(USkeletalMesh* Mesh, FName Osso, float RaioPresoCm = 10.f, float RaioSoltoCm = 35.f,
		float MaxDistanciaCm = 60.f, FVector EscalaEixos = FVector(1.f, 1.f, 1.f), float BackstopRaioCm = 0.f,
		float BackstopDistanciaCm = 0.f);
};
