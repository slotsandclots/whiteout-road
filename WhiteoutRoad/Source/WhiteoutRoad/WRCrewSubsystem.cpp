#include "WRCrewSubsystem.h"
#include "WhiteoutRoad.h"
#include "WRGame.h"
#include "WRJson.h"
#include "Misc/Paths.h"

void UWRCrewSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	ResetVerticalSliceRun();
}

void UWRCrewSubsystem::Deinitialize()
{
	RulesEngine = nullptr;
	LoadedData.Reset();
	Super::Deinitialize();
}

void UWRCrewSubsystem::ResetVerticalSliceRun()
{
	Companions.Reset();
	StoryFlags.Reset();
	FoodRations = 6;
	MedicineUnits = 2;
	ScrapParts = 2;
	Blankets = 2;
	SubtleCueCooldown = 12.f;

	LoadCoreCompanionsFromJson();
	if (Companions.IsEmpty())
	{
		PopulateFallbackCompanions();
	}

	OnCrewUpdated.Broadcast();
}

void UWRCrewSubsystem::LoadCoreCompanionsFromJson()
{
	const FString DataDir = FPaths::Combine(FPaths::ProjectContentDir(), TEXT("Data"));
	const FString CompanionsPath = FPaths::Combine(DataDir, TEXT("companions.json"));
	FWRJ Root;
	if (!FWRJ::Load(CompanionsPath, Root) || !Root.IsArr())
	{
		UE_LOG(LogWhiteout, Warning, TEXT("WRCrewSubsystem: Could not load %s, using built-in core 6 defaults."), *CompanionsPath);
		return;
	}

	const TSet<FName> CoreIds = {
		FName(TEXT("walt")),
		FName(TEXT("mara")),
		FName(TEXT("dale")),
		FName(TEXT("irene")),
		FName(TEXT("toby")),
		FName(TEXT("vivian"))
	};

	for (const FWRJ& Entry : Root.Arr)
	{
		if (!Entry.IsObj()) { continue; }
		const FName EntryId(*Entry[TEXT("id")].S());
		if (!CoreIds.Contains(EntryId)) { continue; }

		FWRCompanionState State;
		State.Id = EntryId;
		State.DisplayName = FText::FromString(Entry[TEXT("name")].S());
		State.Skill = FName(*Entry[TEXT("skill")].S());
		State.Flaw = FName(*Entry[TEXT("flaw")].S());

		const FWRJ& Matters = Entry[TEXT("matters")];
		if (Matters.IsObj())
		{
			State.AnchorPrompt = FText::FromString(Matters[TEXT("label")].S());
			const FWRJ& TellArr = Matters[TEXT("tell")];
			if (TellArr.IsArr())
			{
				for (const FWRJ& Line : TellArr.Arr)
				{
					State.AnchorTellLines.Add(FText::FromString(Line.S()));
				}
			}
			const FWRJ& BackArr = Matters[TEXT("back")];
			if (BackArr.IsArr())
			{
				for (const FWRJ& Line : BackArr.Arr)
				{
					State.AnchorBackLines.Add(FText::FromString(Line.S()));
				}
			}
		}

		Companions.Add(MoveTemp(State));
	}
}

void UWRCrewSubsystem::PopulateFallbackCompanions()
{
	auto AddOne = [this](const TCHAR* InId, const TCHAR* InName, const TCHAR* InSkill, const TCHAR* InFlaw, const TCHAR* InAnchor)
	{
		FWRCompanionState State;
		State.Id = FName(InId);
		State.DisplayName = FText::FromString(InName);
		State.Skill = FName(InSkill);
		State.Flaw = FName(InFlaw);
		State.AnchorPrompt = FText::FromString(InAnchor);
		Companions.Add(MoveTemp(State));
	};

	AddOne(TEXT("walt"), TEXT("Walt Brennan"), TEXT("mechanic"), TEXT("addict"), TEXT("Your route's not done. There's still people on the bus."));
	AddOne(TEXT("mara"), TEXT("Mara Okafor"), TEXT("medic"), TEXT("coward"), TEXT("There's a patient asking for you."));
	AddOne(TEXT("dale"), TEXT("Dale Pruitt"), TEXT("scout"), TEXT("hothead"), TEXT("Somebody's lost up there. They need you to find them."));
	AddOne(TEXT("irene"), TEXT("Irene Castellan"), TEXT("cook"), TEXT("frail"), TEXT("Something's burning. Did you leave the stove on?"));
	AddOne(TEXT("toby"), TEXT("Toby Reyes"), TEXT("scrounger"), TEXT("glutton"), TEXT("Your sister's looking for you."));
	AddOne(TEXT("vivian"), TEXT("Vivian Sloane"), TEXT("negotiator"), TEXT("liar"), TEXT("What's your real name?"));
}

