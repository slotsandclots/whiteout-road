// The night watch on foot: the part of the director that lets the player walk the camp at night.
// What is where and what happens is WRWatchSim.h (no engine in it, so tools/watch can play it), what comes of it is UWRGame::NightWatch
// with hold.watch in config.json. This file builds the camp, hands in the keys, and shows and sounds what the simulation says.

#include "WRDirector.h"
#include "WhiteoutRoad.h"
#include "SWRHud.h"
#include "WRAudio.h"
#include "WRPoseAnim.h"
#include "WRWatchSim.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"

/** Everything the watch has on the set. It is there only while the player is on it. */
struct FWRVigil
{
	struct FSomebody
	{
		FString Id;
		TWeakObjectPtr<USceneComponent> At;
		TWeakObjectPtr<USkeletalMeshComponent> Body;
		float Phase = 0.f;
	};
	FWRWatchSim Sim;
	TArray<FSomebody> Asleep, Others;
	/** Whoever gets up. By the fire it is the one who lies there; in the car a second one, who stands beside it. */
	FSomebody Up;
	FSomebody Helper;
	float Awake = 0.f; // 0 they lie there, 1 on their feet
	float BedYaw = 0.f; // how whoever gets up lay, and lies down again
	TWeakObjectPtr<USceneComponent> Fire, OldFire, Armful;
	TArray<TWeakObjectPtr<USceneComponent>> Flames;
	TArray<FVector> FlameSize;
	TWeakObjectPtr<UPointLightComponent> FireLight;
	TWeakObjectPtr<USpotLightComponent> Torch;
	TArray<TWeakObjectPtr<UStaticMeshComponent>> Prints;
	float FireBase = 15.f, TorchBase = 130.f, OutFor = 0.f, Told = 0.f;
	bool bTorch = false, bDog = false, bEnds = false;
	int32 Barked = 0;
	FName Hums;
	FString Warning;
};

namespace
{
	const FLinearColor VgSnow(0.80f, 0.84f, 0.92f), VgWood(0.16f, 0.09f, 0.05f), VgPrint(0.16f, 0.19f, 0.27f), VgCloth(0.05f, 0.055f, 0.07f);

	FVector VgAt(const FVector2D& P, float Z = 0.f) { return FVector(P.X, P.Y, Z); }

	/** Eyes shut, all the way at 1. At 0 the face looks after itself again. */
	void VgEyes(USkeletalMeshComponent* Body, float Shut)
	{
		if (!Body) { return; }
		TArray<USceneComponent*> Parts; Body->GetChildrenComponents(true, Parts);
		for (USceneComponent* P : Parts)
		{
			USkeletalMeshComponent* Head = Cast<USkeletalMeshComponent>(P);
			if (UWRFaceAnim* Face = Head ? Cast<UWRFaceAnim>(Head->GetAnimInstance()) : nullptr) { Face->Live(Shut > 0.f, 0.f, 0.f, Shut); }
		}
	}

	void VgPose(USkeletalMeshComponent* Body, const FWRMoveState& St)
	{
		if (UWRMoveAnim* Anim = Body ? Cast<UWRMoveAnim>(Body->GetAnimInstance()) : nullptr) { Anim->Set(St); }
	}
}

