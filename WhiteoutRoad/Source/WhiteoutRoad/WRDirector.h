#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/PlayerController.h"
#include "WRGame.h"
#include "WRLines.h"
#include "WRDirector.generated.h"

class UStaticMesh;
class UMaterialInterface;
class UMaterialInstanceDynamic;
class UStaticMeshComponent;
class UInstancedStaticMeshComponent;
class UPointLightComponent;
class USpotLightComponent;
class UDirectionalLightComponent;
class UExponentialHeightFogComponent;
class ACameraActor;
class SWRHud;
class USkeletalMeshComponent;
class UWRAudio;

/** A staged sequence: a big moment acted out in 3D for 10 to 30 seconds. All positions are world space. */
struct FWRSeqCam { float T = 0.f; FVector P0, P1, L0, L1; float FOV0 = 50.f, FOV1 = 50.f, Roll0 = 0.f, Roll1 = 0.f, Shake = 0.f; /** Centimetres to what is sharp. */ float Focus = 1500.f; /** Positions are measured from the party's car and move with it. */ bool bOnCar = false; };
struct FWRSeqMove { float T0 = 0.f, T1 = 1.f; TWeakObjectPtr<USceneComponent> Comp; FVector A, B; FRotator RA, RB; };
struct FWRSeqCue { float T = 0.f; TFunction<void()> Fn; bool bSound = false; bool bDone = false; };
struct FWRSeqSub { float T0 = 0.f, T1 = 1.f; FWRLine Line; bool bStarted = false; /** A sound file of its own instead of the recorded line. */ FString File; };
struct FWRSeqFade { float T0 = 0.f, T1 = 1.f, A0 = 0.f, A1 = 0.f; };
/** One camera set-up on a stage, relative to the stage origin. The camera pushes slowly from Pos towards Look. */
struct FWRShot
{
	FVector Pos = FVector::ZeroVector;
	FVector Look = FVector::ZeroVector;
	float FOV = 60.f;
};

/** What a moment (WRMoments.cpp) changes about the set while it plays and while its text is read, until the next choice. */
struct FWRHold
{
	/** The stage, when it is not the screen's own. */
	FString Stage;
	/** The party sits in the car although this stage has them on their feet. */
	bool bSeated = false;
	/** There is nobody left on the set. */
	bool bEmpty = false;
	/** Whoever has a seat has got up from it. */
	bool bAlarm = false;
	/** When nobody speaks they look at LookAt; bLookOut: away from it. */
	bool bLook = false, bLookOut = false;
	FVector LookAt = FVector::ZeroVector;
	/** On the driving stage: 1 on the road whatever the hour, -1 standing still. */
	int32 Drive = 0;
	/** Where the car stands, relative to the stage. */
	bool bCar = false;
	FVector CarAt = FVector::ZeroVector;
	float CarYaw = 0.f;
	FRotator CarTilt = FRotator::ZeroRotator;
	/** The camera, instead of the stage's. */
	bool bShot = false;
	FWRShot Shot;
	/** Strangers stand close round the car: nobody inside is filmed from out there. */
	bool bMen = false;
	bool IsSet() const { return !Stage.IsEmpty() || bSeated || bEmpty || bAlarm || bLook || Drive != 0 || bCar || bShot || bMen; }
};

struct FWRSequence
{
	FString Name;
	float Length = 10.f;
	/** Props built for the sequence stay on the set afterwards (the raiders' cars during the raid) until the event is over. */
	bool bKeepProps = false;
	/** The text of the screen behind the sequence was shown as its subtitles, so it is not played again. */
	bool bTextShown = false;
	/** The set during the sequence, and after it. */
	FWRHold During, After;
	TArray<FWRSeqCam> Cams;
	TArray<FWRSeqMove> Moves;
	TArray<FWRSeqCue> Cues;
	TArray<FWRSeqSub> Subs;
	TArray<FWRSeqFade> Fades;
	/** Anything that has to be worked out every frame from the time in the sequence. */
	TFunction<void(float)> Tick;
};

/** How an intro puts the parts of its set on its timeline. A stage has none. See BuildSet in WRIntro.cpp. */
struct FWRSetHooks
{
	/** A part with "on" or "off". */
	TFunction<void(USceneComponent*, const FWRJ&)> Switch;
	/** A vehicle that drives: the vehicle, its "ride", where it starts, which way it faces. */
	TFunction<void(USceneComponent*, const FWRJ&, const FVector&, float)> Ride;
	/** A part that moves in the wind: at rest, and how far it swings. */
	TFunction<void(USceneComponent*, const FRotator&, const FRotator&)> Sway;
};

