#include "WorldSystem/EZWorldLibrary.h"

#include "Engine/World.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "LandscapeSubsystem.h"
#include "LandscapeProxy.h"
#include "EngineUtils.h"
#include "WorldPartition/WorldPartition.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"

#if WITH_EDITOR
#include "AssetRegistry/AssetRegistryModule.h"
#include "Landscape.h"
#include "LandscapeInfo.h"
#include "LandscapeLayerInfoObject.h"
#include "LandscapeSubsystem.h"
#include "UObject/Package.h"
#include "UObject/SavePackage.h"
#endif

DEFINE_LOG_CATEGORY_STATIC(LogEZMundo, Log, All);

#if WITH_EDITOR
namespace
{
	constexpr int32 QuadsPerSection = 127;

	bool LerArquivo(const FString& Caminho, int64 Esperado, TArray<uint8>& Saida)
	{
		if (!FFileHelper::LoadFileToArray(Saida, *Caminho))
		{
			UE_LOG(LogEZMundo, Error, TEXT("não leu %s"), *Caminho);
			return false;
		}
		if (Saida.Num() != Esperado)
		{
			UE_LOG(LogEZMundo, Error, TEXT("%s tem %d bytes, esperado %lld"), *Caminho, Saida.Num(), Esperado);
			return false;
		}
		return true;
	}

	/** Cria (ou carrega) o asset de camada LI_<Nome> e o salva em disco. */
	ULandscapeLayerInfoObject* ObterLayerInfo(const FString& Pasta, FName Nome)
	{
		const FString NomeAsset = FString::Printf(TEXT("LI_%s"), *Nome.ToString());
		const FString Pacote = Pasta / NomeAsset;
		if (ULandscapeLayerInfoObject* Existente = LoadObject<ULandscapeLayerInfoObject>(nullptr, *(Pacote + TEXT(".") + NomeAsset), nullptr, LOAD_NoWarn | LOAD_Quiet))
		{
			return Existente;
		}
		UPackage* Pkg = CreatePackage(*Pacote);
		ULandscapeLayerInfoObject* Info = NewObject<ULandscapeLayerInfoObject>(Pkg, *NomeAsset, RF_Public | RF_Standalone | RF_Transactional);
		Info->SetLayerName(Nome, false);
		Info->SetBlendMethod(ELandscapeTargetLayerBlendMethod::FinalWeightBlending, false);
		FAssetRegistryModule::AssetCreated(Info);
		Pkg->MarkPackageDirty();
		FSavePackageArgs Args;
		Args.TopLevelFlags = RF_Public | RF_Standalone;
		UPackage::SavePackage(Pkg, Info, *FPackageName::LongPackageNameToFilename(Pacote, FPackageName::GetAssetPackageExtension()), Args);
		return Info;
	}