void AWRDirector::BeginVigil()
{
	if (!Game || bWalking || IsBusy() || Game->GetScreen().Type != EWRScreenType::Watch) { return; }
	if (DebugPanel.IsValid()) { ToggleDebug(); } // or the watch would stand still behind the menu
	const FWRScreen S = Game->GetScreen();
	const FWRJ& W = Data->Config[TEXT("hold")][TEXT("watch")];
	const FWRJ& J = W[TEXT("play")];
	const auto Num = [&J](const TCHAR* Key, float Else) { return J.Has(Key) ? (float)J[Key].N() : Else; };
	FWRWatchNumbers N;
	N.Seconds = Num(TEXT("seconds"), N.Seconds); N.UpFrom = Num(TEXT("upFrom"), N.UpFrom); N.UpTo = Num(TEXT("upTo"), N.UpTo);
	N.Walk = Num(TEXT("walk"), N.Walk); N.Run = Num(TEXT("run"), N.Run); N.Far = Num(TEXT("far"), N.Far); N.Pace = Num(TEXT("pace"), N.Pace); N.StrayPace = Num(TEXT("strayPace"), N.StrayPace);
	N.Burn = Num(TEXT("burn"), N.Burn); N.Wood = Num(TEXT("wood"), N.Wood); N.Cold = Num(TEXT("cold"), N.Cold); N.Torch = Num(TEXT("torch"), N.Torch); N.Prints = Num(TEXT("prints"), N.Prints); N.Near = Num(TEXT("near"), N.Near);

	Vigil = MakeShared<FWRVigil>();
	FWRVigil& V = *Vigil;
	const EWRWatchMode Mode = S.WatchMode == TEXT("fire") ? EWRWatchMode::Fire : S.WatchMode == TEXT("pipe") ? EWRWatchMode::Pipe : EWRWatchMode::None;
	const bool bRoom = CurStage == TEXT("cabin") || CurStage == TEXT("town_street");
	const bool bInCar = !bRoom && Mode != EWRWatchMode::Fire && Game->HasCar();
	// the car as it really is, and everybody on their own side of it. Whoever was given something to sleep, or is locked in, lies here too
	TArray<FString> Sleepers = S.WatchSleepers;
	const TArray<FString> Party = Game->GetPartyIds();
	for (const FString& Id : Party) { if (Id != TEXT("player") && Id != S.WatchHelper) { Sleepers.AddUnique(Id); } }
	FWRWatchSim::FCar Its;
	if (Game->HasCar())
	{
		FVector Driver; bool bTall = false;
		MeasureCar(IsRealStage(CurStage), Its.Front, Its.Back, Driver, bTall);
		Its.Front += 10.f; Its.Back -= 10.f;
		if (bTall) { Its.Half = 130.f; }
		for (const FString& Id : Sleepers) { const FVector Seat = CarSeat(Party.IndexOfByKey(Id) + 1); Its.Seats.Add(FVector2D(Seat.X, Seat.Y)); }
	}
	V.Sim.Setup(N, Mode, bInCar, Its, bRoom, Sleepers, S.WatchLow, S.WatchUp, S.bWatchStray, !S.WatchHelper.IsEmpty(), S.WatchWind, S.WatchSeed);
	if (!Game->HasCar()) { V.Sim.Car = FVector2D(1.e6, 1.e6); }
	V.FireBase = Num(TEXT("fireLight"), 15.f); V.TorchBase = Num(TEXT("torchLight"), 130.f);
	V.bDog = S.bWatchDog;
	V.Hums = TEXT("hum_man");
	const FWRJ& Hums = W[TEXT("hum")];
	for (int32 i = 0; i < Hums.Keys.Num(); ++i) { for (const FWRJ& Who : Hums.Vals[i].Arr) { if (Who.S() == S.WatchUp) { V.Hums = *Hums.Keys[i]; } } }
	V.OldFire = CampFire;

	bWalking = true;
	BuildVigil();
	WalkPos = V.Sim.Pos;
	WalkYaw = FWRWatchSim::YawOf(FVector2D(0, 0) - WalkPos); WalkPitch = -6.f;
	WalkClock = 0.f; WalkBob = 0.f;
	WalkHud = FWRWalkHud();
	WalkHud.bWatch = true;
	WalkHud.SiteLabel = S.Title;
	WalkHud.Hint = W[TEXT("hint")].S().Replace(TEXT("# "), TEXT(""));

	// whoever sleeps in the car sits in it; by the fire there is somebody of the watch's own for each of them, and these are put away
	if (CarRoot)
	{
		CarRoot->SetWorldLocationAndRotation(SiteOrigin() + VgAt(V.Sim.Car), FRotator::ZeroRotator);
		CarRoot->SetVisibility(Game->HasCar(), true);
	}
	for (const TPair<FString, TObjectPtr<USceneComponent>>& Fig : Figures)
	{
		if (!Fig.Value) { continue; }
		const int32 Seat = Party.IndexOfByKey(Fig.Key) + 1;
		if (bInCar && CarRoot && Seat > 0 && Seat < CarSeats.Num())
		{
			Fig.Value->AttachToComponent(CarRoot, FAttachmentTransformRules::KeepRelativeTransform);
			Fig.Value->SetRelativeLocationAndRotation(CarSeats[Seat] + FVector(8, 0, -30), FRotator::ZeroRotator);
			Fig.Value->SetRelativeScale3D(FVector(0.9, 0.9, 0.5));
			Fig.Value->SetVisibility(true, true);
			if (bSiteReal) { PlaceReal(Fig.Key, Fig.Value, Seat); }
		}
		else { Fig.Value->SetVisibility(false, true); }
	}
	UseLook();
	if (RealCar)
	{
		// by the fire its engine is off, and its lamps with it; only a heater that runs keeps something lit
		FSceneLook Parked;
		Parked.Lamps = bInCar && Mode == EWRWatchMode::Pipe ? 0.5f : 0.f;
		Parked.Cabin = !bInCar ? 0.f : Mode == EWRWatchMode::Pipe ? 0.6f : 0.25f;
		SetCarLamps(Parked);
	}

	if (APlayerController* PC = GetWorld()->GetFirstPlayerController())
	{
		PC->SetInputMode(FInputModeGameOnly());
		PC->bShowMouseCursor = false;
	}
	FadeState = 2; CutFade = 1.f; bDeath = false; DeathFade = 0.f;
	FocusId.Reset();
	ShowVigil(0.f);
	UpdateAudio();
	if (Audio) { Audio->StopVoice(); Audio->PlayOnce(TEXT("click"), 0.8f); }
	if (Hud.IsValid()) { Hud->OnNewScreen(); }
	UE_LOG(LogWhiteout, Display, TEXT("Night watch started (%s, %s): %d asleep, %s gets up%s, %d trees."), *S.WatchMode, bInCar ? TEXT("in the car") : bRoom ? TEXT("in a room") : TEXT("by the fire"),
		S.WatchSleepers.Num(), S.WatchUp.IsEmpty() ? TEXT("nobody") : *S.WatchUp, S.bWatchStray ? TEXT(" half asleep") : TEXT(""), V.Sim.Trees.Num());
}

