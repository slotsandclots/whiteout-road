#include "WRDirector.h"
#include "WhiteoutRoad.h"
#include "SWRHud.h"
#include "SWRDebug.h"
#include "WRAudio.h"
#include "CineCameraActor.h"
#include "CineCameraComponent.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "HAL/IConsoleManager.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"

namespace
{
	const FLinearColor ColSnow(0.80f, 0.84f, 0.92f);
	const FLinearColor ColRoad(0.035f, 0.037f, 0.045f);
	const FLinearColor ColDark(0.02f, 0.02f, 0.025f);
	const FLinearColor ColWood(0.16f, 0.09f, 0.05f);
	const FLinearColor ColPine(0.03f, 0.09f, 0.06f);
	const FLinearColor ColSkin(0.75f, 0.55f, 0.45f);
	const FLinearColor ColWarm(1.0f, 0.62f, 0.25f);
	const FLinearColor ColFire(1.0f, 0.38f, 0.08f);
	const float StageSpacing = 30000.f;
	const TCHAR* GraphicsSection = TEXT("WhiteoutRoad.Graphics");

	const FLinearColor Coats[] = {
		FLinearColor(0.55f, 0.12f, 0.10f), FLinearColor(0.10f, 0.25f, 0.50f), FLinearColor(0.55f, 0.42f, 0.08f),
		FLinearColor(0.12f, 0.38f, 0.20f), FLinearColor(0.38f, 0.16f, 0.45f), FLinearColor(0.50f, 0.28f, 0.12f),
		FLinearColor(0.30f, 0.30f, 0.34f), FLinearColor(0.10f, 0.40f, 0.42f) };
}

// ------------------------------------------------------------------ game mode and controller

AWRGameMode::AWRGameMode()
{
	DefaultPawnClass = nullptr;
	PlayerControllerClass = AWRPlayerController::StaticClass();
	HUDClass = nullptr;
}

void AWRGameMode::StartPlay()
{
	Super::StartPlay();
	GetWorld()->SpawnActor<AWRDirector>(AWRDirector::StaticClass(), FTransform::Identity);
}

AWRPlayerController::AWRPlayerController()
{
	bShowMouseCursor = true;
	bEnableClickEvents = false;
	bEnableMouseOverEvents = false;
}

void AWRPlayerController::BeginPlay()
{
	Super::BeginPlay();
	bShowMouseCursor = true;
}

// ------------------------------------------------------------------ director

AWRDirector::AWRDirector()
{
	PrimaryActorTick.bCanEverTick = true;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Root->SetMobility(EComponentMobility::Movable);
	SetRootComponent(Root);
}

void AWRDirector::BeginPlay()
{
	Super::BeginPlay();

	Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
	Sphere = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	Cylinder = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	Cone = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cone.Cone"));
	Plane = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"));
	BasicMat = LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
	EmissiveMat = LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/EngineMaterials/EmissiveMeshMaterial.EmissiveMeshMaterial"));
	if (!Cube || !Sphere || !Cylinder || !Cone || !Plane || !BasicMat)
	{
		UE_LOG(LogWhiteout, Error, TEXT("Could not load the engine's basic shapes."));
		return;
	}
	if (!EmissiveMat) { EmissiveMat = BasicMat; }

	FString Error;
	Data = UWRGame::LoadData(UWRGame::DefaultDataDir(), Error);
	if (!Data.IsValid())
	{
		UE_LOG(LogWhiteout, Error, TEXT("%s"), *Error);
		return;
	}

	const TCHAR* Cmd = FCommandLine::Get();
	FParse::Value(Cmd, TEXT("WRAutoSteps="), AutoSteps);
	FParse::Value(Cmd, TEXT("WRShotAt="), AutoShotAt);
	FParse::Value(Cmd, TEXT("WRQuitAt="), AutoQuitAt);
	FParse::Value(Cmd, TEXT("WRShotName="), AutoShotName);
	{
		// -WRShots=3,8,14 : several screenshots in one launch, saved as <name>_1.png, <name>_2.png ...
		FString List; TArray<FString> Parts;
		if (FParse::Value(Cmd, TEXT("WRShots="), List, false)) { List.ParseIntoArray(Parts, TEXT(",")); for (const FString& P : Parts) { AutoShots.Add(FCString::Atof(*P)); } }
	}
	FParse::Value(Cmd, TEXT("WRAutoWalk="), AutoWalkMode);
	FParse::Value(Cmd, TEXT("WRAutoEvent="), AutoEvent);
	FParse::Value(Cmd, TEXT("WRAutoChoice="), AutoChoice);
	FParse::Value(Cmd, TEXT("WRAutoChoiceAt="), AutoChoiceAt);
	bNoIntro = AutoSteps > 0 || !AutoEvent.IsEmpty() || FParse::Param(Cmd, TEXT("WRNoIntro"));
	FParse::Value(Cmd, TEXT("WRWalkTimeScale="), WalkTimeScale);

	InitGraphicsSettings();
	InitProfile();
	InitDebug();
	Game = NewObject<UWRGame>(this);
	{
		TArray<FString> Places;
		for (const FWRJ& N : Data->Map[TEXT("nodes")].Arr) { Places.Add(N[TEXT("name")].S()); for (const FWRJ& X : N[TEXT("places")].Arr) { Places.Add(X[TEXT("name")].S()); } }
		for (const FWRJ& N : Data->Map[TEXT("places")].Arr) { Places.Add(N[TEXT("name")].S()); }
		WRLines::SetPlaces(Places);
	}
	Audio = NewObject<UWRAudio>(this);
	Audio->Init(this);
	{
		int32 Index = 0;
		for (const FWRJ* C : Data->AllPeople()) { CoatOf.Add((*C)[TEXT("id")].S(), Coats[Index++ % UE_ARRAY_COUNT(Coats)]); }
	}
	InitRealWreck();
	InitRealScenes();
	BuildWorld();
	BuildStages();
	BuildRealStage();
	BuildRealScenes();
	BuildFigures();
	BuildRealFigures();
	BuildSnow();
	BuildStorm();

	Camera = GetWorld()->SpawnActor<ACineCameraActor>(ACineCameraActor::StaticClass(), FTransform::Identity);
	if (UCameraComponent* Cam = Camera->GetCameraComponent())
	{
		Cam->bConstrainAspectRatio = false;
		FPostProcessSettings& PP = Cam->PostProcessSettings;
		PP.bOverride_AutoExposureMethod = true; PP.AutoExposureMethod = AEM_Manual;
		PP.bOverride_AutoExposureApplyPhysicalCameraExposure = true; PP.AutoExposureApplyPhysicalCameraExposure = false;
		PP.bOverride_AutoExposureBias = true; PP.AutoExposureBias = 0.1f;
		PP.bOverride_VignetteIntensity = true; PP.VignetteIntensity = 0.6f;
		PP.bOverride_MotionBlurAmount = true; PP.MotionBlurAmount = 0.f; PP.bOverride_MotionBlurMax = true; PP.MotionBlurMax = 2.5f; // on for films only: see TickSequence
		PP.bOverride_BloomIntensity = true; PP.BloomIntensity = 1.5f;
		// the look: a little drained and cold, grain, a soft frame
		PP.bOverride_ColorSaturation = true; PP.ColorSaturation = FVector4(0.86f, 0.88f, 0.92f, 1.f);
		PP.bOverride_ColorGain = true; PP.ColorGain = FVector4(0.96f, 0.99f, 1.06f, 1.f);
		PP.bOverride_ColorContrast = true; PP.ColorContrast = FVector4(1.06f, 1.06f, 1.06f, 1.f);
		PP.bOverride_FilmGrainIntensity = true; PP.FilmGrainIntensity = 0.28f;
		PP.bOverride_FilmToe = true; PP.FilmToe = 0.6f;
		if (UCineCameraComponent* Cine = Cast<UCineCameraComponent>(Cam))
		{
			Cine->FocusSettings.FocusMethod = ECameraFocusMethod::Manual;
			Cine->FocusSettings.ManualFocusDistance = 800.f;
			Cine->CurrentAperture = 2.0f;
		}
	}
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController())
	{
		PC->SetViewTarget(Camera);
	}

	if (GEngine && GEngine->GameViewport)
	{
		Hud = SNew(SWRHud).Director(this);
		GEngine->GameViewport->AddViewportWidgetContent(Hud.ToSharedRef(), 10);
	}

	GAreScreenMessagesEnabled = false; // the engine's own technical notes are not for players; they are still in the log
	ApplyTuning();
	NewRun();
	ReadyRealWreck();
	ReportArt();
	UE_LOG(LogWhiteout, Display, TEXT("Whiteout Road ready. Seed %lld. First screen: '%s' on stage '%s'."), Game->GetSeed(), *Game->GetScreen().Title, *Game->GetScreen().Stage);
}

void AWRDirector::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Hud.IsValid() && GEngine && GEngine->GameViewport)
	{
		GEngine->GameViewport->RemoveViewportWidgetContent(Hud.ToSharedRef());
	}
	Hud.Reset();
	if (DebugPanel.IsValid() && GEngine && GEngine->GameViewport) { GEngine->GameViewport->RemoveViewportWidgetContent(DebugPanel.ToSharedRef()); }
	DebugPanel.Reset();
	if (TuningDirty >= 0.f) { SaveTuning(); }
	Super::EndPlay(Reason);
}

// ------------------------------------------------------------------ graphics settings

void AWRDirector::InitGraphicsSettings()
{
	const TCHAR* Cmd = FCommandLine::Get();
	bExternalFpsLimit = FParse::Param(Cmd, TEXT("benchmark"))
		|| FParse::Param(Cmd, TEXT("WRFilm"))
		|| FCString::Stristr(Cmd, TEXT("t.MaxFPS")) != nullptr;
	if (GConfig)
	{
		GConfig->GetInt(GraphicsSection, TEXT("MaxFPS"), FrameRateLimit, GGameUserSettingsIni);
		GConfig->GetBool(GraphicsSection, TEXT("VSync"), bVSync, GGameUserSettingsIni);
	}
	if (FrameRateLimit < 0) { FrameRateLimit = 60; }
	ApplyGraphicsSettings();
}

void AWRDirector::ApplyGraphicsSettings()
{
	if (!bExternalFpsLimit)
	{
		if (GEngine)
		{
			GEngine->SetMaxFPS(static_cast<float>(FrameRateLimit));
		}
		else if (IConsoleVariable* MaxFpsVar = IConsoleManager::Get().FindConsoleVariable(TEXT("t.MaxFPS")))
		{
			MaxFpsVar->Set(static_cast<float>(FrameRateLimit), ECVF_SetByGameSetting);
		}
	}
	if (IConsoleVariable* VSyncVar = IConsoleManager::Get().FindConsoleVariable(TEXT("r.VSync")))
	{
		VSyncVar->Set(bVSync ? 1 : 0, ECVF_SetByGameSetting);
	}
}

void AWRDirector::SetFrameRateLimit(int32 NewLimit)
{
	FrameRateLimit = FMath::Max(0, NewLimit);
	bExternalFpsLimit = false;
	if (GConfig)
	{
		GConfig->SetInt(GraphicsSection, TEXT("MaxFPS"), FrameRateLimit, GGameUserSettingsIni);
		GConfig->Flush(false, GGameUserSettingsIni);
	}
	ApplyGraphicsSettings();
}

void AWRDirector::SetVSync(bool bEnable)
{
	bVSync = bEnable;
	if (GConfig)
	{
		GConfig->SetBool(GraphicsSection, TEXT("VSync"), bVSync, GGameUserSettingsIni);
		GConfig->Flush(false, GGameUserSettingsIni);
	}
	ApplyGraphicsSettings();
}

// ------------------------------------------------------------------ inputs

