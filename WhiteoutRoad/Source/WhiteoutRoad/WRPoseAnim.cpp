#include "WRPoseAnim.h"
#include "BoneContainer.h"
#include "WRJson.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimationPoseData.h"
#include "Components/SkeletalMeshComponent.h"
#include "WRAudio.h"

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

static void HandsTo(FPoseContext& Output, const FVector& Left, const FVector& Right, float WLeft, float WRight, bool bGrip);
static void PoseSeatAct(FPoseContext& Output, const FWRSeatAct& Act, float Up, bool bDrive);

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
		const float Breath = FMath::Sin((Now + Phase) * 1.5f), Shiver = FMath::Sin((Now + Phase * 1.7f) * 9.5f) * (0.5f + 0.5f * FMath::Sin((Now + Phase) * 0.7f)), Look = FMath::Sin((Now + Phase * 3.f) * 0.45f);
		// natural per-person seated arm variation: hands rest down near lap/thighs instead of hovering stiffly in mid-air
		const float Tuck = FMath::Sin(Phase * 3.1f) * 0.5f + 0.5f;
		const float SideBias = FMath::Sin(Phase * 5.7f) * 4.5f;
		const float Bent = Legs / 15.f; // a low seat: knees up, feet out in front
		for (const TCHAR* Side : { TEXT("_l"), TEXT("_r") })
		{
			const float S = Side[1] == TEXT('l') ? 1.f : -1.f;
			const auto Bone = [Side](const TCHAR* Name) { return FName(*(FString(Name) + Side)); };
			Turn(Output, Bone(TEXT("thigh")), X, 82.f + 9.f * Bent);
			Turn(Output, Bone(TEXT("calf")), X, -80.f + 29.f * Bent);
			if (Bent > 0.f) { Turn(Output, Bone(TEXT("foot")), X, -33.f * Bent); } // flat on the floor again
			const float Drop = bDrive ? (ArmDrop + 4.f) : (ArmDrop + 11.f + Tuck * 4.f);
			Turn(Output, Bone(TEXT("upperarm")), Y, S * Drop * (1.f - 0.85f * Flail) + S * Breath * 0.9f);
			Turn(Output, Bone(TEXT("upperarm")), X, (bDrive ? 42.f + 1.1f * Low + S * Steer * 34.f : (4.f + Tuck * 7.f + S * SideBias * 0.5f)) + Flail * (44.f + S * 18.f));
			Turn(Output, Bone(TEXT("lowerarm")), X, (bDrive ? 46.f + FMath::Abs(Steer) * 12.f : (10.f + Tuck * 8.f)) + Flail * 38.f);
			Turn(Output, Bone(TEXT("lowerarm")), Z, S * (bDrive ? 8.f : (8.f + Tuck * 8.f)) + S * Flail * 22.f);
		}
		Turn(Output, TEXT("spine_01"), X, bDrive ? (4.f - FMath::Abs(Steer) * 8.f) : (4.f + Tuck * 2.f));
		Turn(Output, TEXT("spine_01"), Y, bDrive ? (Steer * 12.f) : (SideBias * 0.5f));
		// asleep: slower and deeper, the chin on the chest and over to one side, each to their own
		const float A = FMath::SmoothStep(0.f, 1.f, Sleep), Deep = FMath::Sin((Now + Phase) * 0.95f), Side = FMath::Sin(Phase * 12.9f) > 0.f ? 1.f : -1.f, Far = 0.75f + 0.25f * FMath::Sin(Phase * 7.3f);
		Turn(Output, TEXT("spine_04"), X, FMath::Lerp(-6.f + Breath * 1.4f + (bDrive ? -FMath::Abs(Steer) * 9.f : 0.f) + Flail * -24.f, -10.f + Deep * 1.3f, A));
		Turn(Output, TEXT("spine_04"), Y, A * Side * 6.f * Far + Steer * 20.f + Flail * 26.f + Shiver * 0.6f);
		Turn(Output, TEXT("neck_01"), X, FMath::Lerp(-4.f - Breath * 0.6f + (bDrive ? -FMath::Abs(Steer) * 5.f : 0.f) + Flail * -18.f, -20.f - Deep * 0.8f, A));
		Turn(Output, TEXT("neck_01"), Y, A * Side * 13.f * Far + Steer * 8.f + Flail * 28.f);
		Turn(Output, TEXT("head"), X, A * -13.f * Far + Breath * 0.8f + Flail * -14.f);
		const float Up = FMath::Max(0.f, 1.f - Flail) * (1.f - A);
		Turn(Output, TEXT("head"), Z, Look * 11.f * Up * (Act.bOn ? 0.f : FMath::Abs(LookYaw) > 1.f ? 0.25f : 1.f));
		if (FMath::Abs(LookYaw) > 0.5f)
		{
			const float To = FMath::Clamp(LookYaw, -110.f, 110.f) * Up;
			Turn(Output, TEXT("spine_04"), Z, To * 0.28f); Turn(Output, TEXT("neck_01"), Z, To * 0.32f); Turn(Output, TEXT("head"), Z, To * 0.42f);
		}
		if (Nod > 0.05f) { Turn(Output, TEXT("head"), X, -Nod); }
		if (FMath::Abs(Lean) > 0.01f)
		{
			// the hips stay on the seat, everything above goes over; the head is the last to follow and goes the furthest
			Turn(Output, TEXT("spine_01"), Y, Lean * -16.f); Turn(Output, TEXT("spine_03"), Y, Lean * -18.f); Turn(Output, TEXT("neck_01"), Y, Lean * -12.f); Turn(Output, TEXT("head"), Y, Lean * 10.f);
			if (!bWheel)
			{
				// one hand braces forward/across chest, the other reaches for the rail/seatback
				const float G = FMath::Abs(Lean) * Up, Alt = FMath::Sin(Phase * 7.f) > 0.f ? 1.f : -1.f;
				Turn(Output, Alt > 0.f ? TEXT("upperarm_l") : TEXT("upperarm_r"), X, 54.f * G);
				Turn(Output, Alt > 0.f ? TEXT("lowerarm_l") : TEXT("lowerarm_r"), X, 36.f * G);
				Turn(Output, Alt > 0.f ? TEXT("upperarm_r") : TEXT("upperarm_l"), X, 30.f * G);
				Turn(Output, Alt > 0.f ? TEXT("upperarm_r") : TEXT("upperarm_l"), Y, Alt * -32.f * G);
			}
		}
		if (Duck > 0.01f)
		{
			const float K = Duck * Up;
			Turn(Output, TEXT("spine_01"), X, -26.f * K); Turn(Output, TEXT("spine_03"), X, -20.f * K); Turn(Output, TEXT("neck_01"), X, -24.f * K); Turn(Output, TEXT("head"), X, -12.f * K);
			if (!bWheel) { for (const TCHAR* U : { TEXT("upperarm_l"), TEXT("upperarm_r") }) { Turn(Output, U, X, 58.f * K); } for (const TCHAR* L : { TEXT("lowerarm_l"), TEXT("lowerarm_r") }) { Turn(Output, L, X, 38.f * K); } }
		}
		if (Act.bOn && !bWheel) { PoseSeatAct(Output, Act, Up, bDrive); }
		if (bWheel && Flail < 0.99f) { HandsTo(Output, WheelL, WheelR, 1.f - Flail, 1.f - Flail, true); }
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