/** One label floating over something that can be picked up. Screen is in viewport pixels. */
struct FWRWalkLabel
{
	FVector2D Screen = FVector2D::ZeroVector;
	FString Text;
	float Alpha = 1.f;
};

/** Everything the HUD draws while the player is out of the car on foot. Refreshed every frame. */
struct FWRWalkHud
{
	float TimeLeft = 0.f, TimeTotal = 1.f;
	int32 Carried = 0, CarryLimit = 0;
	FString CarriedText, Prompt, SiteLabel, Hint;
	TArray<FWRWalkLabel> Labels;
};

/** Where things stand on one stage. */
struct FWRStageDef
{
	FVector Origin = FVector::ZeroVector;
	FVector CarPos = FVector::ZeroVector;
	float CarYaw = 0.f;
	/** True: everyone sits in the car. False: they stand at Spots. */
	bool bSeated = false;
	FVector PlayerSpot = FVector::ZeroVector;
	TArray<FVector> Spots;
	TArray<FWRShot> Shots;
};

/**
 * Owns the run, builds the whole world out of basic shapes at runtime (no map or asset authoring),
 * moves the camera from shot to shot and hosts the HUD.
 */
UCLASS()
class WHITEOUTROAD_API AWRDirector : public AActor
{
	GENERATED_BODY()

public:
	AWRDirector();
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void Tick(float DeltaSeconds) override;

	UWRGame* GetGame() const { return Game; }

	// Inputs from the HUD.
	void Choose(const FString& Id);
	void PickPeople(const TArray<FString>& Ids);
	void GiveRations(const TMap<FString, FString>& Levels);
	void NewRun();

	// The start screen (WRMenu.cpp).
	/** The menu is up: the run behind it is only a backdrop. */
	bool IsMenu() const { return bMenu; }
	/** Leaves the run, finished or not, and goes back to the menu. */
	void OpenMenu();
	/** Starts a run with an unlocked opening. */
	void StartRun(const FString& OpeningId);
	void StartRandomRun();
	const FWRProfile& GetProfile() const { return Profile; }
	/** What the run that just ended unlocked. */
	const TArray<FString>& GetNewlyUnlocked() const { return NewlyUnlocked; }

	// Hands-on scavenging: the player walks the site in first person.
	/** Leaves the car and starts the walk. Only does something on a scavenge screen. */
	void BeginWalk();
	bool IsWalking() const { return bWalking; }
	const FWRWalkHud& GetWalkHud() const { return WalkHud; }

	/** 0 = clear, 1 = black. Read by the HUD every frame. */
	float GetFadeAlpha() const { return FMath::Clamp(FMath::Max(FMath::Max(CutFade, DeathFade), FMath::Max(FMath::Max(CardBlack, SeqFade), EndingBlack)), 0.f, 1.f); }

	// ----- the cinematic layer (WRCine.cpp)
	UWRAudio* GetAudio() const { return Audio; }
	/** The HUD starts a subtitle line: plays its voice file if there is one and aims the camera. Returns the voice length, 0 if silent. */
	float StartLine(const FWRLine& Line);
	/** The text of the screen has finished. */
	void EndLines();
	/** Lower-case short name -> companion id, for working out who speaks. */
	const TMap<FString, FString>& GetNameMap() const { return NameToId; }
	FString GetSpeakerLabel(const FString& SpeakerId) const;
	FLinearColor GetSpeakerColor(const FString& SpeakerId) const;
	/** A title card or a staged sequence is on screen: the HUD waits. */
	bool IsBusy() const { return CardTime >= 0.f || Seq.IsValid(); }
	bool IsSequencePlaying() const { return Seq.IsValid(); }
	FString GetCardText() const { return CardText; }
	float GetCardAlpha() const;
	/** 0 = no bars, 1 = full 2.39:1 letterbox. */
	float GetLetterbox() const { return Letterbox; }
	bool IsMirrorShot() const { return bMirror && !Seq.IsValid(); }
	FString GetSeqSubtitle() const;
	/** True once, right after a sequence that already showed the screen's text. */
	bool ConsumeTextShown() { const bool b = bTextShown; bTextShown = false; return b; }
	/** The ending shows its ledger and epilogues one block at a time; the HUD says which block is up. */
	void OnEndingReveal(int32 Block);
	void SkipSequence();

private:
	UPROPERTY(Transient) TObjectPtr<UWRGame> Game;

