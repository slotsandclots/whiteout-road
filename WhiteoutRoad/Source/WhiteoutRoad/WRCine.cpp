// The cinematic layer of the director: title cards, who the camera looks at, livelier figures, sound cues,
// and the staged sequences (big moments acted out in 3D for 10 to 30 seconds).
//
// A sequence never changes the rules. It is built AFTER the game has already decided what happens, plays
// over the new screen, can be skipped with right-click or Escape, and then the screen is shown as usual.

#include "WRDirector.h"
#include "WhiteoutRoad.h"
#include "SWRHud.h"
#include "WRAudio.h"
#include "Camera/CameraActor.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"

namespace
{
	const FLinearColor CnDark(0.02f, 0.02f, 0.025f);
	const FLinearColor CnSnow(0.80f, 0.84f, 0.92f);
	const FLinearColor CnShadow(0.012f, 0.012f, 0.016f);

	float Smooth(float A) { A = FMath::Clamp(A, 0.f, 1.f); return A * A * (3.f - 2.f * A); }

	FWRSeqCam Cut(float T, const FVector& P0, const FVector& P1, const FVector& L0, const FVector& L1, float FOV, float Shake = 0.f, float Roll0 = 0.f, float Roll1 = 0.f)
	{
		FWRSeqCam C; C.T = T; C.P0 = P0; C.P1 = P1; C.L0 = L0; C.L1 = L1; C.FOV0 = C.FOV1 = FOV; C.Shake = Shake; C.Roll0 = Roll0; C.Roll1 = Roll1;
		return C;
	}
	void AddMove(FWRSequence& S, USceneComponent* Comp, float T0, float T1, const FVector& A, const FVector& B, const FRotator& RA, const FRotator& RB)
	{
		FWRSeqMove M; M.T0 = T0; M.T1 = T1; M.Comp = Comp; M.A = A; M.B = B; M.RA = RA; M.RB = RB;
		S.Moves.Add(M);
	}
	void AddCue(FWRSequence& S, float T, TFunction<void()> Fn, bool bSound = false)
	{
		FWRSeqCue C; C.T = T; C.Fn = MoveTemp(Fn); C.bSound = bSound;
		S.Cues.Add(MoveTemp(C));
	}
	void AddFade(FWRSequence& S, float T0, float T1, float A0, float A1)
	{
		FWRSeqFade F; F.T0 = T0; F.T1 = T1; F.A0 = A0; F.A1 = A1;
		S.Fades.Add(F);
	}
	void OpenAndClose(FWRSequence& S, float Out = 0.8f)
	{
		AddFade(S, 0.f, 1.f, 1.f, 0.f);
		AddFade(S, S.Length - Out, S.Length, 0.f, 1.f);
	}
}

// ------------------------------------------------------------------ input, cards, the things that run every frame

void AWRDirector::AfterInput(TFunctionRef<void()> Act, const FString& ChoiceId)
{
	if (!Game || IsBusy()) { return; }
	bFrozen = false; // whoever goes on playing wants to see it move
	LastChoice = ChoiceId;
	if (Audio) { Audio->StopVoice(); Audio->PlayOnce(TEXT("click"), 0.8f); }
	const int32 SeenBefore = Game->GetSeenEvents().Num();
	const FString EventBefore = PendingEvent;
	const bool bHadChoices = Game->GetScreen().Choices.Num() > 1;
	const bool bWasOver = bMomentOver;
	LeadNow = LeadDone = 0;
	Act();

	NextHold = FWRHold();
	TSharedPtr<FWRSequence> Next;
	const TArray<FString>& Seen = Game->GetSeenEvents();
	if (Game->GetScreen().Type == EWRScreenType::Ending) { Next = BuildEnding(); }
	if (Next.IsValid()) { PendingEvent.Reset(); }
	else if (Game->GetScreen().Act.StartsWith(TEXT("h_call/"))) { PendingEvent.Reset(); Next = BuildEnding(); } // calling them off the ice: it is staged where the dawn is
	else if (Game->GetScreen().Act.StartsWith(TEXT("h_seat/")))
	{
		// who gets a seat: every page of it is a scene of its own, and begins with what the last answer led to
		PendingEvent.Reset();
		Next = BuildEventIntro(TEXT("h_seat"));
		if (Next.IsValid()) { SayDuring(*Next, Game->GetScreen().Act); }
	}
	else if (Seen.Num() > SeenBefore || Game->GetScreen().Act == TEXT("h_walk") || Game->GetScreen().Act == TEXT("h_walk/missed"))
	{
		PendingEvent = Game->GetScreen().Act.IsEmpty() ? Seen.Last() : FString(TEXT("h_walk"));
		PrepareStopSet(PendingEvent);
		if (Game->GetScreen().LeadParas > 0 && Tune(TEXT("pace.talkover"), 1.f) >= 0.5f)
		{
			LeadNow = Game->GetScreen().LeadParas;
			if (bWasOver) { PropsEvent = TEXT("-"); }
			NextHold.Stage = Game->GetPhase() == TEXT("night") ? CurStage : FString(TEXT("car_interior"));
			NextHold.Drive = Game->GetPhase() == TEXT("night") ? 0 : 1;
			OnScreenChanged(false);
			return;
		}
		Next = BuildEventIntro(PendingEvent);
		if (Next.IsValid()) { SayDuring(*Next, PendingEvent); }
		if (ActHow() == TEXT("missed")) { PendingEvent.Reset(); } // there is nothing left to answer
	}
	else if (!Game->GetScreen().Act.IsEmpty())
	{
		Next = BuildEventOutcome(TEXT("h_walk"), ActHow());
		if (Next.IsValid()) { SayDuring(*Next, Game->GetScreen().Act); }
		if (ActHow() == TEXT("again") || ActHow() == TEXT("met")) { bMomentOver = false; PendingEvent = TEXT("h_walk"); } else { PendingEvent.Reset(); } // still to be answered
	}
	else if (bHadChoices && !ChoiceId.IsEmpty() && !EventBefore.IsEmpty())
	{
		Next = BuildEventOutcome(EventBefore, ChoiceId);
		if (Next.IsValid()) { SayDuring(*Next, EventBefore + TEXT("/") + ChoiceId); }
		PendingEvent.Reset();
	}
	if (Next.IsValid()) { PlaySequence(Next); }
	else
	{
		if (bWasOver) { PropsEvent = TEXT("-"); } // read to the end: OnScreenChanged takes the moment off the set, at the cut or in the black
		OnScreenChanged(false);
	}
}

void AWRDirector::ShowCard(const FString& Text)
{
	if (Tune(TEXT("pace.cards"), 1.f) < 0.5f) { return; }
	CardText = Text;
	CardTime = 0.f;
}

float AWRDirector::GetCardAlpha() const
{
	if (CardTime < 0.f) { return 0.f; }
	return FMath::Clamp(FMath::Min((CardTime - 0.4f) / 0.5f, (2.5f - CardTime) / 0.5f), 0.f, 1.f);
}

FString AWRDirector::GetSpeakerLabel(const FString& SpeakerId) const
{
	if (SpeakerId == TEXT("player")) { return TEXT("You"); }
	for (const TPair<FString, FString>& N : NameToId)
	{
		if (N.Value == SpeakerId) { return N.Key.Left(1).ToUpper() + N.Key.Mid(1); }
	}
	return Data.IsValid() ? Data->Config[TEXT("speakers")][SpeakerId].S() : FString();
}

FString AWRDirector::GetReadable(const FString& Text) const
{
	TArray<FString> Parts;
	Text.ParseIntoArray(Parts, TEXT("\n"));
	for (FString& Part : Parts)
	{
		FString Speaker;
		Part = WRLines::Unmark(Part, Speaker);
		const FString Who = Speaker.IsEmpty() ? FString() : GetSpeakerLabel(Speaker);
		if (!Who.IsEmpty()) { Part = Who + TEXT(": ") + Part; }
	}
	return FString::Join(Parts, TEXT("\n"));
}

FLinearColor AWRDirector::GetSpeakerColor(const FString& SpeakerId) const
{
	if (const FLinearColor* Coat = CoatOf.Find(SpeakerId)) { return FLinearColor(Coat->R * 1.5f + 0.25f, Coat->G * 1.5f + 0.25f, Coat->B * 1.5f + 0.25f); }
	return FLinearColor(0.86f, 0.88f, 0.92f);
}

