#include "MetaHuman/EZMetaHumanLibrary.h"

#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "GroomAsset.h"
#include "GroomBindingAsset.h"
#include "GroomComponent.h"
#include "Materials/Material.h"
#include "Materials/MaterialInstanceDynamic.h"

#if WITH_EDITOR
#include "MeshDescription.h"
#include "Rendering/SkeletalMeshLODModel.h"
#include "Rendering/SkeletalMeshModel.h"
#include "SkeletalMeshAttributes.h"
#endif

UEZMetaHumanCatalog* UEZMetaHumanCatalog::Get()
{
	static TWeakObjectPtr<UEZMetaHumanCatalog> Cached;
	if (!Cached.IsValid())
	{
		Cached = LoadObject<UEZMetaHumanCatalog>(nullptr,
			TEXT("/Game/EclipseZero/Characters/MetaHumans/Presets/DA_MetaHumanCatalogo.DA_MetaHumanCatalogo"));
	}
	return Cached.Get();
}

namespace
{
	FString BaseMaterialName(UMaterialInterface* M)
	{
		const UMaterial* Base = M ? M->GetMaterial() : nullptr;
		return Base ? Base->GetName() : FString();
	}

	/** MID de cada material do componente cujo material-mestre passa no filtro (reaproveita os MIDs que já existem:
	 *  o componente do MetaHuman usa os dele para os mapas de rugas animados). */
	void ForMaterials(UMeshComponent* C, TFunctionRef<bool(const FString&, const FString&)> Filter, TFunctionRef<void(UMaterialInstanceDynamic*)> Fn)
	{
		if (!C)
		{
			return;
		}
		for (int32 I = 0; I < C->GetNumMaterials(); ++I)
		{
			UMaterialInterface* M = C->GetMaterial(I);
			if (!M || !Filter(BaseMaterialName(M), M->GetName()))
			{
				continue;
			}
			UMaterialInstanceDynamic* D = Cast<UMaterialInstanceDynamic>(M);
			if (!D)
			{
				D = C->CreateDynamicMaterialInstance(I, M);
			}
			if (D)
			{
				Fn(D);
			}
		}
	}

	template <typename T>
	T* FindComp(AActor* A, FName Name)
	{
		TArray<T*> Comps;
		A->GetComponents(Comps);
		for (T* C : Comps)
		{
			if (C->GetFName() == Name)
			{
				return C;
			}
		}
		return nullptr;
	}

	void SetGroom(AActor* A, FName Slot, const TArray<FEZMHGroom>& Options, int32 Index, int32 Base, const FEZMHColor& Color)
	{
		UGroomComponent* G = FindComp<UGroomComponent>(A, Slot);
		if (!G)
		{
			return;
		}
		const FEZMHGroom* Opt = Options.IsValidIndex(Index) ? &Options[Index] : nullptr;
		UGroomAsset* Groom = Opt ? Opt->Groom.LoadSynchronous() : nullptr;
		if (!Groom)
		{
			G->SetGroomAsset(nullptr, nullptr);
			G->SetVisibility(false);
			return;
		}
		UGroomBindingAsset* Binding = Opt->Bindings.IsValidIndex(Base) ? Opt->Bindings[Base].LoadSynchronous() : nullptr;
		if (G->GroomAsset != Groom || G->BindingAsset != Binding)
		{
			G->SetGroomAsset(Groom, Binding);
		}
		G->SetVisibility(true);
		ForMaterials(G, [](const FString&, const FString&) { return true; }, [&Color](UMaterialInstanceDynamic* D)
		{
			D->SetScalarParameterValue(TEXT("hairMelanin"), Color.Melanin);
			D->SetScalarParameterValue(TEXT("hairRedness"), Color.Redness);
			D->SetScalarParameterValue(TEXT("HairMelanin"), Color.Melanin);
			D->SetScalarParameterValue(TEXT("HairRedness"), Color.Redness);
		});
	}
}

USkeletalMeshComponent* UEZMetaHumanLibrary::FindMeshComponent(AActor* MetaHuman, FName Name)
{
	return MetaHuman ? FindComp<USkeletalMeshComponent>(MetaHuman, Name) : nullptr;
}

