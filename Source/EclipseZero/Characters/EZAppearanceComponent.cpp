#include "Characters/EZAppearanceComponent.h"

#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Rendering/SkeletalMeshLODRenderData.h"
#include "Rendering/SkeletalMeshRenderData.h"

const FName UEZAppearanceComponent::FormFields[7] = {
	TEXT("rLargura"), TEXT("rMandibula"), TEXT("rQueixo"), TEXT("rNariz"), TEXT("rBoca"), TEXT("rOlhos"), TEXT("rSobrancelha") };

namespace
{
	// js/criacao/modelo.js e montagem.js do original
	const float Alturas[5] = { 0.92f, 0.96f, 1.f, 1.04f, 1.08f };
	const float Portes[3] = { 0.94f, 1.f, 1.07f };
	const float Densidades[5] = { 0.42f, 0.68f, 1.f, 1.4f, 1.8f };
	const float Grisalhos[5] = { 0.f, 0.07f, 0.16f, 0.32f, 0.6f };
	const FVector Tons[5] = { FVector(0.86, 0.95, 1.14), FVector(0.93, 0.98, 1.07), FVector(1, 1, 1), FVector(1.07, 1, 0.9), FVector(1.14, 1, 0.8) };
	const FName SlotNames[] = { TEXT("rosto"), TEXT("cabelo"), TEXT("barba"), TEXT("bigode"), TEXT("capuz"), TEXT("peitoral"),
		TEXT("luvas"), TEXT("calcas"), TEXT("botas"), TEXT("capa") };
}

int32 UEZAppearanceComponent::Field(FName Key, int32 Fallback) const
{
	const int32* V = Profile.Appearance.Find(Key);
	return V ? *V : Fallback;
}

FLinearColor UEZAppearanceComponent::FieldColor(FName Key, int32 Index) const
{
	const UEZCreatorData* Data = UEZCreatorData::Get();
	const FEZCreatorField* F = Data ? Data->FindField(Key) : nullptr;
	return F && F->Colors.IsValidIndex(Index) ? F->Colors[Index] : FLinearColor::White;
}

USkeletalMesh* UEZAppearanceComponent::LoadPiece(FName Piece) const
{
	const UEZCreatorData* Data = UEZCreatorData::Get();
	if (!Data || Piece.IsNone())
	{
		return nullptr;
	}
	const FString P = Piece.ToString();
	return LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("%s/%s/%s.%s"), *Data->PiecesRoot, *BodyId.ToString(), *P, *P));
}

USkeletalMeshComponent* UEZAppearanceComponent::SlotFor(FName Slot, USkeletalMeshComponent* Leader)
{
	if (TObjectPtr<USkeletalMeshComponent>* Found = Slots.Find(Slot))
	{
		if (*Found)
		{
			return *Found;
		}
	}
	USkeletalMeshComponent* C = NewObject<USkeletalMeshComponent>(GetOwner(), *FString::Printf(TEXT("Peca_%s"), *Slot.ToString()));
	C->SetupAttachment(Leader);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetCanEverAffectNavigation(false);
	C->RegisterComponent();
	C->SetLeaderPoseComponent(Leader);
	Slots.Add(Slot, C);
	return C;
}

UMaterialInstanceDynamic* UEZAppearanceComponent::Tint(USkeletalMeshComponent* Comp, FName Piece)
{
	const UEZCreatorData* Data = UEZCreatorData::Get();
	UMaterialInterface* Base = Data ? LoadObject<UMaterialInterface>(nullptr,
		*FString::Printf(TEXT("%s/MI_%s.MI_%s"), *Data->MaterialsRoot, *Piece.ToString(), *Piece.ToString())) : nullptr;
	if (!Base)
	{
		Base = Comp->GetMaterial(0);
	}
	if (!Base)
	{
		return nullptr;
	}
	UMaterialInstanceDynamic* MID = UMaterialInstanceDynamic::Create(Base, Comp);
	for (int32 I = 0; I < Comp->GetNumMaterials(); ++I)
	{
		Comp->SetMaterial(I, MID);
	}
	return MID;
}

void UEZAppearanceComponent::SetPiece(FName Slot, FName Piece, USkeletalMeshComponent* Leader)
{
	USkeletalMesh* Mesh = LoadPiece(Piece);
	if (!Mesh)
	{
		if (TObjectPtr<USkeletalMeshComponent>* Found = Slots.Find(Slot))
		{
			if (*Found)
			{
				(*Found)->SetSkeletalMeshAsset(nullptr);
				(*Found)->SetVisibility(false);
			}
		}
		SlotPieces.Remove(Slot);
		return;
	}
	USkeletalMeshComponent* C = SlotFor(Slot, Leader);
	if (C->GetSkeletalMeshAsset() != Mesh)
	{
		C->SetSkeletalMeshAsset(Mesh);
		C->SetLeaderPoseComponent(Leader, true);
		// limites do corpo (seguem a animação); sem isso ficam na pose de referência e o Nanite corta a peça de perto.
		// Peça com tecido simulado mantém os próprios limites (ver AEZHeroCharacter::SetupArmorPieces).
		C->bUseBoundsFromLeaderPoseComponent = !Mesh->HasActiveClothingAssets();
		C->SetBoundsScale(C->bUseBoundsFromLeaderPoseComponent ? 1.15f : 1.f);
	}
	C->SetVisibility(true);
	SlotPieces.Add(Slot, Piece);
}