float AWRDirector::StartLine(const FWRLine& Line)
{
	USceneComponent* Fig = Line.About.IsEmpty() ? nullptr : Figures.FindRef(Line.About);
	const FString Before = FocusId, VoiceBefore = VoiceId;
	// heard but not seen, or too far off for a close-up: the picture goes to where the voice comes from, if the place says where that is
	const FSceneLook* Here = IsRealStage(CurStage) ? SceneLooks.Find(CurStage) : nullptr;
	const bool bVoice = Here && Here->Voices.Contains(Line.About) && (Here->VoicesAlways.Contains(Line.About) || (Here->VoicesPinned.Contains(Line.About) && Game->IsPinned(Line.About)) || !(Fig && Fig->IsVisible()))
		&& !Hold.bMen && !bMirror && Game->GetScreen().Type != EWRScreenType::Ending;
	// said with the voice of somebody who lies there asleep: it comes from out there, so nobody's lips move and the picture stays wide
	const bool bBorrowed = Line.bDialogue && !Line.About.IsEmpty() && Line.Speaker == Line.About && Game->IsAsleep(Line.About);
	VoiceId = bVoice ? Line.About : FString();
	if (VoiceId != VoiceBefore) { ShotTime = 0.f; }
	FocusId = (Fig && !bVoice && !bBorrowed && !Hold.bMen && Fig->IsVisible() && !FigDown.Contains(Line.About) && !bMirror && Game->GetScreen().Type != EWRScreenType::Ending) ? Line.About : FString();
	if (FocusId != Before) { FocusSide = 0.f; FocusPick.Who.Reset(); if (FocusId.IsEmpty()) { ShotTime = 0.f; } } // back to the wide picture: it stands still first
	if (!Audio) { return 0.f; }
	Audio->StopVoice();
	const FString File = WRLines::FindVoiceFile(Line);
	const float Voice = File.IsEmpty() ? 0.f : Audio->PlayVoice(File, VoiceTrim(Line.Speaker));
	const FString Lips = bBorrowed ? FString() : Line.Speaker.IsEmpty() ? Line.About : Line.Speaker;
	BeginTalk(Line.bDialogue && Voice > 0.f ? Lips : FString(), File, Line.Text); // nobody: only ends the line before
	if (Line.bDialogue) { CabinSays(Lips, Line.Text, Voice > 0.f ? Voice : 1.2f + 0.055f * Line.Text.Len()); } else { CabinQuiet(); }
	SoundOnLine(Line.Text, Voice > 0.f ? Voice : 1.6f + 0.062f * Line.Text.Len()); // without a voice: as long as SWRHud leaves it up
	return Voice;
}

void AWRDirector::EndLines(bool bCut)
{
	if (bCut) { EndTalk(); CabinQuiet(); }
	SoundLineOver();
	if (Game && Game->GetScreen().Type != EWRScreenType::Ending)
	{
		if (!FocusId.IsEmpty() || !VoiceId.IsEmpty()) { ShotTime = 0.f; }
		FocusId.Reset(); VoiceId.Reset();
	}
}

bool AWRDirector::GetFocusView(FVector& OutPos, FRotator& OutRot, float& OutFOV, float& OutFocus) const
{
	if (FocusId.IsEmpty() || bWalking || Hold.bMen) { return false; }
	USceneComponent* Fig = Figures.FindRef(FocusId);
	const FWRStageDef* D = Stages.Find(CurStage);
	if (!Fig || !Fig->IsVisible() || !D || !D->Shots.Num()) { return false; }
	const bool bSeatedFig = Fig->GetAttachParent() == CarRoot;
	FVector Head = Fig->GetComponentLocation() + FVector(0, 0, bSeatedFig ? 62.f : 122.f);
	if (const USkeletalMeshComponent* Real = bLookReal ? RealBase.FindRef(FocusId).Get() : nullptr) { Head = Fig->GetComponentLocation() + FVector(0, 0, Real->GetBoneLocation(TEXT("head")).Z - Fig->GetComponentLocation().Z + 4.f); }
	// come in from the side the stage is normally filmed from, a little off the line, on a long lens
	FVector Toward = (D->Origin + D->Shots[0].Pos) - Head;
	Toward.Z = 0.f;
	const FVector Line = Toward.GetSafeNormal();
	Toward = Line.RotateAngleAxis(26.f, FVector::UpVector);
	// how far the camera aims below the head, in degrees: more of it lifts the face, and the black bar at the top takes the hair
	const float Below = Tune(TEXT("cam.below"), 1.f);
	if (bLookReal && Fig->GetAttachParent() == RealBus && RealBus)
	{
		// pinned at the wheel: from the hole where the windscreen was
		const FTransform Bus = RealBus->GetComponentTransform();
		const FVector Face = RealBase.FindRef(FocusId)->GetBoneLocation(TEXT("head"));
		OutPos = Bus.TransformPosition(FVector(690, 20, 172));
		OutRot = (Face - OutPos).Rotation(); OutRot.Pitch -= 3.f;
		OutFOV = 34.f; OutFocus = FVector::Dist(OutPos, Face);
		return true;
	}
	if (const FStaged* Held = bLookReal ? Staged.Find(FocusId) : nullptr; Held && Held->bSeat)
	{
		// at the wheel of a wreck that belongs to the place: through its windscreen
		const FVector Face = RealBase.FindRef(FocusId)->GetBoneLocation(TEXT("head"));
		OutPos = Face + Fig->GetForwardVector() * 300.f + Fig->GetRightVector() * 60.f + FVector(0, 0, 20.f);
		OutRot = (Face - OutPos).Rotation(); OutRot.Pitch -= Below;
		OutFOV = 32.f; OutFocus = FVector::Dist(OutPos, Face);
		return true;
	}
	if (bLookReal && bSeatedFig && RealCar && CurStage != TEXT("bus_wreck"))
	{
		// a real car has a roof and doors: the front row is seen through the windscreen, whoever sits behind through their own window
		const FTransform Car = CarRoot->GetComponentTransform();
		// where the head is when it is still: a camera that follows every nod makes the viewer seasick
		const FVector* Still = CabinEyes.Find(FocusId);
		const FVector In = Still ? *Still : Car.InverseTransformPosition(RealBase.FindRef(FocusId)->GetBoneLocation(TEXT("head")));
		const bool bFront = !RealSeats.Num() || In.X > RealSeats[0].X - 45.f || FMath::Abs(In.Y) < 20.f;
		const float Side = In.Y < 0.f ? -1.f : 1.f;
		const FVector Face = Car.TransformPosition(In);
		if (IsCabinView())
		{
			// from the dashboard on the other side of the car, with whoever sits behind in the picture; the back row from between the front seats
			OutPos = Car.TransformPosition(bFront ? FVector(In.X + 66.f, FMath::Abs(In.Y) < 20.f ? 34.f : -In.Y * 0.35f, In.Z - 1.f) : FVector(In.X + 72.f, FMath::Abs(In.Y) < 20.f ? 6.f : -In.Y * 0.1f, In.Z + 3.f));
			OutRot = (Face - OutPos).Rotation(); OutRot.Pitch -= Below + 2.f;
			OutFOV = bFront ? 73.f : 71.f; OutFocus = FVector::Dist(OutPos, Face);
			return true;
		}
		OutPos = Car.TransformPosition(In + (bFront ? FVector(330.f, Side * 60.f, 12.f) : FVector(95.f, Side * 280.f, 6.f)));
		OutRot = (Face - OutPos).Rotation(); OutRot.Pitch -= Below;
		OutFOV = bTenseShot ? 32.f : 26.f; OutFocus = FVector::Dist(OutPos, Face);
		return true;
	}
	float Far = bSeatedFig ? 330.f : 270.f;
	if (bLookReal && !bSeatedFig)
	{
		// chosen once and kept while they speak, so that the picture does not jump when somebody moves
		const FVector At = Fig->GetComponentLocation();
		if (FocusPick.Who != FocusId || FocusPick.Stage != CurStage || FVector::Dist2D(FocusPick.At, At) > 100.f)
		{
			FocusPick = PickFocus(Fig, Head, Line);
			FocusSide = 0.f;
		}
		if (FocusPick.bNone) { return false; } // only the back of the head is to be had, or something is in the way everywhere: the wide picture stays
		Toward = FocusPick.Way; Far = FocusPick.Far;
	}
	else if (bLookReal) { Far += 50.f; }
	OutPos = Head + Toward * Far + FVector(0, 0, 10.f);
	OutRot = (Head - OutPos).Rotation();
	const float Lens0 = bTenseShot ? 34.f : 26.f;
	// nearer because of a wall or somebody in the way: a wider lens, so that the face stays as large
	OutFOV = bLookReal && !bSeatedFig ? FMath::RadiansToDegrees(2.f * FMath::Atan(FMath::Tan(FMath::DegreesToRadians(Lens0 * 0.5f)) * 320.f / Far)) : Lens0;
	const float Wider = OutFOV / Lens0;
	OutRot.Pitch -= (!bLookReal ? 5.f : bEndingLayout ? 3.f : bTenseShot ? Below * 2.f : Below) * Wider; // the lower third of the frame belongs to the text
	if (bLookReal && !bSeatedFig && !bEndingLayout)
	{
		// Calm: the room in the picture is in front of the face. Tense: it is behind the head, where they cannot see
		if (FocusSide == 0.f) { FocusSide = FacingSide(Fig, OutRot); }
		// in shares of the picture, so that the face stays in it whatever the lens
		const float Lens = FMath::Min(1.f, Tune(TEXT("cam.close"), 1.f));
		OutRot.Yaw -= FocusSide * Lens * FMath::Min((bTenseShot ? 5.5f : 2.5f) * Wider * Tune(TEXT("cam.empty"), 1.f), OutFOV * 0.3f) * (bTenseShot ? 1.f : -1.f);
	}
	if (bEndingLayout) { OutRot.Yaw += OutFOV * 0.22f; } // the right half belongs to the text
	OutFocus = FVector::Dist(OutPos, Head);
	return true;
}

