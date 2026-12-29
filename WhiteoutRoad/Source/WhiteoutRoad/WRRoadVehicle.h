#pragma once

#include "CoreMinimal.h"
#include "WheeledVehiclePawn.h"
#include "InputActionValue.h"
#include "WRRoadVehicle.generated.h"

class UCameraComponent;
class USpringArmComponent;
class USpotLightComponent;
class UPointLightComponent;
class UInputMappingContext;
class UInputAction;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FWRVehicleBrakeSignature, float, DecelG);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FWRVehicleImpactSignature, float, ImpactSpeedKmh, float, DamageTaken);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FWRWiperSweepSignature, bool, bGoingRight);
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FWRVehicleFuelEmptySignature);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FWRCabinSystemToggledSignature, FName, SystemName, bool, bEnabled);

/**
 * Hero vehicle base class for Whiteout Road v2 (Pacific Drive meets Until Dawn).
 * Inherits UE5 Chaos Vehicles (AWheeledVehiclePawn) and adds winter cabin survival:
 * fuel burn, cabin temperature, windshield snow/frost obscuration, wipers, defroster,
 * headlights, radio, G-force telemetry for passenger AnimBPs, and Enhanced Input hooks.
 *
 * Create a Blueprint child (e.g. BP_Minivan) in the Unreal Editor to assign your vehicle
 * skeletal mesh, Chaos Wheel Blueprints, Enhanced Input actions, dashboard gauges, and audio.
 */
UCLASS(Blueprintable)
class WHITEOUTROAD_API AWRRoadVehicle : public AWheeledVehiclePawn
{
	GENERATED_BODY()

public:
	AWRRoadVehicle();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;
	virtual void NotifyHit(
		UPrimitiveComponent* MyComp,
		AActor* Other,
		UPrimitiveComponent* OtherComp,
		bool bSelfMoved,
		FVector HitLocation,
		FVector HitNormal,
		FVector NormalImpulse,
		const FHitResult& Hit) override;

	// ----- Components (editable in Blueprint child) -----

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Whiteout|Camera")
	TObjectPtr<UCameraComponent> DriverCamera;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Whiteout|Camera")
	TObjectPtr<USpringArmComponent> ChaseCameraArm;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Whiteout|Camera")
	TObjectPtr<UCameraComponent> ChaseCamera;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Whiteout|Lights")
	TObjectPtr<USpotLightComponent> HeadlightLeft;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Whiteout|Lights")
	TObjectPtr<USpotLightComponent> HeadlightRight;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Whiteout|Lights")
	TObjectPtr<UPointLightComponent> CabinDomeLight;

	// ----- Enhanced Input Assets (assign in BP_Minivan) -----

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Whiteout|Input")
	TObjectPtr<UInputMappingContext> DrivingMappingContext;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Whiteout|Input")
	TObjectPtr<UInputAction> ThrottleAction;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Whiteout|Input")
	TObjectPtr<UInputAction> BrakeAction;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Whiteout|Input")
	TObjectPtr<UInputAction> SteerAction;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Whiteout|Input")
	TObjectPtr<UInputAction> HandbrakeAction;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Whiteout|Input")
	TObjectPtr<UInputAction> LookAction;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Whiteout|Input")
	TObjectPtr<UInputAction> HeadlightsAction;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Whiteout|Input")
	TObjectPtr<UInputAction> WipersAction;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Whiteout|Input")
	TObjectPtr<UInputAction> HeaterAction;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Whiteout|Input")
	TObjectPtr<UInputAction> DefrosterAction;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Whiteout|Input")
	TObjectPtr<UInputAction> RadioAction;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Whiteout|Input")
	TObjectPtr<UInputAction> ToggleCameraAction;

	// ----- Winter & Cabin Survival State -----

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Cabin", meta = (ClampMin = "0.0"))
	float Fuel = 75.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Cabin", meta = (ClampMin = "1.0"))
	float MaxFuel = 100.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Cabin", meta = (ClampMin = "0.0", ClampMax = "100.0"))
	float EngineHealth = 100.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Cabin")
	float OutsideTemperatureC = -18.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Cabin")
	float CabinTemperatureC = 10.f;

	/** Interior glass frost (0 = clear, 1 = iced over). Cleared by Defroster. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Cabin", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float WindshieldFrost = 0.15f;

	/** Exterior snow buildup (0 = clear, 1 = buried). Cleared by Wipers. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Cabin", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float WindshieldSnow = 0.1f;

	/** Current wiper blade position (0..1 ping-pong) for driving wiper mesh/material in BP. */
	UPROPERTY(BlueprintReadOnly, Category = "Whiteout|Cabin")
	float WiperPhase = 0.f;

