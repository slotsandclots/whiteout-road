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

bool FWRPoseProxy::Evaluate(FPoseContext& Output)
{
	Output.ResetToRefPose();
	// the character faces +Y, so swinging an arm down is a turn about the Y axis
	Turn(Output, TEXT("upperarm_l"), FVector::YAxisVector, ArmDrop);
	Turn(Output, TEXT("upperarm_r"), FVector::YAxisVector, -ArmDrop);
	Turn(Output, TEXT("lowerarm_l"), FVector::ZAxisVector, -12.f);
	Turn(Output, TEXT("lowerarm_r"), FVector::ZAxisVector, 12.f);
	Turn(Output, TEXT("spine_04"), FVector::XAxisVector, -5.f);
	Turn(Output, TEXT("neck_01"), FVector::XAxisVector, -6.f);
	return true;
}