	// the start screen and the profile (WRMenu.cpp)
	FWRProfile Profile;
	FString SavePath;
	/** The opening of the next run, and the set behind the menu. */
	FString MenuOpening = TEXT("wreck");
	TArray<FString> NewlyUnlocked;
	bool bMenu = false, bSaveRuns = true, bRecorded = false;
	void InitProfile();
	void ShowMenuBackdrop();
	void RecordRun();

	UPROPERTY(Transient) TObjectPtr<UWRAudio> Audio;
	UPROPERTY(Transient) TArray<TObjectPtr<USceneComponent>> SeqParts;
	UPROPERTY(Transient) TArray<TObjectPtr<USceneComponent>> Wipers;

	// cinematic state
	TMap<FString, FString> NameToId;
	TMap<FString, FLinearColor> CoatOf;
	TSet<FString> FigDown, FigHurt;
	FString FocusId, LastPlaceStage;
	FString CardText;
	float CardTime = -1.f, CardBlack = 0.f;
	float Letterbox = 0.f, SeqFade = 0.f, EndingBlack = 0.f, EndingBlackTarget = 0.f;
	int32 LastDay = -1, ShotFlip = 0;
	FString LastPhase, LastCardTitle, PendingEvent, PropsEvent;
	bool bMirror = false, bTextShown = false, bCaptureSeq = false, bSeqScroll = false, bTense = false, bNoIntro = false;
	float MirrorTime = 0.f, StepClock = 0.f;
	TSharedPtr<FWRSequence> Seq;

	// art slots (WRArt.cpp)
	TMap<FString, FString> ArtPaths;
	UPROPERTY(Transient) TMap<FString, TObjectPtr<UObject>> ArtCache;
	UPROPERTY(Transient) TArray<TObjectPtr<AActor>> ArtActors;
	TArray<FString> ArtMissing;
	bool bArtLoaded = false;
	int32 ArtUsed = 0;
	void LoadArt();
	void ReportArt();
	/** The asset art.json names for the slot, or null: then the caller builds the basic-shape stand-in. */
	UObject* ArtAsset(const FString& Slot);
	UStaticMeshComponent* PlaceArtMesh(USceneComponent* Parent, const FString& Slot, const FVector& Loc, const FRotator& Rot, float TargetSize, bool bByHeight);
	bool DressFigure(USceneComponent* Figure, const FString& Slot);
	void ApplyArtSurface(UStaticMeshComponent* Comp, const FString& Slot, float Tiling);

	// the realistic look of the wreck (WRWreck.cpp). Only that scene has one; see UseLook.
	FWRJ WreckArt, WreckPeople;
	/** Everything the realistic wreck needs is on this machine and it is switched on. */
	bool bRealWreck = false;
	/** It is on show now. */
	bool bLookReal = false;
	UPROPERTY(Transient) TMap<FString, TObjectPtr<USkeletalMeshComponent>> RealBase;
	UPROPERTY(Transient) TObjectPtr<USceneComponent> RealCar;
	UPROPERTY(Transient) TObjectPtr<USceneComponent> RealStage;
	UPROPERTY(Transient) TObjectPtr<USceneComponent> RealBus;
	UPROPERTY(Transient) TObjectPtr<UPointLightComponent> RealHazard;
	UPROPERTY(Transient) TObjectPtr<UDirectionalLightComponent> RealFill;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> FrostMat;
	UPROPERTY(Transient) TArray<TObjectPtr<USceneComponent>> RealScrollers;
	/** The bus of the crash sequence: no snow falls inside it. */
	TWeakObjectPtr<USceneComponent> SnowBus;
	TArray<FVector> RealSeats;
	FString RealCarId;
	TSet<FString> RealSitting;
	void InitRealWreck();
	void ReadyRealWreck();
	void JumpSequence();
	/** Somebody getting out of the bus: a movement out of the windscreen, then an unsteady walk to their place in the ring. */
	struct FRealLeaver { FString Who; FString Move; bool bMirror = false; float T0 = 0.f, Rate = 1.f; /** Which way out of the windscreen, in degrees, so that nobody ends up where somebody else stands. */ float Angle = 0.f; FVector Spot; float WalkSpeed = 100.f, ClipSpeed = 130.f; bool bSet = false; };
	TArray<FRealLeaver> RealLeavers;
	TMap<FString, TSharedPtr<struct FWRMove, ESPMode::ThreadSafe>> RealMoves;
	void AddLeaver(const FString& Who, const FString& Move, float T0, float Rate, bool bSwap, float Side, float Pace);
	void TickLeavers(float T);
	void EndLeavers();
	/** Where the broken windscreen is, on the snow, pointing out of the bus. */
	FTransform RealExit() const;
	void BuildRealSnow(USceneComponent* Parent, const FWRStageDef& D);
	void BuildRealStage();
	void BuildRealFigures();
	void BuildRealCar(const FString& CarId);
	void UseLook();
	/** Moonlight of the other scenes, put back when the wreck is left. */
	float MoonKept = -1.f;
	void PlaceReal(const FString& Who, USceneComponent* Fig, int32 Seat);
	void ScrollReal(float Dt);

