// Where people are on a stage and how they hold themselves there: which spot is whose, who sits, kneels, lies or stands
// apart, and how somebody turns to somebody else. Only for the realistic people; what a spot asks for is data/scenes.json.

#include "WRDirector.h"
#include "WhiteoutRoad.h"
#include "WRAudio.h"
#include "WRPoseAnim.h"
#include "Components/SkeletalMeshComponent.h"

// ------------------------------------------------------------------ which place a screen shows

FString AWRDirector::StageFor(const FString& Raw) const
{
	const FString Stage = Stages.Contains(Raw) ? Raw : FString(TEXT("roadside"));
	const FString Phase = Game->GetPhase();
	if (Phase == TEXT("opening"))
	{
		// an opening with a realistic place of its own plays there until the first morning
		const FString* Own = Stage == Game->GetOpening()[TEXT("stage")].S() ? OpeningStages.Find(Game->GetOpeningId()) : nullptr;
		if (const FSceneLook* Room = Own ? OpeningRoom() : nullptr)
		{
			// a room is left for good when they go to the car, when the opening's choice has been made, or already when it is put to them outside
			const bool bOut = Game->IsAtCar() || (Room->Until != TEXT("car") && Game->HasCar())
				|| (Room->Until == TEXT("dilemma") && Game->GetScreen().Title == Game->GetOpening()[TEXT("dilemma")][TEXT("title")].S());
			if (bOut) { return Stages.Contains(Room->Then) ? Room->Then : Stage; }
		}
		return Own ? *Own : Stage;
	}
	if (const FString Set = StopSetNow(); !Set.IsEmpty()) { return Set; } // an event with a place of its own
	if (Phase != TEXT("night")) { return Stage; }
	// where they chose to sleep is what is seen: the fire burns only if they lit one
	const bool bInCar = Stage == TEXT("car_interior");
	const FString* Night = bInCar ? NightStages.Find(TEXT("car")) : (Stage == TEXT("campfire") ? NightStages.Find(Game->GetCamp()) : nullptr);
	return Night && RealSets.Contains(*Night) ? *Night : Stage;
}

const AWRDirector::FSceneLook* AWRDirector::OpeningRoom(FString* OutStage) const
{
	const FString* Own = Game ? OpeningStages.Find(Game->GetOpeningId()) : nullptr;
	const FSceneLook* Room = Own && RealSets.Contains(*Own) ? SceneLooks.Find(*Own) : nullptr;
	if (!Room || Room->Until.IsEmpty()) { return nullptr; }
	if (OutStage) { *OutStage = *Own; }
	return Room;
}

/** The sounds of a place that come back: somebody knocking under the floor for as long as nobody has let them out. */
void AWRDirector::TickCalls()
{
	FSceneLook* Look = !Seq.IsValid() && Audio && Game && !bWalking ? SceneLooks.Find(CurStage) : nullptr;
	if (!Look || !IsRealStage(CurStage)) { return; }
	for (FSceneLook::FCall& C : Look->Calls)
	{
		if (!C.Who.IsEmpty() && !Game->IsPinned(C.Who)) { continue; }
		if (C.Next < 0.f || C.Next > Clock + 1.4f * FMath::Max(C.First, C.Every) || C.Next < Clock - 5.f) { C.Next = Clock + C.First; }
		if (Clock < C.Next) { continue; }
		Audio->PlayOnce(C.Sound, C.Vol);
		C.Next = Clock + C.Every * FMath::FRandRange(0.75f, 1.35f);
	}
}

bool AWRDirector::HasStopped() const
{
	if (!Game || Game->GetPhase() != TEXT("road")) { return true; }
	return Game->GetSeenEvents().Num() && Game->GetSeenEvents().Last() == TEXT("x_empty_tank") && Game->GetScreen().Title != TEXT("The road") && Game->GetScreen().Title != TEXT("Something ahead");
}

bool AWRDirector::IsParked() const { return Game && CurStage == TEXT("car_interior") && (Hold.Drive < 0 || (Hold.Drive == 0 && HasStopped())); }