void UEZMetaHumanLibrary::ApplyLook(AActor* MetaHuman, const FEZMetaHumanLook& Look)
{
	const UEZMetaHumanCatalog* Cat = UEZMetaHumanCatalog::Get();
	if (!MetaHuman || !Cat)
	{
		return;
	}
	auto Pick = [](const TArray<FEZMHColor>& L, int32 I) { return L.IsValidIndex(I) ? L[I] : FEZMHColor(); };

	// Corpo: altura e porte pela escala (±6%)
	const float H = 1.f + 0.06f * FMath::Clamp(Look.Height, -1.f, 1.f);
	const float W = 1.f + 0.06f * FMath::Clamp(Look.Build, -1.f, 1.f);
	if (USceneComponent* Root = MetaHuman->GetRootComponent())
	{
		Root->SetRelativeScale3D(FVector(H * W, H * W, H));
	}

	USkeletalMeshComponent* Body = FindComp<USkeletalMeshComponent>(MetaHuman, TEXT("Body"));
	USkeletalMeshComponent* Face = FindComp<USkeletalMeshComponent>(MetaHuman, TEXT("Face"));

	// Pele (rosto e corpo): multiplicador da cor assada pelo Creator
	const FLinearColor Skin = Pick(Cat->SkinTones, Look.SkinTone).Color;
	for (USkeletalMeshComponent* C : { Body, Face })
	{
		ForMaterials(C, [](const FString& Master, const FString&) { return Master.Contains(TEXT("skin")); },
			[&Skin](UMaterialInstanceDynamic* D) { D->SetVectorParameterValue(TEXT("Basecolor Global Multiply Post-Bake"), Skin); });
	}
	// Olhos
	const FLinearColor Iris = Pick(Cat->EyeColors, Look.EyeColor).Color;
	ForMaterials(Face, [](const FString& Master, const FString&) { return Master.Contains(TEXT("eyeball")); },
		[&Iris](UMaterialInstanceDynamic* D) { D->SetVectorParameterValue(TEXT("Iris Color Multiply"), Iris); });

	// Cabelos e pelos
	const FEZMHColor HairColor = Pick(Cat->HairColors, Look.HairColor);
	const FEZMHColor BeardColor = Look.BeardColor >= 0 ? Pick(Cat->HairColors, Look.BeardColor) : HairColor;
	SetGroom(MetaHuman, TEXT("Hair"), Cat->Hairs, Look.Hair, Look.Base, HairColor);
	SetGroom(MetaHuman, TEXT("Eyebrows"), Cat->Eyebrows, Look.Eyebrows, Look.Base, HairColor);
	SetGroom(MetaHuman, TEXT("Beard"), Cat->Beards, Look.Beard, Look.Base, BeardColor);
	SetGroom(MetaHuman, TEXT("Mustache"), Cat->Mustaches, Look.Mustache, Look.Base, BeardColor);
	if (UGroomComponent* Lashes = FindComp<UGroomComponent>(MetaHuman, TEXT("Eyelashes")))
	{
		ForMaterials(Lashes, [](const FString&, const FString&) { return true; }, [&HairColor](UMaterialInstanceDynamic* D)
		{
			D->SetScalarParameterValue(TEXT("hairMelanin"), FMath::Max(0.6f, HairColor.Melanin));
		});
	}

	// Roupa: camiseta numa cor, o resto na cor dos detalhes
	const FLinearColor Cloth = Pick(Cat->ClothColors, Look.ClothColor).Color;
	const FLinearColor Detail = Pick(Cat->ClothColors, Look.ClothDetail).Color;
	TArray<USkeletalMeshComponent*> Meshes;
	MetaHuman->GetComponents(Meshes);
	for (USkeletalMeshComponent* C : Meshes)
	{
		if (C == Body || C == Face)
		{
			continue;
		}
		ForMaterials(C, [](const FString& Master, const FString&) { return Master.Contains(TEXT("fabric")); },
			[&Cloth, &Detail](UMaterialInstanceDynamic* D)
			{
				const bool bShirt = D->GetName().Contains(TEXT("Shirt")) || (D->Parent && D->Parent->GetName().Contains(TEXT("Shirt")));
				D->SetVectorParameterValue(TEXT("diffuse_color_1"), bShirt ? Cloth : Detail);
				D->SetVectorParameterValue(TEXT("B_diffuse_color_1"), bShirt ? Cloth : Detail);
			});
	}

	// Traços do rosto (morph targets gravados no rosto montado; −1…+1)
	if (Face)
	{
		for (const FEZMHFeature& F : Cat->Features)
		{
			Face->SetMorphTarget(F.Morph, FMath::Clamp(Look.Face.FindRef(F.Id), -1.f, 1.f), false);
		}
	}
}