void AWRDirector::NewRun()
{
	uint32 Seed = 0;
	bool bSeedGiven = false;
	static bool bFirst = true;
	if (bFirst)
	{
		int64 Fixed = 0;
		if (FParse::Value(FCommandLine::Get(), TEXT("WRSeed="), Fixed)) { Seed = (uint32)Fixed; bSeedGiven = Seed != 0; }
		bFirst = false;
	}
	if (Seed == 0)
	{
		Seed = (uint32)(FDateTime::Now().GetTicks() / 10000) ^ (uint32)FPlatformTime::Cycles64();
		Seed = Seed % 1000000u + 1u; // short enough to read out and type back in
	}
	AutoPolicy = Seed ^ 0x9E3779B9u;
	FString OpeningId = MenuOpening;
	static bool bFlagRead = false;
	if (!bFlagRead) { bFlagRead = true; FParse::Value(FCommandLine::Get(), TEXT("WROpening="), OpeningId); } // -WROpening=avalanche: the first run only
	bRecorded = false; bFrozen = false; NewlyUnlocked.Reset(); NewInPools.Reset();
	bTestRun = Tuning.ChangesRules(); // with other odds or supplies it is not the same game: it is not recorded
	// events of the last runs are held back and unseen endings favored, but not when a seed is replayed: it has to give the same run
	FWRPast Recent;
	const bool bRecent = !bSeedGiven && Tune(TEXT("rules.fresh"), 1.f) > 0.5f && Profile.Recent(Recent);
	// a replayed seed has everything open, for the same reason. The pages of 1911 are never forgotten
	FWRKept Kept = Profile.Kept();
	if (bSeedGiven || Tune(TEXT("rules.unlocks"), 1.f) < 0.5f) { Kept.Locked.Reset(); }
	Game->NewRun(Data, Seed, OpeningId, bRecent ? &Recent : nullptr, &Kept);
	// only this opening's people: a name from another one could be an ordinary word in these lines
	NameToId.Reset();
	for (const FWRJ& C : Game->GetCrew().Arr) { NameToId.Add(C[TEXT("short")].S().ToLower(), C[TEXT("id")].S()); }
	const FWRJ& Guest = Game->GetGuest(); // and whoever can be met on the road
	if (!Guest.IsNull()) { NameToId.Add(Guest[TEXT("short")].S().ToLower(), Guest[TEXT("id")].S()); }
	ClearSeqProps();
	// nothing of the last run's sequence may leak into this one: a skipped line would hold up the first line here, and still be on screen
	Seq.Reset();
	Hold = NextHold = FWRHold();
	LeadNow = LeadDone = 0;
	SeqSubLeft = SeqOver = 0.f; SeqSubNow.Reset(); SeqFade = AfterBlack = 0.f; bSeqScroll = false; bRealIntro = false; bTextShown = bTextCut = bSeqVoiced = bSeqListen = false;
	AfterSound.Reset(); ResetSound();
	if (bMenu) { ShowMenuBackdrop(); return; }
	DuskDay = -1;
	LastDay = -1; LastPhase.Reset(); LastCardTitle.Reset(); PendingEvent.Reset(); EndingBlack = EndingBlackTarget = 0.f; FocusId.Reset();
	if (!bNoIntro && (bForceIntro || Tune(TEXT("pace.intro"), 1.f) > 0.5f))
	{
		// the wreck is the bus crash; the others are described in data/intro_<id>.json, or start on their first screen
		Seq = Game->GetOpeningId() == TEXT("wreck") ? BuildCrashSequence() : BuildIntro(Game->GetOpeningId());
		SeqTime = 0.f;
		if (Seq.IsValid())
		{
			// from the start screen the sequence is only built now, long after BeginPlay waited for its materials
			ReadyRealWreck();
		}
	}
	// the acted intro has told what the title's page tells: the first page in the room is the one after it, with a button that fits the picture
	if (Seq.IsValid() && OpeningRoom()) { Game->ActChoice(TEXT("continue")); }
	OnScreenChanged(true);
	// after the screen has set its own sound and weather: the sequence's are the ones to be left standing
	if (Seq.IsValid()) { JumpSequence(); }
}

void AWRDirector::Choose(const FString& Id)
{
	if (Game && Game->GetScreen().Type == EWRScreenType::Watch && Id == TEXT("go")) { BeginVigil(); return; }
	const bool bSit = Game && Game->GetScreen().Type == EWRScreenType::Watch;
	AfterInput([&]() { if (bSit) { Game->SkipWatch(); } else { Game->ActChoice(Id); } }, Id);
}
void AWRDirector::PickPeople(const TArray<FString>& Ids) { AfterInput([&]() { Game->ActPick(Ids); }, FString()); }
void AWRDirector::GiveRations(const TMap<FString, FString>& Levels) { AfterInput([&]() { Game->ActRation(Levels); }, FString()); }

/** The weather on screen: how much snow falls and how thick the air is. */
void AWRDirector::SetWeatherLook()
{
	const FString W = Game->GetWeatherId();
	SnowTarget = W == TEXT("clear") ? 0.08f : (W == TEXT("flurry") ? 0.4f : 1.0f);
	FogTarget = W == TEXT("clear") ? 0.012f : (W == TEXT("flurry") ? 0.02f : (W == TEXT("storm") ? 0.035f : 0.055f));
}

void AWRDirector::OnScreenChanged(bool bImmediate)
{
	const FWRScreen& S = Game->GetScreen();
	FString Stage = StageFor(S.Stage);
	if (!NextHold.Stage.IsEmpty() && Stages.Contains(NextHold.Stage)) { Stage = NextHold.Stage; } // a moment has taken the party somewhere else
	const bool bEnding = S.Type == EWRScreenType::Ending;
	if (bEnding) { RecordRun(); }
	bEndingLayout = bEnding;
	const bool bFail = bEnding && S.Stage != TEXT("coast") && !ShowsEnding() && !Game->GetData()->Unlocks[TEXT("inland")].Includes(S.Result);

	int32 Shot = (ShotFlip++ % 2) ? 3 : 0;
	if (Stage != CurStage) { Shot = 0; ShotFlip = 1; }
	FString Cine = IsLeading() ? FString() : S.Cine;
	FString Room;
	// in a room the first picture shows everybody, and the next one is another camera
	if (OpeningRoom(&Room) && Stage == Room) { Shot = !bImmediate && Stage == CurStage && CurShot == 0 ? 2 : 0; if (Cine == TEXT("vignette")) { Shot = 1; } }
	else if (Cine == TEXT("scene")) { Shot = 2; }
	else if (Cine == TEXT("vignette")) { Shot = 1; }
	else if (Cine == TEXT("death") || bFail) { Shot = 0; Cine = TEXT("death"); }

	// a frightening choice is seen from out where it comes from, with everybody small in the picture
	const bool bTenseNow = IsTenseChoice();
	CabinScreen();
	const FSceneLook* Far = IsRealStage(Stage) ? SceneLooks.Find(Stage) : nullptr;
	if (Far && Far->bWatched && !bEnding && Cine != TEXT("death") && bTenseNow) { Shot = 9; } // past the end: RestShot takes the last one

	SetWeatherLook();
	if (ShowsEnding() && S.Result == TEXT("everybody_answers")) { SnowTarget = 0.f; } // it has stopped
	if (AirFog >= 0.f && (ShowsEnding() || (PropsEvent.StartsWith(TEXT("h_call/")) && !PropsAreOld()))) { FogTarget = AirFog; SnowTarget = AirSnow; }

	if (Game->HasCar() && BuiltCarId != Game->GetCarId()) { BuildCar(Game->GetCarId()); }
	UpdateSupplies();

	// a moment that is over leaves the set on the cut, or in the black between two places (ApplyStage)
	const bool bOver = PropsAreOld();
	if (bOver && (bImmediate || CurStage.IsEmpty() || Stage == CurStage)) { ClearSeqProps(); }
	const bool bNewHold = Hold.IsSet() || NextHold.IsSet();
	if (bImmediate || CurStage.IsEmpty())
	{
		CurStage = Stage; CurShot = Shot; CurCine = Cine; bTenseShot = bTenseNow;
		ShotTime = 0.f; BlendT = 1.f; FadeState = 2; CutFade = 1.f;
		bDeath = Cine == TEXT("death"); DeathFade = 0.f;
		ApplyStage();
	}
	else if (Stage != CurStage)
	{
		PendingStage = Stage; PendingShot = Shot; PendingCine = Cine; bPendingTense = bTenseNow;
		FadeState = 1;
	}
	else if (FadeState != 1 && SomebodyNew())
	{
		// the same place, but somebody has been freed: they are put on their feet while the picture is black
		PendingStage = Stage; PendingShot = Shot; PendingCine = Cine; bPendingTense = bTenseNow;
		FadeState = 1;
	}
	else
	{
		if (Shot != CurShot || Cine != CurCine || bNewHold || bTenseNow != bTenseShot)
		{
			float F = 60.f;
			GetShotView(ShotTime, BlendFromPos, BlendFromRot, F);
			BlendFromFOV = F;
			BlendT = 1.f; ShotTime = 0.f; // a cut: the film grammar is cuts on choices, not glides
			CurShot = Shot; CurCine = Cine; bTenseShot = bTenseNow;
			bDeath = Cine == TEXT("death");
			if (!bDeath) { DeathFade = 0.f; }
		}
		if (bNewHold) { ApplyStage(); } else { PlacePeople(); }
	}
	// ----- cinematic layer: who is hurt, title cards, the mirror, sound
	FigHurt.Reset();
	for (const FWRPersonStatus& P : Game->GetPeopleStatus())
	{
		if (P.Condition.Contains(TEXT("hurt")) || P.Condition.Contains(TEXT("critical")) || P.Condition.Contains(TEXT("wound")) || P.Condition.Contains(TEXT("weak"))) { FigHurt.Add(P.Id); }
	}
	FocusId.Reset(); VoiceId.Reset();
	bMirror = S.Stage == TEXT("bus_wreck") && S.Title == TEXT("The last look") && !Moment.IsValid(); // acted: WRSleeper.inl
	MirrorTime = 0.f;
	if (bMirror && CarRoot) { CarRoot->SetVisibility(false, true); }
	const FString Phase = Game->GetPhase();
	if (!Seq.IsValid() && !bWalking)
	{
		if (bEnding) { if (LastCardTitle != S.Title) { ShowCard(S.Title.ToUpper()); } }
		else if (Game->GetDay() > 0 && Game->GetDay() != LastDay) { ShowCard(FString::Printf(TEXT("DAY %d"), Game->GetDay())); }
		else if (Phase != LastPhase && Phase == TEXT("night")) { ShowCard(TEXT("NIGHT")); }
		else if (Phase != LastPhase && Phase == TEXT("stop")) { ShowCard(S.Title.ToUpper()); }
	}
	if (bEnding) { LastCardTitle = S.Title; } else { LastCardTitle.Reset(); EndingBlack = EndingBlackTarget = 0.f; }
	LastDay = Game->GetDay(); LastPhase = Phase;
	UpdateAudio();
	if (Hud.IsValid()) { Hud->OnNewScreen(); }
}

// ------------------------------------------------------------------ building blocks

UMaterialInstanceDynamic* AWRDirector::GetMid(const FLinearColor& Color, bool bEmissive)
{
	const FString Key = FString::Printf(TEXT("%d_%.3f_%.3f_%.3f"), bEmissive ? 1 : 0, Color.R, Color.G, Color.B);
	if (TObjectPtr<UMaterialInstanceDynamic>* Found = Mids.Find(Key)) { return *Found; }
	UMaterialInstanceDynamic* Mid = UMaterialInstanceDynamic::Create(bEmissive ? EmissiveMat : BasicMat, this);
	Mid->SetVectorParameterValue(TEXT("Color"), Color);
	Mids.Add(Key, Mid);
	return Mid;
}

UStaticMeshComponent* AWRDirector::AddShape(USceneComponent* Parent, UStaticMesh* Mesh, const FVector& Loc, const FRotator& Rot, const FVector& Scale, const FLinearColor& Color, bool bEmissive, bool bShadow)
{
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetMobility(EComponentMobility::Movable);
	C->SetStaticMesh(Mesh);
	C->bDisallowNanite = true;
	C->SetMaterial(0, GetMid(Color, bEmissive));
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetCastShadow(bShadow && !bEmissive);
	C->SetupAttachment(Parent ? Parent : Root.Get());
	C->SetRelativeLocationAndRotation(Loc, Rot);
	C->SetRelativeScale3D(Scale);
	if (bEmissive) { C->bAffectDynamicIndirectLighting = false; } // a real lamp stands beside whatever glows: bounced light must not count it twice
	C->RegisterComponent();
	if (bSurfaceOn && !bEmissive) { Resurface(C); }
	if (bCaptureParts) { WalkParts.Add(C); }
	if (bCaptureSeq) { SeqParts.Add(C); }
	return C;
}

UStaticMeshComponent* AWRDirector::Box(USceneComponent* Parent, const FVector& Center, const FVector& Size, const FLinearColor& Color, const FRotator& Rot, bool bEmissive)
{
	return AddShape(Parent, Cube, Center, Rot, Size / 100.0, Color, bEmissive);
}

USceneComponent* AWRDirector::AddGroup(USceneComponent* Parent, const FVector& Loc, const FRotator& Rot)
{
	USceneComponent* G = NewObject<USceneComponent>(this);
	G->SetMobility(EComponentMobility::Movable);
	G->SetupAttachment(Parent ? Parent : Root.Get());
	G->SetRelativeLocationAndRotation(Loc, Rot);
	G->RegisterComponent();
	if (bCaptureParts) { WalkParts.Add(G); }
	if (bCaptureSeq) { SeqParts.Add(G); }
	return G;
}

UPointLightComponent* AWRDirector::AddPointLight(USceneComponent* Parent, const FVector& Loc, const FLinearColor& Color, float Candelas, float Radius, bool bShadow)
{
	UPointLightComponent* L = NewObject<UPointLightComponent>(this);
	L->SetMobility(EComponentMobility::Movable);
	L->SetupAttachment(Parent ? Parent : Root.Get());
	L->SetRelativeLocation(Loc);
	L->SetIntensityUnits(ELightUnits::Candelas);
	L->SetIntensity(Candelas);
	L->SetLightColor(Color);
	L->SetAttenuationRadius(Radius);
	L->SetCastShadows(bShadow);
	L->RegisterComponent();
	if (bPicture) { SoftenLight(L); }
	if (bCaptureParts) { WalkParts.Add(L); }
	if (bCaptureSeq) { SeqParts.Add(L); }
	return L;
}

