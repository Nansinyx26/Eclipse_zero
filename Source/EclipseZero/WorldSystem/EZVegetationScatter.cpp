#include "WorldSystem/EZVegetationScatter.h"

#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/InstancedSkinnedMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Animation/TransformProviderData.h"

AEZVegetationScatter::AEZVegetationScatter()
{
	PrimaryActorTick.bCanEverTick = false;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	WindProvider = TSoftObjectPtr<UTransformProviderData>(
		FSoftObjectPath(TEXT("/Game/EclipseZero/Mundo/Vegetacao/DA_VentoDinamico.DA_VentoDinamico")));
}

void AEZVegetationScatter::BeginPlay()
{
	Super::BeginPlay();
	ApplyWindProvider();   // atores salvos antes do vento existir também recebem o provedor
}

void AEZVegetationScatter::ApplyWindProvider()
{
	UTransformProviderData* Provider = WindProvider.LoadSynchronous();
	if (!Provider)
	{
		return;
	}
	TArray<UInstancedSkinnedMeshComponent*> Skinned;
	GetComponents(Skinned);
	for (UInstancedSkinnedMeshComponent* C : Skinned)
	{
		if (C->GetTransformProvider() != Provider)
		{
			C->SetTransformProvider(Provider);
		}
	}
}

void AEZVegetationScatter::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	Rebuild();
}

void AEZVegetationScatter::Rebuild()
{
	// Remove as instâncias antigas (componentes criados por esta função)
	TArray<UHierarchicalInstancedStaticMeshComponent*> Old;
	GetComponents(Old);
	for (UHierarchicalInstancedStaticMeshComponent* C : Old)
	{
		C->DestroyComponent();
	}
	TArray<UInstancedSkinnedMeshComponent*> OldSkinned;
	GetComponents(OldSkinned);
	for (UInstancedSkinnedMeshComponent* C : OldSkinned)
	{
		C->DestroyComponent();
	}
	PlacedInstances = 0;
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}

	FRandomStream Rng(Seed);
	const FVector Origin = GetActorLocation();
	FCollisionQueryParams Query(SCENE_QUERY_STAT(EZScatter), false, this);

	for (const FEZScatterLayer& Layer : ScatterLayers)
	{
		// Um HISM por malha estática e um UInstancedSkinnedMeshComponent por malha com esqueleto
		TArray<UHierarchicalInstancedStaticMeshComponent*> Comps;
		TArray<UInstancedSkinnedMeshComponent*> SkinComps;
		float TotalWeight = 0.f;
		for (int32 I = 0; I < Layer.Meshes.Num(); ++I)
		{
			UStaticMesh* Mesh = Layer.Meshes[I].LoadSynchronous();
			UHierarchicalInstancedStaticMeshComponent* Comp = nullptr;
			if (Mesh)
			{
				Comp = NewObject<UHierarchicalInstancedStaticMeshComponent>(this);
				Comp->CreationMethod = EComponentCreationMethod::Instance;   // salva com o ator (World Partition)
				Comp->SetStaticMesh(Mesh);
				Comp->SetupAttachment(RootComponent);
				Comp->SetCollisionEnabled(Layer.bCollision ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
				Comp->SetCanEverAffectNavigation(Layer.bCollision);
				Comp->RegisterComponent();
				AddInstanceComponent(Comp);
			}
			Comps.Add(Comp);
			SkinComps.Add(nullptr);
			TotalWeight += Layer.Weights.IsValidIndex(I) ? Layer.Weights[I] : 1.f;
		}
		for (int32 I = 0; I < Layer.SkinnedMeshes.Num(); ++I)
		{
			USkeletalMesh* Mesh = Layer.SkinnedMeshes[I].LoadSynchronous();
			UInstancedSkinnedMeshComponent* Comp = nullptr;
			if (Mesh)
			{
				Comp = NewObject<UInstancedSkinnedMeshComponent>(this);
				Comp->CreationMethod = EComponentCreationMethod::Instance;
				Comp->SetSkinnedAsset(Mesh);
				Comp->SetTransformProvider(WindProvider.LoadSynchronous());   // Dynamic Wind
				Comp->SetupAttachment(RootComponent);
				Comp->SetCollisionEnabled(ECollisionEnabled::NoCollision);   // colisão das árvores: tronco simples, a fazer
				Comp->SetCanEverAffectNavigation(false);
				Comp->RegisterComponent();
				AddInstanceComponent(Comp);
			}
			Comps.Add(nullptr);
			SkinComps.Add(Comp);
			const int32 W = Layer.Meshes.Num() + I;
			TotalWeight += Layer.Weights.IsValidIndex(W) ? Layer.Weights[W] : 1.f;
		}
		if (TotalWeight <= 0.f)
		{
			continue;
		}

		for (int32 N = 0; N < Layer.Count; ++N)
		{
			// Posição: na zona inteira ou só na faixa da borda
			FVector2D P(Rng.FRand(), Rng.FRand());
			if (Layer.bBorderOnly)
			{
				const int32 Side = Rng.RandRange(0, 3);
				const float Depth = Rng.FRand() * BorderWidth;
				P = Side == 0 ? FVector2D(P.X, Depth) : Side == 1 ? FVector2D(P.X, 1.f - Depth)
					: Side == 2 ? FVector2D(Depth, P.Y) : FVector2D(1.f - Depth, P.Y);
			}
			const FVector XY = Origin + FVector(P.X * Area.X, P.Y * Area.Y, 0.f);
			bool bBlocked = false;
			for (const FVector& Avoid : AvoidPoints)
			{
				if (FVector::Dist2D(Avoid, XY) < StructureClearance)
				{
					bBlocked = true;
					break;
				}
			}
			// Escolha ponderada (sorteia antes do teste de chão para manter a sequência determinística)
			float Pick = Rng.FRand() * TotalWeight;
			int32 Index = 0;
			for (; Index < Comps.Num() - 1; ++Index)
			{
				Pick -= Layer.Weights.IsValidIndex(Index) ? Layer.Weights[Index] : 1.f;
				if (Pick <= 0.f) break;
			}
			const float Scale = Rng.FRandRange(Layer.ScaleRange.X, Layer.ScaleRange.Y);
			const float Yaw = Rng.FRandRange(0.f, 360.f);
			if (bBlocked || (!Comps[Index] && !SkinComps[Index]))
			{
				continue;
			}

			FHitResult Hit;
			// mundo de 8 km: o relevo vai de −50 m a ~470 m
			if (!World->LineTraceSingleByChannel(Hit, XY + FVector(0, 0, 100000), XY - FVector(0, 0, 100000), ECC_WorldStatic, Query))
			{
				continue;
			}
			// Só pousa no terreno (não em telhados, árvores nem na água: o traço pára na superfície dos rios/oceano)
			if (!Hit.GetActor() || !Hit.GetActor()->GetClass()->GetName().Contains(TEXT("Landscape")))
			{
				continue;
			}
			// nem abaixo do nível mínimo (praia/fundo do mar) nem em encosta íngreme demais (penhasco)
			if (Hit.ImpactPoint.Z < MinHeight || Hit.ImpactNormal.Z < FMath::Cos(FMath::DegreesToRadians(MaxSlopeDegrees)))
			{
				continue;
			}
			const FTransform Local(FRotator(0.f, Yaw, 0.f), Hit.ImpactPoint - Origin, FVector(Scale));
			if (Comps[Index])
			{
				Comps[Index]->AddInstance(Local, false);
			}
			else
			{
				SkinComps[Index]->AddInstance(Local, 0, false);
			}
			++PlacedInstances;
		}
	}
}