FWRCompanionState* UWRCrewSubsystem::FindMutableCompanion(FName InCompanionId)
{
	for (FWRCompanionState& State : Companions)
	{
		if (State.Id == InCompanionId)
		{
			return &State;
		}
	}
	return nullptr;
}

bool UWRCrewSubsystem::BoardCompanion(FName InCompanionId, int32 InSeatIndex)
{
	if (InSeatIndex < 0 || InSeatIndex > 3)
	{
		return false;
	}

	for (const FWRCompanionState& Existing : Companions)
	{
		if (Existing.bInCar && Existing.bAlive && Existing.SeatIndex == InSeatIndex && Existing.Id != InCompanionId)
		{
			return false;
		}
	}

	FWRCompanionState* Target = FindMutableCompanion(InCompanionId);
	if (!Target || !Target->bAlive)
	{
		return false;
	}

	Target->SeatIndex = InSeatIndex;
	Target->bInCar = true;
	Target->bLeftBehind = false;
	OnCrewUpdated.Broadcast();
	return true;
}

bool UWRCrewSubsystem::LeaveCompanionBehind(FName InCompanionId)
{
	FWRCompanionState* Target = FindMutableCompanion(InCompanionId);
	if (!Target)
	{
		return false;
	}

	Target->SeatIndex = -1;
	Target->bInCar = false;
	Target->bLeftBehind = true;
	OnCrewUpdated.Broadcast();
	return true;
}

TArray<FWRCompanionState> UWRCrewSubsystem::GetSeatedCompanions() const
{
	TArray<FWRCompanionState> Result;
	for (const FWRCompanionState& State : Companions)
	{
		if (State.bInCar && State.bAlive)
		{
			Result.Add(State);
		}
	}
	return Result;
}

bool UWRCrewSubsystem::GetCompanionState(FName InCompanionId, FWRCompanionState& OutState) const
{
	for (const FWRCompanionState& State : Companions)
	{
		if (State.Id == InCompanionId)
		{
			OutState = State;
			return true;
		}
	}
	return false;
}

bool UWRCrewSubsystem::GetCompanionBySeat(int32 InSeatIndex, FWRCompanionState& OutState) const
{
	for (const FWRCompanionState& State : Companions)
	{
		if (State.bInCar && State.bAlive && State.SeatIndex == InSeatIndex)
		{
			OutState = State;
			return true;
		}
	}
	return false;
}

void UWRCrewSubsystem::AdjustTrust(FName InCompanionId, int32 InDelta)
{
	if (FWRCompanionState* Target = FindMutableCompanion(InCompanionId))
	{
		Target->Trust = FMath::Clamp(Target->Trust + InDelta, -3, 3);
		OnCrewUpdated.Broadcast();
	}
}

void UWRCrewSubsystem::AdjustHold(FName InCompanionId, int32 InDelta)
{
	FWRCompanionState* Target = FindMutableCompanion(InCompanionId);
	if (!Target || !Target->bAlive)
	{
		return;
	}

	const int32 PreviousHold = Target->Hold;
	Target->Hold = FMath::Clamp(Target->Hold + InDelta, 0, 4);
	Target->bIsHumming = (Target->Hold <= 2);

	if (Target->Hold < PreviousHold)
	{
		if (Target->Hold == 2)
		{
			OnSubtleSignTriggered.Broadcast(Target->Id, EWRSubtleSign::SoftHumming);
		}
		else if (Target->Hold == 1)
		{
			OnSubtleSignTriggered.Broadcast(Target->Id, EWRSubtleSign::NoCold);
		}
		else if (Target->Hold == 0)
		{
			OnSubtleSignTriggered.Broadcast(Target->Id, EWRSubtleSign::DoorReach);
		}
	}

	OnCrewUpdated.Broadcast();
}

void UWRCrewSubsystem::DiscoverAnchor(FName InCompanionId)
{
	if (FWRCompanionState* Target = FindMutableCompanion(InCompanionId))
	{
		Target->bAnchorKnown = true;
		OnCrewUpdated.Broadcast();
	}
}

bool UWRCrewSubsystem::FeedCompanion(FName InCompanionId)
{
	if (FoodRations <= 0)
	{
		return false;
	}

	FWRCompanionState* Target = FindMutableCompanion(InCompanionId);
	if (!Target || !Target->bAlive)
	{
		return false;
	}

	FoodRations -= 1;
	Target->Hunger = FMath::Max(0.f, Target->Hunger - 45.f);
	Target->Warmth = FMath::Min(100.f, Target->Warmth + 10.f);
	Target->Trust = FMath::Clamp(Target->Trust + 1, -3, 3);
	OnCrewUpdated.Broadcast();
	return true;
}

