#include "WRCinematicDirector.h"
#include "WRRoadVehicle.h"
#include "WhiteoutRoad.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "LevelSequence.h"
#include "LevelSequenceActor.h"
#include "LevelSequencePlayer.h"
#include "MovieSceneSequencePlaybackSettings.h"

AWRCinematicDirector::AWRCinematicDirector()
{
	PrimaryActorTick.bCanEverTick = false;
}

bool AWRCinematicDirector::PlayLevelSequence(ULevelSequence* InSequenceAsset, FName InSequenceTag, bool bInLockVehicleInput)
{
	if (!InSequenceAsset || !GetWorld())
	{
		return false;
	}

	StopActiveSequence();

	FMovieSceneSequencePlaybackSettings Settings;
	Settings.bDisableLookAtInput = bInLockVehicleInput;
	Settings.bDisableMovementInput = bInLockVehicleInput;
	Settings.bRestoreState = true;

	ALevelSequenceActor* OutActor = nullptr;
	ULevelSequencePlayer* Player = ULevelSequencePlayer::CreateLevelSequencePlayer(GetWorld(), InSequenceAsset, Settings, OutActor);
	if (!Player)
	{
		UE_LOG(LogWhiteout, Warning, TEXT("WRCinematicDirector: Failed to create sequence player for %s"), *InSequenceAsset->GetName());
		return false;
	}

	ActivePlayer = Player;
	SpawnedSequenceActor = OutActor;
	ActiveSequenceTag = InSequenceTag;
	bLockedVehicleForActive = bInLockVehicleInput;

	if (bInLockVehicleInput)
	{
		SetVehicleInputLocked(true);
	}

	ActivePlayer->OnFinished.AddDynamic(this, &AWRCinematicDirector::HandleSequenceFinished);
	ActivePlayer->Play();
	OnCinematicStarted.Broadcast(ActiveSequenceTag);
	return true;
}

bool AWRCinematicDirector::PlayPlacedSequenceActor(ALevelSequenceActor* InSequenceActor, FName InSequenceTag, bool bInLockVehicleInput)
{
	if (!InSequenceActor)
	{
		return false;
	}

	ULevelSequencePlayer* Player = InSequenceActor->GetSequencePlayer();
	if (!Player)
	{
		UE_LOG(LogWhiteout, Warning, TEXT("WRCinematicDirector: Placed sequence actor %s has no player."), *InSequenceActor->GetName());
		return false;
	}

	StopActiveSequence();

	ActivePlayer = Player;
	SpawnedSequenceActor = nullptr;
	ActiveSequenceTag = InSequenceTag;
	bLockedVehicleForActive = bInLockVehicleInput;

	if (bInLockVehicleInput)
	{
		SetVehicleInputLocked(true);
	}

	ActivePlayer->OnFinished.RemoveDynamic(this, &AWRCinematicDirector::HandleSequenceFinished);
	ActivePlayer->OnFinished.AddDynamic(this, &AWRCinematicDirector::HandleSequenceFinished);
	ActivePlayer->Play();
	OnCinematicStarted.Broadcast(ActiveSequenceTag);
	return true;
}

void AWRCinematicDirector::StopActiveSequence()
{
	if (!ActivePlayer)
	{
		return;
	}

	ULevelSequencePlayer* PlayerToStop = ActivePlayer;
	const FName FinishedTag = ActiveSequenceTag;
	const bool bShouldUnlock = bLockedVehicleForActive;

	ActivePlayer = nullptr;
	ActiveSequenceTag = NAME_None;
	bLockedVehicleForActive = false;

	PlayerToStop->OnFinished.RemoveDynamic(this, &AWRCinematicDirector::HandleSequenceFinished);
	if (PlayerToStop->IsPlaying())
	{
		PlayerToStop->Stop();
	}

	if (SpawnedSequenceActor)
	{
		SpawnedSequenceActor->Destroy();
		SpawnedSequenceActor = nullptr;
	}

	if (bShouldUnlock)
	{
		SetVehicleInputLocked(false);
	}

	OnCinematicFinished.Broadcast(FinishedTag);
}

bool AWRCinematicDirector::IsPlayingSequence() const
{
	return ActivePlayer && ActivePlayer->IsPlaying();
}

void AWRCinematicDirector::HandleSequenceFinished()
{
	const FName FinishedTag = ActiveSequenceTag;
	const bool bShouldUnlock = bLockedVehicleForActive;

	if (ActivePlayer)
	{
		ActivePlayer->OnFinished.RemoveDynamic(this, &AWRCinematicDirector::HandleSequenceFinished);
		ActivePlayer = nullptr;
	}

	if (SpawnedSequenceActor)
	{
		SpawnedSequenceActor->Destroy();
		SpawnedSequenceActor = nullptr;
	}

	ActiveSequenceTag = NAME_None;
	bLockedVehicleForActive = false;

	if (bShouldUnlock)
	{
		SetVehicleInputLocked(false);
	}

	OnCinematicFinished.Broadcast(FinishedTag);
}

void AWRCinematicDirector::SetVehicleInputLocked(bool bInLocked)
{
	if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
	{
		if (AWRRoadVehicle* Vehicle = Cast<AWRRoadVehicle>(PC->GetPawn()))
		{
			Vehicle->SetInputLocked(bInLocked);
		}
	}
}
