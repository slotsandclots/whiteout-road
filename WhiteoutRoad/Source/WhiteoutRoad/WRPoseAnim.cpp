#include "WRPoseAnim.h"
#include "BoneContainer.h"
#include "WRJson.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimationPoseData.h"

namespace
{
	// component-space rotation of a bone in the pose being built
	FQuat SpaceRot(const FCompactPose& Pose, FCompactPoseBoneIndex Bone)
	{
		FQuat Q = FQuat::Identity;
		for (FCompactPoseBoneIndex I = Bone; I.GetInt() != INDEX_NONE; I = Pose.GetParentBoneIndex(I))
		{
			Q = Pose[I].GetRotation() * Q;
		}
		return Q;
	}

	void Turn(FPoseContext& Output, const FName Bone, const FVector& Axis, float Degrees)
	{
		const FBoneContainer& Bones = Output.Pose.GetBoneContainer();
		const int32 Mesh = Bones.GetReferenceSkeleton().FindBoneIndex(Bone);
		if (Mesh == INDEX_NONE) { return; }
		const FCompactPoseBoneIndex I = Bones.MakeCompactPoseIndex(FMeshPoseBoneIndex(Mesh));
		if (I.GetInt() == INDEX_NONE) { return; }
		const FCompactPoseBoneIndex P = Output.Pose.GetParentBoneIndex(I);
		const FQuat Parent = P.GetInt() != INDEX_NONE ? SpaceRot(Output.Pose, P) : FQuat::Identity;
		const FQuat Now = Parent * Output.Pose[I].GetRotation();
		const FQuat Want = FQuat(Axis, FMath::DegreesToRadians(Degrees)) * Now;
		Output.Pose[I].SetRotation((Parent.Inverse() * Want).GetNormalized());
	}
}

static void HandsTo(FPoseContext& Output, const FVector& Left, const FVector& Right, float W);

void FWRPoseProxy::PreUpdate(UAnimInstance* In, float DeltaSeconds)
{
	FAnimInstanceProxy::PreUpdate(In, DeltaSeconds);
	Now += DeltaSeconds;
	Sleep = FMath::FInterpConstantTo(Sleep, SleepTo, DeltaSeconds, SleepTo > Sleep ? 0.35f : 1.1f);
}

bool FWRPoseProxy::Evaluate(FPoseContext& Output)
{
	Output.ResetToRefPose();
	const FVector X = FVector::XAxisVector, Y = FVector::YAxisVector, Z = FVector::ZAxisVector;
	if (bSit)
	{
		// the character faces +Y: a positive turn about X brings a hanging leg forward
		const float Breath = FMath::Sin((Now + Phase) * 1.5f), Look = FMath::Sin((Now + Phase * 3.f) * 0.37f);
		for (const TCHAR* Side : { TEXT("_l"), TEXT("_r") })
		{
			const float S = Side[1] == TEXT('l') ? 1.f : -1.f;
			const auto Bone = [Side](const TCHAR* Name) { return FName(*(FString(Name) + Side)); };
			Turn(Output, Bone(TEXT("thigh")), X, 82.f);
			Turn(Output, Bone(TEXT("calf")), X, -80.f);
			Turn(Output, Bone(TEXT("upperarm")), Y, S * (ArmDrop + 6.f) * (1.f - 0.9f * Flail));
			Turn(Output, Bone(TEXT("upperarm")), X, (bDrive ? 38.f + S * Steer * 26.f : 14.f) + Flail * (30.f + S * 22.f));
			Turn(Output, Bone(TEXT("lowerarm")), X, bDrive ? 42.f : 58.f);
			Turn(Output, Bone(TEXT("lowerarm")), Z, S * (bDrive ? 6.f : 24.f));
		}
		Turn(Output, TEXT("spine_01"), X, 5.f);
		// asleep: slower and deeper, the chin on the chest and over to one side, each to their own
		const float A = FMath::SmoothStep(0.f, 1.f, Sleep), Deep = FMath::Sin((Now + Phase) * 0.95f), Side = FMath::Sin(Phase * 12.9f) > 0.f ? 1.f : -1.f, Far = 0.75f + 0.25f * FMath::Sin(Phase * 7.3f);
		Turn(Output, TEXT("spine_04"), X, FMath::Lerp(-7.f + Breath * 0.7f, -10.f + Deep * 1.3f, A));
		Turn(Output, TEXT("spine_04"), Y, A * Side * 6.f * Far + Steer * 10.f + Flail * 16.f);
		Turn(Output, TEXT("neck_01"), X, FMath::Lerp(-5.f - Breath * 0.4f, -20.f - Deep * 0.8f, A));
		Turn(Output, TEXT("neck_01"), Y, A * Side * 13.f * Far + Flail * 22.f);
		Turn(Output, TEXT("head"), X, A * -13.f * Far);
		Turn(Output, TEXT("head"), Z, Look * 9.f * (1.f - A) * (1.f - Flail));
		if (bWheel && Flail < 0.99f) { HandsTo(Output, WheelL, WheelR, 1.f - Flail); }
		return true;
	}
	// the character faces +Y, so swinging an arm down is a turn about the Y axis
	Turn(Output, TEXT("upperarm_l"), Y, ArmDrop);
	Turn(Output, TEXT("upperarm_r"), Y, -ArmDrop);
	Turn(Output, TEXT("lowerarm_l"), Z, -12.f);
	Turn(Output, TEXT("lowerarm_r"), Z, 12.f);
	Turn(Output, TEXT("spine_04"), X, -5.f);
	Turn(Output, TEXT("neck_01"), X, -6.f);
	return true;
}