bool AWRDirector::ShowsCar() const
{
	const FSceneLook* Look = IsRealStage(CurStage) ? SceneLooks.Find(CurStage) : nullptr;
	return Game->HasCar() && !(Look && !Look->Until.IsEmpty());
}

bool AWRDirector::SomebodyNew() const
{
	if (!IsRealStage(CurStage) || !RealSets.Contains(CurStage) || Stages[CurStage].bSeated) { return false; }
	const FSceneLook* Look = SceneLooks.Find(CurStage);
	const TArray<FString> Present = Game->GetPresentCompanions();
	for (const FString& Id : Game->GetAllCompanionIds())
	{
		const USceneComponent* Fig = Figures.FindRef(Id);
		if (!Fig) { continue; }
		if (Look && Look->Only.Num() && !Look->Only.Contains(Id)) { continue; }
		// lost in a place that keeps no bodies: gone in the black, not on the click
		if (!Present.Contains(Id)) { if (Look && Look->bNoBodies && Fig->IsVisible()) { return true; } continue; }
		if (Game->IsPinned(Id)) { continue; }
		const FStaged* P = Staged.Find(Id);
		if (!Fig->IsVisible() || (P && P->bCaught)) { return true; }
	}
	return false;
}

void AWRDirector::FitToCar(const FString& Stage)
{
	const FSceneLook* Look = SceneLooks.Find(Stage);
	if (!Look || !Stages.Contains(Stage)) { return; }
	for (const FSceneLook::FOwn& O : Look->Owns)
	{
		if (Game && Game->HasCar() && Game->GetCarId() == O.Id) { Stages[Stage].CarPos = O.At; Stages[Stage].CarYaw = O.Yaw; }
	}
	if (!Look->bLong) { return; }
	const int32 k = RealCar && WreckArt[TEXT("vehicles")][RealCarId][TEXT("lamp")][0].N() > 400.0 ? 1 : 0; // the lamps are at the front
	FWRStageDef& D = Stages[Stage];
	D.CarPos = Look->CarAt[k]; D.CarYaw = Look->CarTurn[k]; D.Shots = Look->ShotsFor[k];
}

// ------------------------------------------------------------------ whose spot is whose

int32 AWRDirector::SpotOf(const FString& Who)
{
	const int32 Count = Stages.Contains(CurStage) ? Stages[CurStage].Spots.Num() : 0;
	const int32 Index = Game->GetAllCompanionIds().IndexOfByKey(Who);
	if (Count == 0 || Index == INDEX_NONE) { return INDEX_NONE; }
	if (Game->GetPhase() == TEXT("opening") || !IsRealStage(CurStage)) { return Index % Count; } // everybody is there, and the acted intros end on these spots
	if (SpotStage != CurStage) { SpotStage = CurStage; SpotTaken.Reset(); }
	if (const int32* Have = SpotTaken.Find(Who)) { return *Have; }
	// whoever is gone, and does not lie there, leaves their place to others
	const TArray<FString> Present = Game->GetPresentCompanions();
	for (auto It = SpotTaken.CreateIterator(); It; ++It) { if (!Present.Contains(It.Key()) && !FigDown.Contains(It.Key())) { It.RemoveCurrent(); } }
	// the first spots are the best seen, so they go to those who are there, not to names from the list
	int32 Spot = 0;
	for (; Spot < Count; ++Spot)
	{
		bool bFree = true;
		for (const TPair<FString, int32>& T : SpotTaken) { bFree = bFree && T.Value != Spot; }
		if (bFree) { break; }
	}
	Spot %= Count;
	SpotTaken.Add(Who, Spot);
	return Spot;
}

