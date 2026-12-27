#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/PlayerController.h"
#include "WRGame.h"
#include "WRLines.h"
#include "WRTuning.h"
#include "WRCabin.h"
#include "WRDrive.h"
#include "WRDirector.generated.h"

// Unreal judges whether a head or a coat is in view by where it is on a person standing up straight. Someone who kneels, lies or
// bends is elsewhere, and in a close-up the head was left out of the picture (Walt at the camp fire). So everybody counts as wider.
inline constexpr float WRPersonBounds = 6.f;

class UStaticMesh;
class UMaterial;
class UMaterialInterface;
class UMaterialInstanceDynamic;
class UStaticMeshComponent;
class UInstancedStaticMeshComponent;
class ULightComponent;
class UTexture2D;
class UPointLightComponent;
class ULocalLightComponent;
class UMeshComponent;
class USpotLightComponent;
class UDirectionalLightComponent;
class UExponentialHeightFogComponent;
class USkyLightComponent;
class UTextureCube;
class ACameraActor;
class SWRHud;
class SWRDebug;
class USkeletalMeshComponent;
class UWRAudio;

/** A staged sequence: a big moment acted out in 3D for 10 to 30 seconds. All positions are world space. */
struct FWRSeqCam { float T = 0.f; FVector P0, P1, L0, L1; float FOV0 = 50.f, FOV1 = 50.f, Roll0 = 0.f, Roll1 = 0.f, Shake = 0.f; /** How the roll goes: 0 gently at both ends, 1 faster and faster, 2 hard at first. */ int32 RollEase = 0; /** A blow at the start of the shot that dies away. */ float Jolt = 0.f, Calms = 4.f; /** Centimetres to what is sharp. */ float Focus = 1500.f; /** What becomes sharp instead, FocusAt seconds into the shot. 0: nothing. */ float Focus1 = 0.f, FocusAt = 0.f; /** Somebody of the party whose face stays sharp through the whole shot, whatever Focus says. */ FString Track; /** The f-stop: 8 and more keeps the background sharp. */ float Stop = 4.f; /** Seconds the camera stands still before it starts to move or zoom. */ float Wait = 0.f; /** Positions are measured from the party's car and move with it. */ bool bOnCar = false; /** Fast at first, then it comes to rest. */ bool bSettle = false; };
struct FWRSeqMove { float T0 = 0.f, T1 = 1.f; /** When it began, if that was before anybody saw it. */ float From = 0.f; TWeakObjectPtr<USceneComponent> Comp; FVector A, B; FRotator RA, RB; /** Reached its end: from then on it leaves the thing alone. */ bool bDone = false; };
struct FWRSeqCue { float T = 0.f; TFunction<void()> Fn; bool bSound = false; bool bDone = false; };
struct FWRSeqSub { float T0 = 0.f, T1 = 1.f; FWRLine Line; bool bStarted = false; /** A sound file of its own instead of the recorded line. */ FString File; /** Who says it, for the mouth and for where the voice comes from: a person, "radio", or nobody. */ FString Who; /** The picture goes to FWRSequence::Listen for as long as this is said. */ bool bListen = false; };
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
	/** The party has got out of the car it slept in and stands here, the player first. Relative to the stage. */
	bool bOut = false;
	TArray<FVector> Spots;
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
	bool IsSet() const { return !Stage.IsEmpty() || bSeated || bOut || bEmpty || bAlarm || bLook || Drive != 0 || bCar || bShot || bMen; }
};

struct FWRSequence
{
	FString Name;
	float Length = 10.f;
	/** Props built for the sequence stay on the set afterwards (the raiders' cars during the raid) until the event is over. */
	bool bKeepProps = false;
	/** The text of the screen behind the sequence was shown as its subtitles, so it is not played again. */
	bool bTextShown = false;
	/** The lines are those of the page behind it (SayDuring), with the sounds that hang on them. */
	bool bPage = false;
	/** While something is still to be said the scene waits here, before it goes dark; negative: at its end. */
	float HoldAt = -1.f;
	/** The set during the sequence, and after it. */
	FWRHold During, After;
	TArray<FWRSeqCam> Cams;
	/** At most one: the other side of the last picture, for lines that are said from there. It comes with the line, however long the voices take. */
	TArray<FWRSeqCam> Listen;
	TArray<FWRSeqMove> Moves;
	TArray<FWRSeqCue> Cues;
	TArray<FWRSeqSub> Subs;
	TArray<FWRSeqFade> Fades;
	/** The lines from this paragraph of the page on belong to a later picture: they wait until LateAt. */
	int32 LateFrom = -1; float LateAt = 0.f;
	/** Anything that has to be worked out every frame from the time in the sequence. */
	TFunction<void(float)> Tick; /** Runs before the moves: what they are attached to has to be in its place first. */ TFunction<void(float)> Before;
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
	/** A part or vehicle with "keys" or "swing": its place, turn and size at rest, and how far this copy is from the first. */
	TFunction<void(USceneComponent*, const FWRJ&, const FVector&, const FRotator&, const FVector&, const FVector&)> Mover;
	/** A light, or a shape that glows, with "levels" or "flicker": its colour and full strength. */
	TFunction<void(ULightComponent*, UStaticMeshComponent*, const FLinearColor&, float, const FWRJ&)> Dim;
	/** A "puff", which always faces the camera, and how far it is turned round, in degrees. */
	TFunction<void(USceneComponent*, float)> Face;
	/** One line of "strokes" that are drawn bit by bit: [from, to], and how much was drawn before it, 0 to 1. */
	TFunction<void(USceneComponent*, const FWRJ&, float)> Grow;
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
	/** The night watch instead of a search: three bars, each 0 to 1 (below 0: there is none), and how far along whatever E is held for is. */
	bool bWatch = false;
	float Warmth = 1.f, Fire = -1.f, Torch = 1.f, Doing = 0.f;
	FString FireName, Hour, Warning;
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
	/** What the run just recorded added to the pools (unlocks.json, pools). */
	const TArray<FString>& GetNewInPools() const { return NewInPools; }

	// Hands-on scavenging: the player walks the site in first person.
	/** Leaves the car and starts the walk. Only does something on a scavenge screen. */
	void BeginWalk();
	bool IsWalking() const { return bWalking; }
	/** The night watch on foot (WRWatch.cpp). It counts as a walk too. */
	void BeginVigil();
	bool IsVigil() const { return Vigil.IsValid(); }
	const FWRWalkHud& GetWalkHud() const { return WalkHud; }

	/** 0 = clear, 1 = black. Read by the HUD every frame. */
	float GetFadeAlpha() const { return FMath::Clamp(FMath::Max(FMath::Max(CutFade, DeathFade), FMath::Max(FMath::Max(CardBlack, SeqFade), EndingBlack)), 0.f, 1.f); }

	// ----- the cinematic layer (WRCine.cpp)
	UWRAudio* GetAudio() const { return Audio; }

