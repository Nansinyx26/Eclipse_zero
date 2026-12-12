// Eclipse Zero · Tecido (Chaos Cloth) nas peças de armadura. Ver EZClothLibrary.h.

#include "Armor/EZClothLibrary.h"

#include "Engine/SkeletalMesh.h"
#include "PhysicsEngine/PhysicsAsset.h"
#include "PhysicsEngine/PhysicsConstraintTemplate.h"
#include "PhysicsEngine/SkeletalBodySetup.h"

#if WITH_EDITOR
#include "AnimationRuntime.h"
#include "ChaosCloth/ChaosClothConfig.h"
#include "ClothingAsset.h"
#include "ClothingAssetFactoryInterface.h"
#include "ClothingSystemEditorInterfaceModule.h"
#include "Modules/ModuleManager.h"
#include "PointWeightMap.h"
#include "Rendering/SkeletalMeshLODModel.h"
#include "Rendering/SkeletalMeshModel.h"
#include "SkeletalMeshClothingSystemUtilities.h"
#endif

FString UEZClothLibrary::CreateClothFromSection(USkeletalMesh* Mesh, int32 LodIndex, int32 SectionIndex, UPhysicsAsset* Colisao,
	float PresoAcimaZ, float SoltoAbaixoZ, float MaxDistanciaCm)
{
#if WITH_EDITOR
	if (!Mesh)
	{
		return TEXT("erro: malha nula");
	}
	if (PresoAcimaZ <= SoltoAbaixoZ)
	{
		return TEXT("erro: PresoAcimaZ precisa ser maior que SoltoAbaixoZ");
	}

	// Refaz: desliga o tecido da seção (como o editor de malha) e tira os tecidos antigos nossos (Tecido_*) da malha.
	FString Erro;
	FSkeletalMeshClothingSystemUtilities::RemoveClothingFromSection(Mesh, LodIndex, SectionIndex, &Erro);
	TArray<TObjectPtr<UClothingAssetBase>>& Tecidos = Mesh->GetMeshClothingAssets();
	int32 Antigos = 0;
	for (int32 i = Tecidos.Num() - 1; i >= 0; --i)
	{
		if (Tecidos[i] && Tecidos[i]->GetName().StartsWith(TEXT("Tecido_")))
		{
			Tecidos[i]->UnbindFromSkeletalMesh(Mesh, INDEX_NONE, INDEX_NONE);
			Tecidos.RemoveAt(i);
			++Antigos;
		}
	}

	FClothingSystemEditorInterfaceModule& Modulo =
		FModuleManager::LoadModuleChecked<FClothingSystemEditorInterfaceModule>(TEXT("ClothingSystemEditorInterface"));
	UClothingAssetFactoryBase* Fabrica = Modulo.GetClothingAssetFactory();
	if (!Fabrica)
	{
		return TEXT("erro: fábrica de tecido indisponível");
	}

	FSkeletalMeshClothBuildParams Params;
	Params.AssetName = FString::Printf(TEXT("Tecido_%s"), *Mesh->GetName());
	Params.LodIndex = LodIndex;
	Params.SourceSection = SectionIndex;
	Params.bRemoveFromMesh = false;
	Params.PhysicsAsset = Colisao;

	UClothingAssetCommon* Tecido = Cast<UClothingAssetCommon>(Fabrica->CreateFromSkeletalMesh(Mesh, Params));
	if (!Tecido || Tecido->LodData.Num() == 0)
	{
		return TEXT("erro: CreateFromSkeletalMesh não criou o tecido (seção/LOD válidos?)");
	}
	Mesh->AddClothingAsset(Tecido);

	// Distância máxima pela altura: 0 em cima (preso), suave (smoothstep) até MaxDistanciaCm embaixo.
	FClothLODDataCommon& Lod = Tecido->LodData[0];
	const TArray<FVector3f>& Vertices = Lod.PhysicalMeshData.Vertices;
	FPointWeightMap Mapa(Vertices.Num(), 0.f);
	Mapa.Name = TEXT("EZ_DistanciaMaxima");
	Mapa.CurrentTarget = static_cast<uint8>(EWeightMapTargetCommon::MaxDistance);
	Mapa.bEnabled = true;
	int32 Presos = 0;
	float ZMin = TNumericLimits<float>::Max();
	float ZMax = -TNumericLimits<float>::Max();
	for (int32 i = 0; i < Vertices.Num(); ++i)
	{
		const float Z = Vertices[i].Z;
		ZMin = FMath::Min(ZMin, Z);
		ZMax = FMath::Max(ZMax, Z);
		float T = FMath::Clamp((PresoAcimaZ - Z) / (PresoAcimaZ - SoltoAbaixoZ), 0.f, 1.f);
		T = T * T * (3.f - 2.f * T);
		Mapa.Values[i] = T * MaxDistanciaCm;
		if (Mapa.Values[i] <= KINDA_SMALL_NUMBER)
		{
			++Presos;
		}
	}
	Lod.PointWeightMaps.Add(MoveTemp(Mapa));
	Tecido->PhysicsAsset = Colisao;
	Tecido->ApplyParameterMasks(true);
	Tecido->CalculateReferenceBoneIndex();

	// Ligação como no editor de malha: grava também os dados de usuário da seção original (sobrevivem ao rebuild).
	const bool bLigado = FSkeletalMeshClothingSystemUtilities::AssignClothingToSection(Mesh, Tecido, LodIndex, SectionIndex, 0, &Erro);
	Mesh->MarkPackageDirty();

	return FString::Printf(TEXT("tecido=%s ligado=%d usa_tecido=%d vertices=%d presos=%d soltos=%d z=[%.1f, %.1f] colisao=%s antigos_removidos=%d %s"),
		*Tecido->GetName(), bLigado ? 1 : 0, IsSectionUsingCloth(Mesh, LodIndex, SectionIndex) ? 1 : 0, Vertices.Num(), Presos,
		Vertices.Num() - Presos, ZMin, ZMax, Colisao ? *Colisao->GetName() : TEXT("nenhuma"), Antigos, bLigado ? TEXT("") : *Erro);
#else
	return TEXT("só no editor");
#endif
}

