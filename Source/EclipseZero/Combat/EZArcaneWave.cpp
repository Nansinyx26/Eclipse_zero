#include "Combat/EZArcaneWave.h"

#include "Combat/EZArcaneFx.h"
#include "Combat/EZAttributeComponent.h"
#include "Combat/EZCombatStatics.h"
#include "Combat/EZPowerFx.h"
#include "NiagaraComponent.h"
#include "NiagaraFunctionLibrary.h"
#include "NiagaraSystem.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Sound/SoundBase.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
	const TCHAR* WaveMat = TEXT("/Game/EclipseZero/VFX/Poderes/M_EZ_OndaArcana.M_EZ_OndaArcana");
	constexpr float Hover = 100.f;        // altura do centro da onda sobre o chão (segue o relevo)
	constexpr float WallNormalZ = 0.6f;   // superfície mais íngreme que isto (~53°) é parede: a onda pára
}

AEZArcaneWave::AEZArcaneWave()
{
	PrimaryActorTick.bCanEverTick = true;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Plane(TEXT("/Engine/BasicShapes/Plane.Plane"));
	Upright = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("DePe"));
	Upright->SetupAttachment(Root);
	Upright->SetStaticMesh(Plane.Object);
	Upright->SetRelativeRotation(FRotator(90.f, 0.f, 0.f));     // normal do plano ao longo do X (direção da onda)
	Flat = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Deitada"));
	Flat->SetupAttachment(Root);
	Flat->SetStaticMesh(Plane.Object);
	UprightA = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("DePeA"));
	UprightA->SetupAttachment(Root);
	UprightA->SetStaticMesh(Plane.Object);
	UprightB = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("DePeB"));
	UprightB->SetupAttachment(Root);
	UprightB->SetStaticMesh(Plane.Object);
	// TUDO Movable: a onda anda e muda de brilho a cada quadro. Com a mobilidade padrão do UStaticMeshComponent
	// (Static), mexer nela invalidava o cache das sombras virtuais e as estruturas estáticas da cena (picos de
	// ~1.200 chamadas de sombra e 65–130 ms de GPU, medidos em 2026-11-29)
	Root->SetMobility(EComponentMobility::Movable);
	for (UStaticMeshComponent* C : {Upright.Get(), Flat.Get(), UprightA.Get(), UprightB.Get()})
	{
		C->SetMobility(EComponentMobility::Movable);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
	}
	Light = CreateDefaultSubobject<UPointLightComponent>(TEXT("Luz"));
	Light->SetupAttachment(Root);
	Light->SetIntensityUnits(ELightUnits::Candelas);
	Light->SetAttenuationRadius(400.f);
	Light->SetCastShadows(false);
	Light->SetMobility(EComponentMobility::Movable);
}

