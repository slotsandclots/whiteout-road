#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "WRCrewSubsystem.generated.h"

class UWRGame;
struct FWRData;

/** Subtle behavioral cues that surface as a companion gets cold or loses Hold. */
UENUM(BlueprintType)
enum class EWRSubtleSign : uint8
{
	None UMETA(DisplayName = "None"),
	Shivering UMETA(DisplayName = "Shivering"),
	GoneQuiet UMETA(DisplayName = "Gone Quiet"),
	SoftHumming UMETA(DisplayName = "Soft Humming"),
	NoCold UMETA(DisplayName = "Stopped Feeling Cold"),
	DoorReach UMETA(DisplayName = "Reaching For Door")
};

/** Runtime state of one companion in the vertical slice. */
USTRUCT(BlueprintType)
struct WHITEOUTROAD_API FWRCompanionState
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Crew")
	FName Id = NAME_None;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Crew")
	FText DisplayName;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Crew")
	FName Skill = NAME_None;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Crew")
	FName Flaw = NAME_None;

	/** Seat index in the minivan (0..3), or -1 if not seated in the vehicle. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Crew")
	int32 SeatIndex = -1;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Crew")
	bool bInCar = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Crew")
	bool bAlive = true;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Crew")
	bool bLeftBehind = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Crew", meta = (ClampMin = "0.0", ClampMax = "100.0"))
	float Health = 100.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Crew", meta = (ClampMin = "0.0", ClampMax = "100.0"))
	float Warmth = 80.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Crew", meta = (ClampMin = "0.0", ClampMax = "100.0"))
	float Hunger = 15.f;

	/** Trust toward the driver (-3..+3). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Crew", meta = (ClampMin = "-3", ClampMax = "3"))
	int32 Trust = 0;

	/** Subtle internal stability (0..4). Never shown as a raw number on the HUD. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Crew", meta = (ClampMin = "0", ClampMax = "4"))
	int32 Hold = 4;

	/** True once the player learned what personally anchors this companion. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Crew")
	bool bAnchorKnown = false;

	/** Short prompt describing what brings this companion back if they slip. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Crew")
	FText AnchorPrompt;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Crew")
	TArray<FText> AnchorTellLines;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Crew")
	TArray<FText> AnchorBackLines;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Crew")
	bool bIsShivering = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Crew")
	bool bIsHumming = false;
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE(FWRCrewUpdatedSignature);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FWRSubtleSignSignature, FName, CompanionId, EWRSubtleSign, SignType);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FWRCompanionDialogueSignature, FName, SpeakerId, const FText&, Line);

/**
 * Persistent crew, supplies, story flags, and subtle Hold simulation for Whiteout Road v2.
 * Loads the core 6 companions from Content/Data/companions.json and exposes Blueprint hooks
 * for seated AnimBlueprints, UMG dialogue/choices, and Sequencer scenes.
 */
