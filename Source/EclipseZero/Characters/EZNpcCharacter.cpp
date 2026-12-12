#include "Characters/EZNpcCharacter.h"

#include "AIController.h"
#include "Camera/PlayerCameraManager.h"
#include "Animation/AnimInstance.h"
#include "Components/AudioComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/ChildActorComponent.h"
#include "Sound/SoundBase.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "Animation/AnimSequence.h"
#include "Animation/BlendSpace.h"
#include "Animation/BlendSpace1D.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/Paths.h"
#include "PlayerController/EZPlayerController.h"
#include "WorldSystem/EZWorldClock.h"

namespace
{
	/** Posição no blend space de locomoção. 1D: X = velocidade. 2D (Idle_Walk_Run do manequim): X = direção relativa
	 *  à frente do personagem (−180…180), Y = velocidade. Passar a velocidade no X de um blend space 2D deixava o
	 *  personagem deslizando na pose parada (BUGS_E_SOLUCOES). Acima da velocidade máxima do eixo, acelera o passo. */
	FVector EZ_PosicaoLocomocao(const UBlendSpace* BS, FVector Velocity, const FRotator& Facing, UAnimSingleNodeInstance* Instance)
	{
		Velocity.Z = 0.f;
		const float Speed = Velocity.Size();
		if (!BS || Cast<UBlendSpace1D>(BS))
		{
			return FVector(Speed, 0.f, 0.f);
		}
		const float Dir = Speed > 1.f ? FMath::FindDeltaAngleDegrees(Facing.Yaw, Velocity.Rotation().Yaw) : 0.f;
		const float MaxSpeed = BS->GetBlendParameter(1).Max;
		if (Instance && MaxSpeed > 1.f)
		{
			Instance->SetPlayRate(Speed > MaxSpeed ? Speed / MaxSpeed : 1.f);
		}
		return FVector(Dir, Speed, 0.f);
	}
}

AEZNpcCharacter::AEZNpcCharacter()
{
	PrimaryActorTick.bCanEverTick = true;
	AutoPossessAI = EAutoPossessAI::PlacedInWorldOrSpawned;
	AIControllerClass = AAIController::StaticClass();
	bUseControllerRotationYaw = false;
	GetCharacterMovement()->bOrientRotationToMovement = true;
	GetCharacterMovement()->RotationRate = FRotator(0.f, 300.f, 0.f);
	GetCapsuleComponent()->InitCapsuleSize(34.f, 92.f);
	GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);

	UnriggedVisual = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("UnriggedVisual"));
	UnriggedVisual->SetupAttachment(RootComponent);
	UnriggedVisual->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	SpeechText = CreateDefaultSubobject<UTextRenderComponent>(TEXT("SpeechText"));
	SpeechText->SetupAttachment(RootComponent);
	SpeechText->SetRelativeLocation(FVector(0.f, 0.f, 135.f));
	SpeechText->SetHorizontalAlignment(EHTA_Center);
	SpeechText->SetVerticalAlignment(EVRTA_TextBottom);
	SpeechText->SetWorldSize(16.f);
	SpeechText->SetTextRenderColor(FColor(255, 240, 215));
	SpeechText->SetHiddenInGame(true);

	MetaHumanVisual = CreateDefaultSubobject<UChildActorComponent>(TEXT("MetaHumanVisual"));
	MetaHumanVisual->SetupAttachment(RootComponent);
}