USpotLightComponent* AWRDirector::AddSpotLight(USceneComponent* Parent, const FVector& Loc, const FRotator& Rot, const FLinearColor& Color, float Candelas, float Radius, float ConeAngle, bool bShadow)
{
	USpotLightComponent* L = NewObject<USpotLightComponent>(this);
	L->SetMobility(EComponentMobility::Movable);
	L->SetupAttachment(Parent ? Parent : Root.Get());
	L->SetRelativeLocationAndRotation(Loc, Rot);
	L->SetIntensityUnits(ELightUnits::Candelas);
	L->SetIntensity(Candelas);
	L->SetLightColor(Color);
	L->SetAttenuationRadius(Radius);
	L->SetOuterConeAngle(ConeAngle);
	L->SetInnerConeAngle(ConeAngle * 0.55f);
	L->SetCastShadows(bShadow);
	L->SetVolumetricScatteringIntensity(0.6f);
	L->RegisterComponent();
	if (bPicture) { SoftenLight(L); }
	if (bCaptureParts) { WalkParts.Add(L); }
	if (bCaptureSeq) { SeqParts.Add(L); }
	return L;
}

void AWRDirector::AddTree(USceneComponent* Parent, const FVector& Loc, float S)
{
	{
		// a real tree if art.json has one: three slots, mixed by position
		static const TCHAR* Slots[] = { TEXT("pine_tree_a"), TEXT("pine_tree_b"), TEXT("pine_tree_c") };
		const int32 Pick = FMath::Abs((int32)(Loc.X * 0.13f + Loc.Y * 0.07f));
		for (int32 k = 0; k < 3; ++k)
		{
			if (PlaceArtMesh(Parent, Slots[(Pick + k) % 3], Loc, FRotator(0, (float)((Pick * 37) % 360), 0), 620.f * S, true)) { return; }
		}
		// and now and then a rock beside it
		static const TCHAR* Rocks[] = { TEXT("rock_a"), TEXT("rock_b") };
		if (Pick % 4 == 0) { PlaceArtMesh(Parent, Rocks[Pick % 8 == 0 ? 0 : 1], Loc + FVector(180, 120, 0), FRotator(0, (float)((Pick * 53) % 360), 0), 160.f * S, false); }
	}
	USceneComponent* G = AddGroup(Parent, Loc);
	AddShape(G, Cylinder, FVector(0, 0, 70 * S), FRotator::ZeroRotator, FVector(0.3 * S, 0.3 * S, 1.4 * S), ColWood);
	AddShape(G, Cone, FVector(0, 0, 250 * S), FRotator::ZeroRotator, FVector(2.4 * S, 2.4 * S, 2.8 * S), ColPine);
	AddShape(G, Cone, FVector(0, 0, 410 * S), FRotator::ZeroRotator, FVector(1.8 * S, 1.8 * S, 2.2 * S), ColPine);
	AddShape(G, Cone, FVector(0, 0, 545 * S), FRotator::ZeroRotator, FVector(1.1 * S, 1.1 * S, 1.3 * S), ColSnow);
}

void AWRDirector::AddTrees(USceneComponent* Parent, int32 Count, const FBox2D& Area, const FBox2D& Keep, int32 SeedValue)
{
	FRandomStream Rng(SeedValue);
	int32 Placed = 0;
	for (int32 Try = 0; Try < Count * 8 && Placed < Count; ++Try)
	{
		const FVector2D Pt(Rng.FRandRange(Area.Min.X, Area.Max.X), Rng.FRandRange(Area.Min.Y, Area.Max.Y));
		if (Keep.IsInside(Pt)) { continue; }
		AddTree(Parent, FVector(Pt.X, Pt.Y, 0), Rng.FRandRange(0.8f, 1.5f));
		++Placed;
	}
}

USceneComponent* AWRDirector::AddFigure(USceneComponent* Parent, const FVector& Loc, const FLinearColor& Coat, float Scale)
{
	USceneComponent* G = AddGroup(Parent, Loc);
	G->SetRelativeScale3D(FVector(Scale));
	AddShape(G, Cylinder, FVector(0, 0, 55), FRotator::ZeroRotator, FVector(0.42, 0.42, 1.1), Coat);
	AddShape(G, Sphere, FVector(0, 0, 127), FRotator::ZeroRotator, FVector(0.34), ColSkin);
	// hair or a hood at the back of the head, a scarf, two arms: enough to read which way somebody is facing
	AddShape(G, Sphere, FVector(-5, 0, 131), FRotator::ZeroRotator, FVector(0.33, 0.35, 0.33), Coat * 0.35f);
	AddShape(G, Cylinder, FVector(0, 0, 108), FRotator::ZeroRotator, FVector(0.36, 0.36, 0.08), Coat * 1.6f);
	AddShape(G, Cylinder, FVector(2, 24, 72), FRotator(0, 0, 6), FVector(0.13, 0.13, 0.62), Coat * 0.85f);
	AddShape(G, Cylinder, FVector(2, -24, 72), FRotator(0, 0, -6), FVector(0.13, 0.13, 0.62), Coat * 0.85f);
	return G;
}

void AWRDirector::AddRoad(USceneComponent* Parent, float Length, float Width, const FVector& Center)
{
	ApplyArtSurface(Box(Parent, Center + FVector(0, 0, 1), FVector(Length, Width, 2), ColRoad), TEXT("road_surface"), Length / 400.f);
	if (UStaticMesh* Rail = Cast<UStaticMesh>(ArtAsset(TEXT("guardrail"))))
	{
		const FVector RailSize = Rail->GetBoundingBox().GetSize();
		const float Step = FMath::Max(100.f, FMath::Max(RailSize.X, RailSize.Y) * (80.f / FMath::Max(1.f, RailSize.Z)));
		for (float X = -Length * 0.5f; X < Length * 0.5f; X += Step) { PlaceArtMesh(Parent, TEXT("guardrail"), Center + FVector(X, Width * 0.5f + 70, 0), FRotator::ZeroRotator, 80.f, true); }
	}
	Box(Parent, Center + FVector(0, Width * 0.5f + 30, 12), FVector(Length, 60, 24), ColSnow);
	Box(Parent, Center + FVector(0, -Width * 0.5f - 30, 12), FVector(Length, 60, 24), ColSnow);
}

void AWRDirector::AddFire(USceneComponent* Parent, const FVector& Loc, float Candelas)
{
	USceneComponent* G = AddGroup(Parent, Loc);
	if (bCaptureSeq) { SeqNamed.Add(TEXT("fire"), G); }
	if (!PlaceArtMesh(G, TEXT("campfire_logs"), FVector::ZeroVector, FRotator::ZeroRotator, 110.f, false))
	{
		AddShape(G, Cylinder, FVector(0, 0, 8), FRotator(0, 20, 90), FVector(0.16, 0.16, 0.9), ColWood);
		AddShape(G, Cylinder, FVector(0, 0, 8), FRotator(0, 80, 90), FVector(0.16, 0.16, 0.9), ColWood);
		AddShape(G, Cylinder, FVector(0, 0, 8), FRotator(0, 140, 90), FVector(0.16, 0.16, 0.9), ColWood);
	}
	UStaticMeshComponent* Flames[] = { AddShape(G, Cone, FVector(0, 0, 38), FRotator::ZeroRotator, FVector(0.42, 0.42, 0.6), ColFire * 6.f, true),
		AddShape(G, Cone, FVector(8, 6, 30), FRotator::ZeroRotator, FVector(0.25, 0.25, 0.4), FLinearColor(1.f, 0.7f, 0.15f) * 8.f, true) };
	for (UStaticMeshComponent* C : Flames) { C->ComponentTags.Add(TEXT("flame")); }
	UPointLightComponent* L = AddPointLight(G, FVector(0, 0, 60), ColFire, Candelas, 2200.f, true);
	FlickerLights.Add(L);
	FlickerBase.Add(Candelas);
}

// ------------------------------------------------------------------ the world

void AWRDirector::BuildWorld()
{
	// One snowfield under everything.
	SnowField = AddShape(Root, Plane, FVector(0, StageSpacing * 3, 0), FRotator::ZeroRotator, FVector(4000, 4000, 1), ColSnow, false, false);
	ApplyArtSurface(SnowField, TEXT("snow_ground"), 1000.f);

	Moon = NewObject<UDirectionalLightComponent>(this);
	Moon->SetMobility(EComponentMobility::Movable);
	Moon->SetupAttachment(Root);
	Moon->SetWorldRotation(FRotator(-38, 55, 0));
	Moon->SetIntensity(0.5f);
	Moon->SetForwardShadingPriority(1);
	Moon->SetLightColor(FLinearColor(0.55f, 0.68f, 1.0f));
	Moon->RegisterComponent();

	UDirectionalLightComponent* Fill = NewObject<UDirectionalLightComponent>(this);
	Fill->SetMobility(EComponentMobility::Movable);
	Fill->SetupAttachment(Root);
	Fill->SetWorldRotation(FRotator(-60, -130, 0));
	Fill->SetIntensity(0.09f);
	Fill->SetLightColor(FLinearColor(0.45f, 0.55f, 0.9f));
	Fill->SetCastShadows(false);
	Fill->RegisterComponent();

	Fog = NewObject<UExponentialHeightFogComponent>(this);
	Fog->SetMobility(EComponentMobility::Movable);
	Fog->SetupAttachment(Root);
	Fog->SetRelativeLocation(FVector(0, 0, 0));
	Fog->SetFogDensity(FogDensity);
	Fog->SetFogHeightFalloff(0.05f);
	Fog->SetFogInscatteringColor(FLinearColor(0.018f, 0.026f, 0.05f));
	Fog->SetFogMaxOpacity(1.0f);
	Fog->SetStartDistance(200.f);
	Fog->SetVolumetricFog(true);
	Fog->SetVolumetricFogScatteringDistribution(0.4f);
	Fog->SetVolumetricFogDistance(9000.f);
	Fog->RegisterComponent();
}

