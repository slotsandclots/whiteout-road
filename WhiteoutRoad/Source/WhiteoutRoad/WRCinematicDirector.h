#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WRCinematicDirector.generated.h"

class ALevelSequenceActor;
class AWRRoadVehicle;
class ULevelSequence;
class ULevelSequencePlayer;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FWRCinematicEventSignature, FName, SequenceTag);

/**
 * Clean Unreal Sequencer bridge for Whiteout Road v2.
 * Plays handcrafted Level Sequences (real mocap + Cine Cameras + MetaHuman facial animation),
 * optionally locks AWRRoadVehicle driving input during playback, and notifies Blueprints/UMG
 * when the sequence finishes or is skipped.
 */
UCLASS(Blueprintable)
class WHITEOUTROAD_API AWRCinematicDirector : public AActor
{
	GENERATED_BODY()

public:
	AWRCinematicDirector();

	/** Plays a Level Sequence asset and optionally locks vehicle controls until completion. */
	UFUNCTION(BlueprintCallable, Category = "Whiteout|Cinematics")
	bool PlayLevelSequence(ULevelSequence* InSequenceAsset, FName InSequenceTag, bool bInLockVehicleInput = true);

	/** Plays an existing ALevelSequenceActor placed in the level (preserves level actor bindings). */
	UFUNCTION(BlueprintCallable, Category = "Whiteout|Cinematics")
	bool PlayPlacedSequenceActor(ALevelSequenceActor* InSequenceActor, FName InSequenceTag, bool bInLockVehicleInput = true);

	/** Stops/skips the active sequence immediately and restores driving input. */
	UFUNCTION(BlueprintCallable, Category = "Whiteout|Cinematics")
	void StopActiveSequence();

	UFUNCTION(BlueprintPure, Category = "Whiteout|Cinematics")
	bool IsPlayingSequence() const;

	UPROPERTY(BlueprintAssignable, Category = "Whiteout|Events")
	FWRCinematicEventSignature OnCinematicStarted;

	UPROPERTY(BlueprintAssignable, Category = "Whiteout|Events")
	FWRCinematicEventSignature OnCinematicFinished;

private:
	UFUNCTION()
	void HandleSequenceFinished();

	void SetVehicleInputLocked(bool bInLocked);

	UPROPERTY(Transient)
	TObjectPtr<ULevelSequencePlayer> ActivePlayer = nullptr;

	UPROPERTY(Transient)
	TObjectPtr<ALevelSequenceActor> SpawnedSequenceActor = nullptr;

	FName ActiveSequenceTag = NAME_None;
	bool bLockedVehicleForActive = false;
};
