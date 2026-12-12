// Eclipse Zero · Morador / NPC (WORLD_ZONES[].npcs e as "personas" do original: js/mundo/povo.js, dialogo.js,
// rotina.js): nome, papel, personalidade, saudações, temas de conversa (pergunta → resposta), rumores, serviços
// (mercador, treinador, missões) e rota de rotina. Conversa com [E]/[F] como no original.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "WorldSystem/EZInteractable.h"
#include "EZNpcCharacter.generated.h"

class UStaticMeshComponent;
class UTextRenderComponent;
class UBlendSpace;
class UAnimSequence;
class UAnimationAsset;
class UAnimInstance;
class UChildActorComponent;
class UAudioComponent;
class USkeletalMeshComponent;

USTRUCT(BlueprintType)
struct ECLIPSEZERO_API FEZDialogueTopic
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) FText Question;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FText Answer;
};

/** Um compromisso da agenda (ROTINA de js/mundo/rotina.js): [início, fim, o que faz e onde]. */
USTRUCT(BlueprintType)
struct ECLIPSEZERO_API FEZRoutineStep
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) float StartHour = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float EndHour = 24.f;
	/** trabalho, patrulha, guarda, sentar, dormir, conversar, cantar, casa, fora. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName Activity;
	/** Onde fica (mundo). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FVector Location = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Yaw = 0.f;
	/** Patrulha: a rota (mundo). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FVector> Route;
	/** Fora de vista (em casa, na carroça fora da muralha, no quarto em cima da taverna). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bAway = false;
	/** Conversa entre moradores (CONVERSAS): o identificador. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName Conversation;
	/** Lugar (zona do original: aurora_bairro, aurora_taverna...). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName Place;
};

/** Uma fala deste morador numa conversa em ciclo (CONVERSAS): mostra quando chega a vez (Index de Count). */
USTRUCT(BlueprintType)
struct ECLIPSEZERO_API FEZConversationLine
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName Conversation;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Index = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 Count = 1;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FText Text;
};

UCLASS()
class ECLIPSEZERO_API AEZNpcCharacter : public ACharacter, public IEZInteractable
{
	GENERATED_BODY()

public:
	AEZNpcCharacter();

	virtual void Tick(float DeltaSeconds) override;
	virtual void Interact_Implementation(APawn* InstigatorPawn) override;
	virtual FText GetInteractPrompt_Implementation() const override;

	/** A conversa começa/termina (o morador para a rotina e olha para o herói). */
	void SetTalking(bool bInTalking, AActor* Partner = nullptr);

	UFUNCTION(BlueprintPure, Category = "EZ|NPC")
	FText PickGreeting() const;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|NPC") TObjectPtr<UStaticMeshComponent> UnriggedVisual;