TArray<FString> UEZMetaHumanLibrary::DescribeLook(AActor* MetaHuman)
{
	TArray<FString> Out;
	if (!MetaHuman)
	{
		return Out;
	}
	TArray<UGroomComponent*> Grooms;
	MetaHuman->GetComponents(Grooms);
	for (const UGroomComponent* G : Grooms)
	{
		Out.Add(FString::Printf(TEXT("%s:%s%s"), *G->GetName(), G->GroomAsset ? *G->GroomAsset->GetName() : TEXT("-"),
			G->BindingAsset ? TEXT("+binding") : TEXT("")));
	}
	if (const UEZMetaHumanCatalog* Cat = UEZMetaHumanCatalog::Get())
	{
		if (const USkeletalMeshComponent* Face = FindComp<USkeletalMeshComponent>(MetaHuman, TEXT("Face")))
		{
			for (const FEZMHFeature& F : Cat->Features)
			{
				Out.Add(FString::Printf(TEXT("%s=%.2f"), *F.Morph.ToString(), Face->GetMorphTarget(F.Morph)));
			}
		}
	}
	Out.Add(FString::Printf(TEXT("escala=%s"), *MetaHuman->GetActorScale3D().ToCompactString()));
	return Out;
}

int32 UEZMetaHumanLibrary::BakeCollapseBelowBone(USkeletalMesh* Target, FName Morph, FName Bone, float OffsetCm, float BlendCm, float Keep)
{
#if WITH_EDITOR
	if (!Target || Morph.IsNone())
	{
		return 0;
	}
	const FReferenceSkeleton& Ref = Target->GetRefSkeleton();
	const int32 BoneIndex = Ref.FindBoneIndex(Bone);
	if (BoneIndex == INDEX_NONE)
	{
		return 0;
	}
	// Junta na pose de referência (espaço da malha): o eixo do pescoço passa por ela
	FTransform CS = Ref.GetRefBonePose()[BoneIndex];
	for (int32 P = Ref.GetParentIndex(BoneIndex); P != INDEX_NONE; P = Ref.GetParentIndex(P))
	{
		CS = CS * Ref.GetRefBonePose()[P];
	}
	const FVector3f Axis(CS.GetLocation());
	const float Cut = Axis.Z + OffsetCm;
	const float Blend = FMath::Max(0.1f, BlendCm);

	int32 Moved = 0;
	for (int32 LOD = 0; LOD < Target->GetLODNum(); ++LOD)
	{
		if (!Target->HasMeshDescription(LOD))
		{
			continue;
		}
		FMeshDescription* MD = Target->GetMeshDescription(LOD);
		FSkeletalMeshAttributes Attr(*MD);
		if (!Attr.GetMorphTargetNames().Contains(Morph))
		{
			Attr.RegisterMorphTargetAttribute(Morph, false);
		}
		TVertexAttributesRef<FVector3f> Delta = Attr.GetVertexMorphPositionDelta(Morph);
		TVertexAttributesConstRef<FVector3f> Pos = MD->GetVertexPositions();
		for (const FVertexID V : MD->Vertices().GetElementIDs())
		{
			const FVector3f P = Pos[V];
			const float W = FMath::Clamp((Cut - P.Z) / Blend, 0.f, 1.f);   // 0 acima do corte, 1 abaixo da faixa
			FVector3f D = FVector3f::ZeroVector;
			if (W > 0.f)
			{
				// recolhe para perto do eixo do pescoço e sobe até a faixa do corte (fica dentro da gola)
				const FVector3f Goal(Axis.X + (P.X - Axis.X) * Keep, Axis.Y + (P.Y - Axis.Y) * Keep, FMath::Max(P.Z, Cut - Blend));
				D = (Goal - P) * W;
			}
			Delta[V] = D;
			if (LOD == 0 && D.SizeSquared() > 1e-6f)
			{
				++Moved;
			}
		}
		USkeletalMesh::FCommitMeshDescriptionParams Params;
		Params.bMarkPackageDirty = true;
		Target->CommitMeshDescription(LOD, Params);
	}
	Target->Build();
	Target->PostEditChange();
	return Moved;
#else
	return 0;
#endif
}