/** The camp, put together from the same parts as the places they search. */
void AWRDirector::BuildVigil()
{
	FWRVigil& V = *Vigil;
	const FWRWatchSim& Sim = V.Sim;
	WalkBlocks.Reset(); WalkTops.Reset(); WalkDry.Reset(); WalkPoints.Reset(); WalkPickups.Reset(); WalkFollowers.Reset();
	bCaptureParts = true;
	bSiteReal = bRealWreck && RealSets.Num() > 0 && ScenesData[TEXT("sites")][TEXT("on")].B();
	if (bSiteReal) { MakeWalls(); }
	USceneComponent* G = AddGroup(Root, SiteOrigin());

	int32 n = 0;
	for (const FWRWatchSim::FTree& T : Sim.Trees)
	{
		if (bSiteReal) { AddRealTree(G, VgAt(T.At, -6.f), (float)(n * 73 % 360), T.Size); } else { AddTree(G, VgAt(T.At), T.Size * 1.8f); }
		++n;
	}

	if (Sim.bRoom)
	{
		// one room, its door to the woods open: it would not shut any more
		const float H = 290.f, X = FWRWatchSim::RoomX, Y = FWRWatchSim::RoomY, T = 24.f;
		FWallLook L;
		L.Kind = CurStage == TEXT("cabin") ? 0.f : 1.f; L.Seed = 3.f; L.Drift = 0.35f; L.Tint = VgWood * 1.2f;
		for (const FWRWatchSim::FWall& W : Sim.Walls)
		{
			const FVector2D Mid = (W.Min + W.Max) * 0.5, Size = W.Max - W.Min;
			if (bSiteReal) { AddBlock(G, VgAt(Mid), FVector(Size.X, Size.Y, H), L, 0.f); } else { Box(G, VgAt(Mid, H * 0.5f), FVector(Size.X, Size.Y, H), VgWood); }
			L.Seed += 0.37f;
		}
		Box(G, FVector(X, 0, H - 30.f), FVector(T, FWRWatchSim::Door * 2.f, 60.f), VgWood);
		Box(G, FVector(0, 0, H + 6.f), FVector(X * 2.f + 60.f, Y * 2.f + 60.f, 12.f), FLinearColor(0.09f, 0.08f, 0.07f));
		Box(G, FVector(0, 0, 1.5f), FVector(X * 2.f, Y * 2.f, 3.f), FLinearColor(0.07f, 0.05f, 0.04f));
		Box(G, FVector(0, 0, H + 26.f), FVector(X * 2.f + 70.f, Y * 2.f + 70.f, 28.f), VgSnow);
		WalkDry.Add(FBox::BuildAABB(SiteOrigin() + FVector(0, 0, H * 0.5f), FVector(X, Y, H * 0.5f)));
	}
	if (bSiteReal && Game->HasCar() && !Sim.bRoom) { for (int32 i = 0; i < 4; ++i) { AddRealRoadTile(G, (float)Sim.Car.X - 6160.f + 1540.f * i, (float)Sim.Car.Y); } }

	if (Sim.Mode == EWRWatchMode::Fire)
	{
		// the camp fire of the scenes, with its flames kept, so that it can burn down
		const int32 Cards = FlameCards.Num(), Lights = FlickerLights.Num();
		FWRJ Fire;
		FWRJ::Parse(FString::Printf(TEXT("{\"at\":[0,0],\"z\":%d,\"cd\":%.1f,\"height\":84,\"logs\":115,\"flames\":[[0,0,44,78],[9,8,30,52],[-11,5,26,44]]}"), Sim.bRoom ? 3 : 0, V.FireBase), Fire);
		BuildSceneFire(G, Fire);
		V.Fire = CampFire;
		for (int32 i = Cards; i < FlameCards.Num(); ++i) { V.Flames.Add(FlameCards[i].Get()); V.FlameSize.Add(FlameCards[i]->GetRelativeScale3D()); }
		if (FlickerLights.Num() > Lights) { V.FireLight = FlickerLights.Last().Get(); }
		// the wood: split logs in a heap
		USceneComponent* Pile = AddGroup(G, VgAt(Sim.Pile), FRotator(0, 24, 0));
		for (int32 i = 0; i < 15; ++i)
		{
			const int32 Row = i < 6 ? 0 : i < 11 ? 1 : 2, In = i < 6 ? i : i < 11 ? i - 6 : i - 11;
			AddShape(Pile, Cylinder, FVector((i * 37 % 11) - 5.f, (In - (5 - Row) * 0.5f) * 21.f, 10.f + Row * 17.f), FRotator(90, (i * 53 % 9) - 4.f, 0), FVector(0.19f, 0.19f, 0.62f + 0.02f * (i * 7 % 6)), VgWood * (0.8f + 0.1f * (i % 5)));
		}
		// and what of it is in your arms
		USceneComponent* Arms = AddGroup(G, FVector::ZeroVector);
		for (int32 i = 0; i < 3; ++i) { AddShape(Arms, Cylinder, FVector(i * 11.f, (i % 2) * 4.f, i == 1 ? 9.f : 0.f), FRotator(90, 90, 0), FVector(0.12f, 0.12f, 0.5f), VgWood, false, false); }
		Arms->SetVisibility(false, true);
		V.Armful = Arms;
	}

	const auto Somebody = [&](const FString& Id, const FVector2D& At, float Yaw, float Phase)
	{
		FWRVigil::FSomebody P;
		P.Id = Id; P.Phase = Phase;
		USceneComponent* Under = AddGroup(G, VgAt(At, Sim.Indoors(At) ? 3.f : 0.f), FRotator(0, Yaw, 0));
		P.At = Under;
		if (USkeletalMeshComponent* Body = bSiteReal ? AddRealPerson(Under, Id, Phase) : nullptr) { SetupMoveAnim(Body, Id); P.Body = Body; }
		return P;
	};
	// nobody sleeps with a backpack on, or puts one on to walk into the sea (made tiny, as in PoseReal: showing somebody shows all of them)
	const auto TakePack = [](const FWRVigil::FSomebody& P)
	{
		if (!P.Body.IsValid()) { return; }
		for (USceneComponent* C : P.Body->GetAttachChildren()) { if (C && C->ComponentHasTag(TEXT("Pack"))) { C->SetRelativeScale3D(FVector(0.001f)); } }
	};
	for (int32 i = 0; i < Sim.Beds.Num(); ++i)
	{
		const FWRWatchSim::FBed& B = Sim.Beds[i];
		if (Sim.bInCar) { continue; }
		// they lie on their side, along the bed, and face the fire
		float Yaw = B.Yaw + 90.f;
		if ((B.At.X * FWRWatchSim::Dir2(Yaw).X + B.At.Y * FWRWatchSim::Dir2(Yaw).Y) > 0.0) { Yaw += 180.f; }
		// a thin mat, and a rolled-up coat under the head (their right side is +Y here, and that is where the head lies: sleep_side in moves_moments.json)
		USceneComponent* Bed = AddGroup(G, VgAt(B.At, Sim.bRoom ? 3.f : 0.f), FRotator(0, Yaw, 0));
		Box(Bed, FVector(0, 8, 1.5f), FVector(66, 186, 3), VgCloth * (1.2f + 0.35f * (i % 3)), FRotator(0, 2.f * (i % 4) - 3.f, 0));
		AddShape(Bed, Sphere, FVector(4, 70, 7.5f), FRotator(0, 5.f * (i % 3) - 5.f, 0), FVector(0.52f, 0.36f, 0.15f), i % 2 ? VgCloth * 2.2f : FLinearColor(0.12f, 0.1f, 0.08f));
		FWRVigil::FSomebody P = Somebody(B.Id, B.At, Yaw, 1.7f * i);
		if (!P.Body.IsValid()) { if (USceneComponent* Under = P.At.Get()) { AddShape(Under, Sphere, FVector(0, 0, 20), FRotator::ZeroRotator, FVector(0.5f, 1.6f, 0.42f), VgCloth * 3.f); } }
		TakePack(P);
		VgEyes(P.Body.Get(), 1.f);
		if (i == Sim.UpBed) { V.Up = P; V.BedYaw = Yaw; } else { V.Asleep.Add(P); }
	}
	if (Sim.UpBed != INDEX_NONE)
	{
		if (Sim.bInCar)
		{
			V.Up = Somebody(Sim.Beds[Sim.UpBed].Id, Sim.UpPos, 0.f, 0.4f);
			TakePack(V.Up);
			if (USceneComponent* Under = V.Up.At.Get()) { Under->SetVisibility(false, true); }
		}
		if (USceneComponent* Under = V.Up.At.Get())
		{
			// whoever the Sleeper has goes without boots. A cold edge on the shoulders, so that it is a person and not one more trunk
			if (!Sim.bStray) { HideBoots(V.Up.Body.Get(), true); }
			UPointLightComponent* Edge = AddPointLight(Under, FVector(-75, 25, 195), FLinearColor(0.5f, 0.66f, 1.f), 0.f, 300.f);
			Edge->ComponentTags.Add(TEXT("Edge"));
		}
	}
	const FString Helper = Game->GetScreen().WatchHelper;
	if (!Helper.IsEmpty() && !Sim.bInCar) { V.Helper = Somebody(Helper, Sim.Helper, FWRWatchSim::YawOf(FVector2D(0, 0) - Sim.Helper), 5.f); }
	static const TCHAR* Strangers[] = { TEXT("hall1"), TEXT("north1") };
	for (int32 i = 0; i < Sim.Others.Num() && i < 2; ++i)
	{
		FWRVigil::FSomebody P = Somebody(Strangers[i], Sim.Others[i].From, FWRWatchSim::YawOf(Sim.Others[i].Way), 0.7f * i);
		if (!P.Body.IsValid()) { continue; }
		P.At->SetVisibility(false, true);
		V.Others.Add(P);
	}
	if (V.bDog && !Sim.bInCar)
	{
		USceneComponent* Dog = AddDog(SiteOrigin() + (Sim.bRoom ? FVector(-250, 90, 3) : VgAt(FWRWatchSim::Dir2(90.f) * 170.f)), -90.f, true);
		Dog->SetRelativeScale3D(FVector(0.75f));
	}
	V.Torch = AddSpotLight(G, FVector(0, 0, 130), FRotator::ZeroRotator, FLinearColor(1.f, 0.93f, 0.8f), 0.f, 4200.f, 21.f, bSiteReal);
	bCaptureParts = false;
}