void AWRDirector::AimFaceKey(bool bCloseUp)
{
	const USceneComponent* Fig = bCloseUp && bLookReal ? Figures.FindRef(FocusId).Get() : nullptr;
	const USkeletalMeshComponent* Base = Fig ? RealBase.FindRef(FocusId).Get() : nullptr;
	if (!FaceKey)
	{
		if (!Base) { return; }
		FaceKey = AddPointLight(Root, FVector::ZeroVector, FLinearColor(0.80f, 0.88f, 1.f), 0.f, 260.f);
		FaceKey->SetSourceRadius(25.f);
		FaceKey->SetVolumetricScatteringIntensity(0.f);
		FaceKey->LightingChannels.bChannel0 = false; // people and vehicles only
		FaceKey->LightingChannels.bChannel1 = true;
		FaceKey->MarkRenderStateDirty();
	}
	if (!Base) { FaceKey->SetIntensity(0.f); return; }
	// From the far side of the face, a little above it: the side towards the camera stays the darker one. Weak enough to vanish
	// where the scene has light of its own.
	const FVector Head = Base->GetBoneLocation(TEXT("head"));
	const float Eye = (float)(Camera->GetActorLocation() - Head).Rotation().Yaw;
	const bool bPicked = FocusPick.Who == FocusId && FocusPick.Stage == CurStage && Fig->GetAttachParent() != CarRoot;
	const float Off = FRotator::NormalizeAxis((bPicked ? FocusPick.Face : (float)Fig->GetForwardVector().Rotation().Yaw) - Eye);
	const float From = Eye + FMath::Clamp(Off + (Off < 0.f ? -30.f : 30.f), -80.f, 80.f);
	if (RealCar && Fig->GetAttachParent() == CarRoot && RealSeats.Num())
	{
		// in a car it has to stay under the roof: from above it lit the paint of the roof white. Nearer, and weaker by as much
		const FTransform Car = CarRoot->GetComponentTransform();
		FVector In = Car.InverseTransformPosition(Head + FRotator(0.f, From, 0.f).Vector() * 60.f);
		In.Y = FMath::Clamp(In.Y, -68.0, 68.0); In.Z = Car.InverseTransformPosition(Head).Z + 2.0;
		FaceKey->SetWorldLocation(Car.TransformPosition(In));
		FaceKey->SetIntensity(0.12f * Tune(TEXT("look.face"), 1.f));
		return;
	}
	FaceKey->SetWorldLocation(Head + FRotator(0.f, From, 0.f).Vector() * 105.f + FVector(0, 0, 40.f));
	FaceKey->SetIntensity(0.4f * Tune(TEXT("look.face"), 1.f));
}

void AWRDirector::OnEndingReveal(int32 Block)
{
	if (!Game || Game->GetScreen().Type != EWRScreenType::Ending) { return; }
	const FWRScreen& S = Game->GetScreen();
	const int32 LedgerBlocks = S.Ledger.Num() + 1; // the heading, then one per name
	FocusId.Reset();
	if (Block <= 0) { EndingBlackTarget = 0.f; }
	else if (Block <= LedgerBlocks) { EndingBlackTarget = 0.93f; } // the ledger is read on black
	else
	{
		EndingBlackTarget = 0.f;
		const int32 Index = Block - LedgerBlocks - 2;
		// who did not get on the boat stays in the last picture; the others are lines on the page
		const bool bStays = ShowsEnding() && S.Result != TEXT("arrived") && S.Result != TEXT("save_a_seat") && S.Result != TEXT("everybody_answers");
		if (!bStays && S.Stage == TEXT("coast") && S.Epilogues.IsValidIndex(Index) && Stages.Contains(TEXT("coast")))
		{
			LeaveEnding();
			// each epilogue gets its own shot: that one person, alone under the harbour lights
			for (const TPair<FString, TObjectPtr<USceneComponent>>& Fig : Figures) { if (Fig.Value && Fig.Value->GetAttachParent() == Root) { Fig.Value->SetVisibility(false, true); } } // the one before them
			for (const TPair<FString, TObjectPtr<USceneComponent>>& Fig : Figures)
			{
				const bool bThem = S.Epilogues[Index].Id == Fig.Key || S.Epilogues[Index].Id.StartsWith(Fig.Key + TEXT("_"));
				if (!bThem || !Fig.Value || Fig.Key == TEXT("player")) { continue; }
				Fig.Value->AttachToComponent(Root, FAttachmentTransformRules::KeepRelativeTransform);
				Fig.Value->SetRelativeLocationAndRotation(Stages[TEXT("coast")].Origin + FVector(1450, -140, 0), FRotator::ZeroRotator);
				Fig.Value->SetRelativeScale3D(FVector(1.0));
				Fig.Value->SetVisibility(true, true);
				Staged.Add(Fig.Key, FStaged()); // on their feet, whatever they did at the last stop, and turned to us from the start
				PlaceReal(Fig.Key, Fig.Value, INDEX_NONE);
				UseLook();
				FocusId = Fig.Key;
			}
		}
	}
	UpdateAudio();
}

bool AWRDirector::KeepsFacing(const FString& Who) const
{
	const FStaged* Fixed = Staged.Find(Who);
	return RealLeavers.Num() || RealSitting.Contains(Who) || IsActing(Who) || (Fixed && (Fixed->bFace || Fixed->bLie));
}