void AWRDirector::BuildStages()
{
	const TCHAR* Ids[] = { TEXT("bus_wreck"), TEXT("car_interior"), TEXT("roadside"), TEXT("town_street"), TEXT("campfire"), TEXT("cabin"), TEXT("coast") };
	for (int32 i = 0; i < UE_ARRAY_COUNT(Ids); ++i)
	{
		FWRStageDef Def;
		Def.Origin = FVector(0, StageSpacing * i, 0);
		Stages.Add(Ids[i], Def);
		StageRoots.Add(Ids[i], AddGroup(Root, Def.Origin));
	}
	auto Ring = [](const FVector& C, float R, float StartDeg, float StepDeg, int32 N)
	{
		TArray<FVector> Out;
		for (int32 i = 0; i < N; ++i)
		{
			const float A = FMath::DegreesToRadians(StartDeg + StepDeg * i);
			Out.Add(C + FVector(FMath::Cos(A) * R, FMath::Sin(A) * R, 0));
		}
		return Out;
	};

	// ---------- bus_wreck: the bus on its side, the car down the slope
	{
		FWRStageDef& D = Stages[TEXT("bus_wreck")];
		USceneComponent* R = StageRoots[TEXT("bus_wreck")];
		D.CarPos = FVector(-150, -420, 0); D.CarYaw = -25; D.bSeated = false;
		D.PlayerSpot = FVector(130, -230, 0);
		D.Spots = { FVector(480, 60, 0), FVector(590, -40, 0), FVector(400, 190, 0), FVector(690, 70, 0), FVector(540, 210, 0), FVector(320, 40, 0), FVector(760, -60, 0), FVector(640, 240, 0) };
		D.Shots = { { FVector(-700, -1250, 260), FVector(780, 330, 110), 52 }, { FVector(250, -520, 150), FVector(820, 380, 130), 55 }, { FVector(-620, 620, 420), FVector(520, 120, 60), 60 }, { FVector(60, -260, 90), FVector(560, 230, 110), 34 } };

		USceneComponent* Bus = AddGroup(R, FVector(950, 520, 0), FRotator(0, 22, 5));
		const FLinearColor BusCol(0.75f, 0.47f, 0.06f);
		Box(Bus, FVector(0, 0, 128), FVector(1100, 300, 250), BusCol);
		Box(Bus, FVector(0, 0, 255), FVector(1104, 60, 6), FLinearColor(0.05f, 0.05f, 0.06f));
		for (int32 i = -4; i <= 4; ++i) { Box(Bus, FVector(i * 115, -70, 255), FVector(92, 110, 5), ColDark); }
		Box(Bus, FVector(552, 0, 140), FVector(6, 240, 170), ColDark);
		for (int32 sx = -1; sx <= 1; sx += 2)
		{
			AddShape(Bus, Cylinder, FVector(sx * 360, -150, 30), FRotator::ZeroRotator, FVector(0.95, 0.95, 0.3), ColDark);
			AddShape(Bus, Cylinder, FVector(sx * 360, -150, 228), FRotator::ZeroRotator, FVector(0.95, 0.95, 0.3), ColDark);
		}
		Box(Bus, FVector(0, -152, 128), FVector(900, 8, 40), FLinearColor(0.06f, 0.06f, 0.07f));
		Box(Bus, FVector(-553, -90, 70), FVector(8, 30, 20), FLinearColor(1.f, 0.45f, 0.02f) * 6.f, FRotator::ZeroRotator, true);
		HazardLight = AddPointLight(Bus, FVector(-600, -110, 80), FLinearColor(1.f, 0.5f, 0.05f), 5.f, 1500.f);
		// burst luggage
		FRandomStream Rng(11);
		for (int32 i = 0; i < 9; ++i)
		{
			Box(R, FVector(Rng.FRandRange(250, 850), Rng.FRandRange(-200, 250), 14), FVector(Rng.FRandRange(40, 70), Rng.FRandRange(28, 45), Rng.FRandRange(18, 30)),
				FLinearColor(Rng.FRandRange(0.1f, 0.5f), Rng.FRandRange(0.08f, 0.3f), Rng.FRandRange(0.08f, 0.3f)), FRotator(0, Rng.FRandRange(0, 180), 0));
		}
		AddRoad(R, 9000, 700, FVector(1500, 1400, 0));
		AddTrees(R, 34, FBox2D(FVector2D(-2200, -2200), FVector2D(3200, 2600)), FBox2D(FVector2D(-1000, -1150), FVector2D(1700, 1800)), 101);
	}

	// ---------- car_interior: the car on the move, everybody in their seat
	{
		FWRStageDef& D = Stages[TEXT("car_interior")];
		USceneComponent* R = StageRoots[TEXT("car_interior")];
		D.CarPos = FVector(0, 0, 0); D.CarYaw = 0; D.bSeated = true;
		// low chase behind the car, over the shoulder through the windscreen, small headlights in a big dark country, a tracking shot from the verge
		D.Shots = { { FVector(-1100, -260, 120), FVector(300, 0, 100), 50 }, { FVector(-150, 28, 152), FVector(700, 0, 100), 66 }, { FVector(-1700, -2900, 950), FVector(500, 0, 0), 30 }, { FVector(560, -380, 190), FVector(-20, 0, 120), 50 } };
		AddRoad(R, 16000, 760, FVector(0, 0, 0));
		FRandomStream Rng(202);
		for (int32 i = 0; i < 26; ++i)
		{
			const float X = -6500.f + i * 500.f;
			USceneComponent* G = AddGroup(R, FVector(X, 0, 0));
			AddTree(G, FVector(Rng.FRandRange(-150, 150), (i % 2 ? 1 : -1) * Rng.FRandRange(620, 1200), 0), Rng.FRandRange(0.8f, 1.4f));
			Box(G, FVector(0, 0, 3), FVector(170, 14, 2), FLinearColor(0.5f, 0.5f, 0.45f));
			if (i % 3 == 0) { Box(G, FVector(100, 430, 45), FVector(8, 8, 90), FLinearColor(0.5f, 0.1f, 0.05f)); }
			Scrollers.Add(G);
		}
	}

	// ---------- roadside
	{
		FWRStageDef& D = Stages[TEXT("roadside")];
		USceneComponent* R = StageRoots[TEXT("roadside")];
		D.CarPos = FVector(0, 190, 0); D.CarYaw = 4; D.bSeated = false;
		D.PlayerSpot = FVector(60, -40, 0);
		D.Spots = { FVector(190, -70, 0), FVector(300, 10, 0), FVector(-70, -90, 0), FVector(400, -100, 0), FVector(-190, -20, 0), FVector(250, -190, 0), FVector(480, 30, 0), FVector(-280, -130, 0) };
		D.Shots = { { FVector(-700, -520, 180), FVector(120, 80, 100), 56 }, { FVector(780, -300, 130), FVector(80, 60, 105), 50 }, { FVector(-250, -1150, 620), FVector(250, 100, 0), 58 }, { FVector(330, -560, 70), FVector(90, 90, 110), 34 } };
		AddRoad(R, 14000, 760, FVector(0, -300, 0));
		Box(R, FVector(520, 330, 110), FVector(10, 10, 220), FLinearColor(0.3f, 0.3f, 0.32f));
		Box(R, FVector(520, 326, 200), FVector(8, 150, 70), FLinearColor(0.05f, 0.22f, 0.1f));
		for (int32 i = -6; i <= 6; ++i) { Box(R, FVector(i * 300, 110, 35), FVector(10, 10, 70), FLinearColor(0.4f, 0.4f, 0.42f)); }
		Box(R, FVector(0, 110, 60), FVector(3700, 6, 22), FLinearColor(0.45f, 0.45f, 0.48f));
		// an abandoned lorry further up
		USceneComponent* T = AddGroup(R, FVector(1500, -330, 0), FRotator(0, -8, 0));
		Box(T, FVector(-150, 0, 210), FVector(700, 250, 280), FLinearColor(0.35f, 0.36f, 0.38f));
		Box(T, FVector(300, 0, 150), FVector(190, 240, 200), FLinearColor(0.1f, 0.18f, 0.35f));
		Box(T, FVector(0, 0, 55), FVector(900, 220, 40), ColDark);
		AddTrees(R, 36, FBox2D(FVector2D(-2600, -2400), FVector2D(3200, 2400)), FBox2D(FVector2D(-3000, -820), FVector2D(3400, 520)), 303);
	}

	// ---------- town_street
	{
		FWRStageDef& D = Stages[TEXT("town_street")];
		USceneComponent* R = StageRoots[TEXT("town_street")];
		D.CarPos = FVector(0, 150, 0); D.CarYaw = 0; D.bSeated = false;
		D.PlayerSpot = FVector(90, -40, 0);
		D.Spots = { FVector(220, -60, 0), FVector(330, 20, 0), FVector(-60, -100, 0), FVector(430, -90, 0), FVector(-180, -30, 0), FVector(280, -180, 0), FVector(520, 40, 0), FVector(-270, -120, 0) };
		D.Shots = { { FVector(-950, -160, 210), FVector(500, 40, 230), 60 }, { FVector(620, -330, 140), FVector(60, 60, 110), 50 }, { FVector(-420, 60, 980), FVector(380, 0, 0), 58 }, { FVector(260, -460, 75), FVector(120, 110, 125), 34 } };
		// the street was too dark to read: snow on the ground bounces the lamps
		AddPointLight(R, FVector(200, 0, 700), FLinearColor(0.6f, 0.7f, 1.f), 60.f, 4200.f);
		AddRoad(R, 9000, 760, FVector(0, 0, 0));
		FRandomStream Rng(404);
		for (int32 Side = -1; Side <= 1; Side += 2)
		{
			float X = -2600;
			while (X < 2800)
			{
				const float W = Rng.FRandRange(480, 820), H = Rng.FRandRange(380, 900), Dp = Rng.FRandRange(450, 650);
				const float Y = Side * (520 + Dp * 0.5f);
				const float G = Rng.FRandRange(0.05f, 0.16f);
				Box(R, FVector(X + W * 0.5f, Y, H * 0.5f), FVector(W, Dp, H), FLinearColor(G * 1.2f, G, G * 0.9f));
				Box(R, FVector(X + W * 0.5f, Y, H + 12), FVector(W + 30, Dp + 30, 24), ColSnow);
				Box(R, FVector(X + W * 0.3f, Y - Side * (Dp * 0.5f + 2), 105), FVector(90, 6, 210), ColDark);
				const int32 Floors = FMath::Max(1, FMath::FloorToInt32(H / 280.f));
				for (int32 F = 0; F < Floors; ++F)
				{
					for (int32 K = 0; K < 3; ++K)
					{
						const bool bLit = Rng.FRand() < 0.22f;
						Box(R, FVector(X + W * (0.25f + 0.25f * K), Y - Side * (Dp * 0.5f + 2), 200 + F * 280), FVector(80, 6, 110),
							bLit ? ColWarm * 3.f : FLinearColor(0.01f, 0.012f, 0.02f), FRotator::ZeroRotator, bLit);
					}
				}
				X += W + Rng.FRandRange(30, 260);
			}
		}
		for (int32 i = -2; i <= 2; ++i)
		{
			const FVector P(i * 900 + 200, (i % 2 ? 1 : -1) * 440, 0);
			Box(R, P + FVector(0, 0, 230), FVector(12, 12, 460), FLinearColor(0.08f, 0.08f, 0.09f));
			AddShape(R, Sphere, P + FVector(0, 0, 470), FRotator::ZeroRotator, FVector(0.4), ColWarm * 5.f, true);
			AddPointLight(R, P + FVector(0, 0, 440), ColWarm, 40.f, 2400.f);
		}
		// a wrecked car across the road
		USceneComponent* Wk = AddGroup(R, FVector(1250, -120, 0), FRotator(0, 70, 0));
		Box(Wk, FVector(0, 0, 60), FVector(430, 180, 70), FLinearColor(0.2f, 0.2f, 0.22f));
		Box(Wk, FVector(-20, 0, 120), FVector(220, 170, 60), FLinearColor(0.12f, 0.12f, 0.14f));
	}

	// ---------- campfire
	{
		FWRStageDef& D = Stages[TEXT("campfire")];
		USceneComponent* R = StageRoots[TEXT("campfire")];
		const FVector FirePos(260, 0, 0);
		D.CarPos = FVector(-330, -360, 0); D.CarYaw = 35; D.bSeated = false;
		D.PlayerSpot = FirePos + FVector(-200, -70, 0);
		D.Spots = Ring(FirePos, 215, -75, 42, 8);
		D.Shots = { { FVector(240, -840, 190), FVector(200, 0, 85), 55 }, { FVector(820, 380, 140), FVector(230, 0, 90), 50 }, { FVector(-260, 720, 520), FVector(220, -40, 40), 58 }, { FVector(720, -640, 95), FVector(230, 0, 75), 34 } };
		AddFire(R, FirePos, 20.f);
		Box(R, FVector(430, 210, 18), FVector(200, 40, 36), ColWood, FRotator(0, 40, 0));
		Box(R, FVector(110, 230, 18), FVector(200, 40, 36), ColWood, FRotator(0, -35, 0));
		AddTrees(R, 38, FBox2D(FVector2D(-2400, -2400), FVector2D(2800, 2400)), FBox2D(FVector2D(-800, -950), FVector2D(1000, 800)), 505);
	}

	// ---------- cabin
	{
		FWRStageDef& D = Stages[TEXT("cabin")];
		USceneComponent* R = StageRoots[TEXT("cabin")];
		D.CarPos = FVector(-60, -160, 0); D.CarYaw = 20; D.bSeated = false;
		D.PlayerSpot = FVector(250, -40, 0);
		D.Spots = { FVector(370, 0, 0), FVector(300, 110, 0), FVector(460, -80, 0), FVector(200, 60, 0), FVector(420, 90, 0), FVector(520, 10, 0), FVector(150, -120, 0), FVector(340, -150, 0) };
		D.Shots = { { FVector(-760, -640, 220), FVector(560, 230, 170), 56 }, { FVector(180, -420, 150), FVector(760, 320, 170), 50 }, { FVector(-380, 640, 540), FVector(520, 160, 90), 58 }, { FVector(560, -330, 120), FVector(980, 180, 170), 32 } };
		USceneComponent* Cb = AddGroup(R, FVector(860, 380, 0), FRotator(0, -20, 0));
		Box(Cb, FVector(0, 0, 150), FVector(700, 500, 300), ColWood);
		Box(Cb, FVector(0, -150, 380), FVector(760, 370, 26), ColSnow, FRotator(0, 0, -32));
		Box(Cb, FVector(0, 150, 380), FVector(760, 370, 26), ColSnow, FRotator(0, 0, 32));
		Box(Cb, FVector(0, 0, 330), FVector(690, 480, 80), ColWood * 0.8f);
		Box(Cb, FVector(220, 120, 470), FVector(70, 70, 190), FLinearColor(0.12f, 0.1f, 0.1f));
		Box(Cb, FVector(-120, -252, 105), FVector(100, 8, 210), FLinearColor(0.07f, 0.04f, 0.03f));
		Box(Cb, FVector(150, -252, 170), FVector(130, 8, 100), ColWarm * 4.f, FRotator::ZeroRotator, true);
		AddPointLight(Cb, FVector(150, -330, 170), ColWarm, 6.f, 1500.f);
		// woodpile
		for (int32 i = 0; i < 5; ++i) { AddShape(Cb, Cylinder, FVector(-420, -120 + i * 34, 20 + (i % 2) * 30), FRotator(0, 0, 90), FVector(0.3, 0.3, 1.2), ColWood); }
		AddTrees(R, 40, FBox2D(FVector2D(-2400, -2400), FVector2D(3200, 2600)), FBox2D(FVector2D(-900, -900), FVector2D(1400, 900)), 606);
	}

	// ---------- coast: the harbour, the ferry, the queue
	{
		FWRStageDef& D = Stages[TEXT("coast")];
		USceneComponent* R = StageRoots[TEXT("coast")];
		D.CarPos = FVector(0, 0, 0); D.CarYaw = -62; D.bSeated = true;
		D.Shots = { { FVector(-800, -150, 250), FVector(0, 0, 105), 58 }, { FVector(470, -330, 170), FVector(0, 0, 120), 50 }, { FVector(-520, -1050, 820), FVector(1900, 0, 60), 60 }, { FVector(900, -520, 120), FVector(2400, 0, 300), 40 } };
		AddRoad(R, 5200, 700, FVector(-900, 0, 0));
		// sea
		AddShape(R, Plane, FVector(12600, 0, 6), FRotator::ZeroRotator, FVector(200, 300, 1), FLinearColor(0.006f, 0.014f, 0.03f), false, false);
		Box(R, FVector(2250, 0, 32), FVector(1300, 420, 64), FLinearColor(0.16f, 0.16f, 0.17f));
		// ferry, broadside to the pier
		USceneComponent* F = AddGroup(R, FVector(3350, 0, 0));
		Box(F, FVector(0, 0, 140), FVector(620, 2100, 280), FLinearColor(0.82f, 0.84f, 0.86f));
		Box(F, FVector(0, 0, 40), FVector(630, 2110, 80), FLinearColor(0.08f, 0.1f, 0.2f));
		Box(F, FVector(30, 0, 390), FVector(460, 1400, 220), FLinearColor(0.78f, 0.8f, 0.82f));
		Box(F, FVector(30, 0, 540), FVector(320, 700, 90), FLinearColor(0.72f, 0.74f, 0.78f));
		AddShape(F, Cylinder, FVector(40, -200, 690), FRotator::ZeroRotator, FVector(1.3, 1.3, 2.2), FLinearColor(0.5f, 0.08f, 0.05f));
		for (int32 i = -6; i <= 6; ++i) { Box(F, FVector(-203, i * 100, 400), FVector(6, 60, 50), ColWarm * 3.f, FRotator::ZeroRotator, true); }
		Box(F, FVector(-430, 0, 110), FVector(420, 300, 16), FLinearColor(0.3f, 0.3f, 0.32f), FRotator(14, 0, 0));
		AddPointLight(F, FVector(-500, 0, 420), ColWarm, 22.f, 3000.f);
		// floodlights
		const FVector Poles[] = { FVector(1250, -620, 0), FVector(1250, 620, 0), FVector(2250, -420, 0), FVector(2250, 420, 0) };
		for (const FVector& Pp : Poles)
		{
			Box(R, Pp + FVector(0, 0, 450), FVector(18, 18, 900), FLinearColor(0.1f, 0.1f, 0.11f));
			Box(R, Pp + FVector(0, 0, 910), FVector(60, 120, 40), FLinearColor(0.9f, 0.95f, 1.f) * 8.f, FRotator::ZeroRotator, true);
			const FVector Aim = FVector(1700, 0, 0) - (Pp + FVector(0, 0, 900));
			AddSpotLight(R, Pp + FVector(0, 0, 890), Aim.Rotation(), FLinearColor(0.85f, 0.92f, 1.f), 140.f, 3200.f, 42.f, false);
		}
		// the queue up the hill between oil-drum fires
		FRandomStream Rng(707);
		for (int32 i = 0; i < 22; ++i)
		{
			const float T = i / 21.f;
			const FVector Pq(1750 - T * 1500, 560 + FMath::Sin(T * 5.f) * 120 + 420 * T, 0);
			const float G = Rng.FRandRange(0.06f, 0.2f);
			AddFigure(R, Pq + FVector(Rng.FRandRange(-25, 25), Rng.FRandRange(-25, 25), 0), FLinearColor(G, G, G * 1.1f), Rng.FRandRange(0.85f, 1.05f));
			if (i % 6 == 3)
			{
				const FVector Dp = Pq + FVector(0, 130, 0);
				AddShape(R, Cylinder, Dp + FVector(0, 0, 45), FRotator::ZeroRotator, FVector(0.6, 0.6, 0.9), FLinearColor(0.1f, 0.06f, 0.04f));
				AddShape(R, Cone, Dp + FVector(0, 0, 110), FRotator::ZeroRotator, FVector(0.35, 0.35, 0.5), ColFire * 6.f, true);
				UPointLightComponent* L = AddPointLight(R, Dp + FVector(0, 0, 130), ColFire, 5.f, 1100.f);
				FlickerLights.Add(L); FlickerBase.Add(5.f);
			}
		}
		// gate and harbour sheds
		Box(R, FVector(1150, -330, 100), FVector(20, 20, 200), FLinearColor(0.5f, 0.1f, 0.05f));
		Box(R, FVector(1150, 330, 100), FVector(20, 20, 200), FLinearColor(0.5f, 0.1f, 0.05f));
		Box(R, FVector(1500, -1100, 180), FVector(900, 500, 360), FLinearColor(0.1f, 0.11f, 0.13f));
		Box(R, FVector(700, -1250, 140), FVector(500, 400, 280), FLinearColor(0.12f, 0.1f, 0.09f));
		AddTrees(R, 16, FBox2D(FVector2D(-2600, -2200), FVector2D(600, 2400)), FBox2D(FVector2D(-3000, -700), FVector2D(1000, 1100)), 808);
	}
}

