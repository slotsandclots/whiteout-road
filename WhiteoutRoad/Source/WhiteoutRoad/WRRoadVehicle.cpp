#include "WRRoadVehicle.h"
#include "WRCrewSubsystem.h"
#include "WhiteoutRoad.h"
#include "Camera/CameraComponent.h"
#include "ChaosVehicleMovementComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/LocalPlayer.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"

AWRRoadVehicle::AWRRoadVehicle()
{
	PrimaryActorTick.bCanEverTick = true;

	DriverCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("DriverCamera"));
	DriverCamera->SetupAttachment(GetMesh());
	DriverCamera->SetRelativeLocation(FVector(15.f, -42.f, 132.f));
	DriverCamera->bUsePawnControlRotation = false;
	DriverCamera->SetAutoActivate(true);

	ChaseCameraArm = CreateDefaultSubobject<USpringArmComponent>(TEXT("ChaseCameraArm"));
	ChaseCameraArm->SetupAttachment(GetMesh());
	ChaseCameraArm->SetRelativeLocation(FVector(0.f, 0.f, 175.f));
	ChaseCameraArm->TargetArmLength = 520.f;
	ChaseCameraArm->bEnableCameraLag = true;
	ChaseCameraArm->CameraLagSpeed = 6.f;
	ChaseCameraArm->bEnableCameraRotationLag = true;
	ChaseCameraArm->CameraRotationLagSpeed = 5.f;

	ChaseCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("ChaseCamera"));
	ChaseCamera->SetupAttachment(ChaseCameraArm, USpringArmComponent::SocketName);
	ChaseCamera->bUsePawnControlRotation = false;
	ChaseCamera->SetAutoActivate(false);

	HeadlightLeft = CreateDefaultSubobject<USpotLightComponent>(TEXT("HeadlightLeft"));
	HeadlightLeft->SetupAttachment(GetMesh());
	HeadlightLeft->SetRelativeLocation(FVector(235.f, -72.f, 82.f));
	HeadlightLeft->SetRelativeRotation(FRotator(-4.f, 0.f, 0.f));
	HeadlightLeft->SetIntensity(45000.f);
	HeadlightLeft->SetAttenuationRadius(7500.f);
	HeadlightLeft->SetInnerConeAngle(18.f);
	HeadlightLeft->SetOuterConeAngle(42.f);
	HeadlightLeft->SetLightColor(FLinearColor(1.f, 0.94f, 0.82f));
	HeadlightLeft->SetVolumetricScatteringIntensity(2.5f);

	HeadlightRight = CreateDefaultSubobject<USpotLightComponent>(TEXT("HeadlightRight"));
	HeadlightRight->SetupAttachment(GetMesh());
	HeadlightRight->SetRelativeLocation(FVector(235.f, 72.f, 82.f));
	HeadlightRight->SetRelativeRotation(FRotator(-4.f, 0.f, 0.f));
	HeadlightRight->SetIntensity(45000.f);
	HeadlightRight->SetAttenuationRadius(7500.f);
	HeadlightRight->SetInnerConeAngle(18.f);
	HeadlightRight->SetOuterConeAngle(42.f);
	HeadlightRight->SetLightColor(FLinearColor(1.f, 0.94f, 0.82f));
	HeadlightRight->SetVolumetricScatteringIntensity(2.5f);

	CabinDomeLight = CreateDefaultSubobject<UPointLightComponent>(TEXT("CabinDomeLight"));
	CabinDomeLight->SetupAttachment(GetMesh());
	CabinDomeLight->SetRelativeLocation(FVector(-25.f, 0.f, 152.f));
	CabinDomeLight->SetIntensity(350.f);
	CabinDomeLight->SetAttenuationRadius(260.f);
	CabinDomeLight->SetLightColor(FLinearColor(1.f, 0.78f, 0.48f));
	CabinDomeLight->SetCastShadows(false);
}

void AWRRoadVehicle::BeginPlay()
{
	Super::BeginPlay();

	if (APlayerController* PC = Cast<APlayerController>(GetController()))
	{
		if (UEnhancedInputLocalPlayerSubsystem* InputSub = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer()))
		{
			if (DrivingMappingContext)
			{
				InputSub->AddMappingContext(DrivingMappingContext, 0);
			}
		}
	}

	PreviousVelocity = GetVelocity();
	UpdateLights();
}

