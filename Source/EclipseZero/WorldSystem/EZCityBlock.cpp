#include "WorldSystem/EZCityBlock.h"

#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"

AEZCityBlock::AEZCityBlock()
{
	PrimaryActorTick.bCanEverTick = false;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cyl(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Plane(TEXT("/Engine/BasicShapes/Plane.Plane"));
	BoxMesh = Cube.Object;
	CylinderMesh = Cyl.Object;
	PlaneMesh = Plane.Object;
}

void AEZCityBlock::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	Rebuild();
}

void AEZCityBlock::Rebuild()
{
	// Remove o que foi criado antes (os componentes de instância; a raiz fica)
	TArray<UActorComponent*> Old;
	GetComponents(Old);
	for (UActorComponent* C : Old)
	{
		if (C != RootComponent && C->CreationMethod == EComponentCreationMethod::Instance)
		{
			RemoveInstanceComponent(C);
			C->DestroyComponent();
		}
	}

	auto Attach = [this](USceneComponent* C)
	{
		C->CreationMethod = EComponentCreationMethod::Instance;   // salva com o ator (World Partition)
		C->SetupAttachment(RootComponent);
		C->RegisterComponent();
		AddInstanceComponent(C);
	};

	for (const FEZCityBox& B : Boxes)
	{
		UStaticMesh* Mesh = B.bCeiling ? PlaneMesh.Get() : (B.bCylinder ? CylinderMesh.Get() : BoxMesh.Get());
		if (!Mesh)
		{
			continue;
		}
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
		C->SetStaticMesh(Mesh);
		if (B.bCeiling)
		{
			// Plano da engine (100×100, face para cima) virado para baixo: de cima não aparece
			C->SetRelativeLocation(B.Center);
			C->SetRelativeRotation(FRotator(0.f, B.Yaw, 180.f));
			C->SetRelativeScale3D(FVector(B.Size.X / 100.f, B.Size.Y / 100.f, 1.f));
			C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		}
		else
		{
			// Cubo e cilindro da engine: 100 cm, centrados na origem
			C->SetRelativeLocation(B.Center);
			C->SetRelativeRotation(FRotator(0.f, B.Yaw, 0.f));
			C->SetRelativeScale3D(B.Size / 100.f);
			// paredes e prédios seguram a câmera (na 3ª pessoa ela não atravessa a parede da sala)
			C->SetCollisionEnabled(B.bCollision ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
		}
		if (UMaterialInterface* M = (B.bCloth && ClothMaterial) ? ClothMaterial.Get() : BaseMaterial.Get())
		{
			C->SetMaterial(0, M);
		}
		// "Default" é salvo com o componente (o World Partition salva o ator e recarrega no jogo); a versão sem
		// "Default" só vale na sessão atual e as caixas voltavam brancas no PIE/jogo.
		C->SetDefaultCustomPrimitiveDataVector4(0, FVector4(B.Color.R, B.Color.G, B.Color.B, 1.f));
		C->SetDefaultCustomPrimitiveDataFloat(4, B.Glow);
		C->SetCustomPrimitiveDataVector4(0, FVector4(B.Color.R, B.Color.G, B.Color.B, 1.f));
		C->SetCustomPrimitiveDataFloat(4, B.Glow);
		if (B.bCollisionOnly)
		{
			// o piso com relevo (outro ator) fica no lugar da face de cima: esta só segura o jogador
			C->SetVisibility(false);
			C->SetCastShadow(false);
		}
		Attach(C);
	}

	for (const FEZCityLight& L : Lights)
	{
		UPointLightComponent* P = NewObject<UPointLightComponent>(this);
		P->SetRelativeLocation(L.Location);
		P->SetIntensityUnits(ELightUnits::Candelas);
		P->SetIntensity(L.Intensity);
		P->SetLightColor(L.Color);
		P->SetAttenuationRadius(L.Radius);
		P->SetCastShadows(L.bShadows);
		Attach(P);
	}

	for (const FEZCitySign& S : Signs)
	{
		UTextRenderComponent* T = NewObject<UTextRenderComponent>(this);
		T->SetRelativeLocation(S.Location);
		T->SetRelativeRotation(FRotator(0.f, S.Yaw, 0.f));
		T->SetText(S.Text);
		T->SetWorldSize(S.Size);
		T->SetTextRenderColor(S.Color.ToFColor(true));
		T->SetHorizontalAlignment(EHTA_Center);
		T->SetVerticalAlignment(EVRTA_TextCenter);
		Attach(T);
	}
}