	// the realistic look of the playable scenes, described in data/scenes.json (WRScenes.cpp)
	/** How one of those scenes is lit, and where people sit down in it. */
	struct FSceneLook
	{
		float Moon = 0.13f, Exposure = 0.9f, FillIntensity = 1.7f, Lamps = 1.f, Cabin = 1.f, ScrollSpeed = 0.f, ScrollSpan = 0.f;
		FRotator Fill = FRotator(-26, 78, 0);
		bool bLampShadows = false;
		/** Spot number -> how high the seat is, and which way they face. */
		TMap<int32, FVector2D> Sits;
		/** Where somebody lies who is caught under something, until they are freed. */
		bool bPinned = false;
		FVector PinnedAt = FVector::ZeroVector;
		float PinnedYaw = 0.f;
	};
	struct FCarLamp { TWeakObjectPtr<UPointLightComponent> Light; float Base = 0.f; bool bCabin = false; bool bShadow = false; };
	struct FEmber { TWeakObjectPtr<UStaticMeshComponent> Dot; FVector From; float Phase = 0.f, Life = 1.f; };
	FWRJ ScenesData;
	TMap<FString, FSceneLook> SceneLooks;
	TMap<FString, FString> OpeningStages;
	TArray<FCarLamp> CarLamps;
	TArray<FEmber> Embers;
	TWeakObjectPtr<USceneComponent> CarLampsOf;
	/** The scenes that are built with the realistic look. */
	UPROPERTY(Transient) TMap<FString, TObjectPtr<USceneComponent>> RealSets;
	UPROPERTY(Transient) TArray<TObjectPtr<USceneComponent>> SceneScrollers;
	UPROPERTY(Transient) TArray<TObjectPtr<USceneComponent>> FlameCards;
	UPROPERTY(Transient) TObjectPtr<UDirectionalLightComponent> SceneFill;
	UPROPERTY(Transient) TObjectPtr<UMaterialInterface> FlameMat;
	UPROPERTY(Transient) TObjectPtr<UStaticMesh> FlameCard;
	/** Where the car stands. A real one longer than a van stands further back, so that its front, and not its middle, stays clear of the people. */
	FVector CarStand(const FWRStageDef& D) const;
	/** Sleeping in the car: it stands still, with its lamps off. */
	bool IsParked() const;
	bool IsRealStage(const FString& Stage) const { return Stage == TEXT("bus_wreck") ? bRealWreck : RealSets.Contains(Stage); }
	void InitRealScenes();
	void BuildRealScenes();
	void BuildRealScene(const FString& Stage, const FWRJ& J);
	void BuildSceneSnow(USceneComponent* Parent, const FWRJ& J, const FWRStageDef& D);
	void BuildSceneFire(USceneComponent* Parent, const FWRJ& J);
	void MakeFlame();
	void ShowRealScene(bool bReal);
	void SetCarLamps(const FSceneLook& Look);
	void TickScene(float Dt);
	void ScrollScene(float Dt);
	/** Sits somebody down at their spot if the scene has a seat there. */
	bool LieAtSpot(const FString& Who, USceneComponent* Fig);
	bool SitAtSpot(const FString& Who, USceneComponent* Fig, const USkeletalMeshComponent* Base);
	USceneComponent* AddSeqVehicle(bool bReal, const TCHAR* RealId, const FVector& Loc, float Yaw, const FLinearColor& Color, float Candelas);

