#include "WorldSystem/EZPieceInstancer.h"

#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"

AEZPieceInstancer::AEZPieceInstancer()
{
	PrimaryActorTick.bCanEverTick = false;
	Instances = CreateDefaultSubobject<UHierarchicalInstancedStaticMeshComponent>(TEXT("Pecas"));
	SetRootComponent(Instances);
	Instances->SetMobility(EComponentMobility::Static);
}

void AEZPieceInstancer::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	Rebuild();
}

void AEZPieceInstancer::Rebuild()
{
	if (!Instances)
	{
		return;
	}
	Instances->ClearInstances();
	Instances->SetStaticMesh(Mesh);
	Instances->EmptyOverrideMaterials();
	for (int32 i = 0; i < Materials.Num(); ++i)
	{
		if (Materials[i])
		{
			Instances->SetMaterial(i, Materials[i]);
		}
	}
	if (Mesh && Transforms.Num() > 0)
	{
		Instances->AddInstances(Transforms, false, false);
	}
	Instances->SetCollisionEnabled(bCollision ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
	Instances->SetCullDistances(CullDistance > 0.f ? CullDistance * 0.8f : 0.f, CullDistance > 0.f ? CullDistance : 0.f);
}

int32 AEZPieceInstancer::GetInstanceCount() const
{
	return Instances ? Instances->GetInstanceCount() : 0;
}
