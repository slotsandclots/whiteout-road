#include "WRPassengerComponent.h"
#include "WRRoadVehicle.h"
#include "Engine/GameInstance.h"
#include "GameFramework/Actor.h"

UWRPassengerComponent::UWRPassengerComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UWRPassengerComponent::BeginPlay()
{
	Super::BeginPlay();

	if (AWRRoadVehicle* Veh = ResolveVehicle())
	{
		Veh->OnHardBrake.AddDynamic(this, &UWRPassengerComponent::HandleHardBrake);
		Veh->OnCollisionImpact.AddDynamic(this, &UWRPassengerComponent::HandleImpact);
	}

	if (const UWorld* World = GetWorld())
	{
		if (UGameInstance* GI = World->GetGameInstance())
		{
			if (UWRCrewSubsystem* Crew = GI->GetSubsystem<UWRCrewSubsystem>())
			{
				CachedCrew = Crew;
				Crew->OnCrewUpdated.AddDynamic(this, &UWRPassengerComponent::HandleCrewUpdated);
				Crew->OnSubtleSignTriggered.AddDynamic(this, &UWRPassengerComponent::HandleSubtleSign);
			}
		}
	}

	RefreshSeatState();
}

void UWRPassengerComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (AWRRoadVehicle* Veh = CachedVehicle.Get())
	{
		Veh->OnHardBrake.RemoveDynamic(this, &UWRPassengerComponent::HandleHardBrake);
		Veh->OnCollisionImpact.RemoveDynamic(this, &UWRPassengerComponent::HandleImpact);
	}

	if (UWRCrewSubsystem* Crew = CachedCrew.Get())
	{
		Crew->OnCrewUpdated.RemoveDynamic(this, &UWRPassengerComponent::HandleCrewUpdated);
		Crew->OnSubtleSignTriggered.RemoveDynamic(this, &UWRPassengerComponent::HandleSubtleSign);
	}

	Super::EndPlay(EndPlayReason);
}

void UWRPassengerComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	if (!bIsOccupied)
	{
		return;
	}

	BraceAlpha = FMath::FInterpTo(BraceAlpha, 0.f, DeltaTime, 2.2f);

	const float TargetLook = bIsTalking ? 0.85f : (HoldNormalized < 0.4f ? 0.f : 0.15f);
	LookAtDriverAlpha = FMath::FInterpTo(LookAtDriverAlpha, TargetLook, DeltaTime, 3.f);

	if (const AWRRoadVehicle* Veh = ResolveVehicle())
	{
		const float TargetForward = FMath::Clamp(-Veh->ForwardG * 0.9f, -1.f, 1.f);
		const float TargetSide = FMath::Clamp(-Veh->LateralG * 0.9f, -1.f, 1.f);
		LeanForward = FMath::FInterpTo(LeanForward, TargetForward, DeltaTime, 6.f);
		LeanSide = FMath::FInterpTo(LeanSide, TargetSide, DeltaTime, 6.f);
	}
}

void UWRPassengerComponent::TriggerBrace(float InStrength)
{
	BraceAlpha = FMath::Clamp(FMath::Max(BraceAlpha, InStrength), 0.f, 1.f);
}

void UWRPassengerComponent::HandleCrewUpdated()
{
	RefreshSeatState();
}

void UWRPassengerComponent::HandleSubtleSign(FName InCompanionId, EWRSubtleSign InSignType)
{
	if (bIsOccupied && InCompanionId == CompanionId)
	{
		OnSubtleSign.Broadcast(InSignType);
	}
}

void UWRPassengerComponent::HandleHardBrake(float InDecelG)
{
	TriggerBrace(FMath::Clamp(InDecelG, 0.4f, 1.f));
}

void UWRPassengerComponent::HandleImpact(float InImpactSpeedKmh, float InDamageTaken)
{
	TriggerBrace(1.f);
}

AWRRoadVehicle* UWRPassengerComponent::ResolveVehicle()
{
	if (VehicleOverride)
	{
		CachedVehicle = VehicleOverride;
		return VehicleOverride;
	}

	if (CachedVehicle.IsValid())
	{
		return CachedVehicle.Get();
	}

	AActor* Cursor = GetOwner();
	while (Cursor)
	{
		if (AWRRoadVehicle* Veh = Cast<AWRRoadVehicle>(Cursor))
		{
			CachedVehicle = Veh;
			return Veh;
		}
		Cursor = Cursor->GetAttachParentActor();
	}
	return nullptr;
}

void UWRPassengerComponent::RefreshSeatState()
{
	const UWRCrewSubsystem* Crew = CachedCrew.Get();
	if (!Crew)
	{
		return;
	}

	FWRCompanionState State;
	const bool bFound = Crew->GetCompanionBySeat(SeatIndex, State);
	const FName PreviousId = CompanionId;

	bIsOccupied = bFound;
	if (bFound)
	{
		CompanionId = State.Id;
		DisplayName = State.DisplayName;
		HoldNormalized = FMath::Clamp(static_cast<float>(State.Hold) / 4.f, 0.f, 1.f);
		bIsHumming = State.bIsHumming;
		bIsCold = (State.Warmth < 45.f);
		ShiverAlpha = State.bIsShivering ? FMath::Clamp((45.f - State.Warmth) / 45.f, 0.2f, 1.f) : 0.f;
	}
	else
	{
		CompanionId = NAME_None;
		DisplayName = FText::GetEmpty();
		HoldNormalized = 1.f;
		bIsHumming = false;
		bIsCold = false;
		ShiverAlpha = 0.f;
	}

	if (AActor* OwnerActor = GetOwner())
	{
		OwnerActor->SetActorHiddenInGame(!bIsOccupied);
	}

	if (CompanionId != PreviousId)
	{
		OnSeatAssigned.Broadcast(CompanionId);
	}
}