int32 UEZMetaHumanLibrary::BakeMorphFromVariant(USkeletalMesh* Target, USkeletalMesh* BaseExport, USkeletalMesh* VariantExport, FName Morph, float MaxDistance)
{
#if WITH_EDITOR
	if (!Target || !BaseExport || !VariantExport || Morph.IsNone())
	{
		return 0;
	}
	// Posições das cabeças exportadas (mesma topologia: a ordem dos vértices é a mesma)
	auto Positions = [](USkeletalMesh* M, TArray<FVector3f>& Out)
	{
		if (M->HasMeshDescription(0))
		{
			const FMeshDescription* MD = M->GetMeshDescription(0);
			TVertexAttributesConstRef<FVector3f> P = MD->GetVertexPositions();
			for (const FVertexID V : MD->Vertices().GetElementIDs())
			{
				Out.Add(P[V]);
			}
		}
		else if (M->GetImportedModel() && M->GetImportedModel()->LODModels.Num() > 0)
		{
			for (const FSkelMeshSection& S : M->GetImportedModel()->LODModels[0].Sections)
			{
				for (const FSoftSkinVertex& V : S.SoftVertices)
				{
					Out.Add(V.Position);
				}
			}
		}
	};
	TArray<FVector3f> Base, Variant;
	Positions(BaseExport, Base);
	Positions(VariantExport, Variant);
	if (Base.Num() == 0 || Base.Num() != Variant.Num())
	{
		return 0;
	}
	// Grade para achar o vértice da Base mais próximo
	const float Cell = FMath::Max(0.1f, MaxDistance);
	TMap<FIntVector, TArray<int32>> Grid;
	auto Key = [Cell](const FVector3f& P) { return FIntVector(FMath::FloorToInt(P.X / Cell), FMath::FloorToInt(P.Y / Cell), FMath::FloorToInt(P.Z / Cell)); };
	for (int32 I = 0; I < Base.Num(); ++I)
	{
		Grid.FindOrAdd(Key(Base[I])).Add(I);
	}
	auto Nearest = [&](const FVector3f& P) -> int32
	{
		const FIntVector K = Key(P);
		int32 Best = INDEX_NONE;
		float BestD = MaxDistance * MaxDistance;
		for (int32 X = -1; X <= 1; ++X)
			for (int32 Y = -1; Y <= 1; ++Y)
				for (int32 Z = -1; Z <= 1; ++Z)
					if (const TArray<int32>* L = Grid.Find(K + FIntVector(X, Y, Z)))
						for (const int32 I : *L)
						{
							const float D = FVector3f::DistSquared(Base[I], P);
							if (D < BestD)
							{
								BestD = D;
								Best = I;
							}
						}
		return Best;
	};

	int32 Moved = 0;
	for (int32 LOD = 0; LOD < Target->GetLODNum(); ++LOD)
	{
		if (!Target->HasMeshDescription(LOD))
		{
			continue;
		}
		FMeshDescription* MD = Target->GetMeshDescription(LOD);
		FSkeletalMeshAttributes Attr(*MD);
		if (!Attr.GetMorphTargetNames().Contains(Morph))
		{
			Attr.RegisterMorphTargetAttribute(Morph, false);
		}
		TVertexAttributesRef<FVector3f> Delta = Attr.GetVertexMorphPositionDelta(Morph);
		TVertexAttributesConstRef<FVector3f> P = MD->GetVertexPositions();
		for (const FVertexID V : MD->Vertices().GetElementIDs())
		{
			const int32 J = Nearest(P[V]);
			const FVector3f D = J != INDEX_NONE ? Variant[J] - Base[J] : FVector3f::ZeroVector;
			Delta[V] = D;
			if (LOD == 0 && D.SizeSquared() > 1e-6f)
			{
				++Moved;
			}
		}
		USkeletalMesh::FCommitMeshDescriptionParams Params;
		Params.bMarkPackageDirty = true;
		Target->CommitMeshDescription(LOD, Params);
	}
	Target->Build();
	Target->PostEditChange();
	return Moved;
#else
	return 0;
#endif
}
