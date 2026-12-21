#pragma once

#include "CoreMinimal.h"
#include "Commandlets/Commandlet.h"
#include "WRVoiceCommandlet.generated.h"

/**
 * Lists every line the game can say, for recording or generating voices.
 *   UnrealEditor-Cmd.exe <uproject> -run=WRVoice [-runs=3000] [-out=<folder>]
 * Plays seeded runs and cuts every screen into lines exactly as the game does, so the ids in the list are the
 * ids the game looks for. Lines written in the data files that never came up in those runs are added from the files.
 * Writes voice_lines.csv (one row per line) and voice_variants.csv (one row per wording of a line with names in it).
 */
UCLASS()
class UWRVoiceCommandlet : public UCommandlet
{
	GENERATED_BODY()
public:
	UWRVoiceCommandlet();
	virtual int32 Main(const FString& Params) override;
};
