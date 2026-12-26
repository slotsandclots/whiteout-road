// What people in a car do with themselves: who looks at whom and for how long, the hand that goes along with a word, what a
// listener does, how a driver steals a glance, how bodies give with the road. No Unreal objects in here: the director says who
// sits where and who speaks (TickCabin in WRCabinStage.cpp), and gets back one FWRSeatAct a person for the seated pose (WRPoseAnim.cpp).
#pragma once

#include "CoreMinimal.h"

/** What somebody in a seat does in this moment. Degrees to their right, up, and over to their right. */
struct FWRSeatAct
{
	bool bOn = false;
	float Chest = 0.f, HeadYaw = 0.f, HeadPitch = 0.f, HeadTilt = 0.f, EyeYaw = 0.f, EyePitch = 0.f;
	/** The body: leaning forward, over to the right. */
	float Forward = 0.f, Side = 0.f;
	/** 0 to 1, over what the face does by itself. */
	float Blink = 0.f;
	/** Left and right hand, from the shoulder of that side: outward, forward, up, for an arm of 53 cm. How far the hand has gone there from where it rests. */
	FVector Hand[2] = { FVector::ZeroVector, FVector::ZeroVector };
	float HandWeight[2] = { 0.f, 0.f };
	/** Where the palm looks: outward, forward, up. */
	FVector Palm[2] = { FVector(0, 0, -1), FVector(0, 0, -1) };
	/** 0: an open hand, 1: a loose fist. */
	float Curl[2] = { 0.35f, 0.35f };
	/** Shoulders drawn up, degrees. */
	float Shrug = 0.f;
	/** Whoever drives: how far the wheel is turned, degrees to the left. */
	float Wheel = 0.f;
	/** How the hands rest: 0 on the thighs, 1 one in the other. */
	float Folded = 0.f;
};

/** How somebody uses their hands: openly, one heavy hand, small and close to the body, exactly, only the fingers. */
enum class EWRHabit : uint8 { Open, Heavy, Small, Exact, Fingers };

/** How somebody is, from data/cabin.json. */
struct FWRSeatNature { EWRHabit Habit = EWRHabit::Open; float Energy = 1.f, TalkHands = 0.7f, Fidget = 0.6f, Window = 0.5f, Lap = 0.2f; bool bBroad = false; };

/** The car on a bad road: centimetres up, degrees nose up, degrees over to the right; Hole: 1 when a wheel has just dropped into one, dying away. */
struct FWRRide { float Up = 0.f, Pitch = 0.f, Roll = 0.f, Hole = 0.f; /** The tail has come round: the nose points this many degrees to the right of the way it goes. */ float Slip = 0.f; /** What pushes everybody forward and to the right, as a part of their weight. */ float Forward = 0.f, Right = 0.f; };

/** Somebody in the car, as the director sees them. */
struct FWRSeated
{
	FString Who;
	/** The eyes, in the space of the car: forward, right, up. */
	FVector Eyes = FVector::ZeroVector;
	/** Their hands are on the wheel. */
	bool bDrives = false;
	bool bAsleep = false;
	/** Which side their window is on: -1 left, 1 right, 0 none. */
	float Window = 0.f;
	/** Somebody sits close on that side, left and right: no hand goes over there. */
	bool bBeside[2] = { false, false };
};

/** Who is speaking. Who is empty when nobody is; somebody who is not in the car (a radio) is looked at where Voice is. */
struct FWRSpoken
{
	FString Who;
	/** Goes up by one with every new line. */
	int32 Line = 0;
	float Age = 0.f, Length = 0.f;
	/** How loud the voice is now, 0 to 1. */
	float Loud = 0.f;
	/** Raised voice or a question. */
	bool bHot = false, bAsks = false;
	bool bVoiceSeen = false;
	FVector Voice = FVector::ZeroVector;
};

/** The sliders of the debug menu. */
struct FWRCabinDial { float Life = 1.f, Look = 1.f, Hands = 1.f, Idle = 1.f, Road = 1.f; };