	AActor* Criar(UObject* WorldContextObject, const FString& R16Path, int32 ComponentsPerSide, float QuadSizeCm, float ZScale,
		FVector Center, UMaterialInterface* Material, int32 GridSizeInComponents, const FString& Label,
		const TArray<FName>& LayerNames, const FString& LayerInfoFolder, const FString& WeightsFolder)
	{
		UWorld* World = WorldContextObject ? WorldContextObject->GetWorld() : nullptr;
		if (!World || ComponentsPerSide <= 0)
		{
			UE_LOG(LogEZMundo, Error, TEXT("CreateLandscape: mundo inválido ou componentes <= 0"));
			return nullptr;
		}
		const int32 Size = ComponentsPerSide * QuadsPerSection + 1;
		const int64 N = int64(Size) * Size;

		TArray<uint8> Bytes;
		if (!LerArquivo(R16Path, N * 2, Bytes))
		{
			return nullptr;
		}
		TArray<uint16> Heights;
		Heights.SetNumUninitialized(N);
		FMemory::Memcpy(Heights.GetData(), Bytes.GetData(), Bytes.Num());
		Bytes.Empty();

		TArray<FLandscapeImportLayerInfo> Camadas;
		TArray<ULandscapeLayerInfoObject*> Infos;
		for (const FName& Nome : LayerNames)
		{
			FLandscapeImportLayerInfo Camada(Nome);
			Camada.LayerInfo = ObterLayerInfo(LayerInfoFolder, Nome);
			const FString Arquivo = WeightsFolder / FString::Printf(TEXT("pesos_%s.r8"), *Nome.ToString());
			if (!LerArquivo(Arquivo, N, Camada.LayerData))
			{
				return nullptr;
			}
			Infos.Add(Camada.LayerInfo);
			Camadas.Add(MoveTemp(Camada));
		}

		TMap<FGuid, TArray<uint16>> HeightDataPerLayers;
		HeightDataPerLayers.Add(FGuid(), MoveTemp(Heights));
		TMap<FGuid, TArray<FLandscapeImportLayerInfo>> MaterialLayerDataPerLayers;
		MaterialLayerDataPerLayers.Add(FGuid(), MoveTemp(Camadas));

		const double Half = double(ComponentsPerSide) * QuadsPerSection * QuadSizeCm * 0.5;
		ALandscape* Landscape = World->SpawnActor<ALandscape>(Center - FVector(Half, Half, 0.0), FRotator::ZeroRotator);
		if (!Landscape)
		{
			UE_LOG(LogEZMundo, Error, TEXT("CreateLandscape: SpawnActor falhou"));
			return nullptr;
		}
		Landscape->LandscapeMaterial = Material;
		Landscape->SetActorRelativeScale3D(FVector(QuadSizeCm, QuadSizeCm, ZScale));
		Landscape->StaticLightingLOD = FMath::DivideAndRoundUp(FMath::CeilLogTwo((Size * Size) / (2048 * 2048) + 1), (uint32)2);
		Landscape->Import(FGuid::NewGuid(), 0, 0, Size - 1, Size - 1, 1, QuadsPerSection, HeightDataPerLayers, TEXT(""),
			MaterialLayerDataPerLayers, ELandscapeImportAlphamapType::Additive, TArrayView<const FLandscapeLayer>());

		ULandscapeInfo* Info = Landscape->GetLandscapeInfo();
		if (!Info)
		{
			UE_LOG(LogEZMundo, Error, TEXT("CreateLandscape: sem LandscapeInfo após o Import"));
			return Landscape;
		}
		if (!Label.IsEmpty())
		{
			Landscape->SetActorLabel(Label);
		}
		Info->UpdateLayerInfoMap(Landscape);
		for (int32 i = 0; i < Infos.Num(); ++i)
		{
			Landscape->AddTargetLayer(LayerNames[i], FLandscapeTargetLayerSettings(Infos[i]));
			const int32 Idx = Info->GetLayerInfoIndex(LayerNames[i]);
			if (Idx != INDEX_NONE)
			{
				Info->Layers[Idx].LayerInfoObj = Infos[i];
			}
		}
		if (ULandscapeSubsystem* Sub = World->GetSubsystem<ULandscapeSubsystem>())
		{
			if (Sub->IsGridBased() && GridSizeInComponents > 0)
			{
				Sub->ChangeGridSize(Info, uint32(GridSizeInComponents));
			}
		}
		UE_LOG(LogEZMundo, Display, TEXT("Paisagem criada: %d x %d vértices, quad %.0f cm, lado %.0f m, %d camadas"), Size, Size, QuadSizeCm, Half * 2.0 / 100.0, Infos.Num());
		return Landscape;
	}
}
#endif

AActor* UEZWorldLibrary::CreateLandscapeFromR16(UObject* WorldContextObject, const FString& R16Path, int32 ComponentsPerSide,
	float QuadSizeCm, float ZScale, FVector Center, UMaterialInterface* Material, int32 GridSizeInComponents,
	const FString& Label)
{
#if WITH_EDITOR
	return Criar(WorldContextObject, R16Path, ComponentsPerSide, QuadSizeCm, ZScale, Center, Material, GridSizeInComponents, Label,
		TArray<FName>(), FString(), FString());
#else
	return nullptr;
#endif
}

AActor* UEZWorldLibrary::CreateLandscapeWithLayers(UObject* WorldContextObject, const FString& R16Path, int32 ComponentsPerSide,
	float QuadSizeCm, float ZScale, FVector Center, UMaterialInterface* Material, int32 GridSizeInComponents,
	const FString& Label, const TArray<FName>& LayerNames, const FString& LayerInfoFolder, const FString& WeightsFolder)
{
#if WITH_EDITOR
	return Criar(WorldContextObject, R16Path, ComponentsPerSide, QuadSizeCm, ZScale, Center, Material, GridSizeInComponents, Label,
		LayerNames, LayerInfoFolder, WeightsFolder);
#else
	return nullptr;
#endif
}