	/** zona:NOME, como persona.chave do original. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC") FName NpcId;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC") FText NpcName;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC") FText NpcRole;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC", meta = (MultiLine = true)) FText Personality;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC") TArray<FText> Greetings;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC") TArray<FEZDialogueTopic> Topics;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC") TArray<FText> Rumors;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC") bool bMerchant = false;
	/** Região, nível da zona e ordem da região (estoque do mercador e preço da cápsula). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC") FName Region;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC") int32 ZoneLevel = 1;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC") int32 RegionOrder = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC") bool bQuestGiver = false;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC") TArray<FName> Services;
	/** Rota da rotina (mundo). Vazia = fica no lugar. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC") TArray<FVector> Route;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC") float RouteWait = 4.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC") float WalkSpeed = 140.f;

	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "EZ|NPC") bool bTalking = false;

	/** Agenda por hora do relógio do mundo (vazia = só a rota). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Routine") TArray<FEZRoutineStep> Schedule;
	/** As falas deste morador nas conversas com outros moradores. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Routine") TArray<FEZConversationLine> ConversationLines;
	/** O que diz quando acordado à força (RESMUNGOS). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|Routine") TArray<FText> SleepMumbles;
	/** Compromisso atual (índice em Schedule; -1 = nenhum). */
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "EZ|Routine") int32 CurrentStep = -1;
	/** Esqueleto (moradores riggados por Tools/Blender/rig_heroi.py): locomoção do manequim redirecionada e as poses
	 *  "sentado" e "deitado" gravadas no rigging. Sem malha com esqueleto, fica a estátua (UnriggedVisual). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC|Animation") TObjectPtr<UBlendSpace> LocomotionBlendSpace;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC|Animation") TObjectPtr<UAnimSequence> SitAnim;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC|Animation") TObjectPtr<UAnimSequence> LieAnim;
	/** Deitado na cama: o corpo gira para cima (nariz para o alto) e fica com os pés nesta posição (relativa ao ator). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC|Animation") float LyingPitch = 90.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC|Animation") FVector LyingOffset = FVector(95.f, 0.f, -25.f);

	UFUNCTION(BlueprintPure, Category = "EZ|NPC|Animation")
	bool UsesSkeleton() const;

	/** Animação tocando agora (testes). */
	UFUNCTION(BlueprintPure, Category = "EZ|NPC|Animation")
	FString GetCurrentAnimName() const;

	/** Balão de fala (conversas entre moradores). */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|NPC") TObjectPtr<UTextRenderComponent> SpeechText;

	UFUNCTION(BlueprintPure, Category = "EZ|Routine")
	FName GetCurrentActivity() const;

	/** Aplica já o compromisso da hora atual (sem andar até lá). */
	UFUNCTION(BlueprintCallable, Category = "EZ|Routine")
	void SnapToSchedule();

	// ---- MetaHuman, voz e lip sync (Etapa 2 dos NPCs: Docs/sistemas/DOCUMENTACAO_SISTEMA_METAHUMAN_NPCS.md §7) ----
	/** Blueprint montado pelo MetaHuman Creator (Tools/MetaHuman/mh_npc_montar.py). Preenchido: o MetaHuman é o visual
	 *  em jogo e a malha do Meshy / a estátua ficam escondidas (não são apagadas). Vazio: tudo como antes. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC|MetaHuman") TSoftClassPtr<AActor> MetaHumanBlueprint;
	/** O MetaHuman olha para +Y e tem os pés na origem: giro −90 e meia altura da cápsula para baixo. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC|MetaHuman") FTransform MetaHumanTransform = FTransform(FRotator(0.f, -90.f, 0.f), FVector(0.f, 0.f, -92.f));
	/** Locomoção no esqueleto do MetaHuman (as do Meshy são de outro esqueleto). Sem ela o corpo fica na pose do BP. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC|MetaHuman") TObjectPtr<UBlendSpace> MetaHumanLocomotion;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "EZ|NPC|MetaHuman") TObjectPtr<UChildActorComponent> MetaHumanVisual;

	/** Voz dublada do original: SW_<id>_<código> (Tools/Audio/importar_voz_npc.py) e A_<id>_fala_<código> (lip sync,
	 *  Tools/MetaHuman/mh_fala_rosto.py); <id> = nome da pasta da voz; código = VoiceCode(texto). Vazias = sem voz. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC|Voz") FString VoiceFolder;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC|Voz") FString FaceAnimFolder;
	/** AnimBP do rosto enquanto houver voz (ABP_MH_LiveLink: copia o pescoço do corpo e tem o DefaultSlot). Vazio = o do BP. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC|Voz") TSoftClassPtr<UAnimInstance> FaceSpeechAnimClass;
	/** Slot do AnimBP do rosto onde a fala toca. None = toca direto no rosto (Single Node) e volta ao AnimBP no fim. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "EZ|NPC|Voz") FName FaceSpeechSlot = TEXT("DefaultSlot");

	/** Toca a voz dublada desta fala e a animação do rosto (lip sync), se existirem. Falso = sem voz (só o texto). */
	UFUNCTION(BlueprintCallable, Category = "EZ|NPC|Voz") bool SpeakLine(const FText& Line);
	UFUNCTION(BlueprintCallable, Category = "EZ|NPC|Voz") void StopSpeaking();
	UFUNCTION(BlueprintPure, Category = "EZ|NPC|Voz") bool IsSpeaking() const;
	UFUNCTION(BlueprintPure, Category = "EZ|NPC|MetaHuman") AActor* GetMetaHumanActor() const;
	/** Malha que anima: o corpo do MetaHuman ou a malha do Meshy. */
	UFUNCTION(BlueprintPure, Category = "EZ|NPC|MetaHuman") USkeletalMeshComponent* GetAnimMesh() const;
	/** Código da fala: FNV-1a de 32 bits sobre as unidades UTF-16 do texto, 8 dígitos hex (= vozes.js do original). */
	UFUNCTION(BlueprintPure, Category = "EZ|NPC|Voz") static FString VoiceCode(const FString& Text);

protected:
	virtual void BeginPlay() override;

private:
	void TickRoutine(float DeltaSeconds);
	void ApplyStep(int32 Index, bool bSnap);
	void SetAway(bool bAway);
	void UpdateSpeech();
	void UpdateAnimation();
	void Settle();
	void SetupMetaHuman();
	USkeletalMeshComponent* FindMetaHumanPart(FName PartName) const;
	void EndFaceSpeech();

	TWeakObjectPtr<USkeletalMeshComponent> MetaHumanBody;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> VoiceAudio;
	/** Segundos que faltam da animação de fala no rosto; bFaceSingleNode = tocando direto no rosto (sem slot). */
	float FaceSpeechLeft = 0.f;
	bool bFaceSingleNode = false;

	/** Sentado/deitado no lugar do compromisso (parou de andar). */
	bool bSettled = false;

	UPROPERTY(Transient)
	TObjectPtr<UAnimationAsset> CurrentAnim;
	FVector BaseMeshLocation = FVector::ZeroVector;
	FRotator BaseMeshRotation = FRotator::ZeroRotator;

	int32 RouteIndex = 0;
	FVector BaseVisualLocation = FVector::ZeroVector;
	FRotator BaseVisualRotation = FRotator::ZeroRotator;
	float WaitLeft = 0.f;
	TWeakObjectPtr<AActor> TalkPartner;
};
