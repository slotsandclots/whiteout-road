// The debug menu on the director's side: opening it, going to any part of the game, and what its sliders do to the light,
// the camera, the sound and the pace. The window is SWRDebug.cpp, the changes to the run are WRGameDebug.cpp, and the kept
// values are WRTuning.cpp. How to add a control: docs/debug-menu.md.
#include "WRDirector.h"
#include "WhiteoutRoad.h"
#include "SWRHud.h"
#include "SWRDebug.h"
#include "WRAudio.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformApplicationMisc.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"

// ------------------------------------------------------------------ the window and the file

void AWRDirector::InitDebug()
{
	Tuning.Init(FPaths::Combine(UWRGame::DefaultDataDir(), TEXT("debug.json")), const_cast<FWRData*>(Data.Get()));
	const TCHAR* Cmd = FCommandLine::Get();
	// next to the saved game, and next to the other file when a test plays with -WRSave
	TuningPath = FPaths::Combine(FPaths::GetPath(SavePath), FPaths::GetBaseFilename(SavePath) + TEXT("Tuning.json"));
	const bool bNamed = FParse::Value(Cmd, TEXT("WRTuning="), TuningPath);
	// a run that plays itself shows the game as it is in the files, unless it is told which changes to use
	if (FParse::Param(Cmd, TEXT("WRNoTuning")) || (!bSaveRuns && !bNamed)) { TuningPath.Reset(); return; }
	if (Tuning.Load(TuningPath)) { UE_LOG(LogWhiteout, Display, TEXT("Debug menu: %d changes loaded from %s."), Tuning.Num(), *TuningPath); }
}

void AWRDirector::SaveTuning()
{
	TuningDirty = -1.f;
	if (TuningPath.IsEmpty()) { return; }
	if (!Tuning.Num() && !FPaths::FileExists(TuningPath)) { return; }
	if (!Tuning.Save(TuningPath)) { UE_LOG(LogWhiteout, Warning, TEXT("Debug menu: could not write %s."), *TuningPath); }
}

void AWRDirector::ToggleDebug()
{
	if (!GEngine || !GEngine->GameViewport) { return; }
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (DebugPanel.IsValid())
	{
		GEngine->GameViewport->RemoveViewportWidgetContent(DebugPanel.ToSharedRef());
		DebugPanel.Reset();
		bFrozen = false;
		if (TuningDirty >= 0.f) { SaveTuning(); }
		if (bWalking && PC) { PC->SetInputMode(FInputModeGameOnly()); PC->bShowMouseCursor = false; }
		return;
	}
	DebugPanel = SNew(SWRDebug).Director(this);
	GEngine->GameViewport->AddViewportWidgetContent(DebugPanel.ToSharedRef(), 50); // over the game's own interface
	if (bWalking && PC)
	{
		// the walk stands still meanwhile (Tick), and the mouse is free for the menu
		FInputModeGameAndUI Mode;
		Mode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
		Mode.SetHideCursorDuringCapture(false);
		PC->SetInputMode(Mode);
		PC->bShowMouseCursor = true;
	}
}

void AWRDirector::TickDebug(float RealDt)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (PC && PC->PlayerInput && PC->WasInputKeyJustPressed(EKeys::F8)) { ToggleDebug(); }
	if (TuningDirty >= 0.f) { TuningDirty += RealDt; if (TuningDirty > 1.f) { SaveTuning(); } }
}

void AWRDirector::CopyTuning() const
{
	const FString Text = Tuning.Num() ? TEXT("My changes from the Whiteout Road debug menu:\n") + Tuning.Describe() : FString(TEXT("No changes in the Whiteout Road debug menu."));
	FPlatformApplicationMisc::ClipboardCopy(*Text);
}

// ------------------------------------------------------------------ the values

void AWRDirector::SetTuned(const FString& Path, double Value, double Default)
{
	Tuning.Set(Path, Value, Default);
	if (Tuning.IsData(Path)) { bTestRun = true; }
	Tuned();
}