void AEZNpcCharacter::BeginPlay()
{
	Super::BeginPlay();
	BaseVisualLocation = UnriggedVisual->GetRelativeLocation();
	BaseVisualRotation = UnriggedVisual->GetRelativeRotation();
	BaseMeshLocation = GetMesh()->GetRelativeLocation();
	BaseMeshRotation = GetMesh()->GetRelativeRotation();
	if (UClass* MHClass = MetaHumanBlueprint.LoadSynchronous())
	{
		MetaHumanVisual->SetRelativeTransform(MetaHumanTransform);
		MetaHumanVisual->SetChildActorClass(MHClass);
		if (!MetaHumanVisual->GetChildActor())
		{
			MetaHumanVisual->CreateChildActor();
		}
		SetupMetaHuman();
	}
	if (UsesSkeleton())
	{
		UnriggedVisual->SetVisibility(false);
		GetAnimMesh()->SetAnimationMode(EAnimationMode::AnimationSingleNode);
	}
	if (Schedule.Num() > 0)
	{
		SnapToSchedule();
	}
}

void AEZNpcCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	UpdateAnimation();
	if (FaceSpeechLeft > 0.f)
	{
		FaceSpeechLeft -= DeltaSeconds;
		if (FaceSpeechLeft <= 0.f)
		{
			EndFaceSpeech();
		}
	}
	if (bTalking)
	{
		if (const AActor* Partner = TalkPartner.Get())
		{
			const FVector Dir = (Partner->GetActorLocation() - GetActorLocation()).GetSafeNormal2D();
			SetActorRotation(FMath::RInterpTo(GetActorRotation(), Dir.Rotation(), DeltaSeconds, 6.f));
		}
		return;
	}
	if (Schedule.Num() > 0)
	{
		TickRoutine(DeltaSeconds);
		UpdateSpeech();
		return;
	}
	if (Route.Num() < 2)
	{
		return;
	}
	if (WaitLeft > 0.f)
	{
		WaitLeft -= DeltaSeconds;
		return;
	}
	// Rotina: vai de ponto em ponto da rota e espera um pouco em cada um (rotina.js)
	const FVector Target = Route[RouteIndex];
	FVector Delta = Target - GetActorLocation();
	Delta.Z = 0.f;
	if (Delta.Size() < 60.f)
	{
		RouteIndex = (RouteIndex + 1) % Route.Num();
		WaitLeft = RouteWait;
		return;
	}
	GetCharacterMovement()->MaxWalkSpeed = WalkSpeed;
	AddMovementInput(Delta.GetSafeNormal(), 1.f);
}

void AEZNpcCharacter::SetTalking(bool bInTalking, AActor* Partner)
{
	bTalking = bInTalking;
	TalkPartner = Partner;
	if (!bTalking)
	{
		StopSpeaking();   // fechou a conversa por qualquer caminho (Até mais, Esc, afastou-se)
	}
	if (bTalking)
	{
		GetCharacterMovement()->StopMovementImmediately();
	}
}

FText AEZNpcCharacter::PickGreeting() const
{
	return Greetings.Num() > 0 ? Greetings[FMath::RandRange(0, Greetings.Num() - 1)] : FText::GetEmpty();
}

void AEZNpcCharacter::Interact_Implementation(APawn* InstigatorPawn)
{
	if (AEZPlayerController* PC = InstigatorPawn ? Cast<AEZPlayerController>(InstigatorPawn->GetController()) : nullptr)
	{
		if (GetCurrentActivity() == TEXT("dormir") && SleepMumbles.Num() > 0)
		{
			// Quem dorme só resmunga (rotina.js)
			PC->ShowMessage(FText::Format(NSLOCTEXT("EZ", "Mumble", "{0}: {1}"), NpcName, SleepMumbles[FMath::RandRange(0, SleepMumbles.Num() - 1)]),
				FLinearColor(0.75f, 0.8f, 1.f), 3.f);
			return;
		}
		PC->OpenDialogue(this);
	}
}

FText AEZNpcCharacter::GetInteractPrompt_Implementation() const
{
	if (IsHidden())
	{
		return FText::GetEmpty();
	}
	return FText::Format(NSLOCTEXT("EZ", "TalkPrompt", "[E] Conversar com {0}"), NpcName);
}

FName AEZNpcCharacter::GetCurrentActivity() const
{
	return Schedule.IsValidIndex(CurrentStep) ? Schedule[CurrentStep].Activity : NAME_None;
}