/** The keys, one step of the watch, and what it did. */
void AWRDirector::TickVigil(float Dt)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	FWRVigil& V = *Vigil;
	FWRWatchSim& Sim = V.Sim;
	FWRWatchInput In;

	if (bVigilBot)
	{
		// feeds the fire, and goes after whoever got up four seconds later
		const bool bAfter = Sim.IsOut() && Sim.StateTime > 4.f;
		FVector2D To = Sim.Pos; float Stop = 1.e6f;
		if (bAfter) { To = Sim.Around(Sim.UpPos); Stop = (To - Sim.UpPos).Size() > 1.0 ? 10.f : 120.f; }
		else if (Sim.Mode == EWRWatchMode::Fire && (Sim.bWood || Sim.Fire < 0.55f)) { To = Sim.bWood ? FVector2D(0, 0) : Sim.Pile; Stop = Sim.bWood ? 180.f : 150.f; }
		else if (Sim.Mode == EWRWatchMode::Pipe && Sim.Fire < 0.6f) { To = Sim.Around(Sim.Pipe); Stop = (To - Sim.Pipe).Size() > 1.0 ? 10.f : 150.f; }
		if (Sim.bRoom && Sim.Indoors(Sim.Pos) != Sim.Indoors(To)) { const bool bIn = Sim.Indoors(Sim.Pos); To = FVector2D(bIn == (FMath::Abs(Sim.Pos.Y) > 45.0) ? 330 : 520, 0); Stop = 0.f; }
		const FVector2D Way = To - Sim.Pos;
		if (Way.Size() > 1.0) { WalkYaw = FMath::FixedTurn(WalkYaw, FWRWatchSim::YawOf(Way), 200.f * Dt); } else { WalkYaw += 25.f * Dt; }
		if (Way.Size() > Stop) { In.Move = Way.GetSafeNormal(); In.bRun = bAfter; } else if (Stop < 1.e5f) { In.bUse = !Sim.bHeld; }
		V.bTorch = true;
	}
	else
	{
		float MX = 0.f, MY = 0.f;
		PC->GetInputMouseDelta(MX, MY);
		const float Mouse = 2.2f * Tune(TEXT("pace.mouse"), 1.f);
		WalkYaw = FRotator::NormalizeAxis(WalkYaw + MX * Mouse);
		WalkPitch = FMath::Clamp(WalkPitch + MY * Mouse, -70.f, 70.f);
		const float Fwd = ((PC->IsInputKeyDown(EKeys::W) || PC->IsInputKeyDown(EKeys::Up)) ? 1.f : 0.f) - ((PC->IsInputKeyDown(EKeys::S) || PC->IsInputKeyDown(EKeys::Down)) ? 1.f : 0.f);
		const float Side = ((PC->IsInputKeyDown(EKeys::D) || PC->IsInputKeyDown(EKeys::Right)) ? 1.f : 0.f) - ((PC->IsInputKeyDown(EKeys::A) || PC->IsInputKeyDown(EKeys::Left)) ? 1.f : 0.f);
		const FVector2D Ahead = FWRWatchSim::Dir2(WalkYaw);
		In.Move = Ahead * Fwd + FVector2D(-Ahead.Y, Ahead.X) * Side;
		In.bRun = PC->IsInputKeyDown(EKeys::LeftShift);
		In.bUse = PC->IsInputKeyDown(EKeys::E) || PC->IsInputKeyDown(EKeys::LeftMouseButton);
		if (PC->WasInputKeyJustPressed(EKeys::F)) { V.bTorch = !V.bTorch; if (Audio) { Audio->PlayOnce(TEXT("click"), 0.5f); } }
	}
	In.Ahead = FWRWatchSim::Dir2(WalkYaw);
	In.bTorch = V.bTorch;

	const FVector2D Before = Sim.Pos;
	Sim.Step(FMath::Min(Dt, 0.1f), In);
	WalkPos = Sim.Pos;
	if ((Sim.Pos - Before).Size() > 0.5) { WalkBob += Dt * (In.bRun && !Sim.bWood ? 13.f : 9.f); }

	for (const EWRWatchCue Cue : Sim.Cues)
	{
		if (!Audio) { break; } // there is always one, even without a sound card
		switch (Cue)
		{
		case EWRWatchCue::GotUp: if (Sim.bInCar) { FadeState = 2; CutFade = 1.f; } Audio->PlayOnce(Sim.bInCar ? TEXT("belt") : TEXT("a_snowfall"), 0.25f); break;
		case EWRWatchCue::FireOut: V.Warning = Sim.Mode == EWRWatchMode::Pipe ? TEXT("The tailpipe is blocked.") : TEXT("The fire is out."); V.Told = 4.f; break;
		case EWRWatchCue::FireLit: Audio->PlayOnce(TEXT("strike"), 0.5f); break;
		case EWRWatchCue::TookWood: Audio->PlayOnce(TEXT("a_trunk2"), 0.6f); break;
		case EWRWatchCue::Reached: Audio->PlayOnce(TEXT("hum_stop"), 0.7f); break;
		case EWRWatchCue::TorchOut: Audio->PlayOnce(TEXT("click"), 0.5f); V.Warning = TEXT("The battery is empty."); V.Told = 4.f; break;
		case EWRWatchCue::Froze: Audio->PlayOnce(TEXT("breath"), 0.9f); break;
		default: break;
		}
	}
	// a dog that likes them says so: first a whine, then twice out loud
	if (Sim.IsOut() && V.bDog && Audio)
	{
		static const float When[3] = { 1.5f, 6.f, 9.f };
		if (V.Barked < 3 && Sim.StateTime > When[V.Barked]) { Audio->PlayOnce(V.Barked ? TEXT("dog_bark") : TEXT("dog_whine"), 0.7f); ++V.Barked; }
	}
	V.Told = FMath::Max(0.f, V.Told - Dt);
	ShowVigil(Dt);
	if (Sim.bOver) { EndVigil(); }
}