void AEZArcaneWave::Init(AActor* InInstigator, const FVector& InDir, float InSpeed, float InRange, float InWidth, float InDamage,
	float InKnockback, const FLinearColor& InColor, FName InAttackId, USoundBase* InImpactSound)
{
	Owner = InInstigator;
	Dir = InDir.GetSafeNormal2D();
	Speed = InSpeed;
	Range = InRange;
	Width = InWidth;
	Damage = InDamage;
	Knockback = InKnockback;
	Color = InColor;
	AttackId = InAttackId;
	ImpactSound = InImpactSound;
	SetActorRotation(Dir.Rotation());
	// de pé: largura × altura (0,55 da largura); deitada: largura × 1,6 m de profundidade
	Upright->SetRelativeScale3D(FVector(Width * 0.55f / 100.f, Width / 100.f, 1.f));
	Upright->SetRelativeLocation(FVector(0.f, 0.f, Width * 0.18f));
	// crescentes extras inclinados (profundidade) e um pouco atrás (a lâmina tem espessura no voo)
	UprightA->SetRelativeRotation(FRotator(90.f, 0.f, 25.f));
	UprightB->SetRelativeRotation(FRotator(90.f, 0.f, -25.f));
	UprightA->SetRelativeScale3D(FVector(Width * 0.42f / 100.f, Width * 0.8f / 100.f, 1.f));
	UprightB->SetRelativeScale3D(FVector(Width * 0.42f / 100.f, Width * 0.8f / 100.f, 1.f));
	UprightA->SetRelativeLocation(FVector(-25.f, 0.f, Width * 0.14f));
	UprightB->SetRelativeLocation(FVector(-25.f, 0.f, Width * 0.14f));
	// fitas de luz nas duas pontas e no centro (rastro azul), soltas no mundo e levadas a cada quadro
	if (UNiagaraSystem* Fita = LoadObject<UNiagaraSystem>(nullptr, AEZPowerFx::FitaPath))
	{
		TrailOffsets = {FVector(-30.f, -Width * 0.42f, Width * 0.08f), FVector(-30.f, Width * 0.42f, Width * 0.08f), FVector(10.f, 0.f, Width * 0.3f)};
		for (int32 I = 0; I < TrailOffsets.Num(); ++I)
		{
			UNiagaraComponent* N = UNiagaraFunctionLibrary::SpawnSystemAtLocation(this, Fita, GetActorTransform().TransformPosition(TrailOffsets[I]),
				GetActorRotation(), FVector::OneVector, true, false);
			if (N)
			{
				N->SetVariableLinearColor(TEXT("Cor"), Color * (I == 2 ? 1.f : 0.75f));
				N->SetVariableFloat(TEXT("Largura"), I == 2 ? 26.f : 12.f);
				N->SetVariableFloat(TEXT("Vida"), 0.32f);
				N->Activate(true);
				Trails.Add(N);
			}
		}
	}
	Flat->SetRelativeScale3D(FVector(1.6f, Width / 100.f, 1.f));
	Flat->SetRelativeLocation(FVector(0.f, 0.f, -60.f));
	Light->SetLightColor(Color);
	Apply(1.f);
}

void AEZArcaneWave::BeginPlay()
{
	Super::BeginPlay();
	if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, WaveMat))
	{
		Dynamics.Add(Upright->CreateDynamicMaterialInstance(0, M));
		Dynamics.Add(Flat->CreateDynamicMaterialInstance(0, M));
		Dynamics.Add(UprightA->CreateDynamicMaterialInstance(0, M));
		Dynamics.Add(UprightB->CreateDynamicMaterialInstance(0, M));
	}
	Apply(1.f);
}

void AEZArcaneWave::Apply(float Fade)
{
	for (UMaterialInstanceDynamic* D : Dynamics)
	{
		if (D)
		{
			D->SetVectorParameterValue(TEXT("CorEnergia"), Color);
			D->SetScalarParameterValue(TEXT("Intensidade"), 1.2f + 1.8f * Fade);
			D->SetScalarParameterValue(TEXT("Vida"), Fade);
		}
	}
	Light->SetIntensity(8.f * Fade);   // 60 cd tingia a floresta de rosa
}

void AEZArcaneWave::Impact(const FVector& Where)
{
	// faísca curta no ponto do acerto (antes 120 cm / 0,35 s: virava uma bolha de 3 m na frente da câmera)
	AEZArcaneFx::Spawn(GetWorld(), Where - FVector(0.f, 0.f, 60.f), EEZArcaneFxKind::Explode, 35.f, 0.2f, Color);
	if (ImpactSound)
	{
		UGameplayStatics::PlaySoundAtLocation(this, ImpactSound, Where, 0.8f);
	}
}