void UEZAppearanceComponent::HideBodyRegions(USkeletalMeshComponent* Leader, const TSet<FString>& Regions)
{
	const USkeletalMesh* Mesh = Leader->GetSkeletalMeshAsset();
	const FSkeletalMeshRenderData* RD = Mesh ? Mesh->GetResourceForRendering() : nullptr;
	if (!RD || RD->LODRenderData.Num() == 0)
	{
		return;
	}
	const TArray<FSkeletalMaterial>& Mats = Mesh->GetMaterials();
	for (int32 LOD = 0; LOD < RD->LODRenderData.Num(); ++LOD)
	{
		const TArray<FSkelMeshRenderSection>& Sections = RD->LODRenderData[LOD].RenderSections;
		for (int32 S = 0; S < Sections.Num(); ++S)
		{
			const int32 MatIndex = Sections[S].MaterialIndex;
			const FString Slot = Mats.IsValidIndex(MatIndex) ? Mats[MatIndex].MaterialSlotName.ToString() : FString();
			bool bHide = false;
			for (const FString& R : Regions)
			{
				bHide |= Slot.EndsWith(TEXT("_") + R);
			}
			Leader->ShowMaterialSection(MatIndex, S, !bHide, LOD);
		}
	}
}

void UEZAppearanceComponent::Apply(const FEZCharacterProfile& InProfile, USkeletalMeshComponent* Leader, bool bWearStarter)
{
	const UEZCreatorData* Data = UEZCreatorData::Get();
	if (!Data || !Leader || Data->Bodies.Num() == 0)
	{
		return;
	}
	Profile = InProfile;
	// campos que faltam ficam com o padrão da classe
	for (const TPair<FName, int32>& P : Data->DefaultAppearance(Profile.ClassId))
	{
		if (!Profile.Appearance.Contains(P.Key))
		{
			Profile.Appearance.Add(P.Key, P.Value);
		}
	}

	// Corpo
	BodyIndex = FMath::Clamp(Field(TEXT("corpoG")), 0, Data->Bodies.Num() - 1);
	const FEZBodyAssets& Body = Data->Bodies[BodyIndex];
	BodyId = Body.Id;
	if (USkeletalMesh* BodyMesh = Body.Mesh.LoadSynchronous())
	{
		if (Leader->GetSkeletalMeshAsset() != BodyMesh)
		{
			Leader->SetSkeletalMeshAsset(BodyMesh);
		}
	}
	const float Alt = Alturas[FMath::Clamp(Field(TEXT("altura"), 2), 0, 4)];
	const float Larg = Portes[FMath::Clamp(Field(TEXT("porte"), 1), 0, 2)];
	Leader->SetRelativeScale3D(FVector(Alt * Larg, Alt * Larg, Alt));

	// Cores (bytes da paleta do original / 255: a tintura trabalha nesse espaço)
	const FLinearColor Pele = FieldColor(TEXT("pele"), Field(TEXT("pele"), 2));
	const FLinearColor Cabelo = FieldColor(TEXT("corCabelo"), Field(TEXT("corCabelo"), 1));
	const int32 CorBarba = Field(TEXT("corBarba"));
	FLinearColor Barba = CorBarba > 0 ? FieldColor(TEXT("corCabelo"), CorBarba - 1) : Cabelo;
	const FVector Tom = Tons[FMath::Clamp(Field(TEXT("barbaTom"), 2), 0, 4)];
	Barba = FLinearColor(FMath::Min(1.f, Barba.R * Tom.X), FMath::Min(1.f, Barba.G * Tom.Y), FMath::Min(1.f, Barba.B * Tom.Z));
	const FLinearColor Olhos = FieldColor(TEXT("olhos"), Field(TEXT("olhos")));

	if (UMaterialInstanceDynamic* M = Tint(Leader, BodyId))
	{
		M->SetVectorParameterValue(TEXT("Alvo"), Pele);
	}

	// Rosto, cabelo, barba, bigode
	auto Pick = [](const TArray<FName>& L, int32 I) { return L.IsValidIndex(I) ? L[I] : NAME_None; };
	SetPiece(TEXT("rosto"), Pick(Data->Faces, Field(TEXT("rostoG"))), Leader);
	SetPiece(TEXT("cabelo"), Pick(Data->Hairs, Field(TEXT("cabeloG"), 1)), Leader);
	SetPiece(TEXT("barba"), Pick(Data->Beards, Field(TEXT("barbaG"))), Leader);
	SetPiece(TEXT("bigode"), Pick(Data->Mustaches, Field(TEXT("bigodeG"))), Leader);

	// Conjunto do Iniciado
	TSet<FString> Hidden;
	TArray<FName> Wear;
	if (bWearStarter)
	{
		const FEZCreatorClass* Class = Data->FindClass(Profile.ClassId);
		Wear.Add(!Profile.StarterChest.IsNone() ? Profile.StarterChest : (Class ? Class->StarterChest : FName(TEXT("ini_peitoral"))));
		for (const FName& P : Data->StarterSet)
		{
			if (!(Profile.bHideHood && P == TEXT("ini_capuz")))
			{
				Wear.Add(P);
			}
		}
	}
	const TMap<FName, FName> SlotOf = { { TEXT("ini_capuz"), TEXT("capuz") }, { TEXT("ini_peitoral"), TEXT("peitoral") },
		{ TEXT("ini_armadura"), TEXT("peitoral") }, { TEXT("ini_luvas"), TEXT("luvas") }, { TEXT("ini_calca"), TEXT("calcas") },
		{ TEXT("ini_botas"), TEXT("botas") }, { TEXT("ini_capa"), TEXT("capa") } };
	TSet<FName> Worn;
	for (const FName& P : Wear)
	{
		if (const FName* S = SlotOf.Find(P))
		{
			SetPiece(*S, P, Leader);
			Worn.Add(*S);
			if (const FString* H = Data->Hides.Find(P))
			{
				TArray<FString> Parts;
				H->ParseIntoArray(Parts, TEXT(","));
				Hidden.Append(Parts);
			}
		}
	}
	for (const FName& S : { FName(TEXT("capuz")), FName(TEXT("peitoral")), FName(TEXT("luvas")), FName(TEXT("calcas")), FName(TEXT("botas")), FName(TEXT("capa")) })
	{
		if (!Worn.Contains(S))
		{
			SetPiece(S, NAME_None, Leader);
		}
	}
	HideBodyRegions(Leader, Hidden);
	// cabelo dentro do capuz some (não atravessa)
	if (Worn.Contains(TEXT("capuz")))
	{
		if (TObjectPtr<USkeletalMeshComponent>* C = Slots.Find(TEXT("cabelo")))
		{
			if (*C)
			{
				(*C)->SetVisibility(false);
			}
		}
	}

	// Tintas e formato do rosto nas peças
	for (const TPair<FName, FName>& SP : SlotPieces)
	{
		USkeletalMeshComponent* C = Slots.FindRef(SP.Key);
		UMaterialInstanceDynamic* M = C ? Tint(C, SP.Value) : nullptr;
		if (!M)
		{
			continue;
		}
		if (SP.Key == TEXT("rosto"))
		{
			M->SetVectorParameterValue(TEXT("Alvo"), Pele);
			M->SetVectorParameterValue(TEXT("IrisAlvo"), Olhos);
		}
		else if (SP.Key == TEXT("cabelo"))
		{
			M->SetVectorParameterValue(TEXT("Alvo"), Cabelo);
		}
		else if (SP.Key == TEXT("barba") || SP.Key == TEXT("bigode"))
		{
			M->SetVectorParameterValue(TEXT("Alvo"), Barba);
			M->SetVectorParameterValue(TEXT("Pele"), Pele);
			M->SetScalarParameterValue(TEXT("Dens"), Densidades[FMath::Clamp(Field(TEXT("barbaDens"), 2), 0, 4)]);
			M->SetScalarParameterValue(TEXT("Gris"), Grisalhos[FMath::Clamp(Field(TEXT("barbaGris"), 0), 0, 4)]);
		}
		if (SP.Key == TEXT("rosto") || SP.Key == TEXT("barba") || SP.Key == TEXT("bigode"))
		{
			for (const FName& F : FormFields)
			{
				const float V = float(FMath::Clamp(Field(F, 2), 0, 4) - 2);   // −2…+2 (0 = como veio)
				C->SetMorphTarget(*(F.ToString() + TEXT("_mais")), FMath::Max(0.f, V) / 2.f);
				C->SetMorphTarget(*(F.ToString() + TEXT("_menos")), FMath::Max(0.f, -V) / 2.f);
			}
		}
	}
}

TArray<FString> UEZAppearanceComponent::DescribePieces() const
{
	TArray<FString> Out;
	Out.Add(TEXT("corpo:") + BodyId.ToString());
	for (const TPair<FName, FName>& SP : SlotPieces)
	{
		const USkeletalMeshComponent* C = Slots.FindRef(SP.Key);
		Out.Add(FString::Printf(TEXT("%s:%s%s"), *SP.Key.ToString(), *SP.Value.ToString(), C && !C->IsVisible() ? TEXT("(oculto)") : TEXT("")));
	}
	return Out;
}

float UEZAppearanceComponent::GetMorphWeight(FName Slot, FName Morph) const
{
	const USkeletalMeshComponent* C = Slots.FindRef(Slot);
	return C ? C->GetMorphTarget(Morph) : 0.f;
}