// ------------------------------------------------------------------ faces that speak

bool FWRSpeech::Load(const FString& WavPath, const FString& Text)
{
	TArray<uint8> Pcm; int32 SampleRate = 0, Channels = 0;
	if (!UWRAudio::LoadWav(WavPath, Pcm, SampleRate, Channels) || Channels != 1) { return false; }
	const int16* P = (const int16*)Pcm.GetData();
	const int32 Total = Pcm.Num() / 2, Step = FMath::Max(1, FMath::RoundToInt32(SampleRate / Rate)), N = Total / Step;
	if (N < 2) { return false; }
	Length = (float)Total / SampleRate;
	TArray<float> Loud; Loud.SetNumZeroed(N);
	for (int32 i = 0; i < N; ++i)
	{
		double Sum = 0; const int32 A = FMath::Max(0, i * Step - Step), B = FMath::Min(Total, (i + 2) * Step);
		for (int32 k = A; k < B; ++k) { Sum += FMath::Square(P[k] / 32768.0); }
		Loud[i] = FMath::Sqrt(Sum / FMath::Max(1, B - A));
	}
	TArray<float> Sorted = Loud; Sorted.Sort();
	const float Top = FMath::Max(0.002f, Sorted[FMath::Min(N - 1, FMath::FloorToInt32(N * 0.93f))]);
	float Whole = 0.f;
	for (float& L : Loud) { L = FMath::Clamp((L / Top - 0.06f) / 0.94f, 0.f, 1.2f); Whole += FMath::Min(L, 0.35f); }
	FString Letters;
	for (const TCHAR C : Text) { if (FChar::IsAlpha(C)) { Letters.AppendChar(FChar::ToLower(C)); } }
	if (Letters.IsEmpty()) { Letters = TEXT("a"); }
	Shapes.SetNum(N);
	float Said = 0.f;
	for (int32 i = 0; i < N; ++i)
	{
		Said += FMath::Min(Loud[i], 0.35f);
		const TCHAR C = Letters[FMath::Clamp(FMath::FloorToInt32(Said / FMath::Max(0.01f, Whole) * Letters.Len()), 0, Letters.Len() - 1)];
		FWRMouth& M = Shapes[i];
		float Jaw = 0.5f;
		switch (C)
		{
		case 'a': Jaw = 1.f; break;
		case 'o': Jaw = 0.85f; M.Round = 0.7f; break;
		case 'u': case 'w': case 'q': Jaw = 0.45f; M.Round = 1.f; break;
		case 'e': Jaw = 0.72f; M.Wide = 0.5f; break;
		case 'i': case 'y': Jaw = 0.6f; M.Wide = 0.8f; break;
		case 'm': case 'b': case 'p': Jaw = 0.12f; M.Shut = 1.f; break;
		case 'f': case 'v': Jaw = 0.25f; M.Shut = 0.5f; break;
		default: break;
		}
		M.Loud = FMath::Min(1.f, Loud[i]);
		M.Open = Jaw * FMath::Pow(M.Loud, 0.7f);
		const float On = FMath::Min(1.f, M.Loud * 3.f);
		M.Round *= On; M.Wide *= On; M.Shut *= On;
	}
	// flesh does not jump: spread over about a tenth of a second
	for (int32 Pass = 0; Pass < 2; ++Pass)
	{
		const TArray<FWRMouth> Was = Shapes;
		for (int32 i = 0; i < N; ++i)
		{
			FWRMouth S; float W = 0.f;
			for (int32 k = -2; k <= 2; ++k)
			{
				const FWRMouth& O = Was[FMath::Clamp(i + k, 0, N - 1)]; const float V = 3.f - FMath::Abs(k); W += V;
				S.Open += O.Open * V; S.Round += O.Round * V; S.Wide += O.Wide * V; S.Shut += O.Shut * V; S.Loud += O.Loud * V;
			}
			Shapes[i] = { S.Open / W, S.Round / W, S.Wide / W, S.Shut / W, S.Loud / W };
		}
	}
	return true;
}