class FWRCabin
{
public:
	void SetNature(const FString& Who, const FWRSeatNature& N) { Natures.Add(Who, N); }
	/** One step. Tense: something is out there, so nobody chats with their hands or stretches. Moving: the car is going. */
	void Tick(float Dt, float Clock, const TArray<FWRSeated>& People, const FWRSpoken& Said, bool bMoving, bool bTense, const FWRCabinDial& Dial);
	const FWRSeatAct* Act(const FString& Who) const { const FMind* M = Minds.Find(Who); return M ? &M->Act : nullptr; }
	void Forget() { Minds.Reset(); LastLine = -1; Speaker.Reset(); Before.Reset(); }
	/** What the car does to everybody in it, on top of the road: pushed forward when it brakes, and out of a bend, as a part of their weight. Before each Tick.
	 * Steer: how far the front wheels are turned (degrees to the right). Drifts: 0 to 1, how much of the slides and the pedal of RideAt there is, on a road that only goes by. */
	void Feel(float Forward, float Right, float Steer, float Drifts) { PushForward = Forward; PushRight = Right; Steered = Steer; Drift = Drifts; }
	/** The road at that moment. The same for the car, the lamps and everybody in it, who feel it a little later. */
	static FWRRide RideAt(float Clock);

private:
	enum class ELook : uint8 { Road, Person, Window, Lap, Mirror };
	enum class EHands : uint8 { None, Open, Point, Both, Chest, Rub, Wipe, Brace };
	/** A value that is pulled to where it should be and arrives without overshooting. */
	struct FEase
	{
		float X = 0.f, V = 0.f;
		void To(float Want, float Time, float Dt);
	};
	struct FMind
	{
		FWRSeatAct Act;
		FRandomStream Rng = FRandomStream(1);
		bool bNew = true, bSeen = false;
		ELook Look = ELook::Road;
		FString At;
		/** Seconds until they look somewhere else, and until they notice that somebody has begun to speak. */
		float LookLeft = 0.f, Notice = -1.f;
		float YawTo = 0.f, PitchTo = 0.f;
		/** A long turn stops for a moment on the way; how long a turn takes; a look with the eyes alone. */
		float Via = 0.f, ViaLeft = 0.f, TurnTime = 0.32f;
		bool bEyesOnly = false;
		/** Whoever drives: how long the eyes have been back on the road, and the hands' next correction. */
		float RoadFor = 9.f, WheelIn = 1.f, WheelTo = 0.f;
		FEase Wheel, Shut, Stress, Shrug;
		/** How long the eyes have rested on the same thing, how long the fingers still move, how long a jolt stays in the bones. */
		float HeldFor = 0.f, HeldMax = 1.8f, FingersLeft = 0.f, Jolt = 0.f;
		/** The next small thing somebody does while they only listen. */
		float SmallIn = 1.5f, AwayLeft = 0.f, AwayYaw = 0.f, AwayPitch = 0.f;
		FEase GazeYaw, GazePitch, Yaw, Pitch, Tilt, Chest, Forward, Side, Fold;
		float TiltTo = 0.f, SideTo = 0.f, ForwardTo = 0.f, FoldTo = 0.f;
		float BlinkIn = 1.f, BlinkAge = 9.f;
		float NodAge = 9.f, NodDeep = 0.f, NodIn = -1.f;
		/** The body on its hips, thrown forward and to the right (degrees), and how fast. */
		float Thrown[2] = { 0.f, 0.f }, ThrownV[2] = { 0.f, 0.f };
		EHands Hands = EHands::None;
		bool bLeft = false, bSinks = false;
		FEase HandUp[2], HandAt[2][3], PalmAt[2][3], Grip[2];
		int32 LinesSinceBig = 9, Beats = 1;
		float HandsAge = 0.f, HandsLength = 0.f, HandsRest = 2.f, HandsBig = 1.f, HandsVary = 0.f;
		float IdleIn = 4.f;
	};
	TMap<FString, FMind> Minds;
	TMap<FString, FWRSeatNature> Natures;
	int32 LastLine = -1;
	/** Who speaks, and who spoke before: that is who they are talking to. */
	FString Speaker, Before;
	bool bSaid = false;
	float PushForward = 0.f, PushRight = 0.f, Steered = 0.f, Drift = 0.f;
	/** Since anybody did a small thing, and since anybody held on: never two at once. */
	float SmallAgo = 9.f, BraceAgo = 9.f;

	void Choose(FMind& M, const FWRSeated& P, const TArray<FWRSeated>& People, const FWRSeatNature& N, bool bMoving, bool bTense);
	void LookTo(FMind& M, const FWRSeated& P, const TArray<FWRSeated>& People, const FWRSpoken& Said, ELook What, const FString& At, float For);
	void Begin(FMind& M, const FWRSeated& P, const FWRSeatNature& N, EHands What, float Length);
	void PoseHands(FMind& M, const FWRSeated& P, const FWRSeatNature& N, float Dt, float Much);
};