void AEZArcaneWave::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	Age += DeltaSeconds;
	const FVector From = GetActorLocation();
	const float Step = Speed * DeltaSeconds;
	FVector To = From + Dir * Step;
	FCollisionQueryParams Q(SCENE_QUERY_STAT(EZArcaneWave), false, this);
	if (AActor* O = Owner.Get())
	{
		Q.AddIgnoredActor(O);
	}

	// segue o relevo: o centro da onda fica a Hover cm do chão (subida e descida de colina não a apagam)
	FHitResult Ground;
	if (GetWorld()->LineTraceSingleByChannel(Ground, To + FVector(0.f, 0.f, 160.f), To - FVector(0.f, 0.f, 400.f), ECC_WorldStatic, Q)
		&& !Cast<APawn>(Ground.GetActor()) && Ground.ImpactNormal.Z >= WallNormalZ)
	{
		To.Z = Ground.ImpactPoint.Z + Hover;
	}

	// parede à frente (superfície íngreme: muro, rocha, tronco): a onda pára com um clarão
	FHitResult Wall;
	if (GetWorld()->LineTraceSingleByChannel(Wall, From, To, ECC_WorldStatic, Q) && !Cast<APawn>(Wall.GetActor())
		&& Wall.ImpactNormal.Z < WallNormalZ)
	{
		EndWave(Wall.ImpactPoint, true);
		return;
	}
	SetActorLocation(To);
	UpdateTrails();
	Travelled += Step;

	// inimigos na faixa da onda: um acerto por inimigo
	AActor* Inst = Owner.Get();
	const FVector Right = FVector::CrossProduct(FVector::UpVector, Dir);
	for (TActorIterator<APawn> It(GetWorld()); It; ++It)
	{
		APawn* P = *It;
		if (!Inst || P == Inst || Hit.Contains(P) || !UEZCombatStatics::AreHostile(Inst, P))
		{
			continue;
		}
		const UEZAttributeComponent* Attr = UEZCombatStatics::GetAttributes(P);
		if (!Attr || Attr->IsDead())
		{
			continue;
		}
		const FVector D = P->GetActorLocation() - To;
		const float Along = FVector::DotProduct(D, Dir);
		const float Side = FMath::Abs(FVector::DotProduct(D, Right));
		const float R = UEZCombatStatics::GetActorRadius(P);
		if (Along > -Step - 60.f - R && Along < 80.f + R && Side < Width * 0.5f + R && FMath::Abs(D.Z) < 220.f)
		{
			Hit.Add(P);
			UEZCombatStatics::ApplyHit(Inst, P, Damage, false, Dir, Knockback, 0.f, 0.35f, false, AttackId);
			Impact(P->GetActorLocation());
		}
	}
	const float Left = 1.f - Travelled / FMath::Max(1.f, Range);
	if (Left <= 0.f)
	{
		EndWave(GetActorLocation() + FVector(0.f, 0.f, Width * 0.15f), false);
		return;
	}
	Apply(FMath::Clamp(Left * 2.5f, 0.f, 1.f));
}

void AEZArcaneWave::UpdateTrails()
{
	const FTransform T = GetActorTransform();
	for (int32 I = 0; I < Trails.Num(); ++I)
	{
		if (UNiagaraComponent* N = Trails[I].Get())
		{
			N->SetWorldLocation(T.TransformPosition(TrailOffsets[I]));
		}
	}
}

void AEZArcaneWave::EndWave(const FVector& Where, bool bWall)
{
	// a lâmina se desfaz: faíscas e estilhaços de cristal onde terminou; as fitas param e somem devagar
	if (bWall)
	{
		Impact(Where);
	}
	AEZPowerFx::SpawnNiagara(this, AEZPowerFx::EstouroPath, Where, Dir.Rotation(), Color, bWall ? 30 : 22, bWall ? 420.f : 260.f, Width * 0.25f);
	AEZPowerFx::SpawnNiagara(this, AEZPowerFx::CristaisPath, Where, Dir.Rotation(), Color, bWall ? 5 : 3, 300.f, Width * 0.2f);
	for (const TWeakObjectPtr<UNiagaraComponent>& W : Trails)
	{
		if (UNiagaraComponent* N = W.Get())
		{
			N->Deactivate();
		}
	}
	Trails.Reset();
	Destroy();
}