void AWRDirector::BuildFigures()
{
	Figures.Add(TEXT("player"), AddFigure(Root, FVector::ZeroVector, FLinearColor(0.75f, 0.76f, 0.8f)));
	int32 i = 0;
	for (const FWRJ* Person : Data->AllPeople())
	{
		const FWRJ& C = *Person;
		Figures.Add(C[TEXT("id")].S(), AddFigure(Root, FVector::ZeroVector, Coats[i % UE_ARRAY_COUNT(Coats)]));
		DressFigure(Figures[C[TEXT("id")].S()], C[TEXT("id")].S());
		++i;
	}
	CarRoot = AddGroup(Root, FVector::ZeroVector);
	CarRoot->SetVisibility(false, true);
}

void AWRDirector::BuildCar(const FString& CarId)
{
	ClearSupplies(); // before the realistic car goes: some of them hang on it
	for (USceneComponent* C : CarParts) { if (C) { C->DestroyComponent(); } }
	CarParts.Reset();
	CarSeats.Reset();
	BuiltCarId = CarId;
	BuildRealCar(CarId);

	struct FSpec { float L, W, Z0, Z1, CabX0, CabX1, CabZ1; FLinearColor Color; TArray<int32> Rows; };
	FSpec S{ 460, 190, 35, 95, -190, 120, 178, FLinearColor(0.16f, 0.24f, 0.34f), { 2, 2, 1 } };
	if (CarId == TEXT("pickup")) { S = FSpec{ 520, 195, 40, 100, -60, 130, 180, FLinearColor(0.42f, 0.07f, 0.05f), { 2, 2 } }; }
	else if (CarId == TEXT("cruiser")) { S = FSpec{ 470, 185, 30, 85, -100, 90, 150, FLinearColor(0.03f, 0.03f, 0.04f), { 2, 2 } }; }
	else if (CarId == TEXT("snowplow")) { S = FSpec{ 560, 230, 60, 140, 50, 200, 240, FLinearColor(0.8f, 0.36f, 0.03f), { 3, 1 } }; } // the last one on the bunk behind the seats

	auto Part = [this](UStaticMeshComponent* C) { CarParts.Add(C); return C; };
	const float BodyH = S.Z1 - S.Z0;
	Part(Box(CarRoot, FVector(0, 0, S.Z0 + BodyH * 0.5f), FVector(S.L, S.W, BodyH), S.Color));
	// open-frame cabin: a roof on four posts, so the seats can be seen
	const float CabL = S.CabX1 - S.CabX0, CabW = S.W * 0.94f, CabMid = (S.CabX0 + S.CabX1) * 0.5f;
	Part(Box(CarRoot, FVector(CabMid, 0, S.CabZ1), FVector(CabL, CabW, 8), S.Color));
	for (int32 sx = -1; sx <= 1; sx += 2)
	{
		for (int32 sy = -1; sy <= 1; sy += 2)
		{
			Part(Box(CarRoot, FVector(CabMid + sx * (CabL * 0.5f - 5), sy * (CabW * 0.5f - 5), (S.Z1 + S.CabZ1) * 0.5f), FVector(9, 9, S.CabZ1 - S.Z1), S.Color));
		}
	}
	// wheels
	const float WheelR = S.Z0 + 4;
	for (int32 sx = -1; sx <= 1; sx += 2)
	{
		for (int32 sy = -1; sy <= 1; sy += 2)
		{
			Part(AddShape(CarRoot, Cylinder, FVector(sx * S.L * 0.33f, sy * (S.W * 0.5f - 6), WheelR), FRotator(0, 0, 90), FVector(WheelR / 50.f, WheelR / 50.f, 0.3f), ColDark));
		}
	}
	// lights
	const float LampZ = S.Z0 + BodyH * 0.6f;
	for (int32 sy = -1; sy <= 1; sy += 2)
	{
		Part(AddShape(CarRoot, Sphere, FVector(S.L * 0.5f, sy * S.W * 0.33f, LampZ), FRotator::ZeroRotator, FVector(0.22), FLinearColor(1.f, 0.95f, 0.8f) * 12.f, true));
		Part(Box(CarRoot, FVector(-S.L * 0.5f, sy * S.W * 0.36f, LampZ), FVector(6, 26, 12), FLinearColor(1.f, 0.03f, 0.02f) * 5.f, FRotator::ZeroRotator, true));
		USpotLightComponent* Head = AddSpotLight(CarRoot, FVector(S.L * 0.5f + 12, sy * S.W * 0.33f, LampZ), FRotator(-5, sy * 2.f, 0), FLinearColor(1.f, 0.93f, 0.78f), 55.f, 4500.f, 30.f, sy < 0);
		CarParts.Add(Head);
	}
	CarParts.Add(AddPointLight(CarRoot, FVector(-S.L * 0.5f - 60, 0, LampZ), FLinearColor(1.f, 0.05f, 0.03f), 0.5f, 600.f));
	// a little dashboard glow, so the faces and the empty seats can be seen
	CarParts.Add(AddPointLight(CarRoot, FVector(CabMid + CabL * 0.25f, 0, S.Z1 + 38), FLinearColor(1.f, 0.72f, 0.45f), 1.1f, 330.f));

	// wipers, swept in Tick when there is weather
	Wipers.Reset();
	for (int32 sy = -1; sy <= 1; sy += 2)
	{
		USceneComponent* Pivot = AddGroup(CarRoot, FVector(S.CabX1 - 3, sy * S.W * 0.2f, S.Z1 + 2));
		CarParts.Add(Pivot);
		Part(Box(Pivot, FVector(0, 0, 28), FVector(3, 4, 56), ColDark));
		Wipers.Add(Pivot);
	}

	// seats, driver first (front left)
	float RowX = S.CabX1 - 70;
	for (int32 N : S.Rows)
	{
		for (int32 k = 0; k < N; ++k)
		{
			const float Y = N == 1 ? 0.f : (N == 2 ? (k == 0 ? -1.f : 1.f) * S.W * 0.24f : (k - 1) * S.W * 0.31f);
			CarSeats.Add(FVector(RowX, Y, S.Z1));
			Part(Box(CarRoot, FVector(RowX - 22, Y, S.Z1 + 26), FVector(10, 46, 52), FLinearColor(0.05f, 0.05f, 0.06f)));
		}
		RowX -= 92;
	}
	// what makes each one itself
	if (CarId == TEXT("pickup"))
	{
		for (int32 sy = -1; sy <= 1; sy += 2) { Part(Box(CarRoot, FVector(-160, sy * (S.W * 0.5f - 5), S.Z1 + 22), FVector(200, 8, 44), S.Color)); }
		Part(Box(CarRoot, FVector(-258, 0, S.Z1 + 22), FVector(8, S.W, 44), S.Color));
		Part(Box(CarRoot, FVector(-160, 0, S.Z1 + 14), FVector(190, S.W - 20, 26), ColSnow));
	}
	else if (CarId == TEXT("cruiser"))
	{
		for (int32 sy = -1; sy <= 1; sy += 2) { Part(Box(CarRoot, FVector(-5, sy * (S.W * 0.5f + 1), S.Z0 + BodyH * 0.5f), FVector(170, 3, BodyH - 6), FLinearColor(0.8f, 0.8f, 0.8f))); }
		Part(Box(CarRoot, FVector(-5, 0, S.CabZ1 + 10), FVector(24, 110, 12), FLinearColor(0.02f, 0.03f, 0.12f)));
	}
	else if (CarId == TEXT("snowplow"))
	{
		Part(Box(CarRoot, FVector(S.L * 0.5f + 45, 0, 62), FVector(16, S.W * 1.3f, 105), FLinearColor(0.75f, 0.6f, 0.05f), FRotator(-14, 0, 0)));
		Part(Box(CarRoot, FVector(-110, 0, S.Z1 + 55), FVector(300, S.W - 10, 110), FLinearColor(0.3f, 0.3f, 0.32f)));
		Part(Box(CarRoot, FVector(125, 0, S.CabZ1 + 10), FVector(20, 60, 12), FLinearColor(1.f, 0.5f, 0.02f) * 4.f, FRotator::ZeroRotator, true));
	}
	else
	{
		Part(Box(CarRoot, FVector(-205, 0, (S.Z1 + S.CabZ1) * 0.5f), FVector(8, CabW, S.CabZ1 - S.Z1), S.Color));
	}
}