	// the acted moments (WRMoments.cpp)
	/** Who acts in the moment on the set now, and what they do. Null: none. */
	TSharedPtr<struct FWRMoment> Moment;
	FString MomentStage;
	/** The choice has been made and acted out: the next click ends the moment. */
	bool bMomentOver = false;
	/** What the moment changes about the set now, and what is to come once the picture has changed. */
	FWRHold Hold, NextHold;
	struct FMoPlayer* AddPlayer(bool bReal, const FString& Name, const TCHAR* RealId, const TCHAR* Slot, const FVector& Loc, float Yaw, const FLinearColor& Coat, float Scale);
	struct FMoPlayer* BorrowPlayer(const FString& Who);
	void ReadyPlayer(struct FMoPlayer& P, const FString& RealId);
	void GiveBack(struct FMoPlayer& P);
	/** Somebody of the party is acting: nothing else moves them. */
	bool IsActing(const FString& Who) const;
	void StartMoment(const FString& EventId, const FString& Stage);
	void SettleMoment();
	void EndMoment();
	void TickMoment(float Dt);
	void HoldProp(struct FMoPlayer* P, int32 Kind, float From = -1.e6f, float DropT = 1.e6f, const FVector& DropAt = FVector::ZeroVector, float DropYaw = 0.f);
	FTransform CarPlace(const FString& Stage) const;
	void MeasureCar(bool bReal, float& Front, float& Back, FVector& Driver, bool& bTall) const;
	float DriveAway(FWRSequence& S, USceneComponent* Car, float T, const FVector& From, const FVector& Along, float Turn);
	TArray<FString> PartyOnFeet() const;
	FString WhoFell() const;
	UMaterialInterface* RealMaterial(const FWRJ& M);
	USkeletalMeshComponent* AddRealPerson(USceneComponent* Parent, const FString& Who, float Phase);
	void PoseReal(USkeletalMeshComponent* Base, const FString& Who, bool bSit, bool bDrive, float Phase);
	float RealHips(const USkeletalMeshComponent* Base) const;
	USceneComponent* AddRealVehicle(USceneComponent* Parent, const FString& Id, const FVector& Loc, const FRotator& Rot, bool bBroken = false);
	void AddRealLamps(USceneComponent* Vehicle, const FString& Id, float Head, float Tail, float Cabin);
	void AddRealRoadTile(USceneComponent* Parent, float X, float Y);
	void AddRealTree(USceneComponent* Parent, const FVector& Loc, float Yaw, float Scale);
	TSharedPtr<FWRSequence> BuildRealCrash();
	void AddOpeningSubs(FWRSequence& S, bool bToVoice = false);
	void AddRadioSubs(FWRSequence& S, float Crash);
	/** An acted intro written as data, data/intro_<opening>.json (WRIntro.cpp). Null if this opening has none. */
	TSharedPtr<FWRSequence> BuildIntro(const FString& OpeningId);
	void BuildSet(const FWRJ& J, USceneComponent* Land, bool bReal, TMap<FString, USceneComponent*>& Named, const FWRSetHooks* Hooks = nullptr);
	/** Such an intro is playing with the realistic people and vehicles, whatever stage the game is on. */
	bool bRealIntro = false;
	/** A sound of the intro that goes on until the first day (the horn down the line). Empty: none. */
	FString AfterSound;
	float AfterVolume = 0.f;
	float SeqFocus = 1500.f;

	TArray<float> AutoShots; int32 AutoShotIndex = 0;
	TMap<FString, TWeakObjectPtr<USceneComponent>> SeqNamed;
	UPROPERTY(Transient) TObjectPtr<UPointLightComponent> MirrorLight;
	UPROPERTY(Transient) TObjectPtr<UPointLightComponent> FlashLight;
	float FlashTime = 0.f;
	void Flash(const FVector& At, const FLinearColor& Color, float Candelas);
	float SeqTime = 0.f;
	/** The sequence subtitle on screen now, and how long it still has: a voiced line lasts as long as its voice. */
	FString SeqSubNow;
	float SeqSubLeft = 0.f;
	FVector SeqCamPos = FVector::ZeroVector; FRotator SeqCamRot = FRotator::ZeroRotator; float SeqCamFOV = 50.f;
	FString AutoEvent, AutoChoice; float AutoChoiceAt = -1.f; bool bAutoChoiceDone = false;

