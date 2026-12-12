#include "Inventory/EZRelics.h"

namespace EZRelics
{
	const TArray<FBase>& Bases()
	{
		static const TArray<FBase> T = {
			{ TEXT("nucleo"), TEXT("Núcleo de Fúria"), TEXT("dano") }, { TEXT("placa"), TEXT("Placa Reforçada"), TEXT("vida") },
			{ TEXT("bateria"), TEXT("Bateria Fantasma"), TEXT("energia") }, { TEXT("lente"), TEXT("Lente de Precisão"), TEXT("critico") },
			{ TEXT("servo"), TEXT("Servo Ágil"), TEXT("veloc") }, { TEXT("escudo"), TEXT("Escudo de Fase"), TEXT("defesa") },
			{ TEXT("chip"), TEXT("Chip de Sobrecarga"), TEXT("recarga") },
		};
		return T;
	}

	const TArray<FRarity>& Rarities()
	{
		static const TArray<FRarity> T = {
			{ TEXT("Comum"), 1.f, 62.f, 1.f }, { TEXT("Incomum"), 1.5f, 25.f, 2.f }, { TEXT("Rara"), 2.2f, 9.5f, 4.5f },
			{ TEXT("Épica"), 3.f, 3.f, 9.f }, { TEXT("Lendária"), 4.f, 0.5f, 20.f }, { TEXT("Mítica"), 5.2f, 0.06f, 40.f },
		};
		return T;
	}

	const TArray<FAttr>& Attrs()
	{
		// Ordem de Object.keys(WORLD_ATRIB) do original (importa para o sorteio dos atributos extras)
		static const TArray<FAttr> T = {
			{ TEXT("dano"), TEXT("Dano"), 0.03f, true }, { TEXT("vida"), TEXT("Vida"), 8.f, false },
			{ TEXT("energia"), TEXT("Energia"), 6.f, false }, { TEXT("critico"), TEXT("Crítico"), 0.015f, true },
			{ TEXT("veloc"), TEXT("Velocidade"), 0.015f, true }, { TEXT("defesa"), TEXT("Defesa"), 0.012f, true },
			{ TEXT("recarga"), TEXT("Recarga"), 0.012f, true },
		};
		return T;
	}

	FString RegionSuffix(FName Region)
	{
		static const TMap<FName, FString> T = {
			{ TEXT("carmesin"), TEXT("Carmesim") }, { TEXT("velmora"), TEXT("de Velmora") }, { TEXT("lagoa"), TEXT("do Abismo") },
			{ TEXT("nexus"), TEXT("de Nexus") }, { TEXT("seraph"), TEXT("de Seraph") }, { TEXT("asterion"), TEXT("de Asterion") },
			{ TEXT("obsidiano"), TEXT("de Obsidiana") },
		};
		const FString* S = T.Find(Region);
		return S ? *S : FString();
	}

	double FMulberry32::Next()
	{
		// function mulberry32(seed) de js/utils.js, com aritmética de 32 bits
		Seed += 0x6D2B79F5u;
		uint32 Tm = (Seed ^ (Seed >> 15)) * (1u | Seed);
		Tm = (Tm + ((Tm ^ (Tm >> 7)) * (61u | Tm))) ^ Tm;
		return static_cast<double>(Tm ^ (Tm >> 14)) / 4294967296.0;
	}

	int32 RollRarity(int32 Min, float Luck, FMulberry32& Rng)
	{
		const TArray<FRarity>& R = Rarities();
		TArray<double> W;
		double Total = 0.0;
		for (int32 I = 0; I < R.Num(); ++I)
		{
			const double V = I < Min ? 0.0 : R[I].Weight * FMath::Pow(1.0 + Luck, static_cast<double>(I));
			W.Add(V);
			Total += V;
		}
		double X = Rng.Next() * Total;
		for (int32 I = 0; I < W.Num(); ++I)
		{
			X -= W[I];
			if (X <= 0.0) return I;
		}
		return R.Num() - 1;
	}

