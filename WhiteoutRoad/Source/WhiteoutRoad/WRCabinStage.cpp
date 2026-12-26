// The people in the car as the director knows them: who sits where, who speaks, and what FWRCabin makes of it handed on to
// bodies, faces and the car itself. How they behave is WRCabin.cpp; how they are is data/cabin.json.

#include "WRDirector.h"
#include "WhiteoutRoad.h"
#include "WRAudio.h"
#include "WRPoseAnim.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Misc/Paths.h"

void AWRDirector::CabinSays(const FString& Who, const FString& Text, float Length)
{
	CabinSaid.Who = Who; ++CabinSaid.Line; CabinSaid.Age = 0.f; CabinSaid.Length = Length; CabinSaid.Loud = 0.f;
	CabinSaid.bAsks = Text.EndsWith(TEXT("?")); CabinSaid.bHot = Text.Contains(TEXT("!"));
}

void AWRDirector::CabinScreen()
{
	// what frightened them is not over with the answer: it lasts through the page that tells what came of it
	const FWRScreen& S = Game->GetScreen();
	const FString Page = S.Title + TEXT("|") + (S.Paras.Num() ? S.Paras[0] : FString());
	if (IsTenseChoice()) { CabinFear = 2; }
	else if (Page != CabinPage && CabinFear > 0) { --CabinFear; }
	CabinPage = Page;
}

bool AWRDirector::IsCabinView() const
{
	if (FocusId.IsEmpty() || Seq.IsValid() || bWalking || !bLookReal || !RealCar || !RealSeats.Num() || CurStage == TEXT("bus_wreck") || Tune(TEXT("cabin.inside"), 0.f) < 0.5f) { return false; }
	const USceneComponent* Fig = Figures.FindRef(FocusId);
	return Fig && Fig->GetAttachParent() == CarRoot;
}

/**
 * The wheels stay on the road while the body rocks on its springs. They are modelled where they sit in the car, so they turn about their own middle, and the front
 * ones steer. Ride: how the body has moved against where the car is; Flat: the part of it that the wheels go along with. Rolled: cm. Steer: degrees to the right.
 */
void AWRDirector::TurnWheels(USceneComponent* Car, const FTransform& Ride, const FTransform& Flat, float Rolled, float Steer)
{
	if (!Car) { return; }
	const FTransform Back = Ride.Inverse();
	for (USceneComponent* Part : Car->GetAttachChildren())
	{
		const UStaticMeshComponent* Wheel = Cast<UStaticMeshComponent>(Part);
		const UStaticMesh* Mesh = Wheel ? Wheel->GetStaticMesh() : nullptr;
		if (!Mesh || !Mesh->GetName().StartsWith(TEXT("SM_Wheel_"))) { continue; }
		const FBoxSphereBounds Bounds = Mesh->GetBounds();
		const float Turned = FMath::Fmod(Rolled / FMath::Max(20.f, (float)Bounds.BoxExtent.Z), 2.f * PI);
		const bool bFront = Mesh->GetName().StartsWith(TEXT("SM_Wheel_Front"));
		const FTransform Spin = FTransform(-Bounds.Origin) * FTransform(FQuat(FVector(0, 1, 0), Turned)) * FTransform(FRotator(0, bFront ? Steer : 0.f, 0)) * FTransform(Bounds.Origin);
		Part->SetRelativeTransform(Spin * Flat * Back);
	}
}