bool UWRCrewSubsystem::TreatCompanion(FName InCompanionId)
{
	if (MedicineUnits <= 0)
	{
		return false;
	}

	FWRCompanionState* Target = FindMutableCompanion(InCompanionId);
	if (!Target || !Target->bAlive)
	{
		return false;
	}

	MedicineUnits -= 1;
	Target->Health = FMath::Min(100.f, Target->Health + 40.f);
	Target->Trust = FMath::Clamp(Target->Trust + 1, -3, 3);
	OnCrewUpdated.Broadcast();
	return true;
}

void UWRCrewSubsystem::TickCrewFromCabin(float InDeltaSeconds, float InCabinTemperatureC, float InStormIntensity, bool bInIsNight)
{
	if (InDeltaSeconds <= 0.f)
	{
		return;
	}

	SubtleCueCooldown = FMath::Max(0.f, SubtleCueCooldown - InDeltaSeconds);
	bool bStateChanged = false;

	for (FWRCompanionState& State : Companions)
	{
		if (!State.bInCar || !State.bAlive)
		{
			continue;
		}

		// Warmth drifts down below 6C and recovers above 12C.
		const float PreviousWarmth = State.Warmth;
		if (InCabinTemperatureC < 6.f)
		{
			const float ColdFactor = FMath::Clamp((6.f - InCabinTemperatureC) / 20.f, 0.05f, 1.5f);
			State.Warmth = FMath::Max(0.f, State.Warmth - ColdFactor * 1.4f * InDeltaSeconds);
		}
		else if (InCabinTemperatureC > 12.f)
		{
			const float WarmFactor = FMath::Clamp((InCabinTemperatureC - 12.f) / 10.f, 0.1f, 1.f);
			State.Warmth = FMath::Min(100.f, State.Warmth + WarmFactor * 2.2f * InDeltaSeconds);
		}

		// Subtle detail: someone with Hold <= 1 stops shivering even when freezing.
		const bool bShouldShiver = (State.Warmth < 45.f) && (State.Hold >= 2);
		const bool bShouldHum = (State.Hold <= 2) && (bInIsNight || InStormIntensity > 0.65f);

		if (State.bIsShivering != bShouldShiver)
		{
			State.bIsShivering = bShouldShiver;
			bStateChanged = true;
			if (bShouldShiver && SubtleCueCooldown <= 0.f)
			{
				SubtleCueCooldown = 18.f;
				OnSubtleSignTriggered.Broadcast(State.Id, EWRSubtleSign::Shivering);
			}
		}

		if (State.bIsHumming != bShouldHum)
		{
			State.bIsHumming = bShouldHum;
			bStateChanged = true;
			if (bShouldHum && SubtleCueCooldown <= 0.f)
			{
				SubtleCueCooldown = 25.f;
				OnSubtleSignTriggered.Broadcast(State.Id, EWRSubtleSign::SoftHumming);
			}
		}

		if (FMath::Abs(PreviousWarmth - State.Warmth) > 0.5f)
		{
			bStateChanged = true;
		}
	}

	if (bStateChanged)
	{
		OnCrewUpdated.Broadcast();
	}
}

void UWRCrewSubsystem::EmitDialogueLine(FName InSpeakerId, const FText& InLine)
{
	OnCompanionDialogue.Broadcast(InSpeakerId, InLine);
}

void UWRCrewSubsystem::SetStoryFlag(FName InFlag, bool bInValue)
{
	if (InFlag.IsNone())
	{
		return;
	}
	if (bInValue)
	{
		StoryFlags.Add(InFlag);
	}
	else
	{
		StoryFlags.Remove(InFlag);
	}
}

bool UWRCrewSubsystem::HasStoryFlag(FName InFlag) const
{
	return StoryFlags.Contains(InFlag);
}

UWRGame* UWRCrewSubsystem::GetRulesEngine()
{
	if (!RulesEngine)
	{
		if (!LoadedData.IsValid())
		{
			FString LoadErr;
			LoadedData = UWRGame::LoadData(UWRGame::DefaultDataDir(), LoadErr);
			if (!LoadedData.IsValid())
			{
				UE_LOG(LogWhiteout, Warning, TEXT("WRCrewSubsystem: Could not load full rules data: %s"), *LoadErr);
				return nullptr;
			}
		}
		RulesEngine = NewObject<UWRGame>(this);
		RulesEngine->NewRun(LoadedData, 1, TEXT("wreck"));
	}
	return RulesEngine;
}