FString UEZClothLibrary::ApplyClothPreset(USkeletalMesh* Mesh, const FEZClothPreset& P)
{
#if WITH_EDITOR
	if (!Mesh)
	{
		return TEXT("erro: malha nula");
	}
	int32 Aplicados = 0;
	for (UClothingAssetBase* Base : Mesh->GetMeshClothingAssets())
	{
		UClothingAssetCommon* Tecido = Cast<UClothingAssetCommon>(Base);
		UChaosClothConfig* C = Tecido ? Tecido->GetClothConfig<UChaosClothConfig>() : nullptr;
		if (!C)
		{
			continue;
		}
		C->Modify();
		C->MassMode = EClothMassMode::Density;
		C->Density = P.Density;
		C->EdgeStiffnessWeighted = { P.EdgeStiffness, P.EdgeStiffness };
		C->BendingStiffnessWeighted = { P.BendingStiffness, P.BendingStiffness };
		C->DampingCoefficient = P.Damping;
		C->LocalDampingCoefficient = P.LocalDamping;
		C->CollisionThickness = P.CollisionThickness;
		C->FrictionCoefficient = P.Friction;
		C->bUseCCD = P.bUseCCD;
		C->bUseSelfCollisions = P.bUseSelfCollisions;
		C->SelfCollisionThickness = P.SelfCollisionThickness;
		C->LinearVelocityScale = FVector(P.LinearVelocityScale);
		C->AngularVelocityScale = P.AngularVelocityScale;
		C->Drag = { P.Drag, P.Drag };
		C->Lift = { P.Lift, P.Lift };
		C->bUseGravityOverride = false;
		C->GravityScale = P.GravityScale;
		if (UChaosClothSharedSimConfig* S = Tecido->GetClothConfig<UChaosClothSharedSimConfig>())
		{
			S->Modify();
			S->IterationCount = FMath::Max(1, P.Iterations);
		}
		Tecido->InvalidateAllCachedData();
		++Aplicados;
	}
	Mesh->MarkPackageDirty();
	return FString::Printf(TEXT("preset aplicado em %d tecido(s): densidade=%.2f rigidez=%.2f/%.2f amortecimento=%.3f/%.3f colisao=%.1fcm ccd=%d inercia=%.2f arrasto=%.3f iteracoes=%d"),
		Aplicados, P.Density, P.EdgeStiffness, P.BendingStiffness, P.Damping, P.LocalDamping, P.CollisionThickness, P.bUseCCD ? 1 : 0,
		P.LinearVelocityScale, P.Drag, P.Iterations);
#else
	return TEXT("só no editor");
#endif
}