FWRMouth FWRSpeech::At(float Time) const
{
	const float F = (Time + 0.03f) * Rate; // lips move a moment before the sound
	const int32 i = FMath::FloorToInt32(F);
	if (i < 0 || i + 1 >= Shapes.Num()) { return FWRMouth(); }
	const FWRMouth& A = Shapes[i]; const FWRMouth& B = Shapes[i + 1]; const float U = F - i;
	return { FMath::Lerp(A.Open, B.Open, U), FMath::Lerp(A.Round, B.Round, U), FMath::Lerp(A.Wide, B.Wide, U), FMath::Lerp(A.Shut, B.Shut, U), FMath::Lerp(A.Loud, B.Loud, U) };
}

void FWRFaceProxy::PreUpdate(UAnimInstance* In, float DeltaSeconds)
{
	FAnimInstanceProxy::PreUpdate(In, DeltaSeconds);
	if (!bHeld) { Now += DeltaSeconds; }
	const USkeletalMeshComponent* Face = In->GetSkelMeshComponent();
	const USkeletalMeshComponent* Body = Face ? Cast<USkeletalMeshComponent>(Face->GetAttachParent()) : nullptr;
	if (!Body || !Body->GetSkeletalMeshAsset() || !Face->GetSkeletalMeshAsset()) { BodyPose.Reset(); return; }
	if (MapFor.Get() != Body->GetSkeletalMeshAsset())
	{
		MapFor = Body->GetSkeletalMeshAsset();
		const FReferenceSkeleton& Mine = Face->GetSkeletalMeshAsset()->GetRefSkeleton();
		const FReferenceSkeleton& Theirs = Body->GetSkeletalMeshAsset()->GetRefSkeleton();
		HeadBone = Mine.FindBoneIndex(TEXT("head"));
		BodyBone.SetNum(Mine.GetNum()); BodyParent.SetNum(Mine.GetNum());
		for (int32 i = 0; i < Mine.GetNum(); ++i) { BodyBone[i] = Theirs.FindBoneIndex(Mine.GetBoneName(i)); BodyParent[i] = BodyBone[i] == INDEX_NONE ? INDEX_NONE : Theirs.GetParentIndex(BodyBone[i]); }
	}
	BodyPose = Body->GetComponentSpaceTransforms();
}