// ------------------------------------------------------------------ movements made as tracks over time

bool FWRMove::Read(const FWRJ& J)
{
	static const TCHAR* Names[Count] = { TEXT("hips"), TEXT("lean"), TEXT("turn"), TEXT("tilt"), TEXT("bend"), TEXT("twist"), TEXT("head"), TEXT("handL"), TEXT("handR"), TEXT("elbowL"), TEXT("elbowR"), TEXT("palmL"), TEXT("palmR"), TEXT("armL"), TEXT("armR"), TEXT("footL"), TEXT("footR"), TEXT("kneeL"), TEXT("kneeR"), TEXT("legL"), TEXT("legR"), TEXT("soleL"), TEXT("soleR"), TEXT("chestL"), TEXT("chestR"), TEXT("toeL"), TEXT("toeR") };
	Length = J[TEXT("length")].N();
	for (int32 i = 0; i < Count; ++i)
	{
		for (const FWRJ& K : J[TEXT("tracks")][Names[i]].Arr)
		{
			Tracks[i].T.Add(K[0].N());
			Tracks[i].V.Add(FVector(K[1].N(), K[2].N(), K[3].N()));
		}
		// which way the feet point is only written down for somebody who steps round
		if (Tracks[i].T.Num() == 0 && i >= ToeL) { Tracks[i].T.Add(0.f); Tracks[i].V.Add(FVector::ZeroVector); }
		if (Tracks[i].T.Num() == 0) { return false; }
	}
	return Length > 0.f;
}