void AWRRoadVehicle::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);

	UEnhancedInputComponent* EnhancedInput = Cast<UEnhancedInputComponent>(PlayerInputComponent);
	if (!EnhancedInput)
	{
		return;
	}

	if (ThrottleAction)
	{
		EnhancedInput->BindAction(ThrottleAction, ETriggerEvent::Triggered, this, &AWRRoadVehicle::InputThrottle);
		EnhancedInput->BindAction(ThrottleAction, ETriggerEvent::Completed, this, &AWRRoadVehicle::InputThrottle);
	}
	if (BrakeAction)
	{
		EnhancedInput->BindAction(BrakeAction, ETriggerEvent::Triggered, this, &AWRRoadVehicle::InputBrake);
		EnhancedInput->BindAction(BrakeAction, ETriggerEvent::Completed, this, &AWRRoadVehicle::InputBrake);
	}
	if (SteerAction)
	{
		EnhancedInput->BindAction(SteerAction, ETriggerEvent::Triggered, this, &AWRRoadVehicle::InputSteer);
		EnhancedInput->BindAction(SteerAction, ETriggerEvent::Completed, this, &AWRRoadVehicle::InputSteer);
	}
	if (HandbrakeAction)
	{
		EnhancedInput->BindAction(HandbrakeAction, ETriggerEvent::Started, this, &AWRRoadVehicle::InputHandbrakeStart);
		EnhancedInput->BindAction(HandbrakeAction, ETriggerEvent::Completed, this, &AWRRoadVehicle::InputHandbrakeStop);
	}
	if (LookAction)
	{
		EnhancedInput->BindAction(LookAction, ETriggerEvent::Triggered, this, &AWRRoadVehicle::InputLook);
	}
	if (HeadlightsAction)
	{
		EnhancedInput->BindAction(HeadlightsAction, ETriggerEvent::Started, this, &AWRRoadVehicle::ToggleHeadlights);
	}
	if (WipersAction)
	{
		EnhancedInput->BindAction(WipersAction, ETriggerEvent::Started, this, &AWRRoadVehicle::ToggleWipers);
	}
	if (HeaterAction)
	{
		EnhancedInput->BindAction(HeaterAction, ETriggerEvent::Started, this, &AWRRoadVehicle::ToggleHeater);
	}
	if (DefrosterAction)
	{
		EnhancedInput->BindAction(DefrosterAction, ETriggerEvent::Started, this, &AWRRoadVehicle::ToggleDefroster);
	}
	if (RadioAction)
	{
		EnhancedInput->BindAction(RadioAction, ETriggerEvent::Started, this, &AWRRoadVehicle::ToggleRadio);
	}
	if (ToggleCameraAction)
	{
		EnhancedInput->BindAction(ToggleCameraAction, ETriggerEvent::Started, this, &AWRRoadVehicle::ToggleCameraView);
	}
}

void AWRRoadVehicle::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	HardBrakeCooldown = FMath::Max(0.f, HardBrakeCooldown - DeltaSeconds);
	ImpactCooldown = FMath::Max(0.f, ImpactCooldown - DeltaSeconds);

	TickTelemetry(DeltaSeconds);
	TickCabinSimulation(DeltaSeconds);

	if (DriverCamera && !bUsingChaseCamera)
	{
		DriverCamera->SetRelativeRotation(FRotator(DriverLookPitch, DriverLookYaw, 0.f));
	}

	if (UGameInstance* GI = GetGameInstance())
	{
		if (UWRCrewSubsystem* Crew = GI->GetSubsystem<UWRCrewSubsystem>())
		{
			Crew->TickCrewFromCabin(DeltaSeconds, CabinTemperatureC, StormIntensity, bIsNight);
		}
	}
}

void AWRRoadVehicle::NotifyHit(
	UPrimitiveComponent* MyComp,
	AActor* Other,
	UPrimitiveComponent* OtherComp,
	bool bSelfMoved,
	FVector HitLocation,
	FVector HitNormal,
	FVector NormalImpulse,
	const FHitResult& Hit)
{
	Super::NotifyHit(MyComp, Other, OtherComp, bSelfMoved, HitLocation, HitNormal, NormalImpulse, Hit);

	if (ImpactCooldown > 0.f)
	{
		return;
	}

	// Ignore gentle scrapes and road surface contacts.
	if (HitNormal.Z > 0.65f)
	{
		return;
	}

	const float ImpactSpeed = FMath::Abs(FVector::DotProduct(PreviousVelocity, HitNormal)) * 0.036f;
	if (ImpactSpeed >= 18.f)
	{
		ImpactCooldown = 0.6f;
		const float Damage = FMath::Clamp((ImpactSpeed - 15.f) * 0.65f, 2.f, 35.f);
		EngineHealth = FMath::Max(0.f, EngineHealth - Damage);
		if (EngineHealth <= 0.f)
		{
			bEngineRunning = false;
		}
		OnCollisionImpact.Broadcast(ImpactSpeed, Damage);
	}
}