bool UEZClothLibrary::IsSectionUsingCloth(USkeletalMesh* Mesh, int32 LodIndex, int32 SectionIndex)
{
#if WITH_EDITOR
	if (!Mesh || !Mesh->GetImportedModel() || !Mesh->GetImportedModel()->LODModels.IsValidIndex(LodIndex))
	{
		return false;
	}
	const FSkeletalMeshLODModel& LodModel = Mesh->GetImportedModel()->LODModels[LodIndex];
	return LodModel.Sections.IsValidIndex(SectionIndex) && LodModel.Sections[SectionIndex].HasClothingData();
#else
	return Mesh && Mesh->GetMeshClothingAssets().Num() > 0;   // no jogo empacotado basta saber se a malha tem tecido
#endif
}

FString UEZClothLibrary::RemovePhysicsBodies(UPhysicsAsset* Asset, const TArray<FString>& BoneNameContains)
{
#if WITH_EDITOR
	if (!Asset)
	{
		return TEXT("erro: sem PhysicsAsset");
	}
	Asset->Modify();
	TArray<FString> Removidos;
	for (int32 I = Asset->SkeletalBodySetups.Num() - 1; I >= 0; --I)
	{
		const USkeletalBodySetup* Corpo = Asset->SkeletalBodySetups[I];
		const FName Osso = Corpo ? Corpo->BoneName : NAME_None;
		bool bTirar = Corpo == nullptr;
		for (const FString& Texto : BoneNameContains)
		{
			bTirar |= !Texto.IsEmpty() && Osso.ToString().Contains(Texto);
		}
		if (!bTirar)
		{
			continue;
		}
		for (int32 C = Asset->ConstraintSetup.Num() - 1; C >= 0; --C)
		{
			const UPhysicsConstraintTemplate* T = Asset->ConstraintSetup[C];
			if (!T || T->DefaultInstance.ConstraintBone1 == Osso || T->DefaultInstance.ConstraintBone2 == Osso)
			{
				Asset->ConstraintSetup.RemoveAt(C);
			}
		}
		Asset->SkeletalBodySetups.RemoveAt(I);
		Removidos.Add(Osso.ToString());
	}
	Asset->UpdateBodySetupIndexMap();
	Asset->UpdateBoundsBodiesArray();
	Asset->MarkPackageDirty();
	TArray<FString> Restam;
	for (const USkeletalBodySetup* Corpo : Asset->SkeletalBodySetups)
	{
		Restam.Add(Corpo ? Corpo->BoneName.ToString() : TEXT("?"));
	}
	return FString::Printf(TEXT("removidos %d (%s); restam %d (%s); restrições %d"), Removidos.Num(), *FString::Join(Removidos, TEXT(", ")),
		Restam.Num(), *FString::Join(Restam, TEXT(", ")), Asset->ConstraintSetup.Num());
#else
	return TEXT("só no editor");
#endif
}