	void AfterInput(TFunctionRef<void()> Act, const FString& ChoiceId);
	void ShowCard(const FString& Text);
	void TickCine(float Dt);
	void TickFigures(float Dt);
	void UpdateAudio();
	bool GetFocusView(FVector& OutPos, FRotator& OutRot, float& OutFOV, float& OutFocus) const;
	void PlaySequence(TSharedPtr<FWRSequence> InSeq);
	void FinishSequence();
	void ClearSeqProps();
	void TickSequence(float Dt);
	TSharedPtr<FWRSequence> BuildCrashSequence();
	TSharedPtr<FWRSequence> BuildEventIntro(const FString& EventId);
	TSharedPtr<FWRSequence> BuildEventOutcome(const FString& EventId, const FString& ChoiceId);
	USceneComponent* AddVehicle(USceneComponent* Parent, const FVector& Loc, float Yaw, const FLinearColor& Color, float Candelas);
	TSharedPtr<const FWRData> Data;
	TSharedPtr<SWRHud> Hud;

	UPROPERTY(Transient) TObjectPtr<UStaticMesh> Cube;
	UPROPERTY(Transient) TObjectPtr<UStaticMesh> Sphere;
	UPROPERTY(Transient) TObjectPtr<UStaticMesh> Cylinder;
	UPROPERTY(Transient) TObjectPtr<UStaticMesh> Cone;
	UPROPERTY(Transient) TObjectPtr<UStaticMesh> Plane;
	UPROPERTY(Transient) TObjectPtr<UMaterialInterface> BasicMat;
	UPROPERTY(Transient) TObjectPtr<UMaterialInterface> EmissiveMat;
	UPROPERTY(Transient) TMap<FString, TObjectPtr<UMaterialInstanceDynamic>> Mids;

	UPROPERTY(Transient) TObjectPtr<USceneComponent> Root;
	UPROPERTY(Transient) TMap<FString, TObjectPtr<USceneComponent>> StageRoots;
	UPROPERTY(Transient) TObjectPtr<USceneComponent> CarRoot;
	UPROPERTY(Transient) TArray<TObjectPtr<USceneComponent>> CarParts;
	UPROPERTY(Transient) TMap<FString, TObjectPtr<USceneComponent>> Figures;
	UPROPERTY(Transient) TArray<TObjectPtr<USceneComponent>> Scrollers;
	UPROPERTY(Transient) TArray<TObjectPtr<UPointLightComponent>> FlickerLights;
	UPROPERTY(Transient) TObjectPtr<UPointLightComponent> HazardLight;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> SnowFlakes;
	UPROPERTY(Transient) TObjectPtr<UExponentialHeightFogComponent> Fog;
	UPROPERTY(Transient) TObjectPtr<UDirectionalLightComponent> Moon;
	UPROPERTY(Transient) TObjectPtr<ACameraActor> Camera;

	TMap<FString, FWRStageDef> Stages;
	TArray<float> FlickerBase;
	TArray<FVector> CarSeats;
	FString BuiltCarId;

	struct FFlake { FVector Offset; float Speed; };
	TArray<FFlake> Flakes;
	float SnowAmount = 1.f, SnowTarget = 1.f;
	int32 LastActive = -1;
	bool bInputSet = false;
	bool bEndingLayout = false;
	float FogDensity = 0.02f, FogTarget = 0.02f;

	// camera state
	FString CurStage, CurCine;
	int32 CurShot = 0;
	float ShotTime = 0.f;
	FVector BlendFromPos = FVector::ZeroVector;
	FRotator BlendFromRot = FRotator::ZeroRotator;
	float BlendFromFOV = 60.f;
	float BlendT = 1.f;
	FString PendingStage, PendingCine;
	int32 PendingShot = 0;
	int32 FadeState = 0; // 0 none, 1 fading out, 2 fading in
	float CutFade = 1.f;
	float DeathFade = 0.f;
	bool bDeath = false;
	float Clock = 0.f;

