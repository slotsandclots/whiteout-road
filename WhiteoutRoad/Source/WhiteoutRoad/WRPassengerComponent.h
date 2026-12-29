#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "WRCrewSubsystem.h"
#include "WRPassengerComponent.generated.h"

class AWRRoadVehicle;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FWRPassengerSignSignature, EWRSubtleSign, SignType);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FWRPassengerSeatAssignedSignature, FName, NewCompanionId);

/**
 * Attach to any seated MetaHuman or character Blueprint riding inside AWRRoadVehicle.
 * Exposes smooth, Blueprint-friendly animation drivers (ShiverAlpha, BraceAlpha, LeanX/Y,
 * LookAtDriverAlpha, HoldNormalized, bIsTalking, bIsHumming) so your AnimBlueprint can blend
 * real mocap clips without writing procedural bone math in C++.
 */
UCLASS(ClassGroup = (Whiteout), meta = (BlueprintSpawnableComponent))
class WHITEOUTROAD_API UWRPassengerComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UWRPassengerComponent();

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** Which seat in the minivan this passenger actor represents (0..3). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Passenger", meta = (ClampMin = "0", ClampMax = "3"))
	int32 SeatIndex = 0;

	/** Optional explicit reference; if unset, walks parent actors to find AWRRoadVehicle. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Passenger")
	TObjectPtr<AWRRoadVehicle> VehicleOverride = nullptr;

	// ----- AnimBlueprint Drivers (read inside AnimBP EventGraph / Thread-Safe Update) -----

	UPROPERTY(BlueprintReadOnly, Category = "Whiteout|Anim")
	bool bIsOccupied = false;

	UPROPERTY(BlueprintReadOnly, Category = "Whiteout|Anim")
	FName CompanionId = NAME_None;

	UPROPERTY(BlueprintReadOnly, Category = "Whiteout|Anim")
	FText DisplayName;

	/** 0..1 additive shiver blend when cabin is cold (drops to 0 if Hold <= 1). */
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout|Anim")
	float ShiverAlpha = 0.f;

	/** 0..1 brace/flinch blend triggered by hard braking or vehicle impacts. */
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout|Anim")
	float BraceAlpha = 0.f;

	/** -1..+1 forward/back inertial lean driven by vehicle acceleration/braking. */
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout|Anim")
	float LeanForward = 0.f;

	/** -1..+1 left/right inertial lean driven by vehicle cornering. */
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout|Anim")
	float LeanSide = 0.f;

	/** 0..1 head-turn/AimOffset weight toward the driver (e.g., while talking). */
	UPROPERTY(BlueprintReadWrite, Category = "Whiteout|Anim")
	float LookAtDriverAlpha = 0.f;

	/** 0..1 subtle stability (1 = grounded, 0 = slipping). Drive posture stillness / vacant gaze. */
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout|Anim")
	float HoldNormalized = 1.f;

	UPROPERTY(BlueprintReadWrite, Category = "Whiteout|Anim")
	bool bIsTalking = false;

	UPROPERTY(BlueprintReadOnly, Category = "Whiteout|Anim")
	bool bIsHumming = false;

	UPROPERTY(BlueprintReadOnly, Category = "Whiteout|Anim")
	bool bIsCold = false;

	UFUNCTION(BlueprintCallable, Category = "Whiteout|Passenger")
	void TriggerBrace(float InStrength = 1.f);

	UPROPERTY(BlueprintAssignable, Category = "Whiteout|Events")
	FWRPassengerSignSignature OnSubtleSign;

	UPROPERTY(BlueprintAssignable, Category = "Whiteout|Events")
	FWRPassengerSeatAssignedSignature OnSeatAssigned;

private:
	UFUNCTION()
	void HandleCrewUpdated();

	UFUNCTION()
	void HandleSubtleSign(FName InCompanionId, EWRSubtleSign InSignType);

	UFUNCTION()
	void HandleHardBrake(float InDecelG);

	UFUNCTION()
	void HandleImpact(float InImpactSpeedKmh, float InDamageTaken);

	AWRRoadVehicle* ResolveVehicle();
	void RefreshSeatState();

	TWeakObjectPtr<AWRRoadVehicle> CachedVehicle;
	TWeakObjectPtr<UWRCrewSubsystem> CachedCrew;
};