void AWRRoadVehicle::TickTelemetry(float InDeltaSeconds)
{
	const FVector CurrentVel = GetVelocity();
	SpeedKmh = CurrentVel.Size() * 0.036f;

	if (InDeltaSeconds > KINDA_SMALL_NUMBER)
	{
		const FVector AccelWorld = (CurrentVel - PreviousVelocity) / InDeltaSeconds;
		const FVector ForwardDir = GetActorForwardVector();
		const FVector RightDir = GetActorRightVector();

		const float RawForwardG = FVector::DotProduct(AccelWorld, ForwardDir) / 980.f;
		const float RawLateralG = FVector::DotProduct(AccelWorld, RightDir) / 980.f;

		ForwardG = FMath::FInterpTo(ForwardG, FMath::Clamp(RawForwardG, -2.5f, 2.5f), InDeltaSeconds, 8.f);
		LateralG = FMath::FInterpTo(LateralG, FMath::Clamp(RawLateralG, -2.5f, 2.5f), InDeltaSeconds, 8.f);

		bIsBrakingHard = (ForwardG < -0.45f && SpeedKmh > 12.f);
		if (bIsBrakingHard && HardBrakeCooldown <= 0.f)
		{
			HardBrakeCooldown = 1.5f;
			OnHardBrake.Broadcast(-ForwardG);
		}
	}

	PreviousVelocity = CurrentVel;
}

void AWRRoadVehicle::TickCabinSimulation(float InDeltaSeconds)
{
	if (InDeltaSeconds <= 0.f)
	{
		return;
	}

	// 1. Fuel consumption
	if (bEngineRunning && Fuel > 0.f)
	{
		float BurnPerSec = (BaseFuelBurnPerMinute / 60.f);
		BurnPerSec *= (0.35f + 0.95f * FMath::Abs(CurrentThrottleInput));
		if (bHeaterOn) { BurnPerSec += 0.008f; }
		if (bDefrosterOn) { BurnPerSec += 0.006f; }

		Fuel = FMath::Max(0.f, Fuel - BurnPerSec * InDeltaSeconds);
		if (Fuel <= 0.f)
		{
			bEngineRunning = false;
			if (UChaosVehicleMovementComponent* Move = GetVehicleMovementComponent())
			{
				Move->SetThrottleInput(0.f);
			}
			if (!bFuelEmptyBroadcast)
			{
				bFuelEmptyBroadcast = true;
				OnFuelEmpty.Broadcast();
			}
		}
	}

	// 2. Cabin temperature
	const float TargetTempC = (bEngineRunning && bHeaterOn && !bDoorOpen) ? 19.f : OutsideTemperatureC;
	float ThermalRate = (bEngineRunning && bHeaterOn && !bDoorOpen) ? 0.55f : (0.28f + StormIntensity * 0.45f);
	if (bDoorOpen)
	{
		ThermalRate = 2.8f;
	}
	CabinTemperatureC = FMath::FInterpTo(CabinTemperatureC, TargetTempC, InDeltaSeconds, ThermalRate * 0.15f);

	// 3. Windshield frost (inside) and snow (outside)
	const float ColdNorm = FMath::Clamp((8.f - CabinTemperatureC) / 26.f, 0.f, 1.f);
	if (bDefrosterOn && bEngineRunning)
	{
		WindshieldFrost = FMath::Max(0.f, WindshieldFrost - 0.075f * InDeltaSeconds);
	}
	else
	{
		WindshieldFrost = FMath::Clamp(WindshieldFrost + (0.006f + ColdNorm * 0.018f) * InDeltaSeconds, 0.f, 1.f);
	}

	const float SnowRate = StormIntensity * (0.025f + FMath::Clamp(SpeedKmh / 90.f, 0.f, 1.f) * 0.04f);
	WindshieldSnow = FMath::Clamp(WindshieldSnow + SnowRate * InDeltaSeconds, 0.f, 1.f);

	if (bWipersOn)
	{
		const float WiperSpeed = 1.25f + StormIntensity * 0.55f;
		WiperPhase += (bWiperDirectionRight ? 1.f : -1.f) * WiperSpeed * InDeltaSeconds;
		if (WiperPhase >= 1.f)
		{
			WiperPhase = 1.f;
			bWiperDirectionRight = false;
			WindshieldSnow = FMath::Max(0.f, WindshieldSnow - 0.55f);
			OnWiperSweep.Broadcast(false);
		}
		else if (WiperPhase <= 0.f)
		{
			WiperPhase = 0.f;
			bWiperDirectionRight = true;
			WindshieldSnow = FMath::Max(0.f, WindshieldSnow - 0.55f);
			OnWiperSweep.Broadcast(true);
		}
	}
}

