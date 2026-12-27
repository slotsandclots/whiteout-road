// Tiny animation stand-ins made in code, needing no animation asset: a relaxed standing pose (arms down) instead of
// the arms-out build pose, and a sitting pose for people in a car or on the bus, with a little breathing in it.
#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimInstanceProxy.h"
#include "WRCabin.h"
class UAnimSequence;
struct FWRJ;
#include "WRPoseAnim.generated.h"

struct FWRPoseProxy : public FAnimInstanceProxy
{
	FWRPoseProxy() {}
	FWRPoseProxy(UAnimInstance* In) : FAnimInstanceProxy(In) {}
	virtual void PreUpdate(UAnimInstance* In, float DeltaSeconds) override;
	virtual bool Evaluate(FPoseContext& Output) override;
	float ArmDrop = 38.f;
	bool bSit = false;
	/** Hands up on a steering wheel instead of in the lap. */
	bool bDrive = false;
	/** Seconds, offset per person so that nobody breathes in step. */
	float Phase = 0.f, Now = 0.f;
	/** Asleep in the seat, 0 to 1, and where that is going: nobody drops off or wakes from one picture to the next. */
	float Sleep = 0.f, SleepTo = 0.f;
	/** How far below its first place the seat is (cm), so that the head stays under the roof: the arms go up by that much to the wheel. */
	float Low = 0.f;
	/** How far the feet come up and forward from where they hang (cm), so that the shoes stay on the floor of the car. */
	float Legs = 0.f;
	/** The wheel pulled over, -1 to 1; thrown about, 0 to 1. */
	float Steer = 0.f, Flail = 0.f;
	/** Going over: how far they hang to their right, -1 to 1; heads down behind the seat in front, 0 to 1. */
	float Lean = 0.f, Duck = 0.f;
	/** Turned to look at something, degrees to the right, and the head going down on a word. */
	float LookYaw = 0.f, Nod = 0.f;
	/** Where the wrists go to hold the wheel, in the space of the body. */
	FVector WheelL = FVector::ZeroVector, WheelR = FVector::ZeroVector;
	bool bWheel = false;
	/** Talking, listening and riding along in a car (WRCabin.h). */
	FWRSeatAct Act;
};

UCLASS(Transient, NotBlueprintable)
class UWRPoseAnim : public UAnimInstance
{
	GENERATED_BODY()
protected:
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override { return new FWRPoseProxy(this); }
};

UCLASS(Transient, NotBlueprintable)
class UWRSitAnim : public UAnimInstance
{
	GENERATED_BODY()
public:
	void Setup(bool bDrive, float Phase) { FWRPoseProxy& P = GetProxyOnGameThread<FWRPoseProxy>(); P.bDrive = bDrive; P.Phase = Phase; P.Sleep = P.SleepTo = 0.f; P.Low = P.Legs = 0.f; P.Act = FWRSeatAct(); }
	void Rest(bool bAsleep, bool bAtOnce) { FWRPoseProxy& P = GetProxyOnGameThread<FWRPoseProxy>(); P.SleepTo = bAsleep ? 1.f : 0.f; if (bAtOnce) { P.Sleep = P.SleepTo; } }
	void SitLow(float Cm, float LegsCm) { FWRPoseProxy& P = GetProxyOnGameThread<FWRPoseProxy>(); P.Low = Cm; P.Legs = LegsCm; }
	void Hang(float Lean, float Duck) { FWRPoseProxy& P = GetProxyOnGameThread<FWRPoseProxy>(); P.Lean = Lean; P.Duck = Duck; }
	void LookAt(float Yaw, float Nod) { FWRPoseProxy& P = GetProxyOnGameThread<FWRPoseProxy>(); P.LookYaw = Yaw; P.Nod = Nod; }
	void Live(const FWRSeatAct& Seat) { GetProxyOnGameThread<FWRPoseProxy>().Act = Seat; }
	void Act(float Steer, float Flail) { FWRPoseProxy& P = GetProxyOnGameThread<FWRPoseProxy>(); P.Steer = Steer; P.Flail = Flail; }
	void HoldWheel(const FVector& L, const FVector& R) { FWRPoseProxy& P = GetProxyOnGameThread<FWRPoseProxy>(); P.WheelL = L; P.WheelR = R; P.bWheel = true; }
protected:
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override { FWRPoseProxy* P = new FWRPoseProxy(this); P->bSit = true; return P; }
};

/** What a mouth is doing: how far open, lips rounded, lips drawn wide, lips closed. All 0 to 1. */
struct FWRMouth { float Open = 0.f, Round = 0.f, Wide = 0.f, Shut = 0.f, Loud = 0.f; };

