#include "MetaHuman/EZMetaHumanStudio.h"

#include "Animation/AnimSequence.h"
#include "Camera/CameraComponent.h"
#include "Components/ChildActorComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "MetaHuman/EZMetaHumanLibrary.h"
#include "TimerManager.h"

namespace
{
	// enquadramentos: corpo inteiro, busto, rosto (distância e altura do olhar, cm)
	const float ZoomDist[3] = { 430.f, 170.f, 75.f };
	const float ZoomHeight[3] = { 95.f, 145.f, 163.f };
}

AEZMetaHumanStudio::AEZMetaHumanStudio()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Turntable = CreateDefaultSubobject<USceneComponent>(TEXT("Turntable"));
	Turntable->SetupAttachment(RootComponent);
	Character = CreateDefaultSubobject<UChildActorComponent>(TEXT("Character"));
	Character->SetupAttachment(Turntable);
	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(RootComponent);
	Camera->SetFieldOfView(38.f);

	auto Light = [this](const TCHAR* Name, const FVector& Loc, float Cd, const FLinearColor& Color, bool bShadows)
	{
		UPointLightComponent* L = CreateDefaultSubobject<UPointLightComponent>(Name);
		L->SetupAttachment(RootComponent);
		L->SetRelativeLocation(Loc);
		L->SetIntensityUnits(ELightUnits::Candelas);
		L->SetIntensity(Cd);
		L->SetAttenuationRadius(1600.f);
		L->SetLightColor(Color);
		L->SetCastShadows(bShadows);
		return L;
	};
	KeyLight = Light(TEXT("KeyLight"), FVector(260.f, -200.f, 260.f), 110.f, FLinearColor(1.f, 0.9f, 0.8f), true);
	FillLight = Light(TEXT("FillLight"), FVector(230.f, 240.f, 150.f), 35.f, FLinearColor(0.6f, 0.72f, 1.f), false);
	RimLight = Light(TEXT("RimLight"), FVector(-220.f, 0.f, 260.f), 70.f, FLinearColor(1.f, 0.65f, 0.35f), false);
}

void AEZMetaHumanStudio::AddBlock(const TCHAR* Name, UStaticMesh* Mesh, const FVector& Location, const FVector& Scale, const FLinearColor& Color, float Glow)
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
}

void AEZMetaHumanStudio::BeginPlay()
{
	Super::BeginPlay();
	UStaticMesh* Cyl = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
	AddBlock(TEXT("Altar"), Cyl, FVector(0, 0, -10.f), FVector(2.6f, 2.6f, 0.2f), FLinearColor(0.02f, 0.02f, 0.03f), 0.f);
	AddBlock(TEXT("Runas"), Cyl, FVector(0, 0, 0.5f), FVector(2.75f, 2.75f, 0.01f), FLinearColor(0.15f, 0.55f, 1.f), 0.6f);
	AddBlock(TEXT("Fundo"), Cube, FVector(-700.f, 0, 300.f), FVector(0.2f, 30.f, 12.f), FLinearColor(0.008f, 0.009f, 0.015f), 0.f);
	AddBlock(TEXT("Chao"), Cube, FVector(0, 0, -25.f), FVector(30.f, 30.f, 0.1f), FLinearColor(0.01f, 0.011f, 0.016f), 0.f);
}

AActor* AEZMetaHumanStudio::GetCharacter() const
{
	return Character ? Character->GetChildActor() : nullptr;
}

void AEZMetaHumanStudio::ShowLook(const FEZMetaHumanLook& Look)
{
	const UEZMetaHumanCatalog* Cat = UEZMetaHumanCatalog::Get();
	if (!Cat || !Cat->Bases.IsValidIndex(Look.Base))
	{
		return;
	}
	Current = Look;
	if (ShownBase != Look.Base || !GetCharacter())
	{
		if (UClass* Cls = Cat->Bases[Look.Base].Blueprint.LoadSynchronous())
		{
			Character->SetChildActorClass(Cls);
			Character->CreateChildActor();
			ShownBase = Look.Base;
			PlayPose();
		}
	}
	UEZMetaHumanLibrary::ApplyLook(GetCharacter(), Current);
	// o componente do MetaHuman ainda prepara os materiais no começo: aplica de novo no quadro seguinte
	TWeakObjectPtr<AEZMetaHumanStudio> Weak(this);
	GetWorldTimerManager().SetTimerForNextTick([Weak]()
	{
		if (Weak.IsValid())
		{
			UEZMetaHumanLibrary::ApplyLook(Weak->GetCharacter(), Weak->Current);
		}
	});
}

FText AEZMetaHumanStudio::PoseName(int32 Pose)
{
	switch (Pose)
	{
	case 1: return NSLOCTEXT("EZ", "MHPoseWalk", "ANDANDO");
	case 2: return NSLOCTEXT("EZ", "MHPoseRun", "CORRENDO");
	case 3: return NSLOCTEXT("EZ", "MHPoseHit", "GOLPE");
	case 4: return NSLOCTEXT("EZ", "MHPoseCharged", "CARREGADO");
	default: return NSLOCTEXT("EZ", "MHPoseIdle", "PARADO");
	}
}

void AEZMetaHumanStudio::SetPose(int32 Pose)
{
	PoseIndex = (Pose % 5 + 5) % 5;
	PlayPose();
}

void AEZMetaHumanStudio::PlayPose()
{
	const UEZMetaHumanCatalog* Cat = UEZMetaHumanCatalog::Get();
	USkeletalMeshComponent* Body = UEZMetaHumanLibrary::FindMeshComponent(GetCharacter(), TEXT("Body"));
	if (!Cat || !Body || !Cat->PreviewAnims.IsValidIndex(PoseIndex))
	{
		return;
	}
	if (UAnimSequence* Anim = Cat->PreviewAnims[PoseIndex].LoadSynchronous())
	{
		Body->SetAnimationMode(EAnimationMode::AnimationSingleNode);
		Body->PlayAnimation(Anim, true);
	}
}

void AEZMetaHumanStudio::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	Yaw = FMath::FInterpTo(Yaw, TargetYaw, DeltaSeconds, 10.f);
	Turntable->SetRelativeRotation(FRotator(0.f, Yaw, 0.f));
	const float H = 1.f + 0.06f * FMath::Clamp(Current.Height, -1.f, 1.f);
	const FVector Want(ZoomDist[Zoom], 0.f, ZoomHeight[Zoom] * H);
	CameraNow = CameraNow.IsZero() ? Want : FMath::VInterpTo(CameraNow, Want, DeltaSeconds, 6.f);
	Camera->SetRelativeLocation(CameraNow);
	const FVector Look(0.f, 0.f, ZoomHeight[Zoom] * H - (Zoom == 0 ? 0.f : 4.f));
	Camera->SetRelativeRotation((Look - CameraNow).Rotation());
}
