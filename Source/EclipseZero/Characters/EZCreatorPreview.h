// Eclipse Zero · Prévia 3D da criação de personagem (CriacaoTela do original): o personagem num altar com runas, luz,
// fundo escuro; gira (arrastar, Z/C), aproxima (corpo inteiro, busto, rosto: CRIA_ZOOM) e troca de pose.
// Estúdio próprio, longe do resto do mapa do menu.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Characters/EZCreatorData.h"
#include "EZCreatorPreview.generated.h"

class UCameraComponent;
class UEZAppearanceComponent;
class UPointLightComponent;
class USkeletalMeshComponent;
class UStaticMeshComponent;

UCLASS()
class ECLIPSEZERO_API AEZCreatorPreview : public AActor
{
	GENERATED_BODY()

public:
	AEZCreatorPreview();
	virtual void Tick(float DeltaSeconds) override;

	UFUNCTION(BlueprintCallable, Category = "EZ|Creator")
	void ShowProfile(const FEZCharacterProfile& Profile, bool bWearStarter);

	UFUNCTION(BlueprintCallable, Category = "EZ|Creator")
	void AddYaw(float Degrees) { TargetYaw += Degrees; }

	/** 0 corpo inteiro, 1 busto, 2 rosto. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Creator")
	void SetZoom(int32 Level) { Zoom = FMath::Clamp(Level, 0, 2); }

	UFUNCTION(BlueprintPure, Category = "EZ|Creator")
	int32 GetZoom() const { return Zoom; }

	/** 0 parado, 1 andando, 2 correndo, 3 golpe, 4 golpe carregado. */
	UFUNCTION(BlueprintCallable, Category = "EZ|Creator")
	void SetPose(int32 Pose);

	UFUNCTION(BlueprintPure, Category = "EZ|Creator")
	int32 GetPose() const { return PoseIndex; }

	UFUNCTION(BlueprintPure, Category = "EZ|Creator")
	UEZAppearanceComponent* GetAppearance() const { return Appearance; }

	static const int32 PoseCount = 5;
	static FText PoseName(int32 Pose);

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<USceneComponent> Turntable;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<USkeletalMeshComponent> Body;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<UEZAppearanceComponent> Appearance;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<UCameraComponent> Camera;

private:
	UStaticMeshComponent* AddBlock(const TCHAR* Name, UStaticMesh* Mesh, const FVector& Location, const FVector& Scale, const FLinearColor& Color, float Glow);
	void PlayPose();

	UPROPERTY(VisibleAnywhere) TObjectPtr<UPointLightComponent> KeyLight;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UPointLightComponent> FillLight;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UPointLightComponent> RimLight;

	float Yaw = 20.f;
	float TargetYaw = 20.f;
	int32 Zoom = 0;
	FVector CameraNow = FVector::ZeroVector;
	int32 PoseIndex = 0;
	float HeightScale = 1.f;
};