void AWRDirector::ResetTuned(const FString& Path)
{
	if (Path.IsEmpty()) { Tuning.ResetAll(); } else { Tuning.Reset(Path); }
	Tuned();
}

void AWRDirector::Tuned()
{
	TuningDirty = 0.f;
	ApplyTuning();
	if (!bWalking) { UseLook(); }
	if (!Seq.IsValid()) { UpdateAudio(); } // a cinematic has its own sound
}

float AWRDirector::PlaceValue(const FString& Stage, const FString& What, const float* Set)
{
	FSceneLook* L = SceneLooks.Find(Stage);
	if (!L) { return 0.f; }
	float* F = What == TEXT("moon") ? &L->Moon : What == TEXT("exposure") ? &L->Exposure : What == TEXT("fill") ? &L->FillIntensity : What == TEXT("lamps") ? &L->Lamps
		: What == TEXT("cabin") ? &L->Cabin : What == TEXT("wind") ? &L->Wind : What == TEXT("sound") ? &L->LoopVol : nullptr;
	if (F) { if (Set) { *F = *Set; } return *F; }
	double* A = What == TEXT("moonturn") ? &L->MoonFrom.Yaw : What == TEXT("moonheight") ? &L->MoonFrom.Pitch : What == TEXT("fillturn") ? &L->Fill.Yaw : nullptr;
	if (A) { if (Set) { *A = *Set; } return (float)*A; }
	return 0.f;
}

/** What a place had before anybody changed it. */
float AWRDirector::PlaceDefault(const FString& Stage, const FString& What)
{
	const FString Key = TEXT("scenes/") + Stage + TEXT("/") + What;
	if (const float* Known = PlaceBase.Find(Key)) { return *Known; }
	return PlaceBase.Add(Key, PlaceValue(Stage, What));
}

const TArray<FString>& AWRDirector::PlaceFields()
{
	static const TArray<FString> Fields = { TEXT("moon"), TEXT("exposure"), TEXT("fill"), TEXT("lamps"), TEXT("cabin"), TEXT("wind"), TEXT("sound"), TEXT("moonturn"), TEXT("moonheight"), TEXT("fillturn") };
	return Fields;
}

void AWRDirector::ApplyTuning()
{
	for (const TPair<FString, FSceneLook>& L : SceneLooks)
	{
		for (const FString& What : PlaceFields())
		{
			const float Base = PlaceDefault(L.Key, What), Want = (float)Tuning.Get(TEXT("scenes/") + L.Key + TEXT("/") + What, Base);
			PlaceValue(L.Key, What, &Want);
		}
	}
	if (UCameraComponent* Cam = Camera ? Camera->GetCameraComponent() : nullptr)
	{
		// the numbers are those of BeginPlay
		FPostProcessSettings& PP = Cam->PostProcessSettings;
		const float Sat = Tune(TEXT("look.saturation"), 1.f), Con = 1.06f * Tune(TEXT("look.contrast"), 1.f);
		PP.ColorSaturation = FVector4(0.86f * Sat, 0.88f * Sat, 0.92f * Sat, 1.f);
		PP.ColorContrast = FVector4(Con, Con, Con, 1.f);
		PP.FilmGrainIntensity = Tune(TEXT("look.grain"), 0.28f);
		PP.VignetteIntensity = Tune(TEXT("look.vignette"), 0.6f);
		PP.BloomIntensity = Tune(TEXT("look.bloom"), 1.5f);
	}
	ApplyPicture();
	if (Audio)
	{
		Audio->SetTrim(UWRAudio::Wind, Tune(TEXT("sound.wind"), 1.f));
		Audio->SetTrim(UWRAudio::Bed, Tune(TEXT("sound.bed"), 1.f));
		Audio->SetTrim(UWRAudio::Extra, Tune(TEXT("sound.extra"), 1.f));
		Audio->SetTrim(UWRAudio::Music, Tune(TEXT("sound.music"), 1.f));
		for (int32 i = UWRAudio::Sfx0; i < UWRAudio::NumChannels; ++i) { Audio->SetTrim(i, Tune(TEXT("sound.sfx"), 1.f)); }
		Audio->DuckTo = Tune(TEXT("sound.duck"), 0.55f);
		Audio->CallLoud = Tune(TEXT("sound.call"), 1.f);
		Audio->PlaceMuch = Tune(TEXT("sound.place"), 1.f);
	}
}

