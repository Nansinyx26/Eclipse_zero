#include "Characters/EZCreatorPreview.h"

#include "Animation/AnimSequence.h"
#include "Camera/CameraComponent.h"
#include "Characters/EZAppearanceComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
	// CRIA_ZOOM do original (unidades → cm): distância e altura do olhar
	const float ZoomDist[3] = { 441.f, 182.f, 112.f };
	const float ZoomHeight[3] = { 88.f, 144.f, 162.f };
}

AEZCreatorPreview::AEZCreatorPreview()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Turntable = CreateDefaultSubobject<USceneComponent>(TEXT("Turntable"));
	Turntable->SetupAttachment(RootComponent);
	Body = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("Body"));
	Body->SetupAttachment(Turntable);
	Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Appearance = CreateDefaultSubobject<UEZAppearanceComponent>(TEXT("Appearance"));
	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(RootComponent);
	Camera->SetFieldOfView(40.f);

	KeyLight = CreateDefaultSubobject<UPointLightComponent>(TEXT("KeyLight"));
	KeyLight->SetupAttachment(RootComponent);
	KeyLight->SetRelativeLocation(FVector(260.f, -200.f, 260.f));
	KeyLight->SetIntensityUnits(ELightUnits::Candelas);
	KeyLight->SetIntensity(90.f);
	KeyLight->SetAttenuationRadius(1500.f);
	KeyLight->SetLightColor(FLinearColor(1.f, 0.9f, 0.78f));
	FillLight = CreateDefaultSubobject<UPointLightComponent>(TEXT("FillLight"));
	FillLight->SetupAttachment(RootComponent);
	FillLight->SetRelativeLocation(FVector(220.f, 240.f, 150.f));
	FillLight->SetIntensityUnits(ELightUnits::Candelas);
	FillLight->SetIntensity(30.f);
	FillLight->SetAttenuationRadius(1500.f);
	FillLight->SetLightColor(FLinearColor(0.55f, 0.7f, 1.f));
	FillLight->SetCastShadows(false);
	RimLight = CreateDefaultSubobject<UPointLightComponent>(TEXT("RimLight"));
	RimLight->SetupAttachment(RootComponent);
	RimLight->SetRelativeLocation(FVector(-200.f, 0.f, 260.f));
	RimLight->SetIntensityUnits(ELightUnits::Candelas);
	RimLight->SetIntensity(60.f);
	RimLight->SetAttenuationRadius(1200.f);
	RimLight->SetLightColor(FLinearColor(1.f, 0.62f, 0.3f));
}

UStaticMeshComponent* AEZCreatorPreview::AddBlock(const TCHAR* Name, UStaticMesh* Mesh, const FVector& Location, const FVector& Scale,
	const FLinearColor& Color, float Glow)
{
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this, Name);
	C->SetupAttachment(RootComponent);
	C->SetStaticMesh(Mesh);
	C->SetRelativeLocation(Location);
	C->SetRelativeScale3D(Scale);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/EclipseZero/Materials/M_EZCor.M_EZCor")))
	{
		C->SetMaterial(0, M);
	}
	C->SetCustomPrimitiveDataVector4(0, FVector4(Color.R, Color.G, Color.B, 1.f));
	C->SetCustomPrimitiveDataFloat(4, Glow);
	C->RegisterComponent();
	return C;
}

void AEZCreatorPreview::ShowProfile(const FEZCharacterProfile& Profile, bool bWearStarter)
{
	// Estúdio (uma vez): altar com o anel de runas aceso e o fundo escuro
	if (!FindComponentByTag<UStaticMeshComponent>(TEXT("Altar")))
	{
		UStaticMesh* Cyl = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
		UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
		AddBlock(TEXT("Altar"), Cyl, FVector(0, 0, -10.f), FVector(2.6f, 2.6f, 0.2f), FLinearColor(0.02f, 0.02f, 0.03f), 0.f)->ComponentTags.Add(TEXT("Altar"));
		AddBlock(TEXT("Runas"), Cyl, FVector(0, 0, 0.5f), FVector(2.75f, 2.75f, 0.01f), FLinearColor(0.15f, 0.55f, 1.f), 0.6f);
		AddBlock(TEXT("Fundo"), Cube, FVector(-700.f, 0, 300.f), FVector(0.2f, 30.f, 12.f), FLinearColor(0.008f, 0.009f, 0.015f), 0.f);
		AddBlock(TEXT("Chao"), Cube, FVector(0, 0, -25.f), FVector(30.f, 30.f, 0.1f), FLinearColor(0.01f, 0.011f, 0.016f), 0.f);
	}
	Appearance->Apply(Profile, Body, bWearStarter);
	HeightScale = Body->GetRelativeScale3D().Z;
	PlayPose();
}

FText AEZCreatorPreview::PoseName(int32 Pose)
{
	switch (Pose)
	{
	case 1: return NSLOCTEXT("EZ", "PoseWalk", "ANDANDO");
	case 2: return NSLOCTEXT("EZ", "PoseRun", "CORRENDO");
	case 3: return NSLOCTEXT("EZ", "PoseHit", "GOLPE");
	case 4: return NSLOCTEXT("EZ", "PoseCharged", "CARREGADO");
	default: return NSLOCTEXT("EZ", "PoseIdle", "PARADO");
	}
}

void AEZCreatorPreview::SetPose(int32 Pose)
{
	PoseIndex = (Pose % PoseCount + PoseCount) % PoseCount;
	PlayPose();
}

void AEZCreatorPreview::PlayPose()
{
	const UEZCreatorData* Data = UEZCreatorData::Get();
	if (!Data || !Data->Bodies.IsValidIndex(Appearance->BodyIndex))
	{
		return;
	}
	const FEZBodyAssets& B = Data->Bodies[Appearance->BodyIndex];
	UAnimSequence* Anim = nullptr;
	switch (PoseIndex)
	{
	case 1: Anim = B.Walk.LoadSynchronous(); break;
	case 2: Anim = B.Jog.LoadSynchronous(); break;
	case 3: Anim = B.LightAttacks.Num() > 0 ? B.LightAttacks[0].LoadSynchronous() : nullptr; break;
	case 4: Anim = B.ChargedAttack.LoadSynchronous(); break;
	default: Anim = B.Idle.LoadSynchronous(); break;
	}
	if (Anim)
	{
		Body->SetAnimationMode(EAnimationMode::AnimationSingleNode);
		Body->PlayAnimation(Anim, true);
	}
}

void AEZCreatorPreview::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	Yaw = FMath::FInterpTo(Yaw, TargetYaw, DeltaSeconds, 10.f);
	Turntable->SetRelativeRotation(FRotator(0.f, Yaw, 0.f));
	// câmera de frente (o corpo olha para +X), suave entre os três enquadramentos
	const FVector Want(ZoomDist[Zoom] * FMath::Max(0.9f, HeightScale), 0.f, ZoomHeight[Zoom] * HeightScale);
	CameraNow = CameraNow.IsZero() ? Want : FMath::VInterpTo(CameraNow, Want, DeltaSeconds, 6.f);
	Camera->SetRelativeLocation(CameraNow);
	const FVector Look(0.f, 0.f, ZoomHeight[Zoom] * HeightScale - (Zoom == 0 ? 0.f : 6.f));
	Camera->SetRelativeRotation((Look - CameraNow).Rotation());
}
