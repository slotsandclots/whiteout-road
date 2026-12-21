// A tiny animation stand-in: holds a real character in a relaxed standing pose (arms down) instead of the
// arms-out build pose, without needing any animation asset.
#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimInstanceProxy.h"
#include "WRPoseAnim.generated.h"

struct FWRPoseProxy : public FAnimInstanceProxy
{
	FWRPoseProxy() {}
	FWRPoseProxy(UAnimInstance* In) : FAnimInstanceProxy(In) {}
	virtual bool Evaluate(FPoseContext& Output) override;
	float ArmDrop = 38.f;
};

UCLASS(Transient, NotBlueprintable)
class UWRPoseAnim : public UAnimInstance
{
	GENERATED_BODY()
protected:
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override { return new FWRPoseProxy(this); }
};