static int32 EZStepForHour(const TArray<FEZRoutineStep>& Schedule, float Hour)
{
	for (int32 I = 0; I < Schedule.Num(); ++I)
	{
		if (Hour >= Schedule[I].StartHour && Hour < Schedule[I].EndHour)
		{
			return I;
		}
	}
	return INDEX_NONE;
}

void AEZNpcCharacter::SnapToSchedule()
{
	const UEZWorldClockSubsystem* Clock = GetWorld() ? GetWorld()->GetSubsystem<UEZWorldClockSubsystem>() : nullptr;
	const int32 Index = EZStepForHour(Schedule, Clock ? Clock->GetHour() : 9.f);
	if (Index != INDEX_NONE)
	{
		ApplyStep(Index, true);
	}
}

void AEZNpcCharacter::SetAway(bool bAway)
{
	SetActorHiddenInGame(bAway);
	SetActorEnableCollision(!bAway);
	if (AActor* MH = GetMetaHumanActor())
	{
		MH->SetActorHiddenInGame(bAway);   // o ator filho não herda o "escondido" do pai
	}
}

void AEZNpcCharacter::ApplyStep(int32 Index, bool bSnap)
{
	const FEZRoutineStep& S = Schedule[Index];
	const bool bWasAway = Schedule.IsValidIndex(CurrentStep) && Schedule[CurrentStep].bAway;
	CurrentStep = Index;
	RouteIndex = 0;
	WaitLeft = 0.f;
	SetAway(S.bAway);
	if (S.bAway)
	{
		return;
	}
	// Outro lugar (interior ↔ rua) ou voltando de casa: já aparece lá; senão vai andando
	const FVector Delta = S.Location - GetActorLocation();
	const bool bJump = bSnap || bWasAway || Delta.Size2D() > 2500.f || FMath::Abs(Delta.Z) > 300.f;
	if (bJump)
	{
		SetActorLocationAndRotation(S.Location, FRotator(0.f, S.Yaw, 0.f), false, nullptr, ETeleportType::TeleportPhysics);
	}
	// Sentar/dormir: anda até o lugar e só então assenta (Settle); o resto anda normalmente
	bSettled = false;
	GetCharacterMovement()->SetMovementMode(MOVE_Walking);
	SetActorEnableCollision(true);
	UnriggedVisual->SetRelativeLocation(BaseVisualLocation);
	UnriggedVisual->SetRelativeRotation(BaseVisualRotation);
	if (bJump && (S.Activity == TEXT("dormir") || S.Activity == TEXT("sentar")))
	{
		Settle();
	}
}

void AEZNpcCharacter::Settle()
{
	const FEZRoutineStep& S = Schedule[CurrentStep];
	bSettled = true;
	GetCharacterMovement()->StopMovementImmediately();
	GetCharacterMovement()->SetMovementMode(MOVE_None);
	SetActorEnableCollision(false);
	SetActorLocationAndRotation(S.Location, FRotator(0.f, S.Yaw, 0.f), false, nullptr, ETeleportType::TeleportPhysics);
	if (UsesSkeleton())
	{
		return;   // as poses do rigging entram em UpdateAnimation
	}
	// Sem esqueleto: a estátua deita na cama; quem senta fica de pé ao lado do assento
	if (S.Activity == TEXT("dormir"))
	{
		UnriggedVisual->SetRelativeLocation(BaseVisualLocation + FVector(-90.f, 0.f, 55.f));
		UnriggedVisual->SetRelativeRotation(BaseVisualRotation + FRotator(-90.f, 0.f, 0.f));
	}
	else if (S.Activity == TEXT("sentar"))
	{
		SetActorLocation(S.Location - FRotator(0.f, S.Yaw, 0.f).Vector() * 45.f);
	}
}