void AWRDirector::BuildSnow()
{
	UMaterialInstanceDynamic* FlakeMat = GetMid(FLinearColor(0.9f, 0.93f, 1.f) * 2.2f, true);
	FRandomStream Rng(909);
	for (int32 i = 0; i < 600; ++i)
	{
		FFlake F;
		F.Offset = FVector(Rng.FRandRange(-1400, 1400), Rng.FRandRange(-1400, 1400), Rng.FRandRange(-500, 900));
		F.Speed = Rng.FRandRange(110, 240);
		Flakes.Add(F);
		UStaticMeshComponent* C = AddShape(Root, Sphere, FVector(0, 0, -10000), FRotator::ZeroRotator, FVector(0.035f), FLinearColor::White, true, false);
		C->SetMaterial(0, FlakeMat);
		SnowFlakes.Add(C);
	}
	if (!bRealWreck) { return; }
	UMaterialInterface* Soft = LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/EngineMaterials/Widget3DPassThrough_Translucent.Widget3DPassThrough_Translucent"));
	UTexture2D* Speck = Soft ? UTexture2D::CreateTransient(32, 32, PF_B8G8R8A8) : nullptr;
	if (!Speck) { return; }
	Speck->SRGB = false;
	FColor* Px = static_cast<FColor*>(Speck->GetPlatformData()->Mips[0].BulkData.Lock(LOCK_READ_WRITE));
	for (int32 i = 0; i < 1024; ++i)
	{
		const float D = FVector2D((i % 32) - 15.5f, (i / 32) - 15.5f).Size() / 15.f, A = FMath::Square(FMath::Clamp(1.f - D * D, 0.f, 1.f));
		Px[i] = FColor(255, 255, 255, FMath::RoundToInt32(A * 255.f));
	}
	Speck->GetPlatformData()->Mips[0].BulkData.Unlock();
	Speck->UpdateResource();
	UMaterialInstanceDynamic* SoftMat = UMaterialInstanceDynamic::Create(Soft, this);
	SoftMat->SetTextureParameterValue(TEXT("SlateUI"), Speck);
	SoftMat->SetScalarParameterValue(TEXT("OpacityFromTexture"), 1.f);
	SoftMat->SetVectorParameterValue(TEXT("TintColorAndOpacity"), FLinearColor(0.42f, 0.48f, 0.60f, 0.6f));
	UMaterialInstanceDynamic* NearMat = UMaterialInstanceDynamic::Create(Soft, this); // the few right before the lens: large, and hardly there
	NearMat->SetTextureParameterValue(TEXT("SlateUI"), Speck);
	NearMat->SetScalarParameterValue(TEXT("OpacityFromTexture"), 1.f);
	NearMat->SetVectorParameterValue(TEXT("TintColorAndOpacity"), FLinearColor(0.36f, 0.42f, 0.54f, 0.24f));
	for (int32 i = 0; i < Flakes.Num(); ++i)
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
		C->SetMobility(EComponentMobility::Movable);
		C->SetupAttachment(Root);
		C->SetStaticMesh(Plane);
		C->SetMaterial(0, i % 12 == 0 ? NearMat : SoftMat);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		C->SetRelativeLocation(FVector(0, 0, -10000));
		C->RegisterComponent();
		SoftFlakes.Add(C);
	}
	// the same, large and uneven, for powder: a round spot with cloud noise in it
	const int32 N = 128;
	PuffTexture = UTexture2D::CreateTransient(N, N, PF_B8G8R8A8);
	if (!PuffTexture) { return; }
	PuffTexture->SRGB = false;
	FRandomStream Lump(77);
	float Grid[4][17][17];
	for (auto& Layer : Grid) { for (auto& Line : Layer) { for (float& V : Line) { V = Lump.FRand(); } } }
	FColor* Cx = static_cast<FColor*>(PuffTexture->GetPlatformData()->Mips[0].BulkData.Lock(LOCK_READ_WRITE));
	for (int32 i = 0; i < N * N; ++i)
	{
		const float U = (i % N + 0.5f) / N, V = (i / N + 0.5f) / N;
		float Noise = 0.f, Amp = 0.5f;
		for (int32 k = 0; k < 4; ++k, Amp *= 0.55f)
		{
			const int32 Cells = 2 << k; // 2, 4, 8, 16
			const float X = U * Cells, Y = V * Cells;
			const int32 X0 = FMath::Min((int32)X, Cells - 1), Y0 = FMath::Min((int32)Y, Cells - 1);
			const float FX = FMath::SmoothStep(0.f, 1.f, X - X0), FY = FMath::SmoothStep(0.f, 1.f, Y - Y0);
			Noise += Amp * FMath::Lerp(FMath::Lerp(Grid[k][Y0][X0], Grid[k][Y0][X0 + 1], FX), FMath::Lerp(Grid[k][Y0 + 1][X0], Grid[k][Y0 + 1][X0 + 1], FX), FY);
		}
		const float R = FVector2D(U - 0.5f, V - 0.5f).Size() * 2.06f, Round = FMath::Square(FMath::Clamp(1.f - R * R, 0.f, 1.f));
		Cx[i] = FColor(255, 255, 255, FMath::RoundToInt32(255.f * FMath::Clamp(Round * (0.35f + 1.3f * Noise), 0.f, 1.f)));
	}
	PuffTexture->GetPlatformData()->Mips[0].BulkData.Unlock();
	PuffTexture->UpdateResource();
	PuffPlane = Plane;
	PuffMaterial = Soft;
}

UStaticMeshComponent* AWRDirector::AddPuff(USceneComponent* Parent, const FVector& Loc, float Wide, float High, const FLinearColor& Color, float Opacity)
{
	if (!PuffMaterial || !PuffPlane || !PuffTexture) { return nullptr; }
	UStaticMeshComponent* C = AddShape(Parent, PuffPlane, Loc, FRotator::ZeroRotator, FVector(Wide / 100.0, High / 100.0, 1.0), Color, true, false);
	UMaterialInstanceDynamic* Mid = UMaterialInstanceDynamic::Create(PuffMaterial, this);
	Mid->SetTextureParameterValue(TEXT("SlateUI"), PuffTexture);
	Mid->SetScalarParameterValue(TEXT("OpacityFromTexture"), 1.f);
	Mid->SetVectorParameterValue(TEXT("TintColorAndOpacity"), FLinearColor(Color.R, Color.G, Color.B, Opacity));
	C->SetMaterial(0, Mid);
	return C;
}

// ------------------------------------------------------------------ putting people and the car on a stage

void AWRDirector::ApplyStage()
{
	FitToCar(CurStage);
	Hold = NextHold;
	if (PropsAreOld() || (!PropsEvent.IsEmpty() && CurStage != MomentStage)) { ClearSeqProps(); }
	const FWRStageDef& D = Stages[CurStage];
	if (CarRoot)
	{
		CarRoot->SetWorldLocationAndRotation(D.Origin + CarStand(D), Hold.bCar ? FRotator(Hold.CarTilt.Pitch, Hold.CarYaw, Hold.CarTilt.Roll) : FRotator(0, D.CarYaw, 0));
		CarRoot->SetVisibility(ShowsCar(), true);
	}
	PlacePeople();
}

void AWRDirector::PlacePeople()
{
	if (!Game || !Stages.Contains(CurStage)) { return; }
	const FWRStageDef& D = Stages[CurStage];
	if (CarRoot) { CarRoot->SetVisibility(ShowsCar(), true); }
	if (const FSceneLook* Here = SceneLooks.Find(CurStage); Here && Here->Owns.Num() && CarRoot && RealSets.Contains(CurStage))
	{
		// the car they have just taken is one that already stood here
		FitToCar(CurStage);
		CarRoot->SetWorldLocationAndRotation(D.Origin + CarStand(D), FRotator(0, D.CarYaw, 0));
	}

	const TArray<FString> Present = Game->GetPresentCompanions();
	const TArray<FString> Party = Game->GetPartyIds();
	const TArray<FString> All = Game->GetAllCompanionIds();
	const bool bHasCar = ShowsCar() && CarSeats.Num() > 0, bInCar = (D.bSeated && !Hold.bOut) || Hold.bSeated;
	const bool bAtWreck = CurStage == TEXT("bus_wreck") || Game->GetPhase() == TEXT("opening");
	// whoever died here lies here until the others go somewhere else, or another day comes
	const bool bKeepDown = LastPlaceStage == CurStage && (CurCine == TEXT("death") || (RealSets.Contains(CurStage) && FigDownDay == Game->GetDay()));
	if (!bKeepDown) { FigDown.Reset(); }
	FigDownDay = Game->GetDay();
	LastPlaceStage = CurStage;

	auto Seat = [&](USceneComponent* Fig, int32 SeatIndex)
	{
		Fig->AttachToComponent(CarRoot, FAttachmentTransformRules::KeepRelativeTransform);
		Fig->SetRelativeLocationAndRotation((SeatIndex < CarSeats.Num() ? CarSeats[FMath::Max(0, SeatIndex)] : CarSeats.Last() + FVector(24, 0, 9)) + FVector(8, 0, -30), FRotator::ZeroRotator);
		Fig->SetRelativeScale3D(FVector(0.9, 0.9, 0.5));
		Fig->SetVisibility(true, true);
	};
	auto Stand = [&](USceneComponent* Fig, const FVector& Spot)
	{
		// whoever stands there already keeps facing the way they were: the next screen is not a new entrance
		const FVector Want = D.Origin + Spot;
		const bool bSame = Fig->GetAttachParent() == Root && Fig->IsVisible() && FVector::Dist2D(Fig->GetRelativeLocation(), Want) < 2.0;
		const FRotator Keep = bSame ? FRotator(0, Fig->GetRelativeRotation().Yaw, 0) : FRotator::ZeroRotator;
		Fig->AttachToComponent(Root, FAttachmentTransformRules::KeepRelativeTransform);
		Fig->SetRelativeLocationAndRotation(Want, Keep);
		Fig->SetRelativeScale3D(FVector(1.0));
		Fig->SetVisibility(true, true);
		return !bSame;
	};
	auto SpotAt = [&](const FString& Who, int32 i)
	{
		if (Hold.bOut && Hold.Spots.Num() > 1) { return Hold.Spots[1 + FMath::Max(0, Present.IndexOfByKey(Who)) % (Hold.Spots.Num() - 1)]; }
		const int32 k = SpotOf(Who);
		return D.Spots.IsValidIndex(k) ? D.Spots[k] : FVector(200 + 90 * i, -200, 0);
	};

	if (USceneComponent* Pl = IsActing(TEXT("player")) ? nullptr : Figures.FindRef(TEXT("player")).Get())
	{
		if (bInCar && bHasCar) { Seat(Pl, 0); } else { StageReal(TEXT("player"), Pl, Stand(Pl, Hold.bOut && Hold.Spots.Num() ? Hold.Spots[0] : D.PlayerSpot)); }
		PlaceReal(TEXT("player"), Pl, bInCar && bHasCar ? 0 : INDEX_NONE);
		// at the wreck the camera is you: a sixth person out of nowhere would only puzzle
		if (IsRealStage(CurStage) && CurStage == TEXT("bus_wreck")) { Pl->SetVisibility(false, true); }
	}
	// people who belong to another opening are never on the set
	for (const auto& Other : Figures)
	{
		if (Other.Key != TEXT("player") && !All.Contains(Other.Key) && Other.Value) { Other.Value->SetVisibility(false, true); }
	}
	for (int32 i = 0; i < All.Num(); ++i)
	{
		USceneComponent* Fig = Figures.FindRef(All[i]);
		if (!Fig || IsActing(All[i])) { continue; } // a moment has them, dead or alive
		const FSceneLook* Look = IsRealStage(CurStage) ? SceneLooks.Find(CurStage) : nullptr;
		const bool bLeftLying = Look && Look->bPinned && Game->IsPinned(All[i]); // nobody freed them: they are still there while you load the car
		// caught where this place does not show it (under the floor, in a buried bus): only heard, until somebody frees them
		const bool bOutOfSight = Look && RealSets.Contains(CurStage) && ((!Look->bPinned && Game->IsPinned(All[i])) || (Look->Only.Num() && !Look->Only.Contains(All[i])));
		if (bOutOfSight) { Fig->SetVisibility(false, true); continue; }
		if (!Present.Contains(All[i]) && !bLeftLying)
		{
			const bool bFell = !(Look && Look->bNoBodies) && CurCine == TEXT("death") && LastPlaceStage == CurStage && Fig->IsVisible() && Fig->GetAttachParent() == Root && !bInCar;
			if (bFell || FigDown.Contains(All[i]))
			{
				if (!FigDown.Contains(All[i]))
				{
					FigDown.Add(All[i]);
					if (USkeletalMeshComponent* Base = IsRealStage(CurStage) ? RealBase.FindRef(All[i]).Get() : nullptr)
					{
						if (RealSitting.Remove(All[i])) { PoseReal(Base, All[i], false, false, 0.f); }
						LieDead(All[i], Fig, 35.f * i);
					}
					else { Fig->SetRelativeLocationAndRotation(Fig->GetRelativeLocation() + FVector(0, 0, 22), FRotator(86, 35.f * i, 0)); }
				}
			}
			else { Fig->SetVisibility(false, true); }
			continue;
		}
		const int32 PartyIndex = Party.IndexOfByKey(All[i]);
		// At the wreck, whoever has been let in is already sitting in the car; the rest wait by the bus.
		const bool bSit = bHasCar && PartyIndex != INDEX_NONE && (bInCar || bAtWreck) && PartyIndex + 1 <= CarSeats.Num(); // one more than there are seats can be squeezed in
		if (bSit) { Seat(Fig, PartyIndex + 1); }
		else if (bInCar && bHasCar) { Fig->SetVisibility(false, true); continue; } // no seat left: never on the road beside a moving car
		else { const bool bNew = Stand(Fig, SpotAt(All[i], i)); StageReal(All[i], Fig, bNew); }
		PlaceReal(All[i], Fig, bSit ? PartyIndex + 1 : INDEX_NONE);
	}
	if (Hold.bEmpty) { for (const auto& Fig : Figures) { if (Fig.Value && !IsActing(Fig.Key)) { Fig.Value->SetVisibility(false, true); } } }
	// they reached the harbour without you
	if (Game->GetScreen().Result == TEXT("you_stayed")) { if (USceneComponent* Pl = Figures.FindRef(TEXT("player"))) { Pl->SetVisibility(false, true); } }
	UseLook();
}