FVector FWRMove::At(ETrack Track, float Time) const
{
	const TArray<float>& T = Tracks[Track].T;
	const TArray<FVector>& V = Tracks[Track].V;
	if (Time <= T[0]) { return V[0]; }
	if (Time >= T.Last()) { return V.Last(); }
	int32 i = 0;
	while (T[i + 1] < Time) { ++i; }
	const float H = T[i + 1] - T[i], U = (Time - T[i]) / H, U2 = U * U, U3 = U2 * U;
	FVector Out;
	for (int32 c = 0; c < 3; ++c)
	{
		// monotone cubic: no overshoot, so a hand set down on the snow never dips through it
		const auto Slope = [&](int32 k) { return (V[k + 1][c] - V[k][c]) / (T[k + 1] - T[k]); };
		const auto Tangent = [&](int32 k) -> double
		{
			if (k <= 0 || k >= T.Num() - 1) { return 0.0; }
			if (T[k] - T[k - 1] < 1e-4f || T[k + 1] - T[k] < 1e-4f) { return 0.0; } // two keys at one time: a jump on purpose, see swap() in leave_bus.js
			const double A = Slope(k - 1), B = Slope(k);
			if (A * B <= 0.0) { return 0.0; }
			const double H0 = T[k] - T[k - 1], H1 = T[k + 1] - T[k], W1 = 2 * H1 + H0, W2 = H1 + 2 * H0;
			return (W1 + W2) / (W1 / A + W2 / B);
		};
		Out[c] = (2 * U3 - 3 * U2 + 1) * V[i][c] + (U3 - 2 * U2 + U) * Tangent(i) * H + (-2 * U3 + 3 * U2) * V[i + 1][c] + (U3 - U2) * Tangent(i + 1) * H;
	}
	return Out;
}

namespace
{
	FCompactPoseBoneIndex PoseBone(const FCompactPose& Pose, const FName Bone)
	{
		const FBoneContainer& Bones = Pose.GetBoneContainer();
		const int32 Mesh = Bones.GetReferenceSkeleton().FindBoneIndex(Bone);
		return Mesh == INDEX_NONE ? FCompactPoseBoneIndex(INDEX_NONE) : Bones.MakeCompactPoseIndex(FMeshPoseBoneIndex(Mesh));
	}
	FTransform SpaceOf(const FCompactPose& Pose, FCompactPoseBoneIndex I)
	{
		FTransform T = FTransform::Identity;
		for (; I.GetInt() != INDEX_NONE; I = Pose.GetParentBoneIndex(I)) { T = T * Pose[I]; }
		return T;
	}
	FTransform RefOf(const FCompactPose& Pose, FCompactPoseBoneIndex I)
	{
		FTransform T = FTransform::Identity;
		for (; I.GetInt() != INDEX_NONE; I = Pose.GetParentBoneIndex(I)) { T = T * Pose.GetRefPose(I); }
		return T;
	}
	/** Gives a bone a rotation in the space of the body, whatever its parents are doing. Parents first. */
	void Aim(FCompactPose& Pose, FCompactPoseBoneIndex I, const FQuat& Rot)
	{
		if (I.GetInt() == INDEX_NONE) { return; }
		const FCompactPoseBoneIndex P = Pose.GetParentBoneIndex(I);
		const FQuat Parent = P.GetInt() != INDEX_NONE ? SpaceOf(Pose, P).GetRotation() : FQuat::Identity;
		Pose[I].SetRotation((Parent.Inverse() * Rot).GetNormalized());
	}
	/** The rotation that takes one pair of directions (along the bone, hinge) to another. */
	FQuat PairTurn(const FVector& D0, const FVector& H0, const FVector& D1, const FVector& H1)
	{
		return FRotationMatrix::MakeFromXZ(D1, H1).ToQuat() * FRotationMatrix::MakeFromXZ(D0, H0).ToQuat().Inverse();
	}
	/** Shoulder-elbow-wrist or hip-knee-ankle. Rest 1: the middle joint itself lies at Pole and End only gives a direction. */
	void SolveLimb(const FVector& A, float L1, float L2, const FVector& End, const FVector& Pole, float Rest, FVector& Mid, FVector& Tip, FVector& Hinge)
	{
		const FVector Kn = A + (Pole - A).GetSafeNormal() * L1, Ke = Kn + (End - Kn).GetSafeNormal() * L2;
		const FVector To = FMath::Lerp(End, Ke, Rest) - A, P = FMath::Lerp(Pole, Kn, Rest) - A;
		const float L = FMath::Clamp((float)To.Size(), 4.f, (L1 + L2) * 0.998f);
		const FVector N = To.GetSafeNormal();
		FVector Side = (P - N * (P | N)).GetSafeNormal();
		if (Side.IsNearlyZero()) { Side = FVector::YAxisVector; }
		const float X = (L1 * L1 - L2 * L2 + L * L) / (2.f * L), H = FMath::Sqrt(FMath::Max(0.f, L1 * L1 - X * X));
		Mid = A + N * X + Side * H;
		Tip = A + N * L;
		Hinge = -(N ^ Side);
	}
}