void AEZNpcCharacter::TickRoutine(float DeltaSeconds)
{
	const UEZWorldClockSubsystem* Clock = GetWorld()->GetSubsystem<UEZWorldClockSubsystem>();
	if (!Clock)
	{
		return;
	}
	const int32 Index = EZStepForHour(Schedule, Clock->GetHour());
	if (Index != INDEX_NONE && Index != CurrentStep)
	{
		ApplyStep(Index, false);
	}
	if (!Schedule.IsValidIndex(CurrentStep))
	{
		return;
	}
	const FEZRoutineStep& S = Schedule[CurrentStep];
	if (S.bAway || bSettled)
	{
		return;
	}
	GetCharacterMovement()->MaxWalkSpeed = WalkSpeed;
	if (S.Route.Num() >= 2)
	{
		// Patrulha / ronda: de ponto em ponto, com uma pausa em cada um
		if (WaitLeft > 0.f)
		{
			WaitLeft -= DeltaSeconds;
			return;
		}
		FVector D = S.Route[RouteIndex % S.Route.Num()] - GetActorLocation();
		D.Z = 0.f;
		if (D.Size() < 60.f)
		{
			RouteIndex = (RouteIndex + 1) % S.Route.Num();
			WaitLeft = RouteWait;
			return;
		}
		AddMovementInput(D.GetSafeNormal(), 1.f);
		return;
	}
	FVector D = S.Location - GetActorLocation();
	D.Z = 0.f;
	const bool bStill = S.Activity == TEXT("dormir") || S.Activity == TEXT("sentar");
	if (D.Size() > (bStill ? 90.f : 50.f))
	{
		AddMovementInput(D.GetSafeNormal(), 1.f);
	}
	else if (bStill)
	{
		Settle();
	}
	else
	{
		SetActorRotation(FMath::RInterpTo(GetActorRotation(), FRotator(0.f, S.Yaw, 0.f), DeltaSeconds, 4.f));
	}
}

void AEZNpcCharacter::UpdateSpeech()
{
	FText Line;
	if (Schedule.IsValidIndex(CurrentStep) && !Schedule[CurrentStep].bAway)
	{
		const FEZRoutineStep& S = Schedule[CurrentStep];
		if (S.Activity == TEXT("dormir"))
		{
			Line = NSLOCTEXT("EZ", "Zzz", "Zzz…");
		}
		else if (!S.Conversation.IsNone())
		{
			const UEZWorldClockSubsystem* Clock = GetWorld()->GetSubsystem<UEZWorldClockSubsystem>();
			const int32 Tick = FMath::FloorToInt((Clock ? Clock->GetElapsed() : 0.f) / 3.5f);   // uma fala a cada 3,5 s, em ciclo
			for (const FEZConversationLine& L : ConversationLines)
			{
				if (L.Conversation == S.Conversation && L.Count > 0 && Tick % L.Count == L.Index)
				{
					Line = L.Text;
					break;
				}
			}
		}
	}
	SpeechText->SetHiddenInGame(Line.IsEmpty());
	if (!Line.IsEmpty())
	{
		SpeechText->SetText(Line);
		if (const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(this, 0))
		{
			const FVector To = Cam->GetCameraLocation() - SpeechText->GetComponentLocation();
			SpeechText->SetWorldRotation(FRotator(0.f, To.Rotation().Yaw, 0.f));
		}
	}
}

bool AEZNpcCharacter::UsesSkeleton() const
{
	if (MetaHumanBody.IsValid())
	{
		return MetaHumanLocomotion != nullptr;
	}
	return GetMesh() && GetMesh()->GetSkeletalMeshAsset() && LocomotionBlendSpace;
}

FString AEZNpcCharacter::GetCurrentAnimName() const
{
	return CurrentAnim ? CurrentAnim->GetName() : FString();
}

