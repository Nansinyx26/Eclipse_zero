#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "EZWorldLibrary.generated.h"

class UMaterialInterface;

/**
 * Ferramentas de construção do mundo aberto (editor).
 * A Unreal 5.8 não expõe ao Python a criação de uma paisagem nova (só importar altura/peso numa existente);
 * esta biblioteca faz o mesmo que o botão "New Landscape" do modo Landscape: ALandscapeProxy::Import +
 * ULandscapeSubsystem::ChangeGridSize (proxies de streaming do World Partition).
 */
UCLASS()
class ECLIPSEZERO_API UEZWorldLibrary : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	/**
	 * Regenera a grama da paisagem (Landscape Grass Type) em volta das posições dadas, na hora (síncrono).
	 * O sistema de grama segue as câmeras do streaming; com a janela do editor minimizada o PIE não registra nenhuma e
	 * a grama não nasce (nem aparece nas fotos por SceneCapture). Para testes e fotos; o jogo normal não precisa.
	 */
	UFUNCTION(BlueprintCallable, Category = "EclipseZero|Mundo", meta = (WorldContext = "WorldContextObject"))
	static int32 RegenerateGrassAt(UObject* WorldContextObject, const TArray<FVector>& CameraLocations, bool bFlush = false);

	/**
	 * Cria uma paisagem nova no mundo do editor a partir de um arquivo .r16 (uint16 little-endian, linha a linha,
	 * (Componentes × 127 + 1)² amostras; 32768 = altura 0).
	 * @param ComponentsPerSide   componentes por lado (1 seção de 127 quads por componente)
	 * @param QuadSizeCm          tamanho do quad em cm (escala X/Y da paisagem)
	 * @param ZScale              escala Z da paisagem (100 = ±256 m, 1/128 m por unidade)
	 * @param Center              centro da paisagem no mundo (cm)
	 * @param GridSizeInComponents tamanho da célula de streaming (World Partition), em componentes
	 * @return a paisagem criada, ou nullptr (o motivo vai para o log)
	 */
	UFUNCTION(BlueprintCallable, Category = "EclipseZero|Mundo", meta = (WorldContext = "WorldContextObject"))
	static AActor* CreateLandscapeFromR16(UObject* WorldContextObject, const FString& R16Path, int32 ComponentsPerSide,
		float QuadSizeCm, float ZScale, FVector Center, UMaterialInterface* Material, int32 GridSizeInComponents,
		const FString& Label);

	/**
	 * Igual a CreateLandscapeFromR16, já com camadas de material: para cada nome em LayerNames, cria (ou reaproveita)
	 * o asset de camada LI_<Nome> em LayerInfoFolder e importa o peso de WeightsFolder/pesos_<Nome>.r8
	 * (uint8, mesmo tamanho do relevo). As camadas precisam existir no material (Landscape Layer Blend).
	 */
	UFUNCTION(BlueprintCallable, Category = "EclipseZero|Mundo", meta = (WorldContext = "WorldContextObject"))
	static AActor* CreateLandscapeWithLayers(UObject* WorldContextObject, const FString& R16Path, int32 ComponentsPerSide,
		float QuadSizeCm, float ZScale, FVector Center, UMaterialInterface* Material, int32 GridSizeInComponents,
		const FString& Label, const TArray<FName>& LayerNames, const FString& LayerInfoFolder, const FString& WeightsFolder);

	/**
	 * Lê (e, se NewLoadingRangeCm > 0, muda) o alcance de carga das partições de streaming do World Partition
	 * (Runtime Hash Set: partição principal; HLODs não mudam). Os campos não aparecem no Python; aqui é por reflexão.
	 * Só no editor. Depois de mudar, salve o mapa. Retorna um texto JSON com nome, classe, célula e alcance.
	 */
	UFUNCTION(BlueprintCallable, Category = "EclipseZero|Mundo", meta = (WorldContext = "WorldContextObject"))
	static FString ConfigureStreaming(UObject* WorldContextObject, int32 NewLoadingRangeCm = 0);
};