// ------------------------------------------------------------------ camera, snow, flicker

void AWRDirector::GetShotView(float Time, FVector& OutPos, FRotator& OutRot, float& OutFOV) const
{
	const FWRStageDef* D = Stages.Find(CurStage);
	if (!D || !D->Shots.Num()) { OutPos = FVector(-800, 0, 300); OutRot = FRotator(-10, 0, 0); OutFOV = 60; return; }
	const FWRShot& Sh = *RestShot();
	const FVector Dir = Sh.Look - Sh.Pos;
	FVector Pos = Sh.Pos;
	float FOV = Sh.FOV;
	if (bDeath)
	{
		// slow pull-back and rise
		const float A = FMath::InterpEaseOut(0.f, 1.f, FMath::Clamp(Time / 14.f, 0.f, 1.f), 2.f);
		Pos -= Dir * 0.45f * A;
		Pos.Z += 160.f * A;
	}
	else
	{
		// The camera stands still. Only when the player lingers does it come closer, so slowly that it is felt before it is
		// seen. In front of a frightening choice it does not walk: the lens closes in, and what is behind them comes along.
		const float Late = !FocusId.IsEmpty() ? 0.f : FMath::Max(0.f, Time - Tune(TEXT("cam.wait"), 5.f)), Drift = Tune(TEXT("cam.drift"), 0.f);
		if (bTenseShot) { FOV *= FMath::Lerp(1.f, Tune(TEXT("cam.creep"), 0.8f), FMath::SmoothStep(0.f, 45.f, Late)); }
		else { Pos += Dir * (bEndingLayout ? 0.04f : 0.07f) * Tune(TEXT("cam.push"), 1.f) * FMath::SmoothStep(0.f, 40.f, Late); }
		const FVector Side = FVector::CrossProduct(Dir.GetSafeNormal(), FVector::UpVector);
		Pos += Side * (Drift * 14.f * FMath::Sin(Time * 0.21f)) + FVector(0, 0, Drift * 5.f * FMath::Sin(Time * 0.33f));
	}
	OutPos = D->Origin + Pos;
	OutRot = (D->Origin + Sh.Look - OutPos).Rotation();
	if (bEndingLayout) { OutRot.Yaw += FOV * 0.20f; } else { OutRot.Pitch -= FOV * 0.12f; } // room for the text, also while the lens closes in
	OutFOV = FOV;
	TuneShot(OutPos, OutRot, OutFOV);
}

void AWRDirector::UpdateCamera(float Dt)
{
	// cut through black when the stage changes
	if (FadeState == 1)
	{
		CutFade += Dt / 0.22f;
		if (CutFade >= 1.f)
		{
			CutFade = 1.f; FadeState = 2;
			CurStage = PendingStage; CurShot = PendingShot; CurCine = PendingCine; bTenseShot = bPendingTense;
			ShotTime = 0.f; BlendT = 1.f;
			bDeath = CurCine == TEXT("death"); DeathFade = 0.f;
			ApplyStage();
		}
	}
	else if (FadeState == 2)
	{
		CutFade -= Dt / 0.5f;
		if (CutFade <= 0.f) { CutFade = 0.f; FadeState = 0; }
	}
	if (bDeath) { DeathFade = FMath::Min(0.5f, DeathFade + Dt / 16.f); }

	ShotTime += Dt;
	FVector Pos; FRotator Rot; float FOV = 60.f;
	GetShotView(ShotTime, Pos, Rot, FOV);
	if (BlendT < 1.f)
	{
		BlendT = FMath::Min(1.f, BlendT + Dt / 1.4f);
		const float A = FMath::InterpEaseInOut(0.f, 1.f, BlendT, 2.f);
		Pos = FMath::Lerp(BlendFromPos, Pos, A);
		Rot = FQuat::Slerp(BlendFromRot.Quaternion(), Rot.Quaternion(), A).Rotator();
		FOV = FMath::Lerp(BlendFromFOV, FOV, A);
	}
	const FWRShot* Rest = RestShot();
	float FocusDistance = FMath::Max(150.f, (float)FVector::Dist(Pos, Rest ? Stages[CurStage].Origin + Rest->Look : Pos + Rot.Vector() * 800.f));
	float Aperture = Tune(TEXT("cam.stop"), 8.f); // the trees behind them are as sharp as they are: the player starts to search the picture
	bool bCloseUp = false;
	if (Seq.IsValid()) { Pos = SeqCamPos; Rot = SeqCamRot; FOV = SeqCamFOV; FocusDistance = SeqFocus; Aperture = SeqStop; }
	else if (bMirror)
	{
		// the last look: pulling away from the people left at the bus, seen small in the mirror, lit red
		const FVector O = Stages[TEXT("bus_wreck")].Origin;
		const FVector Group = O + FVector(590, 100, 100);
		const FVector Away = (FVector(0, -350, 0) - FVector(590, 100, 0)).GetSafeNormal();
		Pos = O + FVector(0, -350, 150) + Away * (1500.f + FMath::Min(4200.f, MirrorTime * 150.f));
		Rot = (Group - Pos).Rotation(); Rot.Pitch -= 2.4f; FOV = 28.f; FocusDistance = FVector::Dist(Pos, Group); Aperture = 4.f;
	}
	else if (GetFocusView(Pos, Rot, FOV, FocusDistance)) { bCloseUp = true; Aperture = bTenseShot ? 5.6f : 1.8f; FOV *= Tune(TEXT("cam.close"), 1.f); }
	if (bTenseShot && !bWalking && !Seq.IsValid())
	{
		// a handheld sway when things are tense. Off unless somebody turns it on: an unsteady camera is kept for the moment when somebody loses control
		const float Sway = Tune(TEXT("cam.sway"), 0.f);
		Rot.Pitch += Sway * (0.22f * FMath::Sin(Clock * 1.7f) + 0.12f * FMath::Sin(Clock * 4.3f));
		Rot.Yaw += Sway * (0.25f * FMath::Sin(Clock * 1.3f + 1.f) + 0.1f * FMath::Sin(Clock * 3.7f));
	}
	FOV *= Tune(TEXT("cam.zoom"), 1.f);
	if (bWalking)
	{
		Aperture = 8.f; FocusDistance = 1200.f;
		Pos = SiteOrigin() + FVector(WalkPos.X, WalkPos.Y, 165.f + FMath::Sin(WalkBob) * 3.f);
		Rot = FRotator(WalkPitch, WalkYaw, 0.f);
		FOV = Tune(TEXT("cam.walk"), 82.f);
	}
	if (FaceLineUp(Pos, Rot, FOV, FocusDistance)) { Aperture = 11.f; }
	NoteCut(Pos, Rot, FOV);
	Pos += RideShake() * (IsCabinView() ? 0.15f : 1.f); // in the car the lens rides along with them
	if (Camera)
	{
		Camera->SetActorLocationAndRotation(Pos, Rot);
		if (UCameraComponent* Cam = Camera->GetCameraComponent())
		{
			Cam->SetFieldOfView(FOV);
			if (UCineCameraComponent* Cine = Cast<UCineCameraComponent>(Cam))
			{
				Cine->FocusSettings.ManualFocusDistance = FocusDistance;
				Cine->PostProcessSettings.MotionBlurAmount = PictureBlur();
				Cine->CurrentAperture = Aperture;
			}
		}
		AimFaceKey(bCloseUp && !bWalking);
		AimRealKey(); // after the camera: a light that is one frame late flashes on every cut
	}
}

void AWRDirector::UpdateSnow(float Dt)
{
	if (!SnowFlakes.Num() || !Camera) { return; }
	SnowAmount = FMath::FInterpTo(SnowAmount, SnowTarget, Dt, 0.8f);
	FogDensity = FMath::FInterpTo(FogDensity, FogTarget, Dt, 0.8f);
	const FVector CamPos = Camera->GetActorLocation();
	const FSceneLook* Within = !bRealIntro && IsRealStage(CurStage) ? SceneLooks.Find(CurStage) : nullptr;
	// the thick air of the blizzard is outside: with the lens in a room it stays as the scene asks for, from one frame to the next, so that a cut is a cut
	FBox House(ForceInit); // all its rooms together: under a hole in the roof is still inside
	if (Within) { for (const FBox& Room : Within->Dry) { House += Room; } }
	if (Seq.IsValid() || ShowsEnding()) { for (const FBox& Room : SnowDry) { House += Room; } }
	bool bRoom = House.IsValid && House.IsInside(CamPos);
	if (const USceneComponent* Bus = Seq.IsValid() ? SnowBus.Get() : nullptr)
	{
		const FVector In = Bus->GetComponentTransform().InverseTransformPosition(CamPos);
		bRoom |= FMath::Abs(In.X) < 575.f && FMath::Abs(In.Y) < 140.f && In.Z > 0.f && In.Z < 300.f;
	}
	if (bWalking) { for (const FBox& Room : WalkDry) { bRoom |= Room.IsInside(CamPos); } }
	LensIn = bWalking ? FMath::FInterpTo(LensIn, bRoom ? 1.f : 0.f, Dt, 4.f) : bRoom ? 1.f : 0.f; // a cut is a cut, but a door is walked through
	// when the wind dies because something is wrong, the air closes in from all sides
	if (Fog) { Fog->SetFogDensity(FogDensity * (bLookReal ? 1.6f * FMath::Lerp(3.f * Tune(TEXT("look.storm"), 1.f) * (1.f + 0.9f * Calm), 1.f, LensIn) : 1.f) * Tune(TEXT("look.fog"), 1.f)); }
	FLinearColor Outside = (bWalking ? WalkHaze * Tune(TEXT("look.haze"), 1.f) : AirHaze * (bOwnHaze ? 0.36f : 0.4f) * Tune(TEXT("look.haze"), 1.f)) * (1.f - 0.3f * Calm); // less than the 2.2 above: now the near air shines too
	Outside = FMath::Lerp(Outside, FLinearColor(0.15f, 0.165f, 0.195f) * (Tune(TEXT("look.haze"), 1.f) * (1.f - 0.3f * Calm)), DayNow);
	// driven snow catches what light there is: outside it stands paler than the night, so that the ground runs out into it instead of ending at an edge. A scene with a haze of its own keeps it
	if (Fog && !bWalking) { Fog->SetFogInscatteringColor(FMath::Lerp(AirHaze * (bLookReal && !bRoom && !bOwnHaze ? 2.2f * Tune(TEXT("look.haze"), 1.f) : 1.f), Outside, DayNow)); }
	const bool bNewStorm = TickStorm(Dt, bRoom, Outside);
	TickPicture(Dt, bRoom, Outside);
	// that colour only counts beyond the reach of the volumetric fog, 90 m. Nearer than that the air has to be told to shine
	// itself, or thick air is only dark air: five times the density makes the two meet (density / 1000 / 2 against 1 / 10000)
	if (Fog) { Fog->SetVolumetricFogEmissive(bNewStorm ? Outside * ((1.f - LensIn) * Fog->FogDensity * 5.f * Tune(TEXT("look.near"), 1.f)) : FLinearColor::Black); }
	if (bNewStorm)
	{
		if (Fog && !bWalking && !bRoom) { Fog->SetFogInscatteringColor(Outside); } // the same on both sides of the 90 m
		if (LastActive != 0) { for (UStaticMeshComponent* C : SnowFlakes) { C->SetWorldLocation(FVector(0, 0, -10000)); } for (UStaticMeshComponent* C : SoftFlakes) { C->SetWorldLocation(FVector(0, 0, -10000)); } }
		LastActive = 0;
		return;
	}

	// on the move the snow has to come at least as fast as the ground (1300 a second; the box it flies in is 0.55 of the size, and so is its pace)
	FVector Wind(-90.f - 260.f * SnowAmount - (bSeqScroll && bLookReal ? 2500.f : CurStage == TEXT("car_interior") && !IsParked() ? 900.f : 0.f), 40.f, 0.f);
	Wind *= Tune(TEXT("look.blow"), 1.f);
	if (Seq.IsValid()) { Wind += SnowRun / (bLookReal ? 0.55f : 1.f); } // the lens rides in something
	const USceneComponent* Dry = Seq.IsValid() ? SnowBus.Get() : nullptr; // no snow falls inside the bus
	const int32 Active = FMath::RoundToInt32((bLookReal ? Flakes.Num() : FMath::Min(360, Flakes.Num())) * FMath::Clamp(SnowAmount * Tune(TEXT("look.snow"), 1.f), 0.f, 1.f));
	const bool bSoft = bLookReal && SoftFlakes.Num() == Flakes.Num();
	const bool bSnowParked = Active == LastActive && bSoft == bSoftSnow;
	LastActive = Active;
	if (bSoft != bSoftSnow)
	{
		for (UStaticMeshComponent* C : (bSoftSnow ? SoftFlakes : SnowFlakes)) { C->SetWorldLocation(FVector(0, 0, -10000)); }
		bSoftSnow = bSoft;
	}

	// every twelfth flies close to the lens, big and out of focus. Never in a car or indoors, and not on foot, where the player looks all round
	const float NearSize = bSoft && !Dry && !SnowDry.Num() && !bWalking && (Seq.IsValid() || CurStage != TEXT("car_interior")) ? Tune(TEXT("look.flakes"), 1.f) : 0.f;
	for (int32 i = 0; i < Flakes.Num(); ++i)
	{
		FFlake& F = Flakes[i];
		const bool bNear = bSoft && i % 12 == 0;
		const float BoxScale = bNear ? 0.2f : bLookReal ? 0.55f : 1.f; // how large the box is that it flies in
		F.Offset += (Wind + FVector(0, 0, -F.Speed)) * Dt * (bNear ? 0.55f / 0.2f : 1.f); // as fast as the others, through a smaller box
		if (F.Offset.Z < -500) { F.Offset.Z += 1400; }
		if (F.Offset.X < -1400) { F.Offset.X += 2800; } else if (F.Offset.X > 1400) { F.Offset.X -= 2800; }
		if (F.Offset.Y < -1400) { F.Offset.Y += 2800; } else if (F.Offset.Y > 1400) { F.Offset.Y -= 2800; }
		FVector P = i < Active ? CamPos + F.Offset * BoxScale : FVector(0, 0, -10000);
		if (Dry)
		{
			const FVector In = Dry->GetComponentTransform().InverseTransformPosition(P);
			if (FMath::Abs(In.X) < 575.f && FMath::Abs(In.Y) < 140.f && In.Z > 0.f && In.Z < 300.f) { P = FVector(0, 0, -10000); }
		}
		if (Within) { for (const FBox& Room : Within->Dry) { if (Room.IsInside(P)) { P = FVector(0, 0, -10000); break; } } }
		if (Seq.IsValid() || ShowsEnding()) { for (const FBox& Room : SnowDry) { if (Room.IsInside(P)) { P = FVector(0, 0, -10000); break; } } }
		if (bSoft && i < Active && P.Z > -9000.f)
		{
			// nothing right in front of the lens; further off, small, and longer the faster it goes past
			const FVector To = CamPos - P, Go = (Wind + FVector(0, 0, -F.Speed)) * 0.55f;
			const float Size = (bRealStorm ? 0.024f : 0.021f) * (0.7f + 0.6f * FMath::Frac(i * 0.618f)) * (bNear ? 3.f * NearSize * FMath::SmoothStep(45.f, 120.f, (float)To.Size()) : FMath::SmoothStep(110.f, 260.f, (float)To.Size()));
			if (Size < 0.001f) { P = FVector(0, 0, -10000); }
			else { SoftFlakes[i]->SetWorldScale3D(FVector(Size * (1.f + (float)Go.Size() / 260.f), Size, 1.f)); SoftFlakes[i]->SetWorldRotation(FRotationMatrix::MakeFromZX(To, Go).Rotator()); }
		}
		if (i < Active || !bSnowParked) { (bSoft ? SoftFlakes : SnowFlakes)[i]->SetWorldLocation(P); }
	}
}

