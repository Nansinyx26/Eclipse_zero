// Eclipse Zero · Configuração do sistema orbital (DA_EZ_OrbitalConfiguration). Um único asset descreve todos os
// corpos celestes do céu: planetas orbitam o "centro orbital" do céu e luas orbitam o planeta-pai. Escala artística:
// km de um espaço celeste local que acompanha a câmera (não são coordenadas do mundo de gameplay). Ver
// Docs/sistemas/DOCUMENTACAO_SISTEMA_ORBITAL.md.

#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "EZOrbitalConfig.generated.h"

class UMaterialInterface;
class UStaticMesh;

UENUM(BlueprintType)
enum class EEZCelestialKind : uint8
{
	Rocky     UMETA(DisplayName = "Rochoso"),
	Ocean     UMETA(DisplayName = "Oceânico"),
	GasGiant  UMETA(DisplayName = "Gasoso"),
	Luminous  UMETA(DisplayName = "Luminoso"),
	Moon      UMETA(DisplayName = "Lua"),
};

/** Um corpo celeste: órbita (elipse de Kepler), corpo (raio, eixo, rotação) e aparência (materiais). */
USTRUCT(BlueprintType)
struct FEZCelestialBodyDef
{
	GENERATED_BODY()

	/** Nome técnico (provisório: o universo ainda não tem nomes oficiais de planetas). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Corpo") FName Id;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Corpo") EEZCelestialKind Kind = EEZCelestialKind::Rocky;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Corpo") bool bEnabled = true;

	/** Vazio = orbita o centro orbital do céu; senão o Id do corpo-pai (luas). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Órbita") FName Parent;
	/** Semieixo maior: km do espaço celeste (planetas) ou raios do pai (luas). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Órbita", meta = (ClampMin = "0")) float SemiMajorAxis = 40.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Órbita", meta = (ClampMin = "0", ClampMax = "0.9")) float Eccentricity = 0.05f;
	/** Inclinação do plano orbital em relação ao horizonte (planetas) ou ao equador do pai (luas). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Órbita") float InclinationDeg = 15.f;
	/** Giro do plano orbital (longitude do nó ascendente). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Órbita") float AscendingNodeDeg = 0.f;
	/** Argumento do periastro (onde a elipse fica mais perto do centro). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Órbita") float PeriapsisDeg = 0.f;
	/** Uma volta completa, em horas de jogo (24 h = 1 dia do relógio do mundo). Negativo = sentido contrário. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Órbita") float OrbitPeriodHours = 72.f;
	/** Anomalia média no instante 0 do céu (posição inicial na órbita). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Órbita") float StartAnomalyDeg = 0.f;

	/** Raio visual em km do espaço celeste. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Corpo", meta = (ClampMin = "0.01")) float RadiusKm = 10.f;
	/** Inclinação axial (o eixo de rotação tomba para a direção do nó ascendente). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Corpo") float AxialTiltDeg = 20.f;
	/** Rotação própria: horas de jogo por volta (negativo = sentido contrário; 0 = não gira). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Corpo") float RotationPeriodHours = 12.f;
	/** Usar a esfera de alta resolução (corpos grandes na tela). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Corpo") bool bHighDetailMesh = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Aparência") TObjectPtr<UMaterialInterface> SurfaceMaterial;
	/** Casca translúcida do halo atmosférico (vazio = sem atmosfera). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Aparência") TObjectPtr<UMaterialInterface> AtmosphereMaterial;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Aparência", meta = (ClampMin = "1")) float AtmosphereScale = 1.06f;
	/** Anéis no plano do equador (vazio = sem anéis). Raios em múltiplos do raio do corpo. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Aparência") TObjectPtr<UMaterialInterface> RingMaterial;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Aparência") float RingInner = 1.4f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Aparência") float RingOuter = 2.4f;
	/** Multiplica o brilho noturno dos materiais deste corpo (parâmetro BrilhoNoturno). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Aparência", meta = (ClampMin = "0")) float NightGlow = 1.f;

	/** Este corpo ilumina a noite (a luz direcional noturna do sistema vem dele; vale o primeiro marcado). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Luz") bool bLightsTheNight = false;
};

UCLASS(BlueprintType)
class ECLIPSEZERO_API UEZOrbitalConfig : public UPrimaryDataAsset
{
	GENERATED_BODY()

public:
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Corpos") TArray<FEZCelestialBodyDef> Bodies;

	/** Centro orbital dos planetas, visto do jogador: azimute (0 = +X do mundo, 90 = +Y), elevação e distância. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Centro orbital") float CenterAzimuthDeg = 140.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Centro orbital") float CenterElevationDeg = 30.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Centro orbital", meta = (ClampMin = "1")) float CenterDistanceKm = 160.f;

	/** Multiplica a passagem do tempo do céu (1 = normal; testes: 50–1000). Comando: ez.celeste.velocidade. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Tempo", meta = (ClampMin = "0")) float TimeScale = 1.f;
	/** Horas de jogo do céu ao começar (somadas à hora do relógio). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Tempo") float StartSkyHours = 0.f;
	/** Atualizações das órbitas por segundo (0 = todo quadro). O céu acompanha a câmera todo quadro. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Tempo", meta = (ClampMin = "0")) float OrbitUpdateHz = 30.f;
	/** Atualizações dos parâmetros de material e da luz noturna por segundo. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Tempo", meta = (ClampMin = "0.5")) float MaterialUpdateHz = 5.f;

	/** Esferas com UV equirretangular (polos no eixo Z) e anel plano com UV radial (U = raio de dentro p/ fora). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Malhas") TObjectPtr<UStaticMesh> SphereMesh;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Malhas") TObjectPtr<UStaticMesh> SphereMeshHigh;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Malhas") TObjectPtr<UStaticMesh> RingMesh;
	/** Raio das esferas e raio externo do anel, em cm, na malha importada. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Malhas") float SphereMeshRadiusCm = 100.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Malhas") float RingMeshOuterRadiusCm = 100.f;

	/** Luz direcional noturna do corpo que ilumina a noite (lux no ápice; cor própria do planeta). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Luz noturna", meta = (ClampMin = "0")) float NightLightIntensity = 0.6f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Luz noturna") FLinearColor NightLightColor = FLinearColor(0.55f, 0.75f, 1.f);
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Luz noturna") bool bNightLightShadows = true;
	/** A luz noturna também espalha na atmosfera (céu noturno mais claro do lado do planeta). Desligado: só ilumina o chão. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Luz noturna") bool bNightLightInAtmosphere = false;
	/** A luz noturna começa a apagar abaixo desta elevação do planeta (graus) e some no horizonte. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Luz noturna") float NightLightFadeElevationDeg = 15.f;

	/** Clima: cobertura de nuvens (0..1) em que os corpos começam a sumir e em que ficam no mínimo. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Clima") float WeatherHideStart = 0.55f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Clima") float WeatherHideFull = 0.95f;
	/** Visibilidade com o céu mais fechado. Os materiais somem por pontilhado (Visibilidade), o brilho, o halo e a luz
	 *  noturna também; as nuvens volumétricas do clima, quando ligadas, já cobrem os corpos antes disso. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Clima", meta = (ClampMin = "0", ClampMax = "1")) float MinVisibility = 0.f;
	/** Segundos para a visibilidade acompanhar o clima (transição suave). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Clima", meta = (ClampMin = "0.1")) float VisibilityBlendSeconds = 8.f;

	/** Teste: nenhum corpo deve descer abaixo desta elevação (graus) ao longo da órbita. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Testes") float MinElevationDeg = 6.f;
};