/** Both hands closed round something, the elbows down and a little out. */
static void HandsTo(FPoseContext& Output, const FVector& Left, const FVector& Right, float W)
{
	FCompactPose& Pose = Output.Pose;
	for (int32 s = 0; s < 2; ++s)
	{
		const TCHAR* Side = s == 0 ? TEXT("_l") : TEXT("_r");
		const auto Bone = [&](const TCHAR* Name) { return PoseBone(Pose, FName(*(FString(Name) + Side))); };
		const FCompactPoseBoneIndex U = Bone(TEXT("upperarm")), L = Bone(TEXT("lowerarm")), H = Bone(TEXT("hand")), F = Bone(TEXT("middle_01")), FI = Bone(TEXT("index_01")), FP = Bone(TEXT("pinky_01"));
		if (U.GetInt() == INDEX_NONE || L.GetInt() == INDEX_NONE || H.GetInt() == INDEX_NONE) { continue; }
		const FTransform UR = RefOf(Pose, U), LR = RefOf(Pose, L), HR = RefOf(Pose, H);
		const FVector D0 = LR.GetLocation() - UR.GetLocation(), E0 = HR.GetLocation() - LR.GetLocation(), A = SpaceOf(Pose, U).GetLocation();
		const FVector End = FMath::Lerp(SpaceOf(Pose, H).GetLocation(), s == 0 ? Left : Right, W);
		const FVector Pole = (A + End) * 0.5f + FVector(s == 0 ? 14.f : -14.f, -6.f, -30.f);
		FVector Mid, Tip, Hinge;
		SolveLimb(A, D0.Size(), E0.Size(), End, Pole, 0.f, Mid, Tip, Hinge);
		const FVector H0 = (D0 ^ E0).GetSafeNormal();
		Aim(Pose, U, PairTurn(D0, H0, Mid - A, Hinge) * UR.GetRotation());
		const FQuat Lower = PairTurn(E0, H0, Tip - Mid, Hinge);
		Aim(Pose, L, Lower * LR.GetRotation());
		if (F.GetInt() == INDEX_NONE || FI.GetInt() == INDEX_NONE || FP.GetInt() == INDEX_NONE) { continue; }
		const FVector F0 = (RefOf(Pose, F).GetLocation() - HR.GetLocation()).GetSafeNormal(), Across = RefOf(Pose, FI).GetLocation() - RefOf(Pose, FP).GetLocation();
		const FVector N0 = (s == 0 ? Across ^ F0 : F0 ^ Across).GetSafeNormal();
		const FVector GripAxis = (F0 ^ N0).GetSafeNormal();
		// the palm on the rim: down and inward, the fingers going over it
		const FQuat HandTurn = PairTurn(F0, N0, FVector(0, 1.f, 0.35f).GetSafeNormal(), FVector(s == 0 ? -0.75f : 0.75f, 0.2f, -0.6f).GetSafeNormal());
		Aim(Pose, H, HandTurn * HR.GetRotation());
		static const TCHAR* Fingers[] = { TEXT("index"), TEXT("middle"), TEXT("ring"), TEXT("pinky") };
		static const float Close[] = { 40.f, 95.f, 125.f };
		for (const TCHAR* Finger : Fingers)
		{
			for (int32 j = 0; j < 3; ++j)
			{
				const FCompactPoseBoneIndex I = Bone(*FString::Printf(TEXT("%s_0%d"), Finger, j + 1));
				if (I.GetInt() != INDEX_NONE) { Aim(Pose, I, HandTurn * FQuat(GripAxis, FMath::DegreesToRadians(Close[j])) * RefOf(Pose, I).GetRotation()); }
			}
		}
	}
	Pose.NormalizeRotations();
}