	// ----- graphics settings
	/** Frame rate limit in FPS; 0 means uncapped. Saved to GGameUserSettingsIni. */
	int32 GetFrameRateLimit() const { return FrameRateLimit; }
	void SetFrameRateLimit(int32 NewLimit);
	bool GetVSync() const { return bVSync; }
	void SetVSync(bool bEnable);
	/** The HUD starts a subtitle line: plays its voice file if there is one and aims the camera. Returns the voice length, 0 if silent. */
	float StartLine(const FWRLine& Line);
	/** How much longer than the voice the line stays, for a sound that comes after it. */
	float GetLineHold() const { return LineHold; }
	/** The text of the screen has finished. */
	/** bCut: the voice was stopped too. Otherwise it speaks to its end, and so do the lips. */
	void EndLines(bool bCut = false);
	/** The rest of the page is not going to be spoken. */
	void SoundSkipLines(const TArray<FString>& Rest);
	/** Lower-case short name -> companion id, for working out who speaks. */
	const TMap<FString, FString>& GetNameMap() const { return NameToId; }
	FString GetSpeakerLabel(const FString& SpeakerId) const;
	/** Text as it is printed in the log and on the ending: "@walt Words." becomes "Walt: Words.". */
	FString GetReadable(const FString& Text) const;
	FLinearColor GetSpeakerColor(const FString& SpeakerId) const;
	/** A title card or a staged sequence is on screen: the HUD waits. */
	bool IsBusy() const { return CardTime >= 0.f || Seq.IsValid(); }
	bool IsSequencePlaying() const { return Seq.IsValid(); }
	FString GetCardText() const { return CardText; }
	float GetCardAlpha() const;
	/** 0 = no bars, 1 = full 2.39:1 letterbox. */
	float GetLetterbox() const { return Letterbox; }
	bool IsMirrorShot() const { return bMirror && !Seq.IsValid(); }
	FString GetSeqSubtitle(bool bSubtitles = true) const;
	/** Seconds into the sequence on screen; 0 without one. */
	float GetSequenceTime() const { return Seq.IsValid() ? SeqTime : 0.f; }
	/** True once, right after a sequence that already showed the screen's text. */
	bool IsLeading() const { return LeadNow > 0; }
	/** The paragraphs the page has to say now: the ones from the road, or the rest. */
	TArray<FString> GetPageParas() const;
	/** About how long these paragraphs of the page take to say, with the breaths between them. */
	float SayLength(int32 From, int32 To);
	void OnLeadSaid();
	bool ConsumeTextShown() { const bool b = bTextShown; bTextShown = false; return b; }
	/** The scene that spoke this text was skipped before it was all said: the page shows it to read. */
	bool WasTextCut() const { return bTextCut; }
	/** The ending shows its ledger and epilogues one block at a time; the HUD says which block is up. */
	void OnEndingReveal(int32 Block);
	void SkipSequence();

	// ----- the debug menu (WRDebug.cpp; the window is SWRDebug.cpp)
	/** F8 or the Debug button. */
	void ToggleDebug();
	bool IsDebugOpen() const { return DebugPanel.IsValid(); }
	const FWRTuning& GetTuning() const { return Tuning; }
	/** A setting of the menu, or Default if nobody has changed it. */
	float Tune(const TCHAR* Key, float Default) const { return Tuning.Num() ? (float)Tuning.Get(Key, Default) : Default; }
	void SetTuned(const FString& Path, double Value, double Default);
	/** An empty path: all of them. */
	void ResetTuned(const FString& Path);
	void CopyTuning() const;
	/** Everything stands still, words included, except the camera while it is being moved. */
	bool IsFrozen() const { return bFrozen; }
	void SetFrozen(bool bOn) { bFrozen = bOn; }
	/** The menu has changed this run or started it: it is not written to the saved game. */
	bool IsTestRun() const { return bTestRun; }
	void DebugOpening(const FString& Id, bool bIntro);
	void DebugGo(const FString& Where);
	void DebugEvent(const FString& Id);
	void StageEvent(const FString& Id);
	void DebugChanged();
	const FString& GetPlace() const { return CurStage; }
	bool HasPlaceLight() const { return SceneLooks.Contains(CurStage) && !bWalking && !bRealIntro; }
	float PlaceDefault(const FString& Stage, const FString& What);
	/** "shot/<stage>/<camera>/" while one of the stage's own cameras is on, else empty. */
	FString GetShotKey() const;
	bool IsCloseUp() const { return !FocusId.IsEmpty(); }

private:
	FWRTuning Tuning;
	FString TuningPath;
	/** Seconds since the last change that is not in the file yet. Below 0: all of it is. */
	float TuningDirty = -1.f;
	TSharedPtr<SWRDebug> DebugPanel;
	bool bFrozen = false, bTestRun = false, bForceIntro = false;
	TMap<FString, float> PlaceBase;
	struct FHeld { float Base = 0.f, Applied = -1.e9f; };
	FHeld HeldMoon, HeldFill, HeldWreckFill, HeldExposure;
	void InitDebug();
	void SaveTuning();
	void TickDebug(float RealDt);

	int32 FrameRateLimit = 60;
	bool bVSync = false;
	bool bExternalFpsLimit = false;
	void InitGraphicsSettings();
	void ApplyGraphicsSettings();
	/** -WRScript=<file>: plays a list of steps by itself (WRScript.cpp). */
	void TickScript(float RealDt);
	void Tuned();
	void ApplyTuning();
	void TuneLight();
	void TuneShot(FVector& Pos, FRotator& Rot, float& FOV) const;
	static const TArray<FString>& PlaceFields();
	/** Reads a number of how a place is lit, or writes it. */
	float PlaceValue(const FString& Stage, const FString& What, const float* Set = nullptr);
	void DebugClear();
	void SetWeatherLook();
	float VoiceTrim(const FString& Speaker) const { return Tuning.Num() ? (float)Tuning.Get(TEXT("voice/") + (Speaker.IsEmpty() ? FString(TEXT("player")) : Speaker), 1.0) : 1.f; }

	UPROPERTY(Transient) TObjectPtr<UWRGame> Game;