AWRDirector::FFocusPick AWRDirector::PickFocus(const USceneComponent* Fig, const FVector& Head, const FVector& Line) const
{
	FFocusPick Pick;
	Pick.Who = FocusId; Pick.Stage = CurStage; Pick.At = Fig->GetComponentLocation();

	// Which way the face looks: the body, the head of the pose they stay in, and the glance at the camera (TurnReal, PoseMove).
	const FStaged* Held = Staged.Find(FocusId);
	const bool bFixed = KeepsFacing(FocusId) && !(Held && Held->bDead);
	const bool bGlance = Held && Held->bFace && !Held->bLie && !RealLeavers.Num() && !RealSitting.Contains(FocusId) && !IsActing(FocusId);
	const float Body = bGlance ? Held->Face : (float)Fig->GetForwardVector().Rotation().Yaw;
	const float HeadYaw = Held && !RealSitting.Contains(FocusId) && !IsActing(FocusId) ? Held->HeadYaw : 0.f;
	const float Most = Held && Held->MoveAt >= 0.f ? 28.f : 58.f, Beside = BesideCamera(Fig);
	const auto FaceFrom = [&](float Way) // for a camera on that side of them
	{
		float Glance = bGlance ? FRotator::NormalizeAxis(Way + Beside - Body) : 0.f;
		Glance = FMath::Abs(Glance) > 100.f ? 0.f : FMath::Clamp(Glance, -Most, Most);
		return Body + HeadYaw * (1.f - FMath::Min(1.f, FMath::Abs(Glance) / 45.f)) + Glance;
	};

	// Who and what stands about: people and trunks as points, the rest as boxes. Whatever they stand on or in (the ground, a room,
	// a cab) is not in the way, and neither is what somebody wears or carries, nor anybody much lower than the face.
	struct FBlock { FTransform T; FBox Box; };
	TArray<FBlock> Blocks;
	TArray<FVector> Others;
	const auto Stands = [&Others, &Head](const USceneComponent* At, const USkeletalMeshComponent* Base)
	{
		if (Base && Base->GetBoneIndex(TEXT("head")) != INDEX_NONE && Base->GetBoneLocation(TEXT("head")).Z < Head.Z - 60.f) { return; }
		Others.Add(At->GetComponentLocation());
	};
	for (const TPair<FString, TObjectPtr<USceneComponent>>& O : Figures)
	{
		if (O.Value && O.Value.Get() != Fig && O.Value->IsVisible()) { Stands(O.Value.Get(), RealBase.FindRef(O.Key).Get()); }
	}
	const auto Look = [&](const USceneComponent* C)
	{
		if (!C || !C->IsVisible() || C->bHiddenInGame) { return; }
		for (const TPair<FString, TObjectPtr<USceneComponent>>& O : Figures) { if (O.Value && C->IsAttachedTo(O.Value.Get())) { return; } }
		if (const USkeletalMeshComponent* Base = Cast<USkeletalMeshComponent>(C))
		{
			if (!Cast<USkeletalMeshComponent>(C->GetAttachParent())) { Stands(C, Base); } // not the clothes one by one
			return;
		}
		if (C->ComponentHasTag(TEXT("Pine"))) { Others.Add(C->GetComponentLocation()); return; } // our own trees: a trunk, not a box as wide as their branches
		const UStaticMeshComponent* Mesh = Cast<UStaticMeshComponent>(C);
		if (!Mesh || !Mesh->GetStaticMesh() || Mesh->IsA<UInstancedStaticMeshComponent>() || Cast<USkeletalMeshComponent>(C->GetAttachParent())) { return; }
		FVector Min, Max;
		Mesh->GetLocalBounds(Min, Max);
		FBlock B; B.T = Mesh->GetComponentTransform(); B.Box = FBox(Min, Max);
		// straight up and down through them
		const FVector Low = B.T.InverseTransformPosition(Head - FVector(0, 0, 250)), High = B.T.InverseTransformPosition(Head + FVector(0, 0, 600));
		if (!FMath::LineBoxIntersection(B.Box, Low, High, High - Low)) { Blocks.Add(B); }
	};
	for (const USceneComponent* From : { (const USceneComponent*)RealSets.FindRef(CurStage).Get(), (const USceneComponent*)StageRoots.FindRef(CurStage).Get(), (const USceneComponent*)RealCar.Get(), (const USceneComponent*)RealStage.Get() })
	{
		if (!From) { continue; }
		TArray<USceneComponent*> Parts;
		From->GetChildrenComponents(true, Parts);
		for (const USceneComponent* C : Parts) { Look(C); }
	}
	for (const TObjectPtr<USceneComponent>& C : SeqParts) { Look(C.Get()); } // what an event has brought along
	FBox Room(ForceInit); // the places without snow, taken together, are the inside of a room
	if (const FSceneLook* Place = SceneLooks.Find(CurStage)) { for (const FBox& Dry : Place->Dry) { Room += Dry; } }
	const bool bInside = Room.IsValid && Room.IsInside(Head);

	const FVector Chin(0, 0, 12.f); // the whole face has to be clear, not only the eyes
	// the last close-up here: this one should stay on its side of the line between the two, so that they look at each other
	const bool bPair = FocusPick.Stage == CurStage && !FocusPick.bNone && FVector::Dist2D(FocusPick.At, Pick.At) > 20.f;
	const FVector Pair = Pick.At - FocusPick.At;
	const auto SideOf = [&](const FVector& P) { return Pair.X * (P.Y - FocusPick.At.Y) - Pair.Y * (P.X - FocusPick.At.X); };
	const double Was = bPair ? SideOf(FocusPick.At + FocusPick.Way * FocusPick.Far) : 0.0;
	float Least = 1.e6f, Order = 0.f;
	for (const float Turn : { 26.f, -26.f, 0.f, 48.f, -48.f, 70.f, -70.f, 95.f, -95.f, 120.f, -120.f, 150.f, -150.f, 180.f })
	{
		const FVector Way = Line.RotateAngleAxis(Turn, FVector::UpVector);
		if (!bFixed && FMath::Abs(Turn) > 71.f) { continue; } // they turn to the camera: no need to go round them
		const float WayYaw = (float)Way.Rotation().Yaw, Face = bFixed ? FaceFrom(WayYaw) : WayYaw;
		const float Away = FMath::Abs(FRotator::NormalizeAxis(WayYaw - Face)); // how far the face is turned from this side
		for (const float Far : { 320.f, 240.f, 170.f })
		{
			float Clear = 1000.f;
			for (const FVector& O : Others)
			{
				const FVector To = (O - Pick.At) * FVector(1, 1, 0);
				const float Along = (float)FVector::DotProduct(To, Way);
				if (Along > 20.f && Along < Far + (Far > 300.f ? 160.f : 60.f)) { Clear = FMath::Min(Clear, (float)(To - Way * Along).Size()); }
			}
			const FVector Eye = Head + Way * Far + FVector(0, 0, 10.f);
			bool bBlocked = bInside && !Room.ExpandBy(-25.f).IsInside(Eye);
			for (int32 b = 0; b < Blocks.Num() && !bBlocked; ++b)
			{
				const FVector A = Blocks[b].T.InverseTransformPosition(Head - Chin), E = Blocks[b].T.InverseTransformPosition(Eye - Chin);
				bBlocked = FMath::LineBoxIntersection(Blocks[b].Box, A, E, E - A);
			}
			const float Bad = FMath::Max(0.f, Away - 35.f) + Order + (320.f - Far) * 0.1f + FMath::Max(0.f, (Far > 300.f ? 85.f : 65.f) - Clear) * 1.5f
				+ (bBlocked ? 400.f : 0.f) + (bPair && Was * SideOf(Pick.At + Way * Far) < 0.0 ? 12.f : 0.f);
			if (Bad < Least) { Least = Bad; Pick.Way = Way; Pick.Far = Far; Pick.Face = Face; Pick.bNone = bBlocked || Away > 90.f; }
		}
		Order += 3.f;
	}
	return Pick;
}

float AWRDirector::BesideCamera(const USceneComponent* Fig) const
{
	int32 Index = 0;
	for (const TPair<FString, TObjectPtr<USceneComponent>>& F : Figures) { ++Index; if (F.Value.Get() == Fig) { break; } }
	return Index % 2 ? 34.f : -34.f;
}

float AWRDirector::FacingSide(const USceneComponent* Fig, const FRotator& View) const
{
	// somebody who stands freely may not have turned yet
	if (!KeepsFacing(FocusId)) { return BesideCamera(Fig) > 0.f ? -1.f : 1.f; }
	const FVector Right = FVector::CrossProduct(FVector::UpVector, View.Vector());
	return FVector::DotProduct(FRotator(0, FocusPick.Face, 0).Vector(), Right) >= 0.f ? 1.f : -1.f;
}

bool AWRDirector::IsTenseChoice() const
{
	static const TCHAR* TenseEvents[] = { TEXT("n_headlights"), TEXT("n_wolves"), TEXT("n_theft"), TEXT("n_strangers"), TEXT("r_checkpoint"), TEXT("r_ice"), TEXT("x_last_resort"),
		TEXT("n_window"), TEXT("n_walker"), TEXT("n_voice"), TEXT("n_ribbon"), TEXT("n_frequency"), TEXT("r_walker"), TEXT("r_standing"), TEXT("r_roadcrew"), TEXT("r_grey_coats"), TEXT("r_stew"), TEXT("n_red_bag"),
		TEXT("r_voice"), TEXT("r_kid"), TEXT("x_kid"), TEXT("n_meeting"), TEXT("n_boxes"),
		TEXT("n_trees"), TEXT("n_dog"), TEXT("n_buried"), TEXT("n_above"), TEXT("n_chair"),
		TEXT("s_ambulance"), TEXT("s_phone"), TEXT("s_cellar"), TEXT("s_vault"), TEXT("s_under"), TEXT("s_sled"),
		TEXT("x_narrows"), TEXT("x_narrows_hold"), TEXT("h_walk") }; // not h_seat: nobody is in danger there
	const FWRScreen& S = Game->GetScreen();
	if (IsLeading() || S.Type == EWRScreenType::Ending || S.Choices.Num() < 2) { return false; }
	for (const TCHAR* E : TenseEvents) { if (PendingEvent == E) { return true; } } // only until it is answered: not the map or the camp after it
	return false;
}

