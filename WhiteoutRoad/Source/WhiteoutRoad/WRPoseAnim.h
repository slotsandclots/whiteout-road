// Tiny animation stand-ins made in code, needing no animation asset: a relaxed standing pose (arms down) instead of
// the arms-out build pose, and a sitting pose for people in a car or on the bus, with a little breathing in it.
#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimInstanceProxy.h"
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
	void Setup(bool bDrive, float Phase) { FWRPoseProxy& P = GetProxyOnGameThread<FWRPoseProxy>(); P.bDrive = bDrive; P.Phase = Phase; }
protected:
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override { FWRPoseProxy* P = new FWRPoseProxy(this); P->bSit = true; return P; }
};