int32 UEZWorldLibrary::RegenerateGrassAt(UObject* WorldContextObject, const TArray<FVector>& CameraLocations, bool bFlush)
{
	UWorld* World = WorldContextObject ? WorldContextObject->GetWorld() : nullptr;
	ULandscapeSubsystem* Sub = World ? World->GetSubsystem<ULandscapeSubsystem>() : nullptr;
	if (!Sub)
	{
		return -1;
	}
	TArray<FVector> Cams = CameraLocations;
	Sub->RegenerateGrass(bFlush, true, TOptional<TArrayView<FVector>>(TArrayView<FVector>(Cams)));
	int32 Instances = 0;
	for (TActorIterator<ALandscapeProxy> It(World); It; ++It)
	{
		TInlineComponentArray<UHierarchicalInstancedStaticMeshComponent*> Comps(*It);
		for (const UHierarchicalInstancedStaticMeshComponent* C : Comps)
		{
			Instances += C->GetInstanceCount();
		}
	}
	return Instances;
}

FString UEZWorldLibrary::ConfigureStreaming(UObject* WorldContextObject, int32 NewLoadingRangeCm)
{
	UWorld* World = WorldContextObject ? WorldContextObject->GetWorld() : nullptr;
	UWorldPartition* WP = World ? World->GetWorldPartition() : nullptr;
	if (!WP)
	{
		return TEXT("{\"erro\":\"mundo sem World Partition\"}");
	}
	const FObjectProperty* HashProp = FindFProperty<FObjectProperty>(UWorldPartition::StaticClass(), TEXT("RuntimeHash"));
	UObject* Hash = HashProp ? HashProp->GetObjectPropertyValue_InContainer(WP) : nullptr;
	if (!Hash)
	{
		return TEXT("{\"erro\":\"sem RuntimeHash\"}");
	}
	FString Out = FString::Printf(TEXT("{\"hash\":\"%s\",\"particoes\":["), *Hash->GetClass()->GetName());
	const FArrayProperty* Parts = FindFProperty<FArrayProperty>(Hash->GetClass(), TEXT("RuntimePartitions"));
	if (Parts)
	{
		const FStructProperty* Inner = CastField<FStructProperty>(Parts->Inner);
		FScriptArrayHelper Arr(Parts, Parts->ContainerPtrToValuePtr<void>(Hash));
		for (int32 I = 0; I < Arr.Num(); ++I)
		{
			void* Desc = Arr.GetRawPtr(I);
			const FNameProperty* NameProp = Inner ? FindFProperty<FNameProperty>(Inner->Struct, TEXT("Name")) : nullptr;
			const FObjectProperty* MainProp = Inner ? FindFProperty<FObjectProperty>(Inner->Struct, TEXT("MainLayer")) : nullptr;
			const FName Name = NameProp ? NameProp->GetPropertyValue_InContainer(Desc) : NAME_None;
			UObject* Main = MainProp ? MainProp->GetObjectPropertyValue_InContainer(Desc) : nullptr;
			int32 Range = -1, Cell = -1;
			if (Main)
			{
				if (FIntProperty* RP = FindFProperty<FIntProperty>(Main->GetClass(), TEXT("LoadingRange")))
				{
					if (NewLoadingRangeCm > 0)
					{
						Main->Modify();
						RP->SetPropertyValue_InContainer(Main, NewLoadingRangeCm);
					}
					Range = RP->GetPropertyValue_InContainer(Main);
				}
				if (const FUInt32Property* CP = FindFProperty<FUInt32Property>(Main->GetClass(), TEXT("CellSize")))
				{
					Cell = int32(CP->GetPropertyValue_InContainer(Main));
				}
			}
			Out += FString::Printf(TEXT("%s{\"nome\":\"%s\",\"classe\":\"%s\",\"celula_cm\":%d,\"alcance_cm\":%d}"),
				I ? TEXT(",") : TEXT(""), *Name.ToString(), Main ? *Main->GetClass()->GetName() : TEXT("?"), Cell, Range);
		}
	}
	if (NewLoadingRangeCm > 0)
	{
		Hash->Modify();
		World->GetOuter()->MarkPackageDirty();
		WP->MarkPackageDirty();
	}
	return Out + TEXT("]}");
}