const FWRShot* AWRDirector::RestShot() const
{
	if (Hold.bShot) { return &Hold.Shot; }
	if (!VoiceId.IsEmpty())
	{
		const FSceneLook* Here = SceneLooks.Find(CurStage);
		if (const FWRShot* Theirs = Here ? Here->Voices.Find(VoiceId) : nullptr) { return Theirs; }
	}
	const FWRStageDef* D = Stages.Find(CurStage);
	return D && D->Shots.Num() ? &D->Shots[FMath::Clamp(CurShot, 0, D->Shots.Num() - 1)] : nullptr;
}

void AWRDirector::Flash(const FVector& At, const FLinearColor& Color, float Candelas)
{
	if (!FlashLight) { FlashLight = AddPointLight(Root, At, Color, Candelas, 4000.f); }
	FlashLight->SetWorldLocation(At);
	FlashLight->SetLightColor(Color);
	FlashLight->SetIntensity(Candelas);
	FlashLight->SetVisibility(true);
	FlashTime = 0.12f;
}

void AWRDirector::TickCine(float Dt)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();

	// ----- keys and clicks that are not on a button: next line, skip
	if (PC && PC->PlayerInput && !bWalking && Hud.IsValid())
	{
		const bool bNext = PC->WasInputKeyJustPressed(EKeys::LeftMouseButton) || PC->WasInputKeyJustPressed(EKeys::SpaceBar) || PC->WasInputKeyJustPressed(EKeys::Enter);
		const bool bSkip = PC->WasInputKeyJustPressed(EKeys::RightMouseButton) || PC->WasInputKeyJustPressed(EKeys::Escape);
		if (Seq.IsValid()) { if (bSkip) { SkipSequence(); } }
		else if (CardTime >= 0.f) { if ((bNext || bSkip) && CardTime > 0.5f && CardTime < 2.4f) { CardTime = 2.4f; } }
		else if (bSkip) { Hud->SkipText(); }
		else if (bNext) { Hud->Advance(); }
	}

	// ----- title card: to black, the words, back
	if (CardTime >= 0.f)
	{
		CardTime += Dt;
		CardBlack = FMath::Clamp(FMath::Min(CardTime / 0.35f, (3.2f - CardTime) / 0.7f), 0.f, 1.f);
		if (CardTime >= 3.2f) { CardTime = -1.f; CardBlack = 0.f; }
	}
	const bool bWide = Seq.IsValid() || CardTime >= 0.f || (Game->GetScreen().Cine == TEXT("scene") && !bMirror && Game->GetScreen().Type != EWRScreenType::Ending);
	Letterbox = FMath::FInterpTo(Letterbox, bWide ? 1.f : 0.f, Dt, 3.f);
	EndingBlack = FMath::FInterpTo(EndingBlack, EndingBlackTarget, Dt, 1.2f);

	// ----- the last look: red tail lights on the people you left, and the snow closing
	if (bMirror && !Seq.IsValid())
	{
		MirrorTime += Dt;
		if (!MirrorLight) { MirrorLight = AddPointLight(Root, FVector::ZeroVector, FLinearColor(1.f, 0.06f, 0.03f), 0.f, 9000.f); }
		if (Camera)
		{
			const FVector Cam = Camera->GetActorLocation();
			MirrorLight->SetWorldLocation(Cam + Camera->GetActorForwardVector() * 900.f + FVector(0, 0, -40));
			MirrorLight->SetIntensity(170.f);
			MirrorLight->SetVisibility(true);
		}
		SnowTarget = 1.f;
		FogTarget = FMath::Min(0.09f, 0.02f + MirrorTime * 0.004f);
	}
	else if (MirrorLight) { MirrorLight->SetVisibility(false); }

	if (FlashLight && FlashTime > 0.f)
	{
		FlashTime -= Dt;
		if (FlashTime <= 0.f) { FlashLight->SetVisibility(false); }
	}

	// ----- wipers and footsteps
	const bool bWet = Game->GetWeatherId() != TEXT("clear");
	for (USceneComponent* Wiper : Wipers)
	{
		if (Wiper) { Wiper->SetRelativeRotation(FRotator(0, 0, (CurStage == TEXT("car_interior") && bWet && !IsParked()) ? FMath::Sin(Clock * 3.4f) * 40.f : 62.f)); }
	}
	// the blades knock at each end of their way, in time with the picture
	if (Audio && bWet && CurStage == TEXT("car_interior") && !IsParked() && !bMenu && !Seq.IsValid() && !bFrozen)
	{
		const int32 Beat = FMath::FloorToInt32(Clock * 3.4f / PI + 0.5f);
		if (Beat != WiperBeat) { WiperBeat = Beat; const float Vol = Tune(TEXT("sound.wipers"), 0.3f) * FMath::FRandRange(0.6f, 1.1f) * (bHush ? 0.4f : 1.f); if (Vol > 0.f) { Audio->PlayOnce(FName(*FString::Printf(TEXT("wipe%d"), FMath::RandRange(1, 4))), Vol, Beat % 2 ? 0.2f : -0.2f); } }
	}
	if (bWalking && Audio)
	{
		const float Step = FMath::FloorToFloat(WalkBob / PI);
		if (Step != StepClock) { StepClock = Step; Audio->PlayOnce(FName(*FString::Printf(TEXT("step%d"), 1 + (int32)Step % 4)), 0.7f, (int32)Step % 2 ? 0.15f : -0.15f); }
	}

	if (Seq.IsValid()) { TickSequence(Dt); }
	else if (AfterBlack > 0.f) { AfterBlack -= FMath::Min(Dt, 0.05f); SeqFade = FMath::Clamp(AfterBlack / 0.35f, 0.f, 1.f); } // counted in short steps: a slow frame must not eat it
	TickMoment(Dt);
	TickSound(Dt);
	TickTalk(Dt);
	if (Audio) { Audio->Tick(Dt); }

	// -WRAutoChoice=shoot -WRAutoChoiceAt=30 : make a choice by itself, for checking an outcome sequence
	if (!AutoChoice.IsEmpty() && !bAutoChoiceDone && AutoChoiceAt > 0.f && Clock > AutoChoiceAt && !IsBusy())
	{
		bAutoChoiceDone = true;
		UE_LOG(LogWhiteout, Display, TEXT("Auto-choice '%s' on '%s'."), *AutoChoice, *Game->GetScreen().Title);
		Choose(AutoChoice);
	}
}

void AWRDirector::TickFigures(float Dt)
{
	// Standing figures breathe, sway, turn to whoever the camera is on, and sag when they are hurt.
	const FVector FocusAt = (!FocusId.IsEmpty() && Figures.FindRef(FocusId)) ? Figures.FindRef(FocusId)->GetComponentLocation() : (Camera ? Camera->GetActorLocation() : FVector::ZeroVector);
	int32 Index = 0;
	for (const TPair<FString, TObjectPtr<USceneComponent>>& Fig : Figures)
	{
		++Index;
		USceneComponent* C = Fig.Value;
		if (!C || !C->IsVisible() || C->GetAttachParent() != Root || FigDown.Contains(Fig.Key) || IsActing(Fig.Key)) { continue; }
		FVector To = FocusAt - C->GetComponentLocation();
		const auto SomebodyElse = [&]() // people look at each other, a different one every so often; hardly ever at the camera
		{
			TArray<USceneComponent*> Others;
			for (const TPair<FString, TObjectPtr<USceneComponent>>& O : Figures) { if (O.Value && O.Value != C && O.Value->IsVisible() && O.Value->GetAttachParent() == Root) { Others.Add(O.Value); } }
			return Others.Num() ? Others[(Index * 3 + FMath::FloorToInt32((Clock + Index * 2.7f) / (9.f + Index * 1.3f))) % Others.Num()]->GetComponentLocation() : FocusAt;
		};
		const FVector Watch = Hold.bLookOut ? C->GetComponentLocation() * 2.0 - Hold.LookAt : Hold.LookAt; // what a moment gives them to look at
		if (FocusId.IsEmpty()) { To = (Hold.bLook ? Watch : SomebodyElse()) - C->GetComponentLocation(); }
		const float WantYaw = (Fig.Key == FocusId && Camera) ? (Camera->GetActorLocation() - C->GetComponentLocation()).Rotation().Yaw : To.Rotation().Yaw;
		const FRotator Now = C->GetRelativeRotation();
		if (bLookReal && RealBase.Contains(Fig.Key))
		{
			if (RealLeavers.Num() || RealSitting.Contains(Fig.Key)) { continue; } // still getting out of the bus, or sitting by the fire
			// a real person moves by themselves; they only turn, unhurried. People look at who is talking, or at each
			// other, a different one every so often; hardly ever at the camera
			FVector At = FocusAt;
			if (Fig.Key == FocusId) { At = C->GetComponentLocation() + (Camera->GetActorLocation() - C->GetComponentLocation()).RotateAngleAxis(Index % 2 ? 34.f : -34.f, FVector::UpVector); } // FacingSide knows this too
			else if (FocusId.IsEmpty()) { At = Hold.bLook ? Watch : SomebodyElse(); }
			const float Aim = (At - C->GetComponentLocation()).Rotation().Yaw;
			TurnReal(Fig.Key, C, Aim, Dt);
			continue;
		}
		const float Yaw = FMath::FixedTurn(Now.Yaw, WantYaw, 140.f * Dt);
		const bool bHurt = FigHurt.Contains(Fig.Key);
		const float Sway = FMath::Sin(Clock * 0.9f + Index * 1.7f) * 1.6f;
		C->SetRelativeRotation(FRotator(bHurt ? -11.f + Sway * 0.5f : Sway * 0.4f, Yaw, Sway + (bHurt ? 5.f : 0.f)));
	}
}

