#include "WRVerticalSliceGameMode.h"
#include "WRCinematicDirector.h"
#include "WRRoadVehicle.h"
#include "WhiteoutRoad.h"
#include "Engine/World.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"

AWRVerticalSliceGameMode::AWRVerticalSliceGameMode()
{
	DefaultPawnClass = AWRRoadVehicle::StaticClass();
}

void AWRVerticalSliceGameMode::BeginPlay()
{
	Super::BeginPlay();

	if (DefaultMaxFPS > 0)
	{
		if (IConsoleVariable* MaxFpsVar = IConsoleManager::Get().FindConsoleVariable(TEXT("t.MaxFPS")))
		{
			MaxFpsVar->Set(DefaultMaxFPS, ECVF_SetByGameSetting);
		}
	}

	GetCinematicDirector();
}

void AWRVerticalSliceGameMode::SetSlicePhase(EWRSlicePhase InNewPhase)
{
	if (CurrentPhase == InNewPhase)
	{
		return;
	}

	CurrentPhase = InNewPhase;
	UE_LOG(LogWhiteout, Log, TEXT("WRVerticalSliceGameMode: Phase -> %d"), static_cast<int32>(CurrentPhase));
	OnSlicePhaseChanged.Broadcast(CurrentPhase);
	BP_OnSlicePhaseChanged(CurrentPhase);
}

AWRCinematicDirector* AWRVerticalSliceGameMode::GetCinematicDirector()
{
	if (CinematicDirector)
	{
		return CinematicDirector;
	}

	if (AActor* Found = UGameplayStatics::GetActorOfClass(this, AWRCinematicDirector::StaticClass()))
	{
		CinematicDirector = Cast<AWRCinematicDirector>(Found);
		return CinematicDirector;
	}

	if (UWorld* World = GetWorld())
	{
		FActorSpawnParameters Params;
		Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		CinematicDirector = World->SpawnActor<AWRCinematicDirector>(AWRCinematicDirector::StaticClass(), FTransform::Identity, Params);
	}
	return CinematicDirector;
}