FString UEZClothLibrary::SetMaxDistanceFromBone(USkeletalMesh* Mesh, FName Osso, float RaioPresoCm, float RaioSoltoCm,
	float MaxDistanciaCm, FVector EscalaEixos, float BackstopRaioCm, float BackstopDistanciaCm)
{
#if WITH_EDITOR
	if (!Mesh)
	{
		return TEXT("erro: malha nula");
	}
	if (RaioSoltoCm <= RaioPresoCm)
	{
		return TEXT("erro: RaioSoltoCm precisa ser maior que RaioPresoCm");
	}
	const FReferenceSkeleton& Ref = Mesh->GetRefSkeleton();
	const int32 IndiceOsso = Ref.FindBoneIndex(Osso);
	if (IndiceOsso == INDEX_NONE)
	{
		return FString::Printf(TEXT("erro: osso %s não existe na malha"), *Osso.ToString());
	}
	const FVector3f Ancora(FAnimationRuntime::GetComponentSpaceTransformRefPose(Ref, IndiceOsso).GetLocation());
	const FVector3f Escala(FVector3f(EscalaEixos).ComponentMax(FVector3f(0.01f)));
	const bool bBackstop = BackstopRaioCm > 0.f;

	int32 Tecidos = 0, Total = 0, Presos = 0, Soltos = 0, NormaisFora = 0;
	float DistMin = TNumericLimits<float>::Max();
	for (UClothingAssetBase* Base : Mesh->GetMeshClothingAssets())
	{
		UClothingAssetCommon* Tecido = Cast<UClothingAssetCommon>(Base);
		if (!Tecido || !Tecido->GetName().StartsWith(TEXT("Tecido_")) || Tecido->LodData.Num() == 0)
		{
			continue;
		}
		Tecido->Modify();
		++Tecidos;
		for (FClothLODDataCommon& Lod : Tecido->LodData)
		{
			const TArray<FVector3f>& Vertices = Lod.PhysicalMeshData.Vertices;
			const TArray<FVector3f>& Normais = Lod.PhysicalMeshData.Normals;
			// Acha (ou cria) o mapa de cada alvo pelo ÍNDICE (adicionar mapas invalida referências).
			auto IndiceMapa = [&Lod, &Vertices](EWeightMapTargetCommon Alvo, const TCHAR* Nome) -> int32
			{
				for (int32 M = 0; M < Lod.PointWeightMaps.Num(); ++M)
				{
					if (Lod.PointWeightMaps[M].CurrentTarget == static_cast<uint8>(Alvo))
					{
						Lod.PointWeightMaps[M].Values.SetNumZeroed(Vertices.Num());
						return M;
					}
				}
				FPointWeightMap Novo(Vertices.Num(), 0.f);
				Novo.Name = Nome;
				Novo.CurrentTarget = static_cast<uint8>(Alvo);
				return Lod.PointWeightMaps.Add(MoveTemp(Novo));
			};
			const int32 IMax = IndiceMapa(EWeightMapTargetCommon::MaxDistance, TEXT("EZ_DistanciaMaxima"));
			const int32 IBsD = IndiceMapa(EWeightMapTargetCommon::BackstopDistance, TEXT("EZ_BackstopDistancia"));
			const int32 IBsR = IndiceMapa(EWeightMapTargetCommon::BackstopRadius, TEXT("EZ_BackstopRaio"));
			Lod.PointWeightMaps[IMax].bEnabled = true;
			Lod.PointWeightMaps[IBsD].bEnabled = bBackstop;
			Lod.PointWeightMaps[IBsR].bEnabled = bBackstop;
			for (int32 I = 0; I < Vertices.Num(); ++I)
			{
				const FVector3f Delta = (Vertices[I] - Ancora) / Escala;
				const float D = Delta.Size();
				DistMin = FMath::Min(DistMin, D);
				float T = FMath::Clamp((D - RaioPresoCm) / (RaioSoltoCm - RaioPresoCm), 0.f, 1.f);
				T = T * T * (3.f - 2.f * T);
				const float Valor = T * MaxDistanciaCm;
				Lod.PointWeightMaps[IMax].Values[I] = Valor;
				Presos += Valor <= KINDA_SMALL_NUMBER ? 1 : 0;
				Soltos += T >= 1.f - KINDA_SMALL_NUMBER ? 1 : 0;
				// Normal "para fora" = afastando-se do eixo vertical que passa pelo osso (diagnóstico do backstop).
				FVector3f Radial = Vertices[I] - FVector3f(Ancora.X, Ancora.Y, Vertices[I].Z);
				const bool bFora = Normais.IsValidIndex(I) && Radial.SizeSquared() > 1e-4f &&
					FVector3f::DotProduct(Normais[I], Radial) > 0.f;
				NormaisFora += bFora ? 1 : 0;
				const bool bLivre = Valor > KINDA_SMALL_NUMBER;   // vértice preso não precisa de backstop
				// 2026-12-06: backstop SÓ nos vértices com normal para fora. A esfera fica do lado oposto à normal; com a
				// normal para dentro (manto com partes dobradas: ~1/3 das normais) ela empurraria o tecido contra o corpo.
				const bool bComBackstop = bBackstop && bLivre && bFora;
				Lod.PointWeightMaps[IBsR].Values[I] = bComBackstop ? BackstopRaioCm : 0.f;
				Lod.PointWeightMaps[IBsD].Values[I] = bComBackstop ? BackstopDistanciaCm : 0.f;
			}
			Total += Vertices.Num();
		}
		Tecido->ApplyParameterMasks(true);
		Tecido->InvalidateAllCachedData();
	}
	if (Tecidos == 0)
	{
		return TEXT("erro: a malha não tem tecido Tecido_* (rodar CreateClothFromSection antes)");
	}
	Mesh->MarkPackageDirty();
	return FString::Printf(TEXT("tecidos=%d vertices=%d presos=%d transicao=%d soltos=%d ancora=%s(%.1f, %.1f, %.1f) dist_min=%.1fcm raios=%.0f/%.0f max=%.0fcm normais_fora=%d/%d backstop=%s"),
		Tecidos, Total, Presos, Total - Presos - Soltos, Soltos, *Osso.ToString(), Ancora.X, Ancora.Y, Ancora.Z, DistMin, RaioPresoCm,
		RaioSoltoCm, MaxDistanciaCm, NormaisFora, Total,
		bBackstop ? *FString::Printf(TEXT("raio %.0f dist %.1f"), BackstopRaioCm, BackstopDistanciaCm) : TEXT("desligado"));
#else
	return TEXT("só no editor");
#endif
}