void UWRMoveAnim::Setup(UAnimSequence* InWalk, UAnimSequence* InIdle)
{
	Walk = InWalk; Idle = InIdle;
	FWRMoveProxy& P = GetProxyOnGameThread<FWRMoveProxy>();
	P.Walk = InWalk; P.Idle = InIdle;
}

void FWRMoveProxy::PoseMove(FPoseContext& Output, const FWRMove& M, float T, bool bM) const
{
	Output.ResetToRefPose();
	FCompactPose& Pose = Output.Pose;
	const auto Point = [&](FWRMove::ETrack L, FWRMove::ETrack R, bool bLeft) { FVector V = M.At(bLeft != bM ? L : R, T); if (bM) { V.X = -V.X; } return V; };
	const auto Num = [&](FWRMove::ETrack L, FWRMove::ETrack R, bool bLeft) { return (float)M.At(bLeft != bM ? L : R, T).X; };
	const float Sign = bM ? -1.f : 1.f;
	const auto RotX = [](float Deg) { return FQuat(FVector::XAxisVector, FMath::DegreesToRadians(Deg)); };
	const auto RotY = [](float Deg) { return FQuat(FVector::YAxisVector, FMath::DegreesToRadians(Deg)); };
	const auto RotZ = [](float Deg) { return FQuat(FVector::ZAxisVector, FMath::DegreesToRadians(Deg)); };

	const FCompactPoseBoneIndex Pelvis = PoseBone(Pose, TEXT("pelvis"));
	if (Pelvis.GetInt() == INDEX_NONE) { return; }
	const FTransform PelvisRef = RefOf(Pose, Pelvis);
	const float K = PelvisRef.GetLocation().Z / 95.9f;
	// breath and cold: always a little alive, even in a held pose
	const float Breath = FMath::Sin(State.Clock * 3.4f), Shiver = FMath::Sin(State.Clock * 31.f) * FMath::Max(0.f, FMath::Sin(State.Clock * 1.3f)) * 0.35f;

	FVector Hips = M.At(FWRMove::Hips, T) * K; Hips.X *= Sign;
	const FQuat Body = RotZ(Sign * M.At(FWRMove::TurnBy, T).X) * RotX(-M.At(FWRMove::Lean, T).X) * RotY(Sign * M.At(FWRMove::Tilt, T).X);
	Aim(Pose, Pelvis, Body * PelvisRef.GetRotation());
	{
		const FCompactPoseBoneIndex P = Pose.GetParentBoneIndex(Pelvis);
		const FTransform Parent = P.GetInt() != INDEX_NONE ? SpaceOf(Pose, P) : FTransform::Identity;
		Pose[Pelvis].SetTranslation(Parent.InverseTransformPosition(Hips));
	}
	const float Bend = M.At(FWRMove::Bend, T).X + Breath * 1.6f + Shiver, Twist = Sign * M.At(FWRMove::Twist, T).X + State.Look * 0.3f;
	FQuat Chest = Body;
	static const FName Spine[] = { TEXT("spine_01"), TEXT("spine_02"), TEXT("spine_03"), TEXT("spine_04"), TEXT("spine_05") };
	for (int32 i = 0; i < 5; ++i)
	{
		const float A = (i + 1) / 5.f;
		const FCompactPoseBoneIndex I = PoseBone(Pose, Spine[i]);
		if (I.GetInt() == INDEX_NONE) { continue; }
		Chest = Body * RotX(-Bend * A) * RotZ(Twist * A);
		Aim(Pose, I, Chest * RefOf(Pose, I).GetRotation());
	}
	const FVector Look = M.At(FWRMove::Head, T);
	// whoever looks at somebody stops looking round
	const float Around = Sign * Look.Y * (1.f - FMath::Min(1.f, FMath::Abs(State.Look) / 45.f)) + State.Look;
	const FQuat HeadRot = RotZ(Around) * RotX(-(Look.X + Breath * 0.8f + Shiver * 2.f));
	static const FName Neck[] = { TEXT("neck_01"), TEXT("neck_02"), TEXT("head") };
	static const float NeckShare[] = { 0.35f, 0.65f, 1.f };
	for (int32 i = 0; i < 3; ++i)
	{
		const FCompactPoseBoneIndex I = PoseBone(Pose, Neck[i]);
		if (I.GetInt() != INDEX_NONE) { Aim(Pose, I, FQuat::Slerp(Chest, HeadRot, NeckShare[i]) * RefOf(Pose, I).GetRotation()); }
	}

	const FCompactPoseBoneIndex Top = PoseBone(Pose, TEXT("spine_05"));
	const FVector ChestAt = Top.GetInt() != INDEX_NONE ? SpaceOf(Pose, Top).GetLocation() : Hips + FVector(0, 0, 45.f * K);
	for (int32 s = 0; s < 2; ++s)
	{
		const bool bLeft = s == 0;
		const TCHAR* Side = bLeft ? TEXT("_l") : TEXT("_r");
		const auto Bone = [&](const TCHAR* Name) { return PoseBone(Pose, FName(*(FString(Name) + Side))); };
		FVector Mid, Tip, Hinge;
		{
			const FCompactPoseBoneIndex U = Bone(TEXT("upperarm")), L = Bone(TEXT("lowerarm")), H = Bone(TEXT("hand")), F = Bone(TEXT("middle_01")), FI = Bone(TEXT("index_01")), FP = Bone(TEXT("pinky_01"));
			if (U.GetInt() != INDEX_NONE && L.GetInt() != INDEX_NONE && H.GetInt() != INDEX_NONE)
			{
				const FTransform UR = RefOf(Pose, U), LR = RefOf(Pose, L), HR = RefOf(Pose, H);
				const FVector D0 = LR.GetLocation() - UR.GetLocation(), E0 = HR.GetLocation() - LR.GetLocation();
				const FVector A = SpaceOf(Pose, U).GetLocation();
				const float Held = FMath::Clamp(Num(FWRMove::ChestL, FWRMove::ChestR, bLeft), 0.f, 1.f);
				const auto FromChest = [&](const FVector& V) { return FMath::Lerp(V * K, ChestAt + Chest.RotateVector(V * K), Held); };
				SolveLimb(A, D0.Size(), E0.Size(), FromChest(Point(FWRMove::HandL, FWRMove::HandR, bLeft)), FromChest(Point(FWRMove::ElbowL, FWRMove::ElbowR, bLeft)), Num(FWRMove::ArmL, FWRMove::ArmR, bLeft), Mid, Tip, Hinge);
				const FVector H0 = (D0 ^ E0).GetSafeNormal();
				Aim(Pose, U, PairTurn(D0, H0, Mid - A, Hinge) * UR.GetRotation());
				const FQuat Lower = PairTurn(E0, H0, Tip - Mid, Hinge);
				Aim(Pose, L, Lower * LR.GetRotation());
				FQuat HandTurn = Lower;
				FVector GripAxis = FVector::ZeroVector;
				// 1: flat on the snow. Below 0: the fingers close, round a post, a handle or an arm
				const float PalmBy = Num(FWRMove::PalmL, FWRMove::PalmR, bLeft), Palm = FMath::Clamp(PalmBy, 0.f, 1.f), Grip = FMath::Clamp(-PalmBy, 0.f, 1.f);
				if ((Palm > 0.f || Grip > 0.f) && F.GetInt() != INDEX_NONE && FI.GetInt() != INDEX_NONE && FP.GetInt() != INDEX_NONE)
				{
					// palm down on the snow, fingers forward and a little outward
					const FVector F0 = (RefOf(Pose, F).GetLocation() - HR.GetLocation()).GetSafeNormal(), Across = RefOf(Pose, FI).GetLocation() - RefOf(Pose, FP).GetLocation();
					const FVector N0 = (bLeft ? Across ^ F0 : F0 ^ Across).GetSafeNormal();
					GripAxis = (F0 ^ N0).GetSafeNormal();
					FVector F1 = Tip - Mid; F1.Z = 0; F1 = F1.GetSafeNormal() + FVector(bLeft ? 0.25f : -0.25f, 1.f, 0.f);
					HandTurn = FQuat::Slerp(Lower, PairTurn(F0, N0, F1.GetSafeNormal() + FVector(0, 0, -0.12f), FVector(0, 0, -1)), Palm);
				}
				Aim(Pose, H, HandTurn * HR.GetRotation());
				if (Grip > 0.f && !GripAxis.IsNearlyZero())
				{
					static const TCHAR* Fingers[] = { TEXT("index"), TEXT("middle"), TEXT("ring"), TEXT("pinky") };
					static const float Close[] = { 45.f, 100.f, 135.f };
					for (const TCHAR* Finger : Fingers)
					{
						for (int32 j = 0; j < 3; ++j)
						{
							const FCompactPoseBoneIndex I = Bone(*FString::Printf(TEXT("%s_0%d"), Finger, j + 1));
							if (I.GetInt() != INDEX_NONE) { Aim(Pose, I, HandTurn * FQuat(GripAxis, FMath::DegreesToRadians(Close[j] * Grip)) * RefOf(Pose, I).GetRotation()); }
						}
					}
				}
			}
		}
		{
			const FCompactPoseBoneIndex U = Bone(TEXT("thigh")), L = Bone(TEXT("calf")), H = Bone(TEXT("foot")), Toe = Bone(TEXT("ball"));
			if (U.GetInt() != INDEX_NONE && L.GetInt() != INDEX_NONE && H.GetInt() != INDEX_NONE)
			{
				const FTransform UR = RefOf(Pose, U), LR = RefOf(Pose, L), HR = RefOf(Pose, H);
				const FVector D0 = LR.GetLocation() - UR.GetLocation(), E0 = HR.GetLocation() - LR.GetLocation(), H0(-1, 0, 0);
				const FVector A = SpaceOf(Pose, U).GetLocation();
				const FQuat Under = RotZ(State.FootTurn[s]);
				SolveLimb(A, D0.Size(), E0.Size(), Under.RotateVector(Point(FWRMove::FootL, FWRMove::FootR, bLeft) * K) + FVector(0, 0, State.FootLift[s]), Under.RotateVector(Point(FWRMove::KneeL, FWRMove::KneeR, bLeft) * K), Num(FWRMove::LegL, FWRMove::LegR, bLeft), Mid, Tip, Hinge);
				Aim(Pose, U, PairTurn(D0, H0, Mid - A, Hinge) * UR.GetRotation());
				Aim(Pose, L, PairTurn(E0, H0, Tip - Mid, Hinge) * LR.GetRotation());
				const float Sole = Num(FWRMove::SoleL, FWRMove::SoleR, bLeft), Out = (bLeft ? 6.f : -6.f) - Sign * Num(FWRMove::ToeL, FWRMove::ToeR, bLeft) - State.FootTurn[s];
				Aim(Pose, H, RotZ(-Out) * RotX(-Sole) * HR.GetRotation());
				// the toes stay on the ground when the heel comes up; on a foot that lies on its heel they point up with it
				if (Toe.GetInt() != INDEX_NONE) { Aim(Pose, Toe, RotZ(-Out) * RotX(-(Sole < 0.f ? Sole : Sole < 60.f ? 0.f : (Sole < 120.f ? (Sole - 60.f) * 2.f : Sole))) * RefOf(Pose, Toe).GetRotation()); }
			}
		}
	}
	Pose.NormalizeRotations();
}