	/** Current blizzard severity (0 = light flurries, 1 = whiteout). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Weather", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float StormIntensity = 0.55f;

	/** Road slipperiness hint (0 = plowed, 1 = black ice) for tire/audio feedback. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Weather", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float RoadIceFactor = 0.45f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Weather")
	bool bIsNight = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Systems")
	bool bEngineRunning = true;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Systems")
	bool bHeadlightsOn = true;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Systems")
	bool bHighBeams = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Systems")
	bool bWipersOn = true;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Systems")
	bool bHeaterOn = true;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Systems")
	bool bDefrosterOn = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Systems")
	bool bRadioOn = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Systems")
	bool bDoorOpen = false;

	/** Locks player driving input during Sequencer cutscenes or choice modals. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Systems")
	bool bInputLocked = false;

	// ----- Live Telemetry (read by AnimBPs, gauges, and MetaSounds) -----

	UPROPERTY(BlueprintReadOnly, Category = "Whiteout|Telemetry")
	float SpeedKmh = 0.f;

	UPROPERTY(BlueprintReadOnly, Category = "Whiteout|Telemetry")
	float ForwardG = 0.f;

	UPROPERTY(BlueprintReadOnly, Category = "Whiteout|Telemetry")
	float LateralG = 0.f;

	UPROPERTY(BlueprintReadOnly, Category = "Whiteout|Telemetry")
	bool bIsBrakingHard = false;

	UPROPERTY(BlueprintReadOnly, Category = "Whiteout|Telemetry")
	float CurrentThrottleInput = 0.f;

	UPROPERTY(BlueprintReadOnly, Category = "Whiteout|Telemetry")
	float CurrentSteeringInput = 0.f;

	// ----- Cabin Tuning -----

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Tuning")
	float MaxLookYawDeg = 75.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Tuning")
	float MaxLookPitchDeg = 35.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Whiteout|Tuning")
	float BaseFuelBurnPerMinute = 0.55f;

	// ----- Blueprint Callable Controls -----

	UFUNCTION(BlueprintCallable, Category = "Whiteout|Systems")
	void SetHeadlights(bool bInEnabled, bool bInHighBeams);

	UFUNCTION(BlueprintCallable, Category = "Whiteout|Systems")
	void ToggleHeadlights();

	UFUNCTION(BlueprintCallable, Category = "Whiteout|Systems")
	void ToggleWipers();

	UFUNCTION(BlueprintCallable, Category = "Whiteout|Systems")
	void ToggleHeater();

	UFUNCTION(BlueprintCallable, Category = "Whiteout|Systems")
	void ToggleDefroster();

	UFUNCTION(BlueprintCallable, Category = "Whiteout|Systems")
	void ToggleRadio();

	UFUNCTION(BlueprintCallable, Category = "Whiteout|Systems")
	void ToggleCameraView();

	UFUNCTION(BlueprintCallable, Category = "Whiteout|Systems")
	void SetDoorOpen(bool bInOpen);

	UFUNCTION(BlueprintCallable, Category = "Whiteout|Systems")
	void SetInputLocked(bool bInLocked);

	UFUNCTION(BlueprintCallable, Category = "Whiteout|Cabin")
	void AddFuel(float InAmount);

	UFUNCTION(BlueprintCallable, Category = "Whiteout|Cabin")
	void RepairEngine(float InAmount);

	/** Combined windshield visibility loss (0 = clear, 1 = opaque) for glass material parameters. */
	UFUNCTION(BlueprintPure, Category = "Whiteout|Cabin")
	float GetWindshieldObscuration() const;

	UFUNCTION(BlueprintPure, Category = "Whiteout|Cabin")
	float GetFuelNormalized() const;

	// ----- Blueprint Events -----

	UPROPERTY(BlueprintAssignable, Category = "Whiteout|Events")
	FWRVehicleBrakeSignature OnHardBrake;

	UPROPERTY(BlueprintAssignable, Category = "Whiteout|Events")
	FWRVehicleImpactSignature OnCollisionImpact;

	UPROPERTY(BlueprintAssignable, Category = "Whiteout|Events")
	FWRWiperSweepSignature OnWiperSweep;

	UPROPERTY(BlueprintAssignable, Category = "Whiteout|Events")
	FWRVehicleFuelEmptySignature OnFuelEmpty;

	UPROPERTY(BlueprintAssignable, Category = "Whiteout|Events")
	FWRCabinSystemToggledSignature OnCabinSystemToggled;

private:
	void InputThrottle(const FInputActionValue& InValue);
	void InputBrake(const FInputActionValue& InValue);
	void InputSteer(const FInputActionValue& InValue);
	void InputHandbrakeStart(const FInputActionValue& InValue);
	void InputHandbrakeStop(const FInputActionValue& InValue);
	void InputLook(const FInputActionValue& InValue);

	void UpdateLights();
	void TickCabinSimulation(float InDeltaSeconds);
	void TickTelemetry(float InDeltaSeconds);

	FVector PreviousVelocity = FVector::ZeroVector;
	float HardBrakeCooldown = 0.f;
	float ImpactCooldown = 0.f;
	float DriverLookYaw = 0.f;
	float DriverLookPitch = 0.f;
	bool bWiperDirectionRight = true;
	bool bUsingChaseCamera = false;
	bool bFuelEmptyBroadcast = false;
};