/** Tells a person who has just been put on their feet what their spot asks of them. */
void AWRDirector::StageReal(const FString& Who, USceneComponent* Fig, bool bNewPlace)
{
	if (!Fig || !IsRealStage(CurStage)) { return; }
	const FSceneLook* Look = SceneLooks.Find(CurStage);
	FStaged& P = Staged.FindOrAdd(Who);
	if (bNewPlace) { P = FStaged(); }
	const bool bWasLying = P.bLie;
	P.bLie = P.bDead = P.bFace = P.bSeat = P.bCaught = P.bMirror = false; P.Move.Reset(); P.MoveAt = -1.f; P.HeadYaw = 0.f;
	const auto ReadHead = [&]()
	{
		if (P.MoveAt < 0.f) { return; }
		if (const TSharedPtr<FWRMove, ESPMode::ThreadSafe> M = RealMove(P.Move); M.IsValid()) { P.HeadYaw = (float)M->At(FWRMove::Head, P.MoveAt).Y * (P.bMirror ? -1.f : 1.f); }
	};
	if (Look && Look->bPinned && Game->IsPinned(Who))
	{
		// caught under something, propped up on one elbow: the last picture of the intro, held
		const FRotator Turn(Look->PinnedPitch, Look->PinnedYaw, 0);
		const FVector Hips = Look->bPinnedSeat ? Turn.RotateVector(FVector(0, 0, RealHips(RealBase.FindRef(Who)))) : FVector::ZeroVector;
		Fig->SetRelativeLocationAndRotation(Stages[CurStage].Origin + Look->PinnedAt - Hips, Turn);
		P.bLie = P.bCaught = true; P.bFresh = false; P.bSeat = Look->bPinnedSeat;
		if (P.bSeat) { return; }
		P.Move = TEXT("pinned_wave");
		if (!Look->PinnedMove.IsEmpty()) { P.Move = Look->PinnedMove; P.MoveAt = Look->PinnedMoveAt; }
		else if (const TSharedPtr<FWRMove, ESPMode::ThreadSafe> M = RealMove(P.Move); M.IsValid()) { P.MoveAt = M->Length - 0.01f; }
		ReadHead();
		return;
	}
	if (Look && Look->bPlayerSeat && Who == TEXT("player"))
	{
		Fig->SetRelativeLocationAndRotation(Stages[CurStage].Origin + Look->PlayerSeatAt - Look->PlayerSeatRot.RotateVector(FVector(0, 0, RealHips(RealBase.FindRef(Who)))), Look->PlayerSeatRot);
		P.bLie = P.bSeat = true; P.bFresh = false;
		return;
	}
	if (bWasLying) { P.bFresh = true; }
	const int32 Spot = Look && Who != TEXT("player") ? SpotOf(Who) : INDEX_NONE;
	if (Spot != INDEX_NONE && !Hold.bAlarm) // whatever they were doing, they have got up from it
	{
		if (const FString* Move = Look->Moves.Find(Spot)) { P.Move = *Move; if (const float* At = Look->MoveAts.Find(Spot)) { P.MoveAt = *At; } }
		P.bMirror = Look->Mirrors.Contains(Spot);
		if (const float* Face = Look->Faces.Find(Spot)) { P.bFace = true; P.Face = *Face; }
		if (const FRotator* Lean = Look->Leans.Find(Spot)) { Fig->SetRelativeRotation(*Lean); P.bLie = true; P.bFresh = false; }
		ReadHead();
	}
	// whoever is hurt holds it, whatever their usual way of standing is
	if (P.Move.IsEmpty() && FigHurt.Contains(Who)) { P.Move = TEXT("hold_arm"); }
}

/** Somebody who has died on this stage: on their back in the snow, and quite still. */
void AWRDirector::LieDead(const FString& Who, USceneComponent* Fig, float Yaw)
{
	FVector At = Fig->GetRelativeLocation();
	const FSceneLook* Look = SceneLooks.Find(CurStage);
	if (Look && Look->Sits.Contains(SpotOf(Who))) { At += (At - Stages[CurStage].Origin - Stages[CurStage].PlayerSpot).GetSafeNormal2D() * 120.f; } // beside the seat, not on it
	Fig->SetRelativeLocationAndRotation(FVector(At.X, At.Y, Stages[CurStage].Origin.Z), FRotator(0, Yaw, 0));
	FStaged& P = Staged.Add(Who, FStaged());
	P.Move = TEXT("lie_dead"); P.MoveAt = 0.f;
	P.bLie = P.bDead = true; P.bFresh = false;
}

// ------------------------------------------------------------------ turning to somebody