// ------------------------------------------------------------------ playing a sequence

void AWRDirector::PlaySequence(TSharedPtr<FWRSequence> InSeq)
{
	Seq = InSeq;
	bTextCut = false;
	SeqTime = SeqOver = 0.f; SeqSubLeft = 0.f; SeqSubNow.Reset(); bSeqVoiced = bSeqListen = false;
	SeqFade = 1.f;
	NextHold = Seq->During;
	OnScreenChanged(true);
	TickMoment(0.f); // everybody in their first pose while it is still black
	UE_LOG(LogWhiteout, Display, TEXT("Sequence '%s' started (%.0f seconds)."), *Seq->Name, Seq->Length);
	JumpSequence();
}

void AWRDirector::JumpSequence()
{
	// for checking a late part of a long sequence without sitting through the start of it
	float From = 0.f;
	if (FParse::Value(FCommandLine::Get(), TEXT("WRSeqFrom="), From) && From > 0.f && From < Seq->Length)
	{
		SeqTime = From;
		for (FWRSeqMove& M : Seq->Moves) { if (USceneComponent* C = M.Comp.Get()) { if (M.T1 < From) { C->SetWorldLocationAndRotation(M.B, M.RB); M.bDone = true; } } }
		for (FWRSeqCue& C : Seq->Cues) { if (C.T < From) { C.bDone = true; if (!C.bSound && C.Fn) { C.Fn(); } } }
		for (FWRSeqSub& Sub : Seq->Subs) { if (Sub.T0 < From) { Sub.bStarted = true; } }
	}
}

void AWRDirector::ClearSeqProps()
{
	EndMoment();
	for (int32 i = SeqParts.Num() - 1; i >= 0; --i) { if (SeqParts[i]) { SeqParts[i]->DestroyComponent(); } }
	SeqParts.Reset();
	SeqNamed.Reset();
	// a fire lit for the event has gone with it
	for (int32 i = FlickerLights.Num() - 1; i >= 0; --i) { if (!IsValid(FlickerLights[i])) { FlickerLights.RemoveAt(i); FlickerBase.RemoveAt(i); } }
	FlameCards.RemoveAll([](const TObjectPtr<USceneComponent>& C) { return !IsValid(C); });
	Embers.RemoveAll([](const FEmber& E) { return !E.Dot.IsValid(); });
	SnowDry.Reset();
	SnowRun = FVector::ZeroVector;
	for (int32 i = ArtActors.Num() - 1; i >= 0; --i)
	{
		if (!ArtActors[i] || !ArtActors[i]->GetAttachParentActor()) { if (ArtActors[i]) { ArtActors[i]->Destroy(); } ArtActors.RemoveAt(i); }
	}
	PropsEvent.Reset();
}

void AWRDirector::SkipSequence()
{
	if (!Seq.IsValid()) { return; }
	// jump to the end state: everything that moves is where it would have ended, nothing noisy fires late
	for (FWRSeqMove& M : Seq->Moves) { if (USceneComponent* C = M.Comp.Get()) { C->SetWorldLocationAndRotation(M.B, M.RB); } }
	for (FWRSeqCue& C : Seq->Cues) { if (!C.bDone && !C.bSound && C.Fn) { C.Fn(); } C.bDone = true; }
	TArray<FString> Rest;
	for (const FWRSeqSub& Sub : Seq->Subs) { bTextCut = bTextCut || !Sub.bStarted; if (!Sub.bStarted) { Rest.Add(Sub.Line.Text); } }
	if (Seq->bPage) { SoundSkipLines(Rest); } // also what was waiting for the end of the last line
	bTextCut = bTextCut || SeqSubLeft > 0.5f;
	if (Audio) { Audio->StopVoice(); Audio->StopOnce(); }
	EndTalk(); CabinQuiet();
	UE_LOG(LogWhiteout, Display, TEXT("Sequence '%s' skipped at %.1f s."), *Seq->Name, SeqTime);
	FinishSequence();
}

void AWRDirector::FinishSequence()
{
	if (!Seq.IsValid()) { return; }
	const FString Name = Seq->Name;
	bTextShown = Seq->bTextShown;
	const bool bKeep = Seq->bKeepProps;
	if (Seq->bPage) { SoundLineOver(); }
	if (Moment.IsValid()) { SeqTime = Seq->Length; TickMoment(0.f); } // skipped or not, they are where they end up
	NextHold = Seq->After;
	// they change from the movement of the film to the way they stand on the next screen: that takes a frame or two, and nobody should see it
	AfterBlack = SeqFade > 0.9f || RealLeavers.Num() ? 0.55f : 0.f;
	EndLeavers();
	Seq.Reset();
	bSeqScroll = false;
	bRealIntro = false;
	bRealStorm = false;
	SeqFade = AfterBlack > 0.f ? 1.f : 0.f;
	if (!bKeep) { ClearSeqProps(); }
	OnScreenChanged(true);
	UE_LOG(LogWhiteout, Display, TEXT("Sequence '%s' finished. Screen: '%s'."), *Name, *Game->GetScreen().Title);
}

FString AWRDirector::GetSeqSubtitle(bool bSubtitles) const
{
	if (!Seq.IsValid() || (!bSubtitles && bSeqVoiced && Seq->bPage)) { return FString(); }
	return SeqSubLeft > 0.f ? SeqSubNow : FString();
}