void AEZNpcCharacter::UpdateAnimation()
{
	if (!UsesSkeleton())
	{
		return;
	}
	const FName Activity = GetCurrentActivity();
	// Com MetaHuman: só a locomoção (as poses sentado/deitado são do esqueleto do Meshy)
	const bool bMH = MetaHumanBody.IsValid();
	const bool bLying = !bMH && bSettled && Activity == TEXT("dormir") && LieAnim;
	const bool bSitting = !bMH && bSettled && Activity == TEXT("sentar") && SitAnim;
	UAnimationAsset* Wanted = bLying ? static_cast<UAnimationAsset*>(LieAnim) : bSitting ? static_cast<UAnimationAsset*>(SitAnim)
		: bMH ? static_cast<UAnimationAsset*>(MetaHumanLocomotion) : static_cast<UAnimationAsset*>(LocomotionBlendSpace);
	USkeletalMeshComponent* M = GetAnimMesh();
	if (Wanted != CurrentAnim)
	{
		M->SetAnimationMode(EAnimationMode::AnimationSingleNode);
		M->PlayAnimation(Wanted, true);
		CurrentAnim = Wanted;
		if (bMH)
		{
			// o MetaHuman fica onde MetaHumanTransform o pôs
		}
		else if (bLying)
		{
			// De costas na cama: gira o corpo de pé para cima (a frente aponta para o alto, a cabeça para trás)
			M->SetRelativeLocationAndRotation(LyingOffset, (FRotator(LyingPitch, 0.f, 0.f).Quaternion() * BaseMeshRotation.Quaternion()).Rotator());
		}
		else
		{
			M->SetRelativeLocationAndRotation(BaseMeshLocation, BaseMeshRotation);
		}
	}
	if (UAnimSingleNodeInstance* Instance = M->GetSingleNodeInstance())
	{
		if (Cast<UBlendSpace>(CurrentAnim))
		{
			Instance->SetBlendSpacePosition(EZ_PosicaoLocomocao(Cast<UBlendSpace>(CurrentAnim), GetVelocity(), GetActorRotation(), Instance));
		}
	}
}

// ---- MetaHuman, voz e lip sync -------------------------------------------------------------------

AActor* AEZNpcCharacter::GetMetaHumanActor() const
{
	return MetaHumanVisual ? MetaHumanVisual->GetChildActor() : nullptr;
}

USkeletalMeshComponent* AEZNpcCharacter::GetAnimMesh() const
{
	return MetaHumanBody.IsValid() ? MetaHumanBody.Get() : GetMesh();
}

USkeletalMeshComponent* AEZNpcCharacter::FindMetaHumanPart(FName PartName) const
{
	if (AActor* MH = GetMetaHumanActor())
	{
		TArray<USkeletalMeshComponent*> Parts;
		MH->GetComponents(Parts);
		for (USkeletalMeshComponent* P : Parts)
		{
			if (P->GetFName() == PartName)
			{
				return P;
			}
		}
	}
	return nullptr;
}

void AEZNpcCharacter::SetupMetaHuman()
{
	AActor* MH = GetMetaHumanActor();
	if (!MH)
	{
		return;
	}
	// Só visual: a cápsula do NPC cuida da colisão e a câmera/navegação não devem bater nele (= herói)
	TArray<UPrimitiveComponent*> Prims;
	MH->GetComponents(Prims);
	for (UPrimitiveComponent* P : Prims)
	{
		P->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		P->SetCanEverAffectNavigation(false);
	}
	MetaHumanBody = FindMetaHumanPart(TEXT("Body"));
	if (!MetaHumanBody.IsValid())
	{
		return;
	}
	// O corpo do Meshy e a estátua ficam escondidos (não são apagados: sem MetaHuman tudo volta ao que era)
	GetMesh()->SetVisibility(false);
	GetMesh()->SetComponentTickEnabled(false);
	UnriggedVisual->SetVisibility(false);
	MetaHumanBody->SetAnimationMode(EAnimationMode::AnimationSingleNode);
	CurrentAnim = nullptr;
	if (USkeletalMeshComponent* Face = FindMetaHumanPart(TEXT("Face")))
	{
		if (UClass* FaceClass = FaceSpeechAnimClass.LoadSynchronous())
		{
			Face->SetAnimInstanceClass(FaceClass);
		}
	}
}

