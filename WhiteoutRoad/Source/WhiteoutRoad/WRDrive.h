// How a car moves on its springs, worked out from nothing but where it is: it dips when it brakes and nods back when it stands, leans out of a
// bend, and on snow its tail comes round a little late. No Unreal objects in here, so that a film made without Unreal can use the same.
//
// What it goes by: snow gives a tyre 0.2 to 0.3 of the car's weight to hold on with, ice 0.1 (docs/big-scenes.md, "Cars on snow"). So nothing here
// happens suddenly, and nothing stops short. The angles are about twice those of a real car: from outside, at night, the real ones cannot be seen.
#pragma once

#include "CoreMinimal.h"

/** A car on its springs, one step after the other. */
struct FWRSprings
{
	/** Nose up, over to the right (degrees), and how far the tail has come round: the nose points this much further to the right than the car goes. */
	float Pitch = 0.f, Roll = 0.f, Slip = 0.f;
	/** What everybody in it feels, as a part of their weight: pushed forward (braking), pushed to the right. */
	float Forward = 0.f, Right = 0.f;
	/** How far the wheels have turned (cm), how far the front ones are steered (degrees to the right), and how fast it goes (cm/s, below 0 backwards). */
	float Rolled = 0.f, Steer = 0.f, Speed = 0.f;

	/** At: on the ground. Yaw: the way it points, without Slip. Snow: 0 a dry road, 1 snow. */
	void Tick(const FVector2D& At, float Yaw, float Dt, float Snow = 1.f)
	{
		if (Dt <= 0.f) { return; }
		if (Dt > 0.02f && !bNew && Dt < 0.5f)
		{
			// a slow picture is walked through in small steps, or the springs would throw the car about
			const int32 N = FMath::CeilToInt32(Dt / 0.0167f);
			const FVector2D A = Was; const float Y = WasYaw, By = FRotator::NormalizeAxis(Yaw - WasYaw);
			for (int32 i = 1; i <= N; ++i) { Tick(A + (At - A) * ((double)i / N), Y + By * i / N, Dt / N, Snow); }
			return;
		}
		const FVector2D Went = At - Was;
		const float A = FMath::DegreesToRadians(Yaw), By = FRotator::NormalizeAxis(Yaw - WasYaw);
		const float Now = bNew ? 0.f : (float)(Went.X * FMath::Cos(A) + Went.Y * FMath::Sin(A)) / Dt;
		Was = At; WasYaw = Yaw;
		if (bNew || Went.Size() > 60.f + 6000.f * Dt || FMath::Abs(By) > 400.f * Dt + 4.f) { Settle(); bNew = false; bSet = true; return; } // put somewhere else, not driven there
		if (bSet) { Speed = Now; Turn = By / Dt; bSet = false; } // a scene may begin with the car already on its way
		Rolled += Now * Dt;
		const float Soft = 1.f - FMath::Exp(-Dt / 0.07f);
		const float Before = Speed;
		Speed += (Now - Speed) * Soft;
		Turn += (By / Dt - Turn) * Soft;
		// no tyre holds more than this, whatever the scene asks of the car
		Forward += (FMath::Clamp((Before - Speed) / (980.f * Dt), -0.4f, 0.4f) - Forward) * Soft;
		Right += (FMath::Clamp(-Speed * FMath::DegreesToRadians(Turn) / 980.f, -0.4f, 0.4f) - Right) * Soft;
		Swing(Pitch, VPitch, -4.5f * Forward, 8.2f, 0.3f, Dt);
		Swing(Roll, VRoll, 8.f * Right, 7.2f, 0.28f, Dt);
		Swing(Slip, VSlip, Speed > 0.f ? -22.f * Snow * Right : 0.f, 3.4f, 0.42f, Dt); // the tail hangs out of the bend, and swings past the middle when it is over
		const float Bend = FMath::Abs(Speed) > 25.f ? FMath::RadiansToDegrees(FMath::Atan2(FMath::DegreesToRadians(Turn) * 290.f, FMath::Abs(Speed))) * (Speed < 0.f ? -1.f : 1.f) : Steer;
		Steer += (FMath::Clamp(Bend - Slip * 1.2f, -32.f, 32.f) - Steer) * (1.f - FMath::Exp(-Dt / 0.15f)); // against the slide
	}
	void Settle() { Pitch = Roll = Slip = Forward = Right = Steer = Speed = Turn = VPitch = VRoll = VSlip = 0.f; }

private:
	bool bNew = true, bSet = false;
	FVector2D Was = FVector2D::ZeroVector;
	float WasYaw = 0.f, Turn = 0.f, VPitch = 0.f, VRoll = 0.f, VSlip = 0.f;
	/** Pulled to where it should be, past it, and back. */
	static void Swing(float& X, float& V, float To, float Fast, float Dull, float Dt) { V += (Fast * Fast * (To - X) - 2.f * Dull * Fast * V) * Dt; X += V * Dt; }
};