void AWRDirector::TickSequence(float Dt)
{
	FWRSequence& S = *Seq;
	// a line is never cut off: the next one waits for it, and the last shot holds until everything is said
	SeqSubLeft -= Dt;
	bool bUnsaid = SeqSubLeft > 0.f;
	for (const FWRSeqSub& Sub : S.Subs) { bUnsaid = bUnsaid || !Sub.bStarted; }
	Dt *= Tune(TEXT("pace.sequence"), 1.f); // after the words: a voice always takes as long as it takes
	const float Was = SeqTime;
	SeqTime = bUnsaid ? FMath::Min(SeqTime + Dt, FMath::Max(SeqTime, S.HoldAt > 0.f ? S.HoldAt : S.Length - 0.05f)) : SeqTime + Dt;
	SeqOver += Was + Dt - SeqTime;
	const float T = SeqTime;

	if (S.Before) { S.Before(T); }
	for (FWRSeqMove& M : S.Moves)
	{
		USceneComponent* C = M.Comp.Get();
		if (!C || M.bDone || T < M.T0) { continue; }
		M.bDone = T >= M.T1;
		const float Began = M.From > 0.f ? M.From : M.T0, A = Smooth((T - Began) / FMath::Max(0.01f, M.T1 - Began));
		C->SetWorldLocationAndRotation(FMath::Lerp(M.A, M.B, A), FQuat::Slerp(M.RA.Quaternion(), M.RB.Quaternion(), A).Rotator());
	}
	if (S.Tick) { S.Tick(T + SeqOver); }
	for (FWRSeqCue& C : S.Cues)
	{
		if (!C.bDone && T >= C.T) { C.bDone = true; if (C.Fn) { C.Fn(); } }
	}
	for (FWRSeqSub& Sub : S.Subs)
	{
		if (Sub.bStarted) { continue; }
		if (T >= Sub.T0 && SeqSubLeft <= 0.f)
		{
			Sub.bStarted = true;
			const FString File = Sub.File.IsEmpty() ? WRLines::FindVoiceFile(Sub.Line) : Sub.File;
			float Away = 1.6f;
			const FString Lips = FaceOf(Sub.Who);
			const float Side = VoicePan(Lips, &Away);
			const float Voice = (!File.IsEmpty() && Audio) ? Audio->PlayVoice(File, (Sub.File.IsEmpty() ? 1.f : 1.6f) * VoiceTrim(Sub.Who.IsEmpty() ? Sub.Line.Speaker : Sub.Who), Side, Away) : 0.f;
			FString Said = Sub.Line.Text; Said.Split(TEXT(": "), nullptr, &Said);
			BeginTalk(Lips, File, Said);
			bSeqVoiced = Voice > 0.f; bSeqListen = Sub.bListen;
			if (Sub.Line.bDialogue) { CabinSays(Sub.Who.IsEmpty() ? Sub.Line.Speaker : Sub.Who, Said, Voice > 0.f ? Voice : 1.2f + 0.055f * Said.Len()); }
			// a marked line has no quotation marks to show that somebody says it: put the name in front, unless the intro has done so
			const FString Who = Sub.Line.bDialogue && Said == Sub.Line.Text && !Sub.Line.Text.StartsWith(TEXT("\"")) ? GetSpeakerLabel(Sub.Line.Speaker) : FString();
			SeqSubNow = Who.IsEmpty() ? Sub.Line.Text : Who + TEXT(": ") + Sub.Line.Text;
			SeqSubLeft = Voice > 0.f ? Voice + 0.3f : FMath::Max(0.5f, Sub.T1 - Sub.T0);
			if (S.bPage) { SoundOnLine(Sub.Line.Text, SeqSubLeft); SeqSubLeft += LineHold; }
		}
		break;
	}
	float FadeNow = 0.f;
	for (const FWRSeqFade& F : S.Fades)
	{
		if (T >= F.T0) { FadeNow = FMath::Lerp(F.A0, F.A1, FMath::Clamp((T - F.T0) / FMath::Max(0.01f, F.T1 - F.T0), 0.f, 1.f)); }
	}
	SeqFade = FadeNow;

	int32 Cur = INDEX_NONE;
	for (int32 i = 0; i < S.Cams.Num(); ++i) { if (T >= S.Cams[i].T) { Cur = i; } }
	if (Cur != INDEX_NONE)
	{
		const bool bOther = bSeqListen && S.Listen.Num() && Cur == S.Cams.Num() - 1;
		const FWRSeqCam& C = bOther ? S.Listen[0] : S.Cams[Cur];
		const float End = S.Cams.IsValidIndex(Cur + 1) ? S.Cams[Cur + 1].T : S.Length;
		float A = FMath::Clamp((T - C.T - C.Wait) / FMath::Max(0.01f, End - C.T - C.Wait), 0.f, 1.f);
		if (C.bSettle) { A = 1.f - FMath::Square(1.f - A); }
		if (C.Wait > 0.f) { A = A * A * (2.f - A); } // out of standing still, and still going when the cut comes
		SeqCamPos = FMath::Lerp(C.P0, C.P1, A);
		FVector SeqLook = FMath::Lerp(C.L0, C.L1, A);
		if (C.bOnCar && CarRoot) { const FTransform Car = CarRide * CarRoot->GetComponentTransform(); SeqCamPos = Car.TransformPosition(SeqCamPos); SeqLook = Car.TransformPosition(SeqLook); } // it rocks with the car it is fixed to
		SeqCamRot = (SeqLook - SeqCamPos).Rotation();
		SeqCamRot.Roll = FMath::Lerp(C.Roll0, C.Roll1, C.RollEase == 1 ? A * A : C.RollEase == 2 ? 1.f - FMath::Pow(1.f - A, 3.f) : Smooth(A));
		const float Shake = C.Shake * Tune(TEXT("cam.shake"), 1.f);
		SeqCamRot.Pitch += Shake * 0.5f * (FMath::Sin(T * 13.1f) + FMath::Sin(T * 7.7f + 1.f));
		SeqCamRot.Yaw += Shake * 0.5f * (FMath::Sin(T * 11.3f + 2.f) + FMath::Sin(T * 5.9f));
		SeqCamRot.Roll += Shake * 0.4f * FMath::Sin(T * 9.1f);
		if (C.Jolt > 0.f)
		{
			const float S1 = T - C.T, J = C.Jolt * Tune(TEXT("cam.shake"), 1.f) * FMath::Exp(-C.Calms * S1);
			SeqCamPos += FRotationMatrix(SeqCamRot).TransformVector(FVector(16.f * FMath::Sin(S1 * 21.f), 11.f * FMath::Sin(S1 * 37.f), -14.f * FMath::Sin(S1 * 29.f))) * J;
			SeqCamRot.Pitch -= 9.f * J * FMath::Sin(S1 * 33.f);
			SeqCamRot.Yaw += 7.f * J * FMath::Sin(S1 * 41.f);
		}
		SeqCamFOV = FMath::Lerp(C.FOV0, C.FOV1, A);
		SeqFocus = C.Focus1 > 0.f ? FMath::Lerp(C.Focus, C.Focus1, Smooth((T - C.T - C.FocusAt) / 0.8f)) : C.Focus;
		if (const USkeletalMeshComponent* Who = C.Track.IsEmpty() ? nullptr : RealBase.FindRef(C.Track).Get()) { SeqFocus = FMath::Max(40.f, (float)FVector::DotProduct(Who->GetBoneLocation(TEXT("head")) - SeqCamPos, SeqCamRot.Vector())); }
		SeqStop = C.Stop;
		if (bOther) { Cur = S.Cams.Num(); } // a picture of its own
		if (Cur != SeqCamWas)
		{
			// a real cut, not a shot that goes on: say so, or the engine leaves out for one picture whatever was hidden in the last shot (a head, say)
			const FWRSeqCam* P = S.Cams.IsValidIndex(SeqCamWas) && SeqCamWas < Cur ? &S.Cams[SeqCamWas] : nullptr;
			const bool bGoesOn = P && FVector::Dist(P->P1, C.P0) < 5.f && FVector::Dist(P->L1, C.L0) < 5.f;
			APlayerController* PC = GetWorld()->GetFirstPlayerController();
			if (!bGoesOn && PC && PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); }
			SeqCamWas = Cur;
		}
	}
	if (T >= S.Length) { FinishSequence(); }
}

// ------------------------------------------------------------------ props

USceneComponent* AWRDirector::AddVehicle(USceneComponent* Parent, const FVector& Loc, float Yaw, const FLinearColor& Color, float Candelas)
{
	USceneComponent* G = AddGroup(Parent, Loc, FRotator(0, Yaw, 0));
	Box(G, FVector(0, 0, 62), FVector(440, 185, 72), Color);
	Box(G, FVector(-25, 0, 128), FVector(230, 172, 62), Color * 0.7f);
	Box(G, FVector(-25, 0, 162), FVector(240, 180, 8), CnSnow);
	for (int32 sx = -1; sx <= 1; sx += 2) { for (int32 sy = -1; sy <= 1; sy += 2) { AddShape(G, Cylinder, FVector(sx * 140, sy * 88, 34), FRotator(0, 0, 90), FVector(0.68f, 0.68f, 0.28f), CnDark); } }
	for (int32 sy = -1; sy <= 1; sy += 2)
	{
		if (Candelas > 0.f)
		{
			AddShape(G, Sphere, FVector(222, sy * 62, 70), FRotator::ZeroRotator, FVector(0.2f), FLinearColor(1.f, 0.95f, 0.8f) * 14.f, true);
			AddSpotLight(G, FVector(236, sy * 62, 70), FRotator(-3, sy * 2.f, 0), FLinearColor(1.f, 0.93f, 0.8f), Candelas, 6500.f, 30.f, sy < 0);
		}
		Box(G, FVector(-221, sy * 66, 72), FVector(5, 26, 12), FLinearColor(1.f, 0.03f, 0.02f) * (Candelas > 0.f ? 4.f : 0.3f), FRotator::ZeroRotator, Candelas > 0.f);
	}
	return G;
}

// ------------------------------------------------------------------ the opening: the bus crash