FString AEZNpcCharacter::VoiceCode(const FString& Text)
{
	uint32 H = 0x811c9dc5u;
	for (const TCHAR C : Text)
	{
		H ^= static_cast<uint16>(C);
		H *= 0x01000193u;
	}
	return FString::Printf(TEXT("%08x"), H);
}

bool AEZNpcCharacter::SpeakLine(const FText& Line)
{
	StopSpeaking();
	if (VoiceFolder.IsEmpty() || Line.IsEmpty())
	{
		return false;
	}
	const FString Id = FPaths::GetCleanFilename(VoiceFolder);
	const FString Code = VoiceCode(Line.ToString());
	const FString SoundName = FString::Printf(TEXT("SW_%s_%s"), *Id, *Code);
	USoundBase* Sound = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("%s/%s.%s"), *VoiceFolder, *SoundName, *SoundName),
		nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Sound)
	{
		return false;   // fala sem dublagem no original
	}
	USkeletalMeshComponent* Face = FindMetaHumanPart(TEXT("Face"));
	USceneComponent* Mouth = Face ? static_cast<USceneComponent*>(Face) : GetRootComponent();
	VoiceAudio = UGameplayStatics::SpawnSoundAttached(Sound, Mouth, NAME_None, FVector::ZeroVector, EAttachLocation::KeepRelativeOffset, true);

	UAnimSequence* Anim = nullptr;
	if (!FaceAnimFolder.IsEmpty())
	{
		const FString AnimName = FString::Printf(TEXT("A_%s_fala_%s"), *Id, *Code);
		Anim = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("%s/%s.%s"), *FaceAnimFolder, *AnimName, *AnimName),
			nullptr, LOAD_NoWarn | LOAD_Quiet);
	}
	if (Face && Anim)
	{
		UAnimInstance* FaceAnim = Face->GetAnimInstance();
		if (!FaceSpeechSlot.IsNone() && FaceAnim)
		{
			// No slot do AnimBP do rosto: o pescoço continua copiando o corpo e só o rosto fala
			FaceAnim->PlaySlotAnimationAsDynamicMontage(Anim, FaceSpeechSlot, 0.15f, 0.25f);
			bFaceSingleNode = false;
		}
		else
		{
			Face->PlayAnimation(Anim, false);
			bFaceSingleNode = true;
		}
		FaceSpeechLeft = Anim->GetPlayLength();
	}
	return true;
}

void AEZNpcCharacter::EndFaceSpeech()
{
	FaceSpeechLeft = 0.f;
	USkeletalMeshComponent* Face = FindMetaHumanPart(TEXT("Face"));
	if (!Face)
	{
		bFaceSingleNode = false;
		return;
	}
	if (bFaceSingleNode)
	{
		Face->SetAnimationMode(EAnimationMode::AnimationBlueprint);   // volta ao AnimBP (pescoço seguindo o corpo)
		bFaceSingleNode = false;
	}
	else if (UAnimInstance* FaceAnim = Face->GetAnimInstance())
	{
		FaceAnim->StopSlotAnimation(0.25f, FaceSpeechSlot);
	}
}

void AEZNpcCharacter::StopSpeaking()
{
	if (VoiceAudio)
	{
		VoiceAudio->Stop();
		VoiceAudio = nullptr;
	}
	if (FaceSpeechLeft > 0.f || bFaceSingleNode)
	{
		EndFaceSpeech();
	}
}

bool AEZNpcCharacter::IsSpeaking() const
{
	return (VoiceAudio && VoiceAudio->IsPlaying()) || FaceSpeechLeft > 0.f;
}
