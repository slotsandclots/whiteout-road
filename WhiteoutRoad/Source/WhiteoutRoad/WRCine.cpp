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
	if (Audio) { Audio->StopVoice(); Audio->PlayOnce(TEXT("click"), 0.8f); }
	const int32 SeenBefore = Game->GetSeenEvents().Num();
	const FString EventBefore = PendingEvent;
	const bool bHadChoices = Game->GetScreen().Choices.Num() > 1;
	Act();

	TSharedPtr<FWRSequence> Next;
	const TArray<FString>& Seen = Game->GetSeenEvents();
	if (Seen.Num() > SeenBefore)
	{
		PendingEvent = Seen.Last();
		Next = BuildEventIntro(PendingEvent);
	}
	else if (bHadChoices && !ChoiceId.IsEmpty() && !EventBefore.IsEmpty())
	{
		Next = BuildEventOutcome(EventBefore, ChoiceId);
		PendingEvent.Reset();
	}
	if (Next.IsValid()) { PlaySequence(Next); }
	else { OnScreenChanged(false); }
}

void AWRDirector::ShowCard(const FString& Text)
{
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
	return FString();
}

FLinearColor AWRDirector::GetSpeakerColor(const FString& SpeakerId) const
{
	if (const FLinearColor* Coat = CoatOf.Find(SpeakerId)) { return FLinearColor(Coat->R * 1.5f + 0.25f, Coat->G * 1.5f + 0.25f, Coat->B * 1.5f + 0.25f); }
	return FLinearColor(0.86f, 0.88f, 0.92f);
}

float AWRDirector::StartLine(const FWRLine& Line)
{
	USceneComponent* Fig = Line.About.IsEmpty() ? nullptr : Figures.FindRef(Line.About);
	FocusId = (Fig && Fig->IsVisible() && !FigDown.Contains(Line.About) && !bMirror && Game->GetScreen().Type != EWRScreenType::Ending) ? Line.About : FString();
	if (!Audio) { return 0.f; }
	Audio->StopVoice();
	const FString File = WRLines::FindVoiceFile(Line);
	return File.IsEmpty() ? 0.f : Audio->PlayVoice(File);
}

void AWRDirector::EndLines()
{
	if (Game && Game->GetScreen().Type != EWRScreenType::Ending) { FocusId.Reset(); }
}