/**
 * The moon, the light on faces and the brightness are set in many places, whenever the scene changes. So nothing there knows of
 * the menu: once a frame, whatever was set since is taken as the value to change, and the changed value put in its place.
 */
void AWRDirector::TuneLight()
{
	const auto Held = [](float Now, FHeld& H, float Times, float Plus)
	{
		if (Now != H.Applied) { H.Base = Now; }
		H.Applied = Times == 1.f && Plus == 0.f ? H.Base : H.Base * Times + Plus + 0.00001f; // a hair off, so that it is never mistaken for a value of the scene
		return H.Applied;
	};
	if (Moon)
	{
		if (MoonKept >= 0.f && MoonKept == HeldMoon.Applied) { MoonKept = HeldMoon.Base; } // what the low-poly look goes back to is its own moonlight, not the changed one
		Moon->SetIntensity(Held(Moon->Intensity, HeldMoon, Tune(TEXT("look.moon"), 1.f) * MoonLeft(), 0.7f * DayNow)); // by day the light of the sky comes from there as well
	}
	const float Faces = Tune(TEXT("look.fill"), 1.f) * FlatLeft() * (1.f - 0.6f * DayNow); // by day the sky does most of it
	if (SceneFill) { SceneFill->SetIntensity(Held(SceneFill->Intensity, HeldFill, Faces, 0.f)); }
	if (RealFill) { RealFill->SetIntensity(Held(RealFill->Intensity, HeldWreckFill, Faces, 0.f)); }
	if (UCameraComponent* Cam = Camera ? Camera->GetCameraComponent() : nullptr)
	{
		float& Bias = Cam->PostProcessSettings.AutoExposureBias;
		Bias = Held(Bias, HeldExposure, 1.f, Tune(TEXT("look.brightness"), 0.f));
	}
}

FString AWRDirector::GetShotKey() const
{
	const bool bOwn = !bWalking && !Seq.IsValid() && !Hold.bShot && !bMirror && Stages.Contains(CurStage);
	return bOwn ? FString::Printf(TEXT("shot/%s/%d/"), *CurStage, CurShot) : FString();
}

/** The changes to one camera: how far it stands from where the file puts it, seen from the camera. */
void AWRDirector::TuneShot(FVector& Pos, FRotator& Rot, float& FOV) const
{
	const FString Key = GetShotKey();
	if (Key.IsEmpty() || !Tuning.Num()) { return; }
	const auto Off = [&](const TCHAR* What, float Default) { return (float)Tuning.Get(Key + What, Default); };
	const FRotator Flat(0, Rot.Yaw, 0);
	Pos += Flat.RotateVector(FVector(Off(TEXT("ahead"), 0.f), Off(TEXT("side"), 0.f), Off(TEXT("up"), 0.f)));
	Rot.Yaw += Off(TEXT("turn"), 0.f);
	Rot.Pitch += Off(TEXT("tilt"), 0.f);
	FOV *= Off(TEXT("lens"), 1.f);
}

// ------------------------------------------------------------------ going somewhere