/** A recorded line as mouth shapes: how loud the voice is says how far the jaw opens, the letters of the text say what the lips do. */
struct FWRSpeech
{
	static constexpr float Rate = 60.f;
	TArray<FWRMouth> Shapes;
	float Length = 0.f;
	bool Load(const FString& WavPath, const FString& Text);
	FWRMouth At(float Time) const;
};

/**
 * The head: follows the neck of the body it hangs on, wears one mood, speaks and looks. It moves no bone of the face itself:
 * the face's own rig (RigLogic, in the mesh's post-process) turns the "CTRL_expressions_..." curves into muscles.
 */
struct FWRFaceProxy : public FAnimInstanceProxy
{
	FWRFaceProxy() {}
	FWRFaceProxy(UAnimInstance* In) : FAnimInstanceProxy(In) {}
	virtual void PreUpdate(UAnimInstance* In, float DeltaSeconds) override;
	virtual bool Evaluate(FPoseContext& Output) override;
	const UAnimSequence* Mood = nullptr;
	float Now = 0.f, EyeYaw = 0.f, EyePitch = 0.f;
	/** How large the head is on this body: a child's head is nearly as large as a grown person's. */
	float HeadSize = 1.f;
	/** How much of a mood and of speech reaches the face. The clips were acted by grown-ups; on a small face the same movement is a grimace. */
	float Feel = 1.f;
	int32 HeadBone = INDEX_NONE;
	bool bHeld = false;
	/** The eyes are led all the time, straight ahead too, and close when they are told to. */
	bool bLive = false;
	float Blink = 0.f;
	FWRMouth Mouth;
	TArray<int32> BodyBone, BodyParent;
	TArray<FTransform> BodyPose;
	TWeakObjectPtr<const USkinnedAsset> MapFor;
};

UCLASS(Transient, NotBlueprintable)
class UWRFaceAnim : public UAnimInstance
{
	GENERATED_BODY()
public:
	void Setup(UAnimSequence* InMood, float Phase) { Mood = InMood; FWRFaceProxy& P = GetProxyOnGameThread<FWRFaceProxy>(); P.Mood = InMood; P.Now = Phase; }
	/** Another mood at once, so on a cut or in the dark. Held: the face stays as it is, and nothing in it moves any more. */
	void Wear(UAnimSequence* InMood, bool bHeld) { FWRFaceProxy& P = GetProxyOnGameThread<FWRFaceProxy>(); if (InMood) { Mood = InMood; P.Mood = InMood; } P.bHeld = bHeld; }
	void SizeHead(float Size) { GetProxyOnGameThread<FWRFaceProxy>().HeadSize = Size; }
	void SoftenFace(float Share) { GetProxyOnGameThread<FWRFaceProxy>().Feel = Share; }
	void Speak(const FWRMouth& M) { GetProxyOnGameThread<FWRFaceProxy>().Mouth = M; }
	/** Degrees, to the person's right and up. */
	void LookWithEyes(float Yaw, float Pitch) { FWRFaceProxy& P = GetProxyOnGameThread<FWRFaceProxy>(); P.EyeYaw = Yaw; P.EyePitch = Pitch; }
	/** The same, and blinking, for as long as somebody sits in a car. Off: the face looks after itself again. */
	void Live(bool bOn, float Yaw, float Pitch, float Blink) { FWRFaceProxy& P = GetProxyOnGameThread<FWRFaceProxy>(); P.bLive = bOn; P.EyeYaw = Yaw; P.EyePitch = Pitch; P.Blink = Blink; }
protected:
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override { return new FWRFaceProxy(this); }
	UPROPERTY() TObjectPtr<UAnimSequence> Mood;
};

/** One movement from data/moves.json: where hips, hands, feet and head are over time. See the note in that file. */
struct FWRMove
{
	enum ETrack { Hips, Lean, TurnBy, Tilt, Bend, Twist, Head, HandL, HandR, ElbowL, ElbowR, PalmL, PalmR, ArmL, ArmR, FootL, FootR, KneeL, KneeR, LegL, LegR, SoleL, SoleR, ChestL, ChestR, ToeL, ToeR, Count };
	struct FTrack { TArray<float> T; TArray<FVector> V; };
	float Length = 0.f;
	FTrack Tracks[Count];
	bool Read(const FWRJ& J);
	/** Smooth, and exactly still between two equal keys: what is planted cannot slide. */
	FVector At(ETrack Track, float Time) const;
};