bool AWRDirector::GetFocusView(FVector& OutPos, FRotator& OutRot, float& OutFOV, float& OutFocus) const
{
	if (FocusId.IsEmpty() || bWalking) { return false; }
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
	if (bLookReal)
	{
		// from whichever side nobody stands in the way
		float Best = -1.f;
		for (const float Turn : { 26.f, -26.f, 0.f, 48.f, -48.f, 70.f, -70.f })
		{
			const FVector Way = Line.RotateAngleAxis(Turn, FVector::UpVector);
			float Clear = 1000.f;
			for (const TPair<FString, TObjectPtr<USceneComponent>>& O : Figures)
			{
				if (!O.Value || O.Value == Fig || !O.Value->IsVisible()) { continue; }
				const FVector To = (O.Value->GetComponentLocation() - Fig->GetComponentLocation()) * FVector(1, 1, 0);
				if (FVector::DotProduct(To, Way) > 20.f && To.Size() < 480.f) { Clear = FMath::Min(Clear, (float)(To - Way * FVector::DotProduct(To, Way)).Size()); }
			}
			if (Clear > 85.f) { Toward = Way; break; }
			if (Clear > Best) { Best = Clear; Toward = Way; }
		}
	}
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
		OutRot = (Face - OutPos).Rotation(); OutRot.Pitch -= 3.f;
		OutFOV = 32.f; OutFocus = FVector::Dist(OutPos, Face);
		return true;
	}
	if (bLookReal && bSeatedFig && RealCar && CurStage != TEXT("bus_wreck"))
	{
		// a real car has a roof and doors: the front row is seen through the windscreen, whoever sits behind through their own window
		const FTransform Car = CarRoot->GetComponentTransform();
		const FVector In = Car.InverseTransformPosition(RealBase.FindRef(FocusId)->GetBoneLocation(TEXT("head")));
		const bool bFront = !RealSeats.Num() || In.X > RealSeats[0].X - 45.f || FMath::Abs(In.Y) < 20.f;
		const float Side = In.Y < 0.f ? -1.f : 1.f;
		const FVector Face = Car.TransformPosition(In);
		OutPos = Car.TransformPosition(In + (bFront ? FVector(330.f, Side * 60.f, 12.f) : FVector(95.f, Side * 280.f, 6.f)));
		OutRot = (Face - OutPos).Rotation(); OutRot.Pitch -= 3.f;
		OutFOV = 26.f; OutFocus = FVector::Dist(OutPos, Face);
		return true;
	}
	OutPos = Head + Toward * (bSeatedFig ? 330.f : 270.f) + FVector(0, 0, 10.f + FMath::Sin(Clock * 0.5f) * 2.f);
	OutRot = (Head - OutPos).Rotation();
	if (bLookReal) { OutPos += Toward * 50.f; }
	OutRot.Pitch -= bLookReal ? 3.f : 5.f; // the lower third of the frame belongs to the text
	OutFOV = 26.f;
	if (bEndingLayout) { OutRot.Yaw += OutFOV * 0.22f; } // the right half belongs to the text
	OutFocus = FVector::Dist(OutPos, Head);
	return true;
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
		if (S.Epilogues.IsValidIndex(Index) && Stages.Contains(TEXT("coast")))
		{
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

void AWRDirector::UpdateAudio()
{
	if (!Audio || !Game) { return; }
	const FWRScreen& S = Game->GetScreen();
	const FString W = Game->GetWeatherId();
	const FName WindName = W == TEXT("whiteout") ? TEXT("wind3") : (W == TEXT("storm") ? TEXT("wind2") : TEXT("wind1"));
	const float WindVol = W == TEXT("clear") ? 0.45f : (W == TEXT("flurry") ? 0.7f : 1.f);
	const bool bEnding = S.Type == EWRScreenType::Ending;
	const FString Phase = Game->GetPhase();
	static const TCHAR* TenseEvents[] = { TEXT("n_headlights"), TEXT("n_wolves"), TEXT("n_theft"), TEXT("n_strangers"), TEXT("r_checkpoint"), TEXT("r_ice"), TEXT("x_last_resort"),
		TEXT("n_window"), TEXT("n_walker"), TEXT("n_voice"), TEXT("n_ribbon"), TEXT("n_frequency"), TEXT("r_walker"), TEXT("r_standing"), TEXT("r_grey_coats") };
	bTense = false;
	if (!bEnding && S.Choices.Num() > 1 && Game->GetSeenEvents().Num())
	{
		for (const TCHAR* E : TenseEvents) { bTense = bTense || Game->GetSeenEvents().Last() == E; }
	}

	if (bWalking)
	{
		Audio->SetLoop(UWRAudio::Wind, WindName, WindVol);
		Audio->SetLoop(UWRAudio::Bed, NAME_None, 0.f);
		Audio->SetLoop(UWRAudio::Extra, NAME_None, 0.f);
		Audio->SetLoop(UWRAudio::Music, TEXT("m_tense"), 0.5f);
		return;
	}
	const FString Stage = StageFor(S.Stage);
	const bool bInCar = Stage != TEXT("coast") && Stages.Contains(Stage) && Stages[Stage].bSeated;
	const bool bDriving = Stage == TEXT("car_interior") && !HasStopped();
	const bool bFire = Stage == TEXT("campfire") || Stage == TEXT("cabin");
	FString RoomStage;
	const FSceneLook* Room = OpeningRoom(&RoomStage);
	const bool bInRoom = Room && Stage == RoomStage;
	const FSceneLook* Here = RealSets.Contains(Stage) ? SceneLooks.Find(Stage) : nullptr;
	const float Indoors = Here ? Here->Wind : 1.f;
	Audio->SetLoop(UWRAudio::Wind, Indoors < 1.f ? FName(TEXT("wind1")) : WindName, Indoors < 1.f ? Indoors : WindVol * (bInCar ? 0.5f : (Stage == TEXT("cabin") ? 0.6f : 1.f)));
	if (bEnding) { Audio->SetLoop(UWRAudio::Bed, NAME_None, 0.f); }
	else if (bDriving) { Audio->SetLoop(UWRAudio::Bed, TEXT("drive"), 0.8f); }
	else if (bInCar) { const bool bHeater = Phase == TEXT("night") && Game->GetCamp() == TEXT("car_heater"); Audio->SetLoop(UWRAudio::Bed, bHeater ? FName(TEXT("idle")) : NAME_None, bHeater ? 0.3f : 0.f); }
	else if (bFire) { Audio->SetLoop(UWRAudio::Bed, TEXT("fire"), Stage == TEXT("cabin") ? 0.4f : 0.85f); }
	else if (Game->HasCar() && !bInRoom && Phase != TEXT("night") && Stage != TEXT("coast") && !bMirror) { Audio->SetLoop(UWRAudio::Bed, TEXT("idle"), 0.35f); }
	else { Audio->SetLoop(UWRAudio::Bed, NAME_None, 0.f); }
	const bool bAfter = !bTense && !bEnding && Game->GetDay() <= 0 && !AfterSound.IsEmpty() && (!Room || bInRoom);
	if (bAfter) { Audio->SetLoop(UWRAudio::Extra, FName(*AfterSound), AfterVolume); }
	else if (!bTense && !bEnding && Here && Audio->HasSound(Here->Loop)) { Audio->SetLoop(UWRAudio::Extra, Here->Loop, Here->LoopVol); }
	else { Audio->SetLoop(UWRAudio::Extra, bTense ? FName(TEXT("heart")) : NAME_None, 0.7f); }

	if (bEnding) { Audio->SetLoop(UWRAudio::Music, (S.Result == TEXT("arrived") && EndingBlackTarget <= 0.f) ? TEXT("m_arrival") : TEXT("m_still"), 1.f); }
	else if (S.Cine == TEXT("death")) { Audio->SetLoop(UWRAudio::Music, TEXT("m_still"), 1.f); }
	else if (bTense) { Audio->SetLoop(UWRAudio::Music, TEXT("m_tense"), 0.9f); }
	else if (bFire) { Audio->SetLoop(UWRAudio::Music, TEXT("m_warm"), 0.8f); }
	else if (Game->GetDay() <= 0) { Audio->SetLoop(UWRAudio::Music, TEXT("m_still"), 0.8f); }
	else { Audio->SetLoop(UWRAudio::Music, TEXT("m_road"), bInCar ? 0.9f : 0.55f); }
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
		if (Wiper) { Wiper->SetRelativeRotation(FRotator(0, 0, (CurStage == TEXT("car_interior") && bWet) ? FMath::Sin(Clock * 3.4f) * 40.f : 62.f)); }
	}
	if (bWalking && Audio)
	{
		const float Step = FMath::FloorToFloat(WalkBob / PI);
		if (Step != StepClock) { StepClock = Step; Audio->PlayOnce(((int32)Step % 2) ? TEXT("step1") : TEXT("step2"), 0.7f); }
	}

	if (Seq.IsValid()) { TickSequence(Dt); }
	TickSeqPeople(Dt);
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
		if (!C || !C->IsVisible() || C->GetAttachParent() != Root || FigDown.Contains(Fig.Key)) { continue; }
		const FVector To = FocusAt - C->GetComponentLocation();
		const float WantYaw = (Fig.Key == FocusId && Camera) ? (Camera->GetActorLocation() - C->GetComponentLocation()).Rotation().Yaw : To.Rotation().Yaw;
		const FRotator Now = C->GetRelativeRotation();
		if (bLookReal && RealBase.Contains(Fig.Key))
		{
			if (RealLeavers.Num() || RealSitting.Contains(Fig.Key)) { continue; } // still getting out of the bus, or sitting by the fire
			// a real person moves by themselves; they only turn, unhurried. People look at who is talking, or at each
			// other, a different one every so often; hardly ever at the camera
			FVector At = FocusAt;
			if (Fig.Key == FocusId) { At = C->GetComponentLocation() + (Camera->GetActorLocation() - C->GetComponentLocation()).RotateAngleAxis(Index % 2 ? 34.f : -34.f, FVector::UpVector); }
			else if (FocusId.IsEmpty())
			{
				TArray<USceneComponent*> Others;
				for (const TPair<FString, TObjectPtr<USceneComponent>>& O : Figures) { if (O.Value && O.Value != C && O.Value->IsVisible() && O.Value->GetAttachParent() == Root) { Others.Add(O.Value); } }
				if (Others.Num()) { At = Others[(Index * 3 + FMath::FloorToInt32((Clock + Index * 2.7f) / (9.f + Index * 1.3f))) % Others.Num()]->GetComponentLocation(); }
			}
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
	SeqTime = 0.f; SeqSubLeft = 0.f; SeqSubNow.Reset();
	SeqFade = 1.f;
	OnScreenChanged(true);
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
	for (int32 i = SeqParts.Num() - 1; i >= 0; --i) { if (SeqParts[i]) { SeqParts[i]->DestroyComponent(); } }
	SeqParts.Reset();
	SeqNamed.Reset();
	SnowDry.Reset();
	SnowRun = FVector::ZeroVector;
	for (int32 i = ArtActors.Num() - 1; i >= 0; --i)
	{
		if (!ArtActors[i] || !ArtActors[i]->GetAttachParentActor()) { if (ArtActors[i]) { ArtActors[i]->Destroy(); } ArtActors.RemoveAt(i); }
	}
	PropsEvent.Reset();
	bClearAtBlack = false;
	SeqWalkers.Reset();
}

void AWRDirector::SkipSequence()
{
	if (!Seq.IsValid()) { return; }
	// jump to the end state: everything that moves is where it would have ended, nothing noisy fires late
	for (FWRSeqMove& M : Seq->Moves) { if (USceneComponent* C = M.Comp.Get()) { C->SetWorldLocationAndRotation(M.B, M.RB); } }
	for (FWRSeqCue& C : Seq->Cues) { if (!C.bDone && !C.bSound && C.Fn) { C.Fn(); } C.bDone = true; }
	if (Audio) { Audio->StopVoice(); Audio->StopOnce(); }
	UE_LOG(LogWhiteout, Display, TEXT("Sequence '%s' skipped at %.1f s."), *Seq->Name, SeqTime);
	FinishSequence();
}

void AWRDirector::FinishSequence()
{
	if (!Seq.IsValid()) { return; }
	const FString Name = Seq->Name;
	bTextShown = Seq->bTextShown;
	const bool bKeep = Seq->bKeepProps;
	EndLeavers();
	Seq.Reset();
	bSeqScroll = false;
	bRealIntro = false;
	SeqFade = 0.f;
	if (!bKeep) { ClearSeqProps(); }
	OnScreenChanged(true);
	UE_LOG(LogWhiteout, Display, TEXT("Sequence '%s' finished. Screen: '%s'."), *Name, *Game->GetScreen().Title);
}

FString AWRDirector::GetSeqSubtitle() const
{
	if (!Seq.IsValid()) { return FString(); }
	return SeqSubLeft > 0.f ? SeqSubNow : FString();
}

void AWRDirector::TickSequence(float Dt)
{
	FWRSequence& S = *Seq;
	// a line is never cut off: the next one waits for it, and the last shot holds until everything is said
	SeqSubLeft -= Dt;
	bool bUnsaid = SeqSubLeft > 0.f;
	for (const FWRSeqSub& Sub : S.Subs) { bUnsaid = bUnsaid || !Sub.bStarted; }
	SeqTime = bUnsaid ? FMath::Min(SeqTime + Dt, FMath::Max(SeqTime, S.Length - 0.05f)) : SeqTime + Dt;
	const float T = SeqTime;

	for (FWRSeqMove& M : S.Moves)
	{
		USceneComponent* C = M.Comp.Get();
		if (!C || M.bDone || T < M.T0) { continue; }
		M.bDone = T >= M.T1;
		const float A = Smooth((T - M.T0) / FMath::Max(0.01f, M.T1 - M.T0));
		C->SetWorldLocationAndRotation(FMath::Lerp(M.A, M.B, A), FQuat::Slerp(M.RA.Quaternion(), M.RB.Quaternion(), A).Rotator());
	}
	if (S.Tick) { S.Tick(T); }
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
			const float Voice = (!File.IsEmpty() && Audio) ? Audio->PlayVoice(File, Sub.File.IsEmpty() ? 1.f : 1.6f) : 0.f;
			SeqSubNow = Sub.Line.Text;
			SeqSubLeft = Voice > 0.f ? Voice + 0.3f : FMath::Max(0.5f, Sub.T1 - Sub.T0);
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
		const FWRSeqCam& C = S.Cams[Cur];
		const float End = S.Cams.IsValidIndex(Cur + 1) ? S.Cams[Cur + 1].T : S.Length;
		const float A = FMath::Clamp((T - C.T) / FMath::Max(0.01f, End - C.T), 0.f, 1.f);
		SeqCamPos = FMath::Lerp(C.P0, C.P1, A);
		SeqCamRot = (FMath::Lerp(C.L0, C.L1, A) - SeqCamPos).Rotation();
		SeqCamRot.Roll = FMath::Lerp(C.Roll0, C.Roll1, C.RollEase == 1 ? A * A : C.RollEase == 2 ? 1.f - FMath::Pow(1.f - A, 3.f) : Smooth(A));
		SeqCamRot.Pitch += C.Shake * 0.5f * (FMath::Sin(T * 13.1f) + FMath::Sin(T * 7.7f + 1.f));
		SeqCamRot.Yaw += C.Shake * 0.5f * (FMath::Sin(T * 11.3f + 2.f) + FMath::Sin(T * 5.9f));
		SeqCamRot.Roll += C.Shake * 0.4f * FMath::Sin(T * 9.1f);
		if (C.Jolt > 0.f)
		{
			const float S1 = T - C.T, J = C.Jolt * FMath::Exp(-4.f * S1);
			SeqCamPos += FRotationMatrix(SeqCamRot).TransformVector(FVector(16.f * FMath::Sin(S1 * 21.f), 11.f * FMath::Sin(S1 * 37.f), -14.f * FMath::Sin(S1 * 29.f))) * J;
			SeqCamRot.Pitch -= 9.f * J * FMath::Sin(S1 * 33.f);
			SeqCamRot.Yaw += 7.f * J * FMath::Sin(S1 * 41.f);
		}
		SeqCamFOV = FMath::Lerp(C.FOV0, C.FOV1, A);
		SeqFocus = C.Focus;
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

/** The four paragraphs of the opening, one line at a time, as the subtitles of the crash. */
void AWRDirector::AddOpeningSubs(FWRSequence& S, bool bToVoice)
{
	// bToVoice: cut to the recorded narrator, who takes longer than the pictures of the low-poly version
	const float Old[] = { 0.8f, 10.f, 19.3f, 24.2f }, OldEnd[] = { 9.6f, 18.4f, 23.2f, 29.6f }, New[] = { 0.8f, 12.2f, 26.2f, 30.f }, NewEnd[] = { 12.f, 24.6f, 28.8f, 39.4f };
	const float* Start = bToVoice ? New : Old;
	const float* End = bToVoice ? NewEnd : OldEnd;
	const TArray<FWRJ>& Paras = Game->GetOpening()[TEXT("cinematic")].Arr;
	for (int32 p = 0; p < Paras.Num() && p < 4; ++p)
	{
		if (bToVoice && p == 2) { continue; } // black, and a ringing: you hear it, nobody has to say it
		const TArray<FWRLine> Lines = WRLines::Split(Paras[p].S(), FString(), NameToId);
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
		if (Audio) { Audio->SetLoop(UWRAudio::Bed, TEXT("bus"), 0.85f); Audio->SetLoop(UWRAudio::Wind, TEXT("wind2"), 0.45f); Audio->SetLoop(UWRAudio::Music, NAME_None, 0.f); Audio->SetLoop(UWRAudio::Extra, NAME_None, 0.f); }
	});
	AddCue(S, 9.f, [this]() { SnowTarget = 1.f; FogTarget = 0.05f; if (Audio) { Audio->SetLoop(UWRAudio::Wind, TEXT("wind3"), 0.8f); } });
	AddCue(S, 15.5f, [this, Bus, O]() { Bus->SetWorldLocationAndRotation(O, FRotator::ZeroRotator); });
	AddCue(S, 18.7f, [this]() { if (Audio) { Audio->PlayOnce(TEXT("crash"), 1.f); } }, true);
	AddCue(S, 18.7f, [this]() { bSeqScroll = false; if (Audio) { Audio->SetLoop(UWRAudio::Bed, NAME_None, 0.f); Audio->SetLoop(UWRAudio::Wind, NAME_None, 0.f); } });
	AddCue(S, 19.5f, [this]() { if (Audio) { Audio->PlayOnce(TEXT("ring"), 0.9f); } }, true);
	AddCue(S, 23.5f, [this, Bus]() { Bus->SetVisibility(false, true); FogTarget = 0.035f; if (Audio) { Audio->SetLoop(UWRAudio::Wind, TEXT("wind2"), 0.8f); } });
	return Out;
}

// ------------------------------------------------------------------ event intros

TSharedPtr<FWRSequence> AWRDirector::BuildEventIntro(const FString& EventId)
{
	static const TCHAR* Known[] = { TEXT("n_headlights"), TEXT("r_checkpoint"), TEXT("r_flare"), TEXT("n_strangers"), TEXT("n_wolves") };
	bool bKnown = false;
	for (const TCHAR* K : Known) { bKnown = bKnown || EventId == K; }
	if (!bKnown) { return nullptr; }

	ClearSeqProps();
	const FString Stage = StageFor(Game->GetScreen().Stage);
	const FSceneLook* Look = SceneLooks.Find(Stage);
	const FWRStageDef& St = Stages[Stage];
	const FVector O = St.Origin;
	const FVector C = O + (St.bSeated ? St.CarPos : St.PlayerSpot);
	TSharedPtr<FWRSequence> Out = MakeShared<FWRSequence>();
	FWRSequence& S = *Out;
	S.bKeepProps = true;
	PropsEvent = EventId;
	const FVector Up(0, 0, 1);
	const bool bReal = IsRealStage(Stage); // the people and cars of the event look like the scene they come into
	bCaptureSeq = true;

	if (EventId == TEXT("n_headlights"))
	{
		// two sets of headlights turn off the road and creep in; doors; four or five figures, black against their own lights
		S.Name = TEXT("raid: headlights");
		S.Length = 20.f;
		const FVector D = FVector(0.82f, -0.57f, 0).GetSafeNormal();
		const FVector Side(-D.Y, D.X, 0);
		const float Yaw = (-D).Rotation().Yaw;
		const FVector End1 = C + D * 800 + Side * 200, End2 = C + D * 980 - Side * 260; // inside the clearing, in front of the tree line
		USceneComponent* V1 = AddSeqVehicle(bReal, TEXT("raiders_a"), End1 + D * 3200, Yaw, CnShadow, 130.f);
		USceneComponent* V2 = AddSeqVehicle(bReal, TEXT("raiders_b"), End2 + D * 3600, Yaw, CnShadow, 130.f);
		SeqNamed.Add(TEXT("v1"), V1); SeqNamed.Add(TEXT("v2"), V2);
		AddMove(S, V1, 0.f, 9.f, End1 + D * 3200, End1, FRotator(0, Yaw, 0), FRotator(0, Yaw, 0));
		AddMove(S, V2, 0.5f, 9.6f, End2 + D * 3600, End2, FRotator(0, Yaw, 0), FRotator(0, Yaw, 0));
		for (int32 i = 0; i < 5; ++i)
		{
			const FVector From = (i % 2 ? End2 : End1) + Side * ((i % 2 ? -1.f : 1.f) * (130.f + 25.f * i)) - D * 60.f;
			const FVector To = C + D * (430.f + 40.f * (i % 3)) + Side * (-300.f + 150.f * i);
			USceneComponent* F = AddSeqPerson(bReal, *FString::Printf(TEXT("raider%d"), i + 1), TEXT("raider"), From, Yaw, CnShadow, 1.03f + 0.03f * (i % 3));
			F->SetVisibility(false, true);
			SeqNamed.Add(FString::Printf(TEXT("f%d"), i), F);
			AddMove(S, F, 10.6f + 0.35f * i, 19.6f, From, To, FRotator(0, Yaw, 0), FRotator(0, Yaw, 0));
			AddCue(S, 10.4f, [F]() { F->SetVisibility(true, true); }); // on the cut: they got out while the camera was elsewhere
		}
		S.Cams.Add(Cut(0.f, C - D * 540 + Side * 130 + Up * 178, C - D * 500 + Side * 110 + Up * 172, C + D * 2200 + Up * 130, C + D * 1800 + Up * 130, 38.f, 0.35f));
		S.Cams.Add(Cut(7.2f, C + D * 1500 + Side * 560 + Up * 95, C + D * 1460 + Side * 530 + Up * 95, C + Up * 110, C + Up * 110, 28.f, 0.2f));
		S.Cams.Add(Cut(10.4f, C - D * 330 + Side * 260 + Up * 150, C - D * 320 + Side * 250 + Up * 150, C + D * 800 + Up * 130, C + D * 800 + Up * 130, 34.f, 0.5f));
		OpenAndClose(S);
		AddCue(S, 0.f, [this]() { if (Audio) { Audio->PlayOnce(TEXT("engines"), 1.f); } }, true);
		AddCue(S, 0.f, [this]() { if (Audio) { Audio->SetLoop(UWRAudio::Music, TEXT("m_tense"), 0.9f); Audio->SetLoop(UWRAudio::Extra, TEXT("heart"), 0.5f); } });
		AddCue(S, 9.4f, [this]() { if (Audio) { Audio->PlayOnce(TEXT("door"), 0.8f); } }, true);
		AddCue(S, 10.1f, [this]() { if (Audio) { Audio->PlayOnce(TEXT("door"), 0.7f); } }, true);
	}
	else if (EventId == TEXT("r_checkpoint"))
	{
		// concrete blocks, a striped barrier, a tent sagging under snow, one soldier
		S.Name = TEXT("checkpoint");
		S.Length = 7.5f;
		USceneComponent* Barrier = AddGroup(Root, O + FVector(900, -300, 100));
		for (int32 i = -4; i <= 4; ++i) { Box(Barrier, FVector(0, i * 80, 0), FVector(14, 80, 16), (i & 1) ? FLinearColor(0.7f, 0.05f, 0.04f) : FLinearColor(0.85f, 0.85f, 0.85f)); }
		SeqNamed.Add(TEXT("barrier"), Barrier);
		Box(Root, O + FVector(900, -690, 60), FVector(20, 20, 120), CnDark);
		Box(Root, O + FVector(900, 90, 60), FVector(20, 20, 120), CnDark);
		for (int32 i = 0; i < 4; ++i) { Box(Root, O + FVector(700 + 130 * (i % 2), i < 2 ? -760 : 150, 45), FVector(200, 80, 90), FLinearColor(0.3f, 0.3f, 0.32f)); }
		if (bReal) { AddSeqVehicle(true, TEXT("armytruck"), O + FVector(1700, 400, 0), 180.f, CnDark, 0.f); } // there is no realistic tent
		else
		{
			Box(Root, O + FVector(1200, 330, 95), FVector(320, 420, 190), FLinearColor(0.1f, 0.13f, 0.07f));
			Box(Root, O + FVector(1200, 330, 198), FVector(340, 440, 18), CnSnow, FRotator(0, 0, 4));
		}
		// facing the car that is coming
		USceneComponent* Soldier = AddSeqPerson(bReal, TEXT("roadsoldier"), TEXT("stranger_male"), O + FVector(820, 40, 0), 180.f, FLinearColor(0.12f, 0.16f, 0.08f), 0.95f);
		SeqNamed.Add(TEXT("soldier"), Soldier);
		AddPointLight(Root, O + FVector(1000, 150, 220), FLinearColor(1.f, 0.75f, 0.5f), 6.f, 1500.f);
		S.Cams.Add(Cut(0.f, O + FVector(-420, -430, 135), O + FVector(-150, -410, 132), O + FVector(900, -220, 110), O + FVector(900, -150, 110), 40.f, 0.15f));
		S.Cams.Add(Cut(4.2f, O + FVector(380, -260, 140), O + FVector(400, -240, 140), O + FVector(820, 40, 118), O + FVector(820, 40, 118), 26.f, 0.2f));
		OpenAndClose(S, 0.5f);
	}
	else if (EventId == TEXT("r_flare"))
	{
		// a red light swinging in the road; a man beside a car that has gone nose-first into the drift
		S.Name = TEXT("the man with the flare");
		S.Length = 9.f;
		USceneComponent* Man = AddSeqPerson(bReal, TEXT("flareman"), TEXT("stranger_male"), O + FVector(980, -150, 0), 180.f, FLinearColor(0.16f, 0.14f, 0.12f), 1.f);
		SeqNamed.Add(TEXT("man"), Man);
		USceneComponent* Flare = AddGroup(Root, O + FVector(1010, -110, 175));
		AddShape(Flare, Sphere, FVector::ZeroVector, FRotator::ZeroRotator, FVector(0.09f), FLinearColor(1.f, 0.08f, 0.04f) * 30.f, true);
		AddPointLight(Flare, FVector(0, 0, 10), FLinearColor(1.f, 0.1f, 0.05f), 28.f, 2600.f, true);
		for (int32 i = 0; i < 6; ++i)
		{
			const FVector A = O + FVector(1010, -110 + ((i & 1) ? 70.f : -40.f), 175 + ((i & 1) ? 25.f : 0.f));
			const FVector B = O + FVector(1010, -110 + ((i & 1) ? -40.f : 70.f), 175 + ((i & 1) ? 0.f : 25.f));
			AddMove(S, Flare, i * 1.45f, i * 1.45f + 1.4f, A, B, FRotator::ZeroRotator, FRotator::ZeroRotator);
		}
		USceneComponent* Saloon = AddSeqVehicle(bReal, TEXT("stuck"), O + FVector(1230, 190, -22), 38.f, FLinearColor(0.1f, 0.12f, 0.16f), 0.f);
		Saloon->SetWorldRotation(FRotator(-13, 38, 4));
		S.Cams.Add(Cut(0.f, O + FVector(-700, -300, 128), O + FVector(-250, -300, 126), O + FVector(980, -150, 125), O + FVector(980, -150, 125), 34.f, 0.25f));
		S.Cams.Add(Cut(5.6f, O + FVector(620, -420, 140), O + FVector(640, -400, 140), O + FVector(980, -150, 128), O + FVector(980, -150, 128), 24.f, 0.15f));
		OpenAndClose(S, 0.5f);
	}
	else if (EventId == TEXT("n_strangers"))
	{
		// a woman walks into the camp out of the dark with a small boy on her back, and stops well short
		S.Name = TEXT("strangers at the fire");
		S.Length = 12.f;
		const FVector D = Look && !Look->WayIn.IsZero() ? Look->WayIn : FVector(0.3f, 0.95f, 0).GetSafeNormal();
		const FVector Past = St.bSeated ? FVector(-D.Y, D.X, 0) * 320.f : FVector(120, 0, 0); // with the car in the middle of the picture, past its side
		const float Yaw = (-D).Rotation().Yaw;
		// a real person walks no faster than people do, so she starts nearer
		const FVector Start = C + D * (bReal ? 1500.f : 2300.f);
		USceneComponent* Woman = AddSeqPerson(bReal, TEXT("woman"), TEXT("stranger_female"), Start, Yaw, FLinearColor(0.2f, 0.16f, 0.13f), 0.97f);
		if (!bReal) { AddFigure(Woman, FVector(-20, 0, 66), FLinearColor(0.12f, 0.2f, 0.28f), 0.52f); } // there is no realistic child: the camera keeps its distance instead
		SeqNamed.Add(TEXT("woman"), Woman);
		AddMove(S, Woman, 0.8f, 10.5f, Start, C + D * 560, FRotator(0, Yaw, 0), FRotator(0, Yaw, 0));
		S.Cams.Add(Cut(0.f, C - D * 430 + Past + Up * 150, C - D * 400 + Past * 0.9f + Up * 148, C + D * 1200 + Up * 110, C + D * 900 + Up * 110, 30.f, 0.2f));
		if (!bReal) S.Cams.Add(Cut(7.5f, C + D * 180 + FVector(-260, 0, 120), C + D * 200 + FVector(-240, 0, 122), C + D * 700 + Up * 120, C + D * 580 + Up * 120, 24.f, 0.15f));
		OpenAndClose(S, 0.5f);
	}
	else if (EventId == TEXT("n_wolves"))
	{
		// something moving just outside the light: eyes, low to the snow, on every side
		S.Name = TEXT("wolves at the edge of the light");
		S.Length = 11.f;
		for (int32 i = 0; i < 8; ++i)
		{
			const float A = FMath::DegreesToRadians(-70.f + i * 47.f);
			const float R = (500.f + 70.f * (i % 3)) * (bReal ? 1.75f : 1.f);
			const FVector At = C + FVector(FMath::Cos(A) * R, FMath::Sin(A) * R, 0);
			USceneComponent* Wolf = AddGroup(Root, At, FRotator(0, (C - At).Rotation().Yaw, 0));
			const float Eye = bReal ? 0.03f : 0.06f;
			AddShape(Wolf, Sphere, FVector(27, Eye * 100.f, 55), FRotator::ZeroRotator, FVector(Eye), FLinearColor(0.75f, 1.f, 0.35f) * 9.f, true, false);
			AddShape(Wolf, Sphere, FVector(27, -Eye * 100.f, 55), FRotator::ZeroRotator, FVector(Eye), FLinearColor(0.75f, 1.f, 0.35f) * 9.f, true, false);
			SeqNamed.Add(FString::Printf(TEXT("wolf%d"), i), Wolf);
			const FRotator Turned = Wolf->GetComponentRotation();
			if (bReal)
			{
				// there is no realistic wolf: only the eyes are seen, coming in between the trees, there from the first frame
				const FVector Far = At + (At - C).GetSafeNormal() * 650.f;
				Wolf->SetWorldLocation(Far);
				AddMove(S, Wolf, 0.3f + i * 0.4f, 8.f + i * 0.3f, Far, At, Turned, Turned);
				continue;
			}
			AddShape(Wolf, Sphere, FVector(-45, 0, 42), FRotator::ZeroRotator, FVector(1.15f, 0.34f, 0.42f), FLinearColor(0.01f, 0.01f, 0.012f));
			AddShape(Wolf, Sphere, FVector(14, 0, 52), FRotator::ZeroRotator, FVector(0.3f, 0.22f, 0.22f), FLinearColor(0.01f, 0.01f, 0.012f));
			Wolf->SetVisibility(false, true);
			AddCue(S, 1.6f + i * 0.95f, [Wolf]() { Wolf->SetVisibility(true, true); });
			AddMove(S, Wolf, 1.6f + i * 0.95f, 10.5f, At + (At - C).GetSafeNormal() * 160.f, At, Turned, Turned);
		}
		const float Eyes = St.bSeated ? 240.f : 145.f; // over the roof of the car they sit in
		S.Cams.Add(Cut(0.f, C + FVector(-60, 0, Eyes), C + FVector(-60, 0, Eyes), C + FVector(500, -700, 50), C + FVector(700, 350, 50), 36.f, 0.25f));
		S.Cams.Add(Cut(6.5f, C + FVector(40, 60, Eyes), C + FVector(40, 60, Eyes), C + FVector(-300, 700, 50), C + FVector(-700, 100, 50), 36.f, 0.25f));
		OpenAndClose(S, 0.5f);
		AddCue(S, 0.6f, [this]() { if (Audio) { Audio->PlayOnce(TEXT("wolves"), 1.f); } }, true);
	}
	bCaptureSeq = false;
	return Out;
}

// ------------------------------------------------------------------ what you chose, acted out

TSharedPtr<FWRSequence> AWRDirector::BuildEventOutcome(const FString& EventId, const FString& ChoiceId)
{
	const FString Key = EventId + TEXT("/") + ChoiceId;
	static const TCHAR* Known[] = { TEXT("n_headlights/slip"), TEXT("n_headlights/pay"), TEXT("n_headlights/shoot"), TEXT("n_headlights/fight"), TEXT("r_whiteout/push"),
		TEXT("r_ice/cross"), TEXT("r_checkpoint/ram"), TEXT("n_strangers/away"), TEXT("n_wolves/fire"), TEXT("n_wolves/shot") };
	bool bKnown = false;
	for (const TCHAR* K : Known) { bKnown = bKnown || Key == K; }
	if (!bKnown) { return nullptr; }

	const FWRScreen& Now = Game->GetScreen();
	const FString Text = FString::Join(Now.Paras, TEXT(" "));
	const bool bDies = Now.Cine == TEXT("death") || Now.Type == EWRScreenType::Ending;
	FString Stage = StageFor(Now.Stage);
	// the outcome is acted on the set the event started on, which is where its props are
	if (!CurStage.IsEmpty() && Stages.Contains(CurStage) && EventId != TEXT("r_whiteout")) { Stage = CurStage; }
	const FWRStageDef& St = Stages[Stage];
	const FVector O = St.Origin;
	const FVector C = O + (St.bSeated ? St.CarPos : St.PlayerSpot);
	const FVector Up(0, 0, 1);
	TSharedPtr<FWRSequence> Out = MakeShared<FWRSequence>();
	FWRSequence& S = *Out;
	S.bKeepProps = true;
	S.Name = Key;
	auto Named = [this](const FString& Name) { return SeqNamed.FindRef(Name).Get(); };
	auto HideParty = [this]()
	{
		for (const TPair<FString, TObjectPtr<USceneComponent>>& Fig : Figures) { if (Fig.Value && Fig.Value->GetAttachParent() == Root) { Fig.Value->SetVisibility(false, true); } }
	};
	bCaptureSeq = true;

	if (EventId == TEXT("n_headlights"))
	{
		const FVector D = FVector(0.82f, -0.57f, 0).GetSafeNormal();
		const FVector Side(-D.Y, D.X, 0);
		const float Yaw = (-D).Rotation().Yaw;
		if (ChoiceId == TEXT("slip"))
		{
			// lights off, engine barely turning, gone before they reach the fire
			S.Length = 10.f;
			S.Cams.Add(Cut(0.f, C + D * 1750 + Side * 300 + Up * 165, C + D * 1700 + Side * 280 + Up * 165, C + Up * 100, C - D * 900 + Up * 100, 30.f, 0.25f));
			AddCue(S, 0.f, HideParty); // while the picture is still black
			if (CarRoot && Game->HasCar())
			{
				const FVector From = O + CarStand(St);
				AddMove(S, CarRoot, 1.5f, 9.5f, From, From - D * 3000 - Side * 500, FRotator(0, St.CarYaw, 0), FRotator(0, (-D).Rotation().Yaw, 0));
			}
		}
		else if (ChoiceId == TEXT("pay"))
		{
			// hands up; they go through the camp without hurry
			S.Length = 10.f;
			S.Cams.Add(Cut(0.f, C - D * 950 + Side * 750 + Up * 540, C - D * 900 + Side * 700 + Up * 520, C + D * 350, C + D * 300, 34.f, 0.15f));
			for (int32 i = 0; i < 5; ++i)
			{
				if (USceneComponent* F = Named(FString::Printf(TEXT("f%d"), i)))
				{
					const float A = FMath::DegreesToRadians(-60.f + 38.f * i);
					AddMove(S, F, 0.5f + 0.3f * i, 8.f, F->GetComponentLocation(), C + D * 240 + FVector(FMath::Cos(A), FMath::Sin(A), 0) * 190.f, FRotator(0, Yaw, 0), FRotator(0, Yaw, 0));
				}
			}
		}
		else if (ChoiceId == TEXT("shoot"))
		{
			// one shot into the air; either they think better of it, or they answer
			S.Length = bDies ? 12.f : 9.f;
			S.Cams.Add(Cut(0.f, C - D * 330 + Side * 260 + Up * 165, C - D * 320 + Side * 250 + Up * 165, C + D * 800 + Up * 140, C + D * 800 + Up * 140, 34.f, 0.9f));
			AddCue(S, 1.5f, [this, C]() { Flash(C + FVector(0, 0, 210), FLinearColor(1.f, 0.85f, 0.6f), 500.f); });
			AddCue(S, 1.5f, [this]() { if (Audio) { Audio->PlayOnce(TEXT("shot"), 1.f); } }, true);
			if (bDies)
			{
				S.Cams.Add(Cut(3.6f, C - D * 2400 + Side * 1500 + Up * 700, C - D * 2500 + Side * 1560 + Up * 730, C + D * 300, C + D * 300, 22.f, 0.2f));
				for (int32 k = 0; k < 3; ++k)
				{
					AddCue(S, 4.2f + 0.45f * k, [this, C, D, k]() { Flash(C + D * 700 + FVector(0, 80.f * k, 150), FLinearColor(1.f, 0.85f, 0.6f), 400.f); });
					AddCue(S, 4.2f + 0.45f * k, [this]() { if (Audio) { Audio->PlayOnce(TEXT("shot"), 0.6f); } }, true);
				}
			}
			else
			{
				for (int32 i = 0; i < 5; ++i)
				{
					if (USceneComponent* F = Named(FString::Printf(TEXT("f%d"), i)))
					{
						AddMove(S, F, 3.f, 8.f, F->GetComponentLocation(), F->GetComponentLocation() + D * 620, FRotator(0, Yaw, 0), FRotator(0, Yaw + 180.f, 0));
					}
				}
			}
		}
		else
		{
			// the fight, from a long way off: torches and shapes, and then it is over
			S.Length = bDies ? 13.f : 10.f;
			S.Cams.Add(Cut(0.f, C - D * 2400 + Side * 1500 + Up * 720, C - D * 2550 + Side * 1600 + Up * 760, C + D * 300, C + D * 250, 20.f, 0.3f));
			for (int32 i = 0; i < 5; ++i)
			{
				if (USceneComponent* F = Named(FString::Printf(TEXT("f%d"), i)))
				{
					const float A = FMath::DegreesToRadians(72.f * i);
					AddMove(S, F, 0.4f, 3.6f, F->GetComponentLocation(), C + FVector(FMath::Cos(A), FMath::Sin(A), 0) * (St.bSeated ? 290.f : 130.f), FRotator(0, Yaw, 0), FRotator(0, Yaw + 40.f * i, 0));
					if (i < 3) { AddPointLight(F, FVector(30, 0, 140), FLinearColor(1.f, 0.7f, 0.4f), 5.f, 700.f); }
				}
			}
			AddCue(S, 3.6f, [this]() { if (Audio) { Audio->PlayOnce(TEXT("crash"), 0.5f); } }, true);
		}
		AddFade(S, 0.f, 0.8f, 1.f, 0.f);
		AddFade(S, S.Length - (bDies ? 4.f : 1.f), S.Length, 0.f, 1.f);
	}
	else if (EventId == TEXT("r_whiteout"))
	{
		// only the bad roll is acted: the road bends and the car does not
		if (!Text.Contains(TEXT("ditch")) || !CarRoot) { bCaptureSeq = false; return nullptr; }
		S.bKeepProps = false;
		S.Length = 9.5f;
		const FVector R = Stages[TEXT("car_interior")].Origin;
		S.Cams.Add(Cut(0.f, R + FVector(-720, -170, 92), R + FVector(-640, -200, 96), R + FVector(220, -60, 110), R + FVector(200, -260, 90), 58.f, 0.9f));
		S.Cams.Add(Cut(5.2f, R + FVector(700, -980, 170), R + FVector(680, -950, 170), R + FVector(120, -360, 60), R + FVector(120, -360, 60), 36.f, 0.15f));
		AddMove(S, CarRoot, 1.2f, 4.8f, R, R + FVector(140, -360, -14), FRotator::ZeroRotator, FRotator(-4, -22, 9));
		AddCue(S, 0.f, [this]() { bSeqScroll = true; SnowTarget = 1.f; FogTarget = 0.06f; });
		AddCue(S, 4.4f, [this]() { bSeqScroll = false; });
		AddCue(S, 4.6f, [this]() { if (Audio) { Audio->PlayOnce(TEXT("crash"), 0.55f); } }, true);
		OpenAndClose(S);
	}
	else if (EventId == TEXT("r_ice"))
	{
		// two miles of ice, windows down, nobody breathing
		if (!CarRoot) { bCaptureSeq = false; return nullptr; }
		S.bKeepProps = false;
		S.Length = 12.5f;
		const bool bDrops = Text.Contains(TEXT("back end drops"));
		AddShape(Root, Plane, O + FVector(0, -4300, 9), FRotator::ZeroRotator, FVector(95, 42, 1), FLinearColor(0.3f, 0.4f, 0.5f), false, false);
		const FVector A = O + FVector(-3000, -4300, 10), B = O + FVector(2800, -4300, 10), Mid = FMath::Lerp(A, B, 0.5f), Mid2 = FMath::Lerp(A, B, 0.6f);
		AddCue(S, 0.f, HideParty);
		if (bDrops)
		{
			AddMove(S, CarRoot, 0.8f, 6.f, A, Mid, FRotator::ZeroRotator, FRotator::ZeroRotator);
			AddMove(S, CarRoot, 6.3f, 6.8f, Mid, Mid + FVector(20, 0, -38), FRotator::ZeroRotator, FRotator(12, 0, 3));
			AddMove(S, CarRoot, 7.1f, 9.f, Mid + FVector(20, 0, -38), Mid2, FRotator(12, 0, 3), FRotator::ZeroRotator);
			AddMove(S, CarRoot, 9.3f, 12.f, Mid2, B, FRotator::ZeroRotator, FRotator::ZeroRotator);
			AddCue(S, 6.2f, [this]() { if (Audio) { Audio->PlayOnce(TEXT("crash"), 0.8f); } }, true);
		}
		else
		{
			AddMove(S, CarRoot, 0.8f, 12.f, A, B, FRotator::ZeroRotator, FRotator::ZeroRotator);
			AddCue(S, 4.f, [this]() { if (Audio) { Audio->PlayOnce(TEXT("crash"), 0.3f); } }, true);
			AddCue(S, 8.f, [this]() { if (Audio) { Audio->PlayOnce(TEXT("crash"), 0.3f); } }, true);
		}
		S.Cams.Add(Cut(0.f, O + FVector(-1500, -2700, 620), O + FVector(-900, -2700, 580), A + FVector(400, 0, 0), Mid, 42.f, 0.1f));
		S.Cams.Add(Cut(6.f, Mid + FVector(900, 700, 110), Mid + FVector(880, 690, 110), Mid, Mid2, 30.f, bDrops ? 0.8f : 0.2f));
		OpenAndClose(S);
	}
	else if (EventId == TEXT("r_checkpoint"))
	{
		// straight through: the barrier goes over the roof in two pieces
		if (!CarRoot) { bCaptureSeq = false; return nullptr; }
		S.Length = 7.5f;
		const bool bFires = Text.Contains(TEXT("He fires"));
		AddCue(S, 0.f, HideParty);
		AddMove(S, CarRoot, 0.8f, 4.4f, O + FVector(-1500, -300, 0), O + FVector(3600, -300, 0), FRotator::ZeroRotator, FRotator::ZeroRotator);
		if (USceneComponent* Barrier = Named(TEXT("barrier")))
		{
			AddMove(S, Barrier, 2.48f, 3.6f, O + FVector(900, -300, 100), O + FVector(1350, -120, 330), FRotator::ZeroRotator, FRotator(70, 40, 130));
		}
		AddCue(S, 2.48f, [this]() { if (Audio) { Audio->PlayOnce(TEXT("crash"), 0.9f); } }, true);
		if (bFires)
		{
			AddCue(S, 3.3f, [this, O]() { Flash(O + FVector(830, 40, 150), FLinearColor(1.f, 0.85f, 0.6f), 450.f); });
			AddCue(S, 3.3f, [this]() { if (Audio) { Audio->PlayOnce(TEXT("shot"), 0.9f); } }, true);
		}
		S.Cams.Add(Cut(0.f, O + FVector(1600, -950, 125), O + FVector(1560, -900, 125), O + FVector(700, -300, 100), O + FVector(1100, -300, 100), 44.f, 1.f));
		OpenAndClose(S);
	}
	else if (EventId == TEXT("n_strangers"))
	{
		// she does not argue; she shifts the boy higher on her back and walks out the way she came
		USceneComponent* Woman = Named(TEXT("woman"));
		if (!Woman) { bCaptureSeq = false; return nullptr; }
		S.Length = 10.f;
		const FSceneLook* Look = SceneLooks.Find(Stage);
		const FVector D = Look && !Look->WayIn.IsZero() ? Look->WayIn : FVector(0.3f, 0.95f, 0).GetSafeNormal();
		const FVector Past = St.bSeated ? FVector(-D.Y, D.X, 0) * 320.f : FVector(120, 0, 0);
		AddMove(S, Woman, 1.f, 9.5f, Woman->GetComponentLocation(), C + D * (IsRealStage(Stage) ? 1400.f : 2400.f), FRotator(0, D.Rotation().Yaw, 0), FRotator(0, D.Rotation().Yaw, 0));
		S.Cams.Add(Cut(0.f, C - D * 380 + Past + Up * 150, C - D * 380 + Past + Up * 150, C + D * 600 + Up * 110, C + D * 1700 + Up * 110, 28.f, 0.15f));
		OpenAndClose(S);
	}
	else
	{
		// wolves: the fire goes up, or one round into the dark, and the eyes are gone
		S.Length = 6.f;
		const bool bShot = ChoiceId == TEXT("shot");
		S.Cams.Add(Cut(0.f, C + FVector(-420, -360, 190), C + FVector(-400, -340, 188), C + FVector(500, 300, 60), C + FVector(500, 300, 60), 40.f, 0.3f));
		if (bShot)
		{
			AddCue(S, 1.4f, [this, C]() { Flash(C + FVector(0, 0, 200), FLinearColor(1.f, 0.85f, 0.6f), 500.f); });
			AddCue(S, 1.4f, [this]() { if (Audio) { Audio->PlayOnce(TEXT("shot"), 1.f); } }, true);
		}
		for (int32 i = 0; i < 8; ++i)
		{
			if (USceneComponent* Wolf = Named(FString::Printf(TEXT("wolf%d"), i)))
			{
				if (IsRealStage(Stage)) // they run; nothing blinks out
				{
					const FVector At = Wolf->GetComponentLocation();
					AddMove(S, Wolf, bShot ? 1.5f + 0.05f * i : 2.f + 0.25f * i, bShot ? 3.4f + 0.05f * i : 4.2f + 0.15f * i, At, At + (At - C).GetSafeNormal2D() * 1500.f, Wolf->GetComponentRotation(), Wolf->GetComponentRotation() + FRotator(0, 180, 0));
					continue;
				}
				AddCue(S, bShot ? 1.55f : 2.2f + 0.3f * i, [Wolf]() { Wolf->SetVisibility(false, true); });
			}
		}
		OpenAndClose(S);
	}
	bCaptureSeq = false;
	return Out;
}