UCLASS()
class WHITEOUTROAD_API UWRCrewSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	/** Resets the vertical slice run (core 6 companions, starting supplies, flags). */
	UFUNCTION(BlueprintCallable, Category = "Whiteout|Crew")
	void ResetVerticalSliceRun();

	/** Places a companion into a vehicle seat (0..3). Returns false if invalid or seat occupied. */
	UFUNCTION(BlueprintCallable, Category = "Whiteout|Crew")
	bool BoardCompanion(FName InCompanionId, int32 InSeatIndex);

	/** Marks a companion as left behind (e.g., at the bus wreck). */
	UFUNCTION(BlueprintCallable, Category = "Whiteout|Crew")
	bool LeaveCompanionBehind(FName InCompanionId);

	/** Returns all companions (in car, left behind, or dead). */
	UFUNCTION(BlueprintPure, Category = "Whiteout|Crew")
	TArray<FWRCompanionState> GetAllCompanions() const { return Companions; }

	/** Returns only living companions currently riding in the vehicle. */
	UFUNCTION(BlueprintPure, Category = "Whiteout|Crew")
	TArray<FWRCompanionState> GetSeatedCompanions() const;

	/** Finds a companion by id. */
	UFUNCTION(BlueprintPure, Category = "Whiteout|Crew")
	bool GetCompanionState(FName InCompanionId, FWRCompanionState& OutState) const;

	/** Finds the companion currently sitting in SeatIndex (0..3). */
	UFUNCTION(BlueprintPure, Category = "Whiteout|Crew")
	bool GetCompanionBySeat(int32 InSeatIndex, FWRCompanionState& OutState) const;

	/** Adjusts trust (-3..+3) for a companion. */
	UFUNCTION(BlueprintCallable, Category = "Whiteout|Crew")
	void AdjustTrust(FName InCompanionId, int32 InDelta);

	/** Adjusts subtle Hold (0..4) for a companion and emits subtle cues if thresholds are crossed. */
	UFUNCTION(BlueprintCallable, Category = "Whiteout|Crew")
	void AdjustHold(FName InCompanionId, int32 InDelta);

	/** Marks that the player learned this companion's personal anchor. */
	UFUNCTION(BlueprintCallable, Category = "Whiteout|Crew")
	void DiscoverAnchor(FName InCompanionId);

	/** Feeds a companion from shared rations, restoring warmth/hunger and boosting trust slightly. */
	UFUNCTION(BlueprintCallable, Category = "Whiteout|Crew")
	bool FeedCompanion(FName InCompanionId);

	/** Uses one medicine unit to heal a companion. */
	UFUNCTION(BlueprintCallable, Category = "Whiteout|Crew")
	bool TreatCompanion(FName InCompanionId);

	/** Updates crew warmth, shivering, and subtle cues from live vehicle cabin telemetry. */
	UFUNCTION(BlueprintCallable, Category = "Whiteout|Crew")
	void TickCrewFromCabin(float InDeltaSeconds, float InCabinTemperatureC, float InStormIntensity, bool bInIsNight);

	/** Broadcasts a cabin dialogue line (can be hooked to UMG subtitles + voice playback). */
	UFUNCTION(BlueprintCallable, Category = "Whiteout|Crew")
	void EmitDialogueLine(FName InSpeakerId, const FText& InLine);

	UFUNCTION(BlueprintCallable, Category = "Whiteout|Story")
	void SetStoryFlag(FName InFlag, bool bInValue = true);

	UFUNCTION(BlueprintPure, Category = "Whiteout|Story")
	bool HasStoryFlag(FName InFlag) const;

	/** Shared supplies carried in the vehicle. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Supplies")
	int32 FoodRations = 6;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Supplies")
	int32 MedicineUnits = 2;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Supplies")
	int32 ScrapParts = 2;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Supplies")
	int32 Blankets = 2;

	/** Fired whenever crew roster, seats, warmth, trust, or supplies change. */
	UPROPERTY(BlueprintAssignable, Category = "Whiteout|Events")
	FWRCrewUpdatedSignature OnCrewUpdated;

	/** Fired when a companion exhibits a subtle sign (shivering, humming, going quiet, reaching for door). */
	UPROPERTY(BlueprintAssignable, Category = "Whiteout|Events")
	FWRSubtleSignSignature OnSubtleSignTriggered;

	/** Fired when a companion speaks in the cabin or camp. */
	UPROPERTY(BlueprintAssignable, Category = "Whiteout|Events")
	FWRCompanionDialogueSignature OnCompanionDialogue;

	/** Lazily initializes and returns the salvaged deterministic rules engine if full multi-day rules are needed. */
	UWRGame* GetRulesEngine();

private:
	FWRCompanionState* FindMutableCompanion(FName InCompanionId);
	void LoadCoreCompanionsFromJson();
	void PopulateFallbackCompanions();

	UPROPERTY()
	TArray<FWRCompanionState> Companions;

	UPROPERTY()
	TSet<FName> StoryFlags;

	UPROPERTY(Transient)
	TObjectPtr<UWRGame> RulesEngine = nullptr;

	TSharedPtr<const FWRData> LoadedData;
	float SubtleCueCooldown = 0.f;
};