void AWRDirector::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!Game || !Data.IsValid()) { return; }
	TickDebug(DeltaSeconds);
	TickScript(DeltaSeconds);
	const float Dt = bFrozen ? 0.f : FMath::Min(DeltaSeconds, 0.1f);
	Clock += Dt;

	if (!bInputSet)
	{
		APlayerController* PC = GetWorld()->GetFirstPlayerController();
		if (PC && PC->PlayerInput)
		{
			FInputModeGameAndUI Mode;
			Mode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
			Mode.SetHideCursorDuringCapture(false);
			PC->SetInputMode(Mode);
			PC->bShowMouseCursor = true;
			bInputSet = true;
		}
	}
	if (bWalking && !DebugPanel.IsValid()) { TickWalk(Dt); } // the light does not run out while the debug menu is open
	TickCine(Dt);
	UpdateCamera(Dt);
	if (!bWalking) { TickFigures(Dt); } // on a walk TickWalk moves whoever came along
	TickHolds();
	TickCabin(Dt);
	TickDay(Dt);
	UpdateSnow(Dt);

	const float Fires = Tune(TEXT("look.fire"), 1.f);
	for (int32 i = 0; i < FlickerLights.Num(); ++i)
	{
		if (UPointLightComponent* L = FlickerLights[i])
		{
			const float N = 0.78f + 0.14f * FMath::Sin(Clock * 9.1f + i * 1.7f) + 0.10f * FMath::Sin(Clock * 23.3f + i * 4.1f) + 0.06f * FMath::Sin(Clock * 41.f + i);
			L->SetIntensity(FlickerBase[i] * N * Fires);
		}
	}
	for (const FAlive& A : Alive)
	{
		if (USceneComponent* Part = A.Part.Get())
		{
			const float W = FMath::Sin(2.f * PI * Clock / A.Every + A.Phase);
			Part->SetRelativeRotation(FRotator(A.Rest.Pitch + A.Swing.Pitch * W, A.Rest.Yaw + A.Swing.Yaw * W, A.Rest.Roll + A.Swing.Roll * W));
			continue;
		}
		// the same trembling as in the intros (InLevelAt), and now and then a lamp that nearly goes out
		const float N = 0.5f + 0.23f * FMath::Sin(Clock * 9.1f + A.Phase) + 0.17f * FMath::Sin(Clock * 23.3f + A.Phase * 2.4f) + 0.10f * FMath::Sin(Clock * 41.f + A.Phase * 0.6f);
		float V = FMath::Max(0.f, 1.f - A.Flicker * N);
		const float Since = A.Stutter > 0.f ? FMath::Fmod(Clock + A.Phase * 3.1f, A.Stutter) : 1.f;
		if (Since < 0.45f) { V *= FMath::Sin(Since * 71.f) > 0.f ? 0.15f : 0.8f; }
		if (A.Blink > 0.f)
		{
			// a bulb that warms up and dies away, dark for the other half
			const float P = FMath::Fmod(Clock + A.Phase, A.Blink) / A.Blink;
			V *= FMath::SmoothStep(0.f, 0.14f, P) * (1.f - FMath::SmoothStep(0.46f, 0.64f, P));
			if (A.Ends.Contains(LastChoice)) { V = 0.f; }
		}
		if (ULightComponent* L = A.Light.Get()) { L->SetIntensity(A.Full * V); }
		if (UMaterialInstanceDynamic* Mid = A.Glow.Get()) { Mid->SetVectorParameterValue(TEXT("Color"), A.Color * V); }
	}
	if (HazardLight) { HazardLight->SetIntensity(FMath::Fmod(Clock, 1.1f) < 0.5f ? 5.f : 0.f); }
	if (RealHazard)
	{
		// the bulb warms up and dies away
		const float P = FMath::Fmod(Clock, 1.1f);
		RealHazard->SetIntensity(2.6f * FMath::SmoothStep(0.f, 0.18f, P) * (1.f - FMath::SmoothStep(0.5f, 0.7f, P)));
	}

	TickScene(Dt);
	TuneLight();
	if (CurStage == TEXT("car_interior") && IsRealStage(CurStage) && !bRealIntro) { if (bSeqScroll || (!Seq.IsValid() && !IsParked())) { ScrollScene(Dt); } }
	else if (bSeqScroll && bLookReal) { ScrollReal(Dt); }
	else if ((CurStage == TEXT("car_interior") && !Seq.IsValid() && !IsParked()) || bSeqScroll)
	{
		for (USceneComponent* G : Scrollers)
		{
			FVector P = G->GetRelativeLocation();
			P.X -= 1300.f * Dt;
			if (P.X < -6500.f) { P.X += 13000.f; }
			G->SetRelativeLocation(P);
		}
	}

	// ----- automation for the launch check: -WRAutoSteps=N -WRShotAt=sec -WRShotName=name -WRQuitAt=sec
	if ((AutoSteps > 0 || !AutoEvent.IsEmpty()) && !bAutoStepped && Clock > 2.f)
	{
		bAutoStepped = true;
		for (int32 i = 0; i < AutoSteps && Game->GetScreen().Type != EWRScreenType::Ending; ++i) { Game->AutoStep(AutoPolicy); }
		// -WRAutoWalk=...: carry on to the next stop where there is a site to walk
		for (int32 i = 0; !AutoWalkMode.IsEmpty() && i < 600 && Game->GetScreen().Type != EWRScreenType::Ending && Game->GetScreen().Type != EWRScreenType::Scavenge; ++i) { Game->AutoStep(AutoPolicy); }
		// -WRAutoEvent=n_headlights: carry on until that event comes up, then let its staged intro play
		bool bFoundEvent = false;
		for (int32 i = 0; !AutoEvent.IsEmpty() && i < 900 && Game->GetScreen().Type != EWRScreenType::Ending; ++i)
		{
			// -WRAutoEvent=mirror stops on the last look back at the wreck
			if (AutoEvent == TEXT("mirror") && Game->GetScreen().Title == TEXT("The last look")) { break; }
			if (Game->GetSeenEvents().Num() && Game->GetSeenEvents().Last() == AutoEvent && Game->GetScreen().Choices.Num() > 1) { bFoundEvent = true; break; }
			Game->AutoStep(AutoPolicy);
		}
		if (bFoundEvent)
		{
			PendingEvent = AutoEvent;
			PrepareStopSet(AutoEvent);
			Seq = BuildEventIntro(AutoEvent);
			NextHold = Seq.IsValid() ? Seq->During : FWRHold();
			SeqTime = 0.f;
			UE_LOG(LogWhiteout, Display, TEXT("Reached event '%s'; staged intro %s."), *AutoEvent, Seq.IsValid() ? *Seq->Name : TEXT("(none)"));
		}
		else if (AutoEvent == TEXT("mirror") || AutoEvent == TEXT("ending")) { UE_LOG(LogWhiteout, Display, TEXT("Reached event %s."), *AutoEvent); }
		else if (!AutoEvent.IsEmpty()) { UE_LOG(LogWhiteout, Warning, TEXT("Event '%s' did not come up on this seed."), *AutoEvent); }
		OnScreenChanged(true);
		UE_LOG(LogWhiteout, Display, TEXT("Auto-played %d steps. Now on '%s' (stage '%s', day %d)."), AutoSteps, *Game->GetScreen().Title, *Game->GetScreen().Stage, Game->GetDay());
	}
	if (bAutoStepped && !AutoWalkMode.IsEmpty() && AutoWalkStage == 0 && Clock > 4.f && Game->GetScreen().Type == EWRScreenType::Scavenge)
	{
		AutoWalkStage = 1;
		BeginWalk();
	}
	if (AutoShots.IsValidIndex(AutoShotIndex) && Clock > AutoShots[AutoShotIndex])
	{
		++AutoShotIndex;
		const FString Path = FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Screenshots"), FString::Printf(TEXT("%s_%d.png"), AutoShotName.IsEmpty() ? TEXT("shot") : *AutoShotName, AutoShotIndex));
		static const bool bPlain = FString(FCommandLine::Get()).Contains(TEXT("-WRFaces="));
		FScreenshotRequest::RequestScreenshot(Path, !bPlain, false);
		UE_LOG(LogWhiteout, Display, TEXT("Screenshot requested: %s"), *Path);
	}
	// -WRFilm: every frame as a picture, subtitles and fades included (-dumpmovie leaves those out). Use with -benchmark -fps=24
	static const bool bFilm = FParse::Param(FCommandLine::Get(), TEXT("WRFilm"));
	if (bFilm)
	{
		static int32 Frame = 0;
		FScreenshotRequest::RequestScreenshot(FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Screenshots"), TEXT("WindowsEditor"), FString::Printf(TEXT("MovieFrame%05d.png"), Frame++)), true, false);
	}
	if (AutoShotAt > 0.f && !bAutoShot && Clock > AutoShotAt)
	{
		bAutoShot = true;
		const FString Name = AutoShotName.IsEmpty() ? FString(TEXT("WhiteoutRoad")) : AutoShotName;
		const FString Path = FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Screenshots"), Name + TEXT(".png"));
		FScreenshotRequest::RequestScreenshot(Path, true, false);
		UE_LOG(LogWhiteout, Display, TEXT("Screenshot requested: %s"), *Path);
	}
	if (AutoQuitAt > 0.f && Clock > AutoQuitAt)
	{
		AutoQuitAt = -1.f;
		UE_LOG(LogWhiteout, Display, TEXT("Auto-quit."));
		FPlatformMisc::RequestExit(false);
	}
}