/** What is said on the bus, as the subtitles of the crash. */
void AWRDirector::AddOpeningSubs(FWRSequence& S, bool bToVoice)
{
	// bToVoice: the realistic crash, which is longer. The last line is for after the crash; there the radio speaks instead
	const float Old[] = { 0.8f, 6.4f, 12.f, 15.4f, 24.4f }, OldEnd[] = { 4.4f, 11.f, 14.8f, 18.4f, 29.6f }, New[] = { 0.8f, 5.2f, 12.8f, 17.4f }, NewEnd[] = { 4.6f, 11.4f, 16.4f, 21.4f };
	const float* Start = bToVoice ? New : Old;
	const float* End = bToVoice ? NewEnd : OldEnd;
	const TArray<FWRJ>& Paras = Game->GetOpening()[TEXT("cinematic")].Arr;
	for (int32 p = 0; p < Paras.Num() && p < (bToVoice ? 4 : 5); ++p)
	{
		TArray<FWRLine> Lines;
		for (const FString& P : Game->Speak(Paras[p])) { Lines.Append(WRLines::Split(P, Game->FindTemplate(P), NameToId)); }
		int32 Total = 0;
		for (const FWRLine& L : Lines) { Total += L.Text.Len() + 20; }
		float At = Start[p];
		for (const FWRLine& L : Lines)
		{
			FWRSeqSub Sub; Sub.Line = L; Sub.T0 = At;
			At += (End[p] - Start[p]) * (L.Text.Len() + 20) / FMath::Max(1, Total);
			Sub.T1 = At - 0.1f;
			S.Subs.Add(Sub);
		}
	}
}

TSharedPtr<FWRSequence> AWRDirector::BuildCrashSequence()
{
	if (bRealWreck) { if (TSharedPtr<FWRSequence> Real = BuildRealCrash()) { return Real; } }
	ClearSeqProps();
	const FVector O = Stages[TEXT("car_interior")].Origin;
	const FVector W = Stages[TEXT("bus_wreck")].Origin;
	TSharedPtr<FWRSequence> Out = MakeShared<FWRSequence>();
	FWRSequence& S = *Out;
	S.Name = TEXT("the wreck: bus crash");
	S.Length = 30.f;
	S.bTextShown = true;

	// the bus, upright and whole, with people in it
	bCaptureSeq = true;
	USceneComponent* Bus = AddGroup(Root, O);
	const FLinearColor Yellow(0.75f, 0.47f, 0.06f);
	Box(Bus, FVector(0, 0, 55), FVector(1100, 250, 12), CnDark);
	Box(Bus, FVector(0, 0, 305), FVector(1100, 256, 10), Yellow);
	for (int32 sy = -1; sy <= 1; sy += 2)
	{
		Box(Bus, FVector(0, sy * 125, 110), FVector(1100, 8, 110), Yellow);
		Box(Bus, FVector(0, sy * 125, 290), FVector(1100, 8, 24), Yellow);
		for (int32 i = -3; i <= 3; ++i) { Box(Bus, FVector(i * 180, sy * 125, 225), FVector(10, 8, 120), Yellow); }
		Box(Bus, FVector(546, sy * 120, 225), FVector(8, 10, 150), Yellow);
		AddShape(Bus, Sphere, FVector(553, sy * 85, 95), FRotator::ZeroRotator, FVector(0.22f), FLinearColor(1.f, 0.95f, 0.8f) * 14.f, true);
		AddSpotLight(Bus, FVector(570, sy * 85, 95), FRotator(-4, sy * 2.f, 0), FLinearColor(1.f, 0.93f, 0.8f), 110.f, 6500.f, 30.f, sy < 0);
		for (int32 sx = -1; sx <= 1; sx += 2) { AddShape(Bus, Cylinder, FVector(sx * 360, sy * 118, 45), FRotator(0, 0, 90), FVector(0.9f, 0.9f, 0.3f), CnDark); }
	}
	Box(Bus, FVector(-548, 0, 180), FVector(8, 250, 250), Yellow);
	Box(Bus, FVector(505, 0, 118), FVector(70, 240, 60), CnDark);
	Box(Bus, FVector(430, -70, 150), FVector(14, 70, 90), CnDark);
	AddFigure(Bus, FVector(450, -70, 70), FLinearColor(0.1f, 0.12f, 0.2f), 0.7f); // the driver
	AddPointLight(Bus, FVector(0, 0, 275), FLinearColor(1.f, 0.8f, 0.55f), 1.6f, 800.f);
	FRandomStream Rng(41);
	for (int32 Row = 0; Row < 8; ++Row)
	{
		for (int32 sy = -1; sy <= 1; sy += 2)
		{
			const float X = -460.f + Row * 105.f;
			Box(Bus, FVector(X, sy * 72, 100), FVector(12, 92, 80), FLinearColor(0.05f, 0.07f, 0.1f));
			if (Rng.FRand() < 0.7f)
			{
				const float Grey = Rng.FRandRange(0.08f, 0.3f);
				AddFigure(Bus, FVector(X + 26, sy * (72 + Rng.FRandRange(-18, 18)), 70), FLinearColor(Grey * Rng.FRandRange(0.7f, 1.5f), Grey, Grey * Rng.FRandRange(0.7f, 1.5f)), 0.66f);
			}
		}
	}
	bCaptureSeq = false;
	SeqNamed.Add(TEXT("bus"), Bus);

	AddOpeningSubs(S);

	// small headlights in a big dark country; inside, warm and dull; the slide, from outside; the roll, from inside
	S.Cams.Add(Cut(0.f, O + FVector(-1700, -2300, 950), O + FVector(-1350, -2200, 900), O + FVector(300, 0, 80), O + FVector(300, 0, 80), 30.f));
	S.Cams.Add(Cut(6.f, O + FVector(-410, 0, 228), O + FVector(-330, 0, 226), O + FVector(700, 0, 185), O + FVector(700, 0, 185), 70.f, 0.25f));
	S.Cams.Add(Cut(12.f, O + FVector(1080, -620, 70), O + FVector(960, -540, 80), O + FVector(100, 0, 150), O + FVector(100, -220, 150), 45.f, 0.3f));
	S.Cams.Add(Cut(15.5f, O + FVector(-380, 10, 226), O + FVector(-360, 20, 220), O + FVector(700, 0, 185), O + FVector(700, -160, 140), 72.f, 1.7f, 0.f, 52.f));
	S.Cams.Add(Cut(18.7f, O + FVector(-380, 10, 226), O + FVector(-380, 10, 226), O + FVector(700, 0, 185), O + FVector(700, 0, 185), 72.f));
	S.Cams.Add(Cut(23.5f, W + FVector(150, -260, 45), W + FVector(165, -240, 50), W + FVector(471, 230, 90), W + FVector(471, 230, 90), 50.f, 0.2f, 80.f, 72.f));
	AddMove(S, Bus, 12.f, 15.45f, O, O + FVector(0, -190, 0), FRotator::ZeroRotator, FRotator(0, -13, 5));

	AddFade(S, 0.f, 1.8f, 1.f, 0.f);
	AddFade(S, 18.5f, 18.7f, 0.f, 1.f);
	AddFade(S, 23.5f, 26.f, 1.f, 0.f);
	AddCue(S, 0.f, [this]()
	{
		bSeqScroll = true; SnowTarget = 0.35f; FogTarget = 0.02f;
		if (Audio) { Audio->SetVoiceRoom(TEXT("bus")); Audio->SetLoop(UWRAudio::Bed, TEXT("bus"), 0.85f); Audio->SetLoop(UWRAudio::Wind, TEXT("wind2"), 0.45f); Audio->SetLoop(UWRAudio::Music, NAME_None, 0.f); Audio->SetLoop(UWRAudio::Extra, NAME_None, 0.f); }
	});
	AddCue(S, 9.f, [this]() { SnowTarget = 1.f; FogTarget = 0.05f; if (Audio) { Audio->SetLoop(UWRAudio::Wind, TEXT("wind3"), 0.8f); } });
	AddCue(S, 15.5f, [this, Bus, O]() { Bus->SetWorldLocationAndRotation(O, FRotator::ZeroRotator); });
	AddCue(S, 18.7f, [this]() { if (Audio) { Audio->PlayOnce(TEXT("crash"), 1.f); } }, true);
	AddCue(S, 18.7f, [this]() { bSeqScroll = false; if (Audio) { Audio->SetLoop(UWRAudio::Bed, NAME_None, 0.f); Audio->SetLoop(UWRAudio::Wind, NAME_None, 0.f); } });
	AddCue(S, 19.5f, [this]() { if (Audio) { Audio->PlayOnce(TEXT("ring"), 0.9f); } }, true);
	AddCue(S, 23.5f, [this, Bus]() { Bus->SetVisibility(false, true); FogTarget = 0.035f; if (Audio) { Audio->SetVoiceRoom(TEXT("out")); Audio->SetLoop(UWRAudio::Wind, TEXT("wind2"), 0.8f); } });
	return Out;
}