void AWRDirector::TickCabin(float Dt)
{
	if (!bCabinRead)
	{
		bCabinRead = true;
		FWRJ J;
		if (FWRJ::Load(FPaths::Combine(UWRGame::DefaultDataDir(), TEXT("cabin.json")), J))
		{
			for (const FString& Id : TArray<FString>(J[TEXT("people")].Keys))
			{
				const FWRJ& P = J[TEXT("people")][Id];
				const auto Num = [&](const TCHAR* Key) { return (float)(P.Has(Key) ? P[Key].N() : J[TEXT("default")][Key].N()); };
				FWRSeatNature N;
				N.Energy = Num(TEXT("energy")); N.TalkHands = Num(TEXT("talkHands")); N.Fidget = Num(TEXT("fidget")); N.Window = Num(TEXT("window")); N.Lap = Num(TEXT("lap")); N.bBroad = P[TEXT("broad")].B();
				const FString Habit = P[TEXT("habit")].S();
				N.Habit = Habit == TEXT("heavy") ? EWRHabit::Heavy : Habit == TEXT("small") ? EWRHabit::Small : Habit == TEXT("exact") ? EWRHabit::Exact : Habit == TEXT("fingers") ? EWRHabit::Fingers : EWRHabit::Open;
				CarFolk.SetNature(Id, N);
			}
		}
		else { UE_LOG(LogWhiteout, Warning, TEXT("Cabin: data/cabin.json could not be read, everybody in the car behaves alike.")); }
	}
	if (Dt <= 0.f) { return; } // frozen
	CabinSaid.Age += Dt;
	if (!CabinSaid.Who.IsEmpty() && CabinSaid.Age > CabinSaid.Length) { CabinQuiet(); }

	const bool bCar = CarRoot && RealCar && RealSeats.Num() && !bWalking && bLookReal && IsRealStage(CurStage);
	// in a film it can be the car itself that is moved
	const FVector Place = CarRoot ? CarRoot->GetComponentLocation() : FVector::ZeroVector;
	const double Speed = FVector::Dist(Place, CabinPlace) / Dt;
	CabinPlace = Place;
	const bool bDriven = Seq.IsValid() && Speed > 60.0 && Speed < 6000.0;
	const bool bMoving = bCar && (bDriven || (CurStage == TEXT("car_interior") && (Seq.IsValid() ? bSeqScroll : !IsParked())));
	FWRCabinDial Dial;
	Dial.Life = Tune(TEXT("cabin.life"), 1.f); Dial.Look = Tune(TEXT("cabin.look"), 1.f); Dial.Hands = Tune(TEXT("cabin.hands"), 1.f); Dial.Idle = Tune(TEXT("cabin.idle"), 1.f); Dial.Road = Tune(TEXT("cabin.road"), 1.f);

	// ----- the car on its springs, and everybody in it
	CabinRide = FMath::FInterpConstantTo(CabinRide, bMoving ? 1.f : 0.f, Dt, 0.8f);
	const FWRRide R = FWRCabin::RideAt(Clock);
	const float Rock = CabinRide * Dial.Road;
	// what it does because of the way it is driven. Where the road goes by and the car stands still there is nothing of that, only the road
	if (CarRoot) { CarSprings.Tick(FVector2D(Place.X, Place.Y), (float)CarRoot->GetComponentRotation().Yaw, Dt); }
	const float Drives = Dial.Road * Tune(TEXT("cabin.springs"), 1.f), Felt = Dial.Road > 0.f ? Drives / Dial.Road : 0.f;
	const float Skids = CurStage == TEXT("car_interior") ? R.Slip * Rock : 0.f; // on a road that somebody drives in a scene, the tail follows the bends and nothing else
	const float Steer = CarSprings.Steer * Felt - Skids; // against the slide
	CarFolk.Feel(CarSprings.Forward * Felt, CarSprings.Right * Felt, Steer, CurStage == TEXT("car_interior") ? CabinRide : 0.f);
	// it slides round about its front wheels: they hold, the tail does not
	const float Slid = Skids + CarSprings.Slip * Drives;
	const FTransform Slides = FTransform(FVector(-145, 0, 0)) * FTransform(FRotator(0, Slid, 0), FVector(145, 0, 0));
	const FTransform Ride = FTransform(FRotator(R.Pitch * Rock + CarSprings.Pitch * Drives, 0, R.Roll * Rock + 0.33f * Skids + CarSprings.Roll * Drives), FVector(0, 0, R.Up * Rock)) * Slides;
	CarRide = RealCar ? Ride : FTransform::Identity;
	if (RealCar)
	{
		RealCar->SetRelativeTransform(Ride);
		// the wheels stay on the road: only what stands on the springs rocks
		if (bMoving && !bDriven) { CarSprings.Rolled += 1400.f * Dt; } // the road goes by under them
		TurnWheels(RealCar, Ride, Slides, CarSprings.Rolled, Steer);
	}

	TArray<FWRSeated> People;
	TArray<USkeletalMeshComponent*> Bodies;
	for (const TPair<FString, TObjectPtr<USceneComponent>>& Fig : Figures)
	{
		USceneComponent* C = Fig.Value;
		USkeletalMeshComponent* Base = bCar && C ? RealBase.FindRef(Fig.Key).Get() : nullptr;
		if (!Base || !C->IsVisible() || C->GetAttachParent() != CarRoot || IsActing(Fig.Key) || !CabinSeat.Contains(Fig.Key) || !Cast<UWRSitAnim>(Base->GetAnimInstance())) { continue; }
		const float Hips = RealHips(Base);
		const FTransform Seat(CarSeat(CabinSeat[Fig.Key]) - FVector(0, 0, Hips));
		C->SetRelativeTransform(Seat * Ride);
		FWRSeated P;
		P.Who = Fig.Key;
		P.Eyes = Seat.GetLocation() + FVector(5.f, 0, Hips * 1.73f);
		P.bDrives = Fig.Key == TEXT("player") && bRealDriving;
		P.bAsleep = Game && !Hold.bAlarm && Hold.Drive == 0 && Game->IsAsleep(Fig.Key);
		CabinEyes.Add(P.Who, P.Eyes);
		Cast<UWRSitAnim>(Base->GetAnimInstance())->Rest(P.bAsleep, false);
		People.Add(P); Bodies.Add(Base);
	}

	for (FWRSeated& P : People)
	{
		// the window belongs to whoever sits outermost in the row
		bool bOutermost = FMath::Abs(P.Eyes.Y) >= 20.0;
		for (const FWRSeated& O : People)
		{
			if (O.Who == P.Who || FMath::Abs(O.Eyes.X - P.Eyes.X) > 45.0) { continue; }
			const double Off = O.Eyes.Y - P.Eyes.Y;
			if (FMath::Abs(Off) < 60.0) { P.bBeside[Off < 0.0 ? 0 : 1] = true; }
			if (Off * P.Eyes.Y > 0.0) { bOutermost = false; }
		}
		P.Window = !bOutermost ? 0.f : P.Eyes.Y < 0.0 ? -1.f : 1.f;
	}

	FWRSpoken Said = CabinSaid;
	if (!Said.Who.IsEmpty())
	{
		// without a recording the body still goes along with the words: about four of them a second
		Said.Loud = Talk.IsValid() && TalkWho == Said.Who ? TalkLoud(Said.Who) : 0.7f * FMath::Max(0.f, FMath::Sin(Said.Age * 12.5f)) * (0.6f + 0.4f * FMath::Sin(Said.Age * 2.9f + 1.f));
		if (Said.Who == TEXT("radio") && bCar) { Said.bVoiceSeen = true; Said.Voice = RealSeats[0] + FVector(62.f, -RealSeats[0].Y, 22.f); }
		bool bHere = Said.bVoiceSeen;
		for (const FWRSeated& P : People) { bHere = bHere || P.Who == Said.Who; }
		if (!bHere) { Said.Who.Reset(); } // out there somewhere, or words on the page
	}
	CarFolk.Tick(Dt, Clock, People, Said, bMoving, bTenseShot || Hold.bMen || CabinFear > 0, Dial);

	TSet<FString> Now;
	const auto Eyes = [this](const FString& Who, bool bOn, const FWRSeatAct& A)
	{
		const TArray<TWeakObjectPtr<USkeletalMeshComponent>>* Heads = RealFaces.Find(Who);
		if (!Heads) { return; }
		for (const TWeakObjectPtr<USkeletalMeshComponent>& H : *Heads) { if (UWRFaceAnim* F = H.IsValid() ? Cast<UWRFaceAnim>(H->GetAnimInstance()) : nullptr) { F->Live(bOn, A.EyeYaw, A.EyePitch, A.Blink); } }
	};
	for (int32 i = 0; i < People.Num(); ++i)
	{
		const FWRSeatAct* A = CarFolk.Act(People[i].Who);
		if (!A) { continue; }
		Cast<UWRSitAnim>(Bodies[i]->GetAnimInstance())->Live(*A);
		Eyes(People[i].Who, true, *A);
		Now.Add(People[i].Who);
	}
	for (const FString& Who : CabinLive)
	{
		// out of the car: whoever sits down by the fire next sits still, with their own eyes
		if (Now.Contains(Who)) { continue; }
		Eyes(Who, false, FWRSeatAct()); CabinEyes.Remove(Who);
		if (UWRSitAnim* Sit = RealBase.FindRef(Who) ? Cast<UWRSitAnim>(RealBase.FindRef(Who)->GetAnimInstance()) : nullptr) { Sit->Live(FWRSeatAct()); }
	}
	CabinLive = Now;
}