	// the start screen and the profile (WRMenu.cpp)
	FWRProfile Profile;
	FString SavePath;
	/** The opening of the next run, and the set behind the menu. */
	FString MenuOpening = TEXT("wreck");
	TArray<FString> NewlyUnlocked, NewInPools;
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
	/** Who is speaking in a picture of their own (FSceneLook::Voices). */
	FString VoiceId;
	FString CardText;
	float CardTime = -1.f, CardBlack = 0.f;
	float Letterbox = 0.f, SeqFade = 0.f, EndingBlack = 0.f, EndingBlackTarget = 0.f;
	int32 LastDay = -1, ShotFlip = 0;
	FString LastPhase, LastCardTitle, PendingEvent, PropsEvent;
	bool bMirror = false, bTextShown = false, bTextCut = false, bCaptureSeq = false, bSeqScroll = false, bTense = false, bTenseShot = false, bPendingTense = false, bNoIntro = false;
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
	/** One of our own small things (data/props.json) that is on this machine: made at its real size, so never stretched. */
	bool IsOwnProp(const FString& Slot);
	/** The slots that data/props.json fills. */
	TSet<FString> OwnSlots;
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
	/** Every head of a person that is built now: in a sequence somebody can be there twice, on the bus and at the wreck. */
	TMap<FString, TArray<TWeakObjectPtr<USkeletalMeshComponent>>> RealFaces;
	/** Who is speaking now, and since when. */
	FString TalkWho;
	TSharedPtr<struct FWRSpeech> Talk;
	float TalkTime = 0.f;
	void SetMood(const FString& Who, const TCHAR* Clip, bool bHeld);
	void BeginTalk(const FString& Who, const FString& File, const FString& Text);
	const FWRJ& ReadTalk();
	FString FaceOf(const FString& Who);
	/** What the page behind an acted moment says is spoken over it (WRTalk.cpp). */
	void SayDuring(FWRSequence& S, const FString& Key);
	/** What was said on the way to an event is heard on the way: the car drives on, and the acted moment starts after it. */
	int32 LeadNow = 0, LeadDone = 0;
	void TickTalk(float Dt);
	// people in the car (WRCabin.cpp says what they do, WRCabinStage.cpp who they are)
	FWRCabin CarFolk;
	FWRSpoken CabinSaid;
	bool bCabinRead = false;
	/** Which seat somebody is in, and where their eyes are while they sit still, in the space of the car. */
	TMap<FString, int32> CabinSeat;
	TMap<FString, FVector> CabinEyes;
	TSet<FString> CabinLive;
	/** How much the car rocks: it comes and goes when they drive off and stop. */
	float CabinRide = 0.f;
	/** The party's car on its springs, and where that puts everything that stands on them, in the space of CarRoot. */
	FWRSprings CarSprings;
	FTransform CarRide = FTransform::Identity;
	/** How far the seats of this car are lowered, cm (CarCeiling). What is fixed to the car and measured from a seat has to go up by this much. */
	float SeatsDown = 0.f;
	float CarCeiling(const FString& Id) const;
	float SeatDrop(const FString& Id) const;
	/** How far the feet of whoever sits in this car come up from where they hang, forward as well, so that the shoes stay on its floor, cm. */
	float LegsUp = 0.f;
	float SeatLegs(const FString& Id) const;
public:
	static void TurnWheels(USceneComponent* Car, const FTransform& Ride, const FTransform& Flat, float Rolled, float Steer);
private:
	FVector CabinPlace = FVector::ZeroVector;
	/** Pages for which they are still afraid. */
	int32 CabinFear = 0;
	FString CabinPage;
	void CabinScreen();
	void TickCabin(float Dt);
	/** Somebody has begun to say this, and it lasts so long. */
	void CabinSays(const FString& Who, const FString& Text, float Length);
	void CabinQuiet() { CabinSaid.Who.Reset(); }
	/** The close-up is filmed from inside the car. */
	bool IsCabinView() const;
	/** How far the mouth of this person is open now, 0 when they are silent. */
	float TalkLoud(const FString& Who) const;
	void EndTalk();
	UPROPERTY(Transient) TObjectPtr<USceneComponent> RealCar;
	UPROPERTY(Transient) TObjectPtr<USceneComponent> RealStage;
	UPROPERTY(Transient) TObjectPtr<USceneComponent> RealBus;
	UPROPERTY(Transient) TObjectPtr<UPointLightComponent> RealHazard;
	/** What the car down the road throws on the snow: from the end of the opening until the first scene is over. */
	UPROPERTY(Transient) TObjectPtr<USpotLightComponent> RealGlow;
	bool bCarComes = false;
	/** The lamp in the way out of the bus, and the two along its ceiling. */
	UPROPERTY(Transient) TObjectPtr<USpotLightComponent> RealDoor;
	float DoorHaze = 1.f; // how much its light shows in the air
	UPROPERTY(Transient) TArray<TObjectPtr<UPointLightComponent>> RealInside;
	UPROPERTY(Transient) TObjectPtr<UDirectionalLightComponent> RealFill;
	UPROPERTY(Transient) TObjectPtr<UDirectionalLightComponent> RealRim;
	UPROPERTY(Transient) TObjectPtr<UPointLightComponent> RealKey;
	/** What a survivor carries: hangs from the hand. */
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> RealCase;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> FrostMat;
	UPROPERTY(Transient) TArray<TObjectPtr<USceneComponent>> RealScrollers;
	/** The bus of the crash sequence: no snow falls inside it. */
	TWeakObjectPtr<USceneComponent> SnowBus;
	/** Rooms of an acted intro: no snow falls inside these either. World space. */
	TArray<FBox> SnowDry;
	/** How the air goes past a camera that travels with something in an intro, centimetres a second. */
	FVector SnowRun = FVector::ZeroVector;
	TArray<FVector> RealSeats;
	FString RealCarId;
	TSet<FString> RealSitting;
	void InitRealWreck();
	void ReadyRealWreck();
	void JumpSequence();
	/** Somebody getting out of the bus: a movement out of the windscreen, then an unsteady walk to their place in the ring. */
	struct FRealLeaver { FString Who; FString Move; bool bMirror = false; float T0 = 0.f, Rate = 1.f; FVector Spot; float WalkSpeed = 100.f, ClipSpeed = 130.f; bool bSet = false; /** Stands still for a while on the way. */ float Pause0 = 0.f, Pause1 = 0.f; float LookNow = 0.f; /** How far the whole body has turned to see something the neck cannot reach. */ float BodyNow = 0.f; };
	TArray<FRealLeaver> RealLeavers;
	TMap<FString, TSharedPtr<struct FWRMove, ESPMode::ThreadSafe>> RealMoves;
	/** A movement of data/moves.json, read once. */
	TSharedPtr<struct FWRMove, ESPMode::ThreadSafe> RealMove(const FString& Move);
	/** Fills in how this person stands about in the cold ("stand" in wreck_people.json). */
	void HoldOf(const FString& Who, float Weight, struct FWRMoveState& St);
	void SetupMoveAnim(USkeletalMeshComponent* Base, const FString& Who);
	/** Everybody standing at the wreck: hunched, holding an arm, on their knees; nobody in step. */
	void TickHolds();
	void TickCase();
	void AddLeaver(const FString& Who, const FString& Move, float T0, float Rate, bool bSwap, float Pace);
	void CheckPops(float T);
	TMap<FString, TWeakObjectPtr<USkeletalMeshComponent>> SeatedReal; // the people of the drive, for CheckPops
	void TickLeavers(float Film);
	void AimRealKey();
	/** A weak light that is only there for the face in close-up, so that nobody speaks as a black shape against the light. */
	UPROPERTY(Transient) TObjectPtr<UPointLightComponent> FaceKey;
	void AimFaceKey(bool bCloseUp);
	/** The two-way radio of the crashed bus, once there is a model of it: the set, its lamp, the handset that swings. */
	UPROPERTY() TObjectPtr<UStaticMeshComponent> RealRadio;
	UPROPERTY() TObjectPtr<USceneComponent> RealHandset;
	UPROPERTY() TObjectPtr<UPointLightComponent> RealRadioLamp;
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> RealRadioGlow;
	/** Where the car they find comes to a stop, far off. */
	FVector WkLights() const;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> FarLights;
	FTransform BusHome;
	bool bBusHome = false;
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
		/** How much of the daylight gets here while it is day outside. */
		float Day = 1.f;
		float Moon = 0.13f, Exposure = 0.9f, FillIntensity = 1.7f, Lamps = 1.f, Cabin = 1.f, ScrollSpeed = 0.f, ScrollSpan = 0.f, ScrollBack = 0.42f;
		FRotator Fill = FRotator(-26, 78, 0);
		/** The colour of the air, and where the moon (or the first daylight) comes from. */
		FLinearColor Haze = FLinearColor(0.018f, 0.026f, 0.05f), MoonTint = FLinearColor(0.55f, 0.68f, 1.f);
		FRotator MoonFrom = FRotator(-38, 55, 0);
		bool bLampShadows = false;
		/** Spot number -> how high the seat is, and which way they face. */
		TMap<int32, FVector2D> Sits;
		/** Spot number -> which way somebody there keeps facing, and a movement from data/moves*.json they do there. */
		TMap<int32, float> Faces;
		TMap<int32, FString> Moves;
		/** Spot number -> where in that movement they stay. Without it the movement runs. */
		TMap<int32, float> MoveAts;
		/** Spots whose movement is played with left and right swapped. */
		TSet<int32> Mirrors;
		/** How much of the wind is heard here, a sound that goes on, and sounds that come back every so often (with a Who: only while that person is caught). */
		float Wind = 1.f;
		FName Loop = NAME_None;
		float LoopVol = 0.f;
		struct FCall { FName Sound; FString Who; float First = 0.f, Every = 10.f, Vol = 1.f, Next = -1.f; };
		TArray<FCall> Calls;
		/** Vehicles standing here that the party can take: once it is theirs, their own car stands in that place instead. */
		struct FOwn { FString Id; TWeakObjectPtr<USceneComponent> Group; FVector At; float Yaw = 0.f; };
		TArray<FOwn> Owns;
		/** Things of the set that have a name ("id"), for scenes that move, hide or count them. */
		TMap<FString, TWeakObjectPtr<USceneComponent>> Named;
		/** What is here only until the opening's choice is made. */
		TWeakObjectPtr<USceneComponent> Before;
		/** Rooms: no snow falls in here. In the world. */
		TArray<FBox> Dry;
		/** A place without the car. An opening leaves it for the stage its file names once they go to the car ("car") or face its choice ("dilemma"). */
		FString Until;
		/** Where the opening goes on when it leaves the room. Empty: the stage its file names. */
		FString Then;
		/** Only these companions are here; the others are somewhere else. Empty: everybody. */
		TSet<FString> Only;
		/** What is filmed while somebody speaks: where the voice comes from. Only as long as they cannot be seen, unless they are in VoicesAlways, or trapped here and in VoicesPinned. */
		TMap<FString, FWRShot> Voices;
		TSet<FString> VoicesAlways, VoicesPinned;
		/** Whoever dies here is gone: the water took them. */
		bool bNoBodies = false;
		/** It has ground of its own: the snowfield under everything is put away, so that there can be something below 0. */
		bool bNoField = false;
		/** Spot number -> how the floor they are on is tilted. Nobody turns round there. */
		TMap<int32, FRotator> Leans;
		/** The player sits in a wrecked vehicle: where the hips are, and how it leans. */
		bool bPlayerSeat = false;
		FVector PlayerSeatAt = FVector::ZeroVector;
		FRotator PlayerSeatRot = FRotator::ZeroRotator;
		/** A long vehicle has its seats far ahead of its middle, and high: it stands elsewhere and is filmed from elsewhere. */
		bool bLong = false;
		FVector CarAt[2] = { FVector::ZeroVector, FVector::ZeroVector };
		float CarTurn[2] = { 0.f, 0.f };
		TArray<FWRShot> ShotsFor[2];
		/** The last of the shots is the one from far away, for the frightening choices. */
		bool bWatched = false;
		/** The way somebody comes into the scene on foot (the strangers at night). Zero: the usual one. */
		FVector WayIn = FVector::ZeroVector;
		/** Where somebody lies who is caught under something, until they are freed. */
		bool bPinned = false;
		FVector PinnedAt = FVector::ZeroVector;
		float PinnedYaw = 0.f, PinnedPitch = 0.f;
		/** How they lie there. Empty: the end of the wave. */
		FString PinnedMove;
		float PinnedMoveAt = 0.f;
		/** They are not on the ground but in a seat, and PinnedAt is where the hips are. */
		bool bPinnedSeat = false;
	};
	struct FCarLamp { TWeakObjectPtr<UPointLightComponent> Light; float Base = 0.f; bool bCabin = false; bool bShadow = false; };
	struct FEmber { TWeakObjectPtr<UStaticMeshComponent> Dot; FVector From; float Phase = 0.f, Life = 1.f; };
	FWRJ ScenesData;
	FWRJ SuppliesData;
	bool bSuppliesLoaded = false;
	/** What the supplies on the car were last built for: the car, its look and every count. */
	FString SupplyKey;
	UPROPERTY(Transient) TArray<TObjectPtr<USceneComponent>> SupplyParts;
	TMap<FString, FSceneLook> SceneLooks;
	TMap<FString, FString> OpeningStages;
	TArray<TPair<FString, TObjectPtr<USkeletalMeshComponent>>> Bystanders;
	/** Bystanders who hold a pose of their own instead of only standing there. */
	struct FPosed { FString Stage, Move; TWeakObjectPtr<USkeletalMeshComponent> Base; float At = 0.f, Phase = 0.f; bool bMirror = false; };
	TArray<FPosed> Posed;
	TArray<FCarLamp> CarLamps;
	TArray<FEmber> Embers;
	TWeakObjectPtr<USceneComponent> CarLampsOf;
	/** The scenes that are built with the realistic look. */
	UPROPERTY(Transient) TMap<FString, TObjectPtr<USceneComponent>> RealSets;
	UPROPERTY(Transient) TArray<TObjectPtr<USceneComponent>> SceneScrollers;
	/** The pines of the drive and how big each is when it is full grown. */
	TMap<const USceneComponent*, float> PineSize;
	FRandomStream RoadRng = FRandomStream(9041);
	UPROPERTY(Transient) TArray<TObjectPtr<USceneComponent>> FlameCards;
	UPROPERTY(Transient) TObjectPtr<UDirectionalLightComponent> SceneFill;
	UPROPERTY(Transient) TObjectPtr<UMaterialInterface> FlameMat;
	UPROPERTY(Transient) TObjectPtr<UStaticMesh> FlameCard;
	/** Houses, made by one shader on flat cards. See WRBuildings.cpp. */
	UPROPERTY(Transient) TObjectPtr<UMaterialInterface> WallMat;
	UPROPERTY(Transient) TObjectPtr<UStaticMesh> WallCard;
	UPROPERTY(Transient) TObjectPtr<UStaticMesh> GableCard;
	void MakeWalls();
	/** What a wall is made of and what is in it. Kind: 0 logs, 1 boards, 2 brick, 3 plaster, 3.3 steel, 4 a lit room. */
	struct FWallLook
	{
		float Kind = 1.f, Seed = 1.f, Lit = 0.f, Glow = 0.9f, Drift = 1.f, WinW = 90.f, WinH = 110.f, Sill = 100.f;
		int32 Cols = 0, Rows = 0;
		FLinearColor Tint = FLinearColor(0.2f, 0.2f, 0.2f), Trim = FLinearColor(0.10f, 0.09f, 0.08f);
	};
	void AddWall(USceneComponent* Parent, const FVector& At, const FRotator& Rot, float Wide, float High, const FWallLook& Look, bool bGable = false);
	UStaticMeshComponent* AddSnowed(USceneComponent* Parent, const FVector& At, const FVector& Size, const FRotator& Rot = FRotator::ZeroRotator);
	void AddBlock(USceneComponent* Parent, const FVector& At, const FVector& Size, const FWallLook& Look, float Cap);
	void AddGable(USceneComponent* G, float Wide, float Deep, float High, float Rise, const FWallLook& Look);
	void BuildHouse(USceneComponent* Parent, const FWRJ& J);
	/** Where the car stands. A real one longer than a van stands further back, so that its front, and not its middle, stays clear of the people. */
	FVector CarStand(const FWRStageDef& D) const;
	/** The car is on the road scene but stands still: every screen there except the driving itself. */
	bool IsParked() const;
	bool HasStopped() const;
	/** The car is somewhere in this scene. */
	bool ShowsCar() const;
	/** Somebody was freed or has come since the last screen: they may only change places in the black. */
	bool SomebodyNew() const;
	/** Puts the car and the cameras of a scene where the present vehicle needs them. */
	void FitToCar(const FString& Stage);
	bool bRealDriving = false;
	/** The room this run's opening is played in, until it is left. Null: it has none. */
	const FSceneLook* OpeningRoom(FString* OutStage = nullptr) const;
	void TickCalls();
	int32 FigDownDay = -1;
	/** The stage a screen is played on: an opening's own place, or tonight's shelter instead of the camp fire. */
	FString StageFor(const FString& Raw) const;
	/** Shelter (config.json "camps") -> the scene that shows it. */
	TMap<FString, FString> NightStages;

	// how the realistic people hold themselves on a stage (WRStaging.cpp)
	struct FStaged
	{
		/** Instead of their own way of standing. Empty: their own. */
		FString Move;
		bool bMirror = false;
		/** Where in that movement they stay. Below 0: it runs. */
		float MoveAt = -1.f;
		float Face = 0.f;
		/** How far the pose they stay in turns the head, in degrees to the right. */
		float HeadYaw = 0.f;
		bool bFace = false, bLie = false, bDead = false, bFresh = true;
		/** Caught in the seat of a vehicle that is part of the place. */
		bool bSeat = false;
		/** Caught and not freed yet, where everybody can see them. */
		bool bCaught = false;
		float Look = 0.f, Wait = 0.f;
		/** Turning round: seconds since it began, below 0 when they stand. */
		float TurnT = -1.f, TurnLength = 1.f, From = 0.f, By = 0.f;
		int32 Steps = 2;
		float FootTurn[2] = { 0.f, 0.f }, FootLift[2] = { 0.f, 0.f };
	};
	TMap<FString, FStaged> Staged;
	TMap<FString, int32> SpotTaken;
	FString SpotStage;
	/** Which spot of the stage somebody has. Handed out in order to those who are there, and kept while the stage lasts. */
	int32 SpotOf(const FString& Who);
	void StageReal(const FString& Who, USceneComponent* Fig, bool bNewPlace);
	void LieDead(const FString& Who, USceneComponent* Fig, float Yaw);
	/** Eyes and chest first; the feet follow, step by step, only if that is not enough. */
	void TurnReal(const FString& Who, USceneComponent* Fig, float Aim, float Dt);
	void HoldStaged(const FString& Who, struct FWRMoveState& St);
	bool IsRealStage(const FString& Stage) const { return Stage == TEXT("bus_wreck") ? bRealWreck : RealSets.Contains(Stage); }
	// the places that belong to one event (WRStopSets.cpp, data/stop_sets.json)
	struct FStopMove { FString Stage; TWeakObjectPtr<USceneComponent> Part; FVector From = FVector::ZeroVector, By = FVector::ZeroVector; double First = 0.0, Every = 0.0, Stop = 0.0; };
	FWRJ StopSets, StopHouses;
	/** Event -> the stage that was built for it. Empty: looked for and not found. */
	TMap<FString, FString> StopSetOf;
	/** Such a stage -> the place it was made from. */
	TMap<FString, FString> StopPlain;
	TArray<FStopMove> StopMoves;
	float StopClock = 0.f;
	void PlaceOwn(FWRJ& Place, const FWRJ& E, TArray<FString>& Missing);
	void StopMissing(const FWRJ& J, TArray<FString>& Missing);
	bool WriteStopSet(const FWRJ& E, FWRJ& Place, TArray<FString>& Missing);
	void PrepareStopSet(const FString& EventId);
	FString StopSetNow() const;
	FString PlainStage(const FString& Stage) const;
	void TickStopSet(float Dt);
	void InitRealScenes();
	void BuildRealScenes();
	void BuildRealScene(const FString& Stage, const FWRJ& J);
	void BuildSceneSnow(USceneComponent* Parent, const FWRJ& J, const FWRStageDef& D);
	void BuildSceneFire(USceneComponent* Parent, const FWRJ& J);
	/** The fire of the camp goes out, down to the coals, or burns again. */
	void DouseFire(bool bOut);
	/** The lamps of a set, and whatever glows in it, off or on again. */
	void DouseLamps(const FString& Stage, bool bOut);
	bool OwnModel(USceneComponent* On, const FString& Path, const FVector& At, float Yaw = 0.f);
	bool DinerModel(USceneComponent* On, const TCHAR* Name, const FVector& At, float Yaw = 0.f);
	FString DousedStage;
	TWeakObjectPtr<USceneComponent> CampFire;
	void MakeFlame();
	void ShowRealScene(bool bReal);
	void SetCarLamps(const FSceneLook& Look);
	void TickScene(float Dt);
	void ScrollScene(float Dt);
	USceneComponent* ScenePart(const FString& Stage, const FString& Id) const;
	FVector RideShake() const;
	/** Sits somebody down at their spot if the scene has a seat there. */
	bool SitAtSpot(const FString& Who, USceneComponent* Fig, const USkeletalMeshComponent* Base);
	USceneComponent* AddSeqVehicle(bool bReal, const TCHAR* RealId, const FVector& Loc, float Yaw, const FLinearColor& Color, float Candelas);
	void AddBlinker(USceneComponent* Parent, const FVector& Loc, const FLinearColor& Color, float Candelas, float Every, float Phase);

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
	/** Whoever of the companions stands nearest to that place on the stage of the moment, borrowed. */
	struct FMoPlayer* NextTo(const FVector& Place);
	/** Where the player, first, and the companions present stand on that stage while a moment plays, on their feet. */
	TArray<FVector> PartyPlaces(const FString& Stage, bool bGotOut);
	/** The first of these views, each from where and at what, that neither the party's car nor somebody's back stands in. */
	FWRShot PickView(const FString& Stage, bool bGotOut, const TArray<TPair<FVector, FVector>>& Views, float FOV);
	/** A hand in frost on a window. Hidden until it is shown. */
	USceneComponent* AddPrint(const FVector& At, float Yaw, bool bLeft = false);
	void WeighOn(FMoPlayer& P);
	void ReadyPlayer(struct FMoPlayer& P, const FString& RealId);
	void GiveBack(struct FMoPlayer& P);
	/** Somebody of the party is acting: nothing else moves them. */
	bool IsActing(const FString& Who) const;
	void StartMoment(const FString& EventId, const FString& Stage);
	void SettleMoment();
	void DinerIntro(FWRSequence& S);
	void DinerOutcome(FWRSequence& S, const FString& ChoiceId, const FString& Text);
	USceneComponent* LayPlace(int32 i);
	/** The kid by the road, and the gas stop she gets out at. */
	void KidIntro(FWRSequence& S);
	void KidOutcome(FWRSequence& S, const FString& ChoiceId, const FString& Text);
	void GasIntro(FWRSequence& S);
	void GasOutcome(FWRSequence& S, const FString& ChoiceId, const FString& Text);
	void SeatKid(struct FMoPlayer& Kid);
	/** Somebody from another opening, met on the road (events g_...): what stands around them, what they hold, how it begins and how each answer ends. */
	void GuestPlace(const FString& Id, bool bReal);
	USceneComponent* GuestThings(struct FMoPlayer& P, const FString& Id, bool bSeated = false);
	FVector CarSeat(int32 Seat) const;
	void GuestIntro(FWRSequence& S, const FString& EventId);
	void GuestOutcome(FWRSequence& S, const FString& EventId, const FString& ChoiceId, const FString& Text);
	/** The voice on the radio, and what is at the marker post when they go to look. */
	void VoiceIntro(FWRSequence& S);
	void VoiceOutcome(FWRSequence& S, const FString& ChoiceId, const FString& Text);
	void VoiceRoad(FWRSequence& S, const FString& ChoiceId, const FString& Text);
	UPointLightComponent* AddRadio(const FVector& Seat);
	/** The town meeting in the church hall. */
	void HallIntro(FWRSequence& S);
	USceneComponent* AddChair(const FVector& At, int32 Name = 0);
	/** The boxes the waitress sent along. Inside: 0 shut, 1 open and empty, 2 open with pie. */
	USceneComponent* AddPieBox(USceneComponent* On, const FVector& At, float Yaw, int32 Inside = 0);
	void BoxIntro(FWRSequence& S, const FVector& C, bool bGotOut);
	void BoxOutcome(FWRSequence& S, const FVector& C, const FString& ChoiceId, const FString& Text);
	void HallOutcome(FWRSequence& S, const FString& ChoiceId, const FString& Text);
	/** The ten nights in WRNights.inl: around a fire, in the room with the stove, in the car. */
	friend struct FWRNight;
	/** The last bridge, WRBridge.inl. bHold: the pin has just been given back. */
	friend struct FWRBridge;
	void BridgeIntro(FWRSequence& S, bool bHold);
	void BridgeOutcome(FWRSequence& S, const FString& ChoiceId, const FString& Text);

	/** The endings you earn, acted (WREndings.inl). Null: this one is only read. */
	friend struct FWREnding;
	TSharedPtr<FWRSequence> BuildEnding();
	/** The last picture of an acted ending is on the set. */
	bool ShowsEnding() const;
	/** An acted ending, or a page of the calling, has air of its own: how thick it is and how much it snows, on the page too. Below 0: the weather's. */
	float AirFog = -1.f, AirSnow = 0.f;
	static constexpr float DawnFog = 0.001f;
	/** What the moment on the set belongs to is over: another event, or no ending any more. */
	bool PropsAreOld() const;
	/** The scene leaves the set, for what the page shows next. */
	void LeaveEnding();
	void EndEnding();
	void AddCandle(const FVector& At);
	void DinerDoor();
	void NightIntro(FWRSequence& S, const FString& EventId, const FVector& C);
	/** The stops in WRStops.inl. */
	friend struct FWRStop;
	friend struct FWRStopA; friend struct FWRStopB; friend struct FWRStopC; friend struct FWRStopD; friend struct FWRStopE;
	void StopIntro(FWRSequence& S, const FString& EventId);
	void StopOutcome(FWRSequence& S, const FString& EventId, const FString& ChoiceId, const FString& Text);
	void NightOutcome(FWRSequence& S, const FString& EventId, const FVector& C, const FString& ChoiceId, const FString& Text);
	USceneComponent* AddDog(const FVector& At, float Yaw, bool bLies = false);
	/** Whose voice it is. */
	FString VoiceOf;
	/** Who the page on the screen happens to, when it is acted without being an event (FWRScreen::Act), and how it goes on: "" is the beginning. */
	FString ActWho() const;
	FString ActHow() const;
	/** The boots of our own people are a part of their clothes that can be hidden; the feet are models of their own. Without those the boots stay on. */
	void BareFeet(struct FMoPlayer& P, bool bOn);
	void HideBoots(USkeletalMeshComponent* Base, bool bBare);
	bool LeftBoots(USceneComponent* Under);
	/** The dawn, WRDawn.cpp: the Sleeper's measures, one part of it, and the people on the ice in five groups. */
	const FWRJ& ReadSleeper();
	USceneComponent* SleeperPart(USceneComponent* Parent, const FString& Part, const FVector& Where);
	TArray<USceneComponent*> AddCrowd(const FVector& On, int32 Many, float Near, float Far, float Wide, float Lane);
	void AddTracks(const TArray<FVector>& Line, float Small = 1.f, TArray<TWeakObjectPtr<USceneComponent>>* Out = nullptr);
	void SwingDoor(FWRSequence& S, float Open, float Shut);
	void EndMoment();
	void TickMoment(float Dt);
	void HoldProp(struct FMoPlayer* P, int32 Kind, float From = -1.e6f, float DropT = 1.e6f, const FVector& DropAt = FVector::ZeroVector, float DropYaw = 0.f);
	FTransform CarPlace(const FString& Stage) const;
	/** How far the party's car reaches forward: its lamps, or what it carries in front of them ("front" in art.json, a plough blade). */
	float CarFront() const;
	void MeasureCar(bool bReal, float& Front, float& Back, FVector& Driver, bool& bTall) const;
	void DriveAway(FWRSequence& S, USceneComponent* Car, float T, const FVector& From, const FVector& Along, bool bTurn);
	TArray<FString> PartyOnFeet() const;
	FString WhoFell() const;
	UMaterialInterface* RealMaterial(const FWRJ& M);
	USkeletalMeshComponent* AddRealPerson(USceneComponent* Parent, const FString& Who, float Phase);
	void PoseReal(USkeletalMeshComponent* Base, const FString& Who, bool bSit, bool bDrive, float Phase);
	float RealHips(const USkeletalMeshComponent* Base) const;
	/** -WRFaces=walt,irene: these people side by side in plain light, to judge a face or a coat. True while it owns the camera. */
	bool FaceLineUp(FVector& Pos, FRotator& Rot, float& FOV, float& Focus);
	USceneComponent* AddRealVehicle(USceneComponent* Parent, const FString& Id, const FVector& Loc, const FRotator& Rot, bool bBroken = false);
	void AddRealLamps(USceneComponent* Vehicle, const FString& Id, float Head, float Tail, float Cabin);
	void AddRealRoadTile(USceneComponent* Parent, float X, float Y, float Under = 21.f);
	void AddRealTree(USceneComponent* Parent, const FVector& Loc, float Yaw, float Scale);
	// our own snow-covered things (WRSnow.cpp)
	float WindYaw(const USceneComponent* Parent) const;
	float PineYaw(const USceneComponent* Parent, float Chance) const;
	UStaticMeshComponent* AddSnowPiece(USceneComponent* Parent, const FString& Slot, const FVector& Loc, float Yaw, const FVector& Scale = FVector::OneVector);
	UStaticMeshComponent* AddOwnTree(USceneComponent* Parent, const FVector& Loc, float Yaw, float Scale);
	void SwayPines(float Strength);
	void AddLeeSnow(USceneComponent* Vehicle, const UStaticMesh* Body);
	bool AddRoofCap(USceneComponent* Vehicle, const FWRJ& Cap, float Top);
	void AddSnowy(USceneComponent* Parent, const FWRJ& List);
	UPROPERTY(Transient) TMap<TObjectPtr<UMaterialInterface>, TObjectPtr<UMaterialInstanceDynamic>> PineMids;
	TSharedPtr<FWRSequence> BuildRealCrash();
	void AddOpeningSubs(FWRSequence& S, bool bToVoice = false);
	/** Puts a line of data/radio_lines.json at this second. Returns when it has been said. */
	float Say(FWRSequence& S, const FString& Id, float At);
	float VoicePan(const FString& Who, float* Away = nullptr) const;
	float LeaverT = 0.f;
	/** The shot of the last picture, to notice a cut. */
	int32 SeqCamWas = INDEX_NONE;
	/** The wreck opening plays: the snow comes thick and hard. */
	bool bRealStorm = false;
	/** An acted intro written as data, data/intro_<opening>.json (WRIntro.cpp). Null if this opening has none. */
	TSharedPtr<FWRSequence> BuildIntro(const FString& OpeningId);
	void BuildSet(const FWRJ& J, USceneComponent* Land, bool bReal, TMap<FString, USceneComponent*>& Named, const FWRSetHooks* Hooks = nullptr);
	/** Such an intro is playing with the realistic people and vehicles, whatever stage the game is on. */
	bool bRealIntro = false;
	/** A sound of the intro that goes on until the first day (the horn down the line). Empty: none. */
	FString AfterSound;
	float AfterVolume = 0.f;
	float SeqFocus = 1500.f, SeqStop = 4.f;

	TArray<float> AutoShots; int32 AutoShotIndex = 0;
	TMap<FString, TWeakObjectPtr<USceneComponent>> SeqNamed;
	UPROPERTY(Transient) TObjectPtr<UPointLightComponent> MirrorLight;
	UPROPERTY(Transient) TObjectPtr<UPointLightComponent> FlashLight;
	float FlashTime = 0.f;
	void Flash(const FVector& At, const FLinearColor& Color, float Candelas);
	float SeqTime = 0.f;
	/** How long the last picture has waited for words: people go on moving in it. */
	float SeqOver = 0.f;
	/** The line that is said now has a recording; its picture is the other side. */
	bool bSeqVoiced = false, bSeqListen = false;
	/** Seconds of black left after a sequence, while everybody takes up their pose for the screen that follows. */
	float AfterBlack = 0.f;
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
	void TickSound(float Dt);
	void SoundOnLine(const FString& Text, float Seconds);
	void SoundLineOver();
	void HushNow();
	void ResetSound();
	/** What data/sound.json says about the event on screen. */
	const FWRJ& SoundEvent() const;
	FWRJ SoundData;
	FWRJ TalkData;
	FWRJ SleeperData;
	struct FSoundCue { float At = 0.f, Vol = 1.f, Side = 0.f; int32 Loop = -1; FName Sound; FString On; bool bEnd = false, bBare = false, bLine = false; float Hold = 0.f, Delay = 0.f; };
	void PlayCue(const FSoundCue& Q);
	/** What a cue has made of a loop, until the page changes. */
	struct FLoopSaid { bool bSaid = false; FName Name; float Vol = 0.f; };
	FLoopSaid LoopSaid[4];
	/** The line that starts the quiet, and whether it has been said. */
	FString HushOn;
	bool bHushHeard = false;
	/** How long after the start of its line the quiet comes, and when that is; under 0 when it is not on its way. */
	float HushDelay = 0.f, HushAt = -1.f;
	FName MusicWant;
	float MusicWantVol = 0.f;
	float LineHold = 0.f;
	TArray<FSoundCue> SoundCues;
	/** The place that is heard, the page whose cues are running, the choice made last, and the single sound heard last. */
	FString SoundPlace, SoundPage, LastChoice, SinglePlace, LastSingle;
	float SoundClock = 0.f, NextSingle = -1.f;
	bool bHush = false, bMusicRest = false;
	float MusicClock = 0.f;
	FName MusicNow;
	int32 WiperBeat = 0;
	/** Whether somebody stays turned the way they are while they speak: sitting, lying, acting, or busy with something. */
	bool KeepsFacing(const FString& Who) const;
	/** How far beside the camera somebody who can turn looks while they speak (TickFigures). */
	float BesideCamera(const USceneComponent* Fig) const;
	/** From where a close-up is filmed: the side that shows the face, with nobody and nothing in the way. */
	struct FFocusPick
	{
		FString Who, Stage;
		FVector At = FVector::ZeroVector, Way = FVector::ForwardVector;
		/** The way the face looks, and how far away the camera is. */
		float Face = 0.f, Far = 320.f;
		/** No side is any good: no close-up. */
		bool bNone = false;
	};
	FFocusPick PickFocus(const USceneComponent* Fig, const FVector& Head, const FVector& Line) const;
	mutable FFocusPick FocusPick;
	/** Which way the turned-away face of the speaker looks in the picture: 1 to the right, -1 to the left. */
	float FacingSide(const USceneComponent* Fig, const FRotator& View) const;
	/** Whether the choice on screen belongs to one of the frightening events. bTenseShot is the same for the camera, and changes only on its cut. */
	bool IsTenseChoice() const;
	/** The camera behind the text: the moment's own, or the one of the stage. Null if the stage has none. */
	const FWRShot* RestShot() const;
	/** Where the face in close-up goes in the frame: -1 to the left, 1 to the right. Chosen when the line starts, so that it does not jump when they turn. 0: not chosen yet. */
	mutable float FocusSide = 0.f;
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
	/** The flakes of the realistic look: soft specks that face the camera, drawn out along the wind. */
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> SoftFlakes;
	bool bSoftSnow = false;
	/** Powder in the air: "puff" shapes of the intros. Null where the engine material is missing or the look is low-poly. */
	UPROPERTY(Transient) TObjectPtr<UStaticMesh> PuffPlane;
	UPROPERTY(Transient) TObjectPtr<UTexture2D> PuffTexture;
	UPROPERTY(Transient) TObjectPtr<UMaterialInterface> PuffMaterial;
	UStaticMeshComponent* AddPuff(USceneComponent* Parent, const FVector& Loc, float Wide, float High, const FLinearColor& Color, float Opacity);
	UPROPERTY(Transient) TObjectPtr<UExponentialHeightFogComponent> Fog;

	// the weather of the realistic look (WRStorm.cpp)
	static FVector StormWind();
	void BuildStorm();
	bool TickStorm(float Dt, bool bRoom, const FLinearColor& Air);
	void TickBeams(float Dt);
	void AddRoofSnow(USceneComponent* Parent, const FVector& At, const FVector2D& Size);
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> PlumeMid;
	UPROPERTY(Transient) TObjectPtr<UStaticMesh> PlumeMesh;
	void LetSettle(UMeshComponent* Cloth);
	void TickSettled(float Dt, const TArray<FBox>& Rooms, bool bCut);
	/** Four depths of flakes, the loose snow on the ground, the banks of fog; and the material of each. */
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> StormParts;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> StormMids;
	UPROPERTY(Transient) TObjectPtr<UMaterialInterface> SettledMat;
	struct FSettled { TWeakObjectPtr<UMeshComponent> Cloth; float Much = 0.f; bool bOn = false, bSeen = false; };
	TArray<FSettled> Settled;
	float SettledWait = 0.f, BeamWait = 0.f;
	TMap<TWeakObjectPtr<ULocalLightComponent>, FHeld> LampBeams;
	int32 StormSheets = 0, StormFog = 0, StormRooms = 0;
	bool bStormOn = false, bStormReady = false, bStormTold = false;
	float StormAsk = 0.f;
	TArray<TWeakObjectPtr<UStaticMeshComponent>> Plumes;
	/** How deep the quiet of this event is (WRSound.cpp), and how far the lens is inside a house. */
	float HushDepth = 1.f, LensIn = 0.f;
	// the new picture (WRRender.cpp). Off unless the debug menu says so
	float Pic(const TCHAR* Key, float Default) const;
	void ApplyPicture();
	bool CanBounce();
	float PictureBlur() const;
	float FlatLeft() const;
	float MoonLeft() const;
	void SoftenLight(ULightComponent* L) const;
	void TickSoftLights(float Dt);
	void TickPicture(float Dt, bool bRoom, const FLinearColor& Air);
	/** Daylight (WRRender.cpp): how much of it there should be now, 0 at night to 1 at noon, and how much there is. */
	float DayWanted() const;
	void TickDay(float Dt);
	float DayNow = 0.f, DuskLeft = 1.f;
	int32 DuskDay = -1;
	FString DayStage;
	FLinearColor MoonTintNow = FLinearColor(0.55f, 0.68f, 1.f);
	void NoteCut(const FVector& Pos, const FRotator& Rot, float FOV);
	void TickSurfaces();
	void SetFinish(UStaticMeshComponent* C, const FString& Finish);
	void Resurface(UStaticMeshComponent* C);
	void ShowSurfaces(bool bShow);
	void AuditMaterials() const;
	UPROPERTY(Transient) TObjectPtr<USkyLightComponent> Sky;
	UPROPERTY(Transient) TMap<FString, TObjectPtr<UTextureCube>> Skies;
	UPROPERTY(Transient) TObjectPtr<UMaterial> SurfaceMat;
	UPROPERTY(Transient) TMap<FString, TObjectPtr<UMaterialInstanceDynamic>> SurfaceMids;
	bool bPicture = false, bBounceOn = false, bBounceTold = false, bSurfaceOn = false, bSurfaceReady = false, bSurfaceTold = false, bLastWalk = false, bLastFilm = false;
	int32 PictureLevel = 0;
	float LevelWas[4] = { 3.f, 3.f, 3.f, 100.f };
	float SoftWait = 0.f, LastFOV = 0.f, SkyPart = 0.f;
	double SurfaceAsk = 0.0, SurfaceFrom = 0.0;
	FVector LastPos = FVector::ZeroVector;
	FRotator LastRot = FRotator::ZeroRotator;

	/** How far the wind has carried the air since the scene began, and how far the flakes have come down. */
	FVector StormBlow = FVector::ZeroVector;
	float StormFall = 0.f;
	/** 0 to 1: the gust blowing now, and how far the storm has gone quiet because something is wrong. */
	float Gust = 0.f, Calm = 0.f, GustTime = 0.f;
	FString StormStage;
	/** The rooms of the place walked now, and the colour of its air. */
	TArray<FBox> WalkDry;
	FLinearColor WalkHaze = FLinearColor(0.018f, 0.026f, 0.05f);
	UPROPERTY(Transient) TObjectPtr<UDirectionalLightComponent> Moon;
	/** The one plane of snow under every place. */
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> SnowField;
	UPROPERTY(Transient) TObjectPtr<ACameraActor> Camera;

	TMap<FString, FWRStageDef> Stages;
	TArray<float> FlickerBase;
	/** What goes on moving in a place of data/scenes.json: a lamp or glowing shape that flickers, a part that swings. */
	struct FAlive
	{
		TWeakObjectPtr<ULightComponent> Light; TWeakObjectPtr<UMaterialInstanceDynamic> Glow; TWeakObjectPtr<USceneComponent> Part;
		FLinearColor Color = FLinearColor::White; FRotator Rest = FRotator::ZeroRotator, Swing = FRotator::ZeroRotator;
		/** Blink: on and off once in so many seconds. */
		float Full = 0.f, Flicker = 0.f, Stutter = 0.f, Blink = 0.f, Phase = 0.f, Every = 3.f;
		/** The answers after which it is dark. */
		TArray<FString> Ends;
	};
	TArray<FAlive> Alive;
	TArray<FVector> CarSeats;
	FString BuiltCarId;

	struct FFlake { FVector Offset; float Speed; };
	TArray<FFlake> Flakes;
	float SnowAmount = 1.f, SnowTarget = 1.f;
	int32 LastActive = -1;
	bool bInputSet = false;
	bool bEndingLayout = false;
	float FogDensity = 0.02f, FogTarget = 0.02f;
	FLinearColor AirHaze = FLinearColor(0.018f, 0.026f, 0.05f); // of the scene on show
	bool bOwnHaze = false;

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
	/** The site being walked is built from the realistic parts. */
	bool bSiteReal = false;
	void AddRealPickup(USceneComponent* Grp, const FString& Kind, const FLinearColor& Col);
	TArray<FBox2D> WalkBlocks;
	/** How high each of WalkBlocks is; nothing is seen through the high ones. 0: low or unknown. */
	TArray<float> WalkTops;
	bool WalkSees(const FVector2D& To) const;
	bool WalkSees(const FVector2D& From, const FVector2D& To) const;
	/** Somebody beside a tree outside the fence. Noticed or come close to, they turn and walk off into the snow, and stand somewhere else later. */
	struct FWatchSpot { FVector2D At, Away; };
	TWeakObjectPtr<USceneComponent> Watcher;
	TWeakObjectPtr<USkeletalMeshComponent> WatcherBody;
	TArray<FWatchSpot> WatchSpots;
	int32 WatchAt = 0;
	enum class EWatch : uint8 { Stands, Leaves, Gone } WatchState = EWatch::Stands;
	float WatchTime = 0.f, WatchYaw = 0.f, WatchGaze = 0.f, WatchPace = 0.f, WatchSteps = 0.f;
	void PlaceWatcher(USceneComponent* G, const TArray<FVector2D>& Trunks, int32 SiteSeed);
	void TickWatcher(const FVector2D& Ahead, float Dt);
	TArray<FWalkPoint> WalkPoints;
	TArray<FWalkPickup> WalkPickups;
	TArray<int32> WalkCarried;
	TArray<FVector2D> WalkTrail;
	TArray<FString> WalkFollowers;
	TMap<FString, float> WalkSteps, WalkWeights;
	FVector2D WalkPos = FVector2D::ZeroVector;
	float WalkYaw = 0.f, WalkPitch = 0.f;
	float WalkTimeLeft = 0.f, WalkTimeTotal = 1.f, WalkClock = 0.f, WalkBob = 0.f;
	int32 WalkTarget = -1;
	bool bWalkAtCar = false;
	FWRWalkHud WalkHud;

	void BuildSite(const FString& SiteId, int32 SiteSeed);
	void EndWalk(bool bLate);
	/** Takes the site away again, whatever was picked up. */
	void CloseSite();
	void TickWalk(float Dt);
	void AutoWalk(float Dt);
	TSharedPtr<struct FWRVigil> Vigil;
	void BuildVigil();
	void TickVigil(float Dt);
	void ShowVigil(float Dt);
	void EndVigil();
	void CloseVigil();
	/** Plays the watch by itself, for a test start or a film: the word "vigil" in a script. */
	bool bVigilBot = false;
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
	/** The stock, seen on the car: tins, bottles, cans, doses and parts (WRSupplies.cpp, data/supplies.json). */
	void UpdateSupplies();
	void ClearSupplies();
	void BuildSupplyArea(USceneComponent* Parent, const FWRJ& Areas);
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