/** What a person is doing right now: a movement, a walk and an idle, blended by weight. */
struct FWRMoveState
{
	TSharedPtr<const FWRMove, ESPMode::ThreadSafe> Move;
	float MoveTime = 0.f, MoveWeight = 0.f;
	/** Left and right swapped, so that two people using the same movement do not look alike. */
	bool bMirror = false;
	/** How they stand once they are there: a movement that repeats, blended over the idle. */
	TSharedPtr<const FWRMove, ESPMode::ThreadSafe> Hold;
	float HoldTime = 0.f, HoldWeight = 0.f;
	bool bHoldMirror = false;
	/** Hold is a movement they come from, not one that repeats. */
	bool bHoldOnce = false;
	float WalkTime = 0.f, WalkWeight = 0.f, IdleTime = 0.f;
	/** Above 0: WalkTime counts strides instead of seconds, at a whole number the left foot comes down, and the walk has this many of them. */
	int32 Strides = 0;
	/** How badly they sway while walking and standing, 0 to 1. */
	float Unsteady = 0.f;
	float Clock = 0.f;
	/** The head, and the chest a little, turned towards somebody (degrees); the feet stay where they are. */
	float Look = 0.f;
	/** Left and right foot while the body turns over them: how far each still points another way, and how high it is lifted. */
	float FootTurn[2] = { 0.f, 0.f }, FootLift[2] = { 0.f, 0.f };
	/** In a car with low seats: how far the feet come up and forward from where the movement has them, cm. */
	float LegsUp = 0.f;
	/**
	 * Where the feet stand on the ground, 0: wherever the movement has them, 1: there and nowhere else. Left and right: the place under the ankle in the space
	 * of the body (Z: how high it is lifted), which way it points and how far the heel is up (degrees; below 0 the toes).
	 */
	float Feet = 0.f;
	/** 1: hands keep out of the skirt of a winter coat, 0: they go where the movement puts them */
	float ArmsOut = 0.f;
	FVector Foot[2] = { FVector::ZeroVector, FVector::ZeroVector };
	float FootYaw[2] = { 0.f, 0.f }, FootHeel[2] = { 0.f, 0.f };
	/** A turn goes through the body from the top down (degrees to the right): the head and the chest are ahead of it, the hips stay with the feet. */
	float TurnHead = 0.f, TurnChest = 0.f, TurnHips = 0.f;
	/** The weight over the foot that stands, forward as they get going, and into a bend (degrees to the right). */
	FVector Sway = FVector::ZeroVector;
	float LeanOn = 0.f, LeanIn = 0.f;
	/** 0 to 1: bent forward with the head down, by snow, by weariness or by pain; and shoulders drawn up and arms close to the body, by the cold. */
	float Droop = 0.f, Cold = 0.f;
	/** 1: on their own feet, 0: sitting, kneeling or lying, or on the way between. */
	float Stands = 1.f;
	/** Over everything else: turned to look at something (degrees to the right), and flinching, 0 to 1. */
	float LookYaw = 0.f, Startle = 0.f;
	/** The head going down on a word, degrees. */
	float Nod = 0.f;
	/** The right hand held out to a point, in the space of the body. */
	FVector Reach = FVector::ZeroVector;
	float ReachWeight = 0.f;
};

struct FWRMoveProxy : public FAnimInstanceProxy
{
	FWRMoveProxy() {}
	FWRMoveProxy(UAnimInstance* In) : FAnimInstanceProxy(In) {}
	virtual bool Evaluate(FPoseContext& Output) override;
	void PoseMove(FPoseContext& Output, const FWRMove& M, float T, bool bM) const;
	void PoseWorn(FPoseContext& Output) const;
	void PoseFeet(FPoseContext& Output) const;
	void ClearArms(FPoseContext& Output, float W) const;
	FWRMoveState State;
	/** The part of the walk that has gone when a left foot comes down. Below 0: not measured yet. */
	float LeftDown = -1.f;
	const UAnimSequence* Walk = nullptr;
	const UAnimSequence* Idle = nullptr;
};

UCLASS(Transient, NotBlueprintable)
class UWRMoveAnim : public UAnimInstance
{
	GENERATED_BODY()
public:
	void Setup(UAnimSequence* InWalk, UAnimSequence* InIdle);
	void Set(const FWRMoveState& State) { GetProxyOnGameThread<FWRMoveProxy>().State = State; }
protected:
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override { return new FWRMoveProxy(this); }
	UPROPERTY() TObjectPtr<UAnimSequence> Walk;
	UPROPERTY() TObjectPtr<UAnimSequence> Idle;
};