/** Everything on the way out of the present scene: nothing of it may be left on the set. */
void AWRDirector::DebugClear()
{
	bFrozen = false;
	if (Hud.IsValid()) { Hud->CloseWindows(); }
	if (bWalking) { CloseSite(); }
	DuskDay = -1;
	if (Seq.IsValid()) { SkipSequence(); }
	if (Audio) { Audio->StopVoice(); Audio->StopOnce(); }
	ClearSeqProps();
	Hold = NextHold = FWRHold();
	PendingEvent.Reset(); FocusId.Reset(); AfterSound.Reset(); ResetSound();
	LeadNow = LeadDone = 0;
	SeqSubLeft = SeqOver = 0.f; SeqSubNow.Reset(); SeqFade = AfterBlack = 0.f; bSeqScroll = false; bRealIntro = false; bTextShown = bTextCut = bSeqVoiced = bSeqListen = false;
	CardTime = -1.f; CardBlack = 0.f; EndingBlack = EndingBlackTarget = 0.f; LastCardTitle.Reset();
	bMenu = false;
	bTestRun = true;
	bRecorded = false; NewlyUnlocked.Reset(); NewInPools.Reset();
}

void AWRDirector::DebugOpening(const FString& Id, bool bIntro)
{
	if (!Data->Openings.Contains(Id)) { return; }
	DebugClear();
	MenuOpening = Id;
	const bool bWas = bNoIntro;
	bNoIntro = !bIntro;
	bForceIntro = bIntro;
	NewRun();
	bNoIntro = bWas;
	bForceIntro = false;
	bTestRun = true;
}

void AWRDirector::DebugGo(const FString& Where)
{
	DebugClear();
	if (!Game->DebugGo(Where)) { UE_LOG(LogWhiteout, Warning, TEXT("Debug menu: nowhere called '%s'."), *Where); }
	if (Game->GetScreen().Act == TEXT("h_walk")) { StageEvent(TEXT("h_walk")); return; }
	OnScreenChanged(true);
	if (Game->GetScreen().Type == EWRScreenType::Ending || Game->GetScreen().Act.StartsWith(TEXT("h_call/"))) { if (TSharedPtr<FWRSequence> Next = BuildEnding()) { PlaySequence(Next); CardTime = -1.f; CardBlack = 0.f; } }
	if (Where.StartsWith(TEXT("scavenge"))) { BeginWalk(); if (bWalking && DebugPanel.IsValid()) { ToggleDebug(); } }
}

void AWRDirector::DebugEvent(const FString& Id)
{
	DebugClear();
	if (!Game->DebugEvent(Id)) { UE_LOG(LogWhiteout, Warning, TEXT("Debug menu: no event '%s' in this run."), *Id); OnScreenChanged(true); return; }
	StageEvent(Id);
}

/** The event on the page is acted, wherever the menu jumped from. */
void AWRDirector::StageEvent(const FString& Id)
{
	PendingEvent = Id;
	PrepareStopSet(Id);
	LastDay = Game->GetDay(); LastPhase = Game->GetPhase(); // no DAY or NIGHT card in between
	if (Game->HasCar() && BuiltCarId != Game->GetCarId()) { BuildCar(Game->GetCarId()); } // the moment is staged round it
	// everybody in their places there first: a moment begins from where people stand
	CurStage = StageFor(Game->GetScreen().Stage); CurShot = 0; ShotFlip = 0; CurCine.Reset();
	ApplyStage();
	if (TSharedPtr<FWRSequence> Next = BuildEventIntro(Id)) { SayDuring(*Next, Id); PlaySequence(Next); }
	else { OnScreenChanged(true); }
}

/** The run was changed from the menu: show it, without starting the text of this screen again. */
void AWRDirector::DebugChanged()
{
	bTestRun = true;
	if (!Seq.IsValid()) { SetWeatherLook(); UpdateAudio(); } // a cinematic has its own; the screen after it sets both anyway
	if (!bWalking && !Seq.IsValid() && FadeState != 1 && !bMenu)
	{
		if (Game->HasCar() && BuiltCarId != Game->GetCarId()) { BuildCar(Game->GetCarId()); ApplyStage(); }
		else { PlacePeople(); }
	}
	if (Hud.IsValid()) { Hud->Refresh(); }
}
