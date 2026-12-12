#include "WorldSystem/EZLightningBolt.h"

#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"

namespace
{
	const TCHAR* CylinderPath = TEXT("/Engine/BasicShapes/Cylinder.Cylinder");     // 100 cm de altura, raio 50, centrado
	const TCHAR* BoltMaterialPath = TEXT("/Game/EclipseZero/Clima/M_EZ_Raio.M_EZ_Raio"); // Tools/Clima/criar_recursos_raio.py
	const float BoltBrightness = 300.f;   // acima do céu claro do próprio clarão (60 sumia no teste)
}

AEZLightningBolt::AEZLightningBolt()
{
	PrimaryActorTick.bCanEverTick = true;
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Raiz")));
	SetActorEnableCollision(false);
}

void AEZLightningBolt::Strike(const FVector& Top, const FVector& Ground, float Radius, bool bLight, int32 Seed)
{
	Cylinder = LoadObject<UStaticMesh>(nullptr, CylinderPath);
	UMaterialInterface* Mat = LoadObject<UMaterialInterface>(nullptr, BoltMaterialPath);
	if (!Cylinder || !Mat)
	{
		Life = 0.f;
		return;
	}
	MID = UMaterialInstanceDynamic::Create(Mat, this);
	FRandomStream Rand(Seed);

	// canal principal: 26 passos, desvio lateral ~3 % da altura
	const float Height = FMath::Max(1000.f, (Top - Ground).Size());
	TArray<FVector> Main;
	AddChannel(Top, Ground, Radius, 26, Height * 0.03f, Rand, &Main);

	// galhos: saem da metade de cima do canal, descem abrindo para o lado e morrem no ar
	const int32 Branches = Rand.RandRange(2, 4);
	for (int32 B = 0; B < Branches && Main.Num() > 6; ++B)
	{
		const int32 From = Rand.RandRange(2, Main.Num() / 2 + 2);
		const FVector Start = Main[FMath::Clamp(From, 0, Main.Num() - 1)];
		const FVector Side = FVector(Rand.FRandRange(-1.f, 1.f), Rand.FRandRange(-1.f, 1.f), 0.f).GetSafeNormal();
		const float Len = Height * Rand.FRandRange(0.12f, 0.3f);
		const FVector End = Start + Side * Len * 0.8f + FVector(0, 0, -Len * 0.6f);
		AddChannel(Start, End, Radius * 0.45f, 9, Len * 0.06f, Rand, nullptr);
	}

	// pulsos (re-descargas pelo mesmo canal): 2–3, o primeiro mais forte, depois some
	Pulses.Reset();
	float T = 0.f;
	const int32 N = Rand.RandRange(2, 3);
	for (int32 I = 0; I < N; ++I)
	{
		const float Dur = Rand.FRandRange(0.05f, 0.09f);
		Pulses.Add(FVector3f(T, Dur, I == 0 ? 1.f : Rand.FRandRange(0.55f, 0.9f)));
		T += Dur + Rand.FRandRange(0.03f, 0.07f);
	}
	Life = T + 0.25f;   // brilho residual que apaga

	if (bLight)
	{
		ImpactLight = NewObject<UPointLightComponent>(this, TEXT("LuzDoImpacto"));
		ImpactLight->SetupAttachment(GetRootComponent());
		ImpactLight->SetWorldLocation(Ground + FVector(0, 0, 3000.f));
		ImpactLight->SetIntensityUnits(ELightUnits::Candelas);
		LightIntensity = 2.5e7f;   // 4e7 estourava a rua inteira no teste a 700 m
		ImpactLight->SetIntensity(LightIntensity);
		ImpactLight->SetAttenuationRadius(120000.f);
		ImpactLight->SetLightColor(FLinearColor(0.78f, 0.84f, 1.f));
		ImpactLight->SetCastShadows(false);
		ImpactLight->RegisterComponent();
	}
	Age = 0.f;
	Tick(0.f);
}

void AEZLightningBolt::AddChannel(const FVector& A, const FVector& B, float Radius, int32 Steps, float Wander,
	FRandomStream& Rand, TArray<FVector>* OutPoints)
{
	FVector Lateral = FVector::ZeroVector;
	FVector Prev = A;
	if (OutPoints)
	{
		OutPoints->Add(A);
	}
	for (int32 I = 1; I <= Steps; ++I)
	{
		const float T = float(I) / Steps;
		// passeio aleatório com memória (zigue-zague com tendência), preso nas pontas
		Lateral = Lateral * 0.6f + FVector(Rand.FRandRange(-1.f, 1.f), Rand.FRandRange(-1.f, 1.f), 0.f) * Wander;
		const float Pin = I == Steps ? 0.f : FMath::Pow(FMath::Sin(T * PI), 0.3f);
		const FVector P = FMath::Lerp(A, B, T) + Lateral * Pin;
		// fica mais fino perto da ponta
		AddSegment(Prev, P, Radius * FMath::Lerp(1.f, 0.55f, T));
		if (OutPoints)
		{
			OutPoints->Add(P);
		}
		Prev = P;
	}
}

void AEZLightningBolt::AddSegment(const FVector& A, const FVector& B, float Radius)
{
	const FVector D = B - A;
	const float Len = D.Size();
	if (Len < 1.f)
	{
		return;
	}
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetupAttachment(GetRootComponent());
	C->SetStaticMesh(Cylinder);
	C->SetMaterial(0, MID);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetCastShadow(false);
	C->SetAffectDistanceFieldLighting(false);
	C->bAffectDynamicIndirectLighting = false;
	C->SetWorldTransform(FTransform(FRotationMatrix::MakeFromZ(D / Len).Rotator(), (A + B) * 0.5f,
		FVector(Radius / 50.f, Radius / 50.f, Len / 100.f)));
	C->RegisterComponent();
	Segments.Add(C);
}

float AEZLightningBolt::GetEnvelope() const
{
	float E = 0.f;
	float LastEnd = 0.f;
	float LastForce = 0.f;
	for (const FVector3f& P : Pulses)
	{
		if (Age >= P.X && Age <= P.X + P.Y)
		{
			E = FMath::Max(E, P.Z);
		}
		if (P.X + P.Y > LastEnd)
		{
			LastEnd = P.X + P.Y;
			LastForce = P.Z;
		}
	}
	// entre pulsos o canal ainda brilha fraco; depois do último, apaga em 0,25 s
	if (E <= 0.f && Pulses.Num() > 0)
	{
		E = Age > LastEnd ? LastForce * 0.6f * FMath::Clamp(1.f - (Age - LastEnd) / 0.25f, 0.f, 1.f) : 0.12f;
	}
	return E;
}

void AEZLightningBolt::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	Age += DeltaSeconds;
	if (Age >= Life)
	{
		Destroy();
		return;
	}
	const float E = GetEnvelope();
	if (MID)
	{
		MID->SetScalarParameterValue(TEXT("Brilho"), BoltBrightness * E);
	}
	if (ImpactLight)
	{
		ImpactLight->SetIntensity(LightIntensity * E);
	}
	const bool bVisible = E > 0.01f;
	for (UStaticMeshComponent* C : Segments)
	{
		if (C && C->IsVisible() != bVisible)
		{
			C->SetVisibility(bVisible);
		}
	}
}