	FEZRelic Generate(int32 Level, FName Region, int32 MinRarity, float Luck, FMulberry32& Rng)
	{
		const FBase& B = Bases()[FMath::FloorToInt(Rng.Next() * Bases().Num())];
		FEZRelic Out;
		Out.Base = B.Id;
		Out.Rarity = RollRarity(MinRarity, Luck, Rng);
		Out.Level = Level;
		Out.Region = Region;
		const float K = Rarities()[Out.Rarity].K;
		auto Scale = [&](const FAttr& A, float F) { return A.Base * K * (1.f + Level * 0.03f) * F * static_cast<float>(0.9 + Rng.Next() * 0.2); };
		TArray<const FAttr*> Others;
		for (const FAttr& A : Attrs())
		{
			if (FCString::Strcmp(A.Id, B.Main) == 0) Out.Stats.Add(A.Id, Scale(A, 1.f));
			else Others.Add(&A);
		}
		for (int32 N = Out.Rarity >= 5 ? 3 : Out.Rarity >= 4 ? 2 : Out.Rarity >= 2 ? 1 : 0; N > 0; --N)
		{
			const int32 Pick = FMath::FloorToInt(Rng.Next() * Others.Num());
			const FAttr* A = Others[Pick];
			Others.RemoveAt(Pick);
			Out.Stats.Add(A->Id, Scale(*A, 0.5f));
		}
		return Out;
	}

	int32 Value(const FEZRelic& Relic)
	{
		return FMath::RoundToInt((12.f + Relic.Level * 3.f) * Rarities()[Relic.Rarity].Price * (1.f + Relic.Upgrade * 0.25f));
	}

	int32 SellValue(const FEZRelic& Relic) { return FMath::Max(1, FMath::RoundToInt(Value(Relic) * 0.4f)); }
	int32 RequiredLevel(const FEZRelic& Relic) { return FMath::Max(1, Relic.Level - 4); }

	FText DisplayName(const FEZRelic& Relic)
	{
		FString Name;
		for (const FBase& B : Bases()) if (Relic.Base == B.Id) Name = B.Name;
		const FString Suffix = RegionSuffix(Relic.Region);
		FString Full = Suffix.IsEmpty() ? Name : Name + TEXT(" ") + Suffix;
		if (Relic.Upgrade > 0) Full += FString::Printf(TEXT(" +%d"), Relic.Upgrade);
		return FText::FromString(FString::Printf(TEXT("%s (%s, nv %d)"), *Full, Rarities()[Relic.Rarity].Name, Relic.Level));
	}

	FText StatsText(const FEZRelic& Relic)
	{
		TArray<FString> Parts;
		const float Mult = 1.f + Relic.Upgrade * 0.1f;
		for (const FAttr& A : Attrs())
		{
			if (const float* V = Relic.Stats.Find(A.Id))
			{
				Parts.Add(A.bPct ? FString::Printf(TEXT("+%.1f%% %s"), *V * Mult * 100.f, A.Name) : FString::Printf(TEXT("+%d %s"), FMath::RoundToInt(*V * Mult), A.Name));
			}
		}
		return FText::FromString(FString::Join(Parts, TEXT("  ")));
	}

	TArray<FEZRelic> MerchantStock(FName Region, int32 Day, int32 HubLevel)
	{
		// estoque() do original: h = dia × 9973; h = (h × 31 + código do caractere) >>> 0 para cada letra da região
		uint32 H = static_cast<uint32>(Day) * 9973u;
		for (const TCHAR C : Region.ToString())
		{
			H = H * 31u + static_cast<uint32>(C);
		}
		FMulberry32 Rng(H);
		TArray<FEZRelic> Out;
		for (int32 I = 0; I < 4; ++I)
		{
			Out.Add(Generate(HubLevel + 1 + I, Region, I == 3 ? 2 : 0, 0.3f, Rng));
		}
		return Out;
	}
}