	// the walk
	struct FWalkPickup { FVector Pos = FVector::ZeroVector; int32 Index = 0; bool bTaken = false; TWeakObjectPtr<USceneComponent> Group; };
	struct FWalkPoint { FVector2D Pos; int32 Reach; };
	UPROPERTY(Transient) TArray<TObjectPtr<USceneComponent>> WalkParts;
	UPROPERTY(Transient) TObjectPtr<UPointLightComponent> WalkLantern;
	bool bWalking = false;
	bool bCaptureParts = false;
	TArray<FBox2D> WalkBlocks;
	TArray<FWalkPoint> WalkPoints;
	TArray<FWalkPickup> WalkPickups;
	TArray<int32> WalkCarried;
	TArray<FVector2D> WalkTrail;
	TArray<FString> WalkFollowers;
	TMap<FString, float> WalkSteps;
	FVector2D WalkPos = FVector2D::ZeroVector;
	float WalkYaw = 0.f, WalkPitch = 0.f;
	float WalkTimeLeft = 0.f, WalkTimeTotal = 1.f, WalkClock = 0.f, WalkBob = 0.f;
	int32 WalkTarget = -1;
	bool bWalkAtCar = false;
	FWRWalkHud WalkHud;

	void BuildSite(const FString& SiteId, int32 SiteSeed);
	void EndWalk(bool bLate);
	void TickWalk(float Dt);
	void AutoWalk(float Dt);
	bool WalkCollides(const FVector2D& P, float Radius) const;
	bool TryPickup();
	void SetDaylight(float Light, bool bWalkLook);
	FVector SiteOrigin() const;

	// automation
	FString AutoWalkMode;
	float WalkTimeScale = 1.f;
	int32 AutoWalkStage = 0;
	float AutoWalkClock = 0.f;
	FVector2D AutoWalkFrom = FVector2D::ZeroVector;
	float AutoWalkYawFrom = 0.f;
	int32 AutoSteps = 0;
	float AutoShotAt = -1.f, AutoQuitAt = -1.f;
	FString AutoShotName;
	bool bAutoStepped = false, bAutoShot = false;
	uint32 AutoPolicy = 0;

	UStaticMeshComponent* AddShape(USceneComponent* Parent, UStaticMesh* Mesh, const FVector& Loc, const FRotator& Rot, const FVector& Scale, const FLinearColor& Color, bool bEmissive = false, bool bShadow = true);
	UStaticMeshComponent* Box(USceneComponent* Parent, const FVector& Center, const FVector& Size, const FLinearColor& Color, const FRotator& Rot = FRotator::ZeroRotator, bool bEmissive = false);
	USceneComponent* AddGroup(USceneComponent* Parent, const FVector& Loc, const FRotator& Rot = FRotator::ZeroRotator);
	UPointLightComponent* AddPointLight(USceneComponent* Parent, const FVector& Loc, const FLinearColor& Color, float Candelas, float Radius, bool bShadow = false);
	USpotLightComponent* AddSpotLight(USceneComponent* Parent, const FVector& Loc, const FRotator& Rot, const FLinearColor& Color, float Candelas, float Radius, float Cone, bool bShadow = false);
	UMaterialInstanceDynamic* GetMid(const FLinearColor& Color, bool bEmissive);
	void AddTree(USceneComponent* Parent, const FVector& Loc, float Scale);
	void AddTrees(USceneComponent* Parent, int32 Count, const FBox2D& Area, const FBox2D& Keep, int32 SeedValue);
	USceneComponent* AddFigure(USceneComponent* Parent, const FVector& Loc, const FLinearColor& Coat, float Scale = 1.f);
	void AddRoad(USceneComponent* Parent, float Length, float Width, const FVector& Center);
	void AddFire(USceneComponent* Parent, const FVector& Loc, float Candelas);

	void BuildWorld();
	void BuildStages();
	void BuildFigures();
	void BuildCar(const FString& CarId);
	void BuildSnow();

	void OnScreenChanged(bool bImmediate);
	void ApplyStage();
	void PlacePeople();
	void UpdateCamera(float Dt);
	void UpdateSnow(float Dt);
	void GetShotView(float Time, FVector& OutPos, FRotator& OutRot, float& OutFOV) const;
};

UCLASS()
class WHITEOUTROAD_API AWRPlayerController : public APlayerController
{
	GENERATED_BODY()
public:
	AWRPlayerController();
	virtual void BeginPlay() override;
};

/** Spawns the director. Everything else happens there. */
UCLASS()
class WHITEOUTROAD_API AWRGameMode : public AGameModeBase
{
	GENERATED_BODY()
public:
	AWRGameMode();
	virtual void StartPlay() override;
};
