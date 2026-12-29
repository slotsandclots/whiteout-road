#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WREncounterTrigger.generated.h"

class ALevelSequenceActor;
class AWRRoadVehicle;
class UBoxComponent;
class ULevelSequence;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FWREncounterTriggeredSignature, AWRRoadVehicle*, Vehicle, FName, TriggerEncounterId);

/**
 * Place along your snowy spline road in the Unreal Editor to trigger roadside encounters,
 * cabin radio/dialogue moments, Sequencer cutscenes, or the Night 1 camp pullover.
 */
UCLASS(Blueprintable)
class WHITEOUTROAD_API AWREncounterTrigger : public AActor
{
	GENERATED_BODY()

public:
	AWREncounterTrigger();

	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Whiteout|Encounter")
	TObjectPtr<UBoxComponent> TriggerBox;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Encounter")
	FName EncounterId = NAME_None;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Encounter")
	bool bTriggerOnce = true;

	/** If true, brakes and locks the vehicle when triggered (for stops/cutscenes). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Encounter")
	bool bAutoStopVehicle = false;

	/** Optional Level Sequence asset to auto-play when the vehicle enters. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Encounter")
	TObjectPtr<ULevelSequence> SequenceToPlay = nullptr;

	/** Optional placed ALevelSequenceActor (preferred when binding level-placed characters/props). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Encounter")
	TObjectPtr<ALevelSequenceActor> PlacedSequenceActor = nullptr;

	/** Only fires if this story flag is set (leave None to always allow). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Encounter")
	FName RequiredStoryFlag = NAME_None;

	/** Skips firing if this story flag is already set. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Encounter")
	FName BlockedByStoryFlag = NAME_None;

	UPROPERTY(BlueprintReadOnly, Category = "Whiteout|Encounter")
	bool bHasTriggered = false;

	UPROPERTY(BlueprintAssignable, Category = "Whiteout|Events")
	FWREncounterTriggeredSignature OnEncounterEntered;

	/** Override in a Blueprint child to run custom encounter logic (choices, dialogue, storm surge). */
	UFUNCTION(BlueprintImplementableEvent, Category = "Whiteout|Encounter")
	void BP_OnEncounterTriggered(AWRRoadVehicle* Vehicle);

private:
	UFUNCTION()
	void HandleBoxOverlap(
		UPrimitiveComponent* OverlappedComp,
		AActor* OtherActor,
		UPrimitiveComponent* OtherComp,
		int32 OtherBodyIndex,
		bool bFromSweep,
		const FHitResult& SweepResult);
};