void AWRDirector::TurnReal(const FString& Who, USceneComponent* Fig, float Aim, float Dt)
{
	FStaged& P = Staged.FindOrAdd(Who);
	if (P.bLie) { return; }
	const auto Put = [Fig](float Yaw) { Fig->SetRelativeRotation(FRotator(0, Yaw, 0)); };
	if (P.bFresh)
	{
		// the first moment on a stage, while the picture is still black
		P.bFresh = false; P.Look = 0.f; P.Wait = 0.f; P.TurnT = -1.f;
		Put(P.bFace ? P.Face : Aim);
		return;
	}
	const float Now = Fig->GetRelativeRotation().Yaw;
	const float Off = FRotator::NormalizeAxis(Aim - Now);
	if (P.TurnT >= 0.f)
	{
		P.TurnT += Dt;
		const float U = FMath::Clamp(P.TurnT / P.TurnLength, 0.f, 1.f), Body = P.From + P.By * FMath::SmoothStep(0.f, 1.f, U);
		Put(Body);
		P.Look -= FRotator::NormalizeAxis(Body - Now); // the eyes stay where they are while the body comes round under them
		// each foot is lifted, turned in the air and set down: first the one on the side they turn to, then the other
		const int32 First = P.By > 0.f ? 1 : 0;
		for (int32 f = 0; f < 2; ++f)
		{
			float Foot = 0.f, Lift = 0.f;
			for (int32 k = (f == First ? 0 : 1); k < P.Steps; k += 2)
			{
				const float S = FMath::Clamp(U * P.Steps - k, 0.f, 1.f), To = FMath::Min(1.f, (k + 2.f) / P.Steps);
				Foot = FMath::Lerp(Foot, To, FMath::SmoothStep(0.f, 1.f, S));
				if (S > 0.f && S < 1.f) { Lift = 7.f * FMath::Sin(S * PI); }
			}
			P.FootTurn[f] = FRotator::NormalizeAxis(P.From + P.By * Foot - Body);
			P.FootLift[f] = Lift;
		}
		if (U >= 1.f) { P.TurnT = -1.f; P.FootTurn[0] = P.FootTurn[1] = P.FootLift[0] = P.FootLift[1] = 0.f; }
	}
	else if (!P.bFace && FMath::Abs(Off) > 45.f)
	{
		P.Wait += Dt; // the head has gone there first
		if (P.Wait > 0.6f)
		{
			P.Wait = 0.f; P.TurnT = 0.f; P.From = Now; P.By = Off;
			P.Steps = 2 * FMath::Max(1, FMath::CeilToInt32(FMath::Abs(Off) / 80.f));
			P.TurnLength = 0.55f * P.Steps;
		}
	}
	else { P.Wait = 0.f; }
	// somebody who keeps facing one way still glances round, but not at what is behind them
	// hands that are busy with something keep the shoulders where they are: only a small look
	const float Most = P.MoveAt >= 0.f ? 28.f : 58.f;
	const float Want = P.bFace && FMath::Abs(Off) > 100.f ? 0.f : FMath::Clamp(Off, -Most, Most);
	const float Rest = P.bFace && FMath::Abs(Off) > 100.f ? Want : FMath::Clamp(FRotator::NormalizeAxis(Aim - Fig->GetRelativeRotation().Yaw), -Most, Most);
	P.Look = FMath::FInterpTo(P.Look, Rest, Dt, 3.f);
}

void AWRDirector::HoldStaged(const FString& Who, FWRMoveState& St)
{
	const FStaged* P = Staged.Find(Who);
	if (!P) { return; }
	St.Look = P->Look;
	for (int32 f = 0; f < 2; ++f) { St.FootTurn[f] = P->FootTurn[f]; St.FootLift[f] = P->FootLift[f]; }
	if (P->Move.IsEmpty()) { return; }
	if (const TSharedPtr<FWRMove, ESPMode::ThreadSafe> M = RealMove(P->Move); M.IsValid())
	{
		St.Hold = M;
		St.bHoldMirror = P->bMirror;
		St.HoldWeight = 1.f;
		if (P->MoveAt >= 0.f) { St.HoldTime = P->MoveAt; }
	}
	if (P->bDead) { St.Clock = 0.f; } // no breath, no shiver
}