/** Puts people, light, prints and sound where the simulation has them. */
void AWRDirector::ShowVigil(float Dt)
{
	FWRVigil& V = *Vigil;
	const FWRWatchSim& Sim = V.Sim;
	const FVector2D Ahead = FWRWatchSim::Dir2(WalkYaw), Right(-Ahead.Y, Ahead.X);
	const auto Facing = [&](const FVector2D& P) { const FVector2D To = P - Sim.Pos; return (float)((To.X * Ahead.X + To.Y * Ahead.Y) / FMath::Max(1.0, To.Size())); };
	const auto Side = [&](const FVector2D& P) { const FVector2D To = P - Sim.Pos; return (float)((To.X * Right.X + To.Y * Right.Y) / FMath::Max(1.0, To.Size())); };
	const auto Loop = [](const TSharedPtr<FWRMove, ESPMode::ThreadSafe>& M, float Time) { return M.IsValid() && M->Length > 0.f ? FMath::Fmod(Time, M->Length) : 0.f; };
	SetDaylight(0.1f, true); // a night with a moon behind the clouds

	// ----- the fire, or what is left of it
	if (Sim.Mode == EWRWatchMode::Fire)
	{
		DouseFire(Sim.Fire <= 0.f);
		const float Much = 0.35f + 0.65f * Sim.Fire;
		for (int32 i = 0; i < V.Flames.Num(); ++i) { if (USceneComponent* C = V.Flames[i].Get()) { C->SetRelativeScale3D(FVector(1.0, V.FlameSize[i].Y * (0.5f + 0.5f * Much), V.FlameSize[i].Z * Much)); } }
		const int32 At = FlickerLights.IndexOfByPredicate([&V](const TObjectPtr<UPointLightComponent>& L) { return L.Get() == V.FireLight.Get(); });
		if (FlickerBase.IsValidIndex(At)) { FlickerBase[At] = V.FireBase * (0.12f + 0.88f * Sim.Fire); }
	}

	// ----- the flashlight, in the right hand and a little behind where the eyes go
	if (USpotLightComponent* L = V.Torch.Get())
	{
		const float Low = Sim.Battery < 0.15f ? 0.55f + 0.45f * FMath::Sin(Clock * 21.f) * FMath::Sin(Clock * 7.3f) : 1.f;
		L->SetIntensity(Sim.bLit ? V.TorchBase * FMath::Clamp(0.35f + 1.3f * Sim.Battery, 0.f, 1.f) * Low : 0.f);
		L->SetRelativeLocation(VgAt(Sim.Pos + Right * 20.0, 138.f + 2.f * FMath::Sin(WalkBob * 0.5f)));
		const FRotator Aim(WalkPitch + 0.8f * FMath::Sin(WalkBob * 0.5f), WalkYaw - 1.f, 0.f);
		L->SetRelativeRotation(Dt > 0.f ? FMath::RInterpTo(L->GetRelativeRotation(), Aim, Dt, 14.f) : Aim);
	}
	if (USceneComponent* Arms = V.Armful.Get())
	{
		Arms->SetVisibility(Sim.bWood, true);
		Arms->SetRelativeLocationAndRotation(VgAt(Sim.Pos + Ahead * 46.0, 116.f + 2.f * FMath::Sin(WalkBob)), FRotator(0, WalkYaw, 0));
	}

	// ----- whoever sleeps, and whoever is awake with you
	const TSharedPtr<FWRMove, ESPMode::ThreadSafe> Lie = RealMove(TEXT("sleep_side")), Goes = RealMove(TEXT("called_walk")), Stands = RealMove(TEXT("called_stand"));
	for (const FWRVigil::FSomebody& P : V.Asleep)
	{
		FWRMoveState St;
		St.Clock = Clock + P.Phase;
		St.Move = Lie; St.MoveTime = Loop(Lie, St.Clock * 0.9f); St.MoveWeight = Lie.IsValid() ? 1.f : 0.f;
		VgPose(P.Body.Get(), St);
	}
	if (USceneComponent* Under = V.Helper.At.Get())
	{
		// looks round at you now and then
		const FVector2D To = Sim.Pos - Sim.Helper;
		FWRMoveState St;
		St.Clock = Clock + V.Helper.Phase; St.IdleTime = St.Clock * 0.9f;
		St.Look = FMath::Clamp((float)FRotator::NormalizeAxis(FWRWatchSim::YawOf(To) - Under->GetRelativeRotation().Yaw), -55.f, 55.f) * FMath::SmoothStep(0.2f, 0.5f, FMath::Sin(Clock * 0.6f));
		HoldOf(V.Helper.Id, 1.f, St);
		VgPose(V.Helper.Body.Get(), St);
	}

	// ----- whoever gets up
	const bool bGone = Sim.UpBed != INDEX_NONE && Sim.State != EWRWatchUp::Asleep;
	if (USceneComponent* Under = V.Up.At.Get())
	{
		const bool bBack = Sim.State == EWRWatchUp::Back, bLiesAgain = bBack && Sim.Gone <= 0.f;
		V.Awake = Dt > 0.f ? FMath::FInterpConstantTo(V.Awake, bGone && !bLiesAgain ? 1.f : 0.f, Dt, 0.9f) : V.Awake;
		VgEyes(V.Up.Body.Get(), Sim.bInCar ? 0.f : FMath::Clamp(1.f - V.Awake * 3.f, 0.f, 1.f));
		if (Sim.bInCar)
		{
			V.Awake = bGone && !bLiesAgain ? 1.f : 0.f; // never seen lying: they sat
			// out of the car: the one in the seat goes, the one beside it comes. You close your eyes for a moment: it is never seen
			if (bLiesAgain && Under->IsVisible()) { FadeState = 2; CutFade = 1.f; }
			Under->SetVisibility(bGone && !bLiesAgain, true);
			if (USceneComponent* Fig = Figures.FindRef(V.Up.Id)) { Fig->SetVisibility(!bGone || bLiesAgain, true); }
		}
		if (bGone && !bLiesAgain)
		{
			const float Yaw = FMath::FixedTurn((float)Under->GetRelativeRotation().Yaw, Sim.UpYaw, 170.f * Dt);
			Under->SetRelativeLocationAndRotation(VgAt(Sim.UpPos, Sim.Indoors(Sim.UpPos) ? 3.f : 0.f), FRotator(0, Yaw, 0));
		}
		else if (bLiesAgain && !Sim.bInCar)
		{
			// back onto the mat the way they lay before, head on the coat
			Under->SetRelativeRotation(FRotator(0, FMath::FixedTurn((float)Under->GetRelativeRotation().Yaw, V.BedYaw, 170.f * Dt), 0));
		}
		for (USceneComponent* C : Under->GetAttachChildren()) { if (C && C->ComponentHasTag(TEXT("Edge"))) { if (UPointLightComponent* L = Cast<UPointLightComponent>(C)) { L->SetIntensity(0.7f * V.Awake); } } }
		const bool bStill = Sim.bStray && Sim.State == EWRWatchUp::Out && Sim.Gone >= Sim.N.Far * 0.42f;
		FWRMoveState St;
		St.Clock = Clock + V.Up.Phase; St.IdleTime = St.Clock * 0.9f;
		St.Hold = Lie; St.HoldTime = Loop(Lie, St.Clock * 0.9f); St.HoldWeight = Lie.IsValid() ? 1.f - V.Awake : 0.f;
		if (bBack) { St.WalkTime = Sim.Gone / 130.f; St.WalkWeight = V.Awake; } // awake: an ordinary walk
		else
		{
			St.Move = bStill ? Stands : Goes; St.MoveWeight = St.Move.IsValid() ? V.Awake : 0.f;
			St.MoveTime = bStill ? Loop(Stands, St.Clock) : Goes.IsValid() ? Loop(Goes, Sim.Gone / 113.f * Goes->Length) : 0.f;
		}
		VgPose(V.Up.Body.Get(), St);
	}
	for (int32 i = 0; i < V.Others.Num(); ++i)
	{
		USceneComponent* Under = V.Others[i].At.Get();
		if (!Under || !Sim.Others.IsValidIndex(i)) { continue; }
		const FVector2D At = Sim.OtherAt(i);
		// they are there when you look that way, never all at once in front of you
		if (bGone && !Under->IsVisible() && (Facing(At) < 0.3f || (At - Sim.Pos).Size() > 3800.0)) { Under->SetVisibility(true, true); }
		Under->SetRelativeLocation(VgAt(At));
		FWRMoveState St;
		St.Clock = Clock + V.Others[i].Phase;
		St.Move = Goes; St.MoveWeight = Goes.IsValid() ? 1.f : 0.f; St.MoveTime = Goes.IsValid() ? Loop(Goes, (float)(At - Sim.Others[i].From).Size() / 113.f * Goes->Length + V.Others[i].Phase) : 0.f;
		VgPose(V.Others[i].Body.Get(), St);
	}

	// ----- one line of prints, going under in the snow
	USceneComponent* Ground = V.Torch.IsValid() ? V.Torch->GetAttachParent() : nullptr;
	for (int32 i = 0; i < Sim.Prints.Num() && Ground; ++i)
	{
		const FWRWatchSim::FPrint& P = Sim.Prints[i];
		if (!V.Prints.IsValidIndex(i))
		{
			bCaptureParts = true;
			UStaticMeshComponent* Mark = Sim.Indoors(P.At) ? nullptr : AddShape(Ground, Sphere, VgAt(P.At, 1.5f), FRotator(0, P.Yaw, 0), FVector(0.27f, 0.11f, 0.02f), VgPrint, false, false);
			bCaptureParts = false;
			V.Prints.Add(Mark);
		}
		UStaticMeshComponent* Mark = V.Prints[i].Get();
		if (!Mark || !Mark->IsVisible()) { continue; }
		const float Left = Sim.PrintLeft(P);
		if (Left <= 0.02f) { Mark->SetVisibility(false); }
		else { Mark->SetRelativeScale3D(FVector(0.27f * FMath::Sqrt(Left), 0.11f * FMath::Sqrt(Left), 0.02f)); }
	}

	// ----- what is heard: the fire, and somebody humming, on the side where they are
	if (Audio)
	{
		const float FireFar = (float)Sim.Pos.Size();
		Audio->SetLoop(UWRAudio::Bed, Sim.Mode == EWRWatchMode::Fire && Sim.Fire > 0.f ? FName(TEXT("fire")) : Sim.Mode == EWRWatchMode::Pipe && Sim.Fire > 0.f ? FName(TEXT("idle")) : FName(NAME_None),
			(Sim.Mode == EWRWatchMode::Pipe ? 0.35f : 0.9f) * (0.35f + 0.65f * Sim.Fire) * FMath::Clamp(1.f - FireFar / 2200.f, 0.f, 1.f));
		const float Hum = Sim.Hum(), Far = (float)(Sim.UpPos - Sim.Pos).Size();
		Audio->SetLoop(UWRAudio::Extra, Hum > 0.01f ? V.Hums : FName(NAME_None), Hum * FMath::Clamp(1.1f - Far / 4200.f, Sim.IsOut() ? 0.14f : 0.f, 1.f));
		Audio->SetSide(UWRAudio::Extra, Hum > 0.01f ? 0.9f * Side(Sim.UpPos) : 0.f);
		Audio->SetSide(UWRAudio::Bed, 0.6f * Side(FVector2D(0, 0)) * FMath::Clamp(FireFar / 300.f, 0.f, 1.f));
	}

	// ----- what the page says
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	WalkHud.Warmth = Sim.Warmth;
	WalkHud.Fire = Sim.Mode == EWRWatchMode::None ? -1.f : Sim.Fire;
	WalkHud.FireName = Sim.Mode == EWRWatchMode::Pipe ? TEXT("CAR HEATER") : TEXT("FIRE");
	WalkHud.Torch = Sim.Battery;
	WalkHud.Doing = Sim.DoNeeds > 0.f ? FMath::Clamp(Sim.DoTime / Sim.DoNeeds, 0.f, 1.f) : 0.f;
	const int32 Minutes = 120 + FMath::RoundToInt32(235.f * FMath::Clamp(Sim.Time / FMath::Max(1.f, Sim.N.Seconds), 0.f, 1.f)) / 5 * 5; // from two until just before six
	WalkHud.Hour = FString::Printf(TEXT("%d:%02d AM"), Minutes / 60, Minutes % 60);
	WalkHud.Warning = Sim.Warmth < 0.3f ? FString(TEXT("You are freezing. Get back to the warmth.")) : V.Told > 0.f ? V.Warning : Sim.Mode == EWRWatchMode::Fire && Sim.Fire > 0.f && Sim.Fire < 0.25f ? FString(TEXT("The fire is burning down.")) : FString();
	const auto Name = [this](const FString& Id) { return GetSpeakerLabel(Id); };
	switch (Sim.Do)
	{
	case EWRWatchDo::Reach: WalkHud.Prompt = TEXT("E   Take hold of ") + Name(V.Up.Id); break;
	case EWRWatchDo::Sit: WalkHud.Prompt = Sim.Beds.IsValidIndex(Sim.DoBed) ? TEXT("Hold E   Sit with ") + Name(Sim.Beds[Sim.DoBed].Id) + TEXT(" for a while") : FString(); break;
	case EWRWatchDo::TakeWood: WalkHud.Prompt = TEXT("Hold E   Take an armful of wood"); break;
	case EWRWatchDo::Feed: WalkHud.Prompt = TEXT("Hold E   Put the wood on the fire"); break;
	case EWRWatchDo::Relight: WalkHud.Prompt = TEXT("Hold E   Light the fire again"); break;
	case EWRWatchDo::Dig: WalkHud.Prompt = TEXT("Hold E   Clear the snow from the tailpipe"); break;
	default: WalkHud.Prompt.Reset(); break;
	}
	WalkHud.Labels.Reset();
	const auto Label = [&](const FVector2D& P, float Z, const FString& Text, float Until)
	{
		const float Dist = (float)(P - Sim.Pos).Size();
		FVector2D Screen;
		if (PC && Dist < Until && Facing(P) > 0.3f && PC->ProjectWorldLocationToScreen(SiteOrigin() + VgAt(P, Z), Screen)) { WalkHud.Labels.Add({ Screen, Text, FMath::Clamp((Until - Dist) / 150.f, 0.f, 1.f) }); }
	};
	for (int32 i = 0; i < Sim.Beds.Num(); ++i)
	{
		// close enough to see who it is; an empty place is only said to be empty from there too
		const bool bEmpty = i == Sim.UpBed && bGone && !(Sim.State == EWRWatchUp::Back && Sim.Gone <= 0.f);
		Label(Sim.Beds[i].At, Sim.bInCar ? 165.f : 60.f, bEmpty ? Name(Sim.Beds[i].Id) + TEXT(" is not here") : Name(Sim.Beds[i].Id) + (Sim.Beds[i].bLow ? TEXT(", talking in their sleep") : TEXT("")), 480.f);
	}
	if (Sim.Mode == EWRWatchMode::Fire && !Sim.bWood && Sim.Fire < 0.6f) { Label(Sim.Pile, 80.f, TEXT("Wood"), 1500.f); }
	if (Sim.Mode == EWRWatchMode::Pipe && Sim.Fire < 0.6f) { Label(Sim.Pipe, 60.f, TEXT("Tailpipe"), 1500.f); }
	if (Sim.Pos.Size() > 1500.0) { Label(FVector2D(0, 0), 200.f, TEXT("Camp"), 1.e5f); }
}