bool FWRFaceProxy::Evaluate(FPoseContext& Output)
{
	Output.ResetToRefPose();
	if (Mood)
	{
		FPoseContext Clip(Output); Clip.ResetToRefPose();
		FAnimationPoseData Data(Clip);
		Mood->GetAnimationPose(Data, FAnimExtractContext((double)FMath::Fmod(FMath::Max(0.f, Now), Mood->GetPlayLength()), false, {}, true));
		Output.Curve.CopyFrom(Clip.Curve);
		if (Feel < 1.f) { Clip.Curve.ForEachElement([this, &Output](const UE::Anim::FCurveElement& E) { Output.Curve.Set(E.Name, E.Value * Feel); }); }
	}
	const FBoneContainer& Bones = Output.Pose.GetBoneContainer();
	for (const FCompactPoseBoneIndex I : Output.Pose.ForEachBoneIndex())
	{
		const int32 Mesh = Bones.MakeMeshPoseIndex(I).GetInt();
		const int32 B = BodyBone.IsValidIndex(Mesh) ? BodyBone[Mesh] : INDEX_NONE;
		if (!BodyPose.IsValidIndex(B)) { continue; }
		const int32 P = BodyParent[Mesh];
		Output.Pose[I] = BodyPose.IsValidIndex(P) && Bones.GetParentBoneIndex(I) != INDEX_NONE ? BodyPose[B].GetRelativeTransform(BodyPose[P]) : BodyPose[B];
		if (Mesh == HeadBone) { Output.Pose[I].SetScale3D(Output.Pose[I].GetScale3D() * HeadSize); }
	}
	Output.Pose.NormalizeRotations();
	const auto Both = [&Output](const TCHAR* Name, std::initializer_list<const TCHAR*> Ends, float V, bool bReplace)
	{
		for (const TCHAR* E : Ends) { const FName C(*(FString(TEXT("CTRL_expressions_")) + Name + E)); Output.Curve.Set(C, FMath::Clamp(bReplace ? V : Output.Curve.Get(C) + V, 0.f, 1.f)); }
	};
	const float Say = FMath::Max(0.80f, 0.5f * (1.f + Feel)); // speech must stay clearly readable even through beards and mustaches
	// keep unwanted cheerful smiles damped in tense winter scenes unless a glad clip explicitly holds it
	if (!bHeld)
	{
		for (const TCHAR* E : { TEXT("L"), TEXT("R") })
		{
			const FName Smile(*(FString(TEXT("CTRL_expressions_mouthCornerPull")) + E));
			Output.Curve.Set(Smile, Output.Curve.Get(Smile) * 0.2f);
		}
	}
	if (Mouth.Loud > 0.001f || Mouth.Open > 0.001f)
	{
		Both(TEXT("jawOpen"), { TEXT("") }, Say * 0.68f * Mouth.Open * (1.f - 0.85f * Mouth.Shut), false);
		Both(TEXT("mouthLowerLipDepress"), { TEXT("L"), TEXT("R") }, Say * 0.52f * Mouth.Open * (1.f - Mouth.Shut) * (1.f - 0.55f * Mouth.Round), false);
		Both(TEXT("mouthUpperLipRaise"), { TEXT("L"), TEXT("R") }, Say * 0.32f * Mouth.Open * (1.f - Mouth.Shut), false);
		Both(TEXT("mouthFunnel"), { TEXT("UL"), TEXT("UR"), TEXT("DL"), TEXT("DR") }, Say * 0.62f * Mouth.Round, false);
		Both(TEXT("mouthLipsPurse"), { TEXT("UL"), TEXT("UR"), TEXT("DL"), TEXT("DR") }, Say * 0.35f * Mouth.Round, false);
		Both(TEXT("mouthStretch"), { TEXT("L"), TEXT("R") }, Say * 0.45f * Mouth.Wide, false);
		Both(TEXT("mouthLipsTogether"), { TEXT("UL"), TEXT("UR"), TEXT("DL"), TEXT("DR") }, 0.92f * Mouth.Shut, false);
		Both(TEXT("browRaiseIn"), { TEXT("L"), TEXT("R") }, Say * 0.28f * Mouth.Loud, false);
		// shouted / panicked lines drive real facial strain (furrowed brows, wide eyes, tense cheeks)
		const float Strain = FMath::SmoothStep(0.42f, 0.92f, Mouth.Loud);
		if (Strain > 0.01f)
		{
			Both(TEXT("browDown"), { TEXT("L"), TEXT("R") }, 0.48f * Strain, false);
			Both(TEXT("eyeWide"), { TEXT("L"), TEXT("R") }, 0.36f * Strain, false);
			Both(TEXT("noseSneer"), { TEXT("L"), TEXT("R") }, 0.26f * Strain, false);
			Both(TEXT("cheekSquint"), { TEXT("L"), TEXT("R") }, 0.30f * Strain, false);
		}
	}
	if (bLive || FMath::Abs(EyeYaw) > 0.5f || FMath::Abs(EyePitch) > 0.5f)
	{
		Both(TEXT("eyeLookRight"), { TEXT("L"), TEXT("R") }, FMath::Clamp(EyeYaw / 40.f, 0.f, 0.55f), true);
		Both(TEXT("eyeLookLeft"), { TEXT("L"), TEXT("R") }, FMath::Clamp(-EyeYaw / 40.f, 0.f, 0.55f), true);
		Both(TEXT("eyeLookUp"), { TEXT("L"), TEXT("R") }, FMath::Clamp(EyePitch / 35.f, 0.f, 0.8f), true);
		Both(TEXT("eyeLookDown"), { TEXT("L"), TEXT("R") }, FMath::Clamp(-EyePitch / 35.f, 0.f, 0.8f), true);
	}
	if (bLive && Blink > 0.f)
	{
		// over the clip, not added to it, and never softened by Feel: half a blink looks drunk
		for (const TCHAR* E : { TEXT("L"), TEXT("R") }) { const FName C(*(FString(TEXT("CTRL_expressions_eyeBlink")) + E)); Output.Curve.Set(C, FMath::Max(Output.Curve.Get(C), Blink)); }
	}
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
static void HandsTo(FPoseContext& Output, const FVector& Left, const FVector& Right, float WLeft, float WRight, bool bGrip)
{
	FCompactPose& Pose = Output.Pose;
	for (int32 s = 0; s < 2; ++s)
	{
		const float W = s == 0 ? WLeft : WRight;
		if (W <= 0.f) { continue; }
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
		if (!bGrip) { Aim(Pose, H, Lower * HR.GetRotation()); continue; }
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

/** Somebody in a car, over the sitting pose: shoulders, head and arms as FWRCabin wants them. The hands have a place to rest and come back to it. */
static void PoseSeatAct(FPoseContext& Output, const FWRSeatAct& Act, float Up, bool bDrive)
{
	FCompactPose& Pose = Output.Pose;
	const FVector X = FVector::XAxisVector, Y = FVector::YAxisVector, Z = FVector::ZAxisVector;
	const auto Side = [&Pose](const TCHAR* Name, int32 s) { return PoseBone(Pose, FName(*(FString(Name) + (s == 0 ? TEXT("_l") : TEXT("_r"))))); };
	// the hands of a driver stay on the wheel while the body turns: remember where they are
	FVector HeldHand[2];
	for (int32 s = 0; s < 2; ++s)
	{
		const FCompactPoseBoneIndex H = Side(TEXT("hand"), s);
		if (H.GetInt() == INDEX_NONE) { return; }
		HeldHand[s] = SpaceOf(Pose, H).GetLocation();
	}
	// up and down before left and right: otherwise a head that is turned would tip over instead of looking down
	Turn(Output, TEXT("spine_01"), X, -0.6f * Act.Forward * Up); Turn(Output, TEXT("spine_03"), X, -0.4f * Act.Forward * Up);
	Turn(Output, TEXT("spine_01"), Y, -0.6f * Act.Side); Turn(Output, TEXT("spine_03"), Y, -0.4f * Act.Side);
	const float Neck = Act.HeadYaw - Act.Chest;
	Turn(Output, TEXT("neck_01"), X, 0.35f * Act.HeadPitch * Up); Turn(Output, TEXT("head"), X, 0.65f * Act.HeadPitch * Up);
	Turn(Output, TEXT("head"), Y, -Act.HeadTilt * Up);
	Turn(Output, TEXT("spine_02"), Z, 0.4f * Act.Chest * Up); Turn(Output, TEXT("spine_04"), Z, 0.6f * Act.Chest * Up);
	Turn(Output, TEXT("neck_01"), Z, 0.4f * Neck * Up); Turn(Output, TEXT("head"), Z, 0.6f * Neck * Up);

	Turn(Output, TEXT("clavicle_l"), Y, -Act.Shrug * Up); Turn(Output, TEXT("clavicle_r"), Y, Act.Shrug * Up);

	const FQuat Shoulders(Z, FMath::DegreesToRadians(Act.Chest * Up));
	for (int32 s = 0; s < 2; ++s)
	{
		const float Out = s == 0 ? 1.f : -1.f, W = Act.HandWeight[s] * Up;
		const FCompactPoseBoneIndex U = Side(TEXT("upperarm"), s), L = Side(TEXT("lowerarm"), s), H = Side(TEXT("hand"), s), F = Side(TEXT("middle_01"), s), FI = Side(TEXT("index_01"), s), FP = Side(TEXT("pinky_01"), s);
		const FCompactPoseBoneIndex Hip = Side(TEXT("thigh"), s), Knee = Side(TEXT("calf"), s), OtherHip = Side(TEXT("thigh"), 1 - s);
		if (U.GetInt() == INDEX_NONE || F.GetInt() == INDEX_NONE || FI.GetInt() == INDEX_NONE || FP.GetInt() == INDEX_NONE || Hip.GetInt() == INDEX_NONE || Knee.GetInt() == INDEX_NONE) { continue; }
		const FTransform UR = RefOf(Pose, U), LR = RefOf(Pose, L), HR = RefOf(Pose, H);
		const FVector D0 = LR.GetLocation() - UR.GetLocation(), E0 = HR.GetLocation() - LR.GetLocation(), A = SpaceOf(Pose, U).GetLocation();
		const float K = (float)(D0.Size() + E0.Size()) / 53.f;
		FVector RestAt, RestPole, RimDir = FVector::YAxisVector, RimPalm = FVector::ZAxisVector;
		if (bDrive)
		{
			// both hands closed round the rim, at the same height, and turning with it. The rim leans away from them at the top.
			const FQuat Round(FVector(0, 0.92, -0.39), FMath::DegreesToRadians(Act.Wheel));
			RimDir = Round.RotateVector(FVector(0, 0.92, -0.39)); RimPalm = Round.RotateVector(FVector(-Out, 0, 0));
			const FVector Hub = (HeldHand[0] + HeldHand[1]) * 0.5f + FVector(0, 7.f, -2.f) * K;
			RestAt = Hub - RimPalm * (18.f + 2.6f) * K - RimDir * 7.5f * K;
			RestPole = (A + RestAt) * 0.5f + FVector(12.f * Out, -6.f, -30.f) * K;
		}
		else
		{
			// on the thigh, or one hand in the other between the knees
			const FVector Thigh = SpaceOf(Pose, Hip).GetLocation(), Shin = SpaceOf(Pose, Knee).GetLocation(), Middle = (Thigh + SpaceOf(Pose, OtherHip).GetLocation()) * 0.5f;
			const FVector On = FMath::Lerp(Thigh, Shin, 0.45f) + FVector(-1.5f * Out, 0, 12.f * K), In(Middle.X + 4.5f * Out * K, FMath::Lerp(Thigh.Y, Shin.Y, 0.48), On.Z + (s == 0 ? 0.f : 3.f) * K);
			RestAt = FMath::Lerp(On, In, Act.Folded);
			RestPole = (A + RestAt) * 0.5f + FVector(15.f * Out, -10.f, -16.f) * K;
		}
		const FVector& G = Act.Hand[s];
		const FVector GoAt = A + Shoulders.RotateVector(FVector(G.X * Out, G.Y, G.Z) * K), GoPole = (A + GoAt) * 0.5f + FVector(9.f * Out, -6.f, -30.f) * K;
		// not in a straight line: a hand that comes up from the lap swings out in front first
		const FVector End = FMath::Lerp(RestAt, GoAt, W) + FVector(0, 5.f * K * FMath::Sin(PI * W), 0), Pole = FMath::Lerp(RestPole, GoPole, W);
		FVector Mid, Tip, Hinge;
		SolveLimb(A, D0.Size(), E0.Size(), End, Pole, 0.f, Mid, Tip, Hinge);
		const FVector H0 = (D0 ^ E0).GetSafeNormal();
		Aim(Pose, U, PairTurn(D0, H0, Mid - A, Hinge) * UR.GetRotation());
		const FQuat Lower = PairTurn(E0, H0, Tip - Mid, Hinge);
		Aim(Pose, L, Lower * LR.GetRotation());

		const FVector F0 = (RefOf(Pose, F).GetLocation() - HR.GetLocation()).GetSafeNormal(), Across = RefOf(Pose, FI).GetLocation() - RefOf(Pose, FP).GetLocation();
		const FVector N0 = (s == 0 ? Across ^ F0 : F0 ^ Across).GetSafeNormal(), Along = (Tip - Mid).GetSafeNormal();
		const FVector Flat = FVector(Along.X, Along.Y, Along.Z * 0.25).GetSafeNormal(), Down = FVector(-0.55f * Out * Act.Folded, 0, -1).GetSafeNormal();
		const FQuat RestTurn = bDrive ? PairTurn(F0, N0, RimDir, RimPalm) : PairTurn(F0, N0, Flat, Down);
		const FVector Palm = Shoulders.RotateVector(FVector(Act.Palm[s].X * Out, Act.Palm[s].Y, Act.Palm[s].Z)).GetSafeNormal();
		const FQuat HandTurn = FQuat::Slerp(RestTurn, PairTurn(F0, N0, (Along + FVector(0, 0.25, 0)).GetSafeNormal(), Palm), FMath::SmoothStep(0.f, 0.8f, W)).GetNormalized();
		// the forearm turns with the palm, more towards the wrist: otherwise the sleeve wrings
		FQuat Swing, Twist;
		(HandTurn * Lower.Inverse()).ToSwingTwist(Along, Swing, Twist);
		for (const TCHAR* Name : { TEXT("lowerarm_twist_01"), TEXT("lowerarm_twist_02") })
		{
			const FCompactPoseBoneIndex I = Side(Name, s);
			if (I.GetInt() == INDEX_NONE) { continue; }
			const FTransform R = RefOf(Pose, I);
			Aim(Pose, I, FQuat::Slerp(FQuat::Identity, Twist, FMath::Clamp((float)(FVector::Dist(R.GetLocation(), LR.GetLocation()) / E0.Size()), 0.f, 1.f)) * Lower * R.GetRotation());
		}
		Aim(Pose, H, HandTurn * HR.GetRotation());
		const FVector GripAxis = (F0 ^ N0).GetSafeNormal();
		static const TCHAR* SeatFingers[] = { TEXT("index"), TEXT("middle"), TEXT("ring"), TEXT("pinky") };
		static const float SeatClose[] = { 48.f, 105.f, 140.f }, RimClose[] = { 62.f, 138.f, 196.f };
		for (int32 f = 0; f < 4; ++f)
		{
			for (int32 j = 0; j < 3; ++j)
			{
				const FCompactPoseBoneIndex I = Side(*FString::Printf(TEXT("%s_0%d"), SeatFingers[f], j + 1), s);
				if (I.GetInt() != INDEX_NONE) { Aim(Pose, I, HandTurn * FQuat(GripAxis, FMath::DegreesToRadians(FMath::Lerp(SeatClose[j] * Act.Curl[s] * (0.8f + 0.12f * f), RimClose[j], bDrive ? 1.f - FMath::Min(1.f, 2.5f * W) : 0.f))) * RefOf(Pose, I).GetRotation()); }
			}
		}
	}
	Pose.NormalizeRotations();
}

void UWRMoveAnim::Setup(UAnimSequence* InWalk, UAnimSequence* InIdle)
{
	Walk = InWalk; Idle = InIdle;
	FWRMoveProxy& P = GetProxyOnGameThread<FWRMoveProxy>();
	P.Walk = InWalk; P.Idle = InIdle; P.LeftDown = -1.f;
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
	// the third number lays the head over to the side, for somebody who lies on theirs
	const FQuat HeadRot = RotZ(Around) * RotX(-(Look.X + Breath * 0.8f + Shiver * 2.f)) * RotY(Sign * Look.Z);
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
				SolveLimb(A, D0.Size(), E0.Size(), Under.RotateVector(Point(FWRMove::FootL, FWRMove::FootR, bLeft) * K) + FVector(0, 0.9f * State.LegsUp, State.FootLift[s] + State.LegsUp), Under.RotateVector(Point(FWRMove::KneeL, FWRMove::KneeR, bLeft) * K) + FVector(0, 0.5f * State.LegsUp, 0.5f * State.LegsUp), Num(FWRMove::LegL, FWRMove::LegR, bLeft), Mid, Tip, Hinge);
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

/** What weighs on them, before the feet are put down. Hands that are at something stay there: then only the neck shows it. */
void FWRMoveProxy::PoseWorn(FPoseContext& Output) const
{
	const float Free = (1.f - FMath::Clamp(State.MoveWeight, 0.f, 1.f)) * (1.f - FMath::Clamp(State.HoldWeight, 0.f, 1.f));
	const FVector X = FVector::XAxisVector;
	if (State.Droop > 0.01f)
	{
		Turn(Output, TEXT("spine_01"), X, -6.f * State.Droop * Free);
		Turn(Output, TEXT("spine_03"), X, -7.f * State.Droop * Free);
		Turn(Output, TEXT("neck_01"), X, -5.f * State.Droop);
		Turn(Output, TEXT("head"), X, 1.5f * State.Droop * Free); // but they look where they go
	}
	if (State.Cold > 0.01f)
	{
		for (int32 s = 0; s < 2; ++s)
		{
			const float Up = (s == 0 ? -7.f : 7.f) * State.Cold * Free;
			Turn(Output, s == 0 ? TEXT("clavicle_l") : TEXT("clavicle_r"), FVector::YAxisVector, Up);
			Turn(Output, s == 0 ? TEXT("upperarm_l") : TEXT("upperarm_r"), FVector::YAxisVector, -Up);
			Turn(Output, s == 0 ? TEXT("lowerarm_l") : TEXT("lowerarm_r"), X, 16.f * State.Cold * Free);
		}
		Turn(Output, TEXT("neck_01"), X, -5.f * State.Cold);
	}
}

/** The legs onto the places where the feet stand, and the turn that is on its way through the body. */
void FWRMoveProxy::PoseFeet(FPoseContext& Output) const
{
	FCompactPose& Pose = Output.Pose;
	const float W = FMath::Clamp(State.Feet, 0.f, 1.f);
	const FCompactPoseBoneIndex Pelvis = PoseBone(Pose, TEXT("pelvis"));
	if (W <= 0.01f || Pelvis.GetInt() == INDEX_NONE) { return; }
	const auto Roll = [](const FVector& Side, float Deg) { return FQuat(Side, FMath::DegreesToRadians(Deg)); };
	const auto RotZ = [](float Deg) { return FQuat(FVector::ZAxisVector, FMath::DegreesToRadians(Deg)); };
	Turn(Output, TEXT("pelvis"), FVector::ZAxisVector, State.TurnHips * W);
	Turn(Output, TEXT("spine_01"), FVector::ZAxisVector, (State.TurnChest * 0.3f - State.TurnHips) * W);
	Turn(Output, TEXT("spine_01"), FVector::XAxisVector, -State.LeanOn * W);
	Turn(Output, TEXT("spine_01"), FVector::YAxisVector, -State.LeanIn * W);
	Turn(Output, TEXT("spine_03"), FVector::ZAxisVector, State.TurnChest * 0.7f * W);
	Turn(Output, TEXT("neck_01"), FVector::ZAxisVector, (State.TurnHead - State.TurnChest) * 0.4f * W);
	Turn(Output, TEXT("head"), FVector::ZAxisVector, (State.TurnHead - State.TurnChest) * 0.6f * W);
	Turn(Output, TEXT("neck_01"), FVector::YAxisVector, State.LeanIn * 0.6f * W); // the eyes stay level

	struct FLeg { FCompactPoseBoneIndex U = FCompactPoseBoneIndex(INDEX_NONE), L = U, H = U, Toe = U; FVector D0, E0, End, Side = FVector::XAxisVector; float Yaw = 0.f, Heel = 0.f; };
	FLeg Legs[2];
	const float K = RefOf(Pose, Pelvis).GetLocation().Z / 95.9f;
	float Down = 0.f;
	const FVector Shift = State.Sway * (K * W);
	for (int32 s = 0; s < 2; ++s)
	{
		const TCHAR* Side = s == 0 ? TEXT("_l") : TEXT("_r");
		const auto Bone = [&](const TCHAR* Name) { return PoseBone(Pose, FName(*(FString(Name) + Side))); };
		FLeg& G = Legs[s];
		G.U = Bone(TEXT("thigh")); G.L = Bone(TEXT("calf")); G.H = Bone(TEXT("foot")); G.Toe = Bone(TEXT("ball"));
		if (G.U.GetInt() == INDEX_NONE || G.L.GetInt() == INDEX_NONE || G.H.GetInt() == INDEX_NONE) { return; }
		const FVector HR = RefOf(Pose, G.H).GetLocation(), LR = RefOf(Pose, G.L).GetLocation();
		G.D0 = LR - RefOf(Pose, G.U).GetLocation(); G.E0 = HR - LR;
		G.Yaw = State.FootYaw[s]; G.Heel = State.FootHeel[s];
		// the foot comes up over its ball, and down on its heel: that point stays where it is
		const FVector Ball = G.Toe.GetInt() != INDEX_NONE ? RefOf(Pose, G.Toe).GetLocation() - HR : FVector(0, 13.f * K, -6.f * K);
		G.Side = FVector(Ball.Y, -Ball.X, 0).GetSafeNormal(); // across the foot, which points a little outward: rolling it about the body's own side would swing the toes out
		const FVector Pivot = G.Heel > 0.f ? Ball : FVector(-Ball.X, -Ball.Y, 0).GetSafeNormal() * (5.f * K) - FVector(0, 0, HR.Z);
		const FVector Place(State.Foot[s].X, State.Foot[s].Y, HR.Z + State.Foot[s].Z);
		G.End = FMath::Lerp(SpaceOf(Pose, G.H).GetLocation(), Place + RotZ(G.Yaw).RotateVector(Pivot - Roll(G.Side, -G.Heel).RotateVector(Pivot)), W);
		// if a leg is too short for that, the hips go down
		const FVector From = SpaceOf(Pose, G.U).GetLocation() + Shift;
		const float Long = (G.D0.Size() + G.E0.Size()) * 0.992f, Flat = (float)(G.End - From).Size2D();
		Down = FMath::Max(Down, (float)(From.Z - G.End.Z) - FMath::Sqrt(FMath::Max(100.f, Long * Long - Flat * Flat)));
	}
	{
		const FCompactPoseBoneIndex P = Pose.GetParentBoneIndex(Pelvis);
		const FTransform Parent = P.GetInt() != INDEX_NONE ? SpaceOf(Pose, P) : FTransform::Identity;
		Pose[Pelvis].SetTranslation(Parent.InverseTransformPosition(SpaceOf(Pose, Pelvis).GetLocation() + Shift - FVector(0, 0, FMath::Min(Down, 14.f * K))));
	}
	for (int32 s = 0; s < 2; ++s)
	{
		const FLeg& G = Legs[s];
		const FTransform UR = RefOf(Pose, G.U), LR = RefOf(Pose, G.L), HR = RefOf(Pose, G.H);
		const FVector A = SpaceOf(Pose, G.U).GetLocation(), H0(-1, 0, 0);
		const FQuat Foot = SpaceOf(Pose, G.H).GetRotation(), Toes = G.Toe.GetInt() != INDEX_NONE ? SpaceOf(Pose, G.Toe).GetRotation() : FQuat::Identity;
		const FVector Pole = (A + G.End) * 0.5f + RotZ(0.6f * G.Yaw).RotateVector(FVector(s == 0 ? 3.f : -3.f, 60.f, 0)) * K;
		FVector Mid, Tip, Hinge;
		SolveLimb(A, G.D0.Size(), G.E0.Size(), G.End, Pole, 0.f, Mid, Tip, Hinge);
		Aim(Pose, G.U, PairTurn(G.D0, H0, Mid - A, Hinge) * UR.GetRotation());
		Aim(Pose, G.L, PairTurn(G.E0, H0, Tip - Mid, Hinge) * LR.GetRotation());
		Aim(Pose, G.H, FQuat::Slerp(Foot, RotZ(G.Yaw) * Roll(G.Side, -G.Heel) * HR.GetRotation(), W));
		if (G.Toe.GetInt() != INDEX_NONE) { Aim(Pose, G.Toe, FQuat::Slerp(Toes, RotZ(G.Yaw) * Roll(G.Side, -(G.Heel > 0.f ? G.Heel * 0.6f * FMath::Clamp((float)State.Foot[s].Z / 4.f, 0.f, 1.f) : G.Heel)) * RefOf(Pose, G.Toe).GetRotation(), W)); }
	}
	Pose.NormalizeRotations();
}

/** Hands hang beside a winter coat, not in it: where a wrist, a palm or a fingertip would be inside the skirt of the coat, the whole arm goes out from the shoulder.
    Only for people on their feet, never far, and not for a hand that is deep inside: that one is on its way across the body on purpose. */
void FWRMoveProxy::ClearArms(FPoseContext& Output, float W) const
{
	FCompactPose& Pose = Output.Pose;
	const FCompactPoseBoneIndex Pelvis = PoseBone(Pose, TEXT("pelvis"));
	if (W <= 0.01f || Pelvis.GetInt() == INDEX_NONE) { return; }
	const FTransform Hips = SpaceOf(Pose, Pelvis);
	const double Tall = RefOf(Pose, Pelvis).GetLocation().Z, K = Tall / 95.9;
	W *= FMath::SmoothStep(0.75f, 0.9f, (float)(Hips.GetLocation().Z / FMath::Max(1., Tall)));
	if (W <= 0.01f) { return; }
	const double A = 29. * K, B = 25. * K, Most = 10. * K; // half as wide and half as deep as the skirt, with 4.5 cm for the hand; how far a hand is moved at most, cm
	const FQuat Body = Hips.GetRotation() * RefOf(Pose, Pelvis).GetRotation().Inverse();
	for (int32 s = 0; s < 2; ++s)
	{
		const FName Upper = s == 0 ? TEXT("upperarm_l") : TEXT("upperarm_r");
		const FCompactPoseBoneIndex U = PoseBone(Pose, Upper), L = PoseBone(Pose, s == 0 ? TEXT("lowerarm_l") : TEXT("lowerarm_r")), H = PoseBone(Pose, s == 0 ? TEXT("hand_l") : TEXT("hand_r"));
		if (U.GetInt() == INDEX_NONE || L.GetInt() == INDEX_NONE || H.GetInt() == INDEX_NONE) { continue; }
		const FVector Rest = (RefOf(Pose, H).GetLocation() - RefOf(Pose, L).GetLocation()).GetSafeNormal(), Shoulder = SpaceOf(Pose, U).GetLocation(), Was = SpaceOf(Pose, H).GetLocation();
		const FQuat From = SpaceOf(Pose, U).GetRotation();
		double Deep = 1.;
		for (int32 Try = 0; Try < 3; ++Try)
		{
			const FTransform Hand = SpaceOf(Pose, H);
			const FVector Along = (Hand.GetRotation() * RefOf(Pose, H).GetRotation().Inverse()).RotateVector(Rest);
			double Worst = 0.; FVector Way = FVector::ZeroVector;
			for (const double Far : { -6., 4., 13. })
			{
				const FVector Q = Body.UnrotateVector(Hand.GetLocation() + Along * (Far * K) - Hips.GetLocation());
				const double R = FMath::Sqrt(FMath::Square(Q.X / A) + FMath::Square(Q.Y / B)), Low = FMath::Clamp((18. - Q.Z / K) / 14., 0., 1.);
				if (Try == 0) { Deep = FMath::Min(Deep, FMath::Lerp(1., R, Low)); }
				if (R < 0.001 || R >= 1.03) { continue; }
				const double In = (1.03 - R) * FMath::Sqrt(Q.X * Q.X + Q.Y * Q.Y) / R * Low;
				if (In > Worst) { Worst = In; Way = Body.RotateVector(FVector(Q.X / (A * A), Q.Y / (B * B), 0.).GetSafeNormal()); }
			}
			if (Worst < 0.05) { break; }
			const FVector Arm = Hand.GetLocation() - Shoulder;
			Turn(Output, Upper, FVector::CrossProduct(Arm, Way).GetSafeNormal(), (float)FMath::RadiansToDegrees(Worst / FMath::Max(10., Arm.Size())));
		}
		const double Moved = FVector::Dist(Was, SpaceOf(Pose, H).GetLocation());
		if (Moved < 0.05) { continue; }
		const float Share = W * FMath::SmoothStep(0.35f, 0.65f, (float)Deep) * (float)FMath::Min(1., Most / Moved);
		Aim(Pose, U, FQuat::Slerp(From, SpaceOf(Pose, U).GetRotation(), Share));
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
	if (Walk && State.Strides > 0 && LeftDown < 0.f)
	{
		// where in the walk the left foot is furthest ahead of the right one: there it comes down
		float Most = -1.e6f;
		LeftDown = 0.f;
		FPoseContext Other(Output);
		for (int32 i = 0; i < 24; ++i)
		{
			Other.ResetToRefPose();
			Clip(Other, Walk, Walk->GetPlayLength() * i / 24.f);
			const FCompactPoseBoneIndex L = PoseBone(Other.Pose, TEXT("foot_l")), R = PoseBone(Other.Pose, TEXT("foot_r"));
			if (L.GetInt() == INDEX_NONE || R.GetInt() == INDEX_NONE) { break; }
			const float Ahead = (float)(SpaceOf(Other.Pose, L).GetLocation().Y - SpaceOf(Other.Pose, R).GetLocation().Y);
			if (Ahead > Most) { Most = Ahead; LeftDown = i / 24.f; }
		}
	}
	if (Walk && State.WalkWeight > 0.01f) { FPoseContext Other(Output); Other.ResetToRefPose(); Clip(Other, Walk, State.Strides > 0 ? (FMath::Fmod(FMath::Max(0.f, State.WalkTime), (float)State.Strides) / State.Strides + LeftDown) * Walk->GetPlayLength() : State.WalkTime); Mix(Output, Other, FMath::Min(1.f, State.WalkWeight)); }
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
	PoseWorn(Output);
	PoseFeet(Output);
	ClearArms(Output, State.ArmsOut);
	if (FMath::Abs(State.LookYaw) > 0.5f)
	{
		const float Y = FMath::Clamp(State.LookYaw, -100.f, 100.f);
		Turn(Output, TEXT("spine_03"), FVector::ZAxisVector, Y * 0.3f);
		Turn(Output, TEXT("neck_01"), FVector::ZAxisVector, Y * 0.25f);
		Turn(Output, TEXT("head"), FVector::ZAxisVector, Y * 0.3f);
	}
	if (State.ReachWeight > 0.01f) { HandsTo(Output, FVector::ZeroVector, State.Reach, 0.f, State.ReachWeight, false); }
	if (FMath::Abs(State.Nod) > 0.05f) { Turn(Output, TEXT("neck_01"), FVector::XAxisVector, State.Nod * -0.4f); Turn(Output, TEXT("head"), FVector::XAxisVector, State.Nod * -0.8f); }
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
