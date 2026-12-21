#include "WRPoseAnim.h"
#include "BoneContainer.h"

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

void FWRPoseProxy::PreUpdate(UAnimInstance* In, float DeltaSeconds)
{
	FAnimInstanceProxy::PreUpdate(In, DeltaSeconds);
	Now += DeltaSeconds;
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
			Turn(Output, Bone(TEXT("upperarm")), Y, S * (ArmDrop + 6.f));
			Turn(Output, Bone(TEXT("upperarm")), X, bDrive ? 38.f : 14.f);
			Turn(Output, Bone(TEXT("lowerarm")), X, bDrive ? 42.f : 58.f);
			Turn(Output, Bone(TEXT("lowerarm")), Z, S * (bDrive ? 6.f : 24.f));
		}
		Turn(Output, TEXT("spine_01"), X, 5.f);
		Turn(Output, TEXT("spine_04"), X, -7.f + Breath * 0.7f);
		Turn(Output, TEXT("neck_01"), X, -5.f - Breath * 0.4f);
		Turn(Output, TEXT("head"), Z, Look * 9.f);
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