void AWRDirector::EndVigil()
{
	if (!Vigil.IsValid()) { return; }
	const int32 Fire = Vigil->Sim.FireResult();
	const FString Found = Vigil->Sim.Found(), Sat = Vigil->Sim.Sat;
	const bool bFroze = Vigil->Sim.bFroze;
	UE_LOG(LogWhiteout, Display, TEXT("Night watch over after %.0f s: fire %d%%, %s, sat with %s%s."), Vigil->Sim.Time, Fire, Vigil->Sim.UpBed == INDEX_NONE ? TEXT("nobody got up") : Found.IsEmpty() ? TEXT("not brought back") : *Found,
		Sat.IsEmpty() ? TEXT("nobody") : *Sat, bFroze ? TEXT(", half frozen") : TEXT(""));
	CloseSite();
	bVigilBot = false;
	ApplyStage(); // everybody and the car back to the camp: the scene that follows begins from there
	AfterInput([&]() { Game->ActWatch(Fire, Found, Sat, bFroze); }, TEXT("go"));
}

/** What the watch borrowed from the rest of the game. Its parts have just been taken away with the site. */
void AWRDirector::CloseVigil()
{
	if (!Vigil.IsValid()) { return; }
	CampFire = Vigil->OldFire;
	for (int32 i = FlickerLights.Num() - 1; i >= 0; --i) { if (!IsValid(FlickerLights[i])) { FlickerLights.RemoveAt(i); FlickerBase.RemoveAt(i); } }
	FlameCards.RemoveAll([](const TObjectPtr<USceneComponent>& C) { return !IsValid(C); });
	Embers.RemoveAll([](const FEmber& E) { return !E.Dot.IsValid(); });
	WalkDry.Reset();
	if (Audio) { Audio->SetSide(UWRAudio::Extra, 0.f); Audio->SetSide(UWRAudio::Bed, 0.f); }
	Vigil.Reset();
}
