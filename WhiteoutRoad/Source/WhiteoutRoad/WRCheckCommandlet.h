#pragma once

#include "CoreMinimal.h"
#include "Commandlets/Commandlet.h"
#include "WRCheckCommandlet.generated.h"

/**
 * Headless check of the rules. Plays seeded runs to the end with a deterministic policy and reports
 * the ending distribution and any text problems.
 *   UnrealEditor-Cmd.exe <uproject> -run=WRCheck [-runs=600] [-trace=<file>] [-traceRuns=300]
 * With -trace it also writes a transcript that reference/trace.js can reproduce, to compare the two engines.
 */
UCLASS()
class UWRCheckCommandlet : public UCommandlet
{
	GENERATED_BODY()
public:
	UWRCheckCommandlet();
	virtual int32 Main(const FString& Params) override;
};