bool FWRMoveProxy::Evaluate(FPoseContext& Output)
{
	Output.ResetToRefPose();
	const auto Clip = [](FPoseContext& To, const UAnimSequence* Seq, float Time)
	{
		FAnimationPoseData Data(To);
		Seq->GetAnimationPose(Data, FAnimExtractContext((double)FMath::Fmod(FMath::Max(0.f, Time), Seq->GetPlayLength()), false, {}, true));
		// the figure itself is moved over the ground, so the clip walks on the spot
		To.Pose[FCompactPoseBoneIndex(0)] = To.Pose.GetRefPose(FCompactPoseBoneIndex(0));
	};
	const auto Mix = [](FPoseContext& To, const FPoseContext& From, float W)
	{
		for (const FCompactPoseBoneIndex I : To.Pose.ForEachBoneIndex()) { FTransform B = To.Pose[I]; B.Blend(To.Pose[I], From.Pose[I], W); To.Pose[I] = B; }
		To.Pose.NormalizeRotations();
	};
	if (Idle) { Clip(Output, Idle, State.IdleTime); }
	if (Walk && State.WalkWeight > 0.01f) { FPoseContext Other(Output); Other.ResetToRefPose(); Clip(Other, Walk, State.WalkTime); Mix(Output, Other, FMath::Min(1.f, State.WalkWeight)); }
	if (State.Unsteady > 0.f)
	{
		// hunched, swaying, the head heavy
		const float C = State.Clock, U = State.Unsteady;
		Turn(Output, TEXT("spine_01"), FVector::YAxisVector, U * (5.f * FMath::Sin(C * 1.9f) + 2.5f * FMath::Sin(C * 3.1f + 1.f)));
		Turn(Output, TEXT("spine_03"), FVector::XAxisVector, U * (-11.f + 3.f * FMath::Sin(C * 1.3f)));
		Turn(Output, TEXT("neck_01"), FVector::XAxisVector, U * (-7.f + 5.f * FMath::Sin(C * 0.9f + 2.f)));
		Turn(Output, TEXT("head"), FVector::ZAxisVector, U * 26.f * FMath::Sin(C * 0.75f + 1.f));
		Turn(Output, TEXT("upperarm_l"), FVector::YAxisVector, U * (-9.f + 5.f * FMath::Sin(C * 1.7f)));
		Turn(Output, TEXT("upperarm_r"), FVector::YAxisVector, U * (9.f + 5.f * FMath::Sin(C * 2.1f)));
	}
	const auto Over = [&](const TSharedPtr<const FWRMove, ESPMode::ThreadSafe>& M, float Time, bool bSwap, float W)
	{
		if (!M.IsValid() || W <= 0.01f) { return; }
		if (W > 0.99f) { PoseMove(Output, *M, Time, bSwap); return; }
		FPoseContext Other(Output);
		PoseMove(Other, *M, Time, bSwap);
		Mix(Output, Other, W);
	};
	if (State.Hold.IsValid()) { Over(State.Hold, (State.bHoldOnce ? FMath::Clamp(State.HoldTime, 0.f, State.Hold->Length) : FMath::Fmod(State.HoldTime, State.Hold->Length)), State.bHoldMirror, State.HoldWeight); }
	Over(State.Move, State.MoveTime, State.bMirror, State.MoveWeight);
	if (FMath::Abs(State.LookYaw) > 0.5f)
	{
		const float Y = FMath::Clamp(State.LookYaw, -100.f, 100.f);
		Turn(Output, TEXT("spine_03"), FVector::ZAxisVector, Y * 0.3f);
		Turn(Output, TEXT("neck_01"), FVector::ZAxisVector, Y * 0.25f);
		Turn(Output, TEXT("head"), FVector::ZAxisVector, Y * 0.3f);
	}
	if (State.Startle > 0.01f)
	{
		const float U = State.Startle;
		Turn(Output, TEXT("spine_01"), FVector::XAxisVector, U * -9.f);
		Turn(Output, TEXT("spine_03"), FVector::XAxisVector, U * -13.f);
		Turn(Output, TEXT("neck_01"), FVector::XAxisVector, U * 14.f);
		Turn(Output, TEXT("upperarm_l"), FVector::YAxisVector, U * -20.f);
		Turn(Output, TEXT("upperarm_r"), FVector::YAxisVector, U * 20.f);
		Turn(Output, TEXT("lowerarm_l"), FVector::XAxisVector, U * 30.f);
		Turn(Output, TEXT("lowerarm_r"), FVector::XAxisVector, U * 30.f);
	}
	return true;
}
