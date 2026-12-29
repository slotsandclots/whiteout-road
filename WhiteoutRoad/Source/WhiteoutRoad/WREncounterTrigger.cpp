#include "WREncounterTrigger.h"
#include "WRCinematicDirector.h"
#include "WRCrewSubsystem.h"
#include "WRRoadVehicle.h"
#include "WRVerticalSliceGameMode.h"
#include "Components/BoxComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"

AWREncounterTrigger::AWREncounterTrigger()
{
	PrimaryActorTick.bCanEverTick = false;

	TriggerBox = CreateDefaultSubobject<UBoxComponent>(TEXT("TriggerBox"));
	TriggerBox->SetBoxExtent(FVector(350.f, 750.f, 250.f));
	TriggerBox->SetCollisionProfileName(TEXT("Trigger"));
	SetRootComponent(TriggerBox);
}

void AWREncounterTrigger::BeginPlay()
{
	Super::BeginPlay();

	if (TriggerBox)
	{
		TriggerBox->OnComponentBeginOverlap.AddDynamic(this, &AWREncounterTrigger::HandleBoxOverlap);
	}
}

void AWREncounterTrigger::HandleBoxOverlap(
	UPrimitiveComponent* OverlappedComp,
	AActor* OtherActor,
	UPrimitiveComponent* OtherComp,
	int32 OtherBodyIndex,
	bool bFromSweep,
	const FHitResult& SweepResult)
{
	if (bTriggerOnce && bHasTriggered)
	{
		return;
	}

	AWRRoadVehicle* Vehicle = Cast<AWRRoadVehicle>(OtherActor);
	if (!Vehicle)
	{
		return;
	}

	if (UGameInstance* GI = GetGameInstance())
	{
		if (const UWRCrewSubsystem* Crew = GI->GetSubsystem<UWRCrewSubsystem>())
		{
			if (!RequiredStoryFlag.IsNone() && !Crew->HasStoryFlag(RequiredStoryFlag))
			{
				return;
			}
			if (!BlockedByStoryFlag.IsNone() && Crew->HasStoryFlag(BlockedByStoryFlag))
			{
				return;
			}
		}
	}

	bHasTriggered = true;

	if (bAutoStopVehicle)
	{
		Vehicle->SetInputLocked(true);
	}

	if (PlacedSequenceActor || SequenceToPlay)
	{
		if (UWorld* World = GetWorld())
		{
			if (AWRVerticalSliceGameMode* GM = World->GetAuthGameMode<AWRVerticalSliceGameMode>())
			{
				if (AWRCinematicDirector* Director = GM->GetCinematicDirector())
				{
					if (PlacedSequenceActor)
					{
						Director->PlayPlacedSequenceActor(PlacedSequenceActor, EncounterId, bAutoStopVehicle);
					}
					else if (SequenceToPlay)
					{
						Director->PlayLevelSequence(SequenceToPlay, EncounterId, bAutoStopVehicle);
					}
				}
			}
		}
	}

	OnEncounterEntered.Broadcast(Vehicle, EncounterId);
	BP_OnEncounterTriggered(Vehicle);
}
