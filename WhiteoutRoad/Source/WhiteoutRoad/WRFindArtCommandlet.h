#pragma once

#include "CoreMinimal.h"
#include "Commandlets/Commandlet.h"
#include "WRFindArtCommandlet.generated.h"

/**
 * Lists the MetaHumans and Fab/Megascans assets that are in this project on this machine and matches them to
 * the slots of data/art.json.
 *   UnrealEditor-Cmd.exe <uproject> -run=WRFindArt [-write]
 * Without -write it only reports. With -write it fills in the EMPTY slots it found a match for (never overwrites).
 */
UCLASS()
class UWRFindArtCommandlet : public UCommandlet
{
	GENERATED_BODY()
public:
	UWRFindArtCommandlet();
	virtual int32 Main(const FString& Params) override;
};