void AWRRoadVehicle::InputThrottle(const FInputActionValue& InValue)
{
	const float Val = InValue.Get<float>();
	if (bInputLocked || !bEngineRunning || Fuel <= 0.f)
	{
		CurrentThrottleInput = 0.f;
		if (UChaosVehicleMovementComponent* Move = GetVehicleMovementComponent())
		{
			Move->SetThrottleInput(0.f);
		}
		return;
	}

	const float HealthScale = FMath::Clamp(EngineHealth / 100.f, 0.35f, 1.f);
	CurrentThrottleInput = FMath::Clamp(Val, 0.f, 1.f) * HealthScale;
	if (UChaosVehicleMovementComponent* Move = GetVehicleMovementComponent())
	{
		Move->SetThrottleInput(CurrentThrottleInput);
	}
}

void AWRRoadVehicle::InputBrake(const FInputActionValue& InValue)
{
	const float Val = bInputLocked ? 1.f : FMath::Clamp(InValue.Get<float>(), 0.f, 1.f);
	if (UChaosVehicleMovementComponent* Move = GetVehicleMovementComponent())
	{
		Move->SetBrakeInput(Val);
	}
}

void AWRRoadVehicle::InputSteer(const FInputActionValue& InValue)
{
	CurrentSteeringInput = bInputLocked ? 0.f : FMath::Clamp(InValue.Get<float>(), -1.f, 1.f);
	if (UChaosVehicleMovementComponent* Move = GetVehicleMovementComponent())
	{
		Move->SetSteeringInput(CurrentSteeringInput);
	}
}

void AWRRoadVehicle::InputHandbrakeStart(const FInputActionValue& InValue)
{
	if (UChaosVehicleMovementComponent* Move = GetVehicleMovementComponent())
	{
		Move->SetHandbrakeInput(true);
	}
}

void AWRRoadVehicle::InputHandbrakeStop(const FInputActionValue& InValue)
{
	if (UChaosVehicleMovementComponent* Move = GetVehicleMovementComponent())
	{
		Move->SetHandbrakeInput(false);
	}
}

void AWRRoadVehicle::InputLook(const FInputActionValue& InValue)
{
	if (bInputLocked)
	{
		return;
	}

	const FVector2D Delta = InValue.Get<FVector2D>();
	if (bUsingChaseCamera && ChaseCameraArm)
	{
		FRotator ArmRot = ChaseCameraArm->GetRelativeRotation();
		ArmRot.Yaw = FMath::Clamp(ArmRot.Yaw + Delta.X * 1.5f, -120.f, 120.f);
		ArmRot.Pitch = FMath::Clamp(ArmRot.Pitch + Delta.Y * 1.2f, -35.f, 15.f);
		ChaseCameraArm->SetRelativeRotation(ArmRot);
	}
	else
	{
		DriverLookYaw = FMath::Clamp(DriverLookYaw + Delta.X * 1.4f, -MaxLookYawDeg, MaxLookYawDeg);
		DriverLookPitch = FMath::Clamp(DriverLookPitch - Delta.Y * 1.1f, -MaxLookPitchDeg, MaxLookPitchDeg);
	}
}

