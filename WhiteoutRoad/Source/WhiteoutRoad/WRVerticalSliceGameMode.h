#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "WRVerticalSliceGameMode.generated.h"

class AWRCinematicDirector;

/** High-level flow phases for the 15-minute vertical slice. */
UENUM(BlueprintType)
enum class EWRSlicePhase : uint8
{
	CrashIntro UMETA(DisplayName = "1. Crash Intro"),
	BoardingChoice UMETA(DisplayName = "2. Who Gets A Seat"),
	DrivingLeg UMETA(DisplayName = "3. Winter Drive"),
	RoadsideEncounter UMETA(DisplayName = "4. Roadside Encounter"),
	NightCamp UMETA(DisplayName = "5. Night 1 Camp"),
	SliceComplete UMETA(DisplayName = "6. Slice Complete")
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FWRSlicePhaseChangedSignature, EWRSlicePhase, NewPhase);

/**
 * Default GameMode for Whiteout Road v2 vertical slice.
 * Enforces a safe default frame cap (60 FPS), manages high-level vertical slice phase transitions,
 * and provides a level-wide AWRCinematicDirector for Blueprints and encounter triggers.
 */
UCLASS(Blueprintable)
class WHITEOUTROAD_API AWRVerticalSliceGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	AWRVerticalSliceGameMode();

	virtual void BeginPlay() override;

	/** Default frame rate cap applied on BeginPlay (0 = uncapped). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Settings", meta = (ClampMin = "0", ClampMax = "240"))
	int32 DefaultMaxFPS = 60;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Whiteout|Flow")
	EWRSlicePhase CurrentPhase = EWRSlicePhase::CrashIntro;

	UFUNCTION(BlueprintCallable, Category = "Whiteout|Flow")
	void SetSlicePhase(EWRSlicePhase InNewPhase);

	/** Finds or spawns the AWRCinematicDirector for the current level. */
	UFUNCTION(BlueprintCallable, Category = "Whiteout|Cinematics")
	AWRCinematicDirector* GetCinematicDirector();

	UPROPERTY(BlueprintAssignable, Category = "Whiteout|Events")
	FWRSlicePhaseChangedSignature OnSlicePhaseChanged;

	/** Override in BP_VerticalSliceGameMode to open UMG menus, trigger Sequencer shots, or swap music. */
	UFUNCTION(BlueprintImplementableEvent, Category = "Whiteout|Flow")
	void BP_OnSlicePhaseChanged(EWRSlicePhase NewPhase);

private:
	UPROPERTY(Transient)
	TObjectPtr<AWRCinematicDirector> CinematicDirector = nullptr;
};