void AWRRoadVehicle::UpdateLights()
{
	const float BeamIntensity = bHeadlightsOn ? (bHighBeams ? 95000.f : 45000.f) : 0.f;
	const float BeamRadius = bHighBeams ? 12000.f : 7500.f;
	const float OuterCone = bHighBeams ? 50.f : 40.f;

	for (USpotLightComponent* Lamp : { HeadlightLeft.Get(), HeadlightRight.Get() })
	{
		if (Lamp)
		{
			Lamp->SetVisibility(bHeadlightsOn);
			Lamp->SetIntensity(BeamIntensity);
			Lamp->SetAttenuationRadius(BeamRadius);
			Lamp->SetOuterConeAngle(OuterCone);
		}
	}

	if (CabinDomeLight)
	{
		CabinDomeLight->SetIntensity(bDoorOpen ? 1200.f : 260.f);
	}
}

void AWRRoadVehicle::SetHeadlights(bool bInEnabled, bool bInHighBeams)
{
	bHeadlightsOn = bInEnabled;
	bHighBeams = bInHighBeams;
	UpdateLights();
	OnCabinSystemToggled.Broadcast(FName(TEXT("Headlights")), bHeadlightsOn);
}

void AWRRoadVehicle::ToggleHeadlights()
{
	if (!bHeadlightsOn)
	{
		SetHeadlights(true, false);
	}
	else if (!bHighBeams)
	{
		SetHeadlights(true, true);
	}
	else
	{
		SetHeadlights(false, false);
	}
}

void AWRRoadVehicle::ToggleWipers()
{
	bWipersOn = !bWipersOn;
	OnCabinSystemToggled.Broadcast(FName(TEXT("Wipers")), bWipersOn);
}

void AWRRoadVehicle::ToggleHeater()
{
	bHeaterOn = !bHeaterOn;
	OnCabinSystemToggled.Broadcast(FName(TEXT("Heater")), bHeaterOn);
}

void AWRRoadVehicle::ToggleDefroster()
{
	bDefrosterOn = !bDefrosterOn;
	OnCabinSystemToggled.Broadcast(FName(TEXT("Defroster")), bDefrosterOn);
}

void AWRRoadVehicle::ToggleRadio()
{
	bRadioOn = !bRadioOn;
	OnCabinSystemToggled.Broadcast(FName(TEXT("Radio")), bRadioOn);
}

void AWRRoadVehicle::ToggleCameraView()
{
	bUsingChaseCamera = !bUsingChaseCamera;
	if (DriverCamera) { DriverCamera->SetActive(!bUsingChaseCamera); }
	if (ChaseCamera) { ChaseCamera->SetActive(bUsingChaseCamera); }
}

void AWRRoadVehicle::SetDoorOpen(bool bInOpen)
{
	bDoorOpen = bInOpen;
	UpdateLights();
	OnCabinSystemToggled.Broadcast(FName(TEXT("Door")), bDoorOpen);
}

void AWRRoadVehicle::SetInputLocked(bool bInLocked)
{
	bInputLocked = bInLocked;
	if (bInputLocked)
	{
		CurrentThrottleInput = 0.f;
		CurrentSteeringInput = 0.f;
		if (UChaosVehicleMovementComponent* Move = GetVehicleMovementComponent())
		{
			Move->SetThrottleInput(0.f);
			Move->SetSteeringInput(0.f);
			Move->SetBrakeInput(1.f);
			Move->SetHandbrakeInput(true);
		}
	}
	else
	{
		if (UChaosVehicleMovementComponent* Move = GetVehicleMovementComponent())
		{
			Move->SetBrakeInput(0.f);
			Move->SetHandbrakeInput(false);
		}
	}
}

void AWRRoadVehicle::AddFuel(float InAmount)
{
	Fuel = FMath::Clamp(Fuel + InAmount, 0.f, MaxFuel);
	if (Fuel > 0.f)
	{
		bFuelEmptyBroadcast = false;
	}
}

void AWRRoadVehicle::RepairEngine(float InAmount)
{
	EngineHealth = FMath::Clamp(EngineHealth + InAmount, 0.f, 100.f);
	if (EngineHealth > 10.f && Fuel > 0.f)
	{
		bEngineRunning = true;
	}
}

float AWRRoadVehicle::GetWindshieldObscuration() const
{
	return FMath::Clamp(FMath::Max(WindshieldFrost, WindshieldSnow * 0.9f), 0.f, 1.f);
}

float AWRRoadVehicle::GetFuelNormalized() const
{
	return MaxFuel > KINDA_SMALL_NUMBER ? FMath::Clamp(Fuel / MaxFuel, 0.f, 1.f) : 0.f;
}
